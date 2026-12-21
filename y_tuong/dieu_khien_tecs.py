"""Ý tưởng (điều khiển dọc): Hệ thống điều khiển tổng năng lượng TECS (Lambregts, bài 107; phương án C trong PHUONG_AN_DIEU_KHIEN.md).

Vì sao:
- Bộ lái mốc BM Ch. 6 điều khiển tách kênh (góc chúc ngóc giữ độ cao, ga giữ tốc độ). Theo Lambregts [107], khi ga
  chạm biên trên/dưới hoặc bị nguồn cắt khi leo, kiểu tách kênh mất khả năng kiểm soát tốc độ và có thể làm máy bay
  giảm tốc độ nguy hiểm.
- TECS ghép kênh theo năng lượng riêng (trên đơn vị trọng lượng):
    * Tổng năng lượng riêng:  E_dot = h_dot / V + V_dot / g  -> điều khiển bằng GA (PI có chống bão hòa).
    * Phân bố năng lượng:     B_dot = h_dot / V - V_dot / g  -> điều khiển bằng GÓC CHÚC NGÓC θ_c (PI có chống bão hòa).
  Khi ga bão hòa biên trên (dt_ >= 0.999) hoặc biên dưới (dt_ <= 0.001), giảm trọng số độ cao trong B_dot để ưu tiên
  giữ tốc độ khí an toàn bằng góc chúc ngóc (đúng tinh thần Lambregts / PX4 TECS).
- Đổi đúng một thứ so với bộ mốc: thay hai vòng ngoài kênh dọc (self.h, self.V) bằng TECS; giữ nguyên vòng trong góc
  chúc ngóc (ωn = 9 rad/s), toàn bộ kênh ngang (phi, chi, dr) và EMS mốc.
"""
import numpy as np

from sim.autopilot import Autopilot, PI

from ._chung import chay_voi

# SIÊU THAM SỐ TECS (không công bố giá trị cụ thể cho Aerosonde 20,72 kg; chỉnh theo băng thông tách tầng):
H_DOT_MAX = 2.5        # m/s, SIÊU THAM SỐ [1,5; 3,0] m/s: giới hạn tốc độ leo/hạ lệnh (nhỏ hơn 3,01 m/s cực đại)
V_DOT_MAX = 1.5        # m/s², SIÊU THAM SỐ [0,5; 2,5] m/s²: giới hạn gia tốc tốc độ lệnh
TAU_H = 6.0            # s, SIÊU THAM SỐ [3; 10] s: hằng số thời gian vòng độ cao (h_dot_c = (h_c - h)/TAU_H)
TAU_V = 4.0            # s, SIÊU THAM SỐ [2; 8] s: hằng số thời gian vòng tốc độ (V_dot_c = (Va_c - Va)/TAU_V)
TAU_DERIV = 0.25       # s, SIÊU THAM SỐ [0,1; 0,5] s: lọc đạo hàm V_dot ước lượng từ Va để không khuếch đại gió tần cao
KP_E, KI_E = 1.6, 0.35   # SIÊU THAM SỐ: hệ số PI tổng năng lượng -> ga
KP_B, KI_B = 1.1, 0.25   # SIÊU THAM SỐ: hệ số PI phân bố năng lượng -> góc chúc ngóc θ_c

TEN = "Điều khiển dọc: TECS tổng năng lượng (kiểu Lambregts / PX4, bài 107)"
MO_TA = ("Thay hai vòng dọc tách kênh (độ cao -> θ_c, tốc độ -> ga) của bộ mốc BM Ch. 6 bằng TECS: "
         "ga điều khiển tốc độ tổng năng lượng riêng (ḣ/V + V̇/g), góc chúc ngóc điều khiển phân bố năng lượng "
         "(ḣ/V − V̇/g), có giới hạn ḣ/V̇ lệnh và ưu tiên tốc độ khi ga chạm biên. Giữ nguyên vòng trong ωn = 9, "
         "kênh ngang và EMS mốc.")
NGUON = ("Bài [107] (Lambregts, TECS; docs/PHUONG_AN_DIEU_KHIEN.md Quyết định 1, phương án C) và thực tiễn PX4/ArduPilot "
         "([104], [105]). Các hệ số KP_E, KI_E, KP_B, KI_B, TAU_H, TAU_V, TAU_DERIV là SIÊU THAM SỐ.")
KY_VONG = {}


class AutopilotTECS(Autopilot):
    def __init__(self, P, trim, limits, wn_th=9.0):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.g = P["g"]
        self.pi_E = PI(KP_E, KI_E, 0.0, 1.0)
        self.pi_B = PI(KP_B, KI_B, -limits["theta_max"], limits["theta_max"])
        self._va_prev = None
        self._vdot_filt = 0.0
        self._sat_thr = False

    def __call__(self, x, aux, cmd, dt):
        phi, th, chi = x[6], x[7], x[8]
        p, q, r = x[9], x[10], x[11]
        h = -x[2]
        Va = max(float(aux["Va"]), 5.0)

        # Kênh ngang giữ nguyên y hệt bộ mốc BM Ch. 6
        e_chi = np.arctan2(np.sin(cmd["chi"] - chi), np.cos(cmd["chi"] - chi))
        phi_c = self.chi(e_chi, dt)
        da = self.u_trim[1] + self.kp_phi * (phi_c - phi) - self.kd_phi * p
        self.xw += (-self.p_wo * self.xw + r) * dt
        dr = self.u_trim[2] + self.k_r * (r - self.p_wo * self.xw)

        # Ước lượng tốc độ leo h_dot (từ vận tốc thân -> quán tính dọc z) và gia tốc V_dot có lọc
        u_b, v_b, w_b = x[3], x[4], x[5]
        sth, cth = np.sin(th), np.cos(th)
        sph, cph = np.sin(phi), np.cos(phi)
        h_dot = u_b * sth - v_b * sph * cth - w_b * cph * cth

        if self._va_prev is None:
            v_dot_raw = 0.0
        else:
            v_dot_raw = (Va - self._va_prev) / max(dt, 1e-6)
        self._va_prev = Va
        alpha = min(dt / TAU_DERIV, 1.0)
        self._vdot_filt += alpha * (v_dot_raw - self._vdot_filt)

        # Tốc độ leo lệnh và gia tốc tốc độ lệnh có giới hạn vật lý
        h_dot_c = float(np.clip((cmd["h"] - h) / TAU_H, -H_DOT_MAX, H_DOT_MAX))
        v_dot_c = float(np.clip((cmd["Va"] - Va) / TAU_V, -V_DOT_MAX, V_DOT_MAX))

        # Năng lượng riêng chuẩn hóa (không thứ nguyên: góc đường bay γ = h_dot/V và γ_V = V_dot/g)
        gam_c, gam = h_dot_c / Va, h_dot / Va
        gva_c, gva = v_dot_c / self.g, self._vdot_filt / self.g

        e_E = (gam_c + gva_c) - (gam + gva)
        dt_ = self.pi_E(e_E, dt, ff=self.u_trim[3])
        self._sat_thr = (dt_ >= 0.999) or (dt_ <= 0.001)

        # Khi ga chạm biên, giảm trọng số độ cao (w_h = 0.25) để góc chúc ngóc ưu tiên giữ tốc độ an toàn
        w_h = 0.25 if self._sat_thr else 1.0
        e_B = w_h * (gam_c - gam) - (gva_c - gva)
        th_c = self.pi_B(e_B, dt, ff=self.th_trim)

        # Vòng trong góc chúc ngóc giữ nguyên ωn = 9 của bộ mốc
        de = self.u_trim[0] + self.kp_th * (th_c - th) - self.kd_th * q
        return np.array([de, da, dr, dt_]), dict(phi_c=phi_c, th_c=th_c)


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, lenh, Tend, dt, autopilot=AutopilotTECS)
