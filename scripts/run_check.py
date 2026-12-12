"""Kiểm tra mô hình: trim (cân bằng) của BM Aerosonde, sau đó là một nhiệm vụ vòng kín với hệ thống nguồn lai.
Nhiệm vụ: bay hành trình 25 m/s ở 100 m, lên cao 200 m, bước tốc độ lên 30 m/s, rẽ 90 độ.
Ghi ra results/check.png và results/check.txt.

    python scripts/run_check.py
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.mav import load_params, with_mass, rk4, forces_moments
from sim.trim import trim
from sim.actuators import Surfaces, Throttle
from sim.autopilot import Autopilot
from sim.battery import Battery, BatteryParams
from sim.fuel_cell import FuelCell, FuelCellParams
from sim.supercap import Supercap, SupercapParams
from sim.powertrain import Powertrain, PowertrainParams, FrequencySplitEMS

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = os.path.join(os.path.dirname(__file__), "..")
P = load_params(os.path.join(ROOT, "config/aerosonde.toml"))
with open(os.path.join(ROOT, "config/hybrid.toml"), "rb") as f:
    H = tomllib.load(f)
Mm = H["mass"]
m_add = (Mm["m_fc_stack"] + Mm["m_fc_ctrl"] + Mm["m_h2_tank"] + Mm["m_cell"] * H["battery"]["n_s"] * H["battery"]["n_p"]
         + Mm["m_sc_module"] * H["supercap"]["n_s"] + Mm["m_dcdc"])
P = with_mass(P, m_add, Mm["k_J"])                         # lựa chọn I2

# ---- bảng trim ------------------------------------------------------------------
lines = [f"Trim (cân bằng) của BM Aerosonde + hệ nguồn: {P['mass']:.2f} kg (thêm {m_add:.2f} kg), quán tính x {Mm['k_J']:.2f}; bay bằng, V_bus = 44.4 V",
         "Va[m/s] alpha[độ] de[độ] dt[-] T[N] P_motor[W] i_motor[A] phần_dư"]
for Va in [20, 22, 25, 28, 30]:
    t = trim(P, Va)
    a = t["aux"]
    lines.append(f"{Va:6.1f} {np.degrees(a['alpha']):9.2f} {np.degrees(t['u'][0]):7.2f} {t['u'][3]:6.3f} "
                 f"{a['T']:5.1f} {a['V_in'] * a['i_m']:9.0f} {a['i_m']:9.1f} {t['residual']:.1e}")

# ---- đối tượng -------------------------------------------------------------------
b = H["battery"]
bat = Battery(BatteryParams(b["E0"], b["R"], b["K"], b["A"], b["B"], b["Q"], b["n_s"], b["n_p"]), soc0=b["soc0"])
fcp = H["fuel_cell"]
fc = FuelCell(FuelCellParams(**fcp))
s = H["supercap"]
sc = Supercap(SupercapParams(**s))
bus = H["bus"]
pt = Powertrain(PowertrainParams(V_bus=bus["V_bus"], eta_conv=bus["eta_conv"], p_avionics=bus["p_avionics"],
                                 i_bat_dis_max_C=b["i_dis_max_C"], i_bat_chg_max_C=b["i_chg_max_C"],
                                 soc_min=b["soc_min"], soc_max=b["soc_max"]), fc, bat, sc)
ems = FrequencySplitEMS(pt)

t0 = trim(P, 25.0)
x = t0["x"].copy()
fc.i = fc.i_cmd = fc.current_for_power(t0["aux"]["V_in"] * t0["aux"]["i_m"] / bus["eta_conv"])
A = P
dt, Tend = 0.01, 200.0
act = Surfaces(np.radians(A["delta_max_deg"]), np.radians(A["rate_max_deg_s"]), A["delay_servo"], dt, t0["u"][:3])
thr = Throttle(A["throttle_slew"], A["throttle_min"], A["throttle_max"], dt, t0["u"][3])
ap = Autopilot(P, t0, dict(phi_max=np.radians(A["phi_max_deg"]), theta_max=np.radians(A["theta_max_deg"])))   # bao bay F1
N = int(Tend / dt)
log = {k: np.zeros(N) for k in ["t", "h", "Va", "chi", "phi", "de", "da", "dt_cmd", "dt_app", "P_mot",
                                 "P_fc", "P_b", "P_sc", "i_fc", "soc", "v_sc", "sat_e", "sat_a", "rate_e", "rate_a", "rate_t", "alpha", "short"]}
aux = t0["aux"]
for k in range(N):
    t = k * dt
    cmd = dict(h=100.0 if t < 20 else 200.0, Va=25.0 if t < 100 else 30.0,
               chi=0.0 if t < 140 else np.pi / 2)
    u_cmd, _ = ap(x, aux, cmd, dt)
    d_surf = act.step(u_cmd[:3])
    dth = thr.step(u_cmd[3])
    # ga bị giới hạn công suất: mức ga lớn nhất mà công suất động cơ vừa với khả năng cấp của các nguồn
    i_fc_req, p_b_cmd = ems.update(aux["V_in"] * max(aux["i_m"], 0.0) + bus["p_avionics"], dt)
    p_avail, _ = pt.bus_power_available(dt, p_b_cmd)
    p_avail = min(p_avail, sum(pt.bat_power_limits()[1:]) * bus["eta_conv"] + bus["eta_conv"] * fc.power()
                  + bus["eta_conv"] * sc.power_limits(dt)[1])

    def p_motor(d):
        _, a_ = forces_moments(P, x, (d_surf[0], d_surf[1], d_surf[2], d), bus["V_bus"])
        return a_["V_in"] * max(a_["i_m"], 0.0)
    if p_motor(dth) + bus["p_avionics"] > p_avail:
        lo, hi = 0.0, dth
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if p_motor(mid) + bus["p_avionics"] <= p_avail else (lo, mid)
        dth = lo
    thr.d = dth                                       # ga thực tế là trạng thái của khâu giới hạn tốc độ ga
    delta = (d_surf[0], d_surf[1], d_surf[2], dth)
    _, aux = forces_moments(P, x, delta, bus["V_bus"])
    p_load = aux["V_in"] * aux["i_m"] + bus["p_avionics"]
    r = pt.step(p_load, i_fc_req, p_b_cmd, dt)
    x = rk4(P, x, delta, bus["V_bus"], dt)
    for key, val in [("t", t), ("h", -x[2]), ("Va", aux["Va"]), ("chi", x[8]), ("phi", x[6]),
                     ("de", d_surf[0]), ("da", d_surf[1]), ("dt_cmd", u_cmd[3]), ("dt_app", dth),
                     ("P_mot", aux["V_in"] * aux["i_m"]), ("P_fc", r["p_fc"]), ("P_b", r["p_b"]),
                     ("P_sc", r["p_sc"]), ("i_fc", r["i_fc"]), ("soc", r["soc"]), ("v_sc", r["v_sc"]),
                     ("sat_e", act.sat_pos[0]), ("sat_a", act.sat_pos[1]), ("rate_e", act.sat_rate[0]), ("rate_a", act.sat_rate[1]), ("rate_t", thr.sat_rate), ("alpha", aux["alpha"]),
                     ("short", r["short"])]:
        log[key][k] = val

L = log
lines += ["", "Nhiệm vụ vòng kín (200 s)",
          f"cuối: h {L['h'][-1]:.1f} m, Va {L['Va'][-1]:.2f} m/s, hướng bay {np.degrees(L['chi'][-1]):.1f} độ",
          f"|de| lớn nhất {np.degrees(np.max(np.abs(L['de']))):.1f} độ, |da| lớn nhất {np.degrees(np.max(np.abs(L['da']))):.1f} độ",
          f"thời gian ở giới hạn cánh lái độ cao {np.sum(L['sat_e']) * dt:.2f} s, giới hạn cánh liệng {np.sum(L['sat_a']) * dt:.2f} s, "
          f"giới hạn tốc độ lệch cánh lái độ cao {np.sum(L['rate_e']) * dt:.2f} s",
          f"giới hạn tốc độ lệch cánh liệng {np.sum(L['rate_a']) * dt:.2f} s, giới hạn tốc độ thay đổi ga {np.sum(L['rate_t']) * dt:.2f} s",
          f"góc tấn {np.degrees(L['alpha'].min()):.1f}..{np.degrees(L['alpha'].max()):.1f} độ, ngoài bao bay F1 "
          f"{np.sum((L['alpha'] < np.radians(A['alpha_min_deg'])) | (L['alpha'] > np.radians(A['alpha_max_deg']))) * dt:.2f} s; "
          f"|góc nghiêng| lớn nhất {np.degrees(np.max(np.abs(L['phi']))):.1f} độ",
          f"thời gian ga bị cắt do giới hạn công suất {np.sum(L['dt_app'] < L['dt_cmd'] - 1e-6) * dt:.2f} s",
          f"thời gian lệnh ga bằng 1 {np.sum(L['dt_cmd'] >= 1 - 1e-9) * dt:.2f} s",
          f"công suất FC {L['P_fc'].min():.0f}..{L['P_fc'].max():.0f} W, |dI_fc/dt| lớn nhất {np.max(np.abs(np.diff(L['i_fc']))) / dt:.2f} A/s",
          f"công suất ắc quy {L['P_b'].min():.0f}..{L['P_b'].max():.0f} W, SOC {L['soc'][0]:.4f} -> {L['soc'][-1]:.4f}",
          f"công suất SC {L['P_sc'].min():.0f}..{L['P_sc'].max():.0f} W, V_sc {L['v_sc'].min():.1f}..{L['v_sc'].max():.1f} V",
          f"tải không đáp ứng được (SC ở giới hạn) {np.sum(L['short'] > 1e-6) * dt:.2f} s, H2 đã dùng {fc.m_h2 * 1e3:.2f} g"]
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
open(os.path.join(ROOT, "results/check.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(5, 1, figsize=(8, 11), sharex=True)
t = L["t"]
ax[0].plot(t, L["h"]); ax[0].set_ylabel("h [m]")
ax[1].plot(t, L["Va"]); ax[1].set_ylabel("Va [m/s]")
ax[2].plot(t, np.degrees(L["de"]), label="de"); ax[2].plot(t, np.degrees(L["da"]), label="da")
ax[2].axhline(A["delta_max_deg"], ls="--", c="k", lw=.7); ax[2].axhline(-A["delta_max_deg"], ls="--", c="k", lw=.7)
ax[2].set_ylabel("cánh lái [độ]"); ax[2].legend()
ax[3].plot(t, L["dt_cmd"], label="lệnh của bộ lái"); ax[3].plot(t, L["dt_app"], label="thực tế (giới hạn tốc độ + công suất)"); ax[3].set_ylabel("ga"); ax[3].legend()
ax[4].plot(t, L["P_mot"], label="động cơ"); ax[4].plot(t, L["P_fc"], label="FC"); ax[4].plot(t, L["P_b"], label="ắc quy")
ax[4].plot(t, L["P_sc"], label="SC"); ax[4].set_ylabel("công suất [W]"); ax[4].legend(); ax[4].set_xlabel("t [s]")
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "results/check.png"), dpi=110)
