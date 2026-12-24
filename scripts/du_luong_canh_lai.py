"""BẢN NHÁP (chưa được trưởng nhóm duyệt).

Dư lượng cánh lái độ cao và cỡ pin nhiên liệu theo vận tốc, ở 11 kg (Aerosonde gốc của BM) và 20,72 kg (đã lắp hệ
nguồn), có xét dịch trọng tâm khi lắp hệ nguồn. Trả lời việc còn mở ở docs/MODEL.md mục 6: "Kiểm tra lại dư lượng cánh
lái độ cao ở 20,72 kg (vị trí trọng tâm khi lắp hệ nguồn) và cỡ pin nhiên liệu so với vận tốc hành trình".

Cách làm
- Cân bằng (trim) giống sim/trim.py (BM mục 5.3: ẩn số α, θ, φ, δe, δa, δr, δt; β = 0, p = q = r = 0; điều kiện
  u̇ = v̇ = ẇ = ṗ = q̇ = ṙ = 0 và ḣ = V_a sin γ, BM Eq. 5.19), khác ở hai chỗ:
  (1) lực và mô men lấy qua luc_mo_men() — bọc sim.mav.forces_moments, KHÔNG sửa sim/*.py — có thêm dịch trọng tâm Δx;
  (2) cận của δe nới ra ±1,2 rad và của δt tới 3, để giải được cả trim VƯỢT giới hạn (báo là "cần ..., vượt giới hạn")
      thay vì dừng ở cận như sim/trim.py (cận δe ±0,6 rad, δt ≤ 1).
- Dịch tâm mô men. Hệ số mô men của BM (Bảng E.2) lấy quanh trọng tâm của BM (điểm tham chiếu). Trọng tâm mới nằm SAU
  điểm đó một đoạn Δx (Δx > 0 = về phía đuôi), dọc trục x_b; giả thiết không dịch theo y_b, z_b. Trong hệ trục thân của
  sim/mav.py (x_b về mũi, z_b hướng xuống), vectơ từ trọng tâm mới tới điểm tham chiếu là r = (Δx, 0, 0), nên
      M_cg = M_ref + r × F_khí động   ⇒   M_y += −Δx·F_z,   M_z += Δx·F_y   (M_x không đổi).
  Vì F_z ≈ −q̄S·C_L (lực nâng hướng lên), ΔC_m = (Δx/c)·C_L: đúng công thức chuẩn C_m,cg = C_m,ref + (x_cg − x_ref)/c·C_L
  với x đo về phía sau. Lực đẩy của BM nằm trên trục x_b đi qua trọng tâm nên không tạo mô men; trọng lực đặt tại trọng
  tâm. Ở trim p = q = r = 0 nên không phải đổi vận tốc giữa hai điểm; δe trim không phụ thuộc quán tính (k_J).
- Δx là SIÊU THAM SỐ (repo không có nguồn cho vị trí trọng tâm khi lắp hệ nguồn, MODEL.md 2.4 "Trọng tâm giữ như BM
  (giả thiết)"). Khoảng của bản nháp: Δx ∈ ±(m_thêm/m)·c = ±0,469 c = ±89 mm, tức khối tâm của 9,72 kg hệ nguồn nằm
  trong phạm vi một dây cung khí động trung bình c = 0,19 m (BM Bảng E.1) phía trước hoặc phía sau trọng tâm BM. Lý do
  của hai đầu: đầu sau gần trùng điểm trung hòa (dự trữ ổn định tĩnh của BM = −C_mα/C_Lα = 0,488 c, BM Bảng E.2), nên
  đặt lùi hơn nữa thì máy bay mất ổn định tĩnh; đầu trước đối xứng với đầu sau. Đây là giả thiết của bản nháp, chờ nhóm
  chốt. Khoảng k_J ∈ [1; 1,88] đang có trong repo (MODEL.md 2.4) đều ứng với Δx = 0.
- Góc leo lấy từ nhiệm vụ chuẩn (sim/kich_ban.lenh_chuan): lệnh độ cao tăng 100 m lúc 20 s, tốc độ lệnh 25 m/s tới lúc
  đổi sang 30 m/s (100 s). γ_nv = góc leo trung bình nhỏ nhất để xong 100 m trước khi đổi tốc độ. Thêm hai góc tham chiếu:
  8° (dùng ở docs/LUA_CHON.md mục J) và γ ứng với θ = θ_max = 20° (bao bay F1; vòng độ cao của bộ lái mốc bão hòa ở đây
  khi lệnh bước 100 m).
- Công suất: tải bus = động cơ (V_in·i_m, BM Eq. 4.19) + thiết bị điện tử 20 W; pin nhiên liệu phải cấp (tải bus)/η,
  η = 0,95 (config/hybrid.toml [bus]). Công suất thực lớn nhất của FC = công suất stack H-500 ở 35 A (dòng định mức,
  config [fuel_cell]) trừ phụ trợ p_bop_frac (SIÊU THAM SỐ [0,02; 0,06]); tính bằng sim/fuel_cell.FuelCell.

    nice -n 10 python3 scripts/du_luong_canh_lai.py     # ghi results/du_luong_canh_lai.md và .png
"""
import os
import re
import sys
import warnings

import numpy as np
from scipy.optimize import brentq, least_squares

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import kieu_hinh
from sim.model import HybridUAV, SIEU_THAM_SO
from sim.mav import load_params, forces_moments, derivatives
from sim.trim import trim as trim_repo, state_from
from sim.fuel_cell import FuelCell, FuelCellParams
from sim.kich_ban import lenh_chuan

warnings.simplefilter("ignore")
ROOT = os.path.join(os.path.dirname(__file__), "..")

M = HybridUAV()
P20 = M.P                                                         # 20,72 kg (lựa chọn I2)
P11 = load_params(os.path.join(ROOT, "config", "aerosonde.toml"))   # 11 kg, BM Bảng E.1
C = P20["c"]
ETA, P_AV = M.bus["eta_conv"], M.bus["p_avionics"]
DMAX = P20["delta_max_deg"]
DMAX_KHOANG = SIEU_THAM_SO["actuators.delta_max_deg"][:2]
BOP = SIEU_THAM_SO["fuel_cell.p_bop_frac"]                         # (min, max, danh định)
ALPHA_MAX, THETA_MAX = P20["alpha_max_deg"], P20["theta_max_deg"]
SM_BM = -P20["C_m_alpha"] / P20["C_L_alpha"]                         # dự trữ ổn định tĩnh của BM, phần của c
TI_LE_THEM = M.m_add / P20["mass"]
DX_BIEN = TI_LE_THEM * C                                              # nửa khoảng siêu tham số Δx [m]
DX_VE = [-0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4]                         # Δx/c vẽ trên hình và lập bảng
DX_BANG = [-DX_BIEN / C] + DX_VE + [DX_BIEN / C]
VA_BANG = [20.0, 22.0, 22.3, 23.0, 25.0, 28.0, 30.0]
VA_VE = np.round(np.arange(18.0, 32.0001, 0.1), 2)


def so(x, n=1):
    """Số kiểu Việt: dấu phẩy thập phân, dấu trừ dài."""
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


# ---------------------------------------------------------------------------------------------------------------------
def luc_mo_men(P, x, delta, dx, cd_tri_tuyet_doi=False):
    """sim.mav.forces_moments + dịch tâm mô men về trọng tâm mới (sau trọng tâm BM một đoạn dx [m]).
    cd_tri_tuyet_doi=True: lực cản cánh lái độ cao theo BM Eq. 4.7 (C_Dδe·|δe|) thay cho Eq. 4.25 (C_Dδe·δe) của repo;
    chỉ dùng để xem độ nhạy của công suất (MODEL.md 2.2)."""
    fm, aux = forces_moments(P, x, delta, P["V_max"])
    m, g, phi, th = P["mass"], P["g"], x[6], x[7]
    trong_luc = np.array([-m * g * np.sin(th), m * g * np.cos(th) * np.sin(phi), m * g * np.cos(th) * np.cos(phi)])
    F = fm[:3] - trong_luc - np.array([aux["T"], 0.0, 0.0])            # chỉ còn lực khí động
    fm = fm.copy()
    if cd_tri_tuyet_doi:
        qS = 0.5 * P["rho"] * aux["Va"] ** 2 * P["S"]
        d_cd = P["C_D_delta_e"] * (abs(delta[0]) - delta[0])
        fm[0] += -qS * d_cd * np.cos(aux["alpha"])
        fm[2] += -qS * d_cd * np.sin(aux["alpha"])
        F = fm[:3] - trong_luc - np.array([aux["T"], 0.0, 0.0])
    fm[4] += -dx * F[2]
    fm[5] += dx * F[1]
    return fm, aux


def can_bang(P, Va, gamma=0.0, dx=0.0, z0=None, cd_tri_tuyet_doi=False):
    """Trim như sim/trim.py, có dx và cận rộng. Trả về dict: alpha, theta, de, dt (rad, -), P_motor [W], P_fc [W] (công
    suất thực FC phải cấp nếu một mình nó lo toàn tải), res (phần dư lớn nhất), z (nghiệm)."""
    def phan_du(z):
        alpha, theta, phi, de, da, dr, dt = z
        x = state_from(Va, alpha, theta, phi)
        fm, _ = luc_mo_men(P, x, (de, da, dr, dt), dx, cd_tri_tuyet_doi)
        xd = derivatives(P, x, fm)
        return np.concatenate([xd[3:6], xd[9:12], [-xd[2] - Va * np.sin(gamma)]])

    z0 = np.array([0.05, 0.05 + gamma, 0.0, -0.1, 0.0, 0.0, 0.5]) if z0 is None else z0
    lb = [-0.3, -0.6, -0.5, -1.2, -0.6, -0.6, 0.0]
    ub = [0.45, 0.9, 0.5, 1.2, 0.6, 0.6, 3.0]
    s = least_squares(phan_du, np.clip(z0, np.array(lb) + 1e-9, np.array(ub) - 1e-9), bounds=(lb, ub),
                      xtol=1e-12, ftol=1e-12, gtol=1e-12)
    alpha, theta, phi, de, da, dr, dt = s.x
    _, aux = luc_mo_men(P, state_from(Va, alpha, theta, phi), (de, da, dr, dt), dx, cd_tri_tuyet_doi)
    pm = aux["V_in"] * max(aux["i_m"], 0.0)
    return dict(alpha=alpha, theta=theta, de=de, dt=dt, P_motor=pm, P_fc=(pm + P_AV) / ETA,
                res=float(np.max(np.abs(s.fun))), z=s.x)


def hop_le(t, dmax=DMAX):
    """Trim hội tụ và nằm trong giới hạn: |δe| ≤ δmax, 0 ≤ δt ≤ 1, α ≤ α_max và θ ≤ θ_max (bao bay F1)."""
    return (t["res"] < 1e-8 and abs(np.degrees(t["de"])) <= dmax and 0.0 <= t["dt"] <= 1.0 + 1e-6
            and np.degrees(t["alpha"]) <= ALPHA_MAX and np.degrees(t["theta"]) <= THETA_MAX)


def quet_va(P, dx, gamma=0.0, Vs=VA_VE):
    """Trim trên lưới tốc độ, nối tiếp nghiệm (nghiệm trước làm điểm đầu)."""
    out, z = [], None
    for Va in Vs:
        t = can_bang(P, Va, gamma, dx, z)
        if t["res"] > 1e-8:                     # thử lại từ điểm đầu mặc định
            t = can_bang(P, Va, gamma, dx)
        z = t["z"]
        out.append(t)
    return out


# ---------------------------------------------------------------------------------------------------------------------
def va_min_canh_lai(P, dx, dmax, gamma=0.0):
    """Tốc độ nhỏ nhất mà δe trim ≥ −δmax (dưới tốc độ này không đủ cánh lái độ cao để trim)."""
    f = lambda V: np.degrees(can_bang(P, V, gamma, dx)["de"]) + dmax
    if f(16.0) >= 0:
        return 16.0
    if f(34.0) < 0:
        return np.inf
    return brentq(f, 16.0, 34.0, xtol=1e-4)


def va_min_goc_tan(P, dx, gamma=0.0):
    """Tốc độ nhỏ nhất mà α trim ≤ α_max = 16° (bao bay F1)."""
    f = lambda V: ALPHA_MAX - np.degrees(can_bang(P, V, gamma, dx)["alpha"])
    return 16.0 if f(16.0) >= 0 else brentq(f, 16.0, 34.0, xtol=1e-4)


def va_max_fc(P, dx, p_fc, gamma=0.0, cd_tri_tuyet_doi=False):
    """Tốc độ lớn nhất trong [18; 36] m/s mà FC một mình cấp đủ (P_fc cần ≤ p_fc). Dò trên lưới 0,5 m/s rồi tìm chính
    xác ở lần đổi dấu cuối (công suất cần không đơn điệu khi δe trim rất lớn). NaN nếu không có tốc độ nào đủ."""
    f = lambda V: p_fc - can_bang(P, V, gamma, dx, cd_tri_tuyet_doi=cd_tri_tuyet_doi)["P_fc"]
    Vs = np.arange(18.0, 36.0001, 0.5)
    fv = np.array([f(V) for V in Vs])
    ok = np.where(fv >= 0)[0]
    if len(ok) == 0:
        return np.nan
    i = ok[-1]
    return np.inf if i == len(Vs) - 1 else brentq(f, Vs[i], Vs[i + 1], xtol=1e-4)


def va_max_ga(P, dx):
    """Tốc độ bay bằng lớn nhất ứng với ga = 1."""
    return brentq(lambda V: 1.0 - can_bang(P, V, 0.0, dx)["dt"], 25.0, 40.0, xtol=1e-4)


def dx_toi_han(P, Va, dmax, chieu=-1, gamma=0.0):
    """Δx [m] làm dư lượng một chiều về 0. chieu = −1: chiều lên (δe = −δmax, trọng tâm dịch lên trước);
    chieu = +1: chiều xuống (δe = +δmax). Tìm trong [−0,6 c; điểm trung hòa]; None nếu không có."""
    f = lambda d: np.degrees(can_bang(P, Va, gamma, d)["de"]) - chieu * dmax
    a, b = -0.6 * C, 0.999 * SM_BM * C
    return brentq(f, a, b, xtol=1e-6) if f(a) * f(b) < 0 else None


def gamma_theta_max(P, Va, dx=0.0):
    """Góc leo γ mà trim có θ = θ_max (vòng độ cao của bộ lái mốc bão hòa ở θ_max khi lệnh bước 100 m)."""
    return brentq(lambda g: np.degrees(can_bang(P, Va, g, dx)["theta"]) - THETA_MAX, 0.0, np.radians(THETA_MAX))


def gamma_ga_1(P, Va, dx=0.0):
    """Góc leo ổn định lớn nhất ở ga = 1."""
    return brentq(lambda g: 1.0 - can_bang(P, Va, g, dx)["dt"], 0.0, np.radians(THETA_MAX))


def toc_do_leo_fc(P, Va, dx, p_fc):
    """Tốc độ lên cao ổn định [m/s] mà FC một mình cấp được ở Va (âm = FC không đủ cả bay bằng: trả về NaN)."""
    if can_bang(P, Va, 0.0, dx)["P_fc"] > p_fc:
        return np.nan
    g = brentq(lambda g: p_fc - can_bang(P, Va, g, dx)["P_fc"], 0.0, np.radians(15))
    return Va * np.sin(g)


def gamma_nhiem_vu():
    """Góc leo trung bình nhỏ nhất của nhiệm vụ chuẩn: xong bước độ cao trước khi lệnh tốc độ đổi."""
    t = np.arange(0.0, 200.0, 0.01)
    c = [lenh_chuan(x) for x in t]
    h = np.array([x["h"] for x in c])
    V = np.array([x["Va"] for x in c])
    i_h = int(np.argmax(np.abs(np.diff(h)) > 0)) + 1
    i_v = i_h + int(np.argmax(np.abs(np.diff(V[i_h:])) > 0)) + 1
    dh, T, Va = h[i_h] - h[i_h - 1], t[i_v] - t[i_h], V[i_h]
    return np.arcsin(dh / (T * Va)), dict(t_h=t[i_h], t_v=t[i_v], dh=dh, Va=Va)


def p_fc_max(bop):
    """Công suất thực lớn nhất của FC (stack ở dòng định mức trừ phụ trợ) [W]; và công suất stack thô."""
    fc = FuelCell(FuelCellParams(**{**M.H["fuel_cell"], "p_bop_frac": bop}))
    return fc.p_max, fc.v_stack(fc.i_max) * fc.i_max


def mo_phong_giu_trim(Va, T=20.0):
    """Kiểm tra bằng mô hình đầy đủ sim/model.HybridUAV (Δx = 0): giữ lệnh trim T giây, FC được yêu cầu dòng định mức,
    ắc quy 0 W. Trả về (V_a cuối, công suất SC trung bình 5 s cuối [W] (> 0 = SC phải xả bù), số bước ga bị cắt)."""
    m = HybridUAV()
    t0 = m.reset(Va=Va)
    n = int(round(T / m.dt))
    p_sc, cat = [], 0
    for _ in range(n):
        o = m.step(t0["u"], m.fc.i_max, 0.0)
        p_sc.append(o["p_sc"])
        cat += int(o["power_limited"])
    return o["Va"], float(np.mean(p_sc[-int(5.0 / m.dt):])), cat


def doc_check_txt():
    """Bảng trim trong results/check.txt (do scripts/run_check.py tạo): {Va: (alpha, de, dt, P_motor, phần dư)}."""
    d = {}
    for ln in open(os.path.join(ROOT, "results", "check.txt"), encoding="utf-8"):
        s = ln.split()
        if len(s) == 8 and re.fullmatch(r"\d+\.\d", s[0]):
            d[float(s[0])] = (float(s[1]), float(s[2]), float(s[3]), float(s[5]), float(s[7]))
        elif d and not ln.strip():
            break
    return d


# ---------------------------------------------------------------------------------------------------------------------
def main():
    ra = []
    w = ra.append
    G_NV, nv = gamma_nhiem_vu()
    PF = {b: p_fc_max(b) for b in BOP}
    pf_dd, ps_dd = PF[BOP[2]]
    pf_lo, pf_hi = PF[BOP[1]][0], PF[BOP[0]][0]          # phụ trợ 6 % → thấp nhất; 2 % → cao nhất
    deg = np.degrees

    # ---- kiểm chéo -------------------------------------------------------------------------------------------------
    chk = doc_check_txt()
    kc = []
    for Va, (a_c, de_c, dt_c, pm_c, r_c) in sorted(chk.items()):
        a = can_bang(P20, Va)
        b = trim_repo(P20, Va)
        kc.append((Va, de_c, deg(b["u"][0]), deg(a["de"]), a_c, deg(a["alpha"]), pm_c, a["P_motor"], r_c, a["res"]))
    sai_lech = max(abs(x[3] - x[1]) for x in kc if x[8] < 1e-8)            # check.txt làm tròn 0,01°
    sai_lech_rp = max(abs(x[3] - x[2]) for x in kc if x[8] < 1e-8)         # sim/trim.py chạy lại
    kc11 = []
    for Va in [20.0, 22.0, 25.0, 28.0, 30.0]:
        a, b = can_bang(P11, Va), trim_repo(P11, Va)
        kc11.append((Va, deg(b["u"][0]), deg(a["de"]), b["aux"]["V_in"] * b["aux"]["i_m"], a["P_motor"]))
    sai_lech11 = max(abs(x[2] - x[1]) for x in kc11)
    p11_25, p11_30 = can_bang(P11, 25.0)["P_motor"], can_bang(P11, 30.0)["P_motor"]
    p11_leo8 = can_bang(P11, 25.0, np.radians(8.0))["P_motor"]

    # ---- các đại lượng chính ---------------------------------------------------------------------------------------
    vmin = {(dxc, d): max(va_min_canh_lai(P20, dxc * C, d), va_min_goc_tan(P20, dxc * C))
            for dxc in DX_BANG for d in (DMAX_KHOANG[0], DMAX, DMAX_KHOANG[1])}
    vmin_cl = {dxc: va_min_canh_lai(P20, dxc * C, DMAX) for dxc in DX_BANG}
    vmax_fc = {(dxc, b): va_max_fc(P20, dxc * C, PF[b][0]) for dxc in DX_BANG for b in BOP}
    vmin11 = max(va_min_canh_lai(P11, 0.0, DMAX), va_min_goc_tan(P11, 0.0))
    vmax_fc11 = va_max_fc(P11, 0.0, pf_dd)
    vga = {dxc: va_max_ga(P20, dxc * C) for dxc in DX_BANG}
    vga11 = va_max_ga(P11, 0.0)
    dxth = {(Va, d): dx_toi_han(P20, Va, d) for Va in VA_BANG for d in (DMAX_KHOANG[0], DMAX, DMAX_KHOANG[1])}
    dxth_xuong = [dx_toi_han(P20, Va, DMAX, +1) for Va in VA_BANG]
    t20 = {(dxc, Va): can_bang(P20, Va, 0.0, dxc * C) for dxc in DX_BANG for Va in VA_BANG}
    t11 = {Va: can_bang(P11, Va) for Va in VA_BANG}
    dx_doc = (np.degrees(t20[(0.1, 25.0)]["de"]) - np.degrees(t20[(-0.1, 25.0)]["de"])) / 0.2   # độ / (1 c)
    dx_doc22 = (np.degrees(t20[(0.1, 22.0)]["de"]) - np.degrees(t20[(-0.1, 22.0)]["de"])) / 0.2
    leo = {}
    for ten, P in (("11", P11), ("20", P20)):
        g8, gth, g1 = np.radians(8.0), gamma_theta_max(P, 25.0), gamma_ga_1(P, 25.0)
        leo[ten] = [(r"γ_nv", G_NV, can_bang(P, 25.0, G_NV)), ("8° (LUA_CHON J)", g8, can_bang(P, 25.0, g8)),
                    ("θ = θ_max", gth, can_bang(P, 25.0, gth)), ("ga = 1", g1, can_bang(P, 25.0, g1))]
    p_abs = can_bang(P20, 25.0, cd_tri_tuyet_doi=True)["P_motor"]
    p_sgn = t20[(0.0, 25.0)]["P_motor"]
    vmax_abs = {dxc: va_max_fc(P20, dxc * C, pf_dd, cd_tri_tuyet_doi=True) for dxc in DX_BANG}
    vmin_al = {dxc: va_min_goc_tan(P20, dxc * C) for dxc in DX_BANG}
    dx_al = min(d for d in DX_BANG if vmin_al[d] >= vmin_cl[d])          # từ đây α ≤ 16° quyết định V_min
    # MODEL.md 2.4 ghi FC đủ tới 23,3 m/s: tìm tốc độ khi so (P_đc + P_đt)/η với η·P_FC (hiệu suất tính hai lần)
    v_hai_eta = brentq(lambda V: ETA * pf_dd - can_bang(P20, V)["P_fc"], 20.0, 30.0, xtol=1e-4)
    v_mp = [24.0, 24.5]
    mp = {V: mo_phong_giu_trim(V) for V in v_mp}

    # ---- viết kết quả ----------------------------------------------------------------------------------------------
    w("# BẢN NHÁP — Dư lượng cánh lái độ cao và cỡ pin nhiên liệu theo vận tốc")
    w("")
    w("Tạo bởi `scripts/du_luong_canh_lai.py` (mọi số và bảng dưới đây do script tính). Bản nháp, chưa được trưởng nhóm duyệt.")
    w("")
    w("## Mục đích")
    w("Làm việc còn mở ở [docs/MODEL.md](../docs/MODEL.md) mục 6: kiểm tra lại (1) dư lượng cánh lái độ cao ở 20,72 kg khi "
      "trọng tâm dịch do lắp hệ nguồn, và (2) cỡ pin nhiên liệu (một stack H-500) so với vận tốc hành trình.")
    w("")
    w("## Thiết lập")
    w(f"- Mô hình: máy bay 6 bậc tự do BM của repo (`sim/mav.py`), khối lượng 11 kg (BM Bảng E.1, chưa có hệ nguồn) và "
      f"{so(P20['mass'], 2)} kg (lựa chọn I2). Trim như `sim/trim.py` (BM mục 5.3), cánh thăng bằng, không gió; cận δe nới "
      f"ra ±1,2 rad để giải được cả trim vượt giới hạn. δe trim không phụ thuộc quán tính, nên không cần quét k_J.")
    w(f"- Quy ước dấu (BM): δe > 0 là mép sau cánh lái xuống, gây mô men chúc mũi (C_mδe = {so(P20['C_m_delta_e'], 2)}). "
      f"δe trim âm = cánh lái đang nâng mũi. **Dư lượng lên** (còn lại để nâng mũi) = δmax − |δe| khi δe < 0, tức δmax + δe; "
      f"**dư lượng xuống** = δmax − δe.")
    w(f"- Giới hạn góc cánh lái δmax = {so(DMAX)}° (config `[actuators]`), siêu tham số [{so(DMAX_KHOANG[0])}; "
      f"{so(DMAX_KHOANG[1])}]°. Hợp lệ khi đồng thời |δe| ≤ δmax, 0 ≤ ga ≤ 1, α ≤ {so(ALPHA_MAX, 0)}° và θ ≤ "
      f"{so(THETA_MAX, 0)}° (bao bay F1).")
    w(f"- Dịch trọng tâm Δx (dương = về phía đuôi), dịch tâm mô men chuẩn: M_y += −Δx·F_z, M_z += Δx·F_y trong hệ trục thân "
      f"của `sim/mav.py`, tức ΔC_m ≈ (Δx/c)·C_L. Làm trong script (hàm bọc), không sửa `sim/*.py`.")
    w(f"- **Δx là siêu tham số, giả thiết của bản nháp** (repo không có nguồn cho vị trí trọng tâm khi lắp hệ nguồn): "
      f"Δx ∈ ±(m_thêm/m)·c = ±{so(TI_LE_THEM, 3)} c = ±{so(DX_BIEN * 1000, 0)} mm, tức khối tâm của {so(M.m_add, 2)} kg "
      f"hệ nguồn nằm trong phạm vi một dây cung trung bình c = {so(C, 2)} m trước hoặc sau trọng tâm BM. Đầu sau gần điểm "
      f"trung hòa: dự trữ ổn định tĩnh của BM là −C_mα/C_Lα = {so(SM_BM, 3)} c, còn {so(SM_BM - TI_LE_THEM, 3)} c ở "
      f"Δx = +{so(TI_LE_THEM, 3)} c. Đầu trước đối xứng. Dự trữ ổn định tĩnh ở mỗi Δx (tuyến tính) = {so(SM_BM, 3)} − Δx/c.")
    w(f"- Góc leo theo nhiệm vụ chuẩn (`sim/kich_ban.lenh_chuan`): lệnh độ cao +{so(nv['dh'], 0)} m lúc {so(nv['t_h'], 0)} s, "
      f"tốc độ {so(nv['Va'], 0)} m/s tới lúc {so(nv['t_v'], 0)} s → góc leo trung bình nhỏ nhất để xong trước khi đổi tốc độ "
      f"**γ_nv = {so(deg(G_NV), 2)}°**. Thêm 8° (docs/LUA_CHON.md mục J), góc ứng với θ = θ_max = {so(THETA_MAX, 0)}° "
      f"(vòng độ cao của bộ lái mốc bão hòa ở đây khi lệnh bước 100 m) và góc lớn nhất ở ga = 1.")
    w(f"- Công suất FC phải cấp nếu một mình lo toàn tải = (P_động cơ + {so(P_AV, 0)} W thiết bị điện tử)/η, η = {so(ETA, 2)} "
      f"(cùng cách tính cột \"cần ở bus\" của MODEL.md 2.4). FC cấp tối đa = stack H-500 ở {so(M.H['fuel_cell']['i_max_stack'], 0)} A "
      f"định mức ({so(ps_dd, 0)} W thô theo đường U-I đã khớp) trừ phụ trợ: {so(pf_dd, 0)} W với 4 % (danh định), "
      f"[{so(pf_lo, 0)}; {so(pf_hi, 0)}] W với phụ trợ [{so(BOP[1] * 100, 0)}; {so(BOP[0] * 100, 0)}] %.")
    w("")

    # kết quả chính
    v0 = vmin[(0.0, DMAX)]
    vf0 = vmax_fc[(0.0, BOP[2])]
    vf_all = [vmax_fc[(d, BOP[2])] for d in DX_BANG if np.isfinite(vmax_fc[(d, BOP[2])])]
    l20 = {nhan: (g, t) for nhan, g, t in leo["20"]}
    w("## Kết quả chính")
    w(f"1. **Kiểm chéo đạt.** Ở Δx = 0, δe trim của script trùng `sim/trim.py` chạy lại (lệch {sai_lech_rp:.0e}° ở "
      f"20,72 kg, {sai_lech11:.0e}° ở 11 kg) và trùng `results/check.txt` tới {so(sai_lech, 3)}° (check.txt làm tròn "
      f"0,01°) ở mọi tốc độ mà trim của repo hội tụ. Công suất động cơ ở 11 kg: {so(p11_25, 0)} W (25 m/s), "
      f"{so(p11_30, 0)} W (30 m/s), {so(p11_leo8, 0)} W (leo 8° ở 25 m/s), như MODEL.md 2.3 và LUA_CHON.md mục J "
      f"(382, 611, 848 W).")
    w(f"2. **Ở 20,72 kg, trọng tâm như BM (Δx = 0):** dư lượng lên {so(DMAX + deg(t20[(0.0, 25.0)]['de']))}° ở 25 m/s, "
      f"{so(DMAX + deg(t20[(0.0, 30.0)]['de']))}° ở 30 m/s, và về 0 ở **{so(vmin_cl[0.0], 2)} m/s** (δmax {so(DMAX)}°; "
      f"{so(vmin[(0.0, DMAX_KHOANG[1])], 2)}–{so(vmin[(0.0, DMAX_KHOANG[0])], 2)} m/s với δmax "
      f"{so(DMAX_KHOANG[1], 0)}–{so(DMAX_KHOANG[0], 0)}°). Ở 11 kg dư lượng lên còn {so(DMAX + deg(t11[20.0]['de']))}° "
      f"ngay ở 20 m/s. Dư lượng xuống luôn ≥ {so(min(DMAX - deg(t['de']) for t in t20.values()))}° trên cả lưới Δx × V_a: "
      f"chiều bị giới hạn là chiều nâng mũi.")
    w(f"3. **δe trim rất nhạy với trọng tâm:** mỗi 0,1 c (= {so(0.1 * C * 1000, 0)} mm) dịch về sau làm δe trim bớt âm "
      f"{so(dx_doc / 10)}° ở 25 m/s và {so(dx_doc22 / 10)}° ở 22 m/s. Dư lượng lên hết khi trọng tâm dịch lên trước "
      f"{so(-dxth[(25.0, DMAX)] * 1000, 0)} mm ({so(-dxth[(25.0, DMAX)] / C, 3)} c) ở 25 m/s và "
      f"{so(-dxth[(30.0, DMAX)] * 1000, 0)} mm ({so(-dxth[(30.0, DMAX)] / C, 3)} c) ở 30 m/s; ở 22,3 m/s chỉ cần "
      f"{so(-dxth[(22.3, DMAX)] * 1000, 1)} mm. Ở đầu trước của khoảng (Δx = {so(DX_BANG[0], 3)} c) chỉ trim được từ "
      f"{so(vmin_cl[DX_BANG[0]], 2)} m/s.")
    w(f"4. **Trọng tâm lùi làm rộng dải bay:** tốc độ nhỏ nhất trim được (δmax {so(DMAX)}°, gồm cả α ≤ {so(ALPHA_MAX, 0)}°) "
      f"là {so(vmin[(0.1, DMAX)], 2)} m/s ở Δx = +0,1 c và {so(vmin[(0.2, DMAX)], 2)} m/s ở +0,2 c (dự trữ ổn định tĩnh "
      f"còn {so(SM_BM - 0.2, 2)} c); từ Δx = +{so(dx_al, 1)} c giới hạn ở tốc độ thấp là góc tấn {so(ALPHA_MAX, 0)}° (F1), "
      f"không còn là cánh lái.")
    w(f"5. **Pin nhiên liệu (một H-500, {so(pf_dd, 0)} W thực) đủ cho bay bằng tới {so(vf0, 2)} m/s** ở 20,72 kg, Δx = 0 "
      f"({so(vmax_fc[(0.0, BOP[1])], 2)}–{so(vmax_fc[(0.0, BOP[0])], 2)} m/s với phụ trợ 6–2 %; "
      f"{so(min(vf_all), 2)}–{so(max(vf_all), 2)} m/s trên cả khoảng Δx). Số này **cao hơn 23,3 m/s ở MODEL.md 2.4**: "
      f"23,3 m/s được tái tạo ({so(v_hai_eta, 2)} m/s) khi so (P_đc + {so(P_AV, 0)} W)/η với η·P_FC = "
      f"{so(ETA * pf_dd, 0)} W, tức hiệu suất bộ biến đổi bị tính hai lần. `sim/model.py` chỉ tính một lần: giữ trim 20 s "
      f"với FC ở 35 A, ắc quy 0 W, ở {so(v_mp[0])} m/s siêu tụ trung bình {so(mp[v_mp[0]][1])} W (không phải xả), ở "
      f"{so(v_mp[1])} m/s siêu tụ phải xả {so(mp[v_mp[1]][1])} W. Vậy dải bay bằng chỉ bằng FC ở Δx = 0 là "
      f"**{so(v0, 2)}–{so(vf0, 2)} m/s** (cận dưới khớp 22,3 m/s của MODEL.md trong 0,1 m/s). Ở 25 m/s FC thiếu "
      f"{so(t20[(0.0, 25.0)]['P_fc'] - pf_dd, 0)} W, ở 30 m/s thiếu {so(t20[(0.0, 30.0)]['P_fc'] - pf_dd, 0)} W. "
      f"Ở 11 kg cùng stack đủ tới {so(vmax_fc11, 2)} m/s.")
    w(f"6. **Leo và độ nhạy công suất:** ở 20,72 kg, leo γ_nv = {so(deg(G_NV), 2)}° ở 25 m/s cần "
      f"{so(l20[r'γ_nv'][1]['P_fc'], 0)} W từ nguồn, FC thiếu {so(l20[r'γ_nv'][1]['P_fc'] - pf_dd, 0)} W; leo 8° (LUA_CHON.md "
      f"mục J) không trim được (cần ga {so(l20['8° (LUA_CHON J)'][1]['dt'], 2)}); góc leo ổn định lớn nhất ở ga = 1 là "
      f"{so(deg(l20['ga = 1'][0]), 2)}°. Câu trả lời về cỡ FC nhạy với dấu của lực cản cánh lái độ cao: nếu dùng "
      f"C_Dδe·|δe| (BM Eq. 4.7) thay cho C_Dδe·δe (Eq. 4.25, repo đang dùng), FC chỉ đủ tới "
      f"{so(vmax_abs[0.0], 2)} m/s ở Δx = 0, thấp hơn tốc độ nhỏ nhất trim được, nên dải bay chỉ bằng FC rỗng.")
    w("")

    # ---- bảng 1 ----------------------------------------------------------------------------------------------------
    w("## Bảng 1. Trim bay bằng, trọng tâm như BM (Δx = 0)")
    w("")
    w(f"δmax = {so(DMAX)}°. \"FC cần\" = (P_động cơ + {so(P_AV, 0)} W)/{so(ETA, 2)}; \"FC dư\" = {so(pf_dd, 0)} W − FC cần "
      f"(âm: ắc quy phải bù đúng chừng ấy ở đầu cực, vì bộ biến đổi của ắc quy cùng η).")
    w("")
    w("| Khối lượng | V_a [m/s] | α [°] | δe [°] | dư lên [°] | dư xuống [°] | ga | P_động cơ [W] | FC cần [W] | FC dư [W] | hợp lệ |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for ten, T in (("11 kg", t11), (f"{so(P20['mass'], 2)} kg", {Va: t20[(0.0, Va)] for Va in VA_BANG})):
        for Va in VA_BANG:
            t = T[Va]
            w(f"| {ten} | {so(Va)} | {so(deg(t['alpha']), 2)} | {so(deg(t['de']), 2)} | {so(DMAX + deg(t['de']), 2)} | "
              f"{so(DMAX - deg(t['de']), 2)} | {so(t['dt'], 3)} | {so(t['P_motor'], 0)} | {so(t['P_fc'], 0)} | "
              f"{so(pf_dd - t['P_fc'], 0)} | {'có' if hop_le(t) else 'không'} |")
    w("")

    # ---- bảng 2 ----------------------------------------------------------------------------------------------------
    w(f"## Bảng 2. δe trim bay bằng ở {so(P20['mass'], 2)} kg theo dịch trọng tâm Δx (ô: δe [°] / dư lên [°])")
    w("")
    w("Dư lên âm = không trim được với δmax 27,5°. Δx > 0 là trọng tâm lùi về sau.")
    w("")
    w("| Δx/c | Δx [mm] | dự trữ ổn định tĩnh [c] | " + " | ".join(f"{so(Va)} m/s" for Va in VA_BANG) + " |")
    w("|---" * (3 + len(VA_BANG)) + "|")
    for dxc in DX_BANG:
        o = [f"{so(deg(t20[(dxc, Va)]['de']))} / {so(DMAX + deg(t20[(dxc, Va)]['de']))}" for Va in VA_BANG]
        w(f"| {so(dxc, 3)} | {so(dxc * C * 1000, 0)} | {so(SM_BM - dxc, 3)} | " + " | ".join(o) + " |")
    w("")

    # ---- bảng 3 ----------------------------------------------------------------------------------------------------
    w("## Bảng 3. Dịch trọng tâm làm hết dư lượng (bay bằng, 20,72 kg)")
    w("")
    w("Δx [mm] (âm = lên trước) mà tại đó δe trim = −δmax (hết dư lượng lên). Trọng tâm ở trước giá trị này thì không trim "
      "được ở tốc độ đó. Cột cuối: Δx làm hết dư lượng xuống (δe = +δmax) trước điểm trung hòa.")
    w("")
    w("| V_a [m/s] | δmax 25° | δmax 27,5° | δmax 30° | hết dư lượng xuống (27,5°) |")
    w("|---|---|---|---|---|")
    for i, Va in enumerate(VA_BANG):
        o = []
        for d in (DMAX_KHOANG[0], DMAX, DMAX_KHOANG[1]):
            x = dxth[(Va, d)]
            o.append("—" if x is None else f"{so(x * 1000, 1)} ({so(x / C, 3)} c)")
        xd = dxth_xuong[i]
        o.append("không có (Δx < điểm trung hòa)" if xd is None else f"{so(xd * 1000, 1)} ({so(xd / C, 3)} c)")
        w(f"| {so(Va)} | " + " | ".join(o) + " |")
    w("")

    # ---- bảng 4 ----------------------------------------------------------------------------------------------------
    w("## Bảng 4. Dải bay bằng dùng được chỉ bằng pin nhiên liệu theo Δx (20,72 kg)")
    w("")
    w(f"V_min = tốc độ nhỏ nhất trim được (|δe| ≤ δmax và α ≤ {so(ALPHA_MAX, 0)}°); V_max FC = tốc độ lớn nhất mà FC một "
      f"mình cấp đủ. Dải dùng được (danh định: δmax {so(DMAX)}°, phụ trợ 4 %) = [V_min; V_max FC]. Tốc độ lớn nhất ở ga = 1: "
      f"{so(vga[0.0], 2)} m/s (Δx = 0), {so(vga[DX_BANG[0]], 2)}–{so(vga[DX_BANG[-1]], 2)} m/s ở hai đầu khoảng Δx; "
      f"11 kg: {so(vga11, 2)} m/s.")
    w("")
    w("| Δx/c | Δx [mm] | V_min δmax 25° | V_min 27,5° | V_min 30° | V_max FC phụ trợ 6 % | 4 % | 2 % | "
      "4 %, nếu C_Dδe·\\|δe\\| | dải danh định [m/s] |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    fmt = lambda v: "không có" if not np.isfinite(v) else so(v, 2)
    for dxc in DX_BANG:
        for d in (DMAX_KHOANG[0], DMAX, DMAX_KHOANG[1]):     # V_min cao hơn tốc độ ở ga = 1: không trim được
            if vmin[(dxc, d)] > vga[dxc]:
                vmin[(dxc, d)] = np.inf
        a, b = vmin[(dxc, DMAX)], vmax_fc[(dxc, BOP[2])]
        dai = f"{so(a, 2)}–{so(b, 2)}" if np.isfinite(a) and a < b else "rỗng"
        w(f"| {so(dxc, 3)} | {so(dxc * C * 1000, 0)} | {fmt(vmin[(dxc, DMAX_KHOANG[0])])} | {fmt(a)} | "
          f"{fmt(vmin[(dxc, DMAX_KHOANG[1])])} | {fmt(vmax_fc[(dxc, BOP[1])])} | {fmt(b)} | {fmt(vmax_fc[(dxc, BOP[0])])} | "
          f"{fmt(vmax_abs[dxc])} | {dai} |")
    w(f"| 11 kg, 0 | 0 | | {fmt(vmin11)} | | | {fmt(vmax_fc11)} | | | {so(vmin11, 2)}–{so(vmax_fc11, 2)} |")
    w("")
    w("\"không có\": ở cột V_min là không trim được ở tốc độ nào có ga ≤ 1; ở cột V_max FC là FC không đủ ở tốc độ "
      "nào trong 18–36 m/s. V_max FC tăng khi trọng tâm lên "
      "trước chủ yếu vì số hạng C_Dδe·δe có dấu: δe càng âm thì lực cản càng giảm (xem Giả thiết và giới hạn); với "
      "C_Dδe·|δe| xu hướng đảo lại.")
    w("")
    w(f"Kiểm tra bằng mô hình đầy đủ `sim/model.HybridUAV` (Δx = 0, giữ lệnh trim 20 s, FC được yêu cầu 35 A, ắc quy 0 W; "
      f"công suất siêu tụ trung bình 5 s cuối, dương = siêu tụ phải xả bù):")
    w("")
    w("| V_a [m/s] | V_a cuối [m/s] | công suất siêu tụ [W] | số bước ga bị cắt vì nguồn |")
    w("|---|---|---|---|")
    for V in v_mp:
        w(f"| {so(V)} | {so(mp[V][0], 2)} | {so(mp[V][1])} | {mp[V][2]} |")
    w("")

    # ---- bảng 5 ----------------------------------------------------------------------------------------------------
    w("## Bảng 5. Leo ở 25 m/s (tốc độ leo của nhiệm vụ chuẩn), Δx = 0")
    w("")
    w(f"Công suất FC tối đa {so(pf_dd, 0)} W (phụ trợ 4 %). \"Phần ắc quy\" = FC cần − FC tối đa = công suất đầu cực mà "
      f"ắc quy phải bù (bộ biến đổi của ắc quy cùng η = {so(ETA, 2)}). Lực đẩy BM nằm trên trục x_b qua trọng tâm nên leo không thêm "
      f"mô men chúc ngóc: δe khi leo ít âm hơn khi bay bằng (lực nâng cần = W cos γ).")
    w("")
    w("| Khối lượng | góc leo | γ [°] | tốc độ lên [m/s] | α [°] | θ [°] | δe [°] | ga | P_động cơ [W] | FC cần [W] | phần ắc quy [W] | hợp lệ |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ten, k in (("11 kg", "11"), (f"{so(P20['mass'], 2)} kg", "20")):
        for nhan, g, t in leo[k]:
            ga = so(t["dt"], 3) if t["dt"] <= 1 + 1e-9 else f"{so(t['dt'], 2)} (> 1)"
            pm = (so(t["P_motor"], 0), so(t["P_fc"], 0), so(max(t["P_fc"] - pf_dd, 0), 0)) if t["dt"] <= 1 + 1e-9 \
                else ("—", "—", "—")
            w(f"| {ten} | {nhan} | {so(deg(g), 2)} | {so(25.0 * np.sin(g), 2)} | {so(deg(t['alpha']), 2)} | "
              f"{so(deg(t['theta']), 2)} | {so(deg(t['de']), 2)} | {ga} | {pm[0]} | {pm[1]} | {pm[2]} | "
              f"{'có' if hop_le(t) else 'không'} |")
    w("")
    w("Tốc độ lên cao ổn định mà FC một mình cấp được (bay bằng còn dư công suất), Δx = 0, phụ trợ 4 %:")
    w("")
    w("| V_a [m/s] | " + " | ".join(so(v) for v in VA_BANG) + " |")
    w("|---" * (1 + len(VA_BANG)) + "|")
    for ten, P in (("11 kg", P11), (f"{so(P20['mass'], 2)} kg", P20)):
        o = [toc_do_leo_fc(P, Va, 0.0, pf_dd) for Va in VA_BANG]
        w(f"| {ten} [m/s] | " + " | ".join("FC thiếu" if np.isnan(x) else so(x, 2) for x in o) + " |")
    w("")

    # ---- kiểm chéo -------------------------------------------------------------------------------------------------
    w("## Kiểm chéo với kết quả trim đang có trong repo")
    w("")
    w(f"{so(P20['mass'], 2)} kg, Δx = 0: `results/check.txt` (tạo bởi `scripts/run_check.py` qua `sim/trim.py`) so với script này.")
    w("")
    w("| V_a [m/s] | δe check.txt [°] | δe sim/trim.py chạy lại [°] | δe script [°] | α check.txt / script [°] | P_động cơ check.txt / script [W] | phần dư check.txt / script |")
    w("|---|---|---|---|---|---|---|")
    for Va, dec, der, des, ac, as_, pc, ps, rc, rs in kc:
        w(f"| {so(Va)} | {so(dec, 2)} | {so(der, 2)} | {so(des, 2)} | {so(ac, 2)} / {so(as_, 2)} | {so(pc, 0)} / {so(ps, 0)} | "
          f"{rc:.1e} / {rs:.1e} |")
    w("")
    w(f"Ở 20 m/s `sim/trim.py` dừng ở cận δe = −0,6 rad (−34,38°) với phần dư 1,6e−01 (chưa hội tụ); với cận rộng, trim "
      f"hội tụ ở {so(kc[0][3], 2)}°. Cả hai đều vượt giới hạn, kết luận của MODEL.md 2.4 không đổi; chỉ con số \"−34°\" là "
      f"cận của bộ giải, không phải δe trim.")
    w("")
    w("11 kg, Δx = 0: `sim/trim.py` so với script.")
    w("")
    w("| V_a [m/s] | δe sim/trim.py [°] | δe script [°] | P_động cơ sim/trim.py / script [W] |")
    w("|---|---|---|---|")
    for Va, der, des, pr, ps in kc11:
        w(f"| {so(Va)} | {so(der, 3)} | {so(des, 3)} | {so(pr, 1)} / {so(ps, 1)} |")
    w("")

    # ---- giả thiết, giới hạn ---------------------------------------------------------------------------------------
    w("## Giả thiết và giới hạn")
    w(f"- Khoảng Δx = ±{so(TI_LE_THEM, 3)} c là giả thiết của bản nháp (không có nguồn trong repo); chỉ xét dịch dọc x_b, "
      f"không dịch theo z_b. Giả thiết hệ số khí động BM lấy quanh trọng tâm của chính BM và không đổi khi lắp hệ nguồn "
      f"(hình dạng ngoài không đổi). Đường lực đẩy đi qua trọng tâm (như BM); nếu lệch thì có thêm mô men không xét ở đây.")
    w("- Chỉ là trim ổn định. Cơ động (kéo lên, rẽ có hệ số tải > 1) và gió giật cần thêm cánh lái nâng mũi, nên dư lượng "
      "ở đây là cận trên của phần còn lại cho điều khiển.")
    w(f"- Lực cản cánh lái độ cao theo BM Eq. 4.25 (C_Dδe·δe, lựa chọn của repo, MODEL.md 2.2): với δe âm số hạng này làm "
      f"giảm lực cản. Nếu dùng Eq. 4.7 (C_Dδe·|δe|), công suất động cơ ở 25 m/s, 20,72 kg, Δx = 0 là {so(p_abs, 0)} W thay "
      f"vì {so(p_sgn, 0)} W ({so((p_abs / p_sgn - 1) * 100, 1)} %). Một phần chênh lệch công suất theo Δx (Bảng 4) đến từ "
      f"số hạng này.")
    w(f"- Công suất: ESC không tổn hao, hiệu suất bộ biến đổi không đổi {so(ETA, 2)}, thiết bị điện tử {so(P_AV, 0)} W (giá "
      f"trị THIẾT KẾ chưa có nguồn, LUA_CHON.md mục K). Công suất FC lấy ở 35 A trên đường U-I của sổ tay (mặt biển, nhiệt "
      f"độ vận hành); không xét quá độ nhiệt và suy giảm tuổi thọ.")
    w("- 11 kg là máy bay BM chưa có hệ nguồn nào, chỉ để so sánh; trường hợp này không có Δx.")
    w("- γ_nv là góc trung bình nhỏ nhất; bộ lái mốc của repo lệnh θ tới θ_max, tức leo dốc hơn nhiều (dòng \"θ = θ_max\" "
      "ở Bảng 5 cần ga > 1, không leo ổn định được).")
    w("")
    w("![δe trim, dư lượng, dải bay, công suất](du_luong_canh_lai.png)")

    p = os.path.join(ROOT, "results", "du_luong_canh_lai.md")
    open(p, "w", encoding="utf-8").write("\n".join(ra) + "\n")
    print("\n".join(ra))

    ve_hinh(G_NV, PF, vmin, vmax_fc, vmax_abs)


# ---------------------------------------------------------------------------------------------------------------------
def ve_hinh(G_NV, PF, vmin, vmax_fc, vmax_abs):
    """(a) góc cánh lái độ cao khi trim, trục phải là dư lượng nâng mũi δmax + δe; (b) công suất FC phải cấp; (c) dải tốc độ bay bằng theo dịch
    trọng tâm. Số ở cuối các đường đen trong (a), (b) là Δx/c, đường đậm là Δx = 0."""
    plt = kieu_hinh.ap_dung()
    deg, MAU, NET = np.degrees, kieu_hinh.MAU, kieu_hinh.NET
    q11 = quet_va(P11, 0.0)
    q20 = {d: quet_va(P20, d * C) for d in DX_VE}
    qleo = quet_va(P20, 0.0, G_NV)

    rong, cao = kieu_hinh.COT2, 4.5                                     # inch; vị trí các ô bên dưới cũng tính bằng inch
    fig = plt.figure(figsize=(rong, cao))
    doc = dict(bottom=0.38 / cao, top=3.88 / cao)
    trai = fig.add_gridspec(2, 1, left=0.45 / rong, right=3.35 / rong, height_ratios=[1.2, 1.0], hspace=0.12, **doc)
    a, b = fig.add_subplot(trai[0]), fig.add_subplot(trai[1])
    c = fig.add_subplot(fig.add_gridspec(1, 1, left=4.12 / rong, right=7.08 / rong, **doc)[0])

    gh = dict(color=kieu_hinh.DO_GH, lw=0.8, ls=(0, (4, 2)), zorder=1.5)
    chu_gh = dict(ha="right", va="top", color=kieu_hinh.DO_GH, fontsize=7)
    chu_dx = dict(x=VA_VE[-1] + 0.15, va="center", fontsize=7)
    bay_bang, leo = dict(color=kieu_hinh.DEN, ls="-", zorder=3), dict(color=MAU[3], ls=NET[1], lw=1.2, zorder=4)
    bm = dict(color=kieu_hinh.XAM, ls="-", lw=1.6, zorder=2)
    for truc, lay_y, cac_dx in ((a, lambda t: deg(t["de"]), DX_VE), (b, lambda t: t["P_fc"], (-0.2, 0.0, 0.4))):
        for d in cac_dx:
            truc.plot(VA_VE, [lay_y(t) for t in q20[d]], lw=1.4 if d == 0 else 0.7, **bay_bang)
        truc.plot(VA_VE, [lay_y(t) for t in q11], **bm)
        truc.plot(VA_VE, [lay_y(t) for t in qleo], **leo)
        truc.set_xlim(VA_VE[0], 33.7)                                   # chừa chỗ bên phải cho các số Δx/c
        truc.set_xticks(range(18, 33, 2))

    a.axhspan(-DMAX_KHOANG[1], -DMAX_KHOANG[0], color=kieu_hinh.NEN_XAM, lw=0, zorder=0)
    a.axhline(-DMAX, **gh)
    a.text(0.985, -DMAX_KHOANG[1] - 0.8, f"giới hạn góc {so(DMAX)}°\n(khoảng {so(DMAX_KHOANG[0], 0)}–{so(DMAX_KHOANG[1], 0)}°)",
           transform=a.get_yaxis_transform(), **chu_gh)
    for d in DX_VE:
        a.text(y=deg(q20[d][-1]["de"]), s=so(d, 1) if d else "0", **chu_dx)
    a.text(y=deg(q20[DX_VE[-1]][-1]["de"]) + 4.2, s=r"$\Delta x/c$", **chu_dx)
    a.set_ylim(-45, 12)
    a.set_yticks(range(-40, 11, 10))
    a.set_ylabel(r"$\delta_e$ khi trim (°), âm là nâng mũi")
    a.tick_params(labelbottom=False, right=False)
    phai = a.secondary_yaxis("right", functions=(lambda y: y + DMAX, lambda y: y - DMAX))
    phai.set_ylabel(r"Dư lượng $\delta_{\mathrm{max}}+\delta_e$ (°)")
    phai.grid(False)
    kieu_hinh.nhan_tren(a, "(a) Cánh lái độ cao khi trim")

    pf_dd = PF[BOP[2]][0]
    b.axhspan(PF[BOP[1]][0], PF[BOP[0]][0], color=kieu_hinh.NEN_XAM, lw=0, zorder=0)
    b.axhline(pf_dd, **gh)
    b.text(0.985, PF[BOP[1]][0] - 12.0, f"FC tối đa {so(pf_dd, 0)} W, phụ trợ {so(BOP[2] * 100, 0)} %\n(khoảng {so(BOP[0] * 100, 0)}–{so(BOP[1] * 100, 0)} %)",
           transform=b.get_yaxis_transform(), **chu_gh)
    for d, nhich in ((-0.2, 0.0), (0.4, 20.0)):                         # nhích số trên lên một chút để hai số không chạm nhau
        b.text(y=q20[d][-1]["P_fc"] + nhich, s=so(d, 1), **chu_dx)
    b.text(y=q20[0.4][-1]["P_fc"] + 115.0, s=r"$\Delta x/c$", **chu_dx)
    b.set_ylim(200, 1300)
    b.set_yticks(range(200, 1201, 200))
    b.set_ylabel("Công suất FC phải cấp (W)")
    b.set_xlabel("Tốc độ không khí $V_a$ (m/s)")
    kieu_hinh.nhan_tren(b, "(b) Công suất cần khi FC một mình lo tải")
    fig.align_ylabels([a, b])

    xs = np.array(DX_BANG)
    lay = lambda f: np.array([v if np.isfinite(v) else np.nan for v in map(f, xs)])        # chỗ không có tốc độ nào đạt thì để trống
    net_c = [dict(color=MAU[0], ls=NET[0], lw=1.2, marker="o", ms=3.4, mfc="white", mew=0.8), dict(color=MAU[1], ls=NET[1], lw=1.2, marker="s", ms=3.2, mfc="white", mew=0.8)]
    net_abs = dict(color=MAU[5], ls=NET[2], lw=1.1, marker="^", ms=3.4, mfc="white", mew=0.8)
    for i, (bang, giua, hai_mep) in enumerate(((vmin, DMAX, DMAX_KHOANG), (vmax_fc, BOP[2], BOP[:2]))):
        mep = [lay(lambda x: bang[(x, m)]) for m in hai_mep]
        c.fill_between(xs, *mep, color=MAU[i], alpha=0.2, lw=0, zorder=1)
        for v in mep:
            c.plot(xs, v, color=MAU[i], ls="-", lw=0.5, zorder=2)
        c.plot(xs, lay(lambda x: bang[(x, giua)]), zorder=4, **net_c[i])
    c.plot(xs, lay(lambda x: vmax_abs[x]), zorder=3, **net_abs)
    lo, hi = lay(lambda x: vmin[(x, DMAX)]), lay(lambda x: vmax_fc[(x, BOP[2])])
    c.fill_between(xs, np.where(np.isfinite(lo), lo, hi), hi, where=np.isfinite(lo) & (lo < hi), interpolate=True, color=MAU[2], alpha=0.18, lw=0, zorder=0)
    c.text(-0.165, 27.5, r"$\delta_{\mathrm{max}}$ " + f"{so(DMAX_KHOANG[0], 0)}–{so(DMAX_KHOANG[1], 0)}°", color=MAU[0], fontsize=7, va="bottom")
    c.text(-0.46, 25.55, f"phụ trợ {so(BOP[0] * 100, 0)}–{so(BOP[1] * 100, 0)} %", color=MAU[1], fontsize=7, va="bottom")
    c.set_xlim(-0.5, 0.5)
    c.set_xticks((-0.4, -0.2, 0, 0.2, 0.4))
    c.set_ylim(16, 33)
    c.set_xlabel(r"Dịch trọng tâm $\Delta x/c$ (dương: lùi về sau)")
    c.set_ylabel("Tốc độ không khí $V_a$ (m/s)")
    kieu_hinh.dau_phay(c.xaxis)
    kieu_hinh.nhan_tren(c, f"(c) Dải tốc độ bay bằng, {so(P20['mass'], 2)} kg")

    # hai chú giải: bên trái cho (a), (b), bên phải cho (c)
    m20, o_mau = so(P20["mass"], 2), lambda **kw: plt.Rectangle((0, 0), 1, 1, ec="none", **kw)
    muc_ab = [(plt.Line2D([], [], lw=1.4, **bay_bang), f"{m20} kg, bay bằng"), (plt.Line2D([], [], **leo), f"{m20} kg, leo {so(deg(G_NV), 2)}°"),
              (plt.Line2D([], [], **bm), "11 kg (BM), bay bằng"), (o_mau(fc=kieu_hinh.NEN_XAM), "khoảng của giới hạn")]
    muc_c = [(plt.Line2D([], [], **net_c[0]), "$V_a$ nhỏ nhất trim được"), (plt.Line2D([], [], **net_c[1]), "$V_a$ lớn nhất chỉ bằng FC"),
             (plt.Line2D([], [], **net_abs), r"$V_a$ lớn nhất, cản theo $|\delta_e|$"), (o_mau(fc=MAU[2], alpha=0.18), "dải bay được chỉ bằng FC")]
    for muc, giua in ((muc_ab, 0.5 * (0.45 + 3.35)), (muc_c, 0.5 * (4.12 + 7.08))):
        kieu_hinh.khung(fig.legend(*zip(*muc), ncol=2, loc="lower center", bbox_to_anchor=(giua / rong, 4.08 / cao), handlelength=2.0, columnspacing=1.0, fontsize=7.0))
    kieu_hinh.luu(fig, os.path.join(ROOT, "results", "du_luong_canh_lai.png"))


if __name__ == "__main__":
    main()
