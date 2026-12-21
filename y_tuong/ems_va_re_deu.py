"""Ý tưởng (kết hợp): ghép hai cải tiến hiệu quả ở Vòng 1 — EMS ắc quy bù FC và lập quỹ đạo rẽ đều.

Vì sao:
- `y_tuong.ems_ac_quy_bu_fc` (`EMSBuFC`) cho ắc quy bù ngay phần tải (lọc nhanh) mà pin nhiên liệu không cấp
  kịp thay vì để siêu tụ gánh tới cạn, triệt tiêu thời gian ga bị cắt do nguồn khi leo và giảm thời gian ga
  ở giới hạn tốc độ (Vòng 1: ga bị cắt do nguồn giảm về 0 s ở mọi cặp).
- `y_tuong.re_cong_dan` (`gioi_han_toc_do(..., chi=CHI_DOT)`) thay lệnh hướng bậc 90° bằng lệnh quay hướng
  đều χ̇ ≤ g·tan(φ_ref)/V (với φ_ref = 30° là SIÊU THAM SỐ [20, 40]°, bằng 2/3 giới hạn φ_max = 45° trong
  config/aerosonde.toml để chừa phần dư cho gió), triệt tiêu bão hòa góc và tốc độ cánh liệng khi rẽ.

Mục tiêu của phép thử ghép này (docs/Y_TUONG.md mục "Ý tưởng tiếp theo"; docs/bao_cao/2026-12-19.md mục 3):
kiểm tra tác động cộng dồn xem hai cải tiến trên hai kênh khác nhau (nguồn–dọc khi leo và ngang–hướng khi rẽ)
có giữ nguyên hiệu quả khi chạy cùng lúc mà không gây tương tác xấu hay vi phạm giới hạn datasheet hay không.
Chấm điểm vẫn dùng `lenh_nhiem_vu=lenh` để so sánh công bằng trên cùng nhiệm vụ gốc với bộ mốc.
"""
import numpy as np

from ._chung import chay_voi, gioi_han_toc_do
from .ems_ac_quy_bu_fc import EMSBuFC
from .re_cong_dan import CHI_DOT, PHI_REF_DEG, V_RE

TEN = f"Kết hợp: EMS ắc quy bù FC + rẽ đều χ̇ ≤ {np.degrees(CHI_DOT):.1f} °/s (φ_ref {PHI_REF_DEG:g}°)"
MO_TA = (
    "Kết hợp đồng thời hai cải tiến Vòng 1: (1) EMSBuFC để lệnh công suất ắc quy ≥ max(0, P_tải lọc nhanh / η "
    "− P_FC hiện tại), và (2) nắn lệnh hướng quay đều tối đa "
    f"{np.degrees(CHI_DOT):.1f} °/s (rẽ phối hợp φ_ref = {PHI_REF_DEG:g}° ở {V_RE:g} m/s, rẽ 90° khoảng "
    f"{np.pi / 2 / CHI_DOT:.0f} s), chấm sai số theo lệnh gốc của nhiệm vụ. "
    "Kỳ vọng cộng dồn: vừa triệt tiêu cắt ga do nguồn khi leo vừa triệt tiêu bão hòa góc/tốc độ cánh liệng khi "
    "rẽ; đổi lại SOC cuối thấp hơn một chút (như ems_ac_quy_bu_fc)."
)
NGUON = (
    "Ý tưởng của nhóm (kết hợp hai ý tưởng hiệu quả Vòng 1 theo docs/Y_TUONG.md và docs/bao_cao/2026-12-19.md): "
    "(1) y_tuong/ems_ac_quy_bu_fc.py (cơ chế cắt ga sim/powertrain.py; giới hạn xả 30,4C / 70 A của A123 "
    "ANR26650M1A trong sim/powertrain.py; liên quan docs/PHUONG_AN_EMS.md); "
    "(2) y_tuong/re_cong_dan.py (rẽ phối hợp χ̇ = g tan φ / V trong BM — Beard & McLain 2012 Ch. 5–6; "
    "φ_ref = 30° là SIÊU THAM SỐ [20, 40]°, chọn 2/3 của φ_max = 45° trong config/aerosonde.toml, lựa chọn F1, "
    "để chừa phần dư cho gió)."
)
KY_VONG = {}


def chay(gio, lenh, Tend, dt):
    """Chạy mô phỏng kết hợp EMSBuFC và rẽ đều, giữ đúng giao diện sim.kich_ban.chay và chấm theo lệnh gốc."""
    return chay_voi(
        gio,
        gioi_han_toc_do(lenh, dt, chi=CHI_DOT),
        Tend,
        dt,
        ems=EMSBuFC,
        lenh_nhiem_vu=lenh,
    )
