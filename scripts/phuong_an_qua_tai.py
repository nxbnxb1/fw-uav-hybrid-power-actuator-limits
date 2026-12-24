"""BẢN NHÁP (chưa được trưởng nhóm duyệt).

Định lượng nhanh các phương án để máy bay 20,72 kg (Aerosonde BM + hệ nguồn, lựa chọn I2) không chạm giới hạn VÌ THIẾT KẾ
(Issue #1, mục 2 "Máy bay quá tải" và "Nguồn sát trần"). Mô tả phương án, nguồn, ưu nhược: docs/PHUONG_AN_QUA_TAI.md.

Tái dùng
- luc_mo_men(), can_bang(), p_fc_max(): sao chép từ scripts/du_luong_canh_lai.py (PR #5, nhánh huy/du-luong-canh-lai), có
  sửa: can_bang() thêm RẼ ĐỀU (góc nghiêng φ cho trước, BM mục 5.3 có bán kính rẽ) và chỉ trả các đại lượng cần ở đây.
  Kiểm chéo với PR #5 ở Δx = 0, 20,72 kg (δe trim 25 m/s, V_min, V_max FC) được in trong results/phuong_an_qua_tai.md.
- Mô hình máy bay, động cơ, pin nhiên liệu: sim/mav.py, sim/fuel_cell.py, config/*.toml — KHÔNG sửa; mọi thay đổi khung
  làm trên bản sao của từ điển tham số (hàm khung()).

Rẽ đều (coordinated turn) ở góc nghiêng φ, bay ngang (γ = 0): ψ̇ = g·tanφ/V_a; p = −ψ̇ sinθ, q = ψ̇ sinφ cosθ,
r = ψ̇ cosφ cosθ (BM Eq. 3.2 đảo ngược với φ̇ = θ̇ = 0). Ẩn số (α, β, θ, δe, δa, δr, δt); điều kiện u̇ = v̇ = ẇ = ṗ = q̇ = ṙ = 0
và ḣ = 0. Với φ = 0 bài toán trùng trim bay bằng của sim/trim.py (β = 0 do đối xứng).

Tiêu chí (lý do ở docs/PHUONG_AN_QUA_TAI.md mục 1)
- Điều khiển: trim RẼ ĐỀU ở φ_yc được, với |δe|, |δa|, |δr| ≤ δmax, α ≤ 16°, θ ≤ 20° (F1). φ_yc là SIÊU THAM SỐ [0; 45]°,
  danh định 45° = φ_max của bao bay F1, cũng là góc nghiêng mà nhiệm vụ chuẩn đạt khi rẽ 90° (results/check.txt: 44,5°).
  φ_yc = 0 là tiêu chí cũ của PR #5 (chỉ bay bằng).
- Nguồn: FC một mình cấp đủ bay bằng: (P_động cơ + 20 W)/η ≤ k_FC·P_FC,max, P_FC,max = 484 W (H-500 ở 35 A trừ 4 % phụ
  trợ). k_FC là SIÊU THAM SỐ [0,9; 1]: 1 = chạy FC sát định mức (như PR #5); 0,9 = chừa 10 % cho gió, cơ động, suy giảm
  (lựa chọn của nhóm, không có nguồn).
- Kiểm tra quyết định ở V_a = 25 m/s (tốc độ đầu của nhiệm vụ chuẩn, sim/kich_ban.lenh_chuan).

    nice -n 10 python3 scripts/phuong_an_qua_tai.py     # ghi results/phuong_an_qua_tai.md và .png
"""
import os
import sys
import warnings

import numpy as np
from scipy.optimize import brentq, least_squares

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import kieu_hinh
from sim.model import HybridUAV, SIEU_THAM_SO
from sim.mav import load_params, with_mass, inertia_terms, forces_moments, derivatives
from sim.trim import state_from
from sim.fuel_cell import FuelCell, FuelCellParams

warnings.simplefilter("ignore")
ROOT = os.path.join(os.path.dirname(__file__), "..")
M = HybridUAV()
P20 = M.P
P11 = load_params(os.path.join(ROOT, "config", "aerosonde.toml"))     # BM Bảng E.1/E.2, 11 kg
H, MM = M.H, M.H["mass"]
K_J = MM["k_J"]
ETA, P_AV = M.bus["eta_conv"], M.bus["p_avionics"]
DMAX = P20["delta_max_deg"]
ALPHA_MAX, THETA_MAX = P20["alpha_max_deg"], P20["theta_max_deg"]
PHI_YC = P20["phi_max_deg"]                                           # 45°, F1
V_NV = 25.0                                                           # tốc độ đầu của nhiệm vụ chuẩn
V_NV2 = 30.0                                                          # tốc độ sau của nhiệm vụ chuẩn
K_FC = (0.9, 1.0)
SM_BM = -P11["C_m_alpha"] / P11["C_L_alpha"]


def so(x, n=1):
    """Số kiểu Việt: dấu phẩy thập phân, dấu trừ dài; inf/nan -> chữ."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    if np.isinf(x):
        return "> 36" if x > 0 else "< 16"
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


# ---------------------------------------------------------------------------------------------------------------------
# Khối lượng hệ nguồn (phương án b). Mỗi số có nguồn.
def m_them(binh="ion_tiger", n_p=None):
    b, s = H["battery"], H["supercap"]
    n_p = b["n_p"] if n_p is None else n_p
    m_binh = MM["m_h2_tank"] if binh == "ion_tiger" else 1.85 + 0.12     # bài 29 Bảng 4–6: hệ bình 1,85 kg + H2 0,12 kg
    return (MM["m_fc_stack"] + MM["m_fc_ctrl"] + m_binh + MM["m_cell"] * b["n_s"] * n_p
            + MM["m_sc_module"] * s["n_s"] + MM["m_dcdc"])


M_ADD0 = M.m_add
M_ADD_B1 = m_them(binh="bai29")
M_ADD_B2 = m_them(n_p=1)
M_ADD_B3 = m_them(binh="bai29", n_p=1)


def khung(m_add=M_ADD0, k_S=1.0, dCm0=0.0):
    """Bản sao tham số BM với: khối lượng thêm m_add (quán tính × k_J như I2); phóng đồng dạng toàn khung theo diện tích
    k_S (S × k_S; b, c × √k_S; mọi hệ số không thứ nguyên giữ nguyên, quán tính BM × k_S vì J ∝ m·L²; động cơ, cánh quạt
    BM giữ nguyên) — xấp xỉ của nhóm; C_m0 += dCm0 (xấp xỉ của nhóm cho đổi góc đặt đuôi ngang)."""
    Q = dict(P11)
    Q["S"], Q["b"], Q["c"] = P11["S"] * k_S, P11["b"] * np.sqrt(k_S), P11["c"] * np.sqrt(k_S)
    Q["AR"] = Q["b"] ** 2 / Q["S"]
    for k in ("Jx", "Jy", "Jz", "Jxz"):
        Q[k] = P11[k] * k_S
    Q["C_m_0"] = P11["C_m_0"] + dCm0
    return with_mass(inertia_terms(Q), m_add, K_J)


# ---------------------------------------------------------------------------------------------------------------------
def luc_mo_men(P, x, delta, dx):
    """Sao chép từ scripts/du_luong_canh_lai.py (PR #5): sim.mav.forces_moments + dời tâm mô men về trọng tâm mới nằm sau
    trọng tâm BM một đoạn dx [m]: M_y += −dx·F_z, M_z += dx·F_y (chỉ lực khí động)."""
    fm, aux = forces_moments(P, x, delta, P["V_max"])
    m, g, phi, th = P["mass"], P["g"], x[6], x[7]
    trong_luc = np.array([-m * g * np.sin(th), m * g * np.cos(th) * np.sin(phi), m * g * np.cos(th) * np.cos(phi)])
    F = fm[:3] - trong_luc - np.array([aux["T"], 0.0, 0.0])
    fm = fm.copy()
    fm[4] += -dx * F[2]
    fm[5] += dx * F[1]
    return fm, aux


def trang_thai(Va, alpha, beta, theta, phi):
    x = state_from(Va, alpha, theta, phi, beta)
    psid = P11["g"] * np.tan(phi) / Va
    x[9:12] = [-psid * np.sin(theta), psid * np.sin(phi) * np.cos(theta), psid * np.cos(phi) * np.cos(theta)]
    return x


LB = np.array([-0.3, -0.3, -0.6, -1.2, -0.8, -0.8, 0.0])
UB = np.array([0.45, 0.3, 0.9, 1.2, 0.8, 0.8, 3.0])


def can_bang(P, Va, phi=0.0, dx=0.0, z0=None):
    """Trim bay bằng (phi = 0) hoặc rẽ đều ở góc nghiêng phi [rad]; cận rộng để giải được cả trim vượt giới hạn.
    Trả về dict: alpha, theta, de, da, dr, dt, P_motor, P_fc, res (phần dư lớn nhất), z."""
    def phan_du(z):
        a, be, th, de, da, dr, dt = z
        x = trang_thai(Va, a, be, th, phi)
        fm, _ = luc_mo_men(P, x, (de, da, dr, dt), dx)
        xd = derivatives(P, x, fm)
        return np.concatenate([xd[3:6], xd[9:12], [-xd[2]]])

    best = None
    for z in ([z0] if z0 is not None else []) + [np.array([0.08, 0.0, 0.08, -0.3, 0.0, 0.0, 0.7]),
                                                np.array([0.05, 0.0, 0.05, -0.1, 0.0, 0.0, 0.5])]:
        s = least_squares(phan_du, np.clip(z, LB + 1e-9, UB - 1e-9), bounds=(LB, UB), xtol=1e-12, ftol=1e-12, gtol=1e-12)
        r = float(np.max(np.abs(s.fun)))
        if best is None or r < best[1]:
            best = (s.x, r)
        if r < 1e-8:
            break
    z, r = best
    a, be, th, de, da, dr, dt = z
    _, aux = luc_mo_men(P, trang_thai(Va, a, be, th, phi), (de, da, dr, dt), dx)
    pm = aux["V_in"] * max(aux["i_m"], 0.0)
    return dict(alpha=a, theta=th, de=de, da=da, dr=dr, dt=dt, P_motor=pm, P_fc=(pm + P_AV) / ETA, res=r, z=z)


def bien_dk(t, dmax=DMAX):
    """Biên điều khiển [°] (> 0: trim được và nằm trong giới hạn): nhỏ nhất của dư lượng ba cánh lái, 16° − α, 20° − θ."""
    if t["res"] > 1e-6:
        return -90.0
    d = np.degrees([t["de"], t["da"], t["dr"], t["alpha"], t["theta"]])
    return float(min(dmax - abs(d[0]), dmax - abs(d[1]), dmax - abs(d[2]), ALPHA_MAX - d[3], THETA_MAX - d[4]))


def du_len(t, dmax=DMAX):
    """Dư lượng cánh lái độ cao chiều nâng mũi [°] = δmax + δe (δe < 0 là nâng mũi, quy ước BM)."""
    return dmax + np.degrees(t["de"])


def v_min(P, dx=0.0, phi_deg=0.0, dmax=DMAX):
    """Tốc độ nhỏ nhất mà trim (bay bằng hoặc rẽ đều φ) nằm trong giới hạn điều khiển."""
    f = lambda V: bien_dk(can_bang(P, V, np.radians(phi_deg), dx), dmax)
    if f(16.0) >= 0:
        return -np.inf
    if f(36.0) < 0:
        return np.inf
    Vs = np.arange(16.0, 36.0001, 1.0)
    fv = [f(V) for V in Vs]
    i = int(np.argmax(np.array(fv) >= 0))
    return brentq(f, Vs[i - 1], Vs[i], xtol=1e-3)


def p_fc_max(bop=SIEU_THAM_SO["fuel_cell.p_bop_frac"][2]):
    """Sao chép từ PR #5: công suất thực lớn nhất của FC (stack ở dòng định mức trừ phụ trợ) [W]."""
    return FuelCell(FuelCellParams(**{**H["fuel_cell"], "p_bop_frac": bop})).p_max


PFC = p_fc_max()


def v_max_fc(P, dx=0.0, p_fc=PFC):
    """Như PR #5: tốc độ bay bằng lớn nhất trong [16; 36] m/s mà FC một mình cấp đủ. NaN nếu không có."""
    f = lambda V: p_fc - can_bang(P, V, 0.0, dx)["P_fc"]
    Vs = np.arange(16.0, 36.0001, 0.5)
    fv = np.array([f(V) for V in Vs])
    ok = np.where(fv >= 0)[0]
    if len(ok) == 0:
        return np.nan
    i = ok[-1]
    return np.inf if i == len(Vs) - 1 else brentq(f, Vs[i], Vs[i + 1], xtol=1e-3)


def v_max_ga(P, dx=0.0):
    """Tốc độ bay bằng lớn nhất ở ga = 1 (động cơ, cánh quạt BM)."""
    f = lambda V: 1.0 - can_bang(P, V, 0.0, dx)["dt"]
    return np.nan if f(16.0) < 0 else (np.inf if f(45.0) > 0 else brentq(f, 16.0, 45.0, xtol=1e-3))


# ---------------------------------------------------------------------------------------------------------------------
def danh_gia(P, dx=0.0):
    """Các chỉ số của một phương án."""
    t25 = can_bang(P, V_NV, 0.0, dx)
    r25 = can_bang(P, V_NV, np.radians(PHI_YC), dx, t25["z"])
    t30 = can_bang(P, V_NV2, 0.0, dx)
    d = dict(m=P["mass"], WS=P["mass"] / P["S"], SM=SM_BM - dx / P["c"],
             vmin0=v_min(P, dx, 0.0), vmin45=v_min(P, dx, PHI_YC),
             vfc=v_max_fc(P, dx, PFC), vfc90=v_max_fc(P, dx, K_FC[0] * PFC), vga=v_max_ga(P, dx),
             de25=np.degrees(t25["de"]), du25=du_len(t25), du25r=du_len(r25), bien25r=bien_dk(r25),
             pfc25=t25["P_fc"], ga25=t25["dt"], pfc30=t30["P_fc"], ga30=t30["dt"])
    d["dat_dk"] = d["bien25r"] >= 0
    d["dat_fc"] = d["pfc25"] <= PFC
    return d


def phi_max_trim(P, Va, dx=0.0, z0=None):
    """Góc nghiêng lớn nhất [°] (≤ 45°) mà rẽ đều còn trim được trong giới hạn; NaN nếu bay bằng cũng không được."""
    f = lambda ph: bien_dk(can_bang(P, Va, np.radians(ph), dx, z0))
    if f(0.0) < 0:
        return np.nan
    return PHI_YC if f(PHI_YC) >= 0 else brentq(f, 0.0, PHI_YC, xtol=1e-3)


def tim_toi_thieu(ham, a, b):
    """Giá trị nhỏ nhất của tham số trong [a; b] làm biên điều khiển rẽ 45° ở 25 m/s về 0 (None nếu không có)."""
    fa, fb = ham(a), ham(b)
    if fa >= 0:
        return a
    return brentq(ham, a, b, xtol=1e-5) if fb >= 0 else None


def bien_re_25(P, dx=0.0):
    t = can_bang(P, V_NV, 0.0, dx)
    return bien_dk(can_bang(P, V_NV, np.radians(PHI_YC), dx, t["z"]))


# Năng lượng: ắc quy dùng được và thời gian H2 ở dòng định mức (Faraday)
def e_acquy(n_p):
    b = H["battery"]
    return b["n_s"] * n_p * 3.3 * b["Q"] * (b["soc0"] - b["soc_min"])    # Wh, 3,3 V danh định mỗi cell (config)


def gio_h2(m_h2_kg):
    fc = H["fuel_cell"]
    g_s = fc["n_cell"] * fc["i_max_stack"] / (2 * 96485.0) * 2.016    # g/s ở 35 A
    return m_h2_kg * 1000.0 / g_s / 3600.0


# ---------------------------------------------------------------------------------------------------------------------
def main():
    # Kiểm chéo: khung() mặc định = mô hình repo; số của PR #5
    for k in ("mass", "S", "c", "Jy", "C_m_0", "G5"):
        assert abs(khung()[k] - P20[k]) < 1e-12, k
    goc = danh_gia(P20)

    # Phương án có tên
    dCm0_min = tim_toi_thieu(lambda d: bien_re_25(khung(dCm0=d)), 0.0, 0.4)
    dCm0_min_b3 = tim_toi_thieu(lambda d: bien_re_25(khung(M_ADD_B3, dCm0=d)), 0.0, 0.4)
    dx_min = tim_toi_thieu(lambda x: bien_re_25(P20, x * P20["c"]), 0.0, 0.45)
    dx_min_b3 = tim_toi_thieu(lambda x: bien_re_25(khung(M_ADD_B3), x * P20["c"]), 0.0, 0.45)
    ks_ws = lambda ws: (P20["mass"] / ws) / P11["S"]
    PA = [
        ("G", "Gốc: 20,72 kg, khung và trọng tâm BM", P20, 0.0),
        ("a1", "Trọng tâm lùi Δx = +0,1 c (19 mm)", P20, 0.1),
        ("a2", "Trọng tâm lùi Δx = +0,2 c (38 mm)", P20, 0.2),
        ("a3", f"Trọng tâm lùi vừa đủ rẽ 45° ở 25 m/s: Δx = +{so(dx_min, 3)} c", P20, dx_min),
        ("a4", "ΔC_m0 = +0,05 (đổi góc đặt đuôi, xấp xỉ)", khung(dCm0=0.05), 0.0),
        ("a5", f"ΔC_m0 vừa đủ rẽ 45° ở 25 m/s: +{so(dCm0_min, 3)}", khung(dCm0=dCm0_min), 0.0),
        ("a6", "Phóng khung, W/S 29,0 kg/m² như bài 131 (k_S = " + so(ks_ws(29.0), 2) + ")", khung(k_S=ks_ws(29.0)), 0.0),
        ("a7", "Phóng khung, W/S như Aerosonde BM 11 kg (k_S = " + so(P20["mass"] / P11["mass"], 2) + ")",
         khung(k_S=P20["mass"] / P11["mass"]), 0.0),
        ("b1", "Bình H₂ nhỏ của bài 29 (1,97 kg thay 3,80 kg)", khung(M_ADD_B1), 0.0),
        ("b2", "Ắc quy 13s1p (0,91 kg thay 1,82 kg)", khung(M_ADD_B2), 0.0),
        ("b3", "b1 + b2", khung(M_ADD_B3), 0.0),
        ("c1", "Hình học bài 29 (S = 1,372 m²) + hệ số BM", khung(k_S=1.372 / P11["S"]), 0.0),
        ("c2", "Hình học EAV-2 bài 13 (S = 1,92 m²) + hệ số BM", khung(k_S=1.92 / P11["S"]), 0.0),
        ("K1", f"b3 + ΔC_m0 vừa đủ rẽ 45° ở 25 m/s: +{so(dCm0_min_b3, 3)}", khung(M_ADD_B3, dCm0=dCm0_min_b3), 0.0),
        ("K2", f"b3 + trọng tâm lùi vừa đủ: Δx = +{so(dx_min_b3, 3)} c", khung(M_ADD_B3), dx_min_b3),
        ("K3", "b3 + Δx = +0,1 c", khung(M_ADD_B3), 0.1),
        ("K4", "b3 + ΔC_m0 = +0,15", khung(M_ADD_B3, dCm0=0.15), 0.0),
    ]
    KQ = []
    for ma, ten, P, dxc in PA:
        d = danh_gia(P, dxc * P["c"])
        KQ.append((ma, ten, d))
        print(ma, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}, flush=True)

    # Quét một tham số (hình)
    QUET = {
        "ks": ([1.0, 1.15, 1.3, 1.5, 1.7, P20["mass"] / P11["mass"], 2.2, 2.5, 3.0, 3.49],
               lambda v: (khung(k_S=v), 0.0)),
        "dx": ([-0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4], lambda v: (P20, v * P20["c"])),
        "cm0": ([0.0, 0.025, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2], lambda v: (khung(dCm0=v), 0.0)),
        "m": ([16.0, 17.0, 17.98, 19.0, 20.0, 20.72], lambda v: (khung(v - P11["mass"]), 0.0)),
    }
    Q = {}
    for key, (vals, f) in QUET.items():
        rows = []
        for v in vals:
            P, dx = f(v)
            rows.append((v, v_min(P, dx, 0.0), v_min(P, dx, PHI_YC), v_max_fc(P, dx), v_max_fc(P, dx, K_FC[0] * PFC),
                         v_max_ga(P, dx)))
        Q[key] = np.array(rows)
        print(key, np.round(Q[key], 2).tolist(), flush=True)

    # (d) giới hạn dải tốc độ: ở từng tốc độ, góc nghiêng lớn nhất trim được và phần ắc quy phải bù
    D = []
    for ma, P, dxc, n_p in (("G", P20, 0.0, 2), ("b3", khung(M_ADD_B3), 0.0, 1), ("K3", khung(M_ADD_B3), 0.1, 1)):
        for V in (22.0, 23.0, 24.0, 25.0, 27.5, 30.0):
            t = can_bang(P, V, 0.0, dxc * P["c"])
            thieu = max(t["P_fc"] - PFC, 0.0)
            D.append((ma, V, du_len(t), phi_max_trim(P, V, dxc * P["c"], t["z"]), t["P_fc"], thieu,
                      e_acquy(n_p) / thieu * 60.0 if thieu > 0 else np.inf))
    print("d", [tuple(round(float(v), 2) if not isinstance(v, str) else v for v in r) for r in D], flush=True)

    ve_hinh(Q)
    ghi_md(goc, KQ, Q, D, dict(dCm0_min=dCm0_min, dCm0_min_b3=dCm0_min_b3, dx_min=dx_min, dx_min_b3=dx_min_b3))


# ---------------------------------------------------------------------------------------------------------------------
def ve_hinh(Q):
    """Tốc độ nhỏ nhất trim được và tốc độ lớn nhất FC đủ khi quét từng tham số. Mã a1, a2, ... ở tên ô là mã phương án của Bảng 1. Chỗ không có
    điểm: không trim được, trim được ngay ở 16 m/s, hoặc FC không đủ trong 16–36 m/s (Bảng 3 ghi rõ)."""
    plt = kieu_hinh.ap_dung()
    MAU, NET = kieu_hinh.MAU, kieu_hinh.NET
    O = {"ks": ("Phóng khung (nhóm a, c): a6, a7, c1, c2", r"Tỉ số diện tích cánh $k_S=S/(0{,}55\ \mathrm{m}^2)$"),
         "dx": ("Lùi trọng tâm (nhóm a): a1, a2, a3", r"Độ dịch trọng tâm $\Delta x/c$ (dương: lùi về sau)"),
         "cm0": (r"Tăng $C_{m0}$ (nhóm a): a4, a5", r"Độ tăng $\Delta C_{m0}$ (xấp xỉ đổi góc đặt đuôi)"),
         "m": ("Giảm khối lượng (nhóm b): b1, b2, b3", "Khối lượng máy bay (kg)")}
    fig, axs = plt.subplots(2, 2, figsize=(kieu_hinh.COT2, 4.5), sharey=True)
    fig.subplots_adjust(wspace=0.07, hspace=0.42)
    dac, rong = dict(ls="-", lw=1.1, ms=3.4), dict(ls=NET[1], lw=1.0, ms=3.6, mfc="white", mew=0.8)       # tiêu chí chính nét liền điểm đặc, mức phụ nét đứt điểm rỗng
    for n, (ax, key) in enumerate(zip(axs.flat, ["ks", "dx", "cm0", "m"])):
        A = Q[key].copy()
        A[~np.isfinite(A)] = np.nan
        x, v0, v45, vfc, vfc90 = A[:, 0], A[:, 1], A[:, 2], A[:, 3], A[:, 4]
        lo = np.fmax(np.nan_to_num(v45, nan=16.0), 16.0)
        ax.plot(x, v45, color=MAU[0], marker="o", zorder=4, label=f"$V_a$ nhỏ nhất trim được, rẽ đều {so(PHI_YC, 0)}°", **dac)
        ax.plot(x, v0, color=MAU[0], marker="o", zorder=4, label="$V_a$ nhỏ nhất trim được, bay bằng", **rong)
        ax.plot(x, vfc, color=MAU[1], marker="s", zorder=3, label=f"$V_a$ lớn nhất FC đủ, {so(PFC, 0)} W", **dac)
        ax.plot(x, vfc90, color=MAU[1], marker="s", zorder=3, label=f"$V_a$ lớn nhất FC đủ, {so(K_FC[0] * PFC, 0)} W ({so(100 * K_FC[0], 0)} %)", **rong)
        for v in (V_NV, V_NV2):
            ax.axhline(v, color=kieu_hinh.XAM, lw=1.6, zorder=1, label=f"tốc độ nhiệm vụ chuẩn ({V_NV:g}; {V_NV2:g} m/s)" if v == V_NV else None)
        ax.fill_between(x, lo, np.nan_to_num(vfc, nan=16.0), where=np.nan_to_num(vfc, nan=0) > lo, interpolate=True, color=MAU[2], alpha=0.2, lw=0, zorder=0,
                        label=f"dải dùng được (rẽ {so(PHI_YC, 0)}°, FC {so(PFC, 0)} W)")
        kieu_hinh.nhan_tren(ax, f"({'abcd'[n]}) {O[key][0]}")
        ax.set_xlabel(O[key][1])
        ax.set_ylim(14, 34)
        ax.set_yticks(range(15, 35, 5))
        kieu_hinh.dau_phay(ax.xaxis)
    axs[0, 0].set_ylabel("Tốc độ không khí $V_a$ (m/s)")
    axs[1, 0].set_ylabel("Tốc độ không khí $V_a$ (m/s)")
    kieu_hinh.khung(fig.legend(*axs[0, 0].get_legend_handles_labels(), ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.922), fontsize=7.0))
    kieu_hinh.luu(fig, os.path.join(ROOT, "results", "phuong_an_qua_tai.png"))


def ghi_md(goc, KQ, Q, D, X):
    L = []
    w = L.append
    w("# BẢN NHÁP — Phương án cho máy bay quá tải và nguồn sát trần (định lượng nhanh)\n")
    w("Tạo bởi `scripts/phuong_an_qua_tai.py` (mọi số dưới đây do script tính). Mô tả phương án, nguồn, ưu nhược và đề "
      "xuất: [docs/PHUONG_AN_QUA_TAI.md](../docs/PHUONG_AN_QUA_TAI.md). Bản nháp, chưa được trưởng nhóm duyệt.\n")
    w("## Thiết lập\n")
    w(f"- Trim bay bằng và **rẽ đều** (góc nghiêng φ cho trước, bay ngang) trên mô hình BM của repo; lực, mô men qua "
      f"`sim/mav.py`, có dời tâm mô men khi dịch trọng tâm (hàm của PR #5). Không sửa `sim/`, `config/`.")
    w(f"- Tiêu chí điều khiển: rẽ đều φ = {so(PHI_YC, 0)}° (= φ_max bao bay F1; nhiệm vụ chuẩn đạt 44,5° khi rẽ 90°) "
      f"trim được với |δe|, |δa|, |δr| ≤ {so(DMAX)}°, α ≤ 16°, θ ≤ 20°. Tiêu chí nguồn: FC một mình đủ cho bay bằng, "
      f"P_FC,max = {so(PFC, 0)} W (100 %) hoặc {so(K_FC[0] * PFC, 0)} W (90 %, siêu tham số k_FC).")
    w(f"- Kiểm tra quyết định ở {so(V_NV, 0)} m/s (tốc độ đầu nhiệm vụ chuẩn). \"Dư lượng\" = dư lượng cánh lái độ cao "
      f"chiều nâng mũi = δmax + δe trim. Trên dải nhiệm vụ chuẩn 25–30 m/s dư lượng nhỏ nhất ở 25 m/s (dư lượng tăng "
      f"theo tốc độ, PR #5 Bảng 1).")
    w(f"- Ắc quy dùng được (soc 0,8 → 0,3, 3,3 V/cell): 13s2p {so(e_acquy(2), 1)} Wh, 13s1p {so(e_acquy(1), 1)} Wh. "
      f"Thời gian H₂ ở 35 A (Faraday, 24 cell): 500 g → {so(gio_h2(0.5), 1)} h; 120 g → {so(gio_h2(0.12), 1)} h.\n")

    w("## Kiểm chéo với PR #5 (20,72 kg, Δx = 0)\n")
    w("| đại lượng | PR #5 (`results/du_luong_canh_lai.md`) | script này |\n|---|---|---|")
    w(f"| δe trim bay bằng 25 m/s [°] | −20,15 | {so(goc['de25'], 2)} |")
    w(f"| V_min bay bằng [m/s] | 22,22 | {so(goc['vmin0'], 2)} |")
    w(f"| V_max FC (484 W) [m/s] | 24,18 | {so(goc['vfc'], 2)} |")
    w(f"| V_max ga = 1 [m/s] | 32,08 | {so(goc['vga'], 2)} |\n")

    w("## Bảng 1. So sánh phương án\n")
    w("Cột: W/S tải trọng cánh; SM dự trữ ổn định tĩnh (phần của c, tuyến tính); dư lượng ở 25 m/s khi bay bằng / khi "
      "rẽ 45° (âm = không đủ); V_min = tốc độ nhỏ nhất trim được (bay bằng / rẽ 45°); V_max FC = tốc độ bay bằng lớn "
      "nhất FC một mình đủ (100 % / 90 %); ga ở 30 m/s (> 1: động cơ BM không đủ). Đạt = rẽ 45° trim được ở 25 m/s "
      "**và** FC (100 %) đủ bay bằng 25 m/s.\n")
    w("| mã | phương án | m [kg] | W/S [kg/m²] | SM [c] | dư lượng 25 m/s bằng / rẽ 45° [°] | V_min bằng / rẽ 45° "
      "[m/s] | V_max FC 100 % / 90 % [m/s] | FC cần 25 m/s [W] | FC cần 30 m/s [W] | ga 30 m/s | đạt ĐK / FC |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ma, ten, d in KQ:
        w(f"| {ma} | {ten} | {so(d['m'], 2)} | {so(d['WS'], 1)} | {so(d['SM'], 3)} | {so(d['du25'])} / "
          f"{so(d['du25r'])} | {so(d['vmin0'], 2)} / {so(d['vmin45'], 2)} | {so(d['vfc'], 2)} / {so(d['vfc90'], 2)} | "
          f"{so(d['pfc25'], 0)} | {so(d['pfc30'], 0)} | {so(d['ga30'], 2)} | {'có' if d['dat_dk'] else 'không'} / "
          f"{'có' if d['dat_fc'] else 'không'} |")
    w("")
    w(f"Ngưỡng dư lượng bay bằng tương đương tiêu chí rẽ 45°: ở 25 m/s, phương án G cần {so(goc['du25'] - goc['du25r'])}° "
      f"cánh lái độ cao thêm khi rẽ 45° so với bay bằng; tức dư lượng bay bằng phải ≥ khoảng chừng ấy.")
    w(f"Giá trị vừa đủ tìm bằng brentq: ΔC_m0 = {so(X['dCm0_min'], 3)} (20,72 kg), {so(X['dCm0_min_b3'], 3)} (b3); "
      f"Δx = {so(X['dx_min'], 3)} c (20,72 kg), {so(X['dx_min_b3'], 3)} c (b3). ΔC_m0 tương đương một độ lệch cánh lái "
      f"cố định δ0 = ΔC_m0/|C_mδe| (C_mδe = −0,99): {so(np.degrees(X['dCm0_min'] / 0.99))}° và "
      f"{so(np.degrees(X['dCm0_min_b3'] / 0.99))}°.\n")

    w("## Bảng 2. Phương án (d): giới hạn dải tốc độ nhiệm vụ\n")
    w(f"Bay bằng ở từng tốc độ: dư lượng; góc nghiêng lớn nhất mà rẽ đều còn trim được (≤ 45°); FC cần; phần ắc quy "
      f"phải bù khi FC (484 W) thiếu; thời gian ắc quy chịu được phần đó (13s2p {so(e_acquy(2), 1)} Wh cho G; 13s1p "
      f"{so(e_acquy(1), 1)} Wh cho b3, K3; bỏ qua tổn hao trong ắc quy).\n")
    w("| phương án | V_a [m/s] | dư lượng bằng [°] | φ lớn nhất trim được [°] | FC cần [W] | ắc quy bù [W] | "
      "ắc quy chịu được [phút] |")
    w("|---|---|---|---|---|---|---|")
    for ma, V, du, ph, pf, th, tp in D:
        w(f"| {ma} | {so(V, 1)} | {so(du)} | {so(ph, 1) if np.isfinite(ph) else 'không trim được'} | {so(pf, 0)} | "
          f"{so(th, 0)} | {'không cần' if np.isinf(tp) else so(tp, 0)} |")
    w("")
    w("## Bảng 3. Quét một tham số (số của hình)\n")
    ten_q = {"ks": "k_S (S/0,55 m²)", "dx": "Δx/c", "cm0": "ΔC_m0", "m": "khối lượng [kg]"}
    for key, A in Q.items():
        w(f"**{ten_q[key]}**\n")
        w(f"| {ten_q[key]} | V_min bằng | V_min rẽ 45° | V_max FC 100 % | V_max FC 90 % | V_max ga = 1 |")
        w("|---|---|---|---|---|---|")
        for r in A:
            w(f"| {so(r[0], 3)} | {so(r[1], 2)} | {so(r[2], 2)} | {so(r[3], 2)} | {so(r[4], 2)} | {so(r[5], 2)} |")
        w("")
    w("\"< 16\": trim được ngay ở 16 m/s (đầu lưới); \"—\": FC không đủ ở tốc độ nào trong 16–36 m/s.\n")
    w("![Phương án](phuong_an_qua_tai.png)\n")
    w("## Giả thiết và giới hạn của phép tính\n")
    w("- Phóng khung (a6, a7, c1, c2): phóng **đồng dạng toàn khung** (cánh, đuôi, thân) theo diện tích, giữ mọi hệ số "
      "không thứ nguyên của BM, động cơ và cánh quạt BM, khối lượng 20,72 kg (chưa cộng khối lượng cánh to hơn) — xấp xỉ "
      "của nhóm. c1, c2 chỉ lấy diện tích cánh của khung thật, không phải số liệu khí động của khung đó.")
    w("- ΔC_m0: xấp xỉ của nhóm cho đổi góc đặt đuôi ngang; bỏ qua thay đổi C_L0 và lực cản cân bằng đi kèm.")
    w("- Dịch trọng tâm Δx là siêu tham số như PR #5; SM tuyến tính = 0,488 − Δx/c.")
    w("- Lực cản cánh lái theo C_Dδe·δe (BM Eq. 4.25, như repo); PR #5 đã chỉ ra V_max FC nhạy với lựa chọn này.")
    w("- Chỉ trim ổn định; gió giật, cơ động chuyển tiếp chưa xét.")
    with open(os.path.join(ROOT, "results", "phuong_an_qua_tai.md"), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
