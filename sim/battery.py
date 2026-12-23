"""Ắc quy Li-ion: mô hình động của Tremblay & Dessaint (2009) [TD], trường hợp Li-Ion (Sec. 2.3.2).

    xả  (i* >= 0): V = E0 - R i - K Q/(Q - it) (it + i*) + A exp(-B it)
    sạc (i* <  0): V = E0 - R i - K Q/(it + 0.1 Q) i* - K Q/(Q - it) it + A exp(-B it)

Dấu của 0.1 Q: bản in của [TD] (Eq. 4) ghi trừ, code dùng cộng. Dấu trừ làm điện trở phân cực vô hạn ở SOC 0,9 và âm khi
đầy hơn, trái với lời giải thích ngay trong [TD] mục 2.2.1 (điện trở tăng dần tới khi đầy, it = 0, và khi đó không vô hạn).
Tài liệu khối Battery của MathWorks (R2023b), nơi chính tác giả đưa mô hình này vào, ghi it + 0.1 Q. Kiểm với datasheet A123
(sạc 3 A tới 3,6 V trong 45 phút): dấu cộng cho SOC 0,98, dấu trừ chỉ 0,88 (tests/test_sac_ac_quy.py).

it = tích phân của i dt [Ah] (điện tích đã lấy ra), i > 0 = xả, i* = dòng qua bộ lọc bậc nhất
(hằng số thời gian khoảng 30 s, TD Sec. 3). Giới hạn mô hình theo TD Sec. 2.3.5:
0 <= V <= 2 E0 và 0 <= it <= Q.

Một khối ắc quy gồm n_s cell nối tiếp và n_p nhánh song song được xây dựng từ tham số cell
(E0, A tỉ lệ với n_s; R, K với n_s/n_p; Q với n_p; B với 1/n_p). Phép quy đổi này là một bước thiết kế
của nghiên cứu này, không thuộc TD.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class BatteryParams:
    E0: float      # V, điện áp không đổi của cell
    R: float       # ohm, điện trở trong của cell
    K: float       # V/Ah (hằng số phân cực) = ohm (điện trở phân cực)
    A: float       # V, biên độ vùng hàm mũ
    B: float       # 1/Ah, nghịch đảo hằng số thời gian vùng hàm mũ
    Q: float       # Ah, dung lượng cực đại của cell
    n_s: int = 1
    n_p: int = 1
    tau_filter: float = 30.0   # s, TD Sec. 3

    def pack(self):
        s, p = self.n_s, self.n_p
        return dict(E0=self.E0 * s, R=self.R * s / p, K=self.K * s / p, A=self.A * s,
                    B=self.B / p, Q=self.Q * p)


class Battery:
    """Trạng thái x = [it (Ah), i_star (A)]."""

    def __init__(self, prm: BatteryParams, soc0: float = 0.9):
        self.prm = prm
        self.c = prm.pack()
        self.it = (1.0 - soc0) * self.c["Q"]
        self.i_star = 0.0

    @property
    def soc(self):
        return 1.0 - self.it / self.c["Q"]

    def voltage(self, i, it=None, i_star=None):
        c = self.c
        it = self.it if it is None else it
        i_star = self.i_star if i_star is None else i_star
        Q = c["Q"]
        it_c = min(max(it, 0.0), 0.999 * Q)       # giữ Q/(Q - it) hữu hạn
        expz = c["A"] * np.exp(-c["B"] * it_c)
        if i_star >= 0.0:
            v = c["E0"] - c["R"] * i - c["K"] * Q / (Q - it_c) * (it_c + i_star) + expz
        else:
            v = c["E0"] - c["R"] * i - c["K"] * Q / (it_c + 0.1 * Q) * i_star - c["K"] * Q / (Q - it_c) * it_c + expz
        return float(np.clip(v, 0.0, 2.0 * c["E0"]))

    def current_for_power(self, p_term):
        """Dòng đầu cực cho công suất đầu cực p_term (W, > 0 là xả).
        Với trạng thái cố định, V(i) là hàm affine theo i: V = V0 - R i  ->  R i^2 - V0 i + p = 0."""
        R = self.c["R"]
        v0 = self.voltage(0.0)
        disc = v0 * v0 - 4.0 * R * p_term
        if disc < 0.0:
            return None                      # không cấp được công suất này ở trạng thái hiện tại
        return (v0 - np.sqrt(disc)) / (2.0 * R)

    def max_discharge_power(self):
        v0 = self.voltage(0.0)
        return v0 * v0 / (4.0 * self.c["R"])

    def step(self, i, dt):
        self.it += i * dt / 3600.0
        self.it = min(max(self.it, 0.0), self.c["Q"])
        a = dt / self.prm.tau_filter
        self.i_star += min(a, 1.0) * (i - self.i_star)
