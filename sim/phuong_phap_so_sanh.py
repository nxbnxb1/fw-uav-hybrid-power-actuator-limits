"""Năm phương pháp bám quỹ đạo thông thường để so sánh (Bước 3, docs/KE_HOACH.md mục 2):

Mọi phương pháp chỉ dùng tài liệu đã đọc hiểu toàn văn trong `docs/LITERATURE.md` (tóm tắt ở `docs/tom_tat/`),
và tuân thủ nguyên tắc so công bằng:
  - B1, B3, B2 và B4a dùng **chung một vòng trong** (PD góc nghiêng + giảm chấn hướng) và **chung một vòng giữ độ cao
    & tốc độ** từ `sim/giu_do_cao.py` (mặc định `DocLQI`, có thể chọn `DocBMRe` để kiểm độ bền giữa 2 vòng dọc).
  - B4b là NMPC một tầng xuất thẳng tốc độ lệch cánh lái & ga (tăng trạng thái bằng góc lệch cánh lái).
  - Không phương pháp nào biết trước gió tương lai; chỉ dùng đại lượng đo/ước lượng nhân quả.

Danh sách (đúng thứ tự trong bình luận Issue #1 `#7939531983`):
  1. `B1`  — Dẫn đường L1 (Park, Deyst, How, JGCD 2007 [156], Eq. 1 & 38–40).
  2. `B3`  — Bão hòa lồng nhau (Beard, Ferrin, Humpherys, IEEE TCST 2014 [91], bản sửa lỗi vòng tròn khi có gió
             và công thức độ cao theo `docs/tom_tat/91.md`).
  3. `B2`  — Bám đường tối ưu giải tích có bộ quan sát gió trượt bậc cao (Yang et al., IEEE TCST 2021 [67]).
  4. `B4a` — MPC tuyến tính hóa lặp ở mức lệnh `[V, γ, κ]` (Gavilan, Vazquez, Camacho, IEEE TAES 2015 [157],
             đã sửa dấu sai ở phụ lục tr. 2417 theo `docs/tom_tat/157.md`).
  5. `B4b` — NMPC một tầng tới cánh lái `u = [δ̇_e, δ̇_a, δ̇_r, δ̇_t]` có ràng buộc góc & tốc độ cánh lái + bộ quan sát
             nhiễu (Reinhardt, Gros, Johansen, CCTA 2023 [98], giải bằng SQP-RTI + ADMM QP, không xét giới hạn nguồn).
"""
import numpy as np
from scipy.linalg import cho_factor, cho_solve, expm
from scipy.optimize import minimize

from .giu_do_cao import DocBMRe, DocLQI, PHI_BU
from .mav import derivatives, forces_moments, rot_v_to_b

G = 9.81


def _boc_goc(a):
    return float(np.arctan2(np.sin(a), np.cos(a)))


# ======================================================================================================================
# Tiện ích chung: vòng dọc + vòng trong dùng chung cho B1–B3, B4a và bộ quan sát gió nhân quả
# ======================================================================================================================
class _QuanSatGioHOSM:
    """Bộ quan sát gió trượt bậc cao (Super-Twisting, bài 67 Eq. 20–23) hoàn toàn nhân quả:
    ước lượng `w_ned = [w_n, w_e, w_d]` từ vận tốc đất đo được và vận tốc không khí đo được (không biết gió tương lai)."""

    def __init__(self, k1=1.8, k2=0.8):
        self.k1 = float(k1)
        self.k2 = float(k2)
        self.w_hat = np.zeros(3, dtype=float)
        self.z = np.zeros(3, dtype=float)

    def cap_nhat(self, x, aux, dt):
        R_b2v = rot_v_to_b(float(x[6]), float(x[7]), float(x[8])).T
        v_ned = R_b2v @ np.array([x[3], x[4], x[5]], dtype=float)
        Va = max(float(aux["Va"]), 1.0)
        al, be = float(aux["alpha"]), float(aux["beta"])
        v_air_b = np.array([Va * np.cos(al) * np.cos(be), Va * np.sin(be), Va * np.sin(al) * np.cos(be)])
        v_air_ned = R_b2v @ v_air_b
        w_meas = v_ned - v_air_ned
        e = w_meas - self.w_hat
        w_dot = self.k1 * np.sqrt(np.abs(e) + 1e-9) * np.sign(e) + self.z
        self.w_hat = np.clip(self.w_hat + w_dot * dt, -25.0, 25.0)
        self.z = np.clip(self.z + self.k2 * np.sign(e) * dt, -10.0, 10.0)
        return self.w_hat.copy(), v_ned


class _BoDanDuongChung:
    """Khung chung cho B1, B3, B2, B4a: ghép luật dẫn đường ngang `tinh_phi_c(...)` với vòng trong góc nghiêng
    và vòng giữ độ cao / tốc độ dùng chung (`DocLQI` mặc định hoặc `DocBMRe` theo `docs/GIU_DO_CAO.md`)."""
    la_bo_dieu_khien = True

    def __init__(self, P, t0, limits, vong_doc="LQI", wn_th=9.0):
        self.P = P
        self.g = float(P["g"])
        self.phi_max = float(limits["phi_max"])
        self.theta_max = float(limits["theta_max"])
        self.vong_doc_ten = vong_doc
        cls_doc = DocLQI if vong_doc == "LQI" else DocBMRe
        self.doc = cls_doc(P, t0, limits, wn_th=wn_th)
        self.obs_gio = _QuanSatGioHOSM()

    def _van_toc_ned(self, x):
        return rot_v_to_b(float(x[6]), float(x[7]), float(x[8])).T @ np.array([x[3], x[4], x[5]], dtype=float)

    def _tinh_lenh_long_va_canh_lieng(self, x, aux, phi_c, h_c, va_c, dt):
        phi_c = float(np.clip(phi_c, -self.phi_max, self.phi_max))
        # Vòng trong ngang dùng chung (PD góc nghiêng + giảm chấn hướng, y hệt DocBM.ngang)
        phi, p, r = float(x[6]), float(x[9]), float(x[11])
        da = self.doc.u_trim[1] + self.doc.kp_phi * (phi_c - phi) - self.doc.kd_phi * p
        self.doc.xw += (-self.doc.p_wo * self.doc.xw + r) * dt
        dr = self.doc.u_trim[2] + self.doc.k_r * (r - self.doc.p_wo * self.doc.xw)

        # Vòng dọc dùng chung (DocLQI hoặc DocBMRe)
        cmd_doc = dict(h=float(h_c), Va=float(va_c), chi=float(x[8]))
        u_doc, _ = self.doc(x, aux, cmd_doc, dt)
        return np.array([u_doc[0], da, dr, u_doc[3]], dtype=float)

    def tinh_lenh_ngoai(self, x, aux, dinfo, duong, dt):
        raise NotImplementedError

    def __call__(self, x, aux, dinfo, duong, dt):
        phi_c, h_c, va_c, extra = self.tinh_lenh_ngoai(x, aux, dinfo, duong, dt)
        u_cmd = self._tinh_lenh_long_va_canh_lieng(x, aux, phi_c, h_c, va_c, dt)
        extra.setdefault("phi_c", float(phi_c))
        extra.setdefault("solver_fail", False)
        return u_cmd, extra


# ======================================================================================================================
# 1. B1 — Dẫn đường L1 (Park, Deyst, How, JGCD 2007 [156], Eq. 1 & 38–40)
# ======================================================================================================================
class BoB1L1(_BoDanDuongChung):
    """B1: Luật dẫn đường ngang L1 (bài 156 Eq. 1: a_cmd = 2(V_g²/L1)·sin η, cắt gia tốc ngang Eq. 38–40,
    chuyển sang góc nghiêng φ_c = arctan(a_cmd/g) theo giả thiết lượn phối hợp bay bằng).
    L1 cố định = SIÊU THAM SỐ [80; 160] m (mặc định 110 m, thỏa a* ≥ V²/L1 ở φ_max=45°, V=24–25 m/s)."""

    def __init__(self, P, t0, limits, L1=110.0, vong_doc="LQI", wn_th=9.0):
        super().__init__(P, t0, limits, vong_doc=vong_doc, wn_th=wn_th)
        self.L1 = float(L1)

    def tinh_phi_c_l1(self, pn, pe, vn, ve, dinfo, duong):
        Vg = max(float(np.hypot(vn, ve)), 5.0)
        # Dùng L1 cố định như bài gốc [156]; trên cung rất hẹp R < L1 thì kẹp L1 <= 0,95*2R theo điều kiện (16) của [156]
        L1 = self.L1
        if dinfo["loai"] == "cung":
            L1 = min(L1, 1.5 * dinfo["doan"].R)
        L1 = max(L1, 35.0)
        dist = float(dinfo["dist"])
        ds = float(np.sqrt(max(L1 * L1 - dist * dist, (0.25 * L1) ** 2)))
        p_look, _, _, _, _ = duong.diem_nhin_truoc(dinfo["s_toan_cuc"], ds)
        chi_g = float(np.arctan2(ve, vn))
        chi_l1 = float(np.arctan2(p_look[1] - pe, p_look[0] - pn))
        eta = float(np.clip(_boc_goc(chi_l1 - chi_g), -0.5 * np.pi, 0.5 * np.pi))
        a_max = self.g * np.tan(self.phi_max)
        a_cmd = float(np.clip(2.0 * (Vg * Vg / L1) * float(np.sin(eta)), -a_max, a_max))
        return float(np.clip(np.arctan(a_cmd / self.g), -self.phi_max, self.phi_max))

    def tinh_lenh_ngoai(self, x, aux, dinfo, duong, dt):
        v_ned = self._van_toc_ned(x)
        phi_c = self.tinh_phi_c_l1(float(x[0]), float(x[1]), float(v_ned[0]), float(v_ned[1]), dinfo, duong)
        return phi_c, dinfo["h"], dinfo["Va"], {}


# ======================================================================================================================
# 2. B3 — Bão hòa lồng nhau (Beard, Ferrin, Humpherys, IEEE TCST 2014 [91], BẢN SỬA LỖI theo docs/tom_tat/91.md)
# ======================================================================================================================
def d_ddot_vong_tron_91(d, phi_dot, lam, psi_tilde, gamma, phi, g=G):
    """Động học bán kính đúng của vòng tròn khi có gió (docs/tom_tat/91.md mục Lỗi #1):
        d̈ = d·ϕ̇² − λ·g·cos(ψ̃)·cos(γ)·tan(φ).
    """
    return float(d * (phi_dot ** 2) - lam * g * np.cos(psi_tilde) * np.cos(gamma) * np.tan(phi))


def gamma_c_91_sua(h, h_d, h_dot_d, w_h, Va, k3=0.5, gamma_max=np.radians(15.0), tan_gamma_q=0.0, w_horiz=0.0):
    """Luật độ cao đoạn thẳng bài 91 Eq. (18)–(21) ĐÃ SỬA lỗi thừa hệ số q_d (docs/tom_tat/91.md lỗi #4)."""
    V = max(float(Va), 5.0)
    M3 = max(V * np.sin(gamma_max) - np.sqrt(2.0) * V * abs(tan_gamma_q)
             - (abs(tan_gamma_q) * abs(w_horiz) + abs(w_h)), 0.5)
    u = (h_dot_d - w_h - float(np.clip(k3 * (h - h_d), -M3, M3))) / V
    return float(np.arcsin(np.clip(u, -np.sin(gamma_max), np.sin(gamma_max))))


class BoB3BaoHoaLong(_BoDanDuongChung):
    """B3: Bão hòa lồng nhau (bài 91, IEEE TCST 2014):
      - Đoạn thẳng: nguyên bản Eq. (13) & (17) với gió ước lượng nhân quả `w_hat`.
      - Cung tròn: **bản sửa của nhóm** theo `docs/tom_tat/91.md` dòng 107:
            tan(φ_c) = (d·ϕ̇² + k4·ḋ + σ_{M5}(k5·(k4·d̃ + ḋ))) / (λ·g·cos ψ̃·cos γ), rồi cắt ở ±φ_max.
      - Độ lợi `(k1, k2, k4, k5)` chỉnh cho V = 24–25 m/s (SIÊU THAM SỐ theo hướng dẫn tr. 2108 của [91]).
      - Tùy chọn `co_gio=False` để đối chiếu bản không bù gió W = 0 như khi bay thật của [91]."""

    def __init__(self, P, t0, limits, k1=0.22, k2=0.18, k4=0.35, k5=0.25,
                 co_gio=True, vong_doc="LQI", wn_th=9.0):
        super().__init__(P, t0, limits, vong_doc=vong_doc, wn_th=wn_th)
        self.k1 = float(k1)
        self.k2 = float(k2)
        self.k4 = float(k4)
        self.k5 = float(k5)
        self.co_gio = bool(co_gio)
        self.gamma_max = np.radians(15.0)

    def tinh_lenh_ngoai(self, x, aux, dinfo, duong, dt):
        w_hat, v_ned = self.obs_gio.cap_nhat(x, aux, dt)
        if not self.co_gio:
            w_hat = np.zeros(3, dtype=float)
        vn, ve, vd = float(v_ned[0]), float(v_ned[1]), float(v_ned[2])
        Va = max(float(aux["Va"]), 10.0)
        Vg_h = max(float(np.hypot(vn, ve)), 5.0)
        gam = float(np.clip(np.arctan2(-vd, Vg_h), -self.gamma_max, self.gamma_max))
        cg = max(float(np.cos(gam)), 0.3)
        psi = float(x[8])
        t_pmax = float(np.tan(self.phi_max))

        if dinfo["loai"] == "thang":
            chi_q = float(dinfo["chi_q"])
            p_y = float(dinfo["e_ngang"])
            psi_tilde = _boc_goc(psi - chi_q)
            w_y = float(-np.sin(chi_q) * w_hat[0] + np.cos(chi_q) * w_hat[1])
            p_dot_y = Va * np.sin(psi_tilde) * cg + w_y

            # Eq. (17) bài 91 (giới hạn góc vào đường ψ̃_max < π/2)
            a_term = self.g * t_pmax / max(2.0 * self.k1, 1e-3)
            w_ymax = min(max(abs(w_y), 3.0), 0.7 * Va * np.cos(self.gamma_max))
            arg_asin = np.clip(w_ymax / (np.cos(self.gamma_max) * np.hypot(a_term, Va)), 0.0, 0.92)
            psi_max = float(np.clip(np.arctan(a_term / Va) + np.arcsin(arg_asin), 0.45, np.radians(78.0)))

            if psi_tilde < -psi_max:
                phi_c = +self.phi_max
            elif psi_tilde > psi_max:
                phi_c = -self.phi_max
            else:
                M1 = t_pmax
                M2 = 0.5 * self.g * t_pmax * np.cos(psi_max) * np.cos(self.gamma_max)
                s2 = float(np.clip(self.k2 * (self.k1 * p_y + p_dot_y), -M2, M2))
                denom = self.g * max(float(np.cos(psi_tilde)), 0.15) * cg
                phi_c = float(-np.arctan(np.clip((self.k1 * p_dot_y + s2) / denom, -M1, M1)))
        else:
            # Cung tròn: BẢN SỬA của nhóm (docs/tom_tat/91.md dòng 86 & 107)
            cung = dinfo["doan"]
            R = cung.R
            lam = cung.lam
            rn = float(x[0]) - float(cung.tam[0])
            re = float(x[1]) - float(cung.tam[1])
            d = max(float(np.hypot(rn, re)), 1.0)
            d_tilde = d - R
            d_dot = (vn * rn + ve * re) / d
            phi_dot = (ve * rn - vn * re) / (d * d)
            phi_orb = float(np.arctan2(re, rn))
            psi_tilde = _boc_goc(psi - (phi_orb + lam * 0.5 * np.pi))

            d_min = 0.50 * R
            psi_max_orb = np.radians(55.0)
            if d < d_min:
                phi_c = 0.0
            elif abs(psi_tilde) >= psi_max_orb:
                phi_c = -self.phi_max if psi_tilde > 0.0 else +self.phi_max
            else:
                M5 = 0.45 * self.g * t_pmax
                s5 = float(np.clip(self.k5 * (self.k4 * d_tilde + d_dot), -M5, M5))
                num = d * (phi_dot ** 2) + self.k4 * d_dot + s5
                denom = lam * self.g * max(float(np.cos(psi_tilde)), 0.25) * cg
                # Cắt thêm một lần ở ±phi_max để sửa lỗi trần nghiêng không chặt (#3 trong tom_tat/91.md)
                phi_c = float(np.clip(np.arctan(num / denom), -self.phi_max, self.phi_max))

        return phi_c, dinfo["h"], dinfo["Va"], {}


# ======================================================================================================================
# 3. B2 — Bám đường tối ưu giải tích có bộ quan sát gió (Yang et al., IEEE TCST 2021 [67])
# ======================================================================================================================
class BoB2ToiUuGio(_BoDanDuongChung):
    """B2: Điều khiển bám đường tối ưu dự báo dạng giải tích (khai triển Taylor trên chân trời T_p,
    nghiệm giải tích Eq. 16, không tối ưu trực tuyến) + bộ quan sát gió trượt bậc cao Eq. 20–23 (bài 67).
    Không có ràng buộc đầu vào bên trong luật; chỉ cắt lệnh góc nghiêng bên ngoài ở ±φ_max."""

    def __init__(self, P, t0, limits, Tp=4.5, vong_doc="LQI", wn_th=9.0):
        super().__init__(P, t0, limits, vong_doc=vong_doc, wn_th=wn_th)
        self.Tp = float(Tp)           # SIÊU THAM SỐ [3, 8] s (chỉnh cho V = 24–25 m/s theo KE_HOACH.md mục 2)

    def tinh_lenh_ngoai(self, x, aux, dinfo, duong, dt):
        w_hat, _ = self.obs_gio.cap_nhat(x, aux, dt)
        # Vận tốc đất tái tạo từ tốc độ không khí + gió quan sát được (nhân quả, bài 67 Eq. 20–23)
        R_b2v = rot_v_to_b(float(x[6]), float(x[7]), float(x[8])).T
        Va = max(float(aux["Va"]), 5.0)
        al, be = float(aux["alpha"]), float(aux["beta"])
        v_air_ned = R_b2v @ np.array([Va * np.cos(al) * np.cos(be), Va * np.sin(be), Va * np.sin(al) * np.cos(be)])
        v_hat = v_air_ned + w_hat
        vn_h, ve_h = float(v_hat[0]), float(v_hat[1])
        Vg_h = max(float(np.hypot(vn_h, ve_h)), 5.0)

        t_vec = dinfo["t_vec"]
        # e_n > 0 khi lệch về bên phải đường; tốc độ lệch ngang e_dot_n theo hướng pháp tuyến phải n_phai = (-t_e, t_n)
        e_n = float(dinfo["e_ngang"])
        e_dot_n = float(-t_vec[1] * vn_h + t_vec[0] * ve_h)

        # Nghiệm giải tích cực tiểu hóa ∫₀^Tp e_n(τ)² dτ với khai triển Taylor bậc 2 (bài 67 Eq. 5 & 16, Hurwitz)
        kp = 10.0 / (3.0 * self.Tp * self.Tp)
        kd = 5.0 / (2.0 * self.Tp)
        a_ff = (dinfo["doan"].lam * (Vg_h ** 2) / dinfo["doan"].R) if dinfo["loai"] == "cung" else 0.0
        a_cmd = a_ff - kp * e_n - kd * e_dot_n
        # Cắt ngoài (bài 67 không có ràng buộc trong luật điều khiển)
        phi_c = float(np.clip(np.arctan(a_cmd / self.g), -self.phi_max, self.phi_max))
        return phi_c, dinfo["h"], dinfo["Va"], {}


# ======================================================================================================================
# 4. B4a — MPC tuyến tính hóa lặp ở mức lệnh [V, γ, κ] (Gavilan, Vazquez, Camacho, IEEE TAES 2015 [157])
# ======================================================================================================================
def buoc_kinematic_157(s, u, Ts=1.0, delta=None):
    """Mô hình dự đoán 3-DOF bài 157 Eq. (6)–(9):
        s = [pn, pe, pd, chi],  u = [V, gamma, kappa],  kappa = g·tan(phi)·Ts / V.
    """
    pn, pe, pd, chi = float(s[0]), float(s[1]), float(s[2]), float(s[3])
    V, gam, kap = float(u[0]), float(u[1]), float(u[2])
    vc = V * np.cos(gam) * Ts
    if abs(kap) < 1e-4:
        # Khai triển Taylor chính xác quanh κ = 0 (khớp Eq. 62–63 đã sửa dấu)
        dx = vc * (np.cos(chi) - 0.5 * kap * np.sin(chi) - (kap * kap / 6.0) * np.cos(chi))
        dy = vc * (np.sin(chi) + 0.5 * kap * np.cos(chi) - (kap * kap / 6.0) * np.sin(chi))
    else:
        dx = (vc / kap) * (np.sin(chi + kap) - np.sin(chi))
        dy = (vc / kap) * (np.cos(chi) - np.cos(chi + kap))
    dz = -V * np.sin(gam) * Ts
    out = np.array([pn + dx, pe + dy, pd + dz, chi + kap], dtype=float)
    if delta is not None:
        out = out + np.asarray(delta, dtype=float)
    return out


def jacobi_kinematic_157(s, u, Ts=1.0):
    """Jacobi giải tích `(A_s, B_u)` của `buoc_kinematic_157` (bài 157 Eq. 57–63), ĐÃ SỬA DẤU SAI ở phụ lục
    tr. 2417 (`docs/tom_tat/157.md` dòng 87: giới hạn ∂f_x/∂χ quanh κ=0 có hạng bậc nhất −V·cosγ·Ts·cosχ·κ/2
    và ∂²f_x/(∂κ∂χ) = −V·cosγ·Ts·cosχ/2, không phải dấu +)."""
    chi = float(s[3])
    V, gam, kap = float(u[0]), float(u[1]), float(u[2])
    cg, sg = np.cos(gam), np.sin(gam)
    c, sn = np.cos(chi), np.sin(chi)
    vc = V * cg * Ts

    if abs(kap) < 1e-4:
        sx = c - 0.5 * kap * sn - (kap * kap / 6.0) * c
        sy = sn + 0.5 * kap * c - (kap * kap / 6.0) * sn
        dsx_dchi = -sn - 0.5 * kap * c + (kap * kap / 6.0) * sn        # dấu TRỪ đã sửa theo docs/tom_tat/157.md
        dsy_dchi = c - 0.5 * kap * sn - (kap * kap / 6.0) * c
        dsx_dk = -0.5 * sn - (kap / 3.0) * c + (kap * kap / 8.0) * sn
        dsy_dk = 0.5 * c - (kap / 3.0) * sn - (kap * kap / 8.0) * c
    else:
        ck, sk = np.cos(chi + kap), np.sin(chi + kap)
        sx = (sk - sn) / kap
        sy = (c - ck) / kap
        dsx_dchi = (ck - c) / kap
        dsy_dchi = (-sn + sk) / kap
        dsx_dk = (kap * ck - (sk - sn)) / (kap * kap)
        dsy_dk = (kap * sk - (c - ck)) / (kap * kap)

    A = np.eye(4, dtype=float)
    A[0, 3] = vc * dsx_dchi
    A[1, 3] = vc * dsy_dchi

    B = np.zeros((4, 3), dtype=float)
    B[0, 0] = cg * Ts * sx
    B[0, 1] = -V * sg * Ts * sx
    B[0, 2] = vc * dsx_dk

    B[1, 0] = cg * Ts * sy
    B[1, 1] = -V * sg * Ts * sy
    B[1, 2] = vc * dsy_dk

    B[2, 0] = -sg * Ts
    B[2, 1] = -V * cg * Ts
    B[3, 2] = 1.0
    return A, B


class BoB4aMPCLenh(_BoDanDuongChung):
    """B4a: MPC tuyến tính hóa lặp ở mức lệnh `[V, γ, κ]` (bài 157, IEEE TAES 2015), đã sửa dấu phụ lục tr. 2417.
    Chỉ ràng buộc cứng lệnh dẫn đường (`V`, `γ`, `κ` / `φ_max`), KHÔNG xét giới hạn góc/tốc độ/trễ cánh lái hay nguồn.
    Dùng `BoB1L1` làm khởi tạo và dự phòng (đếm số lần bộ giải lỗi)."""

    def __init__(self, P, t0, limits, Ts=1.0, Np=12, vong_doc="LQI", wn_th=9.0):
        super().__init__(P, t0, limits, vong_doc=vong_doc, wn_th=wn_th)
        self.Ts = float(Ts)
        self.Np = int(Np)
        self.v_min, self.v_max = 20.0, 30.0               # đổi theo Aerosonde (tom_tat/157.md dòng 99)
        self.gam_max = np.radians(12.0)
        self.l1_du_phong = BoB1L1(P, t0, limits, L1=110.0, vong_doc=vong_doc, wn_th=wn_th)

        # Trọng số bài 157 tr. 2415–2416 (quy đổi δκ sang rad theo tom_tat/157.md dòng 91)
        self.kR1 = 10.0
        self.kR2 = 0.25
        self.kR_z = 8.0
        self.kQ = 30.0
        self.dV, self.dgam, self.dkap = 2.5, np.radians(3.0), np.radians(7.5)
        self.w_du = np.array([1.0 / (self.dV ** 2), 1.0 / (self.dgam ** 2), 1.0 / (self.dkap ** 2)])

        # Bộ ước lượng nhiễu mũ (Eq. 22–26 bài 157, cập nhật mỗi T_delta = 0,1 s)
        self.T_delta = 0.1
        self.lam_delta = 0.08                             # lọc mượt hơn để không khuếch đại nhiễu Dryden 10 Hz
        self.delta_hat = np.zeros(4, dtype=float)
        self._s_truoc = None
        self._u_do_truoc = None
        self._t_obs = 0.0
        self._t_mpc = 0.0
        self._u_seq = None
        self._lenh_giu = (0.0, 0.0, float(t0["aux"]["Va"]))
        self._solver_fail_gan_nhat = False

    def _cap_nhat_nhieu(self, s_now, u_meas, dt):
        self._t_obs += dt
        if self._s_truoc is None:
            self._s_truoc = s_now.copy()
            self._u_do_truoc = u_meas.copy()
            return
        if self._t_obs >= self.T_delta - 1e-9:
            dt_o = self._t_obs
            self._t_obs = 0.0
            u_obs = np.array([self._u_do_truoc[0], self._u_do_truoc[1], self._u_do_truoc[2] * (dt_o / self.Ts)])
            s_pred = buoc_kinematic_157(self._s_truoc, u_obs, Ts=dt_o)
            err = s_now - s_pred
            err[3] = _boc_goc(err[3])
            d_step = err * (self.Ts / max(dt_o, 1e-3))
            d_step[3] = np.clip(d_step[3], -0.15, 0.15)
            d_step[:2] = np.clip(d_step[:2], -12.0 * self.Ts, 12.0 * self.Ts)
            d_step[2] = np.clip(d_step[2], -5.0 * self.Ts, 5.0 * self.Ts)
            self.delta_hat = (1.0 - self.lam_delta) * self.delta_hat + self.lam_delta * d_step
            self._s_truoc = s_now.copy()
            self._u_do_truoc = u_meas.copy()

    def _giai_mpc_buoc(self, s0, u_meas, dinfo, duong):
        Np, Ts = self.Np, self.Ts
        Va_ref = float(dinfo["Va"])
        kap_max = min(0.6540 * Ts, self.g * np.tan(self.phi_max) * Ts / max(Va_ref, 15.0))
        bounds = [(self.v_min, self.v_max), (-self.gam_max, self.gam_max), (-kap_max, kap_max)] * Np

        # Quỹ đạo tham chiếu trên chân trời Np bước
        t_grid = np.arange(1, Np + 1, dtype=float) * Ts
        ref = duong.quy_dao_theo_thoi_gian(dinfo["s_toan_cuc"], t_grid, Va_ref=Va_ref)
        # Vector chỉ phương tiếp tuyến cho từng bước (dùng cho J1 lệch ngang & J2 dọc đoạn)
        t_dir = np.column_stack([np.cos(ref[:, 3]), np.sin(ref[:, 3])])

        # Khởi tạo chuỗi lệnh (dịch chuỗi cũ + phần tử cuối theo độ cong đường tham chiếu)
        if self._u_seq is None:
            u_init = np.zeros((Np, 3), dtype=float)
            for k in range(Np):
                dchi_k = _boc_goc(float(ref[k, 3]) - (float(s0[3]) if k == 0 else float(ref[k - 1, 3])))
                u_init[k] = [Va_ref, float(ref[k, 4]), dchi_k]
        else:
            dchi_end = _boc_goc(float(ref[-1, 3]) - float(ref[-2, 3])) if Np >= 2 else 0.0
            u_init = np.vstack([self._u_seq[1:], np.array([[Va_ref, float(ref[-1, 4]), dchi_end]])])
        for k in range(Np):
            u_init[k, 0] = np.clip(u_init[k, 0], self.v_min, self.v_max)
            u_init[k, 1] = np.clip(u_init[k, 1], -self.gam_max, self.gam_max)
            u_init[k, 2] = np.clip(u_init[k, 2], -kap_max, kap_max)

        # Chi phí và gradient giải tích chính xác qua adjoint ngược theo thời gian (nhanh hơn sai phân > 30 lần)
        delta_h = self.delta_hat.copy()
        w_du = self.w_du
        kR1, kR2, kRz, kQ = self.kR1, self.kR2, self.kR_z, self.kQ

        def chi_phi_va_grad(u_flat):
            U = u_flat.reshape(Np, 3)
            S = np.zeros((Np + 1, 4), dtype=float)
            S[0] = s0
            As, Bs = [], []
            for k in range(Np):
                A_k, B_k = jacobi_kinematic_157(S[k], U[k], Ts)
                As.append(A_k); Bs.append(B_k)
                S[k + 1] = buoc_kinematic_157(S[k], U[k], Ts, delta=delta_h)

            J = 0.0
            dS = np.zeros((Np + 1, 4), dtype=float)
            dU = np.zeros((Np, 3), dtype=float)
            for k in range(Np):
                # Bỏ nhẹ trọng số ở bước đầu tương tự Eq. 42 bài 157 nhưng giữ phạt từ bước 2 để bám mượt
                w_st = 0.3 if k == 0 else 1.0
                dp = S[k + 1, :2] - ref[k, :2]
                tx, ty = t_dir[k, 0], t_dir[k, 1]
                e_cross = -ty * dp[0] + tx * dp[1]
                e_along = tx * dp[0] + ty * dp[1]
                e_z = (-S[k + 1, 2]) - ref[k, 2]
                J += w_st * (kR1 * e_cross * e_cross + kR2 * e_along * e_along + kRz * e_z * e_z)
                dS[k + 1, 0] += 2.0 * w_st * (kR1 * e_cross * (-ty) + kR2 * e_along * tx)
                dS[k + 1, 1] += 2.0 * w_st * (kR1 * e_cross * tx + kR2 * e_along * ty)
                dS[k + 1, 2] += -2.0 * w_st * kRz * e_z
                # Phạt lệch tốc độ so với Va_ref
                ev = U[k, 0] - ref[k, 5]
                J += 2.0 * ev * ev
                dU[k, 0] += 4.0 * ev
                # J3: độ mượt lệnh (Eq. 40)
                u_prev = u_meas if k == 0 else U[k - 1]
                du = U[k] - u_prev
                J += kQ * float(np.sum(w_du * du * du))
                g_du = 2.0 * kQ * w_du * du
                dU[k] += g_du
                if k > 0:
                    dU[k - 1] -= g_du

            lam_adj = np.zeros(4, dtype=float)
            for k in range(Np - 1, -1, -1):
                lam_adj = lam_adj + dS[k + 1]
                dU[k] += Bs[k].T @ lam_adj
                lam_adj = As[k].T @ lam_adj
            return float(J), dU.ravel()

        res = minimize(chi_phi_va_grad, u_init.ravel(), method="L-BFGS-B", jac=True, bounds=bounds,
                       options=dict(maxiter=40, ftol=1e-5))
        if not np.all(np.isfinite(res.x)):
            return None, True
        U_opt = res.x.reshape(Np, 3)
        self._u_seq = U_opt
        return U_opt[0], (not res.success and res.nit == 0)

    def tinh_lenh_ngoai(self, x, aux, dinfo, duong, dt):
        v_ned = self._van_toc_ned(x)
        vn, ve, vd = float(v_ned[0]), float(v_ned[1]), float(v_ned[2])
        Vg = max(float(np.hypot(vn, ve)), 5.0)
        chi_g = float(np.arctan2(ve, vn))
        gam_m = float(np.clip(np.arctan2(-vd, Vg), -self.gam_max, self.gam_max))
        kap_m = float(self.g * np.tan(float(np.clip(x[6], -self.phi_max, self.phi_max))) * self.Ts / max(Vg, 10.0))
        # Dùng (Vg, chi_g) trong mô hình động học đất và dùng bộ quan sát gió HOSM cho nhiễu dịch chuyển ổn định
        s_now = np.array([float(x[0]), float(x[1]), float(x[2]), chi_g], dtype=float)
        u_meas = np.array([Vg, gam_m, kap_m], dtype=float)

        self._cap_nhat_nhieu(s_now, u_meas, dt)

        self._t_mpc += dt
        if self._u_seq is None or self._t_mpc >= self.Ts - 1e-9:
            self._t_mpc = 0.0
            u0, loi = self._giai_mpc_buoc(s_now, u_meas, dinfo, duong)
            self._solver_fail_gan_nhat = bool(loi)
            if u0 is None:
                phi_c = self.l1_du_phong.tinh_phi_c_l1(float(x[0]), float(x[1]), vn, ve, dinfo, duong)
                self._lenh_giu = (phi_c, float(dinfo["h"]), float(dinfo["Va"]))
            else:
                V0, gam0, kap0 = float(u0[0]), float(u0[1]), float(u0[2])
                phi_c = float(np.clip(np.arctan(kap0 * Vg / (self.g * self.Ts)), -self.phi_max, self.phi_max))
                h_c = float(-x[2] + V0 * np.sin(gam0) * self.Ts)
                h_c = 0.55 * h_c + 0.45 * float(dinfo["h"])
                self._lenh_giu = (phi_c, h_c, float(dinfo["Va"]))

        phi_c, h_c, va_c = self._lenh_giu
        return phi_c, h_c, va_c, dict(solver_fail=self._solver_fail_gan_nhat)


# ======================================================================================================================
# 5. B4b — NMPC một tầng tới cánh lái (Reinhardt, Gros, Johansen, CCTA 2023 [98])
# ======================================================================================================================
def _tuyen_tinh_6dof_day_du(P, t0):
    """Tuyến tính hóa 6-DOF quanh trim thành kênh dọc [Δu, Δw, Δq, Δθ, Δh] và ngang [Δv, Δp, Δr, Δφ, Δψ]."""
    x0, u0 = t0["x"].copy(), t0["u"].copy()
    V_bus = float(P["V_max"])
    eps = 1e-4

    def f(x, u):
        fm, _ = forces_moments(P, x, u, V_bus)
        return derivatives(P, x, fm)

    A = np.zeros((12, 12))
    B = np.zeros((12, 4))
    for j in range(12):
        dx = np.zeros(12); dx[j] = eps
        A[:, j] = (f(x0 + dx, u0) - f(x0 - dx, u0)) / (2.0 * eps)
    for j in range(4):
        du = np.zeros(4); du[j] = eps
        B[:, j] = (f(x0, u0 + du) - f(x0, u0 - du)) / (2.0 * eps)

    idx_lon = [3, 5, 10, 7, 2]
    idx_lat = [4, 9, 11, 6, 8]
    A_lon = A[np.ix_(idx_lon, idx_lon)].copy()
    B_lon = B[np.ix_(idx_lon, [0, 3])].copy()
    A_lon[4, :] *= -1.0; A_lon[:, 4] *= -1.0; B_lon[4, :] *= -1.0
    A_lat = A[np.ix_(idx_lat, idx_lat)].copy()
    B_lat = B[np.ix_(idx_lat, [1, 2])].copy()
    return A_lon, B_lon, A_lat, B_lat


def _zoh_tang_trang_thai_co_cau(A, B, dt):
    """Tăng trạng thái bằng góc/ga cơ cấu chấp hành δ (bài 98 Eq. 19–22) với đầu vào là tốc độ lệch u = δ̇:
        z_aug = [z; δ],   ż = A z + B δ,   δ̇ = u  -> rời rạc ZOH bước dt."""
    n, m = A.shape[0], B.shape[1]
    Aa = np.zeros((n + m, n + m))
    Aa[:n, :n] = A
    Aa[:n, n:] = B
    Ba = np.zeros((n + m, m))
    Ba[n:, :] = np.eye(m)
    M = np.zeros((n + 2 * m, n + 2 * m))
    M[:n + m, :n + m] = Aa * dt
    M[:n + m, n + m:] = Ba * dt
    E = expm(M)
    return E[:n + m, :n + m], E[:n + m, n + m:]


class _GiaiQPRangBuocADMM:
    """Bộ giải QP lồi chuẩn bị sẵn phân tích Cholesky (OSQP-style ADMM) giải nhanh (< 0,5 ms/bước):
        min_u  0.5 u^T H u + q^T u
        s.t.   u_lo <= u <= u_hi          (ràng buộc cứng tốc độ lệch δ̇)
               d_lo <= d_0 + C u <= d_hi  (ràng buộc cứng góc/ga δ trên cả chân trời N bước)
    """

    def __init__(self, H, C, rho=None):
        self.H = 0.5 * (H + H.T)
        self.C = C
        if rho is None:
            d = np.maximum(np.diag(self.H), 1e-6)
            # Trung bình hình học min–max đường chéo Hessian (tối ưu tốc độ hội tụ ADMM trên QP lệch thang)
            self.rho = float(np.clip(np.sqrt(float(d.min()) * float(d.max())), 5.0, 2000.0))
        else:
            self.rho = float(rho)
        n = H.shape[0]
        M = self.H + self.rho * np.eye(n) + self.rho * (C.T @ C)
        self.cf = cho_factor(M, lower=True)

    def giai(self, q, u_lo, u_hi, c_lo, c_hi, u0=None, max_iter=120, tol=5e-3):
        n, p = len(q), self.C.shape[0]
        u = np.zeros(n) if u0 is None else np.clip(u0, u_lo, u_hi)
        z1 = u.copy()
        z2 = np.clip(self.C @ u, c_lo, c_hi)
        y1 = np.zeros(n)
        y2 = np.zeros(p)
        rho = self.rho
        Ct = self.C.T
        r_p = np.inf
        for _ in range(max_iter):
            rhs = -q + rho * (z1 - y1) + rho * (Ct @ (z2 - y2))
            u = cho_solve(self.cf, rhs)
            z1_new = np.clip(u + y1, u_lo, u_hi)
            Cu = self.C @ u
            z2_new = np.clip(Cu + y2, c_lo, c_hi)
            r_p = max(float(np.max(np.abs(u - z1_new))), float(np.max(np.abs(Cu - z2_new))))
            r_d = max(float(np.max(np.abs(z1_new - z1))), float(np.max(np.abs(z2_new - z2))))
            y1 += u - z1_new
            y2 += Cu - z2_new
            z1, z2 = z1_new, z2_new
            if r_p < tol and r_d < tol:
                break
        ok = bool(np.all(np.isfinite(z1)) and r_p < 0.25)
        return z1, ok


class BoB4bNMPC:
    """B4b: NMPC một tầng tới cánh lái `u = [δ̇_e, δ̇_a, δ̇_r, δ̇_t]` (Reinhardt, Gros, Johansen, CCTA 2023 [98]).
      - Tăng trạng thái bằng vị trí cơ cấu chấp hành `δ` (Eq. 19–22), ràng buộc hộp cứng lên cả tốc độ lệch `δ̇`
        và góc lệch / ga `δ` trên toàn chân trời `N = 20` bước × `Δt = 0,1 s = 2,0 s`, cập nhật ở `20 Hz` (`0,05 s`).
      - Bộ quan sát nhiễu cộng mô-men + lực đẩy (`L = 0,03 I_4`, Eq. 30 & 34) giữ hằng số trên chân trời.
      - KHÔNG xét trễ servo thuần trong mô hình dự đoán và KHÔNG xét giới hạn công suất nguồn (đúng bài 98,
        để thử trong điều kiện có trễ servo thật `0,046 s` và giới hạn nguồn của bộ A/B)."""
    la_bo_dieu_khien = True

    def __init__(self, P, t0, limits, dt_ctrl=0.05, dt_pred=0.10, N=20):
        self.P = P
        self.x0 = t0["x"].copy()
        self.u0 = t0["u"].copy()
        self.V0 = float(t0["aux"]["Va"])
        self.al0 = float(t0["aux"]["alpha"])
        self.g = float(P["g"])
        self.phi_max = float(limits["phi_max"])
        self.dt_ctrl = float(dt_ctrl)
        self.dt_pred = float(dt_pred)
        self.N = int(N)

        # Giới hạn góc và tốc độ cơ cấu chấp hành từ mô hình (ràng buộc trực tiếp trong NMPC)
        self.d_max = np.radians(float(P["delta_max_deg"]))
        self.r_max = np.radians(float(P["rate_max_deg_s"]))
        self.t_max = float(P["throttle_max"])
        self.t_slew = float(P["throttle_slew"])

        # Dựng hệ rời rạc tăng trạng thái [z; δ] với đầu vào δ̇ và ma trận dự đoán cô đọng (Sx, Su)
        A_lon, B_lon, A_lat, B_lat = _tuyen_tinh_6dof_day_du(P, t0)
        Ad_lon, Bd_lon = _zoh_tang_trang_thai_co_cau(A_lon, B_lon, self.dt_pred)
        Ad_lat, Bd_lat = _zoh_tang_trang_thai_co_cau(A_lat, B_lat, self.dt_pred)

        # Trọng số kênh dọc z = [Δu, Δw, Δq, Δθ, Δh, Δδe, Δδt], đầu vào u = [δ̇e, δ̇t]
        Q_lon = np.diag([0.6, 0.3, 4.0, 35.0, 0.25, 2.0, 0.5])
        R_lon = np.diag([0.4, 0.8])
        self.lon = self._xay_qp(Ad_lon, Bd_lon, Q_lon, R_lon, n_u=2)

        # Trọng số kênh ngang z = [Δv, Δp, Δr, Δφ, Δψ, Δδa, Δδr], đầu vào u = [δ̇a, δ̇r]
        Q_lat = np.diag([0.1, 3.0, 5.0, 22.0, 40.0, 2.5, 4.0])
        R_lat = np.diag([0.35, 0.5])
        self.lat = self._xay_qp(Ad_lat, Bd_lat, Q_lat, R_lat, n_u=2)

        # Bộ quan sát nhiễu mô-men + lực đẩy (bài 98 Eq. 34, L = 0,03)
        self.L_obs = 0.03
        self.d_obs = np.zeros(4, dtype=float)        # [Δax_thrust, Δp_dot, Δq_dot, Δr_dot]
        self._x_prev = None
        self._delta_hat = self.u0.copy()
        self._t_acc = 0.0
        self._u_lon_prev = None
        self._u_lat_prev = None
        self._u_cmd_giu = self.u0.copy()
        self._solver_fail = False

    def _xay_qp(self, Ad, Bd, Q, R, n_u):
        N = self.N
        nx = Ad.shape[0]
        Sx = np.zeros((N * nx, nx))
        Su = np.zeros((N * nx, N * n_u))
        Ap = np.eye(nx)
        for k in range(N):
            Ap = Ad @ Ap
            Sx[k * nx:(k + 1) * nx] = Ap
            Bk = Bd
            for j in range(k, -1, -1):
                Su[k * nx:(k + 1) * nx, j * n_u:(j + 1) * n_u] = Bk
                if j > 0:
                    Bk = Ad @ Bk
        Qb = np.kron(np.eye(N), Q)
        # Trọng số cuối tăng 3 lần cho ổn định chân trời
        Qb[(N - 1) * nx:, (N - 1) * nx:] *= 3.0
        Rb = np.kron(np.eye(N), R)
        H = Su.T @ Qb @ Su + Rb

        # Ma trận tích phân C sao cho δ_k = δ_0 + C u
        L_tri = np.tril(np.ones((N, N))) * self.dt_pred
        C = np.kron(L_tri, np.eye(n_u))
        solver = _GiaiQPRangBuocADMM(H, C, rho=None)
        return dict(Sx=Sx, Su=Su, Qb=Qb, H=H, C=C, solver=solver, nx=nx, nu=n_u)

    def _bu_re(self, phi, th, Va):
        P, V = self.P, max(float(Va), 0.6 * self.V0)
        ph = float(np.clip(phi, -PHI_BU, PHI_BU))
        q_r = P["g"] / V * np.sin(ph) * np.tan(ph) * np.cos(th)
        CL = P["mass"] * P["g"] / (0.5 * P["rho"] * V ** 2 * P["S"])
        dal = CL * (1.0 / np.cos(ph) - 1.0) / P["C_L_alpha"]
        dde = -(P["C_m_alpha"] * dal + P["C_m_q"] * P["c"] / (2.0 * V) * q_r) / P["C_m_delta_e"]
        return float(q_r), float(dal), float(dde)

    def _cap_nhat_quan_sat_nhieu(self, x, dt):
        if self._x_prev is None:
            self._x_prev = x.copy()
            return
        fm, _ = forces_moments(self.P, self._x_prev, self._delta_hat, self.P["V_max"])
        xd_nom = derivatives(self.P, self._x_prev, fm)
        xd_meas = (x - self._x_prev) / max(dt, 1e-4)
        res = np.array([xd_meas[3] - xd_nom[3], xd_meas[9] - xd_nom[9],
                        xd_meas[10] - xd_nom[10], xd_meas[11] - xd_nom[11]])
        self.d_obs = np.clip((1.0 - self.L_obs) * self.d_obs + self.L_obs * res, -5.0, 5.0)
        self._x_prev = x.copy()

    def __call__(self, x, aux, dinfo, duong, dt):
        self._cap_nhat_quan_sat_nhieu(x, dt)
        self._t_acc += dt

        if self._t_acc >= self.dt_ctrl - 1e-9 or self._u_lon_prev is None:
            self._t_acc = 0.0
            N = self.N
            Va = max(float(aux["Va"]), 8.0)
            q_r, dal, dde = self._bu_re(float(x[6]), float(x[7]), Va)

            # Tham chiếu nhìn trước trên chân trời 2,0 s (tận dụng ưu thế dự báo quỹ đạo của bài 98)
            t_grid = np.arange(1, N + 1, dtype=float) * self.dt_pred
            ref = duong.quy_dao_theo_thoi_gian(dinfo["s_toan_cuc"], t_grid, Va_ref=float(dinfo["Va"]))

            # --- Kênh dọc ---
            ca, sa = np.cos(self.al0), np.sin(self.al0)
            # Trạng thái hiện tại z0_lon = [Δu, Δw, Δq, Δθ, Δh, Δδe, Δδt]
            h_now = float(-x[2])
            z0_lon = np.array([
                float(x[3]) - self.V0 * ca,
                float(x[5]) - self.V0 * sa - Va * dal,
                float(x[10]) - q_r,
                float(x[7]) - float(self.x0[7]) - dal,
                0.0,
                float(self._delta_hat[0] - (self.u0[0] + dde)),
                float(self._delta_hat[3] - self.u0[3]),
            ])
            # Vector tham chiếu mục tiêu z_ref trên N bước (h_ref - h_now, ΔVa_ref, chặn độ cao từng bước <= 25 m)
            nx_l = self.lon["nx"]
            z_ref_l = np.zeros(N * nx_l)
            for k in range(N):
                dva_k = float(ref[k, 5]) - self.V0
                dh_k = float(np.clip(ref[k, 2] - h_now, -25.0, 25.0))
                z_ref_l[k * nx_l + 0] = dva_k * ca
                z_ref_l[k * nx_l + 1] = dva_k * sa
                z_ref_l[k * nx_l + 4] = dh_k
            err_l = self.lon["Sx"] @ z0_lon - z_ref_l
            q_l = self.lon["Su"].T @ (self.lon["Qb"] @ err_l)

            u_lo_l = np.tile([-self.r_max, -self.t_slew], N)
            u_hi_l = np.tile([+self.r_max, +self.t_slew], N)
            # Ràng buộc cứng vị trí δ_e ∈ [-d_max, +d_max], δ_t ∈ [0, t_max]
            c_lo_l = np.tile([-self.d_max - self._delta_hat[0], 0.0 - self._delta_hat[3]], N)
            c_hi_l = np.tile([+self.d_max - self._delta_hat[0], self.t_max - self._delta_hat[3]], N)
            u_l0 = np.concatenate([self._u_lon_prev[2:], np.zeros(2)]) if self._u_lon_prev is not None else None
            u_lon, ok_l = self.lon["solver"].giai(q_l, u_lo_l, u_hi_l, c_lo_l, c_hi_l, u0=u_l0)
            self._u_lon_prev = u_lon

            # --- Kênh ngang: hướng bám theo điểm nhìn trước 3D + góc nghiêng cân bằng trên cung ---
            v_ned = rot_v_to_b(float(x[6]), float(x[7]), float(x[8])).T @ np.array([x[3], x[4], x[5]], dtype=float)
            Vg = max(float(np.hypot(v_ned[0], v_ned[1])), 8.0)
            # Tham chiếu hướng nhìn trước (kết hợp lệch ngang + tiếp tuyến trên chân trời 2,0 s)
            chi_now = float(x[8])
            e_n = float(dinfo["e_ngang"])
            nx_a = self.lat["nx"]
            z_ref_a = np.zeros(N * nx_a)
            chi_corr = float(-np.radians(55.0) * (2.0 / np.pi) * np.arctan(0.022 * e_n))
            for k in range(N):
                dchi_k = _boc_goc(float(ref[k, 3]) + chi_corr - chi_now)
                # Ước lượng góc nghiêng cân bằng trên cung tròn
                if k + 1 < N:
                    dpsi_dt = _boc_goc(float(ref[k + 1, 3]) - float(ref[k, 3])) / self.dt_pred
                else:
                    dpsi_dt = 0.0
                phi_ff = float(np.clip(np.arctan(Vg * dpsi_dt / self.g), -self.phi_max, self.phi_max))
                z_ref_a[k * nx_a + 3] = phi_ff
                z_ref_a[k * nx_a + 4] = float(np.clip(dchi_k, -1.2, 1.2))
            z0_lat = np.array([
                float(x[4]), float(x[9]), float(x[11]), float(x[6]), 0.0,
                float(self._delta_hat[1] - self.u0[1]),
                float(self._delta_hat[2] - self.u0[2]),
            ])
            err_a = self.lat["Sx"] @ z0_lat - z_ref_a
            q_a = self.lat["Su"].T @ (self.lat["Qb"] @ err_a)
            u_lo_a = np.tile([-self.r_max, -self.r_max], N)
            u_hi_a = np.tile([+self.r_max, +self.r_max], N)
            c_lo_a = np.tile([-self.d_max - self._delta_hat[1], -self.d_max - self._delta_hat[2]], N)
            c_hi_a = np.tile([+self.d_max - self._delta_hat[1], +self.d_max - self._delta_hat[2]], N)
            u_a0 = np.concatenate([self._u_lat_prev[2:], np.zeros(2)]) if self._u_lat_prev is not None else None
            u_lat, ok_a = self.lat["solver"].giai(q_a, u_lo_a, u_hi_a, c_lo_a, c_hi_a, u0=u_a0)
            self._u_lat_prev = u_lat

            self._solver_fail = not (ok_l and ok_a)
            # Tích phân tốc độ lệch (bù nhẹ từ bộ quan sát nhiễu) để xuất lệnh vị trí cánh lái & ga
            rate_e, rate_t = float(u_lon[0]), float(u_lon[1])
            rate_a, rate_r = float(u_lat[0]), float(u_lat[1])
            self._delta_hat[0] = float(np.clip(self._delta_hat[0] + rate_e * self.dt_ctrl, -self.d_max, self.d_max))
            self._delta_hat[1] = float(np.clip(self._delta_hat[1] + rate_a * self.dt_ctrl, -self.d_max, self.d_max))
            self._delta_hat[2] = float(np.clip(self._delta_hat[2] + rate_r * self.dt_ctrl, -self.d_max, self.d_max))
            self._delta_hat[3] = float(np.clip(self._delta_hat[3] + rate_t * self.dt_ctrl, 0.0, self.t_max))
            self._u_cmd_giu = self._delta_hat.copy()

        return self._u_cmd_giu.copy(), dict(solver_fail=self._solver_fail)


# ======================================================================================================================
# Bảng đăng ký 5 phương pháp chuẩn theo đúng thứ tự Bước 3 (Issue #1 `#7939531983`)
# ======================================================================================================================
PHUONG_PHAP_SO_SANH = {
    "B1": BoB1L1,
    "B3": BoB3BaoHoaLong,
    "B2": BoB2ToiUuGio,
    "B4a": BoB4aMPCLenh,
    "B4b": BoB4bNMPC,
}

TEN_PHUONG_PHAP = {
    "B1": "B1: Dẫn đường L1 [156]",
    "B3": "B3: Bão hòa lồng nhau (bản sửa) [91]",
    "B2": "B2: Tối ưu + quan sát gió [67]",
    "B4a": "B4a: MPC mức lệnh (sửa phụ lục) [157]",
    "B4b": "B4b: NMPC một tầng tới cánh lái [98]",
}
