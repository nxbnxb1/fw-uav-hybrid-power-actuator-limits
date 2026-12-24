"""Kiểm tra tự động cho sim/bo_dieu_khien_chuan.py (bộ điều khiển thông thường có bù rẽ & đường cung tròn chữ Z)."""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.bo_dieu_khien_chuan import BO_DIEU_KHIEN, DuongCungZ, BoLaiBM, BoLaiPX4, BoLaiMPCKhongRangBuoc
from sim.bo_linh_kien import tao_uav
from sim.ems_moi import CascadeEMS


def _chay_ngan(cls, duong=None, Tend=18.0):
    warnings.simplefilter("ignore")
    m = tao_uav("A", khung=11.0, dt=0.01)
    t0 = m.reset(Va=25.0, h=100.0)
    P = m.P
    lim = dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"]))
    ap = cls(P, t0, lim, duong=duong) if cls is BoLaiMPCKhongRangBuoc else cls(P, t0, lim, wn_th=9.0, duong=duong)
    ems = CascadeEMS(m.pt)
    N = int(round(Tend / 0.01))
    hs, vas, pns, pes = [], [], [], []
    t_mks = None
    for k in range(N):
        t = k * 0.01
        c = dict(h=100.0, Va=25.0, chi=0.0)
        i_fc, p_b = ems.update(m.p_load_now(), 0.01)
        u_cmd, _ = ap(m.x, m.aux, c, 0.01)
        try:
            o = m.step(u_cmd, i_fc, p_b)
        except RuntimeError:
            t_mks = t
            break
        hs.append(-o["x"][2]); vas.append(o["Va"]); pns.append(o["x"][0]); pes.append(o["x"][1])
    return np.array(hs), np.array(vas), np.column_stack([pns, pes]), t_mks


def test_ba_bo_bay_on_bo_a_khong_gio():
    """Cả 3 bộ điều khiển có bù rẽ đều giữ độ cao và tốc độ ổn định trên bộ A 16,65 kg ở bay bằng không gió."""
    for ten, cls in BO_DIEU_KHIEN.items():
        hs, vas, _, t_mks = _chay_ngan(cls, Tend=10.0)
        assert t_mks is None, f"{ten} mất kiểm soát ở bay bằng không gió"
        assert np.max(np.abs(hs - 100.0)) < 4.0, f"{ten} lệch độ cao quá lớn: {np.max(np.abs(hs - 100.0))}"
        assert np.max(np.abs(vas - 25.0)) < 2.0, f"{ten} lệch tốc độ quá lớn: {np.max(np.abs(vas - 25.0))}"


def test_duong_cung_z_hinh_hoc_va_bam_tron():
    """Đường chữ Z cung tròn R = 160 m trơn C¹: điểm mẫu nằm đúng trên đường (lệch = 0), cả 3 bộ bám tốt."""
    d = DuongCungZ(dchi_deg=60.0, R=160.0, L1=150.0, L_giua=160.0)
    wp = np.asarray(d.w)
    assert np.max(d.lech_duong(wp)) < 1e-9
    for ten, cls in BO_DIEU_KHIEN.items():
        dg = DuongCungZ(dchi_deg=60.0, R=160.0, L1=120.0, L_giua=160.0)
        hs, _, xy, t_mks = _chay_ngan(cls, duong=dg, Tend=25.0)
        assert t_mks is None, f"{ten} mất kiểm soát khi bám cung tròn R = 160 m"
        assert np.max(np.abs(hs - 100.0)) < 12.0, f"{ten} tụt độ cao quá nhiều khi rẽ (thiếu bù rẽ?)"
        assert np.max(dg.lech_duong(xy)) < 45.0, f"{ten} lệch đường quá lớn: {np.max(dg.lech_duong(xy)):.1f} m"


def test_doi_chung_tre_servo():
    """Đối chứng phải đúng cả hai vế: trễ servo 0,30 s thì bộ BM thất bại (chấm bằng sim/cham_that_bai.py), đưa trễ về 0,046 s trên đúng chuỗi gió đó thì đạt."""
    from scripts.chung_minh_hong import TRE_VE, bay
    a, b = (bay(("BM", "tre", 0.30, 1, ban)) for ban in ("đủ giới hạn", TRE_VE))
    assert a["that_bai"] and not b["that_bai"], (a["ly_do"], b["ly_do"])


if __name__ == "__main__":
    test_ba_bo_bay_on_bo_a_khong_gio()
    test_duong_cung_z_hinh_hoc_va_bam_tron()
    test_doi_chung_tre_servo()
    print("test_bo_dieu_khien_chuan đạt")
