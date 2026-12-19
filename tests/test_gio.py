"""Kiểm tra tự động cho sim/gio.py. Chạy:  python tests/test_gio.py   (hoặc  pytest tests/)"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.gio import Gio, tham_so_mil, giat_1_cos, _bo_loc, KT, MUC, MUC_TAT_CA, khoang_p2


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


# Giá trị lưu từ bản sim/gio.py TRƯỚC khi thêm "tuy_chinh", k_sigma, k_L (commit f8cde98), để kiểm tương thích ngược:
# (tham số gọi, σ, L, {chỉ số mẫu: roi[chỉ số]}, tổng bình phương từng cột của roi).
_GIA_TRI_BAN_CU = [
    (dict(muc="mil_vua", Tend=20.0, seed=3),
     (2.129762872203744, 2.129762872203744, 1.5433320000000001), (262.7941371659983, 262.7941371659983, 100.0),
     {0: [4.346673769896848, 0.7046738120930308, 2.5974658121661633],
      333: [3.9208466184949606, 0.07120335436140324, 0.6540485536690743],
      2000: [1.8914206046392783, -1.0618239824416407, -1.6355406830863544]},
     [31799.61861704427, 1898.2834893841848, 3660.279451338324]),
    (dict(muc="bm_nhe", Tend=20.0, seed=1),
     (1.06, 1.06, 0.7), (200.0, 200.0, 50.0),
     {0: [0.3663192435886732, -0.5065432885966109, 2.14114943801717],
      333: [-1.4141731816247955, 0.2866939802426941, 0.3726919013999937],
      2000: [0.8872486791352783, 0.9092423660044916, -0.5429036736170366]},
     [2217.0863465739267, 1145.0730925332336, 1461.2052310206216]),
    (dict(muc="mil_nhe", Tend=20.0, dt=0.02, seed=7, V=30.0, h_ref=150.0),
     (0.958195873007317, 0.958195873007317, 0.7716660000000001), (287.18784233443364, 287.18784233443364, 150.0),
     {0: [0.0011787278703058973, 1.475430852125882, -0.8445075817022398],
      333: [-1.5346088461164495, 0.7531024668453137, 0.15887921685641898],
      1000: [-0.7476767461744301, -0.18654536230961583, -0.28759591860192585]},
     [3659.0759177213818, 609.0827246595746, 604.20396950416]),
]


def test_tuong_thich_nguoc():
    """Lời gọi cũ (không có tham số mới, hoặc k_sigma = k_L = 1) cho đúng σ, L và chuỗi như bản cũ cùng seed."""
    assert MUC == ["khong", "bm_nhe", "bm_vua", "mil_nhe", "mil_vua", "mil_manh"]
    assert MUC_TAT_CA == MUC + ["tuy_chinh"]
    for kw, sig, Lg, mau, ss in _GIA_TRI_BAN_CU:
        for g in (Gio(**kw), Gio(**kw, k_sigma=1.0, k_L=1.0)):
            assert tuple(g.sigma) == sig and tuple(g.L) == Lg
            for k, v in mau.items():
                assert np.allclose(g.roi[k], v, rtol=1e-9, atol=1e-12)
            assert np.allclose((g.roi ** 2).sum(axis=0), ss, rtol=1e-9)
    assert not np.any(Gio("khong", Tend=5.0, k_sigma=3.0).roi)          # không gió: hai hệ số không tác dụng


def test_tuy_chinh_cho_sigma_dung():
    """'tuy_chinh' lưu đúng σ, L; cùng σ, L, seed với 'bm_vua' thì cùng chuỗi; chuỗi dài có độ lệch chuẩn đúng σ."""
    sig, Lg = (0.34, 0.30, 0.23), (655.0, 695.0, 1033.0)
    g = Gio("tuy_chinh", Tend=10.0, sigma=sig, L=Lg, seed=2)
    assert g.sigma == sig and g.L == Lg
    a = Gio("tuy_chinh", Tend=20.0, seed=5, sigma=(2.12, 2.12, 1.4), L=(200.0, 200.0, 50.0))
    assert np.array_equal(a.roi, Gio("bm_vua", Tend=20.0, seed=5).roi)
    sig2 = (1.5, 0.8, 0.4)
    r = np.vstack([Gio("tuy_chinh", Tend=1500.0, seed=s, sigma=sig2, L=(120.0, 60.0, 30.0)).roi for s in range(3)])
    assert np.all(np.abs(r.std(axis=0) / np.array(sig2) - 1) < 0.05)


def test_k_sigma_nhan_dung_sigma():
    """k_sigma nhân σ và nhân đúng cả chuỗi (cùng seed), không đổi L; mil_nhe × 2 = mil_vua, × 3 = mil_manh."""
    goc = Gio("mil_vua", Tend=20.0, seed=3)
    for k in (0.0, 0.3, 2.5):
        g = Gio("mil_vua", Tend=20.0, seed=3, k_sigma=k)
        assert np.allclose(g.sigma, k * np.array(goc.sigma), rtol=1e-15) and g.L == goc.L
        assert np.allclose(g.roi, k * goc.roi, rtol=1e-12, atol=1e-14)
    nhe = lambda k: Gio("mil_nhe", Tend=20.0, seed=4, k_sigma=k)
    assert np.allclose(nhe(2.0).roi, Gio("mil_vua", Tend=20.0, seed=4).roi, rtol=1e-12, atol=1e-14)
    assert np.allclose(nhe(3.0).roi, Gio("mil_manh", Tend=20.0, seed=4).roi, rtol=1e-12, atol=1e-14)
    t = Gio("tuy_chinh", Tend=20.0, seed=1, sigma=(1.0, 0.5, 0.25), L=(100.0, 50.0, 20.0), k_sigma=2.0)
    assert np.allclose(t.sigma, (2.0, 1.0, 0.5), rtol=1e-15)


def test_k_L_doi_L_dung():
    """k_L nhân L, giữ σ; cùng chuỗi với 'tuy_chinh' có L đã nhân; tự tương quan kênh u ở trễ τ đúng exp(-V·τ/Lu)."""
    goc = Gio("bm_vua", Tend=20.0, seed=5)
    g = Gio("bm_vua", Tend=20.0, seed=5, k_L=0.25)
    assert g.L == (50.0, 50.0, 12.5) and g.sigma == goc.sigma and not np.array_equal(g.roi, goc.roi)
    t = Gio("tuy_chinh", Tend=20.0, seed=5, sigma=(2.12, 2.12, 1.4), L=(50.0, 50.0, 12.5))
    assert np.array_equal(g.roi, t.roi)
    V, dt, tau = 25.0, 0.01, 2.0                                       # Lu = 200·k_L m; τ = 2 s
    tre = int(round(tau / dt))
    for k_L in (0.25, 1.0):                                            # mong đợi e^-1 ≈ 0,37 và e^-0,25 ≈ 0,78
        u = Gio("bm_vua", Tend=1500.0, dt=dt, seed=9, V=V, k_L=k_L).roi[:, 0]
        rho = np.corrcoef(u[:-tre], u[tre:])[0, 1]
        assert abs(rho - np.exp(-V * tau / (200.0 * k_L))) < 0.1, (k_L, rho)


def test_tham_so_sai_bi_tu_choi():
    loi = [dict(muc="mil_vua", sigma=(1, 1, 1)), dict(muc="tuy_chinh", sigma=(1, 1, 1)),
           dict(muc="tuy_chinh", sigma=(1, -1, 1), L=(1, 1, 1)), dict(muc="tuy_chinh", sigma=(1, 1, 1), L=(1, 0, 1)),
           dict(muc="tuy_chinh", sigma=(1, 1), L=(1, 1, 1)), dict(muc="mil_vua", k_L=0.0),
           dict(muc="mil_vua", k_sigma=-1.0), dict(muc="khac")]
    for kw in loi:
        try:
            Gio(Tend=1.0, **kw)
        except ValueError:
            continue
        raise AssertionError(f"không báo lỗi với {kw}")


def test_khoang_p2():
    """Đầu khoảng P2 đúng số trong tóm tắt 134, 139 (100 m); đầu không có số ghi 'SIÊU THAM SỐ, chưa có nguồn'."""
    k = khoang_p2(100.0)
    s, Lg = k["sigma"], k["L"]
    assert s["duoi"]["gia_tri"] == (0.34, 0.30, 0.23) and "[139]" in s["duoi"]["nguon"]
    assert s["do_lon_nhat"]["gia_tri"] == (0.96, 0.84, 0.57) and "[134]" in s["do_lon_nhat"]["nguon"]
    assert Lg["duoi"]["gia_tri"] == (36.0, 20.0, 10.0) and "[134]" in Lg["duoi"]["nguon"]
    assert Lg["tren"]["gia_tri"] == (655.0, 695.0, 1033.0) and "[139]" in Lg["tren"]["nguon"]
    assert np.allclose(s["tren"]["gia_tri"], Gio("mil_manh", Tend=1.0, h_ref=100.0).sigma)
    assert s["tren"]["nguon"].startswith("SIÊU THAM SỐ, chưa có nguồn")
    for nhom in (s, Lg):
        for m in nhom.values():
            assert m["nguon"] and m["noi_dung"]
            if m["gia_tri"] is None:
                assert m["nguon"].startswith("SIÊU THAM SỐ, chưa có nguồn")
        assert all(a < b for a, b in zip(nhom["duoi"]["gia_tri"], nhom["tren"]["gia_tri"]))
    k["sigma"]["duoi"]["gia_tri"] = None                                    # sửa bản sao không ảnh hưởng lần gọi sau
    assert khoang_p2()["sigma"]["duoi"]["gia_tri"] == (0.34, 0.30, 0.23)


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
