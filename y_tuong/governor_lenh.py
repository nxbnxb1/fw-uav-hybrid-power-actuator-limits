"""Ý tưởng (K4 — bài 102): Reference Governor lọc lệnh tham chiếu thích nghi theo biên độ cánh lái và nguồn.

Vì sao (docs/PHUONG_AN_DIEU_KHIEN.md Quyết định 2, nhánh đối chứng K4):
- Nhánh K4 giữ nguyên bộ lái mốc BM Ch. 6 (ωn = 9) và EMS mốc, chỉ đặt thêm một tầng Reference Governor nhẹ
  trước bộ lái để lọc lệnh tham chiếu v = (h_g, Va_g, chi_g) về phía lệnh gốc r = (h_c, Va_c, chi_c):
      v_{k+1} = v_k + kappa * (r_k - v_k)
  trong đó hệ số bước kappa ∈ [0, 1] tự động co nhỏ khi cánh lái tiến gần biên lùi (|δ_e| hoặc |δ_a| > BIEN_LUI * δ_max)
  hoặc công suất tải tiến sát công suất bus khả dụng (P_load / P_avail > NGUONG_NGUON).
- So với bộ mốc trên cùng chuỗi gió và chấm điểm theo lệnh GỐC (danh_gia_theo_nhiem_vu) để không tự đổi đề.
"""
import numpy as np

from sim import kich_ban
from sim.autopilot import Autopilot
from sim.model import HybridUAV
from sim.powertrain import FrequencySplitEMS

from ._chung import danh_gia_theo_nhiem_vu

# SIÊU THAM SỐ thiết kế (bài 102 chọn biên lùi từ 1 %; docs/PHUONG_AN_DIEU_KHIEN.md đề xuất quét biên lùi 0–30 %):
BIEN_LUI_CANH = 0.75    # SIÊU THAM SỐ [0,60; 0,90]: tỉ lệ |δ|/δ_max bắt đầu co bước lệnh (tương ứng biên lùi 25 %)
NGUONG_NGUON = 0.85     # SIÊU THAM SỐ [0,75; 0,95]: tỉ lệ P_load/P_avail bắt đầu co bước lệnh độ cao/tốc độ
TAU_CO_BAN_H = 1.5      # s, SIÊU THAM SỐ [0,5; 4,0] s: hằng số thời gian bám lệnh độ cao khi còn dư biên
TAU_CO_BAN_V = 1.5      # s, SIÊU THAM SỐ [0,5; 4,0] s: hằng số thời gian bám lệnh tốc độ khi còn dư biên
TAU_CO_BAN_CHI = 1.0    # s, SIÊU THAM SỐ [0,5; 3,0] s: hằng số thời gian bám lệnh hướng khi còn dư biên
CHI_DOT_MAX = np.radians(15.0)  # rad/s, SIÊU THAM SỐ [10; 22] độ/s: chặn trên tốc độ quay lệnh hướng

TEN = "Reference Governor (K4, bài 102): lọc lệnh thích nghi theo biên cánh lái & nguồn"
MO_TA = ("Giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS mốc; thêm tầng Reference Governor (K4) lọc lệnh (h, Va, χ) "
         "với hệ số bước κ tự co nhỏ khi |δ_e|, |δ_a| vượt 75 % giới hạn góc hoặc tải vượt 85 % công suất nguồn khả dụng. "
         "Chấm sai số theo lệnh gốc của nhiệm vụ.")
NGUON = ("Nhánh đối chứng K4 trong docs/PHUONG_AN_DIEU_KHIEN.md mục 2 (bài [102], [73], [75], [83]: reference governor "
         "gắn trước bộ lái sẵn có). Các tham số BIEN_LUI_CANH, NGUONG_NGUON, TAU_CO_BAN_* là SIÊU THAM SỐ.")
KY_VONG = {}


def chay(gio, lenh, Tend, dt):
    """Vòng lặp chuẩn theo mẫu sim/kich_ban.chay (giữ đủ 38 khóa kich_ban.KEYS) kèm Reference Governor."""
    m = HybridUAV(dt=dt, gioi_han_nguon=True)
    t0 = m.reset(Va=25.0, h=100.0)
    P = m.P
    ap = Autopilot(P, t0, dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"])),
                   wn_th=9.0)
    ems = FrequencySplitEMS(m.pt)
    nb = m.H["battery"]
    dmax = np.radians(P["delta_max_deg"])
    N = int(round(Tend / dt))
    L = {k: np.full(N, np.nan) for k in kich_ban.KEYS}

    c0 = lenh(0.0)
    h_g, va_g, chi_g = float(c0["h"]), float(c0["Va"]), float(c0["chi"])
    t_hong = None
    k_last = 0

    for k in range(N):
        k_last = k
        t = k * dt
        r = lenh(t)
        i_fc_req, p_b_cmd = ems.update(m.p_load_now(), dt)

        # Đánh giá mức độ gần biên hiện tại của cánh lái và hệ nguồn
        de_frac = abs(m.act.d[0]) / max(dmax, 1e-6)
        da_frac = abs(m.act.d[1]) / max(dmax, 1e-6)
        p_avail, _ = m.pt.bus_power_available(dt, p_b_cmd)
        p_frac = m.p_load_now() / max(p_avail, 1.0)

        # Hệ số co κ ∈ [0, 1] riêng cho kênh dọc (độ cao/tốc độ) và kênh ngang (hướng)
        k_de = float(np.clip((1.0 - de_frac) / max(1.0 - BIEN_LUI_CANH, 1e-6), 0.0, 1.0))
        k_da = float(np.clip((1.0 - da_frac) / max(1.0 - BIEN_LUI_CANH, 1e-6), 0.0, 1.0))
        k_pwr = float(np.clip((1.0 - p_frac) / max(1.0 - NGUONG_NGUON, 1e-6), 0.0, 1.0))
        kappa_doc = min(k_de, k_pwr)
        kappa_ngang = min(k_da, k_de)

        # Cập nhật lệnh đã lọc v_{k+1} = v_k + κ * (dt/τ) * (r_k - v_k)
        dh = float(r["h"]) - h_g
        dva = float(r["Va"]) - va_g
        dchi = float(np.arctan2(np.sin(r["chi"] - chi_g), np.cos(r["chi"] - chi_g)))

        # Khi giảm độ cao / giảm tốc độ (nhả tải nguồn), không cần co theo k_pwr
        kh = kappa_doc if dh > 0.0 else k_de
        kv = kappa_doc if dva > 0.0 else k_de
        h_g += kh * min(dt / TAU_CO_BAN_H, 1.0) * dh
        va_g += kv * min(dt / TAU_CO_BAN_V, 1.0) * dva
        step_chi = kappa_ngang * min(dt / TAU_CO_BAN_CHI, 1.0) * dchi
        chi_g += float(np.clip(step_chi, -CHI_DOT_MAX * dt, CHI_DOT_MAX * dt))

        c = dict(h=h_g, Va=va_g, chi=chi_g)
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
