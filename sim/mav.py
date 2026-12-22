"""Mô hình 6 bậc tự do của máy bay cánh cố định theo BM (Beard & McLain, bản thảo của tác giả ngày 2 Oct 2025).

Trạng thái x = (pn, pe, pd, u, v, w, phi, theta, psi, p, q, r)       BM Eq. 5.17
Đầu vào  = (delta_e, delta_a, delta_r, delta_t)  [rad, rad, rad, 0..1] BM Eq. 5.18

Động học/động lực học: BM Eqs. 3.13-3.16 (góc Euler). BM khuyến nghị dùng quaternion đơn vị khi mô phỏng;
ở đây dùng góc Euler vì nghiên cứu không bao giờ tiến gần theta = +-90 độ (được kiểm tra khi chạy).
Lực/mô-men: BM Eqs. 4.24-4.26 với C_L(alpha) từ Eqs. 4.9-4.10 và C_D(alpha) từ Eq. 4.11.
Lực cản do cánh lái độ cao mặc định dùng C_D_delta_e * |delta_e| theo BM Eq. 4.7 (`cd_de_abs = True` trong
config/aerosonde.toml) để lực cản luôn tăng khi cánh lái lệch về bất kỳ phía nào (bảo thủ và đúng vật lý;
đặt `cd_de_abs = False` để đối chiếu dạng tuyến tính C_D_delta_e * delta_e ở BM Eq. 4.25; xem docs/LUA_CHON.md).
Lực đẩy: BM Eqs. 4.17-4.22 (động cơ + cánh quạt), V_in = V_bus * delta_t.
Dòng động cơ i_m = (V_in - K_V Omega_p)/R, suy ra từ BM Eq. 4.19 với Q_m = K_Q (i - i0).
"""
import numpy as np

try:
    import tomllib
except ModuleNotFoundError:          # Python < 3.11 
    import tomli as tomllib


def load_params(path):
    with open(path, "rb") as f:
        d = tomllib.load(f)
    P = {}
    for sec in d.values():
        P.update(sec)
    P["AR"] = P["b"] ** 2 / P["S"]
    return inertia_terms(P)


def with_mass(P, m_add, k_J):
    """Lựa chọn I2: cộng khối lượng hệ nguồn m_add và nhân mô men quán tính với k_J (docs/LUA_CHON.md mục I)."""
    Q = dict(P)
    Q["mass"] = P["mass"] + m_add
    for k in ("Jx", "Jy", "Jz", "Jxz"):
        Q[k] = P[k] * k_J
    return inertia_terms(Q)


def inertia_terms(P):
    Jx, Jy, Jz, Jxz = P["Jx"], P["Jy"], P["Jz"], P["Jxz"]
    G = Jx * Jz - Jxz ** 2                                   # BM tr.38
    P["G1"] = Jxz * (Jx - Jy + Jz) / G
    P["G2"] = (Jz * (Jz - Jy) + Jxz ** 2) / G
    P["G3"] = Jz / G
    P["G4"] = Jxz / G
    P["G5"] = (Jz - Jx) / Jy
    P["G6"] = Jxz / Jy
    P["G7"] = ((Jx - Jy) * Jx + Jxz ** 2) / G
    P["G8"] = Jx / G
    return P


def rot_v_to_b(phi, th, psi):
    """Ma trận quay R^b_v, BM Eq. 2.4."""
    cph, sph, cth, sth, cps, sps = np.cos(phi), np.sin(phi), np.cos(th), np.sin(th), np.cos(psi), np.sin(psi)
    return np.array([[cth * cps, cth * sps, -sth],
                     [sph * sth * cps - cph * sps, sph * sth * sps + cph * cps, sph * cth],
                     [cph * sth * cps + sph * sps, cph * sth * sps - sph * cps, cph * cth]])


def air_data(x, wind_ned=np.zeros(3), gust_body=np.zeros(3)):
    """V_a, alpha, beta từ BM Eq. 2.7, có gió như ở BM tr.63."""
    R = rot_v_to_b(x[6], x[7], x[8])
    wb = R @ wind_ned + gust_body
    ur, vr, wr = x[3] - wb[0], x[4] - wb[1], x[5] - wb[2]
    Va = np.sqrt(ur * ur + vr * vr + wr * wr)
    alpha = np.arctan2(wr, ur)
    beta = np.arcsin(vr / Va) if Va > 1e-6 else 0.0
    return Va, alpha, beta


def propulsion(P, Va, delta_t, V_bus):
    """BM Eqs. 4.17-4.22. Trả về lực đẩy T_p, mô-men xoắn Q_p, tốc độ cánh quạt Omega_p, dòng động cơ i_m, điện áp
    vào động cơ V_in. Công suất điện động cơ tiêu thụ = V_in * i_m (tổn hao ESC được xử lý trong powertrain)."""
    rho, D = P["rho"], P["D_prop"]
    V_in = V_bus * delta_t
    a = rho * D ** 5 / (2 * np.pi) ** 2 * P["C_Q0"]
    b = rho * D ** 4 / (2 * np.pi) * P["C_Q1"] * Va + P["K_Q"] * P["K_V"] / P["R_motor"]
    c = rho * D ** 3 * P["C_Q2"] * Va ** 2 - P["K_Q"] / P["R_motor"] * V_in + P["K_Q"] * P["i0"]
    Om = (-b + np.sqrt(max(b * b - 4 * a * c, 0.0))) / (2 * a)
    T = (rho * D ** 4 * P["C_T0"] / (4 * np.pi ** 2)) * Om ** 2 + (rho * D ** 3 * P["C_T1"] * Va / (2 * np.pi)) * Om \
        + rho * D ** 2 * P["C_T2"] * Va ** 2
    Qp = (rho * D ** 5 * P["C_Q0"] / (4 * np.pi ** 2)) * Om ** 2 + (rho * D ** 4 * P["C_Q1"] * Va / (2 * np.pi)) * Om \
        + rho * D ** 3 * P["C_Q2"] * Va ** 2
    i_m = (V_in - P["K_V"] * Om) / P["R_motor"]
    return T, Qp, Om, i_m, V_in


def CL_CD(P, alpha):
    """BM Eqs. 4.9-4.11."""
    M, a0 = P["M"], P["alpha0"]
    e1, e2 = np.exp(-M * (alpha - a0)), np.exp(M * (alpha + a0))
    sig = (1 + e1 + e2) / ((1 + e1) * (1 + e2))
    CL = (1 - sig) * (P["C_L_0"] + P["C_L_alpha"] * alpha) + sig * (2 * np.sign(alpha) * np.sin(alpha) ** 2 * np.cos(alpha))
    CD = P["C_D_p"] + (P["C_L_0"] + P["C_L_alpha"] * alpha) ** 2 / (np.pi * P["e_os"] * P["AR"])
    return CL, CD


def forces_moments(P, x, delta, V_bus, wind_ned=np.zeros(3), gust_body=np.zeros(3)):
    de, da, dr, dt = delta
    phi, th = x[6], x[7]
    p, q, r = x[9], x[10], x[11]
    Va, alpha, beta = air_data(x, wind_ned, gust_body)
    rho, S, b, c, m, g = P["rho"], P["S"], P["b"], P["c"], P["mass"], P["g"]
    qbar = 0.5 * rho * Va ** 2
    CL, CD = CL_CD(P, alpha)
    ca, sa = np.cos(alpha), np.sin(alpha)
    CX = -CD * ca + CL * sa                                   # BM Eq. 4.25
    CXq = -P["C_D_q"] * ca + P["C_L_q"] * sa
    CZ = -CD * sa - CL * ca
    CZq = -P["C_D_q"] * sa - P["C_L_q"] * ca
    # Tách phần cản do cánh lái độ cao (mặc định |de| theo BM Eq. 4.7 để lực cản luôn dương với mọi dấu góc lệch)
    # và phần nâng (giữ dấu của de): khi cd_de_abs=False biểu thức quy về CXde*de, CZde*de của BM Eq. 4.25.
    de_drag = abs(de) if P.get("cd_de_abs", True) else de
    fx_de = (-P["C_D_delta_e"] * ca) * de_drag + (P["C_L_delta_e"] * sa) * de
    fz_de = (-P["C_D_delta_e"] * sa) * de_drag - (P["C_L_delta_e"] * ca) * de
    T, Qp, Om, i_m, V_in = propulsion(P, Va, dt, V_bus)
    cq, bp, br = c / (2 * Va), b / (2 * Va), b / (2 * Va)
    fx = -m * g * np.sin(th) + T + qbar * S * (CX + CXq * cq * q + fx_de)              # BM Eq. 4.7 & 4.24
    fy = m * g * np.cos(th) * np.sin(phi) + qbar * S * (P["C_Y_0"] + P["C_Y_beta"] * beta + P["C_Y_p"] * bp * p
                                                        + P["C_Y_r"] * br * r + P["C_Y_delta_a"] * da + P["C_Y_delta_r"] * dr)
    fz = m * g * np.cos(th) * np.cos(phi) + qbar * S * (CZ + CZq * cq * q + fz_de)
    Mx = qbar * S * b * (P["C_ell_0"] + P["C_ell_beta"] * beta + P["C_ell_p"] * bp * p + P["C_ell_r"] * br * r
                         + P["C_ell_delta_a"] * da + P["C_ell_delta_r"] * dr) - Qp       # BM Eq. 4.26
    My = qbar * S * c * (P["C_m_0"] + P["C_m_alpha"] * alpha + P["C_m_q"] * cq * q + P["C_m_delta_e"] * de)
    Mz = qbar * S * b * (P["C_n_0"] + P["C_n_beta"] * beta + P["C_n_p"] * bp * p + P["C_n_r"] * br * r
                         + P["C_n_delta_a"] * da + P["C_n_delta_r"] * dr)
    aux = dict(Va=Va, alpha=alpha, beta=beta, T=T, Qp=Qp, Omega=Om, i_m=i_m, V_in=V_in)
    return np.array([fx, fy, fz, Mx, My, Mz]), aux


def derivatives(P, x, fm):
    """BM Eqs. 3.13-3.16."""
    u, v, w, phi, th, psi, p, q, r = x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11]
    fx, fy, fz, l, mm, n = fm
    m = P["mass"]
    pos_dot = rot_v_to_b(phi, th, psi).T @ np.array([u, v, w])
    u_dot = r * v - q * w + fx / m
    v_dot = p * w - r * u + fy / m
    w_dot = q * u - p * v + fz / m
    sph, cph, tth, cth = np.sin(phi), np.cos(phi), np.tan(th), np.cos(th)
    phi_dot = p + sph * tth * q + cph * tth * r
    th_dot = cph * q - sph * r
    psi_dot = sph / cth * q + cph / cth * r
    p_dot = P["G1"] * p * q - P["G2"] * q * r + P["G3"] * l + P["G4"] * n
    q_dot = P["G5"] * p * r - P["G6"] * (p * p - r * r) + mm / P["Jy"]
    r_dot = P["G7"] * p * q - P["G1"] * q * r + P["G4"] * l + P["G8"] * n
    return np.concatenate([pos_dot, [u_dot, v_dot, w_dot, phi_dot, th_dot, psi_dot, p_dot, q_dot, r_dot]])


def rk4(P, x, delta, V_bus, dt, wind_ned=np.zeros(3), gust_body=np.zeros(3)):
    def f(xx):
        fm, _ = forces_moments(P, xx, delta, V_bus, wind_ned, gust_body)
        return derivatives(P, xx, fm)
    k1 = f(x)
    k2 = f(x + dt / 2 * k1)
    k3 = f(x + dt / 2 * k2)
    k4 = f(x + dt * k3)
    xn = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    if abs(xn[7]) > np.radians(80):
        raise RuntimeError("góc chúc ngóc vượt quá 80 độ: mô hình góc Euler không còn hợp lệ")
    return xn
