"""B4b: NMPC một tầng, ra thẳng cánh lái và ga, theo bài [98] (Reinhardt, Gros, Johansen, CCTA 2023).

Mỗi 0,05 s giải lại bài toán (28)–(31) cho 3 s sắp tới (N = 30 bước, 0,1 s mỗi bước) bằng một vòng SQP (sơ đồ RTI như bài):
- Dự đoán bằng mô hình phi tuyến 6 bậc tự do, có góc cánh lái và ga trong trạng thái; đầu vào là TỐC ĐỘ cánh lái độ cao, cánh liệng, ga và gia
  tốc của điểm chạy trên đường. Vì vậy giới hạn góc và giới hạn tốc độ của chúng là ràng buộc cứng.
- Hàm mục tiêu (24): lệch vị trí, lệch hướng bay so với đường, lệch tốc độ không khí, độ lớn đầu vào; trọng số theo (33), riêng k_p là tham số được chỉnh
  (bài dùng 0,02; giá trị chọn ở phuong_phap_so_sanh.py).
- Ràng buộc mềm (phạt ½·10³·s², kiểm mỗi 0,2 s với trọng số nhân đôi để tổng phạt như kiểm mỗi 0,1 s): tốc độ không khí, góc tấn, thêm góc nghiêng 45° như mọi phương pháp khác.
- Nhiễu mô men ba trục và lực đẩy ước lượng ở 100 Hz, giữ không đổi trong 3 s dự báo.
- Dừng khi 10 lần giải liên tiếp không ra nghiệm (mục IV-D của bài): tính là thất bại.

Khác bài, và vì sao:
- Cánh lái hướng: máy bay X8 của bài không có. Ở đây nó chạy theo bộ giảm chấn hướng dùng chung với B1–B4a, và bộ giảm chấn này nằm trong mô
  hình dự đoán. Thử cho bộ tối ưu điều khiển luôn cánh lái hướng thì nó cho máy bay trượt cạnh để rẽ gắt hơn, tốc độ tụt còn 17 m/s.
- Góc Euler thay cho ma trận quay: mô hình mô phỏng của nhóm cũng dùng góc Euler.
- Mô hình dự đoán trừ gió ước lượng khi tính lực khí động (bài chỉ thử gió giật, không có gió trung bình). Gió lọc cùng hệ số 0,03 mỗi 0,01 s như bộ quan
  sát nhiễu, tức 0,33 s. Lúc đầu nhóm lọc 5 s như vòng LQI thì B4b tụt độ cao: gió giật kéo dài vào mô hình qua mô men nhiễu nhưng không qua lực nâng, nên mô
  hình tưởng máy bay sắp rơi hoặc sắp vọt lên và giữ sai số đó suốt 3 s.
- Sàn ga của bộ tối ưu là mức cho lực đẩy nhỏ nhất (khoảng 0,15) thay vì 0. Trong mô hình cánh quạt của BM, dưới mức này tăng ga làm lực đẩy giảm (cánh quạt
  quay theo gió), nên bộ tối ưu một vòng lặp mắc kẹt ở ga 0 dù máy bay đang tụt độ cao. Đặt sàn như vậy không mất gì: lực đẩy nhỏ nhất vẫn đạt được.
- Mỗi vòng lặp có thêm số hạng hãm bước Levenberg–Marquardt 3·‖Δu/CO‖². Nó không đổi nghiệm khi vòng lặp đã hội tụ, chỉ giảm độ dài bước. Thiếu nó thì khi vào
  cua đúng lúc gió đứng mạnh, kế hoạch nhảy qua lại giữa hai lần giải (góc tấn dự đoán có lúc tới 20°) và 1/40 chuyến hỏng ở hai ô dễ. Chạy ba vòng lặp mỗi lần
  thay vì một thì số bước lớn không giảm. Hệ số 3 chọn ở k_p = 0,028, trước khi có ràng buộc điểm chạy không lùi: 0,3; 1; 3 trên cùng 72 chuyến thì hỏng 26, 26,
  24 chuyến, không ra nghiệm 19, 16, 1 lần trong khoảng 280 nghìn lần giải. Chia cho CO để không ghì điểm chạy, vì gia tốc của nó tính bằng m/s² nên lớn hơn hẳn
  tốc độ cánh lái tính bằng rad/s: ở k_p = 0,02 và 0,08 hỏng 21 và 21 trên 80 chuyến, không chia thì 23 và 22. Bài chỉ nói dùng một vòng lặp, không nói có
  hãm bước hay không.
- Bộ giải không ra nghiệm khi kế hoạch dự đoán đã phân kỳ, thường là lúc đường bay đòi quá sức máy bay. Khi đó dựng ngay kế hoạch mới quanh trạng thái hiện tại.
- Điểm chạy không được lùi: ṡ ≥ 0 ở mọi nút. Nhận xét 2 của bài bỏ ràng buộc này để máy bay còn bay được khi gió mạnh hơn nó, và cho rằng ràng buộc tốc độ
  không khí cùng số hạng hướng bay đủ giữ nó tiến tới. Ở đây gió tối đa 10 m/s, máy bay luôn bay trên 20 m/s nên lý do thứ nhất không có. Còn số hạng hướng bay
  không đủ khi k_p lớn: thiếu lực đẩy để leo thì bộ tối ưu cho máy bay quay đầu, bay ngược đường tới hơn 1 km (2 chuyến chỉnh tham số, k_p = 0,08 và 0,16).
- Bỏ (25)–(26), chặn điểm chạy trong hai đầu đường: ở đây đường được kéo dài thẳng ở hai đầu và chuyến bay kết thúc khi tới cuối đường.
- Đường tham số hóa bằng chiều dài cung nên đi qua chỗ nối các đoạn không phải đặt lại biến đường, việc bài nêu là khó. Trọng số của gia tốc
  điểm chạy đổi theo đơn vị: đường của bài dài 914,6 m cho mỗi đơn vị tham số (nhóm tính từ (32)).
- Trễ servo: bài không xét. Ở đây dự đoán trước trạng thái tới lúc lệnh mới có tác dụng, dựa trên các lệnh đã gửi.
- Bộ quan sát nhiễu: bài dẫn sang tài liệu [20] mà nhóm chưa đọc, chỉ cho hệ số 0,03. Nhóm tự viết: lọc chênh lệch giữa gia tốc đo và gia tốc
  mô hình với hệ số đó ở mỗi 0,01 s.
- Bài không ghi đơn vị của biến nới lỏng; nhóm dùng m/s và độ, và đặt riêng cho từng thời điểm (bài viết một véc tơ chung cho cả 3 s; thử cách đó thì khi đã vi
  phạm ở một thời điểm, các thời điểm sau vi phạm theo không mất thêm gì nên bộ tối ưu không kéo về). Khoảng tốc độ không khí 20–30 m/s:
  20 m/s là mức thấp nhất bộ A còn giữ được bay bằng với cánh lái độ cao 27,5°. Góc tấn theo bao bay.
- Bài không ghi đơn vị của tốc độ cánh lái trong R; nhóm hiểu là rad/s. Nếu là độ/s thì trọng số lớn gấp 3283 lần, không hợp với Hình 3 của bài, nơi cánh lái chạy
  từ −30° tới +20° trong vài giây đầu. Gia tốc điểm chạy chặn ở ±50 m/s² (bài có giới hạn này nhưng không cho số); chưa thấy chạm.
"""
from collections import deque

import daqp
import numpy as np

from .dan_duong import UocLuongGio, van_toc_mat_dat
from .giu_do_cao import DocBMRe
from .mav import CL_CD, derivatives, forces_moments, rk4

NX, NU = 18, 4                      # pn pe pd u v w φ θ ψ p q r | δe δa ξ δt | s ṡ ;  δ̇e δ̇a δ̇t s̈   (ξ: trạng thái bộ giảm chấn hướng)
CH = [0, 1, 3]                      # chỉ số δe, δa, δt trong bốn kênh (δe δa δr δt)
NHIEU = [9, 10, 11, 3]              # trạng thái nhận nhiễu: ṗ, q̇, ṙ (mô men / quán tính) và u̇ (lực đẩy / khối lượng)


def luc_day(P, Va, ga):
    """Lực đẩy và mô men cản cánh quạt, như mav.propulsion nhưng tính nhiều điểm một lúc."""
    rho, D, V_in = P["rho"], P["D_prop"], P["V_max"] * ga
    a = rho * D ** 5 / (2 * np.pi) ** 2 * P["C_Q0"]
    b = rho * D ** 4 / (2 * np.pi) * P["C_Q1"] * Va + P["K_Q"] * P["K_V"] / P["R_motor"]
    c = rho * D ** 3 * P["C_Q2"] * Va ** 2 - P["K_Q"] / P["R_motor"] * V_in + P["K_Q"] * P["i0"]
    n = (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0.0))) / (2 * a) / (2 * np.pi)              # vòng/s
    J = lambda c0, c1, c2: c0 * n * n + c1 * Va / D * n + c2 * (Va / D) ** 2
    return rho * D ** 4 * J(P["C_T0"], P["C_T1"], P["C_T2"]), rho * D ** 5 * J(P["C_Q0"], P["C_Q1"], P["C_Q2"])


def van_toc(X, w):
    """Từ 9 hàng (u v w φ θ ψ ...) của X: vận tốc NED (3, ...), vận tốc theo không khí trong hệ thân (3, ...), và sin/cos dùng lại."""
    u, v, wb, ph, th, ps = X[:6]
    cph, sph, cth, sth, cps, sps = np.cos(ph), np.sin(ph), np.cos(th), np.sin(th), np.cos(ps), np.sin(ps)
    a, b = sth * cps, sth * sps
    r1 = (cth * cps, cth * sps, -sth)
    r2 = (sph * a - cph * sps, sph * b + cph * cps, sph * cth)
    r3 = (cph * a + sph * sps, cph * b - sph * cps, cph * cth)
    v_ned = np.stack([r1[i] * u + r2[i] * v + r3[i] * wb for i in range(3)])
    khi = np.stack([g - (r[0] * w[0] + r[1] * w[1] + r[2] * w[2]) for g, r in ((u, r1), (v, r2), (wb, r3))])
    return v_ned, khi, (cph, sph, cth, sth)


def dong_hoc(P, X, D, w, nhieu):
    """Đạo hàm theo thời gian của 12 trạng thái máy bay: X (12, ...), D (4, ...) góc cánh lái và ga, w gió trung bình NED.

    Cùng phương trình với sim/mav.py (BM Eq. 3.13–3.16, 4.17–4.26); tests/ so hai bản với nhau."""
    v_ned, (ur, vr, wr), (cph, sph, cth, sth) = van_toc(X[3:9], w)
    u, v, wb = X[3:6]
    p, q, r = X[9:12]
    de, da, dr, ga = D
    m, g, c, b = P["mass"], P["g"], P["c"], P["b"]
    Va = np.sqrt(ur * ur + vr * vr + wr * wr)
    al, be = np.arctan2(wr, ur), np.arcsin(vr / Va)
    qS, cq, bp = 0.5 * P["rho"] * Va * Va * P["S"], c / (2 * Va), b / (2 * Va)
    CL, CD = CL_CD(P, al)
    ca, sa = np.cos(al), np.sin(al)
    nang = CL + P["C_L_q"] * cq * q + P["C_L_delta_e"] * de
    can = CD + P["C_D_q"] * cq * q + P["C_D_delta_e"] * (np.abs(de) if P.get("cd_de_abs", True) else de)
    T, Qp = luc_day(P, Va, ga)
    fx = -m * g * sth + T + qS * (nang * sa - can * ca)
    fy = m * g * cth * sph + qS * (P["C_Y_0"] + P["C_Y_beta"] * be + bp * (P["C_Y_p"] * p + P["C_Y_r"] * r) + P["C_Y_delta_a"] * da
                                   + P["C_Y_delta_r"] * dr)
    fz = m * g * cth * cph - qS * (nang * ca + can * sa)
    l = qS * b * (P["C_ell_0"] + P["C_ell_beta"] * be + bp * (P["C_ell_p"] * p + P["C_ell_r"] * r) + P["C_ell_delta_a"] * da
                  + P["C_ell_delta_r"] * dr) - Qp
    mm = qS * c * (P["C_m_0"] + P["C_m_alpha"] * al + P["C_m_q"] * cq * q + P["C_m_delta_e"] * de)
    n = qS * b * (P["C_n_0"] + P["C_n_beta"] * be + bp * (P["C_n_p"] * p + P["C_n_r"] * r) + P["C_n_delta_a"] * da
                  + P["C_n_delta_r"] * dr)
    qr = sph * q + cph * r
    out = np.empty_like(X)
    out[:3] = v_ned
    out[3] = r * v - q * wb + fx / m + nhieu[3]
    out[4] = p * wb - r * u + fy / m
    out[5] = q * u - p * v + fz / m
    out[6] = p + qr * sth / cth
    out[7] = cph * q - sph * r
    out[8] = qr / cth
    out[9] = P["G1"] * p * q - P["G2"] * q * r + P["G3"] * l + P["G4"] * n + nhieu[0]
    out[10] = P["G5"] * p * r - P["G6"] * (p * p - r * r) + mm / P["Jy"] + nhieu[1]
    out[11] = P["G7"] * p * q - P["G1"] * q * r + P["G4"] * l + P["G8"] * n + nhieu[2]
    return out


def tich_phan(P, giam, X, D, U, w, nhieu, h, n=2):
    """RK4, n bước con trong h giây. X (13, ...): 12 trạng thái máy bay và ξ; D (3, ...): δe, δa, δt, đổi đều với tốc độ U (3, ...).

    giam = (δr cân bằng, k_r, p_wo): bộ giảm chấn hướng δr = δr cân bằng + k_r(r − p_wo·ξ), ξ̇ = r − p_wo·ξ."""
    dr0, kr, pw = giam

    def f(X, D):
        loc = X[11] - pw * X[12]
        out = np.empty_like(X)
        out[:12] = dong_hoc(P, X[:12], (D[0], D[1], dr0 + kr * loc, D[2]), w, nhieu)
        out[12] = loc
        return out
    dt = h / n
    for _ in range(n):
        Dg, Dc = D + 0.5 * dt * U, D + dt * U
        k1 = f(X, D)
        k2 = f(X + 0.5 * dt * k1, Dg)
        k3 = f(X + 0.5 * dt * k2, Dg)
        k4 = f(X + dt * k3, Dc)
        X, D = X + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4), Dc
    return X


def giai_qp(H, g, G, lo, hi, xl, xu):
    """min ½zᵀHz + gᵀz, lo ≤ Gz ≤ hi, xl ≤ z ≤ xu, bằng DAQP (phương pháp tập ràng buộc tích cực, nghiệm chính xác). Trả về None nếu không ra nghiệm."""
    if not (np.all(np.isfinite(H)) and np.all(np.isfinite(G)) and np.all(np.isfinite(g))):
        return None
    z, _, co, _ = daqp.solve(H.copy(), g.copy(), G.copy(), np.concatenate([xu, hi]), np.concatenate([xl, lo]), np.zeros(len(xu) + len(hi), dtype=np.intc))
    return np.array(z) if co > 0 and np.all(np.isfinite(z)) else None


class BoB4bNMPC98:
    N, H, T_GIAI = 30, 0.1, 0.05
    Q_P, Q_ETA, Q_VA, R_CANH, R_DUONG = 50.0, 20.0, 0.3, 0.1, 1.0 / 914.6 ** 2           # (33); R_DUONG: 1 đổi theo đơn vị
    P_NOI, L_QS, LOI_MAX = 1e3, 0.03, 10
    LM, BUOC_LON = 3.0, 0.5                                         # hệ số hãm bước; bước lặp lớn hơn BUOC_LON thì đếm vào thống kê
    TAU_GIO = 0.01 / 0.03                                           # s, hằng số thời gian ứng với hệ số 0,03 mỗi 0,01 s của L_QS
    BUOC_MEM = 2                                                    # ràng buộc mềm đặt ở mỗi 0,2 s cho nhẹ; trọng số nhân 2 để tổng phạt như cũ
    V_MIN, V_MAX = 20.0, 30.0
    CO = np.array([1.0, 1.0, 0.3, 20.0])                            # tỉ lệ biến trong QP, chỉ để số học tốt hơn
    TT = np.array([3, 4, 5, 6, 7, 8, 9, 10, 11, 14, 12, 13, 15])    # các trạng thái ảnh hưởng tới động học, theo thứ tự sai phân
    EPS = np.array([1e-4] * 3 + [1e-6] * 7 + [1e-6] * 3 + [1e-5] * 3)

    def __init__(self, P, t0, limits, k_p=0.02):
        self.P, self.k_p = P, float(k_p)
        self.phi_max, self.V_bus = float(limits["phi_max"]), float(P["V_max"])
        d, r = np.radians(P["delta_max_deg"]), np.radians(P["rate_max_deg_s"])
        self.goc_lo, self.goc_hi = np.array([-d, -d, -d, P["throttle_min"]]), np.array([d, d, d, P["throttle_max"]])
        g = np.linspace(0.0, 0.5, 501)
        self.goc_lo[3] = max(self.goc_lo[3], g[np.argmin(luc_day(P, self.V_MAX, g)[0])])        # sàn ga, xem "Khác bài"
        self.toc_max = np.array([r, r, r, P["throttle_slew"]])
        self.al_deg = (float(P["alpha_min_deg"]), float(P["alpha_max_deg"]))
        huong = DocBMRe(P, t0, limits)
        self.giam, self.xi = (float(t0["u"][2]), float(huong.k_r), float(huong.p_wo)), 0.0
        self.goc = np.array(t0["u"], dtype=float)                   # góc cánh lái và ga thật ở bước vừa qua
        self.gio, self.nhieu, self.x_cu = UocLuongGio(self.TAU_GIO), np.zeros(4), None
        self.k, self.loi, self.X, self.U = 0, 0, None, None
        self.thong_ke = dict(lan_giai=0, khong_ra_nghiem=0, buoc_lon=0, noi_toc_do=0, noi_goc_tan=0, noi_nghieng=0)       # noi_*: số lần giải có ràng buộc mềm bị vượt

    # ------------------------------------------------------------------------------------------------ dự đoán
    def _mot_buoc(self, X, U, w):
        """Trạng thái (18, ...) sau một bước H từ X với đầu vào U (4, ...)."""
        h, Z = self.H, np.concatenate([X[:12], X[14:15]])
        Z[:3] = 0.0                                                 # vị trí không ảnh hưởng động học: bỏ đi cho khỏi mất chữ số
        F = tich_phan(self.P, self.giam, Z, X[[12, 13, 15]], U[:3], w, self.nhieu, h)
        Y = np.empty_like(X)
        Y[:12], Y[14] = F[:12], F[12]
        Y[:3] += X[:3]
        Y[[12, 13, 15]] = X[[12, 13, 15]] + h * U[:3]
        Y[16], Y[17] = X[16] + h * X[17] + 0.5 * h * h * U[3], X[17] + h * U[3]
        return Y

    def _tuyen_tinh(self, X, U, w):
        """Trạng thái sau một bước từ từng nút và đạo hàm A (N, 18, 18), B (N, 18, 4), bằng sai phân trên mô hình tính đồng loạt."""
        N, h, m = self.N, self.H, len(self.TT)
        Xb, Ub = np.repeat(X[:, None, :N], 1 + m + 3, axis=1), np.repeat(U[:, None, :], 1 + m + 3, axis=1)
        i = np.arange(m)
        Xb[self.TT, 1 + i] += self.EPS[:m, None]
        i = np.arange(3)
        Ub[i, 1 + m + i] += self.EPS[m:, None]
        Y = self._mot_buoc(Xb, Ub, w)
        J = ((Y[:, 1:] - Y[:, :1]) / self.EPS[None, :, None]).transpose(2, 0, 1)
        J[:, :3] = ((Y[:3, 1:] - Xb[:3, 1:] - Y[:3, :1] + Xb[:3, :1]) / self.EPS[None, :, None]).transpose(2, 0, 1)
        A, B = np.zeros((N, NX, NX)), np.zeros((N, NX, NU))
        A[:, :, self.TT] = J[:, :, :m]
        A[:, [0, 1, 2, 16, 17], [0, 1, 2, 16, 17]] = 1.0
        A[:, 16, 17] = h
        B[:, :, :3] = J[:, :, m:]
        B[:, 16, 3], B[:, 17, 3] = 0.5 * h * h, h
        return Y[:, 0], A, B

    def _phan_du(self, X, w, duong, Va_ref):
        """Số hạng của (24) ở mọi nút dưới dạng r (N+1, 7), J (N+1, 7, 18); và Va, α [độ] kèm đạo hàm theo u v w φ θ ψ."""
        M = X.shape[1]
        Z = np.repeat(X[3:9, None, :], 7, axis=1)
        i = np.arange(6)
        eps = np.array([1e-4] * 3 + [1e-6] * 3)
        Z[i, 1 + i] += eps[:, None]
        v, khi, _ = van_toc(Z, w)
        eta, Va, al = v / np.sqrt(np.sum(v * v, axis=0)), np.sqrt(np.sum(khi * khi, axis=0)), np.degrees(np.arctan2(khi[2], khi[0]))
        dao = lambda f: (f[..., 1:, :] - f[..., :1, :]) / eps[:, None]
        xy, h, t, dh, k = duong.mau(X[16])
        dai = np.sqrt(1.0 + dh * dh)
        a_p, a_e, a_v = self.k_p * np.sqrt(self.Q_P), np.sqrt(self.Q_ETA), np.sqrt(self.Q_VA)
        r, J = np.zeros((M, 7)), np.zeros((M, 7, NX))
        r[:, 0], r[:, 1], r[:, 2] = a_p * (X[0] - xy[0]), a_p * (X[1] - xy[1]), a_p * (X[2] + h)
        i = np.arange(3)
        J[:, i, i] = a_p
        J[:, 0, 16], J[:, 1, 16], J[:, 2, 16] = -a_p * t[0], -a_p * t[1], a_p * dh
        r[:, 3:6] = a_e * (eta[:, 0] - np.stack([t[0], t[1], -dh]) / dai).T
        J[:, 3:6, 3:9] = a_e * dao(eta).transpose(2, 0, 1)
        J[:, 3, 16], J[:, 4, 16] = a_e * k * t[1] / dai, -a_e * k * t[0] / dai
        r[:, 6] = a_v * (Va[0] - Va_ref)
        dVa, dal = dao(Va).T, dao(al).T
        J[:, 6, 3:9] = a_v * dVa
        return r, J, Va[0], dVa, al[0], dal

    # ------------------------------------------------------------------------------------------------ một vòng SQP
    def _vong(self, x0, w, duong, Va_ref):
        """Tuyến tính hóa quanh (self.X, self.U), khử trạng thái, giải QP, cập nhật. Trả về độ lớn bước, hoặc None nếu không ra nghiệm."""
        N, X, U, m = self.N, self.X, self.U, NU * self.N
        x1, A, B = self._tuyen_tinh(X, U, w)
        r, J, Va, dVa, al, dal = self._phan_du(X, w, duong, Va_ref)
        Gx, e = np.zeros((N + 1, NX, m)), np.zeros((N + 1, NX))
        e[0] = x0 - X[:, 0]
        for k in range(N):
            j = NU * k
            Gx[k + 1, :, :j] = A[k] @ Gx[k, :, :j]
            Gx[k + 1, :, j:j + NU] = B[k]
            e[k + 1] = A[k] @ e[k] + x1[:, k] - X[:, k + 1]
        co = np.tile(self.CO, N)
        Gx *= co
        K = np.arange(self.BUOC_MEM, N + 1, self.BUOC_MEM)
        nk, ns = len(K), 3 * len(K)                                 # biến nới: tốc độ, góc tấn, góc nghiêng ở từng nút trong K
        M = np.matmul(J[1:N], Gx[1:N]).reshape(-1, m)               # chi phí tính ở nút 0..N−1; nút 0 không phụ thuộc đầu vào
        r0 = (r[1:N] + np.einsum("kij,kj->ki", J[1:N], e[1:N])).ravel()
        R = np.tile([self.R_CANH] * 3 + [self.R_DUONG], N)
        u = U.T.ravel()
        H = np.zeros((m + ns, m + ns))
        H[:m, :m] = 2.0 * (M.T @ M)
        i = np.arange(m)
        H[i, i] += 2.0 * (R * co * co + self.LM)
        i = np.arange(m, m + ns)
        H[i, i] = self.P_NOI * self.BUOC_MEM
        g = np.concatenate([2.0 * (M.T @ r0) + 2.0 * R * co * u, np.zeros(ns)])
        # góc cánh lái và ga: ràng buộc cứng ở mọi nút
        d_i = [12, 13, 15]
        goc, n0, n1 = (X[d_i, 1:].T + e[1:][:, d_i]).ravel(), 3 * N, 4 * N
        G = np.zeros((n1 + 2 * ns, m + ns))
        lo, hi = np.full(n1 + 2 * ns, -1e30), np.empty(n1 + 2 * ns)
        G[:n0, :m] = Gx[1:][:, d_i].reshape(n0, m)
        lo[:n0] = np.minimum(np.tile(self.goc_lo[CH], N) - goc, -1e-9)
        hi[:n0] = np.maximum(np.tile(self.goc_hi[CH], N) - goc, 1e-9)
        # điểm chạy không lùi, ṡ ≥ 0 ở mọi nút: chỉ phụ thuộc gia tốc điểm chạy nên luôn thỏa được
        G[n0:n1, :m], lo[n0:n1], hi[n0:n1] = Gx[1:, 17], -(X[17, 1:] + e[1:, 17]), 1e30
        # tốc độ không khí, góc tấn, góc nghiêng [m/s, độ, độ]: thấp ≤ y + dy·z ± s ≤ cao
        dZ, ez = Gx[K][:, 3:9], e[K][:, 3:9]
        dy = np.stack([np.einsum("ki,kij->kj", dVa[K], dZ), np.einsum("ki,kij->kj", dal[K], dZ), np.degrees(Gx[K, 6])])
        y = np.stack([Va[K] + np.sum(dVa[K] * ez, axis=1), al[K] + np.sum(dal[K] * ez, axis=1), np.degrees(X[6, K] + e[K, 6])])
        ph = np.degrees(self.phi_max)
        for i, (thap, cao) in enumerate(((self.V_MIN, self.V_MAX), self.al_deg, (-ph, ph))):
            s = m + nk * i + np.arange(nk)
            for j, (dau, b) in enumerate(((1.0, cao - y[i]), (-1.0, y[i] - thap))):
                o = n1 + (2 * i + j) * nk + np.arange(nk)
                G[o, :m], G[o, s], hi[o] = dau * dy[i], -1.0, b
        tm = np.tile(np.append(self.toc_max[CH] * (1.0 - 1e-9), 50.0), N)
        xl, xu = np.concatenate([(-tm - u) / co, np.zeros(ns)]), np.concatenate([(tm - u) / co, np.full(ns, 1e4)])
        z = giai_qp(H, g, G, lo, hi, np.minimum(xl, 0.0), np.maximum(xu, 0.0))
        self.thong_ke["lan_giai"] += 1
        if z is None:
            self.thong_ke["khong_ra_nghiem"] += 1
            return None
        for ten, s in zip(("noi_toc_do", "noi_goc_tan", "noi_nghieng"), z[m:].reshape(3, nk)):
            self.thong_ke[ten] += int(np.max(s) > 1e-2)
        self.X = X + (e + Gx @ z[:m]).T
        self.U = U + (co * z[:m]).reshape(N, NU).T
        b = float(np.max(np.abs(z[:m])))
        self.thong_ke["buoc_lon"] += int(b > self.BUOC_LON)
        return b

    @staticmethod
    def _doi(U):
        """Dời chuỗi đầu vào nửa bước (0,05 s trên lưới 0,1 s)."""
        return np.hstack([0.5 * (U[:, :-1] + U[:, 1:]), U[:, -1:]])

    def _giai(self, x, w, duong, Va_ref, dt):
        """Dự đoán tới lúc lệnh mới có tác dụng, dời nghiệm cũ, chạy một vòng SQP. Lần đầu, hoặc khi không ra nghiệm vì kế hoạch cũ đã phân kỳ: dựng kế hoạch
        mới quanh trạng thái hiện tại rồi lặp tới khi hội tụ. Vẫn không ra nghiệm thì đi tiếp kế hoạch cũ và báo lỗi."""
        xp, g, xi = np.array(x), self.goc.copy(), self.xi
        for c in self.hang_doi:
            g = g + np.clip(c - g, -self.toc_max * dt, self.toc_max * dt)
            try:
                xp = rk4(self.P, xp, g, self.V_bus, dt, w)
            except RuntimeError:                                    # máy bay đã ra ngoài vùng của mô hình: để mô phỏng tự dừng
                self.X, self.goc0 = None, g
                return False
            xp[NHIEU] += self.nhieu * dt
            xi += dt * (xp[11] - self.giam[2] * xi)
        x0 = np.concatenate([xp, [g[0], g[1], xi, g[3]], self.z])
        U_cu = np.zeros((NU, self.N)) if self.U is None else self._doi(self.U)
        b = None
        if self.X is not None:                                      # dời nửa bước: 0,05 s trên lưới 0,1 s
            self.X = np.hstack([0.5 * (self.X[:, :-1] + self.X[:, 1:]), 1.5 * self.X[:, -1:] - 0.5 * self.X[:, -2:-1]])
            self.U = U_cu
            b = self._vong(x0, w, duong, Va_ref)
        if b is None:                                               # kế hoạch mới: giữ nguyên mọi thứ như lúc này, chỉ vị trí và điểm trên đường tiến đều
            t = self.H * np.arange(self.N + 1)
            self.X, self.U = np.repeat(x0[:, None], self.N + 1, axis=1), np.zeros((NU, self.N))
            self.X[:3] += van_toc(x0[3:12, None], w)[0] * t
            self.X[16] += x0[17] * t
            for _ in range(15):
                buoc = self._vong(x0, w, duong, Va_ref)
                if buoc is None:                                    # dùng kế hoạch của vòng lặp trước đó, nếu có
                    break
                b = buoc
                if b < 1e-3:
                    break
        if b is None:
            self.X, self.U = None, U_cu
        self.goc0, self.u0 = g, self.U[:, 0].copy()
        return b is not None

    def __call__(self, x, aux, dinfo, duong, dt):
        x = np.array(x, dtype=float)
        n_giai = int(round(self.T_GIAI / dt))
        if self.k == 0:
            self.hang_doi = deque(self.goc.copy() for _ in range(int(round(self.P["delay_servo"] / dt))))
            self.z = np.array([dinfo["s_toan_cuc"], float(dinfo["t_vec"] @ van_toc_mat_dat(x)[:2])])
        w = self.gio.cap_nhat(x, aux, dt)
        self.goc[3] = float(aux["V_in"]) / self.V_bus               # ga đo được (có thể đã bị nguồn cắt)
        if self.x_cu is not None:                                   # quan sát nhiễu
            fm, _ = forces_moments(self.P, self.x_cu, self.goc, self.V_bus, w)
            f = derivatives(self.P, self.x_cu, fm)[NHIEU]
            self.nhieu += self.L_QS * ((x[NHIEU] - self.x_cu[NHIEU]) / dt - f - self.nhieu)
        self.x_cu = x
        self.xi += dt * (x[11] - self.giam[2] * self.xi)
        j = self.k % n_giai
        if j == 0:
            if self.k:
                T = n_giai * dt
                self.z = np.array([self.z[0] + T * self.z[1] + 0.5 * T * T * self.u0[3], self.z[1] + T * self.u0[3]])
            self.loi = 0 if self._giai(x, w, duong, dinfo["Va"], dt) else self.loi + 1
        lenh = np.empty(4)
        lenh[CH] = self.goc0[CH] + (j + 1) * dt * self.u0[:3]
        lenh[2] = self.giam[0] + self.giam[1] * (x[11] - self.giam[2] * self.xi)
        lenh = np.clip(lenh, self.goc_lo, self.goc_hi)
        self.hang_doi.append(lenh)
        cu = self.hang_doi.popleft()
        self.goc[:3] += np.clip(cu[:3] - self.goc[:3], -self.toc_max[:3] * dt, self.toc_max[:3] * dt)
        self.k += 1
        # servo tự trễ nên gửi lệnh mới; ga không trễ nên gửi lệnh ứng với cùng thời điểm tác dụng
        return np.array([lenh[0], lenh[1], lenh[2], cu[3]]), dict(dung=self.loi >= self.LOI_MAX)
