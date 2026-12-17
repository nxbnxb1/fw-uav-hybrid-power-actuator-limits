"""ĐỐI CHỨNG DƯƠNG, không phải ý tưởng mới: bộ mốc cũ ωn = 15 rad/s.

Mục đích: kiểm tra khung so sánh (scripts/so_sanh_y_tuong.py) phát hiện được một biến thể đã biết là xấu hơn.
Với trễ servo 0,046 s, vòng góc chúc ngóc ωn = 15 thiếu dự trữ pha ở 30 m/s và tự dao động
(docs/THI_NGHIEM.md; results/du_tru_on_dinh.md), nên đoạn bay ổn định 110–140 s (30 m/s) phải dao động mạnh hơn
bộ mốc ωn = 9. Nếu khung không báo được điều này thì khung có lỗi: Actions báo đỏ (KY_VONG).
"""
from sim import kich_ban
from sim.model import HybridUAV

TEN = "Đối chứng dương: bộ mốc cũ ωn = 15"
MO_TA = ("Chỉ đổi ωn vòng góc chúc ngóc từ 9 về 15 rad/s (giá trị cũ). Biết trước là xấu hơn: tự dao động ở "
         "30 m/s do trễ servo. Dùng để kiểm tra khung so sánh, không phải ý tưởng để báo cáo.")
NGUON = "docs/THI_NGHIEM.md (dự trữ ổn định của bộ mốc có trễ servo), scripts/du_tru_on_dinh.py"
KY_VONG = {
    "dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)": "xấu hơn",
    "thời gian ở giới hạn tốc độ cánh lái độ cao (s)": "xấu hơn",
}


def chay(gio, lenh, Tend, dt):
    return kich_ban.chay(HybridUAV(dt=dt, gioi_han_nguon=True), lenh=lenh, Tend=Tend, gio=gio, wn_th=15.0)
