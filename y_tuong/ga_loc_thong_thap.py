"""Ý tưởng (điều khiển kênh ga): lọc thông thấp bậc một cho sai số tốc độ khí trước bộ PI ga.

Vì sao: trong gió Dryden vừa (bm_vua, mil_vua), ga của bộ mốc nằm ở giới hạn tốc độ (0,3 /s) khoảng 138/200 s.
Kết quả phân tích gió đo thật (docs/GIO_DO.md) cho thấy thời gian ga ở giới hạn tốc độ phụ thuộc gần như hoàn toàn
vào năng lượng gió ở dải tần 1–3 Hz (đối với máy bay bay 25–30 m/s): chỉ cần loại phần tần cao trên ~2,6 Hz của gió
Dryden, thời gian ga ở giới hạn tốc độ giảm mạnh mà RMS sai số tốc độ hầu như không đổi. Thay vì can thiệp vào lệnh
tham chiếu (lenh_toc_do_doc chỉ giảm < 1 s), ở đây đặt bộ lọc thông thấp bậc một ngay trước bộ PI ga để lọc nhiễu
gió tần cao 1–3 Hz khỏi sai số tốc độ.

Đổi đúng một thứ so với bộ mốc: trước khi đưa sai số tốc độ `cmd["Va"] - aux["Va"]` vào bộ PI ga `self.V`, cho qua
bộ lọc thông thấp bậc một với hằng số thời gian `TAU_LOC_VA = 0,6 s` (tần số cắt `f_c = 1 / (2π·τ) ≈ 0,27 Hz`).
"""
import numpy as np

from sim.autopilot import Autopilot, PI

from ._chung import chay_voi

# SIÊU THAM SỐ [0.2, 1.5] s — hằng số thời gian lọc thông thấp bậc một cho sai số tốc độ trước bộ PI ga.
# Lý do vật lý / kỹ thuật: docs/GIO_DO.md phát hiện thời gian ga ở giới hạn tốc độ (0,3 /s) bị chi phối bởi nhiễu
# gió ở dải 1–3 Hz (khung máy bay). Với τ = 0,6 s, tần số cắt f_c = 1/(2π·τ) ≈ 0,27 Hz (suy giảm ~12 dB ở 1 Hz và
# ~21 dB ở 3 Hz), đủ thấp hơn dải 1–3 Hz nhưng vẫn nhanh hơn đáng kể động lực học tốc độ dọc của UAV và điểm không
# của bộ PI ga (ki/kp = 0,02/0,05 = 0,4 rad/s ≈ 0,064 Hz). Khoảng [0,2; 1,5] s ứng với f_c ≈ [0,80; 0,11] Hz:
# dưới 0,2 s lọc yếu ở 1 Hz, trên 1,5 s làm trễ pha lớn cho vòng tốc độ.
TAU_LOC_VA = 0.6                                # s, SIÊU THAM SỐ [0.2, 1.5] s
FC_LOC_VA = 1.0 / (2.0 * np.pi * TAU_LOC_VA)   # Hz, ≈ 0,27 Hz

TEN = f"Lọc thông thấp kênh ga (τ = {TAU_LOC_VA:g} s, f_c ≈ {FC_LOC_VA:.2f} Hz)"
MO_TA = (f"Cho sai số tốc độ (cmd['Va'] − aux['Va']) qua bộ lọc thông thấp bậc một hằng số thời gian "
         f"τ = {TAU_LOC_VA:g} s (f_c ≈ {FC_LOC_VA:.2f} Hz) trước khi vào bộ PI ga self.V; giữ nguyên mọi vòng khác "
         "và hệ số của bộ mốc. Kỳ vọng: loại nhiễu gió tần cao 1–3 Hz để giảm mạnh thời gian ga ở giới hạn tốc độ "
         "mà không mất bám tốc độ. Đánh đổi ghi nhận khi thử nhanh (6 cặp gió bm_vua/mil_vua × 3 seed): giảm mạnh "
         "thời gian ga ở giới hạn tốc độ (trung vị 137 → 30,9 s, 6/6 cặp) và dao động công suất động cơ đoạn ổn định "
         "(−75,5 W, 6/6 cặp), nhưng trễ pha của bộ lọc làm tăng nhẹ RMS sai số tốc độ (+0,041 m/s), RMS sai số độ cao "
         "(+0,275 m), thời gian ga bị cắt do nguồn (+6,2 s) và giảm nhẹ SOC cuối (−0,002).")
NGUON = ("Ý tưởng của nhóm (mục 3 'Ý tưởng tiếp theo' trong docs/Y_TUONG.md), dựa trên phát hiện ở docs/GIO_DO.md "
         "rằng thời gian ga ở giới hạn tốc độ (0,3 /s) phụ thuộc chủ yếu vào năng lượng gió 1–3 Hz. "
         "TAU_LOC_VA = 0,6 s là SIÊU THAM SỐ [0.2, 1.5] s (f_c ≈ 0,27 Hz, nằm dưới dải nhiễu 1–3 Hz và trên băng "
         "thông vòng PI tốc độ ~0,064 Hz).")
KY_VONG = {}


class _PILocThongThap(PI):
    """Bộ PI có thêm lọc thông thấp bậc một rời rạc chính xác (bất biến bước) ở đầu vào sai số."""

    def __init__(self, kp, ki, lo, hi, tau=TAU_LOC_VA):
        super().__init__(kp, ki, lo, hi)
        self.tau = float(tau)
        self.e_loc = 0.0

    def __call__(self, e, dt, ff=0.0):
        if self.tau > 0.0:
            a = float(np.exp(-dt / self.tau))
            self.e_loc = a * self.e_loc + (1.0 - a) * float(e)
        else:
            self.e_loc = float(e)
        return super().__call__(self.e_loc, dt, ff=ff)


class APGaLocThongThap(Autopilot):
    """Bộ lái tự động mốc nhưng đầu vào sai số tốc độ của bộ PI ga đi qua lọc thông thấp bậc một."""

    def __init__(self, P, trim, limits, wn_th=15.0, tau_loc=TAU_LOC_VA):
        super().__init__(P, trim, limits, wn_th=wn_th)
        self.tau_loc = float(tau_loc)
        self.V = _PILocThongThap(self.V.kp, self.V.ki, self.V.lo, self.V.hi, tau=self.tau_loc)


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, lenh, Tend, dt, autopilot=APGaLocThongThap)
