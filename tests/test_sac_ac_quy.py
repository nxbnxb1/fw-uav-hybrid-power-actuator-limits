"""Sạc ắc quy phải theo datasheet A123: điện áp cell không vượt mức sạc CCCV, dù EMS đòi sạc liên tục."""
import numpy as np

from sim.bo_linh_kien import tao_uav


def _sac(them=None, giay=600.0, dt=0.1):
    """Đòi sạc 5 kW liên tục từ SOC 0,80; trả về (điện áp cell lớn nhất, SOC cuối)."""
    m = tao_uav("A", 11.0, them=them)
    m.reset(Va=25.0)
    v = []
    for _ in range(int(giay / dt)):
        lo, _ = m.pt.bat_power_limits()
        p = max(-5000.0, lo)
        i = m.bat.current_for_power(p)
        v.append(m.bat.voltage(i) / m.H["battery"]["n_s"])
        m.bat.step(i, dt)
    return max(v), m.bat.soc


def test_dien_ap_sac_khong_vuot_datasheet():
    v, soc = _sac()
    assert v <= 3.6 + 1e-6
    assert 0.80 < soc <= 0.90 + 1e-3                     # vẫn sạc được, chỉ chậm lại khi gần đầy


def test_bo_gioi_han_dien_ap_thi_vuot():
    """Không có giới hạn điện áp thì cell vượt 3,8 V: đây là lỗi mô hình trước ngày 23/12/2026."""
    v, _ = _sac(them={"battery.v_chg_max_cell": 99.0})
    assert v > 3.8


def test_khong_doi_gioi_han_xa():
    a, b = tao_uav("A", 11.0), tao_uav("A", 11.0, them={"battery.v_chg_max_cell": 99.0})
    for m in (a, b):
        m.reset(Va=25.0)
    assert np.isclose(a.pt.bat_power_limits()[1], b.pt.bat_power_limits()[1])
