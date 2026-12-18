"""Kịch bản rẽ ở một góc đường bay, dùng cho mô hình AI dự đoán tình huống khó (Issue #1 mục 6).

Đường bay gấp khúc w0 → w1 → w2 (bay bằng ở 100 m, tốc độ khí V không đổi), góc đổi hướng Δχ tại w1. Máy bay bám đường
bằng dẫn đường theo BM Ch. 10–11:
    - bám đường thẳng (BM Eq. 10.8): χ_c = χ_q − χ∞ (2/π) atan(k_path e_py);
    - bám cung tròn bán kính R (BM Eq. 10.14): χ_c = φ + λ [π/2 + atan(k_orbit (d − R)/R)];
    - chuyển đoạn bằng cung bo (fillet) bán kính R như thuật toán bám điểm có cung bo của BM Ch. 11: rời đoạn 1 ở z1 cách
      w1 một khoảng R/tan(ϱ/2) (ϱ là góc giữa hai đoạn), bám cung tâm c, vào đoạn 2 ở z2. R = 0: góc gấp, đổi đoạn khi qua w1.
Lệnh hướng do dẫn đường tính được đưa vào bộ lái tự động mốc (BM Ch. 6, ωn = 9) thay cho lệnh hướng của nhiệm vụ.

Hành động của bộ lập quỹ đạo là bán kính R, viết qua góc nghiêng tương đương φ_eq = atan(V²/(g R)) (rẽ phối hợp, BM Ch. 5):
R nhỏ (φ_eq lớn) thì đường gần góc gấp nhưng khó bám; R lớn thì dễ nhưng cắt góc nhiều (lệch khỏi đường gấp khúc vào trong
R (1/cos(Δχ/2) − 1)). Đây đúng ý "chấp nhận sai số ban đầu để dễ điều khiển" của Issue #1 mục 6.

"Khó" (nhãn cho mô hình AI) khi có ít nhất một điều sau:
    - cơ cấu chấp hành chạm giới hạn: cánh liệng hoặc cánh lái độ cao ở giới hạn góc, hoặc cánh liệng ở giới hạn tốc độ,
      tổng quá T_GH (s);
    - không bám được đường đã định (đường bo): lệch ngang lớn nhất quá E_MAX (m), hoặc độ cao lệch quá H_MAX (m);
    - mất kiểm soát.
"""
import numpy as np

from sim import kich_ban
from sim.autopilot import Autopilot
from sim.gio import Gio
from sim.model import HybridUAV

G = 9.81
CHI_INF = np.radians(60.0)      # THIẾT KẾ: BM Eq. 10.8 yêu cầu χ∞ ∈ (0, π/2]
K_PATH = 0.02                   # 1/m, THIẾT KẾ: chuyển tiếp về đường dài cỡ 1/k = 50 m (2 s ở 25 m/s)
K_ORBIT = 4.0                   # THIẾT KẾ
T_GH, E_MAX, H_MAX = 0.1, 10.0, 10.0      # SIÊU THAM SỐ của nhãn "khó" (s, m, m), nhóm chọn, ghi trong docs/AI_DU_DOAN.md
L_TRUOC, L2 = 200.0, 250.0      # m: đoạn thẳng tối thiểu trước điểm vào cung, đoạn bay tiếp sau khi vào đoạn 2
CUA_SO = 100.0                  # m: chỉ chấm từ khi còn CUA_SO mét tới điểm vào cung (bỏ quá độ lúc bắt đầu mô phỏng)
H0 = 100.0


def R_tu_phi(V, phi_deg):
    return V ** 2 / (G * np.tan(np.radians(phi_deg)))


def phi_tu_R(V, R):
    return float(np.degrees(np.arctan(V ** 2 / (G * R)))) if R > 0 else 90.0


class DuongBo:
    """Đường w0 → w1 → w2 có cung bo bán kính R (R = 0: góc gấp). Toạ độ (bắc, đông) [m]."""

    def __init__(self, dchi_deg, R, trai=True, L1=None):
        a = np.radians(dchi_deg) * (-1 if trai else 1)       # rẽ trái: hướng giảm (χ đo từ bắc theo chiều kim đồng hồ)
        self.q0, self.q1 = np.array([1.0, 0.0]), np.array([np.cos(a), np.sin(a)])
        rho = np.arccos(np.clip(-self.q0 @ self.q1, -1, 1))  # góc trong giữa hai đoạn (BM ký hiệu ϱ)
        d = R / np.tan(rho / 2) if R > 0 else 0.0
        self.L1 = d + L_TRUOC if L1 is None else max(L1, d + CUA_SO)   # đủ đoạn thẳng trước điểm vào cung
        self.w0, self.w1 = np.zeros(2), np.array([self.L1, 0.0])
        self.w2 = self.w1 + 3000.0 * self.q1
        self.R, self.dchi = R, np.radians(dchi_deg)
        if R > 0:
            self.z1, self.z2 = self.w1 - d * self.q0, self.w1 + d * self.q1
            n = (self.q0 - self.q1) / np.linalg.norm(self.q0 - self.q1)
            self.c = self.w1 - R / np.sin(rho / 2) * n
            self.lam = np.sign(self.q0[0] * self.q1[1] - self.q0[1] * self.q1[0])
        else:
            self.z1 = self.z2 = self.w1
        self.trang_thai, self.vet = 1, []

    def _duong_thang(self, p, r, q):
        chi_q = np.arctan2(q[1], q[0])
        e = -np.sin(chi_q) * (p[0] - r[0]) + np.cos(chi_q) * (p[1] - r[1])
        return chi_q - CHI_INF * 2 / np.pi * np.arctan(K_PATH * e)

    def chi_c(self, pn, pe):
        p = np.array([pn, pe])
        self.vet.append(p)
        if self.trang_thai == 1 and (p - self.z1) @ self.q0 >= 0:
            self.trang_thai = 2 if self.R > 0 else 3
        if self.trang_thai == 2 and (p - self.z2) @ self.q1 >= 0:
            self.trang_thai = 3
        if self.trang_thai == 1:
            return self._duong_thang(p, self.w0, self.q0)
        if self.trang_thai == 3:
            return self._duong_thang(p, self.w1, self.q1)
        d = np.linalg.norm(p - self.c)
        vphi = np.arctan2(p[1] - self.c[1], p[0] - self.c[0])
        return vphi + self.lam * (np.pi / 2 + np.arctan(K_ORBIT * (d - self.R) / self.R))

    # --- đo sai lệch sau khi bay -------------------------------------------------------------------------------------
    def _kc_doan(self, P, a, q, L):
        s = np.clip((P - a) @ q, 0, L)
        return np.linalg.norm(P - (a + s[:, None] * q), axis=1)

    def lech_duong_bo(self, P):
        """Khoảng cách tới đường đã định (đoạn 1 tới z1, cung, đoạn 2 từ z2)."""
        d1 = self._kc_doan(P, self.w0, self.q0, (self.z1 - self.w0) @ self.q0)
        d3 = self._kc_doan(P, self.z2, self.q1, 1e4)
        if self.R <= 0:
            return np.minimum(d1, d3)
        g = np.arctan2(P[:, 1] - self.c[1], P[:, 0] - self.c[0])
        g1 = np.arctan2(*(self.z1 - self.c)[::-1])
        g2 = np.arctan2(*(self.z2 - self.c)[::-1])
        tren_cung = np.mod(self.lam * (g - g1), 2 * np.pi) <= np.mod(self.lam * (g2 - g1), 2 * np.pi)
        d2 = np.where(tren_cung, np.abs(np.linalg.norm(P - self.c, axis=1) - self.R), np.inf)
        return np.minimum(np.minimum(d1, d3), d2)

    def lech_gap_khuc(self, P):
        """(lệch ra ngoài góc lớn nhất, cắt vào trong góc lớn nhất) so với đường gấp khúc w0 → w1 → w2 [m]."""
        d = np.minimum(self._kc_doan(P, self.w0, self.q0, self.L1), self._kc_doan(P, self.w1, self.q1, 1e4))
        n_trong = self.q1 - self.q0                      # hướng vào trong góc
        ngoai = (P - self.w1) @ n_trong < 0
        return float(np.max(d[ngoai], initial=0.0)), float(np.max(d[~ngoai], initial=0.0))


V_THIET_KE = 25.0              # m/s: hệ số bộ mốc tính ở đây cho mọi tốc độ bay (như nhiệm vụ chuẩn, trim 25 m/s)


def lop_bo_lai(duong):
    """Lớp bộ lái tự động mốc nhận lệnh hướng từ dẫn đường duong (dùng với y_tuong._chung.chay_voi).
    Hệ số khuếch đại tính ở V_THIET_KE (như bộ mốc của nhiệm vụ chuẩn), chỉ lượng trim (u, θ) lấy ở tốc độ bay thật.
    Lý do: tính lại hệ số BM Ch. 6 với ωn = 9 ở tốc độ trim khoảng 27 m/s cho kp_θ ≈ 0 (ωn² ≈ a_θ2, BM Eq. 6.9), vòng độ
    cao mất tác dụng và máy bay tụt độ cao đều; trên khoảng 27,5 m/s kp_θ đổi dấu (docs/AI_DU_DOAN.md)."""
    class APDanDuong(Autopilot):
        def __init__(self, P, trim, limits, wn_th=15.0):
            super().__init__(P, trim, limits, wn_th=wn_th)
            from sim.trim import trim as tinh_trim
            a = Autopilot(P, tinh_trim(P, V_THIET_KE), limits, wn_th=wn_th)
            self.kp_phi, self.kd_phi, self.kp_th, self.kd_th = a.kp_phi, a.kd_phi, a.kp_th, a.kd_th
            self.chi.kp, self.chi.ki, self.h.kp, self.h.ki = a.chi.kp, a.chi.ki, a.h.kp, a.h.ki

        def __call__(self, x, aux, cmd, dt):
            c = dict(cmd)
            c["chi"] = duong.chi_c(x[0], x[1])
            return super().__call__(x, aux, c, dt)
    return APDanDuong


def tend_goc(V, dchi_deg, R, L1):
    """Thời gian mô phỏng cho một lần bay qua góc có điểm góc ở L1 và cung bán kính R."""
    cung = R * np.radians(dchi_deg) if R > 0 else 0.0
    return (L1 + L2 + cung) / V + 5.0


def chay_goc(V, dchi_deg, R, muc_gio="khong", seed=0, trai=True, dt=0.01, wn_th=9.0, L1=None, Tend=None, k0=None):
    """Một lần bay qua góc. Trả về dict kết quả (khó hay không và các số đo). L1: vị trí điểm góc trên đoạn 1 [m];
    mặc định ngay sau đoạn thẳng L_TRUOC trước điểm vào cung. Khi so nhiều cách rẽ trên cùng chuỗi gió, đặt cùng L1 để
    máy bay tới góc cùng lúc, và cùng Tend: sim/gio.py sinh kênh v, w sau kênh u từ cùng một bộ sinh số ngẫu nhiên, nên
    khác Tend thì cùng seed vẫn ra chuỗi gió v, w khác (chỉ kênh u giống). k0: chỉ số bước bắt đầu cửa sổ chấm; mặc
    định lúc còn CUA_SO mét tới điểm vào cung."""
    from y_tuong._chung import _thay_the
    duong = DuongBo(dchi_deg, R, trai, L1)
    Tend = tend_goc(V, dchi_deg, R, duong.L1) if Tend is None else Tend
    gio = Gio(muc_gio, Tend=Tend + 1.0, dt=dt, seed=seed, V=V)
    lenh = lambda t: dict(h=H0, Va=V, chi=0.0)
    with _thay_the(autopilot=lop_bo_lai(duong)):
        L, info = kich_ban.chay(HybridUAV(dt=dt, gioi_han_nguon=True), lenh=lenh, Tend=Tend, Va0=V, h0=H0, gio=gio,
                                wn_th=wn_th)
    P = np.array(duong.vet[:len(L["t"])])
    tt = L["t"][1] - L["t"][0]
    if k0 is None:
        k0 = int(np.argmax((P - duong.z1) @ duong.q0 >= -CUA_SO))  # cửa sổ chấm: từ CUA_SO m trước điểm vào cung
    P, L = P[k0:], {k: v[k0:] for k, v in L.items()}
    ra, vao = duong.lech_gap_khuc(P)
    kq = dict(V=V, dchi=dchi_deg, R=R, phi_eq=phi_tu_R(V, R), muc_gio=muc_gio, seed=seed, trai=trai, k0=k0, Tend=Tend, L1=duong.L1,
              mat_kiem_soat=info["t_hong"] is not None,
              t_gh_a=float(np.sum(L["sat_a"]) * tt), t_toc_a=float(np.sum(L["rate_a"]) * tt),
              t_gh_e=float(np.sum(L["sat_e"]) * tt), e_duong=float(np.max(duong.lech_duong_bo(P))),
              lech_ngoai=ra, cat_trong=vao, dh=float(np.max(np.abs(L["h"] - H0))),
              t_ga_cat=float(np.sum(L["pwr_lim"]) * tt), phi_max=float(np.degrees(np.max(np.abs(L["phi"])))))
    kq["kho"] = bool(kq["mat_kiem_soat"] or kq["t_gh_a"] + kq["t_toc_a"] + kq["t_gh_e"] > T_GH
                     or kq["e_duong"] > E_MAX or kq["dh"] > H_MAX)
    kq["vet"], kq["log"], kq["e_t"] = P, L, duong.lech_duong_bo(P)
    return kq


# --- Vòng 2: nhãn tương đối (docs/AI_DU_DOAN.md mục 6) ------------------------------------------------------------------
def chay_thang(V, muc_gio, seed, trai, L1, Tend, dt=0.01, wn_th=9.0):
    """Lần bay THẲNG cùng chuỗi gió, cùng Tend và cùng chỗ xuất phát với các lần bay qua góc có điểm góc ở L1. Cửa sổ
    chấm từ bước 0 để mọi cách rẽ đều cắt được đúng đoạn cùng thời điểm (xem tuong_doi)."""
    return chay_goc(V, 0.0, 0.0, muc_gio, seed, trai, dt, wn_th, L1=L1, Tend=Tend, k0=0)


def _bao_hoa(L, m):
    return (L["sat_a"][:m] > 0) | (L["rate_a"][:m] > 0) | (L["sat_e"][:m] > 0)


def tuong_doi(k, thang):
    """Phần khó DO RẼ GÂY RA: so lần bay qua góc k với lần bay thẳng cùng chuỗi gió (thang = chay_thang(...)), từng
    thời điểm trong cửa sổ chấm của k. Hai lần bay giống hệt nhau tới lúc vào cung, nên hiệu số chỉ còn phần do rẽ.
        t_gh_rel  tổng thời gian cơ cấu chấp hành chạm giới hạn khi rẽ mà lần bay thẳng cùng lúc không chạm [s]
        e_rel     lệch khỏi đường đã định lớn nhất vượt quá lệch của lần bay thẳng cùng lúc [m]
        h_rel     chênh độ cao lớn nhất giữa hai lần bay cùng lúc [m]
    Nhãn kho_rel dùng cùng ngưỡng T_GH, E_MAX, H_MAX như nhãn tuyệt đối. Không gió thì lần bay thẳng không lệch, không
    chạm giới hạn, nên kho_rel trùng nhãn tuyệt đối. Giới hạn: chạm giới hạn trùng lúc với lần bay thẳng không được
    tính cho rẽ (đếm thiếu); hiệu của hai độ lệch không dấu chỉ là xấp xỉ phần lệch do rẽ."""
    k0, n = k["k0"], len(k["log"]["t"])
    Lt = {c: v[k0:k0 + n] for c, v in thang["log"].items()}
    m = min(n, len(Lt["t"]))
    tt = k["log"]["t"][1] - k["log"]["t"][0]
    r = dict(t_gh_rel=float(np.sum(_bao_hoa(k["log"], m) & ~_bao_hoa(Lt, m)) * tt),
             e_rel=float(np.max(k["e_t"][:m] - thang["e_t"][k0:k0 + m])),
             h_rel=float(np.max(np.abs(k["log"]["h"][:m] - Lt["h"][:m]))))
    t_gh_thang = float(np.sum(_bao_hoa(Lt, m)) * tt)
    r["kho_thang"] = bool(thang["mat_kiem_soat"] or t_gh_thang > T_GH or np.max(thang["e_t"][k0:k0 + m]) > E_MAX
                          or np.max(np.abs(Lt["h"][:m] - H0)) > H_MAX)
    r["kho_rel"] = bool((k["mat_kiem_soat"] and not thang["mat_kiem_soat"]) or r["t_gh_rel"] > T_GH
                        or r["e_rel"] > E_MAX or r["h_rel"] > H_MAX)
    return r
