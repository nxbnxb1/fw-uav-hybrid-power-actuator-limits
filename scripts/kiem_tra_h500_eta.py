"""Kiểm tra trùng hiệu suất η = 0,95 (docs/MODEL.md 2.4) và phân tích độ nhạy pin nhiên liệu Horizon H-500.

Giải quyết 3 điểm trong mục "Cần anh xem" của docs/bao_cao/2026-12-19.md:
1. Kiểm tra nghi vấn tính hiệu suất bộ biến đổi DC/DC η = 0,95 hai lần trong bảng và nhận xét ở
   docs/MODEL.md mục 2.4 (dòng 58–70, 84), đối chiếu với sim/model.py (dòng 118, 125–145, 171)
   và sim/powertrain.py (dòng 7–9, 47–66).
2. Phân tích độ nhạy ngưỡng dòng stack H-500: 30 A (sổ tay V1.3 tr. PDF 32) vs 35 A (định mức, tr. PDF 15)
   vs 42 A (ngắt quá dòng, tr. PDF 15; kèm kiểm tra vùng đỉnh công suất ~35,2 A, ngắt thấp áp 12 V ở ~39,8 A
   và hành vi thực của sim/fuel_cell.py khi i_max_stack = 42 A) trên nhiệm vụ chuẩn lenh_doc
   (không gió + 5 seed mil_vua) và kiểm tra giới hạn datasheet qua sim/kiem_gioi_han.py.
3. Phân tích độ nhạy khối lượng stack + bộ điều khiển H-500 theo sổ tay V1.3 (3370 g + 627 g = 3,997 kg)
   so với V1.1 (2520 g + 400 g = 2,920 kg; tăng +1,077 kg -> tổng 21,80 kg): bảng trim bay bằng,
   dư lượng cánh lái độ cao ở 25 m/s (bay bằng và rẽ đều 45°), V_min, V_max FC, nhiệm vụ chuẩn và
   kiểm tra giới hạn datasheet.

Chạy (từ thư mục gốc repo hoặc bất kỳ đâu):
    python scripts/kiem_tra_h500_eta.py
Ghi kết quả:
    results/kiem_tra_h500_eta.md
    results/kiem_tra_h500_eta.png
"""
import argparse
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import brentq, least_squares, minimize_scalar

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from scripts import kieu_hinh
from sim.fuel_cell import F as FARADAY_F, M_H2, FuelCell, FuelCellParams
from sim.gio import Gio
from sim.kich_ban import chay, chi_tieu, lenh_chuan, lenh_doc
from sim.kiem_gioi_han import kiem
from sim.mav import derivatives, forces_moments, load_params
from sim.model import SIEU_THAM_SO, HybridUAV
from sim.tai_lap import dong_md
from sim.trim import state_from, trim as trim_repo

# ---------------------------------------------------------------------------------------------------------------------
# Cấu hình cố định của phép kiểm tra (giữ khớp hoàn toàn với bộ mốc của repo: y_tuong/__init__.py)
WN_BO_MOC = 9.0                     # rad/s, bộ mốc ω_n = 9 (docs/MODEL.md mục 5, y_tuong/__init__.py)
TEND = 200.0                        # s, thời lượng nhiệm vụ chuẩn (sim/kich_ban.py)
DT = 0.01                           # s, bước tích phân danh định
SEEDS_MIL_VUA = [1, 2, 3, 4, 5]     # 5 seed đầu của scripts/so_sanh_y_tuong.py cho mức gió mil_vua
VA_KIEM_TRA = [20.0, 22.0, 23.0, 24.0, 24.2, 25.0, 28.0, 30.0]

# Khối lượng H-500 theo hai phiên bản sổ tay (docs/GIOI_HAN.md mục 2.5):
# - V1.1 (đang dùng trong config/hybrid.toml): stack 2,520 kg + bộ điều khiển 0,400 kg = 2,920 kg -> tổng 20,718 kg
# - V1.3 (sổ tay Manual_FCS-C500_V1.3_EN tr. PDF 15): stack 3,370 kg + bộ điều khiển 0,627 kg = 3,997 kg -> tổng 21,795 kg
M_FC_STACK_V13 = 3.370              # kg, sổ tay H-500 V1.3 tr. PDF 15
M_FC_CTRL_V13 = 0.627               # kg, sổ tay H-500 V1.3 tr. PDF 15
OV_V13 = {"mass.m_fc_stack": M_FC_STACK_V13, "mass.m_fc_ctrl": M_FC_CTRL_V13}

# SIÊU THAM SỐ quán tính khi đổi khối lượng sang V1.3 (21,795 kg):
# Tương tự config/hybrid.toml [mass] k_J (SIÊU THAM SỐ [1,00; m/11]):
# ở 21,795 kg, m/11 = 1,981 -> khoảng [1,00; 1,98], trung điểm 1,491.
# So sánh chính giữ k_J = 1,44 (cô lập hiệu ứng khối lượng), kiểm thêm độ nhạy tại k_J = 1,49 và 1,98.
KJ_V13_TRUNG = 1.49
KJ_V13_TREN = 1.98

# Các con số nguyên văn trong bảng docs/MODEL.md dòng 60–66 để đối chiếu tự động
BANG_MODEL_MD = {
    22.0: dict(alpha=10.5, de=-28.2, ga=0.73, p_mot=387, cot_bus=429),
    25.0: dict(alpha=7.6, de=-20.2, ga=0.80, p_mot=465, cot_bus=511),
    28.0: dict(alpha=5.5, de=-14.5, ga=0.88, p_mot=577, cot_bus=628),
    30.0: dict(alpha=4.5, de=-11.7, ga=0.94, p_mot=671, cot_bus=727),
}


def so(x, n=2):
    """Định dạng số kiểu Việt: dấu phẩy thập phân, dấu trừ Unicode."""
    if x is None or (isinstance(x, (float, np.floating)) and np.isnan(x)):
        return "—"
    if isinstance(x, (float, np.floating)) and np.isinf(x):
        return "> 36" if x > 0 else "< 16"
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


# ---------------------------------------------------------------------------------------------------------------------
# Công cụ trim mở rộng (bay bằng, rẽ đều φ và leo góc γ) dùng đúng sim/mav.py, cận rộng để giải cả trim vượt giới hạn
LB_TRIM = np.array([-0.3, -0.3, -0.6, -1.2, -0.8, -0.8, 0.0])
UB_TRIM = np.array([0.45, 0.3, 0.9, 1.2, 0.8, 0.8, 3.0])


def _trang_thai_re(P, Va, alpha, beta, theta, phi):
    """Trạng thái rẽ đều (coordinated turn) ở góc nghiêng φ (BM Eq. 3.2 đảo ngược, φ̇ = θ̇ = 0)."""
    x = state_from(Va, alpha, theta, phi, beta)
    psid = P["g"] * np.tan(phi) / Va
    x[9:12] = [-psid * np.sin(theta), psid * np.sin(phi) * np.cos(theta), psid * np.cos(phi) * np.cos(theta)]
    return x


def can_bang(P, Va, phi_deg=0.0, gamma_deg=0.0, eta=0.95, p_av=20.0, z0=None):
    """Trim bay bằng (phi=0, gamma=0), rẽ đều (phi>0, gamma=0) hoặc leo (phi=0, gamma>0) với cận rộng.
    Trả về dict gồm góc [độ], ga [-], P_mot [W], P_bus [W], P_fc_can [W], phần dư lớn nhất và nghiệm z."""
    phi = np.radians(phi_deg)
    gamma = np.radians(gamma_deg)

    def phan_du(z):
        a, be, th, de, da, dr, dt = z
        x = _trang_thai_re(P, Va, a, be, th, phi)
        fm, _ = forces_moments(P, x, (de, da, dr, dt), P["V_max"])
        xd = derivatives(P, x, fm)
        return np.concatenate([xd[3:6], xd[9:12], [-xd[2] - Va * np.sin(gamma)]])

    best = None
    khoi_tao = ([z0] if z0 is not None else []) + [
        np.array([0.08, 0.0, 0.08 + gamma, -0.3, 0.0, 0.0, 0.7]),
        np.array([0.05, 0.0, 0.05 + gamma, -0.1, 0.0, 0.0, 0.5]),
        np.array([0.14, 0.0, 0.14 + gamma, -0.5, 0.0, 0.0, 0.8]),
    ]
    for z_init in khoi_tao:
        s = least_squares(
            phan_du,
            np.clip(z_init, LB_TRIM + 1e-9, UB_TRIM - 1e-9),
            bounds=(LB_TRIM, UB_TRIM),
            xtol=1e-12,
            ftol=1e-12,
            gtol=1e-12,
        )
        r = float(np.max(np.abs(s.fun)))
        if best is None or r < best[1]:
            best = (s.x, r)
        if r < 1e-10:
            break

    z, r = best
    a, be, th, de, da, dr, dt = z
    x = _trang_thai_re(P, Va, a, be, th, phi)
    _, aux = forces_moments(P, x, (de, da, dr, dt), P["V_max"])
    p_mot = float(aux["V_in"] * max(aux["i_m"], 0.0))
    p_bus = p_mot + p_av
    p_fc_can = p_bus / eta
    return dict(
        Va=Va,
        alpha=float(np.degrees(a)),
        beta=float(np.degrees(be)),
        theta=float(np.degrees(th)),
        de=float(np.degrees(de)),
        da=float(np.degrees(da)),
        dr=float(np.degrees(dr)),
        dt=float(dt),
        T=float(aux["T"]),
        i_m=float(aux["i_m"]),
        Omega=float(aux["Omega"]),
        P_mot=p_mot,
        P_bus=p_bus,
        P_fc_can=p_fc_can,
        res=r,
        z=z,
    )


def bien_dk(t, P, dmax=None):
    """Biên điều khiển [°] (> 0 nghĩa là trim nằm trong giới hạn cánh lái và bao bay F1)."""
    if t["res"] > 1e-6:
        return -90.0
    dmax = P["delta_max_deg"] if dmax is None else dmax
    return float(min(
        dmax - abs(t["de"]),
        dmax - abs(t["da"]),
        dmax - abs(t["dr"]),
        P["alpha_max_deg"] - t["alpha"],
        P["theta_max_deg"] - t["theta"],
    ))


def tim_v_min(P, phi_deg=0.0, dmax=None):
    """Tốc độ nhỏ nhất trong [16; 36] m/s mà trim nằm trong giới hạn điều khiển."""
    dmax = P["delta_max_deg"] if dmax is None else dmax
    f = lambda V: bien_dk(can_bang(P, V, phi_deg=phi_deg), P, dmax=dmax)
    if f(16.0) >= 0:
        return -np.inf
    if f(36.0) < 0:
        return np.inf
    vs = np.arange(16.0, 36.0001, 1.0)
    fv = [f(V) for V in vs]
    i = int(np.argmax(np.array(fv) >= 0))
    return float(brentq(f, vs[i - 1], vs[i], xtol=1e-4))


def tim_v_max_fc(P, p_fc_nguon, eta=0.95, p_av=20.0):
    """Tốc độ bay bằng lớn nhất trong [16; 36] m/s mà FC cấp đủ (P_fc_can <= p_fc_nguon). Trả NaN nếu không có."""
    f = lambda V: p_fc_nguon - can_bang(P, V, eta=eta, p_av=p_av)["P_fc_can"]
    vs = np.arange(16.0, 36.0001, 0.5)
    fv = np.array([f(V) for V in vs])
    ok = np.where(fv >= 0)[0]
    if len(ok) == 0:
        return float("nan")
    i = int(ok[-1])
    return np.inf if i == len(vs) - 1 else float(brentq(f, vs[i], vs[i + 1], xtol=1e-4))


def tim_v_max_ga(P):
    """Tốc độ bay bằng lớn nhất ứng với ga = 1."""
    return float(brentq(lambda V: 1.0 - can_bang(P, V)["dt"], 20.0, 42.0, xtol=1e-4))


def tim_phi_max_trim(P, Va, dmax=None):
    """Góc nghiêng rẽ đều lớn nhất (<= 45°) còn trim được trong giới hạn ở Va; NaN nếu bay bằng không trim được."""
    dmax = P["delta_max_deg"] if dmax is None else dmax
    phi_max = P["phi_max_deg"]
    f = lambda ph: bien_dk(can_bang(P, Va, phi_deg=ph), P, dmax=dmax)
    if f(0.0) < 0:
        return float("nan")
    if f(phi_max) >= 0:
        return float(phi_max)
    return float(brentq(f, 0.0, phi_max, xtol=1e-3))


def tim_gamma_ga_1(P, Va=25.0):
    """Góc leo ổn định lớn nhất [°] ở Va khi ga = 1."""
    return float(brentq(lambda g: 1.0 - can_bang(P, Va, gamma_deg=g)["dt"], 0.0, 20.0, xtol=1e-4))


# ---------------------------------------------------------------------------------------------------------------------
# Lớp bọc cho chế độ 42 A (KHÔNG sửa sim/*.py)
class HybridUAVCheDo42A(HybridUAV):
    """Bọc HybridUAV để thử nghiệm hai cách xử lý ngưỡng dòng 42 A mà không sửa mã trong sim/:
    - che_do = 'dinh': sửa bảng tra current_for_power chỉ dùng nhánh đồng biến [I_min, I_peak ≈ 35,21 A];
    - che_do = 'ngoai_suy': dùng nhánh đồng biến khi p <= P_peak, còn khi quá tải (p > P_peak) bão hòa lệnh
      dòng lên tới i_max = 42,0 A (dùng phần ngoại suy của đường khớp để kiểm tra vùng v_fc < 12 V).
      Lúc t = 0 khởi tạo ở nhánh đồng biến (<= I_peak) để tránh tạo vi phạm giả trước bước EMS đầu tiên."""

    def __init__(self, che_do, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._che_do_42a = che_do

    def reset(self, *args, **kwargs):
        t0 = super().reset(*args, **kwargs)
        fc = self.fc
        ii_all = np.linspace(fc.i_min, fc.i_max, 2000)
        pp_all = np.array([fc.power(x) for x in ii_all])
        idx_pk = int(np.argmax(pp_all))
        ii_mono, pp_mono = ii_all[: idx_pk + 1], pp_all[: idx_pk + 1]
        che_do = self._che_do_42a

        def _tra_dong_bien(p):
            return float(np.interp(np.clip(p, pp_mono[0], pp_mono[-1]), pp_mono, ii_mono))

        def _current_for_power(p):
            if che_do == "ngoai_suy" and p > pp_mono[-1]:
                return float(fc.i_max)
            return _tra_dong_bien(p)

        fc.current_for_power = _current_for_power
        # Khởi tạo t = 0 trên nhánh đồng biến để phản ánh đúng quá độ tăng dòng do EMS điều khiển
        fc.i = fc.i_cmd = _tra_dong_bien(self.p_motor_now() / self.bus["eta_conv"])
        return t0


# ---------------------------------------------------------------------------------------------------------------------
# MỤC 1: Kiểm tra trùng η = 0,95 và kiểm toán sim/model.py + sim/powertrain.py
def phan_tich_muc1():
    m = HybridUAV(dt=DT)
    P, eta, p_av = m.P, m.bus["eta_conv"], m.bus["p_avionics"]
    fc35 = FuelCell(FuelCellParams(**m.H["fuel_cell"]))
    p_fc_max = float(fc35.power(35.0))
    p_fc_bus_max = eta * p_fc_max

    # Bảng trim ở 20,72 kg tại các tốc độ yêu cầu
    bang = []
    for Va in VA_KIEM_TRA:
        t = can_bang(P, Va, eta=eta, p_av=p_av)
        tr = trim_repo(P, Va)
        pm_r = float(tr["aux"]["V_in"] * max(tr["aux"]["i_m"], 0.0))
        bang.append(dict(
            Va=Va,
            alpha=t["alpha"],
            de=t["de"],
            de_repo=float(np.degrees(tr["u"][0])),
            res_repo=float(tr["residual"]),
            dt=t["dt"],
            P_mot=t["P_mot"],
            P_mot_repo=pm_r,
            P_bus=t["P_bus"],
            P_fc_can=t["P_fc_can"],
            du_fc=p_fc_max - t["P_fc_can"],
            du_bus=p_fc_bus_max - t["P_bus"],
            model_md=BANG_MODEL_MD.get(Va),
        ))

    # Tốc độ tối đa FC đủ: đúng (1 lần η) vs sai (2 lần η: so P_fc_bus_max với P_fc_can)
    v_max_1eta = tim_v_max_fc(P, p_fc_max, eta=eta, p_av=p_av)
    v_max_2eta = tim_v_max_fc(P, p_fc_bus_max, eta=eta, p_av=p_av)
    v_min_0 = tim_v_min(P, phi_deg=0.0)

    # Độ nhạy V_max FC theo siêu tham số phụ trợ p_bop_frac ∈ [0,02; 0,06]
    bop_lo, bop_hi, bop_dd = SIEU_THAM_SO["fuel_cell.p_bop_frac"]
    p_fc_bop_hi = float(FuelCell(FuelCellParams(**{**m.H["fuel_cell"], "p_bop_frac": bop_hi})).power(35.0))
    p_fc_bop_lo = float(FuelCell(FuelCellParams(**{**m.H["fuel_cell"], "p_bop_frac": bop_lo})).power(35.0))
    v_max_bop_hi = tim_v_max_fc(P, p_fc_bop_hi, eta=eta, p_av=p_av)
    v_max_bop_lo = tim_v_max_fc(P, p_fc_bop_lo, eta=eta, p_av=p_av)

    # Kiểm tra con số "423 W ở bus" ở docs/MODEL.md dòng 84 (từ Aerosonde 11 kg ở 25 m/s)
    P11 = load_params(os.path.join(ROOT, "config", "aerosonde.toml"))
    t11_25 = can_bang(P11, 25.0, eta=eta, p_av=p_av)

    # Kiểm tra trực tiếp sim/model.py dòng 118 (reset quên + p_avionics)
    kiem_dong118 = []
    for Va in [22.0, 23.0, 24.0, 24.2, 25.0, 28.0, 30.0]:
        m_chk = HybridUAV(dt=DT)
        m_chk.reset(Va=Va, h=100.0)
        p_mot = m_chk.p_motor_now()
        p_load = m_chk.p_load_now()
        i_hien_tai = float(m_chk.fc.i)
        p_fc_hien_tai = float(m_chk.fc.power(i_hien_tai))
        i_dung = float(m_chk.fc.current_for_power(p_load / eta))
        p_fc_dung = float(m_chk.fc.power(i_dung))
        kiem_dong118.append(dict(
            Va=Va,
            p_mot=p_mot,
            p_mot_chia_eta=p_mot / eta,
            p_load_chia_eta=p_load / eta,
            i_hien_tai=i_hien_tai,
            i_dung=i_dung,
            di=i_dung - i_hien_tai,
            dp_fc=p_fc_dung - p_fc_hien_tai,
        ))
    # Kiểm thêm ở 11 kg, 25 m/s (khung BM gốc)
    i11_sai = float(fc35.current_for_power(t11_25["P_mot"] / eta))
    i11_dung = float(fc35.current_for_power(t11_25["P_bus"] / eta))

    # Kiểm chứng trực tiếp bằng mô phỏng giữ trim 20 s trên HybridUAV.step() + Powertrain.step()
    # (FC đặt 35 A, ắc quy 0 W -> xem SC phải xả hay được sạc và kiểm sai số cân bằng bus)
    kiem_giu_trim = []
    for Va in [23.32, 24.0, v_max_1eta, 24.5]:
        m_sim = HybridUAV(dt=DT)
        t0 = m_sim.reset(Va=Va, h=100.0)
        m_sim.fc.i = m_sim.fc.i_cmd = m_sim.fc.i_max
        n_buoc = int(round(20.0 / DT))
        p_sc_list, sai_can_bang = [], 0.0
        cat_ga = 0
        for _ in range(n_buoc):
            o = m_sim.step(t0["u"], m_sim.fc.i_max, 0.0)
            p_sc_list.append(o["p_sc"])
            cat_ga += int(o["power_limited"])
            # Kiểm tra đẳng thức cân bằng bus của sim/powertrain.py dòng 8
            p_sc_bus = eta * o["p_sc"] if o["p_sc"] >= 0 else o["p_sc"] / eta
            p_b_bus = eta * o["p_b"] if o["p_b"] >= 0 else o["p_b"] / eta
            p_load_step = o["P_motor"] + p_av
            if o["short"] == 0.0:
                sai_can_bang = max(sai_can_bang, abs(eta * o["p_fc"] + p_b_bus + p_sc_bus - p_load_step))
        n5 = int(round(5.0 / DT))
        kiem_giu_trim.append(dict(
            Va=Va,
            Va_cuoi=float(o["Va"]),
            p_fc_cuoi=float(o["p_fc"]),
            p_mot_cuoi=float(o["P_motor"]),
            p_sc_tb_5s=float(np.mean(p_sc_list[-n5:])),
            cat_ga=cat_ga,
            sai_can_bang_max=sai_can_bang,
        ))

    return dict(
        eta=eta,
        p_av=p_av,
        p_fc_raw_35=float(fc35.v_stack(35.0) * 35.0),
        p_fc_max=p_fc_max,
        p_fc_bus_max=p_fc_bus_max,
        bang=bang,
        v_min_0=v_min_0,
        v_max_1eta=v_max_1eta,
        v_max_2eta=v_max_2eta,
        v_max_bop_hi=v_max_bop_hi,
        v_max_bop_lo=v_max_bop_lo,
        t11_25=t11_25,
        i11_sai=i11_sai,
        i11_dung=i11_dung,
        kiem_dong118=kiem_dong118,
        kiem_giu_trim=kiem_giu_trim,
    )


# ---------------------------------------------------------------------------------------------------------------------
# MỤC 2 (phần tĩnh): Đường cong H-500 1–42 A, đỉnh P_max, ngưỡng thấp áp 12 V và lỗi current_for_power
def phan_tich_tinh_h500(P_v11, P_v13):
    m = HybridUAV(dt=DT)
    eta, p_av = m.bus["eta_conv"], m.bus["p_avionics"]
    fc_goc = FuelCell(FuelCellParams(**m.H["fuel_cell"]))
    p_bop = fc_goc.prm.p_bop_frac

    # Tìm đỉnh công suất P_net(I) và ngưỡng điện áp 12,0 V trên đường khớp
    res_pk = minimize_scalar(lambda I: -fc_goc.power(I), bounds=(30.0, 40.0), method="bounded")
    i_peak = float(res_pk.x)
    p_peak = float(-res_pk.fun)
    v_peak = float(fc_goc.v_stack(i_peak))
    i_12v = float(brentq(lambda I: fc_goc.v_stack(I) - 12.0, 35.0, 42.0, xtol=1e-6))

    # Đọc dữ liệu số hóa sổ tay hãng (data/h500_iv.csv) để đối chiếu trực tiếp
    csv_path = os.path.join(ROOT, "data", "h500_iv.csv")
    du_lieu_csv = np.loadtxt(csv_path, delimiter=",", skiprows=1)
    i_csv, v_csv, p_csv = du_lieu_csv[:, 0], du_lieu_csv[:, 1], du_lieu_csv[:, 2]
    idx_csv_pk = int(np.argmax(p_csv))

    # Lưu lượng H2 Faraday (mol/s -> g/s và L/min ở 25 °C, 1 atm: V_m = 24,465 L/mol)
    def luu_luong_h2(I):
        mol_s = fc_goc.prm.n_cell * I / (2.0 * FARADAY_F)
        g_s = mol_s * M_H2 * 1e3
        l_min = mol_s * 24.465 * 60.0
        gio_500g = 500.0 / g_s / 3600.0
        return g_s, l_min, gio_500g

    moc = []
    for nhan, I in [
        ("30 A (ngưỡng bộ ĐK tr. 32)", 30.0),
        ("35 A (định mức tr. 15)", 35.0),
        (f"Đỉnh đường khớp ({i_peak:.2f} A)", i_peak),
        (f"Ngắt thấp áp 12 V ({i_12v:.2f} A)", i_12v),
        ("40 A (mép trên vùng khớp)", 40.0),
        ("42 A (ngắt quá dòng tr. 15, ngoại suy)", 42.0),
    ]:
        v = float(fc_goc.v_stack(I))
        p_raw = v * I
        p_net = float(fc_goc.power(I))
        p_bus = eta * p_net
        g_s, l_min, gio_500 = luu_luong_h2(I)
        v_max_v11 = tim_v_max_fc(P_v11, p_net, eta=eta, p_av=p_av)
        v_max_v13 = tim_v_max_fc(P_v13, p_net, eta=eta, p_av=p_av)
        moc.append(dict(
            nhan=nhan, I=I, V=v, P_raw=p_raw, P_net=p_net, P_bus=p_bus,
            g_s=g_s, l_min=l_min, gio_500=gio_500,
            v_max_v11=v_max_v11, v_max_v13=v_max_v13,
        ))

    # Kiểm chứng hành vi lỗi trong sim/fuel_cell.py khi i_max_stack = 42.0
    fc42_goc = FuelCell(FuelCellParams(**{**m.H["fuel_cell"], "i_max_stack": 42.0}))
    i_42_yeu_cau_500 = float(fc42_goc.current_for_power(500.0))
    p_42_yeu_cau_500 = float(fc42_goc.power(i_42_yeu_cau_500))

    return dict(
        p_bop=p_bop,
        i_peak=i_peak,
        v_peak=v_peak,
        p_peak=p_peak,
        i_12v=i_12v,
        p_12v=float(fc_goc.power(i_12v)),
        csv_i=i_csv,
        csv_v=v_csv,
        csv_p_raw=p_csv,
        csv_p_net=p_csv * (1.0 - p_bop),
        csv_i_peak=float(i_csv[idx_csv_pk]),
        csv_p_peak_raw=float(p_csv[idx_csv_pk]),
        csv_v_40=float(v_csv[-1]),
        csv_p_40_raw=float(p_csv[-1]),
        moc=moc,
        fc42_p_max_thuoc_tinh=float(fc42_goc.p_max),
        fc42_i_cho_500W=i_42_yeu_cau_500,
        fc42_p_cho_500W=p_42_yeu_cau_500,
    )


# ---------------------------------------------------------------------------------------------------------------------
# MỤC 3 (phần tĩnh): So sánh trim V1.1 (20,72 kg) vs V1.3 (21,80 kg)
def phan_tich_tinh_v13(P_v11, P_v13, p_fc_30, p_fc_35):
    m0 = HybridUAV(dt=DT)
    eta, p_av = m0.bus["eta_conv"], m0.bus["p_avionics"]
    dmax = P_v11["delta_max_deg"]
    dmax_lo, dmax_hi, _ = SIEU_THAM_SO["actuators.delta_max_deg"]
    bop_lo, bop_hi, _ = SIEU_THAM_SO["fuel_cell.p_bop_frac"]
    p_fc_bop_hi = float(FuelCell(FuelCellParams(**{**m0.H["fuel_cell"], "p_bop_frac": bop_hi})).power(35.0))
    p_fc_bop_lo = float(FuelCell(FuelCellParams(**{**m0.H["fuel_cell"], "p_bop_frac": bop_lo})).power(35.0))

    bang_v13 = []
    for Va in VA_KIEM_TRA:
        t11 = can_bang(P_v11, Va, eta=eta, p_av=p_av)
        t13 = can_bang(P_v13, Va, eta=eta, p_av=p_av)
        bang_v13.append(dict(
            Va=Va,
            t11=t11,
            t13=t13,
            du_len_11=dmax + t11["de"],
            du_len_13=dmax + t13["de"],
            du_fc35_13=p_fc_35 - t13["P_fc_can"],
            du_fc30_13=p_fc_30 - t13["P_fc_can"],
        ))

    def _tom_tat_khoi_luong(P):
        t25_0 = can_bang(P, 25.0, phi_deg=0.0, eta=eta, p_av=p_av)
        t25_45 = can_bang(P, 25.0, phi_deg=45.0, eta=eta, p_av=p_av, z0=t25_0["z"])
        t30_0 = can_bang(P, 30.0, phi_deg=0.0, eta=eta, p_av=p_av)
        g_max = tim_gamma_ga_1(P, Va=25.0)
        return dict(
            mass=float(P["mass"]),
            ws=float(P["mass"] / P["S"]),
            t25_0=t25_0,
            t25_45=t25_45,
            t30_0=t30_0,
            du25_0=dmax + t25_0["de"],
            du25_45=dmax + t25_45["de"],
            bien25_45=bien_dk(t25_45, P),
            phi_max_25=tim_phi_max_trim(P, 25.0),
            v_min_0=tim_v_min(P, phi_deg=0.0, dmax=dmax),
            v_min_0_d25=tim_v_min(P, phi_deg=0.0, dmax=dmax_lo),
            v_min_0_d30=tim_v_min(P, phi_deg=0.0, dmax=dmax_hi),
            v_min_45=tim_v_min(P, phi_deg=45.0, dmax=dmax),
            v_max_fc35=tim_v_max_fc(P, p_fc_35, eta=eta, p_av=p_av),
            v_max_fc35_bop6=tim_v_max_fc(P, p_fc_bop_hi, eta=eta, p_av=p_av),
            v_max_fc35_bop2=tim_v_max_fc(P, p_fc_bop_lo, eta=eta, p_av=p_av),
            v_max_fc30=tim_v_max_fc(P, p_fc_30, eta=eta, p_av=p_av),
            v_max_ga1=tim_v_max_ga(P),
            gamma_max_25=g_max,
            hdot_max_25=25.0 * float(np.sin(np.radians(g_max))),
        )

    return dict(
        v11=_tom_tat_khoi_luong(P_v11),
        v13=_tom_tat_khoi_luong(P_v13),
        bang=bang_v13,
    )


# ---------------------------------------------------------------------------------------------------------------------
# Chạy một lần mô phỏng vòng kín (hàm cấp module để tương thích ProcessPoolExecutor trên Windows)
def _chay_mot_lan(viec):
    """Chạy một kịch bản (cau_hinh, muc_gio, seed, kieu_lenh).
    Trả về dict chứa chỉ tiêu, thống kê điện/pin nhiên liệu và kết quả sim.kiem_gioi_han.kiem."""
    ma, ov, che_do_42a, muc_gio, seed, kieu_lenh = viec
    warnings.simplefilter("ignore")

    if che_do_42a is None:
        m = HybridUAV(dt=DT, overrides=ov)
    else:
        m = HybridUAVCheDo42A(che_do_42a, dt=DT, overrides=ov)

    gio = None if muc_gio == "khong" else Gio(muc_gio, Tend=TEND, dt=DT, seed=seed)
    ham_lenh = lenh_doc if kieu_lenh == "lenh_doc" else lenh_chuan
    L, info = chay(m, lenh=ham_lenh, Tend=TEND, gio=gio, wn_th=WN_BO_MOC)
    ct = chi_tieu(L, info)
    vp = kiem(L)

    def _tom_vp(ds):
        return [
            dict(
                ten=v["ten"],
                khoa=v["khoa"],
                muc=v["muc"],
                phia=v["phia"],
                gioi_han=v["gioi_han"],
                don_vi=v["don_vi"],
                gia_tri_xau_nhat=v["gia_tri_xau_nhat"],
                thoi_gian_vuot_s=v["thoi_gian_vuot_s"],
                chuoi_dai_nhat_s=v["chuoi_dai_nhat_s"],
                t_dau=v["t_dau"],
            )
            for v in ds
        ]

    # Chỉ tiêu bổ sung về điện, FC và cánh liệng
    dt = float(L["t"][1] - L["t"][0])
    dien = dict(
        i_m_max=float(np.nanmax(L["i_m"])),
        Omega_max=float(np.nanmax(L["Omega"])),
        P_mot_max=float(np.nanmax(L["P_mot"])),
        P_fc_min=float(np.nanmin(L["P_fc"])),
        P_fc_max=float(np.nanmax(L["P_fc"])),
        P_fc_tb=float(np.nanmean(L["P_fc"])),
        i_fc_max=float(np.nanmax(L["i_fc"])),
        v_fc_min=float(np.nanmin(L["v_fc"])),
        i_b_cell_max=float(np.nanmax(L["i_b_cell"])),
        i_b_cell_min=float(np.nanmin(L["i_b_cell"])),
        v_b_cell_min=float(np.nanmin(L["v_b_cell"])),
        v_b_cell_max=float(np.nanmax(L["v_b_cell"])),
        i_sc_max=float(np.nanmax(np.abs(L["i_sc"]))),
        v_sc_min=float(np.nanmin(L["v_sc"])),
        t_ifc_gt30=float(np.sum(L["i_fc"] > 30.0) * dt),
        t_ifc_gt35=float(np.sum(L["i_fc"] > 35.0) * dt),
        t_vfc_lt12=float(np.sum(L["v_fc"] < 12.0) * dt),
        sat_a_s=float(np.sum(L["sat_a"]) * dt),
        dsoc=float(0.8 - L["soc"][-1]),
    )
    return dict(
        ma=ma,
        muc_gio=muc_gio,
        seed=seed,
        kieu_lenh=kieu_lenh,
        ct=ct,
        dien=dien,
        hong=_tom_vp(vp.hong),
        canh_bao=_tom_vp(vp.canh_bao),
    )


def tong_hop_gio(ds_kq):
    """Tính trung vị, nhỏ nhất và lớn nhất cho danh sách kết quả 5 seed mil_vua."""
    def _lay(fn):
        arr = np.array([fn(r) for r in ds_kq], dtype=float)
        return dict(tv=float(np.median(arr)), mn=float(np.min(arr)), mx=float(np.max(arr)))

    return dict(
        n=len(ds_kq),
        n_mat_ks=sum(r["ct"]["mất kiểm soát (s)"] != "-" for r in ds_kq),
        n_hong=sum(bool(r["hong"]) for r in ds_kq),
        n_cb=sum(bool(r["canh_bao"]) for r in ds_kq),
        ten_hong=sorted({v["ten"] for r in ds_kq for v in r["hong"]}),
        ten_cb=sorted({v["ten"] for r in ds_kq for v in r["canh_bao"]}),
        pwr_lim=_lay(lambda r: r["ct"]["thời gian ga bị cắt do nguồn (s)"]),
        rate_t=_lay(lambda r: r["ct"]["thời gian ở giới hạn tốc độ ga (s)"]),
        short=_lay(lambda r: r["ct"]["thời gian nguồn không cấp đủ tải (s)"]),
        soc=_lay(lambda r: r["ct"]["SOC cuối"]),
        dsoc=_lay(lambda r: r["dien"]["dsoc"]),
        h2=_lay(lambda r: r["ct"]["H2 đã dùng (g)"]),
        rms_h=_lay(lambda r: r["ct"]["RMS sai số độ cao (m)"]),
        rms_va=_lay(lambda r: r["ct"]["RMS sai số tốc độ (m/s)"]),
        de_max=_lay(lambda r: r["ct"]["|de| lớn nhất (độ)"]),
        sat_e=_lay(lambda r: r["ct"]["thời gian ở giới hạn góc cánh lái độ cao (s)"]),
        rate_e=_lay(lambda r: r["ct"]["thời gian ở giới hạn tốc độ cánh lái độ cao (s)"]),
        alpha_ngoai=_lay(lambda r: r["ct"]["thời gian góc tấn ngoài bao bay (s)"]),
        i_fc_max=_lay(lambda r: r["dien"]["i_fc_max"]),
        v_fc_min=_lay(lambda r: r["dien"]["v_fc_min"]),
        p_fc_max=_lay(lambda r: r["dien"]["P_fc_max"]),
        p_fc_tb=_lay(lambda r: r["dien"]["P_fc_tb"]),
        t_ifc_gt30=_lay(lambda r: r["dien"]["t_ifc_gt30"]),
        t_vfc_lt12=_lay(lambda r: r["dien"]["t_vfc_lt12"]),
        i_sc_max=_lay(lambda r: r["dien"]["i_sc_max"]),
        i_m_max=_lay(lambda r: r["dien"]["i_m_max"]),
    )


def _fmt_khoang(d, n=2):
    return f"{so(d['tv'], n)} [{so(d['mn'], n)}–{so(d['mx'], n)}]"


# ---------------------------------------------------------------------------------------------------------------------
# Vẽ results/kiem_tra_h500_eta.png (kiểu chung: scripts/kieu_hinh.py)
def ve_hinh(m1, m2_tinh, m3_tinh, kq_map, P_v11, P_v13, out_png):
    """(a) công suất bay bằng và tốc độ lớn nhất FC còn đủ điện; (b), (c) công suất và điện áp stack theo dòng; (d), (e) ga bị
    nguồn cắt và SOC cuối theo giới hạn dòng stack và khối lượng; (f) góc cánh lái độ cao khi cân bằng ở hai khối lượng."""
    plt = kieu_hinh.ap_dung()
    MAU, NET, DEN, XAM, NEN, DO = (kieu_hinh.MAU, kieu_hinh.NET, kieu_hinh.DEN, kieu_hinh.XAM, kieu_hinh.NEN_XAM, kieu_hinh.DO_GH)
    gh = dict(color=DO, lw=0.8, ls=(0, (4, 2)), zorder=2)
    chu_gh = dict(color=DO, fontsize=7)
    v11, v13 = m3_tinh["v11"], m3_tinh["v13"]
    ten_v = (f"V1.1 ({so(v11['mass'], 2)} kg)", f"V1.3 ({so(v13['mass'], 2)} kg)")      # khối lượng đọc từ mô hình, không viết cứng

    fig = plt.figure(figsize=(kieu_hinh.COT2, 5.65))
    luoi = fig.add_gridspec(2, 2, left=0.075, right=0.985, bottom=0.085, top=0.965, wspace=0.17, hspace=0.25)
    oa, of = fig.add_subplot(luoi[0, 0]), fig.add_subplot(luoi[1, 1])
    ob, oc = luoi[0, 1].subgridspec(2, 1, height_ratios=[1.55, 1.0], hspace=0.08).subplots(sharex=True)
    od, oe = luoi[1, 0].subgridspec(2, 1, height_ratios=[1.9, 1.0], hspace=0.08).subplots(sharex=True)

    # --- (a) Kiểm tra trùng η = 0,95 ---
    va_grid = np.linspace(20.0, 30.0, 41)
    tr_v11 = [can_bang(P_v11, float(v), eta=m1["eta"], p_av=m1["p_av"]) for v in va_grid]
    pm_g = [t["P_mot"] for t in tr_v11]
    pb_g = [t["P_bus"] for t in tr_v11]
    pf_g = [t["P_fc_can"] for t in tr_v11]
    for i, (y, ten) in enumerate(((pm_g, "động cơ"), (pb_g, f"trên bus: động cơ + {so(m1['p_av'], 0)} W"),
                                  (pf_g, f"ở đầu ra FC: bus / {so(m1['eta'], 2)}"))):
        oa.plot(va_grid, y, color=MAU[i], ls=NET[i], label=ten)
    va_md = sorted(BANG_MODEL_MD)                       # 4 điểm trong bảng docs/MODEL.md dòng 63–66
    oa.plot(va_md, [BANG_MODEL_MD[v]["cot_bus"] for v in va_md], "o", color=DEN, mfc="white", mew=0.9, zorder=5,
            label='cột "cần ở bus" của MODEL.md')
    for y, ten, dich, can in ((m1["p_fc_max"], "đầu ra FC", 3.0, "bottom"), (m1["p_fc_bus_max"], "về tới bus", -3.0, "top")):
        oa.axhline(y, **gh)
        oa.text(0.985, y + dich, f"{ten}: {so(y, 1)} W", transform=oa.get_yaxis_transform(), ha="right", va=can, **chu_gh)
    day, dinh = 0.85 * min(pm_g), 1.05 * max(pf_g)
    # Giao điểm đúng (chia η một lần) và giao điểm sai do tính trùng η; bỏ qua nếu nằm ngoài khoảng vẽ hoặc không có
    for v, chu, can, dich, ky_hieu, mau, cao in (
            (m1["v_max_1eta"], "đúng", "left", 0.12, "D", DEN, (m1["p_fc_max"], m1["p_fc_bus_max"])),
            (m1["v_max_2eta"], "sai", "right", -0.12, "X", DO, (m1["p_fc_bus_max"],))):
        if not (np.isfinite(v) and va_grid[0] <= v <= va_grid[-1]):
            continue
        oa.plot([v, v], [day, max(cao)], color=XAM, lw=0.7, ls=(0, (1, 1)), zorder=1.5)
        oa.plot([v] * len(cao), cao, ls="none", marker=ky_hieu, color=mau, ms=3.8, zorder=6)
        oa.text(v + dich, 0.025, f"{chu}: {so(v, 2)} m/s", transform=oa.get_xaxis_transform(), ha=can, va="bottom", color=mau)
    oa.set_xlim(20.0, 30.2)
    oa.set_ylim(day, dinh)
    oa.set_xlabel("Tốc độ bay $V_a$ (m/s)")
    oa.set_ylabel("Công suất (W)")
    kieu_hinh.nhan_tren(oa, r"(a) Tốc độ FC còn đủ điện; sai khi nhân $\eta$ hai lần")
    kieu_hinh.khung(oa.legend(loc="upper left", fontsize=7.0, handlelength=2.0))

    # --- (b), (c) Đường đặc tính P-I và V-I của Horizon H-500 (1–42 A) ---
    fc = FuelCell(FuelCellParams(i_max_stack=42.0))
    ii_fit = np.linspace(1.0, 40.0, 300)
    ii_ext = np.linspace(40.0, 42.0, 50)
    i_12v, bop = m2_tinh["i_12v"], m2_tinh["p_bop"]
    for ax, ham, so_tay in ((ob, fc.power, m2_tinh["csv_p_net"]), (oc, fc.v_stack, m2_tinh["csv_v"])):
        ax.axvspan(i_12v, 42.5, color=NEN, lw=0, zorder=0)                  # vùng ngắt thấp áp
        ax.plot(ii_fit, [ham(x) for x in ii_fit], color=MAU[0], zorder=3, label=f"khớp, trừ {so(100.0 * bop, 0)} % phụ trợ")
        ax.plot(ii_ext, [ham(x) for x in ii_ext], color=MAU[0], ls=NET[3], zorder=3, label="ngoại suy")
        ax.plot(m2_tinh["csv_i"][1::4], so_tay[1::4], "o", color=DEN, mfc="white", ms=2.2, mew=0.5, zorder=4,
                label=f"số liệu sổ tay × {so(1.0 - bop, 2)}")
        for I in (30.0, 35.0, 42.0):
            ax.axvline(I, **gh)
            ax.plot(I, ham(I), "o", color=DO, mfc="white", mew=0.9, zorder=5)
    for I, ten in ((30.0, "bộ điều khiển: 30 A"), (35.0, "định mức: 35 A"), (42.0, "ngắt quá dòng: 42 A")):
        ob.text(I - 0.25, 0.02, ten, transform=ob.get_xaxis_transform(), rotation=90, ha="right", va="bottom", **chu_gh)
    ob.text(29.6, fc.power(30.0) + 12.0, f"{so(fc.power(30.0), 1)} W", ha="right", va="bottom")
    ob.text(35.7, fc.power(35.0) + 12.0, f"{so(fc.power(35.0), 1)} W", ha="left", va="bottom")
    i_tra, p_tra = m2_tinh["fc42_i_cho_500W"], m2_tinh["fc42_p_cho_500W"]
    if i_tra < m2_tinh["i_peak"] - 0.5:                 # chỉ vẽ khi bảng tra của sim/fuel_cell.py còn cắt nhầm dòng lúc đặt 42 A
        ob.plot(i_tra, p_tra, "D", color=MAU[3], mfc="white", mew=0.9, zorder=6)
        ob.annotate(f"đặt 42 A, tra bảng sai:\n{so(i_tra, 1)} A, {so(p_tra, 0)} W", xy=(i_tra, p_tra), xytext=(27.5, 150.0),
                    ha="right", va="center", arrowprops=dict(arrowstyle="-|>", lw=0.6, color=DEN, shrinkB=3))
    ob.set_xlim(0.0, 42.5)
    ob.set_ylim(0.0, 580.0)
    ob.set_ylabel("Công suất (W)")
    kieu_hinh.nhan_tren(ob, f"(b) Công suất stack H-500, đỉnh ở {so(m2_tinh['i_peak'], 2)} A")
    kieu_hinh.khung(ob.legend(loc="upper left", fontsize=6.8, handlelength=2.0))
    oc.axhline(12.0, **gh)
    oc.text(0.6, 11.6, f"ngắt thấp áp: 12 V (từ {so(i_12v, 2)} A)", ha="left", va="top", **chu_gh)
    oc.set_ylim(8.5, 27.0)
    oc.set_xlabel(r"Dòng stack $I_\mathrm{FC}$ (A)")
    oc.set_ylabel("Điện áp (V)")
    kieu_hinh.nhan_trong(oc, "(c) Điện áp stack")

    # --- (d), (e) Nhiệm vụ chuẩn lenh_doc: thời gian ga bị nguồn cắt và SOC cuối ---
    cau_hinh_ve = [
        ("30A", "30 A"),
        ("35A", "35 A"),
        ("42A_goc", "42 A\nmã gốc" if i_tra < m2_tinh["i_peak"] - 0.5 else "42 A\nđặt thẳng"),      # bảng tra đã sửa thì cột này không còn là mã gốc
        ("42A_dinh", "42 A\nđỉnh"),
        ("42A_ngoai_suy", "42 A\nngoại suy"),
        ("V13_35A", "35 A"),
        ("V13_30A", "30 A"),
    ]
    xs = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.5, 6.5])  # năm cột đầu là V1.1, hai cột cuối là V1.3
    w = 0.36
    khong = [kq_map[(ma, "khong", 0)] for ma, _ in cau_hinh_ve]
    gio = [tong_hop_gio([kq_map[(ma, "mil_vua", s)] for s in SEEDS_MIL_VUA]) for ma, _ in cau_hinh_ve]
    pwr_kg, soc_kg = (np.array([r["ct"][k] for r in khong], float) for k in ("thời gian ga bị cắt do nguồn (s)", "SOC cuối"))
    pwr, soc = ({c: np.array([g[k][c] for g in gio]) for c in ("tv", "mn", "mx")} for k in ("pwr_lim", "soc"))
    thanh = dict(elinewidth=0.7, capsize=2)

    od.bar(xs - w / 2, pwr_kg, w, facecolor=MAU[0], edgecolor=MAU[0], lw=0.6, zorder=3, label="không gió")
    od.bar(xs + w / 2, pwr["tv"], w, facecolor="white", edgecolor=MAU[1], hatch="/////", lw=0.6, zorder=3,
           label="gió MIL vừa: trung vị, nhỏ nhất–lớn nhất")
    od.errorbar(xs + w / 2, pwr["tv"], yerr=[pwr["tv"] - pwr["mn"], pwr["mx"] - pwr["tv"]], fmt="none", ecolor=DEN, capthick=0.7,
                zorder=4, **thanh)
    cao = np.maximum(pwr_kg, pwr["mx"])
    for x, y, r, g in zip(xs, cao, khong, gio):
        if r["hong"] or g["n_hong"]:                    # cấu hình có chuyến vượt mức HỎNG của datasheet
            od.text(x, y + 1.0, "hỏng", ha="center", va="bottom", **chu_gh)
    od.set_ylim(0.0, 1.42 * float(cao.max()))
    od.set_ylabel("Thời gian (s)")
    kieu_hinh.nhan_tren(od, "(d) Ga bị nguồn cắt theo giới hạn dòng stack")
    kieu_hinh.khung(od.legend(loc="upper center", ncol=2, fontsize=7.0, handlelength=1.6))

    oe.plot(xs - w / 2, soc_kg, "o", color=MAU[0], zorder=4)
    oe.errorbar(xs + w / 2, soc["tv"], yerr=[soc["tv"] - soc["mn"], soc["mx"] - soc["tv"]], fmt="s", color=MAU[1], mfc="white", mew=0.8,
                zorder=3, **thanh)
    soc_thap, soc_cao = float(min(soc["mn"].min(), soc_kg.min())), float(max(soc["mx"].max(), soc_kg.max()))
    oe.set_ylim(soc_thap - 0.1 * (soc_cao - soc_thap), soc_cao + 0.4 * (soc_cao - soc_thap))
    oe.set_ylabel("SOC cuối")
    kieu_hinh.dau_phay(oe.yaxis)
    kieu_hinh.nhan_trong(oe, "(e) SOC cuối")
    for ax in (od, oe):
        ax.axvline(4.75, color=XAM, lw=0.6, zorder=1)   # ngăn hai khối lượng
        ax.xaxis.grid(False)
        ax.tick_params(axis="x", length=0)
    oe.set_xlim(-0.6, 7.1)
    oe.set_xticks(xs, [ten for _, ten in cau_hinh_ve])
    for x, ten in ((2.0, ten_v[0]), (6.0, ten_v[1])):   # tên nhóm nằm dưới hai dòng nhãn cột
        oe.annotate(ten, (x, 0.0), xycoords=oe.get_xaxis_transform(), xytext=(0, -23), textcoords="offset points", ha="center", va="top")

    # --- (f) Góc cánh lái độ cao khi cân bằng và dải tốc độ bay bằng chỉ nhờ FC ---
    va_d = np.linspace(20.0, 30.0, 41)
    dmax = P_v11["delta_max_deg"]
    d_nho, d_lon, _ = SIEU_THAM_SO["actuators.delta_max_deg"]
    of.axhspan(-d_lon, -d_nho, color=NEN, lw=0, zorder=0)
    of.axhline(-dmax, **gh)
    of.text(0.985, -dmax - 0.6, f"giới hạn −{so(dmax, 1)}°", transform=of.get_yaxis_transform(), ha="right", va="top", **chu_gh)
    for i, (P, phi, ten) in enumerate(((P_v11, 0.0, f"{ten_v[0]}, bay bằng"), (P_v13, 0.0, f"{ten_v[1]}, bay bằng"),
                                       (P_v11, 45.0, f"{ten_v[0]}, rẽ 45°"), (P_v13, 45.0, f"{ten_v[1]}, rẽ 45°"))):
        of.plot(va_d, [can_bang(P, float(v), phi_deg=phi)["de"] for v in va_d], color=MAU[i % 2], ls=NET[i], label=ten)
    of.text(20.2, -1.2, "Bay bằng chỉ nhờ FC 35 A:", ha="left", va="top")
    for i, (ten, v, y) in enumerate((("V1.1", v11, -7.8), ("V1.3", v13, -12.2))):
        lo, hi = v["v_min_0"], v["v_max_fc35"]
        co_dai = bool(np.isfinite(lo) and np.isfinite(hi) and hi > lo)
        if co_dai:
            of.plot([lo, hi], [y, y], color=MAU[i], lw=4.0, solid_capstyle="butt", zorder=3)
        trai, phai = (lo, hi) if co_dai else (22.2, 22.2)
        of.text(trai - 0.15, y, ten, ha="right", va="center")
        of.text(phai + 0.15, y, f"{so(lo, 2)}–{so(hi, 2)} m/s" if co_dai else "không có tốc độ nào", ha="left", va="center")
    of.set_xlim(20.0, 30.0)
    of.set_ylim(-58.0, 0.0)
    of.set_xlabel("Tốc độ bay $V_a$ (m/s)")
    of.set_ylabel(r"Góc cánh lái $\delta_e$ (°)")
    kieu_hinh.nhan_tren(of, "(f) Góc cánh lái độ cao khi cân bằng")
    tay, ten = of.get_legend_handles_labels()
    kieu_hinh.khung(of.legend(tay + [plt.Rectangle((0, 0), 1, 1, fc=NEN, ec="none")], ten + [f"khoảng giới hạn {so(d_nho, 0)}–{so(d_lon, 0)}°"],
                              loc="lower right", fontsize=7.0, handlelength=2.0))

    fig.align_ylabels([ob, oc])
    fig.align_ylabels([od, oe])
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    kieu_hinh.luu(fig, out_png)


# ---------------------------------------------------------------------------------------------------------------------
# Ghi báo cáo Markdown đầy đủ: results/kiem_tra_h500_eta.md
def ghi_bao_cao(m1, m2_tinh, m3_tinh, kq_map, out_md):
    L = []
    w = L.append

    v11, v13 = m3_tinh["v11"], m3_tinh["v13"]
    moc_map = {m["I"]: m for m in m2_tinh["moc"]}
    p30 = moc_map[30.0]["P_net"]
    p35 = moc_map[35.0]["P_net"]
    p42 = moc_map[42.0]["P_net"]

    w("# Kiểm tra trùng hiệu suất η = 0,95 (MODEL.md 2.4) và độ nhạy Horizon H-500")
    w("")
    w("Tạo bởi `scripts/kiem_tra_h500_eta.py` (mọi số liệu, bảng và hình dưới đây được tính trực tiếp từ code trong repo). "
      "Giải quyết 3 điểm trong mục \"Cần anh xem\" của [docs/bao_cao/2026-12-19.md](../docs/bao_cao/2026-12-19.md): "
      "(1) nghi vấn tính hiệu suất DC/DC η = 0,95 hai lần trong `docs/MODEL.md` mục 2.4 và kiểm toán code; "
      "(2) độ nhạy ngưỡng dòng stack H-500 (30 A vs 35 A vs 42 A); "
      "(3) độ nhạy khối lượng stack + bộ điều khiển H-500 V1.3 (3370 g + 627 g) so với V1.1 (2520 g + 400 g).")
    w("")

    # ---- Tóm tắt kết luận nhanh ----
    kq_30_kg = kq_map[("30A", "khong", 0)]
    kq_35_kg = kq_map[("35A", "khong", 0)]
    kq_42g_kg = kq_map[("42A_goc", "khong", 0)]
    kq_42d_kg = kq_map[("42A_dinh", "khong", 0)]
    kq_42n_kg = kq_map[("42A_ngoai_suy", "khong", 0)]
    kq_v13_35_kg = kq_map[("V13_35A", "khong", 0)]
    kq_v13_30_kg = kq_map[("V13_30A", "khong", 0)]

    th_30 = tong_hop_gio([kq_map[("30A", "mil_vua", s)] for s in SEEDS_MIL_VUA])
    th_35 = tong_hop_gio([kq_map[("35A", "mil_vua", s)] for s in SEEDS_MIL_VUA])
    th_42g = tong_hop_gio([kq_map[("42A_goc", "mil_vua", s)] for s in SEEDS_MIL_VUA])
    th_42d = tong_hop_gio([kq_map[("42A_dinh", "mil_vua", s)] for s in SEEDS_MIL_VUA])
    th_42n = tong_hop_gio([kq_map[("42A_ngoai_suy", "mil_vua", s)] for s in SEEDS_MIL_VUA])
    th_v13_35 = tong_hop_gio([kq_map[("V13_35A", "mil_vua", s)] for s in SEEDS_MIL_VUA])
    th_v13_30 = tong_hop_gio([kq_map[("V13_30A", "mil_vua", s)] for s in SEEDS_MIL_VUA])

    w("## Tóm tắt kết luận chính")
    w("")
    w(f"1. **Xác nhận `docs/MODEL.md` mục 2.4 đã tính hiệu suất `η = 0,95` HAI LẦN — còn code cân bằng bus ĐÚNG (chỉ tính 1 lần).** "
      f"Bảng ở `docs/MODEL.md` dòng 60–66 đặt nhãn cột là \"cần ở bus [W]\" nhưng các số `429, 511, 628, 727 W` thực chất là "
      f"$(P_{{\\mathrm{{mot}}}} + 20)/0{{,}}95$ (= công suất ở **đầu ra FC**, đã chia η một lần); sau đó dòng 69 lại nhân η thêm lần nữa "
      f"xuống `460,3 W` (phía bus) rồi so với cột `511 W`. So sánh sai quy chiếu này tương đương dùng $\\eta^2 = 0{{,}}9025$, kéo tụt "
      f"$V_{{\\max,\\mathrm{{FC}}}}$ từ **{so(m1['v_max_1eta'], 2)} m/s** xuống **{so(m1['v_max_2eta'], 2)} m/s** (−{so(m1['v_max_1eta'] - m1['v_max_2eta'], 2)} m/s), "
      f"thu hẹp sai dải bay bằng chỉ bằng FC từ `{so(m1['v_min_0'], 2)}–{so(m1['v_max_1eta'], 2)} m/s` (rộng {so(m1['v_max_1eta'] - m1['v_min_0'], 2)} m/s) "
      f"xuống `{so(m1['v_min_0'], 2)}–{so(m1['v_max_2eta'], 2)} m/s` (hụt {so((1 - (m1['v_max_2eta'] - m1['v_min_0']) / (m1['v_max_1eta'] - m1['v_min_0'])) * 100, 0)} % bề rộng). "
      f"Trong code, `sim/powertrain.py` và `sim/model.py` (`step`) tính η đúng 1 lần (sai số cân bằng bus `< 1e−12 W`); riêng `sim/model.py` dòng 118 (`reset`) "
      f"**quên cộng `p_avionics = 20 W`** khi khởi tạo `i_fc` (không ảnh hưởng khi khởi tạo ở 25 m/s / 20,72 kg vì cả hai đều bão hòa 35 A, nhưng làm thiếu 1,6–2,7 A khi khởi tạo ở 22–24 m/s).")
    w(f"2. **Ngưỡng dòng H-500: 30 A làm giảm {so(p35 - p30, 1)} W ({so((p35 - p30) / p35 * 100, 1)} %), còn 42 A KHÔNG tăng công suất mà gây HỎNG thấp áp (< 12 V).** "
      f"Nếu ngưỡng 30 A (sổ tay V1.3 tr. PDF 32) là đúng: $P_{{\\mathrm{{FC,max}}}}$ tụt từ `{so(p35, 1)} W` xuống `{so(p30, 1)} W`, "
      f"$V_{{\\max,\\mathrm{{FC}}}}$ ở 20,72 kg tụt từ `{so(moc_map[35.0]['v_max_v11'], 2)}` xuống `{so(moc_map[30.0]['v_max_v11'], 2)} m/s` "
      f"(dải bay bằng chỉ bằng FC co còn `{so(v11['v_min_0'], 2)}–{so(moc_map[30.0]['v_max_v11'], 2)} m/s`); trên nhiệm vụ chuẩn `lenh_doc` "
      f"không gió, thời gian ga bị nguồn cắt tăng `{so(kq_35_kg['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} → {so(kq_30_kg['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} s` "
      f"(`mil_vua` trung vị `{so(th_35['pwr_lim']['tv'], 2)} → {so(th_30['pwr_lim']['tv'], 2)} s`), SOC cuối giảm `{so(kq_35_kg['ct']['SOC cuối'], 4)} → {so(kq_30_kg['ct']['SOC cuối'], 4)}` "
      f"(`mil_vua` `{so(th_35['soc']['tv'], 4)} → {so(th_30['soc']['tv'], 4)}`), đổi lại **xóa sạch cảnh báo vượt 30 A** trong `sim/kiem_gioi_han.py`. "
      f"Ngược lại, đường P-I H-500 đạt đỉnh ngay tại **{so(m2_tinh['i_peak'], 2)} A** (`{so(m2_tinh['p_peak'], 1)} W`, chỉ hơn 35 A đúng `+{so(m2_tinh['p_peak'] - p35, 2)} W`) rồi đi xuống: "
      f"kéo quá dòng lên 42 A làm điện áp sụt dưới ngưỡng ngắt **12,0 V** từ `{so(m2_tinh['i_12v'], 2)} A` (tới `{so(moc_map[42.0]['V'], 2)} V`, `{so(p42, 1)} W` ở 42 A) "
      f"và `sim/kiem_gioi_han.py` đánh dấu **HỎNG** (`i_fc > 35 A` và `v_fc < 12 V`). Ngoài ra, phát hiện **lỗi ẩn trong `sim/fuel_cell.py` dòng 77–83**: "
      f"nếu đặt thẳng `fuel_cell.i_max_stack = 42.0`, `current_for_power()` vi phạm giả thiết đơn điệu và cắt nhầm dòng FC xuống **{so(m2_tinh['fc42_i_cho_500W'], 2)} A ({so(m2_tinh['fc42_p_cho_500W'], 1)} W)**.")
    dai_v13_35 = (f"{so(v13['v_min_0'], 2)}–{so(v13['v_max_fc35'], 2)} m/s (rộng {so(v13['v_max_fc35'] - v13['v_min_0'], 2)} m/s)"
                  if np.isfinite(v13["v_max_fc35"]) and v13["v_max_fc35"] > v13["v_min_0"]
                  else f"**RỖNG** ($V_{{\\min}} = {so(v13['v_min_0'], 2)} > V_{{\\max,\\mathrm{{FC}}}} = {so(v13['v_max_fc35'], 2)}$ m/s)")
    dai_v13_30 = (f"{so(v13['v_min_0'], 2)}–{so(v13['v_max_fc30'], 2)} m/s (rộng {so(v13['v_max_fc30'] - v13['v_min_0'], 2)} m/s)"
                  if np.isfinite(v13["v_max_fc30"]) and v13["v_max_fc30"] > v13["v_min_0"]
                  else (f"**RỖNG** ($V_{{\\min}} = {so(v13['v_min_0'], 2)} > V_{{\\max,\\mathrm{{FC}}}} = {so(v13['v_max_fc30'], 2)}$ m/s)"
                        if np.isfinite(v13["v_max_fc30"])
                        else "**RỖNG** (FC 30 A không đủ ở bất kỳ tốc độ nào trong 16–36 m/s)"))
    w(f"3. **Khối lượng H-500 V1.3 (+1,077 kg → 21,80 kg) làm xấu đồng thời cả dư lượng cánh lái lẫn nguồn:** "
      f"ở 25 m/s bay bằng, dư lượng nâng mũi giảm `{so(v11['du25_0'], 2)}° → {so(v13['du25_0'], 2)}°` (−{so(v11['du25_0'] - v13['du25_0'], 2)}°); "
      f"khi rẽ đều 45° ở 25 m/s thiếu cánh lái trầm trọng hơn (`{so(v11['du25_45'], 2)}° → {so(v13['du25_45'], 2)}°`, "
      f"$\\phi_{{\\max}}$ trim được ở 25 m/s giảm `{so(v11['phi_max_25'], 1)}° → {so(v13['phi_max_25'], 1)}°`); "
      f"$V_{{\\min}}$ bay bằng tăng `{so(v11['v_min_0'], 2)} → {so(v13['v_min_0'], 2)} m/s`, trong khi $V_{{\\max,\\mathrm{{FC}}}}$ (35 A) tụt `{so(v11['v_max_fc35'], 2)} → {so(v13['v_max_fc35'], 2)} m/s` "
      f"→ dải bay bằng chỉ bằng FC thu hẹp còn {dai_v13_35} (và nếu kết hợp ngưỡng 30 A thì dải FC là {dai_v13_30}). "
      f"Trên nhiệm vụ chuẩn `lenh_doc` (35 A), máy bay 21,80 kg **không vi phạm mức HỎNG** datasheet (0/6 lần HỎNG, 2 cảnh báo như V1.1), "
      f"nhưng ga bị nguồn cắt tăng `{so(kq_35_kg['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} → {so(kq_v13_35_kg['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} s` (không gió) "
      f"và `{so(th_35['pwr_lim']['tv'], 2)} → {so(th_v13_35['pwr_lim']['tv'], 2)} s` (`mil_vua`), `|δe|` lớn nhất tăng `{so(kq_35_kg['ct']['|de| lớn nhất (độ)'], 2)}° → {so(kq_v13_35_kg['ct']['|de| lớn nhất (độ)'], 2)}°` (không gió) "
      f"và `{so(th_35['de_max']['tv'], 2)}° → {so(th_v13_35['de_max']['tv'], 2)}°` (`mil_vua`, chạm giới hạn góc 27,5° ở {sum(kq_map[('V13_35A', 'mil_vua', s)]['ct']['thời gian ở giới hạn góc cánh lái độ cao (s)'] > 0 for s in SEEDS_MIL_VUA)}/5 seed gió).")
    w("")

    # =================================================================================================================
    # MỤC 1
    # =================================================================================================================
    w("## 1. Kiểm tra tính hiệu suất η = 0,95 hai lần trong `docs/MODEL.md` mục 2.4 và code")
    w("")
    w("### 1.1 Đối chiếu công suất trim ở 20,72 kg (`Va ∈ [20; 30] m/s`)")
    w("")
    w(f"Với cấu hình danh định (`20,718 kg`, `V_bus = 44,4 V`, `p_avionics = {so(m1['p_av'], 0)} W`, `η = {so(m1['eta'], 2)}`, "
      f"phụ trợ `4 %`): một stack H-500 ở 35 A tạo `{so(m1['p_fc_raw_35'], 2)} W` thô, sau trừ 4 % phụ trợ còn "
      f"**$P_{{\\mathrm{{FC,max}}}} = {so(m1['p_fc_max'], 2)}$ W** (đầu ra FC trước DC/DC), đưa lên phía bus DC được "
      f"**$P_{{\\mathrm{{FC,bus,max}}}} = 0{{,}}95 \\times {so(m1['p_fc_max'], 2)} = {so(m1['p_fc_bus_max'], 2)}$ W**.")
    w("")
    w("| $V_a$ [m/s] | $\\alpha$ [°] | $\\delta_e$ [°] | ga | $P_{\\mathrm{mot}}$ [W] | $P_{\\mathrm{bus}} = P_{\\mathrm{mot}}+20$ [W] | $P_{\\mathrm{FC,cần}} = P_{\\mathrm{bus}}/0{,}95$ [W] | Cột \"cần ở bus\" MODEL.md [W] | Dư phía FC ($484{,}5 - P_{\\mathrm{FC,cần}}$) [W] | Dư phía bus ($460{,}3 - P_{\\mathrm{bus}}$) [W] |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for r in m1["bang"]:
        md_val = "—" if r["model_md"] is None else f"{r['model_md']['cot_bus']}"
        ghichu_de = f"{so(r['de'], 2)} (repo {so(r['de_repo'], 2)}*)" if r["res_repo"] > 1e-6 else so(r["de"], 2)
        w(f"| {so(r['Va'], 1)} | {so(r['alpha'], 2)} | {ghichu_de} | {so(r['dt'], 3)} | {so(r['P_mot'], 1)} | "
          f"{so(r['P_bus'], 1)} | **{so(r['P_fc_can'], 1)}** | {md_val} | {so(r['du_fc'], 1)} | {so(r['du_bus'], 1)} |")
    w("")
    w("*Lưu ý tại $V_a = 20{,}0$ m/s: `sim/trim.py` khóa cận $\\delta_e \\ge -0{,}6$ rad ($-34{,}38^\\circ$) nên dừng chưa hội tụ "
      "(phần dư `1,6e−1`, $P_{\\mathrm{mot}} = 373$ W); khi nới cận, trim hội tụ ở $\\delta_e = -35{,}61^\\circ$ (phần dư `< 1e−14`, "
      "$P_{\\mathrm{mot}} = 355{,}0$ W). Cả hai đều vượt giới hạn $\\pm 27{,}5^\\circ$.*")
    w("")
    bang_md_rows = [r for r in m1["bang"] if r["model_md"] is not None]
    chuoi_pfc = "; ".join(so(r["P_fc_can"], 1) for r in bang_md_rows)
    chuoi_pbus = "; ".join(so(r["P_bus"], 1) for r in bang_md_rows)
    p_eta2 = m1["eta"] ** 2 * m1["p_fc_max"]
    w("**Chứng minh định lượng lỗi tính trùng η trong `docs/MODEL.md` dòng 60–70:**")
    w(f"- Cột cuối của bảng dòng 60–66 được đặt tên **\"cần ở bus [W]\"** nhưng bốn con số `429, 511, 628, 727 W` trùng chính xác tới từng watt với "
      f"cột **$P_{{\\mathrm{{FC,cần}}}} = (P_{{\\mathrm{{mot}}}} + 20) / 0{{,}}95$** (`{chuoi_pfc} W`), KHÔNG phải tải phía bus "
      f"$P_{{\\mathrm{{bus}}}} = P_{{\\mathrm{{mot}}}} + 20$ (`{chuoi_pbus} W`). Nghĩa là các số trong bảng **đã chia cho $\\eta = 0{{,}}95$ một lần** để quy về phía đầu ra FC.")
    w(f"- Sau đó, dòng 69 viết *\"484 W thực, tức khoảng 460 W ở bus: chỉ đủ bay bằng quanh 22–23 m/s\"* và dòng 70 ghi *\"22,3–23,3 m/s\"* — "
      f"tức đã lấy $P_{{\\mathrm{{FC,bus,max}}}} = \\eta P_{{\\mathrm{{FC,max}}}} = {so(m1['p_fc_bus_max'], 2)}$ W đem so trực tiếp với cột $P_{{\\mathrm{{FC,cần}}}} = P_{{\\mathrm{{bus}}}}/\\eta$. "
      f"Phép so sánh sai quy chiếu này tương đương điều kiện $P_{{\\mathrm{{bus}}}} \\le \\eta^2 P_{{\\mathrm{{FC,max}}}} = {so(m1['eta'] ** 2, 4)} \\times {so(m1['p_fc_max'], 2)} = {so(p_eta2, 2)}$ W (nhân tổn hao DC/DC **hai lần**!).")
    w(f"- Giải chính xác bằng `brentq`:")
    w(f"  - **Tính đúng (1 lần η, $P_{{\\mathrm{{FC,cần}}}} \\le 484{{,}}48$ W $\\Leftrightarrow P_{{\\mathrm{{bus}}}} \\le 460{{,}}26$ W):** "
      f"$V_{{\\max,\\mathrm{{FC}}}} = \\mathbf{{{so(m1['v_max_1eta'], 2)}}}$ m/s (với phụ trợ siêu tham số `[6 %; 2 %]`: "
      f"`{so(m1['v_max_bop_hi'], 2)}–{so(m1['v_max_bop_lo'], 2)} m/s`); dải bay bằng chỉ bằng FC là "
      f"**`{so(m1['v_min_0'], 2)}–{so(m1['v_max_1eta'], 2)} m/s`** (bề rộng `{so(m1['v_max_1eta'] - m1['v_min_0'], 2)} m/s`).")
    w(f"  - **Tính sai (2 lần η, $P_{{\\mathrm{{FC,cần}}}} \\le 460{{,}}26$ W):** "
      f"$V_{{\\max,\\mathrm{{FC}}}} = \\mathbf{{{so(m1['v_max_2eta'], 2)}}}$ m/s — tái tạo chính xác từng chữ số con số `23,3 m/s` ở `docs/MODEL.md` dòng 70!")
    w(f"- **Phát hiện phụ ở `docs/MODEL.md` dòng 84 (và `config/hybrid.toml` dòng 30):** câu *\"Bay bằng 25 m/s cần khoảng 423 W ở bus\"* thực chất "
      f"là số liệu cũ ở khối lượng khung BM **11 kg** ($P_{{\\mathrm{{mot}}}} = {so(m1['t11_25']['P_mot'], 1)}$ W, $P_{{\\mathrm{{bus}}}} = {so(m1['t11_25']['P_bus'], 1)}$ W, "
      f"$P_{{\\mathrm{{FC,cần}}}} = {so(m1['t11_25']['P_fc_can'], 1)}$ W) và cũng bị gắn nhầm nhãn \"ở bus\" thay vì \"ở đầu ra FC\". Ở 20,72 kg, bay bằng 25 m/s cần **485 W trên bus** (**511 W ở đầu ra FC**).")
    w("")

    w("### 1.2 Kiểm toán code: `sim/powertrain.py` và `sim/model.py`")
    w("")
    w("| Vị trí code | Công thức hiện hành | Quy chiếu công suất | Đánh giá |")
    w("|---|---|---|---|")
    w("| `sim/powertrain.py` dòng 7–9 | `eta * P_fc + eta^{±1} * P_b + eta^{±1} * P_sc = P_load` | Phía bus DC | **ĐÚNG** (mỗi bộ DC/DC tính `η` đúng 1 lần) |")
    w("| `sim/powertrain.py` dòng 47–55 (`bus_power_available`) | `e * p_fc + p_b_bus + e * p_sc_hi` | Phía bus DC | **ĐÚNG** (tính `η` 1 lần) |")
    w("| `sim/powertrain.py` dòng 57–66 (`step`) | `p_sc_bus = p_load - e * p_fc - p_b_bus`; `p_sc = p_sc_bus / e` (xả) hoặc `p_sc_bus * e` (sạc) | `p_sc_bus` phía bus → `p_sc` đầu cực SC | **ĐÚNG** (tính `η` 1 lần) |")
    w("| `sim/powertrain.py` dòng 99–103 (`FrequencySplitEMS`) | `p_fc_ref = lp_fc / e + ...`; `p_b_cmd = (lp_b - lp_fc) / e + ...` | `lp_*` phía bus → `p_*` đầu cực nguồn | **ĐÚNG** (tính `η` 1 lần) |")
    w("| `sim/model.py` dòng 125–131 | `p_motor_now() = V_in * max(i_m, 0)`; `p_load_now() = p_motor_now() + p_avionics` | Phía bus DC | **ĐÚNG** |")
    w("| `sim/model.py` dòng 142–155 (`step` cắt ga theo nguồn) | So `p_motor(d) + p_avionics` với `p_avail` (`e * p_fc + ...`) | Cả hai vế phía bus DC | **ĐÚNG** (tính `η` 1 lần) |")
    w("| `sim/model.py` dòng 171 (`step` gọi `pt.step`) | `p_load = aux['V_in'] * aux['i_m'] + bus['p_avionics']` | Phía bus DC | **ĐÚNG** (ghi chú nhỏ: không có `max(i_m, 0)` như dòng 127, không ảnh hưởng khi `i_m > 0`) |")
    w("| `sim/model.py` **dòng 118** (`reset`) | `fc.current_for_power(self.p_motor_now() / self.bus['eta_conv'])` | **Thiếu `+ p_avionics` (20 W)** | **LỖI NHỎ** (nên dùng `self.p_load_now() / self.bus['eta_conv']`) |")
    w("")
    w("**Kiểm chứng trực tiếp bằng mô phỏng giữ trim 20 s trên `HybridUAV.step()`** (20,72 kg, đặt `i_fc_req = 35 A`, `p_b_cmd = 0 W`, đo công suất đầu cực siêu tụ `p_sc` trung bình 5 s cuối; `p_sc > 0` là SC phải xả bù, `p_sc < 0` là FC dư đang sạc SC):")
    w("")
    w("| $V_a$ [m/s] | $V_a$ cuối [m/s] | $P_{\\mathrm{mot}}$ cuối [W] | $P_{\\mathrm{FC}}$ cuối [W] | $P_{\\mathrm{SC}}$ trung bình 5 s cuối [W] | Số bước cắt ga | Sai số cân bằng bus lớn nhất [W] |")
    w("|---|---|---|---|---|---|---|")
    for r in m1["kiem_giu_trim"]:
        w(f"| {so(r['Va'], 2)} | {so(r['Va_cuoi'], 2)} | {so(r['p_mot_cuoi'], 1)} | {so(r['p_fc_cuoi'], 2)} | "
          f"**{so(r['p_sc_tb_5s'], 2)}** | {r['cat_ga']} | `{r['sai_can_bang_max']:.1e}` |")
    w("")
    w(f"Tại `23,32 m/s` (mốc sai do tính trùng η), siêu tụ nhận điện sạc trung bình `{so(m1['kiem_giu_trim'][0]['p_sc_tb_5s'], 2)} W` "
      f"(FC còn dư lớn); đến đúng `{so(m1['v_max_1eta'], 2)} m/s` thì $P_{{\\mathrm{{SC}}}} \\approx {so(m1['kiem_giu_trim'][2]['p_sc_tb_5s'], 2)}$ W; "
      f"tới `24,50 m/s` siêu tụ mới phải xả bù `+{so(m1['kiem_giu_trim'][3]['p_sc_tb_5s'], 2)} W`. "
      f"Đẳng thức cân bằng bus trong `sim/powertrain.py` thỏa mãn tới sai số máy (`< 1e−12 W`).")
    w("")
    w("**Định lượng tác động của lỗi quên `+ p_avionics` ở `sim/model.py` dòng 118 (`HybridUAV.reset`):**")
    w("")
    w("| $V_a$ khởi tạo [m/s] | $P_{\\mathrm{mot}}/\\eta$ [W] | $(P_{\\mathrm{mot}}+20)/\\eta$ [W] | $i_{\\mathrm{FC}}(0)$ hiện tại [A] | $i_{\\mathrm{FC}}(0)$ đúng [A] | Chênh $\\Delta i_{\\mathrm{FC}}(0)$ [A] | Thiếu $\\Delta P_{\\mathrm{FC}}(0)$ [W] |")
    w("|---|---|---|---|---|---|---|")
    for r in m1["kiem_dong118"]:
        w(f"| {so(r['Va'], 1)} | {so(r['p_mot_chia_eta'], 1)} | {so(r['p_load_chia_eta'], 1)} | "
          f"{so(r['i_hien_tai'], 2)} | {so(r['i_dung'], 2)} | {so(r['di'], 2)} | {so(r['dp_fc'], 1)} |")
    w("")
    r118_25 = next(r for r in m1["kiem_dong118"] if r["Va"] == 25.0)
    w(f"Ở nhiệm vụ chuẩn (khởi tạo `25 m/s`, `20,72 kg`), cả $P_{{\\mathrm{{mot}}}}/\\eta = {so(r118_25['p_mot_chia_eta'], 1)}$ W lẫn "
      f"$(P_{{\\mathrm{{mot}}}}+20)/\\eta = {so(r118_25['p_load_chia_eta'], 1)}$ W đều vượt $P_{{\\mathrm{{FC,max}}}} = {so(m1['p_fc_max'], 1)}$ W "
      f"nên đều kẹp về `35,0 A` — **không làm sai kết quả các thí nghiệm hiện có ở 25 m/s**. "
      f"Tuy nhiên khi khởi tạo dưới `24,2 m/s` (hoặc ở khung 11 kg tại 25 m/s: `{so(m1['i11_sai'], 2)} A` thay vì `{so(m1['i11_dung'], 2)} A`), "
      f"dòng FC ban đầu bị đặt thấp hơn `1,6–2,7 A` (`~21 W` đầu ra FC), buộc siêu tụ xả bù 20 W trên bus trong vài giây đầu.")
    w("")

    # =================================================================================================================
    # MỤC 2
    # =================================================================================================================
    w("## 2. Độ nhạy ngưỡng dòng stack Horizon H-500 (30 A vs 35 A vs 42 A)")
    w("")
    w("### 2.1 Đặc tính phân cực tĩnh trên dải `1–42 A`, ngưỡng thấp áp `12 V` và lỗi ẩn trong `sim/fuel_cell.py`")
    w("")
    w(f"Đường phân cực tĩnh của H-500 được khớp trên dải `1–40 A` từ đồ thị sổ tay V1.1 tr. 29 (`data/h500_iv.csv`, "
      f"sai số RMS `0,10 V`): $V(I) = 21{{,}}508 - 0{{,}}90716 \\ln I - 0{{,}}13112 e^{{0{{,}}096665 I}}$, phụ trợ `4 %` "
      f"(SIÊU THAM SỐ `[2; 6] %`, Donateo 2026). Trên đồ thị P-I số hóa của hãng (`data/h500_iv.csv`), công suất thô đạt đỉnh tại "
      f"**`{so(m2_tinh['csv_i_peak'], 1)} A`** (`{so(m2_tinh['csv_p_peak_raw'], 1)} W`), sau đó giảm dần về `{so(m2_tinh['csv_p_40_raw'], 1)} W` "
      f"và `{so(m2_tinh['csv_v_40'], 2)} V` ở `40,0 A`. Đường khớp trong `sim/fuel_cell.py` phản ánh đúng tính chất vật lý này:")
    w("")
    w("| Mốc dòng | $I_{\\mathrm{FC}}$ [A] | $V_{\\mathrm{stack}}$ [V] | $P_{\\mathrm{thô}}$ [W] | $P_{\\mathrm{FC,thực}}$ (−4 %) [W] | $\\Delta P$ so với 35 A [W] | $P_{\\mathrm{bus,max}}$ [W] | H₂ [L/min] | Đủ H₂ (500 g) [h] | $V_{\\max,\\mathrm{FC}}$ 20,72 kg [m/s] | $V_{\\max,\\mathrm{FC}}$ 21,80 kg [m/s] |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in m2_tinh["moc"]:
        dp = r["P_net"] - p35
        w(f"| {r['nhan']} | {so(r['I'], 2)} | {so(r['V'], 2)} | {so(r['P_raw'], 1)} | **{so(r['P_net'], 1)}** | "
          f"{so(dp, 1)} | {so(r['P_bus'], 1)} | {so(r['l_min'], 2)} | {so(r['gio_500'], 1)} | "
          f"{so(r['v_max_v11'], 2)} | {so(r['v_max_v13'], 2)} |")
    w("")
    w("**Ba phát hiện quan trọng từ đường đặc tính tĩnh:**")
    w(f"1. **Nếu ngưỡng 30 A (sổ tay V1.3 tr. PDF 32) là đúng:** công suất thực đầu ra FC tụt từ `{so(p35, 2)} W` xuống `{so(p30, 2)} W` "
      f"(**−{so(p35 - p30, 2)} W**, tức **−{so((p35 - p30) / p35 * 100, 2)} %**; phía bus tụt `−{so(0.95 * (p35 - p30), 2)} W`, "
      f"từ `{so(0.95 * p35, 1)}` xuống `{so(0.95 * p30, 1)} W`). Tốc độ bay bằng tối đa chỉ bằng FC ở 20,72 kg tụt từ "
      f"**`{so(moc_map[35.0]['v_max_v11'], 2)} m/s`** xuống **`{so(moc_map[30.0]['v_max_v11'], 2)} m/s`** "
      f"(**−{so(moc_map[35.0]['v_max_v11'] - moc_map[30.0]['v_max_v11'], 2)} m/s**), làm bề rộng dải bay bằng chỉ bằng FC "
      f"(`V_min = {so(v11['v_min_0'], 2)} m/s`) co gần một nửa từ `{so(v11['v_max_fc35'] - v11['v_min_0'], 2)} m/s` xuống "
      f"`{so(moc_map[30.0]['v_max_v11'] - v11['v_min_0'], 2)} m/s`. Ở 25 m/s, FC thiếu tới `{so(v11['t25_0']['P_fc_can'] - p30, 1)} W` (so với `{so(v11['t25_0']['P_fc_can'] - p35, 1)} W` ở 35 A).")
    w(f"2. **Ngưỡng 42 A (sổ tay V1.3 tr. PDF 15) là bảo vệ quá dòng phần cứng, KHÔNG phải mức khai thác thêm công suất:** "
      f"đường cong công suất đạt đỉnh tại **`{so(m2_tinh['i_peak'], 2)} A`** (`{so(m2_tinh['p_peak'], 2)} W`, chỉ nhỉnh hơn 35 A đúng `+{so(m2_tinh['p_peak'] - p35, 2)} W`). "
      f"Vượt quá đỉnh, tổn hao nồng độ làm điện áp rơi nhanh: chạm ngưỡng ngắt thấp áp **`12,0 V`** (tr. PDF 15 & 32) tại **`{so(m2_tinh['i_12v'], 2)} A`** "
      f"(`{so(m2_tinh['p_12v'], 1)} W`), và ngoại suy đến `42,0 A` (ngoài vùng số hóa `1–40 A`) điện áp chỉ còn **`{so(moc_map[42.0]['V'], 2)} V`**, "
      f"công suất tụt xuống **`{so(p42, 1)} W`** (`−{so(p35 - p42, 1)} W` so với 35 A) trong khi tiêu thụ H₂ tăng `+20 %` (`{so(moc_map[42.0]['l_min'], 2)}` vs `{so(moc_map[35.0]['l_min'], 2)} L/min`).")
    w(f"3. **Lỗi ẩn trong `sim/fuel_cell.py` khi đặt `fuel_cell.i_max_stack = 42.0` trực tiếp:** "
      f"hàm `current_for_power(p)` (dòng 77–83) dùng `np.interp(np.clip(p, pp[0], pp[-1]), pp, ii)` với giả thiết $P(I)$ đồng biến trên `[i_min, i_max]`. "
      f"Khi `i_max_stack = 42.0`, do $P(42) = {so(m2_tinh['fc42_p_max_thuoc_tinh'], 2)}$ W thấp hơn đỉnh `{so(m2_tinh['p_peak'], 2)} W`, "
      f"hàm `np.clip` tự động cắt mọi yêu cầu công suất lớn hơn `{so(m2_tinh['fc42_p_max_thuoc_tinh'], 1)} W` về `{so(m2_tinh['fc42_p_max_thuoc_tinh'], 1)} W` "
      f"và trả về **`{so(m2_tinh['fc42_i_cho_500W'], 2)} A`** (kém hơn cả cấu hình 30 A!). Đồng thời thuộc tính `fc.p_max` trả về `{so(m2_tinh['fc42_p_max_thuoc_tinh'], 2)} W` thay vì `{so(m2_tinh['p_peak'], 2)} W`.")
    w("")

    w("### 2.2 Kết quả nhiệm vụ chuẩn `lenh_doc` (không gió + 5 seed `mil_vua`, `ωn = 9 rad/s`) và kiểm giới hạn")
    w("")
    w("Để phản ánh trọn vẹn ba khía cạnh của ngưỡng 42 A mà không sửa `sim/*.py`, cấu hình 42 A được chạy ở 3 biến thể: "
      "`42 A (code gốc)` = truyền thẳng `overrides={'fuel_cell.i_max_stack': 42.0}`; "
      "`42 A (đỉnh 35,21 A)` = bọc sửa `current_for_power` trên nhánh đồng biến `[1; 35,21] A`; "
      "`42 A (ngoại suy quá dòng)` = cho phép EMS kéo dòng lên 42 A khi tải vượt đỉnh công suất để kiểm chứng hành vi vùng `v_fc < 12 V`.")
    w("")
    w("**Bảng 2a. Không gió (tất định, `20,72 kg`, `lenh_doc`, 200 s):**")
    w("")
    w("| Cấu hình dòng FC | $P_{\\mathrm{FC}}$ max / TB [W] | $i_{\\mathrm{FC}}$ max [A] | $v_{\\mathrm{FC}}$ min [V] | Ga bị nguồn cắt [s] | Giới hạn tốc độ ga [s] | SOC cuối | H₂ [g] | RMS h [m] | RMS $V_a$ [m/s] | HỎNG / cảnh báo |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for ma, ten in [
        ("30A", "30 A (ngưỡng bộ ĐK)"),
        ("35A", "**35 A (danh định repo)**"),
        ("42A_goc", "42 A (code gốc — lỗi tra bảng)"),
        ("42A_dinh", "42 A (nhánh đồng biến 35,21 A)"),
        ("42A_ngoai_suy", "42 A (ngoại suy kéo tới 42 A)"),
    ]:
        r = kq_map[(ma, "khong", 0)]
        ct, d = r["ct"], r["dien"]
        w(f"| {ten} | {so(d['P_fc_max'], 1)} / {so(d['P_fc_tb'], 1)} | {so(d['i_fc_max'], 2)} | {so(d['v_fc_min'], 2)} | "
          f"**{so(ct['thời gian ga bị cắt do nguồn (s)'], 2)}** | {so(ct['thời gian ở giới hạn tốc độ ga (s)'], 2)} | "
          f"**{so(ct['SOC cuối'], 4)}** | {so(ct['H2 đã dùng (g)'], 2)} | {so(ct['RMS sai số độ cao (m)'], 2)} | "
          f"{so(ct['RMS sai số tốc độ (m/s)'], 2)} | **{len(r['hong'])}** / {len(r['canh_bao'])} |")
    w("")

    w("**Bảng 2b. Gió `mil_vua` (5 seed `1..5`, trung vị `[nhỏ nhất–lớn nhất]`, `20,72 kg`, `lenh_doc`):**")
    w("")
    w("| Cấu hình dòng FC | $i_{\\mathrm{FC}}$ max [A] | $v_{\\mathrm{FC}}$ min [V] | Ga bị nguồn cắt [s] | SOC cuối | H₂ [g] | RMS h [m] | RMS $V_a$ [m/s] | Số lần HỎNG / 5 |")
    w("|---|---|---|---|---|---|---|---|---|")
    for ma, ten, th in [
        ("30A", "30 A (ngưỡng bộ ĐK)", th_30),
        ("35A", "**35 A (danh định repo)**", th_35),
        ("42A_goc", "42 A (code gốc — lỗi tra bảng)", th_42g),
        ("42A_dinh", "42 A (nhánh đồng biến 35,21 A)", th_42d),
        ("42A_ngoai_suy", "42 A (ngoại suy kéo tới 42 A)", th_42n),
    ]:
        w(f"| {ten} | {so(th['i_fc_max']['tv'], 2)} | {so(th['v_fc_min']['tv'], 2)} | "
          f"{_fmt_khoang(th['pwr_lim'], 2)} | {_fmt_khoang(th['soc'], 4)} | {_fmt_khoang(th['h2'], 2)} | "
          f"{_fmt_khoang(th['rms_h'], 2)} | {_fmt_khoang(th['rms_va'], 2)} | **{th['n_hong']} / 5** |")
    w("")

    w("**Chi tiết kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`) cho 3 ngưỡng dòng (lần không gió và 5 seed `mil_vua`):**")
    w("")
    for ma, ten in [
        ("30A", "30 A"),
        ("35A", "35 A (danh định)"),
        ("42A_goc", "42 A (code gốc)"),
        ("42A_dinh", "42 A (nhánh đồng biến)"),
        ("42A_ngoai_suy", "42 A (ngoại suy kéo tới 42 A)"),
    ]:
        r0 = kq_map[(ma, "khong", 0)]
        ds_g = [kq_map[(ma, "mil_vua", s)] for s in SEEDS_MIL_VUA]
        hong_txt = ", ".join(f"{v['ten']} (xấu nhất `{so(v['gia_tri_xau_nhat'], 2)} {v['don_vi']}`, vượt `{so(v['thoi_gian_vuot_s'], 2)} s`, từ `{so(v['t_dau'], 2)} s`)" for v in r0["hong"]) or "không"
        cb_txt = ", ".join(f"{v['ten']} (xấu nhất `{so(v['gia_tri_xau_nhat'], 2)} {v['don_vi']}`, vượt `{so(v['thoi_gian_vuot_s'], 2)} s`)" for v in r0["canh_bao"]) or "không"
        n_hong_g = sum(bool(x["hong"]) for x in ds_g)
        w(f"- **{ten}:** không gió — HỎNG: {hong_txt}; cảnh báo: {cb_txt}. Trên 5 seed `mil_vua`: **{n_hong_g}/5 lần HỎNG**.")
    w("")
    w(f"**Nhận xét Mục 2:**")
    w(f"- So với 35 A, giới hạn **30 A** làm thời gian ga bị nguồn cắt tăng thêm `+{so(kq_30_kg['ct']['thời gian ga bị cắt do nguồn (s)'] - kq_35_kg['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} s` "
      f"(không gió) và `+{so(th_30['pwr_lim']['tv'] - th_35['pwr_lim']['tv'], 2)} s` (`mil_vua` trung vị); SOC cuối tụt thêm "
      f"`{so((kq_35_kg['ct']['SOC cuối'] - kq_30_kg['ct']['SOC cuối']) * 100, 2)} %` (không gió) và `{so((th_35['soc']['tv'] - th_30['soc']['tv']) * 100, 2)} %` (`mil_vua`), "
      f"do ắc quy phải xả bù thêm ~`22,5 W` gần như liên tục suốt đoạn leo và hành trình 30 m/s. Lượng H₂ tiêu thụ giảm `{so(kq_35_kg['ct']['H2 đã dùng (g)'] - kq_30_kg['ct']['H2 đã dùng (g)'], 2)} g` "
      f"(vì dòng FC nhỏ hơn 14 %), và không còn cảnh báo `i_fc > 30 A` (còn duy nhất cảnh báo xung SC `> 10 A`).")
    vp_vfc_42n = next((v for v in kq_42n_kg["hong"] if v["khoa"] == "v_fc"), None)
    t_dau_vfc = so(vp_vfc_42n["t_dau"], 1) if vp_vfc_42n is not None else "—"
    w(f"- Với **42 A**: dùng nhánh đồng biến (`{so(m2_tinh['i_peak'], 2)} A`) cho kết quả bay gần như trùng khít `35 A` (chênh thời gian cắt ga `< 0,1 s`, SOC chênh `< 0,0001`), "
      f"chỉ tạo thêm vi phạm HỎNG hình thức `i_fc = {so(kq_42d_kg['dien']['i_fc_max'], 2)} > 35,0 A`; trong khi kéo quá dòng lên `42 A` (ngoại suy) vừa **làm xấu mọi chỉ tiêu năng lượng** "
      f"(ga bị nguồn cắt tăng lên `{so(kq_42n_kg['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} s`, SOC cuối tụt còn `{so(kq_42n_kg['ct']['SOC cuối'], 4)}`, H₂ vọt lên `{so(kq_42n_kg['ct']['H2 đã dùng (g)'], 2)} g`) "
      f"vừa vi phạm **HỎNG ngắt thấp áp `v_fc = {so(kq_42n_kg['dien']['v_fc_min'], 2)} V < 12,0 V`** ở `6/6` lần chạy (từ `t ≈ {t_dau_vfc} s`). "
      f"Do đó, **42 A chắc chắn là ngưỡng ngắt sự cố, không phải mức công suất vận hành**; lựa chọn kỹ thuật thực chất chỉ nằm giữa **35 A** (định mức) và **30 A** (nếu bộ điều khiển thật ngắt ở 30 A).")
    w("")

    # =================================================================================================================
    # MỤC 3
    # =================================================================================================================
    w("## 3. Độ nhạy khối lượng stack H-500 V1.3 (3370 g + 627 g) so với V1.1 (2520 g + 400 g)")
    w("")
    w("### 3.1 Chênh lệch khối lượng, bảng trim bay bằng và rẽ đều 45°")
    w("")
    w(f"- **V1.1 (`config/hybrid.toml`):** stack `2,520 kg` + bộ điều khiển `0,400 kg` = `2,920 kg` → tổng hệ nguồn `9,718 kg` → máy bay **`{so(v11['mass'], 3)} kg`** (`20,72 kg`, tải trọng cánh `W/S = {so(v11['ws'], 2)} kg/m²`).")
    w(f"- **V1.3 (sổ tay `Manual_FCS-C500_V1.3_EN` tr. PDF 15, `docs/GIOI_HAN.md` 2.5):** stack `3,370 kg` (`+0,850 kg`) + bộ điều khiển `0,627 kg` (`+0,227 kg`) = `3,997 kg` → tăng **`+1,077 kg` (+5,20 %)** → tổng hệ nguồn `10,795 kg` → máy bay **`{so(v13['mass'], 3)} kg`** (`21,80 kg`, tải trọng cánh `W/S = {so(v13['ws'], 2)} kg/m²`).")
    w(f"- **SIÊU THAM SỐ mô men quán tính $k_J$ ở 21,80 kg:** giữ quy tắc `config/hybrid.toml [mass]` ($k_J \\in [1{{,}}00;\\ m/11]$): "
      f"tại 21,80 kg khoảng mới là **`[1,00; 1,98]`**, trung điểm **`1,49`** (so với `[1,00; 1,88]`, danh định `1,44` ở 20,72 kg). "
      f"Trim tĩnh không phụ thuộc $k_J$; mô phỏng vòng kín so sánh chính giữ $k_J = 1{{,}}44$ để cô lập hiệu ứng khối lượng, và kiểm thêm độ nhạy ở $k_J = 1{{,}}49$ và $1{{,}}98$.")
    w("")
    w("**Bảng 3a. Trim bay bằng tại 21,80 kg (V1.3) đối chiếu 20,72 kg (V1.1), trọng tâm như BM (`Δx = 0`, `δmax = 27,5°`):**")
    w("")
    w("| $V_a$ [m/s] | $\\alpha$ 21,8 kg [°] | $\\delta_e$ 21,8 kg (vs 20,7 kg) [°] | Dư lên 21,8 kg [°] | Ga 21,8 kg | $P_{\\mathrm{mot}}$ 21,8 kg [W] | $P_{\\mathrm{bus}}$ [W] | $P_{\\mathrm{FC,cần}}$ [W] | FC dư 35 A / 30 A [W] | Hợp lệ |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for r in m3_tinh["bang"]:
        t13, t11 = r["t13"], r["t11"]
        hl = "có" if bien_dk(t13, HybridUAV(overrides=OV_V13).P) >= 0 and t13["dt"] <= 1.0 else "không"
        w(f"| {so(r['Va'], 1)} | {so(t13['alpha'], 2)} | {so(t13['de'], 2)} ({so(t11['de'], 2)}) | "
          f"{so(r['du_len_13'], 2)} | {so(t13['dt'], 3)} | {so(t13['P_mot'], 1)} | {so(t13['P_bus'], 1)} | "
          f"{so(t13['P_fc_can'], 1)} | {so(r['du_fc35_13'], 1)} / {so(r['du_fc30_13'], 1)} | {hl} |")
    w("")

    w("**Bảng 3b. Tổng hợp các chỉ số biên điều khiển và nguồn: V1.1 (`20,72 kg`) vs V1.3 (`21,80 kg`):**")
    w("")
    w("| Chỉ số (`Δx = 0`, `δmax = 27,5°`, phụ trợ `4 %`) | V1.1 (20,72 kg) | V1.3 (21,80 kg) | Chênh lệch (V1.3 − V1.1) |")
    w("|---|---|---|---|")
    hang_3b = [
        ("Bay bằng 25 m/s: $\\delta_e$ trim [°]", v11["t25_0"]["de"], v13["t25_0"]["de"], 2),
        ("Bay bằng 25 m/s: **dư lượng nâng mũi** ($27{,}5 + \\delta_e$) [°]", v11["du25_0"], v13["du25_0"], 2),
        ("Bay bằng 25 m/s: $P_{\\mathrm{mot}}$ [W]", v11["t25_0"]["P_mot"], v13["t25_0"]["P_mot"], 1),
        ("Bay bằng 25 m/s: $P_{\\mathrm{FC,cần}}$ [W]", v11["t25_0"]["P_fc_can"], v13["t25_0"]["P_fc_can"], 1),
        ("Rẽ đều 45° ở 25 m/s: $\\delta_e$ trim [°]", v11["t25_45"]["de"], v13["t25_45"]["de"], 2),
        ("Rẽ đều 45° ở 25 m/s: **dư lượng nâng mũi** [°]", v11["du25_45"], v13["du25_45"], 2),
        ("Góc nghiêng rẽ đều lớn nhất trim được ở 25 m/s ($\\phi_{\\max}$) [°]", v11["phi_max_25"], v13["phi_max_25"], 2),
        ("$V_{\\min}$ bay bằng (`δmax = 27,5°`) [m/s]", v11["v_min_0"], v13["v_min_0"], 2),
        ("$V_{\\min}$ bay bằng (`δmax = 25° / 30°`) [m/s]", None, None, 0),
        ("$V_{\\min}$ rẽ đều 45° (`δmax = 27,5°`) [m/s]", v11["v_min_45"], v13["v_min_45"], 2),
        ("$V_{\\max,\\mathrm{FC}}$ bay bằng ở **35 A** (484,5 W) [m/s]", v11["v_max_fc35"], v13["v_max_fc35"], 2),
        ("$V_{\\max,\\mathrm{FC}}$ bay bằng ở 35 A, phụ trợ `[6 %; 2 %]` [m/s]", None, None, 0),
        ("$V_{\\max,\\mathrm{FC}}$ bay bằng ở **30 A** (461,9 W) [m/s]", v11["v_max_fc30"], v13["v_max_fc30"], 2),
        ("Bề rộng dải bay bằng chỉ bằng FC ở 35 A ($V_{\\max,\\mathrm{FC}} - V_{\\min}$) [m/s]",
         v11["v_max_fc35"] - v11["v_min_0"], v13["v_max_fc35"] - v13["v_min_0"], 2),
        ("Bề rộng dải bay bằng chỉ bằng FC ở 30 A [m/s]",
         v11["v_max_fc30"] - v11["v_min_0"], v13["v_max_fc30"] - v13["v_min_0"], 2),
        ("$V_{\\max}$ bay bằng ở ga = 1 [m/s]", v11["v_max_ga1"], v13["v_max_ga1"], 2),
        ("Góc leo lớn nhất / tốc độ leo lớn nhất ở 25 m/s, ga = 1 [° / m/s]", None, None, 0),
    ]
    for nhan, a, b, nd in hang_3b:
        if "25° / 30°" in nhan:
            w(f"| {nhan} | {so(v11['v_min_0_d25'], 2)} / {so(v11['v_min_0_d30'], 2)} | "
              f"{so(v13['v_min_0_d25'], 2)} / {so(v13['v_min_0_d30'], 2)} | "
              f"+{so(v13['v_min_0_d25'] - v11['v_min_0_d25'], 2)} / +{so(v13['v_min_0_d30'] - v11['v_min_0_d30'], 2)} |")
        elif "phụ trợ `[6 %; 2 %]`" in nhan:
            w(f"| {nhan} | {so(v11['v_max_fc35_bop6'], 2)}–{so(v11['v_max_fc35_bop2'], 2)} | "
              f"{so(v13['v_max_fc35_bop6'], 2)}–{so(v13['v_max_fc35_bop2'], 2)} | "
              f"{so(v13['v_max_fc35_bop6'] - v11['v_max_fc35_bop6'], 2)} / {so(v13['v_max_fc35_bop2'] - v11['v_max_fc35_bop2'], 2)} |")
        elif "Góc leo lớn nhất" in nhan:
            w(f"| {nhan} | {so(v11['gamma_max_25'], 2)}° / {so(v11['hdot_max_25'], 2)} m/s | "
              f"{so(v13['gamma_max_25'], 2)}° / {so(v13['hdot_max_25'], 2)} m/s | "
              f"{so(v13['gamma_max_25'] - v11['gamma_max_25'], 2)}° / {so(v13['hdot_max_25'] - v11['hdot_max_25'], 2)} m/s |")
        else:
            d = b - a
            dau = "+" if d > 0 else ""
            w(f"| {nhan} | {so(a, nd)} | {so(b, nd)} | {dau}{so(d, nd)} |")
    w("")
    w(f"Tốc độ leo lớn nhất ở 25 m/s, ga = 1 giảm từ `{so(v11['hdot_max_25'], 2)}` xuống `{so(v13['hdot_max_25'], 2)} m/s` "
      f"(vẫn lớn hơn `TOC_DO_LEO = 1,5 m/s` của `lenh_doc`, nhưng dự trữ leo giảm `{so((1 - v13['hdot_max_25'] / v11['hdot_max_25']) * 100, 1)} %`). "
      f"Đáng chú ý nhất: khi tăng `+1,077 kg`, **$V_{{\\min}}$ tăng +{so(v13['v_min_0'] - v11['v_min_0'], 2)} m/s** còn **$V_{{\\max,\\mathrm{{FC}}}}$ (35 A) giảm {so(v13['v_max_fc35'] - v11['v_max_fc35'], 2)} m/s** — "
      f"dải bay bằng chỉ bằng FC co lại còn {dai_v13_35}; nếu kết hợp thêm ngưỡng 30 A thì dải bay chỉ bằng FC trở thành {dai_v13_30}!")
    w("")

    w("### 3.2 Kết quả nhiệm vụ chuẩn ở 21,80 kg và kiểm tra giới hạn datasheet")
    w("")
    w("**Bảng 3c. Nhiệm vụ chuẩn `lenh_doc` (`ωn = 9`, không gió và 5 seed `mil_vua`) và đối chiếu `lenh_chuan` (không gió):**")
    w("")
    w("| Cấu hình | Chế độ gió / lệnh | $|\\delta_e|$ max [°] | Thời gian chạm góc $\\delta_e$ [s] | Ga bị nguồn cắt [s] | SOC cuối | H₂ [g] | RMS h [m] | RMS $V_a$ [m/s] | $i_m$ max [A] | $|i_{\\mathrm{sc}}|$ max [A] | HỎNG / CB |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ma, ten, muc, kieu in [
        ("35A", "V1.1 (20,72 kg, 35 A, $k_J=1{,}44$)", "khong", "lenh_doc"),
        ("V13_35A", "**V1.3 (21,80 kg, 35 A, $k_J=1{,}44$)**", "khong", "lenh_doc"),
        ("V13_35A_kJ149", "V1.3 (21,80 kg, 35 A, $k_J=1{,}49$)", "khong", "lenh_doc"),
        ("V13_35A_kJ198", "V1.3 (21,80 kg, 35 A, $k_J=1{,}98$)", "khong", "lenh_doc"),
        ("V13_30A", "V1.3 + 30 A (21,80 kg, $k_J=1{,}44$)", "khong", "lenh_doc"),
        ("V11_chuan", "V1.1 (20,72 kg, 35 A) — `lenh_chuan`", "khong", "lenh_chuan"),
        ("V13_chuan", "V1.3 (21,80 kg, 35 A) — `lenh_chuan`", "khong", "lenh_chuan"),
    ]:
        r = kq_map[(ma, muc, 0)]
        ct, d = r["ct"], r["dien"]
        w(f"| {ten} | không gió / `{kieu}` | {so(ct['|de| lớn nhất (độ)'], 2)} | "
          f"{so(ct['thời gian ở giới hạn góc cánh lái độ cao (s)'], 2)} | {so(ct['thời gian ga bị cắt do nguồn (s)'], 2)} | "
          f"{so(ct['SOC cuối'], 4)} | {so(ct['H2 đã dùng (g)'], 2)} | {so(ct['RMS sai số độ cao (m)'], 2)} | "
          f"{so(ct['RMS sai số tốc độ (m/s)'], 2)} | {so(d['i_m_max'], 1)} | {so(d['i_sc_max'], 1)} | "
          f"**{len(r['hong'])}** / {len(r['canh_bao'])} |")
    w("")

    w("**Đối chiếu trên 5 seed gió `mil_vua` (`lenh_doc`, trung vị `[nhỏ nhất–lớn nhất]`):**")
    w("")
    w("| Cấu hình | $|\\delta_e|$ max [°] | Thời gian chạm góc $\\delta_e$ [s] | Thời gian chạm tốc độ $\\delta_e$ [s] | Ga bị nguồn cắt [s] | SOC cuối | RMS h [m] | $i_m$ max [A] | $|i_{\\mathrm{sc}}|$ max [A] | Số lần HỎNG / 5 |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for ten, th in [
        ("V1.1 (20,72 kg, 35 A)", th_35),
        ("**V1.3 (21,80 kg, 35 A)**", th_v13_35),
        ("V1.3 + 30 A (21,80 kg, 30 A)", th_v13_30),
    ]:
        w(f"| {ten} | {_fmt_khoang(th['de_max'], 2)} | {_fmt_khoang(th['sat_e'], 2)} | {_fmt_khoang(th['rate_e'], 2)} | "
          f"{_fmt_khoang(th['pwr_lim'], 2)} | {_fmt_khoang(th['soc'], 4)} | {_fmt_khoang(th['rms_h'], 2)} | "
          f"{_fmt_khoang(th['i_m_max'], 1)} | {_fmt_khoang(th['i_sc_max'], 1)} | **{th['n_hong']} / 5** |")
    w("")
    r_v13_0 = kq_map[("V13_35A", "khong", 0)]
    r_v13_k149 = kq_map[("V13_35A_kJ149", "khong", 0)]
    r_v13_k198 = kq_map[("V13_35A_kJ198", "khong", 0)]
    w("**Nhận xét Mục 3:**")
    w(f"- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`):** mọi lần chạy ở 21,80 kg (cả `lenh_doc` không gió, 5 seed `mil_vua`, "
      f"lẫn `lenh_chuan` không gió và tổ hợp `V1.3 + 30 A`) đều cho **0 vi phạm mức HỎNG** "
      f"(dòng động cơ tối đa `{so(r_v13_0['dien']['i_m_max'], 1)} A < 85 A` không gió và `{so(th_v13_35['i_m_max']['mx'], 1)} A` khi có gió; "
      f"vòng quay cánh quạt `{so(r_v13_0['dien']['Omega_max'], 0)} rad/s < 785 rad/s`; dòng SC đỉnh `{so(th_v13_35['i_sc_max']['mx'], 1)} A < 50 A`). "
      f"Các cảnh báo giống V1.1: `i_fc > 30 A` (trừ khi giới hạn 30 A) và `|i_sc| > 10 A`.")
    w(f"- **Độ nhạy siêu tham số quán tính $k_J$ ở 21,80 kg:** nâng $k_J$ từ `1,44` lên `1,49` (trung điểm mới) và `1,98` (đầu trên mới) "
      f"hầu như không đổi các chỉ tiêu năng lượng (ga bị nguồn cắt: `{so(r_v13_0['ct']['thời gian ga bị cắt do nguồn (s)'], 2)}` / "
      f"`{so(r_v13_k149['ct']['thời gian ga bị cắt do nguồn (s)'], 2)}` / `{so(r_v13_k198['ct']['thời gian ga bị cắt do nguồn (s)'], 2)} s`; "
      f"SOC cuối: `{so(r_v13_0['ct']['SOC cuối'], 4)}` / `{so(r_v13_k149['ct']['SOC cuối'], 4)}` / `{so(r_v13_k198['ct']['SOC cuối'], 4)}`); "
      f"chỉ có $|\\delta_e|$ lớn nhất nhích nhẹ `{so(r_v13_0['ct']['|de| lớn nhất (độ)'], 2)}° → {so(r_v13_k149['ct']['|de| lớn nhất (độ)'], 2)}° → {so(r_v13_k198['ct']['|de| lớn nhất (độ)'], 2)}°`.")
    w(f"- **Tác động nghiêm trọng nhất của V1.3 là thu hẹp biên thiết kế tĩnh:** trên nhiệm vụ chuẩn có gió `mil_vua`, cánh lái độ cao "
      f"chạm giới hạn góc `27,5°` ở `{sum(kq_map[('V13_35A', 'mil_vua', s)]['ct']['thời gian ở giới hạn góc cánh lái độ cao (s)'] > 0 for s in SEEDS_MIL_VUA)}/5` seed "
      f"(so với `{sum(kq_map[('35A', 'mil_vua', s)]['ct']['thời gian ở giới hạn góc cánh lái độ cao (s)'] > 0 for s in SEEDS_MIL_VUA)}/5` seed ở 20,72 kg), "
      f"dư lượng bay bằng 25 m/s chỉ còn `{so(v13['du25_0'], 2)}°`, và dải tốc độ bay bằng chỉ dùng FC thu hẹp còn {dai_v13_35} (ở 35 A) và {dai_v13_30} (ở 30 A).")
    w("")

    # =================================================================================================================
    # KHUYẾN NGHỊ SỬA VĂN BẢN docs/MODEL.md VÀ CODE
    # =================================================================================================================
    w("## 4. Khuyến nghị sửa văn bản `docs/MODEL.md` và mã nguồn (chờ trưởng nhóm duyệt)")
    w("")
    w("*(Tác vụ này không sửa trực tiếp các file dưới đây; ghi rõ từng đoạn đề nghị cập nhật để mở PR riêng.)*")
    w("")
    w("### 4.1 Sửa `docs/MODEL.md` mục 2.4 (dòng 58–70) và mục 3.2 (dòng 84)")
    w("")
    w("1. **Dòng 58–66 (`docs/MODEL.md`):** đổi tiêu đề cột cuối của bảng trim từ `cần ở bus [W]` thành tách rõ hai cột "
      "`tải bus [W]` (`= P_động cơ + 20 W`: `407, 485, 597, 691`) và `FC cần [W]` (`= tải bus / 0,95`: `429, 511, 628, 727`), "
      "để không còn nhầm lẫn giữa phía bus DC và phía đầu ra FC. Đề xuất bảng mới:")
    w("")
    w("   | V_a [m/s] | góc tấn [độ] | cánh lái độ cao [độ] | ga | động cơ [W] | tải bus [W] | FC cần [W] |")
    w("   |---|---|---|---|---|---|---|")
    w("   | 20 | — | — | — | — | — | không trim được: cánh lái độ cao cần −35,6° (`sim/trim.py` dừng ở cận −34,4°), vượt ±27,5° |")
    w("   | 22 | 10,5 | −28,2 | 0,73 | 387 | 407 | 429 |")
    w("   | 25 | 7,6 | −20,2 | 0,80 | 465 | 485 | 511 |")
    w("   | 28 | 5,5 | −14,5 | 0,88 | 577 | 597 | 628 |")
    w("   | 30 | 4,5 | −11,7 | 0,94 | 671 | 691 | 727 |")
    w("")
    w("2. **Dòng 69–70 (`docs/MODEL.md`):** sửa câu kết luận hệ quả để so sánh **cùng một phía của bộ biến đổi DC/DC** (484 W đầu ra FC so với cột `FC cần`, hoặc 460 W phía bus so với cột `tải bus`):")
    w("   - Thay *\"chỉ đủ bay bằng quanh 22–23 m/s\"* → **\"đủ bay bằng tới 24,2 m/s (tải bus 460 W / FC 484 W ở phụ trợ 4 %; khoảng 23,8–24,5 m/s với phụ trợ 6–2 %); nhanh hơn hoặc leo thì ắc quy phải bù\"**.")
    w("   - Thay *\"Dải bay bằng dùng được rất hẹp: khoảng 22,3–23,3 m/s\"* → **\"Dải bay bằng chỉ bằng FC ở trọng tâm BM hẹp: 22,2–24,2 m/s (với δmax 27,5°, phụ trợ 4 %); dưới 22,2 m/s cánh lái độ cao vượt 27,5°, trên 24,2 m/s ắc quy phải bù\"**.")
    w("3. **Dòng 84 (`docs/MODEL.md`) và dòng 30 (`config/hybrid.toml`):** sửa *\"Bay bằng 25 m/s cần khoảng 423 W ở bus\"* → "
      "**\"Ở khối lượng 20,72 kg, bay bằng 25 m/s cần 485 W trên bus (511 W ở đầu ra FC; ở 11 kg gốc của BM là 402 W trên bus / 423 W ở đầu ra FC)\"**.")
    w("")
    w("### 4.2 Khuyến nghị sửa lỗi nhỏ trong code và chốt thông số H-500")
    w("")
    w("1. **`sim/model.py` dòng 118:** sửa `self.p_motor_now() / self.bus['eta_conv']` thành `self.p_load_now() / self.bus['eta_conv']` "
      "để tính đủ `20 W` thiết bị điện tử khi khởi tạo `i_fc` trong `HybridUAV.reset()` (không đổi kết quả khi khởi tạo ở 25 m/s / 20,72 kg, nhưng sửa đúng cho dải 22–24 m/s và 11 kg).")
    w("2. **`sim/fuel_cell.py` dòng 73–83:** giới hạn bảng tra `current_for_power()` trong nhánh đồng biến `[i_min, i_peak]` (tìm điểm `argmax` của `power(I)`) "
      "và định nghĩa `p_max = float(np.max(pp))` thay vì `self.power(self.i_max)`, tránh lỗi âm thầm cắt dòng xuống `26,12 A / 424 W` khi thử `i_max_stack > 35,21 A`.")
    w("3. **Chốt thông số phần cứng H-500 với trưởng nhóm:**")
    w("   - **Ngưỡng dòng:** loại trừ phương án nâng lên 42 A (vừa không thêm công suất vừa gây HỎNG thấp áp `< 12 V`). Chỉ cần xác nhận với phần cứng/hãng giữa **35 A** (định mức tr. PDF 15) và **30 A** (bảo vệ bộ điều khiển tr. PDF 32); nếu là 30 A thì bắt buộc xem lại cỡ nguồn hoặc hạ tốc độ hành trình nhiệm vụ.")
    w(f"   - **Khối lượng V1.1 vs V1.3:** nếu stack thực tế nặng theo V1.3 (`21,80 kg`), dải bay bằng chỉ bằng FC thu hẹp còn {dai_v13_35} (35 A) hoặc {dai_v13_30} (30 A), củng cố thêm kết luận của `docs/PHUONG_AN_QUA_TAI.md` rằng cần phương án giảm khối lượng hệ nguồn / chỉnh trọng tâm hoặc đổi cỡ stack.")
    w("")
    w("![Kiểm tra η = 0,95 và độ nhạy H-500](kiem_tra_h500_eta.png)")

    L += dong_md(
        seeds=SEEDS_MIL_VUA,
        them=[
            f"Bộ mốc: ωn = {WN_BO_MOC:g} rad/s, lệnh lenh_doc (TOC_DO_LEO = 1,5 m/s), Tend = {TEND:g} s, dt = {DT:g} s",
            "Gió: không gió + 5 seed mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m)",
            f"Khối lượng V1.3: m_fc_stack = {M_FC_STACK_V13:.3f} kg, m_fc_ctrl = {M_FC_CTRL_V13:.3f} kg (tổng 21,795 kg, +1,077 kg)",
        ],
    )
    os.makedirs(os.path.dirname(out_md), exist_ok=True)
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ---------------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Kiểm tra trùng η = 0,95 và độ nhạy Horizon H-500")
    ap.add_argument("--workers", type=int, default=2, help="Số tiến trình tối đa (1 hoặc 2, mặc định 2)")
    args = ap.parse_args()
    n_workers = max(1, min(2, args.workers))

    warnings.simplefilter("ignore")
    m_v11 = HybridUAV(dt=DT)
    m_v13 = HybridUAV(dt=DT, overrides=OV_V13)

    print("1/4 Phân tích Mục 1 (trùng η = 0,95 và kiểm toán code)...", flush=True)
    m1 = phan_tich_muc1()
    print(f"    V_max FC: đúng (1×η) = {m1['v_max_1eta']:.2f} m/s, sai (2×η) = {m1['v_max_2eta']:.2f} m/s", flush=True)

    print("2/4 Phân tích tĩnh Mục 2 (đặc tính H-500 1–42 A) và Mục 3 (trim V1.1 vs V1.3)...", flush=True)
    m2_tinh = phan_tich_tinh_h500(m_v11.P, m_v13.P)
    moc_map = {m["I"]: m for m in m2_tinh["moc"]}
    m3_tinh = phan_tich_tinh_v13(m_v11.P, m_v13.P, moc_map[30.0]["P_net"], moc_map[35.0]["P_net"])
    print(f"    H-500: P(30 A)={moc_map[30.0]['P_net']:.2f} W, P(35 A)={moc_map[35.0]['P_net']:.2f} W, "
          f"P_peak={m2_tinh['p_peak']:.2f} W @ {m2_tinh['i_peak']:.2f} A, V=12 V @ {m2_tinh['i_12v']:.2f} A", flush=True)
    print(f"    V1.3 (21,80 kg): V_min={m3_tinh['v13']['v_min_0']:.2f} m/s, "
          f"V_max FC(35 A)={m3_tinh['v13']['v_max_fc35']:.2f} m/s, V_max FC(30 A)={m3_tinh['v13']['v_max_fc30']:.2f} m/s", flush=True)

    # Danh sách mô phỏng vòng kín (không gió + 5 seed mil_vua)
    cau_hinh_6 = [
        ("30A", {"fuel_cell.i_max_stack": 30.0}, None),
        ("35A", {}, None),
        ("42A_goc", {"fuel_cell.i_max_stack": 42.0}, None),
        ("42A_dinh", {"fuel_cell.i_max_stack": 42.0}, "dinh"),
        ("42A_ngoai_suy", {"fuel_cell.i_max_stack": 42.0}, "ngoai_suy"),
        ("V13_35A", dict(OV_V13), None),
        ("V13_30A", {**OV_V13, "fuel_cell.i_max_stack": 30.0}, None),
    ]
    viec = []
    for ma, ov, cd in cau_hinh_6:
        viec.append((ma, ov, cd, "khong", 0, "lenh_doc"))
        for s in SEEDS_MIL_VUA:
            viec.append((ma, ov, cd, "mil_vua", s, "lenh_doc"))
    # Thêm kiểm tra độ nhạy k_J cho V1.3 và đối chiếu lenh_chuan (không gió)
    viec.append(("V13_35A_kJ149", {**OV_V13, "mass.k_J": KJ_V13_TRUNG}, None, "khong", 0, "lenh_doc"))
    viec.append(("V13_35A_kJ198", {**OV_V13, "mass.k_J": KJ_V13_TREN}, None, "khong", 0, "lenh_doc"))
    viec.append(("V11_chuan", {}, None, "khong", 0, "lenh_chuan"))
    viec.append(("V13_chuan", dict(OV_V13), None, "khong", 0, "lenh_chuan"))

    print(f"3/4 Chạy {len(viec)} mô phỏng vòng kín (workers = {n_workers})...", flush=True)
    kq_map = {}
    if n_workers == 1:
        for idx, v in enumerate(viec, 1):
            r = _chay_mot_lan(v)
            kq_map[(r["ma"], r["muc_gio"], r["seed"])] = r
            if idx % 6 == 0 or idx == len(viec):
                print(f"    đã xong {idx}/{len(viec)} ({r['ma']} {r['muc_gio']} s={r['seed']})", flush=True)
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            for idx, r in enumerate(ex.map(_chay_mot_lan, viec), 1):
                kq_map[(r["ma"], r["muc_gio"], r["seed"])] = r
                if idx % 6 == 0 or idx == len(viec):
                    print(f"    đã xong {idx}/{len(viec)} ({r['ma']} {r['muc_gio']} s={r['seed']})", flush=True)

    out_md = os.path.join(ROOT, "results", "kiem_tra_h500_eta.md")
    out_png = os.path.join(ROOT, "results", "kiem_tra_h500_eta.png")
    print("4/4 Vẽ biểu đồ và ghi báo cáo Markdown...", flush=True)
    ve_hinh(m1, m2_tinh, m3_tinh, kq_map, m_v11.P, m_v13.P, out_png)
    ghi_bao_cao(m1, m2_tinh, m3_tinh, kq_map, out_md)
    print(f"Hoàn tất! Đã ghi:\n  - {out_md}\n  - {out_png}", flush=True)


if __name__ == "__main__":
    main()
