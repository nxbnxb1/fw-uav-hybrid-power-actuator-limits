"""So sánh có / không có mô hình AI khi rẽ, cùng kịch bản và cùng chuỗi gió (Issue #1 mục 6, ablation).

Ba cách bay qua góc, trên KICH_BAN (tốc độ × góc rẽ × mức gió × seed chưa dùng khi huấn luyện), mỗi kịch bản cả ba cách
gặp đúng một chuỗi gió:
    gap      không AI, không bo: bám đường gấp khúc, đổi đoạn khi qua điểm góc (như bay điểm không đoán trước).
    hang_so  không AI, cung bo với một φ_eq cố định cho mọi góc: φ_eq lớn nhất mà tỉ lệ khó trên tập huấn luyện
             (các mẫu có φ_eq trong ±2,5°) dưới P_SAO. Đây là luật tốt nhất không cần AI, chỉnh trên cùng dữ liệu.
    ai       mô hình AI chọn φ_eq riêng cho từng góc (sim/ai_du_doan.chon_phi): lớn nhất có xác suất khó < P_SAO.
So sánh ghép cặp (Wilcoxon, Holm; sim/so_sanh.py) ai với gap và ai với hang_so. Số kịch bản khó: kiểm định dấu chính xác
trên các cặp bất đồng (McNemar chính xác).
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

from sim.ai_du_doan import MoHinh, chon_phi, P_SAO, LUOI_PHI
from sim.gio import Gio
from sim.re_goc import chay_goc, R_tu_phi
from sim.so_sanh import ghep_cap
from sim.tai_lap import dong_md

MO_HINH = os.path.join(ROOT, "results", "ai", "mo_hinh.json")
DATA = os.path.join(ROOT, "data", "ai", "re_goc.npz")
OUT = os.path.join(ROOT, "results", "ai")
SEEDS = [900001, 900002]                         # chưa xuất hiện trong dữ liệu huấn luyện (seed ở đó < 10^6 ngẫu nhiên)
KICH_BAN = [(V, d, m, s, i % 2 == 0) for i, (V, d, m, s) in enumerate(
    (V, d, m, s) for V in (24.5, 26.5, 28.5) for d in (45.0, 75.0, 105.0) for m in ("khong", "bm_vua", "mil_vua")
    for s in SEEDS)]
CHI_TIEU = {"khó (0/1)": -1, "chạm giới hạn cơ cấu chấp hành (s)": -1, "lệch đường bo lớn nhất (m)": -1,
            "lệch độ cao lớn nhất (m)": -1, "lệch ra ngoài góc lớn nhất (m)": -1, "cắt vào trong góc lớn nhất (m)": -1,
            "ga bị nguồn cắt (s)": -1}


def phi_hang_so():
    """φ_eq cố định tốt nhất không cần AI, từ tập huấn luyện (cùng cách tách với scripts/ai_huan_luyen.py)."""
    from ai_huan_luyen import tach
    d = np.load(DATA)
    X, y = d["X"], d["so_do"][:, 0]
    itr = tach(len(y))[0]
    ti_le = []
    for phi in LUOI_PHI:
        s = np.abs(X[itr, 2] - phi) <= 2.5
        ti_le.append(y[itr][s].mean() if s.sum() >= 10 else np.inf)
        if ti_le[-1] < P_SAO:
            return float(phi), float(ti_le[-1])
    i = int(np.argmin(ti_le))                     # không φ nào đạt: lấy φ có tỉ lệ khó nhỏ nhất
    return float(LUOI_PHI[i]), float(ti_le[i])


def _mot(viec):
    (V, dchi, muc, seed, trai), cach, phi = viec
    warnings.simplefilter("ignore")
    R = 0.0 if cach == "gap" else R_tu_phi(V, phi)
    L1 = R_tu_phi(V, LUOI_PHI[-1]) * np.tan(np.radians(dchi) / 2) + 200.0      # cùng điểm góc cho cả ba cách
    k = chay_goc(V, dchi, R, muc, seed, trai, L1=L1)
    k.pop("log")
    return viec, k


def main():
    mh = MoHinh.doc(MO_HINH)
    phi_c, ti_le_c = phi_hang_so()
    viec = []
    chon = {}
    for kb in KICH_BAN:
        V, dchi, muc, seed, trai = kb
        g = Gio(muc, Tend=1.0)
        chon[kb] = chon_phi(mh, V, dchi, g.sigma[0], g.sigma[2])
        viec += [(kb, "gap", None), (kb, "hang_so", phi_c), (kb, "ai", chon[kb][0])]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        kq = {(v[0], v[1]): k for v, k in ex.map(_mot, viec)}

    def ct(k):
        return {"khó (0/1)": float(k["kho"]), "chạm giới hạn cơ cấu chấp hành (s)": k["t_gh_a"] + k["t_toc_a"] + k["t_gh_e"],
                "lệch đường bo lớn nhất (m)": k["e_duong"], "lệch độ cao lớn nhất (m)": k["dh"],
                "lệch ra ngoài góc lớn nhất (m)": k["lech_ngoai"], "cắt vào trong góc lớn nhất (m)": k["cat_trong"],
                "ga bị nguồn cắt (s)": k["t_ga_cat"]}

    bang = {c: [ct(kq[(kb, c)]) for kb in KICH_BAN] for c in ("gap", "hang_so", "ai")}
    n = len(KICH_BAN)
    md = ["# Có / không có mô hình AI khi rẽ, cùng kịch bản và cùng chuỗi gió (tạo bởi scripts/ai_so_sanh.py)", "",
          f"Issue #1 mục 6, ablation. {n} kịch bản: V ∈ {{24,5; 26,5; 28,5}} m/s × Δχ ∈ {{45, 75, 105}}° × gió {{không, BM vừa, MIL vừa}} "
          f"× seed {SEEDS} (chưa dùng khi huấn luyện), rẽ trái/phải xen kẽ. Mỗi kịch bản ba cách gặp cùng một chuỗi gió.", "",
          f"- **gap**: không AI, không bo (đổi đoạn khi qua điểm góc).",
          f"- **hang_so**: không AI, cung bo φ_eq = {phi_c:g}° cho mọi góc (luật cố định tốt nhất chỉnh trên tập huấn luyện: "
          + (f"tỉ lệ khó {ti_le_c * 100:.0f} % < {P_SAO:g})." if ti_le_c < P_SAO else
             f"không φ_eq nào có tỉ lệ khó dưới {P_SAO:g} vì gió vừa làm khó gần hết, nên lấy φ_eq có tỉ lệ khó nhỏ nhất, {ti_le_c * 100:.0f} %)."),
          f"- **ai**: mô hình AI chọn φ_eq cho từng góc (lớn nhất có xác suất khó < {P_SAO:g}). φ_eq được chọn: "
          f"trung vị {np.median([c[0] for c in chon.values()]):g}°, từ {min(c[0] for c in chon.values()):g} tới {max(c[0] for c in chon.values()):g}°.", "",
          "## Tổng quan (trung bình trên các kịch bản)", "",
          "| Chỉ tiêu | gap | hang_so | ai |", "|---|---|---|---|"]
    for k in CHI_TIEU:
        md.append(f"| {k} | " + " | ".join(f"{np.mean([r[k] for r in bang[c]]):.3g}" for c in ("gap", "hang_so", "ai")) + " |")
    for doi in ("gap", "hang_so"):
        hang = ghep_cap(bang[doi], bang["ai"], [True] * n, huong=CHI_TIEU)
        a = np.array([r["khó (0/1)"] for r in bang[doi]]); b = np.array([r["khó (0/1)"] for r in bang["ai"]])
        n_tot, n_xau = int(np.sum((a == 1) & (b == 0))), int(np.sum((a == 0) & (b == 1)))
        p = binomtest(n_tot, n_tot + n_xau, 0.5).pvalue if n_tot + n_xau else 1.0
        md += ["", f"## ai so với {doi} (ghép cặp, ai − {doi})", "",
               f"Số kịch bản khó: {doi} {int(a.sum())}/{n}, ai {int(b.sum())}/{n}; ai bỏ được khó ở {n_tot} kịch bản, gây khó mới ở "
               f"{n_xau} (kiểm định dấu chính xác p = {p:.3g}).", "",
               "| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | ai tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |",
               "|---|---|---|---|---|"]
        md += [f"| {r['chi_tieu']} | {r['d_tv']:.3g} [{r['d_min']:.3g} – {r['d_max']:.3g}] | {r['tot']} / {r['xau']} / {r['bang']} | "
               f"{r['p_holm']:.2g} | {r['ket_luan']} |" for r in hang if r["chi_tieu"] != "khó (0/1)"]
    md += ["", "## Từng kịch bản", "", "| V | Δχ | gió | seed | φ_eq AI chọn (P khó) | khó: gap / hang_so / ai | cắt vào trong (m): hang_so / ai |",
           "|---|---|---|---|---|---|---|"]
    for kb in KICH_BAN:
        V, dchi, muc, seed, _ = kb
        md.append(f"| {V:g} | {dchi:g} | {muc} | {seed} | {chon[kb][0]:g} ({chon[kb][1]:.2f}) | "
                  + " / ".join("có" if kq[(kb, c)]["kho"] else "không" for c in ("gap", "hang_so", "ai"))
                  + f" | {kq[(kb, 'hang_so')]['cat_trong']:.0f} / {kq[(kb, 'ai')]['cat_trong']:.0f} |")
    md += ["", "Hình vết bay: [vet_bay.png](vet_bay.png)."]
    md += dong_md(seeds=SEEDS, them=[f"Mô hình: results/ai/mo_hinh.json; P_SAO = {P_SAO:g}; scikit-learn ghim ở requirements.txt"])
    open(os.path.join(OUT, "so_sanh.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.5))
    for ax, kb in zip(axs, [kb for kb in KICH_BAN if kb[0] == 26.5 and kb[1] == 105.0 and kb[3] == SEEDS[0]
                            and kb[2] in ("khong", "mil_vua")]):
        for c, nhan in (("gap", "không AI, góc gấp"), ("hang_so", f"không AI, φ_eq = {phi_c:g}°"), ("ai", f"AI, φ_eq = {chon[kb][0]:g}°")):
            P = kq[(kb, c)]["vet"]
            ax.plot(P[:, 1], P[:, 0], lw=1.2, label=nhan + (" (khó)" if kq[(kb, c)]["kho"] else ""))
        from sim.re_goc import DuongBo
        D = DuongBo(kb[1], 0.0, kb[4], L1=R_tu_phi(kb[0], LUOI_PHI[-1]) * np.tan(np.radians(kb[1]) / 2) + 200.0)
        W = np.array([D.w0, D.w1, D.w1 + 600 * D.q1])
        ax.plot(W[:, 1], W[:, 0], "k--", lw=.8, label="đường gấp khúc của nhiệm vụ")
        ax.set_aspect("equal"); ax.set_xlabel("đông [m]"); ax.set_ylabel("bắc [m]"); ax.legend(fontsize=8)
        ax.set_title(f"V {kb[0]:g} m/s, Δχ {kb[1]:g}°, gió {kb[2]}")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "vet_bay.png"), dpi=100); plt.close(fig)


if __name__ == "__main__":
    main()
