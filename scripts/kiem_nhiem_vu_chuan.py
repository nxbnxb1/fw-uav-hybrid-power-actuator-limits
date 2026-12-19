"""Chạy nhiệm vụ chuẩn (sim/kich_ban.py) vài lần và kiểm tra giới hạn datasheet (sim/kiem_gioi_han.py).
Các lần chạy: giá trị danh định + các đầu khoảng siêu tham số servo/ga + giới hạn dòng động cơ tùy chọn bật.
Ghi results/gioi_han.md (bảng này được chép vào cuối docs/GIOI_HAN.md).
    python scripts/kiem_nhiem_vu_chuan.py
"""
import os
import sys
import warnings
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV
from sim.kich_ban import chay
from sim.kiem_gioi_han import kiem, bao_cao

ROOT = os.path.join(os.path.dirname(__file__), "..")
LAN_CHAY = [
    ("danh định", {}, {}),
    ("servo chậm 75 độ/s, trễ 0,07 s", {"actuators.rate_max_deg_s": 75.0, "actuators.delay_servo": 0.07}, {}),
    ("servo nhanh 235 độ/s, trễ 0,03 s", {"actuators.rate_max_deg_s": 235.0, "actuators.delay_servo": 0.03}, {}),
    ("tốc độ ga 0,5 /s (ESC)", {"actuators.throttle_slew": 0.5}, {}),
    ("danh định + giới hạn dòng động cơ 85 A bật", {}, dict(gioi_han_dong=True)),
]

if __name__ == "__main__":
    warnings.simplefilter("ignore")
    out = ["# Kiểm tra giới hạn datasheet trên nhiệm vụ chuẩn (tạo bởi scripts/kiem_nhiem_vu_chuan.py)", ""]
    tom = ["| lần chạy | mất kiểm soát (s) | HỎNG | cảnh báo | i_m max (A) | Omega max (rad/s) | P_mot max (W) | "
           "i_fc max (A) | v_fc min (V) | i_b cell max/min (A) | v_b cell min/max (V) | |i_sc| max (A) | H2 (g) |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    chi_tiet = []
    for ten, ov, kw in LAN_CHAY:
        L, info = chay(HybridUAV(dt=0.01, overrides=ov, **kw))
        vp = kiem(L)
        tom.append(f"| {ten} | {info['t_hong'] if info['t_hong'] is not None else '-'} | {len(vp.hong)} | "
                   f"{len(vp.canh_bao)} | {np.nanmax(L['i_m']):.1f} | {np.nanmax(L['Omega']):.0f} | "
                   f"{np.nanmax(L['P_mot']):.0f} | {np.nanmax(L['i_fc']):.1f} | {np.nanmin(L['v_fc']):.2f} | "
                   f"{np.nanmax(L['i_b_cell']):.1f} / {np.nanmin(L['i_b_cell']):.1f} | "
                   f"{np.nanmin(L['v_b_cell']):.3f} / {np.nanmax(L['v_b_cell']):.3f} | "
                   f"{np.nanmax(np.abs(L['i_sc'])):.1f} | {L['m_h2'][-1] * 1e3:.2f} |")
        chi_tiet += [f"### {ten}", "", bao_cao(vp), ""]
        print(ten, "xong:", len(vp.hong), "hỏng,", len(vp.canh_bao), "cảnh báo")
    out += tom + ["", "Vi phạm từng lần chạy:", ""] + chi_tiet
    with open(os.path.join(ROOT, "results", "gioi_han.md"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
