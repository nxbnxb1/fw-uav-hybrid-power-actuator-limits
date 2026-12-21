"""Kịch bản đa cơ động Vòng 3 cho mô hình AI dự đoán tình huống khó (Issue #1 mục 6; docs/AI_DU_DOAN.md mục 7).

Mở rộng sim/re_goc.py (1 góc bay bằng, tốc độ không đổi) sang tổ hợp đa cơ động nơi giới hạn nguồn lai tham gia mạnh:
    - Đường bay 2 góc liên tiếp w0 → w1 → w2 → w3 với góc đổi hướng Δχ1 tại w1, khoảng thẳng giữa hai góc L_giua, góc đổi
      hướng Δχ2 tại w2, bo bằng cung tròn bán kính R ứng với góc nghiêng tương đương φ_eq (R = V0² / (g tan φ_eq); R = 0
      là góc gấp không bo). Dẫn đường thẳng và cung tròn theo BM Ch. 10–11 (giữ nguyên CHI_INF, K_PATH, K_ORBIT của
      sim/re_goc.py).
    - Thay đổi độ cao Δh ∈ [-40, +60] m bằng lệnh dốc tốc độ leo/hạ ±1,5 m/s (kế thừa sim/kich_ban.TOC_DO_LEO, TOC_DO_HA),
      bắt đầu trước góc 1.
    - Thay đổi tốc độ khí ΔV ∈ [-2, +4] m/s, bắt đầu trước góc 1.
    - Bộ lái tự động mốc APDanDuong (tính hệ số khuếch đại tại V_THIET_KE = 25 m/s để tránh suy biến kp_θ quanh 27 m/s,
      chỉ lấy lượng trim ở tốc độ đầu V0) và mô hình đầy đủ HybridUAV(gioi_han_nguon=True).

Nhãn "khó Vòng 3" (kho) khi xảy ra ít nhất một điều kiện sau trong cửa sổ chấm:
    1. Chạm giới hạn cánh lái (sat_a, rate_a, sat_e) tổng quá T_GH = 0,1 s;
    2. Ga bị nguồn lai cắt công suất (pwr_lim) tổng quá T_PWR = 2,0 s (SIÊU THAM SỐ, đưa trực tiếp giới hạn nguồn vào
       nhãn khó);
    3. Lệch khỏi đường bo đã định quá E_MAX = 10 m, hoặc lệch độ cao so với lệnh dốc quá H_MAX = 10 m;
    4. Mất kiểm soát (|θ| > 80°) hoặc vượt giới hạn HỎNG theo datasheet (sim.kiem_gioi_han.kiem(L).hong, kiểm trên toàn
       bộ lần bay).
"""
import numpy as np

from sim import kich_ban
from sim.gio import Gio
from sim.kiem_gioi_han import kiem
from sim.model import HybridUAV
from sim.re_goc import (
    CHI_INF,
    CUA_SO,
    E_MAX,
    G,
    H0,
    H_MAX,
    K_ORBIT,
    K_PATH,
    T_GH,
    V_THIET_KE,
    R_tu_phi,
    lop_bo_lai,
    phi_tu_R,
)

# --- Các SIÊU THAM SỐ riêng của Vòng 3 (kèm khoảng và lý do vật lý/kỹ thuật) ------------------------------------------
# T_PWR: ngưỡng thời gian ga bị nguồn cắt (pwr_lim) để tính là "khó" [s].
#   SIÊU THAM SỐ [1.0, 4.0] s: cắt ga thoáng qua < 1–2 s do siêu tụ/ắc quy quá độ ngắn chưa làm mất khả năng leo hay
#   tăng tốc, nhưng cắt ga kéo dài quá 2 s cho thấy nguồn lai thực sự cạn dư công suất trong cơ động kết hợp.
T_PWR = 2.0

# Tốc độ dốc độ cao lệnh [m/s]: kế thừa sim/kich_ban.py (SIÊU THAM SỐ [1.0, 2.0] m/s = 1/3–2/3 khả năng leo cực đại
# 3,0 m/s ở 25 m/s theo results/kha_nang_leo.md).
TOC_DO_LEO = kich_ban.TOC_DO_LEO   # 1.5 m/s
TOC_DO_HA = kich_ban.TOC_DO_HA     # 1.5 m/s

# Hình học đường bay 2 góc:
#   L_TRUOC: đoạn thẳng tối thiểu trước điểm vào cung 1 z11 [m], SIÊU THAM SỐ [150, 250] m (~6–10 s ở 25 m/s, đủ để
#            qua đoạn trim đầu và chạy cửa sổ chấm CUA_SO = 100 m trước góc 1).
#   L_GIUA_MD: khoảng thẳng giữa hai cung bo z12 → z21 [m], SIÊU THAM SỐ [100, 250] m (~4–10 s ở 25 m/s: đủ dài để máy
#              bay hồi góc nghiêng sau góc 1 trước khi đổi hướng sang góc 2, nhưng đủ gần để hai góc và trạng thái nguồn
#              tương tác trực tiếp).
#   L_SAU: đoạn thẳng sau điểm ra cung 2 z22 [m], SIÊU THAM SỐ [120, 250] m (~5–10 s để đo quá điều chỉnh sau góc 2).
L_TRUOC = 180.0
L_GIUA_MD = 150.0
L_SAU = 150.0
T_BD_MIN = 3.0   # s, SIÊU THAM SỐ [2.0, 5.0] s: thời gian bay bằng trim tối thiểu trước khi phát lệnh leo/hạ và đổi tốc


class DuongBo2Goc:
    """Đường bay 2 góc liên tiếp w0 → w1 → w2 → w3 có hai cung bo bán kính R (R = 0: góc gấp). Toạ độ (bắc, đông) [m].

    Mặc định rẽ chữ S (trai1=True, trai2=False): với mọi Δχ1 ∈ (0, 180°) và Δχ2 ∈ (0, 90°], đường gấp khúc không tự cắt,
    đồng thời ép máy bay đảo chiều góc nghiêng giữa hai góc liên tiếp.
    """

    def __init__(self, dchi1_deg, dchi2_deg, R, L_giua=L_GIUA_MD, trai1=True, trai2=False, L1=None, L12=None):
        a1 = np.radians(dchi1_deg) * (-1 if trai1 else 1)
        a2 = a1 + np.radians(dchi2_deg) * (-1 if trai2 else 1)
        self.q0 = np.array([1.0, 0.0])
        self.q1 = np.array([np.cos(a1), np.sin(a1)])
        self.q2 = np.array([np.cos(a2), np.sin(a2)])

        rho1 = np.arccos(np.clip(-self.q0 @ self.q1, -1.0, 1.0))
        rho2 = np.arccos(np.clip(-self.q1 @ self.q2, -1.0, 1.0))
        d1 = R / np.tan(rho1 / 2.0) if R > 0 else 0.0
        d2 = R / np.tan(rho2 / 2.0) if R > 0 else 0.0

        self.R = float(R)
        self.d1, self.d2 = float(d1), float(d2)
        self.dchi1, self.dchi2 = np.radians(dchi1_deg), np.radians(dchi2_deg)
        self.L_giua = float(L_giua)

        self.L1 = d1 + L_TRUOC if L1 is None else max(float(L1), d1 + CUA_SO)
        self.L12 = d1 + d2 + self.L_giua if L12 is None else max(float(L12), d1 + d2 + 20.0)

        self.w0 = np.zeros(2)
        self.w1 = self.w0 + self.L1 * self.q0
        self.w2 = self.w1 + self.L12 * self.q1
        self.w3 = self.w2 + 3000.0 * self.q2

        if R > 0:
            self.z11 = self.w1 - d1 * self.q0
            self.z12 = self.w1 + d1 * self.q1
            n1 = (self.q0 - self.q1) / np.linalg.norm(self.q0 - self.q1)
            self.c1 = self.w1 - R / np.sin(rho1 / 2.0) * n1
            self.lam1 = float(np.sign(self.q0[0] * self.q1[1] - self.q0[1] * self.q1[0]))

            self.z21 = self.w2 - d2 * self.q1
            self.z22 = self.w2 + d2 * self.q2
            n2 = (self.q1 - self.q2) / np.linalg.norm(self.q1 - self.q2)
            self.c2 = self.w2 - R / np.sin(rho2 / 2.0) * n2
            self.lam2 = float(np.sign(self.q1[0] * self.q2[1] - self.q1[1] * self.q2[0]))
        else:
            self.z11 = self.z12 = self.w1
            self.z21 = self.z22 = self.w2
            self.c1 = self.c2 = None
            self.lam1 = self.lam2 = 0.0

        self.trang_thai = 1   # 1: đoạn 0, 2: cung 1, 3: đoạn 1, 4: cung 2, 5: đoạn 2
        self.vet = []

    def _duong_thang(self, p, r, q):
        chi_q = np.arctan2(q[1], q[0])
        e = -np.sin(chi_q) * (p[0] - r[0]) + np.cos(chi_q) * (p[1] - r[1])
        return chi_q - CHI_INF * 2.0 / np.pi * np.arctan(K_PATH * e)

    def _cung_tron(self, p, c, lam):
        d = np.linalg.norm(p - c)
        vphi = np.arctan2(p[1] - c[1], p[0] - c[0])
        return vphi + lam * (np.pi / 2.0 + np.arctan(K_ORBIT * (d - self.R) / self.R))

    def chi_c(self, pn, pe):
        p = np.array([pn, pe])
        self.vet.append(p)
        if self.trang_thai == 1 and (p - self.z11) @ self.q0 >= 0.0:
            self.trang_thai = 2 if self.R > 0 else 3
        if self.trang_thai == 2 and (p - self.z12) @ self.q1 >= 0.0:
            self.trang_thai = 3
        if self.trang_thai == 3 and (p - self.z21) @ self.q1 >= 0.0:
            self.trang_thai = 4 if self.R > 0 else 5
        if self.trang_thai == 4 and (p - self.z22) @ self.q2 >= 0.0:
            self.trang_thai = 5

        if self.trang_thai == 1:
            return self._duong_thang(p, self.w0, self.q0)
        if self.trang_thai == 2:
            return self._cung_tron(p, self.c1, self.lam1)
        if self.trang_thai == 3:
            return self._duong_thang(p, self.w1, self.q1)
        if self.trang_thai == 4:
            return self._cung_tron(p, self.c2, self.lam2)
        return self._duong_thang(p, self.w2, self.q2)

    # --- Đo sai lệch quỹ đạo sau khi bay ------------------------------------------------------------------------------
    @staticmethod
    def _kc_doan(P, a, q, L):
        s = np.clip((P - a) @ q, 0.0, max(float(L), 0.0))
        return np.linalg.norm(P - (a + s[:, None] * q), axis=1)

    def _kc_cung(self, P, c, z_bd, z_kt, lam):
        g = np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0])
        g1 = np.arctan2(z_bd[1] - c[1], z_bd[0] - c[0])
        g2 = np.arctan2(z_kt[1] - c[1], z_kt[0] - c[0])
        tren_cung = np.mod(lam * (g - g1), 2.0 * np.pi) <= np.mod(lam * (g2 - g1), 2.0 * np.pi)
        return np.where(tren_cung, np.abs(np.linalg.norm(P - c, axis=1) - self.R), np.inf)

    def lech_duong_bo(self, P):
        """Khoảng cách Euclid chính xác tới đường bo 2 góc (3 đoạn thẳng + 2 cung tròn) [m]."""
        d_s0 = self._kc_doan(P, self.w0, self.q0, (self.z11 - self.w0) @ self.q0)
        d_s1 = self._kc_doan(P, self.z12, self.q1, (self.z21 - self.z12) @ self.q1)
        d_s2 = self._kc_doan(P, self.z22, self.q2, 1e4)
        d = np.minimum(np.minimum(d_s0, d_s1), d_s2)
        if self.R > 0:
            d_c1 = self._kc_cung(P, self.c1, self.z11, self.z12, self.lam1)
            d_c2 = self._kc_cung(P, self.c2, self.z21, self.z22, self.lam2)
            d = np.minimum(d, np.minimum(d_c1, d_c2))
        return d

    def lech_gap_khuc(self, P):
        """(lệch ra ngoài góc lớn nhất, cắt vào trong góc lớn nhất) so với đường gấp khúc w0 → w1 → w2 → w3 [m]."""
        d0 = self._kc_doan(P, self.w0, self.q0, self.L1)
        d1 = self._kc_doan(P, self.w1, self.q1, self.L12)
        d2 = self._kc_doan(P, self.w2, self.q2, 1e4)
        d = np.minimum(np.minimum(d0, d1), d2)

        giua = 0.5 * (self.w1 + self.w2)
        vung1 = (P - giua) @ self.q1 <= 0.0
        n1 = self.q1 - self.q0   # hướng vào trong góc 1
        n2 = self.q2 - self.q1   # hướng vào trong góc 2
        ngoai = np.where(vung1, (P - self.w1) @ n1 < 0.0, (P - self.w2) @ n2 < 0.0)
        return float(np.max(d[ngoai], initial=0.0)), float(np.max(d[~ngoai], initial=0.0))


def quang_duong_bo(L1, L12, dchi1_deg, dchi2_deg, R, L_sau=L_SAU):
    """Chiều dài quãng đường dọc theo đường bo từ w0 tới L_sau mét sau điểm ra cung 2 z22 [m]."""
    if R <= 0:
        return float(L1 + L12 + L_sau)
    a1, a2 = np.radians(dchi1_deg), np.radians(dchi2_deg)
    d1 = R * np.tan(a1 / 2.0)
    d2 = R * np.tan(a2 / 2.0)
    return float((L1 - d1) + R * (a1 + a2) + (L12 - d1 - d2) + L_sau)


def tend_v3(V0, dV, dchi1_deg, dchi2_deg, R, L1, L12, L_sau=L_SAU, R_max=None):
    """Thời gian mô phỏng đủ để hoàn thành đường bay 2 góc [s].

    Nếu truyền R_max (dùng trong ablation để mọi cách có cùng Tend và cùng chuỗi gió 3 kênh u, v, w), lấy theo quãng
    đường lớn nhất giữa góc gấp (R=0) và cung rộng nhất (R_max).
    """
    v_min = max(18.0, min(float(V0), float(V0 + dV)))
    qd = quang_duong_bo(L1, L12, dchi1_deg, dchi2_deg, R, L_sau)
    if R_max is not None:
        qd = max(qd, quang_duong_bo(L1, L12, dchi1_deg, dchi2_deg, 0.0, L_sau),
                 quang_duong_bo(L1, L12, dchi1_deg, dchi2_deg, R_max, L_sau))
    return float(qd / v_min + 4.0)


def cat_goc_2goc(V0, dchi1_deg, dchi2_deg, phi_deg):
    """Cắt vào trong góc hình học lớn nhất của cung bo φ_eq qua hai góc [m]: max_i R(1 − cos(Δχ_i/2))."""
    R = R_tu_phi(V0, phi_deg)
    c1 = R * (1.0 - np.cos(np.radians(dchi1_deg) / 2.0))
    c2 = R * (1.0 - np.cos(np.radians(dchi2_deg) / 2.0))
    return float(max(c1, c2))


def chay_v3(V0, dV, dh, dchi1_deg, dchi2_deg, phi_eq, muc_gio="khong", seed=0, L_giua=L_GIUA_MD,
            trai1=True, trai2=False, dt=0.01, wn_th=9.0, L1=None, L12=None, Tend=None, t_bd=None, k0=None):
    """Chạy một lần mô phỏng đa cơ động Vòng 3 (2 góc liên tiếp + leo/hạ dốc ±1,5 m/s + đổi tốc độ).

    Tham số:
        V0, dV         tốc độ khí ban đầu [m/s] và mức đổi tốc độ ΔV [m/s] (phát lệnh lúc t_bd trước góc 1)
        dh             mức thay đổi độ cao Δh [m] (lệnh dốc ±1,5 m/s bắt đầu lúc t_bd)
        dchi1_deg      góc đổi hướng tại góc 1 [độ]
        dchi2_deg      góc đổi hướng tại góc 2 [độ]
        phi_eq         góc nghiêng tương đương của cung bo [độ]; None hoặc <= 0 tương ứng góc gấp (R = 0)
        muc_gio, seed  mức gió Dryden (sim/gio.py) và seed chuỗi gió
        L_giua         khoảng thẳng giữa hai cung bo [m] khi L12=None
        trai1, trai2   chiều rẽ tại góc 1 và góc 2 (mặc định chữ S: trái rồi phải)
        L1, L12, Tend  cố định vị trí góc và thời gian mô phỏng chung khi so sánh ghép cặp (ablation)
        t_bd           thời điểm bắt đầu lệnh leo/hạ và đổi tốc độ [s]; mặc định khi còn CUA_SO mét tới điểm vào cung 1
        k0             chỉ số bước bắt đầu cửa sổ chấm; mặc định sớm hơn giữa (CUA_SO mét trước z11) và t_bd

    Trả về dict gồm đầy đủ các chỉ tiêu, nhãn khó Vòng 3 (kho), cờ phân rã nguyên nhân, hong_datasheet, vết bay và log.
    """
    from y_tuong._chung import _thay_the

    R = 0.0 if (phi_eq is None or phi_eq <= 0.0) else float(R_tu_phi(V0, phi_eq))
    duong = DuongBo2Goc(dchi1_deg, dchi2_deg, R, L_giua=L_giua, trai1=trai1, trai2=trai2, L1=L1, L12=L12)
    Tend_ = tend_v3(V0, dV, dchi1_deg, dchi2_deg, R, duong.L1, duong.L12) if Tend is None else float(Tend)
    if t_bd is None:
        t_bd = max(T_BD_MIN, float((duong.z11[0] - CUA_SO) / V0))
    else:
        t_bd = float(t_bd)

    gio = Gio(muc_gio, Tend=Tend_ + 1.0, dt=dt, seed=seed, V=V0)
    h_dich = H0 + float(dh)
    v_dich = float(V0 + dV)

    def lenh(t):
        h_c = kich_ban.doc(t, [(0.0, H0), (t_bd, h_dich)], TOC_DO_LEO, TOC_DO_HA)
        va_c = float(V0) if t < t_bd else v_dich
        return dict(h=h_c, Va=va_c, chi=0.0)

    with _thay_the(autopilot=lop_bo_lai(duong)):
        L_full, info = kich_ban.chay(
            HybridUAV(dt=dt, gioi_han_nguon=True),
            lenh=lenh,
            Tend=Tend_,
            Va0=V0,
            h0=H0,
            gio=gio,
            wn_th=wn_th,
        )

    # Kiểm tra giới hạn datasheet trên TOÀN BỘ log (trước khi cắt cửa sổ chấm)
    vp = kiem(L_full)
    hong_datasheet = bool(vp.hong)
    canh_bao_datasheet = [v["ten"] for v in vp.canh_bao]

    P_full = np.array(duong.vet[:len(L_full["t"])])
    tt = float(L_full["t"][1] - L_full["t"][0]) if len(L_full["t"]) > 1 else dt
    if k0 is None:
        k_z11 = int(np.argmax((P_full - duong.z11) @ duong.q0 >= -CUA_SO))
        k_lenh = min(int(round(t_bd / tt)), max(len(L_full["t"]) - 1, 0))
        k0 = min(k_z11, k_lenh)
    else:
        k0 = min(int(k0), max(len(L_full["t"]) - 1, 0))

    P = P_full[k0:]
    L = {k: v[k0:] for k, v in L_full.items()}
    e_t = duong.lech_duong_bo(P)
    ra, vao = duong.lech_gap_khuc(P)

    t_gh_a = float(np.sum(L["sat_a"]) * tt)
    t_toc_a = float(np.sum(L["rate_a"]) * tt)
    t_gh_e = float(np.sum(L["sat_e"]) * tt)
    t_gh_tong = t_gh_a + t_toc_a + t_gh_e
    t_ga_cat = float(np.sum(L["pwr_lim"]) * tt)
    e_duong = float(np.max(e_t)) if len(e_t) else np.inf
    dh_err = float(np.max(np.abs(L["h"] - L["h_c"]))) if len(L["h"]) else np.inf
    mat_kiem_soat = info["t_hong"] is not None

    kho_canh_lai = bool(t_gh_tong > T_GH)
    kho_nguon = bool(t_ga_cat > T_PWR)
    kho_duong = bool(e_duong > E_MAX)
    kho_do_cao = bool(dh_err > H_MAX)
    kho = bool(mat_kiem_soat or hong_datasheet or kho_canh_lai or kho_nguon or kho_duong or kho_do_cao)

    return dict(
        V0=float(V0),
        dV=float(dV),
        dh=float(dh),
        dchi1=float(dchi1_deg),
        dchi2=float(dchi2_deg),
        R=float(R),
        phi_eq=float(phi_tu_R(V0, R)),
        muc_gio=muc_gio,
        seed=int(seed),
        L_giua=float(L_giua),
        trai1=bool(trai1),
        trai2=bool(trai2),
        L1=float(duong.L1),
        L12=float(duong.L12),
        t_bd=float(t_bd),
        k0=int(k0),
        Tend=float(Tend_),
        trang_thai_cuoi=int(duong.trang_thai),
        mat_kiem_soat=mat_kiem_soat,
        hong_datasheet=hong_datasheet,
        so_canh_bao=len(canh_bao_datasheet),
        t_gh_a=t_gh_a,
        t_toc_a=t_toc_a,
        t_gh_e=t_gh_e,
        t_gh_tong=t_gh_tong,
        t_ga_cat=t_ga_cat,
        e_duong=e_duong,
        dh_err=dh_err,
        lech_ngoai=ra,
        cat_trong=vao,
        phi_max=float(np.degrees(np.max(np.abs(L["phi"])))) if len(L["phi"]) else np.nan,
        soc_min=float(np.min(L["soc"])) if len(L["soc"]) else np.nan,
        v_sc_min=float(np.min(L["v_sc"])) if len(L["v_sc"]) else np.nan,
        kho_canh_lai=kho_canh_lai,
        kho_nguon=kho_nguon,
        kho_duong=kho_duong,
        kho_do_cao=kho_do_cao,
        kho=kho,
        vet=P,
        vet_day_du=P_full,
        log=L,
        log_day_du=L_full,
        e_t=e_t,
        waypoints=np.array([duong.w0, duong.w1, duong.w2, duong.w2 + max(400.0, duong.d2 + L_SAU + 150.0) * duong.q2]),
    )
