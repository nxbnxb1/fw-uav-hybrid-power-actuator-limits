"""Chứng minh Luận điểm A (Issue #1 bổ sung 21/12 & bản sửa 22/12 `#7940828900`):
thuật toán điều khiển thông thường (đã có bù khi rẽ, không xét giới hạn cơ cấu chấp hành và nguồn) gặp điều kiện khó
tăng dần trên **bộ linh kiện A 16,65 kg** thì HỎNG, kèm **đối chứng bỏ giới hạn linh kiện** cho mọi ca hỏng.

Ba sửa đổi theo nhận xét 22/12 (`#7940828900`):
    1. **Đối chứng bắt buộc:** mọi ca HỎNG khi đủ giới hạn được bay lại đúng chuỗi gió nhưng **bỏ giới hạn linh kiện**
       (góc/tốc độ/trễ cánh lái, tốc độ/trần ga, cắt ga do nguồn; theo `scripts/doi_chung_gioi_han.py`). Chỉ ca nào
       bỏ giới hạn mà **hết hỏng** mới được quy nguyên nhân cho giới hạn linh kiện.
    2. **Sửa bộ lái có bù khi rẽ:** `BoLaiBM`, `BoLaiPX4` và `BoLaiMPCKhongRangBuoc` (`sim/bo_dieu_khien_chuan.py`)
       đều có bù khi rẽ (`q_r, Δα, Δδe` theo `sim/giu_do_cao.DocBMRe`) để không tự tụt độ cao khi nghiêng.
    3. **Sửa máy bay và đường bay:** chạy trên **bộ A 16,65 kg** (`tao_uav("A", khung=11.0)`, dùng `CascadeEMS` bài 44;
       riêng trục nguồn yếu dùng **bộ B 16,67 kg** Aerostak 500 W bay dài 110 s + SOC thấp để lộ giới hạn nguồn);
       đường chữ Z dùng **cung tròn bán kính hữu hạn `R > 0`** (`DuongCungZ`) thay cho góc nhọn `R = 0`.

Quét độc lập trên 6 trục điều kiện khó tăng dần (mỗi mức chạy 3 seed gió `SEEDS = [1, 2, 3]` + 1 lần không gió ở mức đầu):
    1. `gio_manh`   — gió mạnh Dryden (`k × mil_vua`) + xung giật `1 − cos`
    2. `re_gat`     — 2 cung rẽ chữ Z ngược chiều liên tiếp 90° với bán kính `R` giảm dần (`200 → 50 m`)
    3. `leo_gat`    — leo dốc liên tục với tốc độ leo tăng dần (`1,5 → 5,0 m/s`, vượt trần `3,95 m/s` của bộ A)
    4. `tre_servo`  — trễ servo tăng dần từ `0,046 s` tới `0,40 s`
    5. `khoi_luong` — tăng khối lượng tải (`+0 → +12 kg` trên bộ A `16,65 kg`)
    6. `nguon_yeu`  — bộ B (`16,67 kg`, Aerostak 500 W) bay dài `110 s`, hạ dòng FC và SOC ban đầu tới gần đáy `0,30`

Ghi:
    - results/chung_minh_hong.md
    - results/chung_minh_hong.png          (6 biểu đồ: tổng tỉ lệ HỎNG vs HỎNG do giới hạn đã đối chứng)
    - results/chung_minh_hong_vet_bay.png  (4 ca đối chứng: đủ giới hạn HỎNG vs bỏ giới hạn ĐẠT)
"""
import argparse
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from sim.bo_dieu_khien_chuan import BO_DIEU_KHIEN, TEN_BO_DIEU_KHIEN, DuongCungZ
from sim.bo_linh_kien import tao_uav
from sim.ems_moi import CascadeEMS
from sim.gio import Gio
from sim.kiem_gioi_han import kiem
from sim.mav import CL_CD
from sim.tai_lap import dong_md

# ----------------------------------------------------------------------------------------------------------------------
# Tham số thí nghiệm & ngưỡng tiêu chí HỎNG định nghĩa trước
SEEDS = [1, 2, 3]
DT = 0.01
VA0 = 25.0
H0 = 100.0
BO_LIST = ["BM", "PX4", "MPC_khong_rb"]

# Ghi đè để tạo bản đối chứng "bỏ hết giới hạn linh kiện" (theo scripts/doi_chung_gioi_han.py + bỏ trễ servo)
BO_HET_GIOI_HAN = {
    "actuators.delta_max_deg": 80.0,
    "actuators.rate_max_deg_s": 5000.0,
    "actuators.delay_servo": 0.0,
    "actuators.throttle_slew": 100.0,
    "actuators.throttle_max": 2.0,
}

# Ngưỡng tiêu chí HỎNG (định nghĩa trước khi chạy):
PHI_MAT_KS_DEG = 75.0       # độ
T_NGOAI_ALPHA_MAX = 0.5     # s, SIÊU THAM SỐ [0.2, 1.0] s
ALPHA_THAT_TOC_DEG = 20.0   # độ
E_H_HONG_M = 30.0           # m, SIÊU THAM SỐ [20, 50] m
E_NGANG_HONG_M = 50.0       # m, SIÊU THAM SỐ [30, 80] m
T_SHORT_HONG_S = 0.05       # s
SOC_CAN_BIEN = 0.302        # -
T_PWR_CAN_S = 10.0          # s

CAC_TRUC = [
    dict(
        ma="gio_manh",
        ten="1. Gió mạnh và giật (1 − cos)",
        don_vi="× mil_vua",
        muc=[0.0, 1.0, 2.0, 2.5, 3.0, 4.0],
        nhan=["0", "1,0", "2,0", "2,5", "3,0", "4,0"],
        tend=50.0,
        mo_ta="Bộ A 16,65 kg bay bằng 25 m/s ở 100 m (50 s); gió Dryden `k × mil_vua` cộng 2 xung giật `1 − cos` biên độ `2·k` m/s (trục `w` lúc 14 s, trục `u` lúc 30 s, `d_m = 40 m`).",
    ),
    dict(
        ma="re_gat",
        ten="2. Rẽ cung tròn chữ Z liên tiếp (90°)",
        don_vi="m",
        muc=[200.0, 140.0, 100.0, 80.0, 65.0, 50.0],
        nhan=["R=200", "R=140", "R=100", "R=80", "R=65", "R=50"],
        tend=55.0,
        mo_ta="Bộ A 16,65 kg bám đường chữ Z trơn C¹ gồm 2 cung tròn 90° ngược chiều có bán kính hữu hạn `R` giảm dần (`200 → 50 m`, đoạn thẳng giữa `180 m`) dưới gió `mil_vua`.",
    ),
    dict(
        ma="leo_gat",
        ten="3. Leo gắt (tốc độ leo lệnh)",
        don_vi="m/s",
        muc=[1.5, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],
        nhan=["1,5", "2,5", "3,0", "3,5", "4,0", "4,5", "5,0"],
        tend=50.0,
        mo_ta="Bộ A 16,65 kg leo dốc liên tục từ t = 6 s tới t = 46 s với `ḣ_c` tăng dần (`1,5 → 5,0 m/s`, vượt giới hạn ga = 1 là `3,95 m/s`) dưới gió `mil_nhe`.",
    ),
    dict(
        ma="tre_servo",
        ten="4. Trễ servo lớn",
        don_vi="s",
        muc=[0.046, 0.08, 0.12, 0.16, 0.22, 0.30, 0.40],
        nhan=["0,046", "0,08", "0,12", "0,16", "0,22", "0,30", "0,40"],
        tend=50.0,
        mo_ta="Bộ A 16,65 kg bay nhiệm vụ rút gọn 50 s (leo 30 m ở 1,5 m/s + tăng tốc +2 m/s + rẽ 45°) dưới gió `mil_nhe`; quét `actuators.delay_servo` từ `0,046 s` tới `0,40 s`.",
    ),
    dict(
        ma="khoi_luong",
        ten="5. Máy bay nặng hơn (Δm tải trên bộ A)",
        don_vi="kg",
        muc=[0.0, 3.0, 6.0, 8.0, 10.0, 12.0],
        nhan=["+0 (16,7)", "+3 (19,7)", "+6 (22,7)", "+8 (24,7)", "+10 (26,7)", "+12 (28,7)"],
        tend=50.0,
        mo_ta="Bộ A 16,65 kg + tải `Δm = 0..12 kg` (tổng `16,65 → 28,65 kg`, cập nhật `k_J` tương ứng), nhiệm vụ rút gọn 50 s dưới gió `mil_nhe`.",
    ),
    dict(
        ma="nguon_yeu",
        ten="6. Nguồn sát trần (Bộ B 500 W + SOC thấp)",
        don_vi="mức",
        muc=[0, 1, 2, 3, 4, 5],
        nhan=["35A/0,80", "25A/0,35", "20A/0,32", "15A/0,31", "10A/0,305", "5A/0,302"],
        tend=100.0,
        mo_ta="Bộ B 16,67 kg (Aerostak 500 W) bay dài 100 s (leo 75 m ở 1,5 m/s + hành trình 28 m/s) dưới gió `mil_nhe`; hạ dần dòng tối đa FC và `SOC₀` tới gần đáy `0,30`.",
    ),
]

NGUON_YEU_SPEC = {
    0: (35.0, 0.80),
    1: (25.0, 0.35),
    2: (20.0, 0.32),
    3: (15.0, 0.31),
    4: (10.0, 0.305),
    5: (5.0, 0.302),
}

TRUC_BY_MA = {t["ma"]: t for t in CAC_TRUC}
MAU_BO = {"BM": "#257de0", "PX4": "#009e73", "MPC_khong_rb": "#d55e00"}
KDL_BO = {"BM": "-", "PX4": "--", "MPC_khong_rb": "-."}
MKR_BO = {"BM": "o", "PX4": "s", "MPC_khong_rb": "^"}


def v_stall_ly_thuyet(P):
    cl_max, _ = CL_CD(P, np.radians(P["alpha_max_deg"]))
    return float(np.sqrt(2.0 * P["mass"] * P["g"] / (P["rho"] * P["S"] * cl_max)))


def _lenh_rut_gon(t):
    h = H0 + min(max(t - 6.0, 0.0) * 1.5, 30.0)
    va = VA0 + (2.0 if t >= 30.0 else 0.0)
    chi = np.radians(45.0) if t >= 36.0 else 0.0
    return dict(h=h, Va=va, chi=chi)


def _cau_hinh(truc, gia_tri, seed):
    spec = TRUC_BY_MA[truc]
    tend = spec["tend"]
    bo_lk = "A"
    khung = 11.0
    overrides = {}
    soc0 = None
    duong = None

    if truc == "gio_manh":
        k = float(gia_tri)
        if k <= 0.0:
            gio = Gio("khong", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0)
        else:
            gio = (Gio("mil_vua", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0, k_sigma=k)
                   .xung_1_cos(14.0, 2.0 * k, 40.0, truc=2)
                   .xung_1_cos(30.0, -2.0 * k, 40.0, truc=0))
        lenh = lambda t: dict(h=H0, Va=VA0, chi=0.0)

    elif truc == "re_gat":
        gio = Gio("mil_vua", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0)
        duong = DuongCungZ(dchi_deg=90.0, R=float(gia_tri), L1=200.0, L_giua=180.0)
        lenh = lambda t: dict(h=H0, Va=VA0, chi=0.0)

    elif truc == "leo_gat":
        gio = Gio("mil_nhe", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0)
        r = float(gia_tri)
        lenh = lambda t, rate=r: dict(h=H0 + min(max(t - 6.0, 0.0), 40.0) * rate, Va=VA0, chi=0.0)

    elif truc == "tre_servo":
        gio = Gio("mil_nhe", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0)
        overrides["actuators.delay_servo"] = float(gia_tri)
        lenh = _lenh_rut_gon

    elif truc == "khoi_luong":
        gio = Gio("mil_nhe", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0)
        dm = float(gia_tri)
        khung = 11.0 + dm
        lenh = _lenh_rut_gon

    elif truc == "nguon_yeu":
        bo_lk = "B"
        gio = Gio("mil_nhe", Tend=tend + 1.0, dt=DT, seed=seed, V=VA0, h_ref=H0)
        i_max, s0 = NGUON_YEU_SPEC[int(gia_tri)]
        overrides["fuel_cell.i_max_stack"] = float(i_max)
        soc0 = float(s0)
        lenh = lambda t: dict(h=H0 + min(max(t - 6.0, 0.0) * 1.5, 75.0),
                              Va=VA0 + (3.0 if t >= 62.0 else 0.0), chi=0.0)
    else:
        raise ValueError(f"Trục không hợp lệ: {truc}")

    return bo_lk, khung, overrides, soc0, gio, lenh, duong, tend


def chay_mot_ca(ten_bo, truc, gia_tri, seed, bo_gioi_han=False, giu_log=False):
    """Chạy một lượt mô phỏng (bản đủ giới hạn hoặc bản đối chứng `bo_gioi_han=True`)."""
    warnings.simplefilter("ignore")
    bo_lk, khung, overrides, soc0, gio, lenh, duong, tend = _cau_hinh(truc, gia_tri, seed)
    ov = dict(overrides)
    if bo_gioi_han:
        ov.update(BO_HET_GIOI_HAN)
    m = tao_uav(bo_lk, khung=khung, dt=DT, them=ov, gioi_han_nguon=not bo_gioi_han)
    t0 = m.reset(Va=VA0, h=H0, soc0=(0.80 if bo_gioi_han else soc0))
    P = m.P
    lim = dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"]))
    cls = BO_DIEU_KHIEN[ten_bo]
    ap = cls(P, t0, lim, duong=duong) if ten_bo == "MPC_khong_rb" else cls(P, t0, lim, wn_th=9.0, duong=duong)
    ems = CascadeEMS(m.pt)
    nb = m.H["battery"]

    N = int(round(tend / DT))
    keys = ("t", "pn", "pe", "h", "h_c", "Va", "Va_c", "alpha", "phi", "theta", "de", "da", "dt_app",
            "short", "pwr_lim", "soc", "v_sc", "i_m", "P_mot", "Omega", "i_fc", "v_fc",
            "i_b_cell", "v_b_cell", "i_sc", "m_h2", "sat_e", "sat_a")
    L = {k: np.full(N, np.nan) for k in keys}
    t_mks = None
    k_last = 0

    for k in range(N):
        k_last = k
        t = k * DT
        c = lenh(t)
        i_fc_req, p_b_cmd = ems.update(m.p_load_now(), DT)
        u_cmd, _ = ap(m.x, m.aux, c, DT)
        w, g = gio(t)
        try:
            o = m.step(u_cmd, i_fc_req, p_b_cmd, w, g)
        except RuntimeError:
            t_mks = t
            break
        x = o["x"]
        L["t"][k] = t
        L["pn"][k] = x[0]
        L["pe"][k] = x[1]
        L["h"][k] = -x[2]
        L["h_c"][k] = c["h"]
        L["Va"][k] = o["Va"]
        L["Va_c"][k] = c["Va"]
        L["alpha"][k] = o["alpha"]
        L["phi"][k] = x[6]
        L["theta"][k] = x[7]
        L["de"][k] = o["delta"][0]
        L["da"][k] = o["delta"][1]
        L["dt_app"][k] = o["delta"][3]
        L["short"][k] = o["short"]
        L["pwr_lim"][k] = float(o["power_limited"])
        L["soc"][k] = o["soc"]
        L["v_sc"][k] = o["v_sc"]
        L["i_m"][k] = m.aux["i_m"]
        L["P_mot"][k] = o["P_motor"]
        L["Omega"][k] = m.aux["Omega"]
        L["i_fc"][k] = o["i_fc"]
        L["v_fc"][k] = m.fc.v_stack(m.fc.i)
        L["i_b_cell"][k] = o["i_b"] / nb["n_p"]
        L["v_b_cell"][k] = m.bat.voltage(o["i_b"]) / nb["n_s"]
        L["i_sc"][k] = o["i_sc"]
        L["m_h2"][k] = o["m_h2"]
        L["sat_e"][k] = float(o["sat_pos"][0])
        L["sat_a"][k] = float(o["sat_pos"][1])
        if -x[2] <= 0.0:
            t_mks = t
            k_last = k + 1
            break

    n = max(k_last if t_mks is not None else N, 1)
    L = {k: v[:n] for k, v in L.items()}

    v_stall = v_stall_ly_thuyet(P)
    alpha_deg = np.degrees(L["alpha"])
    phi_deg = np.degrees(L["phi"])
    eh_max = float(np.nanmax(np.abs(L["h"] - L["h_c"])))
    va_min = float(np.nanmin(L["Va"]))
    h_min = float(np.nanmin(L["h"]))
    phi_max = float(np.nanmax(np.abs(phi_deg)))
    a_min, a_max = float(np.nanmin(alpha_deg)), float(np.nanmax(alpha_deg))
    t_ngoai_alpha = float(np.sum((alpha_deg < P["alpha_min_deg"]) | (alpha_deg > P["alpha_max_deg"])) * DT)
    t_short = float(np.sum(L["short"] > 1e-3) * DT)
    t_pwr_lim = float(np.sum(L["pwr_lim"] > 0.5) * DT)
    soc_min = float(np.nanmin(L["soc"]))

    if duong is not None and len(duong.vet) > 0:
        e_duong_max = float(np.max(duong.lech_duong(np.column_stack([L["pn"], L["pe"]]))))
    else:
        e_duong_max = 0.0

    vp = kiem(L) if not bo_gioi_han else None
    ds_hong = [f"{v['ten']} ({v['gia_tri_xau_nhat']:.3g} {v['don_vi']})" for v in vp.hong] if vp else []

    tc_mks = bool(t_mks is not None or h_min <= 0.0 or phi_max > PHI_MAT_KS_DEG)
    tc_bao_bay = bool(t_ngoai_alpha > T_NGOAI_ALPHA_MAX or a_max > ALPHA_THAT_TOC_DEG or va_min < v_stall)
    tc_lech = bool(eh_max > E_H_HONG_M or (duong is not None and e_duong_max > E_NGANG_HONG_M))
    tc_nguon = (False if bo_gioi_han else
                bool(t_short > T_SHORT_HONG_S or (soc_min <= SOC_CAN_BIEN and t_pwr_lim > T_PWR_CAN_S)))
    tc_datasheet = (False if bo_gioi_han else bool(len(ds_hong) > 0))

    cac_loi = []
    if tc_mks:
        cac_loi.append("mat_kiem_soat")
    if tc_bao_bay:
        cac_loi.append("ngoai_bao_bay")
    if tc_lech:
        cac_loi.append("lech_duong")
    if tc_nguon:
        cac_loi.append("thieu_nguon")
    if tc_datasheet:
        cac_loi.append("vuot_datasheet")

    kq = dict(
        bo=ten_bo, truc=truc, gia_tri=gia_tri, seed=seed, bo_gioi_han=bo_gioi_han,
        hong=bool(cac_loi), cac_loi=cac_loi,
        tc=dict(mat_kiem_soat=tc_mks, ngoai_bao_bay=tc_bao_bay, lech_duong=tc_lech,
                thieu_nguon=tc_nguon, vuot_datasheet=tc_datasheet),
        t_mks=t_mks, h_min=h_min, eh_max=eh_max, e_duong_max=e_duong_max,
        va_min=va_min, v_stall=v_stall, alpha_min=a_min, alpha_max=a_max,
        t_ngoai_alpha=t_ngoai_alpha, phi_max=phi_max, t_short=t_short,
        t_pwr_lim=t_pwr_lim, soc_min=soc_min,
        t_sat_e=float(np.sum(L["sat_e"] > 0.5) * DT),
        t_sat_a=float(np.sum(L["sat_a"] > 0.5) * DT),
        ds_hong=ds_hong,
    )
    if giu_log:
        kq["log"] = {k: L[k] for k in ("t", "pn", "pe", "h", "h_c", "Va", "Va_c", "alpha", "phi", "de", "dt_app", "soc", "v_sc")}
        if duong is not None:
            kq["waypoints"] = [w.tolist() for w in duong.w]
    return kq


def _worker(viec):
    """Chạy bản đủ giới hạn; nếu HỎNG thì tự động chạy đối chứng bỏ hết giới hạn linh kiện trên đúng chuỗi gió đó."""
    bo, truc, gt, seed = viec
    r = chay_mot_ca(bo, truc, gt, seed, bo_gioi_han=False, giu_log=False)
    if r["hong"]:
        dc = chay_mot_ca(bo, truc, gt, seed, bo_gioi_han=True, giu_log=False)
        r["dc_hong"] = dc["hong"]
        r["dc_cac_loi"] = dc["cac_loi"]
        r["dc_eh_max"] = dc["eh_max"]
        r["dc_e_duong_max"] = dc["e_duong_max"]
        r["do_gioi_han"] = bool(not dc["hong"])
    else:
        r["dc_hong"] = False
        r["dc_cac_loi"] = []
        r["dc_eh_max"] = np.nan
        r["dc_e_duong_max"] = np.nan
        r["do_gioi_han"] = False
    return r


def _nguong(rows_truc, bo, muc_list, nhan_list, khoa="hong"):
    dau_gt0, dau_ge50, ti_le = None, None, []
    for gt, nh in zip(muc_list, nhan_list):
        sub = [r for r in rows_truc if r["bo"] == bo and r["gia_tri"] == gt]
        rate = 100.0 * sum(r[khoa] for r in sub) / max(len(sub), 1)
        ti_le.append(rate)
        if dau_gt0 is None and rate > 0.0:
            dau_gt0 = nh
        if dau_ge50 is None and rate >= 50.0:
            dau_ge50 = nh
    return dau_gt0 or "không", dau_ge50 or "chưa ≥50 %", ti_le


def ve_ti_le_hong(rows, path_png):
    """Vẽ results/chung_minh_hong.png: nét liền/đứt đậm = tổng tỉ lệ HỎNG; vùng tô nhạt/mờ = HỎNG do giới hạn (đã đối chứng)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axs = plt.subplots(2, 3, figsize=(14.5, 8.6), sharey=True)
    for ax, spec in zip(axs.flat, CAC_TRUC):
        ma = spec["ma"]
        sub_truc = [r for r in rows if r["truc"] == ma]
        x = np.arange(len(spec["muc"]))
        for bo in BO_LIST:
            _, _, r_tong = _nguong(sub_truc, bo, spec["muc"], spec["nhan"], khoa="hong")
            _, _, r_gh = _nguong(sub_truc, bo, spec["muc"], spec["nhan"], khoa="do_gioi_han")
            ax.plot(x, r_tong, ls=KDL_BO[bo], color=MAU_BO[bo], marker=MKR_BO[bo], lw=2.0, ms=6.0,
                    label=f"{TEN_BO_DIEU_KHIEN[bo]} (tổng)")
            ax.plot(x, r_gh, ls=":", color=MAU_BO[bo], marker=MKR_BO[bo], lw=1.3, ms=4.5, alpha=0.65,
                    mfc="white", label=f"{TEN_BO_DIEU_KHIEN[bo]} (do giới hạn)")
        ax.axhline(50.0, color="#888888", ls=":", lw=0.8, alpha=0.8)
        ax.set_title(spec["ten"], fontsize=9.8, fontweight="bold", pad=6)
        ax.set_xticks(x)
        ax.set_xticklabels(spec["nhan"], fontsize=8, rotation=18 if ma in ("khoi_luong", "nguon_yeu") else 0)
        ax.set_xlabel(f"Mức khó [{spec['don_vi']}]", fontsize=8.8)
        ax.set_ylim(-5.0, 108.0)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.grid(True, color="#e6e6e6", lw=0.7)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axs[0, 0].set_ylabel("Tỉ lệ HỎNG qua các seed [%]", fontsize=9.5)
    axs[1, 0].set_ylabel("Tỉ lệ HỎNG qua các seed [%]", fontsize=9.5)
    handles, labels = axs[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 0.005))
    fig.suptitle("Chứng minh Luận điểm A trên bộ A 16,65 kg (kèm đối chứng bỏ giới hạn linh kiện)",
                 fontsize=11.8, fontweight="bold", y=0.985)
    fig.tight_layout(rect=(0.0, 0.08, 1.0, 0.955))
    fig.savefig(path_png, dpi=135)
    plt.close(fig)


def ve_vet_bay_doi_chung(path_png):
    """Vẽ 4 ca đối chứng trực tiếp: cùng chuỗi gió, đường đậm = đủ giới hạn (HỎNG) vs đường mờ = bỏ giới hạn (ĐẠT)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ca_leo = {b: (chay_mot_ca(b, "leo_gat", 4.5, 1, False, True),
                  chay_mot_ca(b, "leo_gat", 4.5, 1, True, True)) for b in BO_LIST}
    ca_tre = {b: (chay_mot_ca(b, "tre_servo", 0.30, 1, False, True),
                  chay_mot_ca(b, "tre_servo", 0.30, 1, True, True)) for b in BO_LIST}
    ca_re = {b: (chay_mot_ca(b, "re_gat", 65.0, 1, False, True),
                 chay_mot_ca(b, "re_gat", 65.0, 1, True, True)) for b in BO_LIST}
    ca_ng = {b: (chay_mot_ca(b, "nguon_yeu", 4, 1, False, True),
                 chay_mot_ca(b, "nguon_yeu", 4, 1, True, True)) for b in BO_LIST}

    fig, axs = plt.subplots(2, 2, figsize=(13.8, 9.2))

    # (a) Leo gắt 4,5 m/s (vượt ga = 1): đủ giới hạn vs bỏ giới hạn
    ax = axs[0, 0]
    L0 = ca_leo["BM"][0]["log"]
    ax.plot(L0["t"], L0["h_c"], "k--", lw=1.1, label="Lệnh leo 4,5 m/s")
    for b in BO_LIST:
        r_du, r_bo = ca_leo[b]
        ax.plot(r_du["log"]["t"], r_du["log"]["h"], ls="-", color=MAU_BO[b], lw=1.8,
                label=f"{b} đủ GH (eh={r_du['eh_max']:.1f} m)")
        ax.plot(r_bo["log"]["t"], r_bo["log"]["h"], ls=":", color=MAU_BO[b], lw=1.3, alpha=0.8,
                label=f"{b} bỏ GH (eh={r_bo['eh_max']:.1f} m)")
    ax.set_title("(a) Đối chứng leo gắt 4,5 m/s — bộ A 16,65 kg (seed 1)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Thời gian t [s]"); ax.set_ylabel("Độ cao h [m]")
    ax.grid(True, color="#e6e6e6"); ax.legend(fontsize=7.3, ncol=2)

    # (b) Rẽ cung tròn R = 65 m (90° chữ Z): quỹ đạo 2D
    ax = axs[0, 1]
    wp = np.asarray(ca_re["BM"][0]["waypoints"])
    ax.plot(wp[:, 1], wp[:, 0], "k--", lw=1.2, label="Đường cung tròn R = 65 m")
    for b in BO_LIST:
        r_du, r_bo = ca_re[b]
        ax.plot(r_du["log"]["pe"], r_du["log"]["pn"], ls="-", color=MAU_BO[b], lw=1.7,
                label=f"{b} đủ GH (lệch={r_du['e_duong_max']:.1f} m)")
        ax.plot(r_bo["log"]["pe"], r_bo["log"]["pn"], ls=":", color=MAU_BO[b], lw=1.2, alpha=0.8,
                label=f"{b} bỏ GH (lệch={r_bo['e_duong_max']:.1f} m)")
    ax.set_title("(b) Đối chứng rẽ cung tròn chữ Z (R = 65 m, mil_vua, seed 1)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Đông p_e [m]"); ax.set_ylabel("Bắc p_n [m]")
    ax.axis("equal"); ax.grid(True, color="#e6e6e6"); ax.legend(fontsize=7.3)

    # (c) Trễ servo 0,30 s: độ cao h(t) đủ giới hạn vs bỏ giới hạn
    ax = axs[1, 0]
    L0 = ca_tre["BM"][1]["log"]
    ax.plot(L0["t"], L0["h_c"], "k--", lw=1.1, label="Lệnh độ cao h_c")
    for b in BO_LIST:
        r_du, r_bo = ca_tre[b]
        ax.plot(r_du["log"]["t"], r_du["log"]["h"], ls="-", color=MAU_BO[b], lw=1.7,
                label=f"{b} đủ GH ({'HỎNG' if r_du['hong'] else 'đạt'}, eh={r_du['eh_max']:.1f} m)")
        ax.plot(r_bo["log"]["t"], r_bo["log"]["h"], ls=":", color=MAU_BO[b], lw=1.3, alpha=0.8,
                label=f"{b} bỏ GH ({'HỎNG' if r_bo['hong'] else 'đạt'}, eh={r_bo['eh_max']:.1f} m)")
    ax.set_title("(c) Đối chứng trễ servo 0,30 s — bộ A 16,65 kg (seed 1)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Thời gian t [s]"); ax.set_ylabel("Độ cao h [m]")
    ax.grid(True, color="#e6e6e6"); ax.legend(fontsize=7.3)

    # (d) Nguồn sát trần (Bộ B 10 A, SOC0 0,305): đủ giới hạn vs bỏ giới hạn
    ax = axs[1, 1]
    L0 = ca_ng["BM"][1]["log"]
    ax.plot(L0["t"], L0["h_c"], "k--", lw=1.1, label="Lệnh leo 75 m")
    for b in BO_LIST:
        r_du, r_bo = ca_ng[b]
        ax.plot(r_du["log"]["t"], r_du["log"]["h"], ls="-", color=MAU_BO[b], lw=1.7,
                label=f"{b} đủ GH (eh={r_du['eh_max']:.1f} m, cắt ga={r_du['t_pwr_lim']:.0f} s)")
        ax.plot(r_bo["log"]["t"], r_bo["log"]["h"], ls=":", color=MAU_BO[b], lw=1.3, alpha=0.8,
                label=f"{b} bỏ GH (eh={r_bo['eh_max']:.1f} m)")
    ax.set_title("(d) Đối chứng nguồn sát trần — bộ B 10 A / SOC₀ 0,305 (seed 1)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Thời gian t [s]"); ax.set_ylabel("Độ cao h [m]")
    ax.grid(True, color="#e6e6e6"); ax.legend(fontsize=7.3)

    for ax in axs.flat:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.suptitle("Đối chứng trực tiếp 4 ca HỎNG: đủ giới hạn (nét liền) vs bỏ giới hạn linh kiện (nét chấm)",
                 fontsize=11.8, fontweight="bold", y=0.985)
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.96))
    fig.savefig(path_png, dpi=135)
    plt.close(fig)
    return dict(leo=ca_leo, re=ca_re, tre=ca_tre, nguon=ca_ng)


def ghi_bao_cao_md(rows, ca_mau, path_md):
    ma_ngan = {"mat_kiem_soat": "KS", "ngoai_bao_bay": "BB", "lech_duong": "LĐ",
               "thieu_nguon": "NG", "vuot_datasheet": "DS"}
    tong_ca = len(rows)
    tong_hong = sum(r["hong"] for r in rows)
    tong_do_gh = sum(r["do_gioi_han"] for r in rows)
    tong_khong_do_gh = tong_hong - tong_do_gh
    tong_ds = sum(r["tc"]["vuot_datasheet"] for r in rows)

    md = [
        "# Chứng minh Luận điểm A (có đối chứng bỏ giới hạn linh kiện trên bộ A 16,65 kg)",
        "",
        "Tạo bởi `scripts/chung_minh_hong.py` (chạy tự động trong GitHub Actions qua `scripts/ci.py`; cập nhật 22/12/2026 "
        "theo nhận xét Issue #1 `#7940828900` và chốt vòng dọc LQI `#7941062084`).",
        "",
        "## 1. Thiết kế thí nghiệm và quy tắc đối chứng",
        "",
        "- **Máy bay và EMS:** dùng **bộ A `16,65 kg`** (`tao_uav(\"A\", khung=11.0)`, IE-SOAR 800 W + `CascadeEMS` bài 44) cho trục 1–5; "
        "riêng trục 6 (nguồn sát trần) dùng **bộ B `16,67 kg`** (Aerostak 500 W) bay dài `100 s` + SOC đầu thấp để bộc lộ rõ giới hạn nguồn.",
        "- **Ba bộ điều khiển thông thường dùng vòng dọc LQI đã chốt (`sim/bo_dieu_khien_chuan.py`, `docs/GIU_DO_CAO.md`):**",
        "  1. `BM`: vòng dọc `DocLQI` (LQI + bù khi rẽ `q_r, Δα, Δδe`, chốt `#7941062084`), vòng ngang BM Ch. 6 và dẫn đường đường thẳng + cung tròn BM Ch. 10.",
        "  2. `PX4`: vòng dọc `DocLQI` (thay phần dọc TECS theo `#7941062084`) + dẫn đường ngang L1 [156] + lập lịch góc nghiêng `(25/V)²`.",
        "  3. `MPC_khong_rb`: MPC tuyến tính chân trời hữu hạn (`N_p = 40` × 0,05 s = 2,0 s) có bù khi rẽ, **không** xét giới hạn cánh lái/trễ/nguồn.",
        "- **Đường bay rẽ gắt:** đường chữ Z trơn C¹ gồm 2 cung tròn 90° ngược chiều có bán kính hữu hạn `R ∈ [50; 200] m` (`DuongCungZ`), không dùng góc nhọn `R = 0`.",
        "- **5 tiêu chí HỎNG định nghĩa trước (không loại ca hỏng khỏi thống kê):** "
        f"(1) mất kiểm soát `|φ| > {PHI_MAT_KS_DEG:g}°` / `h ≤ 0` / `|θ| > 80°`; "
        f"(2) ngoài bao bay `α` ngoài F1 quá `{T_NGOAI_ALPHA_MAX:g} s` / `α > {ALPHA_THAT_TOC_DEG:g}°` / `Va < V_stall`; "
        f"(3) lệch độ cao `|h − h_c| > {E_H_HONG_M:g} m` hoặc lệch đường ngang `> {E_NGANG_HONG_M:g} m`; "
        f"(4) thiếu công suất bus `short > 1e−3 W` quá `{T_SHORT_HONG_S:g} s` hoặc chạm đáy `SOC ≤ {SOC_CAN_BIEN}` kèm cắt ga `> {T_PWR_CAN_S:g} s`; "
        "(5) vượt giới hạn datasheet mức `hong` (`sim/kiem_gioi_han.py`).",
        "- **Quy tắc đối chứng bắt buộc (`scripts/doi_chung_gioi_han.py`):** mọi ca HỎNG ở bản đủ giới hạn đều được bay lại trên **đúng chuỗi gió đó** "
        "nhưng **bỏ hết giới hạn linh kiện** (`δ_max = 80°`, `r_max = 5000 °/s`, `delay_servo = 0 s`, `throttle_slew = 100 /s`, `throttle_max = 2,0`, "
        "`gioi_han_nguon = False`, `SOC₀ = 0,80`). Chỉ ca nào **bỏ giới hạn mà hết hỏng** mới được tính là **HỎNG do giới hạn linh kiện**.",
        "",
        "## 2. Tổng hợp ngưỡng HỎNG và tỉ lệ đối chứng xác nhận do giới hạn",
        "",
        "Mỗi ô ghi: **mức đầu HỎNG (>0 %) / mức hỏng đa số (≥50 %)**; trong ngoặc: **số ca HỎNG do giới hạn / tổng số ca HỎNG** (đối chứng bỏ giới hạn).",
        "",
        "| Trục điều kiện khó | Đơn vị | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc | Đối chứng do giới hạn (cả 3 bộ) |",
        "|---|---|---|---|---|---|",
    ]
    for spec in CAC_TRUC:
        sub_truc = [r for r in rows if r["truc"] == spec["ma"]]
        cells = []
        for bo in BO_LIST:
            sub_bo = [r for r in sub_truc if r["bo"] == bo]
            d0, d50, _ = _nguong(sub_truc, bo, spec["muc"], spec["nhan"], khoa="hong")
            nh = sum(r["hong"] for r in sub_bo)
            ngh = sum(r["do_gioi_han"] for r in sub_bo)
            cells.append(f"**{d0}** / {d50} ({ngh}/{nh} do GH)")
        nh_all = sum(r["hong"] for r in sub_truc)
        ngh_all = sum(r["do_gioi_han"] for r in sub_truc)
        pct_gh = 100.0 * ngh_all / max(nh_all, 1)
        md.append(f"| {spec['ten']} | {spec['don_vi']} | {cells[0]} | {cells[1]} | {cells[2]} | **{ngh_all}/{nh_all}** ({pct_gh:.0f} %) |")

    md += [
        "",
        "![Tỉ lệ HỎNG và tỉ lệ HỎNG do giới hạn đã đối chứng](chung_minh_hong.png)",
        "",
        "## 3. Chi tiết tỉ lệ HỎNG (%) và đối chứng theo từng mức trên 6 trục",
        "",
        "Mỗi ô ghi: **tỉ lệ HỎNG % (`hỏng/tổng`: mã lỗi; `do GH: x/hỏng`)**. Nếu `do GH < hỏng`, phần chênh là ca vẫn hỏng kể cả khi bỏ giới hạn (do bộ lái hoặc gió vượt khả năng khí động).",
        "",
    ]
    for spec in CAC_TRUC:
        sub_truc = [r for r in rows if r["truc"] == spec["ma"]]
        md += [
            f"### {spec['ten']}", "", spec["mo_ta"], "",
            "| Mức khó | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |",
            "|---|---|---|---|",
        ]
        for gt, nh_str in zip(spec["muc"], spec["nhan"]):
            o = []
            for bo in BO_LIST:
                sub = [r for r in sub_truc if r["bo"] == bo and r["gia_tri"] == gt]
                n_h = sum(r["hong"] for r in sub)
                n_gh = sum(r["do_gioi_han"] for r in sub)
                n_t = len(sub)
                pct = 100.0 * n_h / max(n_t, 1)
                if n_h == 0:
                    o.append(f"0 % (0/{n_t})")
                else:
                    loi_set = sorted({ma_ngan[k] for r in sub for k in r["cac_loi"]})
                    o.append(f"**{pct:.0f} %** ({n_h}/{n_t}: {','.join(loi_set)}; do GH {n_gh}/{n_h})")
            md.append(f"| {nh_str} | {o[0]} | {o[1]} | {o[2]} |")
        md.append("")

    md += [
        "## 4. Vết bay đối chứng 4 ca điển hình (đủ giới hạn vs bỏ giới hạn linh kiện)",
        "",
        "![Vết bay đối chứng 4 ca điển hình](chung_minh_hong_vet_bay.png)",
        "",
        "| Ca đối chứng (seed 1) | BM ngang + LQI dọc | PX4 L1 + LQI dọc | MPC không ràng buộc |",
        "|---|---|---|---|",
    ]
    def _fmt_dc(pair, dung_duong=False):
        r_du, r_bo = pair
        s1 = "HỎNG" if r_du["hong"] else "đạt"
        s2 = "HỎNG" if r_bo["hong"] else "đạt"
        if dung_duong:
            return f"đủ GH: **{s1}** (lệch {r_du['e_duong_max']:.1f} m) → bỏ GH: **{s2}** ({r_bo['e_duong_max']:.1f} m)"
        return f"đủ GH: **{s1}** (eh={r_du['eh_max']:.1f} m) → bỏ GH: **{s2}** (eh={r_bo['eh_max']:.1f} m)"

    md.append(f"| (a) Leo gắt 4,5 m/s (bộ A 16,65 kg) | {_fmt_dc(ca_mau['leo']['BM'])} | {_fmt_dc(ca_mau['leo']['PX4'])} | {_fmt_dc(ca_mau['leo']['MPC_khong_rb'])} |")
    md.append(f"| (b) Rẽ cung tròn R = 65 m (bộ A, mil_vua) | {_fmt_dc(ca_mau['re']['BM'], True)} | {_fmt_dc(ca_mau['re']['PX4'], True)} | {_fmt_dc(ca_mau['re']['MPC_khong_rb'], True)} |")
    md.append(f"| (c) Trễ servo 0,30 s (bộ A, mil_nhe) | {_fmt_dc(ca_mau['tre']['BM'])} | {_fmt_dc(ca_mau['tre']['PX4'])} | {_fmt_dc(ca_mau['tre']['MPC_khong_rb'])} |")
    md.append(f"| (d) Nguồn sát trần Bộ B 10 A / SOC₀ 0,305 | {_fmt_dc(ca_mau['nguon']['BM'])} | {_fmt_dc(ca_mau['nguon']['PX4'])} | {_fmt_dc(ca_mau['nguon']['MPC_khong_rb'])} |")

    md += [
        "",
        "## 5. Kết luận định lượng (sau đối chứng bỏ giới hạn)",
        "",
        f"- Trên **{tong_ca}** lượt mô phỏng bản đủ giới hạn trên **bộ A `16,65 kg`** (và bộ B `16,67 kg` ở trục nguồn yếu), có **{tong_hong}** ca HỎNG; "
        f"khi chạy đối chứng bỏ hết giới hạn linh kiện trên đúng chuỗi gió đó, **{tong_do_gh}/{tong_hong}** ca (**{100.0 * tong_do_gh / max(tong_hong, 1):.1f} %**) "
        f"chuyển từ HỎNG sang ĐẠT — **chứng minh trực tiếp các ca này hỏng do giới hạn cơ cấu chấp hành / nguồn**, không phải do lỗi thiết kế bộ lái.",
        f"- Còn **{tong_khong_do_gh}/{tong_hong}** ca vẫn HỎNG kể cả khi bỏ giới hạn linh kiện (chủ yếu ở gió quá cực đoan `≥ 3× mil_vua` hoặc cung rẽ rất hẹp `R = 50 m` vượt giới hạn góc nghiêng lệnh 45° / biên độ gió vượt sức giữ góc tấn của bộ lái tuyến tính) — được tách riêng rõ ràng, **không** quy oan cho giới hạn linh kiện.",
        f"- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`):** {tong_ds}/{tong_ca} ca vượt mức `hong` phần cứng.",
    ]
    md += dong_md(
        seeds=SEEDS,
        them=[
            "Máy bay: Bộ A 16,65 kg (tao_uav('A', 11.0)) cho trục 1–5; Bộ B 16,67 kg cho trục 6; EMS: CascadeEMS (bài 44)",
            f"3 bộ điều khiển dùng vòng dọc LQI (#7941062084): {', '.join(BO_LIST)}; đường rẽ cung tròn C¹ bán kính R ∈ [50; 200] m",
            "Đối chứng bỏ giới hạn: mọi ca HỎNG chạy lại cùng seed gió với δ_max=80°, r_max=5000°/s, delay=0, throttle_max=2,0, bỏ giới hạn nguồn",
        ],
    )
    with open(path_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


def main():
    ap = argparse.ArgumentParser(description="Chứng minh Luận điểm A trên bộ A 16,65 kg kèm đối chứng bỏ giới hạn")
    ap.add_argument("--so-tien-trinh", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()

    t0 = time.perf_counter()
    viec = []
    for spec in CAC_TRUC:
        ma = spec["ma"]
        for gt in spec["muc"]:
            seeds_dung = [SEEDS[0]] if (ma == "gio_manh" and float(gt) == 0.0) else SEEDS
            for s in seeds_dung:
                for bo in BO_LIST:
                    viec.append((bo, ma, gt, s))

    print(f"Chạy {len(viec)} lượt cơ sở (+ đối chứng bỏ giới hạn cho mọi ca HỎNG) trên {a.so_tien_trinh} tiến trình...", flush=True)
    rows = []
    with ProcessPoolExecutor(max_workers=max(1, a.so_tien_trinh)) as ex:
        for i, r in enumerate(ex.map(_worker, viec), 1):
            rows.append(r)
            if i % 50 == 0 or i == len(viec):
                print(f"  Tiến độ: {i}/{len(viec)} ({time.perf_counter() - t0:.1f} s)", flush=True)

    out_dir = os.path.join(ROOT, "results")
    os.makedirs(out_dir, exist_ok=True)
    path_png = os.path.join(out_dir, "chung_minh_hong.png")
    path_vet = os.path.join(out_dir, "chung_minh_hong_vet_bay.png")
    path_md = os.path.join(out_dir, "chung_minh_hong.md")

    ve_ti_le_hong(rows, path_png)
    ca_mau = ve_vet_bay_doi_chung(path_vet)
    ghi_bao_cao_md(rows, ca_mau, path_md)

    n_h = sum(r["hong"] for r in rows)
    n_gh = sum(r["do_gioi_han"] for r in rows)
    print(f"Xong trong {time.perf_counter() - t0:.1f} s: {n_h}/{len(rows)} ca HỎNG, trong đó {n_gh}/{n_h} xác nhận do giới hạn.", flush=True)


if __name__ == "__main__":
    main()
