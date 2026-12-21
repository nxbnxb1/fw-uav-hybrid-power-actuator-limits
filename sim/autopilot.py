"""Bộ lái tự động cơ sở: đóng vòng liên tiếp theo BM Ch. 6, hệ số khuếch đại từ BM Eqs. 6.1-6.15 tại điểm trim,
đầu ra có bão hòa và chống bão hòa tích phân kiểu tính ngược như trong BM Phụ lục C.2.1. Chỉ là cơ sở: nghiên cứu sẽ thay thế nó."""
import numpy as np


class PI:
    def __init__(self, kp, ki, lo, hi):
        self.kp, self.ki, self.lo, self.hi, self.I = kp, ki, lo, hi, 0.0

    def __call__(self, e, dt, ff=0.0):
        self.I += e * dt
        u = ff + self.kp * e + self.ki * self.I
        us = float(np.clip(u, self.lo, self.hi))
        if abs(self.ki) > 1e-6:
            self.I += (us - u) / self.ki          # tính ngược, BM Phụ lục C.2.1
        return us


class Autopilot:
    def __init__(self, P, trim, limits, wn_th=15.0, tu_bao_ve_wn=False, gamma_wn=1.15):
        x, u = trim["x"], trim["u"]
        Va = trim["aux"]["Va"]
        rho, S, b, c, Jy = P["rho"], P["S"], P["b"], P["c"], P["Jy"]
        qb = 0.5 * rho * Va ** 2
        Cpp = P["G3"] * P["C_ell_p"] + P["G4"] * P["C_n_p"]
        Cpda = P["G3"] * P["C_ell_delta_a"] + P["G4"] * P["C_n_delta_a"]
        a_phi1 = -qb * S * b * Cpp * b / (2 * Va)                     # BM Eq. 5.22-5.23
        a_phi2 = qb * S * b * Cpda
        a_th1 = -qb * c * S / Jy * P["C_m_q"] * c / (2 * Va)          # BM tr.79
        a_th2 = -qb * c * S / Jy * P["C_m_alpha"]
        a_th3 = qb * c * S / Jy * P["C_m_delta_e"]
        wn_phi, z_phi = 12.0, 0.9                                      # THIẾT KẾ
        self.kp_phi = wn_phi ** 2 / a_phi2                             # BM Eq. 6.1-6.2
        self.kd_phi = (2 * z_phi * wn_phi - a_phi1) / a_phi2
        wn_chi = wn_phi / 25                                           # THIẾT KẾ tách dải thông (BM: W_chi > 5)
        self.chi = PI(2 * 0.9 * wn_chi * Va / 9.81, wn_chi ** 2 * Va / 9.81,
                      -limits["phi_max"], limits["phi_max"])           # BM Eq. 6.5-6.6
        if tu_bao_ve_wn and a_th2 > 0.0:
            # Tùy chọn chống đổi dấu kp_θ (results/chan_doan_kp_theta.md): giữ K_θDC >= 1 - 1/gamma_wn^2 > 0
            wn_th = max(float(wn_th), float(gamma_wn) * float(np.sqrt(a_th2)))
        z_th = 0.8                                                     # THIẾT KẾ; wn_th^2 phải lớn hơn a_th2 (BM tr.~100)
        self.kp_th = (wn_th ** 2 - a_th2) / a_th3                      # BM Eq. 6.9-6.11
        self.kd_th = (2 * z_th * wn_th - a_th1) / a_th3
        K_dc = self.kp_th * a_th3 / wn_th ** 2
        wn_h = wn_th / 15
        self.h = PI(2 * 0.9 * wn_h / (K_dc * Va), wn_h ** 2 / (K_dc * Va),
                    -limits["theta_max"], limits["theta_max"])         # BM Eq. 6.12-6.13
        self.V = PI(0.05, 0.02, 0.0, 1.0)                              # hệ số khuếch đại THIẾT KẾ, giới hạn ga BM tr.55
        self.k_r, self.p_wo, self.xw = 0.196, 0.45, 0.0                # giảm chấn hướng, BM tr.105-109 (giá trị Aerosonde)
        self.u_trim = u.copy()
        self.th_trim = x[7]

    def __call__(self, x, aux, cmd, dt):
        phi, th, chi = x[6], x[7], x[8]
        p, q, r = x[9], x[10], x[11]
        h = -x[2]
        e_chi = np.arctan2(np.sin(cmd["chi"] - chi), np.cos(cmd["chi"] - chi))
        phi_c = self.chi(e_chi, dt)
        th_c = self.h(cmd["h"] - h, dt, ff=self.th_trim)
        de = self.u_trim[0] + self.kp_th * (th_c - th) - self.kd_th * q
        da = self.u_trim[1] + self.kp_phi * (phi_c - phi) - self.kd_phi * p
        self.xw += (-self.p_wo * self.xw + r) * dt                     # bộ lọc washout k_r s/(s + p_wo)
        dr = self.u_trim[2] + self.k_r * (r - self.p_wo * self.xw)
        dt_ = self.V(cmd["Va"] - aux["Va"], dt, ff=self.u_trim[3])
        return np.array([de, da, dr, dt_]), dict(phi_c=phi_c, th_c=th_c)
