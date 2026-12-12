"""Các stack pin nhiên liệu PEM: Spectronik FLY-150 (stack được bay trong bài 1, 43, 45), n_par stack, mỗi stack
có bộ biến đổi DC/DC một chiều riêng.

Đặc tính phân cực tĩnh, bài 43 Eq. 4.1 và Bảng 4.2 (khớp với các bước dòng không đổi 1-15 A, R^2 = 0.9942):
    V = V0 - B ln(I) - R I - m exp(n I),  V0 21.15 V, B 0.4704 V, R 0.3499 ohm, m -0.0475 V, n 0.0008469 1/A
    hợp lệ trong 1-15 A mỗi stack (định mức 150 W tại 10 A / 15 V; đo được khoảng 220 W tại 15 A).
Tại sao không dùng Amphlett et al. (bài 39-41)? Các phép khớp của họ dành cho stack Ballard có nén áp (3 atm, 35 psig,
p_O2 0.6-3.1 atm); stack của UAV hút khí trời ở gần 1 atm, nằm ngoài dải đã khớp, và không có hệ số Amphlett
nào cho chúng. Vì vậy dùng đường cong đo được của FLY-150 (quyết định được ghi lại trong docs/MODEL.md).

Động học của dòng stack (yêu cầu từ bộ quản lý năng lượng (EMS) được định dạng bởi):
  (1) giới hạn I_min..I_max mỗi stack: I_min = 1 A (đầu dưới của dải khớp, bài 43), I_max = 10 A định mức (THIẾT KẾ:
      bài 43 cho thấy có thể đạt tới 15 A; dòng định mức được giữ làm giới hạn thông thường);
  (2) giới hạn tốc độ tăng dòng |dI/dt| <= didt_max mỗi stack: cần thiết để tránh thiếu chất phản ứng (bài 12, 44);
      giá trị quy đổi từ 4 A/s cho một PEMFC 0.5 kW, 12.5 V (~40 A) được trích trong bài 44, tức 0.1 x dòng định mức
      mỗi giây -> 1 A/s cho stack 10 A (quy đổi THIẾT KẾ);
  (3) trễ bậc nhất tau = 1 s: thang thời gian vận chuyển khí 0.1-1 s (bài 12). Bài 43 đo được đáp ứng điện áp
      FC/ắc quy < 0.2 s, nên giá trị này là thận trọng.
Không mô hình hóa: quá độ nhiệt (bài 41: ODE nhiệt tập trung, hằng số thời gian hàng chục phút; nó làm dịch
đường cong một cách chậm) và nạp lớp điện kép (ms).
Hydro: m_dot = N_cell M_H2 I_total / (2F) (Faraday).
"""
from dataclasses import dataclass
import numpy as np

F = 96485.0          # C/mol
M_H2 = 2.016e-3      # kg/mol


@dataclass
class FuelCellParams:
    V0: float = 21.15            # V, bài 43 Bảng 4.2
    B: float = 0.4704            # V, bài 43 Bảng 4.2
    R: float = 0.3499            # ohm, bài 43 Bảng 4.2
    m: float = -0.0475           # V, bài 43 Bảng 4.2
    n: float = 0.0008469         # 1/A, bài 43 Bảng 4.2
    n_cell: int = 25             # bài 43 tr.74
    n_par: int = 4               # THIẾT KẾ
    i_min_stack: float = 1.0     # A, dải khớp bài 43
    i_max_stack: float = 10.0    # A, định mức (bài 43 Bảng 4.1)
    didt_max: float = 1.0        # A/s mỗi stack, quy đổi từ bài 44 (xem ở trên)
    tau: float = 1.0             # s, bài 12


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
        i = self.i if i_total is None else i_total
        return self.v_stack(i) * i

    @property
    def i_max(self):
        return self.prm.i_max_stack * self.prm.n_par

    @property
    def i_min(self):
        return self.prm.i_min_stack * self.prm.n_par

    @property
    def p_max(self):
        return self.power(self.i_max)

    def current_for_power(self, p):
        ii = np.linspace(self.i_min, self.i_max, 600)
        pp = np.array([self.power(x) for x in ii])
        return float(np.interp(np.clip(p, pp[0], pp[-1]), pp, ii))

    def step(self, i_req, dt):
        p = self.prm
        i_req = float(np.clip(i_req, self.i_min, self.i_max))
        dmax = p.didt_max * p.n_par * dt
        self.i_cmd += float(np.clip(i_req - self.i_cmd, -dmax, dmax))
        self.i += (self.i_cmd - self.i) * min(dt / p.tau, 1.0)
        self.m_h2 += p.n_cell * M_H2 * self.i / (2.0 * F) * dt
