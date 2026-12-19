"""Ý tưởng (lập quỹ đạo): lệnh tốc độ đổi dần với gia tốc giới hạn thay cho bước 25 → 30 m/s.

Vì sao: bước tốc độ làm ga bão hòa tốc độ (0,3 /s) và kéo công suất động cơ lên đột ngột. Một tham chiếu khả thi về
gia tốc để bộ điều khiển không phải đòi quá khả năng của ga và nguồn.
Đổi đúng một thứ: lệnh Va qua bộ giới hạn tốc độ thay đổi GIA_TOC. Chấm điểm vẫn so với lệnh gốc của nhiệm vụ.
"""
from ._chung import chay_voi, gioi_han_toc_do

GIA_TOC = 0.3        # m/s², SIÊU THAM SỐ [0,2; 0,5]
TEN = f"Lập quỹ đạo: lệnh tốc độ dốc {GIA_TOC:g} m/s²"
MO_TA = (f"Lệnh tốc độ khí tăng dần {GIA_TOC:g} m/s² (bước 5 m/s thành dốc khoảng {5 / GIA_TOC:.0f} s). Kỳ vọng: ít thời "
         "gian ga ở giới hạn tốc độ và ít cắt ga do nguồn; đổi lại RMS sai số tốc độ so với lệnh bậc tăng.")
NGUON = ("Ý tưởng của nhóm (nắn tham chiếu theo giới hạn, cùng hướng với lệnh dốc độ cao của PR #7). GIA_TOC là SIÊU THAM "
         "SỐ [0,2; 0,5] m/s², chưa có nguồn: 0,5 m/s² ứng với khoảng 300 W cho tăng tốc ở 30 m/s (m·V·a, 20,7 kg), "
         "cỡ phần ắc quy và siêu tụ bù được; 0,2 m/s² là đầu chậm.")
KY_VONG = {}


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, gioi_han_toc_do(lenh, dt, Va=GIA_TOC), Tend, dt, lenh_nhiem_vu=lenh)
