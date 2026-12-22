import numpy as np
import pytest

from sim.bo_linh_kien import tao_uav
from sim.fuel_cell import FuelCell, FuelCellParams
from sim.model import HybridUAV


@pytest.mark.parametrize("bo,khung,m", [("A", 8.0, 13.653), ("A", 11.0, 16.653), ("B", 8.0, 13.668), ("B", 11.0, 16.668)])
def test_khoi_luong(bo, khung, m):
    assert tao_uav(bo, khung).P["mass"] == pytest.approx(m, abs=0.002)


@pytest.mark.parametrize("bo,p", [("A", 800.0), ("B", 500.0)])
def test_cong_suat_pin_nhien_lieu(bo, p):
    fc = FuelCell(FuelCellParams(**tao_uav(bo).H["fuel_cell"]))
    assert fc.p_max == pytest.approx(p, rel=2e-3)
    assert fc.power(fc.current_for_power(0.6 * p)) == pytest.approx(0.6 * p, rel=1e-3)


def test_bo_goc_khong_doi():
    a, b = tao_uav("goc"), HybridUAV()
    assert a.P["mass"] == b.P["mass"] and a.H == b.H


def test_bay_bang_trong_gioi_han():
    for bo in "AB":
        for khung in (8.0, 11.0):
            t = tao_uav(bo, khung).reset(Va=25.0)
            assert t["within_limits"] and np.degrees(abs(t["u"][0])) < 27.5
