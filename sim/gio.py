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
    "tuy_chinh"                   đặt thẳng σ = (σu, σv, σw) [m/s] và L = (Lu, Lv, Lw) [m] bằng tham số sigma=, L=
                                  (cho phương án P2 của docs/GIO.md mục C). Mức này KHÔNG nằm trong danh sách MUC, để
                                  code cũ lặp qua MUC không gặp mức cần thêm tham số; danh sách đủ là MUC_TAT_CA.

Hệ số quét (áp lên mọi mức có gió, kể cả "tuy_chinh"; mức "khong" bỏ qua hai hệ số):
    k_sigma (mặc định 1,0): σ dùng = k_sigma·σ của mức. Cùng seed thì cùng nhiễu trắng và cùng bộ lọc, nên chuỗi gió
                            rối nhân đúng k_sigma lần: quét σ là so sánh ghép cặp.
                            Với mức MIL, σ tỉ lệ thuận với u20 nên Gio("mil_nhe", k_sigma=2) cho chuỗi bằng "mil_vua"
                            (sai khác cỡ sai số làm tròn), k_sigma = 3 bằng "mil_manh".
    k_L     (mặc định 1,0): L dùng = k_L·L của mức. Cùng seed thì cùng nhiễu trắng, chỉ khác bộ lọc.
    Để mặc định thì kết quả y như bản trước khi có hai hệ số (tests/test_gio.py so với giá trị lưu từ bản cũ).
    Giật 1 − cos (them_giat, xung_1_cos) không bị hai hệ số này nhân.

Khoảng σ, L cho P2: khoang_p2(h_ref) trả các đầu khoảng đề xuất; mỗi đầu ghi nguồn và đúng nội dung tóm tắt nguồn ghi
(tom_tat/134, 139, 140; mức tham chiếu MIL theo tom_tat/113). Đầu khoảng không có số đo trong tóm tắt ghi
"SIÊU THAM SỐ, chưa có nguồn" kèm lý do. Tóm gọn (h_ref = 100 m):
    σ dưới  = (0,34; 0,30; 0,23) m/s     [139] Bảng 4.3, 100 m (một ngày gió nhẹ, một chuyến bay)
    σ đo lớn nhất = (0,96; 0,84; 0,57)   [134] §V-A (đã phóng bao 99,99 %, sát sườn núi)
    σ trên  = mức "mạnh" MIL tại h_ref   SIÊU THAM SỐ, chưa có nguồn đo (tạm theo [113])
    L dưới  = (36; 20; 10) m             [134] §V-A
    L trên  = (655; 695; 1033) m         [139] Bảng 4.3, 100 m
    [140]: chưa có số (nhóm chưa tải dữ liệu).
Script quét: scripts/thu_gio_p2.py → results/gio_p2.md, results/gio_p2.png.

Giới hạn của bản nháp: V và độ cao của bộ lọc cố định trong một lần chạy (không đổi theo tốc độ, độ cao tức thời);
chưa có gió trung bình theo cắt gió (§3.7.3.2) và xoay hướng gió (§3.7.3.3); chưa có thành phần quay (p, q, r) của gió.
σ, L của [139] khớp cho phổ von Kármán; đem dùng cho bộ lọc Dryden là giả thiết của nhóm.

Cách dùng:
    from sim.gio import Gio
    g = Gio("mil_vua", Tend=200.0, dt=0.01, seed=1)            # cùng seed -> cùng chuỗi gió cho mọi bộ điều khiển
    g.them_giat(t0=60.0, vm=3.0, dm=50.0, truc=2)               # thêm giật 1 − cos theo trục w
    L, info = chay(HybridUAV(dt=0.01), gio=g)
    g2 = Gio("mil_nhe", Tend=200.0, seed=1, k_sigma=0.5)        # quét σ: cùng chuỗi nhiễu trắng, σ bằng nửa mức nhẹ
    g3 = Gio("tuy_chinh", sigma=(0.34, 0.30, 0.23), L=(655.0, 695.0, 1033.0), seed=1)   # bộ σ, L của [139] ở 100 m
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
MUC = ["khong", *BM_BANG_4_1, *U20_KT]          # giữ nguyên như bản cũ (code khác có thể lặp qua danh sách này)
TUY_CHINH = "tuy_chinh"                         # σ, L đặt thẳng bằng tham số (phương án P2)
MUC_TAT_CA = [*MUC, TUY_CHINH]

# Đầu khoảng σ, L cho phương án P2 (docs/GIO.md mục C). Chỉ ghi đúng số và nội dung có trong tóm tắt nguồn.
# Mỗi mục: gia_tri = (u, v, w) hoặc None nếu chưa có số; nguon; noi_dung (theo tóm tắt); vai_tro trong khoảng quét.
_P2_SIGMA = {
    "duoi": dict(
        gia_tri=(0.34, 0.30, 0.23),
        nguon="[139] Bảng 4.3 (docs/tom_tat/139.md), độ cao 100 m",
        noi_dung="σ khớp phổ von Kármán từ chuyến bay 23 của UAV cánh bằng GustAV (7,52 kg), đoạn bay bằng 130 s ở 100 m "
                 "trên cánh đồng gần Stouffville, gió trung bình 5,00 m/s; nhỏ nhất ở cả ba trục trong ba độ cao "
                 "50/75/100 m. Một chuyến bay, tác giả coi là sơ bộ; sai số hệ thống đo gió ~0,5 m/s cùng bậc với σ đo "
                 "được (0,2–0,5 m/s).",
        vai_tro="đầu dưới"),
    "do_lon_nhat": dict(
        gia_tri=(0.96, 0.84, 0.57),
        nguon="[134] §V-A (docs/tom_tat/134.md)",
        noi_dung="Dryden khớp vào phần dư (sau khi trừ trường gió trung bình mô hình hóa bằng quá trình Gauss) của gió "
                 "ước lượng khi bay EasyGlider 1,35 kg; σ ĐÃ phóng để bao 99,99 % trường hợp xấu nhất, bài không đưa "
                 "giá trị khớp gốc. Thang L nhỏ (10–36 m) phản ánh bay gần sườn núi. Là σ đo lớn nhất có trong các "
                 "tóm tắt của repo.",
        vai_tro="mốc giữa (σ đo lớn nhất)"),
    "tren": dict(
        gia_tri=None,                           # tính theo h_ref trong khoang_p2: mức "mil_manh"
        nguon="SIÊU THAM SỐ, chưa có nguồn đo; tạm lấy mức \"mạnh\" MIL-F-8785C [113] (u20 = 45 kt) tại h_ref",
        noi_dung="Không tóm tắt nào trong repo có σ đo ở 100–200 m trong ngày gió mạnh: [139] là một ngày gió nhẹ, "
                 "[134] đo sát sườn núi với máy bay 1,35 kg, [140] chưa có số. Đầu trên lấy tạm mức mạnh của mô hình "
                 "tiêu chuẩn đang dùng ([113] §3.7.3.4, Hình 10, 11; u20 = 45 kt đọc trên Hình 9) để quét tới vùng chạm "
                 "giới hạn cơ cấu chấp hành. Tóm tắt [139] (nhóm tính) cho σ khớp gấp 1,3–2,3 lần σ MIL cùng ngày, nhưng "
                 "σ MIL đó tính từ U6m nội suy nghi vấn nên không dùng tỉ số này để nâng đầu trên.",
        vai_tro="đầu trên"),
    "chua_co_so": dict(
        gia_tri=None,
        nguon="SIÊU THAM SỐ, chưa có nguồn ([140], docs/tom_tat/140.md)",
        noi_dung="Bộ dữ liệu FESSTVaL (MASC-3, 90–580 m trên mặt đất, 53 chuyến) có độ lệch chuẩn gió theo từng đoạn bay "
                 "~2,5 km, nhưng nhóm chỉ đọc trang mô tả, chưa tải dữ liệu nên tóm tắt không có số. Khi tải được, dùng σ "
                 "ở 100–200 m của [140] để kiểm hoặc thay hai đầu khoảng σ.",
        vai_tro="chưa dùng"),
}
_P2_L = {
    "duoi": dict(
        gia_tri=(36.0, 20.0, 10.0),
        nguon="[134] §V-A (docs/tom_tat/134.md)",
        noi_dung="Lu, Lv, Lw khớp cùng với σ ở trên; tóm tắt ghi thang nhỏ phản ánh bay gần sườn núi, rất khác "
                 "MIL-F-8785C ở 100–200 m; bài không công bố phương pháp khớp và độ dài dữ liệu dùng để khớp.",
        vai_tro="đầu dưới"),
    "tren": dict(
        gia_tri=(655.0, 695.0, 1033.0),
        nguon="[139] Bảng 4.3 (docs/tom_tat/139.md), độ cao 100 m",
        noi_dung="L khớp von Kármán ở 100 m, lớn nhất ở cả ba trục trong ba độ cao; Lw khớp lớn hơn nhiều lần MIL "
                 "(Lw = h). L hàng trăm mét tương đương 6–30 s bay so với đoạn đo 100–130 s nên rất bất định (tác giả "
                 "tự nhận không đủ dữ liệu). Dùng L của phổ von Kármán cho bộ lọc Dryden là giả thiết của nhóm.",
        vai_tro="đầu trên"),
    "chua_co_so": dict(
        gia_tri=None,
        nguon="SIÊU THAM SỐ, chưa có nguồn ([140], docs/tom_tat/140.md)",
        noi_dung="[140] không cho L: bản công khai chỉ có giá trị theo đoạn bay, không có chuỗi cao tần nên không khớp "
                 "phổ được.",
        vai_tro="chưa dùng"),
}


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


def khoang_p2(h_ref=100.0):
    """Khoảng σ, L đề xuất cho phương án P2 (Dryden với σ, L là siêu tham số có khoảng; docs/GIO.md mục C).

    Trả về dict (bản sao mới mỗi lần gọi):
        "sigma": các mốc của σ = (σu, σv, σw) [m/s], theo thứ tự "duoi", "do_lon_nhat", "tren", "chua_co_so";
        "L":     các mốc của L = (Lu, Lv, Lw) [m], theo thứ tự "duoi", "tren", "chua_co_so";
        "mil":   σ, L tham chiếu của các mức MIL-F-8785C tại h_ref: {muc: (sigma, L)};
        "h_ref": h_ref.
    Mỗi mốc là dict(gia_tri, nguon, noi_dung, vai_tro); gia_tri = None khi tóm tắt nguồn không có số.
    Đầu trên của σ (SIÊU THAM SỐ) được điền bằng σ của mức "mil_manh" tại h_ref.
    """
    sigma = {k: dict(v) for k, v in _P2_SIGMA.items()}
    L = {k: dict(v) for k, v in _P2_L.items()}
    mil = {muc: tham_so_mil(h_ref, u20 * KT) for muc, u20 in U20_KT.items()}
    sigma["tren"]["gia_tri"] = tuple(float(x) for x in mil["mil_manh"][0])
    return dict(sigma=sigma, L=L, mil=mil, h_ref=h_ref)


def _bo_ba_duong(x, ten, cho_phep_0):
    """Kiểm (x_u, x_v, x_w): đủ 3 số hữu hạn, > 0 (hoặc ≥ 0 nếu cho_phep_0). Trả tuple float."""
    x = tuple(float(v) for v in x)
    if len(x) != 3 or not all(np.isfinite(x)) or any(v < 0.0 or (v == 0.0 and not cho_phep_0) for v in x):
        raise ValueError(f"{ten} phải là 3 số hữu hạn {'≥' if cho_phep_0 else '>'} 0, nhận {x}")
    return x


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

    def __init__(self, muc="khong", Tend=200.0, dt=0.01, seed=0, V=25.0, h_ref=100.0, wind_ned=(0.0, 0.0, 0.0),
                 sigma=None, L=None, k_sigma=1.0, k_L=1.0):
        """Tham số mới (đều là từ khóa, đặt sau các tham số cũ nên lời gọi cũ không đổi):
        sigma, L: chỉ dùng với muc = "tuy_chinh" (bắt buộc), (σu, σv, σw) [m/s] ≥ 0 và (Lu, Lv, Lw) [m] > 0.
        k_sigma ≥ 0, k_L > 0: hệ số nhân σ, L của mức (mặc định 1,0 = như bản cũ); bỏ qua với muc = "khong".
        """
        if muc not in MUC_TAT_CA:
            raise ValueError(f"muc phải là một trong {MUC_TAT_CA}")
        if muc != TUY_CHINH and (sigma is not None or L is not None):
            raise ValueError('sigma=, L= chỉ dùng với muc = "tuy_chinh"')
        k_sigma, k_L = float(k_sigma), float(k_L)
        if not (np.isfinite(k_sigma) and k_sigma >= 0.0 and np.isfinite(k_L) and k_L > 0.0):
            raise ValueError(f"cần k_sigma ≥ 0 và k_L > 0, nhận k_sigma = {k_sigma}, k_L = {k_L}")
        self.muc, self.dt, self.V, self.h_ref = muc, dt, V, h_ref
        self.k_sigma, self.k_L = k_sigma, k_L
        self.wind_ned = np.asarray(wind_ned, float)
        self.giat = []
        if muc == "khong":
            self.sigma, self.L = (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
            self.roi = np.zeros((int(round(Tend / dt)) + 1, 3))
            return
        if muc == TUY_CHINH:
            if sigma is None or L is None:
                raise ValueError('muc = "tuy_chinh" cần cả sigma=(σu, σv, σw) và L=(Lu, Lv, Lw)')
            self.sigma, self.L = _bo_ba_duong(sigma, "sigma", True), _bo_ba_duong(L, "L", False)
        elif muc in BM_BANG_4_1:
            self.sigma, self.L = BM_BANG_4_1[muc]["sigma"], BM_BANG_4_1[muc]["L"]
        else:
            self.sigma, self.L = tham_so_mil(h_ref, U20_KT[muc] * KT)
        if k_sigma != 1.0:                       # để mặc định thì giữ nguyên σ, L như bản cũ (không nhân)
            self.sigma = tuple(k_sigma * s for s in self.sigma)
        if k_L != 1.0:
            self.L = tuple(k_L * x for x in self.L)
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
