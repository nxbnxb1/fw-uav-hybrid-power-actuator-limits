"""Kiểm vòng giữ độ cao LQI (sim/giu_do_cao.py): lệnh không được phụ thuộc gió trung bình."""
import numpy as np
import pytest

from sim.bo_linh_kien import tao_uav
from sim.giu_do_cao import DocBMRe, DocLQI, DocLQIMatDat
from sim.mav import rot_v_to_b


def _dung(lop):
    m = tao_uav("A", 11.0)
    t0 = m.reset(Va=25.0, h=150.0)
    lim = dict(phi_max=np.radians(m.P["phi_max_deg"]), theta_max=np.radians(m.P["theta_max_deg"]))
    return lop(m.P, t0, lim), m.x.copy(), dict(t0["aux"])


def _trong_gio(x, gio_ned, psi=None):
    """Trạng thái có cùng vận tốc theo không khí với x, nhưng bay trong gió đều gio_ned [m/s, hệ NED] và hướng mũi psi."""
    y = np.array(x, dtype=float)
    v_khi = y[3:6].copy()
    if psi is not None:
        y[8] = psi
    y[3:6] = v_khi + rot_v_to_b(y[6], y[7], y[8]) @ np.asarray(gio_ned, dtype=float)
    return y


@pytest.mark.parametrize("gio", [(0.0, 10.0, 0.0), (-7.0, 4.0, 0.0), (10.0, 0.0, 0.0)])
def test_lqi_khong_phu_thuoc_gio_deu(gio):
    """Cùng trạng thái theo không khí thì lệnh cánh lái độ cao và ga phải như nhau, có gió đều hay không, kể cả sau khi đổi hướng."""
    ap0, x, aux = _dung(DocLQI)
    cmd = dict(h=-x[2], Va=25.0, chi=x[8])
    u0, _ = ap0(x, aux, cmd, 0.01)
    ap1, _, _ = _dung(DocLQI)
    for psi in (x[8], x[8] + np.pi / 2, x[8] + np.pi):               # bay thẳng, rồi đã rẽ 90° và 180° trong cùng luồng gió
        u1, _ = ap1(_trong_gio(x, gio, psi), aux, dict(cmd, chi=psi), 0.01)
        assert u1[0] == pytest.approx(u0[0], abs=1e-8)
        assert u1[3] == pytest.approx(u0[3], abs=1e-8)


def test_lqi_cu_bi_gio_deu_lam_lech():
    """Bản cũ (u, w theo mặt đất) coi gió xuôi 10 m/s là sai số tốc độ: lệnh lệch hẳn. Giữ test này để ghi lại lỗi đã sửa."""
    ap0, x, aux = _dung(DocLQIMatDat)
    cmd = dict(h=-x[2], Va=25.0, chi=x[8])
    u0, _ = ap0(x, aux, cmd, 0.01)
    ap1, _, _ = _dung(DocLQIMatDat)
    u1, _ = ap1(_trong_gio(x, (10.0, 0.0, 0.0)), aux, cmd, 0.01)
    assert abs(np.degrees(u1[0] - u0[0])) > 1.0 or abs(u1[3] - u0[3]) > 0.05


def test_loc_gio_bam_gio_deu():
    """Sau vài hằng số thời gian, gió ước lượng phải bằng gió đều thật."""
    ap, x, aux = _dung(DocLQI)
    gio = np.array([3.0, -8.0, 0.0])
    y = _trong_gio(x, gio)
    for _ in range(10):
        ap(y, aux, dict(h=-x[2], Va=25.0, chi=x[8]), 0.01)
    assert np.allclose(ap.w_loc, gio, atol=1e-6)


@pytest.mark.parametrize("lop", [DocLQI, DocBMRe])
def test_khong_co_toc_do_leo_thi_nhu_cu(lop):
    """Lệnh không kèm "leo" phải trùng tuyệt đối với leo = 0; kèm tốc độ leo thì ga tăng khi leo, giảm khi hạ."""
    ra = {}
    for leo in (None, 0.0, 2.0, -2.0):
        ap, x, aux = _dung(lop)
        cmd = dict(h=-x[2], Va=25.0, chi=x[8], **({} if leo is None else dict(leo=leo)))
        ra[leo] = ap(x, aux, cmd, 0.01)[0]
    assert np.array_equal(ra[None], ra[0.0]) and ra[-2.0][3] < ra[0.0][3] - 0.05 and ra[2.0][3] > ra[0.0][3] + 0.05, ra
