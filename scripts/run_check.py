"""Kiểm tra mô hình (sim/model.py): bảng trim, sau đó một nhiệm vụ vòng kín với bộ lái tự động mốc (BM Ch. 6)
và bộ quản lý năng lượng tạm thời (chia theo tần số). Hai bộ này chỉ để so sánh, không phải bộ điều khiển của nhóm.
Nhiệm vụ: bay hành trình 25 m/s ở 100 m, lên cao 200 m, bước tốc độ lên 30 m/s, rẽ 90 độ.
Sau vòng lặp, kiểm tra toàn bộ giới hạn datasheet của linh kiện bằng sim/kiem_gioi_han.py (Issue #1, mục 1):
vượt mức HỎNG sẽ gắn cờ nổi bật ở đầu báo cáo và thoát mã 1 (trừ khi chạy với --wn 15 cũ hoặc --cho-phep-hong).
Ghi ra results/check.png và results/check.txt.

    python scripts/run_check.py                  # bộ mốc ω_n = 9 rad/s (bản chính, lý do: docs/THI_NGHIEM.md)
    python scripts/run_check.py --wn 15          # bộ mốc cũ ω_n = 15 rad/s, ghi results/check_wn15.* (không còn dùng)
    python scripts/run_check.py --cho-phep-hong  # vẫn thoát mã 0 nếu vượt giới hạn datasheet (vẫn ghi cờ HỎNG)

Với ω_n khác 9 tên file có thêm hậu tố _wn<ω_n> để không ghi đè bản chính.
"""
import argparse
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import kieu_hinh
from sim.model import HybridUAV
from sim.trim import trim
from sim.autopilot import Autopilot
from sim.powertrain import FrequencySplitEMS
from sim.kiem_gioi_han import kiem, bao_cao

ap_ = argparse.ArgumentParser()
ap_.add_argument("--wn", type=float, default=9.0, help="ω_n vòng góc chúc ngóc của bộ mốc [rad/s], mặc định 9")
ap_.add_argument("--cho-phep-hong", action="store_true",
                 help="không thoát mã 1 khi có vi phạm giới hạn datasheet mức HỎNG (vẫn gắn cờ HỎNG ở đầu báo cáo)")
args = ap_.parse_args()
WN = args.wn
CHO_PHEP_HONG = args.cho_phep_hong
HAU_TO = "" if WN == 9.0 else f"_wn{WN:g}"

ROOT = os.path.join(os.path.dirname(__file__), "..")
m = HybridUAV(dt=0.01)
P, A = m.P, m.P

# ---- bảng trim ------------------------------------------------------------------
lines = [f"Trim (cân bằng) của BM Aerosonde + hệ nguồn: {P['mass']:.2f} kg (thêm {m.m_add:.2f} kg), "
         f"quán tính x {m.H['mass']['k_J']:.2f}; bay bằng, V_bus = 44.4 V",
         "Va[m/s] alpha[độ] de[độ] dt[-] T[N] P_motor[W] i_motor[A] phần_dư"]
for Va in [20, 22, 25, 28, 30]:
    t = trim(P, Va)
    a = t["aux"]
    lines.append(f"{Va:6.1f} {np.degrees(a['alpha']):9.2f} {np.degrees(t['u'][0]):7.2f} {t['u'][3]:6.3f} "
                 f"{a['T']:5.1f} {a['V_in'] * a['i_m']:9.0f} {a['i_m']:9.1f} {t['residual']:.1e}")

# ---- nhiệm vụ vòng kín ----------------------------------------------------------
t0 = m.reset(Va=25.0, h=100.0)
ap = Autopilot(P, t0, dict(phi_max=np.radians(A["phi_max_deg"]), theta_max=np.radians(A["theta_max_deg"])),
               wn_th=WN)  # bao bay F1
ems = FrequencySplitEMS(m.pt)
dt, Tend = m.dt, 200.0
nb = m.H["battery"]
N = int(Tend / dt)
keys = ["t", "h", "Va", "chi", "phi", "de", "da", "dt_cmd", "dt_app", "P_mot", "P_fc", "P_b", "P_sc", "i_fc", "soc",
        "v_sc", "sat_e", "sat_a", "rate_e", "rate_a", "rate_t", "alpha", "short",
        # thêm cho kiểm tra giới hạn datasheet (sim/kiem_gioi_han.py, docs/GIOI_HAN.md)
        "i_m", "Omega", "i_b", "i_b_cell", "v_b_cell", "i_sc", "v_fc", "m_h2", "dong_lim"]
log = {k: np.zeros(N) for k in keys}
for k in range(N):
    t = k * dt
    cmd = dict(h=100.0 if t < 20 else 200.0, Va=25.0 if t < 100 else 30.0, chi=0.0 if t < 140 else np.pi / 2)
    u_cmd, _ = ap(m.x, m.aux, cmd, dt)
    i_fc_req, p_b_cmd = ems.update(m.p_load_now(), dt)
    o = m.step(u_cmd, i_fc_req, p_b_cmd)
    x = o["x"]
    for key, val in [("t", t), ("h", -x[2]), ("Va", o["Va"]), ("chi", x[8]), ("phi", x[6]),
                     ("de", o["delta"][0]), ("da", o["delta"][1]), ("dt_cmd", u_cmd[3]), ("dt_app", o["delta"][3]),
                     ("P_mot", o["P_motor"]), ("P_fc", o["p_fc"]), ("P_b", o["p_b"]), ("P_sc", o["p_sc"]),
                     ("i_fc", o["i_fc"]), ("soc", o["soc"]), ("v_sc", o["v_sc"]), ("sat_e", o["sat_pos"][0]),
                     ("sat_a", o["sat_pos"][1]), ("rate_e", o["sat_rate"][0]), ("rate_a", o["sat_rate"][1]),
                     ("rate_t", o["sat_rate_throttle"]), ("alpha", o["alpha"]), ("short", o["short"]),
                     ("i_m", m.aux["i_m"]), ("Omega", m.aux["Omega"]), ("i_b", o["i_b"]),
                     ("i_b_cell", o["i_b"] / nb["n_p"]), ("v_b_cell", m.bat.voltage(o["i_b"]) / nb["n_s"]),
                     ("i_sc", o["i_sc"]), ("v_fc", m.fc.v_stack(m.fc.i)), ("m_h2", o["m_h2"]),
                     ("dong_lim", o.get("current_limited", False))]:
        log[key][k] = val

L = log
C = m.constraints()
vp = kiem(L)
lines += ["", f"Nhiệm vụ vòng kín (200 s), bộ mốc BM Ch. 6 với ω_n góc chúc ngóc = {WN:g} rad/s",
          f"cuối: h {L['h'][-1]:.1f} m, Va {L['Va'][-1]:.2f} m/s, hướng bay {np.degrees(L['chi'][-1]):.1f} độ",
          f"|de| lớn nhất {np.degrees(np.max(np.abs(L['de']))):.1f} độ, |da| lớn nhất {np.degrees(np.max(np.abs(L['da']))):.1f} độ",
          f"thời gian ở giới hạn cánh lái độ cao {np.sum(L['sat_e']) * dt:.2f} s, giới hạn cánh liệng {np.sum(L['sat_a']) * dt:.2f} s, "
          f"giới hạn tốc độ lệch cánh lái độ cao {np.sum(L['rate_e']) * dt:.2f} s",
          f"giới hạn tốc độ lệch cánh liệng {np.sum(L['rate_a']) * dt:.2f} s, giới hạn tốc độ thay đổi ga {np.sum(L['rate_t']) * dt:.2f} s",
          f"góc tấn {np.degrees(L['alpha'].min()):.1f}..{np.degrees(L['alpha'].max()):.1f} độ, ngoài bao bay F1 "
          f"{np.sum((L['alpha'] < C['alpha'][0]) | (L['alpha'] > C['alpha'][1])) * dt:.2f} s; "
          f"|góc nghiêng| lớn nhất {np.degrees(np.max(np.abs(L['phi']))):.1f} độ",
          f"thời gian ga bị cắt do giới hạn công suất {np.sum(L['dt_app'] < L['dt_cmd'] - 1e-6) * dt:.2f} s",
          f"thời gian lệnh ga bằng 1 {np.sum(L['dt_cmd'] >= 1 - 1e-9) * dt:.2f} s",
          f"công suất FC {L['P_fc'].min():.0f}..{L['P_fc'].max():.0f} W, |dI_fc/dt| lớn nhất {np.max(np.abs(np.diff(L['i_fc']))) / dt:.2f} A/s",
          f"công suất ắc quy {L['P_b'].min():.0f}..{L['P_b'].max():.0f} W, SOC {L['soc'][0]:.4f} -> {L['soc'][-1]:.4f}",
          f"công suất SC {L['P_sc'].min():.0f}..{L['P_sc'].max():.0f} W, V_sc {L['v_sc'].min():.1f}..{L['v_sc'].max():.1f} V",
          f"tải không đáp ứng được (SC ở giới hạn) {np.sum(L['short'] > 1e-6) * dt:.2f} s, H2 đã dùng {m.fc.m_h2 * 1e3:.2f} g",
          "",
          "Kiểm tra giới hạn datasheet (sim/kiem_gioi_han.py)",
          f"trạng thái: {'HỎNG — vượt giới hạn datasheet, không hợp lệ' if vp.hong else 'HỢP LỆ (không vượt giới hạn mức HỎNG)'}",
          f"số vi phạm mức HỎNG: {len(vp.hong)}, số cảnh báo: {len(vp.canh_bao)}",
          bao_cao(vp)]
if vp.bo_qua:
    lines.append(f"khóa thiếu bị bỏ qua: {', '.join(vp.bo_qua)}")
if vp.hong:
    lines.append("Quy tắc: lần chạy vượt giới hạn datasheet mức HỎNG bị tính hỏng, không được báo cáo như kết quả hợp lệ.")
    lines = [
        "======================================================================",
        "HỎNG — vượt giới hạn datasheet, không hợp lệ",
        "======================================================================",
        "",
    ] + lines

os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
with open(os.path.join(ROOT, f"results/check{HAU_TO}.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- hình (kiểu vẽ chung: scripts/kieu_hinh.py) ---------------------------------
plt = kieu_hinh.ap_dung()
fig, ax = plt.subplots(5, 1, figsize=(kieu_hinh.COT2, 5.4), sharex=True, height_ratios=[1, 1, 1.25, 1, 1.25])
fig.subplots_adjust(hspace=0.12)
t, goc_max = L["t"], A["delta_max_deg"]
kieu = [dict(color=mau, ls=net) for mau, net in zip(kieu_hinh.MAU, kieu_hinh.NET)]
gh = dict(color=kieu_hinh.DO_GH, lw=0.8, ls=(0, (4, 2)), zorder=1.5)
chu_gh = dict(ha="right", color=kieu_hinh.DO_GH, fontsize=7)
ax[0].plot(t, L["h"], **kieu[0])
ax[1].plot(t, L["Va"], **kieu[0])
ax[2].plot(t, np.degrees(L["de"]), label=r"độ cao $\delta_e$", **kieu[0])
ax[2].plot(t, np.degrees(L["da"]), label=r"liệng $\delta_a$", **kieu[1])
ax[2].axhline(goc_max, **gh)
ax[2].axhline(-goc_max, **gh)
ax[2].text(0.99, goc_max - 4.0, f"giới hạn góc ±{goc_max:g}°".replace(".", ","), va="top",
           transform=ax[2].get_yaxis_transform(), **chu_gh)
ax[3].plot(t, L["dt_cmd"], color=kieu_hinh.XAM, lw=1.6, zorder=1, label="lệnh của bộ lái")
ax[3].plot(t, L["dt_app"], label="thực tế (giới hạn tốc độ + công suất)", **kieu[0])
ax[3].axhline(1.0, **gh)
ax[3].text(0.99, 1.01, "trần ga", va="bottom", transform=ax[3].get_yaxis_transform(), **chu_gh)
for khoa, ten, kw in zip(("P_mot", "P_fc", "P_b", "P_sc"), ("động cơ", "pin nhiên liệu", "ắc quy", "siêu tụ"), kieu):
    ax[4].plot(t, L[khoa], label=ten, **kw)

# giới hạn trục tính từ số liệu, chừa chỗ cho nhãn ô và chú giải
for i, tang in ((2, 1.42), (4, 1.3)):
    duoi, tren = ax[i].get_ylim()
    ax[i].set_ylim(duoi, duoi + tang * (tren - duoi))
thap = min(L["dt_cmd"].min(), L["dt_app"].min())
ax[3].set_ylim(thap - 0.4 * (1.0 - thap), 1.0 + 0.52 * (1.0 - thap))
ax[3].set_yticks([y for y in np.arange(0.0, 1.05, 0.1) if y > ax[3].get_ylim()[0]])
ax[2].set_yticks((-20, 0, 20))
for i, so_vach in ((0, 4), (1, 5), (4, 5)):
    ax[i].locator_params(axis="y", nbins=so_vach)

for truc, nhan, dai_luong in zip(ax, ("(a) Độ cao", "(b) Tốc độ không khí", "(c) Cánh lái", "(d) Ga", "(e) Công suất"),
                                 (r"$h$ (m)", r"$V_a$ (m/s)", r"$\delta_e$, $\delta_a$ (°)", r"$\delta_t$", "$P$ (W)")):
    kieu_hinh.nhan_trong(truc, nhan)
    truc.set_ylabel(dai_luong)
for i, cho, so_cot in ((2, "upper right", 2), (3, "lower right", 2), (4, "upper right", 4)):
    kieu_hinh.khung(ax[i].legend(loc=cho, ncol=so_cot, fontsize=7.0))
kieu_hinh.dau_phay(*(truc.yaxis for truc in ax))
ax[4].set_xlim(0.0, Tend)
ax[4].set_xlabel(r"Thời gian $t$ (s)")
fig.align_ylabels(ax)
kieu_hinh.luu(fig, os.path.join(ROOT, f"results/check{HAU_TO}.png"))

if vp.hong and not (CHO_PHEP_HONG or abs(WN - 15.0) < 1e-9):
    sys.exit(1)
