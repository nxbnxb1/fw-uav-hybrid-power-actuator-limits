"""So sánh có / không có mô hình AI khi rẽ, cùng kịch bản và cùng chuỗi gió (Issue #1 mục 6, ablation), vòng 1 và vòng 2.

Các cách bay qua góc trên KICH_BAN (tốc độ × góc rẽ × mức gió × seed chưa dùng khi huấn luyện). Mọi cách trong một kịch
bản gặp đúng một chuỗi gió: cùng seed, cùng điểm góc L1 và cùng thời gian mô phỏng Tend. Cần cùng Tend vì sim/gio.py sinh
kênh v, w sau kênh u từ cùng một bộ sinh số ngẫu nhiên: khác Tend thì cùng seed vẫn cho v, w khác. Bản ngày 17/12 để Tend
theo độ dài cung của từng cách nên chỉ kênh u giống nhau; bản này đã sửa (docs/AI_DU_DOAN.md mục 6).
    gap         không AI, không bo: đổi đoạn khi qua điểm góc.
    hang_so     không AI, một φ_eq cho mọi góc, chỉnh trên tập huấn luyện vòng 1 (nhãn tuyệt đối): φ_eq lớn nhất có tỉ lệ
                khó (các mẫu có φ_eq trong ±2,5°) dưới P_SAO; không φ nào đạt thì φ có tỉ lệ khó nhỏ nhất.
    ai          mô hình vòng 1 (nhãn tuyệt đối): φ_eq lớn nhất có P(khó) < P_SAO; không đạt thì φ có P nhỏ nhất.
    hang_so_v2  như hang_so nhưng chỉnh trên nhãn tương đối (luật cố định tốt nhất cho cùng mục tiêu với vòng 2).
    ai_v2       mô hình vòng 2 (nhãn tương đối): φ_eq lớn nhất có P(khó do rẽ) < P_SAO; không đạt thì giữ φ của hang_so_v2.
    ai_v2_cp    mô hình vòng 2: φ_eq nhỏ nhất hóa C_CHINH·P(khó do rẽ) + cắt góc hình học. Độ nhạy với C: C_NHAY.
Mỗi kịch bản có thêm một lần bay thẳng cùng chuỗi gió để chấm nhãn tương đối (sim/re_goc.tuong_doi).
So sánh ghép cặp (Wilcoxon, Holm; sim/so_sanh.py). Số kịch bản khó: kiểm định dấu chính xác trên các cặp bất đồng.
Ghi results/ai/so_sanh.md, results/ai/vet_bay.png.

    python scripts/ai_so_sanh.py
"""
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scipy.stats import binomtest

from scripts import kieu_hinh
from sim.ai_du_doan import MoHinh, chon_phi, chon_phi_chi_phi, P_SAO, LUOI_PHI, C_CHINH
from sim.gio import Gio
from sim.kiem_gioi_han import kiem
from sim.re_goc import chay_goc, chay_thang, tuong_doi, tend_goc, R_tu_phi
from sim.so_sanh import ghep_cap
from sim.tai_lap import dong_md

OUT = os.path.join(ROOT, "results", "ai")
MO_HINH, MO_HINH_V2 = os.path.join(OUT, "mo_hinh.json"), os.path.join(OUT, "v2", "mo_hinh.json")
DATA, DATA_V2 = os.path.join(ROOT, "data", "ai", "re_goc.npz"), os.path.join(ROOT, "data", "ai", "re_goc_v2.npz")
SEEDS = [900001, 900002]                         # chưa xuất hiện trong dữ liệu huấn luyện (seed ở đó < 10^6 ngẫu nhiên)
KICH_BAN = [(V, d, m, s, i % 2 == 0) for i, (V, d, m, s) in enumerate(
    (V, d, m, s) for V in (24.5, 26.5, 28.5) for d in (45.0, 75.0, 105.0) for m in ("khong", "bm_vua", "mil_vua")
    for s in SEEDS)]
C_NHAY = [25.0, 50.0, 200.0]                     # m: độ nhạy của ai_v2_cp với SIÊU THAM SỐ C (C_CHINH là phương án chính)
CACH = ["gap", "hang_so", "ai", "hang_so_v2", "ai_v2", "ai_v2_cp"]
TEN = {"gap": "không AI, góc gấp", "hang_so": "không AI, φ cố định (v1)", "ai": "AI vòng 1",
       "hang_so_v2": "không AI, φ cố định (v2)", "ai_v2": "AI vòng 2, ngưỡng", "ai_v2_cp": f"AI vòng 2, chi phí C = {C_CHINH:g} m"}
# Số thứ tự màu, nét, ký hiệu trong scripts/kieu_hinh.py; scripts/ai_chon_C_rieng.py dùng chung để mỗi cách bay giữ một màu.
KIEU = {"gap": 0, "hang_so_v2": 1, "ai": 2, "ai_v2": 3, "ai_v2_cp": 4, "hang_so": 5}
CHI_TIEU = {"khó do rẽ (0/1)": -1, "khó tuyệt đối (0/1)": -1,
            "chạm giới hạn cơ cấu chấp hành do rẽ (s)": -1, "lệch đường bo do rẽ (m)": -1, "chênh độ cao do rẽ (m)": -1,
            "chạm giới hạn cơ cấu chấp hành (s)": -1, "lệch đường bo lớn nhất (m)": -1, "lệch độ cao lớn nhất (m)": -1,
            "lệch ra ngoài góc lớn nhất (m)": -1, "cắt vào trong góc lớn nhất (m)": -1, "ga bị nguồn cắt (s)": -1}
NHI_PHAN = ("khó do rẽ (0/1)", "khó tuyệt đối (0/1)")
K_HONG_DS = "HỎNG datasheet (0/1)"


def phi_hang_so(data, nhan):
    """φ_eq cố định tốt nhất không cần AI, từ tập huấn luyện (cùng cách tách với scripts/ai_huan_luyen.py)."""
    from ai_huan_luyen import tach
    d = np.load(data)
    X = d["X"]
    y = d["so_do"][:, [str(t) for t in d["ten_so_do"]].index(nhan)]
    itr = tach(len(y))[0]
    ti_le = []
    for phi in LUOI_PHI:
        s = np.abs(X[itr, 2] - phi) <= 2.5
        ti_le.append(y[itr][s].mean() if s.sum() >= 10 else np.inf)
        if ti_le[-1] < P_SAO:
            return float(phi), float(ti_le[-1])
    i = int(np.argmin(ti_le))                     # không φ nào đạt: lấy φ có tỉ lệ khó nhỏ nhất
    return float(LUOI_PHI[i]), float(ti_le[i])


def ct(k, r, vp=None):
    out = {"khó do rẽ (0/1)": float(r["kho_rel"]), "khó tuyệt đối (0/1)": float(k["kho"]),
           "chạm giới hạn cơ cấu chấp hành do rẽ (s)": r["t_gh_rel"], "lệch đường bo do rẽ (m)": r["e_rel"],
           "chênh độ cao do rẽ (m)": r["h_rel"],
           "chạm giới hạn cơ cấu chấp hành (s)": k["t_gh_a"] + k["t_toc_a"] + k["t_gh_e"],
           "lệch đường bo lớn nhất (m)": k["e_duong"], "lệch độ cao lớn nhất (m)": k["dh"],
           "lệch ra ngoài góc lớn nhất (m)": k["lech_ngoai"], "cắt vào trong góc lớn nhất (m)": k["cat_trong"],
           "ga bị nguồn cắt (s)": k["t_ga_cat"]}
    if vp is not None:
        out[K_HONG_DS] = float(bool(vp.hong))
    return out


def _kich_ban(viec):
    """Mọi cách của một kịch bản: cùng L1, cùng Tend, cùng chuỗi gió; một lần bay thẳng dùng chung để chấm nhãn tương
    đối. viec = (kb, {tên cách: φ_eq hoặc None cho góc gấp}). Trả về {tên cách: (chỉ tiêu, vết bay)}."""
    (V, dchi, muc, seed, trai), phi_cach = viec
    warnings.simplefilter("ignore")
    R10 = R_tu_phi(V, LUOI_PHI[-1])
    L1 = R10 * np.tan(np.radians(dchi) / 2) + 200.0       # cùng điểm góc cho mọi cách (đủ chỗ cho cung rộng nhất)
    Tend = tend_goc(V, dchi, R10, L1)                     # cùng Tend cho mọi cách: cùng chuỗi gió cả ba kênh
    thang = chay_thang(V, muc, seed, trai, L1, Tend)
    cache = {}
    for phi in set(phi_cach.values()):
        k = chay_goc(V, dchi, 0.0 if phi is None else R_tu_phi(V, phi), muc, seed, trai, L1=L1, Tend=Tend)
        vp = kiem(k["log"])
        cache[phi] = (ct(k, tuong_doi(k, thang), vp), k["vet"])
    return {c: cache[phi] for c, phi in phi_cach.items()}


def _kiem_dinh_nhi_phan(a, b):
    n_tot, n_xau = int(np.sum((a == 1) & (b == 0))), int(np.sum((a == 0) & (b == 1)))
    p = binomtest(n_tot, n_tot + n_xau, 0.5).pvalue if n_tot + n_xau else 1.0
    return n_tot, n_xau, p


def main():
    mh, mh2 = MoHinh.doc(MO_HINH), MoHinh.doc(MO_HINH_V2)
    phi_c, ti_le_c = phi_hang_so(DATA, "kho")
    phi_c2, ti_le_c2 = phi_hang_so(DATA_V2, "kho_rel")
    chon, viec = {}, []
    for kb in KICH_BAN:
        V, dchi, muc, seed, trai = kb
        g = Gio(muc, Tend=1.0)
        su, sw = g.sigma[0], g.sigma[2]
        c = {"gap": (None, np.nan), "hang_so": (phi_c, np.nan), "ai": chon_phi(mh, V, dchi, su, sw),
             "hang_so_v2": (phi_c2, np.nan), "ai_v2": chon_phi(mh2, V, dchi, su, sw, du_phong=phi_c2),
             "ai_v2_cp": chon_phi_chi_phi(mh2, V, dchi, su, sw, C_CHINH)}
        for C in C_NHAY:
            c[f"cp{C:g}"] = chon_phi_chi_phi(mh2, V, dchi, su, sw, C)
        chon[kb] = c
        viec.append((kb, {k: v[0] for k, v in c.items()}))
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        kq = dict(zip(KICH_BAN, ex.map(_kich_ban, viec)))

    n = len(KICH_BAN)
    tat_ca = CACH + [f"cp{C:g}" for C in C_NHAY]
    bang = {c: [kq[kb][c][0] for kb in KICH_BAN] for c in tat_ca}
    khong_gio = np.array([kb[2] == "khong" for kb in KICH_BAN])
    vtv = lambda c, k: f"trung vị {np.median([chon[kb][c][0] for kb in KICH_BAN if k(kb)]):g}°"
    md = ["# Có / không có mô hình AI khi rẽ, cùng kịch bản và cùng chuỗi gió (tạo bởi scripts/ai_so_sanh.py)", "",
          f"Issue #1 mục 6, ablation vòng 1 và vòng 2. {n} kịch bản: V ∈ {{24,5; 26,5; 28,5}} m/s × Δχ ∈ {{45, 75, 105}}° × "
          f"gió {{không, BM vừa, MIL vừa}} × seed {SEEDS} (chưa dùng khi huấn luyện), rẽ trái/phải xen kẽ. Trong một kịch bản "
          "mọi cách gặp cùng một chuỗi gió (cùng seed, cùng điểm góc, cùng Tend nên giống cả ba kênh u, v, w), và có thêm "
          "một lần bay thẳng cùng chuỗi gió để chấm phần khó do rẽ gây ra (nhãn tương đối, sim/re_goc.tuong_doi).", "",
          f"- **gap**: {TEN['gap']} (đổi đoạn khi qua điểm góc).",
          f"- **hang_so**: φ_eq = {phi_c:g}° cho mọi góc, chỉnh trên nhãn tuyệt đối của tập huấn luyện "
          + (f"(tỉ lệ khó {ti_le_c * 100:.0f} % < {P_SAO:g})." if ti_le_c < P_SAO else
             f"(không φ_eq nào có tỉ lệ khó dưới {P_SAO:g}, lấy φ_eq có tỉ lệ khó nhỏ nhất, {ti_le_c * 100:.0f} %)."),
          f"- **ai**: mô hình vòng 1, φ_eq lớn nhất có P(khó) < {P_SAO:g}, không đạt thì φ có P nhỏ nhất. "
          f"Không gió: {vtv('ai', lambda kb: kb[2] == 'khong')}; gió vừa: {vtv('ai', lambda kb: kb[2] != 'khong')}.",
          f"- **hang_so_v2**: φ_eq = {phi_c2:g}° cho mọi góc, chỉnh trên nhãn tương đối của tập huấn luyện "
          + (f"(tỉ lệ khó do rẽ {ti_le_c2 * 100:.0f} % < {P_SAO:g})." if ti_le_c2 < P_SAO else
             f"(không φ_eq nào đạt dưới {P_SAO:g}, lấy φ_eq có tỉ lệ nhỏ nhất, {ti_le_c2 * 100:.0f} %)."),
          f"- **ai_v2**: mô hình vòng 2, φ_eq lớn nhất có P(khó do rẽ) < {P_SAO:g}, không đạt thì giữ {phi_c2:g}° của hang_so_v2. "
          f"Không gió: {vtv('ai_v2', lambda kb: kb[2] == 'khong')}; gió vừa: {vtv('ai_v2', lambda kb: kb[2] != 'khong')}.",
          f"- **ai_v2_cp**: mô hình vòng 2, φ_eq nhỏ nhất hóa {C_CHINH:g}·P(khó do rẽ) + cắt góc hình học [m]. "
          f"Không gió: {vtv('ai_v2_cp', lambda kb: kb[2] == 'khong')}; gió vừa: {vtv('ai_v2_cp', lambda kb: kb[2] != 'khong')}.", "",
          "Nhãn **khó do rẽ** (tương đối) dùng cùng ngưỡng với nhãn **khó tuyệt đối**, nhưng chỉ tính phần vượt lần bay thẳng "
          "cùng lúc. Khi không gió, hai nhãn trùng nhau.", "",
          "## Tổng quan (trung bình trên các kịch bản)", "",
          "| Chỉ tiêu | " + " | ".join(CACH) + " |", "|---|" + "---|" * len(CACH)]
    for k in CHI_TIEU:
        md.append(f"| {k} | " + " | ".join(f"{np.mean([r[k] for r in bang[c]]):.3g}" for c in CACH) + " |")
    md.append("| HỎNG datasheet (số kịch bản) | " + " | ".join(
        f"{int(sum(bool(r[K_HONG_DS]) for r in bang[c]))}/{n}" for c in CACH) + " |")
    dem_hong_ds = {c: int(sum(bool(r[K_HONG_DS]) for r in bang[c])) for c in tat_ca}
    tong_hong_ds = sum(dem_hong_ds.values())
    tong_lan_ds = len(tat_ca) * n
    md += ["", "## Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`)", "",
           "Kiểm tra tự động giới hạn datasheet cho từng lần bay qua góc (`chay_goc`); nếu một cách HỎNG vượt giới "
           "hạn datasheet ở kịch bản nào thì cặp đó được đánh dấu `hop_le=False` và loại khỏi kiểm định ghép cặp "
           "`ghep_cap`.", "",
           "| Cách | HỎNG datasheet / tổng kịch bản | Trạng thái |", "|---|---|---|"]
    for c in tat_ca:
        h = dem_hong_ds[c]
        tt = f"đạt (0/{n})" if h == 0 else f"**HỎNG ({h}/{n}) — loại cặp khỏi thống kê**"
        md.append(f"| {c} | {h}/{n} | {tt} |")
    md.append("")
    if tong_hong_ds == 0:
        md.append(f"Tổng số lần HỎNG vượt giới hạn datasheet trên {n} kịch bản: **0/{n}** ở mọi cách "
                  f"(tổng **0/{tong_lan_ds}** lần chạy qua {len(tat_ca)} cách).")
    else:
        md.append(f"**CẢNH BÁO — KHÔNG DÙNG LẦN HỎNG NHƯ KẾT QUẢ HỢP LỆ:** phát hiện tổng "
                  f"**{tong_hong_ds}/{tong_lan_ds}** lần chạy HỎNG vượt giới hạn datasheet; mọi cặp chứa lần HỎNG "
                  "đã bị đánh dấu `hop_le=False` và loại khỏi `ghep_cap`.")
    md += ["", "## Theo mức gió", "", "| Gió | Chỉ tiêu | " + " | ".join(CACH) + " |", "|---|---|" + "---|" * len(CACH)]
    for ten_g, s in (("không", khong_gio), ("vừa (BM, MIL)", ~khong_gio)):
        for k, f in (("số kịch bản khó do rẽ", lambda v: f"{int(np.sum(v))}/{len(v)}"),
                     ("số kịch bản khó tuyệt đối", lambda v: f"{int(np.sum(v))}/{len(v)}"),
                     ("cắt vào trong góc, trung bình (m)", lambda v: f"{np.mean(v):.0f}")):
            cot = {"số kịch bản khó do rẽ": "khó do rẽ (0/1)", "số kịch bản khó tuyệt đối": "khó tuyệt đối (0/1)",
                   "cắt vào trong góc, trung bình (m)": "cắt vào trong góc lớn nhất (m)"}[k]
            md.append(f"| {ten_g} | {k} | " + " | ".join(f(np.array([r[cot] for r in bang[c]])[s]) for c in CACH) + " |")

    def so(doi, moi, ghi_chu=""):
        hop_le = [not (bool(bang[doi][i][K_HONG_DS]) or bool(bang[moi][i][K_HONG_DS])) for i in range(n)]
        hang = ghep_cap(bang[doi], bang[moi], hop_le, huong=CHI_TIEU)
        n_hl = sum(hop_le)
        idx_hl = [i for i, h in enumerate(hop_le) if h]
        out = ["", f"## {moi} so với {doi} (ghép cặp, {moi} − {doi}){ghi_chu}", ""]
        if n_hl < n:
            out.append(f"- **CẢNH BÁO:** chỉ {n_hl}/{n} cặp hợp lệ (đã loại {n - n_hl} cặp có lần HỎNG vượt giới hạn datasheet).")
        for k in NHI_PHAN:
            a = np.array([bang[doi][i][k] for i in idx_hl]); b = np.array([bang[moi][i][k] for i in idx_hl])
            t, x, p = _kiem_dinh_nhi_phan(a, b)
            out.append(f"- {k[:-6]}: {doi} {int(a.sum())}/{n_hl}, {moi} {int(b.sum())}/{n_hl}; {moi} bỏ được ở {t} kịch bản, "
                       f"gây mới ở {x} (kiểm định dấu chính xác p = {p:.3g}).")
        out += ["", "| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |",
                "|---|---|---|---|---|"]
        out += [f"| {r['chi_tieu']} | {r['d_tv']:.3g} [{r['d_min']:.3g} – {r['d_max']:.3g}] | {r['tot']} / {r['xau']} / "
                f"{r['bang']} | {r['p_holm']:.2g} | {r['ket_luan']} |"
                for r in hang if r["chi_tieu"] in CHI_TIEU and r["chi_tieu"] not in NHI_PHAN]
        return out

    md += so("gap", "ai", " — vòng 1") + so("hang_so", "ai", " — vòng 1, ablation chính")
    md += so("hang_so_v2", "ai_v2", " — vòng 2, ablation chính") + so("hang_so_v2", "ai_v2_cp", " — vòng 2")
    md += so("hang_so", "ai_v2", " — vòng 2 so với luật cố định của vòng 1 (φ_eq lớn hơn, cắt góc ít hơn)")
    md += so("ai", "ai_v2", " — vòng 2 so với vòng 1") + so("ai", "ai_v2_cp", " — vòng 2 so với vòng 1")

    md += ["", f"## Độ nhạy của ai_v2_cp với C (SIÊU THAM SỐ; phương án chính C = {C_CHINH:g} m chọn trước khi chạy)", "",
           "| C (m) | φ_eq trung vị: không gió / gió vừa | khó do rẽ: không gió / gió vừa | cắt vào trong góc TB (m): không gió / gió vừa |",
           "|---|---|---|---|"]
    for C, c in sorted([(C_CHINH, "ai_v2_cp")] + [(C, f"cp{C:g}") for C in C_NHAY]):
        phis = np.array([chon[kb][c][0] for kb in KICH_BAN])
        kr = np.array([r["khó do rẽ (0/1)"] for r in bang[c]]); cg = np.array([r["cắt vào trong góc lớn nhất (m)"] for r in bang[c]])
        md.append(f"| {C:g} | {np.median(phis[khong_gio]):g}° / {np.median(phis[~khong_gio]):g}° | "
                  f"{int(kr[khong_gio].sum())}/{khong_gio.sum()} / {int(kr[~khong_gio].sum())}/{(~khong_gio).sum()} | "
                  f"{cg[khong_gio].mean():.0f} / {cg[~khong_gio].mean():.0f} |")

    md += ["", "## Từng kịch bản", "",
           "| V | Δχ | gió | seed | φ_eq: ai / ai_v2 / ai_v2_cp | P khó do rẽ (ai_v2_cp) | khó do rẽ: hang_so_v2 / ai / ai_v2 / ai_v2_cp "
           "| cắt vào trong (m): hang_so_v2 / ai / ai_v2 / ai_v2_cp |", "|---|---|---|---|---|---|---|---|"]
    cot4 = ("hang_so_v2", "ai", "ai_v2", "ai_v2_cp")
    for kb in KICH_BAN:
        V, dchi, muc, seed, _ = kb
        r = {c: kq[kb][c][0] for c in cot4}
        md.append(f"| {V:g} | {dchi:g} | {muc} | {seed} | {chon[kb]['ai'][0]:g} / {chon[kb]['ai_v2'][0]:g} / "
                  f"{chon[kb]['ai_v2_cp'][0]:g} | {chon[kb]['ai_v2_cp'][1]:.2f} | "
                  + " / ".join("có" if r[c]["khó do rẽ (0/1)"] else "không" for c in cot4) + " | "
                  + " / ".join(f"{r[c]['cắt vào trong góc lớn nhất (m)']:.0f}" for c in cot4) + " |")
    md += ["", "Hình vết bay: [vet_bay.png](vet_bay.png)."]
    md += dong_md(seeds=SEEDS, them=[f"Mô hình: results/ai/mo_hinh.json (vòng 1), results/ai/v2/mo_hinh.json (vòng 2); "
                                     f"P_SAO = {P_SAO:g}; C = {C_CHINH:g} m; scikit-learn ghim ở requirements.txt"])
    open(os.path.join(OUT, "so_sanh.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    # Hình vết bay: tên cách bay ở chú giải chung phía trên, φ_eq và kết quả của từng kịch bản ở chú giải trong ô.
    plt = kieu_hinh.ap_dung()
    from matplotlib.ticker import MultipleLocator
    from sim.re_goc import DuongBo
    phay = lambda x: f"{x:g}".replace(".", ",")
    ten_gio = {"khong": "không gió", "mil_vua": "gió MIL vừa"}
    fig, axs = plt.subplots(1, 2, figsize=(kieu_hinh.COT2, 2.4), sharex=True, sharey=True)
    fig.subplots_adjust(wspace=0.07)
    for ax, o, kb in zip(axs, "ab", [kb for kb in KICH_BAN if kb[0] == 26.5 and kb[1] == 105.0 and kb[3] == SEEDS[0]
                                     and kb[2] in ten_gio]):
        D = DuongBo(kb[1], 0.0, kb[4], L1=R_tu_phi(kb[0], LUOI_PHI[-1]) * np.tan(np.radians(kb[1]) / 2) + 200.0)
        duong, gia_tri, xa = [], [], 600.0
        for c in ("gap", "hang_so_v2", "ai", "ai_v2", "ai_v2_cp"):
            r, P = kq[kb][c]
            phi = chon[kb][c][0]
            duong += ax.plot(P[:, 1], P[:, 0], color=kieu_hinh.MAU[KIEU[c]], ls=kieu_hinh.NET[KIEU[c]], lw=0.9, label=TEN[c])
            gia_tri.append(("góc gấp" if phi is None else rf"$\varphi_{{\mathrm{{eq}}}}$ = {phay(phi)}°")
                           + (", khó do rẽ" if r["khó do rẽ (0/1)"] else ""))
            xa = max(xa, float(np.max((P - D.w1) @ D.q1)))
        W = np.array([D.w0, D.w1, D.w1 + xa * D.q1])            # đoạn 2 vẽ tới chỗ máy bay đi xa nhất
        ax.plot(W[:, 1], W[:, 0], color=kieu_hinh.XAM, lw=1.6, zorder=1, label="đường gấp khúc của nhiệm vụ")
        ax.set_aspect("equal", anchor="N")
        ax.xaxis.set_major_locator(MultipleLocator(250))
        ax.yaxis.set_major_locator(MultipleLocator(250))
        ax.set_xlabel("Đông (m)")
        kieu_hinh.khung(ax.legend(duong, gia_tri, loc="lower left", fontsize=7.0, handlelength=1.9))
        kieu_hinh.nhan_tren(ax, rf"({o}) $V$ = {phay(kb[0])} m/s, $\Delta\chi$ = {phay(kb[1])}°, {ten_gio[kb[2]]}")
    axs[0].set_ylabel("Bắc (m)")
    duoi, tren = axs[0].get_ylim()
    axs[0].set_ylim(duoi - 0.08 * (tren - duoi), tren)          # chừa chỗ dưới các vết bay cho chú giải trong ô
    kieu_hinh.khung(fig.legend(*axs[0].get_legend_handles_labels(), ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.955)))
    kieu_hinh.luu(fig, os.path.join(OUT, "vet_bay.png"))


if __name__ == "__main__":
    main()
