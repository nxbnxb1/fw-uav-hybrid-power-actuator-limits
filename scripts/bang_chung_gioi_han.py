"""Bằng chứng có đối chứng: giới hạn nào làm phương pháp thông thường (LQI, docs/GIU_DO_CAO.md) thất bại. Khung 11 kg.

    python scripts/bang_chung_gioi_han.py ngan <bài 0..5> <mil_vua|mil_manh>   90 s, bộ A, 10 chuỗi gió
    python scripts/bang_chung_gioi_han.py dai <A|B> <SOC đầu, %>               600 s, leo hạ lặp lại, ắc quy vơi dần
    python scripts/bang_chung_gioi_han.py kha_nang                             khả năng leo ổn định theo góc nghiêng (tính tĩnh)

Mỗi chuyến bay được bay lại trên đúng chuỗi gió đó khi bỏ từng giới hạn. Thất bại chấm bằng sim/cham_that_bai.py: lệch độ cao > 20 m,
sai hướng > 15° ở 5 s cuối, góc tấn ngoài bao bay > 0,5 s trong 90 s, hoặc mất kiểm soát.
"""
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
warnings.simplefilter("ignore")
from scipy.optimize import least_squares                            # noqa: E402

from scripts.doi_chung_gioi_han import CANH, GA_LON, GA_NHANH       # noqa: E402
from scripts.so_sanh_bo_linh_kien import DT, EMSP1, G, H0, ROOT, V, f, lenh  # noqa: E402
from sim import kich_ban                                            # noqa: E402
from sim.bo_linh_kien import tao_uav                                # noqa: E402
from sim.cham_that_bai import cham                                  # noqa: E402
from sim.gio import Gio                                             # noqa: E402
from sim.giu_do_cao import DocLQI                                   # noqa: E402
from sim.kiem_gioi_han import gop_hong, kiem, tom_tat_hong           # noqa: E402
from sim.tai_lap import dong_md                                     # noqa: E402
from y_tuong._chung import _thay_the                                # noqa: E402
from y_tuong.ems_ba_vong_p1 import EMSBaVongP1                      # noqa: E402

KHUNG = 11.0
BAI = [(30, 3.0), (45, 3.0), (45, 0.0), (0, 3.0), (0, 4.5), (45, 4.5)]       # (góc nghiêng [độ], tốc độ leo [m/s])
# tên: (ghi đè, bỏ giới hạn công suất nguồn)
NGAN = {"đủ giới hạn": ({}, False), "bỏ giới hạn nguồn": ({}, True), "bỏ trần ga": (GA_LON, False), "bỏ giới hạn cánh lái": (CANH, False),
        "bỏ ga, tốc độ ga, nguồn": ({**GA_LON, **GA_NHANH}, True), "bỏ hết": ({**GA_LON, **GA_NHANH, **CANH}, True)}
DAI = {k: NGAN[k] for k in ("đủ giới hạn", "bỏ giới hạn nguồn", "bỏ hết")}


class EMSDai(EMSBaVongP1):
    """EMS bài 44 với điểm đặt SOC = soc_max: ắc quy vơi thì pin nhiên liệu chạy tối đa để nạp lại."""

    def __init__(self, pt):
        super().__init__(pt, k_soc=pt.fc.i_max / 0.10)


def lenh_dai(t):
    """Chu kỳ 200 s: leo 180 m với 3 m/s, bay bằng 40 s, hạ 180 m với 3 m/s, bay bằng 40 s. Mỗi lần bay bằng đổi hướng 90°
    ở tốc độ ứng với nghiêng 30°. Nhiệm vụ giả định của nhóm; độ cao leo lấy theo đường P3 của docs/KE_HOACH.md."""
    n, s = divmod(t, 200.0)
    h = 3.0 * min(s, 60.0) if s < 100 else 180.0 - 3.0 * min(s - 100.0, 60.0)
    w = G * np.tan(np.radians(30.0)) / V
    chi = min(max(s - 65.0, 0.0) * w, np.pi / 2) - min(max(s - 165.0, 0.0) * w, np.pi / 2)
    return dict(h=H0 + h, Va=V, chi=chi)


def bay(a):
    bo, ban, bans, c, T, ems, soc0, gio, seed, nhan = a
    ov, bo_nguon = bans[ban]
    m = tao_uav(bo, KHUNG, dt=DT, them={**ov, **({"battery.soc0": soc0} if soc0 else {})}, gioi_han_nguon=not bo_nguon)
    c = lenh_dai if c is None else lenh(*c)
    with _thay_the(DocLQI, ems):
        L, info = kich_ban.chay(m, lenh=c, Tend=T, Va0=V, h0=H0, gio=Gio(gio, Tend=T + 1, dt=DT, seed=seed, V=V), wn_th=9.0)
    C, n = info["C"], len(L["t"])
    s = lambda v: float(np.sum(v) * DT)
    e = np.array([L["chi"][k] - c(L["t"][k])["chi"] for k in range(max(n - 500, 0), n)])
    echi = float(np.degrees(np.max(np.abs(np.arctan2(np.sin(e), np.cos(e))))))
    c = cham(L["t"], L["h"], L["h_c"], L["alpha"], C["alpha"], phi=L["phi"], mat_ks=info["t_hong"] is not None, sai_huong_cuoi=echi)
    r = dict(nhan, ban=ban, gio=gio, seed=seed, mat_ks=info["t_hong"] is not None, eh=c["eh"], t_hong=c["t_hong"],
             echi=echi, t_alpha=c["t_alpha"], alpha_max=float(np.degrees(np.max(L["alpha"]))),
             va_min=float(np.min(L["Va"])), t_de=s(L["sat_e"]), t_ga_max=s(L["dt_cmd"] >= 0.999), t_ga_cat=s(L["pwr_lim"]),
             soc_min=float(np.min(L["soc"])), soc_cuoi=float(L["soc"][-1]),
             hong_datasheet=tom_tat_hong(kiem(L, bo=bo)), ly_do=c["ly_do"], that_bai=c["that_bai"])
    return r


def can_bang_re(P, Va, phi, leo=None, ga=1.0):
    """Bay đều ở tốc độ Va, góc nghiêng phi [độ]. leo=None: giữ ga cho trước, tìm tốc độ leo ổn định (ga = 1: leo nhanh nhất); cho leo [m/s]: tìm ga cần.
    Trả về dict(leo, ga, de [độ], alpha [độ], du); không xét giới hạn cánh lái và ga."""
    from scripts.phuong_an_qua_tai import luc_mo_men, trang_thai
    from sim.mav import derivatives

    def phan_du(z):
        a, be, th, de, da, dr, y = z
        gt, vz = (ga, y) if leo is None else (y, leo)
        x = trang_thai(Va, a, be, th, np.radians(phi))
        fm, _ = luc_mo_men(P, x, (de, da, dr, gt), 0.0)
        xd = derivatives(P, x, fm)
        return np.concatenate([xd[3:6], xd[9:12], [-xd[2] - vz]])
    s = least_squares(phan_du, [0.1, 0.0, 0.25, -0.3, 0.0, 0.0, 3.0 if leo is None else 0.6], xtol=1e-12, ftol=1e-12, gtol=1e-12)
    return dict(leo=float(s.x[6]) if leo is None else float(leo), ga=float(ga) if leo is None else float(s.x[6]), de=float(np.degrees(s.x[3])),
                alpha=float(np.degrees(s.x[0])), du=float(np.max(np.abs(s.fun))))


def kha_nang():
    """Tốc độ leo ổn định lớn nhất ở ga = 1, 25 m/s theo góc nghiêng, và cánh lái độ cao cần khi đó."""
    R = {}
    for k in (8.0, 11.0):
        P = tao_uav("A", k).P
        for phi in (0, 20, 30, 45):
            r = can_bang_re(P, V, phi)
            R[f"{k}_{phi}"] = dict(khung=k, phi=phi, leo=r["leo"], de=r["de"], alpha=r["alpha"], du=r["du"])
    md = ["# Khả năng leo ổn định theo góc nghiêng (tạo bởi scripts/bang_chung_gioi_han.py kha_nang)", "",
          "Bộ A, 25 m/s, ga = 1, bus 44,4 V, không gió. Tính ở trạng thái cân bằng, không xét giới hạn cánh lái (giới hạn 27,5°).", "",
          "| Khung (kg) | Góc nghiêng (°) | Leo lớn nhất (m/s) | Cánh lái độ cao cần (°) | Góc tấn (°) | Phần dư |", "|---|---|---|---|---|---|"]
    md += [f"| {f(r['khung'], 0)} | {r['phi']} | {f(r['leo'], 2)} | {f(r['de'])} | {f(r['alpha'])} | {r['du']:.0e} |" for r in R.values()]
    return md, list(R.values())


def main():
    che_do, tham = sys.argv[1], sys.argv[2:]
    if che_do == "kha_nang":
        md, R = kha_nang()
    else:
        if che_do == "ngan":
            i, gio = int(tham[0]), tham[1]
            phi, leo = BAI[i]
            bans, T = NGAN, 90.0
            viec = [("A", b, bans, (phi, leo), T, EMSP1, None, gio, s, {}) for b in bans for s in range(1, 11)]
            td = f"Nghiêng {phi}°, leo {f(leo)} m/s, gió {gio}"
            mo = "Bộ A, 16,65 kg, 10 chuỗi gió."
        else:
            bo, soc = tham[0], float(tham[1]) / 100
            bans, T = DAI, 600.0
            viec = [(bo, b, bans, None, T, EMSDai, soc, g, s, {}) for b in bans for g, s in [("khong", 0)] + [("mil_vua", s) for s in (1, 2, 3)]]
            td = f"Bay dài 600 s, bộ {bo}, ắc quy bắt đầu ở {tham[1]} %"
            mo = "Khung 11 kg. Ba lần leo và hạ 180 m với 3 m/s. Một lần không gió, 3 chuỗi gió. Ắc quy không được xả dưới 30 %."
        with Pool(os.cpu_count()) as p:
            R = p.map(bay, viec, chunksize=1)
        md = [f"# {td} (tạo bởi scripts/bang_chung_gioi_han.py)", "", mo, "",
              "| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | "
              "Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for b in bans:
            q = [r for r in R if r["ban"] == b]
            ld = {}
            for r in q:
                for t in r["ly_do"]:
                    ld[t] = ld.get(t, 0) + 1
            g = lambda k, h=np.max, n=1, hs=1: f(float(h([r[k] for r in q])) * hs, n)
            md.append(f"| {b} | **{sum(r['that_bai'] for r in q)}/{len(q)}** | {', '.join(f'{t} {n}' for t, n in ld.items()) or '—'} | {g('eh', np.median)}; {g('eh')} | "
                      f"{g('alpha_max')} | {g('va_min', np.min)} | {g('t_de')} | {g('t_ga_max')} | {g('t_ga_cat')} | {g('soc_min', np.min, 1, 100)} |")
        X = {b: {(r["gio"], r["seed"]): r["that_bai"] for r in R if r["ban"] == b} for b in bans}
        goc = [k for k, v in X["đủ giới hạn"].items() if v]
        md += ["", f"Ghép cặp: {len(goc)} chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: "
               + ("; ".join(f"{b} {sum(not X[b][k] for k in goc)}" for b in list(bans)[1:]) if goc else "—") + ".", ""]
        md += ["Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): "
               + gop_hong([r["hong_datasheet"] for r in R if r["ban"] == "đủ giới hạn"]) + ".", ""]
        md += dong_md(sorted({r["seed"] for r in R if r["seed"]}), [f"Mỗi lần bay {f(T, 0)} s, dt = {f(DT, 2)} s; tổng {len(R)} lần"])
    d = os.path.join(ROOT, "results", "bang_chung")
    os.makedirs(d, exist_ok=True)
    ten = "_".join([che_do, *tham])
    with open(os.path.join(d, ten + ".md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(d, ten + ".json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
