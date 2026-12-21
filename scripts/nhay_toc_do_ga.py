"""Phân tích vật lý hằng số thời gian cơ động cơ–cánh quạt và độ nhạy vòng kín của tốc độ ga
(hoàn thiện ô 3 Mục 2 Issue #1: tìm giới hạn vật lý của tốc độ ga thay cho tham số phần mềm PX4 0,3 /s).

Gồm hai phần:
1. Phân tích vật lý cụm động cơ AXI 5345/20 + cánh quạt APC 20x10E từ phương trình mô-men trong sim/mav.py:
   - Tính mô-men tăng tốc khả dụng ΔQ = Q_m(V_in, Ω) − Q_p(Va, Ω) khi bước ga từ trim bay bằng 25 m/s
     (δ_t ≈ 0,801) lên 1,0 và từ 0,2 lên 1,0 (kèm đối chứng tĩnh Va = 0 m/s từ 0,2 → 1,0 và 0 → 1,0).
   - Ước lượng mô-men quán tính rotor + cánh quạt J_rot bằng công thức hình học J_prop = k · m_prop · (D/2)²
     (SIÊU THAM SỐ vì datasheet AXI 5345/20 và tài liệu APC Rev 5 đã đọc không công bố J hay khối lượng cánh quạt).
   - Tính thời gian tăng tốc cơ học tuyến tính t_mech = J_rot · ΔΩ / ΔQ, tích phân chính xác phương trình vi phân
     phi tuyến J_rot · Ω̇ = Q_m − Q_p (cả không kẹp dòng lẫn kẹp dòng theo giới hạn datasheet 85 A của AXI 5345/20),
     và tìm đỉnh dòng quá độ khi kéo dốc ga tuyến tính δ̇_t = r_t.
   - So sánh 3 mốc tốc độ ga: 0,3 /s (phần mềm PX4 FW_THR_SLEW_MAX, bài 43 Phụ lục K), 0,5 /s (khuyến nghị phần
     cứng ESC JETI SPIN pro tr. PDF 26: thời gian tăng tốc ≥ 2 s cho outrunner lớn), và giới hạn cơ học rotor + cánh
     quạt → chứng minh ESC là nút cổ chai phần cứng, không phải quán tính cơ.

2. Thí nghiệm độ nhạy vòng kín trên toàn khoảng SIÊU THAM SỐ [0,3; 0,5] /s và mốc đối chứng 1,0 /s:
   - Quét actuators.throttle_slew ∈ [0,3; 0,35; 0,4; 0,45; 0,5; 1,0] /s trên nhiệm vụ chuẩn lệnh dốc (lenh_doc,
     200 s, dt = 0,01 s, bộ mốc BM ω_n = 9 rad/s, mô hình đầy đủ HybridUAV(gioi_han_nguon=True)).
   - Chạy không gió + 5 chuỗi gió Dryden mức mil_vua (SEEDS = [1, 2, 3, 4, 5], ghép cặp cùng seed).
   - Kiểm tra mọi lần chạy bằng sim.kiem_gioi_han.kiem(L) để đánh giá dòng động cơ i_m, công suất P_mot, vòng quay
     Omega, dòng/điện áp FC, ắc quy, siêu tụ và lượng H2 so với giới hạn datasheet (config/gioi_han.toml).

Ghi: results/toc_do_ga.md (kèm khối tái lập sim.tai_lap.dong_md) và results/toc_do_ga.png.

Chạy:
    python scripts/nhay_toc_do_ga.py            # chạy đủ (36 lần mô phỏng, mặc định 2 tiến trình)
    python scripts/nhay_toc_do_ga.py --jobs 1   # chạy tuần tự
"""
import argparse
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import brentq

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from sim.gio import Gio
from sim.kich_ban import TOC_DO_LEO, chay, chi_tieu, lenh_doc
from sim.kiem_gioi_han import kiem
from sim.mav import propulsion
from sim.model import HybridUAV
from sim.tai_lap import dong_md

# ---------------- Tham số thí nghiệm ----------------
SLEW_RATES = [0.3, 0.35, 0.4, 0.45, 0.5, 1.0]
SEEDS = [1, 2, 3, 4, 5]
MUC_GIO = "mil_vua"
WN_TH = 9.0          # rad/s, bộ mốc hiện hành của repo (docs/THI_NGHIEM.md; ω_n = 15 tự dao động do trễ servo)
DT = 0.01            # s
TEND = 200.0         # s
VA_TRIM = 25.0       # m/s
H0 = 100.0           # m
H_REF_GIO = 100.0    # m

# Giới hạn datasheet từ config/gioi_han.toml & docs/GIOI_HAN.md
I_M_MAX_AXI = 85.0   # A, AXI 5345/20: Current capacity 85 A/60 s (hỏng)
I_M_EFF_AXI = 63.0   # A, đầu trên dải hiệu suất tối đa 25–63 A (cảnh báo > 60 s)
SLEW_PX4 = 0.3       # 1/s, tham số phần mềm PX4 FW_THR_SLEW_MAX (bài 43 Phụ lục K tr. in 226)
SLEW_ESC = 0.5       # 1/s, khuyến nghị ESC JETI SPIN pro tr. PDF 26 (Acceleration ≥ 2 s cho outrunner lớn)

# SIÊU THAM SỐ mô-men quán tính rotor + cánh quạt J_rot [kg·m²]:
# Datasheet AXI 5345/20 và tài liệu APC Rev 5 đã đọc trong repo không công bố J hay khối lượng cánh quạt.
# Khảo sát dải rộng từ 1e-4 kg·m² (cận dưới tham khảo) qua dải hình học 20x10E [5e-4, 2.6e-3] đến 3.5e-3 kg·m².
J_MOC = [1.0e-4, 5.0e-4, 1.0e-3, 2.6e-3, 3.5e-3]
J_LUOI_VE = np.geomspace(1.0e-4, 3.5e-3, 45)
M_PROP_KHOANG = (0.120, 0.160)   # kg, SIÊU THAM SỐ ước lượng khối lượng cánh quạt điện 20x10E (120–160 g)


# =================================================================================================
# PHẦN 1: PHÂN TÍCH VẬT LÝ HẰNG SỐ THỜI GIAN CƠ ĐỘNG CƠ – CÁNH QUẠT
# =================================================================================================
def mo_men_dong_co(P, V_in, Om, i_m_cap=None):
    """Mô-men điện từ động cơ Q_m [N·m] và dòng điện i_m [A] theo BM Eq. 4.19 (sim/mav.py)."""
    i_m_raw = (V_in - P["K_V"] * Om) / P["R_motor"]
    i_m = min(i_m_raw, i_m_cap) if i_m_cap is not None else i_m_raw
    Q_m = P["K_Q"] * (i_m - P["i0"])
    return float(Q_m), float(i_m), float(i_m_raw)


def mo_men_canh_quat(P, Va, Om):
    """Mô-men cản khí động cánh quạt Q_p [N·m] theo BM Eq. 4.20 (sim/mav.py)."""
    rho, D = P["rho"], P["D_prop"]
    return float(
        (rho * D ** 5 * P["C_Q0"] / (4.0 * np.pi ** 2)) * Om ** 2
        + (rho * D ** 4 * P["C_Q1"] * Va / (2.0 * np.pi)) * Om
        + rho * D ** 3 * P["C_Q2"] * Va ** 2
    )


def giam_chan_quay(P, Va, Om):
    """Hệ số giảm chấn tuyến tính hóa λ = ∂(Q_p − Q_m)/∂Ω [N·m·s/rad] gồm phần điện từ và khí động."""
    rho, D = P["rho"], P["D_prop"]
    lam_em = P["K_Q"] * P["K_V"] / P["R_motor"]
    lam_aero = 2.0 * (rho * D ** 5 * P["C_Q0"] / (4.0 * np.pi ** 2)) * Om + (
        rho * D ** 4 * P["C_Q1"] * Va / (2.0 * np.pi)
    )
    return float(lam_em + lam_aero), float(lam_em), float(lam_aero)


def bang_hinh_hoc_J(D_prop):
    """Ước lượng J_prop = k · m_prop · (D/2)² cho các giả thiết phân bố khối lượng dọc bán kính cánh quạt.
    Cả m_prop và hệ số hình dạng k đều là SIÊU THAM SỐ (không có trong datasheet AXI/APC đã đọc)."""
    R = D_prop / 2.0
    dang = [
        ("Cánh điện mỏng tập trung ở moay-ơ (~35 % moay-ơ + 65 % lá thuôn bậc hai)", 0.065),
        ("Lá thuôn bậc hai λ(r) ∝ (1 − r/R)² (bề rộng và bề dày cùng thuôn)", 1.0 / 10.0),
        ("Lá thuôn tuyến tính λ(r) ∝ (1 − r/R)", 1.0 / 6.0),
        ("Thanh mảnh đồng nhất J = m·D²/12 (cận trên hình học bảo thủ)", 1.0 / 3.0),
    ]
    ket_qua = []
    for mo_ta, k in dang:
        j_lo = k * M_PROP_KHOANG[0] * R ** 2
        j_hi = k * M_PROP_KHOANG[1] * R ** 2
        ket_qua.append(dict(mo_ta=mo_ta, k=k, j_120g=j_lo, j_160g=j_hi))
    return ket_qua


def tich_phan_buoc_ga(P, Va, V_bus, d0, d1, J_rot, i_m_cap=None, luu_quy_dao=False):
    """Tích phân RK4 phương trình động lực học trục quay J_rot · Ω̇ = Q_m(V_in1, Ω) − Q_p(Va, Ω)
    khi áp bước ga d0 → d1. Nếu i_m_cap != None thì kẹp dòng động cơ i_m ≤ i_m_cap (mô phỏng bảo vệ dòng)."""
    _, Q0_eq, Om0_eq, i0_eq, _ = propulsion(P, Va, d0, V_bus)
    _, Q1_eq, Om1_eq, i1_eq, Vin1 = propulsion(P, Va, d1, V_bus)
    Om0 = max(float(Om0_eq), 0.0) if (Va == 0.0 and d0 == 0.0) else float(Om0_eq)
    Om1 = float(Om1_eq)
    dOm = Om1 - Om0

    Qm0, im0_cap, im0_raw = mo_men_dong_co(P, Vin1, Om0, i_m_cap=i_m_cap)
    Qp0 = mo_men_canh_quat(P, Va, Om0)
    dQ0 = Qm0 - Qp0
    t_lin = J_rot * dOm / dQ0 if dQ0 > 0 else np.nan

    def f_om(om):
        qm, _, _ = mo_men_dong_co(P, Vin1, om, i_m_cap=i_m_cap)
        return (qm - mo_men_canh_quat(P, Va, om)) / J_rot

    # Bước tích phân đủ nhỏ so với hằng số thời gian nhỏ nhất
    lam1, _, _ = giam_chan_quay(P, Va, Om1)
    tau_est = max(J_rot / lam1, 1e-4)
    h = min(1e-4, tau_est / 60.0)
    t_max = max(5.0, 20.0 * max(t_lin if np.isfinite(t_lin) else tau_est, tau_est))

    om = Om0
    t = 0.0
    m63, m90, m95 = Om0 + 0.63212 * dOm, Om0 + 0.90 * dOm, Om0 + 0.95 * dOm
    t63 = t90 = t95 = None
    im_peak = im0_cap
    ts, oms, ims = ([0.0], [om], [im0_cap]) if luu_quy_dao else (None, None, None)
    buoc_luu = max(1, int(round(0.002 / h)))
    step_i = 0

    while t < t_max and (t95 is None or (luu_quy_dao and t < 2.9)):
        k1 = f_om(om)
        k2 = f_om(om + 0.5 * h * k1)
        k3 = f_om(om + 0.5 * h * k2)
        k4 = f_om(om + h * k3)
        om_next = om + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t_next = t + h
        if t63 is None and om_next >= m63:
            frac = (m63 - om) / max(om_next - om, 1e-15)
            t63 = t + frac * h
        if t90 is None and om_next >= m90:
            frac = (m90 - om) / max(om_next - om, 1e-15)
            t90 = t + frac * h
        if t95 is None and om_next >= m95:
            frac = (m95 - om) / max(om_next - om, 1e-15)
            t95 = t + frac * h
        om, t = om_next, t_next
        _, im_now, _ = mo_men_dong_co(P, Vin1, om, i_m_cap=i_m_cap)
        if im_now > im_peak:
            im_peak = im_now
        step_i += 1
        if luu_quy_dao and step_i % buoc_luu == 0:
            ts.append(t)
            oms.append(om)
            ims.append(im_now)

    ddt = d1 - d0
    return dict(
        Om0=Om0, Om1=Om1, dOm=dOm, i0_eq=float(i0_eq), i1_eq=float(i1_eq),
        Qp0=Qp0, Qp1=float(Q1_eq), Qm0=Qm0, dQ0=dQ0,
        im0_raw=im0_raw, im0_cap=im0_cap, im_peak=float(im_peak),
        t_lin=float(t_lin), t63=float(t63), t90=float(t90), t95=float(t95),
        slew_eq_95=float(ddt / t95), slew_eq_63=float(ddt / t63),
        t_arr=np.array(ts) if luu_quy_dao else None,
        om_arr=np.array(oms) if luu_quy_dao else None,
        im_arr=np.array(ims) if luu_quy_dao else None,
    )


def tich_phan_doc_ga(P, Va, V_bus, d0, d1, rate, J_rot, luu_quy_dao=False):
    """Tích phân RK4 động lực học trục quay khi đưa dốc ga tuyến tính δ_t(t) = min(d1, d0 + rate·t)
    (không kẹp dòng nhân tạo, để đo đỉnh dòng quá độ quán tính i_m_peak)."""
    _, _, Om0_eq, _, _ = propulsion(P, Va, d0, V_bus)
    _, _, Om1_eq, i1_eq, _ = propulsion(P, Va, d1, V_bus)
    Om0 = max(float(Om0_eq), 0.0) if (Va == 0.0 and d0 == 0.0) else float(Om0_eq)
    Om1 = float(Om1_eq)
    dOm = Om1 - Om0
    t_ramp = (d1 - d0) / rate
    lam1, _, _ = giam_chan_quay(P, Va, Om1)
    tau_est = max(J_rot / lam1, 1e-4)
    h = min(2e-4, tau_est / 30.0, t_ramp / 200.0)
    t_end = t_ramp + max(0.15, 6.0 * tau_est)
    if luu_quy_dao:
        t_end = max(t_end, 2.9)

    def vin_at(tt):
        return V_bus * min(d1, d0 + rate * tt)

    def f_om(tt, om):
        qm, _, _ = mo_men_dong_co(P, vin_at(tt), om)
        return (qm - mo_men_canh_quat(P, Va, om)) / J_rot

    om = Om0
    t = 0.0
    im_peak = -1e9
    m95 = Om0 + 0.95 * dOm
    t95 = None
    ts, oms, ims = ([0.0], [om], [mo_men_dong_co(P, vin_at(0.0), om)[1]]) if luu_quy_dao else (None, None, None)
    buoc_luu = max(1, int(round(0.005 / h)))
    step_i = 0

    while t < t_end:
        k1 = f_om(t, om)
        k2 = f_om(t + 0.5 * h, om + 0.5 * h * k1)
        k3 = f_om(t + 0.5 * h, om + 0.5 * h * k2)
        k4 = f_om(t + h, om + h * k3)
        om_next = om + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t_next = t + h
        if t95 is None and om_next >= m95:
            frac = (m95 - om) / max(om_next - om, 1e-15)
            t95 = t + frac * h
        om, t = om_next, t_next
        _, im_now, _ = mo_men_dong_co(P, vin_at(t), om)
        if im_now > im_peak:
            im_peak = im_now
        step_i += 1
        if luu_quy_dao and step_i % buoc_luu == 0:
            ts.append(t)
            oms.append(om)
            ims.append(im_now)

    return dict(
        rate=float(rate), J_rot=float(J_rot), t_ramp=float(t_ramp), t95=float(t95) if t95 else np.nan,
        i1_eq=float(i1_eq), im_peak=float(im_peak), d_im_dyn=float(im_peak - float(i1_eq)),
        t_arr=np.array(ts) if luu_quy_dao else None,
        om_arr=np.array(oms) if luu_quy_dao else None,
        im_arr=np.array(ims) if luu_quy_dao else None,
    )


def tim_toc_do_ga_cham_dong(P, Va, V_bus, d0, d1, J_rot, i_limit):
    """Tìm tốc độ dốc ga r_t [1/s] lớn nhất sao cho đỉnh dòng quá độ quán tính i_m_peak ≤ i_limit."""
    def g(r):
        return tich_phan_doc_ga(P, Va, V_bus, d0, d1, r, J_rot)["im_peak"] - i_limit

    if g(0.05) >= 0.0:
        return 0.0
    hi = 5.0
    while g(hi) < 0.0 and hi < 200.0:
        hi *= 2.0
    if g(hi) < 0.0:
        return float(hi)
    return float(brentq(g, 0.05, hi, xtol=1e-3))


def phan_tich_vat_ly():
    """Thực hiện trọn bộ tính toán Phần 1."""
    m = HybridUAV(dt=DT)
    t0 = m.reset(Va=VA_TRIM, h=H0)
    P = m.P
    V_bus = m.bus["V_bus"]
    dt_trim = float(t0["u"][3])

    _, Q1, Om1, i1, _ = propulsion(P, VA_TRIM, 1.0, V_bus)
    lam1, lam_em, lam_aero = giam_chan_quay(P, VA_TRIM, Om1)

    hinh_hoc = bang_hinh_hoc_J(P["D_prop"])

    # Các kịch bản bước ga
    kich_ban_buoc = [
        ("trim_25", f"Trim {VA_TRIM:g} m/s (δ_t = {so(dt_trim, 3)}) → 1,0", VA_TRIM, dt_trim, 1.0),
        ("thap_25", f"Ga thấp 0,2 → 1,0 (V_a = {VA_TRIM:g} m/s)", VA_TRIM, 0.2, 1.0),
        ("thap_0", "Ga thấp 0,2 → 1,0 (tĩnh, V_a = 0 m/s)", 0.0, 0.2, 1.0),
        ("toan_0", "Toàn hành trình 0,0 → 1,0 (tĩnh, V_a = 0 m/s)", 0.0, 0.0, 1.0),
    ]

    buoc_kq = {}
    for ma, ten, va, d0, d1 in kich_ban_buoc:
        kq_j = {}
        for J in J_MOC:
            unlim = tich_phan_buoc_ga(P, va, V_bus, d0, d1, J, i_m_cap=None)
            cap85 = tich_phan_buoc_ga(P, va, V_bus, d0, d1, J, i_m_cap=I_M_MAX_AXI)
            cap63 = tich_phan_buoc_ga(P, va, V_bus, d0, d1, J, i_m_cap=I_M_EFF_AXI)
            kq_j[J] = dict(unlim=unlim, cap85=cap85, cap63=cap63)
        buoc_kq[ma] = dict(ten=ten, Va=va, d0=d0, d1=d1, theo_J=kq_j)

    # Đường cong tốc độ ga cơ học tương đương theo J_LUOI_VE (cho hình (a))
    luoi_slew_85 = {}
    for ma, _, va, d0, d1 in kich_ban_buoc:
        luoi_slew_85[ma] = np.array([
            tich_phan_buoc_ga(P, va, V_bus, d0, d1, float(J), i_m_cap=I_M_MAX_AXI)["slew_eq_95"]
            for J in J_LUOI_VE
        ])

    # Quét đỉnh dòng quá độ theo tốc độ dốc ga r_t cho bước 0,2 → 1,0 (Va = 25 m/s) và trim → 1,0
    rates_doc_bang = [0.3, 0.5, 1.0, 2.0, 3.0, 5.0]
    rates_doc_ve = np.linspace(0.2, 5.0, 35)
    doc_bang = {}
    doc_ve = {}
    r_max_85 = {}
    r_max_63 = {}
    for J in J_MOC:
        doc_bang[J] = {
            r: tich_phan_doc_ga(P, VA_TRIM, V_bus, 0.2, 1.0, r, J)
            for r in rates_doc_bang
        }
        doc_ve[J] = np.array([
            tich_phan_doc_ga(P, VA_TRIM, V_bus, 0.2, 1.0, float(r), J)["im_peak"]
            for r in rates_doc_ve
        ])
        r_max_85[J] = tim_toc_do_ga_cham_dong(P, VA_TRIM, V_bus, 0.2, 1.0, J, I_M_MAX_AXI)
        r_max_63[J] = tim_toc_do_ga_cham_dong(P, VA_TRIM, V_bus, 0.2, 1.0, J, I_M_EFF_AXI)

    # Quỹ đạo Ω(t) minh họa cho hình (c): bước 0,2 → 1,0 ở Va = 25 m/s, J = 1e-3 kg·m²
    J_vd = 1.0e-3
    quy_dao_vd = {
        "cap85": tich_phan_buoc_ga(P, VA_TRIM, V_bus, 0.2, 1.0, J_vd, i_m_cap=I_M_MAX_AXI, luu_quy_dao=True),
        "r1.0": tich_phan_doc_ga(P, VA_TRIM, V_bus, 0.2, 1.0, 1.0, J_vd, luu_quy_dao=True),
        "r0.5": tich_phan_doc_ga(P, VA_TRIM, V_bus, 0.2, 1.0, 0.5, J_vd, luu_quy_dao=True),
        "r0.3": tich_phan_doc_ga(P, VA_TRIM, V_bus, 0.2, 1.0, 0.3, J_vd, luu_quy_dao=True),
    }

    return dict(
        P=P, V_bus=V_bus, dt_trim=dt_trim, trim_aux=t0["aux"],
        lam1=lam1, lam_em=lam_em, lam_aero=lam_aero,
        hinh_hoc=hinh_hoc, kich_ban_buoc=kich_ban_buoc, buoc_kq=buoc_kq,
        luoi_slew_85=luoi_slew_85,
        rates_doc_bang=rates_doc_bang, rates_doc_ve=rates_doc_ve,
        doc_bang=doc_bang, doc_ve=doc_ve, r_max_85=r_max_85, r_max_63=r_max_63,
        J_vd=J_vd, quy_dao_vd=quy_dao_vd,
    )


# =================================================================================================
# PHẦN 2: THÍ NGHIỆM ĐỘ NHẠY VÒNG KÍN TRÊN NHIỆM VỤ CHUẨN LỆNH DỐC (lenh_doc)
# =================================================================================================
def _chay_mot_lan(viec):
    """Một lần mô phỏng vòng kín (chạy tuần tự hoặc trong tiến trình con).
    viec = (slew, muc, seed, tend)."""
    slew, muc, seed, tend = viec
    warnings.simplefilter("ignore")
    m = HybridUAV(dt=DT, overrides={"actuators.throttle_slew": float(slew)}, gioi_han_nguon=True)
    g = None if muc == "khong" else Gio(muc, Tend=tend, dt=DT, seed=seed, V=VA_TRIM, h_ref=H_REF_GIO)
    L, info = chay(m, lenh=lenh_doc, Tend=tend, Va0=VA_TRIM, h0=H0, gio=g, wn_th=WN_TH)
    ct = chi_tieu(L, info)
    vp = kiem(L)

    # Tách riêng cảnh báo dòng SC > 10 A và dòng FC > 30 A để theo dõi ảnh hưởng của tốc độ ga
    vp_sc10 = [v for v in vp.canh_bao if v["khoa"] == "i_sc"]
    vp_fc30 = [v for v in vp.canh_bao if v["khoa"] == "i_fc"]

    gh = dict(
        so_hong=len(vp.hong),
        so_canh_bao=len(vp.canh_bao),
        ds_hong=[f"{v['ten']} ({v['gia_tri_xau_nhat']:.4g} {v['don_vi']})" for v in vp.hong],
        ds_cb=[f"{v['khoa']}:{v['gia_tri_xau_nhat']:.2f}{v['don_vi']}({v['thoi_gian_vuot_s']:.2f}s)" for v in vp.canh_bao],
        i_m_max=float(np.nanmax(L["i_m"])),
        P_mot_max=float(np.nanmax(L["P_mot"])),
        Omega_max=float(np.nanmax(L["Omega"])),
        i_fc_max=float(np.nanmax(L["i_fc"])),
        v_fc_min=float(np.nanmin(L["v_fc"])),
        i_b_cell_max=float(np.nanmax(L["i_b_cell"])),
        i_b_cell_min=float(np.nanmin(L["i_b_cell"])),
        v_b_cell_min=float(np.nanmin(L["v_b_cell"])),
        v_b_cell_max=float(np.nanmax(L["v_b_cell"])),
        i_sc_abs_max=float(np.nanmax(np.abs(L["i_sc"]))),
        v_sc_min=float(np.nanmin(L["v_sc"])),
        v_sc_max=float(np.nanmax(L["v_sc"])),
        m_h2_g=float(L["m_h2"][-1] * 1e3),
        t_sc_vuot_10=float(vp_sc10[0]["thoi_gian_vuot_s"]) if vp_sc10 else 0.0,
        chuoi_sc_vuot_10=float(vp_sc10[0]["chuoi_dai_nhat_s"]) if vp_sc10 else 0.0,
        t_fc_vuot_30=float(vp_fc30[0]["thoi_gian_vuot_s"]) if vp_fc30 else 0.0,
    )
    return dict(slew=float(slew), muc=muc, seed=int(seed), ct=ct, gh=gh)


def chay_do_nhay(slews, seeds, jobs, tend):
    """Chạy toàn bộ lưới throttle_slew × (không gió + 5 seed mil_vua)."""
    viec = []
    for s in slews:
        viec.append((s, "khong", 0, tend))
        for sd in seeds:
            viec.append((s, MUC_GIO, sd, tend))

    print(f"Phần 2: chạy {len(viec)} lần mô phỏng (lenh_doc, Tend={tend:g} s, ω_n={WN_TH:g} rad/s, jobs={jobs})...",
          flush=True)
    t_bd = time.time()
    ket_qua = []
    if jobs > 1:
        with ProcessPoolExecutor(max_workers=jobs) as ex:
            for idx, r in enumerate(ex.map(_chay_mot_lan, viec), 1):
                ket_qua.append(r)
                print(
                    f"  [{idx:2d}/{len(viec)}] slew={r['slew']:.2f} {r['muc']:7s} s={r['seed']} | "
                    f"HỎNG={r['gh']['so_hong']} cb={r['gh']['so_canh_bao']} | "
                    f"i_m={r['gh']['i_m_max']:.2f}A |i_sc|={r['gh']['i_sc_abs_max']:.2f}A "
                    f"rate_t={r['ct']['thời gian ở giới hạn tốc độ ga (s)']:.2f}s ({time.time() - t_bd:.0f}s)",
                    flush=True,
                )
    else:
        for idx, v in enumerate(viec, 1):
            r = _chay_mot_lan(v)
            ket_qua.append(r)
            print(
                f"  [{idx:2d}/{len(viec)}] slew={r['slew']:.2f} {r['muc']:7s} s={r['seed']} | "
                f"HỎNG={r['gh']['so_hong']} cb={r['gh']['so_canh_bao']} | "
                f"i_m={r['gh']['i_m_max']:.2f}A |i_sc|={r['gh']['i_sc_abs_max']:.2f}A "
                f"rate_t={r['ct']['thời gian ở giới hạn tốc độ ga (s)']:.2f}s ({time.time() - t_bd:.0f}s)",
                flush=True,
            )

    # Gom theo (slew, muc)
    gom = {}
    for s in slews:
        gom[(s, "khong")] = [r for r in ket_qua if r["slew"] == s and r["muc"] == "khong"][0]
        gom[(s, MUC_GIO)] = [r for r in ket_qua if r["slew"] == s and r["muc"] == MUC_GIO]
    return dict(danh_sach=ket_qua, gom=gom, thoi_gian_s=time.time() - t_bd)


# =================================================================================================
# ĐỊNH DẠNG BÁO CÁO MARKDOWN (results/toc_do_ga.md)
# =================================================================================================
def so(x, nd=2):
    """Định dạng số kiểu Việt: dấu phẩy thập phân, dấu trừ dài."""
    if isinstance(x, str):
        return x
    if x is None or not np.isfinite(x):
        return "—"
    return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")


def o_tv(vals, nd=2):
    """Ô bảng qua nhiều seed: trung vị [nhỏ nhất–lớn nhất]."""
    if any(isinstance(v, str) for v in vals):
        mk = [v for v in vals if not isinstance(v, str)]
        return f"{len(mk)}/{len(vals)} lần" if mk else "-"
    arr = np.asarray(vals, float)
    if len(arr) == 1 or np.ptp(arr) < 1e-12:
        return so(float(arr[0]), nd)
    return f"{so(float(np.median(arr)), nd)} [{so(float(arr.min()), nd)}–{so(float(arr.max()), nd)}]"


def ghi_bao_cao(p1, p2, slews, seeds, tend, duong_dan):
    P = p1["P"]
    tr = p1["trim_aux"]
    bk = p1["buoc_kq"]
    gom = p2["gom"]

    # Một số đại lượng tổng hợp cho phần tóm tắt kết quả
    s_trim_1e4 = bk["trim_25"]["theo_J"][1e-4]["cap85"]["slew_eq_95"]
    s_trim_1e3 = bk["trim_25"]["theo_J"][1e-3]["cap85"]["slew_eq_95"]
    s_trim_26 = bk["trim_25"]["theo_J"][2.6e-3]["cap85"]["slew_eq_95"]
    s_trim_35 = bk["trim_25"]["theo_J"][3.5e-3]["cap85"]["slew_eq_95"]
    s_02_1e3 = bk["thap_25"]["theo_J"][1e-3]["cap85"]["slew_eq_95"]
    s_02_26 = bk["thap_25"]["theo_J"][2.6e-3]["cap85"]["slew_eq_95"]
    s_00_26 = bk["toan_0"]["theo_J"][2.6e-3]["cap85"]["slew_eq_95"]
    s_00_35 = bk["toan_0"]["theo_J"][3.5e-3]["cap85"]["slew_eq_95"]

    tong_lan = len(p2["danh_sach"])
    tong_hong = sum(r["gh"]["so_hong"] for r in p2["danh_sach"])
    im_max_all = max(r["gh"]["i_m_max"] for r in p2["danh_sach"])
    pmot_max_all = max(r["gh"]["P_mot_max"] for r in p2["danh_sach"])
    om_max_all = max(r["gh"]["Omega_max"] for r in p2["danh_sach"])
    isc_max_all = max(r["gh"]["i_sc_abs_max"] for r in p2["danh_sach"])
    ib_max_all = max(r["gh"]["i_b_cell_max"] for r in p2["danh_sach"])

    # Giá trị tại 0,3 / 0,5 / 1,0
    k03, k05, k10 = gom[(0.3, "khong")], gom[(0.5, "khong")], gom[(1.0, "khong")]
    g03, g05, g10 = gom[(0.3, MUC_GIO)], gom[(0.5, MUC_GIO)], gom[(1.0, MUC_GIO)]
    med = lambda ds, nhom, k: float(np.median([r[nhom][k] for r in ds]))

    ra = []
    w = ra.append

    w("# Phân tích vật lý và độ nhạy tốc độ ga (Issue #1 mục 2, ô 3)")
    w("")
    w("Tạo bởi `scripts/nhay_toc_do_ga.py` (mọi số, bảng và hình đều do script chạy thật sinh ra). "
      "Giải quyết câu hỏi còn mở ở [docs/GIOI_HAN.md](../docs/GIOI_HAN.md) mục 3: tốc độ ga `0,3 /s` trong "
      "`config/aerosonde.toml` là tham số phần mềm PX4 `FW_THR_SLEW_MAX` (bài 43 Phụ lục K), không phải giới hạn vật lý; "
      "cần xác định giới hạn vật lý thật của hệ đẩy AXI 5345/20 + APC 20x10E + ESC và kiểm tra độ nhạy vòng kín trên "
      "khoảng siêu tham số `[0,3; 0,5] /s` (cùng mốc đối chứng `1,0 /s`).")
    w("")

    # ---- Tóm tắt kết quả chính ----
    w("## Tóm tắt kết quả chính")
    w("")
    w(f"1. **Quán tính cơ học của rotor + cánh quạt KHÔNG phải nút cổ chai.** Trên toàn khoảng **SIÊU THAM SỐ** "
      f"mô-men quán tính $J_{{\\text{{rot}}}} \\in [10^{{-4}};\\; 2,6\\times 10^{{-3}}]$ kg·m² (ước lượng từ công thức hình học "
      f"$J_{{\\text{{prop}}}} = k\\, m_{{\\text{{prop}}}}(D/2)^2$ cho cánh quạt APC 20x10E, $D = {so(P['D_prop'], 3)}$ m), ngay cả khi kẹp dòng động cơ "
      f"tại giới hạn datasheet AXI 5345/20 ($i_m \\le 85$ A), tốc độ tăng ga cơ học tương đương $\\Delta\\delta_t / t_{{95}}$ "
      f"đạt **{so(s_trim_26, 2)}–{so(s_trim_1e4, 1)} /s** cho bước trim→1,0 (tại $J = 10^{{-3}}$ kg·m²: **{so(s_trim_1e3, 2)} /s**), "
      f"**{so(s_02_26, 2)}–{so(bk['thap_25']['theo_J'][1e-4]['cap85']['slew_eq_95'], 1)} /s** cho bước 0,2→1,0 ở 25 m/s "
      f"(tại $10^{{-3}}$: **{so(s_02_1e3, 2)} /s**), và **{so(s_00_26, 2)} /s** cho toàn hành trình tĩnh 0→1,0 ở cận trên thanh mảnh "
      f"$2,6\\times 10^{{-3}}$ kg·m² (ngay ở cực đoan $3,5\\times 10^{{-3}}$ kg·m² vẫn còn **{so(s_trim_35, 2)}–{so(s_00_35, 2)} /s**). "
      f"Mọi mức này đều nhanh hơn ít nhất **4–10 lần** khuyến nghị **0,5 /s** của ESC.")
    w(f"2. **ESC là nút cổ chai phần cứng thật sự.** Một bước nhảy điện áp tức thời $\\delta_t: 0,801 \\to 1,0$ hay $0,2 \\to 1,0$ "
      f"tạo dòng xung lý thuyết tới **{so(bk['trim_25']['theo_J'][1e-3]['unlim']['im0_raw'], 1)} A** và "
      f"**{so(bk['thap_25']['theo_J'][1e-3]['unlim']['im0_raw'], 1)} A** (gấp 2,6–9,7 lần giới hạn 85 A/60 s của AXI 5345/20) "
      f"vì điện trở cuộn dây rất nhỏ ($R = 42$ mΩ). Khuyến nghị đặt thời gian tăng tốc $\\ge 2$ s (0→100 %, tương ứng **0,5 /s**) "
      f"của sổ tay ESC JETI SPIN pro (tr. PDF 26) cho động cơ outrunner lớn nhằm bảo vệ đồng bộ chuyển mạch không cảm biến "
      f"và tránh xung dòng pha. Khi kéo dốc ga ở 0,5 /s, đỉnh dòng quá độ có xét quán tính chỉ đạt "
      f"**{so(p1['doc_bang'][1e-4][0.5]['im_peak'], 1)}–{so(p1['doc_bang'][2.6e-3][0.5]['im_peak'], 1)} A** (dưới xa 63 A và 85 A); "
      f"chỉ khi $\\dot{{\\delta}}_t \\ge {so(p1['r_max_85'][2.6e-3], 2)}$ /s (ở cận trên $2,6\\times 10^{{-3}}$ kg·m²) hay "
      f"$\\ge {so(p1['r_max_85'][1e-3], 2)}$ /s (ở $10^{{-3}}$ kg·m²) thì dòng quá độ quán tính mới chạm 85 A.")
    w(f"3. **Kiểm tra giới hạn datasheet vòng kín (`sim.kiem_gioi_han.kiem`): {tong_hong}/{tong_lan} lần chạy HỎNG.** "
      f"Trên cả 6 mốc tốc độ ga `0,3–1,0 /s`, không gió lẫn 5 seed gió `mil_vua`, không lần chạy nào vượt giới hạn mức HỎNG: "
      f"$i_{{m,\\max}} \\le {so(im_max_all, 2)}$ A (giới hạn 85 A), $P_{{\\text{{mot}},\\max}} \\le {so(pmot_max_all, 0)}$ W (3870 W), "
      f"$\\Omega_{{\\max}} \\le {so(om_max_all, 0)}$ rad/s (785,4 rad/s), $|i_{{\\text{{sc}}}}|_{{\\max}} \\le {so(isc_max_all, 2)}$ A (50 A xung), "
      f"$i_{{b,\\text{{cell}},\\max}} \\le {so(ib_max_all, 2)}$ A (70 A liên tục). Ngay cả khi cộng bảo thủ biên quá độ quán tính "
      f"ở Phần 1 vào đỉnh tĩnh vòng kín, tổng dòng động cơ vẫn dưới xa 85 A tại cả 0,5 /s lẫn 1,0 /s.")
    w(f"4. **Độ nhạy vòng kín trên `[0,3; 0,5] /s` và đối chứng `1,0 /s`:** tăng tốc độ ga làm giảm mạnh thời gian ga kẹt ở giới hạn "
      f"tốc độ dưới gió `mil_vua` (trung vị **{so(med(g03, 'ct', 'thời gian ở giới hạn tốc độ ga (s)'), 2)} s** → "
      f"**{so(med(g05, 'ct', 'thời gian ở giới hạn tốc độ ga (s)'), 2)} s** → "
      f"**{so(med(g10, 'ct', 'thời gian ở giới hạn tốc độ ga (s)'), 2)} s**), nhưng **RMS sai số độ cao và tốc độ hầu như không đổi** "
      f"(không gió: {so(k03['ct']['RMS sai số độ cao (m)'], 3)} → {so(k05['ct']['RMS sai số độ cao (m)'], 3)} → "
      f"{so(k10['ct']['RMS sai số độ cao (m)'], 3)} m; `mil_vua` trung vị: "
      f"{so(med(g03, 'ct', 'RMS sai số độ cao (m)'), 2)} → {so(med(g05, 'ct', 'RMS sai số độ cao (m)'), 2)} → "
      f"{so(med(g10, 'ct', 'RMS sai số độ cao (m)'), 2)} m) vì nút cổ chai của bộ mốc + EMS tạm là **ga bị nguồn cắt** "
      f"(~{so(k03['ct']['thời gian ga bị cắt do nguồn (s)'], 1)} s không gió, ~{so(med(g03, 'ct', 'thời gian ga bị cắt do nguồn (s)'), 1)} s "
      f"gió vừa). Ngược lại, khi không gió, đỉnh dòng siêu tụ $|i_{{\\text{{sc}}}}|_{{\\max}}$ tăng theo tốc độ ga "
      f"(**{so(k03['gh']['i_sc_abs_max'], 2)} → {so(k05['gh']['i_sc_abs_max'], 2)} → {so(k10['gh']['i_sc_abs_max'], 2)} A**) "
      f"do siêu tụ phải gánh xung công suất sắc hơn khi FC và ắc quy chưa theo kịp.")
    w("5. **Khuyến nghị cho repo:** giữ **SIÊU THAM SỐ `throttle_slew ∈ [0,3; 0,5] /s`** như `config/gioi_han.toml [ga]` "
      "(0,3 /s = cài đặt phần mềm PX4 đã bay ở bài 43; 0,5 /s = giới hạn phần cứng khuyến nghị bởi sổ tay ESC JETI SPIN pro), "
      "dùng 0,3 /s làm giá trị danh định để không đổi kết quả cũ và quét tới 0,5 /s trong khảo sát độ nhạy.")
    w("")

    # =============================================================================================
    # PHẦN 1
    # =============================================================================================
    w("## Phần 1. Phân tích vật lý cụm động cơ AXI 5345/20 + cánh quạt APC 20x10E")
    w("")
    w("### 1.1 Phương trình mô-men từ `sim/mav.py` và điểm làm việc")
    w("")
    w("Trong `sim/mav.py` (`propulsion`, theo BM Eq. 4.17–4.22), điện áp vào động cơ là $V_{\\text{in}} = V_{\\text{bus}} \\delta_t$ "
      f"($V_{{\\text{{bus}}}} = {so(p1['V_bus'], 1)}$ V), mô-men điện từ động cơ và mô-men cản khí động cánh quạt là:")
    w("")
    w("$$Q_m(V_{\\text{in}}, \\Omega) = K_Q\\left(\\frac{V_{\\text{in}} - K_V \\Omega}{R_{\\text{motor}}} - i_0\\right), \\qquad "
      "Q_p(V_a, \\Omega) = \\frac{\\rho D^5}{4\\pi^2} C_{Q0}\\Omega^2 + \\frac{\\rho D^4}{2\\pi} C_{Q1} V_a \\Omega + \\rho D^3 C_{Q2} V_a^2$$")
    w("")
    w("Mô hình `sim/mav.py` giải phương trình cân bằng đại số tức thời $Q_m = Q_p$ (tương đương bỏ qua quán tính quay $J_{\\text{rot}} = 0$). "
      "Khi giữ lại động lực học cơ học trục quay:")
    w("")
    w("$$J_{\\text{rot}} \\frac{d\\Omega}{dt} = \\Delta Q(V_{\\text{in}}, V_a, \\Omega) = Q_m(V_{\\text{in}}, \\Omega) - Q_p(V_a, \\Omega)$$")
    w("")
    w(f"Thông số từ `config/aerosonde.toml` (BM Bảng E.1, khớp trang hãng AXI 5345/20): "
      f"$R_{{\\text{{motor}}}} = {so(P['R_motor'] * 1e3, 1)}$ mΩ, $i_0 = {so(P['i0'], 1)}$ A, "
      f"$K_V = {so(P['K_V'], 4)}$ V·s/rad, $K_Q = {so(P['K_Q'], 4)}$ N·m/A, $D = {so(P['D_prop'], 3)}$ m (20 in), "
      f"$\\rho = {so(P['rho'], 3)}$ kg/m³. Tại điểm trim bay bằng $V_a = {so(VA_TRIM, 0)}$ m/s (khối lượng {so(P['mass'], 2)} kg): "
      f"$\\delta_{{t,\\text{{trim}}}} = {so(p1['dt_trim'], 4)}$, $\\Omega_0 = {so(tr['Omega'], 2)}$ rad/s "
      f"({so(tr['Omega'] * 60 / (2 * np.pi), 0)} vòng/phút), $i_m = {so(tr['i_m'], 2)}$ A, $Q_p = {so(tr['Qp'], 3)}$ N·m. "
      f"Tại toàn ga $\\delta_t = 1,0$ ở $V_a = 25$ m/s: hệ số giảm chấn quay tuyến tính hóa "
      f"$\\lambda = \\partial(Q_p - Q_m)/\\partial\\Omega = {so(p1['lam1'], 4)}$ N·m·s/rad, trong đó giảm chấn điện từ "
      f"$K_Q K_V / R_{{\\text{{motor}}}} = {so(p1['lam_em'], 4)}$ N·m·s/rad chiếm **{so(100 * p1['lam_em'] / p1['lam1'], 1)} %** "
      f"(gấp {so(p1['lam_em'] / p1['lam_aero'], 1)} lần giảm chấn khí động {so(p1['lam_aero'], 4)} N·m·s/rad).")
    w("")

    # ---- Bảng 1.2: Mô-men tăng tốc khả dụng ΔQ ----
    u_thap = bk["thap_25"]["theo_J"][1e-3]["unlim"]
    im0_min = min(bk[ma]["theo_J"][1e-3]["unlim"]["im0_raw"] for ma, *_ in p1["kich_ban_buoc"])
    im0_max = max(bk[ma]["theo_J"][1e-3]["unlim"]["im0_raw"] for ma, *_ in p1["kich_ban_buoc"])
    w("### 1.2 Mô-men khởi động / tăng tốc khả dụng $\\Delta Q$ khi bước ga")
    w("")
    w("| Kịch bản bước ga | $\\Omega_0 \\to \\Omega_1$ [rad/s] | $\\Delta\\Omega$ [rad/s] | $i_{m,0} \\to i_{m,1}$ tĩnh [A] | "
      "$Q_{p,0} \\to Q_{p,1}$ [N·m] | $i_m(0^+)$ không kẹp [A] | $\\Delta Q(0^+)$ không kẹp [N·m] | $\\Delta Q_{85}(0^+)$ kẹp 85 A [N·m] |")
    w("|---|---|---|---|---|---|---|---|")
    for ma, ten, _, _, _ in p1["kich_ban_buoc"]:
        u = bk[ma]["theo_J"][1e-3]["unlim"]
        c85 = bk[ma]["theo_J"][1e-3]["cap85"]
        w(f"| {ten} | {so(u['Om0'], 1)} → {so(u['Om1'], 1)} | {so(u['dOm'], 1)} | {so(u['i0_eq'], 2)} → {so(u['i1_eq'], 2)} | "
          f"{so(u['Qp0'], 3)} → {so(u['Qp1'], 3)} | **{so(u['im0_raw'], 1)}** | {so(u['dQ0'], 3)} | {so(c85['dQ0'], 3)} |")
    w("")
    w(f"Ghi chú vật lý: ở $V_a = {so(VA_TRIM, 0)}$ m/s và $\\delta_t = 0,2$, dòng tĩnh trong đa thức BM mang dấu âm "
      f"($i_{{m,0}} = {so(u_thap['i0_eq'], 2)}$ A, $Q_{{p,0}} = {so(u_thap['Qp0'], 3)}$ N·m) vì tốc độ gió tới làm cánh quạt "
      "quay theo chế độ hãm/tái sinh (windmilling); do đó bảng bổ sung hai kịch bản đối chứng ở $V_a = 0$ m/s (tĩnh, có "
      "$Q_{p,0} \\ge 0$) tương ứng trực tiếp với cài đặt *Acceleration 0→100 %* của ESC. Ở mọi kịch bản, nhảy bậc điện áp "
      f"không hạn dòng đều tạo xung dòng $i_m(0^+) = {so(im0_min, 0)}\\text{{–}}{so(im0_max, 0)}$ A, vượt xa giới hạn 85 A/60 s "
      "của AXI 5345/20 và 90–125 A của ESC JETI SPIN pro — chứng minh về mặt điện từ rằng **không thể nhảy bậc ga tức thời**.")
    w("")

    # ---- Bảng 1.3: Ước lượng hình học J_rot (SIÊU THAM SỐ) ----
    w("### 1.3 Ước lượng mô-men quán tính $J_{\\text{rot}}$ (SIÊU THAM SỐ)")
    w("")
    w("Trang sản phẩm AXI 5345/20 và quy tắc vòng quay APC Rev 5 đã đọc trong repo ([docs/GIOI_HAN.md](../docs/GIOI_HAN.md)) "
      "**không công bố** mô-men quán tính rotor hay cánh quạt, cũng không công bố khối lượng cánh quạt APC 20x10E. "
      "Vì vậy $J_{\\text{rot}}$ là **SIÊU THAM SỐ**. Ta ước lượng $J_{\\text{prop}}$ theo công thức hình học chính xác:")
    w("")
    w("$$J_{\\text{prop}} = k \\cdot m_{\\text{prop}} \\cdot \\left(\\frac{D}{2}\\right)^2, \\qquad D = 0,508\\text{ m } (R = 0,254\\text{ m})$$")
    w("")
    w(f"với khối lượng cánh quạt 20×10E là **SIÊU THAM SỐ** $m_{{\\text{{prop}}}} \\in [{so(M_PROP_KHOANG[0] * 1e3, 0)};\\; "
      f"{so(M_PROP_KHOANG[1] * 1e3, 0)}]$ g và hệ số phân bố khối lượng dọc bán kính $k$ là **SIÊU THAM SỐ hình học** ∈ `[0,065; 1/3]`:")
    w("")
    w("| Dạng phân bố khối lượng dọc lá cánh | Hệ số hình dạng $k$ | $J_{\\text{prop}}$ với $m = 120$ g [kg·m²] | $J_{\\text{prop}}$ với $m = 160$ g [kg·m²] |")
    w("|---|---|---|---|")
    for h in p1["hinh_hoc"]:
        w(f"| {h['mo_ta']} | {so(h['k'], 4)} | `{h['j_120g']:.3e}` | `{h['j_160g']:.3e}` |")
    w("")
    w("Phần vỏ quay ngoài (*rotor bell*) của động cơ outrunner AXI 5345/20 có bán kính nhỏ hơn rất nhiều so với bán kính cánh quạt "
      "($R = 254$ mm), nên bình phương bán kính nhỏ hơn cỡ hai bậc độ lớn; đóng góp $J_{\\text{rotor}}$ ước lượng bậc độ lớn "
      "khoảng $1\\text{–}3\\times 10^{-4}$ kg·m² (**SIÊU THAM SỐ**, không có số đo từ hãng). Gộp lại, ta khảo sát toàn bộ dải "
      "**SIÊU THAM SỐ** $J_{\\text{rot}} \\in [10^{-4};\\; 3,5\\times 10^{-3}]$ kg·m², bao trùm cả khoảng tham chiếu `[1e-4, 1e-3]` kg·m², "
      "dải hình học thực tế cánh quạt 20x10E `[5e-4, 2,6e-3]` kg·m² ($2,6\\times 10^{-3} \\approx m D^2/12$ tại 120 g), lẫn cận trên "
      "cực bảo thủ $3,5\\times 10^{-3}$ kg·m² (thanh mảnh 160 g + vỏ rotor).")
    w("")

    # ---- Bảng 1.4: Thời gian tăng tốc cơ học ----
    w("### 1.4 Thời gian tăng tốc cơ học và đỉnh dòng khi kéo dốc ga theo $J_{\\text{rot}}$")
    w("")
    w("Với mỗi mốc $J_{\\text{rot}}$, bảng dưới so sánh: (i) công thức tuyến tính khởi động $t_{\\text{mech},0} = J_{\\text{rot}}\\Delta\\Omega / \\Delta Q(0^+)$ "
      "(không kẹp dòng); (ii) công thức khởi động kẹp dòng 85 A $t_{\\text{mech},85} = J_{\\text{rot}}\\Delta\\Omega / \\Delta Q_{85}(0^+)$; "
      "(iii) thời gian $t_{63}$ và thời gian xác lập 95 % $t_{95}$ tích phân RK4 chính xác phương trình vi phân phi tuyến khi kẹp dòng $i_m \\le 85$ A; "
      "và (iv) tốc độ ga cơ học tương đương $\\Delta\\delta_t / t_{95}$ [1/s].")
    w("")
    w("| Kịch bản | $J_{\\text{rot}}$ [kg·m²] | $t_{\\text{mech},0}$ không kẹp [s] | $t_{95}$ không kẹp [s] | "
      "$t_{\\text{mech},85}$ kẹp 85 A [s] | $t_{63}$ kẹp 85 A [s] | $t_{95}$ kẹp 85 A [s] | Tốc độ ga cơ học $\\Delta\\delta_t/t_{95}$ (85 A) [1/s] | Tốc độ ga cơ học (kẹp 63 A) [1/s] |")
    w("|---|---|---|---|---|---|---|---|---|")
    for ma, ten, _, _, _ in p1["kich_ban_buoc"]:
        for J in J_MOC:
            u = bk[ma]["theo_J"][J]["unlim"]
            c85 = bk[ma]["theo_J"][J]["cap85"]
            c63 = bk[ma]["theo_J"][J]["cap63"]
            w(f"| {ten} | `{J:.1e}` | {so(u['t_lin'], 4)} | {so(u['t95'], 4)} | "
              f"{so(c85['t_lin'], 4)} | {so(c85['t63'], 4)} | {so(c85['t95'], 4)} | "
              f"**{so(c85['slew_eq_95'], 2)}** | {so(c63['slew_eq_95'], 2)} |")
    w("")
    w("Đỉnh dòng động cơ quá độ $i_{m,\\text{peak}}$ [A] khi đưa **dốc ga tuyến tính** $\\dot{\\delta}_t = r_t$ (bước $0,2 \\to 1,0$ ở $V_a = 25$ m/s, "
      f"dòng tĩnh cuối $i_{{m,1}} = {so(bk['thap_25']['theo_J'][1e-3]['unlim']['i1_eq'], 2)}$ A), cùng hai ngưỡng tốc độ dốc ga tối đa $r_{{\\max,63}}$ và $r_{{\\max,85}}$ làm dòng quá độ chạm 63 A và 85 A:")
    w("")
    w("| $J_{\\text{rot}}$ [kg·m²] | " + " | ".join(f"$r_t = {so(r, 1)}$ /s" for r in p1["rates_doc_bang"]) +
      " | $r_{\\max}$ chạm 63 A [1/s] | $r_{\\max}$ chạm 85 A [1/s] |")
    w("|---" * (len(p1["rates_doc_bang"]) + 3) + "|")
    for J in J_MOC:
        o_r = [f"{so(p1['doc_bang'][J][r]['im_peak'], 1)} A" for r in p1["rates_doc_bang"]]
        w(f"| `{J:.1e}` | " + " | ".join(o_r) + f" | {so(p1['r_max_63'][J], 2)} | **{so(p1['r_max_85'][J], 2)}** |")
    w("")

    # ---- Bảng 1.5: So sánh 3 mốc tốc độ ga ----
    w("### 1.5 So sánh 3 mốc tốc độ ga — chứng minh ESC là nút cổ chai phần cứng")
    w("")
    w("| Mốc tốc độ ga | Bản chất | Nguồn | Thời gian 0→100 % | Đỉnh dòng quán tính $i_{m,\\text{peak}}$ ($J \\le 2,6\\times 10^{-3}$) | Nhận xét kỹ thuật |")
    w("|---|---|---|---|---|---|")
    w(f"| **0,3 /s** | Tham số **phần mềm** bộ lái | PX4 `FW_THR_SLEW_MAX`, bài 43 Phụ lục K tr. in 226 (Grob G109 6,5 kg HWIL) | 3,33 s | "
      f"{so(p1['doc_bang'][1e-4][0.3]['im_peak'], 1)}–{so(p1['doc_bang'][2.6e-3][0.3]['im_peak'], 1)} A | "
      "Cài đặt phần mềm thận trọng của một chuyến bay khác, không phản ánh giới hạn vật lý của AXI 5345/20 |")
    w(f"| **0,5 /s** | Khuyến nghị **phần cứng ESC** | Sổ tay JETI SPIN pro tr. PDF 26 (in 25): *Acceleration ≥ 2 s* cho *big reversed motors* | ≥ 2,00 s | "
      f"{so(p1['doc_bang'][1e-4][0.5]['im_peak'], 1)}–{so(p1['doc_bang'][2.6e-3][0.5]['im_peak'], 1)} A | "
      "**Nút cổ chai phần cứng**: bảo vệ đồng bộ chuyển mạch không cảm biến và dòng pha cho outrunner cỡ lớn |")
    w(f"| **~{so(s_trim_26, 1)}–{so(s_02_1e3, 1)} /s** (tới > 15 /s nếu $J \\le 5\\times 10^{{-4}}$) | Giới hạn **cơ học** rotor + cánh quạt (kẹp 85 A) | Tính từ `sim/mav.py` + `J_rot` SIÊU THAM SỐ `[5e-4, 2,6e-3]` kg·m² | "
      f"{so(bk['toan_0']['theo_J'][5e-4]['cap85']['t95'], 3)}–{so(bk['toan_0']['theo_J'][2.6e-3]['cap85']['t95'], 3)} s (0→100 %) | "
      "Chạm 85 A khi $r_t \\ge$ " + f"{so(p1['r_max_85'][2.6e-3], 2)}–{so(p1['r_max_85'][5e-4], 1)} /s | "
      "Nhanh hơn giới hạn ESC 0,5 /s từ 4 đến > 30 lần → **quán tính cơ không phải nút cổ chai** |")
    w("")

    # =============================================================================================
    # PHẦN 2
    # =============================================================================================
    w("## Phần 2. Thí nghiệm độ nhạy vòng kín và kiểm tra giới hạn datasheet")
    w("")
    w("### 2.1 Thiết lập thí nghiệm")
    w("")
    w(f"- **Mô hình:** `HybridUAV(dt={DT:g}, gioi_han_nguon=True)` (20,72 kg, cấu hình nguồn lai chủ động hoàn toàn E1, "
      f"servo B1 danh định 27,5° / 178 °/s / trễ 0,046 s, FC H-500 35 A, ắc quy A123 13s2p, SC Yunasko 2s).")
    w(f"- **Bộ điều khiển và EMS:** bộ mốc BM Ch. 6 có chống bão hòa tích phân, $\\omega_n = {WN_TH:g}$ rad/s "
      f"(bản hiện hành của repo, [docs/THI_NGHIEM.md](../docs/THI_NGHIEM.md)), EMS chia tần số tạm thời (`sim/powertrain.py`).")
    w(f"- **Nhiệm vụ:** nhiệm vụ chuẩn lệnh dốc `sim.kich_ban.lenh_doc` (bay bằng 25 m/s ở 100 m → leo lên 200 m lúc 20 s "
      f"với tốc độ leo {so(TOC_DO_LEO, 1)} m/s → bậc tốc độ 30 m/s lúc 100 s → rẽ 90° lúc 140 s; kết thúc {tend:g} s).")
    w(f"- **Quét tham số:** `actuators.throttle_slew` ∈ `[" + ", ".join(so(s, 2) for s in slews) + "] /s` "
      f"(toàn khoảng SIÊU THAM SỐ `[0,3; 0,5] /s` cộng mốc đối chứng `1,0 /s`).")
    w(f"- **Mức gió:** không gió (1 lần tất định) + gió rối Dryden mức `{MUC_GIO}` (`sim/gio.py`, $V = {VA_TRIM:g}$ m/s, "
      f"$h_{{\\text{{ref}}}} = {H_REF_GIO:g}$ m), {len(seeds)} seed `{seeds}` (so sánh ghép cặp cùng chuỗi gió cho mọi tốc độ ga). "
      f"Tổng cộng {tong_lan} lần mô phỏng (chạy trong {p2['thoi_gian_s']:.0f} s).")
    w("- **Kiểm tra giới hạn:** mọi lần chạy đều qua `sim.kiem_gioi_han.kiem(L)` đối chiếu với `config/gioi_han.toml`.")
    w("")

    # ---- Bảng 2.2: Giới hạn datasheet — Không gió ----
    w("### 2.2 Kiểm tra giới hạn datasheet (`sim.kiem_gioi_han.kiem`) — Không gió")
    w("")
    w("Ngưỡng HỎNG: $i_m \\le 85$ A, $P_{\\text{mot}} \\le 3870$ W, $\\Omega \\le 785,4$ rad/s, $i_{\\text{fc}} \\le 35$ A, "
      "$v_{\\text{fc}} \\ge 12$ V, $i_{b,\\text{cell}} \\in [-10;\\; 70]$ A (liên tục; xung 120 A), $v_{b,\\text{cell}} \\in [1,6;\\; 3,8]$ V, "
      "$|i_{\\text{sc}}| \\le 50$ A, $v_{\\text{sc}} \\le 50$ V, $H_2 \\le 500$ g.")
    w("")
    w("| Tốc độ ga [1/s] | HỎNG | Cảnh báo | $i_m$ max [A] | $P_{\\text{mot}}$ max [W] | $\\Omega$ max [rad/s] | "
      "$i_{\\text{fc}}$ max [A] | $v_{\\text{fc}}$ min [V] | $i_{b,\\text{cell}}$ max/min [A] | $v_{b,\\text{cell}}$ min/max [V] | "
      "$|i_{\\text{sc}}|$ max [A] | $t(|i_{\\text{sc}}|>10\\text{ A})$ [s] | $v_{\\text{sc}}$ min/max [V] | H2 [g] |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in slews:
        g = gom[(s, "khong")]["gh"]
        w(f"| {so(s, 2)} | {g['so_hong']} | {g['so_canh_bao']} | {so(g['i_m_max'], 2)} | {so(g['P_mot_max'], 1)} | "
          f"{so(g['Omega_max'], 1)} | {so(g['i_fc_max'], 2)} | {so(g['v_fc_min'], 2)} | "
          f"{so(g['i_b_cell_max'], 2)} / {so(g['i_b_cell_min'], 2)} | "
          f"{so(g['v_b_cell_min'], 3)} / {so(g['v_b_cell_max'], 3)} | "
          f"**{so(g['i_sc_abs_max'], 2)}** | {so(g['t_sc_vuot_10'], 2)} | "
          f"{so(g['v_sc_min'], 2)} / {so(g['v_sc_max'], 2)} | {so(g['m_h2_g'], 2)} |")
    w("")

    # ---- Bảng 2.3: Giới hạn datasheet — Gió mil_vua ----
    w(f"### 2.3 Kiểm tra giới hạn datasheet (`sim.kiem_gioi_han.kiem`) — Gió `{MUC_GIO}` ({len(seeds)} seed)")
    w("")
    w("Ô ghi trung vị [nhỏ nhất–lớn nhất] qua 5 seed; cột HỎNG ghi tổng số lần hỏng / tổng số seed.")
    w("")
    w("| Tốc độ ga [1/s] | HỎNG | Cảnh báo (mỗi seed) | $i_m$ max [A] | $P_{\\text{mot}}$ max [W] | $\\Omega$ max [rad/s] | "
      "$i_{\\text{fc}}$ max [A] | $v_{\\text{fc}}$ min [V] | $i_{b,\\text{cell}}$ max [A] | $i_{b,\\text{cell}}$ min [A] | "
      "$v_{b,\\text{cell}}$ min [V] | $|i_{\\text{sc}}|$ max [A] | $t(|i_{\\text{sc}}|>10\\text{ A})$ [s] | $v_{\\text{sc}}$ min [V] | H2 [g] |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in slews:
        ds = gom[(s, MUC_GIO)]
        sh = sum(1 for r in ds if r["gh"]["so_hong"] > 0)
        cb_s = o_tv([r["gh"]["so_canh_bao"] for r in ds], 0)
        v = lambda k: [r["gh"][k] for r in ds]
        w(f"| {so(s, 2)} | {sh}/{len(ds)} | {cb_s} | {o_tv(v('i_m_max'), 2)} | {o_tv(v('P_mot_max'), 0)} | "
          f"{o_tv(v('Omega_max'), 0)} | {o_tv(v('i_fc_max'), 1)} | {o_tv(v('v_fc_min'), 2)} | "
          f"{o_tv(v('i_b_cell_max'), 2)} | {o_tv(v('i_b_cell_min'), 2)} | {o_tv(v('v_b_cell_min'), 3)} | "
          f"{o_tv(v('i_sc_abs_max'), 2)} | {o_tv(v('t_sc_vuot_10'), 2)} | {o_tv(v('v_sc_min'), 2)} | {o_tv(v('m_h2_g'), 2)} |")
    w("")

    # ---- Bảng 2.4: Chỉ tiêu vòng kín ----
    w("### 2.4 Chỉ tiêu bám quỹ đạo và bão hòa cơ cấu chấp hành vòng kín")
    w("")
    chi_tieu_bang = [
        ("mất kiểm soát (s)", 1),
        ("RMS sai số độ cao (m)", 3),
        ("RMS sai số tốc độ (m/s)", 3),
        ("dao động độ cao đỉnh-đỉnh, đoạn ổn định (m)", 2),
        ("dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W)", 1),
        ("|de| lớn nhất (độ)", 2),
        ("thời gian ở giới hạn góc cánh lái độ cao (s)", 2),
        ("thời gian ở giới hạn tốc độ cánh lái độ cao (s)", 2),
        ("thời gian ở giới hạn tốc độ ga (s)", 2),
        ("thời gian ga bị cắt do nguồn (s)", 2),
        ("thời gian góc tấn ngoài bao bay (s)", 2),
        ("thời gian nguồn không cấp đủ tải (s)", 2),
        ("H2 đã dùng (g)", 2),
        ("SOC cuối", 4),
    ]

    w("#### Không gió")
    w("")
    w("| Chỉ tiêu | " + " | ".join(f"{so(s, 2)} /s" for s in slews) + " |")
    w("|---" * (len(slews) + 1) + "|")
    for k, nd in chi_tieu_bang:
        w("| " + k.replace("|", "\\|") + " | " + " | ".join(so(gom[(s, "khong")]["ct"][k], nd) for s in slews) + " |")
    w("")

    w(f"#### Gió `{MUC_GIO}` ({len(seeds)} seed, trung vị [nhỏ nhất–lớn nhất])")
    w("")
    w("| Chỉ tiêu | " + " | ".join(f"{so(s, 2)} /s" for s in slews) + " |")
    w("|---" * (len(slews) + 1) + "|")
    for k, nd in chi_tieu_bang:
        w("| " + k.replace("|", "\\|") + " | " + " | ".join(
            o_tv([r["ct"][k] for r in gom[(s, MUC_GIO)]], nd) for s in slews
        ) + " |")
    w("")

    # ---- Phân tích cảnh báo & cộng dồn quá độ ----
    w("### 2.5 Giải thích các cảnh báo và đối chiếu quá độ quán tính")
    w("")
    w("- **Cả hai cảnh báo trong mọi lần chạy đều là hai cảnh báo cố hữu của cấu hình hiện hành** (đã nêu ở "
      "[docs/GIOI_HAN.md](../docs/GIOI_HAN.md) mục 6), không phải do tăng tốc độ ga gây ra:")
    w(f"  1. *Dòng stack H-500 > 30 A* (mâu thuẫn giữa ngưỡng 30 A ở sổ tay tr. PDF 32 và định mức 35 A / ngắt 42 A ở tr. PDF 15): "
      f"xảy ra ~{so(k03['gh']['t_fc_vuot_30'], 1)} s (không gió) và ~{so(med(g03, 'gh', 't_fc_vuot_30'), 1)} s (`{MUC_GIO}`), "
      f"hầu như không đổi theo tốc độ ga.")
    w(f"  2. *Dòng siêu tụ $|i_{{\\text{{sc}}}}| > 10$ A* (dòng liên tục của bài 1, vẫn dưới xa giới hạn xung 50 A): "
      f"khi không gió, tăng tốc độ ga từ 0,3 → 0,5 → 1,0 /s làm đỉnh $|i_{{\\text{{sc}}}}|$ tăng từ "
      f"**{so(k03['gh']['i_sc_abs_max'], 2)} A → {so(k05['gh']['i_sc_abs_max'], 2)} A → {so(k10['gh']['i_sc_abs_max'], 2)} A** "
      f"(tổng thời gian vượt 10 A đổi nhẹ: {so(k03['gh']['t_sc_vuot_10'], 2)} → {so(k05['gh']['t_sc_vuot_10'], 2)} → "
      f"{so(k10['gh']['t_sc_vuot_10'], 2)} s); dưới gió `{MUC_GIO}`, đỉnh trung vị nằm quanh "
      f"{so(med(g03, 'gh', 'i_sc_abs_max'), 2)}–{so(med(g10, 'gh', 'i_sc_abs_max'), 2)} A (lớn nhất qua mọi seed: {so(isc_max_all, 2)} A < 50 A).")
    w(f"- **Kiểm tra cộng dồn quá độ quán tính (phần `sim/mav.py` bỏ qua):** mô hình lực đẩy trong `sim/mav.py` là đại số giả tĩnh "
      f"($J_{{\\text{{rot}}}} = 0$), nên log vòng kín không chứa thành phần dòng tăng tốc quán tính $\\Delta i_{{m,\\text{{dyn}}}}$. "
      f"Từ Phần 1 (ở cận trên bảo thủ $J_{{\\text{{rot}}}} = 2,6\\times 10^{{-3}}$ kg·m²): "
      f"$\\Delta i_{{m,\\text{{dyn}}}} \\le {so(p1['doc_bang'][2.6e-3][0.3]['d_im_dyn'], 1)}$ A (0,3 /s), "
      f"$\\le {so(p1['doc_bang'][2.6e-3][0.5]['d_im_dyn'], 1)}$ A (0,5 /s), "
      f"$\\le {so(p1['doc_bang'][2.6e-3][1.0]['d_im_dyn'], 1)}$ A (1,0 /s). "
      f"Cộng bảo thủ vào đỉnh tĩnh vòng kín lớn nhất ({so(im_max_all, 2)} A), tổng dòng đỉnh ước lượng là "
      f"≤ {so(im_max_all + p1['doc_bang'][2.6e-3][0.5]['d_im_dyn'], 1)} A tại 0,5 /s và "
      f"≤ {so(im_max_all + p1['doc_bang'][2.6e-3][1.0]['d_im_dyn'], 1)} A tại 1,0 /s — đều thấp hơn cả ngưỡng hiệu suất tối đa "
      f"63 A lẫn giới hạn hỏng 85 A của AXI 5345/20.")
    w("")

    # ---- Giả thiết và giới hạn ----
    w("## Giả thiết và giới hạn")
    w("")
    w("- Mô-men quán tính $J_{\\text{rot}}$, khối lượng cánh quạt $m_{\\text{prop}} \\in [120;\\; 160]$ g, hệ số hình dạng $k$, "
      "và quán tính vỏ rotor đều là **SIÊU THAM SỐ** ước lượng vật lý vì datasheet AXI 5345/20 và tài liệu APC Rev 5 đã đọc "
      "không công bố. Khi đo trực tiếp cánh quạt 20x10E + rotor trên bàn thử (con lắc xoắn), chỉ cần tra thẳng vào bảng Phần 1.")
    w("- ESC JETI SPIN 99/125 pro opto là mẫu **đề xuất** (repo chưa chốt mẫu ESC); khuyến nghị *Acceleration ≥ 2 s* ở sổ tay "
      "tr. PDF 26 là hướng dẫn bảo vệ tổng quát của hãng cho outrunner lớn, không phải phương trình điện–từ chi tiết của mạch chuyển mạch.")
    w("- Phương trình mô-men trong Phần 1 giả thiết bus DC ổn áp cứng 44,4 V, bỏ qua điện cảm cuộn dây $L_a$ (hằng số thời gian điện "
      "$L_a/R$ cỡ dưới mili-giây, nhỏ hơn nhiều hằng số thời gian cơ và thời gian dốc ESC) và bỏ qua hiệu ứng không dừng của luồng khí qua cánh quạt.")
    w("- Phần 2 chạy trên một bộ điều khiển (bộ mốc BM $\\omega_n = 9$ rad/s) và EMS chia tần số tạm thời; với EMS tốt hơn "
      "(giảm thời gian ga bị nguồn cắt), vai trò của tốc độ ga ở các cơ động tăng lực đẩy đột ngột có thể rõ hơn — cần kiểm lại sau khi chốt EMS.")
    w("- Không kiểm được nhiệt độ cuộn dây động cơ, nhiệt độ MOSFET ESC, nhiệt độ stack FC và cell ắc quy (chưa mô hình hóa).")
    w("")
    w("![Phân tích vật lý và độ nhạy tốc độ ga](toc_do_ga.png)")

    # Khối tái lập chuẩn của repo
    ra += dong_md(
        seeds=seeds,
        them=[
            f"Nhiệm vụ: sim/kich_ban.lenh_doc (tốc độ leo {TOC_DO_LEO:g} m/s); Tend = {tend:g} s; dt = {DT:g} s; bộ mốc BM ω_n = {WN_TH:g} rad/s",
            f"Mức gió: không gió và {MUC_GIO} (sim/gio.py, V = {VA_TRIM:g} m/s, h_ref = {H_REF_GIO:g} m)",
            "Tốc độ ga quét (actuators.throttle_slew): " + ", ".join(f"{s:g}" for s in slews) + " /s",
            "J_rot SIÊU THAM SỐ khảo sát: " + ", ".join(f"{j:.1e}" for j in J_MOC) + " kg·m²",
        ],
    )

    os.makedirs(os.path.dirname(duong_dan), exist_ok=True)
    with open(duong_dan, "w", encoding="utf-8") as f:
        f.write("\n".join(ra) + "\n")


# =================================================================================================
# VẼ BIỂU ĐỒ SO SÁNH (results/toc_do_ga.png)
# =================================================================================================
def ve_hinh(p1, p2, slews, seeds, duong_dan):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullFormatter

    XANH, CAM, NGOC, DO, TIM, XAM, CHU, CHU2 = (
        "#257de0", "#f47230", "#00b894", "#c62828", "#7b52ab", "#666666", "#191919", "#555555"
    )
    plt.rcParams.update({
        "font.size": 8.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#e8e8e8",
        "grid.linewidth": 0.65,
        "axes.edgecolor": CHU2,
        "axes.labelcolor": CHU,
        "xtick.color": CHU2,
        "ytick.color": CHU2,
    })

    fig, axs = plt.subplots(2, 3, figsize=(14.4, 8.6))
    gom = p2["gom"]
    sx = np.asarray(slews, float)

    # ---------- (a) Tốc độ ga cơ học tương đương theo J_rot ----------
    ax = axs[0, 0]
    ax.axvspan(5e-4, 2.6e-3, color="#e8f1fc", alpha=0.85, lw=0, zorder=0,
               label="Ước lượng 20x10E [5e−4; 2,6e−3]")
    ax.axvspan(1e-4, 5e-4, color="#f4f4f4", alpha=0.8, lw=0, zorder=0)
    ax.loglog(J_LUOI_VE, p1["luoi_slew_85"]["trim_25"], color=XANH, lw=2.0,
              label="Cơ học (kẹp 85 A): trim → 1,0 (25 m/s)")
    ax.loglog(J_LUOI_VE, p1["luoi_slew_85"]["thap_25"], color=NGOC, lw=1.8, ls="--",
              label="Cơ học (kẹp 85 A): 0,2 → 1,0 (25 m/s)")
    ax.loglog(J_LUOI_VE, p1["luoi_slew_85"]["toan_0"], color=TIM, lw=1.7, ls="-.",
              label="Cơ học (kẹp 85 A): 0 → 1,0 (tĩnh)")
    ax.axhline(SLEW_ESC, color=CAM, lw=1.8, ls="--", label="ESC JETI SPIN pro: 0,5 /s (≥ 2 s)")
    ax.axhline(SLEW_PX4, color=DO, lw=1.5, ls=":", label="Phần mềm PX4: 0,3 /s")
    ax.set_xlim(1e-4, 3.5e-3)
    ax.set_ylim(0.18, 130.0)
    ax.set_xticks([1e-4, 2e-4, 5e-4, 1e-3, 2e-3, 3.5e-3])
    ax.set_xticklabels(["1e−4", "2e−4", "5e−4", "1e−3", "2e−3", "3,5e−3"], fontsize=7.8)
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("Mô-men quán tính J_rot [kg·m²] (SIÊU THAM SỐ)")
    ax.set_ylabel("Tốc độ ga tương đương Δδ_t / t_95 [1/s]")
    ax.set_title("(a) Giới hạn cơ học vs ESC và PX4", loc="left", fontsize=9.8, color=CHU)
    ax.legend(fontsize=7.2, loc="upper right", frameon=True, facecolor="white", framealpha=0.85, edgecolor="#dddddd")

    # ---------- (b) Đỉnh dòng quá độ khi kéo dốc ga tuyến tính ----------
    ax = axs[0, 1]
    ax.axvspan(SLEW_PX4, SLEW_ESC, color="#fff3e6", lw=0, zorder=0, label="Khoảng SIÊU THAM SỐ [0,3; 0,5] /s")
    mau_j = [(1e-4, "#9ec5f0", "1e−4"), (5e-4, XANH, "5e−4"), (1e-3, NGOC, "1e−3"), (2.6e-3, CAM, "2,6e−3 (mD²/12)")]
    for J, mau, nhan in mau_j:
        ax.plot(p1["rates_doc_ve"], p1["doc_ve"][J], color=mau, lw=1.9, label=f"J_rot = {nhan} kg·m²")
    ax.axhline(I_M_MAX_AXI, color=DO, lw=1.6, ls="--", label="AXI 5345/20 hỏng: 85 A")
    ax.axhline(I_M_EFF_AXI, color="#d9822b", lw=1.2, ls=":", label="AXI hiệu suất tối đa: 63 A")
    ax.axvline(1.0, color=XAM, lw=0.9, ls="-.")
    ax.text(1.05, 92, "1,0 /s", fontsize=7.5, color=XAM)
    ax.set_xlim(0.2, 5.0)
    ax.set_ylim(20, 150)
    ax.set_xlabel("Tốc độ tăng dốc ga r_t [1/s] (bước 0,2 → 1,0, V_a = 25 m/s)")
    ax.set_ylabel("Đỉnh dòng động cơ i_m,peak [A]")
    ax.set_title("(b) Đỉnh dòng quán tính khi tăng dốc ga", loc="left", fontsize=9.8, color=CHU)
    ax.legend(fontsize=7.1, loc="upper left", frameon=True, facecolor="white", framealpha=0.85, edgecolor="#dddddd")

    # ---------- (c) Đáp ứng Ω(t) theo thời gian (J_rot = 1e-3 kg·m²) ----------
    ax = axs[0, 2]
    qd = p1["quy_dao_vd"]
    ax.plot(qd["cap85"]["t_arr"], qd["cap85"]["om_arr"], color=DO, lw=2.0,
            label=f"Cơ học kẹp 85 A (t_95 = {so(qd['cap85']['t95'], 2)} s)")
    ax.plot(qd["r1.0"]["t_arr"], qd["r1.0"]["om_arr"], color=TIM, lw=1.8, ls="-.",
            label=f"Dốc ga 1,0 /s (t_95 = {so(qd['r1.0']['t95'], 2)} s)")
    ax.plot(qd["r0.5"]["t_arr"], qd["r0.5"]["om_arr"], color=CAM, lw=1.9, ls="--",
            label=f"Dốc ga 0,5 /s (ESC, t_95 = {so(qd['r0.5']['t95'], 2)} s)")
    ax.plot(qd["r0.3"]["t_arr"], qd["r0.3"]["om_arr"], color=XANH, lw=1.9,
            label=f"Dốc ga 0,3 /s (PX4, t_95 = {so(qd['r0.3']['t95'], 2)} s)")
    ax.axhline(qd["cap85"]["Om1"], color=XAM, lw=0.9, ls=":")
    ax.set_xlim(0.0, 2.9)
    ax.set_ylim(120, 700)
    ax.set_xlabel("Thời gian t [s]")
    ax.set_ylabel("Tốc độ quay cánh quạt Ω [rad/s]")
    ax.set_title("(c) Đáp ứng Ω(t), 0,2 → 1,0 (J_rot = 1e−3 kg·m²)", loc="left", fontsize=9.8, color=CHU)
    ax.legend(fontsize=7.3, loc="lower right", frameon=True, facecolor="white", framealpha=0.85, edgecolor="#dddddd")

    # Hàm tiện ích lấy dải [min, med, max] cho phần 2
    def stat_gio(nhom, k):
        arrs = [np.array([r[nhom][k] for r in gom[(s, MUC_GIO)]], float) for s in slews]
        return (
            np.array([np.median(a) for a in arrs]),
            np.array([a.min() for a in arrs]),
            np.array([a.max() for a in arrs]),
        )

    nhan_slew = [f"{s:g}".replace(".", ",") for s in slews]

    # ---------- (d) Thời gian bão hòa tốc độ ga & ga bị nguồn cắt ----------
    ax = axs[1, 0]
    ax.axvspan(SLEW_PX4, SLEW_ESC, color="#fff3e6", lw=0, zorder=0)
    rt_kg = [gom[(s, "khong")]["ct"]["thời gian ở giới hạn tốc độ ga (s)"] for s in slews]
    pw_kg = [gom[(s, "khong")]["ct"]["thời gian ga bị cắt do nguồn (s)"] for s in slews]
    rt_med, rt_lo, rt_hi = stat_gio("ct", "thời gian ở giới hạn tốc độ ga (s)")
    pw_med, pw_lo, pw_hi = stat_gio("ct", "thời gian ga bị cắt do nguồn (s)")

    ax.fill_between(sx, rt_lo, rt_hi, color=XANH, alpha=0.16, lw=0)
    ax.plot(sx, rt_med, color=XANH, lw=2.0, marker="o", ms=5, label=f"Giới hạn tốc độ ga ({MUC_GIO})")
    ax.plot(sx, rt_kg, color=XANH, lw=1.4, ls="--", marker="o", ms=4, mfc="white", label="Giới hạn tốc độ ga (không gió)")

    ax.fill_between(sx, pw_lo, pw_hi, color=CAM, alpha=0.16, lw=0)
    ax.plot(sx, pw_med, color=CAM, lw=2.0, marker="s", ms=5, label=f"Ga bị nguồn cắt ({MUC_GIO})")
    ax.plot(sx, pw_kg, color=CAM, lw=1.4, ls="--", marker="s", ms=4, mfc="white", label="Ga bị nguồn cắt (không gió)")

    ax.set_xticks(sx)
    ax.set_xticklabels(nhan_slew, fontsize=7.6)
    ax.set_ylim(0, max(float(rt_hi.max()) * 1.12, 155))
    ax.set_xlabel("Giới hạn tốc độ ga throttle_slew [1/s]")
    ax.set_ylabel("Thời gian trong nhiệm vụ 200 s [s]")
    ax.set_title("(d) Bão hòa tốc độ ga vs ga bị nguồn cắt", loc="left", fontsize=9.8, color=CHU)
    ax.legend(fontsize=7.1, loc="upper right", frameon=True, facecolor="white", framealpha=0.85, edgecolor="#dddddd")

    # ---------- (e) Dòng động cơ i_m max và đỉnh dòng siêu tụ |i_sc| max ----------
    ax = axs[1, 1]
    ax.axvspan(SLEW_PX4, SLEW_ESC, color="#fff3e6", lw=0, zorder=0)
    im_kg = [gom[(s, "khong")]["gh"]["i_m_max"] for s in slews]
    sc_kg = [gom[(s, "khong")]["gh"]["i_sc_abs_max"] for s in slews]
    im_med, im_lo, im_hi = stat_gio("gh", "i_m_max")
    sc_med, sc_lo, sc_hi = stat_gio("gh", "i_sc_abs_max")

    ax.fill_between(sx, im_lo, im_hi, color=XANH, alpha=0.16, lw=0)
    ax.plot(sx, im_med, color=XANH, lw=2.0, marker="o", ms=5, label=f"i_m max ({MUC_GIO})")
    ax.plot(sx, im_kg, color=XANH, lw=1.4, ls="--", marker="o", ms=4, mfc="white", label="i_m max (không gió)")

    ax.fill_between(sx, sc_lo, sc_hi, color=NGOC, alpha=0.18, lw=0)
    ax.plot(sx, sc_med, color=NGOC, lw=2.0, marker="^", ms=5.5, label=f"|i_sc| max ({MUC_GIO})")
    ax.plot(sx, sc_kg, color=NGOC, lw=1.4, ls="--", marker="^", ms=4.5, mfc="white", label="|i_sc| max (không gió)")

    ax.axhline(50.0, color=DO, lw=1.5, ls="--", label="SC xung 50 A (HỎNG)")
    ax.axhline(10.0, color="#d9822b", lw=1.2, ls=":", label="SC liên tục 10 A (cảnh báo)")
    ax.text(0.99, 51.2, "AXI i_m hỏng = 85 A (cao hơn khung)", ha="right", va="bottom", fontsize=7.3, color=DO)

    ax.set_xticks(sx)
    ax.set_xticklabels(nhan_slew, fontsize=7.6)
    ax.set_ylim(0, 58)
    ax.set_xlabel("Giới hạn tốc độ ga throttle_slew [1/s]")
    ax.set_ylabel("Dòng điện đỉnh [A]")
    ax.set_title("(e) Kiểm tra dòng động cơ và siêu tụ vòng kín", loc="left", fontsize=9.8, color=CHU)
    ax.legend(fontsize=7.0, loc="lower right", ncol=2, frameon=True, facecolor="white", framealpha=0.88, edgecolor="#dddddd")

    # ---------- (f) RMS sai số độ cao và tốc độ vòng kín ----------
    ax = axs[1, 2]
    ax.axvspan(SLEW_PX4, SLEW_ESC, color="#fff3e6", lw=0, zorder=0)
    rh_kg = [gom[(s, "khong")]["ct"]["RMS sai số độ cao (m)"] for s in slews]
    rv_kg = [gom[(s, "khong")]["ct"]["RMS sai số tốc độ (m/s)"] for s in slews]
    rh_med, rh_lo, rh_hi = stat_gio("ct", "RMS sai số độ cao (m)")
    rv_med, rv_lo, rv_hi = stat_gio("ct", "RMS sai số tốc độ (m/s)")

    l1, = ax.plot(sx, rh_med, color=XANH, lw=2.0, marker="o", ms=5, label=f"RMS độ cao ({MUC_GIO})")
    ax.fill_between(sx, rh_lo, rh_hi, color=XANH, alpha=0.14, lw=0)
    l2, = ax.plot(sx, rh_kg, color=XANH, lw=1.4, ls="--", marker="o", ms=4, mfc="white", label="RMS độ cao (không gió)")
    ax.set_ylabel("RMS sai số độ cao [m]", color=XANH)
    ax.tick_params(axis="y", colors=XANH)
    ax.set_ylim(0, max(float(rh_hi.max()) * 1.45, 18.5))

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color(CAM)
    ax2.grid(False)
    l3, = ax2.plot(sx, rv_med, color=CAM, lw=2.0, marker="s", ms=5, label=f"RMS tốc độ ({MUC_GIO})")
    ax2.fill_between(sx, rv_lo, rv_hi, color=CAM, alpha=0.14, lw=0)
    l4, = ax2.plot(sx, rv_kg, color=CAM, lw=1.4, ls="--", marker="s", ms=4, mfc="white", label="RMS tốc độ (không gió)")
    ax2.set_ylabel("RMS sai số tốc độ [m/s]", color=CAM)
    ax2.tick_params(axis="y", colors=CAM)
    ax2.set_ylim(0, max(float(rv_hi.max()) * 1.60, 3.3))

    ax.set_xticks(sx)
    ax.set_xticklabels(nhan_slew, fontsize=7.6)
    ax.set_xlabel("Giới hạn tốc độ ga throttle_slew [1/s]")
    ax.set_title("(f) Sai số bám quỹ đạo (lenh_doc, không đổi rõ)", loc="left", fontsize=9.8, color=CHU)
    ax2.legend([l1, l2, l3, l4], [x.get_label() for x in (l1, l2, l3, l4)],
               fontsize=7.0, loc="upper right", ncol=2, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#dddddd")

    fig.suptitle(
        f"Phân tích vật lý động cơ AXI 5345/20 + APC 20x10E và độ nhạy tốc độ ga vòng kín "
        f"(lenh_doc, ω_n = {WN_TH:g} rad/s, {len(seeds)} seed {MUC_GIO}; nền vàng nhạt = [0,3; 0,5] /s)",
        fontsize=10.8, color=CHU, y=0.985,
    )
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.96))
    os.makedirs(os.path.dirname(duong_dan), exist_ok=True)
    fig.savefig(duong_dan, dpi=130)
    plt.close(fig)


# =================================================================================================
def main():
    ap = argparse.ArgumentParser(description="Phân tích vật lý và độ nhạy vòng kín của tốc độ ga (Issue #1 mục 2 ô 3)")
    ap.add_argument("--jobs", type=int, default=2, help="số tiến trình song song cho Phần 2 (khuyến nghị 1–2)")
    ap.add_argument("--tend", type=float, default=TEND, help="thời gian mô phỏng mỗi lần chạy [s]")
    a = ap.parse_args()

    warnings.simplefilter("ignore")
    jobs = max(1, min(int(a.jobs), 2))   # giữ tối đa 2 worker để tránh quá tải CPU

    print("Phần 1: phân tích vật lý động cơ AXI 5345/20 + cánh quạt APC 20x10E...", flush=True)
    p1 = phan_tich_vat_ly()
    print(f"  Hoàn tất Phần 1: trim Va={VA_TRIM:g} m/s -> delta_t={p1['dt_trim']:.4f}, "
          f"slew cơ học (J=1e-3, 85 A): {p1['buoc_kq']['trim_25']['theo_J'][1e-3]['cap85']['slew_eq_95']:.2f} /s",
          flush=True)

    p2 = chay_do_nhay(SLEW_RATES, SEEDS, jobs=jobs, tend=a.tend)

    f_md = os.path.join(ROOT, "results", "toc_do_ga.md")
    f_png = os.path.join(ROOT, "results", "toc_do_ga.png")
    ghi_bao_cao(p1, p2, SLEW_RATES, SEEDS, a.tend, f_md)
    ve_hinh(p1, p2, SLEW_RATES, SEEDS, f_png)
    print(f"Đã ghi:\n  {f_md}\n  {f_png}", flush=True)


if __name__ == "__main__":
    main()
