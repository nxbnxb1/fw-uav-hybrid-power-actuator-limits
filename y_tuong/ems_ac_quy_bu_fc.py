"""Ý tưởng: ắc quy bù ngay phần công suất mà pin nhiên liệu (FC) không cấp được, thay vì để siêu tụ (SC) gánh tới cạn.

Vì sao: EMS tạm chia theo tần số (sim/powertrain.FrequencySplitEMS) cho ắc quy phần (thông thấp nhanh − thông thấp
chậm) của tải. Khi leo lâu, tải vượt công suất FC đang cấp nhưng hai bộ lọc tiến lại gần nhau nên lệnh ắc quy về gần 0;
phần thiếu dồn sang SC, SC xuống tới giới hạn thì ga bị cắt (nhiệm vụ chuẩn: ga bị nguồn cắt khoảng 37 s khi leo,
docs/THI_NGHIEM.md). Ắc quy A123 cho xả tới 30C (sim/powertrain.py), dư sức bù.
Đổi đúng một thứ: lệnh ắc quy không nhỏ hơn phần tải (thông thấp nhanh) vượt công suất FC hiện tại.
"""
from sim.powertrain import FrequencySplitEMS

from ._chung import chay_voi

TEN = "EMS: ắc quy bù phần pin nhiên liệu không cấp được"
MO_TA = ("Giữ nguyên EMS chia theo tần số, thêm một điều: lệnh công suất ắc quy ≥ max(0, P_tải lọc nhanh / η − P_FC hiện "
         "tại). Kỳ vọng: giảm thời gian ga bị nguồn cắt khi leo; đổi lại SOC cuối thấp hơn.")
NGUON = ("Ý tưởng của nhóm. Căn cứ: cơ chế cắt ga trong sim/powertrain.py; giới hạn xả 30C của A123 (sim/powertrain.py, "
         "datasheet ANR26650M1A). Liên quan phương án EMS trong PR #7 (docs/PHUONG_AN_EMS.md).")
KY_VONG = {}


class EMSBuFC(FrequencySplitEMS):
    def update(self, p_load, dt):
        i_fc_req, p_b_cmd = super().update(p_load, dt)
        e = self.pt.prm.eta_conv
        can = (self.lp_b - e * self.pt.fc.power()) / e     # công suất đầu cực ắc quy để bù phần FC thiếu (phía bus)
        return i_fc_req, max(p_b_cmd, can)


def chay(gio, lenh, Tend, dt):
    return chay_voi(gio, lenh, Tend, dt, ems=EMSBuFC)
