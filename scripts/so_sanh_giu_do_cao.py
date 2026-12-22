"""So sánh các phương án giữ độ cao và tốc độ (sim/giu_do_cao.py) trên bộ linh kiện A.

Yêu cầu đặt trước (docs/KE_HOACH.md mục 1): khi đã bỏ hết giới hạn linh kiện thì 0 lần thất bại. Cùng bài bay, mức khó,
chuỗi gió và định nghĩa thất bại với scripts/so_sanh_bo_linh_kien.py.

    python scripts/so_sanh_giu_do_cao.py <phần>    # phần: khóa của PHAN; ghi results/giu_do_cao/<phần>.md, .json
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
from scripts.so_sanh_bo_linh_kien import (DT, E_CHI, E_H, EMSP1, GIO, H0, MUC, ROOT, T_ALPHA, TEND, V, f, lenh)  # noqa: E402
from sim import kich_ban                                            # noqa: E402
from sim.bo_linh_kien import tao_uav                                # noqa: E402
from sim.gio import Gio                                             # noqa: E402
from sim.giu_do_cao import PHUONG_AN                                # noqa: E402
from sim.tai_lap import dong_md                                     # noqa: E402
from y_tuong._chung import _thay_the                                # noqa: E402

BO_HET, TRE = {**GA_LON, **GA_NHANH, **CANH}, {"actuators.delay_servo": 0.07}
# phần: (tên, khung [kg], ghi đè, ga và nguồn không giới hạn). Bộ lái luôn thiết kế theo trễ bằng 0; trễ chỉ có trong mô hình.
PHAN = {"bo_het_11": ("bỏ hết giới hạn linh kiện, 16,65 kg", 11.0, BO_HET, True), "du_11": ("đủ giới hạn, 16,65 kg", 11.0, {}, False),
        "tre_11": ("đủ giới hạn, 16,65 kg, trễ servo 0,07 s", 11.0, TRE, False),
        "bo_het_8": ("bỏ hết giới hạn linh kiện, 13,65 kg", 8.0, BO_HET, True), "du_8": ("đủ giới hạn, 13,65 kg", 8.0, {}, False)}


def mot_lan(a):
    ban, pa, kb, i, gio, seed = a
    _, khung, ov, lon = PHAN[ban]
    m = tao_uav("A", khung, dt=DT, them=ov, gioi_han_nguon=not lon)
    c = lenh(*MUC[kb][i])
    with _thay_the(PHUONG_AN[pa], EMSP1):
        L, info = kich_ban.chay(m, lenh=c, Tend=TEND, Va0=V, h0=H0, gio=Gio(gio, Tend=TEND + 1, dt=DT, seed=seed, V=V), wn_th=9.0)
    C, n = info["C"], len(L["t"])
    s = lambda v: float(np.sum(v) * DT)
    e = np.array([L["chi"][k] - c(L["t"][k])["chi"] for k in range(max(n - 500, 0), n)])
    r = dict(ban=ban, pa=pa, kb=kb, muc=i, gio=gio, seed=seed, mat_ks=info["t_hong"] is not None,
             eh=float(np.max(np.abs(L["h"] - L["h_c"]))), eh_rms=float(np.sqrt(np.mean((L["h"] - L["h_c"]) ** 2))),
             ev_rms=float(np.sqrt(np.mean((L["Va"] - V) ** 2))), va_min=float(np.min(L["Va"])),
             echi=float(np.degrees(np.max(np.abs(np.arctan2(np.sin(e), np.cos(e)))))),
             t_alpha=s((L["alpha"] > C["alpha"][1]) | (L["alpha"] < C["alpha"][0])),
             alpha_max=float(np.degrees(np.max(L["alpha"]))), t_de=s(L["sat_e"]), t_ga_max=s(L["dt_cmd"] >= 0.999),
             t_toc_ga=s(L["rate_t"]), de_rung=float(np.degrees(np.mean(np.abs(np.diff(L["de"]))) / DT)))
    r["ly_do"] = [t for t, b in (("mất kiểm soát", r["mat_ks"]), ("độ cao", r["eh"] > E_H), ("hướng", r["echi"] > E_CHI),
                                 ("góc tấn", r["t_alpha"] > T_ALPHA)) if b]
    r["that_bai"] = bool(r["ly_do"])
    return r


def main():
    phan = sys.argv[1]
    BAN = {phan: PHAN[phan]}
    viec = [(b, p, kb, i, g, s) for b in BAN for p in PHUONG_AN for kb in MUC for i in (1, 2) for g, s in GIO]
    with Pool(os.cpu_count()) as p:
        R = p.map(mot_lan, viec, chunksize=1)
    chon = lambda **k: [r for r in R if all(r[a] == b for a, b in k.items())]
    md = ["# So sánh các phương án giữ độ cao và tốc độ (tạo bởi scripts/so_sanh_giu_do_cao.py)", "",
          f"Bộ A, {PHAN[phan][0]}. Mức khó 2 và 3, 24 lần bay cho mỗi phương án. "
          "Kênh ngang giống nhau. Yêu cầu đặt trước: bỏ hết giới hạn linh kiện thì 0 lần thất bại.", ""]
    for b in BAN:
        md += [f"## {PHAN[b][0][0].upper() + PHAN[b][0][1:]}", "",
               "| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) "
               "| Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for p in PHUONG_AN:
            q = chon(ban=b, pa=p)
            g = lambda k, h=np.median, n=1: f(float(h([r[k] for r in q])), n)
            ld = {}
            for r in q:
                for t in r["ly_do"]:
                    ld[t] = ld.get(t, 0) + 1
            md.append(f"| {p} | **{sum(r['that_bai'] for r in q)}** | {', '.join(f'{t} {n}' for t, n in ld.items()) or '—'} | "
                      f"{g('eh')}; {g('eh', np.max)} | {g('eh_rms')} | {g('ev_rms')} | {g('alpha_max', np.max)} | {g('t_alpha', np.max, 2)} | "
                      f"{g('t_de', np.max, 2)} | {g('de_rung', np.median, 0)} |")
        md += ["", "Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).", "",
               "| Bài bay, mức | " + " | ".join(PHUONG_AN) + " |", "|---|" + "---|" * len(PHUONG_AN)]
        for kb in MUC:
            for i in (1, 2):
                o = []
                for p in PHUONG_AN:
                    q = chon(ban=b, pa=p, kb=kb, muc=i)
                    o.append(f"{f(np.median([r['eh'] for r in q if r['gio'] != 'khong']))} ({f([r['eh'] for r in q if r['gio'] == 'khong'][0])})")
                md.append(f"| {kb}, {i + 1} | " + " | ".join(o) + " |")
        md.append("")
    md += dong_md([1, 2, 3], ["Gió: không gió và mil_vua", f"Mỗi lần bay {f(TEND, 0)} s, dt = {f(DT, 2)} s; tổng {len(R)} lần"])
    os.makedirs(os.path.join(ROOT, "results", "giu_do_cao"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "giu_do_cao", phan + ".md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(ROOT, "results", "giu_do_cao", phan + ".json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
