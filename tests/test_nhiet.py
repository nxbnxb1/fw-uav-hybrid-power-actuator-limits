"""Kiểm tra tự động cho mô hình nhiệt linh kiện sim/nhiet.py và kiểm giới hạn nhiệt qua sim/kiem_gioi_han.py.
Chạy:  python tests/test_nhiet.py   (hoặc  pytest tests/)
"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.kich_ban import chay, lenh_doc
from sim.kiem_gioi_han import kiem
from sim.model import HybridUAV
from sim.nhiet import (
    KHOA_NHIET,
    MoHinhNhiet,
    NhietParams,
    SIEU_THAM_SO_NHIET,
    bang_kiem_nhiet,
    mo_phong_nhiet_tu_log,
    tom_tat_nhiet,
)


def test_sieu_tham_so_nhiet_khop_config():
    prm = NhietParams()
    assert prm == NhietParams.tu_config()
    for ten, (lo, hi, nom) in SIEU_THAM_SO_NHIET.items():
        assert lo < nom < hi and np.isclose(getattr(prm, ten), nom)


def test_tich_phan_nhiet_chinh_xac_va_doc_lap_dt():
    prm = NhietParams()
    m1 = MoHinhNhiet(prm, T0=prm.T_amb)
    m2 = MoHinhNhiet(prm, T0=prm.T_amb)
    for _ in range(1000):
        s1 = m1.step(40.0, 44.4, 1700.0, 35.0, 14.4, 10.0, 0.01)
    for _ in range(100):
        s2 = m2.step(40.0, 44.4, 1700.0, 35.0, 14.4, 10.0, 0.1)
    for k in KHOA_NHIET:
        assert np.isclose(s1[k], s2[k], atol=1e-10)
        assert s1[k] > prm.T_amb


def test_hau_kiem_nhiet_tren_nhiem_vu_chuan_va_canh_bao_qua_nhiet():
    warnings.simplefilter("ignore")
    uav = HybridUAV(dt=0.01)
    L, info = chay(uav, lenh=lenh_doc, Tend=200.0, wn_th=9.0)
    assert info["t_hong"] is None

    T_nom = mo_phong_nhiet_tu_log(L, prm=NhietParams.tu_uav(uav))
    tt_nom = tom_tat_nhiet(T_nom)
    for k in KHOA_NHIET:
        assert np.all(np.isfinite(T_nom[k])) and not tt_nom[k]["vuot"]
    vp_nom = kiem({**L, **T_nom}, bang=bang_kiem_nhiet())
    assert len(vp_nom.hong) == 0

    T_xau = mo_phong_nhiet_tu_log(L, prm=NhietParams.truong_hop_xau())
    vp_xau = kiem({**L, **T_xau}, bang=bang_kiem_nhiet(NhietParams.truong_hop_xau()))
    assert len(vp_xau.hong) == 0

    # Ở mức định mức 35 A (trong khoảng siêu tham số [30, 42] A), đầu xấu nhiệt phải bắt được cảnh báo quá nhiệt H-500 (> 65 °C)
    uav35 = HybridUAV(dt=0.01, overrides={"fuel_cell.i_max_stack": 35.0})
    L35, info35 = chay(uav35, lenh=lenh_doc, Tend=200.0, wn_th=9.0)
    assert info35["t_hong"] is None
    T_xau35 = mo_phong_nhiet_tu_log(L35, prm=NhietParams.truong_hop_xau())
    vp_xau35 = kiem({**L35, **T_xau35}, bang=bang_kiem_nhiet(NhietParams.truong_hop_xau()))
    assert any(v["khoa"] == "T_fc" for v in vp_xau35), "Trường hợp xấu ở 35 A phải phát hiện quá nhiệt stack H-500"


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print("đạt:", ten)
