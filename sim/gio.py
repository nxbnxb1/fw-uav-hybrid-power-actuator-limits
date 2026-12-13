"""Gió cho nhiệm vụ mô phỏng (BẢN NHÁP, mức gió chưa chốt: LUA_CHON.md mục G, PHUONG_AN_DIEU_KHIEN.md quyết định 3).

Hai thành phần, cộng vào gust_body của HybridUAV.step (trục thân, như BM tr.63):
1. Gió rối Dryden. Phổ theo MIL-F-8785C §3.7.1.2 (bài 113, tóm tắt docs/tom_tat/113.md):
       Φu(Ω) = σu²·(2Lu/π) / [1 + (Lu Ω)²]
       Φv(Ω) = σv²·(Lv/π)·[1 + 3(Lv Ω)²] / [1 + (Lv Ω)²]²      (Φw cùng dạng với σw, Lw)
   Đổi sang tần số thời gian ω = V·Ω (giả thiết trường gió "đóng băng", V cố định), bộ lọc tạo hình cho nhiễu trắng
   cường độ 1 là
       Hu(s) = σu·√(2a) / (s + a),             a = V/Lu
       Hv(s) = σv·√(3a)·(s + a/√3) / (s + a)², a = V/Lv      (Hw tương tự)
   Hệ số √(2a), √(3a) do nhóm tính để phương sai đầu ra đúng bằng σ² và |H(jω)|² trùng phổ trên (kiểm trong
   tests/test_gio.py). Đây cũng là dạng hàm truyền BM mục 4.4 dùng.
   Rời rạc hóa chính xác (ma trận mũ, Van Loan) nên thống kê đúng với mọi bước dt; trạng thái đầu lấy ngẫu nhiên
   theo phân bố dừng nên không có đoạn quá độ ở đầu.
2. Giật rời rạc "1 − cos", MIL-F-8785C §3.7.1.3: v = (vm/2)(1 − cos(π x/dm)) với 0 ≤ x ≤ dm, x = V·(t − t0) là
   quãng đường bay từ lúc bắt đầu giật. Sau x > dm code giữ v = vm (dạng bậc); muốn một xung thì cộng hai giật
   ngược dấu (hàm xung_1_cos). CẦN ĐỐI CHIẾU LẠI đoạn x > dm trên bản quét MIL tr.48.

Mức gió (MUC):
    "khong"                       không gió
    "bm_nhe", "bm_vua"            bảng BM 4.1 ở độ cao thấp (LUA_CHON.md G1, G2): σu = σv = 1,06 / 2,12; σw = 0,7 / 1,4 m/s;
                                  Lu = Lv = 200 m, Lw = 50 m
    "mil_nhe", "mil_vua", "mil_manh"
                                  MIL-F-8785C §3.7.3.4 + Hình 10, 11 tại độ cao h_ref (10 ft < h < 1000 ft):
                                  σw = 0,1·u20; σu = σv = σw / (0,177 + 0,000823 h)^0,4; Lu = Lv = h / (0,177 + 0,000823 h)^1,2;
                                  Lw ≈ h (h tính bằng ft). u20 = 15 / 30 / 45 kt đọc trên Hình 9 (tom_tat/113).

Giới hạn của bản nháp: V và độ cao của bộ lọc cố định trong một lần chạy (không đổi theo tốc độ, độ cao tức thời);
chưa có gió trung bình theo cắt gió (§3.7.3.2) và xoay hướng gió (§3.7.3.3); chưa có thành phần quay (p, q, r) của gió.

Cách dùng:
    from sim.gio import Gio
    g = Gio("mil_vua", Tend=200.0, dt=0.01, seed=1)            # cùng seed -> cùng chuỗi gió cho mọi bộ điều khiển
    g.them_giat(t0=60.0, vm=3.0, dm=50.0, truc=2)               # thêm giật 1 − cos theo trục w
    L, info = chay(HybridUAV(dt=0.01), gio=g)
"""
import warnings

import numpy as np
from scipy.linalg import expm, solve_continuous_lyapunov

FT = 0.3048                 # m
KT = 0.514444               # m/s

BM_BANG_4_1 = {             # LUA_CHON.md mục G (BM Bảng 4.1, độ cao thấp)
    "bm_nhe": dict(sigma=(1.06, 1.06, 0.7), L=(200.0, 200.0, 50.0)),
    "bm_vua": dict(sigma=(2.12, 2.12, 1.4), L=(200.0, 200.0, 50.0)),
}
U20_KT = {"mil_nhe": 15.0, "mil_vua": 30.0, "mil_manh": 45.0}       # MIL-F-8785C Hình 9 (đọc trên đồ thị, tom_tat/113)
MUC = ["khong", *BM_BANG_4_1, *U20_KT]


def tham_so_mil(h_m, u20_ms):
    """σ (u, v, w) [m/s] và L (u, v, w) [m] của mô hình độ cao thấp MIL-F-8785C §3.7.3.4, Hình 10, 11."""
    h = h_m / FT
    if not 10.0 < h < 1000.0:
        warnings.warn(f"h = {h_m:.0f} m ngoài vùng 10-1000 ft của mô hình độ cao thấp MIL-F-8785C")
    k = 0.177 + 0.000823 * h
    sw = 0.1 * u20_ms
    su = sw / k ** 0.4
    Lu = h / k ** 1.2 * FT
    return (su, su, sw), (Lu, Lu, h_m)


def _bo_loc(sigma, L, V, kenh):
    """(A, B, C) của bộ lọc tạo hình Dryden cho một kênh (0 = u, 1 = v, 2 = w)."""
    a = V / L
    if kenh == 0:
        return np.array([[-a]]), np.array([[1.0]]), np.array([[sigma * np.sqrt(2 * a)]])
    A = np.array([[0.0, 1.0], [-a * a, -2 * a]])
    B = np.array([[0.0], [1.0]])
    C = sigma * np.sqrt(3 * a) * np.array([[a / np.sqrt(3), 1.0]])
    return A, B, C


def _roi_rac(A, B, dt):
    """Ad và Qd (hiệp phương sai nhiễu quá trình) chính xác cho nhiễu trắng cường độ 1 (Van Loan 1978)."""
    n = A.shape[0]
    M = np.zeros((2 * n, 2 * n))
    M[:n, :n], M[:n, n:], M[n:, n:] = -A, B @ B.T, A.T
    F = expm(M * dt)
    Ad = F[n:, n:].T
    Qd = Ad @ F[:n, n:]
    return Ad, 0.5 * (Qd + Qd.T)


def chuoi_dryden(sigma, L, V, Tend, dt, rng):
    """Chuỗi gió rối (N x 3) tại các thời điểm k·dt, k = 0..N-1, N = round(Tend/dt) + 1."""
    N = int(round(Tend / dt)) + 1
    out = np.zeros((N, 3))
    for kenh in range(3):
        A, B, C = _bo_loc(sigma[kenh], L[kenh], V, kenh)
        Ad, Qd = _roi_rac(A, B, dt)
        Gq = np.linalg.cholesky(Qd + 1e-15 * np.eye(len(Qd)))
        P0 = solve_continuous_lyapunov(A, -B @ B.T)                 # hiệp phương sai dừng
        x = np.linalg.cholesky(P0) @ rng.standard_normal(A.shape[0])
        w = rng.standard_normal((N, A.shape[0]))
        for k in range(N):
            out[k, kenh] = (C @ x)[0]
            x = Ad @ x + Gq @ w[k]
    return out


def giat_1_cos(t, t0, vm, dm, V):
    """MIL-F-8785C §3.7.1.3, x = V (t - t0); giữ vm khi x > dm (xem ghi chú đầu file)."""
    x = V * (t - t0)
    if x < 0.0:
        return 0.0
    if x > dm:
        return vm
    return 0.5 * vm * (1.0 - np.cos(np.pi * x / dm))


class Gio:
    """Gió dùng cho sim/kich_ban.chay: g(t) -> (wind_ned, gust_body)."""

    def __init__(self, muc="khong", Tend=200.0, dt=0.01, seed=0, V=25.0, h_ref=100.0, wind_ned=(0.0, 0.0, 0.0)):
        if muc not in MUC:
            raise ValueError(f"muc phải là một trong {MUC}")
        self.muc, self.dt, self.V, self.h_ref = muc, dt, V, h_ref
        self.wind_ned = np.asarray(wind_ned, float)
        self.giat = []
        if muc == "khong":
            self.sigma, self.L = (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
            self.roi = np.zeros((int(round(Tend / dt)) + 1, 3))
            return
        if muc in BM_BANG_4_1:
            self.sigma, self.L = BM_BANG_4_1[muc]["sigma"], BM_BANG_4_1[muc]["L"]
        else:
            self.sigma, self.L = tham_so_mil(h_ref, U20_KT[muc] * KT)
        self.roi = chuoi_dryden(self.sigma, self.L, V, Tend, dt, np.random.default_rng(seed))

    def them_giat(self, t0, vm, dm, truc=2):
        """Thêm một giật 1 − cos (dạng bậc) trên trục thân truc (0 = u, 1 = v, 2 = w)."""
        self.giat.append((t0, vm, dm, truc))
        return self

    def xung_1_cos(self, t0, vm, dm, truc=2):
        """Một xung: lên vm trong quãng dm rồi về 0 trong quãng dm tiếp theo (hai giật ngược dấu)."""
        return self.them_giat(t0, vm, dm, truc).them_giat(t0 + dm / self.V, -vm, dm, truc)

    def __call__(self, t):
        k = min(int(round(t / self.dt)), len(self.roi) - 1)
        g = self.roi[k].copy()
        for t0, vm, dm, truc in self.giat:
            g[truc] += giat_1_cos(t, t0, vm, dm, self.V)
        return self.wind_ned, g
