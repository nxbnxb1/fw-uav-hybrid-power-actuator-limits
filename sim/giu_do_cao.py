"""Các phương án vòng độ cao và tốc độ dùng chung cho B1–B3 (docs/KE_HOACH.md mục 1, hệ quả 1).

Kênh ngang của mọi phương án giữ nguyên như bộ mốc BM. Chỉ thay kênh dọc:

  BM          : như sim/autopilot.py (độ cao -> θ_c -> PD góc chúc ngóc; tốc độ -> ga).
  BM_re       : BM + bù khi rẽ.
  BM_tp       : BM + tích phân góc chúc ngóc.
  BM_sua      : BM + bù khi rẽ + tích phân.
  TECS        : vòng ngoài theo TECS.cpp của PX4 [104], hệ số mặc định của PX4; vòng trong như BM_sua.
  TECS_chinh  : như TECS, bù đủ tốc độ leo lệnh (FW_T_HRATE_FF = 1) và hằng số thời gian độ cao 3 s.
  TECS_bu     : như TECS_chinh nhưng vòng trong chỉ bù khi rẽ, không tích phân (như BM_re).
  LQI         : phản hồi trạng thái tối ưu cả kênh dọc (u, w, q, θ, h và tích phân sai số h, V), cùng phần bù khi rẽ.
                u, w lấy THEO KHÔNG KHÍ: vận tốc theo mặt đất trừ gió trung bình ước lượng (sửa 22/12/2026, docs/GIU_DO_CAO.md mục 6).
  LQI_mat_dat : bản LQI cũ, u, w theo mặt đất. SAI khi có gió trung bình; chỉ giữ để tái lập kết quả cũ.

Bù độ dốc (24/12/2026). Lệnh có thêm khóa "leo" [m/s], tốc độ leo mà đường bay đòi hỏi, thì BM + bù khi rẽ và LQI cộng trước góc chúc ngóc, cánh lái và ga
của trạng thái leo đều; không có khóa này thì giống hệt bản cũ. Thiếu phần bù, máy bay chỉ đổi góc sau khi đã lệch độ cao: đường P5 leo × 2 trong gió 4 m/s
lệch quá 20 m dù đã bỏ hết giới hạn linh kiện.

Bù khi rẽ. Rẽ đều ở góc nghiêng φ thì máy bay có sẵn tốc độ góc q_r = (g/V) sinφ tanφ cosθ và cần thêm lực nâng
n − 1 = 1/cosφ − 1. PD của BM coi q_r là dao động nên đẩy cánh lái theo chiều chúi mũi. Phần bù: (1) hãm q − q_r thay
vì q; (2) cộng trước Δα = C_L,bằng (n − 1)/C_Lα vào θ_c và phần cánh lái cân bằng mô men tương ứng. Suy ra từ BM Eq. 4.24–4.26.
"""
import numpy as np
from scipy.linalg import solve_continuous_are

from .autopilot import Autopilot
from .mav import derivatives, forces_moments, rot_v_to_b
from .trim import trim

P_TICH_PHAN = 1.5       # rad/s, THIẾT KẾ: cực chậm do tích phân góc chúc ngóc tạo ra, thấp hơn ωn khoảng 7 lần
PHI_BU = np.radians(60.0)


class DocBM(Autopilot):
    """BM với hai tùy chọn sửa vòng trong."""
    BU_RE, TICH_PHAN = False, False

    def __init__(self, P, t0, limits, wn_th=9.0):
        super().__init__(P, t0, limits, wn_th=wn_th, tu_bao_ve_wn=True)
        self.P, self.lim = P, limits
        self.V0 = float(t0["aux"]["Va"])
        self.V.hi = float(P["throttle_max"])
        qb = 0.5 * P["rho"] * self.V0 ** 2
        a3 = qb * P["c"] * P["S"] / P["Jy"] * P["C_m_delta_e"]
        a2 = -qb * P["c"] * P["S"] / P["Jy"] * P["C_m_alpha"]
        self.ki_th = P_TICH_PHAN * (self.kp_th * a3 + a2) / a3 if self.TICH_PHAN else 0.0
        self.I_th = 0.0
        self.dmax = np.radians(P["delta_max_deg"])
        g = 0.05                                             # rad; leo đều và hạ đều quanh bay bằng, lấy đạo hàm theo góc leo
        tp, tm = trim(P, self.V0, g), trim(P, self.V0, -g)
        self.dx_leo, self.du_leo = (tp["x"] - tm["x"]) / (2 * g), (tp["u"] - tm["u"]) / (2 * g)
        if self.TICH_PHAN:                                   # tích phân đưa hệ số tĩnh góc chúc ngóc về 1
            k = self.kp_th * a3 / (self.kp_th * a3 + a2)
            self.h.kp, self.h.ki = self.h.kp * k, self.h.ki * k

    def bu(self, phi, th, Va):
        """(q_r, Δα, Δδe) của rẽ đều ở góc nghiêng φ."""
        if not self.BU_RE:
            return 0.0, 0.0, 0.0
        P, V = self.P, max(Va, 0.6 * self.V0)
        ph = float(np.clip(phi, -PHI_BU, PHI_BU))
        q_r = P["g"] / V * np.sin(ph) * np.tan(ph) * np.cos(th)
        CL = P["mass"] * P["g"] / (0.5 * P["rho"] * V ** 2 * P["S"])
        da = CL * (1.0 / np.cos(ph) - 1.0) / P["C_L_alpha"]
        dde = -(P["C_m_alpha"] * da + P["C_m_q"] * P["c"] / (2 * V) * q_r) / P["C_m_delta_e"]
        return float(q_r), float(da), float(dde)

    def goc_leo(self, cmd, Va):
        """Góc leo [rad] ứng với tốc độ leo mà lệnh đòi hỏi; 0 nếu lệnh không ghi."""
        return float(np.arcsin(np.clip(cmd.get("leo", 0.0) / max(Va, 0.6 * self.V0), -0.35, 0.35)))

    def ngang(self, x, cmd, dt):
        phi, chi, p, r = x[6], x[8], x[9], x[11]
        e = np.arctan2(np.sin(cmd["chi"] - chi), np.cos(cmd["chi"] - chi))
        phi_c = self.chi(e, dt)
        da = self.u_trim[1] + self.kp_phi * (phi_c - phi) - self.kd_phi * p
        self.xw += (-self.p_wo * self.xw + r) * dt
        return da, self.u_trim[2] + self.k_r * (r - self.p_wo * self.xw), phi_c

    def trong(self, th_c, x, Va, dt):
        q_r, da, dde = self.bu(x[6], x[7], Va)
        e = th_c + da - x[7]
        u = self.u_trim[0] + dde + self.kp_th * e - self.kd_th * (x[10] - q_r) + self.I_th
        if abs(u) < self.dmax or u * self.ki_th * e < 0:      # không tích phân thêm khi cánh lái đã chạm giới hạn
            self.I_th += self.ki_th * e * dt
        return u

    def ngoai(self, x, aux, cmd, dt):
        gam = self.goc_leo(cmd, float(aux["Va"]))
        th_c = self.h(cmd["h"] + x[2], dt, ff=self.th_trim + self.dx_leo[7] * gam)
        return th_c, self.V(cmd["Va"] - aux["Va"], dt, ff=self.u_trim[3] + self.du_leo[3] * gam)

    def __call__(self, x, aux, cmd, dt):
        da, dr, phi_c = self.ngang(x, cmd, dt)
        th_c, ga = self.ngoai(x, aux, cmd, dt)
        return np.array([self.trong(th_c, x, float(aux["Va"]), dt), da, dr, ga]), dict(phi_c=phi_c, th_c=th_c)


class DocBMRe(DocBM):
    BU_RE = True


class DocBMTichPhan(DocBM):
    TICH_PHAN = True


class DocBMSua(DocBM):
    BU_RE, TICH_PHAN = True, True


def h_dot(x):
    u, v, w, ph, th = x[3], x[4], x[5], x[6], x[7]
    return u * np.sin(th) - v * np.sin(ph) * np.cos(th) - w * np.cos(ph) * np.cos(th)


class DocTECS(DocBMSua):
    """TECS theo src/lib/tecs/TECS.cpp của PX4, commit 1b9faa6b [104]: năng lượng toàn phần -> ga, cân bằng năng lượng -> θ_c.
    Bỏ các chế độ không dùng ở đây: hạ nhanh, thiếu tốc, hạ cánh. Hệ số là mặc định trong fw_lat_long_params.yaml."""
    ALT_TC, HRATE_FF, TAS_TC, STE_TC, SEB_FF = 5.0, 0.5, 5.0, 0.4, 1.0
    THR_DAMP, THR_I, PIT_I, PIT_DAMP, RLL2THR, VERT_ACC, W_V = 0.05, 0.02, 0.1, 0.1, 15.0, 7.0, 1.0
    KG = ((1.91940287, 0.25925926), (2.11640212, 0.67179101))      # bộ lọc tốc độ trong TECS.hpp

    def __init__(self, P, t0, limits, wn_th=9.0):
        super().__init__(P, t0, limits, wn_th=wn_th)
        self.g = P["g"]
        lo, hi = 0.0, 8.0                                          # tốc độ leo lớn nhất ở ga = 1 (PX4: đo bằng bay thử)
        for _ in range(10):
            m = 0.5 * (lo + hi)
            t = trim(P, self.V0, np.arcsin(m / self.V0))
            lo, hi = (m, hi) if t["residual"] < 1e-6 and t["u"][3] < 0.9999 else (lo, m)
        self.leo = lo
        self.ha_min = float(t0["aux"]["T"]) * self.V0 / (P["mass"] * self.g)   # tốc độ hạ khi không có lực đẩy
        self.ha_max = 5.0                                           # FW_T_SINK_MAX mặc định
        self.vf, self.vdf, self.u_cu, self.h_ref = self.V0, 0.0, None, None
        self.I_p, self.I_t, self.ste_f = 0.0, 0.0, 0.0
        self.th_c, self.ga = self.th_trim, float(self.u_trim[3])

    def ngoai(self, x, aux, cmd, dt):
        g, h, Va = self.g, -x[2], float(aux["Va"])
        ax = 0.0 if self.u_cu is None else (x[3] - self.u_cu) / dt  # gia tốc dọc trục, không gồm gió giật
        self.u_cu = x[3]
        vp = self.vf + dt * self.vdf
        i0, i1 = Va - vp, ax - self.vdf
        self.vf = vp + dt * (self.KG[0][0] * i0 + self.KG[0][1] * i1)
        self.vdf += dt * (self.KG[1][0] * i0 + self.KG[1][1] * i1)
        V, Vd = max(self.vf, 5.0), self.vdf
        if self.h_ref is None:
            self.h_ref = h
        b = float(np.clip(cmd["h"] - self.h_ref, -self.ha_max * dt, self.leo * dt))
        self.h_ref += b
        smax, smin = self.leo * g, -self.ha_min * g
        hd_c = float(np.clip((self.h_ref - h) / self.ALT_TC + self.HRATE_FF * b / dt, -self.ha_max, self.leo))
        vd_c = float(np.clip((cmd["Va"] - V) / self.TAS_TC, 0.5 * smin / V, 0.5 * smax / V))
        spe_c, ske_c, spe, ske = hd_c * g, V * vd_c, h_dot(x) * g, V * Vd
        # góc chúc ngóc: cân bằng năng lượng
        wk, wp = self.W_V, 2.0 - self.W_V
        seb_c, seb = wp * spe_c - wk * ske_c, wp * spe - wk * ske
        k = V * g
        di = self.PIT_I * (seb_c - seb) / k
        thm = self.lim["theta_max"]
        if self.th_c >= thm:
            di = min(di, 0.0)
        elif self.th_c <= -thm:
            di = max(di, 0.0)
        self.I_p += di * dt
        th = float(np.clip(((seb_c - seb) * self.PIT_DAMP + self.SEB_FF * seb_c) / k + self.I_p + self.th_trim, -thm, thm))
        d = dt * self.VERT_ACC / V
        self.th_c = float(np.clip(th, self.th_c - d, self.th_c + d))
        # ga: năng lượng toàn phần
        n = 1.0 / max(np.cos(x[6]), 0.2)
        ste_c = float(np.clip(spe_c + ske_c + self.RLL2THR * (n - 1.0), smin, smax))
        self.ste_f += dt / (self.STE_TC + dt) * (ste_c - spe - ske - self.ste_f)
        kt, hi, tr = 1.0 / (smax - smin), float(self.P["throttle_max"]), float(self.u_trim[3])
        dI = self.ste_f * self.THR_I * kt * dt
        if self.ga >= hi:
            dI = min(dI, 0.0)
        elif self.ga <= 0.0:
            dI = max(dI, 0.0)
        self.I_t += dI
        du = tr + (ste_c * (1.0 - tr) / smax if ste_c >= 0 else -ste_c * tr / smin)
        self.ga = float(np.clip(du + self.ste_f * self.THR_DAMP * kt + self.I_t, 0.0, hi))
        return self.th_c, self.ga


class DocTECSChinh(DocTECS):
    ALT_TC, HRATE_FF = 3.0, 1.0


class DocTECSBu(DocTECSChinh):
    TICH_PHAN = False


class DocLQI(DocBMSua):
    """LQI kênh dọc. Trọng số theo quy tắc Bryson: 1/(sai số chấp nhận được)². SIÊU THAM SỐ của nhóm.

    Trạng thái u, w của mô hình tuyến tính là vận tốc THEO KHÔNG KHÍ. Trạng thái x[3], x[5] của mô phỏng lại là vận tốc theo
    mặt đất (BM Eq. 3.14). Khi có gió trung bình và máy bay đổi hướng, hai thứ lệch nhau cỡ tốc độ gió; nếu phản hồi thẳng
    x[3], x[5] thì LQI coi gió là sai số tốc độ và đẩy sai cánh lái độ cao, ga (results/soat_pr23/: lệch độ cao hơn 200 m ở gió
    10 m/s dù đã bỏ hết giới hạn linh kiện). Vì vậy trừ đi gió trung bình ước lượng: gió đo tức thời = vận tốc mặt đất − vận tốc
    theo không khí (từ Va, alpha, beta), qua bộ lọc thông thấp TAU_GIO giây để gió rối không dội thẳng vào lệnh."""
    EH = 10.0                                                       # m, chặn sai số độ cao đưa vào phản hồi
    BU_GIO = True                                                   # False: bản cũ (u, w theo mặt đất), xem DocLQIMatDat
    TAU_GIO = 5.0                                                   # s, SIÊU THAM SỐ [2; 10] của nhóm: hằng số thời gian lọc gió ước lượng
    Q = dict(u=2.0, w=2.5, q=np.radians(20.0), th=np.radians(8.0), h=5.0, ih=10.0, iv=6.0)
    R = (np.radians(4.0), 0.25)

    def __init__(self, P, t0, limits, wn_th=9.0):
        super().__init__(P, t0, limits, wn_th=wn_th)
        x0, u0, idx = t0["x"].copy(), t0["u"].copy(), [3, 5, 10, 7]
        self.x0 = x0

        def f(z, d):
            x, u = x0.copy(), u0.copy()
            x[idx] += z
            u[0] += d[0]
            u[3] += d[1]
            fm, _ = forces_moments(P, x, u, P["V_max"])
            xd = derivatives(P, x, fm)
            return np.array([xd[3], xd[5], xd[10], xd[7], h_dot(x)])
        e = 1e-5
        J = lambda n, g: np.column_stack([(g(e * v) - g(-e * v)) / (2 * e) for v in np.eye(n)])
        A4, B4 = J(4, lambda z: f(z, np.zeros(2))), J(2, lambda d: f(np.zeros(4), d))
        A, B = np.zeros((7, 7)), np.zeros((7, 2))                   # u, w, q, θ, h, ∫h, ∫Va (sai số = đo − lệnh)
        A[:5, :4], B[:5] = A4, B4
        A[5, 4] = 1.0
        A[6, 0], A[6, 1] = x0[3] / self.V0, x0[5] / self.V0
        Q = np.diag([1 / self.Q[k] ** 2 for k in ("u", "w", "q", "th", "h", "ih", "iv")])
        Ri = np.diag([v ** 2 for v in self.R])
        self.K = Ri @ B.T @ solve_continuous_are(A, B, Q, np.linalg.inv(Ri))
        self.ih = self.iv = 0.0
        self.w_loc = None                                           # gió trung bình ước lượng, hệ NED [m/s]

    def van_toc_khi(self, x, aux, dt):
        """(u, w) theo không khí trong hệ thân = vận tốc theo mặt đất trừ gió trung bình ước lượng."""
        if not self.BU_GIO:
            return float(x[3]), float(x[5])
        Va, al, be = float(aux["Va"]), float(aux["alpha"]), float(aux.get("beta", 0.0))
        Rb = rot_v_to_b(float(x[6]), float(x[7]), float(x[8]))
        v_khi = np.array([Va * np.cos(al) * np.cos(be), Va * np.sin(be), Va * np.sin(al) * np.cos(be)])
        w_do = Rb.T @ (np.array([x[3], x[4], x[5]], dtype=float) - v_khi)          # gió đo tức thời, gồm cả gió rối
        self.w_loc = w_do if self.w_loc is None else self.w_loc + min(dt / self.TAU_GIO, 1.0) * (w_do - self.w_loc)
        wb = Rb @ self.w_loc
        return float(x[3] - wb[0]), float(x[5] - wb[2])

    def __call__(self, x, aux, cmd, dt):
        da, dr, phi_c = self.ngang(x, cmd, dt)
        Va = float(aux["Va"])
        q_r, dal, dde = self.bu(x[6], x[7], Va)
        eh, ev = -x[2] - cmd["h"], Va - cmd["Va"]
        u_k, w_k = self.van_toc_khi(x, aux, dt)
        z = np.array([u_k - self.x0[3], w_k - self.x0[5] - Va * dal, x[10] - q_r, x[7] - self.x0[7] - dal,
                      np.clip(eh, -self.EH, self.EH), self.ih, self.iv])
        gam = self.goc_leo(cmd, Va)
        z[:4] -= self.dx_leo[[3, 5, 10, 7]] * gam                   # sai số so với trạng thái leo đều, không phải so với bay bằng
        u = -self.K @ z + np.array([self.u_trim[0] + dde, self.u_trim[3]]) + self.du_leo[[0, 3]] * gam
        hi = float(self.P["throttle_max"])
        if abs(u[0]) < self.dmax and abs(eh) < self.EH:
            self.ih += eh * dt
        if 0.0 < u[1] < hi or (u[1] >= hi and ev > 0) or (u[1] <= 0.0 and ev < 0):
            self.iv += ev * dt
        return np.array([u[0], da, dr, float(np.clip(u[1], 0.0, hi))]), dict(phi_c=phi_c, th_c=x[7])


class DocLQIMatDat(DocLQI):
    """Bản LQI trước ngày 22/12/2026: u, w theo mặt đất. SAI khi có gió trung bình; chỉ để tái lập kết quả cũ và đối chiếu."""
    BU_GIO = False


class DocLQILap(DocLQI):
    """LQI lập lịch theo tốc độ lệnh: thiết kế ở nhiều tốc độ, nội suy hệ số và điểm cân bằng."""
    LUOI = (20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 32.0)

    def __init__(self, P, t0, limits, wn_th=9.0):
        super().__init__(P, t0, limits, wn_th=wn_th)
        ds = []
        for v in self.LUOI:
            t = trim(P, v)
            if t["residual"] < 1e-6:
                ds.append((v, DocLQI(P, t, limits, wn_th=wn_th)))
        self.vs = np.array([v for v, _ in ds])
        self.Ks, self.xs = np.array([d.K for _, d in ds]), np.array([d.x0 for _, d in ds])
        self.us = np.array([d.u_trim for _, d in ds])

    def __call__(self, x, aux, cmd, dt):
        v = float(np.clip(cmd["Va"], self.vs[0], self.vs[-1]))
        i = int(np.clip(np.searchsorted(self.vs, v) - 1, 0, len(self.vs) - 2))
        a = (v - self.vs[i]) / (self.vs[i + 1] - self.vs[i])
        self.K, self.x0, self.u_trim = ((1 - a) * A[i] + a * A[i + 1] for A in (self.Ks, self.xs, self.us))
        return super().__call__(x, aux, cmd, dt)


PHUONG_AN = {"BM (hiện tại)": DocBM, "BM + bù rẽ": DocBMRe, "TECS, hệ số PX4": DocTECS, "TECS, chỉnh": DocTECSChinh,
             "TECS, chỉnh, không tích phân θ": DocTECSBu, "LQI": DocLQI}
# Đã loại ở vòng 1 (dao động, góc tấn ra ngoài bao bay): bản có tích phân góc chúc ngóc với vòng độ cao của BM.
DA_LOAI = {"BM + tích phân": DocBMTichPhan, "BM sửa (cả hai)": DocBMSua}
