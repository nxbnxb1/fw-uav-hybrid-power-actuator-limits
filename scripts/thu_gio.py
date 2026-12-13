"""Thử gió (BẢN NHÁP): nhiệm vụ chuẩn (sim/kich_ban.py) với mô hình đầy đủ (V5 của T1) dưới các mức gió của sim/gio.py.

    Mức: không gió; BM Bảng 4.1 nhẹ / vừa (LUA_CHON.md G1, G2); MIL-F-8785C nhẹ / vừa tại h_ref = 100 m (bài 113).
    Mỗi mức chạy SEEDS chuỗi gió; cùng seed thì cùng chuỗi nhiễu trắng cho mọi mức (so sánh ghép cặp).
    Bộ mốc: BM Ch. 6, ωn = 9 rad/s (THI_NGHIEM.md: dự trữ ≥ 51°/6,8 dB trong 22,3-30 m/s ở trễ 0,046 s), vì ωn = 15
    mặc định tự dao động ở 30 m/s do trễ servo, làm lẫn tác động của gió.
    Ghi results/gio.md (trung vị [nhỏ nhất – lớn nhất] qua các seed) và results/gio.png (seed đầu).

    python scripts/thu_gio.py
"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV
from sim.kich_ban import chay, chi_tieu
from sim.gio import Gio

ROOT = os.path.join(os.path.dirname(__file__), "..")
MUC = [("không gió", "khong"), ("BM nhẹ", "bm_nhe"), ("BM vừa", "bm_vua"), ("MIL nhẹ", "mil_nhe"), ("MIL vừa", "mil_vua")]
SEEDS = [1, 2, 3, 4, 5]
WN_TH, DT, TEND, H_REF = 9.0, 0.01, 200.0, 100.0

if __name__ == "__main__":
    warnings.simplefilter("ignore")
    kq, log0, sig = {}, {}, {}
    for ten, muc in MUC:
        kq[ten] = []
        for s in (SEEDS if muc != "khong" else SEEDS[:1]):
            g = Gio(muc, Tend=TEND, dt=DT, seed=s, h_ref=H_REF)
            L, info = chay(HybridUAV(dt=DT, gioi_han_nguon=True), gio=g, Tend=TEND, wn_th=WN_TH)
            kq[ten].append(chi_tieu(L, info))
            if s == SEEDS[0]:
                log0[ten] = L
                sig[ten] = (g.sigma, g.L)
        print(ten, "xong")

    def o(vals):
        if any(isinstance(v, str) for v in vals):
            mk = [v for v in vals if not isinstance(v, str)]
            return f"{len(mk)}/{len(vals)} lần" if mk else "-"
        v = np.array(vals, float)
        f = lambda x: f"{x:.2f}" if abs(x) < 1e4 else f"{x:.3g}"
        return f(np.median(v)) if len(v) == 1 or np.ptp(v) == 0 else f"{f(np.median(v))} [{f(v.min())}–{f(v.max())}]"

    ten_cot = [t for t, _ in MUC]
    keys = list(kq[ten_cot[0]][0].keys())
    md = ["# Thử gió: nhiệm vụ chuẩn, mô hình đầy đủ, bộ mốc BM ωn = 9 (tạo bởi scripts/thu_gio.py)", "",
          f"Mỗi mức có gió chạy {len(SEEDS)} chuỗi gió (seed {SEEDS[0]}–{SEEDS[-1]}); ô ghi trung vị [nhỏ nhất – lớn nhất]. "
          f"Bộ lọc Dryden dùng V = 25 m/s; mức MIL tính tại h = {H_REF:.0f} m.", "",
          "| Mức | σu, σv, σw (m/s) | Lu, Lv, Lw (m) |", "|---|---|---|"]
    md += [f"| {t} | {', '.join(f'{x:.2f}' for x in sig[t][0])} | {', '.join(f'{x:.0f}' for x in sig[t][1])} |"
           for t in ten_cot if t != "không gió"]
    md += ["", "| Chỉ tiêu | " + " | ".join(ten_cot) + " |", "|---" * (len(ten_cot) + 1) + "|"]
    md += ["| " + k + " | " + " | ".join(o([r[k] for r in kq[t]]) for t in ten_cot) + " |" for k in keys]
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    open(os.path.join(ROOT, "results/gio.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(9, 11), sharex=True)
    for ten in ["không gió", "BM vừa", "MIL vừa"]:
        L = log0[ten]
        ax[0].plot(L["t"], L["h"], label=ten, lw=1)
        ax[1].plot(L["t"], L["Va"], lw=1)
        ax[2].plot(L["t"], np.degrees(L["de"]), lw=1)
        ax[3].plot(L["t"], L["dt_app"], lw=1)
    L = log0["không gió"]
    ax[0].plot(L["t"], L["h_c"], "k--", lw=.7, label="lệnh")
    ax[1].plot(L["t"], L["Va_c"], "k--", lw=.7)
    ax[2].axhline(27.5, c="k", ls=":", lw=.7); ax[2].axhline(-27.5, c="k", ls=":", lw=.7)
    ax[0].set_ylabel("h [m]"); ax[1].set_ylabel("Va [m/s]"); ax[2].set_ylabel("de [độ]"); ax[3].set_ylabel("ga thực tế")
    ax[3].set_xlabel("t [s]"); ax[0].legend(fontsize=8, ncol=4)
    ax[0].set_title(f"Nhiệm vụ chuẩn, seed {SEEDS[0]}, bộ mốc ωn = {WN_TH:g}")
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "results/gio.png"), dpi=110)
