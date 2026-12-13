"""Dự trữ ổn định vòng góc chúc ngóc (pitch) của bộ mốc BM Ch. 6 có trễ servo, so sánh ba cách chỉnh hệ số:

    co_dinh : kp, kd tính một lần ở 25 m/s rồi giữ nguyên (BM Ch. 6)
    px4     : kp, kd tính ở 25 m/s rồi nhân (25/V)^2 theo tốc độ, như PX4/ArduPilot (bài 104, 105)
    dung    : kp, kd tính lại ở từng tốc độ cho cùng ωn (lập lịch "lý tưởng")

Vòng hở cắt tại đầu vào servo (MIL-F-9490D, bài 106: xét từng đường, các đường khác giữ danh định):
    L(s) = e^{-sτ} a3 (kp + kd s) / (s^2 + a1 s + a2),  a1, a2, a3 theo BM Eq. 5.29 tại tốc độ V.
Lưới: V ∈ {22,3; 25; 27,5; 30} m/s × τ ∈ {0,03; 0,046; 0,07} s (khoảng siêu tham số trễ).
Tiêu chí: dự trữ pha ≥ 45°, dự trữ biên độ ≥ 6 dB (bài 106, Bảng III). Ràng buộc thêm: ωn > √a2(25)
để kp đúng dấu (nếu không, hệ số tĩnh K_θDC = a3 kp / (a2 + a3 kp) âm).

    python scripts/du_tru_on_dinh.py      # ghi results/du_tru_on_dinh.md
"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV

warnings.simplefilter("ignore")
P = HybridUAV().P
V_LUOI = [22.3, 25.0, 27.5, 30.0]
TAU_LUOI = [0.03, 0.046, 0.07]
V_REF, ZETA = 25.0, 0.8


def he_so(V):
    """a1, a2, a3 của hàm truyền θ/δe theo BM Eq. 5.29."""
    qb = 0.5 * P["rho"] * V**2
    k = qb * P["c"] * P["S"] / P["Jy"]
    return -k * P["C_m_q"] * P["c"] / (2 * V), -k * P["C_m_alpha"], k * P["C_m_delta_e"]


def kp_kd(V, wn):
    a1, a2, a3 = he_so(V)
    return (wn**2 - a2) / a3, (2 * ZETA * wn - a1) / a3


def du_tru(V, kp, kd, tau):
    """Trả về (dự trữ pha độ, dự trữ biên độ dB, tần số cắt rad/s)."""
    a1, a2, a3 = he_so(V)
    w = np.logspace(-1, 3, 100000)
    s = 1j * w
    L = np.exp(-s * tau) * a3 * (kp + kd * s) / (s**2 + a1 * s + a2)
    mag, ph = np.abs(L), np.unwrap(np.angle(L))
    i = np.where(np.diff(np.sign(mag - 1)))[0]
    j = np.where(np.diff(np.sign(ph + np.pi)))[0]
    pm = np.degrees(ph[i[-1]]) + 180 if len(i) else np.nan
    gm = -20 * np.log10(mag[j[0]]) if len(j) else np.inf
    return pm, gm, (w[i[-1]] if len(i) else np.nan)


def he_so_theo_cach(cach, V, wn):
    if cach == "co_dinh":
        return kp_kd(V_REF, wn)
    if cach == "px4":
        kp, kd = kp_kd(V_REF, wn)
        f = (V_REF / V) ** 2
        return kp * f, kd * f
    return kp_kd(V, wn)


def xau_nhat(cach, wn, taus):
    r = [du_tru(V, *he_so_theo_cach(cach, V, wn), t) for V in V_LUOI for t in taus]
    return min(x[0] for x in r), min(x[1] for x in r)


def wn_toi_da(cach, taus):
    """ωn lớn nhất (> √a2(25)) đạt 45°/6 dB trên cả lưới; None nếu không có."""
    dat = lambda wn: (lambda r: r[0] >= 45 and r[1] >= 6)(xau_nhat(cach, wn, taus))
    lo, hi = np.sqrt(he_so(V_REF)[1]) + 1e-3, 20.0
    if cach == "dung":   # cần ωn > √a2(V) ở mọi V
        lo = np.sqrt(he_so(max(V_LUOI))[1]) + 1e-3
    if not dat(lo):
        return None
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if dat(m) else (lo, m)
    return lo


def k_dc(cach, V, wn):
    a1, a2, a3 = he_so(V)
    kp, _ = he_so_theo_cach(cach, V, wn)
    return a3 * kp / (a2 + a3 * kp)


def main():
    ra = ["# Dự trữ ổn định vòng góc chúc ngóc có trễ servo (tạo bởi scripts/du_tru_on_dinh.py)", ""]
    ra.append(f"√a2 tại 25 m/s = {np.sqrt(he_so(V_REF)[1]):.2f} rad/s (ωn phải lớn hơn để kp đúng dấu).")
    ra += ["", "## Dự trữ tại ωn = 9 rad/s (pha ° / biên độ dB)", ""]
    ra.append("| Cách chỉnh | " + " | ".join(f"V {V}, τ {t}" for V in V_LUOI for t in TAU_LUOI) + " |")
    ra.append("|---" * (1 + len(V_LUOI) * len(TAU_LUOI)) + "|")
    for cach in ["co_dinh", "px4", "dung"]:
        o = [du_tru(V, *he_so_theo_cach(cach, V, 9.0), t) for V in V_LUOI for t in TAU_LUOI]
        ra.append(f"| {cach} | " + " | ".join(f"{x[0]:.0f}/{x[1]:.1f}" for x in o) + " |")
    ra += ["", "## ωn lớn nhất đạt 45°/6 dB trên toàn lưới tốc độ", "",
           "| Cách chỉnh | Trễ 0,03–0,046 s | K_θDC (22,3 / 30 m/s) | Trễ 0,03–0,07 s | K_θDC (22,3 / 30 m/s) |",
           "|---|---|---|---|---|"]
    for cach in ["co_dinh", "px4", "dung"]:
        o = []
        for taus in (TAU_LUOI[:2], TAU_LUOI):
            wn = wn_toi_da(cach, taus)
            o += ["không có", "—"] if wn is None else [f"{wn:.2f}", f"{k_dc(cach, 22.3, wn):.2f} / {k_dc(cach, 30, wn):.2f}"]
        ra.append(f"| {cach} | " + " | ".join(o) + " |")
    p = os.path.join(os.path.dirname(__file__), "..", "results", "du_tru_on_dinh.md")
    open(p, "w", encoding="utf-8").write("\n".join(ra) + "\n")
    print("\n".join(ra))


if __name__ == "__main__":
    main()
