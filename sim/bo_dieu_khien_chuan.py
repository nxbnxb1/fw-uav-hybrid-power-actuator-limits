"""Các bộ điều khiển bay thông thường (không xét giới hạn cơ cấu chấp hành và nguồn) phục vụ chứng minh
Luận điểm A (Issue #1 bổ sung mục 2): gặp điều kiện khó tăng dần thì bộ điều khiển thông thường hỏng.

Ba bộ điều khiển chuẩn hóa trên cùng giao diện `(x, aux, cmd, dt) -> (u_cmd, info)`:
1. `BoLaiBM`: bộ mốc sách giáo khoa Beard & McLain Ch. 6 (ω_n = 9 rad/s, vòng tách kênh có chống bão hòa,
   dẫn đường bám đường thẳng BM Ch. 10).
2. `BoLaiPX4`: bộ điều khiển kiểu PX4 — TECS tổng năng lượng (Lambregts [107], PX4 [104], ước lượng tốc độ
   năng lượng có lọc mượt tránh khuếch đại nhiễu gió tần cao) + dẫn đường ngang phi tuyến L1 (Park–Deyst–How / PX4 [104])
   + lập lịch hệ số vòng trong theo tốc độ khí `(V_ref / V_a)²` (PX4 [104]).
3. `BoLaiMPCKhongRangBuoc`: bộ điều khiển dự đoán tuyến tính hóa không xét ràng buộc cơ cấu chấp hành/nguồn
   (finite-horizon receding-horizon discrete LQR/MPC trên mô hình 6 bậc tự do tuyến tính hóa quanh điểm trim
   không có trễ/giới hạn cánh lái/giới hạn công suất; giải đúng bằng đệ quy Riccati ngược trên chân trời N_p = 40 bước = 2,0 s).

Hỗ trợ bám đường gấp khúc nhiều góc liên tiếp (`DuongZicZac`: đường chữ Z với 2 góc rẽ ngược chiều Δχ và −Δχ)
để kiểm thử trục rẽ gắt / đổi hướng liên tiếp.
"""
import numpy as np
from scipy.linalg import expm

from sim.autopilot import Autopilot, PI
from sim.mav import forces_moments, derivatives, rot_v_to_b

G = 9.81


def _boc_goc(a):
    """Đưa góc (rad) về khoảng (−π, π]."""
    return float(np.arctan2(np.sin(a), np.cos(a)))


class DuongZicZac:
    """Đường bay chữ Z gồm 3 đoạn thẳng và 2 góc rẽ ngược chiều liên tiếp (w0 → w1 → w2 → w3),
    góc đổi hướng +Δχ (rẽ trái) tại w1 rồi −Δχ (rẽ phải) tại w2, khoảng cách giữa hai góc L_giua [m].
    Cung cấp cả dẫn đường BM Ch. 10 (chi_c_bm), dẫn đường PX4 L1 (phi_c_l1) và đo sai lệch đường ngang (lech_duong)."""

    def __init__(self, dchi_deg, L1=220.0, L_giua=200.0, L_cuoi=2500.0, chi_inf_deg=60.0, k_path=0.025,
                 l1_period=17.0, l1_damping=0.75):
        self.dchi_deg = float(dchi_deg)
        a = -np.radians(self.dchi_deg)                       # rẽ trái trước (χ giảm), sau đó rẽ phải trở lại hướng 0
        q0 = np.array([1.0, 0.0])
        q1 = np.array([np.cos(a), np.sin(a)])
        q2 = np.array([1.0, 0.0])
        self.w = [
            np.array([0.0, 0.0]),
            np.array([float(L1), 0.0]),
            np.array([float(L1), 0.0]) + float(L_giua) * q1,
            np.array([float(L1), 0.0]) + float(L_giua) * q1 + float(L_cuoi) * q2,
        ]
        self.q = [q0, q1, q2]
        self.L_seg = [float(L1), float(L_giua), float(L_cuoi)]
        self.chi_inf = np.radians(chi_inf_deg)
        self.k_path = float(k_path)
        self.l1_period = float(l1_period)
        self.l1_damping = float(l1_damping)
        self.doan = 0                                        # chỉ số đoạn đang bám: 0, 1, 2
        self.vet = []

    def _cap_nhat_doan(self, p):
        """Chuyển sang đoạn kế tiếp khi máy bay vượt mặt phẳng vuông góc tại điểm góc w[doan+1]."""
        while self.doan < 2 and float((p - self.w[self.doan + 1]) @ self.q[self.doan]) >= 0.0:
            self.doan += 1

    def chi_c_bm(self, pn, pe):
        """Dẫn đường đường thẳng theo BM Eq. 10.8 (χ_c = χ_q − χ_∞ (2/π) atan(k_path · e_py))."""
        p = np.array([float(pn), float(pe)])
        self.vet.append(p)
        self._cap_nhat_doan(p)
        r, q = self.w[self.doan], self.q[self.doan]
        chi_q = float(np.arctan2(q[1], q[0]))
        e_py = -np.sin(chi_q) * (p[0] - r[0]) + np.cos(chi_q) * (p[1] - r[1])
        return chi_q - self.chi_inf * (2.0 / np.pi) * float(np.arctan(self.k_path * e_py))

    def phi_c_l1(self, pn, pe, vn, ve, g=G, phi_max=np.radians(45.0)):
        """Dẫn đường ngang phi tuyến L1 kiểu PX4 (Park–Deyst–How 2004 / PX4 FW_L1_CONTROL [104]):
            L1 = (1/π) · ζ_L1 · T_L1 · V_g,   a_s = 2 · V_g² / L1 · sin(η),   φ_c = atan(a_s / g).
        """
        p = np.array([float(pn), float(pe)])
        self.vet.append(p)
        self._cap_nhat_doan(p)
        Vg = max(float(np.hypot(vn, ve)), 5.0)
        L1 = max(25.0, (1.0 / np.pi) * self.l1_damping * self.l1_period * Vg)

        a, b, q, Lseg = self.w[self.doan], self.w[self.doan + 1], self.q[self.doan], self.L_seg[self.doan]
        rel = p - a
        s = float(rel @ q)
        e_vec = rel - s * q
        e_xt = float(np.linalg.norm(e_vec))
        # Chọn điểm nhìn trước cách vị trí hình chiếu một đoạn沿 đoạn thẳng (hoặc chuyển nhẹ sang đoạn kế khi gần góc)
        ds = float(np.sqrt(max(L1 * L1 - e_xt * e_xt, (0.3 * L1) ** 2)))
        s_look = s + ds
        if s_look <= Lseg or self.doan == 2:
            p_look = a + min(s_look, Lseg) * q
        else:
            du = s_look - Lseg
            p_look = b + min(du, self.L_seg[self.doan + 1]) * self.q[self.doan + 1]

        chi_g = float(np.arctan2(ve, vn))
        chi_l1 = float(np.arctan2(p_look[1] - p[1], p_look[0] - p[0]))
        eta = float(np.clip(_boc_goc(chi_l1 - chi_g), -0.5 * np.pi, 0.5 * np.pi))
        a_s = 2.0 * (Vg * Vg / L1) * float(np.sin(eta))
        return float(np.clip(np.arctan(a_s / g), -phi_max, phi_max))

    def lech_duong(self, P):
        """Khoảng cách vuông góc nhỏ nhất từ mỗi điểm trong P (N×2) tới đường gấp khúc w0→w1→w2→w3 [m]."""
        P = np.asarray(P, dtype=float)
        if P.size == 0:
            return np.zeros(0, dtype=float)
        ds = []
        for a, q, L in zip(self.w[:3], self.q, self.L_seg):
            s = np.clip((P - a) @ q, 0.0, L)
            d = np.linalg.norm(P - (a + s[:, None] * q), axis=1)
            ds.append(d)
        return np.minimum(np.minimum(ds[0], ds[1]), ds[2])


# ======================================================================================================================
# 1. Bộ mốc BM Ch. 6 (ωn = 9 rad/s)
# ======================================================================================================================
class BoLaiBM(Autopilot):
    """Bộ lái tự động mốc BM Ch. 6 (ωn = 9 rad/s), hỗ trợ thêm dẫn đường đường gấp khúc DuongZicZac."""

    def __init__(self, P, trim, limits, wn_th=9.0, duong=None):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.duong = duong

    def __call__(self, x, aux, cmd, dt):
        if self.duong is not None:
            c = dict(cmd)
            c["chi"] = self.duong.chi_c_bm(x[0], x[1])
            return super().__call__(x, aux, c, dt)
        return super().__call__(x, aux, cmd, dt)


# ======================================================================================================================
# 2. Bộ điều khiển kiểu PX4: TECS cải tiến + dẫn đường L1 + lập lịch hệ số (25/V)²
# ======================================================================================================================
# SIÊU THAM SỐ bộ kiểu PX4 (chỉnh trên điều kiện danh định để bám mượt ở không gió và gió nhẹ, công bằng theo [111]):
PX4_V_REF = 25.0          # m/s, tốc độ tham chiếu lập lịch hệ số (25/V)² (PX4 [104])
PX4_TAU_H = 5.0           # s, SIÊU THAM SỐ [3, 8] s: hằng số thời gian vòng độ cao TECS
PX4_TAU_V = 4.0           # s, SIÊU THAM SỐ [2, 6] s: hằng số thời gian vòng tốc độ TECS
PX4_TAU_VA_LOC = 1.2      # s, SIÊU THAM SỐ [0.5, 2.0] s: hằng số lọc tốc độ khí ước lượng V̇ (tránh nhiễu gió 1–3 Hz)
PX4_H_DOT_MAX = 4.5       # m/s, SIÊU THAM SỐ: giới hạn lệnh tốc độ leo/hạ (cho phép theo lệnh leo gắt tới 4 m/s)
PX4_V_DOT_MAX = 2.0       # m/s², SIÊU THAM SỐ: giới hạn gia tốc tốc độ khí lệnh
PX4_KP_E, PX4_KI_E = 2.2, 0.55     # SIÊU THAM SỐ: PI tổng năng lượng riêng -> ga
PX4_FF_E = 1.6                     # SIÊU THAM SỐ: feedforward leo -> ga (ứng với ~+0,19 ga khi γ = 0,12 rad)
PX4_KP_B, PX4_KI_B = 1.15, 0.30    # SIÊU THAM SỐ: PI phân bố năng lượng riêng -> góc chúc ngóc θ_c
PX4_L1_PERIOD = 17.0      # s, mặc định PX4 FW_L1_PERIOD [104]
PX4_L1_DAMPING = 0.75     # -, mặc định PX4 FW_L1_DAMPING [104]


class BoLaiPX4(Autopilot):
    """Bộ điều khiển kiểu PX4: TECS tổng năng lượng (Lambregts [107], PX4 [104]) + dẫn đường ngang L1 +
    lập lịch hệ số vòng trong `(V_ref / V_a)²`. Không xét giới hạn tốc độ/trễ servo hay giới hạn công suất nguồn."""

    def __init__(self, P, trim, limits, wn_th=9.0, duong=None):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.g = float(P["g"])
        self.phi_max = float(limits["phi_max"])
        self.theta_max = float(limits["theta_max"])
        self.duong = duong
        self.pi_E = PI(PX4_KP_E, PX4_KI_E, 0.0, 1.0)
        self.pi_B = PI(PX4_KP_B, PX4_KI_B, -self.theta_max, self.theta_max)
        self._va_loc = float(trim["aux"]["Va"])
        self._va_loc_truoc = self._va_loc
        self._vdot_loc = 0.0

    def __call__(self, x, aux, cmd, dt):
        phi, th, chi = float(x[6]), float(x[7]), float(x[8])
        p, q, r = float(x[9]), float(x[10]), float(x[11])
        h = float(-x[2])
        Va = max(float(aux["Va"]), 5.0)

        # Vận tốc mặt đất NED (v_n, v_e, v_d) để tính chính xác h_dot quán tính và dẫn đường L1
        v_ned = rot_v_to_b(phi, th, chi).T @ np.array([x[3], x[4], x[5]], dtype=float)
        vn, ve, h_dot = float(v_ned[0]), float(v_ned[1]), float(-v_ned[2])
        Vg = max(float(np.hypot(vn, ve)), 5.0)

        # Lập lịch hệ số vòng trong kiểu PX4: nhân (V_ref / Va)² (kẹp [0,4; 2,5] tránh bùng khi thất tốc)
        scale = float(np.clip((PX4_V_REF / max(Va, 12.0)) ** 2, 0.4, 2.5))

        # --- Kênh ngang: dẫn đường L1 (đường gấp khúc hoặc lệnh hướng) ---
        if self.duong is not None:
            phi_c = self.duong.phi_c_l1(x[0], x[1], vn, ve, g=self.g, phi_max=self.phi_max)
        else:
            L1 = max(25.0, (1.0 / np.pi) * PX4_L1_DAMPING * PX4_L1_PERIOD * Vg)
            chi_g = float(np.arctan2(ve, vn))
            eta = float(np.clip(_boc_goc(float(cmd["chi"]) - chi_g), -0.5 * np.pi, 0.5 * np.pi))
            a_s = 2.0 * (Vg * Vg / L1) * float(np.sin(eta))
            phi_c = float(np.clip(np.arctan(a_s / self.g), -self.phi_max, self.phi_max))

        da = self.u_trim[1] + scale * (self.kp_phi * (phi_c - phi) - self.kd_phi * p)
        self.xw += (-self.p_wo * self.xw + r) * dt
        dr = self.u_trim[2] + self.k_r * (r - self.p_wo * self.xw)

        # --- Kênh dọc: TECS có lọc mượt tốc độ khí (tránh vi phân thô nhiễu gió tần cao) ---
        a_va = min(dt / PX4_TAU_VA_LOC, 1.0)
        self._va_loc_truoc = self._va_loc
        self._va_loc += a_va * (Va - self._va_loc)
        vdot_raw = (self._va_loc - self._va_loc_truoc) / max(dt, 1e-6)
        self._vdot_loc += a_va * (float(np.clip(vdot_raw, -3.0, 3.0)) - self._vdot_loc)

        h_dot_c = float(np.clip((float(cmd["h"]) - h) / PX4_TAU_H, -PX4_H_DOT_MAX, PX4_H_DOT_MAX))
        v_dot_c = float(np.clip((float(cmd["Va"]) - self._va_loc) / PX4_TAU_V, -PX4_V_DOT_MAX, PX4_V_DOT_MAX))

        Va_ref = max(self._va_loc, 12.0)
        gam_c, gam = h_dot_c / Va_ref, h_dot / Va_ref
        gva_c, gva = v_dot_c / self.g, self._vdot_loc / self.g

        # Tổng năng lượng riêng -> ga
        e_E = (gam_c + gva_c) - (gam + gva)
        dt_ = self.pi_E(e_E, dt, ff=self.u_trim[3] + PX4_FF_E * gam_c)

        # Phân bố năng lượng riêng -> góc chúc ngóc θ_c (ưu tiên tốc độ khi ga bão hòa biên trên/dưới như PX4 TECS)
        ga_bao_hoa = (dt_ >= 0.995) or (dt_ <= 0.005)
        if ga_bao_hoa:
            e_B = 0.4 * (gam_c - gam) - 1.3 * (gva_c - gva)
        else:
            e_B = (gam_c - gam) - (gva_c - gva)
        th_c = self.pi_B(e_B, dt, ff=self.th_trim)

        de = self.u_trim[0] + scale * (self.kp_th * (th_c - th) - self.kd_th * q)
        return np.array([de, da, dr, dt_]), dict(phi_c=phi_c, th_c=th_c)


# ======================================================================================================================
# 3. Bộ điều khiển dự đoán tuyến tính hóa không xét ràng buộc (Unconstrained Finite-Horizon MPC)
# ======================================================================================================================
def _tuyen_tinh_hoa_6dof(P, trim, V_bus):
    """Tuyến tính hóa số mô hình 6 bậc tự do quanh điểm trim (không có trễ/giới hạn cơ cấu chấp hành & nguồn)
    thành hai hệ con tách kênh:
      - Dọc:   z_lon = [Δu, Δw, Δq, Δθ, Δh],       u_lon = [Δδ_e, Δδ_t]
      - Ngang: z_lat = [Δv, Δp, Δr, Δφ, Δψ],       u_lat = [Δδ_a, Δδ_r]
    """
    x0 = trim["x"].copy()
    u0 = trim["u"].copy()
    idx_lon = [3, 5, 10, 7, 2]           # chú ý x[2] = pd = -h -> đảo dấu dòng/cột thứ 4
    idx_lat = [4, 9, 11, 6, 8]
    u_lon_i = [0, 3]
    u_lat_i = [1, 2]
    eps_x, eps_u = 1e-4, 1e-4

    def f_state(x, u):
        fm, _ = forces_moments(P, x, u, V_bus)
        return derivatives(P, x, fm)

    # Jacobian toàn cục 12×12 và 12×4 bằng sai phân trung tâm
    A_full = np.zeros((12, 12))
    B_full = np.zeros((12, 4))
    for j in range(12):
        dx = np.zeros(12)
        dx[j] = eps_x
        A_full[:, j] = (f_state(x0 + dx, u0) - f_state(x0 - dx, u0)) / (2.0 * eps_x)
    for j in range(4):
        du = np.zeros(4)
        du[j] = eps_u
        B_full[:, j] = (f_state(x0, u0 + du) - f_state(x0, u0 - du)) / (2.0 * eps_u)

    A_lon = A_full[np.ix_(idx_lon, idx_lon)].copy()
    B_lon = B_full[np.ix_(idx_lon, u_lon_i)].copy()
    # Đổi tọa độ pd -> h = -pd (đảo dấu hàng 4 và cột 4 của A_lon, hàng 4 của B_lon)
    A_lon[4, :] *= -1.0
    A_lon[:, 4] *= -1.0
    B_lon[4, :] *= -1.0

    A_lat = A_full[np.ix_(idx_lat, idx_lat)].copy()
    B_lat = B_full[np.ix_(idx_lat, u_lat_i)].copy()
    return A_lon, B_lon, A_lat, B_lat


def _roi_rac_zoh(A, B, Ts):
    """Rời rạc hóa ZOH chính xác bằng ma trận hàm mũ khối [[A, B], [0, 0]] * Ts."""
    n, m = A.shape[0], B.shape[1]
    M = np.zeros((n + m, n + m))
    M[:n, :n] = A * Ts
    M[:n, n:] = B * Ts
    E = expm(M)
    return E[:n, :n], E[:n, n:]


def _giai_mpc_khong_rang_buoc(Ad, Bd, Q, R, Np=40):
    """Giải đúng bài toán MPC tuyến tính chân trời hữu hạn KHÔNG ràng buộc (N_p bước) bằng đệ quy Riccati ngược:
        min_{u_0..u_{Np-1}} sum (z_k^T Q z_k + u_k^T R u_k) + z_{Np}^T Q_f z_{Np}
    Trả về ma trận phản hồi tối ưu bước đầu K_mpc = (R + Bd^T P_1 Bd)^{-1} Bd^T P_1 Ad.
    """
    P = 5.0 * Q.copy()
    for _ in range(Np):
        BtP = Bd.T @ P
        K = np.linalg.solve(R + BtP @ Bd, BtP @ Ad)
        P = Q + Ad.T @ P @ (Ad - Bd @ K)
        P = 0.5 * (P + P.T)
    return K


class BoLaiMPCKhongRangBuoc:
    """MPC tuyến tính chân trời hữu hạn (N_p = 40 bước × 0,05 s = 2,0 s) KHÔNG xét giới hạn góc/tốc độ/trễ cánh lái
    và KHÔNG xét giới hạn công suất nguồn. Có thành phần tích phân (I_h, I_Va, I_χ) để triệt tiêu sai số xác lập ở
    điều kiện danh định, nhưng không có chống bão hòa hay ràng buộc biên — đúng đặc trưng MPC không xét giới hạn."""

    def __init__(self, P, trim, limits, dt_mpc=0.05, Np=40, duong=None):
        self.P = P
        self.x_trim = trim["x"].copy()
        self.u_trim = trim["u"].copy()
        self.Va_trim = float(trim["aux"]["Va"])
        self.alpha_trim = float(trim["aux"]["alpha"])
        self.duong = duong
        self.dt_mpc = float(dt_mpc)
        self.Np = int(Np)

        # Tuyến tính hóa tại điểm trim (bỏ qua mọi giới hạn servo, tốc độ ga và nguồn)
        A_lon, B_lon, A_lat, B_lat = _tuyen_tinh_hoa_6dof(P, trim, P["V_max"])

        # Tăng cường trạng thái tích phân dọc: z = [Δu, Δw, Δq, Δθ, Δh, I_h, I_Va]
        # d(I_h)/dt = Δh (với sai số h - h_c), d(I_Va)/dt = cos(α0)·Δu + sin(α0)·Δw (sai số Va - Va_c)
        ca, sa = np.cos(self.alpha_trim), np.sin(self.alpha_trim)
        Aa_lon = np.zeros((7, 7))
        Aa_lon[:5, :5] = A_lon
        Aa_lon[5, 4] = 1.0
        Aa_lon[6, 0] = ca
        Aa_lon[6, 1] = sa
        Ba_lon = np.zeros((7, 2))
        Ba_lon[:5, :] = B_lon
        Ad_lon, Bd_lon = _roi_rac_zoh(Aa_lon, Ba_lon, self.dt_mpc)

        # Trọng số SIÊU THAM SỐ (chỉnh cho bám mượt ở điều kiện danh định, không gió / gió nhẹ)
        Q_lon = np.diag([0.35, 0.15, 4.0, 25.0, 0.08, 0.008, 0.06])
        R_lon = np.diag([45.0, 6.0])
        self.K_lon = _giai_mpc_khong_rang_buoc(Ad_lon, Bd_lon, Q_lon, R_lon, self.Np)

        # Tăng cường trạng thái tích phân ngang: z = [Δv, Δp, Δr, Δφ, Δψ, I_ψ]
        Aa_lat = np.zeros((6, 6))
        Aa_lat[:5, :5] = A_lat
        Aa_lat[5, 4] = 1.0
        Ba_lat = np.zeros((6, 2))
        Ba_lat[:5, :] = B_lat
        Ad_lat, Bd_lat = _roi_rac_zoh(Aa_lat, Ba_lat, self.dt_mpc)

        Q_lat = np.diag([0.08, 2.5, 4.0, 12.0, 18.0, 1.2])
        R_lat = np.diag([22.0, 30.0])
        self.K_lat = _giai_mpc_khong_rang_buoc(Ad_lat, Bd_lat, Q_lat, R_lat, self.Np)

        self.I_h = 0.0
        self.I_va = 0.0
        self.I_chi = 0.0
        self._t_giu = 0.0
        self._u_giu = self.u_trim.copy()

    def __call__(self, x, aux, cmd, dt):
        h = float(-x[2])
        Va = float(aux["Va"])
        chi = float(x[8])
        chi_c = self.duong.chi_c_bm(x[0], x[1]) if self.duong is not None else float(cmd["chi"])

        e_h = h - float(cmd["h"])
        e_va = Va - float(cmd["Va"])
        e_chi = _boc_goc(chi - chi_c)

        # Tích phân sai số không chống bão hòa (giới hạn lỏng chỉ để tránh tràn số float)
        self.I_h = float(np.clip(self.I_h + e_h * dt, -300.0, 300.0))
        self.I_va = float(np.clip(self.I_va + e_va * dt, -80.0, 80.0))
        self.I_chi = float(np.clip(self.I_chi + e_chi * dt, -20.0, 20.0))

        # Giải cập nhật lệnh MPC theo chu kỳ mẫu dt_mpc = 0,05 s (20 Hz)
        if self._t_giu <= 1e-9 or self._t_giu >= self.dt_mpc - 1e-9:
            self._t_giu = 0.0
            ca, sa = np.cos(self.alpha_trim), np.sin(self.alpha_trim)
            Va_c = float(cmd["Va"])
            u_ref = Va_c * ca
            w_ref = Va_c * sa
            z_lon = np.array([
                float(x[3]) - u_ref,
                float(x[5]) - w_ref,
                float(x[10]),
                float(x[7]) - float(self.x_trim[7]),
                e_h,
                self.I_h,
                self.I_va,
            ])
            du_lon = -self.K_lon @ z_lon

            z_lat = np.array([
                float(x[4]),
                float(x[9]),
                float(x[11]),
                float(x[6]),
                e_chi,
                self.I_chi,
            ])
            du_lat = -self.K_lat @ z_lat

            de = float(self.u_trim[0] + du_lon[0])           # KHÔNG kẹp góc cánh lái (bộ điều khiển không biết giới hạn)
            dt_ = float(np.clip(self.u_trim[3] + du_lon[1], 0.0, 1.0))
            da = float(self.u_trim[1] + du_lat[0])
            dr = float(self.u_trim[2] + du_lat[1])
            self._u_giu = np.array([de, da, dr, dt_], dtype=float)

        self._t_giu += dt
        return self._u_giu.copy(), dict(phi_c=0.0, th_c=float(self.x_trim[7]))


BO_DIEU_KHIEN = {
    "BM": BoLaiBM,
    "PX4": BoLaiPX4,
    "MPC_khong_rb": BoLaiMPCKhongRangBuoc,
}

TEN_BO_DIEU_KHIEN = {
    "BM": "BM Ch. 6 (ωn = 9)",
    "PX4": "Kiểu PX4 (TECS + L1 + lập lịch)",
    "MPC_khong_rb": "MPC tuyến tính không ràng buộc",
}
