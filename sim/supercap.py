"""Mô-đun siêu tụ (SC): nhánh tức thời của mô hình Zubieta & Bonert [bài 42, Hình 2] với các
giá trị mô-đun đo trên mô-đun Yunasko 7 F / 25 V trong bài 43.

    dv_c/dt = -i / C          (i > 0 = xả)
    v_term  = v_c - R_i i

Tại sao chọn dạng này:
- Bài 42 cho thấy nhánh tức thời (R_i, C_i0 + C_i1 v) chiếm ưu thế "trong khoảng thời gian vài giây";
  nhánh trễ có tau ~ 80-100 s và nhánh dài hạn ~ 18 phút (Bảng I). Các quá độ khi cơ động
  được nghiên cứu ở đây kéo dài vài giây, nên chỉ giữ lại nhánh tức thời.
- Bài 43 (tr.84) khớp một mạch R-C nối tiếp với các thử nghiệm xả của chính mô-đun được bay trong bài 1 và 45:
  C = 8.71 F, R_i = 0.071 ohm, R^2 = 0.996. Bài này không cần đến C phụ thuộc điện áp, nên C_i1 = 0.
  Hai mô-đun: ở đây nối tiếp (phía bus của bộ biến đổi tích cực), C/2 và 2 R_i (THIẾT KẾ).
- Giới hạn điện áp dưới v_max/2: bài 44 Eq. 4 ("theo truyền thống" V_max/2) và dải hợp lệ của
  bài 42 (trên 40-45 % điện áp định mức).
- Giới hạn dòng: bài 44 Eq. 4, giảm định mức tuyến tính trong khoảng dv tính từ các giới hạn điện áp; định mức 50 A xung,
  10 A liên tục (bài 1, 43, 45).
Không mô hình hóa: nhánh trễ/dài hạn và rò rỉ (bài 42, > 1 phút), nhiệt độ.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class SupercapParams:
    C_mod: float = 8.71         # F mỗi mô-đun, bài 43 tr.84 (khớp; danh định 7 F)
    R_mod: float = 0.071        # ohm mỗi mô-đun, bài 43 tr.84
    V_mod: float = 25.0         # V mỗi mô-đun, bài 1, 43, 45
    I_cont: float = 10.0        # A, bài 1, 43, 45
    I_burst: float = 50.0       # A, bài 1, 43, 45
    n_s: int = 2                # THIẾT KẾ
    v_min_frac: float = 0.5     # bài 44 Eq. 4
    dv_derate: float = 1.0      # V, THIẾT KẾ (bài 44 dùng 0.5 V cho dãy 30 V)


class Supercap:
    def __init__(self, prm: SupercapParams, soc_v0: float = 0.9):
        self.prm = prm
        self.C = prm.C_mod / prm.n_s
        self.R = prm.R_mod * prm.n_s
        self.v_max = prm.V_mod * prm.n_s
        self.v_min = prm.v_min_frac * self.v_max
        self.v = soc_v0 * self.v_max      # điện áp tụ (hở mạch)

    @property
    def energy_usable(self):
        return 0.5 * self.C * (self.v ** 2 - self.v_min ** 2)

    def current_for_power(self, p):
        disc = self.v ** 2 - 4.0 * self.R * p
        if disc < 0.0:
            return None
        return (self.v - np.sqrt(disc)) / (2.0 * self.R)

    def current_limits(self, i_max=None):
        """bài 44 Eq. 4: (i_chg <= 0, i_dis >= 0)."""
        i_max = self.prm.I_burst if i_max is None else i_max
        dv = self.prm.dv_derate
        i_dis = i_max * min(1.0, max(0.0, (self.v - self.v_min) / dv))
        i_chg = -i_max * min(1.0, max(0.0, (self.v_max - self.v) / dv))
        return i_chg, i_dis

    def power_limits(self, dt=None, i_max=None):
        """Dải công suất đầu cực (p_chg <= 0, p_dis >= 0)."""
        i_chg, i_dis = self.current_limits(i_max)
        return (self.v - self.R * i_chg) * i_chg, (self.v - self.R * i_dis) * i_dis

    def step(self, i, dt):
        self.v = float(np.clip(self.v - i * dt / self.C, 0.0, self.v_max))
