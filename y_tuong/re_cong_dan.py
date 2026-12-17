"""Ý tưởng (lập quỹ đạo): rẽ với tốc độ quay hướng giới hạn thay cho lệnh hướng bậc 90°.

Vì sao: lệnh bậc 90° làm vòng hướng đòi góc nghiêng tới giới hạn 45° ngay lập tức, cánh liệng bão hòa, mất độ cao khi
rẽ. Quay hướng đều χ̇ = g·tan(φ_ref)/V là quỹ đạo khả thi với góc nghiêng φ_ref < φ_max, chừa phần dư cho gió.
Đổi đúng một thứ: lệnh hướng qua bộ giới hạn tốc độ thay đổi χ̇_max. Đây là phiên bản không dùng AI của "bẻ lái từ
trước" ở Issue #1 mục 6 (ở đây chỉ làm trơn, không rẽ sớm).
"""
import numpy as np

from ._chung import chay_voi, gioi_han_toc_do

PHI_REF_DEG = 30.0                     # SIÊU THAM SỐ [20, 40] độ, 2/3 của φ_max = 45° (config/aerosonde.toml, F1)
V_RE = 30.0                            # m/s, tốc độ khi rẽ trong nhiệm vụ chuẩn (rẽ lúc 140 s, Va = 30 m/s)
CHI_DOT = 9.81 * np.tan(np.radians(PHI_REF_DEG)) / V_RE
TEN = f"Lập quỹ đạo: rẽ đều χ̇ ≤ {np.degrees(CHI_DOT):.1f} °/s (φ_ref {PHI_REF_DEG:g}°)"
MO_TA = (f"Lệnh hướng quay đều tối đa {np.degrees(CHI_DOT):.1f} °/s (rẽ phối hợp với góc nghiêng {PHI_REF_DEG:g}° ở "
         f"{V_RE:g} m/s), rẽ 90° mất khoảng {np.pi / 2 / CHI_DOT:.0f} s. Kỳ vọng: ít bão hòa cánh liệng, ít mất độ cao khi rẽ; "
         "đổi lại rẽ chậm hơn.")
NGUON = ("Rẽ phối hợp χ̇ = g tan φ / V: BM (Beard & McLain 2012) Ch. 5–6. φ_ref là SIÊU THAM SỐ [20, 40]°, chưa có nguồn: "
         "nhóm chọn 2/3 φ_max để chừa phần dư cho gió.")
KY_VONG = {}


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, gioi_han_toc_do(lenh, dt, chi=CHI_DOT), Tend, dt, lenh_nhiem_vu=lenh)
