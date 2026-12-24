"""Kiểm tra tự động cho sim/cham_that_bai.py (một cách chấm thất bại dùng chung)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.cham_that_bai import cham, thoi_gian_trong_cua_so

DT, BAO = 0.01, (np.radians(-5.0), np.radians(16.0))


def _chuyen(giay=100.0, **ghi_de):
    n = int(round(giay / DT))
    d = dict(t=np.arange(n) * DT, h=np.full(n, 100.0), h_c=np.full(n, 100.0), alpha=np.full(n, 0.05), bao_alpha=BAO)
    d.update(ghi_de)
    return d


def test_chuyen_tot_khong_bi_cham_hong():
    c = cham(**_chuyen(), lech_ngang=np.full(10000, 39.9), sai_huong_cuoi=14.9, phi=np.full(10000, 0.7))
    assert not c["that_bai"] and c["ly_do"] == [] and c["t_hong"] is None


def test_tung_ly_do_va_thoi_diem():
    n = 10000
    h = np.full(n, 100.0)
    h[4000:] = 79.0                                                 # thấp hơn 21 m từ giây 40
    c = cham(**_chuyen(h=h))
    assert c["ly_do"] == ["độ cao"] and abs(c["t_hong"] - 40.0) < 1e-9 and abs(c["eh"] - 21.0) < 1e-9
    e = np.zeros(n)
    e[2500] = 40.1
    assert cham(**_chuyen(), lech_ngang=e)["ly_do"] == ["lệch ngang"]
    assert cham(**_chuyen(), sai_huong_cuoi=15.1)["ly_do"] == ["hướng"]
    assert cham(**_chuyen(), bo_giai_dung=True)["ly_do"] == ["bộ giải"]
    assert cham(**_chuyen(), mat_ks=True)["ly_do"] == ["mất kiểm soát"]
    assert "mất kiểm soát" in cham(**_chuyen(phi=np.full(n, np.radians(91.0))))["ly_do"]
    assert cham(**_chuyen(h=h), lech_ngang=e)["ly_do"] == ["độ cao", "lệch ngang"]


def test_goc_tan_tinh_theo_cua_so_90_giay():
    """Mỗi 100 s có 0,3 s góc tấn ngoài bao bay: chuyến 600 s không hỏng dù cộng lại 1,8 s; dồn 0,6 s vào một lúc thì hỏng."""
    n = 60000
    a = np.full(n, 0.05)
    for k in range(6):
        a[k * 10000:k * 10000 + 30] = 0.3
    assert not cham(**_chuyen(600.0, alpha=a))["that_bai"]
    a[30000:30060] = 0.3
    c = cham(**_chuyen(600.0, alpha=a))
    assert c["ly_do"] == ["góc tấn"] and 300.0 < c["t_hong"] < 301.0
    b = np.full(9000, 0.05)
    b[::150] = 0.3                                                  # chuyến 90 s: cộng cả chuyến, như docs/BANG_CHUNG.md
    assert abs(thoi_gian_trong_cua_so(b > BAO[1], DT)[-1] - 0.6) < 1e-9
