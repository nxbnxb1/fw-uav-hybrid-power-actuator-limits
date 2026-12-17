"""BẢN NHÁP — Thí nghiệm T3 (docs/MUC_DICH.md mục 6): phân tích hàm mô tả của vòng góc chúc ngóc có giới hạn tốc độ
lệch và trễ servo, so với mô phỏng phi tuyến.

Các bước:
 1. Hàm mô tả N(A, ω) của khâu giới hạn tốc độ lệch, tính BẰNG SỐ: đưa A·sin(ωt) qua khâu giới hạn tốc độ rời rạc
    (cùng luật bước của sim/actuators.py, bước lớn nhất R·h), tìm nghiệm tuần hoàn xác lập rồi lấy hệ số Fourier cơ bản.
    Vì khâu này bất biến theo thang thời gian và biên độ, N chỉ phụ thuộc x = A·ω/R (N = 1 khi x ≤ 1).
    Đối chiếu với công thức "bão hòa toàn phần" mà tóm tắt bài [59] ghi lại (bài [59] dẫn Duda 1997):
    độ lợi 4R/(πAω), pha −arccos(πR/(2Aω)). Bài [84] (Duda) chưa có tóm tắt nên KHÔNG trích.
 2. Vòng hở cắt tại đầu vào servo, như scripts/du_tru_on_dinh.py: L(s) = e^{-sτ} a3 (kp + kd s)/(s² + a1 s + a2),
    hệ số BM Eq. 5.29, hệ số bộ mốc "co_dinh" (kp, kd tính ở 25 m/s, giữ nguyên ở mọi tốc độ: đúng như bộ mốc của
    sim/autopilot.py trong nhiệm vụ T1). Điều kiện dao động tự kích (cân bằng điều hòa) 1 + N(x)·L(jω) = 0, tức L(jω)
    nằm trên quỹ tích −1/N. Ổn định của chu kỳ giới hạn: tăng nhẹ biên độ, nếu điểm −1/N mới bị đường Nyquist bao
    (số vòng ≠ 0) thì chu kỳ không ổn định (là ngưỡng), ngược lại là chu kỳ ổn định.
    Bản thứ hai dùng L từ tuyến tính hóa số mô hình 6 bậc tự do của repo (u, w, q, θ), để so với mô hình đầy đủ.
 3. Mô phỏng phi tuyến (các trường hợp tương ứng, kích q(0) nhỏ 2 °/s và lớn 150 °/s):
    S1  vòng chúc ngóc cô lập (đúng mô hình tuyến tính của L), servo chỉ có giới hạn tốc độ + trễ (đúng giả thiết của
        hàm mô tả), dt = 0,001 s;
    S2  như S1 nhưng servo đủ như repo (sim/actuators.Surfaces: giới hạn góc ±27,5° quanh 0 tuyệt đối, tức lệch so với
        trim, + trễ + giới hạn tốc độ);
    S3  mô hình đầy đủ của repo (sim/model.HybridUAV + sim/autopilot.Autopilot hệ số ở 25 m/s), servo đủ, dt = 0,002 s
        (để trễ 0,03/0,046/0,07 s là số nguyên bước; với dt mặc định 0,01 s trễ 0,046 s bị làm tròn thành 0,05 s);
    S4  như S3 nhưng bỏ giới hạn góc (chỉ ωn = 15), để thử riêng giả thiết hàm mô tả trên mô hình đầy đủ.
    Đo trong đoạn cuối: tần số, biên độ hài cơ bản của lệnh δe (A), của δe thật (D) và của q (Q), theo từng chu kỳ.

Ghi results/T3.md và results/T3.png.

    nice -n 10 python3 scripts/ham_mo_ta_T3.py
"""
import os
import sys
import warnings

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq
from scipy.signal import butter, filtfilt, ss2tf

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import du_tru_on_dinh as D                       # tái dùng mô hình vòng chúc ngóc (he_so, he_so_theo_cach, du_tru)
from sim.actuators import Surfaces
from sim.autopilot import Autopilot
from sim.mav import derivatives, forces_moments
from sim.model import SIEU_THAM_SO, HybridUAV
from sim.powertrain import FrequencySplitEMS
from sim.trim import trim

warnings.simplefilter("ignore")
ROOT = os.path.join(os.path.dirname(__file__), "..")
P = D.P
R_DANH = np.radians(P["rate_max_deg_s"])                     # 178 °/s, config/aerosonde.toml
R_KHOANG = SIEU_THAM_SO["actuators.rate_max_deg_s"][:2]      # [75, 235] °/s
DMAX = np.radians(P["delta_max_deg"])                        # 27,5°
CACH = "co_dinh"
WN_LUOI = [9.0, 12.0, 15.0]
V_LUOI = [22.3, 25.0, 30.0]
TAU_LUOI = D.TAU_LUOI                                         # 0,03; 0,046; 0,07 s
Q0_NHO, Q0_LON = 2.0, 150.0                                   # °/s, kích q(0)
W_MIN = 4.0                                                   # rad/s, dưới mức này coi là dao động vòng ngoài
X_B = np.sqrt(1 + np.pi ** 2 / 4)                             # x từ đó đầu ra là tam giác thuần (nhóm tự suy ra)


# ---------------------------------------------------------------------------------------------------------------
# 1. Hàm mô tả số của khâu giới hạn tốc độ
def ham_mo_ta_so(xs, M=12000):
    """N(x), x = Aω/R. Chuẩn hóa ω = 1, R = 1, đầu vào x·sin t; bước thời gian h = 2π/M; luật bước như
    sim/actuators.Surfaces: y ← y + clip(u − y, −R·h, R·h). Nghiệm xác lập đối xứng nửa chu kỳ y(t + π) = −y(t)
    (khâu lẻ, bất biến theo thời gian), tìm y(0) bằng chia đôi vì ánh xạ y(0) → y(π) không giảm.
    Trả về (N, sai số tuần hoàn lớn nhất)."""
    xs = np.asarray(xs, float)
    h = 2 * np.pi / M
    s = np.sin(np.arange(M + 1) * h)

    def nua_chu_ky(y):
        for k in range(M // 2):
            y = y + np.clip(xs * s[k + 1] - y, -h, h)
        return y

    lo, hi = -(xs + 4), xs + 4
    for _ in range(50):
        m = 0.5 * (lo + hi)
        g = nua_chu_ky(m) + m
        lo, hi = np.where(g < 0, m, lo), np.where(g < 0, hi, m)
    y = 0.5 * (lo + hi)
    y0, b, a = y.copy(), np.zeros_like(xs), np.zeros_like(xs)
    for k in range(M):
        b += y * s[k]
        a += y * np.cos(k * h)
        y = y + np.clip(xs * s[k + 1] - y, -h, h)
    return (b + 1j * a) * 2 / M / xs, float(np.max(np.abs(y - y0)))


def ham_mo_ta_59(x):
    """Công thức bão hòa toàn phần như tóm tắt [59] ghi (dẫn Duda 1997): 4R/(πAω)·e^{−j·arccos(πR/(2Aω))}."""
    x = np.asarray(x, float)
    return 4 / (np.pi * x) * np.exp(-1j * np.arccos(np.clip(np.pi / (2 * x), -1, 1)))


XS = np.concatenate([np.linspace(0.2, 0.99, 6), [1.0], np.logspace(np.log10(1.0005), np.log10(400.0), 320)])
NS, SAI_SO_TUAN_HOAN = ham_mo_ta_so(XS)
_k = XS >= 1.0
X1, PHI1, MAG1 = XS[_k], -np.angle(NS[_k]), np.abs(NS[_k])          # φ tăng, |N| giảm theo x


def N_cua(x):
    x = np.maximum(np.asarray(x, float), 1.0)
    return np.interp(np.log(x), np.log(X1), MAG1) * np.exp(-1j * np.interp(np.log(x), np.log(X1), PHI1))


# ---------------------------------------------------------------------------------------------------------------
# 2. Vòng hở
def tuyen_tinh_6dof(V):
    """Tuyến tính hóa số (sai phân trung tâm) mô hình 6 bậc tự do của repo quanh trim bay bằng ở V, các trạng thái dọc
    (u, w, q, θ), đầu vào δe; ga và các trạng thái khác giữ ở trim. Trả về (num_θ, num_q, den)."""
    m = HybridUAV()
    t0 = trim(m.P, V)
    x0, u0, Vb = t0["x"], t0["u"], m.bus["V_bus"]
    idx = [3, 5, 10, 7]

    def f(x, de):
        u = u0.copy()
        u[0] = de
        return derivatives(m.P, x, forces_moments(m.P, x, u, Vb)[0])[idx]

    A, e = np.zeros((4, 4)), 1e-6
    for j, i in enumerate(idx):
        xp, xm = x0.copy(), x0.copy()
        xp[i] += e
        xm[i] -= e
        A[:, j] = (f(xp, u0[0]) - f(xm, u0[0])) / (2 * e)
    B = ((f(x0, u0[0] + e) - f(x0, u0[0] - e)) / (2 * e))[:, None]
    C = np.array([[0, 0, 0, 1.0], [0, 0, 1.0, 0]])
    num, den = ss2tf(A, B, C, np.zeros((2, 1)))
    return num[0], num[1], den


class Vong:
    """Vòng chúc ngóc: L(jω) và G_q(jω) = q/δe. mo_hinh = 'bm' (BM Eq. 5.29, như du_tru_on_dinh.py) hoặc '6dof'."""
    _cache = {}

    def __init__(self, mo_hinh, V, wn, tau):
        self.mo_hinh, self.V, self.wn, self.tau = mo_hinh, V, wn, tau
        self.kp, self.kd = D.he_so_theo_cach(CACH, V, wn)
        if mo_hinh == "bm":
            a1, a2, a3 = D.he_so(V)
            self.nth, self.nq, self.den = np.array([a3]), np.array([a3, 0.0]), np.array([1.0, a1, a2])
        else:
            if V not in Vong._cache:
                Vong._cache[V] = tuyen_tinh_6dof(V)
            self.nth, self.nq, self.den = Vong._cache[V]

    def Gq(self, w):
        s = 1j * np.asarray(w, float)
        return np.polyval(self.nq, s) / np.polyval(self.den, s)

    def L(self, w):
        s = 1j * np.asarray(w, float)
        G = (self.kp * np.polyval(self.nth, s) + self.kd * np.polyval(self.nq, s)) / np.polyval(self.den, s)
        return G * np.exp(-s * self.tau)


def du_tru_tuyen_tinh(vong):
    """Dự trữ pha (độ), biên độ (dB) của L với N = 1, tìm điểm cắt bằng brentq (cách tính độc lập với du_tru_on_dinh)."""
    w = np.logspace(-1, 3, 20001)
    Lw = vong.L(w)
    mag, ph = np.abs(Lw), np.unwrap(np.angle(Lw))
    i = np.where(np.diff(np.sign(mag - 1)))[0][-1]
    wc = brentq(lambda v: abs(vong.L(v)) - 1, w[i], w[i + 1])
    ph_wc = ph[i] + np.angle(vong.L(wc) / Lw[i])
    j = np.where(np.diff(np.sign(ph + np.pi)))[0][0]
    f = lambda v: ph[j] + np.angle(vong.L(v) / Lw[j]) + np.pi
    w180 = brentq(f, w[j], w[j + 1])
    return np.degrees(ph_wc) + 180, -20 * np.log10(abs(vong.L(w180)))


def so_vong(vong, P_):
    """Số vòng quấn của L(jω), ω ∈ (−∞, ∞), quanh điểm P_ (vòng hở ổn định nên ≠ 0 nghĩa là bị bao)."""
    w = np.logspace(-4, 4, 200000)
    w = np.concatenate([-w[::-1], w])
    a = np.unwrap(np.angle(vong.L(w) - P_))
    return int(round((a[-1] - a[0]) / (2 * np.pi)))


def can_bang_dieu_hoa(vong, R=R_DANH):
    """Nghiệm của 1 + N(x)L(jω) = 0. Với mỗi ω: −1/L(jω) phải có pha −φ(x); suy ra x_φ, rồi so độ lớn.
    ρ(ω) = |L(jω)|·|N(x_φ)|; nghiệm khi ρ = 1. Trả về (danh sách nghiệm, dự trữ so với quỹ tích −1/N tính bằng dB)."""
    w = np.linspace(0.5, 100.0, 200001)
    Lw = vong.L(w)
    phi_can = -np.angle(-1 / Lw)
    ok = (phi_can >= 0) & (phi_can <= PHI1[-1])
    x_phi = np.exp(np.interp(phi_can, PHI1, np.log(X1)))
    rho = np.where(ok, np.abs(Lw) * np.interp(np.log(x_phi), np.log(X1), MAG1), np.nan)
    nghiem = []
    for k in np.where(np.diff(np.sign(rho - 1)) != 0)[0]:
        if not (ok[k] and ok[k + 1]):
            continue
        f = (rho[k] - 1) / (rho[k] - rho[k + 1])
        ww, xx = w[k] + f * (w[k + 1] - w[k]), x_phi[k] + f * (x_phi[k + 1] - x_phi[k])
        on_dinh = so_vong(vong, -1 / N_cua(1.02 * xx)) == 0
        A = xx * R / ww
        Dm = abs(N_cua(xx)) * A
        nghiem.append(dict(w=ww, x=xx, A=A, D=Dm, Q=Dm * abs(vong.Gq(ww)), on_dinh=on_dinh))
    rho_max = np.nanmax(rho) if np.any(ok) else np.nan
    return nghiem, -20 * np.log10(rho_max)


# ---------------------------------------------------------------------------------------------------------------
# 3. Mô phỏng
TRIM = {V: trim(P, V) for V in V_LUOI}


def sim_co_lap(V, wn, tau, goc, q0_deg, T=40.0, dt=0.001):
    """Vòng chúc ngóc cô lập: θ'' = −a1 θ' − a2 θ + a3 δ (lệch so với trim, rời rạc ZOH chính xác), δ = Surfaces(lệnh),
    lệnh = δe_trim − kp θ − kd q. goc = False: bỏ giới hạn góc."""
    a1, a2, a3 = D.he_so(V)
    kp, kd = D.he_so_theo_cach(CACH, V, wn)
    Mx = expm(np.array([[0, 1, 0], [-a2, -a1, a3], [0, 0, 0]]) * dt)
    Ad, Bd = Mx[:2, :2], Mx[:2, 2]
    de0 = TRIM[V]["u"][0]
    act = Surfaces(DMAX if goc else 1e3, R_DANH, tau, dt, np.array([de0, 0.0, 0.0]))
    x = np.array([0.0, np.radians(q0_deg)])
    n = int(round(T / dt))
    log = np.empty((n, 4))
    for k in range(n):
        c = de0 - kp * x[0] - kd * x[1]
        d = act.step(np.array([c, 0.0, 0.0]))[0]
        log[k] = (k * dt, c - de0, d - de0, x[1])
        x = Ad @ x + Bd * (d - de0)
    return log, None


def sim_day_du(V, wn, tau, goc, q0_deg, T=40.0, dt=0.002):
    """Mô hình đầy đủ: HybridUAV + Autopilot (hệ số tính ở 25 m/s như nhiệm vụ T1, trim ở V) + EMS tạm của repo.
    Lệnh giữ h = 100 m, Va = V, hướng 0; kích q(0) = q0_deg."""
    ov = {"actuators.delay_servo": tau}
    if not goc:
        ov["actuators.delta_max_deg"] = 1e3
    m = HybridUAV(dt=dt, overrides=ov)
    tV = m.reset(Va=V)
    ap = Autopilot(m.P, trim(m.P, 25.0), dict(phi_max=np.radians(m.P["phi_max_deg"]),
                                             theta_max=np.radians(m.P["theta_max_deg"])), wn_th=wn)
    ap.u_trim, ap.th_trim = tV["u"].copy(), tV["x"][7]
    ems = FrequencySplitEMS(m.pt)
    m.x[10] = np.radians(q0_deg)
    lenh = dict(h=100.0, Va=V, chi=0.0)
    n = int(round(T / dt))
    log = np.full((n, 5), np.nan)
    for k in range(n):
        u, _ = ap(m.x, m.aux, lenh, dt)
        i_fc, p_b = ems.update(m.p_load_now(), dt)
        try:
            o = m.step(u, i_fc, p_b)
        except RuntimeError:
            return log[:k], k * dt
        log[k] = (k * dt, u[0] - tV["u"][0], o["delta"][0] - tV["u"][0], o["x"][10], o["Va"])
    return log, None


def do_dao_dong(log, t_bo):
    """Đo dao động trong dải vòng chúc ngóc (≥ W_MIN rad/s) ở đoạn t ≥ t_bo. Chu kỳ tách theo điểm qua 0 đi lên của q
    đã lọc thông dải; mỗi chu kỳ lấy biên độ hài cơ bản của lệnh δe (A), δe (D), q (Q). Trả về None nếu không dao động
    hoặc tắt dần; kèm biên độ q tần thấp (< W_MIN) đỉnh-đỉnh và tỉ số đỉnh-đỉnh 1/3 cuối / 1/3 đầu của đoạn đo."""
    s = log[:, 0] >= t_bo
    t, c, d, q = log[s, 0], log[s, 1], log[s, 2], log[s, 3]
    h = t[1] - t[0]
    b, a = butter(2, [W_MIN / (2 * np.pi), 60 / (2 * np.pi)], btype="band", fs=1 / h)
    qb = filtfilt(b, a, q)
    bl, al = butter(2, W_MIN / (2 * np.pi), fs=1 / h)
    ql = filtfilt(bl, al, q)
    q_thap = np.degrees(np.ptp(ql))
    ba3 = len(ql) // 3
    q_thap_tang = np.ptp(ql[-ba3:]) / max(np.ptp(ql[:ba3]), 1e-12)
    up = np.where((qb[:-1] < 0) & (qb[1:] >= 0))[0]
    if len(up) < 6 or np.degrees(np.ptp(qb)) < 2.0:
        return dict(co=False, q_thap=q_thap, q_thap_tang=q_thap_tang)
    T_c, A, Dd, Q = [], [], [], []
    for i0, i1 in zip(up[:-1], up[1:]):
        tt = t[i0:i1]
        wc = 2 * np.pi / (len(tt) * h)
        e = np.exp(-1j * wc * tt)
        h1 = lambda y: np.degrees(abs(2 * np.mean((y[i0:i1] - y[i0:i1].mean()) * e)))
        T_c.append(len(tt) * h)
        A.append(h1(c)); Dd.append(h1(d)); Q.append(h1(q))
    Q = np.array(Q)
    ba = len(qb) // 3
    tang = np.ptp(qb[-ba:]) / max(np.ptp(qb[:ba]), 1e-12)   # đỉnh-đỉnh 1/3 cuối / 1/3 đầu của đoạn đo
    # tần số: đỉnh phổ của q trong dải (với dao động bị điều biến, đây là tần số của các chu kỳ mang nhiều năng lượng)
    nf = 1 << 18
    F = np.abs(np.fft.rfft((qb - qb.mean()) * np.hanning(len(qb)), nf))
    f = np.fft.rfftfreq(nf, h) * 2 * np.pi
    trong = (f >= W_MIN) & (f <= 60)
    w_pho = f[trong][np.argmax(F[trong])]
    # dao động tự duy trì trong dải vòng chúc ngóc: ≥ 90 % số chu kỳ có biên độ q ≥ 2 °/s và không tắt dần
    co = np.percentile(Q, 10) >= 2.0 and tang >= 0.8
    return dict(co=co, w=w_pho, w_chu_ky=2 * np.pi / np.median(T_c), A=np.median(A), D=np.median(Dd), Q=np.median(Q),
                Q10=np.percentile(Q, 10), Q90=np.percentile(Q, 90), A10=np.percentile(A, 10), A90=np.percentile(A, 90),
                tang=tang, q_thap=q_thap, q_thap_tang=q_thap_tang)


# ---------------------------------------------------------------------------------------------------------------
def so(v, n=1):
    """Số thập phân dấu phẩy, dấu trừ "−" cho văn bản."""
    t = f"{v:.{n}f}"
    if float(t) == 0:
        t = t.lstrip("-")
    return t.replace("-", "−").replace(".", ",")


def mo_ta_nghiem(ng):
    on = [r for r in ng if r["on_dinh"]]
    kh = [r for r in ng if not r["on_dinh"]]
    return (on[0] if on else None), (kh[0] if kh else None)


def mo_ta_sim(r):
    if r is None or not r["co"]:
        return "tắt"
    return (f"{r['w']:.1f} / {r['A']:.0f} / {r['D']:.1f} / {r['Q']:.0f}"
            + (" (đang tăng)" if r["tang"] > 1.25 else ""))


def main():
    ra = ["# T3: hàm mô tả của vòng góc chúc ngóc có giới hạn tốc độ lệch và trễ servo (BẢN NHÁP)", "",
          "Tạo bởi [scripts/ham_mo_ta_T3.py](../scripts/ham_mo_ta_T3.py). Mọi số trong trang này do script đó tính.", ""]

    # --- 1. hàm mô tả
    k1 = XS <= 1.0
    loi_N1 = float(np.max(np.abs(NS[k1] - 1)))
    kb = (XS >= X_B) & (XS <= 100)
    loi_mag = float(np.max(np.abs(np.abs(NS[kb]) / np.abs(ham_mo_ta_59(XS[kb])) - 1)))
    loi_pha = float(np.max(np.abs(np.degrees(np.angle(NS[kb]) - np.angle(ham_mo_ta_59(XS[kb]))))))
    kp_ = (XS > 1.0) & (XS < X_B)
    n59_tp = ham_mo_ta_59(np.maximum(XS[kp_], np.pi / 2))         # công thức [59] dùng ngoài vùng của nó, chỉ để so
    lech_pha_tung_phan = float(np.max(np.abs(np.degrees(np.angle(NS[kp_]) - np.angle(n59_tp)))))
    re_tiem_can = float(np.median((-1 / NS[(XS >= 3) & (XS <= 50)]).real))

    # --- 2. kiểm chéo với du_tru_on_dinh.md (ωn = 9, co_dinh, N = 1)
    md_dt = open(os.path.join(ROOT, "results", "du_tru_on_dinh.md"), encoding="utf-8").read().splitlines()
    dong = [l for l in md_dt if l.startswith("| co_dinh |")][0]
    o_md = [tuple(map(float, c.strip().split("/"))) for c in dong.strip("|").split("|")[1:]]
    kiem = []
    for (V, t), (pm_md, gm_md) in zip([(V, t) for V in D.V_LUOI for t in D.TAU_LUOI], o_md):
        pm, gm = du_tru_tuyen_tinh(Vong("bm", V, 9.0, t))
        kiem.append((V, t, pm, gm, pm_md, gm_md))
    d_pm = max(abs(k[2] - k[4]) for k in kiem)
    d_gm = max(abs(k[3] - k[5]) for k in kiem)

    # --- 3. dự đoán trên lưới
    du = {}
    for mh in ["bm", "6dof"]:
        for wn in WN_LUOI:
            for V in V_LUOI:
                for t in TAU_LUOI:
                    v = Vong(mh, V, wn, t)
                    pm, gm = du_tru_tuyen_tinh(v)
                    ng, dtr = can_bang_dieu_hoa(v)
                    du[mh, wn, V, t] = dict(pm=pm, gm=gm, ng=ng, dtr=dtr)
    print("xong dự đoán", flush=True)

    # --- 4. mô phỏng
    S = {}
    for wn in WN_LUOI:
        for V in V_LUOI:
            for t in TAU_LUOI:
                for goc, ten in [(False, "S1"), (True, "S2")]:
                    for q0 in (Q0_NHO, Q0_LON):
                        log, _ = sim_co_lap(V, wn, t, goc, q0)
                        S[ten, wn, V, t, q0] = do_dao_dong(log, 25.0)
    print("xong mô phỏng cô lập", flush=True)
    LOG_VD = {}
    so_lan_day_du = 0
    for wn in [9.0, 15.0]:
        for V in V_LUOI:
            for t in TAU_LUOI:
                cac = [(True, "S3")] + ([(False, "S4")] if wn == 15.0 else [])
                for goc, ten in cac:
                    log, t_hong = sim_day_du(V, wn, t, goc, Q0_LON)
                    so_lan_day_du += 1
                    r = do_dao_dong(log, 20.0) if t_hong is None else None
                    if r is not None:
                        r["dV"] = float(np.ptp(log[log[:, 0] >= 20.0, 4]))
                    S[ten, wn, V, t, Q0_LON] = r if t_hong is None else dict(co=False, hong=t_hong, q_thap=np.nan)
                    if wn == 15.0 and V == 30.0 and t == 0.046:
                        LOG_VD[ten] = log
                    print(ten, wn, V, t, "xong", flush=True)
    LOG_VD["S1"] = sim_co_lap(30.0, 15.0, 0.046, False, Q0_LON)[0]
    LOG_VD["S2"] = sim_co_lap(30.0, 15.0, 0.046, True, Q0_LON)[0]

    # --- 5. so sánh
    def so_sanh(ten, mh, wns, q0=Q0_LON):
        dong_, cap = [], []
        for wn in wns:
            for V in V_LUOI:
                for t in TAU_LUOI:
                    r = S.get((ten, wn, V, t, q0))
                    if r is None:
                        continue
                    on, _ = mo_ta_nghiem(du[mh, wn, V, t]["ng"])
                    co_sim = bool(r.get("co"))
                    dong_.append((wn, V, t, on is not None, co_sim))
                    if on is not None and co_sim:
                        cap.append((wn, V, t, r["w"] / on["w"] - 1, r["A"] / np.degrees(on["A"]) - 1,
                                    r["Q"] / np.degrees(on["Q"]) - 1))
        return dong_, cap

    def tom_tat_so_sanh(dong_, cap):
        dung = sum(1 for d in dong_ if d[3] == d[4])
        sot = [d for d in dong_ if d[4] and not d[3]]
        thua = [d for d in dong_ if d[3] and not d[4]]
        e = np.array([c[3:] for c in cap]) * 100 if cap else np.zeros((0, 3))
        return dung, len(dong_), sot, thua, e

    ten_ca = lambda d: f"ωn {d[0]:.0f}, V {so(d[1])}, τ {so(d[2], 3)}"
    KQ = {}
    for ten, mh, wns in [("S1", "bm", WN_LUOI), ("S2", "bm", WN_LUOI), ("S3", "6dof", [9.0, 15.0]), ("S4", "6dof", [15.0])]:
        KQ[ten] = tom_tat_so_sanh(*so_sanh(ten, mh, wns))
    an = [(wn, V, t) for wn in WN_LUOI for V in V_LUOI for t in TAU_LUOI
          if du["bm", wn, V, t]["pm"] > 0 and mo_ta_nghiem(du["bm", wn, V, t]["ng"])[0] is not None]
    an_sim = [(wn, V, t) for (wn, V, t) in an
              if not S["S1", wn, V, t, Q0_NHO]["co"] and S["S1", wn, V, t, Q0_LON]["co"]]
    co_lc_bm = [(wn, V, t) for wn in WN_LUOI for V in V_LUOI for t in TAU_LUOI
                if mo_ta_nghiem(du["bm", wn, V, t]["ng"])[0] is not None]
    bien_goc = {V: (np.degrees(DMAX + TRIM[V]["u"][0]), np.degrees(DMAX - TRIM[V]["u"][0])) for V in V_LUOI}
    A_min_lc = min(np.degrees(mo_ta_nghiem(du["bm", wn, V, t]["ng"])[0]["A"]) for (wn, V, t) in co_lc_bm)
    vd_mod = S["S3", 15.0, 30.0, 0.046, Q0_LON]

    # --- 6. viết trang kết quả
    def khoang(e, j):
        return f"{so(e[:, j].min(), 0)} đến {so(e[:, j].max(), 0)} %" if len(e) else "—"

    ra += ["## Mục đích", "",
           "Trả lời phần T3 của [docs/MUC_DICH.md](../docs/MUC_DICH.md) mục 6: khâu giới hạn tốc độ lệch cánh lái cộng trễ "
           "servo có sinh dao động tự duy trì (chu kỳ giới hạn) trong vòng góc chúc ngóc của bộ mốc không, ở biên độ và "
           "tần số nào, và phân tích hàm mô tả dự đoán đúng tới đâu so với mô phỏng phi tuyến. Trước đây repo mới có dự "
           "trữ ổn định tuyến tính ([du_tru_on_dinh.md](du_tru_on_dinh.md)).", "",
           "## Phương pháp", "",
           f"- **Hàm mô tả bằng số.** Đưa A·sin(ωt) qua khâu giới hạn tốc độ rời rạc (luật bước của "
           f"[sim/actuators.py](../sim/actuators.py), {len(XS)} giá trị x, 12 000 bước mỗi chu kỳ), tìm nghiệm tuần hoàn xác "
           f"lập bằng phép bắn (sai số tuần hoàn {SAI_SO_TUAN_HOAN:.1e}), lấy hài cơ bản. N chỉ phụ thuộc x = A·ω/R "
           f"(R = {P['rate_max_deg_s']:.0f} °/s, siêu tham số [{R_KHOANG[0]:.0f}, {R_KHOANG[1]:.0f}]); vì vậy họ đường "
           "−1/N(A) ở mọi ω trùng thành một quỹ tích, chỉ khác nhãn biên độ A = x·R/ω.",
           "- **Vòng hở** cắt tại đầu vào servo như [scripts/du_tru_on_dinh.py](../scripts/du_tru_on_dinh.py): "
           "L(s) = e^{−sτ}·a3·(kp + kd·s)/(s² + a1·s + a2), a1..a3 theo BM Eq. 5.29 ở tốc độ V, kp, kd của bộ mốc BM "
           "Ch. 6 tính ở 25 m/s và giữ cố định (cách `co_dinh`, giống bộ mốc trong nhiệm vụ T1). Bản `6dof`: L từ tuyến "
           "tính hóa số mô hình 6 bậc tự do của repo (u, w, q, θ; ga giữ ở trim), dùng để so với mô hình đầy đủ.",
           "- **Cân bằng điều hòa** 1 + N(x)·L(jω) = 0: tìm ω mà −1/L(jω) có cùng pha với N(x) rồi so độ lớn; "
           "chu kỳ ổn định hay không xét bằng số vòng Nyquist bao điểm −1/N khi tăng biên độ 2 %. Cột \"dự trữ so với "
           "−1/N\" là số dB phải tăng độ lợi vòng để L chạm quỹ tích (âm: đã cắt).",
           f"- **Mô phỏng phi tuyến**, kích q(0) = {so(Q0_NHO, 0)} °/s (nhỏ) và {so(Q0_LON, 0)} °/s (lớn), đo ở đoạn cuối "
           "(25–40 s với vòng cô lập, 20–40 s với mô hình đầy đủ): tần số, biên độ hài cơ bản của lệnh δe (A), δe thật (D) "
           "và q (Q), trung vị theo từng chu kỳ. S1: vòng cô lập (đúng mô hình tuyến tính của L), servo chỉ giới hạn "
           "tốc độ + trễ, dt 0,001 s. S2: như S1 nhưng servo đủ như repo (thêm giới hạn góc ±27,5° tuyệt đối, tức "
           "lệch không đối xứng quanh trim). S3: mô hình đầy đủ của repo (HybridUAV + Autopilot, hệ số ở 25 m/s), servo "
           "đủ, dt 0,002 s. S4: như S3 nhưng bỏ giới hạn góc (chỉ ωn 15). "
           f"Tổng {so_lan_day_du} lần chạy mô hình đầy đủ (mỗi lần 40 s, kích lớn).",
           f"- Với dt mặc định 0,01 s của repo, trễ 0,046 s bị làm tròn thành 0,05 s (5 bước); ở đây dùng dt 0,002 s "
           "(vòng đầy đủ) và 0,001 s (vòng cô lập) để trễ đúng bằng số nguyên bước.", ""]

    e1, e4 = KQ["S1"][4], KQ["S4"][4]
    ti_le, chi_bm = [], []
    for wn in WN_LUOI:
        for V in V_LUOI:
            for t in TAU_LUOI:
                ob, o6 = mo_ta_nghiem(du["bm", wn, V, t]["ng"])[0], mo_ta_nghiem(du["6dof", wn, V, t]["ng"])[0]
                if ob and o6:
                    ti_le.append(ob["A"] / o6["A"])
                elif ob:
                    chi_bm.append((wn, V, t))
    khong_wn9 = all(not (S.get((ten, 9.0, V, t, q0)) or {}).get("co", False) for ten in ["S1", "S2", "S3"]
                    for V in V_LUOI for t in TAU_LUOI for q0 in (Q0_NHO, Q0_LON)) and \
        all(mo_ta_nghiem(du[mh, 9.0, V, t]["ng"])[0] is None for mh in ["bm", "6dof"] for V in V_LUOI for t in TAU_LUOI)
    thap9 = [S["S3", 9.0, V, t, Q0_LON]["q_thap"] for V in V_LUOI if V >= 25 for t in TAU_LUOI]
    thap9_t = [S["S3", 9.0, V, t, Q0_LON]["q_thap_tang"] for V in V_LUOI if V >= 25 for t in TAU_LUOI]
    sai_14 = [(ten, mh, d) for ten, mh in [("S1", "bm"), ("S4", "6dof")] for d in KQ[ten][2] + KQ[ten][3]]
    sat_ca = all(abs(du[mh, d[0], d[1], d[2]]["dtr"]) < 1.0 for _, mh, d in sai_14)
    lech_pm = max(du["6dof", wn, V, t]["pm"] - du["bm", wn, V, t]["pm"] for wn in WN_LUOI for V in V_LUOI for t in TAU_LUOI)
    ra += ["## Kết quả chính", "",
           f"1. **Hàm mô tả số khớp công thức [59]** ở vùng bão hòa toàn phần x ≥ {so(X_B, 3)} (x = A·ω/R): sai lệch "
           f"|N| ≤ {loi_mag * 100:.1e} %, pha ≤ {so(loi_pha, 2)}°. Ở vùng bão hòa một phần (1 < x < {so(X_B, 3)}) "
           f"công thức [59] không áp dụng (lệch pha tới {so(lech_pha_tung_phan, 0)}°), giá trị số được dùng. Quỹ tích −1/N "
           f"đi từ −1 xuống dưới theo đường thẳng đứng Re ≈ {so(re_tiem_can, 3)} (= −π²/8 suy từ công thức [59]).",
           f"2. **Kiểm chéo khi A nhỏ:** N = 1 với x ≤ 1 (sai số số {loi_N1:.1e}); dự trữ tuyến tính tính lại từ L khớp "
           f"[du_tru_on_dinh.md](du_tru_on_dinh.md) (ωn 9, `co_dinh`, 12 ô): lệch lớn nhất {so(d_pm, 2)}° và "
           f"{so(d_gm, 3)} dB, tức bằng sai số làm tròn của bảng đó.",
           f"3. **Dự đoán (mô hình BM, R = 178 °/s):** ωn = 9 không có chu kỳ giới hạn ở cả 9 ô V × τ "
           f"(dự trữ so với −1/N nhỏ nhất {so(min(du['bm', 9.0, V, t]['dtr'] for V in V_LUOI for t in TAU_LUOI), 1)} dB). "
           f"Có chu kỳ giới hạn ổn định ở {len(co_lc_bm)}/27 ô, trong đó {len(an)} ô vòng tuyến tính vẫn ổn định "
           "(chu kỳ \"ẩn\": cần kích đủ lớn, có một chu kỳ không ổn định làm ngưỡng). Biên độ lệnh δe dự đoán của chu kỳ "
           f"ổn định ≥ {so(A_min_lc, 0)}°, vượt xa biên góc quanh trim (phía âm: "
           + ", ".join(f"{so(bien_goc[V][0], 1)}° ở {so(V)} m/s" for V in V_LUOI) + ").",
           f"4. **Khi đúng giả thiết (servo chỉ có giới hạn tốc độ + trễ), hàm mô tả dự đoán tốt.** Vòng cô lập S1 (kích "
           f"lớn): đúng có/không ở {KQ['S1'][0]}/{KQ['S1'][1]} ô; ở {len(e1)} ô cùng có chu kỳ, sai lệch tần số "
           f"{khoang(e1, 0)}, biên độ lệnh δe {khoang(e1, 1)}, biên độ q {khoang(e1, 2)}. Mô hình đầy đủ bỏ giới hạn góc "
           f"S4 (so với L `6dof`): đúng {KQ['S4'][0]}/{KQ['S4'][1]} ô, tần số {khoang(e4, 0)}, biên độ lệnh {khoang(e4, 1)}. "
           + ((("Sai có/không chỉ ở ô mà L sát quỹ tích −1/N (|dự trữ| < 1 dB): " if sat_ca else "Sai có/không ở: ")
               + "; ".join(f"{ten_ca(d)} ({ten}, {mh}: dự đoán {'có' if d[3] else 'không có'} chu kỳ, dự trữ so với −1/N "
                           f"{so(du[mh, d[0], d[1], d[2]]['dtr'], 1)} dB; mô phỏng {'có' if d[4] else 'không có'})"
                           for ten, mh, d in sai_14) + ". ") if sai_14 else "")
           + f"Ở {len(an)} ô vòng tuyến tính ổn định mà hàm mô tả vẫn báo chu kỳ (\"ẩn\", có chu kỳ không ổn định làm "
           f"ngưỡng), S1 cho kích nhỏ tắt dần còn kích lớn rơi vào chu kỳ ở {len(an_sim)} ô"
           + ("" if len(an_sim) == len(an) else " (ô còn lại: " + "; ".join(
               f"{ten_ca(d)}, PM tuyến tính {so(du['bm', d[0], d[1], d[2]]['pm'], 1)}°, kích nhỏ cũng lớn dần"
               for d in an if d not in an_sim) + ")") + ".",
           f"5. **Biên độ dự đoán rất nhạy với mô hình tuyến tính:** quỹ tích −1/N gần như thẳng đứng nên L dịch ít cũng đổi "
           f"điểm cắt nhiều. Ở {len(ti_le)} ô cả `bm` và `6dof` đều báo chu kỳ, A* của `bm` gấp "
           f"{so(min(ti_le), 1)}–{so(max(ti_le), 1)} lần của `6dof`; {len(chi_bm)} ô chỉ `bm` báo chu kỳ "
           f"(mô hình BM Eq. 5.29 bỏ động học lực nâng nên dự trữ pha thấp hơn `6dof` tới {so(lech_pm, 0)}°).",
           f"6. **Với servo đủ của repo (có giới hạn góc), hàm mô tả chỉ của giới hạn tốc độ sai nhiều.** Vòng cô lập S2: "
           f"đúng có/không {KQ['S2'][0]}/{KQ['S2'][1]} ô, dự đoán thừa {len(KQ['S2'][3])} ô"
           + (f", đều là ô \"ẩn\" ({len(KQ['S2'][3])}/{len(an)} chu kỳ ẩn biến mất; giải thích có thể: giới hạn góc chặn "
              "lệnh trước khi khâu tốc độ bão hòa đủ sâu để thêm đủ trễ pha)" if all(d[:3] in an for d in KQ["S2"][3]) else "")
           + "; ở các ô còn chu kỳ, tần số "
           f"{khoang(KQ['S2'][4], 0)}, biên độ lệnh {khoang(KQ['S2'][4], 1)}. Mô hình đầy đủ S3 (so với L `6dof`): đúng "
           f"{KQ['S3'][0]}/{KQ['S3'][1]} ô, dự đoán thừa {len(KQ['S3'][3])} ô"
           + (" (" + "; ".join(ten_ca(d) for d in KQ["S3"][3]) + ")" if KQ["S3"][3] else "")
           + f"; ở các ô còn chu kỳ, tần số {khoang(KQ['S3'][4], 0)}, biên độ lệnh {khoang(KQ['S3'][4], 1)}. "
           + (f"Ô của T1 (ωn 15, V 30, τ 0,046): dao động bị điều biến mạnh, Q từng chu kỳ {so(vd_mod['Q10'], 0)}–"
              f"{so(vd_mod['Q90'], 0)} °/s (phân vị 10–90 %), tốc độ bay dao động {so(vd_mod['dV'], 1)} m/s đỉnh-đỉnh; "
              f"hàm mô tả (`6dof`) báo Q* {so(np.degrees(mo_ta_nghiem(du['6dof', 15.0, 30.0, 0.046]['ng'])[0]['Q']), 0)} °/s. "
              if vd_mod and vd_mod.get("co") else "")
           + (f"ωn 9: không có chu kỳ giới hạn trong cả dự đoán lẫn S1–S3." if khong_wn9 else
              "ωn 9: có mô phỏng thấy dao động trong dải vòng chúc ngóc (xem Bảng 4).")
           + (f" Ngoài phạm vi T3: S3 ở ωn 9, V ≥ 25 m/s còn dao động q tần thấp (< 4 rad/s) {so(min(thap9), 0)}–"
              f"{so(max(thap9), 0)} °/s đỉnh-đỉnh không tắt trong đoạn đo (tỉ số cuối/đầu {so(min(thap9_t), 2)}–"
              f"{so(max(thap9_t), 2)}), chưa xét nguyên nhân." if thap9 and min(thap9_t) > 0.8 else ""),
           "7. **Kết luận cho đề tài:** cơ chế \"giới hạn tốc độ + trễ sinh chu kỳ giới hạn, kể cả chu kỳ ẩn khi vòng tuyến "
           "tính còn ổn định\" được hàm mô tả và mô phỏng xác nhận trên vòng chúc ngóc của bộ mốc (ủng hộ L3, L4 trong "
           "[LUAN_DIEM.md](../docs/LUAN_DIEM.md)), nhưng chỉ ở ωn 12–15; ωn 9 thì không. Với Aerosonde, giới hạn góc quanh "
           "trim bị chạm trước hoặc cùng lúc với giới hạn tốc độ, nên dùng hàm mô tả của riêng khâu tốc độ để kết luận "
           "định lượng về mô hình đầy đủ (có/không dao động, biên độ) là **không đáng tin**; cần mô tả kết hợp góc + tốc "
           "độ (hai đầu vào, có thành phần lệch) hoặc dựa vào mô phỏng.", ""]

    ra += ["## Giới hạn của phân tích", "",
           "- Hàm mô tả là gần đúng hài bậc nhất: bỏ các hài cao của sóng tam giác (hài 3 bằng 1/9 hài cơ bản) và giả "
           "thiết phần tuyến tính lọc đủ. Chu kỳ giới hạn nó dự đoán chỉ là ứng viên; tóm tắt [55] cũng ghi rằng hàm mô tả "
           "và mô phỏng từ lân cận cân bằng có thể bỏ sót dao động ẩn, và [57] ghi hàm mô tả là gần đúng hài bậc nhất.",
           "- Chỉ mô tả khâu giới hạn tốc độ (đúng yêu cầu T3); giới hạn góc của repo lệch không đối xứng quanh trim "
           f"(ở {so(V_LUOI[0])} m/s trim cần {so(np.degrees(TRIM[V_LUOI[0]]['u'][0]), 1)}°, chỉ cách giới hạn "
           f"{so(bien_goc[V_LUOI[0]][0], 2)}°), nên cần hàm mô tả hai đầu vào (có độ lệch) mới mô tả được S2, S3. Chưa làm.",
           "- Vòng hở chỉ là vòng góc chúc ngóc; vòng độ cao, tốc độ, hướng và nguồn không có trong L. Mô hình BM Eq. 5.29 "
           "bỏ động học lực nâng (α ≈ θ), nên dự trữ pha khác bản `6dof` vài độ (bảng dưới).",
           "- Biên độ dự đoán tỉ lệ thuận với R (A* = x*·R/ω*, x* và ω* không đổi theo R) nếu chỉ có giới hạn tốc độ; "
           f"với R = {R_KHOANG[0]:.0f} °/s mọi biên độ nhân {so(R_KHOANG[0] / P['rate_max_deg_s'], 2)}, với "
           f"{R_KHOANG[1]:.0f} °/s nhân {so(R_KHOANG[1] / P['rate_max_deg_s'], 2)}. Mô phỏng chỉ chạy R = 178 °/s.",
           "- Mô phỏng chỉ thử hai mức kích (q(0) 2 và 150 °/s), không gió; không quét hết miền hút. \"Tắt\" nghĩa là "
           "với hai mức kích này không thấy dao động trong dải ≥ 4 rad/s ở đoạn cuối.",
           "- Biên x = √(1 + π²/4) của vùng bão hòa toàn phần và tiệm cận −π²/8 do nhóm tự suy ra từ dạng sóng tam giác, "
           "không lấy từ nguồn; số liệu dùng trong phân tích là hàm mô tả tính bằng số.", ""]

    # bảng 1: hàm mô tả
    ra += ["## Bảng 1. Hàm mô tả số so với công thức [59]", "",
           "| x = Aω/R | \\|N\\| số | pha số (°) | \\|N\\| [59] | pha [59] (°) | Re(−1/N) |", "|---|---|---|---|---|---|"]
    for xv in [0.5, 1.0, 1.2, 1.5, 1.862, 2.0, 3.0, 5.0, 10.0, 30.0, 100.0]:
        n = N_cua(xv) if xv >= 1 else NS[np.argmin(np.abs(XS - xv))]
        n59 = ham_mo_ta_59(xv) if xv >= X_B - 1e-3 else None
        ra.append(f"| {xv:g} | {abs(n):.4f} | {np.degrees(np.angle(n)):.2f} | "
                  + (f"{abs(n59):.4f} | {np.degrees(np.angle(n59)):.2f}" if n59 is not None else "— | —")
                  + f" | {(-1 / n).real:.3f} |")

    # bảng 2: kiểm chéo
    ra += ["", "## Bảng 2. Kiểm chéo khi A nhỏ (N = 1): dự trữ từ L của script này so với du_tru_on_dinh.md (ωn 9, co_dinh)", "",
           "| V (m/s) | τ (s) | pha (°) script | biên độ (dB) script | pha (°) du_tru_on_dinh.md | biên độ (dB) du_tru_on_dinh.md |",
           "|---|---|---|---|---|---|"]
    for V, t, pm, gm, pm_md, gm_md in kiem:
        ra.append(f"| {V} | {t} | {pm:.2f} | {gm:.3f} | {pm_md:.0f} | {gm_md:.1f} |")

    # bảng 3: dự đoán
    ra += ["", "## Bảng 3. Dự đoán của hàm mô tả (R = 178 °/s)", "",
           "Dự trữ tuyến tính (N = 1) và dự trữ so với quỹ tích −1/N; chu kỳ ổn định: ω* (rad/s), x*, biên độ hài cơ bản "
           "của lệnh δe A*, của δe D* (độ) và của q Q* (°/s); chu kỳ không ổn định (ngưỡng): ω, A. \"—\": không có.", "",
           "| Mô hình | ωn | V | τ | PM (°) | GM (dB) | dự trữ so với −1/N (dB) | ω* | x* | A* | D* | Q* | ngưỡng ω / A |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for mh in ["bm", "6dof"]:
        for wn in WN_LUOI:
            for V in V_LUOI:
                for t in TAU_LUOI:
                    r = du[mh, wn, V, t]
                    on, kh = mo_ta_nghiem(r["ng"])
                    c = [f"{r['pm']:.0f}", f"{r['gm']:.1f}", f"{r['dtr']:.1f}"]
                    c += ([f"{on['w']:.1f}", f"{on['x']:.2f}", f"{np.degrees(on['A']):.0f}", f"{np.degrees(on['D']):.1f}",
                           f"{np.degrees(on['Q']):.0f}"] if on else ["—"] * 5)
                    c.append(f"{kh['w']:.1f} / {np.degrees(kh['A']):.0f}" if kh else "—")
                    ra.append(f"| {mh} | {wn:.0f} | {V} | {t} | " + " | ".join(c) + " |")

    # bảng 4: so sánh
    ra += ["", "## Bảng 4. Dự đoán so với mô phỏng", "",
           "Mỗi ô mô phỏng: ω (rad/s) / A (độ) / D (độ) / Q (°/s), trung vị theo chu kỳ; \"tắt\": không có dao động trong "
           "dải ≥ 4 rad/s ở đoạn cuối. Dự đoán của S1, S2 lấy từ mô hình `bm`, của S3, S4 từ `6dof` (Bảng 3). Hàm mô tả "
           "KHÔNG chứa giới hạn góc, nên cột S2, S3 là phép thử dự đoán khi giả thiết bị vi phạm.", "",
           "| ωn | V | τ | dự đoán bm ω*/A*/D*/Q* | S1 kích nhỏ | S1 kích lớn | S2 kích nhỏ | S2 kích lớn | dự đoán 6dof | S3 (đủ) | S4 (bỏ góc) | q tần thấp S3 đ-đ °/s (cuối/đầu) |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    fmt_du = lambda on: (f"{on['w']:.1f} / {np.degrees(on['A']):.0f} / {np.degrees(on['D']):.1f} / {np.degrees(on['Q']):.0f}"
                         if on else "—")
    for wn in WN_LUOI:
        for V in V_LUOI:
            for t in TAU_LUOI:
                c = [fmt_du(mo_ta_nghiem(du["bm", wn, V, t]["ng"])[0])]
                c += [mo_ta_sim(S["S1", wn, V, t, Q0_NHO]), mo_ta_sim(S["S1", wn, V, t, Q0_LON]),
                      mo_ta_sim(S["S2", wn, V, t, Q0_NHO]), mo_ta_sim(S["S2", wn, V, t, Q0_LON])]
                c.append(fmt_du(mo_ta_nghiem(du["6dof", wn, V, t]["ng"])[0]))
                for ten in ["S3", "S4"]:
                    r = S.get((ten, wn, V, t, Q0_LON))
                    if r is None:
                        c.append("chưa chạy")
                    elif r.get("hong") is not None:
                        c.append(f"mất kiểm soát {r['hong']:.1f} s")
                    else:
                        c.append(mo_ta_sim(r) + (f" (Q {r['Q10']:.0f}–{r['Q90']:.0f})" if r["co"] else ""))
                r3 = S.get(("S3", wn, V, t, Q0_LON))
                c.append(f"{r3['q_thap']:.1f} ({r3['q_thap_tang']:.2f})" if r3 is not None and not np.isnan(r3.get("q_thap", np.nan)) else "—")
                ra.append(f"| {wn:.0f} | {V} | {t} | " + " | ".join(c) + " |")
    ra += ["", "ω là đỉnh phổ của q trong dải 4–60 rad/s; A, D, Q là trung vị theo chu kỳ, ngoặc sau S3, S4 là phân vị "
           "10–90 % của Q (độ điều biến). Cột cuối: q tần thấp (< 4 rad/s, vòng ngoài/phugoid) đỉnh-đỉnh trong đoạn đo của "
           "S3, trong ngoặc là tỉ số đỉnh-đỉnh 1/3 cuối / 1/3 đầu (> 1: đang lớn lên); dao động này không thuộc vòng chúc "
           "ngóc, hàm mô tả ở đây không dự đoán nó và T3 chưa xét nguyên nhân.", "",
           "Hình: [T3.png](T3.png) — (a), (b) hàm mô tả số và công thức [59]; (c), (d) Nyquist L(jω) với quỹ tích −1/N; "
           "(e), (f) tần số và biên độ dự đoán so với mô phỏng; (g), (h) diễn biến q và δe ở ωn 15, V 30, τ 0,046.", ""]
    open(os.path.join(ROOT, "results", "T3.md"), "w", encoding="utf-8").write("\n".join(ra))
    print("\n".join(ra))
    ve_hinh(du, S, LOG_VD)


def ve_hinh(du, S, LOG_VD):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    MAU = ["#257de0", "#f47230", "#00b894"]                     # 3 ô đầu của bảng màu đã kiểm (dataviz)
    CHU, CHU2, LUOI = "#191919", "#666666", "#e6e6e6"
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": CHU2, "axes.labelcolor": CHU, "xtick.color": CHU2,
                         "ytick.color": CHU2, "axes.grid": True, "grid.color": LUOI, "grid.linewidth": 0.6,
                         "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2})
    fig, ax = plt.subplots(4, 2, figsize=(12, 20), gridspec_kw=dict(height_ratios=[1, 1.9, 1.2, 1]))
    ax = ax.ravel()
    xx = np.logspace(0, 2, 400)
    k = (XS >= 1) & (XS <= 100)
    ax[0].semilogx(XS[k], np.abs(NS[k]), color=MAU[0], label="số (script)")
    x59 = xx[xx >= X_B]
    ax[0].semilogx(x59, np.abs(ham_mo_ta_59(x59)), "--", color=CHU, lw=1.2, label="công thức [59], x ≥ 1,862")
    ax[0].set_xlabel("x = A·ω/R"); ax[0].set_ylabel("|N|"); ax[0].legend(frameon=False)
    ax[0].set_title("(a) Độ lợi hàm mô tả khâu giới hạn tốc độ", loc="left", color=CHU)
    ax[1].semilogx(XS[k], np.degrees(np.angle(NS[k])), color=MAU[0], label="số (script)")
    ax[1].semilogx(x59, np.degrees(np.angle(ham_mo_ta_59(x59))), "--", color=CHU, lw=1.2, label="công thức [59]")
    ax[1].set_xlabel("x = A·ω/R"); ax[1].set_ylabel("pha của N (°)"); ax[1].legend(frameon=False)
    ax[1].set_title("(b) Pha hàm mô tả", loc="left", color=CHU)

    w = np.linspace(2, 200, 6000)
    xl = np.concatenate([np.linspace(1, 3, 200), np.logspace(np.log10(3), np.log10(300), 300)])
    loc = -1 / N_cua(xl)
    for j, V in enumerate([25.0, 30.0]):
        a = ax[2 + j]
        for i, wn in enumerate(WN_LUOI):
            Lw = Vong("bm", V, wn, 0.046).L(w)
            a.plot(Lw.real, Lw.imag, color=MAU[i], label=f"L(jω), ωn {wn:.0f}")
            for r in du["bm", wn, V, 0.046]["ng"]:
                p = -1 / N_cua(r["x"])
                a.plot(p.real, p.imag, "o" if r["on_dinh"] else "s", ms=8, mfc=MAU[i] if r["on_dinh"] else "white",
                       mec=MAU[i], mew=2, zorder=5)
        a.plot(loc.real, loc.imag, color=CHU, lw=2, label="−1/N (mọi A, ω)")
        for xv in [1.5, 2, 3, 5, 10]:
            p = -1 / N_cua(xv)
            a.plot(p.real, p.imag, "|", color=CHU, ms=8)
            a.annotate(f"x={xv:g}", (p.real, p.imag), xytext=(-34, -3), textcoords="offset points", color=CHU2, fontsize=8)
        a.plot(-1, 0, "+", color=CHU, ms=10)
        a.plot([], [], "o", ms=8, mfc=CHU2, mec=CHU2, label="chu kỳ ổn định")
        a.plot([], [], "s", ms=8, mfc="white", mec=CHU2, mew=2, label="chu kỳ không ổn định (ngưỡng)")
        a.set_xlim(-3, 1); a.set_ylim(-7, 1.5); a.set_aspect("equal")
        a.set_xlabel("Re"); a.set_ylabel("Im")
        a.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3)
        a.set_title(f"({'cd'[j]}) Nyquist L(jω), mô hình bm, V {so(V)} m/s, τ 0,046 s", loc="left", color=CHU)

    nhom = [("S1", "bm", "cô lập, chỉ tốc độ + trễ (S1)", MAU[0], "o", True),
            ("S2", "bm", "cô lập, + giới hạn góc (S2)", MAU[1], "o", True),
            ("S4", "6dof", "đầy đủ, bỏ góc (S4)", MAU[2], "o", True),
            ("S3", "6dof", "đầy đủ, servo đủ (S3)", MAU[2], "o", False)]
    for ten, mh, nhan, mau, mk, dac in nhom:
        pw, sw, pa, sa = [], [], [], []
        for wn in WN_LUOI:
            for V in V_LUOI:
                for t in TAU_LUOI:
                    r = S.get((ten, wn, V, t, Q0_LON))
                    on = mo_ta_nghiem(du[mh, wn, V, t]["ng"])[0]
                    if r is not None and r.get("co") and on is not None:
                        pw.append(on["w"]); sw.append(r["w"]); pa.append(np.degrees(on["A"])); sa.append(r["A"])
        kw = dict(ms=8, mew=2, mec=mau, mfc=mau if dac else "white", ls="none", label=f"{nhan}: {len(pw)} ô")
        ax[4].plot(pw, sw, mk, **kw)
        ax[5].plot(pa, sa, mk, **kw)
    for a, lim, ten in [(ax[4], (5, 25), "tần số ω (rad/s)"), (ax[5], (0, 180), "biên độ lệnh δe A (độ)")]:
        a.plot(lim, lim, color=CHU2, lw=1)
        a.set_xlim(lim); a.set_ylim(lim); a.set_xlabel(f"dự đoán: {ten}"); a.set_ylabel(f"mô phỏng: {ten}")
        a.legend(frameon=False, fontsize=8, loc="upper left")
    ax[4].set_title("(e) Tần số chu kỳ giới hạn (ô cả hai cùng có)", loc="left", color=CHU)
    ax[5].set_title("(f) Biên độ lệnh δe (ô cả hai cùng có)", loc="left", color=CHU)

    for j, (cot, nhan) in enumerate([(3, "q (°/s)"), (2, "δe − δe_trim (độ)")]):
        a = ax[6 + j]
        for i, (ten, mau, nh) in enumerate([("S1", MAU[0], "cô lập, chỉ tốc độ + trễ (S1)"),
                                            ("S2", MAU[1], "cô lập, + giới hạn góc (S2)"),
                                            ("S3", MAU[2], "mô hình đầy đủ (S3)")]):
            L = LOG_VD[ten]
            s = (L[:, 0] >= L[-1, 0] - 3)
            a.plot(L[s, 0] - L[s, 0][0], np.degrees(L[s, cot]), color=mau, lw=1.5, label=nh)
        a.set_xlabel("t (s), 3 s cuối"); a.set_ylabel(nhan)
        a.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
    ax[6].set_title("(g) q ở ωn 15, V 30 m/s, τ 0,046 s (kích lớn)", loc="left", color=CHU)
    ax[7].set_title("(h) δe ở cùng trường hợp", loc="left", color=CHU)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "results", "T3.png"), dpi=110)


if __name__ == "__main__":
    main()
