"""Trim (cân bằng) (BM Sec. 5.3): cánh thăng bằng, tốc độ không khí V_a và góc đường bay gamma không đổi, không có gió.
Ẩn số (alpha, theta, phi, delta_e, delta_a, delta_r, delta_t) với beta = 0 và p = q = r = 0.
Điều kiện: u_dot = v_dot = w_dot = p_dot = q_dot = r_dot = 0 và h_dot = V_a sin(gamma) (BM Eq. 5.19).
Giải bằng scipy least_squares (BM Phụ lục F chỉ đưa ra các bộ tối ưu tổng quát)."""
import numpy as np
from scipy.optimize import least_squares
from .mav import forces_moments, derivatives


def state_from(Va, alpha, theta, phi, beta=0.0, h=100.0):
    u = Va * np.cos(alpha) * np.cos(beta)
    v = Va * np.sin(beta)
    w = Va * np.sin(alpha) * np.cos(beta)
    return np.array([0.0, 0.0, -h, u, v, w, phi, theta, 0.0, 0.0, 0.0, 0.0])


def trim(P, Va, gamma=0.0, V_bus=None):
    V_bus = P["V_max"] if V_bus is None else V_bus

    def res(z):
        alpha, theta, phi, de, da, dr, dt = z
        x = state_from(Va, alpha, theta, phi)
        fm, _ = forces_moments(P, x, (de, da, dr, dt), V_bus)
        xd = derivatives(P, x, fm)
        hdot = -xd[2]
        return np.concatenate([xd[3:6], xd[9:12], [hdot - Va * np.sin(gamma)]])

    z0 = np.array([0.05, 0.05 + gamma, 0.0, -0.1, 0.0, 0.0, 0.5])
    lb = [-0.3, -0.6, -0.5, -0.6, -0.6, -0.6, 0.0]
    ub = [0.4, 0.8, 0.5, 0.6, 0.6, 0.6, 1.0]
    sol = least_squares(res, z0, bounds=(lb, ub), xtol=1e-12, ftol=1e-12, gtol=1e-12)
    alpha, theta, phi, de, da, dr, dt = sol.x
    x = state_from(Va, alpha, theta, phi)
    fm, aux = forces_moments(P, x, (de, da, dr, dt), V_bus)
    return dict(x=x, u=np.array([de, da, dr, dt]), residual=float(np.max(np.abs(sol.fun))), aux=aux)
