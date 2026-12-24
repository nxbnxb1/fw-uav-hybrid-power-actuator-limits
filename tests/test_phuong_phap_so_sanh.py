"""Kiểm tra tự động cho 5 phương pháp so sánh B1, B3, B2, B4a, B4b: công thức so với bài gốc và các phép bay đơn giản biết trước đáp số."""
import os
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim import nmpc_98
from sim.bo_linh_kien import tao_uav
from sim.dan_duong import QuanSatGio67, gia_toc_ban_kinh_91, he_so_67
from sim.duong_bay import CungTron, DoanThang, DuongBay, chay_duong_bay
from sim.gio import Gio
from sim.mav import derivatives, forces_moments, rk4
from sim.mpc_157 import buoc_157, du_doan_157
from sim.phuong_phap_so_sanh import PHUONG_PHAP, tao_bo

warnings.simplefilter("ignore")
G = 9.81


# ---------------------------------------------------------------------------------------------------------- B1 [156]
@pytest.mark.parametrize("lech, mong", [(0.0, 0.0), (30.0, -1.0), (-30.0, 1.0)])
def test_cong_thuc_L1(lech, mong):
    """(1) của bài [156] trên đường thẳng, lặng gió: sinη = lệch/L1 nên a = 2V²·lệch/L1², nghiêng về phía đường; φ = arctan(a/g)."""
    uav, V, L1 = tao_uav("A", 11.0), 24.0, 90.0
    t = uav.reset(Va=V)
    b = tao_bo("B1", L1=L1)(uav.P, t, dict(phi_max=np.radians(45.0), theta_max=np.radians(20.0)))
    x, duong = t["x"].copy(), DuongBay("T", "thử", [DoanThang([0, 0], [2000, 0], 100, 100, V)])
    x[:2] = 500.0, lech
    phi, va = b.dan_duong(x, t["aux"], duong.cap_nhat(x[0], x[1]), duong, 0.01)
    assert abs(phi - mong * np.arctan(2.0 * V ** 2 * abs(lech) / L1 ** 2 / uav.P["g"])) < 2e-3 and va == V, np.degrees(phi)


# ---------------------------------------------------------------------------------------------------------- B3 [91]
@pytest.mark.parametrize("lam", [1, -1])
def test_dong_hoc_ban_kinh_bai_91(lam):
    """d̈ = d·ϕ̇² − λg·cosψ̃·cosγ·tanφ so với đạo hàm số của chuyển động thật trong gió đều, cả hai chiều quay."""
    V, w, gam, phi, psi, p, e = 24.0, np.array([6.1, 5.2]), 0.05, np.radians(28.0), 1.1, np.array([200.0, 150.0]), 1e-5
    v = lambda a: V * np.cos(gam) * np.array([np.cos(a), np.sin(a)]) + w

    def d_cham(dt):
        q, a = p + dt * v(psi), psi + dt * G * np.tan(phi) / V
        return q @ v(a) / np.linalg.norm(q)
    d, v0 = np.linalg.norm(p), v(psi)
    pha = (p[0] * v0[1] - p[1] * v0[0]) / d ** 2
    lech = psi - np.arctan2(p[1], p[0]) - lam * 0.5 * np.pi
    assert abs(gia_toc_ban_kinh_91(d, pha, lam, lech, gam, phi, G) - (d_cham(e) - d_cham(-e)) / (2 * e)) < 1e-4


# ---------------------------------------------------------------------------------------------------------- B2 [67]
def test_he_so_67():
    """r = 0 cho (10/3, 5/2), r = 1 cho (15, 6): giải tay bằng phân số từ (12)–(15)."""
    assert np.allclose(he_so_67(0, 1.0), (10 / 3, 2.5)) and np.allclose(he_so_67(1, 1.0), (15.0, 6.0))
    assert np.allclose(he_so_67(1, 20.0), (15 / 400, 6 / 20))


def test_quan_sat_gio_67():
    """Gió đều 8 m/s bật lên từ một ước lượng ban đầu sai 5 m/s: bản sửa hội tụ hẳn, bản in dao động mãi."""
    con = {}
    for ban_in in (False, True):
        q, p = QuanSatGio67(ban_in=ban_in), np.zeros(2)
        khi, gio = np.array([24.0, 0.0]), np.array([3.0, 8.0])
        sai = []
        for k in range(4000):
            w, _ = q.cap_nhat(p, khi, khi + gio * (1.0 if k else 0.4), 0.01)
            p = p + 0.01 * (khi + gio)
            sai.append(np.max(np.abs(w - gio)))
        con[ban_in] = max(sai[-1000:])
    assert con[False] < 0.02 < 0.05 < con[True] < 0.5, con


# --------------------------------------------------------------------------------------------------------- B4a [157]
def test_dao_ham_mo_hinh_157():
    """Đạo hàm giải tích (57)–(61) so với sai phân, cả khi κ = 0 (chỗ phụ lục của bài in sai dấu)."""
    r = np.random.default_rng(1)
    N, p0, nhieu, cg = 14, np.array([10.0, -20.0]), np.array([3.0, -7.0]), np.full(14, 0.998)
    for kap in (np.zeros(N), r.uniform(-0.4, 0.4, N), np.where(np.arange(N) % 2, 0.3, 0.0)):
        V = r.uniform(22.0, 30.0, N)
        p, D = du_doan_157(p0, 0.7, V, kap, cg, nhieu, 1.0)
        q, chi = p0.copy(), 0.7
        for i in range(N):                                          # chuỗi dự đoán đúng bằng đi từng bước (6)–(9)
            q = q + buoc_157(V[i], cg[i], kap[i], chi, 1.0) + nhieu
            chi += kap[i]
            assert np.allclose(p[:, i], q)
        for j in range(2 * N):
            dV, dk = np.zeros(N), np.zeros(N)
            (dk if j % 2 else dV)[j // 2] = 1e-5
            so = (du_doan_157(p0, 0.7, V + dV, kap + dk, cg, nhieu, 1.0)[0] - du_doan_157(p0, 0.7, V - dV, kap - dk, cg, nhieu, 1.0)[0]) / 2e-5
            assert np.max(np.abs(so - D[:, :, j])) < 1e-5


# ---------------------------------------------------------------------------------------------------------- B4b [98]
def test_mo_hinh_nmpc_trung_mo_hinh_mo_phong():
    """dong_hoc (tính nhiều điểm một lúc) phải trùng sim/mav.py ở các trạng thái ngẫu nhiên, có gió."""
    P, r = tao_uav("A", 11.0).P, np.random.default_rng(2)
    M = 40
    X = np.vstack([r.uniform(-500, 500, (3, M)), r.uniform(18, 32, M), r.uniform(-4, 4, (2, M)), r.uniform(-0.8, 0.8, M), r.uniform(-0.3, 0.3, M),
                   r.uniform(-3, 3, M), r.uniform(-0.6, 0.6, (3, M))])
    D = np.vstack([r.uniform(-0.45, 0.45, (3, M)), r.uniform(0.0, 1.0, M)])
    w = np.array([4.0, -7.0, 0.5])
    F = nmpc_98.dong_hoc(P, X, D, w, np.zeros(4))
    for j in range(M):
        fm, _ = forces_moments(P, X[:, j], D[:, j], P["V_max"], w)
        assert np.allclose(F[:, j], derivatives(P, X[:, j], fm), rtol=1e-9, atol=1e-9)


def test_du_doan_nmpc_sat_mo_phong():
    """Một bước 0,1 s của mô hình dự đoán (RK4, 2 bước con, có bộ giảm chấn hướng) so với mô phỏng bước 0,001 s."""
    uav = tao_uav("A", 11.0)
    P, t = uav.P, uav.reset(Va=24.0)
    w, U, xi = np.array([0.0, 5.0, 0.0]), np.array([0.5, -0.4, 0.2]), 0.0
    b = PHUONG_PHAP["B4b"](P, t, dict(phi_max=np.radians(45.0), theta_max=np.radians(20.0)))
    dr0, kr, pw = b.giam
    x, d = t["x"].copy(), t["u"].copy()
    x[6], x[9], x[11] = 0.4, 0.5, 0.2
    y, z = x.copy(), d.copy()
    for k in range(100):
        z[2] = dr0 + kr * (y[11] - pw * xi)
        y = rk4(P, y, np.array([z[0] + 5e-4 * U[0], z[1] + 5e-4 * U[1], z[2], z[3] + 5e-4 * U[2]]), P["V_max"], 0.001, w)
        z[[0, 1, 3]] += 0.001 * U
        xi += 0.001 * (y[11] - pw * xi)
    X = np.concatenate([x, [d[0], d[1], 0.0, d[3]], [100.0, 24.0]])
    Y = b._mot_buoc(X, np.append(U, 2.0), w)
    assert np.max(np.abs(Y[:12] - y) / np.array([1, 1, 1, 1, 1, 1, 0.1, 0.1, 0.1, 1, 1, 1])) < 0.01, Y[:12] - y
    assert abs(Y[14] - xi) < 1e-3 and np.allclose(Y[[12, 13, 15]], d[[0, 1, 3]] + 0.1 * U) and np.allclose(Y[16:], [102.41, 24.2])


def test_dao_ham_nmpc():
    """A, B của _tuyen_tinh và J của _phan_du phải là đạo hàm thật: so với sai phân hai phía của chính hàm gốc."""
    from sim.duong_bay import tao_duong_bay
    uav = tao_uav("A", 11.0)
    P, t = uav.P, uav.reset(Va=24.0)
    b, w, r = PHUONG_PHAP["B4b"](P, t, dict(phi_max=np.radians(45.0), theta_max=np.radians(20.0))), np.array([2.0, 5.0, 0.0]), np.random.default_rng(3)
    N, duong = b.N, tao_duong_bay("P5", k_h=1.5)
    X = np.tile(np.concatenate([t["x"], [t["u"][0], t["u"][1], 0.0, t["u"][3]], [0.0, 24.0]])[:, None], (1, N + 1))
    X[3:12] += r.uniform(-0.2, 0.2, (9, N + 1))
    X[16] = np.linspace(303.7, 911.3, N + 1)                      # không nút nào nằm đúng chỗ nối, nơi độ cong nhảy bậc
    U = r.uniform(-0.3, 0.3, (4, N))
    _, A, B = b._tuyen_tinh(X, U, w)
    _, J, _, _, _, _ = b._phan_du(X, w, duong, 24.0)
    for i in range(18):
        e = np.zeros((18, 1))
        e[i] = 1e-4 if i < 3 or i > 15 else 1e-5
        so = (b._mot_buoc(X[:, :N] + e, U, w) - b._mot_buoc(X[:, :N] - e, U, w)) / (2 * e[i])
        assert np.max(np.abs(so.T - A[:, :, i])) < 2e-3 * max(1.0, np.max(np.abs(so))), i
        rp, rm = b._phan_du(X + e, w, duong, 24.0)[0], b._phan_du(X - e, w, duong, 24.0)[0]
        assert np.max(np.abs((rp - rm) / (2 * e[i]) - J[:, :, i])) < 2e-3 * max(1.0, np.max(np.abs(J[:, :, i]))), i
    for i in range(4):
        e = np.zeros((4, 1))
        e[i] = 1e-4
        assert np.max(np.abs((b._mot_buoc(X[:, :N], U + e, w) - b._mot_buoc(X[:, :N], U - e, w)).T / 2e-4 - B[:, :, i])) < 2e-3


# ------------------------------------------------------------------------------------------------- bay thử, đáp số biết trước
def _bay(ma, doan, gio, **kw):
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo(ma, **kw), DuongBay("T", "thử", doan), gio=Gio("khong", Tend=200.0, wind_ned=(*gio, 0.0)), giu_log=True)
    assert k["hoan_thanh"] and not k["that_bai"], (ma, k["ly_do"], k["lech_max"], k["eh_max"], k["giai"])
    return k


@pytest.mark.parametrize("ma", list(PHUONG_PHAP))
def test_bat_lai_duong_trong_gio_ngang(ma):
    """Đường thẳng, gió ngang đều 10 m/s, xuất phát lệch 20 m: 25 s cuối phải nằm trên đường (không còn sai số tĩnh do gió)."""
    thang = [DoanThang([0, 0], [1400, 0], 100, 100, 24.0)]
    uav, d = tao_uav("A", 11.0), DuongBay("T", "thử", thang)
    d.trang_thai_dau = lambda: (0.0, 20.0, 100.0, 0.0, 24.0)
    k = chay_duong_bay(uav, tao_bo(ma), d, gio=Gio("khong", Tend=200.0, wind_ned=(0.0, 10.0, 0.0)), giu_log=True)
    cuoi = k["log"]["t"] > k["t_bay"] - 25.0
    assert k["hoan_thanh"] and not k["that_bai"], (ma, k["ly_do"], k["giai"])
    assert np.max(k["log"]["lech"][cuoi]) < 1.5 and k["eh_max"] < 6.0, (ma, np.max(k["log"]["lech"][cuoi]), k["eh_max"])


@pytest.mark.parametrize("ma", list(PHUONG_PHAP))
def test_gio_xuoi_giu_toc_do_khong_khi(ma):
    """Gió xuôi đều 10 m/s: tốc độ không khí giữ quanh 24 m/s, không tụt theo gió."""
    k = _bay(ma, [DoanThang([0, 0], [1500, 0], 100, 100, 24.0)], (10.0, 0.0))
    assert k["va_min"] > 23.0 and k["va_max"] < 25.0 and k["lech_max"] < 1.5, (ma, k["va_min"], k["va_max"], k["lech_max"])


@pytest.mark.parametrize("ma, lam", [*((m, 1) for m in PHUONG_PHAP), ("B3", -1), ("B2", -1)])
def test_bay_vong_trong_gio(ma, lam):
    """Hai vòng R = 200 m trong gió đều 7 m/s: vòng thứ hai lệch không quá 10 m và không chạm giới hạn cánh lái. B3 và B2 có dấu của chiều quay trong
    công thức nên bay cả hai chiều."""
    k = _bay(ma, [CungTron([0, 0], 200.0, lam, -0.5 * np.pi, 4 * np.pi, 120.0, 120.0, 24.0)], (0.0, 7.0))
    sau = k["log"]["s"] > 2 * np.pi * 200.0
    assert np.max(k["log"]["lech"][sau]) < 10.0 and k["t_cham"]["cánh lái độ cao"] == 0.0, (ma, np.max(k["log"]["lech"][sau]), k["t_cham"])


@pytest.mark.parametrize("ma", ["B2", "B4a"])
def test_uoc_luong_gio_dung(ma):
    """Gió đều (3; 8) m/s, đường có một cung 90°: gió mà B2 và B4a tự ước lượng phải đúng; với B4a, nhiễu của một bước 1 s bằng gió × 1 s."""
    giu = {}

    def tao(P, t0, lim):
        giu["bo"] = tao_bo(ma)(P, t0, lim)
        return giu["bo"]
    duong = DuongBay("T", "thử", [DoanThang([0, 0], [400, 0], 100, 100, 24.0), CungTron([400, 200], 200.0, +1, -0.5 * np.pi, 0.5 * np.pi, 100, 100, 24.0),
                                  DoanThang([600, 200], [600, 700], 100, 100, 24.0)])
    k = chay_duong_bay(tao_uav("A", 11.0), tao, duong, gio=Gio("khong", Tend=200.0, wind_ned=(3.0, 8.0, 0.0)))
    w = giu["bo"].qs.w if ma == "B2" else giu["bo"].nhieu
    assert k["hoan_thanh"] and np.max(np.abs(w - np.array([3.0, 8.0]))) < 0.5, w


@pytest.mark.parametrize("ma", list(PHUONG_PHAP))
def test_bay_thang_trong_gio_roi(ma):
    """Đường thẳng, gió ngang 7 m/s cộng gió rối mil_vua: gió giật không được làm luật dẫn đường tự đánh võng (B3 bản cũ lệch RMS khoảng 5 m vì lấy
    góc mũi làm hướng vận tốc)."""
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo(ma), DuongBay("T", "thử", [DoanThang([0, 0], [2000, 0], 100, 100, 24.0)]),
                       gio=Gio("mil_vua", Tend=200.0, seed=1, V=24.0, wind_ned=(0.0, 7.0, 0.0)), giu_log=True)
    assert k["hoan_thanh"] and not k["that_bai"] and k["lech_rms"] < 3.0 and k["eh_rms"] < 3.0, (ma, k["ly_do"], k["lech_rms"], k["lech_max"], k["eh_rms"], k["eh_max"])


@pytest.mark.parametrize("ma", list(PHUONG_PHAP))
def test_len_xuong_doc(ma):
    """Lên dốc 13 %, xuống dốc 16 % rồi lên lại, lặng gió, đủ giới hạn: lệch độ cao không quá 10 m. Bản cũ của vòng LQI không biết độ dốc nên khi xuống dốc
    19 % lệch cao tới 60 m; B4b cũ xuống dốc xong thì mắc kẹt ở ga 0. P5 leo × 2 dốc 13 %."""
    k = _bay(ma, [DoanThang([0, 0], [400, 0], 150, 150, 24.0), DoanThang([400, 0], [1000, 0], 150, 228, 24.0), DoanThang([1000, 0], [1600, 0], 228, 132, 24.0),
                  DoanThang([1600, 0], [2200, 0], 132, 210, 24.0), DoanThang([2200, 0], [2600, 0], 210, 210, 24.0)], (0.0, 0.0))
    assert k["eh_max"] < 10.0 and k["va_min"] > 21.0, (ma, k["eh_max"], k["va_min"])


@pytest.mark.parametrize("ma", list(PHUONG_PHAP))
def test_vao_cua_gat_khong_gio(ma):
    """Vào cung R = 75 m (nghiêng 38°) khi lặng gió: lệch ngang không quá 15 m, riêng B1 là 20 m vì luật L1 cắt cua khoảng L1²/(8R) = 17 m với L1 = 100 m.
    Gió mà B2, B4a tự ước lượng phải gần 0 (không coi góc tấn là gió)."""
    giu = {}

    def tao(P, t0, lim):
        giu["bo"] = tao_bo(ma)(P, t0, lim)
        return giu["bo"]
    k = chay_duong_bay(tao_uav("A", 11.0), tao, DuongBay("T", "thử", [DoanThang([0, 0], [400, 0], 100, 100, 24.0), CungTron([400, 75], 75.0, +1, -0.5 * np.pi, np.pi, 100, 100, 24.0),
                                                                    DoanThang([400, 150], [0, 150], 100, 100, 24.0)]), giu_log=True)
    assert k["hoan_thanh"] and not k["that_bai"] and k["lech_max"] < (20.0 if ma == "B1" else 15.0), (ma, k["ly_do"], k["lech_max"], k["eh_max"])
    if ma in ("B2", "B4a"):
        w = giu["bo"].qs.w if ma == "B2" else giu["bo"].nhieu
        assert np.max(np.abs(w)) < 0.5, w


def test_mpc_157_hoi_tu_khi_cham_45_do():
    """Cung R = 84 m, gió 10 m/s: lệnh nghiêng chạm 45° nhiều giây liền mà vòng lặp của B4a vẫn hội tụ ở hầu hết lần giải."""
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo("B4a"), DuongBay("T", "thử", [
        DoanThang([0, 0], [400, 0], 100, 100, 24.0), CungTron([400, 84], 84.0, +1, -0.5 * np.pi, 1.5 * np.pi, 100, 100, 24.0),
        DoanThang([316, 84], [316, -300], 100, 100, 24.0)]), gio=Gio("khong", Tend=200.0, wind_ned=(0.0, 10.0, 0.0)))
    assert k["giai"]["chua_hoi_tu"] <= 0.05 * k["giai"]["lan_giai"], k["giai"]


def test_nmpc_mat_nghiem_thi_theo_tiep_ke_hoach_cu(monkeypatch):
    """Bộ giải không ra nghiệm ba lần liền: chuỗi lệnh cũ vẫn dời tiếp nửa bước mỗi lần, không lặp lại mãi tốc độ cánh lái đầu tiên."""
    giu = {}

    def tao(P, t0, lim):
        giu["bo"] = tao_bo("B4b")(P, t0, lim)
        return giu["bo"]
    chay_duong_bay(tao_uav("A", 11.0), tao, DuongBay("T", "thử", [CungTron([0, 0], 120.0, +1, 0.0, np.pi, 100, 100, 24.0)]), t_max=3.0)
    b = giu["bo"]
    mong = b._doi(b._doi(b._doi(b.U)))
    monkeypatch.setattr(nmpc_98, "giai_qp", lambda *a: None)
    duong = DuongBay("T", "thử", [CungTron([0, 0], 120.0, +1, 0.0, np.pi, 100, 100, 24.0)])
    for lan in range(3):
        assert not b._giai(b.x_cu, b.gio.w, duong, 24.0, 0.01)
    assert np.allclose(b.U, mong) and np.allclose(b.u0, mong[:, 0])


def test_nmpc_dung_lai_ke_hoach(monkeypatch):
    """Một lần không ra nghiệm: dựng kế hoạch mới quanh trạng thái hiện tại rồi lặp, ra lại gần đúng kế hoạch đang có, ngay trong bước đó."""
    giu = {}

    def tao(P, t0, lim):
        giu["bo"] = tao_bo("B4b")(P, t0, lim)
        return giu["bo"]
    duong = DuongBay("T", "thử", [CungTron([0, 0], 120.0, +1, 0.0, np.pi, 100, 100, 24.0)])
    chay_duong_bay(tao_uav("A", 11.0), tao, duong, t_max=3.0)
    b, that, lan = giu["bo"], nmpc_98.giai_qp, []
    cu = b.X.copy()
    monkeypatch.setattr(nmpc_98, "giai_qp", lambda *a: lan.append(1) or (None if len(lan) == 1 else that(*a)))
    assert b._giai(b.x_cu, b.gio.w, duong, 24.0, 0.01) and 2 < len(lan) <= 16
    assert np.max(np.abs(b.X[:3] - cu[:3])) < 4.0 and np.degrees(np.max(np.abs(b.X[6:8] - cu[6:8]))) < 3.0      # kế hoạch cũ tính từ 0,05 s trước (1,2 m)


@pytest.mark.parametrize("ma", ["B4a", "B4b"])
def test_lap_lai_duoc_va_bo_giai_hoi_tu(ma):
    """Bay lại đúng chuyến đó phải ra đúng số cũ; bộ giải phải ra nghiệm ở mọi lần."""
    chay = lambda: _bay(ma, [DoanThang([0, 0], [400, 0], 100, 100, 24.0), CungTron([400, 140], 140.0, +1, -0.5 * np.pi, 0.5 * np.pi, 100, 110, 24.0),
                             DoanThang([540, 140], [540, 500], 110, 110, 24.0)], (0.0, 4.0))
    a, b = chay(), chay()
    assert np.array_equal(a["log"]["pn"], b["log"]["pn"]) and np.array_equal(a["log"]["de"], b["log"]["de"])
    assert a["giai"].get("chua_hoi_tu", 0) == 0 and a["giai"].get("khong_ra_nghiem", 0) == 0, a["giai"]


def test_nmpc_giu_dung_gioi_han_canh_lai(monkeypatch):
    """Ở cung rất gắt, mọi kế hoạch của B4b nằm trong giới hạn góc và tốc độ của cánh lái, ga, và điểm chạy không lùi. Đo trên kế hoạch, vì servo tự chặn lệnh
    nên góc cánh lái thật không cho thấy ràng buộc có hoạt động hay không."""
    vuot, giai, ch = [], nmpc_98.BoB4bNMPC98._giai, nmpc_98.CH

    def kiem(b, *a):
        ra = giai(b, *a)
        goc, lo, hi, toc = b.X[[12, 13, 15], 1:], b.goc_lo[ch, None], b.goc_hi[ch, None], b.toc_max[ch, None]
        vuot.append((np.max(goc - hi), np.max(lo - goc), np.max(np.abs(b.U[:3]) - toc), np.max(-b.X[17])))
        return ra
    monkeypatch.setattr(nmpc_98.BoB4bNMPC98, "_giai", kiem)
    k = chay_duong_bay(tao_uav("A", 11.0), tao_bo("B4b"), DuongBay("T", "gắt", [
        DoanThang([0, 0], [300, 0], 100, 100, 24.0), CungTron([300, 70], 70.0, +1, -0.5 * np.pi, np.pi, 100, 100, 24.0),
        DoanThang([300, 140], [0, 140], 100, 100, 24.0)]), gio=Gio("mil_vua", Tend=60.0, seed=1, V=24.0))
    assert k["giai"]["khong_ra_nghiem"] == 0 and len(vuot) > 500 and np.max(vuot) < 1e-5, (k["giai"], len(vuot), np.max(vuot, axis=0))
    assert np.max(np.array(vuot)[:, :3]) > -1e-4                                                                # có lúc kế hoạch chạm giới hạn, nếu không thì phép kiểm vô nghĩa
