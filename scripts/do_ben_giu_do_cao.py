"""Độ bền của hai vòng giữ độ cao đã duyệt (docs/GIU_DO_CAO.md) và đối chứng từng giới hạn. Bộ A, khung 11 kg.

    python scripts/do_ben_giu_do_cao.py sai_lech <lqi|bm> <bo_het|du>   mô hình bay khác mô hình dùng để thiết kế
    python scripts/do_ben_giu_do_cao.py toc_do <22|28|30> <bo_het|du>   đổi tốc độ khi đang bay, có cả hạ độ cao
    python scripts/do_ben_giu_do_cao.py gioi_han <lqi|bm>               10 chuỗi gió, bỏ lần lượt từng giới hạn
    python scripts/do_ben_giu_do_cao.py gio_deu <bo_het|du>             gió đều 0, 5, 10 m/s thổi ngang khi rẽ chữ S và leo

Mỗi lệnh ghi results/do_ben_giu_do_cao/<tên>.md và .json. Thất bại: như scripts/so_sanh_bo_linh_kien.py.
"""
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
warnings.simplefilter("ignore")
from scripts.doi_chung_gioi_han import CANH, GA_LON, GA_NHANH       # noqa: E402
from scripts.so_sanh_bo_linh_kien import DT, E_CHI, E_H, EMSP1, G, H0, MUC, ROOT, T_ALPHA, TEND, f, lenh  # noqa: E402
from sim import kich_ban                                            # noqa: E402
from sim.bo_linh_kien import tao_uav                                # noqa: E402
from sim.gio import Gio                                             # noqa: E402
from sim.giu_do_cao import DocBMRe, DocLQI, DocLQILap, DocLQIMatDat # noqa: E402
from sim.mav import rot_v_to_b                                      # noqa: E402
from sim.tai_lap import dong_md                                     # noqa: E402
from sim.trim import trim                                           # noqa: E402
from y_tuong._chung import _thay_the                                # noqa: E402

KHUNG = 11.0
BO_HET = {**GA_LON, **GA_NHANH, **CANH}
BAN = {"bo_het": (BO_HET, True), "du": ({}, False)}
LAI = {"lqi": ("LQI", DocLQI), "bm": ("BM + bù rẽ", DocBMRe), "lqi_lap": ("LQI lập lịch theo tốc độ", DocLQILap)}
TEN_BAN = {"bo_het": "bỏ hết giới hạn linh kiện", "du": "đủ giới hạn"}


class _LQITau2(DocLQI):
    TAU_GIO = 2.0


class _LQITau10(DocLQI):
    TAU_GIO = 10.0


# chỉ dùng cho chế độ gio_deu
LAI_GIO = {"lqi": ("LQI (lọc gió 5 s)", DocLQI), "lqi_tau2": ("LQI, lọc gió 2 s", _LQITau2), "lqi_tau10": ("LQI, lọc gió 10 s", _LQITau10),
           "lqi_mat_dat": ("LQI cũ (u, w theo mặt đất)", DocLQIMatDat), "bm": ("BM + bù rẽ", DocBMRe)}
BAI_GIO = [("rẽ chữ S 30°", 30, 0.0), ("rẽ chữ S 45°", 45, 0.0), ("rẽ 30° + leo 3 m/s", 30, 3.0)]
# Sai lệch mô hình: nhân hệ số ngẫu nhiên đều trong khoảng. GIẢ ĐỊNH của nhóm, chưa có nguồn cho độ rộng khoảng.
SAI = {"longitudinal.C_L_alpha": 0.1, "longitudinal.C_m_alpha": 0.2, "longitudinal.C_m_delta_e": 0.2, "longitudinal.C_m_q": 0.2,
       "longitudinal.C_D_p": 0.2, "motor.C_T0": 0.05, "physical.mass": 0.05}
K_J = (1.0, 1.51)                                                   # [1; m/11], khoảng của config/hybrid.toml
N_MAU = 16
HANG_KHO = [("Leo 90 m", 2), ("Vừa rẽ vừa leo", 2)]
BO_TUNG = {"đủ giới hạn": ({}, False), "bỏ trần ga và nguồn": (GA_LON, True), "bỏ giới hạn tốc độ ga": (GA_NHANH, False),
           "bỏ giới hạn cánh lái": (CANH, False), "bỏ hết": (BO_HET, True)}
BAI_TD = [("rẽ 30°", 30, 0.0), ("leo 3 m/s", 0, 3.0), ("rẽ 30° + leo 3 m/s", 30, 3.0), ("hạ 3 m/s", 0, -3.0), ("rẽ 30° + hạ 3 m/s", 30, -3.0)]


def thiet_ke_theo(lop, P0):
    """Lớp bộ lái chỉ biết mô hình danh định P0 (và điểm cân bằng 25 m/s của P0), dù máy bay thật khác."""
    class Lai(lop):
        def __init__(self, P, t0, gh, wn_th=9.0):
            super().__init__(P0, trim(P0, 25.0), gh, wn_th=wn_th)
    return Lai


def lenh_toc_do(phi, leo, V):
    """Đổi tốc độ 25 -> V với 1 m/s² từ t = 3 s; từ t = 15 s mới rẽ, leo hoặc hạ 75 m."""
    w = G * np.tan(np.radians(phi)) / V
    T90 = (np.pi / 2) / w if w > 0 else 0.0

    def c(t):
        s, chi = t - 15.0, 0.0
        if w > 0 and s > 0:
            chi = w * s if s < T90 else max(np.pi / 2 - w * (s - T90), 0.0)
        dv = float(np.clip(t - 3.0, 0.0, abs(V - 25.0)))
        return dict(h=H0 + float(np.clip(max(s, 0.0) * leo, -75.0, 75.0)), Va=25.0 + np.sign(V - 25.0) * dv, chi=chi)
    return c


def bay(a):
    lai, ov, lon, sai, c, gio, seed, Vg, nhan = a
    P0 = tao_uav("A", KHUNG, dt=DT, them=ov).P
    m = tao_uav("A", KHUNG, dt=DT, them={**ov, **sai}, gioi_han_nguon=not lon)
    c = lenh(*c[1:]) if c[0] == "chuan" else lenh_toc_do(*c[1:])
    w = float(nhan.get("w_deu", 0.0))                                # gió đều thổi về hướng đông [m/s]
    if w:                                                           # xuất phát ở trạng thái cân bằng TRONG gió, không có bước gió ở t = 0
        dat_lai = m.reset

        def reset_trong_gio(*a_, **k_):
            t0 = dat_lai(*a_, **k_)
            m.x[3:6] = m.x[3:6] + rot_v_to_b(m.x[6], m.x[7], m.x[8]) @ np.array([0.0, w, 0.0])
            return t0
        m.reset = reset_trong_gio
    with _thay_the(thiet_ke_theo({**LAI, **LAI_GIO}[lai][1], P0), EMSP1):
        L, info = kich_ban.chay(m, lenh=c, Tend=TEND, Va0=25.0, h0=H0, wn_th=9.0,
                                gio=Gio(gio, Tend=TEND + 1, dt=DT, seed=seed, V=Vg, wind_ned=(0.0, w, 0.0)))
    C, n = info["C"], len(L["t"])
    s = lambda v: float(np.sum(v) * DT)
    e = np.array([L["chi"][k] - c(L["t"][k])["chi"] for k in range(max(n - 500, 0), n)])
    r = dict(nhan, lai=lai, gio=gio, seed=seed, mat_ks=info["t_hong"] is not None, eh=float(np.max(np.abs(L["h"] - L["h_c"]))),
             ev_rms=float(np.sqrt(np.mean((L["Va"] - L["Va_c"]) ** 2))),
             echi=float(np.degrees(np.max(np.abs(np.arctan2(np.sin(e), np.cos(e)))))),
             t_alpha=s((L["alpha"] > C["alpha"][1]) | (L["alpha"] < C["alpha"][0])), alpha_max=float(np.degrees(np.max(L["alpha"]))),
             t_de=s(L["sat_e"]), t_ga_max=s(L["dt_cmd"] >= 0.999), va_min=float(np.min(L["Va"])))
    r["ly_do"] = [t for t, b in (("mất kiểm soát", r["mat_ks"]), ("độ cao", r["eh"] > E_H), ("hướng", r["echi"] > E_CHI),
                                 ("góc tấn", r["t_alpha"] > T_ALPHA)) if b]
    r["that_bai"] = bool(r["ly_do"])
    return r


def hang(ten, q):
    ld = {}
    for r in q:
        for t in r["ly_do"]:
            ld[t] = ld.get(t, 0) + 1
    g = lambda k, h=np.median, n=1: f(float(h([r[k] for r in q])), n)
    return (f"| {ten} | **{sum(r['that_bai'] for r in q)}/{len(q)}** | {', '.join(f'{t} {n}' for t, n in ld.items()) or '—'} | {g('eh')}; {g('eh', np.max)} | "
            f"{g('ev_rms')} | {g('alpha_max', np.max)} | {g('t_de', np.max, 2)} | {g('t_ga_max', np.max, 2)} |")


DAU = ["| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | "
       "Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |", "|---|---|---|---|---|---|---|---|"]


def main():
    che_do, tham = sys.argv[1], sys.argv[2:]
    if che_do == "sai_lech":
        lai, ban = tham
        ov, lon = BAN[ban]
        rng = np.random.default_rng(2026)
        U = rng.uniform(-1, 1, (N_MAU, len(SAI) + 1))
        base = {**tao_uav("A", KHUNG).P}
        viec = []
        for j in range(N_MAU):
            sai = {k: float(base[k.split(".")[1]] if k != "physical.mass" else KHUNG) * (1 + d * U[j, i]) for i, (k, d) in enumerate(SAI.items())}
            sai["mass.k_J"] = float(np.interp(U[j, -1], (-1, 1), K_J))
            viec += [(lai, ov, lon, sai, ("chuan", *MUC[kb][i]), "mil_vua", 1 + j % 5, 25.0, dict(mau=j, nhom=f"{kb}, mức {i + 1}"))
                     for kb in MUC for i in (1, 2)]
        td = f"Mô hình sai lệch: {LAI[lai][0]}, {TEN_BAN[ban]}"
        mo = (f"{N_MAU} mẫu; hệ số nhân ngẫu nhiên đều trong ±: " + ", ".join(f"{k.split('.')[1]} {round(100 * v)} %" for k, v in SAI.items())
              + f"; k_J trong [{f(K_J[0])}; {f(K_J[1], 2)}]. Độ rộng khoảng là giả định của nhóm. Bộ lái chỉ biết mô hình danh định.")
    elif che_do == "toc_do":
        V, ban = float(tham[0]), tham[1]
        ov, lon = BAN[ban]
        viec = [(l, ov, lon, {}, ("td", phi, leo, V), g, s, V, dict(nhom=LAI[l][0], bai=b)) for l in LAI for b, phi, leo in BAI_TD
                for g, s in [("khong", 0), ("mil_vua", 1), ("mil_vua", 2), ("mil_vua", 3)]]
        td, mo = f"Đổi tốc độ 25 → {f(V, 0)} m/s, {TEN_BAN[ban]}", "Bài bay: " + "; ".join(b for b, _, _ in BAI_TD) + ". Mỗi bài một lần không gió, 3 chuỗi gió."
    elif che_do == "gio_deu":
        ban = tham[0]
        ov, lon = BAN[ban]
        viec = [(l, ov, lon, {}, ("chuan", phi, leo), g, s, 25.0, dict(nhom=f"{LAI_GIO[l][0]}; gió đều {f(w, 0)} m/s", bai=b, w_deu=w))
                for l in LAI_GIO for w in (0.0, 5.0, 10.0) for b, phi, leo in BAI_GIO
                for g, s in [("khong", 0), ("mil_vua", 1), ("mil_vua", 2), ("mil_vua", 3)]]
        td = f"Gió đều thổi ngang hướng xuất phát, {TEN_BAN[ban]}"
        mo = ("Bài bay: " + "; ".join(b for b, _, _ in BAI_GIO) + ". Mỗi bài một lần không gió rối, 3 chuỗi gió rối. Máy bay xuất phát ở trạng thái "
              "cân bằng trong gió. Lệnh hướng là hướng mũi, nên rẽ 90° đổi gió ngang thành gió dọc.")
    else:
        lai = tham[0]
        viec = [(lai, ov, lon, {}, ("chuan", *MUC[kb][i]), g, s, 25.0, dict(nhom=b, bai=f"{kb}, mức {i + 1}")) for b, (ov, lon) in BO_TUNG.items()
                for kb, i in HANG_KHO for g, s in [("khong", 0)] + [("mil_vua", s) for s in range(1, 11)]]
        td, mo = f"Bỏ từng giới hạn: {LAI[lai][0]}", "Hai bài khó nhất: leo 4,5 m/s; nghiêng 45° + leo 4,5 m/s. Mỗi bài một lần không gió, 10 chuỗi gió."
    with Pool(os.cpu_count()) as p:
        R = p.map(bay, viec, chunksize=1)
    nhom = list(dict.fromkeys(r["nhom"] for r in R))
    md = [f"# {td} (tạo bởi scripts/do_ben_giu_do_cao.py)", "", f"Bộ A, 16,65 kg. {mo}", "", *DAU]
    md += [hang(n, [r for r in R if r["nhom"] == n]) for n in nhom]
    if che_do == "sai_lech":
        md += [hang("**Tất cả**", R)]
    else:
        md += ["", "## Theo bài bay", "", *DAU] + [hang(f"{n}: {b}", [r for r in R if r["nhom"] == n and r["bai"] == b])
                                                   for n in nhom for b in dict.fromkeys(r["bai"] for r in R)]
    if che_do == "gioi_han":
        k = lambda r: (r["bai"], r["gio"], r["seed"])
        X = {n: {k(r): r["that_bai"] for r in R if r["nhom"] == n} for n in nhom}
        goc = [q for q, b in X["đủ giới hạn"].items() if b]
        md += ["", "## Ghép cặp cùng chuyến bay, cùng chuỗi gió", "", f"{len(goc)} chuyến thất bại khi đủ giới hạn. Trong đó, số chuyến hết thất bại khi:", ""]
        md += [f"- {n}: {sum(not X[n][q] for q in goc)}" for n in nhom[1:]]
    ten = "_".join([che_do, *tham])
    md += dong_md(sorted({r["seed"] for r in R if r["seed"]}), [f"Mỗi lần bay {f(TEND, 0)} s, dt = {f(DT, 2)} s; tổng {len(R)} lần"])
    d = os.path.join(ROOT, "results", "do_ben_giu_do_cao")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, ten + ".md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(d, ten + ".json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
