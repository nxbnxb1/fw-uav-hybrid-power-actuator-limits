"""Ba luật dẫn đường B1 [156], B3 [91], B2 [67] và khung dùng chung với B4a (docs/KE_HOACH.md mục 2; danh sách: sim/phuong_phap_so_sanh.py).

Mỗi luật chỉ cho lệnh góc nghiêng (B4a thêm lệnh tốc độ). Vòng góc nghiêng và vòng giữ độ cao, tốc độ dùng chung ở sim/giu_do_cao.py.
Chỗ nào cài khác bài thì ghi ở docstring của từng lớp.
"""
import numpy as np

from .giu_do_cao import DocBMRe, DocLQI, DocLQILap
from .mav import rot_v_to_b

VONG_DOC = {"LQI": DocLQI, "LQI_lap": DocLQILap, "BM_re": DocBMRe}


def boc_goc(a):
    return float(np.arctan2(np.sin(a), np.cos(a)))


def van_toc_mat_dat(x):
    """Vận tốc so với mặt đất trong hệ NED [m/s]."""
    return rot_v_to_b(float(x[6]), float(x[7]), float(x[8])).T @ np.asarray(x[3:6], dtype=float)


def van_toc_khi(x, aux):
    """Vận tốc so với không khí trong hệ NED [m/s], tính từ Va, α, β đo được và ba góc tư thế. Hướng của nó là ψ (hay χ) trong các bài [67], [91],
    [157]; nó khác góc mũi x[8] vì khi nghiêng thì góc tấn nằm một phần trong mặt phẳng ngang (lệch khoảng 5° ở góc nghiêng 40°)."""
    Va, al, be = float(aux["Va"]), float(aux["alpha"]), float(aux["beta"])
    khi = np.array([Va * np.cos(al) * np.cos(be), Va * np.sin(be), Va * np.sin(al) * np.cos(be)])
    return rot_v_to_b(float(x[6]), float(x[7]), float(x[8])).T @ khi


class UocLuongGio:
    """Gió trung bình ước lượng, hệ NED: (vận tốc mặt đất − vận tốc theo không khí) qua lọc thông thấp TAU giây, như DocLQI."""

    def __init__(self, tau=DocLQI.TAU_GIO):
        self.tau, self.w = float(tau), None

    def cap_nhat(self, x, aux, dt):
        w = van_toc_mat_dat(x) - van_toc_khi(x, aux)
        self.w = w if self.w is None else self.w + min(dt / self.tau, 1.0) * (w - self.w)
        return self.w


class BoDanDuong:
    """Khung chung của B1, B3, B2, B4a: luật dẫn đường cho lệnh góc nghiêng và tốc độ, phần còn lại do vòng dùng chung."""

    def __init__(self, P, t0, limits, vong_doc="LQI", wn_th=9.0):
        self.P, self.g = P, float(P["g"])
        self.phi_max = float(limits["phi_max"])
        self.doc = VONG_DOC[vong_doc](P, t0, limits, wn_th=wn_th)

    def dan_duong(self, x, aux, dinfo, duong, dt):
        """Trả về (lệnh góc nghiêng [rad], lệnh tốc độ không khí [m/s])."""
        raise NotImplementedError

    def __call__(self, x, aux, dinfo, duong, dt):
        phi_c, va_c = self.dan_duong(x, aux, dinfo, duong, dt)
        phi_c = float(np.clip(phi_c, -self.phi_max, self.phi_max))
        # Vòng dọc trả cả lệnh cánh lái hướng (giảm chấn), nên chỉ thay lệnh cánh liệng; lệnh hướng = hướng đang bay để kênh ngang của nó đứng yên.
        # leo: tốc độ leo mà đường bay đòi hỏi ngay lúc này, để vòng dọc bù trước độ dốc
        u, _ = self.doc(x, aux, dict(h=dinfo["h"], Va=va_c, chi=float(x[8]), leo=dinfo["dh_ds"] * float(dinfo["t_vec"] @ van_toc_mat_dat(x)[:2])), dt)
        da = self.doc.u_trim[1] + self.doc.kp_phi * (phi_c - float(x[6])) - self.doc.kd_phi * float(x[9])
        return np.array([u[0], da, u[2], u[3]]), dict(phi_c=phi_c, va_c=va_c)


class BoB1L1(BoDanDuong):
    """B1, bài [156]: nhắm điểm trên đường cách máy bay đúng L1 về phía trước, gia tốc ngang a = 2(V²/L1)·sinη (1), V là tốc độ so với mặt đất.

    Lệnh góc nghiêng φ = arctan(a/(g·cosδ)), δ là góc giữa vận tốc so với không khí và vận tốc so với mặt đất: bài không in công thức đổi này, chỉ
    giả thiết vòng trong tạo đúng a. Lực nâng nghiêng vuông góc với vận tốc so với không khí nên phần vuông góc với đường bay là g·tanφ·cosδ.
    η chặn ở ±90° như miền xét của bài.
    L1 là tham số duy nhất; bài dùng 150 m ở 25 m/s. Trên P5 ở R = 140 m, bài cho hai điều kiện: L1 ≥ V²/(g·tanφ_max) = 118 m khi xuôi gió 10 m/s để
    bắt được đường từ góc lệch tới 90°, và L1 ≤ R. Ở đây mọi chuyến bắt đầu ngay trên đường nên L1 chọn theo kết quả bay, có thể nhỏ hơn 118 m."""

    def __init__(self, P, t0, limits, L1=70.0, **kw):
        super().__init__(P, t0, limits, **kw)
        self.L1 = float(L1)

    def dan_duong(self, x, aux, dinfo, duong, dt):
        v = van_toc_mat_dat(x)
        nham = duong.diem_cach(x[:2], dinfo["s_toan_cuc"], self.L1)
        eta = boc_goc(np.arctan2(nham[1] - x[1], nham[0] - x[0]) - np.arctan2(v[1], v[0]))
        a = 2.0 * (v[0] ** 2 + v[1] ** 2) / self.L1 * np.sin(np.clip(eta, -0.5 * np.pi, 0.5 * np.pi))
        khi = van_toc_khi(x, aux)
        cd = float(khi[:2] @ v[:2]) / max(float(np.hypot(*khi[:2]) * np.hypot(*v[:2])), 1.0)
        return np.arctan(a / (self.g * max(cd, 0.5))), dinfo["Va"]


def gia_toc_ban_kinh_91(d, pha_cham, lam, psi_lech, gamma, phi, g):
    """d̈ = d·ϕ̇² − λ·g·cosψ̃·cosγ·tanφ: động học bán kính khi bay vòng trong gió đều, nhóm lập lại vì (24)–(27) của [91] in sai góc gió
    (docs/tom_tat/91.md, lỗi 1). Đã kiểm bằng đạo hàm số trong tests/."""
    return d * pha_cham ** 2 - lam * g * np.cos(psi_lech) * np.cos(gamma) * np.tan(phi)


class BoB3BaoHoaLong(BoDanDuong):
    """B3, bài [91]. ψ trong bài là hướng của vận tốc SO VỚI KHÔNG KHÍ, thỏa ṗ = V·cosγ·(cosψ, sinψ) + w (1)–(2). Ở đây lấy đúng như vậy từ vận tốc
    đo so với mặt đất trừ gió ước lượng (UocLuongGio), không lấy góc mũi: trong gió giật hai hướng khác nhau và ṗ ngang sẽ sai.

    Đoạn thẳng: (13) và (17). Cung tròn: bản sửa của nhóm, vì công thức in trong bài sai khi có gió (docs/tom_tat/91.md):
        tanφ = [d·ϕ̇² + k4·ḋ + σ_M5(k5(k4·d̃ + ḋ))] / (λ·g·cosψ̃·cosγ), rồi chặn ở ±φ_max.
    Khác bài:
    - Lớp chặn ngoài σ_M4 của (27) thay bằng chặn thẳng lệnh ở ±φ_max. Nếu thay số hạng bù trước trong (32) bằng mức lớn nhất của bản sửa,
      (V + W)²/(g·d_min), thì trên cung 140 m M4 còn khoảng 0 ở gió 7 m/s và −0,2 ở 10 m/s, tức là không còn quyền sửa sai số. Vì vậy chứng minh ổn
      định của bài không áp dụng cho bản này.
    - M5 lấy ½·g·tanφ_max·cos45°·cosγ_max (dạng của M2) thay cho (34), lớn hơn (34) nên bộ này mạnh hơn chứ không yếu đi.
    - Trên cung, ngưỡng chuyển sang nghiêng hết cỡ là 45° của bài hoặc lớn hơn, đủ để góc mà chính luật đòi (gió cộng tốc độ về đường M5/k4) không
      tự vượt ngưỡng.
    - γ_max = 20° (bài 35°): độ dốc lớn nhất của P1–P5 là 11,3° (P5, leo × 3), góc đường bay so với không khí tới khoảng 15° khi xuôi gió 10 m/s.
      Gió ngang trong (17) là giá trị ước lượng lúc đó, bài dùng hằng số.
    k nhân đều các hệ số của bài (Bảng I–IV: k1 = k2 = 0,3; k4 = 0,5; k5 = 0,4)."""
    PSI_MAX_VONG, D_MIN = np.radians(45.0), 0.7                 # Bảng II, IV của bài: ψ̃_max = 45°, d_min = 70 % bán kính
    GAMMA_MAX = np.radians(20.0)

    def __init__(self, P, t0, limits, k=1.0, **kw):
        super().__init__(P, t0, limits, **kw)
        self.k1, self.k2, self.k4, self.k5 = 0.3 * k, 0.3 * k, 0.5 * k, 0.4 * k
        self.gio = UocLuongGio()

    def dan_duong(self, x, aux, dinfo, duong, dt):
        w, v = self.gio.cap_nhat(x, aux, dt), van_toc_mat_dat(x)
        khi, g, t_max = v - w, self.g, np.tan(self.phi_max)
        Va, psi, cg_min = max(float(np.sqrt(khi @ khi)), 10.0), float(np.arctan2(khi[1], khi[0])), np.cos(self.GAMMA_MAX)
        cg = float(np.clip(np.hypot(khi[0], khi[1]) / Va, cg_min, 1.0))
        if dinfo["loai"] == "thang":
            chi = dinfo["chi_q"]
            lech = boc_goc(psi - chi)
            w_ngang = -np.sin(chi) * w[0] + np.cos(chi) * w[1]
            p, p_cham = dinfo["e_ngang"], -np.sin(chi) * v[0] + np.cos(chi) * v[1]                              # (8): V·sinψ̃·cosγ + w_ngang
            a = g * t_max / (2.0 * self.k1)
            psi_max = np.arctan(a / Va) + np.arcsin(min(abs(w_ngang) / (cg_min * np.hypot(a, Va)), 1.0))        # (17)
            psi_max = min(psi_max, np.radians(89.0))
            if abs(lech) > psi_max:
                return -np.sign(lech) * self.phi_max, dinfo["Va"]
            m2 = 0.5 * g * t_max * np.cos(psi_max) * cg_min
            s2 = np.clip(self.k2 * (self.k1 * p + p_cham), -m2, m2)
            return -np.arctan(np.clip((self.k1 * p_cham + s2) / (g * np.cos(lech) * cg), -t_max, t_max)), dinfo["Va"]
        cung = dinfo["doan"]
        r = np.asarray(x[:2], dtype=float) - cung.tam
        d, lam = max(float(np.hypot(*r)), 1.0), cung.lam
        d_cham, pha_cham = float(r @ v[:2]) / d, float(r[0] * v[1] - r[1] * v[0]) / d ** 2
        lech = boc_goc(psi - np.arctan2(r[1], r[0]) - lam * 0.5 * np.pi)
        if d < self.D_MIN * cung.R:
            return 0.0, dinfo["Va"]
        m5 = 0.5 * g * t_max * np.cos(self.PSI_MAX_VONG) * cg_min
        nguong = max(self.PSI_MAX_VONG, np.arcsin(min((np.hypot(w[0], w[1]) + m5 / self.k4) / (Va * cg_min), 1.0)) + np.radians(5.0))
        if abs(lech) >= min(nguong, np.radians(80.0)):
            return -np.sign(lech) * self.phi_max, dinfo["Va"]
        tu = d * pha_cham ** 2 + self.k4 * d_cham + np.clip(self.k5 * (self.k4 * (d - cung.R) + d_cham), -m5, m5)
        return np.arctan(tu / (lam * g * np.cos(lech) * cg)), dinfo["Va"]


def he_so_67(r, Tp):
    """Hệ số (k0, k1) của (15), bài [67], với P = 0, Q = I: hàng đầu của 𝒯3⁻¹𝒯2ᵀ, cho bậc điều khiển r và khoảng dự báo Tp [s]."""
    gt = [1.0]
    for i in range(1, r + 4):
        gt.append(gt[-1] * i)
    n = r + 1                                                        # τ̃_i = τ^(i+1)/(i+1)!, i = 1..r+1
    T3 = np.array([[1.0 / (gt[i + 2] * gt[j + 2] * (i + j + 5)) for j in range(n)] for i in range(n)])
    T2 = np.array([[1.0 / (gt[i + 2] * (i + 3 + k)) for k in range(2)] for i in range(n)])
    k = np.linalg.solve(T3, T2)[0]
    return float(k[0] / Tp ** 2), float(k[1] / Tp)


class QuanSatGio67:
    """Bộ quan sát gió (20), (22) của [67], phần ngang: ước lượng vị trí, gió ŵ và gia tốc gió â từ vị trí và vận tốc so với không khí.

    Sửa của nhóm ở phương trình thứ hai: ŵ' = â + l2·√l1·L^(2/3)·|e|^(1/3)·sign(e), không phải l2·L^(1/2)·|e|^(1/2) như in. Lý do: (1) để cả ba phương
    trình cùng bậc thuần nhất (e ~ λ³, gió ~ λ², gia tốc ~ λ, thời gian ~ λ) thì số mũ phải là 2/3, 1/3, 0; (2) bộ số in trong bài (L^(1/3) với 2/3,
    L^(1/2) với 1/2, L với 0) khớp đúng dạng đệ quy, trong đó phương trình thứ hai lấy căn của phần hiệu chỉnh ở phương trình thứ nhất,
    l1·L^(1/3)·|e|^(2/3), chứ không phải của e; thay vào thì ra hệ số trên. Đây là suy luận của nhóm từ các số in trong bài. Tính thử: bản in dao động
    mãi khoảng 0,2 m/s, bản sửa còn dưới 0,02 m/s. ban_in=True cho lại bản in để đối chiếu.
    Khởi tạo bằng gió đo ở bước đầu (bài không ghi giá trị đầu), nếu không thì mất khoảng 9 s mới bám tới gió 10 m/s."""

    def __init__(self, l=(2.0, 1.5, 1.5), L=1.0, ban_in=False):
        self.l, self.L = l, float(L)
        self.k2, self.mu = (l[1] * self.L ** 0.5, 0.5) if ban_in else (l[1] * l[0] ** 0.5 * self.L ** (2.0 / 3.0), 1.0 / 3.0)
        self.p = self.w = self.a = None

    def cap_nhat(self, p, v_khi, v_dat, dt):
        p = np.asarray(p, dtype=float)
        if self.p is None:
            self.p, self.w, self.a = p.copy(), np.asarray(v_dat, dtype=float) - v_khi, np.zeros(2)
        e = p - self.p
        s, m = np.sign(e), np.abs(e)
        w, a = self.w.copy(), self.a.copy()
        self.p = self.p + dt * (v_khi + self.w + self.l[0] * self.L ** (1.0 / 3.0) * m ** (2.0 / 3.0) * s)
        self.w = self.w + dt * (self.a + self.k2 * m ** self.mu * s)
        self.a = self.a + dt * self.l[2] * self.L * s
        return w, a


class BoB2BamToiUu(BoDanDuong):
    """B2, bài [67]: điều khiển dự báo dạng giải tích (24) với điểm chạy θ trên đường là một phần của bộ điều khiển, bù gió bằng (20), (22).

    Phần ngang của luật 3 chiều: γ và lệnh ν bỏ đi vì độ cao do vòng dùng chung giữ (chính bài cũng bay thử so sánh trong mặt phẳng).
    ψ trong (1) là hướng của vận tốc so với không khí (van_toc_khi), không phải góc mũi: lấy góc mũi thì khi nghiêng 40° bộ quan sát thấy một "gió" giả
    khoảng 2 m/s thổi ra ngoài cua. Tính cả góc trượt đo được. Thử ở các ô chỉnh với Tp = 8 s: dùng góc mũi hay bỏ góc trượt đều hỏng 13/36 chuyến, bản này 8/36
    (trước khi vòng dọc có bù độ dốc).
    Dấu lấy theo (24), u = −A⁻¹v. Công thức triển khai ở Phụ lục tr. 1007 in ngược dấu cả ba biến (nhóm kiểm lại; thay vào thì sai số tăng dần).
    θ là chiều dài cung [m] nên x_d' là vector đơn vị, x_d'' = độ cong × pháp tuyến. Lệnh góc nghiêng φ = arctan(Vω/g).
    Khi lệnh nghiêng bị chặn, gia tốc μ của điểm chạy tính theo tốc độ quay đã chặn (không chặn thì trùng (24)); với Q = I đây cũng là nghiệm tối ưu của
    (5) khi ω cố định. Bài coi máy bay làm được mọi lệnh; giữ nguyên μ thì điểm chạy tiến theo một lệnh rẽ mà máy bay không làm được.
    Mẫu số của (24) chặn dưới ở 0,2·V để không chia cho 0 khi hướng bay gần vuông góc với đường (lệch quá khoảng 78°).
    Bảo đảm hội tụ của bộ quan sát (Định lý 2) đòi gia tốc gió đổi không quá L; gió rối Dryden không thỏa điều kiện này.
    r = 1, P = 0, Q = I, hệ số bộ quan sát (2; 1,5; 1,5), L = 1 như khi bay thật. Tp là tham số chính: bài dùng 20 s ở 13–14 m/s."""

    def __init__(self, P, t0, limits, Tp=8.0, r=1, ban_in=False, **kw):
        super().__init__(P, t0, limits, **kw)
        self.k0, self.k1 = he_so_67(r, float(Tp))
        self.qs = QuanSatGio67(ban_in=ban_in)
        self.th = None                                              # (θ1, θ2) = (chiều dài cung, tốc độ của điểm chạy)

    def dan_duong(self, x, aux, dinfo, duong, dt):
        V, v, v_khi = max(float(aux["Va"]), 10.0), van_toc_mat_dat(x), van_toc_khi(x, aux)[:2]
        vcg, psi = max(float(np.hypot(*v_khi)), 5.0), float(np.arctan2(v_khi[1], v_khi[0]))                    # V·cosγ, ψ
        w, a = self.qs.cap_nhat(x[:2], v_khi, v[:2], dt)
        if self.th is None:
            self.th = np.array([dinfo["s_toan_cuc"], float(dinfo["t_vec"] @ v[:2])])
        xy, _, t, _, k = duong.mau(self.th[0])
        t, k = t[:, 0], float(k[0])
        e = np.asarray(x[:2], dtype=float) - xy[:, 0]
        e_cham = v_khi + w - t * self.th[1]
        vv = self.k0 * e + self.k1 * e_cham - k * np.array([-t[1], t[0]]) * self.th[1] ** 2 + a
        # A = [−V sinψ cosγ, −t_n; V cosψ cosγ, −t_e]; det A = V cosγ·cos(ψ − hướng đường), bằng 0 khi mũi vuông góc với đường
        om = (t[1] * vv[0] - t[0] * vv[1]) / max(vcg * (np.sin(psi) * t[1] + np.cos(psi) * t[0]), 0.2 * V)
        phi_c = float(np.clip(np.arctan(V * om / self.g), -self.phi_max, self.phi_max))
        om = self.g * np.tan(phi_c) / V                             # tốc độ quay sau khi chặn góc nghiêng
        mu = vcg * om * (np.cos(psi) * t[1] - np.sin(psi) * t[0]) + float(t @ (self.k0 * e + self.k1 * e_cham + a))
        self.th = self.th + dt * np.array([self.th[1], mu])
        return phi_c, dinfo["Va"]
