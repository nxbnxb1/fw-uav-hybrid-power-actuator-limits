"""Ý tưởng (lập quỹ đạo theo nguồn): giới hạn tốc độ leo tham chiếu theo công suất khả dụng của hệ nguồn.

Vì sao (docs/Y_TUONG.md mục "Ý tưởng tiếp theo"):
- Với EMS chia tần số tạm thời của bộ mốc, khi leo dài với lệnh dốc 1,5 m/s, siêu tụ tụt dần xuống đáy v_min = 25 V;
  khi công suất bus khả dụng (P_avail = η P_fc + η P_b_cmd + η P_sc_hi) không còn đủ công suất leo, mô hình cắt ga
  (khoảng 18 s không gió, ~29 s gió vừa).
- Đổi đúng một thứ: giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS tạm của bộ mốc, chỉ điều biến tốc độ leo của lệnh
  độ cao h_ref theo công suất khả dụng phía bus của hệ nguồn (và mức dự trữ điện áp SC), sao cho lệnh leo tự giảm tốc
  trước khi nguồn chạm trần cắt ga.
- Chấm sai số độ cao/tốc độ theo lệnh GỐC của nhiệm vụ (danh_gia_theo_nhiem_vu) để so sánh công bằng.
"""
import numpy as np

from sim import kich_ban
from sim.autopilot import Autopilot
from sim.model import HybridUAV
from sim.powertrain import FrequencySplitEMS

from ._chung import danh_gia_theo_nhiem_vu

# SIÊU THAM SỐ thiết kế (không lấy từ nguồn đã đọc; lý do vật lý ghi rõ):
ETA_PROP_EST = 0.65       # SIÊU THAM SỐ [0,50; 0,80]: hiệu suất quy đổi từ công suất điện bus sang thế năng leo m*g*h_dot
P_DU_PHONG_BUS = 40.0     # W, SIÊU THAM SỐ [0; 120] W: biên lùi công suất trên bus chừa cho nhiễu gió trước khi chạm trần
H_DOT_MIN = 0.20          # m/s, SIÊU THAM SỐ [0,1; 0,5] m/s: tốc độ leo tối thiểu để vẫn tiến về độ cao đích
H_DOT_MAX = 1.50          # m/s, bằng TOC_DO_LEO của sim/kich_ban.py (một nửa khả năng leo cực đại 3,0 m/s)
V_SC_GIAM_TOC = 32.0      # V, SIÊU THAM SỐ [28; 38] V: dưới mức này bắt đầu co dần tốc độ leo để tránh SC chạm đáy 25 V

TEN = "Lập quỹ đạo: giới hạn tốc độ leo theo công suất nguồn khả dụng"
MO_TA = ("Giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS chia tần số mốc, chỉ điều biến tốc độ leo của lệnh độ cao "
         "theo công suất bus khả dụng (P_avail − P_trim − biên lùi) và mức điện áp siêu tụ (bắt đầu co dưới 32 V). "
         "Kỳ vọng: giảm mạnh thời gian ga bị nguồn cắt khi leo; đổi lại leo chậm hơn và RMS độ cao tăng nhẹ theo lệnh gốc.")
NGUON = ("Ý tưởng của nhóm (docs/Y_TUONG.md mục 'Ý tưởng tiếp theo'). Căn cứ vật lý: cân bằng năng lượng leo "
         "P_leo ≈ m·g·ḣ / η_prop và cơ chế cắt ga theo P_avail trong sim/model.py + sim/powertrain.py; "
         "ETA_PROP_EST, P_DU_PHONG_BUS, V_SC_GIAM_TOC là SIÊU THAM SỐ.")
KY_VONG = {}


def chay(gio, lenh, Tend, dt):
    """Vòng lặp chuẩn theo mẫu sim/kich_ban.chay (giữ đủ 38 khóa kich_ban.KEYS) kèm nắn lệnh độ cao theo nguồn."""
    m = HybridUAV(dt=dt, gioi_han_nguon=True)
    t0 = m.reset(Va=25.0, h=100.0)
    P = m.P
    ap = Autopilot(P, t0, dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"])),
                   wn_th=9.0)
    ems = FrequencySplitEMS(m.pt)
    nb = m.H["battery"]
    N = int(round(Tend / dt))
    L = {k: np.full(N, np.nan) for k in kich_ban.KEYS}

    # Công suất bay bằng ở 25 m/s trên bus (từ chính trạng thái trim)
    p_level_bus = m.p_load_now()
    mg = P["mass"] * P["g"]
    h_ref = lenh(0.0)["h"]
    t_hong = None
    k_last = 0

    for k in range(N):
        k_last = k
        t = k * dt
        c_goc = dict(lenh(t))
        i_fc_req, p_b_cmd = ems.update(m.p_load_now(), dt)

        # Tính công suất khả dụng phía bus ở bước hiện tại và tốc độ leo khả thi tương ứng
        p_avail, _ = m.pt.bus_power_available(dt, p_b_cmd)
        p_du = max(0.0, p_avail - p_level_bus - P_DU_PHONG_BUS)
        h_dot_pwr = ETA_PROP_EST * p_du / mg

        # Hệ số co trơn theo mức điện áp siêu tụ (1 khi v_sc >= V_SC_GIAM_TOC, về 0 khi chạm v_min)
        sc = m.sc
        he_so_sc = float(np.clip((sc.v - sc.v_min) / max(V_SC_GIAM_TOC - sc.v_min, 1e-6), 0.0, 1.0))
        h_dot_cap = float(np.clip(min(h_dot_pwr, H_DOT_MAX * max(he_so_sc, 0.25)), H_DOT_MIN, H_DOT_MAX))

        eh = c_goc["h"] - h_ref
        if eh > 0.0:
            h_ref += min(eh, h_dot_cap * dt)
        else:
            h_ref += max(eh, -H_DOT_MAX * dt)

        c = dict(c_goc, h=h_ref)
        u_cmd, _ = ap(m.x, m.aux, c, dt)
        w, g = gio(t) if gio is not None else (np.zeros(3), np.zeros(3))
        try:
            o = m.step(u_cmd, i_fc_req, p_b_cmd, w, g)
        except RuntimeError:
            t_hong = t
            break
        x = o["x"]
        row = dict(
            t=t, h=-x[2], h_c=c["h"], Va=o["Va"], Va_c=c["Va"], chi=x[8], phi=x[6], theta=x[7], q=x[10],
            de=o["delta"][0], da=o["delta"][1], de_cmd=u_cmd[0], dt_cmd=u_cmd[3], dt_app=o["delta"][3],
            P_mot=o["P_motor"], P_fc=o["p_fc"], P_b=o["p_b"], P_sc=o["p_sc"], i_fc=o["i_fc"], soc=o["soc"],
            v_sc=o["v_sc"], sat_e=o["sat_pos"][0], sat_a=o["sat_pos"][1], rate_e=o["sat_rate"][0],
            rate_a=o["sat_rate"][1], rate_t=o["sat_rate_throttle"], alpha=o["alpha"], short=o["short"],
            pwr_lim=o["power_limited"], i_m=m.aux["i_m"], Omega=m.aux["Omega"], i_b=o["i_b"],
            i_b_cell=o["i_b"] / nb["n_p"], v_b_cell=m.bat.voltage(o["i_b"]) / nb["n_s"], i_sc=o["i_sc"],
            v_fc=m.fc.v_stack(m.fc.i), m_h2=o["m_h2"], dong_lim=o.get("current_limited", False),
        )
        for kk, v in row.items():
            L[kk][k] = v

    n = k_last if t_hong is not None else N
    L = {kk: v[:n] for kk, v in L.items()}
    danh_gia_theo_nhiem_vu(L, lenh)
    return L, dict(t_hong=t_hong, m_h2_g=m.fc.m_h2 * 1e3, C=m.constraints(), P=P)
