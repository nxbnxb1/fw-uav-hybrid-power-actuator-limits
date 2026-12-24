"""So sánh nhẹ các bộ linh kiện A, B với hai khối lượng khung (docs/KE_HOACH.md mục 1 và 6).

Câu hỏi: bộ nào, khối lượng nào hợp với đề tài: bay bình thường còn dư, khó dần thì chạm giới hạn cánh lái và nguồn.
Tiêu chí và ngưỡng ghi ở TIEU_CHI, đặt trước khi chạy. Lần bay thất bại được tính vào kết quả, không bị loại.

    python scripts/so_sanh_bo_linh_kien.py      # ghi results/bo_linh_kien.md, results/bo_linh_kien.json
"""
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
warnings.simplefilter("ignore")
from scripts.phuong_an_qua_tai import can_bang                      # noqa: E402  trim rẽ đều, cận rộng
from sim import kich_ban                                            # noqa: E402
from sim.autopilot import Autopilot                                 # noqa: E402
from sim.cham_that_bai import E_CHI, E_H, T_ALPHA                    # noqa: E402  (một bộ ngưỡng cho mọi thí nghiệm)
from sim.bo_linh_kien import tao_uav                                # noqa: E402
from sim.gio import Gio                                             # noqa: E402
from sim.kiem_gioi_han import kiem                                  # noqa: E402
from sim.tai_lap import dong_md                                     # noqa: E402
from sim.trim import trim                                           # noqa: E402
from y_tuong._chung import _thay_the                                # noqa: E402
from y_tuong.ems_ba_vong_p1 import EMSBaVongP1                      # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
V, H0, TEND, DT, G = 25.0, 150.0, 90.0, 0.01, 9.81
CAU_HINH = [("A", 8.0), ("A", 11.0), ("B", 8.0), ("B", 11.0), ("goc", 11.0)]
TEN = {("A", 8.0): "A, khung 8 kg", ("A", 11.0): "A, khung 11 kg", ("B", 8.0): "B, khung 8 kg",
       ("B", 11.0): "B, khung 11 kg", ("goc", 11.0): "bộ cũ (H-500)"}
# mức khó: (góc nghiêng ứng với tốc độ rẽ [độ], tốc độ leo [m/s])
MUC = {"Rẽ hình chữ S": [(20, 0.0), (30, 0.0), (45, 0.0)], "Leo 90 m": [(0, 1.5), (0, 3.0), (0, 4.5)],
       "Vừa rẽ vừa leo": [(20, 1.5), (30, 3.0), (45, 4.5)]}
GIO = [("khong", 0), ("mil_vua", 1), ("mil_vua", 2), ("mil_vua", 3)]
# Thất bại (nhóm đặt trước khi chạy): một trong các điều sau.
TIEU_CHI = dict(cao_de=0.8, cao_fc=0.8)     # bay bằng và rẽ 30° dùng không quá 80 % cánh lái độ cao và 80 % pin nhiên liệu


class BoLai(Autopilot):
    """Bộ mốc BM, hệ số ở 25 m/s, ωn = 9 rad/s, tự nâng ωn khi cần để kp_θ không đổi dấu (results/chan_doan_kp_theta.md)."""

    def __init__(self, P, t0, gh, wn_th=9.0):
        super().__init__(P, t0, gh, wn_th=wn_th, tu_bao_ve_wn=True)


class EMSP1(EMSBaVongP1):
    """EMS ba vòng của bài 44. Khác bản y_tuong: dải tỉ lệ SOC 0,10 tính theo dòng tối đa của từng stack, và điểm đặt SOC
    chọn để lúc đầu pin nhiên liệu cấp đúng tải bay bằng (không chạy sẵn ở công suất tối đa, vốn che mất giới hạn tốc độ
    tăng dòng)."""

    def __init__(self, pt):
        k = pt.fc.i_max / 0.10
        super().__init__(pt, k_soc=k, soc_ref=min(pt.bat.soc + pt.fc.i / k, pt.prm.soc_max))


def lenh(phi_deg, leo):
    w = G * np.tan(np.radians(phi_deg)) / V                         # rẽ phối hợp, BM Ch. 5
    T90 = (np.pi / 2) / w if w > 0 else 0.0

    def f(t):
        s = t - 10.0
        chi = 0.0
        if w > 0 and s > 0:                                         # rẽ phải 90° rồi rẽ trái 90° ngay sau đó
            chi = w * s if s < T90 else max(np.pi / 2 - w * (s - T90), 0.0)
        return dict(h=H0 + min(max(s, 0.0) * leo, 90.0), Va=V, chi=chi)
    return f


def mot_lan(a):
    bo, khung, kb, i, gio, seed = a
    phi, leo = MUC[kb][i]
    m = tao_uav(bo, khung, dt=DT)
    with _thay_the(BoLai, EMSP1):
        L, info = kich_ban.chay(m, lenh=lenh(phi, leo), Tend=TEND, Va0=V, h0=H0, gio=Gio(gio, Tend=TEND + 1, dt=DT, seed=seed, V=V),
                                wn_th=9.0)
    C, n = info["C"], len(L["t"])
    s = lambda x: float(np.sum(x) * DT)
    c = lenh(phi, leo)
    echi = np.array([L["chi"][k] - c(L["t"][k])["chi"] for k in range(max(n - 500, 0), n)])
    echi = np.degrees(np.max(np.abs(np.arctan2(np.sin(echi), np.cos(echi)))))
    r = dict(bo=bo, khung=khung, kb=kb, muc=i, gio=gio, seed=seed, mat_ks=info["t_hong"] is not None,
             eh=float(np.max(np.abs(L["h"] - L["h_c"]))), eh_rms=float(np.sqrt(np.mean((L["h"] - L["h_c"]) ** 2))), echi=float(echi),
             t_alpha=s((L["alpha"] > C["alpha"][1]) | (L["alpha"] < C["alpha"][0])), va_min=float(np.min(L["Va"])),
             de_max=float(np.degrees(np.max(np.abs(L["de"])))), phi_max=float(np.degrees(np.max(np.abs(L["phi"])))),
             t_de=s(L["sat_e"]), t_da=s(L["sat_a"]), t_toc_de=s(L["rate_e"]), t_toc_da=s(L["rate_a"]), t_toc_ga=s(L["rate_t"]),
             t_ga_cat=s(L["pwr_lim"]), t_ga_max=s(L["dt_cmd"] >= 0.999), t_fc_max=s(L["i_fc"] >= 0.995 * C["i_fc"][1]),
             t_thieu=s(L["short"] > 1e-6), soc_cuoi=float(L["soc"][-1]), v_sc_min=float(np.min(L["v_sc"])),
             p_mot_max=float(np.max(L["P_mot"])), hong_datasheet=[v["ten"] for v in kiem(L, bo=bo).hong])
    r["that_bai"] = bool(r["mat_ks"] or r["eh"] > E_H or r["echi"] > E_CHI or r["t_alpha"] > T_ALPHA or r["t_thieu"] > 0)
    # chạm giới hạn đáng kể: cộng dồn quá 0,1 s (cùng ngưỡng T_GH của sim/re_goc.py)
    r["cham_canh"] = r["t_de"] + r["t_da"] + r["t_toc_de"] + r["t_toc_da"] > 0.1
    r["cham_nguon"] = r["t_ga_cat"] + r["t_ga_max"] + r["t_fc_max"] > 0.1
    return r


def tinh_trim(bo, khung):
    m = tao_uav(bo, khung)
    m.reset(Va=V)
    P, dmax, pmax, e, pav = m.P, m.P["delta_max_deg"], m.fc.p_max, m.bus["eta_conv"], m.bus["p_avionics"]
    d = dict(m=P["mass"], WS=P["mass"] / P["S"], k_J=m.H["mass"]["k_J"], p_max=pmax)
    z = None
    for phi in (0, 30, 45):
        t = can_bang(P, V, np.radians(phi), 0.0, z)
        z = t["z"]
        d[f"de{phi}"], d[f"fc{phi}"], d[f"res{phi}"] = float(np.degrees(t["de"])), (t["P_motor"] + pav) / e / pmax, t["res"]
    # leo lớn nhất ở 25 m/s: chỉ bằng pin nhiên liệu, và ở ga = 1
    def can(vz):
        t = trim(P, V, np.arcsin(vz / V))
        return (t["aux"]["V_in"] * t["aux"]["i_m"] + pav) / e, t["u"][3], t["residual"]
    leo_fc = leo_ga = 0.0
    for vz in np.arange(0.0, 8.001, 0.05):
        p, ga, res = can(vz)
        if res > 1e-6 or ga >= 0.9999:
            break
        leo_ga = vz
        if p <= pmax:
            leo_fc = vz
    d["leo_fc"], d["leo_ga"] = float(leo_fc) if d["fc0"] <= 1 else float("nan"), float(leo_ga)
    # dự trữ ổn định vòng chúc ngóc ở 25 m/s, trễ danh định (cách của scripts/du_tru_on_dinh.py)
    ap = BoLai(P, trim(P, V), dict(phi_max=1.0, theta_max=1.0))
    k = 0.5 * P["rho"] * V ** 2 * P["c"] * P["S"] / P["Jy"]
    a1, a2, a3 = -k * P["C_m_q"] * P["c"] / (2 * V), -k * P["C_m_alpha"], k * P["C_m_delta_e"]
    w = np.logspace(-1, 3, 100000)
    s = 1j * w
    lv = np.exp(-s * P["delay_servo"]) * a3 * (ap.kp_th + ap.kd_th * s) / (s ** 2 + a1 * s + a2)
    i = np.where(np.diff(np.sign(np.abs(lv) - 1)))[0]
    d["pm"] = float(np.degrees(np.unwrap(np.angle(lv))[i[-1]]) + 180) if len(i) else float("nan")
    d["dat1"] = bool(max(abs(d["de0"]), abs(d["de30"])) <= TIEU_CHI["cao_de"] * dmax and max(d["fc0"], d["fc30"]) <= TIEU_CHI["cao_fc"])
    return d


def f(x, n=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{n}f}".replace(".", ",").replace("-", "−")


def main():
    T = {c: tinh_trim(*c) for c in CAU_HINH}
    viec = [(*c, kb, i, g, s) for c in CAU_HINH for kb in MUC for i in range(3) for g, s in GIO]
    with Pool(os.cpu_count()) as p:
        R = p.map(mot_lan, viec, chunksize=1)
    chon = lambda c, **k: [r for r in R if (r["bo"], r["khung"]) == c and all(r[a] == b for a, b in k.items())]
    md = ["# So sánh bộ linh kiện và khối lượng (tạo bởi scripts/so_sanh_bo_linh_kien.py)", "",
          "Lần chạy nhẹ để chọn bộ linh kiện ([docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 1, 6). Cùng bộ mốc BM (ωn = 9 rad/s, tự nâng "
          "để kp_θ không đổi dấu), cùng EMS ba vòng của bài 44, cùng chuỗi gió. Khung 8 kg là giả định của nhóm.", "",
          "## 1. Trạng thái cân bằng ở 25 m/s", "",
          "| Đại lượng | " + " | ".join(TEN[c] for c in CAU_HINH) + " |", "|---|" + "---|" * len(CAU_HINH)]
    hang = [("Khối lượng (kg)", "m", 2, 1), ("Tải cánh (kg/m²)", "WS", 1, 1), ("Cánh lái độ cao, bay bằng (°)", "de0", 1, 1),
            ("Cánh lái độ cao, rẽ 30° (°)", "de30", 1, 1), ("Cánh lái độ cao, rẽ 45° (°), giới hạn 27,5", "de45", 1, 1),
            ("Pin nhiên liệu, bay bằng (% định mức)", "fc0", 0, 100), ("Pin nhiên liệu, rẽ 30° (%)", "fc30", 0, 100),
            ("Pin nhiên liệu, rẽ 45° (%)", "fc45", 0, 100), ("Leo lớn nhất chỉ bằng pin nhiên liệu (m/s)", "leo_fc", 2, 1),
            ("Leo lớn nhất ở ga = 1 (m/s)", "leo_ga", 2, 1), ("Dự trữ pha vòng chúc ngóc (°)", "pm", 0, 1)]
    for ten, k, n, hs in hang:
        md.append(f"| {ten} | " + " | ".join(f(T[c][k] * hs, n) for c in CAU_HINH) + " |")
    md += ["", "## 2. Bay theo mức khó tăng dần", "",
           "Mỗi ô: **số lần thất bại / 4** (1 lần không gió, 3 chuỗi gió MIL vừa); C = số lần chạm giới hạn cánh lái, "
           "N = số lần chạm giới hạn nguồn hoặc ga (cộng dồn quá 0,1 s).", "",
           "| Bài bay | Mức | " + " | ".join(TEN[c] for c in CAU_HINH) + " |", "|---|---|" + "---|" * len(CAU_HINH)]
    for kb in MUC:
        for i, (phi, leo) in enumerate(MUC[kb]):
            ten = ", ".join(([f"nghiêng {phi}°"] if phi else []) + ([f"leo {f(leo)} m/s"] if leo else []))
            o = []
            for c in CAU_HINH:
                q = chon(c, kb=kb, muc=i)
                o.append(f"**{sum(r['that_bai'] for r in q)}/4**, C {sum(r['cham_canh'] for r in q)}, N {sum(r['cham_nguon'] for r in q)}")
            md.append(f"| {kb} | {ten} | " + " | ".join(o) + " |")
    md += ["", f"Thất bại khi: mất kiểm soát, hoặc lệch độ cao quá {f(E_H, 0)} m, hoặc sai hướng quá {f(E_CHI, 0)}° ở 5 s cuối, hoặc góc tấn "
           f"ngoài bao bay quá {f(T_ALPHA)} s, hoặc nguồn không cấp đủ tải. Các ngưỡng do nhóm đặt trước khi chạy.", "",
           "## 3. Thời gian ở giới hạn (s, trung vị 3 chuỗi gió; trong ngoặc: không gió)", "",
           "| Bài bay | Mức | Đại lượng | " + " | ".join(TEN[c] for c in CAU_HINH) + " |", "|---|---|---|" + "---|" * len(CAU_HINH)]
    for kb in MUC:
        for i in range(3):
            for ten, k in [("góc cánh lái độ cao", "t_de"), ("cánh liệng (góc + tốc độ)", None), ("ga bị nguồn cắt", "t_ga_cat"),
                           ("pin nhiên liệu ở mức tối đa", "t_fc_max"), ("lệch độ cao lớn nhất (m)", "eh")]:
                lay = (lambda r: r["t_da"] + r["t_toc_da"]) if k is None else (lambda r, k=k: r[k])
                o = []
                for c in CAU_HINH:
                    q = chon(c, kb=kb, muc=i)
                    o.append(f"{f(np.median([lay(r) for r in q if r['gio'] != 'khong']))} ({f([lay(r) for r in q if r['gio'] == 'khong'][0])})")
                md.append(f"| {kb} | {i + 1} | {ten} | " + " | ".join(o) + " |")
    md += ["", "## 4. Đối chiếu tiêu chí (đặt trước khi chạy)", "",
           "1. **Còn dư khi bay thường:** bay bằng và rẽ 30° dùng không quá 80 % cánh lái độ cao và 80 % pin nhiên liệu.",
           "2. **Mức dễ nhất, không gió, không chạm giới hạn cánh lái hay nguồn.**",
           "3. **Khó dần thì chạm cả hai loại giới hạn:** có lần chạm cánh lái và có lần chạm nguồn ở mức khó nhất.", "",
           "| | " + " | ".join(TEN[c] for c in CAU_HINH) + " |", "|---|" + "---|" * len(CAU_HINH)]
    dg = {}
    for c in CAU_HINH:
        de = [r for r in chon(c, muc=0, gio="khong")]
        kho = chon(c, muc=2)
        dg[c] = (T[c]["dat1"], not any(r["cham_canh"] or r["cham_nguon"] or r["that_bai"] for r in de),
                 any(r["cham_canh"] for r in kho) and any(r["cham_nguon"] for r in kho))
    for i in range(3):
        md.append(f"| Tiêu chí {i + 1} | " + " | ".join("đạt" if dg[c][i] else "**không**" for c in CAU_HINH) + " |")
    md.append("| Thất bại, mọi mức | " + " | ".join(f"{sum(r['that_bai'] for r in chon(c))}/{len(chon(c))}" for c in CAU_HINH) + " |")
    hd = sorted({(TEN[(r['bo'], r['khung'])], x) for r in R for x in r["hong_datasheet"]})
    md += ["", "Vượt mức hỏng theo datasheet: " + ("; ".join(f"{a}: {b}" for a, b in hd) if hd else "không lần nào") + ".",
           "", "Giới hạn của phép so: một bộ điều khiển, 3 chuỗi gió, chưa quét siêu tham số; chỉ dùng để chọn bộ linh kiện."]
    md += dong_md([1, 2, 3], ["Gió: không gió và mil_vua (Dryden, V = 25 m/s, h_ref mặc định)", f"Mỗi lần bay {f(TEND, 0)} s, dt = {f(DT, 2)} s; tổng {len(R)} lần"])
    with open(os.path.join(ROOT, "results", "bo_linh_kien.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(ROOT, "results", "bo_linh_kien.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(trim={TEN[c]: T[c] for c in CAU_HINH}, lan_bay=R), fh, ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
