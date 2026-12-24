"""B4a: MPC ở mức lệnh, giải lặp bằng tuyến tính hóa, theo bài [157] (Gavilan, Vazquez, Camacho, IEEE TAES 51(3), 2015).

Mỗi Ts = 1 s giải lại cho 14 s sắp tới. Mô hình dự đoán là động học (6)–(9): trong mỗi giây tốc độ V và góc quay hướng κ = g·tanφ·Ts/V không đổi.
Mỗi vòng lặp: tuyến tính hóa quanh chuỗi lệnh hiện có, giải bài toán bình phương tối thiểu có chặn hai phía (47), cộng vào chuỗi lệnh; dừng khi
hàm mục tiêu đổi ít hơn 1. Chuỗi lệnh đầu tiên lấy từ luật L1 (43)–(44); lần sau dùng nghiệm cũ dời một bước.
Sai khác giữa vị trí đo và dự đoán, gồm cả gió, được ước lượng bằng (22)–(26), lấy mẫu mỗi 0,1 s.

Trọng số, độ dài dự báo và miền tin cậy đúng số của bài: k_Q = 30, k_R1 = 10, k_R2 = 0,1; δV = 2,5 m/s; δκ = 7,5°; N_p = 14.

Khác bài, và vì sao:
- Không tối ưu góc leo γ: vòng giữ độ cao dùng chung nhận độ cao chứ không nhận góc leo, nên độ cao của đường bay đưa thẳng vào vòng đó như
  B1–B3. γ trong mô hình dự đoán lấy bằng độ dốc của đường.
- Đường tham chiếu của bài là các đoạn thẳng có giờ đi qua. Ở đây đường có cung tròn và không có giờ: khoảng cách (30) tính tới tiếp tuyến tại hình
  chiếu của từng điểm dự đoán (với đoạn thẳng thì trùng bài); sai lệch dọc đường (33) tính so với điểm chạy từ hình chiếu hiện tại, ở tốc độ
  không khí 24 m/s trong gió đang ước lượng.
- Giới hạn lệnh theo máy bay của nhóm: V từ 22 đến 30 m/s (20 m/s thì bay thẳng đã gần hết cánh lái độ cao; vòng LQI đã thử tới 30 m/s);
  |κ| ≤ g·tan45°·Ts/V, tức lệnh nghiêng 45° như mọi phương pháp khác.
- (26) lấy độ dời của mô hình đúng trong 0,1 s; bản in lấy độ dời của cả bước 1 s rồi chia tỉ lệ, khi rẽ gắt thì lệch hướng tới 0,18 rad.
- λ = 0,23 áp cho từng mẫu 0,1 s như (22)–(24) (hằng số thời gian 0,43 s). Phần chữ không nói rõ, nhưng Hình 9 của bài cho thấy nhiễu ước lượng chỉ trễ
  0,4–0,6 s so với nhiễu thật (nhóm đo trên hình).
- Biến tối ưu là V và gia tốc ngang a = κ·V/Ts thay cho V và κ, vì giới hạn nghiêng 45° của a không đổi theo V. Để nguyên κ thì cận đổi theo V và vòng
  lặp dao động khi lệnh chạm 45°.
  Miền tin cậy của a là δκ·V/Ts, bằng đúng 7,5° của bài khi V không đổi.
- Nhiễu ước lượng khởi tạo bằng số đo đầu tiên; bài bắt đầu từ 0.
- χ là hướng của vận tốc so với không khí (dan_duong.van_toc_khi), không phải góc mũi.
- Vòng LQI dùng chung làm theo lệnh tốc độ chậm (khoảng 5 s), còn mô hình coi V đạt ngay. Nhóm đã thử vòng LQI thiết kế lại theo tốc độ lệnh (LQI_lap, đạt
  khoảng 80 % sau 1 s): không tốt hơn (6/36 so với 5/36 chuyến hỏng ở các ô chỉnh, cánh lái và ga chạm giới hạn lâu hơn), nên giữ vòng dùng chung.
- Chuỗi khởi động L1: khi góc nhắm vượt 90° bài cho rẽ với hệ số tải lớn nhất, ở đây chặn sinη = 1. Chỉ ảnh hưởng điểm xuất phát của vòng lặp.
- Đạo hàm theo κ viết bằng hàm sin(x)/x nên không cần công thức giới hạn (62)–(63), chỗ bài in sai dấu.
"""
import numpy as np
from scipy.optimize import lsq_linear

from .dan_duong import BoDanDuong, boc_goc, van_toc_khi, van_toc_mat_dat

G = 9.81


def sinc_nua(k):
    """S(κ) = sin(κ/2)/(κ/2) và S'(κ)."""
    x = 0.5 * np.asarray(k, dtype=float)
    nho = np.abs(x) < 1e-3
    y = np.where(nho, 1.0, x)
    S = np.where(nho, 1.0 - x * x / 6.0, np.sin(y) / y)
    return S, np.where(nho, -x / 6.0, 0.5 * (np.cos(y) - S) / y)


def buoc_157(V, cg, kap, chi, Ts):
    """Độ dời ngang [Bắc, Đông] trong một bước, (6)–(7) viết lại bằng S(κ)."""
    S, _ = sinc_nua(kap)
    return V * cg * Ts * S * np.array([np.cos(chi + 0.5 * kap), np.sin(chi + 0.5 * kap)])


def du_doan_157(p0, chi0, V, kap, cg, nhieu, Ts):
    """Vị trí sau mỗi bước (2, N) và ma trận đạo hàm theo (V_0, κ_0, V_1, κ_1, ...) cỡ (2, N, 2N): (14), (17), (57)–(61)."""
    N = len(V)
    chi = chi0 + np.concatenate([[0.0], np.cumsum(kap)[:-1]])
    S, dS = sinc_nua(kap)
    a = chi + 0.5 * kap
    c, s, L = np.cos(a), np.sin(a), V * cg * Ts
    f = L * S * np.array([c, s])
    p = p0[:, None] + np.cumsum(f, axis=1) + nhieu[:, None] * np.arange(1, N + 1)
    D = np.zeros((2, N, 2 * N))
    i = np.arange(N)
    D[:, i, 2 * i] = cg * Ts * S * np.array([c, s])
    D[:, i, 2 * i + 1] = L * np.array([dS * c - 0.5 * S * s, dS * s + 0.5 * S * c])
    for j in range(N - 1):
        D[0, j + 1:, 2 * j + 1] = -L[j + 1:] * S[j + 1:] * s[j + 1:]
        D[1, j + 1:, 2 * j + 1] = L[j + 1:] * S[j + 1:] * c[j + 1:]
    return p, np.cumsum(D, axis=1)


class BoB4aMPC157(BoDanDuong):
    TS, TD, NP, LAM = 1.0, 0.1, 14, 0.23
    DV, DK = 2.5, np.radians(7.5)
    K_R1, K_R2 = 10.0, 0.1
    V_MIN, V_MAX = 22.0, 30.0
    L1 = 150.0
    LAP_MAX, NGUONG = 10, 1.0

    def __init__(self, P, t0, limits, k_Q=30.0, **kw):
        super().__init__(P, t0, limits, **kw)
        self.k_Q = float(k_Q)
        self.nhieu, self.rho = np.zeros(2), 0.0                     # nhiễu ước lượng cho mỗi bước Ts [m]
        self.mau, self.n, self.lenh = None, 0, None
        self.V_day = self.k_day = None                              # chuỗi lệnh của lần giải trước
        self.thong_ke = dict(lan_giai=0, chua_hoi_tu=0, vong_lap=0, vong_lap_max=0)

    def _k_max(self, V):
        return G * np.tan(self.phi_max) * self.TS / V

    def uoc_luong_nhieu(self, x, V, cg, kap, chi):
        """(26): sai khác giữa độ dời đo và độ dời mô hình trong Tδ, đổi ra một bước Ts; (22)–(24): trung bình có trọng số mũ."""
        moi = (np.array(x[:2]), V, cg, kap, chi)
        if self.mau is not None:
            p, V0, cg0, k0, chi0 = self.mau
            do = (moi[0] - p - buoc_157(V0, cg0, k0 * self.TD / self.TS, chi0, self.TD)) * self.TS / self.TD
            q = np.exp(-self.LAM)
            self.nhieu = (self.rho * self.nhieu + do) / (self.rho + 1.0)
            self.rho = q * (self.rho + 1.0)
        self.mau = moi

    def l1_khoi_dong(self, p0, chi0, cg, duong, s0, Va, tu=0, V=None, kap=None):
        """Chuỗi lệnh theo L1 (43)–(44) trên chính mô hình dự đoán, bắt đầu từ bước tu."""
        V = np.full(self.NP, Va) if V is None else V
        kap = np.zeros(self.NP) if kap is None else kap
        p, chi, s = np.array(p0), float(chi0), float(s0)
        for i in range(self.NP):
            if i >= tu:
                nham = duong.diem_cach(p, s, self.L1)
                v = V[i] * cg[i] * np.array([np.cos(chi), np.sin(chi)]) + self.nhieu / self.TS
                eta = boc_goc(np.arctan2(nham[1] - p[1], nham[0] - p[0]) - np.arctan2(v[1], v[0]))
                a = 2.0 * float(v @ v) / self.L1 * np.sin(np.clip(eta, -0.5 * np.pi, 0.5 * np.pi))
                kap[i] = np.clip(a * self.TS / V[i], -self._k_max(V[i]), self._k_max(V[i]))
            p = p + buoc_157(V[i], cg[i], kap[i], chi, self.TS) + self.nhieu
            chi += kap[i]
            s = float(duong.chieu(p[:, None], [s + V[i] * self.TS])[0])
        return V, kap

    def _phan_du(self, p, D, V, kap, u_do, duong, s_ref):
        """Các số hạng của hàm mục tiêu (31), (34), (37) dưới dạng bình phương tối thiểu: r và đạo hàm J."""
        N, dung = self.NP, slice(3, self.NP)                        # ζ_i = 0 ở ba bước đầu (42)
        s = duong.chieu(p, s_ref)
        xy, _, t, _, _ = duong.mau(s)
        l = -t[1] * (p[0] - xy[0]) + t[0] * (p[1] - xy[1])
        hang = [np.sqrt(self.K_R1) * l[dung], np.sqrt(self.K_R2) * (s - s_ref)[dung]]
        J = [np.sqrt(self.K_R1) * (-t[1][:, None] * D[0] + t[0][:, None] * D[1])[dung],
             np.sqrt(self.K_R2) * (t[0][:, None] * D[0] + t[1][:, None] * D[1])[dung]]
        u = np.column_stack([V / self.DV, kap / self.DK])
        truoc = np.vstack([[u_do[0] / self.DV, u_do[1] / self.DK], u[:-1]])
        q = np.sqrt(self.k_Q)
        hang.append(q * (u - truoc).ravel())
        E = np.eye(2 * N) - np.eye(2 * N, k=-2)
        J.append(q * E / np.tile([self.DV, self.DK], N))
        return np.concatenate(hang), np.vstack(J)

    def giai(self, x, V, kap, chi0, duong, s0, Va):
        N, a_max = self.NP, G * np.tan(self.phi_max)
        t = self.TS * np.arange(1, N + 1)
        s_ref = duong.tien_theo_gio(s0, np.concatenate([[0.0], t]), Va, self.nhieu / self.TS)[1:]
        cg = np.cos(np.arctan(duong.mau(np.concatenate([[s0], s_ref[:-1]]))[3]))
        p0 = np.array(x[:2])
        if self.V_day is None:
            Vb, kb = self.l1_khoi_dong(p0, chi0, cg, duong, s0, Va)
        else:                                                       # nghiệm cũ dời một bước, bước cuối tính bằng L1
            Vb, kb = np.append(self.V_day[1:], Va), np.append(self.k_day[1:], 0.0)
            Vb, kb = self.l1_khoi_dong(p0, chi0, cg, duong, s0, Va, N - 1, Vb, kb)
        Vb = np.clip(Vb, self.V_MIN, self.V_MAX)
        kb = np.clip(kb, -self._k_max(Vb), self._k_max(Vb))
        u_do, J_cu, hoi_tu = (V, kap), None, False
        for lap in range(self.LAP_MAX):
            p, D = du_doan_157(p0, chi0, Vb, kb, cg, self.nhieu, self.TS)
            r, Jr = self._phan_du(p, D, Vb, kb, u_do, duong, s_ref)
            muc_tieu = float(r @ r)
            if J_cu is not None and abs(J_cu - muc_tieu) < self.NGUONG:
                hoi_tu = True
                break
            J_cu, a, da = muc_tieu, kb * Vb / self.TS, self.DK * Vb / self.TS                 # đổi biến (V, κ) sang (V, a)
            Ja = np.empty_like(Jr)
            Ja[:, 0::2], Ja[:, 1::2] = Jr[:, 0::2] - Jr[:, 1::2] * (kb / Vb), Jr[:, 1::2] * (self.TS / Vb)
            lo = np.column_stack([np.maximum(self.V_MIN - Vb, -self.DV), np.maximum(-a_max - a, -da)]).ravel()
            hi = np.column_stack([np.minimum(self.V_MAX - Vb, self.DV), np.minimum(a_max - a, da)]).ravel()
            d = lsq_linear(Ja, -r, bounds=(np.minimum(lo, -1e-9), np.maximum(hi, 1e-9)), method="bvls", tol=1e-10, max_iter=300).x
            Vb = np.clip(Vb + d[0::2], self.V_MIN, self.V_MAX)
            kb = np.clip(a + d[1::2], -a_max, a_max) * self.TS / Vb
        self.V_day, self.k_day = Vb, kb
        tk = self.thong_ke
        tk["lan_giai"] += 1
        tk["chua_hoi_tu"] += int(not hoi_tu)
        tk["vong_lap"] += lap
        tk["vong_lap_max"] = max(tk["vong_lap_max"], lap)
        return float(np.arctan(kb[0] * Vb[0] / (G * self.TS))), float(Vb[0])

    def dan_duong(self, x, aux, dinfo, duong, dt):
        nd, ns = int(round(self.TD / dt)), int(round(self.TS / dt))
        if self.n % nd == 0:
            V, khi = max(float(aux["Va"]), 10.0), van_toc_khi(x, aux)
            cg, chi = float(np.clip(np.hypot(khi[0], khi[1]) / V, 0.8, 1.0)), float(np.arctan2(khi[1], khi[0]))
            kap = G * np.tan(float(np.clip(x[6], -1.2, 1.2))) * self.TS / V      # κ thật, tính từ góc nghiêng đo được
            if self.mau is None:                                    # mẫu đầu: lấy ngay chênh giữa vận tốc so với mặt đất và so với không khí
                self.nhieu = (van_toc_mat_dat(x) - khi)[:2] * self.TS
                self.rho = np.exp(-self.LAM)
            self.uoc_luong_nhieu(x, V, cg, kap, chi)
            if self.n % ns == 0:
                self.lenh = self.giai(x, V, kap, chi, duong, dinfo["s_toan_cuc"], dinfo["Va"])
        self.n += 1
        return self.lenh
