"""BẢN NHÁP. Thử phương án gió P2 (docs/GIO.md mục C): Dryden với σ, L là siêu tham số có khoảng, quét trên nhiệm vụ chuẩn.

    Khoảng và nguồn từng đầu khoảng lấy từ sim/gio.khoang_p2 (tóm tắt [134], [139], [140]; mức tham chiếu MIL [113]).
    Mô hình đầy đủ (HybridUAV, gioi_han_nguon=True), bộ mốc BM ωn = 9 rad/s như scripts/thu_gio.py, h_ref = 100 m,
    bộ lọc Dryden V = 25 m/s. Mọi ca dùng cùng các seed: cùng seed thì cùng chuỗi nhiễu trắng (so sánh ghép cặp).

    A. Quét σ: Gio("mil_nhe", k_sigma=k), tức giữ dạng MIL tại h_ref (σu = σv theo tỉ lệ Hình 11, L của MIL) và đổi
       σw từ đầu dưới ([139], σw = 0,23 m/s) qua σ đo lớn nhất ([134], σw = 0,57 m/s), các mức MIL nhẹ / vừa, tới đầu
       trên (SIÊU THAM SỐ, tạm bằng mức mạnh MIL). Thêm một lần không gió làm mốc.
    B. Quét L ở σ = mức vừa MIL (k_sigma = 2): L của [134] (đầu dưới), L của MIL (= ca k = 2 ở A), L của [139] (đầu trên).
    C. Nguyên bộ σ, L của từng nguồn ([139] ở 100 m, [134]) so với ca A cùng σw nhưng dạng MIL.

    Ghi results/gio_p2.md (bảng do script tạo, ô ghi trung vị [nhỏ nhất – lớn nhất] qua các seed hợp lệ) và results/gio_p2.png.
    Mỗi lần chạy được kiểm giới hạn datasheet (sim/kiem_gioi_han.kiem): lần có "HỎNG datasheet" > 0 bị loại khỏi thống kê
    chỉ tiêu hiệu năng hợp lệ.

    python scripts/thu_gio_p2.py                      # chạy đủ (34 lần mô phỏng 200 s)
    python scripts/thu_gio_p2.py --cache /tmp/p2.json # lưu chỉ tiêu từng lần chạy; chạy lại thì dùng lại, chỉ chạy ca thiếu
    python scripts/thu_gio_p2.py --nhanh              # thử đường ống: 5 s, 1 seed, ghi vào thư mục tạm thu_gio_p2_nhanh
"""
import argparse
import json
import os
import sys
import tempfile
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import kieu_hinh
from sim.model import HybridUAV
from sim.kich_ban import chay, chi_tieu
from sim.kiem_gioi_han import kiem
from sim.gio import Gio, khoang_p2, U20_KT

ROOT = os.path.join(os.path.dirname(__file__), "..")
SEEDS = [1, 2, 3]
WN_TH, DT, TEND, H_REF, V_LOC = 9.0, 0.01, 200.0, 100.0, 25.0
K_GIUA = [1.0, 1.5, 2.0, 2.5]           # các mốc giữa của k_sigma (1, 2 là MIL nhẹ, vừa)
K_B = 2.0                               # σ của phần B, C so sánh: mức vừa MIL

CHI_TIEU_HINH = [
    ("thời gian ở giới hạn góc cánh lái độ cao (s)", "ở giới hạn góc cánh lái độ cao (s)"),
    ("thời gian ở giới hạn tốc độ cánh lái độ cao (s)", "ở giới hạn tốc độ cánh lái độ cao (s)"),
    ("thời gian ở giới hạn tốc độ ga (s)", "ở giới hạn tốc độ ga (s)"),
    ("thời gian ga bị cắt do nguồn (s)", "ga bị nguồn cắt (s)"),
    ("RMS sai số độ cao (m)", "RMS sai số độ cao (m)"),
    ("RMS sai số tốc độ (m/s)", "RMS sai số tốc độ (m/s)"),
]


def danh_sach_ca(kp):
    """Các ca chạy: dict(ma, nhom, nhan, kw cho Gio trừ seed). Mã ca dùng làm khóa cache."""
    s_nhe = kp["mil"]["mil_nhe"][0]
    sd, s134, st = (kp["sigma"][k]["gia_tri"] for k in ("duoi", "do_lon_nhat", "tren"))
    Ld, Lt = kp["L"]["duoi"]["gia_tri"], kp["L"]["tren"]["gia_tri"]
    k_d, k_134, k_t = sd[2] / s_nhe[2], s134[2] / s_nhe[2], st[2] / s_nhe[2]
    ten_k = {k_d: "đầu dưới [139]", k_134: "σw đo lớn nhất [134]", 1.0: "MIL nhẹ", 2.0: "MIL vừa", k_t: "đầu trên (MIL mạnh)"}
    ca = [dict(ma="khong", nhom="A", nhan="không gió", kw=dict(muc="khong"), k=0.0)]
    for k in sorted({k_d, k_134, *K_GIUA, k_t}):
        ca.append(dict(ma=f"A_k{k:.4f}", nhom="A", nhan=ten_k.get(k, f"k = {k:g}"), kw=dict(muc="mil_nhe", k_sigma=k), k=k))
    s_b = tuple(K_B * s for s in s_nhe)                 # đúng σ của ca A có k = 2
    ca += [dict(ma="B_L134", nhom="B", nhan="L của [134]", kw=dict(muc="tuy_chinh", sigma=s_b, L=Ld), k=K_B),
           dict(ma="B_L139", nhom="B", nhan="L của [139]", kw=dict(muc="tuy_chinh", sigma=s_b, L=Lt), k=K_B),
           dict(ma="C_139", nhom="C", nhan="nguyên bộ [139] 100 m", kw=dict(muc="tuy_chinh", sigma=sd, L=Lt), k=k_d),
           dict(ma="C_134", nhom="C", nhan="nguyên bộ [134]", kw=dict(muc="tuy_chinh", sigma=s134, L=Ld), k=k_134)]
    return ca, dict(k_d=k_d, k_134=k_134, k_t=k_t)


def tao_gio(c, seed, tend):
    return Gio(Tend=tend, dt=DT, seed=seed, V=V_LOC, h_ref=H_REF, **c["kw"])


def chay_tat_ca(ca, seeds, tend, cache):
    kq = json.load(open(cache, encoding="utf-8")) if cache and os.path.exists(cache) else {}
    so_lan = 0
    for c in ca:
        for s in (seeds if c["ma"] != "khong" else seeds[:1]):
            khoa = f"{c['ma']}|{s}|{tend:g}"
            if khoa in kq and "HỎNG datasheet" in kq[khoa] and "cảnh báo datasheet" in kq[khoa]:
                continue
            L, info = chay(HybridUAV(dt=DT, gioi_han_nguon=True), gio=tao_gio(c, s, tend), Tend=tend, wn_th=WN_TH)
            vp = kiem(L)
            ct = chi_tieu(L, info)
            ct["HỎNG datasheet"] = len(vp.hong)
            ct["cảnh báo datasheet"] = len(vp.canh_bao)
            kq[khoa] = ct
            so_lan += 1
            print(f"{c['ma']:>10s} seed {s}: xong (HỎNG: {ct['HỎNG datasheet']}, cảnh báo: {ct['cảnh báo datasheet']})",
                  flush=True)
            if cache:
                json.dump(kq, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Đã chạy {so_lan} lần mô phỏng mới.")
    out = {}
    for c in ca:
        out[c["ma"]] = [kq[f"{c['ma']}|{s}|{tend:g}"] for s in (seeds if c["ma"] != "khong" else seeds[:1])]
    return out


def hop_le(rs):
    """Lọc các lần chạy hợp lệ (không có vi phạm giới hạn datasheet mức 'hong')."""
    return [r for r in rs if r.get("HỎNG datasheet", 0) == 0]


def o(vals):
    """Ô bảng: trung vị [nhỏ nhất – lớn nhất]; chỉ tiêu dạng chữ ("-" hoặc thời điểm mất kiểm soát) ghi số lần."""
    if not vals:
        return "—"
    if any(isinstance(v, str) for v in vals):
        mk = [v for v in vals if not isinstance(v, str)]
        return f"{len(mk)}/{len(vals)} lần" if mk else "-"
    v = np.array(vals, float)
    f = lambda x: f"{x:.2f}" if abs(x) < 1e4 else f"{x:.3g}"
    return f(np.median(v)) if len(v) == 1 or np.ptp(v) == 0 else f"{f(np.median(v))} [{f(v.min())}–{f(v.max())}]"


def o_cot(rs, khoa):
    """Ô bảng cho chỉ tiêu khoa của một ca, loại lần HỎNG datasheet khỏi các chỉ tiêu hiệu năng hợp lệ."""
    if khoa == "HỎNG datasheet":
        nh = sum(r.get("HỎNG datasheet", 0) > 0 for r in rs)
        return f"{nh}/{len(rs)} lần" if nh else "0"
    if khoa == "mất kiểm soát (s)":
        mk = [r[khoa] for r in rs if not isinstance(r[khoa], str)]
        return f"{len(mk)}/{len(rs)} lần" if mk else "-"
    rs_hl = hop_le(rs)
    if not rs_hl:
        return "—"
    if khoa == "cảnh báo datasheet":
        v = np.array([r[khoa] for r in rs_hl], float)
        f = lambda x: f"{x:g}"
        return f(np.median(v)) if len(v) == 1 or np.ptp(v) == 0 else f"{f(np.median(v))} [{f(v.min())}–{f(v.max())}]"
    return o([r[khoa] for r in rs_hl])


def ba(x, fmt):
    return "–" if x is None else "; ".join(fmt.format(v) for v in x)


def trung_vi(kq, ma, khoa):
    rs = kq[ma] if khoa in ("HỎNG datasheet", "mất kiểm soát (s)") else hop_le(kq[ma])
    v = [r[khoa] for r in rs]
    return float(np.median(v)) if v and not any(isinstance(x, str) for x in v) else np.nan


def don_dieu(tv):
    tv = np.asarray(tv, float)
    if np.any(np.isnan(tv)):
        return "chưa xác định (có ca toàn HỎNG)"
    d = np.diff(tv)
    return "tăng đơn điệu" if np.all(d >= 0) else ("giảm đơn điệu" if np.all(d <= 0) else "không đơn điệu")


def ket_qua_chinh(kq, ca, kp, kk, tend):
    """Các câu kết quả chính, số lấy thẳng từ kq (để file kết quả luôn khớp lần chạy; loại lần HỎNG datasheet)."""
    A = [c for c in ca if c["nhom"] == "A" and c["ma"] != "khong"]
    sw = lambda c: c["k"] * kp["mil"]["mil_nhe"][0][2]
    ma = {"d": A[0]["ma"], "134": f"A_k{kk['k_134']:.4f}", "nhe": "A_k1.0000", "vua": "A_k2.0000", "t": A[-1]["ma"]}
    GOC, TDGA, CAT = (CHI_TIEU_HINH[i][0] for i in (0, 2, 3))
    so = lambda m, k: trung_vi(kq, m, k)
    hon = lambda a, b: ("không so sánh được với" if np.isnan(a) or np.isnan(b)
                        else ("lớn hơn" if a > b else ("nhỏ hơn" if a < b else "bằng")))
    trong_do = [c["ma"] for c in A if c["k"] <= kk["k_134"] + 1e-12]
    goc_do = [r[GOC] for m in trong_do for r in hop_le(kq[m])]
    max_goc_do = max(goc_do) if goc_do else np.nan
    cat = [r[CAT] for c in A for r in hop_le(kq[c["ma"]])]
    cat_min, cat_max = (min(cat), max(cat)) if cat else (np.nan, np.nan)
    dong = ["Tóm gọn:", "",
            f"1. Trong phần khoảng σ có số đo (σw = {sw(A[0]):.2f}–{sw(A[1]):.2f} m/s, [139] đến [134], dạng MIL), thời "
            f"gian ở giới hạn góc cánh lái độ cao lớn nhất qua mọi seed hợp lệ là {max_goc_do:.2f} s; thời gian ở giới hạn tốc độ "
            f"ga (trung vị) {so(ma['d'], TDGA):.2f}–{so(ma['134'], TDGA):.2f} s, so với {so('khong', TDGA):.2f} s khi không gió.",
            f"2. Đi tiếp tới đầu trên (σw = {sw(A[-1]):.2f} m/s, SIÊU THAM SỐ): giới hạn góc cánh lái {so(ma['nhe'], GOC):.2f} s "
            f"(MIL nhẹ) → {so(ma['vua'], GOC):.2f} s (MIL vừa) → {so(ma['t'], GOC):.2f} s; giới hạn tốc độ ga "
            f"{so(ma['nhe'], TDGA):.2f} → {so(ma['vua'], TDGA):.2f} → {so(ma['t'], TDGA):.2f} s (trung vị, nhiệm vụ {tend:g} s).",
            f"3. Đổi L ở σ mức vừa: L của [134] cho {so('B_L134', GOC):.2f} s ở giới hạn góc cánh lái, so với "
            f"{so(ma['vua'], GOC):.2f} s (L MIL) và {so('B_L139', GOC):.2f} s (L của [139]); con số của L [134] "
            f"{hon(so('B_L134', GOC), so(ma['t'], GOC))} {so(ma['t'], GOC):.2f} s khi giữ L MIL và tăng σ lên đầu trên.",
            f"4. Nguyên bộ σ, L của [134] cho {so('C_134', GOC):.2f} s ở giới hạn góc cánh lái và {so('C_134', TDGA):.2f} s ở "
            f"giới hạn tốc độ ga, so với {so(ma['134'], GOC):.2f} s và {so(ma['134'], TDGA):.2f} s của dạng MIL cùng σw; nguyên "
            f"bộ [139] cho {so('C_139', TDGA):.2f} s so với {so(ma['d'], TDGA):.2f} s ở giới hạn tốc độ ga."
            + ((" Ở cùng σw, dùng σu, σv và L của nguồn thay cho dạng MIL làm kết quả đổi rõ (phần B cho thấy riêng L đã làm "
                "đổi), nên quét σ mà giữ L của MIL là chưa đủ: cần quét L cùng σ.")
               if abs(so('C_134', TDGA) - so(ma['134'], TDGA)) > 10.0 or abs(so('C_134', GOC) - so(ma['134'], GOC)) > 0.5
               else ""),
            f"5. Thời gian ga bị nguồn cắt trên các ca quét σ nằm trong {cat_min:.2f}–{cat_max:.2f} s qua các seed hợp lệ; trung vị "
            f"theo σ {don_dieu([so(c['ma'], CAT) for c in A])}. Cần nhiều seed hơn trước khi kết luận về chỉ tiêu này.",
            "", "Chi tiết:", ""]
    mat = [(c["nhan"], sum(isinstance(r["mất kiểm soát (s)"], float) for r in kq[c["ma"]]), len(kq[c["ma"]])) for c in ca]
    mat = [f"{n} ({a}/{b} lần)" for n, a, b in mat if a]
    dong.append("- Mất kiểm soát (mô phỏng dừng sớm): " + (", ".join(mat) if mat else "không ca nào") + ".")
    tong_lan = sum(len(kq[c["ma"]]) for c in ca)
    hong_ca = [(c["nhan"], sum(r.get("HỎNG datasheet", 0) > 0 for r in kq[c["ma"]]), len(kq[c["ma"]])) for c in ca]
    tong_hong = sum(a for _, a, _ in hong_ca)
    chi_tiet_hong = [f"{n} ({a}/{b} lần)" for n, a, b in hong_ca if a]
    dong.append(f"- HỎNG vượt giới hạn datasheet (loại khỏi các chỉ tiêu hiệu năng hợp lệ): tổng {tong_hong}/{tong_lan} "
                "lần qua mọi ca" + (f" ({', '.join(chi_tiet_hong)})" if chi_tiet_hong else " (không ca nào)") + ".")
    for khoa, ten in CHI_TIEU_HINH:
        xu = don_dieu([trung_vi(kq, c["ma"], khoa) for c in A])
        dong.append(f"- {ten[0].upper() + ten[1:]}: không gió {o_cot(kq['khong'], khoa)}; "
                    f"σw = {sw(A[0]):.2f} m/s ([139]) {o_cot(kq[ma['d']], khoa)}; "
                    f"σw = {sw(A[1]):.2f} ([134]) {o_cot(kq[ma['134']], khoa)}; "
                    f"MIL nhẹ {o_cot(kq[ma['nhe']], khoa)}; MIL vừa {o_cot(kq[ma['vua']], khoa)}; "
                    f"σw = {sw(A[-1]):.2f} (đầu trên) {o_cot(kq[ma['t']], khoa)}. "
                    f"Trung vị theo σ: {xu}.")
    for khoa, ten in CHI_TIEU_HINH:
        g = {m: trung_vi(kq, m, khoa) for m in ("B_L134", ma["vua"], "B_L139")}
        dong.append(f"- Đổi L ở σ mức vừa, {ten}: L [134] {g['B_L134']:.2f}; L MIL {g[ma['vua']]:.2f}; "
                    f"L [139] {g['B_L139']:.2f} (trung vị).")
    for khoa, ten in CHI_TIEU_HINH[:4]:
        dong.append(f"- Nguyên bộ nguồn so với dạng MIL cùng σw, {ten}: [139] {trung_vi(kq, 'C_139', khoa):.2f} so với "
                    f"{trung_vi(kq, ma['d'], khoa):.2f}; [134] {trung_vi(kq, 'C_134', khoa):.2f} so với "
                    f"{trung_vi(kq, ma['134'], khoa):.2f} (trung vị).")
    return dong


def ghi_md(kq, ca, kp, kk, seeds, tend, duong_dan):
    s_nhe = kp["mil"]["mil_nhe"][0]
    sw_do = kp["sigma"]["do_lon_nhat"]["gia_tri"][2]
    md = ["# Thử gió P2: Dryden với σ, L là siêu tham số có khoảng (tạo bởi scripts/thu_gio_p2.py, BẢN NHÁP)", "",
          "## Mục đích", "",
          "Phương án P2 của docs/GIO.md mục C: thay vì một mức gió cố định, coi σ và L của Dryden là siêu tham số có "
          "khoảng lấy theo số đo trong tóm tắt [134], [139] ([140] chưa có số), rồi xem các chỉ tiêu chạm giới hạn cơ cấu "
          "chấp hành trên nhiệm vụ chuẩn đổi thế nào trên cả khoảng. Đây là phép khảo sát độ nhạy, chưa phải kết luận về "
          "gió thật.", "",
          "## Cách chạy", "",
          f"Nhiệm vụ chuẩn (sim/kich_ban.py, {tend:g} s), mô hình đầy đủ (HybridUAV, gioi_han_nguon=True), bộ mốc BM "
          f"ωn = {WN_TH:g} như scripts/thu_gio.py. Bộ lọc Dryden V = {V_LOC:g} m/s, mức MIL tính tại h_ref = {H_REF:g} m. "
          f"Mỗi ca có gió chạy {len(seeds)} seed ({', '.join(map(str, seeds))}); cùng seed thì cùng chuỗi nhiễu trắng ở mọi "
          "ca (ghép cặp). Ô bảng ghi trung vị [nhỏ nhất – lớn nhất] qua các seed hợp lệ. Mọi lần chạy được kiểm giới hạn "
          "datasheet (`sim/kiem_gioi_han.py`); lần có vi phạm mức `hong` (`HỎNG datasheet > 0`) bị loại khỏi thống kê các "
          "chỉ tiêu hiệu năng hợp lệ.", "",
          f"- A. Quét σ: Gio(\"mil_nhe\", k_sigma=k). Giữ dạng MIL tại h_ref (σu = σv = {s_nhe[0] / s_nhe[2]:.3f}·σw theo "
          "[113] Hình 11; L của MIL) và đổi σw. Trục quét là σw: đầu dưới và mốc [134] khớp đúng σw của nguồn, còn σu, σv "
          "theo tỉ lệ MIL nên khác σu, σv của nguồn (xem C).",
          f"- B. Quét L ở σ mức vừa MIL (k = {K_B:g}): bộ L của [134] (đầu dưới), của MIL tại h_ref (ca A, k = {K_B:g}), "
          "của [139] (đầu trên).",
          "- C. Nguyên bộ σ, L của [139] (100 m) và của [134], so với ca A cùng σw.", "",
          "## Khoảng quét và nguồn từng đầu khoảng (sim/gio.khoang_p2)", "",
          "| Đại lượng | Mốc | (u; v; w) | Nguồn | Nội dung theo tóm tắt, lý do |", "|---|---|---|---|---|"]
    for dl, nhom, fmt in (("σ (m/s)", kp["sigma"], "{:.2f}"), ("L (m)", kp["L"], "{:.0f}")):
        for m in nhom.values():
            md.append(f"| {dl} | {m['vai_tro']} | {ba(m['gia_tri'], fmt)} | {m['nguon']} | {m['noi_dung']} |")
    for muc, (s, Lg) in kp["mil"].items():
        md.append(f"| σ (m/s) / L (m) | tham chiếu {muc} tại {H_REF:g} m | σ {ba(s, '{:.2f}')} / L {ba(Lg, '{:.0f}')} | "
                  f"[113] §3.7.3.4, Hình 9–11 (tom_tat/113.md) | σw = 0,1·u20, u20 = {U20_KT[muc]:g} kt đọc trên Hình 9 |")

    md += ["", "## Kết quả chính (số do script điền từ lần chạy này)", ""] + ket_qua_chinh(kq, ca, kp, kk, tend)
    md += ["", "## Giới hạn của bản nháp", "",
           f"- Ít seed ({len(seeds)} mỗi ca) nên khoảng [nhỏ nhất – lớn nhất] chỉ cho thấy độ phân tán, chưa phải khoảng tin cậy.",
           "- Đầu trên của σ là SIÊU THAM SỐ chưa có nguồn đo (tạm bằng mức mạnh MIL); số đo σ trong các tóm tắt của repo "
           f"chỉ tới σw = {sw_do:.2f} m/s ([134], đã phóng). [140] có σ theo đoạn bay ở 90–580 m nhưng chưa tải nên chưa dùng.",
           "- Nguồn đo yếu: [139] một chuyến bay một ngày, sai số đo cùng bậc σ; [134] sát sườn núi, máy bay 1,35 kg, "
           "không cho σ trước khi phóng. σ, L của [139] khớp phổ von Kármán, dùng cho Dryden là giả thiết của nhóm.",
           f"- Vẫn là Dryden Gauss, dừng; bộ lọc dùng V = {V_LOC:g} m/s và h_ref = {H_REF:g} m cố định trong khi nhiệm vụ bay "
           "100 → 200 m, 25 → 30 m/s (giới hạn chung của sim/gio.py). Chưa có gió đều, cắt gió, giật, gió phi Gauss (P4).",
           f"- Chỉ một bộ điều khiển (bộ mốc BM ωn = {WN_TH:g}); chưa so thứ hạng bộ điều khiển trên khoảng σ, L.",
           "- RMS sai số độ cao gồm cả bậc lệnh 100 → 200 m (không gió đã là "
           f"{trung_vi(kq, 'khong', 'RMS sai số độ cao (m)'):.2f} m), nên phản ánh gió kém hơn các chỉ tiêu thời gian ở giới hạn.",
           "- Các chỉ tiêu tính bởi sim/kich_ban.chi_tieu; mô phỏng dừng sớm (mất kiểm soát) thì các chỉ tiêu thời gian bị "
           "cắt ngắn theo."]

    md += ["", "## Các ca chạy", "", "| Mã | Phần | Ca | k_sigma (so với MIL nhẹ) | σu; σv; σw (m/s) | Lu; Lv; Lw (m) |",
           "|---|---|---|---|---|---|"]
    for c in ca:
        if c["ma"] == "khong":
            md.append(f"| {c['ma']} | A | không gió | 0 | – | – |")
            continue
        g = tao_gio(c, 0, 0.0)
        md.append(f"| {c['ma']} | {c['nhom']} | {c['nhan']} | {c['k']:.3f} | {ba(g.sigma, '{:.2f}')} | {ba(g.L, '{:.0f}')} |")

    A = [c for c in ca if c["nhom"] == "A"]
    raw_keys = list(kq["khong"][0].keys())
    dau = [k for k in ("mất kiểm soát (s)", "HỎNG datasheet", "cảnh báo datasheet") if k in raw_keys]
    keys = dau + [k for k in raw_keys if k not in dau]
    sw = lambda c: c["k"] * s_nhe[2]
    md += ["", "## Bảng A: quét σ (dạng MIL tại h_ref, L của MIL)", "",
           "| Chỉ tiêu | " + " | ".join(f"σw = {sw(c):.2f} ({c['nhan']})" for c in A) + " |", "|---" * (len(A) + 1) + "|"]
    md += ["| " + k + " | " + " | ".join(o_cot(kq[c["ma"]], k) for c in A) + " |" for k in keys]
    BC = [("L [134]", "B_L134"), ("L MIL", f"A_k{K_B:.4f}"), ("L [139]", "B_L139"),
          ("nguyên bộ [139]", "C_139"), (f"dạng MIL σw = {kk['k_d'] * s_nhe[2]:.2f}", f"A_k{kk['k_d']:.4f}"),
          ("nguyên bộ [134]", "C_134"), (f"dạng MIL σw = {kk['k_134'] * s_nhe[2]:.2f}", f"A_k{kk['k_134']:.4f}")]
    md += ["", "## Bảng B, C: đổi L ở σ mức vừa MIL; nguyên bộ σ, L của nguồn so với dạng MIL cùng σw", "",
           "| Chỉ tiêu | " + " | ".join(t for t, _ in BC) + " |", "|---" * (len(BC) + 1) + "|"]
    md += ["| " + k + " | " + " | ".join(o_cot(kq[m], k) for _, m in BC) + " |" for k in keys]
    open(duong_dan, "w", encoding="utf-8").write("\n".join(md) + "\n")
    return md


def ve_hinh(kq, ca, kp, kk, duong_dan):
    """Sáu chỉ tiêu của CHI_TIEU_HINH theo σw. Đường nối: quét σ, giữ dạng MIL và L của MIL. Bốn điểm rời: chỉ lấy L, hoặc lấy
    nguyên bộ σ, L của [134], [139]; màu theo nguồn, ký hiệu theo ca; hai ca cùng σ mức vừa vẽ lệch ngang ±0,07 m/s cho khỏi đè lên đường quét.
    Vạch chấm dọc: ba mức MIL."""
    plt = kieu_hinh.ap_dung()
    s_nhe = kp["mil"]["mil_nhe"][0]
    A = [c for c in ca if c["nhom"] == "A"]
    x = np.array([c["k"] * s_nhe[2] for c in A])
    moc = [(1.0, "MIL nhẹ"), (2.0, "MIL vừa"), (kk["k_t"], "MIL mạnh")]
    c134, c139 = kieu_hinh.MAU[1], kieu_hinh.MAU[2]
    diem = [("B_L134", K_B, c134, "^", "chỉ L của [134], σ mức vừa"),
            ("B_L139", K_B, c139, "v", "chỉ L của [139], σ mức vừa"),
            ("C_134", kk["k_134"], c134, "s", "nguyên bộ σ, L của [134]"),
            ("C_139", kk["k_d"], c139, "D", "nguyên bộ σ, L của [139] (100 m)")]
    kieu, thanh = dict(mfc="white", mew=0.8), dict(capsize=2, elinewidth=0.8)
    quet = dict(color=kieu_hinh.MAU[0], ls=kieu_hinh.NET[0], marker=kieu_hinh.KY_HIEU[0], **kieu)
    fig, axs = plt.subplots(2, 3, figsize=(kieu_hinh.COT2, 3.9), sharex=True)
    fig.subplots_adjust(wspace=0.34, hspace=0.2)
    for i, (ax, (khoa, ten)) in enumerate(zip(axs.flat, CHI_TIEU_HINH)):
        v = [np.array([r[khoa] for r in hop_le(kq[c["ma"]])], float) for c in A]
        tv = np.array([np.median(a) if len(a) else np.nan for a in v])
        lo = tv - np.array([a.min() if len(a) else np.nan for a in v])
        hi = np.array([a.max() if len(a) else np.nan for a in v]) - tv
        for k, _ in moc:
            ax.axvline(k * s_nhe[2], color=kieu_hinh.XAM, lw=0.6, ls=":", zorder=1)
        ok = np.isfinite(tv)
        ax.errorbar(x[ok], tv[ok], yerr=[lo[ok], hi[ok]], zorder=3, **quet, **thanh)
        for j, (m, k, mau, mk, _) in enumerate(diem):
            a = np.array([r[khoa] for r in hop_le(kq[m])], float)
            dx = (-0.07, 0.07, 0.0, 0.0)[j]                         # hai ca đầu cùng σ mức vừa nên tách ngang; hai ca sau đứng đúng σw của nguồn
            if len(a):
                ax.errorbar(k * s_nhe[2] + dx, np.median(a), yerr=[[np.median(a) - a.min()], [a.max() - np.median(a)]],
                            color=mau, ls="none", marker=mk, ms=3.6 if j < 2 else 5.4, zorder=4, **kieu, **thanh)
        ten_o, don_vi = ten[:-1].rsplit(" (", 1)                    # "ga bị nguồn cắt (s)" -> tên ô, đơn vị của trục tung
        kieu_hinh.nhan_tren(ax, f"({'abcdef'[i]}) {ten_o[0].upper() + ten_o[1:]}")
        ax.set_ylabel(f"Thời gian ({don_vi})" if don_vi == "s" else f"RMS ({don_vi})")
        ax.xaxis.grid(False)                                        # vạch dọc chỉ dành cho ba mức MIL
        cao = ax.get_ylim()[1]
        ax.set_ylim(-0.05 * cao, cao)                               # trục từ 0, chừa một ít để ký hiệu ở 0 không bị cắt
        if i < 3:                                                   # tên ba mức MIL ghi trên mép hàng ô đầu
            tren = ax.secondary_xaxis("top")
            tren.set_xticks([k * s_nhe[2] for k, _ in moc], [nhan for _, nhan in moc])
            tren.tick_params(length=0, labelsize=7)
        else:
            ax.set_xlabel(r"$\sigma_w$ (m/s)")
        kieu_hinh.dau_phay(ax.xaxis, ax.yaxis)
    axs[0, 0].set_xticks(np.arange(0.0, x[-1], 0.5))
    axs[0, 0].set_xlim(-0.12, x[-1] + 0.12)
    fig.align_ylabels(axs)
    diem_den = plt.Line2D([], [], color=kieu_hinh.DEN, ls="none", marker="o", **kieu)
    vach_den = plt.Line2D([], [], color=kieu_hinh.DEN, ls="none", marker="|", ms=8, mew=0.8)
    tay = [plt.Line2D([], [], **quet), (vach_den, diem_den)]
    tay += [plt.Line2D([], [], color=mau, ls="none", marker=mk, **kieu) for _, _, mau, mk, _ in diem]
    nhan = ["quét σ (dạng MIL, L của MIL)", f"trung vị [nhỏ nhất – lớn nhất] qua {len(kq[A[1]['ma']])} seed"]
    nhan += [d[4] for d in diem]
    kieu_hinh.khung(fig.legend(tay, nhan, ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.97)))
    kieu_hinh.luu(fig, duong_dan)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", help="tệp JSON lưu chỉ tiêu từng lần chạy (dùng lại khi chạy lại)")
    ap.add_argument("--nhanh", action="store_true", help="thử đường ống: 5 s, 1 seed, ghi vào thư mục tạm thu_gio_p2_nhanh")
    a = ap.parse_args()
    warnings.simplefilter("ignore")
    ra_nhanh = os.path.join(tempfile.gettempdir(), "thu_gio_p2_nhanh")
    seeds, tend, ra = (SEEDS[:1], 5.0, ra_nhanh) if a.nhanh else (SEEDS, TEND, os.path.join(ROOT, "results"))
    os.makedirs(ra, exist_ok=True)
    kp = khoang_p2(H_REF)
    ca, kk = danh_sach_ca(kp)
    kq = chay_tat_ca(ca, seeds, tend, a.cache)
    md = ghi_md(kq, ca, kp, kk, seeds, tend, os.path.join(ra, "gio_p2.md"))
    ve_hinh(kq, ca, kp, kk, os.path.join(ra, "gio_p2.png"))
    print("\n".join(md))
