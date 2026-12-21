"""Kiểm tra tự động cho thư viện EMS có nguồn sim/ems_moi.py (P1 bài 44, P2 bài 13, P3 bài 38).
Chạy:  python tests/test_ems_moi.py   (hoặc  pytest tests/)
"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.ems_moi import CascadeEMS, RuleBasedEMS, ECMSEMS, SIEU_THAM_SO_EMS, tao_ems, chay_voi_ems
from sim.kich_ban import KEYS, chi_tieu, lenh_doc
from sim.kiem_gioi_han import kiem
from sim.model import HybridUAV
from sim.powertrain import FrequencySplitEMS


def test_sieu_tham_so_ems_hop_le():
    assert len(SIEU_THAM_SO_EMS) >= 15
    for k, (lo, hi, nom, dv, ly_do) in SIEU_THAM_SO_EMS.items():
        assert lo <= nom <= hi, k
        assert dv and ly_do, k


def test_tao_ems_theo_ten_va_lop():
    warnings.simplefilter("ignore")
    m = HybridUAV()
    m.reset(Va=25.0)
    assert isinstance(tao_ems("P1", m.pt), CascadeEMS)
    assert isinstance(tao_ems("P2", m.pt), RuleBasedEMS)
    assert isinstance(tao_ems("P3", m.pt), ECMSEMS)
    assert isinstance(tao_ems("frequency_split", m.pt), FrequencySplitEMS)
    try:
        tao_ems("khong_ton_tai", m.pt)
    except KeyError:
        pass
    else:
        raise AssertionError("Tên EMS không tồn tại phải báo KeyError")


def test_ba_ems_nhiem_vu_chuan_khong_hong_va_giam_cat_ga():
    """Cả P1 (CascadeEMS), P2 (RuleBasedEMS) và P3 (ECMSEMS) chạy đủ 200 s nhiệm vụ chuẩn lenh_doc:
    không NaN, không mất kiểm soát, 0 vi phạm HỎNG datasheet, giữ cửa sổ SOC/SC, và giảm mạnh
    thời gian ga bị nguồn cắt so với FrequencySplitEMS mốc."""
    warnings.simplefilter("ignore")
    L_moc, info_moc = chay_voi_ems(HybridUAV(dt=0.01), FrequencySplitEMS, lenh=lenh_doc, Tend=200.0)
    ct_moc = chi_tieu(L_moc, info_moc)
    t_cat_moc = ct_moc["thời gian ga bị cắt do nguồn (s)"]
    assert t_cat_moc > 10.0

    for ten in ("P1", "P2", "P3"):
        L, info = chay_voi_ems(HybridUAV(dt=0.01), ten, lenh=lenh_doc, Tend=200.0)
        assert info["t_hong"] is None, f"{ten} bị mất kiểm soát"
        assert set(KEYS) <= set(L), f"{ten} thiếu khóa log"
        assert all(np.all(np.isfinite(L[k])) for k in KEYS), f"{ten} có NaN/Inf"
        vp = kiem(L)
        assert len(vp.hong) == 0, f"{ten} vượt giới hạn HỎNG: {vp.hong}"
        ct = chi_tieu(L, info)
        assert ct["thời gian ga bị cắt do nguồn (s)"] < 0.2 * t_cat_moc, (
            f"{ten} không giảm đủ cắt ga: {ct['thời gian ga bị cắt do nguồn (s)']} vs mốc {t_cat_moc}"
        )
        assert float(np.min(L["soc"])) >= 0.30 - 1e-6 and float(np.max(L["soc"])) <= 0.90 + 1e-6, ten
        assert float(np.min(L["v_sc"])) >= 25.0 - 0.5, ten


def test_ecms_he_so_phat_soc_bai_38():
    """Kiểm tra công thức k(SOC) = 1 - 0,6 * (SOC - 0,6) / 0,3 của bài 38."""
    warnings.simplefilter("ignore")
    m = HybridUAV()
    m.reset(Va=25.0)
    ems = ECMSEMS(m.pt)
    assert np.isclose(ems.he_so_phat_soc(0.60), 1.0)
    assert np.isclose(ems.he_so_phat_soc(0.90), 0.4)
    assert np.isclose(ems.he_so_phat_soc(0.30), 1.6)


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print("đạt:", ten)
