"""Hệ thống nguồn lai: pin nhiên liệu + ắc quy + siêu tụ trên bus DC được ổn áp (cấu trúc tích cực hoàn toàn).

    FC     --DC/DC một chiều--+
    Ắc quy --DC/DC hai chiều--+--- bus DC (V_bus) --- ESC --- động cơ (mô hình lực đẩy BM)
    SC     --DC/DC hai chiều--+                    +-- thiết bị điện tử hàng không

Cân bằng bus (bộ biến đổi lấy trung bình, hiệu suất eta không đổi; cùng dạng với bài 13, 22, 38):
    eta P_fc + eta^{+-1} P_b + eta^{+-1} P_sc = P_load,   số mũ +1 khi nguồn xả, -1 khi nguồn sạc.
Cấu trúc tích cực hoàn toàn: bài 11 và 13 (lựa chọn E1 đã chốt, xem docs/LUA_CHON.md).

Bộ biến đổi SC giữ bus: SC nhận phần mà FC và ắc quy không cấp, trong giới hạn của nó.
Nếu cả ba nguồn cộng lại không cấp đủ tải, động cơ nhận ít công suất hơn: ga thực tế được áp dụng
bị giảm cho đến khi tải vừa đủ (ga bị giới hạn công suất). Đây là cách giới hạn của nguồn trở thành giới hạn lực đẩy.

Bộ quản lý năng lượng cơ sở bên dưới (chia theo tần số) chỉ là phương án tạm thời để so sánh.
"""
from dataclasses import dataclass
import numpy as np
from .battery import Battery
from .fuel_cell import FuelCell
from .supercap import Supercap


@dataclass
class PowertrainParams:
    V_bus: float = 44.4          # V, bus ổn áp = BM V_max để mô hình động cơ BM không thay đổi
    eta_conv: float = 0.95       # hiệu suất DC/DC, bài 13 (> 95 %) và 38 (95.76 %)
    p_avionics: float = 20.0     # W, THIẾT KẾ
    i_bat_dis_max_C: float = 30.4   # tốc độ C, datasheet A123 ANR26650M1A (70 A / 2,3 Ah)
    i_bat_chg_max_C: float = 2.0    # tốc độ C, bài 19, 21, 22 (sạc 2C)
    soc_min: float = 0.3         # THIẾT KẾ (bài 13 giữ dự trữ 30 %)
    soc_max: float = 0.9         # THIẾT KẾ (bài 37: 0.4-0.9)
    v_bat_chg_max: float | None = None   # V cả khối, điện áp sạc lớn nhất (sạc giữ áp, CV); None = không giới hạn


class Powertrain:
    def __init__(self, prm: PowertrainParams, fc: FuelCell, bat: Battery, sc: Supercap):
        self.prm, self.fc, self.bat, self.sc = prm, fc, bat, sc

    def bat_power_limits(self):
        Q = self.bat.c["Q"]
        i_dis = self.prm.i_bat_dis_max_C * Q if self.bat.soc > self.prm.soc_min else 0.0
        i_chg = self.prm.i_bat_chg_max_C * Q if self.bat.soc < self.prm.soc_max else 0.0
        v0 = self.bat.voltage(0.0)
        R = self.bat.c["R"]
        if self.prm.v_bat_chg_max is not None:       # sạc CCCV: gần đầy thì giảm dòng để v0 + R i không vượt điện áp sạc của hãng
            i_chg = min(i_chg, max(self.prm.v_bat_chg_max - v0, 0.0) / R)
        return -(v0 + R * i_chg) * i_chg, (v0 - R * i_dis) * i_dis

    def bus_power_available(self, dt, p_bat_cmd):
        """Công suất lớn nhất phía bus mà các nguồn có thể cấp trong bước tiếp theo."""
        e = self.prm.eta_conv
        p_fc = self.fc.power()
        pb_lo, pb_hi = self.bat_power_limits()
        p_b = min(max(p_bat_cmd, pb_lo), pb_hi)
        _, p_sc_hi = self.sc.power_limits(dt)
        p_b_bus = e * p_b if p_b >= 0 else p_b / e
        return e * p_fc + p_b_bus + e * p_sc_hi, p_b

    def step(self, p_load, i_fc_req, p_bat_cmd, dt):
        """Tiến một bước. p_load = tải phía bus (W). Trả về dict công suất các nguồn, phần thiếu hụt của SC
        (short > 0 nghĩa là không đáp ứng được tải; bên gọi phải giới hạn ga từ trước) và công suất thừa phía bus
        không nguồn nào nhận được (p_du ≥ 0: pin nhiên liệu vẫn tiêu H2 cho phần này)."""
        e = self.prm.eta_conv
        pb_lo, pb_hi = self.bat_power_limits()
        p_b = float(np.clip(p_bat_cmd, pb_lo, pb_hi))
        p_fc = self.fc.power()
        p_b_bus = e * p_b if p_b >= 0 else p_b / e
        p_sc_bus = p_load - e * p_fc - p_b_bus                    # SC giữ bus
        p_sc = p_sc_bus / e if p_sc_bus >= 0 else p_sc_bus * e    # công suất đầu cực của SC
        p_chg, p_dis = self.sc.power_limits(dt)
        short = p_du = 0.0
        if p_sc > p_dis:
            short, p_sc = p_sc - p_dis, p_dis
        if p_sc < p_chg:                                         # SC đầy: ắc quy nhận phần dư tới giới hạn sạc, còn lại là p_du
            pb_bus = p_b_bus + (p_sc - p_chg) / e
            p_b = max(pb_bus / e if pb_bus >= 0 else pb_bus * e, pb_lo)
            p_sc = p_chg
            p_du = e * p_fc + (e * p_b if p_b >= 0 else p_b / e) + p_chg / e - p_load
        i_b = self.bat.current_for_power(p_b) or 0.0
        i_sc = self.sc.current_for_power(p_sc) or 0.0
        self.bat.step(i_b, dt)
        self.sc.step(i_sc, dt)
        self.fc.step(i_fc_req, dt)
        return dict(p_fc=p_fc, p_b=p_b, p_sc=p_sc, i_fc=self.fc.i, i_b=i_b, i_sc=i_sc, short=short, p_du=p_du,
                    soc=self.bat.soc, v_sc=self.sc.v, m_h2=self.fc.m_h2)


class FrequencySplitEMS:
    """Bộ quản lý năng lượng (EMS) cơ sở (tạm thời): FC bám theo bộ lọc thông thấp chậm của tải, ắc quy theo bộ lọc nhanh hơn, SC phần còn lại.
    Một số hạng SOC và một số hạng điện áp SC khôi phục mức tích trữ. THIẾT KẾ, không lấy từ nguồn đã đọc."""

    def __init__(self, pt: Powertrain, tau_fc=20.0, tau_b=2.0, k_soc=400.0, soc_ref=0.6, k_vsc=20.0):
        self.pt, self.tau_fc, self.tau_b = pt, tau_fc, tau_b
        self.k_soc, self.soc_ref, self.k_vsc = k_soc, soc_ref, k_vsc
        self.lp_fc = None
        self.lp_b = None

    def update(self, p_load, dt):
        if self.lp_fc is None:
            self.lp_fc = self.lp_b = p_load
        self.lp_fc += dt / self.tau_fc * (p_load - self.lp_fc)
        self.lp_b += dt / self.tau_b * (p_load - self.lp_b)
        e = self.pt.prm.eta_conv
        p_fc_ref = self.lp_fc / e + self.k_soc * (self.soc_ref - self.pt.bat.soc)
        i_fc_req = self.pt.fc.current_for_power(p_fc_ref)
        v_ref = 0.9 * self.pt.sc.v_max
        p_b_cmd = (self.lp_b - self.lp_fc) / e + self.k_vsc * (v_ref - self.pt.sc.v)
        return i_fc_req, p_b_cmd
