"""Kiểm tra tự động cho sim/bo_dieu_khien_chuan.py (3 bộ điều khiển thông thường BM, kiểu PX4, MPC không ràng buộc)
và đường gấp khúc DuongZicZac. Chạy:  python tests/test_bo_dieu_khien_chuan.py  (hoặc pytest tests/)"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.bo_dieu_khien_chuan import BoLaiBM, BoLaiPX4, BoLaiMPCKhongRangBuoc, DuongZicZac
from sim.model import HybridUAV
from sim.powertrain import FrequencySplitEMS


def test_duong_zic_zac_hinh_hoc():
    """Đường chữ Z: w0=(0,0) -> w1=(220,0) -> w2 -> w3; khoảng cách trên chính đoạn thẳng phải bằng 0."""
    D = DuongZicZac(60.0, L1=220.0, L_giua=200.0)
    P = np.array([D.w[0], D.w[1], 0.5 * (D.w[1] + D.w[2]), D.w[2]])
    assert np.allclose(D.lech_duong(P), 0.0, atol=1e-12)
    assert np.isclose(D.lech_duong(np.array([[100.0, 25.0]]))[0], 25.0, atol=1e-12)


def test_ba_bo_dieu_khien_bay_on_dinh_danh_dinh():
    """Cả 3 bộ điều khiển (BM, PX4, MPC_khong_rb) phải bay ổn định 15 s ở điều kiện danh định không gió:
    không mất kiểm soát, sai số độ cao < 10 m, sai số tốc độ < 3 m/s, không chạm thất tốc."""
    warnings.simplefilter("ignore")
    lenh = lambda t: dict(h=100.0 + min(max(t - 3.0, 0.0) * 1.0, 10.0), Va=25.0, chi=0.0)
    for ten, cls in (("BM", BoLaiBM), ("PX4", BoLaiPX4), ("MPC_khong_rb", BoLaiMPCKhongRangBuoc)):
        m = HybridUAV(dt=0.01, gioi_han_nguon=True)
        t0 = m.reset(Va=25.0, h=100.0)
        P = m.P
        lim = dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"]))
        ap = cls(P, t0, lim) if ten == "MPC_khong_rb" else cls(P, t0, lim, wn_th=9.0)
        ems = FrequencySplitEMS(m.pt)
        eh_max, eva_max, va_min = 0.0, 0.0, 999.0
        for k in range(1500):
            t = k * 0.01
            c = lenh(t)
            i_fc, p_b = ems.update(m.p_load_now(), 0.01)
            u, _ = ap(m.x, m.aux, c, 0.01)
            o = m.step(u, i_fc, p_b)
            eh_max = max(eh_max, abs(-o["x"][2] - c["h"]))
            eva_max = max(eva_max, abs(o["Va"] - c["Va"]))
            va_min = min(va_min, o["Va"])
        assert eh_max < 10.0, f"{ten}: eh_max={eh_max}"
        assert eva_max < 3.0, f"{ten}: eva_max={eva_max}"
        assert va_min > 20.0, f"{ten}: va_min={va_min}"


def test_ba_bo_dieu_khien_bam_duong_zic_zac_nhe():
    """Rẽ chữ Z nhẹ 15° không gió: cả BM, PX4 L1 và MPC_khong_rb đều bám gọn (lệch đường < 25 m)."""
    warnings.simplefilter("ignore")
    lenh = lambda t: dict(h=100.0, Va=25.0, chi=0.0)
    for ten, cls in (("BM", BoLaiBM), ("PX4", BoLaiPX4), ("MPC_khong_rb", BoLaiMPCKhongRangBuoc)):
        D = DuongZicZac(15.0, L1=150.0, L_giua=180.0)
        m = HybridUAV(dt=0.01, gioi_han_nguon=True)
        t0 = m.reset(Va=25.0, h=100.0)
        P = m.P
        lim = dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"]))
        ap = cls(P, t0, lim, duong=D) if ten == "MPC_khong_rb" else cls(P, t0, lim, wn_th=9.0, duong=D)
        ems = FrequencySplitEMS(m.pt)
        for k in range(2000):
            t = k * 0.01
            i_fc, p_b = ems.update(m.p_load_now(), 0.01)
            u, _ = ap(m.x, m.aux, lenh(t), 0.01)
            m.step(u, i_fc, p_b)
        e_max = float(np.max(D.lech_duong(np.array(D.vet))))
        assert e_max < 25.0, f"{ten}: e_max={e_max}"


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print("đạt:", ten)
