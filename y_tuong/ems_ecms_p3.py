"""Ý tưởng: bộ quản lý năng lượng ECMS trực tuyến có phạt SOC theo phương án P3 (bài 38, Guo et al. 2025).

Vì sao:
- Bộ mốc hiện tại (sim/powertrain.FrequencySplitEMS) chia công suất theo hai bộ lọc thông thấp tùy chọn (τ = 20 s và
  2 s), không có nguồn và khi leo kéo dài để siêu tụ tụt về đáy 25 V làm ga bị nguồn cắt 18–38 s (docs/PHUONG_AN_EMS.md
  mục 1), đồng thời giữ pin nhiên liệu H-500 sát dòng cực đại 35 A nơi hiệu suất biên giảm rất mạnh.
- Phương án P3 (bài 38, Guo et al. 2025, IEEE TTE 11(1): 2609–2618) cực tiểu hóa lưu lượng hydro tương đương trực tuyến:
      J(I_fc, P_bat) = m_dot_H2(I_fc) + k(SOC) * P_bat / (eta_eq * Q_LHV)
  với hệ số phạt SOC:
      k(SOC) = 1 - mu * (SOC - soc_mid) / half_span,   mu = 0,6 (bài 38, Mục V-B).
- Vì bài 38 là hệ hai nguồn (FC + ắc quy, không có siêu tụ), lớp EMSECMSP3 bổ sung khâu hồi phục và bảo vệ điện áp
  siêu tụ v_sc quanh 0,9 * V_max để tránh tụt về v_min = 25 V và tránh vượt dòng liên tục 10 A (bài 1, 43–45).

Tối ưu tốc độ:
- Trên mô hình H-500 (sim/fuel_cell.py), P_fc(I) lõm chặt (d²P_fc/dI² < 0) và m_dot_H2(I) tuyến tính theo I, đồng thời
  ánh xạ cân bằng bus P_bat(P_fc) lồi theo P_fc (vì 1/η > η với η = 0,95). Do đó hàm mục tiêu ECMS J(I) lồi chặt từng
  khúc theo dòng FC I trên [I_min, I_max].
- Thay vì giải lặp hay tính log/exp trên mảng lớn ở mỗi bước, EMSECMSP3 lập sẵn bảng tra P_fc(I) và dP_fc/dI một lần khi
  khởi tạo, rồi ở mỗi bước đánh giá trực tiếp J(I) trên tập điểm tới hạn khả thi (hai đầu cận didt_max, hai điểm dừng
  nhánh xả/sạc, điểm P_bat = 0 và hai cận bat_power_limits) — cho nghiệm trùng khít lưới dày trong ~20 µs/bước.

Đổi đúng một thứ so với bộ mốc: thay FrequencySplitEMS bằng EMSECMSP3; giữ nguyên mô hình máy bay và lái tự động BM
Ch. 6 với ωn = 9 rad/s.
"""
import bisect

import numpy as np

from sim.fuel_cell import F, M_H2
from sim.powertrain import Powertrain

from ._chung import chay_voi

# Hằng số vật lý: nhiệt trị thấp (LHV) của khí hydro H2 [J/kg] (120 MJ/kg ≈ 33,3 kWh/kg; đối chiếu docs/tom_tat/29.md).
Q_LHV_H2 = 120.0e6

# Tham số từ bài 38 (Guo et al. 2025, Mục V-B, docs/tom_tat/38.md): hệ số phạt độ lệch SOC.
MU_SOC = 0.6

# SIÊU THAM SỐ [0.35, 0.48]: hiệu suất quy đổi tương đương của nhánh ắc quy eta_eq ≈ eta_fc_tb * eta_conv^2 * eta_bat_rt.
# Đầu dưới 0,35 ứng với hiệu suất FC trung bình 0,44 (bài 38 Bảng III) × 0,95^2 × hiệu suất khứ hồi ắc quy 0,88;
# đầu trên 0,48 ứng với hiệu suất H-500 tải trung bình 0,56 × 0,95^2 × 0,95. Chọn 0,38 (ứng với hiệu suất định mức
# H-500 0,46 × 0,95^2 × 0,91) để FC làm việc ở vùng hiệu suất cao và tránh tụt về không tải 1 A khi SOC = 0,8.
ETA_EQ = 0.38

# SIÊU THAM SỐ [10.0, 80.0] W/V: hệ số hồi phục điện áp siêu tụ (bài 38 không có SC; docs/PHUONG_AN_EMS.md mục 2 P3).
# Với C = 4,355 F và V ≈ 45 V, k_vsc = 40 W/V cho hằng số thời gian hồi phục C*V/k_vsc ≈ 4,9 s (10 W/V chậm ~20 s;
# 80 W/V nhanh ~2,5 s nhưng nhạy hơn với dao động tải do gió).
K_VSC = 40.0

# SIÊU THAM SỐ [0.75, 0.92]: tỉ lệ điện áp tham chiếu siêu tụ so với V_max; chọn 0,9 khớp trạng thái đầu v_sc0 = 0,9
# trong sim/model.py và mức tham chiếu của FrequencySplitEMS trong sim/powertrain.py.
V_SC_REF_FRAC = 0.9

# SIÊU THAM SỐ [1.0, 5.0] V: biên bảo vệ phía trên v_min (lớn hơn vùng giảm dòng dv_derate = 1,0 V trong sim/supercap.py).
# Khi v_sc tụt xuống dưới v_min + DV_SC_BAO_VE, cho phép nâng giới hạn dòng sạc hồi phục SC từ I_cont (10 A) lên
# 0,5 * I_burst (25 A) để kéo v_sc khỏi đáy mà vẫn xa ngưỡng xung 50 A (config/gioi_han.toml).
DV_SC_BAO_VE = 3.0

# SIÊU THAM SỐ [0.05, 0.2]: chặn dưới an toàn cho k(SOC) nhằm giữ hàm mục tiêu dương và lồi chặt nếu SOC vượt nhẹ soc_max
# (trong cửa sổ [0,3; 0,9] với mu = 0,6 thì k(SOC) ∈ [0,4; 1,6] nên chặn này không tác động).
K_SOC_MIN = 0.1

# SIÊU THAM SỐ [1e-4, 1e-2] kg/(s*W): trọng số phạt vi phạm cận công suất ắc quy bat_power_limits(), chọn lớn hơn ~1000
# lần chi phí biên hydro ở 35 A (~6e-7 kg/J) để ưu tiên tuyệt đối tính khả thi khi ắc quy chạm cận xả/sạc.
W_VI_PHAM = 1.0e-3

# Tham số kỹ thuật rời rạc hóa bảng tra P_fc(I) và dP_fc/dI (400 điểm trên 1..35 A -> bước 0,085 A, sai số nội suy < 1e-4 A).
N_BANG = 400

TEN = "EMS: ECMS có phạt SOC P3 (bài 38, Guo et al. 2025)"
MO_TA = (
    "Thay EMS chia tần số bằng ECMS trực tuyến cực tiểu hóa m_dot_H2(I_fc) + k(SOC)*P_bat/(eta_eq*Q_LHV) với "
    "k(SOC) = 1 - 0,6*(SOC - soc_mid)/half_span (bài 38), tôn trọng giới hạn tốc độ dòng FC didt_max, giới hạn công suất "
    "ắc quy bat_power_limits() và thêm vòng hồi phục/bảo vệ điện áp siêu tụ v_sc quanh 0,9*V_max. "
    "Kỳ vọng: giảm thời gian ga bị nguồn cắt về 0 s và giảm tiêu thụ hydro (tránh chạy H-500 ở vùng bão hòa 35 A); "
    "đổi lại SOC cuối thấp hơn bộ mốc (do SOC đầu 0,8 > soc_mid 0,6 nên hệ số phạt ưu tiên dùng bớt ắc quy)."
)
NGUON = (
    "Bài 38: Guo et al., IEEE Trans. Transp. Electrif. 11(1) (2025) 2609–2618, doi:10.1109/TTE.2024.3422108 "
    "(ECMS Eq. 23–31, hệ số phạt SOC mu = 0,6 ở Mục V-B; tóm tắt ở docs/tom_tat/38.md và phương án P3 ở "
    "docs/PHUONG_AN_EMS.md). Cửa sổ SOC [0,3; 0,9], didt_max và eta_conv = 0,95 lấy từ config/hybrid.toml; giới hạn "
    "dòng/áp SC lấy từ bài 1, 43, 44, 45 (config/gioi_han.toml). Các tham số bổ sung eta_eq, k_vsc, v_sc_ref_frac, "
    "dv_sc_bao_ve là SIÊU THAM SỐ ghi rõ khoảng và lý do vật lý trong code."
)
KY_VONG = {}


class EMSECMSP3:
    """Bộ quản lý năng lượng ECMS trực tuyến có phạt SOC (phương án P3, bài 38 Guo et al. 2025), độc lập trong file."""

    def __init__(
        self,
        pt: Powertrain,
        mu: float = MU_SOC,
        eta_eq: float = ETA_EQ,
        k_vsc: float = K_VSC,
        v_sc_ref_frac: float = V_SC_REF_FRAC,
        dv_sc_bao_ve: float = DV_SC_BAO_VE,
        k_soc_min: float = K_SOC_MIN,
        w_vi_pham: float = W_VI_PHAM,
        n_bang: int = N_BANG,
    ):
        self.pt = pt
        self.mu = float(mu)
        self.eta_eq = float(eta_eq)
        self.k_vsc = float(k_vsc)
        self.dv_sc_bao_ve = float(dv_sc_bao_ve)
        self.k_soc_min = float(k_soc_min)
        self.w_vi_pham = float(w_vi_pham)

        self.soc_mid = 0.5 * (pt.prm.soc_min + pt.prm.soc_max)
        self.half_span = max(0.5 * (pt.prm.soc_max - pt.prm.soc_min), 1e-6)
        self.v_sc_ref = float(v_sc_ref_frac) * pt.sc.v_max

        fc = pt.fc
        p = fc.prm
        self._c_h2 = p.n_cell * M_H2 / (2.0 * F)
        self._didt_max_total = p.didt_max * p.n_par
        self._inv_eta_lhv = 1.0 / (self.eta_eq * Q_LHV_H2)

        # Lập sẵn bảng tra đường công suất thực P_fc(I) và đạo hàm giải tích dP_fc/dI trên [i_min, i_max].
        ii = np.linspace(fc.i_min, fc.i_max, int(n_bang))
        i_stack = ii / p.n_par
        bop = 1.0 - p.p_bop_frac
        exp_term = p.m * np.exp(p.n * i_stack)
        v_stack = p.V0 - p.B * np.log(i_stack) - p.R * i_stack - exp_term
        p_fc = v_stack * ii * bop
        # dP_fc/dI = (1 - p_bop_frac) * (V_stack - B - R*I_stack - m*n*I_stack*exp(n*I_stack))
        dp_di = bop * (v_stack - p.B - p.R * i_stack - p.n * i_stack * exp_term)

        self._i_tab = ii.tolist()
        self._p_tab = p_fc.tolist()
        # Với H-500, dP_fc/dI giảm đơn điệu chặt theo I -> đảo ngược để tăng dần phục vụ tìm kiếm nhị phân bisect.
        self._dp_rev = dp_di[::-1].tolist()
        self._i_rev = ii[::-1].tolist()

    @staticmethod
    def _noi_suy(x: float, xs: list, ys: list) -> float:
        """Nội suy tuyến tính nhanh trên mảng đơn điệu tăng (dùng bisect thuần Python để tránh chi phí gọi numpy)."""
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        j = bisect.bisect_right(xs, x)
        x0 = xs[j - 1]
        return ys[j - 1] + (x - x0) / (xs[j] - x0) * (ys[j] - ys[j - 1])

    def _p_fc_tu_i(self, i_fc: float) -> float:
        return self._noi_suy(i_fc, self._i_tab, self._p_tab)

    def _i_fc_tu_p(self, p_fc: float) -> float:
        return self._noi_suy(p_fc, self._p_tab, self._i_tab)

    def _i_fc_tu_dp(self, dp_di: float) -> float:
        return self._noi_suy(dp_di, self._dp_rev, self._i_rev)

    def he_so_phat_soc(self, soc: float) -> float:
        """Hệ số phạt SOC k(SOC) = 1 - mu * (SOC - soc_mid) / half_span theo bài 38 (Guo et al. 2025)."""
        k = 1.0 - self.mu * (soc - self.soc_mid) / self.half_span
        return self.k_soc_min if k < self.k_soc_min else k

    def update(self, p_load: float, dt: float):
        """Tính (i_fc_req [A], p_b_cmd [W]) tối ưu ECMS trực tuyến cho một bước mô phỏng."""
        pt = self.pt
        fc, bat, sc = pt.fc, pt.bat, pt.sc
        e = pt.prm.eta_conv

        # 1. Bảo vệ và hồi phục điện áp siêu tụ v_sc quanh 0,9 * V_max.
        #    Trong điều kiện bình thường giới hạn dòng hồi phục ở I_cont (10 A) để tránh cảnh báo datasheet SC;
        #    nếu v_sc tụt gần đáy (v_min + dv_sc_bao_ve), mở rộng lên 0,5 * I_burst (25 A) để kéo v_sc lên nhanh.
        i_sc_lim = sc.prm.I_cont if sc.v > sc.v_min + self.dv_sc_bao_ve else 0.5 * sc.prm.I_burst
        p_sc_chg, p_sc_dis = sc.power_limits(dt, i_max=i_sc_lim)
        p_sc_reg = self.k_vsc * (self.v_sc_ref - sc.v)
        # Quy đổi công suất đầu cực SC sang phía bus: p_sc_bus = -p_sc_reg.
        # SC xả (p_sc_bus > 0): p_sc_reg >= -p_sc_dis * e; SC sạc (p_sc_bus < 0): p_sc_reg <= -p_sc_chg / e.
        p_reg_lo = -p_sc_dis * e
        p_reg_hi = -p_sc_chg / e
        if p_sc_reg < p_reg_lo:
            p_sc_reg = p_reg_lo
        elif p_sc_reg > p_reg_hi:
            p_sc_reg = p_reg_hi
        p_bus_muc_tieu = p_load + p_sc_reg

        # 2. Hệ số phạt SOC và giới hạn khả thi của FC (didt_max) và ắc quy (bat_power_limits).
        k_soc = self.he_so_phat_soc(bat.soc)
        pb_lo, pb_hi = pt.bat_power_limits()
        dmax = self._didt_max_total * dt
        i_lo = max(fc.i_min, fc.i_cmd - dmax)
        i_hi = min(fc.i_max, fc.i_cmd + dmax)

        # 3. Tập điểm ứng viên khả thi chứa chắc chắn cực tiểu toàn cục của hàm mục tiêu ECMS lồi từng khúc:
        #    - hai biên [i_lo, i_hi] do giới hạn tốc độ thay đổi dòng FC;
        #    - điểm dừng nội tại trên nhánh ắc quy xả (dJ/dI = 0) và nhánh ắc quy sạc (dJ/dI = 0);
        #    - điểm gấp khúc P_bat = 0 và hai điểm chạm cận bat_power_limits().
        slope_dis = self._c_h2 * self.eta_eq * Q_LHV_H2 / k_soc
        slope_chg = slope_dis / (e * e)
        ung_vien = [i_lo, i_hi]
        for i_c in (
            self._i_fc_tu_dp(slope_dis),
            self._i_fc_tu_dp(slope_chg),
            self._i_fc_tu_p(p_bus_muc_tieu / e),
            self._i_fc_tu_p(p_bus_muc_tieu / e - pb_hi),
            self._i_fc_tu_p((p_bus_muc_tieu - pb_lo / e) / e),
        ):
            if i_lo < i_c < i_hi:
                ung_vien.append(i_c)

        # 4. Đánh giá trực tiếp hàm mục tiêu ECMS: m_dot_H2(I_fc) + k(SOC) * P_bat / (eta_eq * Q_LHV) + phạt vi phạm cận.
        he_so_bat = k_soc * self._inv_eta_lhv
        c_h2 = self._c_h2
        w_vp = self.w_vi_pham
        i_tot = i_lo
        j_tot = float("inf")
        for i_c in ung_vien:
            p_fc = self._p_fc_tu_i(i_c)
            p_b_bus = p_bus_muc_tieu - e * p_fc
            p_b_goc = p_b_bus / e if p_b_bus >= 0.0 else p_b_bus * e
            if p_b_goc < pb_lo:
                p_b = pb_lo
                vi_pham = pb_lo - p_b_goc
            elif p_b_goc > pb_hi:
                p_b = pb_hi
                vi_pham = p_b_goc - pb_hi
            else:
                p_b = p_b_goc
                vi_pham = 0.0
            j = c_h2 * i_c + he_so_bat * p_b + w_vp * vi_pham
            if j < j_tot:
                j_tot = j
                i_tot = i_c

        # 5. Lệnh công suất ắc quy cho bước hiện tại: bù trực tiếp phần thiếu/dư so với P_fc thực tế (đã có trễ khí
        #    tau = 1 s của H-500) và giữ điện áp siêu tụ quanh v_sc_ref để tránh cắt ga do nguồn.
        p_b_bus_ht = p_bus_muc_tieu - e * fc.power()
        p_b_cmd = p_b_bus_ht / e if p_b_bus_ht >= 0.0 else p_b_bus_ht * e
        if p_b_cmd < pb_lo:
            p_b_cmd = pb_lo
        elif p_b_cmd > pb_hi:
            p_b_cmd = pb_hi
        return float(i_tot), float(p_b_cmd)


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, lenh, Tend, dt, ems=EMSECMSP3)
