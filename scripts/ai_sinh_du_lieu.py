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

    python scripts/ai_sinh_du_lieu.py [số mẫu]       # mặc định N_MAU; khoảng 25 phút trên 2 nhân
Ghi data/ai/re_goc.npz (đặc trưng, nhãn, các số đo) và data/ai/re_goc.md (tóm tắt).
"""
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from sim.gio import Gio
from sim.re_goc import chay_goc, R_tu_phi, T_GH, E_MAX, H_MAX
from sim.tai_lap import dong_md

N_MAU = 1600
SEED_CHUNG = 2026                 # seed của bộ lấy mẫu điều kiện
MUC_GIO = ["khong", "bm_nhe", "bm_vua", "mil_nhe", "mil_vua"]
OUT = os.path.join(ROOT, "data", "ai", "re_goc.npz")
COT = ["V", "dchi", "phi_eq", "sigma_u", "sigma_w"]          # đặc trưng đưa vào mô hình
SO_DO = ["kho", "mat_kiem_soat", "t_gh_a", "t_toc_a", "t_gh_e", "e_duong", "lech_ngoai", "cat_trong", "dh", "t_ga_cat",
         "phi_max", "hong"]


def sigma_muc(muc):
    g = Gio(muc, Tend=1.0, dt=0.01, seed=0)
    return float(g.sigma[0]), float(g.sigma[2])


def _mot(dieu_kien):
    V, dchi, phi, muc, seed, trai = dieu_kien
    warnings.simplefilter("ignore")
    k = chay_goc(V, dchi, R_tu_phi(V, phi), muc, seed, trai)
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
    return [k[s] for s in SO_DO]


def lay_dieu_kien(n, rng):
    return [(float(rng.uniform(24, 29)), float(rng.uniform(30, 120)), float(rng.uniform(10, 45)),
             MUC_GIO[int(rng.integers(len(MUC_GIO)))], int(rng.integers(1, 10 ** 6)), bool(rng.integers(2)))
            for _ in range(n)]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else N_MAU
    dk = lay_dieu_kien(n, np.random.default_rng(SEED_CHUNG))
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        kq = list(ex.map(_mot, dk, chunksize=4))
    sg = {m: sigma_muc(m) for m in MUC_GIO}
    X = np.array([[V, dchi, phi, *sg[muc]] for V, dchi, phi, muc, _, _ in dk])
    Y = np.array(kq, float)
    np.savez_compressed(OUT, X=X, cot=np.array(COT), so_do=Y, ten_so_do=np.array(SO_DO),
                        muc_gio=np.array([d[3] for d in dk]), seed=np.array([d[4] for d in dk]),
                        trai=np.array([d[5] for d in dk]))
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
    md += dong_md(seeds=[SEED_CHUNG], them=["Seed trên là seed bộ lấy mẫu điều kiện; seed chuỗi gió của từng mẫu lưu trong re_goc.npz"])
    open(os.path.join(ROOT, "data", "ai", "re_goc.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))
