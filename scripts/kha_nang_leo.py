"""Khả năng leo của mô hình (sim/trim.py): với mỗi tốc độ, tìm góc leo lớn nhất mà trim còn ga < 1 (V_bus 44,4 V,
không giới hạn nguồn), cùng tốc độ leo, góc chúc ngóc, công suất động cơ. Dùng để chọn tốc độ leo của lệnh dốc
(sim/kich_ban.py, TOC_DO_LEO). Ghi results/kha_nang_leo.md.

    python scripts/kha_nang_leo.py
"""
import os
import sys
import warnings
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV
from sim.trim import trim

ROOT = os.path.join(os.path.dirname(__file__), "..")
warnings.simplefilter("ignore")
P = HybridUAV(dt=0.01).P


def goc_leo_lon_nhat(Va):
    lo, hi = 0.0, np.radians(25.0)
    for _ in range(40):                                   # chia đôi: trim đạt (phần dư nhỏ) và ga chưa chạm 1
        g = 0.5 * (lo + hi)
        t = trim(P, Va, gamma=g)
        lo, hi = (g, hi) if t["residual"] < 1e-6 and t["u"][3] < 1 - 1e-6 else (lo, g)
    return lo


md = ["# Khả năng leo của mô hình (tạo bởi scripts/kha_nang_leo.py)", "",
      "Trim với ga = 1, V_bus 44,4 V, không xét giới hạn công suất nguồn hay bộ quản lý năng lượng.", "",
      "| Va (m/s) | góc leo lớn nhất (độ) | tốc độ leo lớn nhất (m/s) | góc chúc ngóc (độ) | P động cơ (W) |",
      "|---|---|---|---|---|"]
for Va in [22.0, 25.0, 28.0, 30.0]:
    g = goc_leo_lon_nhat(Va)
    t = trim(P, Va, gamma=g)
    a = t["aux"]
    md.append(f"| {Va:.0f} | {np.degrees(g):.2f} | {Va * np.sin(g):.2f} | {np.degrees(a['alpha'] + g):.2f} | "
              f"{a['V_in'] * a['i_m']:.0f} |")
md += ["", "Tốc độ leo dùng trong lệnh dốc (SIÊU THAM SỐ), trim ở 25 m/s:", "",
       "| tốc độ leo (m/s) | góc leo (độ) | ga trim | P động cơ (W) |", "|---|---|---|---|"]
for roc in [1.0, 1.5, 2.0]:
    g = np.arcsin(roc / 25.0)
    t = trim(P, 25.0, gamma=g)
    a = t["aux"]
    md.append(f"| {roc:.1f} | {np.degrees(g):.2f} | {t['u'][3]:.3f} | {a['V_in'] * a['i_m']:.0f} |")
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
open(os.path.join(ROOT, "results/kha_nang_leo.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
