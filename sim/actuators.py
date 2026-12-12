"""Cơ cấu chấp hành: servo cánh lái và ga.

Servo cánh lái (lựa chọn B1 trong docs/LUA_CHON.md): giới hạn tốc độ lệch + trễ thuần + giới hạn góc lệch.
  Nguồn: Simmons, Gresham, Woolsey, J. Aircraft 60(5) (2023) 1503-1521, doi:10.2514/1.C037260, Bảng 4: cánh liệng
  của eSPAARO (≈20 kg) đo khi bay: 178 ± 21 độ/s, trễ 0,046 s. Tác giả chọn dạng này vì servo điện cho đáp ứng
  hình thang (chạy ở tốc độ tối đa rồi dừng), không phải đáp ứng của hệ tuyến tính.
  Giá trị của cánh liệng được dùng cho cả ba cánh lái (giả thiết của nhóm: nguồn chỉ đo cánh liệng).
  Giới hạn góc lệch, tốc độ lệch và trễ là SIÊU THAM SỐ (khoảng trong config/aerosonde.toml [actuators]).
Ga (lựa chọn C2): 0 <= delta_t <= 1 (BM tr.55) và tốc độ thay đổi ga <= 0,3 /s (tham số PX4 FW_THR_SLEW_MAX trong cấu hình
  bộ lái các chuyến bay HWIL của bài 43, Phụ lục K, tr. in 226).
"""
from collections import deque
import numpy as np


class Surfaces:
    """Ba cánh lái (độ cao, liệng, hướng): lệnh -> giới hạn góc -> trễ thuần -> giới hạn tốc độ."""

    def __init__(self, delta_max, rate_max, delay, dt, d0=np.zeros(3)):
        self.dmax, self.rmax, self.dt = delta_max, rate_max, dt
        self.d = np.array(d0, dtype=float)
        n = max(int(round(delay / dt)), 0)
        self.buf = deque([self.d.copy() for _ in range(n)], maxlen=n) if n > 0 else None
        self.sat_pos = np.zeros(3, bool)
        self.sat_rate = np.zeros(3, bool)

    def step(self, cmd):
        cmd = np.asarray(cmd, dtype=float)
        self.sat_pos = np.abs(cmd) > self.dmax
        c = np.clip(cmd, -self.dmax, self.dmax)
        if self.buf is not None:                     # trễ thuần: dùng lệnh của n bước trước
            c_del = self.buf[0].copy()
            self.buf.append(c)
            c = c_del
        step_max = self.rmax * self.dt
        self.sat_rate = np.abs(c - self.d) > step_max
        self.d = self.d + np.clip(c - self.d, -step_max, step_max)
        return self.d.copy()


class Throttle:
    """Ga: giới hạn 0..1 và giới hạn tốc độ thay đổi."""

    def __init__(self, slew, lo, hi, dt, d0):
        self.slew, self.lo, self.hi, self.dt = slew, lo, hi, dt
        self.d = float(d0)
        self.sat_rate = False

    def step(self, cmd):
        c = float(np.clip(cmd, self.lo, self.hi))
        s = self.slew * self.dt
        self.sat_rate = abs(c - self.d) > s
        self.d += float(np.clip(c - self.d, -s, s))
        return self.d
