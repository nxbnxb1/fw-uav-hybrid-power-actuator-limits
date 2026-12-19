"""Công cụ dùng chung cho các file ý tưởng (không phải ý tưởng, không được chạy như ý tưởng vì bắt đầu bằng "_").

- chay_voi: chạy đúng vòng lặp sim.kich_ban.chay (cùng log, cùng chỉ tiêu, cùng kiểm giới hạn) nhưng thay bộ lái tự động
  và/hoặc bộ quản lý năng lượng bằng lớp của ý tưởng. Cách làm: tạm thay tên Autopilot / FrequencySplitEMS trong module
  sim.kich_ban trong lúc gọi chay, rồi trả lại (mỗi lần chạy nằm trong một tiến trình riêng nên không ảnh hưởng nhau).
- gioi_han_toc_do: nắn lệnh (lập quỹ đạo tham chiếu) bằng bộ giới hạn tốc độ thay đổi của một khóa lệnh.
- danh_gia_theo_nhiem_vu: sau khi chạy với lệnh đã nắn, ghi lại lệnh GỐC của nhiệm vụ vào log để chỉ tiêu sai số so với
  cùng một nhiệm vụ như bộ mốc (so sánh công bằng: ý tưởng phải hoàn thành cùng nhiệm vụ, không được tự đổi đề).
"""
from contextlib import contextmanager

import numpy as np

from sim import kich_ban
from sim.model import HybridUAV


@contextmanager
def _thay_the(autopilot=None, ems=None):
    cu = (kich_ban.Autopilot, kich_ban.FrequencySplitEMS)
    if autopilot is not None:
        kich_ban.Autopilot = autopilot
    if ems is not None:
        kich_ban.FrequencySplitEMS = ems
    try:
        yield
    finally:
        kich_ban.Autopilot, kich_ban.FrequencySplitEMS = cu


def chay_voi(gio, lenh, Tend, dt, autopilot=None, ems=None, wn_th=9.0, lenh_nhiem_vu=None):
    """Như y_tuong.bo_moc nhưng thay lớp bộ lái tự động / EMS. lenh_nhiem_vu: lệnh gốc để chấm điểm khi lenh đã nắn."""
    with _thay_the(autopilot, ems):
        L, info = kich_ban.chay(HybridUAV(dt=dt, gioi_han_nguon=True), lenh=lenh, Tend=Tend, gio=gio, wn_th=wn_th)
    if lenh_nhiem_vu is not None:
        danh_gia_theo_nhiem_vu(L, lenh_nhiem_vu)
    return L, info


def danh_gia_theo_nhiem_vu(L, lenh):
    """Ghi lệnh gốc của nhiệm vụ (h, Va) vào L["h_c"], L["Va_c"]; lệnh đã nắn giữ ở L["h_nan"], L["Va_nan"]."""
    goc = [lenh(t) for t in L["t"]]
    L["h_nan"], L["Va_nan"] = L["h_c"].copy(), L["Va_c"].copy()
    L["h_c"] = np.array([c["h"] for c in goc])
    L["Va_c"] = np.array([c["Va"] for c in goc])


def gioi_han_toc_do(lenh, dt, **toc_do):
    """Lệnh mới: các khóa trong toc_do (ví dụ Va=0.3, chi=0.19) thay đổi không nhanh hơn toc_do[khóa] (đơn vị/s); khóa
    "chi" xét theo góc (đi đường ngắn). Có trạng thái: kich_ban.chay gọi lệnh lần lượt t = 0, dt, 2dt, ...; t = 0 thì khởi
    động lại."""
    tt = {}

    def f(t):
        c = dict(lenh(t))
        if t <= 0.0 or not tt:
            tt.clear()
            tt.update({k: c[k] for k in toc_do})
            return c
        for k, r in toc_do.items():
            e = c[k] - tt[k]
            if k == "chi":
                e = np.arctan2(np.sin(e), np.cos(e))
            tt[k] += float(np.clip(e, -r * dt, r * dt))
            c[k] = tt[k]
        return c
    return f
