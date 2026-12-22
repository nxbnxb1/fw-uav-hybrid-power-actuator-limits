"""BẢN NHÁP. Kiểm tra tự động cho sim/monte_carlo.py. Chạy:  python tests/test_monte_carlo.py   (hoặc  pytest tests/)

Kiểm: IQM, phân vị và bootstrap trên dữ liệu biết trước; so sánh ghép cặp; dãy Sobol' đúng khoảng và cân bằng;
cùng seed thì cùng thiết kế và cùng kết quả mô phỏng (chạy ngắn 1 s cho nhẹ); công thức power analysis.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.monte_carlo import (iqm, phan_vi, bootstrap_ci, so_sanh_ghep_cap, diem_cai_thien, mau_sobol, bien_mac_dinh,
                             thiet_ke, CauHinh, chay_mot, chay_ghep_cap, so_lan_cho_do_rong, sd_can_tren,
                             so_lan_theo_bootstrap, so_lan_phat_hien, doan_dai_nhat, chan_doan_bo_moc)
from sim.model import SIEU_THAM_SO


def test_iqm_du_lieu_biet_truoc():
    assert iqm(np.arange(1, 9)) == 4.5                                   # bỏ 1, 2 và 7, 8 -> TB(3, 4, 5, 6)
    assert iqm([1, 2, 3, 4, 5, 6, 7, 1000]) == 4.5                       # một giá trị ngoại lai không ảnh hưởng
    x = np.random.default_rng(0).normal(size=(5, 37))
    from scipy.stats import trim_mean
    assert np.allclose(iqm(x, axis=-1), trim_mean(x, 0.25, axis=-1))    # giống cách tính của [118] (rliable)
    assert np.allclose(phan_vi(np.arange(101)), [25, 50, 75])


def test_bootstrap_hang_so_va_chuan():
    e, lo, hi = bootstrap_ci(np.full(20, 3.0), "iqm", B=500)
    assert e == lo == hi == 3.0
    x = np.random.default_rng(1).normal(2.0, 1.0, 2000)
    e, lo, hi = bootstrap_ci(x, "trung_binh", B=4000, seed=2)
    assert abs((hi - lo) / 2 / (1.96 / np.sqrt(2000)) - 1) < 0.1      # nửa độ rộng ≈ 1,96·σ/√n
    assert lo < 2.0 < hi


def test_bootstrap_do_phu():
    """Độ phủ của CI 95 % cho trung bình phân bố chuẩn, n = 40: trong [0,90; 0,99] qua 300 bộ dữ liệu."""
    rng = np.random.default_rng(3)
    phu = 0
    for k in range(300):
        _, lo, hi = bootstrap_ci(rng.normal(0.0, 1.0, 40), "trung_binh", B=1000, seed=k)
        phu += lo <= 0.0 <= hi
    assert 0.90 <= phu / 300 <= 0.99


def test_ghep_cap_dich_hang_so():
    b = np.random.default_rng(4).normal(10, 3, 16)
    a = b + 2.0
    r = so_sanh_ghep_cap(a, b, B=500)
    assert np.allclose(r["tb_d"], 2.0) and np.allclose(r["iqm_d"], 2.0)      # mọi cặp chênh đúng 2 -> CI suy biến
    assert r["p_tot_hon"][0] == 0.0                                           # nhỏ hơn là tốt: A luôn kém
    assert so_sanh_ghep_cap(a, b, nho_hon_la_tot=False, B=500)["p_tot_hon"][0] == 1.0
    # Ghép cặp hẹp hơn hẳn so với coi hai mẫu độc lập: SD(d) = 0 dù SD(a), SD(b) ≈ 3.
    assert r["sd_d"] < 1e-12


def test_diem_cai_thien_va_mat_kiem_soat():
    s = diem_cai_thien([1, 2, 3, 4], [2, 2, 1, 9], hong_a=[0, 0, 0, 1], hong_b=[0, 0, 0, 1])
    assert np.array_equal(s, [1.0, 0.5, 0.0, 0.5])
    s = diem_cai_thien([1, 1], [5, 5], hong_a=[1, 0], hong_b=[0, 1])      # hỏng là kém nhất
    assert np.array_equal(s, [0.0, 1.0])
    r = so_sanh_ghep_cap([1, 2, 3], [2, 3, 4], hong_a=[0, 0, 1], B=200)
    assert r["n_cap_dung"] == 2 and len(r["d"]) == 2 and r["n_hong_a"] == 1
    assert abs(r["ti_le_hong_a"][0] - 1.0 / 3.0) < 1e-12 and r["ti_le_hong_b"][0] == 0.0


def test_sobol_dung_khoang_va_can_bang():
    bien = bien_mac_dinh()
    assert [b[0] for b in bien] == list(SIEU_THAM_SO)
    X = mau_sobol(bien, 64, seed=5)
    assert X.shape == (64, len(bien))
    for j, (_, lo, hi) in enumerate(bien):
        assert np.all((X[:, j] >= lo) & (X[:, j] <= hi))
        o = np.floor((X[:, j] - lo) / (hi - lo) * 64).astype(int)
        assert np.array_equal(np.sort(o), np.arange(64))             # mỗi đoạn dài 1/64 có đúng một điểm


def test_cung_seed_cung_thiet_ke():
    bien = bien_mac_dinh()
    a, b, c = thiet_ke(bien, 8, 1, 10), thiet_ke(bien, 8, 1, 10), thiet_ke(bien, 8, 2, 10)
    assert [m.sieu_tham_so for m in a] == [m.sieu_tham_so for m in b]
    assert [m.sieu_tham_so for m in a] != [m.sieu_tham_so for m in c]
    assert [m.seed_gio for m in a] == list(range(10, 18))


def test_cung_seed_cung_ket_qua_va_ghep_cap():
    """Mô phỏng ngắn 1 s: cùng mẫu + cùng cấu hình -> cùng kết quả; hai cấu hình trong một mẫu dùng cùng seed gió."""
    tk = thiet_ke(bien_mac_dinh(), 2, 0, 3)
    A = CauHinh("A")
    kw = dict(muc_gio="mil_vua", Tend=1.0)
    r1, r2 = chay_mot(tk[0], A, **kw), chay_mot(tk[0], A, **kw)
    bo = lambda r: {k: v for k, v in r.items() if k != "thời gian chạy (s)"}
    assert str(bo(r1)) == str(bo(r2))
    rows = chay_ghep_cap(tk[:1], [A, CauHinh("B", {"actuators.rate_max_deg_s": 1e6}, False)], in_tien_do=False, **kw)
    assert rows[0]["seed_gio"] == rows[1]["seed_gio"] == 3
    assert rows[1]["actuators.rate_max_deg_s"] == tk[0].sieu_tham_so["actuators.rate_max_deg_s"]   # ghi lại giá trị mẫu


def test_power_analysis():
    assert so_lan_cho_do_rong(1.0, 1.959964 / 10) == 100                 # (z·σ/h)² = 10² = 100
    assert so_lan_theo_bootstrap(1.0, 16, 0.5) == 64                     # nửa độ rộng giảm theo 1/√n
    assert so_lan_phat_hien(1.0, 0.5) == 32                              # ((1,96 + 0,8416)/0,5)² = 31,4
    assert so_lan_phat_hien(1.0, 0.0) is None
    assert sd_can_tren(1.0, 16, 0.8) > 1.0
    # Kiểm bằng mô phỏng: lấy n theo công thức thì nửa độ rộng CI trung bình xấp xỉ mục tiêu.
    rng = np.random.default_rng(6)
    n = so_lan_cho_do_rong(2.0, 0.5)
    hw = [np.subtract(*bootstrap_ci(rng.normal(0, 2.0, n), B=1000, seed=k)[2:0:-1]) / 2 for k in range(50)]
    assert abs(np.mean(hw) / 0.5 - 1) < 0.1


def test_chan_doan_bo_moc():
    """kp_θ của chẩn đoán trùng kp_θ của sim/autopilot.py; ωn = 9 sai dấu khi k_J = 1 (√a_θ2 = 10), đúng khi k_J = 1,44."""
    import warnings
    from sim.model import HybridUAV
    from sim.autopilot import Autopilot
    for kJ in (1.0, 1.44):
        c = chan_doan_bo_moc({"mass.k_J": kJ}, wn_th=9.0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = HybridUAV(overrides={"mass.k_J": kJ})
            t0 = m.reset(Va=25.0)
        ap = Autopilot(m.P, t0, dict(phi_max=0.78, theta_max=0.35), wn_th=9.0)
        assert abs(c["kp_th"] - ap.kp_th) < 1e-12
    assert not chan_doan_bo_moc({"mass.k_J": 1.0})["hop_le"] and chan_doan_bo_moc({"mass.k_J": 1.44})["hop_le"]


def test_doan_dai_nhat():
    assert doan_dai_nhat(np.array([0, 1, 1, 0, 1, 1, 1, 0], bool), 0.01) == 0.03


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
