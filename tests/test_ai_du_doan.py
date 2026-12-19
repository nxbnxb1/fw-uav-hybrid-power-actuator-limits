"""Kiểm tra tự động cho kịch bản rẽ góc (sim/re_goc.py) và mô hình AI (sim/ai_du_doan.py).
Chạy:  python tests/test_ai_du_doan.py   (hoặc  pytest tests/)"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.ai_du_doan import MoHinh, chon_phi, chon_phi_chi_phi, cat_goc, LUOI_PHI
from sim.re_goc import DuongBo, R_tu_phi, phi_tu_R, chay_goc, chay_thang, tuong_doi, CUA_SO


def test_hinh_hoc_cung_bo_90_do():
    """Rẽ trái 90°, R = 100 m: điểm vào/ra cung cách điểm góc R, tâm cách cả hai điểm đúng R, quay ngược chiều kim."""
    D = DuongBo(90.0, 100.0, trai=True)
    assert np.allclose(D.w1 - D.z1, [100, 0]) and np.allclose(D.z2 - D.w1, [0, -100])
    assert np.isclose(np.linalg.norm(D.c - D.z1), 100) and np.isclose(np.linalg.norm(D.c - D.z2), 100)
    assert D.lam == -1


def test_lech_duong_bo_va_gap_khuc():
    D = DuongBo(90.0, 100.0, trai=True)
    giua = D.c + 100 * (D.w1 - D.c) / np.linalg.norm(D.w1 - D.c)          # điểm giữa cung
    P = np.array([giua, D.w1])
    e = D.lech_duong_bo(P)
    assert e[0] < 1e-9 and np.isclose(e[1], 100 * (np.sqrt(2) - 1))
    ngoai, trong = D.lech_gap_khuc(np.array([D.w1 + [10.0, 0.0], giua]))      # bay quá góc 10 m; điểm giữa cung
    assert np.isclose(ngoai, 10.0) and np.isclose(trong, 100 * (1 - 1 / np.sqrt(2)))


def test_doi_R_phi():
    assert np.isclose(phi_tu_R(26.0, R_tu_phi(26.0, 30.0)), 30.0)


def test_chon_phi_lay_phi_lon_nhat_dat_nguong():
    """Mô hình giả: xác suất khó tăng theo φ (logistic quanh 30°): phải chọn φ lớn nhất có p < 0,2."""
    w = {"mu": [0] * 5, "sd": [1] * 5, "W": [[[0.0], [0.0], [0.5], [0.0], [0.0]]], "b": [[-15.0]], "cot": list("abcde")}
    mh = MoHinh(w)
    phi, p = chon_phi(mh, 26.0, 90.0, 1.0, 0.5)
    p_luoi = 1 / (1 + np.exp(-(0.5 * LUOI_PHI - 15)))
    assert p < 0.2 and phi == LUOI_PHI[np.nonzero(p_luoi < 0.2)[0][0]]


def test_chay_goc_nhe_nhang_khong_kho():
    """Rẽ 45° với cung rộng (φ_eq 12°) ở 27 m/s, không gió: bám được, không chạm giới hạn; cửa sổ chấm đúng chỗ."""
    warnings.simplefilter("ignore")
    k = chay_goc(27.0, 45.0, R_tu_phi(27.0, 12.0), "khong", 1)
    assert not k["kho"] and k["e_duong"] < 10 and k["t_gh_a"] == 0
    D = DuongBo(45.0, R_tu_phi(27.0, 12.0))
    assert abs((k["vet"][0] - D.z1) @ D.q0 + CUA_SO) < 0.5


def _mh_gia():
    """Mô hình giả: xác suất khó tăng theo φ (logistic quanh 30°)."""
    return MoHinh({"mu": [0] * 5, "sd": [1] * 5, "W": [[[0.0], [0.0], [0.5], [0.0], [0.0]]], "b": [[-15.0]],
                   "cot": list("abcde")})


def test_cat_goc_khop_hinh_hoc():
    """Cắt góc của cung bo bằng khoảng cách từ điểm giữa cung tới đường gấp khúc (đo bằng lech_gap_khuc)."""
    V, dchi, phi = 26.0, 90.0, 20.0
    D = DuongBo(dchi, R_tu_phi(V, phi), trai=True)
    giua = D.c + D.R * (D.w1 - D.c) / np.linalg.norm(D.w1 - D.c)
    assert np.isclose(D.lech_gap_khuc(giua[None, :])[1], cat_goc(V, dchi, phi))


def test_chon_phi_du_phong_va_chi_phi():
    """Vòng 2: không φ nào đạt ngưỡng thì giữ φ dự phòng; chi phí kỳ vọng: C = 0 lấy cung gắt nhất (cắt góc ít nhất),
    C rất lớn lấy φ có xác suất khó nhỏ nhất."""
    mh = _mh_gia()
    assert chon_phi(mh, 26.0, 90.0, 1.0, 0.5, p_sao=1e-12, du_phong=15.0)[0] == 15.0
    assert chon_phi_chi_phi(mh, 26.0, 90.0, 1.0, 0.5, C=0.0)[0] == max(LUOI_PHI)
    assert chon_phi_chi_phi(mh, 26.0, 90.0, 1.0, 0.5, C=1e9)[0] == min(LUOI_PHI)


def test_nhan_tuong_doi():
    """Không gió: nhãn tương đối trùng nhãn tuyệt đối (lần bay thẳng chỉ còn quá độ ban đầu cỡ mm). Có gió: lần bay thẳng giống hệt lần rẽ tới lúc vào cung, và
    phần khó do rẽ không vượt phần tuyệt đối."""
    warnings.simplefilter("ignore")
    for muc in ("khong", "bm_vua"):
        V, dchi, R = 26.0, 75.0, R_tu_phi(26.0, 30.0)
        k = chay_goc(V, dchi, R, muc, 7)
        t = chay_thang(V, muc, 7, True, k["L1"], k["Tend"])
        r = tuong_doi(k, t)
        assert np.isclose(t["log"]["h"][k["k0"]], k["log"]["h"][0]) and np.allclose(t["vet"][k["k0"]], k["vet"][0])
        assert r["t_gh_rel"] <= k["t_gh_a"] + k["t_toc_a"] + k["t_gh_e"] + 1e-9
        if muc == "khong":
            assert r["kho_rel"] == k["kho"] and not r["kho_thang"] and abs(r["e_rel"] - k["e_duong"]) < 0.05


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
