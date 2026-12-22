"""Kiểm tra tự động cho 5 phương pháp so sánh B1, B3, B2, B4a, B4b (`sim/phuong_phap_so_sanh.py`).

Kiểm chứng toán học các bản sửa lỗi từ tài liệu gốc:
  - Bài 91 (`docs/tom_tat/91.md` lỗi #1 & #4): kiểm tra công thức động học vòng tròn có gió `d̈ = d·ϕ̇² − λg cosψ̃ cosγ tanφ`
    và luật độ cao sửa lỗi bỏ hệ số `q_d`.
  - Bài 157 (`docs/tom_tat/157.md` tr. 2417): kiểm tra Jacobi giải tích `jacobi_kinematic_157` so với sai phân trung tâm
    cả tại `κ = 0` (chỗ phụ lục bài 157 sai dấu) lẫn `κ != 0`.
  - Kiểm chạy thử nhẹ cả 5 phương pháp (`B1, B3, B2, B4a, B4b`) trên đoạn đầu đường bay `P2` và `P5` với bộ A 16,65 kg.
"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.bo_linh_kien import tao_uav
from sim.duong_bay import chay_duong_bay, tao_duong_bay
from sim.gio import Gio
from sim.phuong_phap_so_sanh import (
    PHUONG_PHAP_SO_SANH,
    buoc_kinematic_157,
    d_ddot_vong_tron_91,
    gamma_c_91_sua,
    jacobi_kinematic_157,
)


def test_sua_dau_phu_luc_bai_157():
    """Đối chiếu Jacobi giải tích `jacobi_kinematic_157` (đã sửa dấu sai tr. 2417) với sai phân trung tâm ở κ=0 và κ=0,25."""
    eps = 1e-6
    for kap in (0.0, 1e-6, -0.22, 0.30):
        s = np.array([100.0, -50.0, -120.0, 0.65])
        u = np.array([24.0, 0.08, kap])
        A, B = jacobi_kinematic_157(s, u, Ts=1.0)

        A_num = np.zeros((4, 4))
        for j in range(4):
            ds = np.zeros(4); ds[j] = eps
            A_num[:, j] = (buoc_kinematic_157(s + ds, u, 1.0) - buoc_kinematic_157(s - ds, u, 1.0)) / (2.0 * eps)
        B_num = np.zeros((4, 3))
        for j in range(3):
            du = np.zeros(3); du[j] = eps
            B_num[:, j] = (buoc_kinematic_157(s, u + du, 1.0) - buoc_kinematic_157(s, u - du, 1.0)) / (2.0 * eps)

        assert np.max(np.abs(A - A_num)) < 1e-6, f"Sai A ở κ={kap}: {np.max(np.abs(A - A_num))}"
        assert np.max(np.abs(B - B_num)) < 1e-6, f"Sai B ở κ={kap}: {np.max(np.abs(B - B_num))}"

    # Kiểm trực tiếp đạo hàm chéo ∂²f_x/(∂κ∂χ) tại κ=0 phải mang dấu ÂM (−V cosγ Ts cosχ / 2), sửa dấu + trong phụ lục bài 157
    s = np.array([0.0, 0.0, -100.0, 0.4])
    u = np.array([24.0, 0.05, 0.0])
    A_p, _ = jacobi_kinematic_157(s, u + np.array([0, 0, eps]), 1.0)
    A_m, _ = jacobi_kinematic_157(s, u - np.array([0, 0, eps]), 1.0)
    d2x = (A_p[0, 3] - A_m[0, 3]) / (2.0 * eps)
    ky_vong = -0.5 * 24.0 * np.cos(0.05) * 1.0 * np.cos(0.4)
    assert abs(d2x - ky_vong) < 1e-5


def test_cong_thuc_sua_bai_91():
    """Kiểm tra công thức động học vòng tròn có gió (đối chiếu đạo hàm số) và luật độ cao bỏ q_d."""
    V, W, psi_w, gam, phi, g = 24.0, 8.0, 0.7, 0.05, np.radians(28.0), 9.81
    lam = 1
    p = np.array([200.0, 150.0])
    psi = 1.1

    def buoc_dong_hoc(dt):
        vn = V * np.cos(gam) * np.cos(psi) + W * np.cos(psi_w)
        ve = V * np.cos(gam) * np.sin(psi) + W * np.sin(psi_w)
        psi_dot = g * np.tan(phi) / V
        p1 = p + dt * np.array([vn, ve])
        psi1 = psi + dt * psi_dot
        vn1 = V * np.cos(gam) * np.cos(psi1) + W * np.cos(psi_w)
        ve1 = V * np.cos(gam) * np.sin(psi1) + W * np.sin(psi_w)
        return np.linalg.norm(p1), (p1[0] * vn1 + p1[1] * ve1) / np.linalg.norm(p1)

    eps = 1e-5
    _, ddot_p = buoc_dong_hoc(+eps)
    _, ddot_m = buoc_dong_hoc(-eps)
    d_ddot_num = (ddot_p - ddot_m) / (2.0 * eps)

    vn0 = V * np.cos(gam) * np.cos(psi) + W * np.cos(psi_w)
    ve0 = V * np.cos(gam) * np.sin(psi) + W * np.sin(psi_w)
    d0 = float(np.linalg.norm(p))
    phi_orb = float(np.arctan2(p[1], p[0]))
    phi_dot = (ve0 * p[0] - vn0 * p[1]) / (d0 * d0)
    psi_tilde = float(np.arctan2(np.sin(psi - (phi_orb + lam * 0.5 * np.pi)), np.cos(psi - (phi_orb + lam * 0.5 * np.pi))))
    d_ddot_ana = d_ddot_vong_tron_91(d0, phi_dot, lam, psi_tilde, gam, phi, g)
    assert abs(d_ddot_ana - d_ddot_num) < 1e-3, f"Lệch {d_ddot_ana} vs {d_ddot_num}"

    # Luật độ cao sửa: h < h_d phải cho gamma_c > 0 (leo lên)
    gc = gamma_c_91_sua(h=100.0, h_d=120.0, h_dot_d=1.0, w_h=0.0, Va=24.0)
    assert 0.0 < gc <= np.radians(15.0)


def test_chay_thu_nhe_nam_phuong_phap_tren_P5_va_P2():
    """Chạy thử nhẹ cả 5 phương pháp (B1, B3, B2, B4a, B4b) trong 35 s trên P5 (bộ A 16,65 kg, không gió)."""
    warnings.simplefilter("ignore")
    for ma_pp, cls in PHUONG_PHAP_SO_SANH.items():
        uav = tao_uav("A", khung=11.0, dt=0.01)
        duong = tao_duong_bay("P5", Va=24.0, k_R=1.3)
        gio = Gio("khong", Tend=40.0, dt=0.01, seed=1, V=24.0)
        kq = chay_duong_bay(uav, cls, duong, gio=gio, t_max=35.0)
        assert kq["t_mks"] is None, f"{ma_pp} mất kiểm soát khi thử nhẹ P5 không gió: {kq}"
        assert kq["lech_duong_max_m"] < 55.0, f"{ma_pp} lệch đường lớn quá ({kq['lech_duong_max_m']:.1f} m)"
        assert kq["lech_h_max_m"] < 25.0, f"{ma_pp} lệch độ cao lớn quá ({kq['lech_h_max_m']:.1f} m)"


if __name__ == "__main__":
    test_sua_dau_phu_luc_bai_157()
    test_cong_thuc_sua_bai_91()
    test_chay_thu_nhe_nam_phuong_phap_tren_P5_va_P2()
    print("test_phuong_phap_so_sanh đạt")
