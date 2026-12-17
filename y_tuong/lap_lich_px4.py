"""Ý tưởng: lập lịch hệ số vòng chúc ngóc theo tốc độ kiểu PX4/ArduPilot, giữ ωn = 9.

Vì sao: bộ mốc tính kp, kd một lần ở 25 m/s. Áp suất động tăng theo V², nên ở 30 m/s vòng góc chúc ngóc "gắt" hơn
và dự trữ pha giảm (results/du_tru_on_dinh.md, ωn = 9, trễ 0,046 s: cố định 51°/6,8 dB ở 30 m/s; nhân (25/V)² như
PX4 cho 68°/10,0 dB). Đổi đúng một thứ: kp_θ, kd_θ nhân (V_trim/Va)² ở mỗi bước.
"""
from sim.autopilot import Autopilot

from ._chung import chay_voi

TEN = "Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9"
MO_TA = ("Nhân kp_θ, kd_θ của bộ mốc với (V_trim/Va)² theo tốc độ khí đo được. Kỳ vọng: ít dao động hơn ở 30 m/s "
         "(dự trữ pha 51° → 68° theo phân tích tuyến tính), các chỉ tiêu khác gần như không đổi.")
NGUON = ("scripts/du_tru_on_dinh.py, results/du_tru_on_dinh.md (cách chỉnh 'px4', theo bài 104, 105 về PX4/ArduPilot "
         "ghi trong docstring của script).")
KY_VONG = {}


class APLapLich(Autopilot):
    def __init__(self, P, trim, limits, wn_th=15.0):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.V_ref, self.kp0, self.kd0 = trim["aux"]["Va"], self.kp_th, self.kd_th

    def __call__(self, x, aux, cmd, dt):
        k = (self.V_ref / max(aux["Va"], 1.0)) ** 2
        self.kp_th, self.kd_th = self.kp0 * k, self.kd0 * k
        return super().__call__(x, aux, cmd, dt)


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, lenh, Tend, dt, autopilot=APLapLich)
