"""Thí nghiệm T1: cùng bộ điều khiển mốc (BM Ch. 6, có chống bão hòa tích phân) + cùng bộ quản lý năng lượng tạm,
cùng nhiệm vụ (sim/kich_ban.py), chỉ thêm dần từng giới hạn:

    V0 lý tưởng: cánh lái không giới hạn góc, tốc độ, không trễ; ga không giới hạn tốc độ; nguồn không cắt ga
    V1 + giới hạn góc cánh lái 27,5 độ
    V2 + giới hạn tốc độ cánh lái 178 độ/s
    V3 + trễ servo 0,046 s          (= servo đầy đủ, lựa chọn B1)
    V4 + giới hạn tốc độ ga 0,3 /s  (C2)
    V5 + nguồn cắt ga khi không cấp đủ (= mô hình đầy đủ)

Mọi khác biệt giữa các cột chỉ đến từ giới hạn được thêm. Ghi results/T1.txt, results/T1.md, results/T1.png.

    python scripts/thi_nghiem_T1.py
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV
from sim.kich_ban import chay, chi_tieu

ROOT = os.path.join(os.path.dirname(__file__), "..")
VO_HAN = {"actuators.delta_max_deg": 1e3, "actuators.rate_max_deg_s": 1e6, "actuators.delay_servo": 0.0,
          "actuators.throttle_slew": 1e6}
BIEN_THE = [
    ("V0 lý tưởng", dict(VO_HAN), False),
    ("V1 +góc", {**VO_HAN, "actuators.delta_max_deg": 27.5}, False),
    ("V2 +tốc độ", {**VO_HAN, "actuators.delta_max_deg": 27.5, "actuators.rate_max_deg_s": 178.0}, False),
    ("V3 +trễ", {"actuators.throttle_slew": 1e6}, False),
    ("V4 +ga", {}, False),
    ("V5 +nguồn", {}, True),
]

if __name__ == "__main__":
    import warnings
    warnings.simplefilter("ignore")
    res, logs = [], []
    for ten, ov, nguon in BIEN_THE:
        L, info = chay(HybridUAV(dt=0.01, overrides=ov, gioi_han_nguon=nguon))
        res.append(chi_tieu(L, info))
        logs.append(L)
        print(ten, "xong")
    ten_cot = [b[0] for b in BIEN_THE]
    keys = list(res[0].keys())
    fmt = lambda v: v if isinstance(v, str) else (f"{v:.2f}" if abs(v) < 1e4 else f"{v:.3g}")
    md = ["| Chỉ tiêu | " + " | ".join(ten_cot) + " |", "|---" * (len(ten_cot) + 1) + "|"]
    md += ["| " + k + " | " + " | ".join(fmt(r[k]) for r in res) + " |" for k in keys]
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    open(os.path.join(ROOT, "results/T1.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(9, 11), sharex=True)
    for ten, L in zip(ten_cot, logs):
        ax[0].plot(L["t"], L["h"], label=ten, lw=1)
        ax[1].plot(L["t"], L["Va"], lw=1)
        ax[2].plot(L["t"], np.degrees(L["de"]), lw=1)
        ax[3].plot(L["t"], L["P_mot"], lw=1)
    ax[0].plot(logs[0]["t"], logs[0]["h_c"], "k--", lw=.7, label="lệnh")
    ax[1].plot(logs[0]["t"], logs[0]["Va_c"], "k--", lw=.7)
    ax[2].axhline(27.5, c="k", ls=":", lw=.7); ax[2].axhline(-27.5, c="k", ls=":", lw=.7)
    ax[0].set_ylabel("h [m]"); ax[1].set_ylabel("Va [m/s]"); ax[2].set_ylabel("de [độ]"); ax[3].set_ylabel("P động cơ [W]")
    ax[3].set_xlabel("t [s]"); ax[0].legend(fontsize=8, ncol=4)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "results/T1.png"), dpi=110)
