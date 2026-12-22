"""Kiểm tra tự động cho sim/duong_bay.py (đường bay 3D P1–P5, tỉ lệ bán kính (V/24)², đo sai lệch đường ngang [m])."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.duong_bay import DUONG_BAY, tao_duong_bay, V_CHUAN


def test_chieu_dai_va_hinh_hoc_P1_den_P5():
    """Kiểm chiều dài tổng của P1–P4 khớp docs/KE_HOACH.md mục 3 (46 / 40,5 / 54 / 69 km) và P5 hợp lệ."""
    p1 = tao_duong_bay("P1", Va=24.0)
    p2 = tao_duong_bay("P2", Va=24.0)
    p3 = tao_duong_bay("P3", Va=24.0)
    p4 = tao_duong_bay("P4", Va=24.0)
    p5 = tao_duong_bay("P5", Va=24.0)

    assert 45_000.0 <= p1.L_tong <= 49_000.0, f"P1 = {p1.L_tong}"
    assert 39_500.0 <= p2.L_tong <= 41_500.0, f"P2 = {p2.L_tong}"
    assert 52_000.0 <= p3.L_tong <= 56_000.0, f"P3 = {p3.L_tong}"
    assert 68_000.0 <= p4.L_tong <= 72_000.0, f"P4 = {p4.L_tong}"
    assert 3_000.0 <= p5.L_tong <= 9_000.0, f"P5 = {p5.L_tong}"


def test_lien_tuc_C1_va_do_lech_duong():
    """Mọi đoạn liên tiếp trong P1–P5 đều khớp đầu–cuối (C⁰) và điểm trên đường có sai lệch 0 m; lệch d m đo đúng d m."""
    for ma in DUONG_BAY:
        d = tao_duong_bay(ma, Va=24.0)
        for i in range(len(d.cac_doan) - 1):
            p_end, _, _, _ = d.cac_doan[i].diem_tai(d.cac_doan[i].L)
            p_beg, _, _, _ = d.cac_doan[i + 1].diem_tai(0.0)
            assert np.linalg.norm(p_end - p_beg) < 1e-4, f"{ma} đứt đoạn tại {i}"
        pts = d.lay_mau_ve(buoc_m=150.0)
        e0 = d.lech_duong_m(pts[:, 0], pts[:, 1])
        assert np.max(e0) < 1e-6, f"{ma} điểm trên đường lại có lệch {np.max(e0)}"

    # Điểm dịch ngang đúng 25 m trên đoạn thẳng đầu tiên của P2
    p2 = tao_duong_bay("P2", Va=24.0)
    e = p2.lech_duong_m(np.array([1000.0, 2000.0]), np.array([25.0, -40.0]), idx_arr=np.array([0, 0]))
    assert np.allclose(e, [25.0, 40.0], atol=1e-9)


def test_ti_le_ban_kinh_theo_toc_do():
    """Đổi tốc độ V thì bán kính cung nhân đúng (V / 24)²."""
    p2_24 = tao_duong_bay("P2", Va=24.0)
    p2_30 = tao_duong_bay("P2", Va=30.0)
    r24 = next(d.R for d in p2_24.cac_doan if d.loai == "cung")
    r30 = next(d.R for d in p2_30.cac_doan if d.loai == "cung")
    assert abs(r30 / r24 - (30.0 / V_CHUAN) ** 2) < 1e-9


def test_quy_dao_theo_thoi_gian_va_nhin_truoc():
    p5 = tao_duong_bay("P5", Va=25.0)
    ref = p5.quy_dao_theo_thoi_gian(0.0, np.arange(0.0, 15.0, 1.0))
    assert ref.shape == (15, 6) and np.all(np.isfinite(ref))
    xy, h, t_vec, _, va = p5.diem_nhin_truoc(100.0, 120.0)
    assert np.isclose(np.linalg.norm(t_vec), 1.0) and va == 25.0 and h > 0.0


if __name__ == "__main__":
    test_chieu_dai_va_hinh_hoc_P1_den_P5()
    test_lien_tuc_C1_va_do_lech_duong()
    test_ti_le_ban_kinh_theo_toc_do()
    test_quy_dao_theo_thoi_gian_va_nhin_truoc()
    print("test_duong_bay đạt")
