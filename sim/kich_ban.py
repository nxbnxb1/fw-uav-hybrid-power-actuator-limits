"""Chạy một nhiệm vụ vòng kín và tính các chỉ tiêu, dùng chung cho các thí nghiệm (scripts/thi_nghiem_*.py).

Nhiệm vụ chuẩn (giống scripts/run_check.py): bay 25 m/s ở 100 m, lệnh lên 200 m lúc 20 s, tốc độ 30 m/s lúc 100 s,
rẽ 90 độ lúc 140 s, kết thúc 200 s.

Lệnh dốc (lenh_doc): cùng nhiệm vụ nhưng độ cao lệnh đổi với tốc độ leo/hạ giới hạn, để chỉ tiêu sai số độ cao
không bị chi phối bởi bước 100 m mà máy bay không thể bám (lệnh bậc cho RMS sai số độ cao ≈ 27 m ngay cả khi
không gió và không chạm giới hạn cánh lái; docs/THI_NGHIEM.md).
"""
import numpy as np

from .autopilot import Autopilot
from .powertrain import FrequencySplitEMS


def lenh_chuan(t):
    return dict(h=100.0 if t < 20 else 200.0, Va=25.0 if t < 100 else 30.0, chi=0.0 if t < 140 else np.pi / 2)


# SIÊU THAM SỐ của lệnh dốc. Khả năng leo của mô hình (results/kha_nang_leo.md, scripts/kha_nang_leo.py, trim với
# ga = 1, V_bus 44,4 V): ở 25 m/s góc leo lớn nhất 6,9 độ, tốc độ leo lớn nhất 3,0 m/s. Lấy một nửa để bộ điều
# khiển còn dư ga điều chỉnh (ga trim ≈ 0,9 ở 1,5 m/s). Khoảng hợp lý 1,0–2,0 m/s (1/3–2/3 khả năng leo).
TOC_DO_LEO = 1.5   # m/s
TOC_DO_HA = 1.5    # m/s, lấy bằng tốc độ leo (nhiệm vụ chuẩn không có đoạn hạ)


def doc(t, moc, len_, xuong):
    """Giá trị tại t của lệnh bậc moc = [(0, v0), (t1, v1), ...] sau khi giới hạn tốc độ thay đổi:
    tăng không quá len_, giảm không quá xuong (đơn vị/s, > 0)."""
    v = moc[0][1]
    t_sau = [m[0] for m in moc[2:]] + [np.inf]
    for (ti, vi), tk in zip(moc[1:], t_sau):
        if t <= ti:
            break
        tt = min(t, tk) - ti
        r = len_ if vi > v else xuong
        v = vi if abs(vi - v) <= r * tt else v + np.sign(vi - v) * r * tt
    return v


def lenh_doc(t, toc_do_leo=TOC_DO_LEO, toc_do_ha=TOC_DO_HA, gia_toc=None):
    """Như lenh_chuan nhưng độ cao lệnh là dốc (tốc độ leo/hạ giới hạn). gia_toc (m/s², mặc định None = giữ bậc
    tốc độ như lenh_chuan, để đoạn 110–140 s đo dao động vẫn có lệnh không đổi)."""
    va = 25.0 if t < 100 else 30.0
    if gia_toc is not None:
        va = doc(t, [(0.0, 25.0), (100.0, 30.0)], gia_toc, gia_toc)
    return dict(h=doc(t, [(0.0, 100.0), (20.0, 200.0)], toc_do_leo, toc_do_ha), Va=va,
                chi=0.0 if t < 140 else np.pi / 2)


def rms_so_voi(L, lenh, khoa="h"):
    """RMS sai số của log L so với một lệnh khác (ví dụ chạy với lenh_chuan nhưng chấm so với lenh_doc)."""
    ref = np.array([lenh(t)[khoa] for t in L["t"]])
    return float(np.sqrt(np.mean((ref - L[khoa]) ** 2)))


KEYS = ["t", "h", "h_c", "Va", "Va_c", "chi", "phi", "theta", "q", "de", "da", "de_cmd", "dt_cmd", "dt_app", "P_mot",
        "P_fc", "P_b", "P_sc", "i_fc", "soc", "v_sc", "sat_e", "sat_a", "rate_e", "rate_a", "rate_t", "alpha", "short",
        "pwr_lim",
        # thêm cho kiểm tra giới hạn datasheet (sim/kiem_gioi_han.py, docs/GIOI_HAN.md)
        "i_m", "Omega", "i_b", "i_b_cell", "v_b_cell", "i_sc", "v_fc", "m_h2", "dong_lim"]


def chay(m, lenh=lenh_chuan, Tend=200.0, Va0=25.0, h0=100.0, gio=None, wn_th=15.0):
    """m: HybridUAV chưa reset. gio(t) -> (wind_ned, gust_body) hoặc None. Trả về (log, thông tin)."""
    t0 = m.reset(Va=Va0, h=h0)
    P = m.P
    ap = Autopilot(P, t0, dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"])), wn_th=wn_th)
    ems = FrequencySplitEMS(m.pt)
    dt = m.dt
    nb = m.H["battery"]
    N = int(round(Tend / dt))
    L = {k: np.full(N, np.nan) for k in KEYS}
    t_hong = None
    for k in range(N):
        t = k * dt
        c = lenh(t)
        u_cmd, _ = ap(m.x, m.aux, c, dt)
        i_fc_req, p_b_cmd = ems.update(m.p_load_now(), dt)
        w, g = gio(t) if gio is not None else (np.zeros(3), np.zeros(3))
        try:
            o = m.step(u_cmd, i_fc_req, p_b_cmd, w, g)
        except RuntimeError:
            t_hong = t
            break
        x = o["x"]
        row = dict(t=t, h=-x[2], h_c=c["h"], Va=o["Va"], Va_c=c["Va"], chi=x[8], phi=x[6], theta=x[7], q=x[10],
                   de=o["delta"][0], da=o["delta"][1], de_cmd=u_cmd[0], dt_cmd=u_cmd[3], dt_app=o["delta"][3],
                   P_mot=o["P_motor"], P_fc=o["p_fc"], P_b=o["p_b"], P_sc=o["p_sc"], i_fc=o["i_fc"], soc=o["soc"],
                   v_sc=o["v_sc"], sat_e=o["sat_pos"][0], sat_a=o["sat_pos"][1], rate_e=o["sat_rate"][0],
                   rate_a=o["sat_rate"][1], rate_t=o["sat_rate_throttle"], alpha=o["alpha"], short=o["short"],
                   pwr_lim=o["power_limited"], i_m=m.aux["i_m"], Omega=m.aux["Omega"], i_b=o["i_b"],
                   i_b_cell=o["i_b"] / nb["n_p"], v_b_cell=m.bat.voltage(o["i_b"]) / nb["n_s"], i_sc=o["i_sc"],
                   v_fc=m.fc.v_stack(m.fc.i), m_h2=o["m_h2"], dong_lim=o.get("current_limited", False))
        for kk, v in row.items():
            L[kk][k] = v
    n = k if t_hong is not None else N
    L = {kk: v[:n] for kk, v in L.items()}
    return L, dict(t_hong=t_hong, m_h2_g=m.fc.m_h2 * 1e3, C=m.constraints(), P=P)


def chi_tieu(L, info, doan_on_dinh=(110.0, 140.0)):
    """Các chỉ tiêu so sánh. doan_on_dinh: đoạn lệnh không đổi (h 200 m, Va 30 m/s, hướng 0) để đo dao động."""
    dt = L["t"][1] - L["t"][0]
    C = info["C"]
    s = (L["t"] >= doan_on_dinh[0]) & (L["t"] < doan_on_dinh[1])
    pp = lambda v: float(np.ptp(v[s])) if s.any() else np.nan
    return {
        "mất kiểm soát (s)": info["t_hong"] if info["t_hong"] is not None else "-",
        "RMS sai số độ cao (m)": float(np.sqrt(np.mean((L["h_c"] - L["h"]) ** 2))),
        "RMS sai số tốc độ (m/s)": float(np.sqrt(np.mean((L["Va_c"] - L["Va"]) ** 2))),
        "dao động độ cao đỉnh-đỉnh, đoạn ổn định (m)": pp(L["h"]),
        "dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)": float(np.degrees(pp(L["q"]))) if s.any() else np.nan,
        "dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W)": pp(L["P_mot"]),
        "|de| lớn nhất (độ)": float(np.degrees(np.max(np.abs(L["de"])))),
        "|lệnh de| lớn nhất (độ)": float(np.degrees(np.max(np.abs(L["de_cmd"])))),
        "thời gian ở giới hạn góc cánh lái độ cao (s)": float(np.sum(L["sat_e"]) * dt),
        "thời gian ở giới hạn tốc độ cánh lái độ cao (s)": float(np.sum(L["rate_e"]) * dt),
        "thời gian ở giới hạn tốc độ ga (s)": float(np.sum(L["rate_t"]) * dt),
        "thời gian ga bị cắt do nguồn (s)": float(np.sum(L["pwr_lim"]) * dt),
        "thời gian góc tấn ngoài bao bay (s)": float(np.sum((L["alpha"] < C["alpha"][0]) | (L["alpha"] > C["alpha"][1])) * dt),
        "|theta| lớn nhất (độ)": float(np.degrees(np.max(np.abs(L["theta"])))),
        "thời gian nguồn không cấp đủ tải (s)": float(np.sum(L["short"] > 1e-6) * dt),
        "H2 đã dùng (g)": info["m_h2_g"],
        "SOC cuối": float(L["soc"][-1]),
    }
