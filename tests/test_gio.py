"""Kiểm tra tự động cho sim/gio.py. Chạy:  python tests/test_gio.py   (hoặc  pytest tests/)"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.gio import Gio, tham_so_mil, giat_1_cos, _bo_loc, KT


def test_tham_so_mil_o_50m():
    """Khớp phép tính của nhóm trong docs/tom_tat/113.md ở h = 50 m, mức nhẹ (u20 = 15 kt)."""
    s, L = tham_so_mil(50.0, 15 * KT)
    assert abs(L[0] - 202) < 1 and abs(L[2] - 50) < 1e-9
    assert abs(s[2] - 0.77) < 0.01 and abs(s[0] - 1.23) < 0.01 and abs(s[0] / s[2] - 1.59) < 0.01


def test_pho_bo_loc_trung_MIL():
    """|H(jω)|² = π·Φ(ω) với Φ(ω) = Φ(Ω = ω/V)/V là phổ một phía của MIL-F-8785C §3.7.1.2."""
    sigma, Lg, V = 1.3, 150.0, 25.0
    for kenh in range(3):
        A, B, C = _bo_loc(sigma, Lg, V, kenh)
        for w in [0.01, 0.1, 0.5, 2.0, 10.0]:
            H = (C @ np.linalg.solve(1j * w * np.eye(len(A)) - A, B))[0, 0]
            Om = w / V
            if kenh == 0:
                Phi = sigma ** 2 * (2 * Lg / np.pi) / (1 + (Lg * Om) ** 2) / V
            else:
                Phi = sigma ** 2 * (Lg / np.pi) * (1 + 3 * (Lg * Om) ** 2) / (1 + (Lg * Om) ** 2) ** 2 / V
            assert abs(abs(H) ** 2 / (np.pi * Phi) - 1) < 1e-9


def test_do_lech_chuan_dung_sigma():
    """Chuỗi dài (nhiều seed) có độ lệch chuẩn đúng σ trong 5 %, kể cả ngay từ đầu (không quá độ)."""
    g = [Gio("bm_vua", Tend=2000.0, dt=0.01, seed=s) for s in range(4)]
    r = np.vstack([x.roi for x in g])
    assert np.all(np.abs(r.std(axis=0) / np.array(g[0].sigma) - 1) < 0.05)
    dau = np.array([x.roi[0] for x in [Gio("bm_vua", Tend=1.0, seed=s) for s in range(400)]])
    assert np.all(np.abs(dau.std(axis=0) / np.array(g[0].sigma) - 1) < 0.15)


def test_cung_seed_cung_chuoi():
    a, b = Gio("mil_vua", Tend=20.0, seed=3), Gio("mil_vua", Tend=20.0, seed=3)
    c = Gio("mil_vua", Tend=20.0, seed=4)
    assert np.array_equal(a.roi, b.roi) and not np.array_equal(a.roi, c.roi)


def test_giat_1_cos():
    V, dm, vm = 25.0, 50.0, 3.0
    assert giat_1_cos(9.99, 10.0, vm, dm, V) == 0.0
    assert abs(giat_1_cos(10.0 + dm / 2 / V, 10.0, vm, dm, V) - vm / 2) < 1e-12
    assert abs(giat_1_cos(10.0 + dm / V, 10.0, vm, dm, V) - vm) < 1e-12
    g = Gio("khong", Tend=20.0).xung_1_cos(5.0, vm, dm, truc=2)
    assert abs(g(5.0 + dm / V)[1][2] - vm) < 1e-9 and abs(g(5.0 + 2 * dm / V + 0.5)[1][2]) < 1e-9


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
