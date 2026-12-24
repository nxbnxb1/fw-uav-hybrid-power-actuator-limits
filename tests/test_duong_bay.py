"""Kiểm tra tự động cho sim/duong_bay.py: hình học P1–P5, các hàm lấy mẫu, và xuất phát trong gió."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.bo_linh_kien import tao_uav
from sim.duong_bay import (DUONG_BAY, R_P5, V_CHUAN, CungTron, DoanThang, DuongBay, _noi_bo_cung, chay_duong_bay, goc_nghieng_can, leo_can,
                           tao_duong_bay)
from sim.gio import Gio
from sim.phuong_phap_so_sanh import tao_bo


def test_chieu_dai():
    """P1–P4 theo docs/KE_HOACH.md mục 3; P5 khoảng 4,2 km."""
    for ma, lo, hi in (("P1", 45e3, 49e3), ("P2", 39.5e3, 41.5e3), ("P3", 52e3, 56e3), ("P4", 70.5e3, 71.5e3), ("P5", 4.1e3, 4.4e3)):
        assert lo <= tao_duong_bay(ma).L_tong <= hi, (ma, tao_duong_bay(ma).L_tong)


@pytest.mark.parametrize("ma", list(DUONG_BAY))
def test_khong_dut_khong_gay_huong(ma):
    """Mọi mối nối của mọi đường bay liên tục về vị trí, độ cao và hướng."""
    d = tao_duong_bay(ma)
    for i, (a, b) in enumerate(zip(d.cac_doan[:-1], d.cac_doan[1:])):
        pa, ha, ta, _ = a.diem_tai(a.L)
        pb, hb, tb, _ = b.diem_tai(0.0)
        assert np.linalg.norm(pa - pb) < 1e-6 and abs(ha - hb) < 1e-9, f"{ma}: đứt ở mối nối {i}"
        assert np.degrees(np.arccos(np.clip(ta @ tb, -1.0, 1.0))) < 1e-4, f"{ma}: gãy hướng ở mối nối {i}"


def test_P4_mot_tam():
    vong = [d for d in tao_duong_bay("P4").cac_doan if d.goc_quay > 7.0]
    assert [d.R for d in vong] == [245.0, 325.0, 165.0] and all(np.allclose(d.tam, 0.0) for d in vong)


def test_P5_moi_cung_cung_ban_kinh():
    for k in (1.0, 0.8, 0.6):
        cung = [d for d in tao_duong_bay("P5", k_R=k).cac_doan if d.loai == "cung"]
        assert np.allclose([d.R for d in cung], R_P5 * k) and abs(np.degrees(sum(d.goc_quay for d in cung)) - 600.5) < 0.1
    assert abs(goc_nghieng_can(140.0, 24.0, 10.0) - 40.1) < 0.05


def test_P5_do_doc_theo_k_h():
    """k_h nhân độ cao mà không đổi hình chiếu bằng; độ dốc đều giữa hai điểm mốc; tốc độ leo cần khớp số tính tay (1,61 và 2,15 m/s)."""
    a, b = tao_duong_bay("P5"), tao_duong_bay("P5", k_h=2.0)
    assert np.allclose(a.lay_mau_ve()[:, :2], b.lay_mau_ve()[:, :2]) and np.allclose(2 * (a.lay_mau_ve()[:, 2] - 120), b.lay_mau_ve()[:, 2] - 120)
    assert abs(np.max(a.lay_mau_ve(5.0)[:, 2]) - 210.0) < 0.5 and len({round(float(d.h_b - d.h_a) / d.L, 9) for d in a.cac_doan}) == 7
    assert abs(leo_can(a) - 1.607) < 0.01 and abs(leo_can(b) - 2 * leo_can(a)) < 1e-9 and abs(leo_can(a, (0.0, 10.0)) - 2.15) < 0.02
    doc = a.mau(np.arange(0.0, a.L_tong, 5.0))[3]
    assert -np.min(doc) <= np.max(doc) + 1e-9                       # đoạn hạ không dốc hơn đoạn leo, để leo × 2 không đòi hạ quá khả năng


def test_ban_kinh_khong_du_cho_thi_bao_loi():
    with pytest.raises(ValueError):
        _noi_bo_cung([(0, 0, 100), (300, 0, 100), (300, 300, 100)], 301.0, 24.0)
    with pytest.raises(ValueError):
        tao_duong_bay("P5", k_R=1.5)
    with pytest.raises(ValueError):
        tao_duong_bay("P1", Va=30.0)                                # hai dải cách 400 m không quay đầu được với R = 312 m


def test_ti_le_ban_kinh_theo_toc_do():
    r = [next(d.R for d in tao_duong_bay("P2", Va=v).cac_doan if d.loai == "cung") for v in (24.0, 30.0)]
    assert abs(r[1] / r[0] - (30.0 / V_CHUAN) ** 2) < 1e-9


@pytest.mark.parametrize("ma", list(DUONG_BAY))
def test_mau_dung_nhu_tung_doan(ma):
    """mau() tính nhiều điểm một lúc phải trùng diem_tai của từng đoạn; độ cong đúng là đạo hàm của hướng."""
    d = tao_duong_bay(ma)
    s = np.linspace(0.0, d.L_tong - 1e-6, 400)
    xy, h, t, dh, k = d.mau(s)
    for j in range(0, 400, 7):
        i = min(int(np.searchsorted(d.s_tich_luy, s[j], side="right")) - 1, len(d.cac_doan) - 1)
        p, hh, tt, dd = d.cac_doan[i].diem_tai(s[j] - d.s_tich_luy[i])
        assert np.allclose(xy[:, j], p, atol=1e-6) and abs(h[j] - hh) < 1e-8 and np.allclose(t[:, j], tt, atol=1e-9) and abs(dh[j] - dd) < 1e-12
    giua = 0.5 * (d.s_tich_luy[:-1] + d.s_tich_luy[1:])
    e = 1e-3
    a, b, tt = d.mau(giua + e), d.mau(giua - e), d.mau(giua)
    assert np.allclose((a[0] - b[0]) / (2 * e), tt[2], atol=1e-6)
    assert np.allclose((a[2] - b[2]) / (2 * e), tt[4] * np.array([-tt[2][1], tt[2][0]]), atol=1e-6)
    assert np.max(d.lech_duong_m(*d.mau(s[::5])[0])) < 1e-6
    xy2 = d.mau([d.L_tong + 100.0])[0][:, 0]                        # kéo dài đoạn cuối, không đứng yên ở điểm cuối
    assert np.linalg.norm(xy2 - d.mau([d.L_tong])[0][:, 0]) > 50.0


def test_diem_L1_cach_dung_L1():
    d = tao_duong_bay("P5")
    for s in np.linspace(0.0, d.L_tong - 200.0, 40):
        xy, _, t, _, _ = d.mau(s)
        for lech in (-25.0, 0.0, 25.0):
            p = xy[:, 0] + lech * np.array([-t[1, 0], t[0, 0]])
            assert abs(np.linalg.norm(d.diem_cach(p, s, 130.0) - p) - 130.0) < 0.05


def test_chieu_va_tien_theo_gio():
    d = tao_duong_bay("P5")
    s = np.linspace(50.0, d.L_tong - 50.0, 60)
    xy, _, t, _, _ = d.mau(s)
    p = xy + 15.0 * np.array([-t[1], t[0]])
    assert np.allclose(d.chieu(p, s + 12.0), s, atol=0.05)
    thang = DuongBay("T", "thẳng", [DoanThang([0, 0], [5000, 0], 100, 100, 24.0)])
    for gio, v in (((10.0, 0.0), 34.0), ((-10.0, 0.0), 14.0), ((0.0, 10.0), np.sqrt(24.0 ** 2 - 100.0))):
        assert np.allclose(thang.tien_theo_gio(0.0, [0.0, 5.0, 10.0], 24.0, gio), [0.0, 5 * v, 10 * v], rtol=1e-9)


def test_do_lech_duong():
    d = tao_duong_bay("P2")
    assert np.allclose(d.lech_duong_m(np.array([1000.0, 2000.0]), np.array([25.0, -40.0]), idx_arr=np.array([0, 0])), [25.0, 40.0], atol=1e-9)


def test_do_lech_duong_nhieu_vong():
    """P4, đang ở giữa các vòng lặp mà lệch ra ngoài 45 m thì phải đo ra 45 m ở mọi hướng; nửa vòng nối kề bên không được làm số đo nhỏ đi."""
    d = tao_duong_bay("P4")
    i = int(np.argmax([c.goc_quay if c.loai == "cung" else 0.0 for c in d.cac_doan]))
    s = np.linspace(d.s_tich_luy[i] + 1500.0, d.s_tich_luy[i + 1] - 1500.0, 500)
    xy, _, t, _, k = d.mau(s)
    p = xy - 45.0 * np.sign(k) * np.array([-t[1], t[0]])            # ra ngoài vòng
    idx = np.full(len(s), i)
    assert np.allclose(d.lech_duong_m(*p, idx_arr=idx, s_arr=s), 45.0, atol=1e-6)
    assert np.min(d.lech_duong_m(*p, idx_arr=idx)) < 20.0           # cách đo cũ, chỉ theo đoạn kề, đo thiếu


@pytest.mark.parametrize("gio", [(0.0, 10.0), (10.0, 0.0), (-10.0, 0.0)])
def test_xuat_phat_trong_gio_deu_khong_qua_do(gio):
    """Gió đều 10 m/s, không rối, bay thẳng: vì xuất phát đã chếch góc bù gió nên không lệch đường, không tụt độ cao, tốc độ giữ 24 m/s."""
    d = DuongBay("T", "thẳng", [DoanThang([0, 0], [900, 0], 100, 100, 24.0)])
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo("B1"), d, gio=Gio("khong", Tend=100.0, wind_ned=(*gio, 0.0)))
    assert k["hoan_thanh"] and not k["that_bai"]
    assert k["lech_max"] < 1.0 and k["eh_max"] < 1.0 and abs(k["va_min"] - 24.0) < 0.6 and abs(k["va_max"] - 24.0) < 0.6, k


def test_bay_vong_gio_deu():
    """Bay một vòng R = 245 m trong gió đều 7 m/s: hoàn thành, và phần trăm hoàn thành tính cả đoạn đang bay."""
    d = DuongBay("V", "vòng", [CungTron([0, 0], 245.0, +1, -0.5 * np.pi, 2 * np.pi, 100.0, 100.0, 24.0)])
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo("B1"), d, gio=Gio("khong", Tend=100.0, wind_ned=(0.0, 7.0, 0.0)))
    assert k["hoan_thanh"] and not k["that_bai"] and k["lech_max"] < 15.0, k
    d.reset()
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo("B1"), d, t_max=20.0)
    assert not k["hoan_thanh"] and 25.0 < k["hoan_thanh_pct"] < 36.0
