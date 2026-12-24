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
    - Kiểm giới hạn datasheet (sim/kiem_gioi_han.kiem): lần chạy có vi phạm mức "hong" (n_hong > 0) bị loại khỏi phân bố
      5–95 % của Dryden và được tổng kết trong mục Kết luận tự động.
    - Biến môi trường MAX_WORKERS (tùy chọn) giới hạn số tiến trình song song; mặc định dùng os.cpu_count() or 1 cho CI.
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
from scripts import kieu_hinh
from sim.gio import chuoi_dryden
from sim.gio_do import doc_csv, khop_dryden, khop_loc, loc_thong_thap, phat_lai, pho_dryden_u, ChuoiGio
from sim.kich_ban import chi_tieu
from sim.kiem_gioi_han import kiem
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
    vp = kiem(L)
    n_hong = len(vp.hong)
    n_cb = len(vp.canh_bao)
    giu = viec in (("do", 0), ("dryden_tp", SEEDS[0]))
    return viec, chi_tieu(L, info), info["t_hong"] is not None, n_hong, n_cb, (
        {kk: L[kk] for kk in ("t", "Va", "Va_c", "h", "h_c", "dt_app", "P_mot")} | {"gio_u": g.roi[:len(L["t"]), 0]}
        if giu else None)


def _f(x):
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (x if isinstance(x, str) else f"{x:.3g}")


def _so_worker():
    """Số tiến trình song song: tôn trọng biến môi trường MAX_WORKERS nếu có, mặc định os.cpu_count() or 1 cho CI."""
    env = os.environ.get("MAX_WORKERS")
    return max(1, int(env)) if env else (os.cpu_count() or 1)


def _tong_hop(kq, seeds=SEEDS):
    """Tổng hợp bảng so sánh và số liệu kiểm giới hạn datasheet, loại các lần Dryden có n_hong > 0 khỏi phân bố 5–95 %."""
    keys = [x for x in kq[("khong", 0)]["ct"] if x != "mất kiểm soát (s)"]
    seeds_hl = {c: [s for s in seeds if kq[(c, s)]["n_hong"] == 0] for c in LOAI}
    hang, ngoai = [], {c: [] for c in LOAI}
    for key in keys:
        o = ["HỎNG" if kq[v]["n_hong"] > 0 else kq[v]["ct"][key] for v in (("khong", 0), ("do", 0), ("do_dao", 0))]
        x_do = [None if kq[v]["n_hong"] > 0 else float(kq[v]["ct"][key]) for v in (("do", 0), ("do_dao", 0))]
        for c in LOAI:
            if seeds_hl[c]:
                v = np.array([kq[(c, s)]["ct"][key] for s in seeds_hl[c]], float)
                p5, p50, p95 = np.percentile(v, [5, 50, 95])
                pt = [None if x is None else float(np.mean(v < x) * 100 + 0.5 * np.mean(v == x) * 100) for x in x_do]
                o += [f"{_f(p50)} [{_f(p5)} – {_f(p95)}]", " / ".join("—" if p is None else f"{p:.0f}" for p in pt)]
                if HUONG.get(key, 0) and np.ptp(v) > 0 and any(p is not None and (p < 5 or p > 95) for p in pt):
                    ngoai[c].append(key)
            else:
                o += ["—", "— / —"]
        hang.append((key, o))
    thong_ke = dict(
        n_mk={c: sum(kq[(c, s)]["mk"] for s in seeds) for c in LOAI},
        n_mk_do=int(kq[("do", 0)]["mk"]) + int(kq[("do_dao", 0)]["mk"]),
        n_hong_khong=int(kq[("khong", 0)]["n_hong"] > 0),
        n_hong_do=int(kq[("do", 0)]["n_hong"] > 0) + int(kq[("do_dao", 0)]["n_hong"] > 0),
        n_hong_dryden={c: sum(kq[(c, s)]["n_hong"] > 0 for s in seeds) for c in LOAI},
        n_cb_khong=kq[("khong", 0)]["n_cb"],
        n_cb_do=(kq[("do", 0)]["n_cb"], kq[("do_dao", 0)]["n_cb"]),
        n_cb_dryden={c: (float(np.median([kq[(c, s)]["n_cb"] for s in seeds_hl[c]])) if seeds_hl[c] else np.nan)
                     for c in LOAI},
    )
    return hang, ngoai, thong_ke


def hinh_pho(k, path):
    """Phổ Welch của chuỗi đo, ba phổ Dryden khớp từ chính chuỗi đó và độ dốc −5/3. Trục trên là tần số máy bay gặp khi bay
    với tốc độ V qua cùng cấu trúc gió (giả thiết Taylor)."""
    plt = kieu_hinh.ap_dung()
    so = lambda x, n: f"{x:.{n}f}".replace(".", ",")
    U, f, S = k["U"], k["f"][1:], k["S"][1:]
    khop = pho_dryden_u(f, k["sigma_pho"], k["L_pho"], U)
    duong = [(S, "đo (Welch)"),
             (pho_dryden_u(f, k["sigma"], k["L_tich_phan"], U),
              rf"Dryden, $\sigma$ = {so(k['sigma'], 2)} m/s, $L$ = {so(k['L_tich_phan'], 0)} m (tích phân)"),
             (khop, rf"Dryden, $\sigma$ = {so(k['sigma_pho'], 2)} m/s, $L$ = {so(k['L_pho'], 0)} m (khớp phổ)"),
             (khop / (1 + (f / k["f_c"]) ** 2), rf"khớp phổ + lọc thông thấp, $f_c$ = {so(k['f_c'], 2)} Hz")]
    fig, ax = plt.subplots(figsize=(kieu_hinh.COT1, 2.8))
    ve = [ax.loglog(f, y, color=kieu_hinh.MAU[i], ls=kieu_hinh.NET[i], lw=1.0 if i else 0.6, zorder=3 if i else 2)[0]
          for i, (y, _) in enumerate(duong)]
    doc = ax.loglog(f, S[np.argmin(abs(f - 0.1))] * (f / 0.1) ** (-5 / 3), color=kieu_hinh.XAM, lw=0.8)[0]
    dai = ax.axvspan(*k["f_khop"], color=kieu_hinh.NEN_XAM, lw=0, zorder=0)
    tren = ax.secondary_xaxis("top", functions=(lambda x: x * V / U, lambda x: x * U / V))
    tren.set_xlabel(f"Tần số máy bay gặp khi bay {V:g} m/s (Hz)")
    ax.tick_params(axis="x", which="both", top=False)              # mép trên chỉ mang vạch của trục tần số máy bay gặp
    ax.tick_params(axis="y", which="minor", left=False, right=False)
    ax.set_yticks(10.0 ** np.arange(-6, 3, 2))
    ax.set_xlim(0.8 * k["f_khop"][0], 1.25 * f[-1])
    ax.set_ylim(S.min() / 3, S.max() * 3)
    ax.set_xlabel("Tần số ở điểm đo (Hz)")
    ax.set_ylabel(r"Phổ một phía (m$^2$/s$^2$/Hz)")
    kieu_hinh.khung(fig.legend([ve[0], doc, dai, *ve[1:]], [duong[0][1], "−5/3 (Kolmogorov)", "dải khớp phổ", *(nhan for _, nhan in duong[1:])],
                               ncol=2, loc="lower center", bbox_to_anchor=(0.512, 1.0), fontsize=6.8))
    kieu_hinh.luu(fig, path)


def hinh_dien_bien(kq, path):
    """Bộ mốc bay trong gió đo phát lại và trong một chuỗi Dryden khớp từ chuỗi đo: gió dọc, tốc độ không khí, ga, công suất động cơ."""
    plt = kieu_hinh.ap_dung()
    fig, ax = plt.subplots(4, 1, figsize=(kieu_hinh.COT2, 4.4), sharex=True)
    fig.subplots_adjust(hspace=0.12)
    for i, (v, nhan) in enumerate(((("do", 0), "gió đo phát lại"), (("dryden_tp", SEEDS[0]), f"Dryden khớp (seed {SEEDS[0]})"))):
        L, kw = kq[v]["log"], dict(color=kieu_hinh.MAU[i], ls=kieu_hinh.NET[i], lw=0.7, label=nhan)
        for truc, khoa in zip(ax, ("gio_u", "Va", "dt_app", "P_mot")):
            truc.plot(L["t"], L[khoa], **kw)
    ax[1].plot(L["t"], L["Va_c"], color=kieu_hinh.XAM, lw=1.6, zorder=1, label="lệnh")
    for truc, nhan, dai_luong, buoc in zip(ax, ("(a) Gió dọc trục thân", "(b) Tốc độ không khí", "(c) Ga thực tế", "(d) Công suất động cơ"),
                                           (r"$u_g$ (m/s)", r"$V_a$ (m/s)", r"$\delta_t$", "$P$ (W)"), (4.0, 5.0, 0.1, 500.0)):
        lon = truc.dataLim.y1                                      # giá trị lớn nhất của số liệu trong ô; phần trục phía trên chừa cho nhãn ô
        duoi, tren = truc.get_ylim()
        truc.set_yticks([n * buoc for n in range(int(np.ceil(duoi / buoc)), int(np.floor(lon / buoc + 1e-9)) + 1)])
        truc.set_ylim(duoi, duoi + 1.33 * (tren - duoi))
        truc.set_ylabel(dai_luong)
        kieu_hinh.nhan_trong(truc, nhan)
    ax[2].axhline(1.0, color=kieu_hinh.DO_GH, lw=0.8, ls=(0, (4, 2)), zorder=1.5)
    ax[2].text(0.99, 1.005, "trần ga", transform=ax[2].get_yaxis_transform(), ha="right", va="bottom", color=kieu_hinh.DO_GH, fontsize=7)
    kieu_hinh.dau_phay(ax[2].yaxis)
    ax[3].set_xlim(0.0, TEND)
    ax[3].set_xlabel(r"Thời gian $t$ (s)")
    fig.align_ylabels(ax)
    kieu_hinh.khung(fig.legend(*ax[1].get_legend_handles_labels(), ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.9)))
    kieu_hinh.luu(fig, path)


def main():
    do = doc_csv(FILE)
    k = khop_dryden(do["u"], do["fs"])
    k["f_c"], k["d_chen"] = khop_loc(k)
    k_nho = {a: b for a, b in k.items() if a not in ("f", "S")}
    viec = [("khong", 0), ("do", 0), ("do_dao", 0)] + [(c, s) for c in LOAI for s in SEEDS]
    with ProcessPoolExecutor(max_workers=_so_worker()) as ex:
        kq = {v: dict(ct=ct, mk=mk, n_hong=n_hong, n_cb=n_cb, log=log)
              for v, ct, mk, n_hong, n_cb, log in ex.map(_mot_lan, [(v, k_nho) for v in viec])}

    hang, ngoai, tk = _tong_hop(kq, SEEDS)
    n_mk, n_mk_do = tk["n_mk"], tk["n_mk_do"]
    n_hong_khong, n_hong_do, n_hong_dryden = tk["n_hong_khong"], tk["n_hong_do"], tk["n_hong_dryden"]
    n_cb_khong, n_cb_do, n_cb_dryden = tk["n_cb_khong"], tk["n_cb_do"], tk["n_cb_dryden"]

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
          f"Ô Dryden: trung vị [5 % – 95 %] qua các chuỗi hợp lệ (tối đa {len(SEEDS)} chuỗi; lần chạy HỎNG vượt giới hạn "
          "datasheet mức `hong` bị loại khỏi phân bố). Cột \"bách phân vị\": vị trí của chuỗi đo (xuôi / đảo chiều) trong "
          "phân bố Dryden; dưới 5 hoặc trên 95 là nằm ngoài dải thường gặp của Dryden.", "",
          "| Chỉ tiêu | Không gió | Đo, xuôi | Đo, đảo chiều | " + " | ".join(f"{TEN_LOAI[c]} | bách phân vị" for c in LOAI) + " |",
          "|---" * (4 + 2 * len(LOAI)) + "|"]
    md += [f"| {key} | " + " | ".join(_f(x) for x in o) + " |" for key, o in hang]
    md += ["", "## Kết luận tự động", "",
           f"- Mất kiểm soát: gió đo {n_mk_do}/2 lần; " + ", ".join(f"{TEN_LOAI[c]} {n_mk[c]}/{len(SEEDS)}" for c in LOAI) + ".",
           f"- HỎNG vượt giới hạn datasheet (bị loại khỏi phân bố 5–95 % của Dryden): không gió {n_hong_khong}/1 lần; "
           f"gió đo {n_hong_do}/2 lần; " + ", ".join(f"{TEN_LOAI[c]} {n_hong_dryden[c]}/{len(SEEDS)}" for c in LOAI) + ".",
           f"- Cảnh báo datasheet (không làm hỏng lần chạy): không gió {n_cb_khong}; gió đo {n_cb_do[0]} / {n_cb_do[1]}; "
           + ", ".join(f"{TEN_LOAI[c]} trung vị {_f(n_cb_dryden[c])}" for c in LOAI) + "."]
    md += [f"- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của {TEN_LOAI[c]}: "
           + ("; ".join(ngoai[c]) if ngoai[c] else "không có") for c in LOAI]
    md += [
           "- Đây là MỘT chuỗi đo, một kênh, cảm biến có dấu hiệu lọc tần cao (docs/GIO_DO.md): chỉ là kiểm chứng ban đầu."]
    md += dong_md(seeds=SEEDS, them=[f"Chuỗi đo: data/gio_do/mhkit_uWind_80m.csv; V = {V:g} m/s; lệnh {y_tuong.TEN_LENH}; "
                                     f"bộ mốc ωn = {y_tuong.WN_BO_MOC:g}; Tend = {TEND:g} s; dt = {DT:g} s"])
    open(os.path.join(ROOT, "results", "gio_do.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    hinh_pho(k, os.path.join(ROOT, "results", "gio_do_pho.png"))
    hinh_dien_bien(kq, os.path.join(ROOT, "results", "gio_do.png"))


if __name__ == "__main__":
    main()
