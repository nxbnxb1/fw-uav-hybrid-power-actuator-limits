"""Sạc ắc quy phải khớp datasheet A123 ANR26650M1A (MD100001-02 tr. 1) và bus phải cân bằng công suất."""
import numpy as np
import pytest

from sim.battery import Battery, BatteryParams
from sim.bo_linh_kien import tao_uav


def _cell(soc0):
    c = tao_uav("A", 11.0).H["battery"]
    return Battery(BatteryParams(c["E0"], c["R"], c["K"], c["A"], c["B"], c["Q"]), soc0)


def test_sac_chuan_cua_hang():
    """Hãng: sạc 3 A tới 3,6 V (CCCV) trong 45 phút thì đầy. Bản in sai dấu của công thức sạc chỉ cho SOC 0,88."""
    b, dt = _cell(0.001), 1.0
    for _ in range(45 * 60):
        i = -min(3.0, max((3.6 - b.voltage(0.0)) / b.c["R"], 0.0))
        assert b.voltage(i) <= 3.6 + 1e-9
        b.step(i, dt)
    assert 0.95 < b.soc <= 1.0


@pytest.mark.parametrize("soc", np.linspace(0.3, 1.0, 15))
def test_dien_ap_sac_2C_huu_han(soc):
    """Sạc ổn định 2C ở mọi SOC từ 0,3 tới đầy: điện trở phân cực dương, hữu hạn; trong cửa sổ 0,3–0,9 cell không quá 3,6 V."""
    b = _cell(float(soc))
    b.i_star = -4.6
    v = b.voltage(-4.6)
    assert b.voltage(0.0, i_star=-1e-9) < v < 4.1
    if soc <= 0.9:
        assert v <= 3.6


def _sac(them=None, giay=600.0, dt=0.1):
    """Đòi sạc 5 kW liên tục từ SOC 0,80; trả về (điện áp cell lớn nhất, SOC cuối)."""
    m = tao_uav("A", 11.0, them=them)
    m.reset(Va=25.0)
    v = []
    for _ in range(int(giay / dt)):
        lo, _ = m.pt.bat_power_limits()
        i = m.bat.current_for_power(max(-5000.0, lo))
        v.append(m.bat.voltage(i) / m.H["battery"]["n_s"])
        m.bat.step(i, dt)
    return max(v), m.bat.soc


def test_gioi_han_dien_ap_sac():
    """Đặt giới hạn thấp hơn điện áp sạc 2C thì dòng sạc phải giảm để không vượt; mặc định 3,6 V thì không vượt."""
    for vmax in (3.6, 3.45):
        v, soc = _sac(them={"battery.v_chg_max_cell": vmax})
        assert v <= vmax + 1e-6
        assert 0.80 < soc <= 0.90 + 1e-3


def test_khong_doi_gioi_han_xa():
    a, b = tao_uav("A", 11.0), tao_uav("A", 11.0, them={"battery.v_chg_max_cell": 99.0})
    for m in (a, b):
        m.reset(Va=25.0)
    assert np.isclose(a.pt.bat_power_limits()[1], b.pt.bat_power_limits()[1])


@pytest.mark.parametrize("p_b_cmd", [-50.0, 0.0, 200.0])
@pytest.mark.parametrize("p_load", [20.0, 100.0, 600.0])
def test_bus_can_bang_khi_sieu_tu_day(p_load, p_b_cmd):
    """Siêu tụ đầy, pin nhiên liệu chạy tối đa: tổng công suất trên bus trừ tải phải bằng đúng phần thừa p_du ≥ 0."""
    m = tao_uav("A", 11.0)
    m.reset(Va=25.0)
    pt, e = m.pt, m.pt.prm.eta_conv
    pt.sc.v, pt.fc.i = pt.sc.v_max, pt.fc.i_max
    r = pt.step(p_load, pt.fc.i_max, p_b_cmd, 0.01)
    bus = e * r["p_fc"] + sum(e * p if p >= 0 else p / e for p in (r["p_b"], r["p_sc"]))
    assert r["short"] == 0.0 and r["p_du"] >= -1e-9
    assert bus - p_load == pytest.approx(r["p_du"], abs=1e-6)
