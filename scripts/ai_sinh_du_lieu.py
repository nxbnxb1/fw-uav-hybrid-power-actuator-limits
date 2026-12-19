"""Sinh dữ liệu huấn luyện cho mô hình AI dự đoán tình huống khó khi rẽ (Issue #1 mục 6).

Mỗi mẫu là một lần mô phỏng mô hình đầy đủ bay qua một góc đường bay (sim/re_goc.py) với điều kiện lấy ngẫu nhiên:
    V      tốc độ khí            đều trên [24, 29] m/s    (dưới 24 m/s cánh lái độ cao gần giới hạn ngay khi bay bằng;
                                                           30 m/s độ cao trôi do nguồn sát trần, docs/AI_DU_DOAN.md)
    dchi   góc đổi hướng          đều trên [30, 120] độ, trái hoặc phải
    phi_eq góc nghiêng tương đương của cung bo, đều trên [10, 45] độ  (R = V² / (g tan φ_eq))
    gió    một trong MUC_GIO, seed ngẫu nhiên (mỗi mẫu một chuỗi gió riêng)
Nhãn "kho" theo sim/re_goc.py (chạm giới hạn cơ cấu chấp hành, không bám được đường bo, lệch độ cao, mất kiểm soát).
Nếu repo có sim/kiem_gioi_han.py (Issue #1 mục 1), mẫu vượt giới hạn datasheet mức "hong" cũng được ghi (cột hong) và
tính là khó.

    python scripts/ai_sinh_du_lieu.py [số mẫu]           # vòng 1; mặc định N_MAU; khoảng 25 phút trên 2 nhân
    python scripts/ai_sinh_du_lieu.py --vong2 [số mẫu]   # vòng 2; khoảng 25 phút trên 2 nhân
Vòng 1 ghi data/ai/re_goc.npz (đặc trưng, nhãn, các số đo) và data/ai/re_goc.md (tóm tắt).
Vòng 2 (docs/AI_DU_DOAN.md mục 6): cùng các điều kiện và cùng seed chuỗi gió như vòng 1, mỗi mẫu chạy thêm một lần bay
thẳng cùng chuỗi gió, cùng Tend (sim/re_goc.chay_thang) để tính nhãn TƯƠNG ĐỐI kho_rel: chỉ phần khó do rẽ gây ra
(sim/re_goc.tuong_doi). Nhãn tuyệt đối "kho" vẫn được ghi, phải trùng vòng 1. Ghi data/ai/re_goc_v2.npz, re_goc_v2.md.
"""
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from sim.gio import Gio
from sim.re_goc import chay_goc, chay_thang, tuong_doi, R_tu_phi, T_GH, E_MAX, H_MAX
from sim.tai_lap import dong_md

N_MAU = 1600
SEED_CHUNG = 2026                 # seed của bộ lấy mẫu điều kiện
MUC_GIO = ["khong", "bm_nhe", "bm_vua", "mil_nhe", "mil_vua"]
OUT = os.path.join(ROOT, "data", "ai", "re_goc.npz")
COT = ["V", "dchi", "phi_eq", "sigma_u", "sigma_w"]          # đặc trưng đưa vào mô hình
SO_DO = ["kho", "mat_kiem_soat", "t_gh_a", "t_toc_a", "t_gh_e", "e_duong", "lech_ngoai", "cat_trong", "dh", "t_ga_cat",
         "phi_max", "hong"]
SO_DO_V2 = SO_DO + ["kho_rel", "kho_thang", "t_gh_rel", "e_rel", "h_rel"]


def sigma_muc(muc):
    g = Gio(muc, Tend=1.0, dt=0.01, seed=0)
    return float(g.sigma[0]), float(g.sigma[2])


def _mot(dieu_kien, vong2=False):
    V, dchi, phi, muc, seed, trai = dieu_kien
    warnings.simplefilter("ignore")
    k = chay_goc(V, dchi, R_tu_phi(V, phi), muc, seed, trai)
    if vong2:
        k.update(tuong_doi(k, chay_thang(V, muc, seed, trai, k["L1"], k["Tend"])))
    L = k.pop("log")
    k.pop("vet")
    hong = False
    try:
        from sim.kiem_gioi_han import kiem
        hong = bool(kiem(L).hong)
    except ImportError:
        pass
    k["hong"] = hong
    k["kho"] = bool(k["kho"] or hong)
    if vong2:
        k["kho_rel"] = bool(k["kho_rel"] or hong)
        return [k[s] for s in SO_DO_V2]
    return [k[s] for s in SO_DO]


def _mot_v2(dieu_kien):
    return _mot(dieu_kien, vong2=True)


def lay_dieu_kien(n, rng):
    return [(float(rng.uniform(24, 29)), float(rng.uniform(30, 120)), float(rng.uniform(10, 45)),
             MUC_GIO[int(rng.integers(len(MUC_GIO)))], int(rng.integers(1, 10 ** 6)), bool(rng.integers(2)))
            for _ in range(n)]


def _tom_tat_v2(dk, X, Y, n):
    """Tóm tắt dữ liệu vòng 2: nhãn tuyệt đối, nhãn tương đối, và tỉ lệ khó của chính lần bay thẳng."""
    c = {t: Y[:, SO_DO_V2.index(t)].astype(bool) for t in ("kho", "kho_rel", "kho_thang")}
    md = ["# Dữ liệu rẽ góc vòng 2: nhãn tương đối (tạo bởi scripts/ai_sinh_du_lieu.py --vong2)", "",
          f"{n} mẫu, cùng điều kiện và cùng seed chuỗi gió như vòng 1 (data/ai/re_goc.md). Mỗi mẫu hai lần mô phỏng mô hình "
          "đầy đủ: bay qua góc, và bay thẳng cùng chuỗi gió, cùng Tend (sim/re_goc.chay_thang).", "",
          f"- **kho** (nhãn tuyệt đối, như vòng 1): chạm giới hạn cơ cấu chấp hành > {T_GH:g} s, lệch đường bo > {E_MAX:g} m, "
          f"lệch độ cao > {H_MAX:g} m, hoặc mất kiểm soát.",
          "- **kho_thang**: chính lần bay THẲNG đã khó theo cùng tiêu chí, trong cùng cửa sổ thời gian (khó do nhiễu loạn, "
          "không do rẽ).",
          "- **kho_rel** (nhãn tương đối, dùng cho mô hình vòng 2): cùng ngưỡng, nhưng chỉ tính phần vượt lần bay thẳng cùng "
          "lúc (sim/re_goc.tuong_doi).", ""]
    try:
        d1 = np.load(OUT)
        if len(d1["so_do"]) == n:
            trung = int(np.sum(d1["so_do"][:, 0].astype(bool) == c["kho"]))
            md += [f"- Kiểm tra tái lập: nhãn tuyệt đối trùng vòng 1 ở {trung}/{n} mẫu.", ""]
    except FileNotFoundError:
        pass
    md += [f"- Tỉ lệ: kho {c['kho'].mean() * 100:.1f} %, kho_thang {c['kho_thang'].mean() * 100:.1f} %, "
           f"kho_rel {c['kho_rel'].mean() * 100:.1f} %",
           f"- Mất kiểm soát: {int(Y[:, SO_DO_V2.index('mat_kiem_soat')].sum())}; "
           f"HỎNG theo giới hạn datasheet: {int(Y[:, SO_DO_V2.index('hong')].sum())}", "",
           "| Mức gió | Số mẫu | kho | kho_thang | kho_rel |", "|---|---|---|---|---|"]
    for m in MUC_GIO:
        s = np.array([d[3] == m for d in dk])
        md.append(f"| {m} | {s.sum()} | " + " | ".join(f"{c[t][s].mean() * 100:.0f} %" for t in ("kho", "kho_thang", "kho_rel")) + " |")
    md += ["", "| φ_eq (độ) | Số mẫu | kho | kho_rel | kho_rel khi gió vừa |", "|---|---|---|---|---|"]
    vua = np.array([d[3] in ("bm_vua", "mil_vua") for d in dk])
    for a in range(10, 45, 5):
        s = (X[:, 2] >= a) & (X[:, 2] < a + 5)
        md.append(f"| {a}–{a + 5} | {s.sum()} | {c['kho'][s].mean() * 100:.0f} % | {c['kho_rel'][s].mean() * 100:.0f} % | "
                  f"{c['kho_rel'][s & vua].mean() * 100:.0f} % ({(s & vua).sum()} mẫu) |")
    return md


if __name__ == "__main__":
    vong2 = "--vong2" in sys.argv
    so = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = int(so[0]) if so else N_MAU
    dk = lay_dieu_kien(n, np.random.default_rng(SEED_CHUNG))
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        kq = list(ex.map(_mot_v2 if vong2 else _mot, dk, chunksize=4))
    sg = {m: sigma_muc(m) for m in MUC_GIO}
    X = np.array([[V, dchi, phi, *sg[muc]] for V, dchi, phi, muc, _, _ in dk])
    Y = np.array(kq, float)
    out = OUT.replace(".npz", "_v2.npz") if vong2 else OUT
    np.savez_compressed(out, X=X, cot=np.array(COT), so_do=Y, ten_so_do=np.array(SO_DO_V2 if vong2 else SO_DO),
                        muc_gio=np.array([d[3] for d in dk]), seed=np.array([d[4] for d in dk]),
                        trai=np.array([d[5] for d in dk]))
    if vong2:
        md = _tom_tat_v2(dk, X, Y, n)
    else:
        kho = Y[:, 0].astype(bool)
        md = ["# Dữ liệu rẽ góc cho mô hình AI (tạo bởi scripts/ai_sinh_du_lieu.py)", "",
              f"{n} mẫu, mỗi mẫu một lần mô phỏng mô hình đầy đủ qua một góc (sim/re_goc.py). Nhãn khó: chạm giới hạn cơ cấu "
              f"chấp hành > {T_GH:g} s, lệch đường bo > {E_MAX:g} m, lệch độ cao > {H_MAX:g} m, hoặc mất kiểm soát.", "",
              f"- Tỉ lệ khó: {kho.mean() * 100:.1f} % ({kho.sum()}/{n})",
              f"- Mất kiểm soát: {int(Y[:, 1].sum())}; HỎNG theo giới hạn datasheet: {int(Y[:, -1].sum())}", "",
              "| Mức gió | Số mẫu | Tỉ lệ khó |", "|---|---|---|"]
        for m in MUC_GIO:
            s = np.array([d[3] == m for d in dk])
            md.append(f"| {m} | {s.sum()} | {kho[s].mean() * 100:.0f} % |")
        md += ["", "| φ_eq (độ) | Tỉ lệ khó |", "|---|---|"]
        for a in range(10, 45, 5):
            s = (X[:, 2] >= a) & (X[:, 2] < a + 5)
            md.append(f"| {a}–{a + 5} | {kho[s].mean() * 100 if s.any() else float('nan'):.0f} % ({s.sum()} mẫu) |")
    md += dong_md(seeds=[SEED_CHUNG], them=["Seed trên là seed bộ lấy mẫu điều kiện; seed chuỗi gió của từng mẫu lưu trong "
                                            + os.path.basename(out)])
    open(out.replace(".npz", ".md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))
