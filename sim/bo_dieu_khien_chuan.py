"""Các bộ điều khiển bay thông thường (có bù khi rẽ theo `sim/giu_do_cao.DocBMRe`, không xét giới hạn cơ cấu chấp hành
và nguồn) phục vụ chứng minh Luận điểm A (Issue #1 bổ sung 21/12 & nhận xét sửa 22/12 `#7940828900`).

Ba bộ điều khiển chuẩn hóa trên cùng giao diện `(x, aux, cmd, dt) -> (u_cmd, info)`:
1. `BoLaiBM`: bộ mốc BM Ch. 6 (`ω_n = 9 rad/s`, kế thừa `DocBMRe` có **bù khi rẽ** `q_r, Δα, Δδe` và tự bảo vệ dấu `kp_θ`,
   dẫn đường đường thẳng + cung tròn BM Ch. 10).
2. `BoLaiPX4`: bộ điều khiển kiểu PX4 — TECS tổng năng lượng có lọc mượt tốc độ khí + **bù khi rẽ** cả kênh dọc (`q_r, Δα, Δδe`)
   lẫn lực cản tăng thêm vào ga (`RLL2THR · (1/cosφ − 1)`, theo mã PX4 `TECS.cpp` [104]) + dẫn đường ngang phi tuyến L1 [156]
   + lập lịch vòng trong `(V_ref / V_a)²`.
3. `BoLaiMPCKhongRangBuoc`: MPC tuyến tính chân trời hữu hạn (`N_p = 40` bước × 0,05 s = 2,0 s) giải Riccati ngược trên mô hình
   6 bậc tự do tuyến tính hóa quanh trim, có bù khi rẽ ở kênh dọc nhưng **không** xét giới hạn cánh lái, trễ hay nguồn.

Đường bay chữ Z có cung tròn bán kính hữu hạn `R > 0`: `DuongCungZ` (alias `DuongZicZac` để tương thích ngược) thay cho
góc nhọn `R = 0` không máy bay cánh bằng nào bám đúng được.
"""
import numpy as np
from scipy.linalg import expm

from sim.autopilot import PI
from sim.giu_do_cao import DocBMRe, PHI_BU
from sim.mav import forces_moments, derivatives, rot_v_to_b

G = 9.81


def _boc_goc(a):
    """Đưa góc (rad) về khoảng (−π, π]."""
    return float(np.arctan2(np.sin(a), np.cos(a)))


class DuongCungZ:
    """Đường bay chữ Z liên tiếp trơn C¹ gồm 3 đoạn thẳng nối bằng 2 cung tròn bán kính hữu hạn `R > 0`:
        đoạn thẳng 0 (hướng 0) → cung trái bán kính R (−Δχ) → đoạn thẳng 1 (dài L_giua, hướng −Δχ)
        → cung phải bán kính R (+Δχ) → đoạn thẳng 2 (hướng 0).

    Mọi đoạn thẳng tiếp tuyến chính xác với cung tròn tại các điểm nối nên máy bay cánh bằng có thể bám trơn
    khi không chạm giới hạn góc nghiêng / cánh lái. Hỗ trợ dẫn đường BM Ch. 10 (`chi_c_bm`), dẫn đường L1 (`phi_c_l1`)
    và đo chính xác khoảng cách vuông góc nhỏ nhất tới cả đoạn thẳng lẫn cung tròn (`lech_duong`).
    """

    def __init__(self, dchi_deg=90.0, R=150.0, L1=220.0, L_giua=180.0, L_cuoi=2500.0,
                 chi_inf_deg=60.0, k_path=0.025, k_orbit=2.5, l1_period=17.0, l1_damping=0.75):
        self.dchi_deg = float(dchi_deg)
        self.R = max(float(R), 20.0)
        self.chi_inf = np.radians(chi_inf_deg)
        self.k_path = float(k_path)
        self.k_orbit = float(k_orbit)
        self.l1_period = float(l1_period)
        self.l1_damping = float(l1_damping)

        ang = np.radians(self.dchi_deg)
        q0 = np.array([1.0, 0.0])
        q1 = np.array([np.cos(-ang), np.sin(-ang)])
        q2 = np.array([1.0, 0.0])

        # Xây dựng 5 phần tử hình học liên tiếp trơn C¹: (loai, ...)
        p0 = np.array([0.0, 0.0])
        p1 = np.array([float(L1), 0.0])
        # Cung 1: rẽ trái (λ = -1, góc pha giảm từ +π/2 về +π/2 − ang) quanh tâm bên trái p1
        c1 = p1 + np.array([0.0, -self.R])
        a1_dau = 0.5 * np.pi
        a1_cuoi = a1_dau - ang
        p2 = c1 + self.R * np.array([np.cos(a1_cuoi), np.sin(a1_cuoi)])
        # Đoạn thẳng giữa dài L_giua theo hướng q1
        p3 = p2 + float(L_giua) * q1
        # Cung 2: rẽ phải (λ = +1, quay ngược lại hướng 0) quanh tâm bên phải p3
        n_phai_1 = np.array([-q1[1], q1[0]])            # pháp tuyến phải của q1 trong hệ (N, E)
        c2 = p3 + self.R * n_phai_1
        a2_dau = float(np.arctan2(p3[1] - c2[1], p3[0] - c2[0]))
        a2_cuoi = a2_dau + ang
        p4 = c2 + self.R * np.array([np.cos(a2_cuoi), np.sin(a2_cuoi)])
        p5 = p4 + float(L_cuoi) * q2

        self.doan_list = [
            dict(loai="thang", a=p0, b=p1, q=q0, L=float(L1)),
            dict(loai="cung", tam=c1, R=self.R, lam=-1, a_dau=a1_dau, goc=ang, L=self.R * ang,
                 p_dau=p1, p_cuoi=p2, q_cuoi=q1),
            dict(loai="thang", a=p2, b=p3, q=q1, L=float(L_giua)),
            dict(loai="cung", tam=c2, R=self.R, lam=+1, a_dau=a2_dau, goc=ang, L=self.R * ang,
                 p_dau=p3, p_cuoi=p4, q_cuoi=q2),
            dict(loai="thang", a=p4, b=p5, q=q2, L=float(L_cuoi)),
        ]
        # Lưu các điểm lấy mẫu đường chuẩn để vẽ hình 2D
        self.w = self._mau_ve()
        self.doan = 0
        self.vet = []

    def _mau_ve(self, n_cung=25):
        pts = [self.doan_list[0]["a"]]
        for d in self.doan_list:
            if d["loai"] == "thang":
                pts.append(d["b"])
            else:
                angs = np.linspace(d["a_dau"], d["a_dau"] + d["lam"] * d["goc"], n_cung)
                for a in angs[1:]:
                    pts.append(d["tam"] + d["R"] * np.array([np.cos(a), np.sin(a)]))
        return pts

    def _tien_doan(self, p):
        """Chuyển tuần tự sang phần tử kế tiếp khi vượt mặt phẳng chuyển đoạn."""
        while self.doan < len(self.doan_list) - 1:
            d = self.doan_list[self.doan]
            if d["loai"] == "thang":
                if float((p - d["b"]) @ d["q"]) >= 0.0:
                    self.doan += 1
                else:
                    break
            else:
                # Chuyển khỏi cung tròn khi đã đi qua góc đích và vượt mặt phẳng tiếp tuyến cuối cung
                rel = p - d["tam"]
                ang_now = float(np.arctan2(rel[1], rel[0]))
                # Góc đã quét theo chiều lam tính từ a_dau
                da = _boc_goc(d["lam"] * (ang_now - d["a_dau"]))
                if da < -0.5:
                    da += 2.0 * np.pi
                if da >= d["goc"] - 0.15 and float((p - d["p_cuoi"]) @ d["q_cuoi"]) >= 0.0:
                    self.doan += 1
                else:
                    break

    def _hinh_chieu_doan(self, p, idx):
        """Trả về (s_trong_doan, diem_gan, e_ngang_co_dau, tiep_tuyen) cho phần tử thứ idx."""
        d = self.doan_list[idx]
        if d["loai"] == "thang":
            rel = p - d["a"]
            s = float(np.clip(rel @ d["q"], 0.0, d["L"]))
            gan = d["a"] + s * d["q"]
            e_py = -d["q"][1] * rel[0] + d["q"][0] * rel[1]
            return s, gan, float(e_py), d["q"]
        rel = p - d["tam"]
        dist = max(float(np.linalg.norm(rel)), 1e-6)
        ang = float(np.arctan2(rel[1], rel[0]))
        da = _boc_goc(d["lam"] * (ang - d["a_dau"]))
        da_c = float(np.clip(da, 0.0, d["goc"]))
        ang_c = d["a_dau"] + d["lam"] * da_c
        gan = d["tam"] + d["R"] * np.array([np.cos(ang_c), np.sin(ang_c)])
        # Tiếp tuyến thuận chiều quay lam tại ang_c
        t_vec = d["lam"] * np.array([-np.sin(ang_c), np.cos(ang_c)])
        return da_c * d["R"], gan, float(dist - d["R"]), t_vec

    def _diem_nhin_truoc(self, idx, s_doan, dist):
        """Tiến dọc theo đường C¹ một đoạn cung `dist` tính từ (idx, s_doan)."""
        rem = float(dist)
        i = int(idx)
        s = float(s_doan)
        while i < len(self.doan_list) - 1 and s + rem > self.doan_list[i]["L"]:
            rem -= (self.doan_list[i]["L"] - s)
            i += 1
            s = 0.0
        d = self.doan_list[i]
        s_end = min(s + rem, d["L"])
        if d["loai"] == "thang":
            return d["a"] + s_end * d["q"]
        ang = d["a_dau"] + d["lam"] * (s_end / d["R"])
        return d["tam"] + d["R"] * np.array([np.cos(ang), np.sin(ang)])

    def chi_c_bm(self, pn, pe):
        """Dẫn đường BM Ch. 10: đường thẳng Eq. 10.8 trên đoạn thẳng, quỹ đạo tròn Eq. 10.13 trên cung tròn."""
        p = np.array([float(pn), float(pe)])
        self.vet.append(p)
        self._tien_doan(p)
        d = self.doan_list[self.doan]
        if d["loai"] == "thang":
            chi_q = float(np.arctan2(d["q"][1], d["q"][0]))
            e_py = -np.sin(chi_q) * (p[0] - d["a"][0]) + np.cos(chi_q) * (p[1] - d["a"][1])
            return chi_q - self.chi_inf * (2.0 / np.pi) * float(np.arctan(self.k_path * e_py))
        rel = p - d["tam"]
        dist = max(float(np.linalg.norm(rel)), 1.0)
        phi_orb = float(np.arctan2(rel[1], rel[0]))
        return _boc_goc(phi_orb + d["lam"] * (0.5 * np.pi + float(np.arctan(self.k_orbit * (dist - d["R"]) / d["R"]))))

    def phi_c_l1(self, pn, pe, vn, ve, g=G, phi_max=np.radians(45.0)):
        """Dẫn đường ngang phi tuyến L1 (Park–Deyst–How JGCD 2007 [156], Eq. 1 & Eq. 38–40)."""
        p = np.array([float(pn), float(pe)])
        self.vet.append(p)
        self._tien_doan(p)
        Vg = max(float(np.hypot(vn, ve)), 5.0)
        L1 = max(35.0, min(self.R, (1.0 / np.pi) * self.l1_damping * self.l1_period * Vg))
        s, gan, _, _ = self._hinh_chieu_doan(p, self.doan)
        e_xt = float(np.linalg.norm(p - gan))
        ds = float(np.sqrt(max(L1 * L1 - e_xt * e_xt, (0.3 * L1) ** 2)))
        p_look = self._diem_nhin_truoc(self.doan, s, ds)
        chi_g = float(np.arctan2(ve, vn))
        chi_l1 = float(np.arctan2(p_look[1] - p[1], p_look[0] - p[0]))
        eta = float(np.clip(_boc_goc(chi_l1 - chi_g), -0.5 * np.pi, 0.5 * np.pi))
        a_max = g * np.tan(phi_max)
        a_s = float(np.clip(2.0 * (Vg * Vg / L1) * float(np.sin(eta)), -a_max, a_max))
        return float(np.clip(np.arctan(a_s / g), -phi_max, phi_max))

    def lech_duong(self, P):
        """Khoảng cách vuông góc nhỏ nhất [m] từ mỗi điểm trong P (N×2) tới đường trơn 3 đoạn thẳng + 2 cung tròn."""
        P = np.asarray(P, dtype=float)
        if P.size == 0:
            return np.zeros(0, dtype=float)
        dmin = np.full(len(P), np.inf, dtype=float)
        for d in self.doan_list:
            if d["loai"] == "thang":
                s = np.clip((P - d["a"]) @ d["q"], 0.0, d["L"])
                dist = np.linalg.norm(P - (d["a"] + s[:, None] * d["q"]), axis=1)
            else:
                rel = P - d["tam"]
                ang = np.arctan2(rel[:, 1], rel[:, 0])
                da = np.arctan2(np.sin(d["lam"] * (ang - d["a_dau"])), np.cos(d["lam"] * (ang - d["a_dau"])))
                da_c = np.clip(da, 0.0, d["goc"])
                ang_c = d["a_dau"] + d["lam"] * da_c
                pts = d["tam"] + d["R"] * np.column_stack([np.cos(ang_c), np.sin(ang_c)])
                dist = np.linalg.norm(P - pts, axis=1)
            dmin = np.minimum(dmin, dist)
        return dmin


# Giữ tên cũ tương thích ngược (nhưng mặc định dùng cung tròn bán kính hữu hạn R = 150 m thay vì R = 0)
DuongZicZac = DuongCungZ


# ======================================================================================================================
# 1. Bộ mốc BM Ch. 6 + bù khi rẽ (`DocBMRe` trong sim/giu_do_cao.py)
# ======================================================================================================================
class BoLaiBM(DocBMRe):
    """Bộ mốc BM Ch. 6 (`ω_n = 9 rad/s`) có **bù khi rẽ** (`DocBMRe`: hãm `q − q_r`, cộng `Δα` và `Δδe`),
    hỗ trợ dẫn đường đoạn thẳng + cung tròn BM Ch. 10 (`DuongCungZ`)."""

    def __init__(self, P, trim, limits, wn_th=9.0, duong=None):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.duong = duong

    def __call__(self, x, aux, cmd, dt):
        if self.duong is not None:
            c = dict(cmd)
            c["chi"] = self.duong.chi_c_bm(x[0], x[1])
            return super().__call__(x, aux, c, dt)
        return super().__call__(x, aux, cmd, dt)


# ======================================================================================================================
# 2. Bộ điều khiển kiểu PX4: TECS + bù khi rẽ + dẫn đường L1 + lập lịch (25/V)²
# ======================================================================================================================
# SIÊU THAM SỐ bộ kiểu PX4 (chỉnh trên điều kiện danh định + đối chứng không giới hạn đạt 0 hỏng):
PX4_V_REF = 25.0          # m/s, tốc độ tham chiếu lập lịch hệ số (25/V)² (PX4 [104])
PX4_TAU_H = 4.5           # s, SIÊU THAM SỐ [3, 8] s: hằng số thời gian vòng độ cao TECS
PX4_TAU_V = 4.0           # s, SIÊU THAM SỐ [2, 6] s: hằng số thời gian vòng tốc độ TECS
PX4_TAU_VA_LOC = 1.2      # s, SIÊU THAM SỐ [0.5, 2.0] s: hằng số lọc tốc độ khí ước lượng V̇
PX4_H_DOT_MAX = 5.5       # m/s, SIÊU THAM SỐ: giới hạn lệnh tốc độ leo/hạ
PX4_V_DOT_MAX = 2.5       # m/s², SIÊU THAM SỐ: giới hạn gia tốc tốc độ khí lệnh
PX4_KP_E, PX4_KI_E = 2.2, 0.55     # SIÊU THAM SỐ: PI tổng năng lượng riêng -> ga
PX4_FF_E = 1.6                     # SIÊU THAM SỐ: feedforward leo -> ga
PX4_RLL2THR = 0.25                 # SIÊU THAM SỐ: bù lực cản khi nghiêng (1/cosφ − 1) vào ga (PX4 FW_T_RLL2THR [104])
PX4_KP_B, PX4_KI_B = 1.15, 0.30    # SIÊU THAM SỐ: PI phân bố năng lượng riêng -> góc chúc ngóc θ_c
PX4_L1_PERIOD = 17.0      # s, mặc định PX4 FW_L1_PERIOD [104]
PX4_L1_DAMPING = 0.75     # -, mặc định PX4 FW_L1_DAMPING [104]


class BoLaiPX4(DocBMRe):
    """Bộ điều khiển kiểu PX4: TECS tổng năng lượng có lọc mượt + **bù khi rẽ** (cả kênh dọc `q_r, Δα, Δδe`
    của `DocBMRe` lẫn bù lực cản nghiêng vào ga như mã PX4 [104]) + dẫn đường ngang L1 [156] + lập lịch `(V_ref/Va)²`.
    Không xét giới hạn tốc độ/trễ servo hay giới hạn công suất nguồn."""

    def __init__(self, P, trim, limits, wn_th=9.0, duong=None):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.g = float(P["g"])
        self.phi_max = float(limits["phi_max"])
        self.theta_max = float(limits["theta_max"])
        self.thr_max = float(P["throttle_max"])
        self.duong = duong
        self.pi_E = PI(PX4_KP_E, PX4_KI_E, 0.0, self.thr_max)
        self.pi_B = PI(PX4_KP_B, PX4_KI_B, -self.theta_max, self.theta_max)
        self._va_loc = float(trim["aux"]["Va"])
        self._va_loc_truoc = self._va_loc
        self._vdot_loc = 0.0

    def __call__(self, x, aux, cmd, dt):
        phi, th, chi = float(x[6]), float(x[7]), float(x[8])
        p, q, r = float(x[9]), float(x[10]), float(x[11])
        h = float(-x[2])
        Va = max(float(aux["Va"]), 5.0)

        v_ned = rot_v_to_b(phi, th, chi).T @ np.array([x[3], x[4], x[5]], dtype=float)
        vn, ve, h_dot = float(v_ned[0]), float(v_ned[1]), float(-v_ned[2])
        Vg = max(float(np.hypot(vn, ve)), 5.0)

        scale = float(np.clip((PX4_V_REF / max(Va, 12.0)) ** 2, 0.4, 2.5))

        # --- Kênh ngang: dẫn đường L1 ---
        if self.duong is not None:
            phi_c = self.duong.phi_c_l1(x[0], x[1], vn, ve, g=self.g, phi_max=self.phi_max)
        else:
            L1 = max(35.0, (1.0 / np.pi) * PX4_L1_DAMPING * PX4_L1_PERIOD * Vg)
            chi_g = float(np.arctan2(ve, vn))
            eta = float(np.clip(_boc_goc(float(cmd["chi"]) - chi_g), -0.5 * np.pi, 0.5 * np.pi))
            a_s = 2.0 * (Vg * Vg / L1) * float(np.sin(eta))
            phi_c = float(np.clip(np.arctan(a_s / self.g), -self.phi_max, self.phi_max))

        da = self.u_trim[1] + scale * (self.kp_phi * (phi_c - phi) - self.kd_phi * p)
        self.xw += (-self.p_wo * self.xw + r) * dt
        dr = self.u_trim[2] + self.k_r * (r - self.p_wo * self.xw)

        # --- Kênh dọc: TECS + bù lực cản nghiêng vào ga + bù khi rẽ (q_r, Δα, Δδe) ở vòng trong ---
        a_va = min(dt / PX4_TAU_VA_LOC, 1.0)
        self._va_loc_truoc = self._va_loc
        self._va_loc += a_va * (Va - self._va_loc)
        vdot_raw = (self._va_loc - self._va_loc_truoc) / max(dt, 1e-6)
        self._vdot_loc += a_va * (float(np.clip(vdot_raw, -3.0, 3.0)) - self._vdot_loc)

        h_dot_c = float(np.clip((float(cmd["h"]) - h) / PX4_TAU_H, -PX4_H_DOT_MAX, PX4_H_DOT_MAX))
        v_dot_c = float(np.clip((float(cmd["Va"]) - self._va_loc) / PX4_TAU_V, -PX4_V_DOT_MAX, PX4_V_DOT_MAX))

        Va_ref = max(self._va_loc, 12.0)
        gam_c, gam = h_dot_c / Va_ref, h_dot / Va_ref
        gva_c, gva = v_dot_c / self.g, self._vdot_loc / self.g

        n_load = 1.0 / max(np.cos(float(np.clip(phi, -PHI_BU, PHI_BU))), 0.25)
        e_E = (gam_c + gva_c) - (gam + gva)
        dt_ = self.pi_E(e_E, dt, ff=self.u_trim[3] + PX4_FF_E * gam_c + PX4_RLL2THR * (n_load - 1.0))

        ga_bao_hoa = (dt_ >= self.thr_max - 0.005) or (dt_ <= 0.005)
        if ga_bao_hoa:
            e_B = 0.4 * (gam_c - gam) - 1.3 * (gva_c - gva)
        else:
            e_B = (gam_c - gam) - (gva_c - gva)
        th_c = self.pi_B(e_B, dt, ff=self.th_trim)

        # Vòng trong có bù khi rẽ (q_r, Δα, Δδe) theo DocBMRe + lập lịch (V_ref/Va)²
        q_r, dal, dde = self.bu(phi, th, Va)
        de = self.u_trim[0] + dde + scale * (self.kp_th * (th_c + dal - th) - self.kd_th * (q - q_r))
        return np.array([de, da, dr, dt_]), dict(phi_c=phi_c, th_c=th_c)


# ======================================================================================================================
# 3. Bộ điều khiển dự đoán tuyến tính hóa không xét ràng buộc (Unconstrained Finite-Horizon MPC)
# ======================================================================================================================
def _tuyen_tinh_hoa_6dof(P, trim, V_bus):
    """Tuyến tính hóa số mô hình 6 bậc tự do quanh điểm trim (không có trễ/giới hạn cơ cấu chấp hành & nguồn)
    thành hai hệ con tách kênh:
      - Dọc:   z_lon = [Δu, Δw, Δq, Δθ, Δh],       u_lon = [Δδ_e, Δδ_t]
      - Ngang: z_lat = [Δv, Δp, Δr, Δφ, Δψ],       u_lat = [Δδ_a, Δδ_r]
    """
    x0 = trim["x"].copy()
    u0 = trim["u"].copy()
    idx_lon = [3, 5, 10, 7, 2]
    idx_lat = [4, 9, 11, 6, 8]
    u_lon_i = [0, 3]
    u_lat_i = [1, 2]
    eps_x, eps_u = 1e-4, 1e-4

    def f_state(x, u):
        fm, _ = forces_moments(P, x, u, V_bus)
        return derivatives(P, x, fm)

    A_full = np.zeros((12, 12))
    B_full = np.zeros((12, 4))
    for j in range(12):
        dx = np.zeros(12)
        dx[j] = eps_x
        A_full[:, j] = (f_state(x0 + dx, u0) - f_state(x0 - dx, u0)) / (2.0 * eps_x)
    for j in range(4):
        du = np.zeros(4)
        du[j] = eps_u
        B_full[:, j] = (f_state(x0, u0 + du) - f_state(x0, u0 - du)) / (2.0 * eps_u)

    A_lon = A_full[np.ix_(idx_lon, idx_lon)].copy()
    B_lon = B_full[np.ix_(idx_lon, u_lon_i)].copy()
    A_lon[4, :] *= -1.0
    A_lon[:, 4] *= -1.0
    B_lon[4, :] *= -1.0

    A_lat = A_full[np.ix_(idx_lat, idx_lat)].copy()
    B_lat = B_full[np.ix_(idx_lat, u_lat_i)].copy()
    return A_lon, B_lon, A_lat, B_lat


def _roi_rac_zoh(A, B, Ts):
    """Rời rạc hóa ZOH chính xác bằng ma trận hàm mũ khối [[A, B], [0, 0]] * Ts."""
    n, m = A.shape[0], B.shape[1]
    M = np.zeros((n + m, n + m))
    M[:n, :n] = A * Ts
    M[:n, n:] = B * Ts
    E = expm(M)
    return E[:n, :n], E[:n, n:]


def _giai_mpc_khong_rang_buoc(Ad, Bd, Q, R, Np=40):
    """Giải đúng bài toán MPC tuyến tính chân trời hữu hạn KHÔNG ràng buộc (N_p bước) bằng đệ quy Riccati ngược."""
    P = 5.0 * Q.copy()
    for _ in range(Np):
        BtP = Bd.T @ P
        K = np.linalg.solve(R + BtP @ Bd, BtP @ Ad)
        P = Q + Ad.T @ P @ (Ad - Bd @ K)
        P = 0.5 * (P + P.T)
    return K


class BoLaiMPCKhongRangBuoc:
    """MPC tuyến tính chân trời hữu hạn (`N_p = 40` bước × 0,05 s = 2,0 s) có bù khi rẽ ở kênh dọc
    nhưng KHÔNG xét giới hạn góc/tốc độ/trễ cánh lái và KHÔNG xét giới hạn công suất nguồn."""

    def __init__(self, P, trim, limits, dt_mpc=0.05, Np=40, duong=None):
        self.P = P
        self.x_trim = trim["x"].copy()
        self.u_trim = trim["u"].copy()
        self.Va_trim = float(trim["aux"]["Va"])
        self.alpha_trim = float(trim["aux"]["alpha"])
        self.thr_max = float(P["throttle_max"])
        self.duong = duong
        self.dt_mpc = float(dt_mpc)
        self.Np = int(Np)

        A_lon, B_lon, A_lat, B_lat = _tuyen_tinh_hoa_6dof(P, trim, P["V_max"])

        ca, sa = np.cos(self.alpha_trim), np.sin(self.alpha_trim)
        Aa_lon = np.zeros((7, 7))
        Aa_lon[:5, :5] = A_lon
        Aa_lon[5, 4] = 1.0
        Aa_lon[6, 0] = ca
        Aa_lon[6, 1] = sa
        Ba_lon = np.zeros((7, 2))
        Ba_lon[:5, :] = B_lon
        Ad_lon, Bd_lon = _roi_rac_zoh(Aa_lon, Ba_lon, self.dt_mpc)

        Q_lon = np.diag([0.35, 0.15, 4.0, 25.0, 0.08, 0.008, 0.06])
        R_lon = np.diag([45.0, 6.0])
        self.K_lon = _giai_mpc_khong_rang_buoc(Ad_lon, Bd_lon, Q_lon, R_lon, self.Np)

        Aa_lat = np.zeros((6, 6))
        Aa_lat[:5, :5] = A_lat
        Aa_lat[5, 4] = 1.0
        Ba_lat = np.zeros((6, 2))
        Ba_lat[:5, :] = B_lat
        Ad_lat, Bd_lat = _roi_rac_zoh(Aa_lat, Ba_lat, self.dt_mpc)

        Q_lat = np.diag([0.08, 2.5, 4.0, 12.0, 18.0, 1.2])
        R_lat = np.diag([22.0, 30.0])
        self.K_lat = _giai_mpc_khong_rang_buoc(Ad_lat, Bd_lat, Q_lat, R_lat, self.Np)

        self.I_h = 0.0
        self.I_va = 0.0
        self.I_chi = 0.0
        self._t_giu = 0.0
        self._u_giu = self.u_trim.copy()

    def _bu_re(self, phi, th, Va):
        P, V = self.P, max(float(Va), 0.6 * self.Va_trim)
        ph = float(np.clip(phi, -PHI_BU, PHI_BU))
        q_r = P["g"] / V * np.sin(ph) * np.tan(ph) * np.cos(th)
        CL = P["mass"] * P["g"] / (0.5 * P["rho"] * V ** 2 * P["S"])
        dal = CL * (1.0 / np.cos(ph) - 1.0) / P["C_L_alpha"]
        dde = -(P["C_m_alpha"] * dal + P["C_m_q"] * P["c"] / (2.0 * V) * q_r) / P["C_m_delta_e"]
        return float(q_r), float(dal), float(dde)

    def __call__(self, x, aux, cmd, dt):
        h = float(-x[2])
        Va = float(aux["Va"])
        chi = float(x[8])
        chi_c = self.duong.chi_c_bm(x[0], x[1]) if self.duong is not None else float(cmd["chi"])

        e_h = h - float(cmd["h"])
        e_va = Va - float(cmd["Va"])
        e_chi = _boc_goc(chi - chi_c)

        self.I_h = float(np.clip(self.I_h + e_h * dt, -300.0, 300.0))
        self.I_va = float(np.clip(self.I_va + e_va * dt, -80.0, 80.0))
        self.I_chi = float(np.clip(self.I_chi + e_chi * dt, -20.0, 20.0))

        if self._t_giu <= 1e-9 or self._t_giu >= self.dt_mpc - 1e-9:
            self._t_giu = 0.0
            ca, sa = np.cos(self.alpha_trim), np.sin(self.alpha_trim)
            Va_c = float(cmd["Va"])
            u_ref = Va_c * ca
            w_ref = Va_c * sa
            q_r, dal, dde = self._bu_re(float(x[6]), float(x[7]), Va)
            z_lon = np.array([
                float(x[3]) - u_ref,
                float(x[5]) - w_ref - Va * dal,
                float(x[10]) - q_r,
                float(x[7]) - float(self.x_trim[7]) - dal,
                e_h,
                self.I_h,
                self.I_va,
            ])
            du_lon = -self.K_lon @ z_lon

            z_lat = np.array([
                float(x[4]),
                float(x[9]),
                float(x[11]),
                float(x[6]),
                e_chi,
                self.I_chi,
            ])
            du_lat = -self.K_lat @ z_lat

            de = float(self.u_trim[0] + dde + du_lon[0])
            dt_ = float(np.clip(self.u_trim[3] + du_lon[1], 0.0, self.thr_max))
            da = float(self.u_trim[1] + du_lat[0])
            dr = float(self.u_trim[2] + du_lat[1])
            self._u_giu = np.array([de, da, dr, dt_], dtype=float)

        self._t_giu += dt
        return self._u_giu.copy(), dict(phi_c=0.0, th_c=float(self.x_trim[7]))


BO_DIEU_KHIEN = {
    "BM": BoLaiBM,
    "PX4": BoLaiPX4,
    "MPC_khong_rb": BoLaiMPCKhongRangBuoc,
}

TEN_BO_DIEU_KHIEN = {
    "BM": "BM Ch. 6 + bù rẽ (ωn = 9)",
    "PX4": "Kiểu PX4 (TECS + bù rẽ + L1)",
    "MPC_khong_rb": "MPC tuyến tính không ràng buộc",
}
