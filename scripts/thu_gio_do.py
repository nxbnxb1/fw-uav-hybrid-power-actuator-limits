"""Gió đo thật so với Dryden khớp từ chính chuỗi đó (Issue #1 mục 3; P5 + P3 trong docs/GIO.md mục C).

Câu hỏi: với cùng cường độ σ và thang L khớp từ một chuỗi gió đo, bộ mốc chịu gió đo thật có khác so với chịu gió
Dryden không? Nếu kết quả của chuỗi đo nằm trong dải 5–95 % của nhiều chuỗi Dryden thì, cho kênh này, Dryden với tham số
khớp là đủ; nằm ngoài thì Dryden bỏ sót điều gì đó của gió thật.

Thiết kế:
    - Dữ liệu: data/gio_do/mhkit_uWind_80m.csv (gió ngang ở 80 m, 50 Hz, 10 phút; chỉ một kênh, xem data/gio_do/README.md).
    - Khớp Dryden kênh dọc theo hai cách (sim/gio_do.khop_dryden): thang tích phân, và khớp phổ trên dải 0,005–0,1 Hz.
    - Bộ mốc (y_tuong.bo_moc: BM Ch. 6, ωn = 9), nhiệm vụ chuẩn với lệnh y_tuong.LENH, 200 s.
    - Gió: chỉ kênh dọc trục thân (v = w = 0) cho mọi trường hợp, để so cùng một kênh:
        * chuỗi đo phát lại xuôi và đảo chiều thời gian (giả thiết Taylor, V = 25 m/s);
        * SEEDS chuỗi Dryden với (σ, L thang tích phân) và SEEDS chuỗi với (σ, L khớp phổ).
Ghi results/gio_do.md, results/gio_do_pho.png (phổ), results/gio_do.png (diễn biến theo thời gian).

    python scripts/thu_gio_do.py
"""
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from sim.gio import chuoi_dryden
from sim.gio_do import doc_csv, khop_dryden, khop_loc, loc_thong_thap, phat_lai, pho_dryden_u, ChuoiGio
from sim.kich_ban import chi_tieu
from sim.so_sanh import HUONG
from sim.tai_lap import dong_md
import y_tuong

FILE = os.path.join(ROOT, "data", "gio_do", "mhkit_uWind_80m.csv")
SEEDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]
V, TEND, DT = 25.0, 200.0, 0.01
LOAI = ("dryden_tp", "dryden_pho", "dryden_loc")
TEN_LOAI = {"dryden_tp": "Dryden (σ, L tích phân)", "dryden_pho": "Dryden (σ, L khớp phổ)",
            "dryden_loc": "Dryden khớp phổ + lọc thông thấp"}


def _gio(viec, k):
    kieu, seed = viec
    if kieu == "khong":
        return ChuoiGio(np.zeros((int(round(TEND / DT)) + 1, 3)), DT)
    if kieu in ("do", "do_dao"):
        return phat_lai(doc_csv(FILE), V=V, Tend=TEND, dt=DT, dao_chieu=(kieu == "do_dao"))
    s, L = (k["sigma"], k["L_tich_phan"]) if kieu == "dryden_tp" else (k["sigma_pho"], k["L_pho"])
    roi = chuoi_dryden((s, 0.0, 0.0), (L, 1.0, 1.0), V, TEND, DT, np.random.default_rng(seed))
    if kieu == "dryden_loc":                       # cùng chuỗi với dryden_pho, qua lọc thông thấp (khung máy bay)
        roi[:, 0] = loc_thong_thap(roi[:, 0], DT, k["f_c"] * V / k["U"])
    return ChuoiGio(roi, DT)


def _mot_lan(viec_k):
    viec, k = viec_k
    warnings.simplefilter("ignore")
    g = _gio(viec, k)
    L, info = y_tuong.bo_moc(g, lenh=y_tuong.LENH, Tend=TEND, dt=DT)
    giu = viec in (("do", 0), ("dryden_tp", SEEDS[0]))
    return viec, chi_tieu(L, info), info["t_hong"] is not None, (
        {kk: L[kk] for kk in ("t", "Va", "Va_c", "h", "h_c", "dt_app", "P_mot")} | {"gio_u": g.roi[:len(L["t"]), 0]}
        if giu else None)


def _f(x):
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (x if isinstance(x, str) else f"{x:.3g}")


def main():
    do = doc_csv(FILE)
    k = khop_dryden(do["u"], do["fs"])
    k["f_c"], k["d_chen"] = khop_loc(k)
    k_nho = {a: b for a, b in k.items() if a not in ("f", "S")}
    viec = [("khong", 0), ("do", 0), ("do_dao", 0)] + [(c, s) for c in LOAI for s in SEEDS]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        kq = {v: (ct, mk, log) for v, ct, mk, log in ex.map(_mot_lan, [(v, k_nho) for v in viec])}

    keys = [x for x in kq[("khong", 0)][0] if x != "mất kiểm soát (s)"]
    hang, ngoai = [], {c: [] for c in LOAI}
    for key in keys:
        o = [kq[("khong", 0)][0][key], kq[("do", 0)][0][key], kq[("do_dao", 0)][0][key]]
        x_do = [float(x) for x in o[1:3]]
        for c in LOAI:
            v = np.array([kq[(c, s)][0][key] for s in SEEDS], float)
            p5, p50, p95 = np.percentile(v, [5, 50, 95])
            pt = [float(np.mean(v < x) * 100 + 0.5 * np.mean(v == x) * 100) for x in x_do]
            o += [f"{_f(p50)} [{_f(p5)} – {_f(p95)}]", " / ".join(f"{p:.0f}" for p in pt)]
            if HUONG.get(key, 0) and np.ptp(v) > 0 and any(p < 5 or p > 95 for p in pt):
                ngoai[c].append(key)
        hang.append((key, o))
    n_mk = {c: sum(kq[(c, s)][1] for s in SEEDS) for c in LOAI}
    n_mk_do = int(kq[("do", 0)][1]) + int(kq[("do_dao", 0)][1])

    U = k["U"]
    md = ["# Gió đo thật so với Dryden khớp từ chính chuỗi đó (tạo bởi scripts/thu_gio_do.py)", "",
          "Issue #1 mục 3. Giải thích, giới hạn của dữ liệu: [docs/GIO_DO.md](../docs/GIO_DO.md). Dữ liệu: "
          "[data/gio_do/](../data/gio_do/README.md).", "",
          "## Chuỗi đo và tham số Dryden khớp", "",
          "| Đại lượng | Giá trị |", "|---|---|",
          f"| Gió trung bình U | {U:.2f} m/s |", f"| σu (sau khi trừ xu hướng tuyến tính) | {k['sigma']:.2f} m/s (cường độ rối {k['TI'] * 100:.0f} %) |",
          f"| Độ lệch (skewness), độ nhọn dư (kurtosis) | {k['lech']:.2f}; {k['nhon']:.2f} (Gauss: 0; 0) |",
          f"| Thang thời gian tích phân T (R cắt 0 sau {k['t_cat_0']:.1f} s) | {k['T']:.2f} s → Lu = U·T = {k['L_tich_phan']:.0f} m |",
          f"| Khớp phổ trên {k['f_khop'][0]:g}–{k['f_khop'][1]:g} Hz | σu = {k['sigma_pho']:.2f} m/s, Lu = {k['L_pho']:.0f} m |",
          f"| Lọc thông thấp bậc một khớp phần tần cao (0,005–2 Hz) | f_c = {k['f_c']:.2f} Hz ở điểm đo (= {k['f_c'] * V / U:.2f} Hz với máy bay); nếu do phong kế chén thì d = U/(2π f_c) = {k['d_chen']:.1f} m |",
          f"| Độ dài chuỗi đo theo quãng đường (Taylor) | {U * len(do['u']) / do['fs'] / 1000:.2f} km; máy bay {V:g} m/s đi hết trong {U * len(do['u']) / do['fs'] / V:.0f} s, sau đó phát bản phản chiếu |",
          "", "Phổ: [gio_do_pho.png](gio_do_pho.png). Diễn biến: [gio_do.png](gio_do.png).", "",
          "## Bộ mốc chịu gió đo và gió Dryden (chỉ kênh dọc)", "",
          f"Ô Dryden: trung vị [5 % – 95 %] qua {len(SEEDS)} chuỗi. Cột \"bách phân vị\": vị trí của chuỗi đo (xuôi / đảo chiều) trong "
          "phân bố Dryden; dưới 5 hoặc trên 95 là nằm ngoài dải thường gặp của Dryden.", "",
          "| Chỉ tiêu | Không gió | Đo, xuôi | Đo, đảo chiều | " + " | ".join(f"{TEN_LOAI[c]} | bách phân vị" for c in LOAI) + " |",
          "|---" * (4 + 2 * len(LOAI)) + "|"]
    md += [f"| {key} | " + " | ".join(_f(x) for x in o) + " |" for key, o in hang]
    md += ["", "## Kết luận tự động", "",
           f"- Mất kiểm soát: gió đo {n_mk_do}/2 lần; " + ", ".join(f"{TEN_LOAI[c]} {n_mk[c]}/{len(SEEDS)}" for c in LOAI) + "."]
    md += [f"- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của {TEN_LOAI[c]}: "
           + ("; ".join(ngoai[c]) if ngoai[c] else "không có") for c in LOAI]
    md += [
           "- Đây là MỘT chuỗi đo, một kênh, cảm biến có dấu hiệu lọc tần cao (docs/GIO_DO.md): chỉ là kiểm chứng ban đầu."]
    md += dong_md(seeds=SEEDS, them=[f"Chuỗi đo: data/gio_do/mhkit_uWind_80m.csv; V = {V:g} m/s; lệnh {y_tuong.TEN_LENH}; "
                                     f"bộ mốc ωn = {y_tuong.WN_BO_MOC:g}; Tend = {TEND:g} s; dt = {DT:g} s"])
    open(os.path.join(ROOT, "results", "gio_do.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 5))
    f, S = k["f"][1:], k["S"][1:]
    ax.loglog(f, S, lw=1, label="đo (Welch)")
    ax.loglog(f, pho_dryden_u(f, k["sigma"], k["L_tich_phan"], U), "--", label=f"Dryden σ {k['sigma']:.2f}, L {k['L_tich_phan']:.0f} m (tích phân)")
    ax.loglog(f, pho_dryden_u(f, k["sigma_pho"], k["L_pho"], U), ":", label=f"Dryden σ {k['sigma_pho']:.2f}, L {k['L_pho']:.0f} m (khớp phổ)")
    ax.loglog(f, pho_dryden_u(f, k["sigma_pho"], k["L_pho"], U) / (1 + (f / k["f_c"]) ** 2), "-.",
              label=f"khớp phổ + lọc thông thấp f_c {k['f_c']:.2f} Hz")
    ax.loglog(f, S[np.argmin(abs(f - 0.1))] * (f / 0.1) ** (-5 / 3), c="0.6", lw=.7, label="độ dốc −5/3 (Kolmogorov)")
    ax.axvspan(*k["f_khop"], color="0.9", label="dải khớp phổ")
    ax2 = ax.secondary_xaxis("top", functions=(lambda x: x * V / U, lambda x: x * U / V))
    ax2.set_xlabel(f"tần số máy bay gặp khi bay {V:g} m/s [Hz]")
    ax.set_xlabel("tần số ở điểm đo [Hz]"); ax.set_ylabel("phổ một phía [(m/s)²/Hz]"); ax.legend(fontsize=8)
    ax.set_ylim(S.min() / 3, S.max() * 3)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "results", "gio_do_pho.png"), dpi=100); plt.close(fig)

    fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    for v, nhan in ((("do", 0), "gió đo phát lại"), (("dryden_tp", SEEDS[0]), f"Dryden khớp (seed {SEEDS[0]})")):
        L = kq[v][2]
        ax[0].plot(L["t"], L["gio_u"], lw=.8, label=nhan)
        ax[1].plot(L["t"], L["Va"], lw=.8)
        ax[2].plot(L["t"], L["dt_app"], lw=.8)
        ax[3].plot(L["t"], L["P_mot"], lw=.8)
    ax[1].plot(L["t"], L["Va_c"], "k--", lw=.7)
    ax[0].set_ylabel("gió dọc [m/s]"); ax[1].set_ylabel("Va [m/s]"); ax[2].set_ylabel("ga thực tế"); ax[3].set_ylabel("P động cơ [W]")
    ax[3].set_xlabel("t [s]"); ax[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "results", "gio_do.png"), dpi=100); plt.close(fig)


if __name__ == "__main__":
    main()
