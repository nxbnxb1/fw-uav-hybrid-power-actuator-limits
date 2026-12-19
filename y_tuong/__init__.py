"""Ý tưởng điều khiển / lập quỹ đạo / quản lý năng lượng, mỗi ý tưởng một file trong thư mục này (Issue #1 mục 4, 5).

scripts/so_sanh_y_tuong.py tự tìm mọi file y_tuong/*.py (trừ file bắt đầu bằng "_") và chạy từng ý tưởng với
bộ mốc trên CÙNG các chuỗi gió; GitHub Actions chạy việc này ở mỗi lần đẩy (docs/CI.md). Cách thêm ý tưởng:
y_tuong/README.md, mẫu ở y_tuong/_mau.py.

Bộ mốc (bo_moc): mô hình đầy đủ (sim.model.HybridUAV, gioi_han_nguon=True) + lái tự động BM Ch. 6 với ωn = 9 rad/s
+ bộ quản lý năng lượng tạm chia theo tần số, đúng như scripts/thu_gio.py. ωn = 9 chứ không phải 15 mặc định vì
ωn = 15 tự dao động ở 30 m/s do trễ servo (docs/THI_NGHIEM.md; scripts/du_tru_on_dinh.py).
"""
import importlib
import os
import pkgutil

from sim import kich_ban
from sim.model import HybridUAV

WN_BO_MOC = 9.0

# Lệnh của nhiệm vụ chuẩn dùng để so sánh: lệnh dốc khả thi nếu repo đã có (PR #7), không thì lệnh bậc.
LENH = getattr(kich_ban, "lenh_doc", None) or kich_ban.lenh_chuan
TEN_LENH = "lenh_doc (độ cao dốc khả thi)" if LENH is not kich_ban.lenh_chuan else "lenh_chuan (bậc)"


def bo_moc(gio, lenh=LENH, Tend=200.0, dt=0.01):
    """Bộ mốc: trả về (log, thông tin) như sim.kich_ban.chay."""
    return kich_ban.chay(HybridUAV(dt=dt, gioi_han_nguon=True), lenh=lenh, Tend=Tend, gio=gio, wn_th=WN_BO_MOC)


def danh_sach():
    """Tên module các ý tưởng (không gồm file bắt đầu bằng "_"), theo thứ tự chữ cái."""
    thu_muc = os.path.dirname(__file__)
    return sorted(m.name for m in pkgutil.iter_modules([thu_muc]) if not m.name.startswith("_"))


def nap(ten):
    """Nạp module ý tưởng và kiểm tra có đủ TEN, MO_TA, NGUON, chay."""
    m = importlib.import_module(f"y_tuong.{ten}")
    thieu = [k for k in ("TEN", "MO_TA", "NGUON", "chay") if not hasattr(m, k)]
    if thieu:
        raise AttributeError(f"y_tuong/{ten}.py thiếu {', '.join(thieu)} (xem y_tuong/_mau.py)")
    return m
