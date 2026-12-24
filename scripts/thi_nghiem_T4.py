"""BẢN NHÁP. Thí nghiệm T4: Monte Carlo ghép cặp trên các siêu tham số và gió (docs/MUC_DICH.md mục 6, Q1 và Q4).
Thư viện: sim/monte_carlo.py (lấy mẫu Sobol', chạy ghép cặp, bootstrap, IQM, xác suất cải thiện, power analysis).

Cặp so sánh (cùng bộ siêu tham số, cùng chuỗi gió trong mỗi mẫu):
    A "đủ giới hạn"          mô hình đầy đủ (= V5 của T1): góc, tốc độ cánh lái, trễ servo, tốc độ ga, nguồn cắt ga.
    B "bỏ giới hạn, giữ trễ" bỏ giới hạn góc và tốc độ cánh lái, tốc độ ga, việc nguồn cắt ga; GIỮ trễ servo và 0 ≤ ga ≤ 1.
Lý do: T4 thuộc Phần A (chạm giới hạn có gây hại không). T1 (docs/THI_NGHIEM.md) cho thấy dao động tự duy trì là do trễ,
không do giới hạn; giữ cùng trễ ở A và B thì chênh lệch A − B trong một cặp chỉ còn do việc chạm giới hạn.

Chạy (mặc định là lần chạy thử nhỏ để kiểm khung; máy yếu nên dùng nice):
    nice -n 10 python3 scripts/thi_nghiem_T4.py                       # 16 mẫu x 2 cấu hình, ghi results/T4.*
    python3 scripts/thi_nghiem_T4.py --n 128 --tien-trinh 8           # chạy lớn hơn khi có máy mạnh
    python3 scripts/thi_nghiem_T4.py --doc-csv results/T4_du_lieu.csv # chỉ tính lại thống kê và hình, không mô phỏng
Ghi results/T4.md, results/T4.png, results/T4_du_lieu.csv (dữ liệu thô, mỗi hàng một lần chạy). Kèm chẩn đoán bộ mốc
cho từng mẫu (ωn > √a_θ2 thì kp_θ đúng dấu, chỉ tính trim) và bảng so sánh riêng cho các mẫu đạt điều kiện này.
"""
import argparse
import csv
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import kieu_hinh
from sim.monte_carlo import (bien_mac_dinh, thiet_ke, CauHinh, chay_ghep_cap, so_sanh_ghep_cap, CHI_TIEU_SO_SANH,
                             NGUON_KHOANG, iqm, phan_vi, so_lan_cho_do_rong, sd_can_tren, so_lan_theo_bootstrap,
                             so_lan_phat_hien, chan_doan_bo_moc)

ROOT = os.path.join(os.path.dirname(__file__), "..")
TEN_A, TEN_B = "đủ giới hạn", "bỏ giới hạn, giữ trễ"
BO_GIOI_HAN = {"actuators.delta_max_deg": 1e3, "actuators.rate_max_deg_s": 1e6, "actuators.throttle_slew": 1e6}
CHI_TIEU_CHINH = CHI_TIEU_SO_SANH[0]          # chọn trước khi chạy: bám độ cao (hại kiểu "mất độ cao, bám kém")
MO_TA_A = ["r_sat mọi kênh (%)", "r_sat cánh lái (%)", "đoạn liên tục dài nhất ở giới hạn, mọi kênh (s)",
           "đoạn liên tục dài nhất ở giới hạn, cánh lái (s)", "thời gian ở giới hạn góc cánh lái độ cao (s)",
           "thời gian ở giới hạn tốc độ cánh lái độ cao (s)", "thời gian ở giới hạn tốc độ ga (s)",
           "thời gian ga bị cắt do nguồn (s)"]
MO_TA_B = ["thời gian nguồn không cấp đủ tải (s)", "|lệnh de| lớn nhất (độ)"]


def doc_csv(path):
    """Đọc tệp CSV kết quả thô (tương thích ngược với CSV cũ chưa có các cột kiểm tra datasheet)."""
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            row = {}
            for k, v in r.items():
                if k in ("cau_hinh", "muc_gio"):
                    row[k] = v
                elif k in ("hong", "hong_datasheet"):
                    row[k] = v == "True"
                elif k in ("so_hong_datasheet", "so_canh_bao_datasheet"):
                    row[k] = int(float(v)) if v not in ("", "nan") else 0
                else:
                    row[k] = float(v) if v not in ("", "nan") else np.nan
            row["i"], row["seed_gio"], row["seed_sobol"] = int(row["i"]), int(row["seed_gio"]), int(row["seed_sobol"])
            rows.append(row)
    return rows


def ghi_csv(path, rows):
    keys = list(rows[0].keys())
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(float(v)) if isinstance(v, float) else v) for k, v in r.items()})


def f3(x):
    if x is None:
        return "–"
    if isinstance(x, (int, np.integer)):
        return str(x) if x <= 100000 else "> 10⁵"
    if not np.isfinite(x):
        return "–"
    return f"{x:.3g}" if abs(x) >= 1e-3 or x == 0 else f"{x:.2e}"


def esc(k):
    """Thoát dấu | trong ô bảng markdown (tên chỉ tiêu "|theta| ...")."""
    return k.replace("|", "\\|")


def ci(t):
    return f"{f3(t[0])} [{f3(t[1])}; {f3(t[2])}]"


def mu2(n):
    return 1 << int(np.ceil(np.log2(max(n, 2))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=16, help="số mẫu Sobol' (nên là lũy thừa của 2); số lần chạy = 2n")
    ap.add_argument("--seed-sobol", type=int, default=0)
    ap.add_argument("--seed-gio0", type=int, default=1, help="mẫu i dùng seed gió seed_gio0 + i")
    ap.add_argument("--muc-gio", default="mil_vua", help="mức gió của sim/gio.py (chưa chốt)")
    ap.add_argument("--wn-th", type=float, default=9.0, help="ωn vòng góc chúc ngóc của bộ mốc (chưa chốt)")
    ap.add_argument("--tend", type=float, default=200.0)
    ap.add_argument("--dt", type=float, default=0.01)
    ap.add_argument("--B", type=int, default=10000, help="số lần lấy mẫu lại bootstrap ([117] dùng 10 000)")
    ap.add_argument("--do-rong", type=float, default=0.10,
                    help="nửa độ rộng CI mục tiêu, tính theo phần của IQM(A) (BẢN NHÁP, chưa có nguồn, chờ chốt)")
    ap.add_argument("--tien-trinh", type=int, default=1, help="số tiến trình chạy song song")
    ap.add_argument("--doc-csv", default=None, help="đọc dữ liệu thô đã có thay vì mô phỏng lại")
    ap.add_argument("--ra", default=os.path.join(ROOT, "results", "T4"), help="tiền tố tệp ra (.md, .png, _du_lieu.csv)")
    a = ap.parse_args()
    warnings.simplefilter("ignore")

    bien = bien_mac_dinh()
    cau_hinh = [CauHinh(TEN_A, {}, True, a.wn_th), CauHinh(TEN_B, dict(BO_GIOI_HAN), False, a.wn_th)]
    if a.doc_csv:
        rows = doc_csv(a.doc_csv)
        r0 = rows[0]                              # thiết lập của lần chạy đã lưu
        bien = [b for b in bien if b[0] in r0]    # tương thích ngược CSV cũ trước khi thêm siêu tham số mới
        a.muc_gio, a.wn_th, a.seed_sobol, a.tend, a.dt = r0["muc_gio"], r0["wn_th"], r0["seed_sobol"], r0["tend"], r0["dt"]
        a.seed_gio0 = min(r["seed_gio"] - r["i"] for r in rows)
    else:
        tk = thiet_ke(bien, a.n, a.seed_sobol, a.seed_gio0)
        rows = chay_ghep_cap(tk, cau_hinh, so_tien_trinh=a.tien_trinh, muc_gio=a.muc_gio, Tend=a.tend, dt=a.dt)
        for r in rows:
            r.update(muc_gio=a.muc_gio, wn_th=a.wn_th, seed_sobol=a.seed_sobol, tend=a.tend, dt=a.dt)
        os.makedirs(os.path.dirname(a.ra), exist_ok=True)
        ghi_csv(a.ra + "_du_lieu.csv", rows)

    # ---- sắp theo mẫu, ghép cặp
    RA = {r["i"]: r for r in rows if r["cau_hinh"] == TEN_A}
    RB = {r["i"]: r for r in rows if r["cau_hinh"] == TEN_B}
    idx = sorted(set(RA) & set(RB))
    assert all(RA[i]["seed_gio"] == RB[i]["seed_gio"] for i in idx), "mỗi cặp phải cùng seed gió"
    n = len(idx)
    col = lambda R, k, sel=None: np.array([R[i][k] for i in idx], float)[slice(None) if sel is None else sel]
    hong_a, hong_b = col(RA, "hong").astype(bool), col(RB, "hong").astype(bool)
    co_kiem_ds = all("hong_datasheet" in RA[i] for i in idx)
    hong_ds_a = np.array([bool(RA[i].get("hong_datasheet", False)) for i in idx], bool)
    hong_ds_b = np.array([bool(RB[i].get("hong_datasheet", False)) for i in idx], bool)
    so_cb_ds_a = np.array([int(RA[i].get("so_canh_bao_datasheet", 0)) for i in idx], int)
    # Quy tắc 22/12/2026: KHÔNG loại lần bay thất bại (mất kiểm soát hay HỎNG datasheet) khỏi thống kê;
    # gộp chung vào cờ `that_bai_a / that_bai_b` để tính tỉ lệ thất bại và P(A tốt hơn B) trên ĐỦ n mẫu.
    that_bai_a = hong_a | hong_ds_a
    that_bai_b = hong_b | hong_ds_b
    tat_ca = np.ones(n, bool)
    n_hong_ds_a, n_hong_ds_b = int(hong_ds_a.sum()), int(hong_ds_b.sum())
    t_chay = np.array([r["thời gian chạy (s)"] for r in rows], float)

    # Chẩn đoán bộ mốc (chỉ tính trim): ωn có lớn hơn √a_θ2 không (kp_θ đúng dấu)
    CD = {i: chan_doan_bo_moc({k: RA[i][k] for k, _, _ in bien}, a.wn_th) for i in idx}
    hop_le = np.array([CD[i]["hop_le"] for i in idx])
    hop_le_bm = hop_le
    # a_θ2 tỉ lệ 1/Jy = 1/(k_J·Jy_BM) nên ngưỡng k_J để ωn > √a_θ2 là a_θ2(k_J = 1)/ωn²
    kJ_nguong = chan_doan_bo_moc({"mass.k_J": 1.0}, a.wn_th)["can_a_th2"] ** 2 / a.wn_th ** 2
    kJ_lo, kJ_hi = next((lo, hi) for k, lo, hi in bien if k == "mass.k_J")
    K_DD = "dao động độ cao đỉnh-đỉnh, đoạn ổn định (m)"
    tv = lambda R, sel: float(np.nanmedian(col(R, K_DD, sel))) if sel.any() else np.nan
    i_min = min((i for j, i in enumerate(idx) if hop_le_bm[j]), key=lambda i: CD[i]["K_th_DC"], default=None)

    def so_sanh(sel):
        return {k: so_sanh_ghep_cap(col(RA, k, sel), col(RB, k, sel), True, that_bai_a[sel], that_bai_b[sel], B=a.B, seed=7)
                for k in CHI_TIEU_SO_SANH}

    def power(KQ):
        PW = {}
        for k, r in KQ.items():
            h = a.do_rong * abs(r["iqm_a"][0])
            sd, nn = r["sd_d"], r["n_cap_dung"]
            PW[k] = dict(h=h, sd=sd, sd_tren=sd_can_tren(sd, nn, 0.8) if nn > 2 else np.nan,
                         n_chuan=so_lan_cho_do_rong(sd, h),
                         n_than_trong=so_lan_cho_do_rong(sd_can_tren(sd, nn, 0.8), h) if nn > 2 else None,
                         n_iqm=so_lan_theo_bootstrap((r["iqm_d"][2] - r["iqm_d"][1]) / 2, nn, h),
                         n_phat_hien=so_lan_phat_hien(sd, r["tb_d"][0]))
        return PW

    def de_xuat(PW):
        p = PW[CHI_TIEU_CHINH]
        return mu2(max(v for v in (p["n_than_trong"], p["n_iqm"], 2) if v is not None))

    KQ = so_sanh(tat_ca) if n > 0 else None
    KQ_hl = so_sanh(hop_le_bm) if hop_le_bm.sum() >= 4 else None
    PW = power(KQ) if KQ else None
    PW_hl = power(KQ_hl) if KQ_hl else None

    def bang_so_sanh(KQ):
        out = ["| Chỉ tiêu | IQM A | IQM B | Phân vị A | Phân vị B | TB d = A − B | IQM d | P(A tốt hơn B) |",
               "|---|---|---|---|---|---|---|---|"]
        for k, r in KQ.items():
            pa = " / ".join(f3(v) for v in r["phan_vi_a"])
            pb = " / ".join(f3(v) for v in r["phan_vi_b"])
            out.append(f"| {esc(k)} | {ci(r['iqm_a'])} | {ci(r['iqm_b'])} | {pa} | {pb} | {ci(r['tb_d'])} | "
                       f"{ci(r['iqm_d'])} | {ci(r['p_tot_hon'])} |")
        return out

    def doc_nhanh(KQ, ten_tap):
        out = []
        for k, r in KQ.items():
            lo, hi = r["tb_d"][1], r["tb_d"][2]
            dau = ("A lớn hơn B (CI 95 % của trung bình d nằm trên 0)" if lo > 0 else
                   "A nhỏ hơn B (CI 95 % của trung bình d nằm dưới 0)" if hi < 0 else
                   "không khác rõ (CI 95 % của trung bình d chứa 0)")
            out.append(f"- {ten_tap}, {k}: {dau}; TB d = {ci(r['tb_d'])}, P(A tốt hơn B) = {ci(r['p_tot_hon'])}, "
                       f"{r['n_cap_dung']} cặp.")
        return out

    def bang_power(PW, ten_tap):
        return [f"| {ten_tap} | {esc(k)} | {f3(q['sd'])} | {f3(q['sd_tren'])} | {f3(q['h'])} | {f3(q['n_chuan'])} | "
                f"{f3(q['n_than_trong'])} | {f3(q['n_iqm'])} | {f3(q['n_phat_hien'])} |" for k, q in PW.items()]

    # ---- markdown
    md = [f"# T4: Monte Carlo ghép cặp trên siêu tham số và gió (BẢN NHÁP, tạo bởi scripts/thi_nghiem_T4.py)", "",
          "**BẢN NHÁP. Đây là lần chạy thử nhỏ để kiểm khung (lấy mẫu, ghép cặp, thống kê, power analysis), chưa phải "
          "kết quả của đề tài.** Tệp này do script tạo; muốn đổi thì sửa script rồi chạy lại "
          "(`--doc-csv` để tính lại từ dữ liệu thô mà không mô phỏng lại).", "",
          "## Mục đích", "",
          "T4 ở [docs/MUC_DICH.md](../docs/MUC_DICH.md) mục 6, Phần A, trả lời Q1 và Q4: kết luận \"chạm giới hạn cơ cấu "
          "chấp hành gây hại\" còn đứng không khi các siêu tham số chưa chắc chắn đổi trên cả khoảng của chúng và gió "
          "đổi ngẫu nhiên. Khung ([sim/monte_carlo.py](../sim/monte_carlo.py)) dùng lại được cho Phần B (bộ của nhóm so "
          "với bộ mốc): chỉ cần đổi danh sách cấu hình.", "",
          "## Thiết lập", "",
          f"- Nhiệm vụ chuẩn [sim/kich_ban.py](../sim/kich_ban.py), {a.tend:g} s, dt = {a.dt:g} s. Bộ mốc BM Ch. 6 có "
          f"chống bão hòa tích phân, ωn = {a.wn_th:g} rad/s (ωn = 15 tự dao động do trễ servo, xem "
          "[docs/THI_NGHIEM.md](../docs/THI_NGHIEM.md)). Hệ số bộ mốc tính trên chính mô hình của mẫu (sim/kich_ban.chay "
          "dựng Autopilot từ m.P), tức bộ mốc \"biết đúng\" k_J.",
          f"- Gió: Gio(\"{a.muc_gio}\", seed = s_i, V = 25 m/s, h_ref = 100 m) của [sim/gio.py](../sim/gio.py). Mức gió "
          "chưa chốt; MIL-F-8785C là phương án (b) đề xuất ở [docs/PHUONG_AN_DIEU_KHIEN.md](../docs/PHUONG_AN_DIEU_KHIEN.md) "
          "quyết định 3.",
          "- Cặp so sánh, cùng siêu tham số và cùng chuỗi gió trong mỗi mẫu:",
          f"  - **A \"{TEN_A}\"**: mô hình đầy đủ (= V5 của T1).",
          f"  - **B \"{TEN_B}\"**: bỏ giới hạn góc và tốc độ cánh lái, giới hạn tốc độ ga và việc nguồn cắt ga; giữ trễ "
          "servo và 0 ≤ ga ≤ 1. B là đối chứng không có thật (phần tải nguồn không cấp được vẫn được cấp, chỉ ghi lại).",
          "  - Lý do chọn cặp này: T4 thuộc Phần A (chạm giới hạn có gây hại không). T1 cho thấy dao động tự duy trì do "
          "trễ chứ không do giới hạn, nên giữ cùng trễ ở A và B để chênh lệch A − B chỉ do việc chạm giới hạn. Cặp "
          "ωn 9 với 15 chủ yếu đo độ bền của cách chỉnh bộ mốc theo trễ (quyết định 1), không đo hại của giới hạn.",
          f"- Lấy mẫu: dãy Sobol' xáo trộn (scipy.stats.qmc), seed {a.seed_sobol}, n = {n} mẫu; mẫu i dùng seed gió "
          f"{a.seed_gio0} + i; tổng {len(rows)} lần chạy. Sobol' vì có 6 biến ([116]: mặc định an toàn khi từ 4 biến).",
          "", "| Siêu tham số (khóa override) | Khoảng | Nguồn của khoảng |", "|---|---|---|"]
    md += [f"| `{k}` | [{lo:g}; {hi:g}] | {NGUON_KHOANG.get(k, '–')} |" for k, lo, hi in bien]
    if co_kiem_ds:
        dong_ds = (f"**Tỉ lệ thất bại toàn phần (không loại lần hỏng, n = {n}):** "
                   f"A = **{100.0 * that_bai_a.mean():.1f} %** ({int(that_bai_a.sum())}/{n}: mất KS {int(hong_a.sum())}, HỎNG datasheet {n_hong_ds_a}), "
                   f"B = **{100.0 * that_bai_b.mean():.1f} %** ({int(that_bai_b.sum())}/{n}: mất KS {int(hong_b.sum())}, HỎNG datasheet {n_hong_ds_b}); "
                   f"mẫu có cảnh báo datasheet ở A: {int((so_cb_ds_a > 0).sum())}/{n}. "
                   "Mọi lần thất bại được tính vào tỉ lệ thất bại và `P(A tốt hơn B)` (kém nhất) trên toàn bộ n mẫu.")
    else:
        dong_ds = (f"**Tỉ lệ thất bại toàn phần (CSV cũ chưa có cột datasheet, n = {n}):** "
                   f"A = {100.0 * hong_a.mean():.1f} % ({int(hong_a.sum())}/{n}), B = {100.0 * hong_b.mean():.1f} % ({int(hong_b.sum())}/{n}).")
    ghi_chu_b1 = f"toàn bộ {n} mẫu (không loại lần thất bại; d tính trên cặp cùng hoàn thành)"
    md += ["",
           "- Trễ servo bị làm tròn về bội của dt trong sim/actuators.py, nên trễ hiệu dụng chỉ nhận các giá trị "
           "0,03; 0,04; …; 0,07 s.",
           f"- Thống kê ([117], [118]): IQM (trung bình 50 % giữa) và phân vị 25/50/75 %; CI 95 % bootstrap phần trăm, "
           f"B = {a.B}, lấy mẫu lại theo cặp; chênh lệch ghép cặp d = A − B (mọi chỉ tiêu nhỏ hơn là tốt, nên d > 0 "
           "nghĩa là giới hạn làm xấu đi); P(A tốt hơn B) = tỉ lệ cặp A tốt hơn (hòa tính 1/2), P gần 0 nghĩa là giới "
           "hạn gần như luôn làm xấu đi.",
           f"- Chỉ tiêu chính (chọn trước khi chạy): {CHI_TIEU_CHINH}.", "",
           "## Kết quả chạy thử", "",
           f"Số lần mất kiểm soát (|θ| > 80°): A {int(hong_a.sum())}/{n}, B {int(hong_b.sum())}/{n}. "
           f"Thời gian một lần chạy: trung vị {np.median(t_chay):.1f} s (máy 2 lõi dùng chung, chạy với nice).", "",
           dong_ds, "",
           "### Phát hiện: bộ mốc ωn cố định sai dấu ở đầu dưới khoảng k_J", "",
           f"{int((~hop_le).sum())}/{n} mẫu có ωn = {a.wn_th:g} ≤ √a_θ2 tại trim 25 m/s, tức kp_θ = (ωn² − a_θ2)/a_θ3 "
           "sai dấu (docs/PHUONG_AN_DIEU_KHIEN.md, quyết định 1: cận dưới √a2 để kp đúng dấu). a_θ2 tỉ lệ với 1/Jy và Jy "
           f"nhân với k_J, nên với ωn = {a.wn_th:g} cố định thiết kế sai dấu khi k_J < {kJ_nguong:.3f}, tức "
           f"{100 * (kJ_nguong - kJ_lo) / (kJ_hi - kJ_lo):.0f} % khoảng k_J [{kJ_lo:g}; {kJ_hi:g}]. Trung vị dao động độ "
           f"cao đỉnh-đỉnh (đoạn ổn định, bỏ lần mất kiểm soát và HỎNG datasheet ở A): mẫu sai dấu A "
           f"{f3(tv(RA, ~hop_le & tat_ca))} m, B {f3(tv(RB, ~hop_le & tat_ca))} m; mẫu đúng dấu A "
           f"{f3(tv(RA, hop_le_bm))} m, B {f3(tv(RB, hop_le_bm))} m. Ở các mẫu sai "
           "dấu, chênh lệch A − B lẫn lỗi thiết kế bộ mốc với hại của giới hạn. Gần ranh giới K_θDC = kp_θ·a_θ3/ωn² → 0, "
           "mà hệ số vòng độ cao tỉ lệ 1/K_θDC (sim/autopilot.py, BM Eq. 6.12–6.13), nên điều kiện ωn > √a_θ2 là cần "
           "nhưng có thể chưa đủ" + (f": mẫu đúng dấu có K_θDC nhỏ nhất (mẫu {i_min}, K_θDC = {CD[i_min]['K_th_DC']:.3f}) "
                                     f"có dao động độ cao đỉnh-đỉnh A {f3(RA[i_min][K_DD])} m / B {f3(RB[i_min][K_DD])} m"
                                     if i_min is not None else "") + ". Bảng 1 dùng mọi mẫu hợp lệ về datasheet ở A; "
           "Bảng 1b chỉ dùng các mẫu hợp lệ về datasheet có ωn > √a_θ2. **Bảng 1b là chẩn đoán đặt ra sau khi xem dữ liệu, "
           "không phải phép thử đã định trước.**", "",
           f"Bảng 1. So sánh ghép cặp ({ghi_chu_b1}). Ô ghi ước lượng [CI 95 %]; phân vị ghi P25 / P50 / P75.", ""]
    if KQ:
        md += bang_so_sanh(KQ)
    else:
        md.append("Không có cặp hợp lệ nào sau khi loại các cặp HỎNG datasheet ở cấu hình A.")
    if KQ_hl:
        md += ["", f"Bảng 1b. Như Bảng 1, chỉ các mẫu hợp lệ về datasheet có ωn > √a_θ2 ({int(hop_le_bm.sum())} mẫu; chẩn đoán).", ""]
        md += bang_so_sanh(KQ_hl)
    md += ["", f"Bảng 2. Mô tả riêng từng cấu hình ({ghi_chu_b1}; IQM; phân vị P25 / P50 / P75). r_sat theo [115] Eq. 62; "
           "nhóm tách riêng cánh lái (góc, tốc độ cánh lái độ cao và liệng) với mọi kênh (thêm tốc độ ga, nguồn cắt ga). "
           "Ở B các giới hạn đã bỏ nên r_sat = 0 theo cách dựng.", "", "| Cấu hình | Chỉ tiêu | IQM | Phân vị |",
           "|---|---|---|---|"]
    for ten, R, ks in ((TEN_A, RA, MO_TA_A), (TEN_B, RB, MO_TA_B)):
        for k in ks:
            v = col(R, k, tat_ca)
            md.append(f"| {ten} | {esc(k)} | {f3(float(iqm(v)))} | {' / '.join(f3(x) for x in phan_vi(v))} |")
    md += ["", "Đọc nhanh (câu do script tạo từ số liệu):"]
    if KQ:
        md += doc_nhanh(KQ, ghi_chu_b1)
    if KQ_hl:
        md += doc_nhanh(KQ_hl, "mẫu có ωn > √a_θ2")
    md += [f"- Với n = {n} và CI bootstrap xấp xỉ, các con số trên chỉ cho biết khung chạy đúng và cỡ của hiệu ứng, "
           "chưa đủ để kết luận.", "",
           "## Số lần chạy đề xuất (power analysis)", "",
           f"Nửa độ rộng CI mục tiêu h = {a.do_rong:g} × |IQM(A)| của từng chỉ tiêu (BẢN NHÁP: mức {a.do_rong:g} chưa có "
           "nguồn, chờ chốt). Các cột n:",
           "- n chuẩn: n = ⌈(1,96·SD(d)/h)²⌉ cho CI của trung bình d, SD lấy từ thí điểm;",
           "- n thận trọng: như trên nhưng thay SD bằng cận trên 80 % của SD (khoảng χ²), vì thí điểm nhỏ;",
           "- n theo IQM: ngoại suy nửa độ rộng CI bootstrap của IQM(d) theo 1/√n;",
           "- n phát hiện: số cặp để phát hiện chênh lệch trung bình bằng đúng giá trị thí điểm, α = 0,05 hai phía, "
           "lực 0,8 (xấp xỉ chuẩn); \"> 10⁵\" khi chênh lệch thí điểm gần 0.", "",
           "| Tập mẫu | Chỉ tiêu | SD(d) | SD cận trên 80 % | h | n chuẩn | n thận trọng | n theo IQM | n phát hiện |",
           "|---|---|---|---|---|---|---|---|---|"]
    if PW:
        md += bang_power(PW, ghi_chu_b1)
    if PW_hl:
        md += bang_power(PW_hl, "ωn > √a_θ2")
    dx = []
    if PW:
        n_dx = de_xuat(PW)
        dx = [f"**Đề xuất cho chỉ tiêu chính** ({CHI_TIEU_CHINH}; lấy giá trị lớn hơn của \"n thận trọng\" và \"n theo "
              "IQM\", làm tròn lên lũy thừa của 2 cho dãy Sobol'):",
              f"- giữ nguyên thiết lập ({ghi_chu_b1}): n = {n_dx} mẫu, {2 * n_dx} lần chạy, khoảng "
              f"{2 * n_dx * np.median(t_chay) / 3600:.1f} giờ máy với một tiến trình ở tốc độ của lần chạy thử;"]
        if PW_hl:
            n_hl = de_xuat(PW_hl)
            dx.append(f"- nếu sửa bộ mốc để ωn > √a_θ2 trên cả khoảng k_J (ước lượng từ {int(hop_le_bm.sum())} mẫu hợp lệ): "
                      f"n = {n_hl} mẫu, {2 * n_hl} lần chạy, khoảng {2 * n_hl * np.median(t_chay) / 3600:.1f} giờ máy.")
    md += [""] + dx + ["- Các chỉ tiêu khác cần số lần khác (bảng trên); nhóm chốt chỉ tiêu, h và bộ mốc trước khi chạy lớn.",
                       "",
                       "## Giới hạn của bản nháp", "",
                       f"- n = {n} chỉ để kiểm khung. [118] cho thấy bootstrap đánh giá thấp độ rộng CI khi rất ít lần "
                       f"chạy; với n = {n} chưa kiểm.",
                       "- Bootstrap giả thiết các cặp độc lập, cùng phân bố; điểm Sobol' không độc lập nên CI chỉ là "
                       "xấp xỉ. Cách chặt hơn (chưa làm): lặp vài dãy Sobol' xáo trộn độc lập rồi lấy CI giữa các lần lặp.",
                       "- Một mức gió, một nhiệm vụ, một bộ mốc. Mức gió, bộ mốc (ωn) và chỉ tiêu chưa chốt. ωn chưa được "
                       "lấy mẫu (PHUONG_AN_DIEU_KHIEN.md đề xuất khoảng [8,4; 11,1], chưa chốt).",
                       "- Bộ lọc gió dùng V = 25 m/s và h_ref = 100 m cố định trong cả lần chạy (giới hạn của "
                       "sim/gio.py), trong khi nhiệm vụ lên 200 m và 30 m/s.",
                       "- B không có thật: nguồn không cấp đủ vẫn được coi là cấp. Vì vậy chênh lệch A − B gồm cả hại do "
                       "cánh lái chạm giới hạn lẫn do nguồn cắt ga; muốn tách thì thêm cấu hình (ví dụ chỉ bỏ giới hạn nguồn).",
                       "- r_sat chỉ gồm các kênh có trong log của sim/kich_ban.py (chưa có cánh lái hướng).",
                       "- Lần mất kiểm soát hoặc `hong_datasheet = True`: **không bị loại khỏi thống kê**; được tính trực tiếp "
                       "vào tỉ lệ thất bại toàn phần và tính là kém nhất trong `P(A tốt hơn B)` trên đủ n mẫu (chênh lệch d "
                       "tính trên các cặp cùng hoàn thành để không lấy số từ log bị cắt).", "",
                       "## Phụ lục: từng mẫu", "",
                       "Cột \"ωn > √a_θ2\": thiết kế vòng góc chúc ngóc của bộ mốc đúng dấu; K_θDC = 1 − a_θ2/ωn² (âm "
                       "khi sai dấu). \"hỏng t\": thời điểm mất kiểm soát (|θ| > 80°). \"HỎNG datasheet (A)\": số mục "
                       "vượt giới hạn datasheet mức HỎNG của cấu hình A (`–` nếu đọc từ CSV cũ chưa có cột này).", "",
                       "| i | seed gió | " + " | ".join(f"`{k.split('.', 1)[1]}`" for k, _, _ in bien) +
                       f" | trễ hiệu dụng (s) | √a_θ2 (rad/s) | K_θDC | ωn > √a_θ2 | {CHI_TIEU_CHINH}: A | B | d | "
                       "dao động độ cao đỉnh-đỉnh A / B (m) | hỏng t (s) | HỎNG datasheet (A) |",
                       "|---" * (len(bien) + 12) + "|"]
    for j, i in enumerate(idx):
        x, y = RA[i][CHI_TIEU_CHINH], RB[i][CHI_TIEU_CHINH]
        k_dd = K_DD
        hong = "; ".join(f"{t} {R[i]['t_hong']:.1f}" for t, R in (("A", RA), ("B", RB)) if R[i]["hong"]) or "–"
        hong_ds = ("–" if not co_kiem_ds else
                   (f"**HỎNG ({RA[i].get('so_hong_datasheet', 1)})**" if RA[i]["hong_datasheet"] else "0"))
        md.append(f"| {i} | {RA[i]['seed_gio']} | " + " | ".join(f3(RA[i][k]) for k, _, _ in bien) +
                  f" | {RA[i]['tre_hieu_dung']:.2f} | {CD[i]['can_a_th2']:.2f} | {CD[i]['K_th_DC']:.3f} | "
                  f"{'có' if hop_le[j] else '**không**'} | "
                  f"{f3(x)} | {f3(y)} | {f3(x - y)} | {f3(RA[i][k_dd])} / {f3(RB[i][k_dd])} | {hong} | {hong_ds} |")
    md += ["", f"![T4]({os.path.basename(a.ra)}.png)", ""]
    os.makedirs(os.path.dirname(a.ra) or ".", exist_ok=True)
    open(a.ra + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))

    # ---- hình: ô (a) từng cặp A, B; các ô sau là chênh lệch d = A − B kèm IQM. Nét gạch là A = B, phía trên là A kém hơn B.
    plt = kieu_hinh.ap_dung()
    fig, ax = plt.subplots(2, 3, figsize=(kieu_hinh.COT2, 4.5))
    fig.subplots_adjust(wspace=0.36, hspace=0.38)
    ax = ax.ravel()
    ten_dv = lambda k: k[:-1].rsplit(" (", 1)                     # "tên (đơn vị)" → [tên, đơn vị]
    diem = [dict(color=kieu_hinh.MAU[i], marker=kieu_hinh.KY_HIEU[i], ls="none", mfc="white", mew=0.8) for i in (0, 1)]
    bang_nhau = dict(color=kieu_hinh.DEN, lw=0.7, ls=(0, (4, 2)), zorder=1)

    xa, xb = col(RA, CHI_TIEU_CHINH), col(RB, CHI_TIEU_CHINH)
    tay = ax[0].plot(xb[hop_le], xa[hop_le], **diem[0],
                     label=rf"$\omega_n > \sqrt{{a_{{\theta 2}}}}$ ({int(hop_le.sum())} mẫu)")
    tay += ax[0].plot(xb[~hop_le], xa[~hop_le], **diem[1],
                      label=rf"$\omega_n \leq \sqrt{{a_{{\theta 2}}}}$, bộ mốc sai dấu ({int((~hop_le).sum())} mẫu)")
    if (hong_a | hong_b).any():
        m_ = hong_a | hong_b
        tay += ax[0].plot(xb[m_], xa[m_], ls="none", marker="o", ms=8.0, mfc="none", mew=0.7, color=kieu_hinh.DEN,
                          label="có lần mất kiểm soát, bỏ khỏi (b)–(f)")
    if hong_ds_a.any():
        tay += ax[0].plot(xb[hong_ds_a], xa[hong_ds_a], ls="none", marker="s", ms=9.0, mfc="none", mew=0.8,
                          color=kieu_hinh.DO_GH, label=f"HỎNG datasheet ở A ({n_hong_ds_a})")
    lo_, hi_ = min(xa.min(), xb.min()), max(xa.max(), xb.max())
    gh = (lo_ / 1.2, hi_ * 1.2)
    tay += ax[0].plot(gh, gh, **bang_nhau, label="A = B, phía trên: A kém hơn B")
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    moc = [m for m in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if gh[0] <= m <= gh[1]]
    ax[0].set_xticks(moc); ax[0].set_yticks(moc)
    ax[0].set_xlim(gh); ax[0].set_ylim(gh)
    ax[0].tick_params(which="minor", labelbottom=False, labelleft=False)
    kieu_hinh.dau_phay(ax[0].xaxis, ax[0].yaxis)
    ten, dv = ten_dv(CHI_TIEU_CHINH)
    ax[0].set_xlabel(f"B: {TEN_B} ({dv})")
    ax[0].set_ylabel(f"A: {TEN_A} ({dv})")
    kieu_hinh.nhan_tren(ax[0], f"(a) {ten}, từng cặp")

    rng = np.random.default_rng(0)
    for j, k in enumerate(CHI_TIEU_SO_SANH):
        A_ = ax[j + 1]
        if KQ:
            r = KQ[k]
            d, hl = r["d"], hop_le[r["cap_dung"]]
            jit = 2.0 * rng.uniform(-0.15, 0.15, len(d))
            A_.plot(jit[hl], d[hl], **diem[0])
            A_.plot(jit[~hl], d[~hl], **diem[1])
            for x0, rr, nen in ((1, r, kieu_hinh.DEN), (2, KQ_hl[k] if KQ_hl else None, "white")):
                if rr is None:
                    continue
                e, l, h = rr["iqm_d"]
                thanh = A_.errorbar([x0], [e], yerr=[[e - l], [h - e]], fmt="o", color=kieu_hinh.DEN, ms=4.0, capsize=2.5,
                                    lw=1.0, mfc=nen, label="IQM, khoảng tin cậy 95 %")
                if j == 0 and x0 == 1:
                    tay.append(thanh)
        A_.axhline(0, **bang_nhau)
        A_.set_xlim(-0.55, 2.5)
        A_.set_xticks([0, 1, 2], ["từng\ncặp", f"IQM,\n{len(KQ[k]['d'])} cặp" if KQ else "IQM", "IQM,\n" + r"$\omega_n > \sqrt{a_{\theta 2}}$"])
        A_.tick_params(axis="x", length=0)
        A_.xaxis.grid(False)
        kieu_hinh.dau_phay(A_.yaxis)
        ten, dv = ten_dv(k)
        ten = ten.replace(" đỉnh-đỉnh,", ",")                     # "dao động q đỉnh-đỉnh, đoạn ổn định" quá dài cho một ô
        A_.set_ylabel(rf"$d = A - B$ ({dv})")
        kieu_hinh.nhan_tren(A_, f"({'bcdef'[j]}) " + (ten[0].upper() + ten[1:]).replace("|theta|", r"$|\theta|$"))
    kieu_hinh.khung(fig.legend(handles=tay, ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.92), handlelength=1.9))
    kieu_hinh.luu(fig, a.ra + ".png")
