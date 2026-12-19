"""MẪU cho một ý tưởng mới. Chép file này thành y_tuong/<ten_ngan>.py (không bắt đầu bằng "_"), sửa các mục dưới.
File bắt đầu bằng "_" không được chạy.

Sau khi đẩy lên GitHub, Actions tự chạy ý tưởng với bộ mốc trên cùng các chuỗi gió và ghi
results/y_tuong/<ten_ngan>.md (+ .png). Chạy thử nhanh ở máy (3 seed, không ghi file):
    python scripts/so_sanh_y_tuong.py <ten_ngan> --nhanh
"""
from sim import kich_ban
from sim.model import HybridUAV

# Tên ngắn hiện trong bảng tổng hợp
TEN = "Mẫu: bộ mốc với ωn = 9 (giống hệt bộ mốc)"

# Ý tưởng là gì, vì sao kỳ vọng tốt hơn, đổi gì so với bộ mốc (chỉ đổi đúng một thứ để so sánh có nghĩa)
MO_TA = "Không đổi gì; dùng để kiểm tra khung so sánh cho kết quả 'chưa khác rõ'."

# Nguồn: bài trong docs/LITERATURE.md (số bài, phương trình) hoặc ghi "ý tưởng của nhóm" + lý do
NGUON = "—"

# (Tùy chọn) Kết quả kỳ vọng cho một số chỉ tiêu: {"tên chỉ tiêu": "tốt hơn" | "xấu hơn" | "chưa khác rõ"}.
# Khung so sánh báo lỗi (Actions đỏ) nếu kết quả khác kỳ vọng. Dùng cho đối chứng; ý tưởng mới thường để trống.
KY_VONG = {}


def chay(gio, lenh, Tend, dt):
    """gio: sim.gio.Gio (cùng chuỗi gió với bộ mốc). lenh: hàm lệnh t -> dict(h, Va, chi) của nhiệm vụ chuẩn.
    Trả về (log, thông tin) như sim.kich_ban.chay để tính được sim.kich_ban.chi_tieu.
    Ý tưởng chỉ đổi lệnh / quỹ đạo: gọi kich_ban.chay với lenh khác. Đổi bộ điều khiển hoặc EMS: viết vòng lặp
    riêng theo mẫu sim/kich_ban.chay (giữ đủ các khóa trong kich_ban.KEYS)."""
    return kich_ban.chay(HybridUAV(dt=dt, gioi_han_nguon=True), lenh=lenh, Tend=Tend, gio=gio, wn_th=9.0)
