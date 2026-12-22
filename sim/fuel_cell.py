"""Pin nhiên liệu PEM: một stack Horizon H-500 (24 cell, hút khí trời, làm mát bằng quạt; 500 W định mức ở 14,4 V / 35 A),
qua một bộ biến đổi DC/DC một chiều. Chọn cỡ 500 W theo UAV pin nhiên liệu bay lâu Ion Tiger của NRL (16 kg, một stack
khoảng 550 W, bay 26 h; slide NRL 2018, 2019), xem docs/LUA_CHON.md.

Đặc tính phân cực tĩnh: V = V0 - B ln(I) - R I - m exp(n I) (cùng dạng bài 43 Eq. 4.1), nhóm khớp trên đường U-I số hóa từ
sổ tay H-500 (V1.1, tr.29, mặt biển, nhiệt độ phòng): scripts/so_hoa_h500.py, data/h500_iv.csv.
Sai số RMS 0,10 V, lớn nhất 0,19 V trên 1-40 A. Phép khớp cho R = 0: phần dốc ohm được số hạng mũ hấp thụ, nên
không diễn giải R, m, n theo nghĩa vật lý; chỉ dùng như đường cong thực nghiệm.
Tại sao không dùng Amphlett (bài 39-41, Processes 2021 doi:10.3390/pr9081416): xem docs/MODEL.md 3.2.

Động học dòng stack (yêu cầu từ bộ quản lý năng lượng được định dạng bởi):
  (1) giới hạn I_min..I_max: I_min = 1 A (đầu dưới của dải khớp), I_max = 35 A (định mức, sổ tay tr.15; ngắt quá dòng
      ở 42 A, ngắt thấp áp ở 12 V ≈ 40 A);
  (2) giới hạn tốc độ tăng dòng |dI/dt| <= didt_max: SIÊU THAM SỐ, không nguồn nào đo cho stack này; khoảng
      [3,5; 7] A/s = [0,1; 0,2] x dòng định mức mỗi giây, quy đổi từ bài 44 (4 A/s cho stack ~0,5 kW) và bài 37
      (±40 A/s cho hệ 0-200 A);
  (3) trễ bậc nhất tau = 1 s: thang thời gian vận chuyển khí 0,1-1 s (bài 12).
Công suất phụ trợ (quạt, van, bộ điều khiển): SIÊU THAM SỐ p_bop_frac ∈ [0,02; 0,06] x công suất stack, theo phép đo
quạt của stack hút khí trời 1 kW cùng loại (Donateo et al., Appl. Sci. 16 (2026) 5949). Sổ tay chỉ cho cận trên
nguồn ngoài của bộ điều khiển: 13 V, 5 A.
Không mô hình hóa: quá độ nhiệt (hằng số thời gian 90-190 s, Donateo 2026; đường tĩnh lấy ở nhiệt độ vận hành của
sổ tay), xung ngắn mạch SCU 100 ms mỗi 10 s và xả khí định kỳ (hiệu ứng trung bình đã nằm trong đường cong của hãng).
Hydro: m_dot = N_cell M_H2 I / (2F) (Faraday); kiểm tra: 24 cell x 35 A cho 6,39 L/min ở 25 °C, sổ tay ghi 6,5 L/min.
"""
from dataclasses import dataclass
import numpy as np

F = 96485.0          # C/mol
M_H2 = 2.016e-3      # kg/mol


@dataclass
class FuelCellParams:
    V0: float = 21.508           # V, khớp sổ tay H-500 (scripts/so_hoa_h500.py)
    B: float = 0.90716           # V
    R: float = 0.0               # ohm
    m: float = 0.13112           # V
    n: float = 0.096665          # 1/A
    n_cell: int = 24             # sổ tay H-500 tr.15
    n_par: int = 1               # một stack, theo cỡ Ion Tiger
    i_min_stack: float = 1.0     # A, đầu dưới của dải khớp
    i_max_stack: float = 30.0    # A, mặc định bảo thủ (ngưỡng bộ ĐK > 30 A, sổ tay V1.3 tr. PDF 32); SIÊU THAM SỐ [30, 42] A (định mức 35 A, ngắt 42 A ở tr. PDF 15)
    didt_max: float = 5.25       # A/s, SIÊU THAM SỐ [3.5, 7], giá trị giữa khoảng
    tau: float = 1.0             # s, bài 12
    p_bop_frac: float = 0.04     # SIÊU THAM SỐ [0.02, 0.06], giá trị giữa khoảng


class FuelCell:
    def __init__(self, prm: FuelCellParams, i0: float = None):
        self.prm = prm
        self.i = self.i_min if i0 is None else i0
        self.i_cmd = self.i
        self.m_h2 = 0.0

    def v_stack(self, i_total):
        p = self.prm
        I = max(i_total / p.n_par, 1e-3)
        return p.V0 - p.B * np.log(I) - p.R * I - p.m * np.exp(p.n * I)

    def power(self, i_total=None):
        """Công suất thực đưa vào bộ biến đổi = công suất stack trừ phụ trợ."""
        i = self.i if i_total is None else i_total
        return self.v_stack(i) * i * (1.0 - self.prm.p_bop_frac)

    @property
    def i_max(self):
        return self.prm.i_max_stack * self.prm.n_par

    @property
    def i_min(self):
        return self.prm.i_min_stack * self.prm.n_par

    def _bang_dong_bien(self):
        """Bảng tra (I, P(I)) chỉ trên nhánh đồng biến [i_min, i_peak], tránh lỗi np.interp khi đặt i_max > i_peak (~35,21 A)."""
        if not hasattr(self, "_tab"):
            ii = np.linspace(self.i_min, self.i_max, 600)
            pp = np.array([self.power(x) for x in ii])
            k_peak = int(np.argmax(pp))
            self._tab = (ii[:k_peak + 1], pp[:k_peak + 1])
        return self._tab

    @property
    def p_max(self):
        return float(self._bang_dong_bien()[1][-1])

    def current_for_power(self, p):
        """Dòng cần để cấp công suất thực p (bảng tra tính một lần trên nhánh đồng biến [i_min, i_peak])."""
        ii, pp = self._bang_dong_bien()
        return float(np.interp(np.clip(p, pp[0], pp[-1]), pp, ii))

    def step(self, i_req, dt):
        p = self.prm
        i_req = float(np.clip(i_req, self.i_min, self.i_max))
        dmax = p.didt_max * p.n_par * dt
        self.i_cmd += float(np.clip(i_req - self.i_cmd, -dmax, dmax))
        self.i += (self.i_cmd - self.i) * min(dt / p.tau, 1.0)
        self.m_h2 += p.n_cell * M_H2 * self.i / (2.0 * F) * dt
