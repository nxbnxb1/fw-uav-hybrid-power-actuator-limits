"""Kiểm tra tự động cho sim/model.py. Chạy:  python tests/test_model.py   (hoặc  pytest tests/)"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV, SIEU_THAM_SO


def test_khoi_luong():
    m = HybridUAV()
    assert abs(m.m_add - 10.795) < 1e-3 and abs(m.P["mass"] - 21.795) < 1e-3      # H-500 V1.3 (docs/LUA_CHON.md mục L)
    m_v11 = HybridUAV(overrides={"mass.m_fc_stack": 2.52, "mass.m_fc_ctrl": 0.40})
    assert abs(m_v11.m_add - 9.718) < 1e-3 and abs(m_v11.P["mass"] - 20.718) < 1e-3


def test_trim_giu_nguyen():
    """Ở trim 23 m/s (trong dải 22,3-23,3 m/s mà FC cấp đủ và cánh lái không chạm giới hạn), giữ lệnh trim 5 s."""
    m = HybridUAV()
    t0 = m.reset(Va=23.0)
    assert t0["residual"] < 1e-8 and t0["within_limits"]
    i_fc = m.fc.i
    for _ in range(500):
        o = m.step(t0["u"], i_fc, 0.0)
    assert abs(o["Va"] - 23.0) < 0.05 and abs(-o["x"][2] - 100.0) < 0.2
    assert not o["power_limited"] and not o["sat_pos"].any()


def test_trim_ngoai_gioi_han():
    """Ở 22 m/s cánh lái độ cao cần -28,2 độ > 27,5 độ: phải có cảnh báo."""
    import warnings
    m = HybridUAV()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t0 = m.reset(Va=22.0)
    assert not t0["within_limits"] and len(w) == 1


def test_servo_tre_va_toc_do():
    """B1: lệnh bước 20° ở cánh lái độ cao -> đứng yên trong thời gian trễ, sau đó dốc đúng 178 độ/s."""
    m = HybridUAV()
    t0 = m.reset(Va=23.0)
    u = t0["u"].copy()
    d0 = m.act.d[0]
    u[0] = d0 + np.radians(20)
    de = []
    for _ in range(30):
        de.append(m.act.step(u[:3])[0])
    de = np.array(de) - d0
    n_delay = int(round(m.P["delay_servo"] / m.dt))
    assert np.all(de[:n_delay] == 0.0)
    slope = np.degrees(np.diff(de[n_delay - 1:n_delay + 5])) / m.dt
    assert np.allclose(slope, m.P["rate_max_deg_s"])


def test_ga_toc_do():
    """C2: lệnh ga nhảy 0,3 -> 1 thì ga tăng đúng 0,3 /s."""
    m = HybridUAV()
    m.reset(Va=23.0)
    m.thr.d = 0.3
    v = [m.thr.step(1.0) for _ in range(10)]
    assert np.allclose(np.diff([0.3] + v), m.P["throttle_slew"] * m.dt)


def test_pin_nhien_lieu():
    """H-500: 14,4 V ở 35 A theo sổ tay (sai số khớp < 0,2 V); dòng bị chặn tốc độ tăng và giới hạn mặc định bảo thủ 30 A."""
    m = HybridUAV()
    m.reset(Va=23.0)
    assert abs(m.fc.v_stack(35.0) - 14.4) < 0.2
    i0 = m.fc.i_cmd
    m.fc.step(100.0, m.dt)
    assert abs(m.fc.i_cmd - min(i0 + m.fc.prm.didt_max * m.dt, m.fc.i_max)) < 1e-12
    for _ in range(2000):
        m.fc.step(100.0, m.dt)
    assert abs(m.fc.i - 30.0) < 1e-6


def test_sieu_tham_so():
    for key, (lo, hi, nom) in SIEU_THAM_SO.items():
        assert lo <= nom <= hi
        m = HybridUAV(overrides={key: lo})
        sec, k = key.split(".")
        val = m.H[sec][k] if sec in m.H else m.P[k]
        assert val == lo, key
    try:
        HybridUAV(overrides={"actuators.khong_co": 1.0})
    except KeyError:
        pass
    else:
        raise AssertionError("khóa sai phải báo lỗi")


def test_rang_buoc():
    m = HybridUAV()
    m.reset(Va=23.0)
    C = m.constraints()
    assert np.isclose(C["delta_surface"][1], np.radians(27.5))
    assert np.isclose(C["alpha"][1], np.radians(16)) and np.isclose(C["phi"][1], np.radians(45))
    assert C["i_fc"] == (1.0, 30.0)


def test_cd_de_abs():
    """Mặc định cd_de_abs=True (BM Eq. 4.7): lệch cánh lái độ cao về cả âm lẫn dương đều làm TĂNG lực cản (giảm fx ở alpha=0)."""
    from sim.mav import forces_moments
    from sim.trim import state_from
    m = HybridUAV()
    x0 = state_from(25.0, alpha=0.0, theta=0.0, phi=0.0)
    fx0 = forces_moments(m.P, x0, (0.0, 0.0, 0.0, 0.0), m.bus["V_bus"])[0][0]
    fx_neg = forces_moments(m.P, x0, (-0.3, 0.0, 0.0, 0.0), m.bus["V_bus"])[0][0]
    fx_pos = forces_moments(m.P, x0, (+0.3, 0.0, 0.0, 0.0), m.bus["V_bus"])[0][0]
    assert fx_neg < fx0 and fx_pos < fx0 and np.isclose(fx_neg, fx_pos)
    m_lin = HybridUAV(overrides={"longitudinal.cd_de_abs": False})
    fx_neg_lin = forces_moments(m_lin.P, x0, (-0.3, 0.0, 0.0, 0.0), m_lin.bus["V_bus"])[0][0]
    assert fx_neg_lin > fx0                    # dạng cũ không |δe| giảm lực cản phi vật lý khi δe < 0


def test_reset_tinh_p_avionics():
    """reset() phải tính cả p_avionics vào công suất tải bus ban đầu của pin nhiên liệu."""
    m = HybridUAV()
    m.reset(Va=23.0)
    p_bus = m.p_load_now() / m.bus["eta_conv"]
    i_mong = m.fc.current_for_power(p_bus)
    assert abs(m.fc.i - i_mong) < 1e-6


def test_fuel_cell_i_max_42a():
    """Khi nâng i_max_stack = 42 A (quá đỉnh công suất ~35,21 A), p_max và current_for_power vẫn đơn điệu chính xác."""
    from sim.fuel_cell import FuelCell, FuelCellParams
    fc = FuelCell(FuelCellParams(i_max_stack=42.0))
    p_dinh = fc.p_max
    assert 480.0 < p_dinh < 520.0
    i_gan = fc.current_for_power(0.9 * p_dinh)
    assert i_gan <= 35.5
    assert abs(fc.power(i_gan) - 0.9 * p_dinh) < 0.05


def test_mo_hinh_nhiet_tich_hop():
    """HybridUAV(mo_hinh_nhiet=True) trả đủ 4 khóa nhiệt độ hữu hạn và không gây HỎNG ở bay trim ngắn."""
    m = HybridUAV(mo_hinh_nhiet=True)
    t0 = m.reset(Va=23.0)
    i_fc = m.fc.i
    for _ in range(100):
        o = m.step(t0["u"], i_fc, 0.0)
    for k in ("T_fc", "T_bat", "T_mot", "T_esc"):
        assert k in o and np.isfinite(o[k])


def test_autopilot_tu_bao_ve_wn():
    """Tùy chọn tu_bao_ve_wn=True chặn đảo dấu kp_th ở tốc độ cao (ví dụ 29 m/s với wn_th = 9 rad/s)."""
    from sim.autopilot import Autopilot
    m = HybridUAV()
    trim = m.reset(Va=29.0)
    lim = dict(phi_max=np.radians(45.0), theta_max=np.radians(20.0))
    ap_goc = Autopilot(m.P, trim, lim, wn_th=9.0, tu_bao_ve_wn=False)
    ap_bv = Autopilot(m.P, trim, lim, wn_th=9.0, tu_bao_ve_wn=True)
    assert ap_goc.kp_th > 0.0                  # bộ gốc đảo dấu tại 29 m/s
    assert ap_bv.kp_th < 0.0                   # bộ tự bảo vệ giữ đúng dấu âm


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("đạt:", name)
