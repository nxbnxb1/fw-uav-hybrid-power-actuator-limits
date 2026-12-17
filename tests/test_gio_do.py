"""Kiểm tra tự động cho sim/gio_do.py (gió đo thật). Chạy:  python tests/test_gio_do.py   (hoặc  pytest tests/)"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.gio import chuoi_dryden
from sim.gio_do import doc_csv, khop_dryden, phat_lai, pho_dryden_u, _phan_chieu

FILE = os.path.join(os.path.dirname(__file__), "..", "data", "gio_do", "mhkit_uWind_80m.csv")


def test_pho_dryden_tich_phan_bang_phuong_sai():
    f = np.linspace(0, 200, 2_000_001)
    S = pho_dryden_u(f, 1.3, 80.0, 7.0)
    assert abs(np.trapezoid(S, f) / 1.3 ** 2 - 1) < 2e-3


def test_khop_lai_duoc_dryden_tong_hop():
    """Chuỗi Dryden tổng hợp ở điểm cố định (gió trung bình U, dài khoảng 340 L/U): khớp lại σ trong 10 %, L trung
    bình 4 chuỗi trong 30 % (thang của một chuỗi hữu hạn có sai số thống kê lớn)."""
    U, s, L, fs = 8.0, 1.5, 70.0, 5.0
    sig, Lk = [], []
    for seed in range(4):
        x = chuoi_dryden((s, 0, 0), (L, 1, 1), U, 3000.0, 1 / fs, np.random.default_rng(seed))[:, 0]
        k = khop_dryden(x + U, fs, f_khop=(0.001, 1.0), nperseg=4096)
        sig.append(k["sigma_pho"]); Lk.append(k["L_pho"])
        assert abs(k["sigma"] / s - 1) < 0.1
    assert abs(np.mean(sig) / s - 1) < 0.1 and abs(np.mean(Lk) / L - 1) < 0.3


def test_phan_chieu_lien_tuc():
    x = np.arange(5.0)
    assert np.array_equal(_phan_chieu(x, 12), [0, 1, 2, 3, 4, 4, 3, 2, 1, 0, 0, 1])


def test_phat_lai_dung_gia_thiet_taylor():
    """Máy bay ở thời điểm t gặp giá trị đo ở t·V/U; cùng dữ liệu cho cùng chuỗi; trung bình đã bị trừ."""
    do = doc_csv(FILE)
    assert len(do["u"]) == 30000 and abs(do["fs"] - 50) < 1e-6
    g = phat_lai(do, V=25.0, Tend=10.0, dt=0.01)
    U = do["u"].mean()
    t = 3.0
    from scipy import signal
    x = signal.detrend(do["u"], type="linear")
    assert abs(g(t)[1][0] - np.interp(t * 25.0 / U, do["t"], x)) < 1e-9
    assert np.all(g(t)[1][1:] == 0) and np.all(g(t)[0] == 0)
    assert np.array_equal(g.roi, phat_lai(do, V=25.0, Tend=10.0, dt=0.01).roi)


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
