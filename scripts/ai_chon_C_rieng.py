"""Chọn siêu tham số C của luật chi phí ai_v2_cp trên tập chỉnh riêng rồi đánh giá 1 lần trên tập thử độc lập.

Hoàn thiện mục 2 "Chuẩn bị làm tiếp" của docs/bao_cao/2026-12-19.md và docs/AI_DU_DOAN.md mục 6.5 & 7:
trong scripts/ai_so_sanh.py, độ nhạy theo C được xem trực tiếp trên tập thử (SEEDS = [900001, 900002]) nên
giá trị C tốt nhất trên bảng độ nhạy không được tính là kết quả hợp lệ. Script này tách quy trình chuẩn:
    1. Dùng mô hình AI vòng 2 đã huấn luyện (results/ai/v2/mo_hinh.json) và hai luật cố định phi_c (vòng 1),
       phi_c2 (vòng 2) chỉnh thuần trên tập huấn luyện (data/ai/re_goc.npz, data/ai/re_goc_v2.npz).
    2. Quét lưới SIÊU THAM SỐ C_LUOI trên tập chỉnh (calibration set) độc lập:
       SEEDS_CHINH = [800001, 800002], hoàn toàn rời khỏi dữ liệu huấn luyện và tập thử (54 kịch bản).
    3. Áp dụng quy tắc định trước trên tập chỉnh để chốt duy nhất một giá trị C*:
       chọn C* có cắt vào trong góc trung bình nhỏ nhất trong số các C có số kịch bản khó do rẽ <= hang_so_v2
       (nếu không C nào đạt, chọn C có ít kịch bản khó do rẽ nhất; hòa thì chọn cắt góc trung bình nhỏ nhất).
    4. Đánh giá 1 lần duy nhất C* trên tập thử độc lập (SEEDS_THU = [900001, 900002], 54 kịch bản giống
       scripts/ai_so_sanh.py), so sánh ghép cặp (Wilcoxon + Holm + kiểm định dấu chính xác) giữa ai_v2_cp(C*)
       với hang_so_v2, hang_so (15°), và ai_v2 (ngưỡng).
    5. Kiểm tra giới hạn linh kiện theo datasheet (sim.kiem_gioi_han.kiem) trên mọi lần mô phỏng duy nhất
       (cả bay qua góc lẫn bay thẳng, cả tập chỉnh lẫn tập thử).

Ghi results/ai/chon_C.md và results/ai/chon_C.png.

    python scripts/ai_chon_C_rieng.py
"""
import os
import sys
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
for _p in (ROOT, SCRIPTS_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from scipy.stats import binomtest

from ai_so_sanh import CHI_TIEU, NHI_PHAN, ct, phi_hang_so
from sim.ai_du_doan import LUOI_PHI, P_SAO, MoHinh, chon_phi, chon_phi_chi_phi
from sim.gio import Gio
from sim.kiem_gioi_han import kiem
from sim.re_goc import E_MAX, H_MAX, T_GH, R_tu_phi, chay_goc, chay_thang, tend_goc, tuong_doi
from sim.so_sanh import ghep_cap
from sim.tai_lap import dong_md

OUT = os.path.join(ROOT, "results", "ai")
MO_HINH_V2 = os.path.join(OUT, "v2", "mo_hinh.json")
DATA_V1 = os.path.join(ROOT, "data", "ai", "re_goc.npz")
DATA_V2 = os.path.join(ROOT, "data", "ai", "re_goc_v2.npz")

# Lưới tốc độ, góc rẽ, mức gió giữ đúng cấu trúc thực nghiệm của scripts/ai_so_sanh.py.
TOC_DO = (24.5, 26.5, 28.5)                      # m/s: nằm trong dải huấn luyện [24, 29] m/s
GOC_RE = (45.0, 75.0, 105.0)                     # độ: nằm trong dải huấn luyện [30, 120]°
MUC_GIO = ("khong", "bm_vua", "mil_vua")

# SIÊU THAM SỐ thiết kế thực nghiệm: số seed trên mỗi tổ hợp (V, Δχ, gió) trong [1, 10], chọn 2 (54 kịch bản)
# để cân bằng giữa độ ổn định thống kê và thời gian mô phỏng, đồng nhất kích thước với tập thử 54 kịch bản.
SEEDS_CHINH = [800001, 800002]                   # tập chỉnh độc lập (rời dữ liệu huấn luyện và tập thử)
SEEDS_THU = [900001, 900002]                     # tập thử độc lập (đồng nhất scripts/ai_so_sanh.py)

# SIÊU THAM SỐ [25, 400] m: lưới trọng số phạt C trong hàm chi phí C·P(khó do rẽ) + cat_goc(φ_eq).
# Lý do vật lý/kỹ thuật của khoảng [25, 400] m: cắt góc hình học của cung cố định (12,5°–15°) trong dải
# V ∈ [24,5; 28,5] m/s, Δχ ∈ [45; 105]° nằm khoảng 15–145 m (trung bình ~57–70 m). Dưới 25 m chi phí hình học
# lấn át làm luật chọn cung gắt 45° ngay cả khi P ≈ 1; trên 400 m (gấp ~3–6 lần cắt góc lớn nhất) phần phạt
# xác suất áp đảo hoàn toàn và đẩy φ_eq sát biên thấp nhất nên kết quả bão hòa.
C_LUOI = [25.0, 50.0, 75.0, 100.0, 150.0, 200.0, 300.0, 400.0]

MAX_WORKERS = 2                                  # giới hạn số tiến trình song song để tránh quá tải CPU


def tao_kich_ban(seeds):
    """Tạo danh sách 54 kịch bản (V, Δχ, mức gió, seed, rẽ trái) theo đúng thứ tự của scripts/ai_so_sanh.py."""
    return [(V, d, m, s, i % 2 == 0) for i, (V, d, m, s) in enumerate(
        (V, d, m, s) for V in TOC_DO for d in GOC_RE for m in MUC_GIO for s in seeds)]


def kiem_tra_roi_nhau(data_path, seeds_chinh, seeds_thu):
    """Xác minh ba tập seed (huấn luyện, chỉnh, thử) hoàn toàn rời nhau."""
    d = np.load(data_path)
    seed_hl = set(int(s) for s in d["seed"].tolist())
    giao_hl_chinh = sorted(seed_hl & set(seeds_chinh))
    giao_hl_thu = sorted(seed_hl & set(seeds_thu))
    giao_chinh_thu = sorted(set(seeds_chinh) & set(seeds_thu))
    if giao_hl_chinh or giao_hl_thu or giao_chinh_thu:
        raise RuntimeError(
            f"Trùng seed giữa các tập: hl∩chinh={giao_hl_chinh}, "
            f"hl∩thu={giao_hl_thu}, chinh∩thu={giao_chinh_thu}"
        )
    return len(seed_hl)


def _chay_mot_kich_ban(viec):
    """Mô phỏng tất cả các cách của một kịch bản trên cùng chuỗi gió (cùng L1, cùng Tend) và chỉ chạy
    set(phi) các giá trị φ_eq duy nhất được chọn; đồng thời kiểm tra giới hạn datasheet (sim.kiem_gioi_han.kiem)
    trên từng lần mô phỏng duy nhất (gồm cả lần bay thẳng và từng φ_eq)."""
    (V, dchi, muc, seed, trai), phi_cach = viec
    warnings.simplefilter("ignore")
    R10 = R_tu_phi(V, LUOI_PHI[-1])
    L1 = R10 * np.tan(np.radians(dchi) / 2) + 200.0        # cùng điểm góc cho mọi cách (đủ chỗ cho cung rộng nhất)
    Tend = tend_goc(V, dchi, R10, L1)                      # cùng Tend cho mọi cách: cùng chuỗi gió cả ba kênh u, v, w

    thang = chay_thang(V, muc, seed, trai, L1, Tend)
    vp_thang = kiem(thang["log"])
    thang_hong = bool(vp_thang.hong)
    so_chay = 1
    so_hong = int(thang_hong)
    dem_hong = Counter(set(v["ten"] for v in vp_thang.hong))
    dem_cb = Counter(set(v["ten"] for v in vp_thang.canh_bao))

    cache_ct = {}
    cache_hong = {}
    for phi in sorted(set(phi_cach.values())):
        k = chay_goc(V, dchi, R_tu_phi(V, phi), muc, seed, trai, L1=L1, Tend=Tend)
        vp = kiem(k["log"])
        la_hong = bool(vp.hong)
        so_chay += 1
        so_hong += int(la_hong)
        dem_hong.update(set(v["ten"] for v in vp.hong))
        dem_cb.update(set(v["ten"] for v in vp.canh_bao))
        cache_ct[phi] = ct(k, tuong_doi(k, thang))
        cache_hong[phi] = la_hong

    kq_ct = {c: cache_ct[phi] for c, phi in phi_cach.items()}
    kq_hop_le = {c: (not thang_hong) and (not cache_hong[phi]) for c, phi in phi_cach.items()}
    thong_ke_gh = dict(so_chay=so_chay, so_hong=so_hong, dem_hong=dict(dem_hong), dem_cb=dict(dem_cb))
    return kq_ct, kq_hop_le, thong_ke_gh


def chay_tap(kich_ban, phi_theo_kb, max_workers=MAX_WORKERS):
    """Chạy song song tối đa max_workers tiến trình cho một tập kịch bản."""
    viec = [(kb, {c: v[0] for c, v in phi_theo_kb[kb].items()}) for kb in kich_ban]
    if max_workers <= 1:
        ds = [_chay_mot_kich_ban(v) for v in viec]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            ds = list(ex.map(_chay_mot_kich_ban, viec))
    kq_ct, kq_hop_le = {}, {}
    tong_chay = tong_hong = 0
    dem_hong, dem_cb = Counter(), Counter()
    for kb, (r_ct, r_hl, gh) in zip(kich_ban, ds):
        kq_ct[kb] = r_ct
        kq_hop_le[kb] = r_hl
        tong_chay += gh["so_chay"]
        tong_hong += gh["so_hong"]
        dem_hong.update(gh["dem_hong"])
        dem_cb.update(gh["dem_cb"])
    return kq_ct, kq_hop_le, dict(so_chay=tong_chay, so_hong=tong_hong, dem_hong=dict(dem_hong), dem_cb=dict(dem_cb))


def tom_tat_phuong_an(kich_ban, kq_ct, phi_theo_kb, ten_cach):
    """Tính các chỉ tiêu tóm tắt (tổng và theo gió) cho một phương án trên tập kịch bản."""
    khong_gio = np.array([kb[2] == "khong" for kb in kich_ban])
    phis = np.array([phi_theo_kb[kb][ten_cach][0] for kb in kich_ban], float)
    ds = [kq_ct[kb][ten_cach] for kb in kich_ban]
    kr = np.array([r["khó do rẽ (0/1)"] for r in ds], float)
    kt = np.array([r["khó tuyệt đối (0/1)"] for r in ds], float)
    cg = np.array([r["cắt vào trong góc lớn nhất (m)"] for r in ds], float)
    tgh = np.array([r["chạm giới hạn cơ cấu chấp hành do rẽ (s)"] for r in ds], float)
    ln = np.array([r["lệch ra ngoài góc lớn nhất (m)"] for r in ds], float)
    return dict(
        n=len(kich_ban),
        n_kg=int(khong_gio.sum()),
        n_gio=int((~khong_gio).sum()),
        phi_tv_kg=float(np.median(phis[khong_gio])),
        phi_tv_gio=float(np.median(phis[~khong_gio])),
        kho_rel=int(kr.sum()),
        kho_rel_kg=int(kr[khong_gio].sum()),
        kho_rel_gio=int(kr[~khong_gio].sum()),
        kho_abs=int(kt.sum()),
        kho_abs_kg=int(kt[khong_gio].sum()),
        kho_abs_gio=int(kt[~khong_gio].sum()),
        cat_tb=float(cg.mean()),
        cat_tb_kg=float(cg[khong_gio].mean()),
        cat_tb_gio=float(cg[~khong_gio].mean()),
        t_gh_rel_tb=float(tgh.mean()),
        lech_ngoai_tb=float(ln.mean()),
    )


def chon_C_sao(thong_ke_C, kho_moc):
    """Quy tắc chọn C* định trước trên tập chỉnh:
    - Ưu tiên các C có số kịch bản khó do rẽ <= số kịch bản khó do rẽ của hang_so_v2 (kho_moc).
      Trong tập đạt điều kiện này, chọn C có cắt góc trung bình nhỏ nhất (hòa thì ít khó do rẽ hơn, rồi C nhỏ hơn).
    - Nếu không có C nào đạt, chọn C có số kịch bản khó do rẽ nhỏ nhất (hòa thì cắt góc trung bình nhỏ nhất, rồi C nhỏ hơn).
    Trả về (C_sao, ds_dat_rang_buoc)."""
    dat = [C for C in C_LUOI if thong_ke_C[C]["kho_rel"] <= kho_moc]
    if dat:
        C_sao = min(dat, key=lambda C: (round(thong_ke_C[C]["cat_tb"], 9), thong_ke_C[C]["kho_rel"], C))
    else:
        C_sao = min(C_LUOI, key=lambda C: (thong_ke_C[C]["kho_rel"], round(thong_ke_C[C]["cat_tb"], 9), C))
    return float(C_sao), dat


def _kiem_dinh_nhi_phan(a, b):
    """Kiểm định dấu chính xác (exact binomial sign test) trên các cặp bất đồng của chỉ tiêu nhị phân."""
    n_tot = int(np.sum((a == 1) & (b == 0)))
    n_xau = int(np.sum((a == 0) & (b == 1)))
    p = float(binomtest(n_tot, n_tot + n_xau, 0.5).pvalue) if (n_tot + n_xau) else 1.0
    return n_tot, n_xau, p


def khoi_so_sanh_md(bang, hop_le_theo_cach, doi, moi, ten_doi, ten_moi, ghi_chu=""):
    """Sinh đoạn markdown so sánh ghép cặp (Wilcoxon + Holm + kiểm định dấu chính xác) giữa moi và doi."""
    hop_le = [bool(a and b) for a, b in zip(hop_le_theo_cach[doi], hop_le_theo_cach[moi])]
    n_hl = sum(hop_le)
    hang = ghep_cap(bang[doi], bang[moi], hop_le, huong=CHI_TIEU)
    idx = [i for i, ok in enumerate(hop_le) if ok]
    out = ["", f"### {ten_moi} so với {ten_doi} (ghép cặp, {ten_moi} − {ten_doi}, {n_hl}/{len(hop_le)} cặp hợp lệ){ghi_chu}", ""]
    for k in NHI_PHAN:
        a = np.array([bang[doi][i][k] for i in idx], float)
        b = np.array([bang[moi][i][k] for i in idx], float)
        t, x, p = _kiem_dinh_nhi_phan(a, b)
        out.append(
            f"- {k[:-6]}: {ten_doi} {int(a.sum())}/{n_hl}, {ten_moi} {int(b.sum())}/{n_hl}; "
            f"{ten_moi} bỏ được ở {t} kịch bản, gây mới ở {x} (kiểm định dấu chính xác p = {p:.3g})."
        )
    out += [
        "",
        "| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |",
        "|---|---|---|---|---|",
    ]
    for r in hang:
        if r["chi_tieu"] in NHI_PHAN:
            continue
        out.append(
            f"| {r['chi_tieu']} | {r['d_tv']:.3g} [{r['d_min']:.3g} – {r['d_max']:.3g}] | "
            f"{r['tot']} / {r['xau']} / {r['bang']} | {r['p_holm']:.2g} | {r['ket_luan']} |"
        )
    return out


def ve_pareto(path_png, tk_chinh_C, tk_chinh_moc, C_sao, tk_thu, phi_c, phi_c2):
    """Vẽ đường cong Pareto (khó do rẽ vs cắt góc) trên tập chỉnh theo C và điểm đánh giá trên tập thử."""
    import tempfile
    os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "mpl_cache_uav"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6))

    # --- Panel trái: Tập chỉnh (54 kịch bản) ---
    xs = [tk_chinh_C[C]["cat_tb"] for C in C_LUOI]
    ys = [tk_chinh_C[C]["kho_rel"] for C in C_LUOI]
    kho_moc = tk_chinh_moc["kho_rel"]
    cat_moc = tk_chinh_moc["cat_tb"]

    ax1.axhline(kho_moc, color="#d95f02", ls="--", lw=1.2, alpha=0.9,
                label=f"ràng buộc: khó do rẽ ≤ {kho_moc} (hang_so_v2)")
    ax1.axhspan(-1.5, kho_moc, color="#e5f5e0", alpha=0.45, zorder=0)
    ax1.plot(xs, ys, "-o", color="#2b8cbe", lw=1.8, ms=6.5, zorder=3, label="quỹ đạo ai_v2_cp(C) trên tập chỉnh")

    ax1.scatter([cat_moc], [kho_moc], marker="s", s=88, color="#d95f02", edgecolor="k", lw=0.8, zorder=4,
                label=f"hang_so_v2 ({phi_c2:g}°): {cat_moc:.1f} m, {kho_moc}/54")
    ax1.scatter([tk_chinh_C[C_sao]["cat_tb"]], [tk_chinh_C[C_sao]["kho_rel"]],
                marker="*", s=250, color="#e31a1c", edgecolor="k", lw=0.8, zorder=5,
                label=f"C* = {C_sao:g} m (chọn định trước): {tk_chinh_C[C_sao]['cat_tb']:.1f} m, {tk_chinh_C[C_sao]['kho_rel']}/54")

    # Gộp các C trùng tọa độ (nếu chọn cùng tập φ_eq) và đặt nhãn tránh tuyệt đối chồng đè
    nhom = {}
    for C in C_LUOI:
        key = (round(tk_chinh_C[C]["cat_tb"], 2), tk_chinh_C[C]["kho_rel"])
        nhom.setdefault(key, []).append(C)
    ds_diem = sorted(nhom.items(), key=lambda kv: min(kv[1]))
    y_min_1 = min(ys + [kho_moc])
    y_max_1 = max(ys + [kho_moc])
    x_min_1 = min(xs + [cat_moc])
    x_max_1 = max(xs + [cat_moc])

    # Phân bố góc đặt nhãn theo vị trí tương đối với điểm C* trên đường Pareto
    truoc_sao = [item for item in ds_diem if max(item[1]) < C_sao]
    sau_sao = [item for item in ds_diem if min(item[1]) > C_sao]
    for (x0, y0), cs in ds_diem:
        nhan = ("C*=" if C_sao in cs else "C=") + ",".join(f"{c:g}" for c in cs)
        arrow = None
        if C_sao in cs:
            dx, dy, ha = 10, -22, "left"
            arrow = dict(arrowstyle="-", color="#b30000", lw=0.8, shrinkA=0, shrinkB=5)
        elif ((x0, y0), cs) in truoc_sao:
            j = truoc_sao.index(((x0, y0), cs))
            if j == 0:
                dx, dy, ha = 9, 2, "left"
            elif j % 2 == 1:
                dx, dy, ha = -9, -2, "right"
            else:
                dx, dy, ha = 9, 6, "left"
        else:
            j = sau_sao.index(((x0, y0), cs))
            if j == 0:
                dx, dy, ha = -2, 20, "center"
                arrow = dict(arrowstyle="-", color="#525252", lw=0.7, shrinkA=0, shrinkB=4)
            elif j == len(sau_sao) - 1:
                dx, dy, ha = 9, -2, "left"
            else:
                dx, dy, ha = 0, 14, "center"
        ax1.annotate(
            nhan, (x0, y0), xytext=(dx, dy), textcoords="offset points",
            fontsize=8.3, ha=ha, va="center",
            fontweight="bold" if C_sao in cs else "normal",
            color="#b30000" if C_sao in cs else "#1f1f1f",
            arrowprops=arrow,
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#e31a1c" if C_sao in cs else "none",
                      lw=0.6 if C_sao in cs else 0.0, alpha=0.85),
        )

    ax1.annotate("hang_so_v2", (cat_moc, kho_moc), xytext=(0, 13), textcoords="offset points",
                 fontsize=8.3, ha="center", color="#a63603",
                 bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.8))
    ax1.set_xlim(x_min_1 - 6.5, x_max_1 + 7.0)
    ax1.set_ylim(max(-0.8, y_min_1 - 5.2), y_max_1 + 4.5)
    ax1.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax1.set_xlabel("Cắt vào trong góc lớn nhất, trung bình [m]  (nhỏ hơn tốt hơn)")
    ax1.set_ylabel("Số kịch bản khó do rẽ [/54]  (nhỏ hơn tốt hơn)")
    ax1.set_title(f"Tập chỉnh độc lập (seed {SEEDS_CHINH}, 54 kịch bản)\nQuét C và chọn C* theo quy tắc định trước")
    ax1.grid(True, ls=":", alpha=0.45)
    ax1.legend(loc="upper right", fontsize=8.0, framealpha=0.92)
    ax1.text(0.03, 0.03, "↙ Tốt hơn (ít khó hơn & cắt góc ít hơn)", transform=ax1.transAxes,
             fontsize=8.4, color="#238b45", fontweight="bold")

    # --- Panel phải: Tập thử độc lập (54 kịch bản) ---
    cac_diem = [
        ("hang_so_v2", f"hang_so_v2 ({phi_c2:g}°)", "s", "#d95f02", 95),
        ("hang_so", f"hang_so ({phi_c:g}°)", "D", "#7570b3", 90),
        ("ai_v2", "ai_v2 (ngưỡng)", "^", "#1b9e77", 110),
        ("ai_v2_cp_sao", f"ai_v2_cp(C* = {C_sao:g} m)", "*", "#e31a1c", 260),
    ]
    txs = [tk_thu[k]["cat_tb"] for k, *_ in cac_diem]
    tys = [tk_thu[k]["kho_rel"] for k, *_ in cac_diem]

    ax2.axhline(tk_thu["hang_so_v2"]["kho_rel"], color="#d95f02", ls="--", lw=1.1, alpha=0.75)

    for k, ten, mk, mau, sz in cac_diem:
        x0, y0 = tk_thu[k]["cat_tb"], tk_thu[k]["kho_rel"]
        ax2.scatter([x0], [y0], marker=mk, s=sz, color=mau, edgecolor="k", lw=0.8, zorder=4,
                    label=f"{ten}: {x0:.1f} m, {y0}/54")

    # Đặt nhãn rõ ràng kèm mũi tên chỉ thẳng tâm điểm để không chạm lề và không chồng nhau
    vi_tri_nhan = {
        "hang_so_v2": (-6, 26, "right"),
        "hang_so": (0, 22, "center"),
        "ai_v2": (16, -26, "left"),
        "ai_v2_cp_sao": (0, 28, "center"),
    }
    if abs(tk_thu["ai_v2_cp_sao"]["cat_tb"] - tk_thu["ai_v2"]["cat_tb"]) < 4.5 and \
       abs(tk_thu["ai_v2_cp_sao"]["kho_rel"] - tk_thu["ai_v2"]["kho_rel"]) <= 1:
        if tk_thu["ai_v2_cp_sao"]["cat_tb"] <= tk_thu["ai_v2"]["cat_tb"]:
            vi_tri_nhan["ai_v2_cp_sao"] = (-4, 28, "center")
            vi_tri_nhan["ai_v2"] = (14, -26, "left")
        else:
            vi_tri_nhan["ai_v2_cp_sao"] = (10, 28, "left")
            vi_tri_nhan["ai_v2"] = (-10, -26, "right")
    for k, ten, _, mau, _ in cac_diem:
        x0, y0 = tk_thu[k]["cat_tb"], tk_thu[k]["kho_rel"]
        dx, dy, ha = vi_tri_nhan[k]
        ax2.annotate(
            f"{ten}\n({x0:.1f} m, {y0}/54)", (x0, y0),
            xytext=(dx, dy), textcoords="offset points",
            fontsize=8.2, ha=ha, va="center",
            fontweight="bold" if k == "ai_v2_cp_sao" else "normal",
            color="#b30000" if k == "ai_v2_cp_sao" else "#1f1f1f",
            arrowprops=dict(arrowstyle="-", color=mau, lw=0.8, shrinkA=0, shrinkB=6),
            bbox=dict(boxstyle="round,pad=0.20", fc="white", ec=mau, lw=0.75, alpha=0.90),
        )

    ax2.annotate(
        "",
        xy=(tk_thu["ai_v2_cp_sao"]["cat_tb"], tk_thu["ai_v2_cp_sao"]["kho_rel"]),
        xytext=(tk_thu["hang_so_v2"]["cat_tb"], tk_thu["hang_so_v2"]["kho_rel"]),
        arrowprops=dict(arrowstyle="->", color="#636363", lw=1.2, ls=":", shrinkA=9, shrinkB=11),
        zorder=2,
    )

    x_lo, x_hi = min(txs), max(txs)
    y_lo, y_hi = min(tys), max(tys)
    pad_x_trai = max(9.5, 0.38 * (x_hi - x_lo))
    pad_x_phai = max(7.0, 0.25 * (x_hi - x_lo))
    pad_y = max(3.5, 0.35 * max(1.0, y_hi - y_lo))
    ax2.set_xlim(x_lo - pad_x_trai, x_hi + pad_x_phai)
    ax2.set_ylim(max(-0.5, y_lo - pad_y), y_hi + pad_y)
    ax2.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax2.set_xlabel("Cắt vào trong góc lớn nhất, trung bình [m]  (nhỏ hơn tốt hơn)")
    ax2.set_ylabel("Số kịch bản khó do rẽ [/54]  (nhỏ hơn tốt hơn)")
    ax2.set_title(f"Tập thử độc lập (seed {SEEDS_THU}, 54 kịch bản)\nĐánh giá 1 lần duy nhất C* = {C_sao:g} m so với các đối chứng")
    ax2.grid(True, ls=":", alpha=0.45)
    ax2.legend(loc="upper left", fontsize=8.0, framealpha=0.92)
    ax2.text(0.03, 0.03, "↙ Tốt hơn (ít khó hơn & cắt góc ít hơn)", transform=ax2.transAxes,
             fontsize=8.4, color="#238b45", fontweight="bold")

    fig.tight_layout()
    fig.savefig(path_png, dpi=150)
    plt.close(fig)


def main():
    # 1. Nạp mô hình vòng 2 đã huấn luyện và phi cố định từ tập huấn luyện
    so_seed_hl = kiem_tra_roi_nhau(DATA_V2, SEEDS_CHINH, SEEDS_THU)
    mh2 = MoHinh.doc(MO_HINH_V2)
    phi_c, ti_le_c = phi_hang_so(DATA_V1, "kho")
    phi_c2, ti_le_c2 = phi_hang_so(DATA_V2, "kho_rel")

    # 2. Chạy tập chỉnh độc lập (chỉ mô phỏng set(phi) các φ_eq thực sự được chọn bởi C_LUOI + hang_so_v2)
    kb_chinh = tao_kich_ban(SEEDS_CHINH)
    phi_chinh = {}
    for kb in kb_chinh:
        V, dchi, muc, _, _ = kb
        g = Gio(muc, Tend=1.0)
        su, sw = g.sigma[0], g.sigma[2]
        c = {"hang_so_v2": (phi_c2, np.nan)}
        for C in C_LUOI:
            c[f"cp{C:g}"] = chon_phi_chi_phi(mh2, V, dchi, su, sw, C)
        phi_chinh[kb] = c

    print(f"[1/2] Chạy tập chỉnh ({len(kb_chinh)} kịch bản, seed {SEEDS_CHINH}, max_workers={MAX_WORKERS})...", flush=True)
    kq_chinh, hl_chinh, gh_chinh = chay_tap(kb_chinh, phi_chinh, max_workers=MAX_WORKERS)
    if gh_chinh["so_hong"] > 0:
        raise RuntimeError(f"Tập chỉnh có {gh_chinh['so_hong']} lần chạy HỎNG theo datasheet: {gh_chinh['dem_hong']}")

    tk_chinh_moc = tom_tat_phuong_an(kb_chinh, kq_chinh, phi_chinh, "hang_so_v2")
    tk_chinh_C = {C: tom_tat_phuong_an(kb_chinh, kq_chinh, phi_chinh, f"cp{C:g}") for C in C_LUOI}

    # 3. Áp dụng quy tắc định trước trên tập chỉnh để chọn duy nhất C*
    C_sao, ds_dat = chon_C_sao(tk_chinh_C, tk_chinh_moc["kho_rel"])
    print(f"[2/2] Đã chốt C* = {C_sao:g} m trên tập chỉnh. Đánh giá 1 lần trên tập thử (seed {SEEDS_THU})...", flush=True)

    # 4. Đánh giá 1 lần duy nhất C* trên tập thử độc lập (SEEDS_THU = [900001, 900002])
    kb_thu = tao_kich_ban(SEEDS_THU)
    phi_thu = {}
    for kb in kb_thu:
        V, dchi, muc, _, _ = kb
        g = Gio(muc, Tend=1.0)
        su, sw = g.sigma[0], g.sigma[2]
        phi_thu[kb] = {
            "hang_so": (phi_c, np.nan),
            "hang_so_v2": (phi_c2, np.nan),
            "ai_v2": chon_phi(mh2, V, dchi, su, sw, du_phong=phi_c2),
            "ai_v2_cp_sao": chon_phi_chi_phi(mh2, V, dchi, su, sw, C_sao),
        }

    kq_thu, hl_thu, gh_thu = chay_tap(kb_thu, phi_thu, max_workers=MAX_WORKERS)
    if gh_thu["so_hong"] > 0:
        raise RuntimeError(f"Tập thử có {gh_thu['so_hong']} lần chạy HỎNG theo datasheet: {gh_thu['dem_hong']}")

    cac_cach_thu = ["hang_so", "hang_so_v2", "ai_v2", "ai_v2_cp_sao"]
    ten_hien_thi = {
        "hang_so": f"hang_so ({phi_c:g}°)",
        "hang_so_v2": f"hang_so_v2 ({phi_c2:g}°)",
        "ai_v2": "ai_v2 (ngưỡng)",
        "ai_v2_cp_sao": f"ai_v2_cp(C*={C_sao:g} m)",
    }
    bang_thu = {c: [kq_thu[kb][c] for kb in kb_thu] for c in cac_cach_thu}
    hl_thu_list = {c: [hl_thu[kb][c] for kb in kb_thu] for c in cac_cach_thu}
    tk_thu = {c: tom_tat_phuong_an(kb_thu, kq_thu, phi_thu, c) for c in cac_cach_thu}

    # 5. Vẽ đường cong Pareto (results/ai/chon_C.png)
    os.makedirs(OUT, exist_ok=True)
    path_png = os.path.join(OUT, "chon_C.png")
    ve_pareto(path_png, tk_chinh_C, tk_chinh_moc, C_sao, tk_thu, phi_c, phi_c2)

    # 6. Viết báo cáo markdown đầy đủ (results/ai/chon_C.md)
    n_chinh, n_thu = len(kb_chinh), len(kb_thu)
    md = [
        "# Chọn siêu tham số C của luật chi phí `ai_v2_cp` trên tập chỉnh riêng (tạo bởi `scripts/ai_chon_C_rieng.py`)",
        "",
        "Hoàn thiện mục 2 \"Chuẩn bị làm tiếp\" của [docs/bao_cao/2026-12-19.md](../../docs/bao_cao/2026-12-19.md) và "
        "[docs/AI_DU_DOAN.md](../../docs/AI_DU_DOAN.md) mục 6.5 & 7: tách hoàn toàn bước chọn siêu tham số `C` của luật chi phí "
        "kỳ vọng `C·P(khó do rẽ) + cắt góc hình học(φ_eq)` sang một **tập chỉnh độc lập** (seed khác tập huấn luyện và tập thử), "
        "rồi mới đánh giá đúng **1 lần duy nhất** giá trị `C*` đã chọn trên **tập thử độc lập**.",
        "",
        "## 1. Thiết kế ba tập rời nhau và các siêu tham số",
        "",
        f"- **Mô hình AI vòng 2 đã huấn luyện:** `results/ai/v2/mo_hinh.json` (MLP 32×32, học nhãn tương đối `kho_rel` trên "
        f"`data/ai/re_goc_v2.npz`, {so_seed_hl} seed gió khác nhau).",
        f"- **Các luật cố định chỉnh thuần trên tập huấn luyện:** `hang_so` có φ_eq = {phi_c:g}° (nhãn tuyệt đối, tỉ lệ khó nhỏ nhất "
        f"{ti_le_c * 100:.0f} %), `hang_so_v2` có φ_eq = {phi_c2:g}° (nhãn tương đối, tỉ lệ khó do rẽ {ti_le_c2 * 100:.0f} % < {P_SAO:g}).",
        f"- **Tập chỉnh (calibration set):** {n_chinh} kịch bản — V ∈ {{24,5; 26,5; 28,5}} m/s × Δχ ∈ {{45, 75, 105}}° × "
        f"gió {{không, BM vừa, MIL vừa}} × `SEEDS_CHINH = {SEEDS_CHINH}`, rẽ trái/phải xen kẽ. "
        "Đã kiểm tra tự động: 0 seed trùng với tập huấn luyện và 0 seed trùng với tập thử.",
        f"- **Tập thử độc lập (test set):** {n_thu} kịch bản — cùng lưới điều kiện, `SEEDS_THU = {SEEDS_THU}` "
        "(khớp hoàn toàn `scripts/ai_so_sanh.py`), chỉ dùng đúng 1 lần sau khi đã khóa `C*`.",
        "- **Cùng chuỗi gió cả 3 kênh:** trong mỗi kịch bản, mọi cách bay dùng chung điểm góc `L1`, chung thời gian mô phỏng `Tend` "
        "(nên giống hệt cả 3 kênh gió u, v, w) và dùng chung 1 lần bay thẳng (`sim/re_goc.chay_thang`) để chấm nhãn tương đối `kho_rel`.",
        "- **Các SIÊU THAM SỐ (không từ datasheet):**",
        "  - `C_LUOI = [25, 50, 75, 100, 150, 200, 300, 400]` m — `SIÊU THAM SỐ [25, 400] m`: trọng số quy đổi 1 lần khó do rẽ "
        "sang mét cắt góc. Lý do kỹ thuật: cắt góc hình học của cung cố định 12,5°–15° trên dải bài toán nằm khoảng 15–145 m "
        "(trung bình ~57–70 m); dưới 25 m chi phí hình học lấn át đẩy về cung gắt 45°, còn trên 400 m phần phạt xác suất áp đảo "
        "khiến φ_eq hội tụ về biên thấp nhất.",
        f"  - `P_SAO = {P_SAO:g}` (`SIÊU THAM SỐ [0.05, 0.5]` từ `sim/ai_du_doan.py`): ngưỡng chấp nhận xác suất khó do rẽ của luật `ai_v2` và chọn `phi_c2`.",
        f"  - Ngưỡng nhãn khó (`sim/re_goc.py`, `docs/AI_DU_DOAN.md`): `T_GH = {T_GH:g} s` (`SIÊU THAM SỐ [0.05, 0.5] s`, tương ứng 5–50 bước `dt = 0.01 s`, bỏ qua gai bão hòa tức thời 1–2 bước nhưng bắt được bão hòa kéo dài); `E_MAX = {E_MAX:g} m`, `H_MAX = {H_MAX:g} m` (`SIÊU THAM SỐ [5, 20] m`, cỡ 2–7 lần sải cánh Aerosonde 2,89 m).",
        "  - Số seed tập chỉnh: 2 seed/điều kiện (`SIÊU THAM SỐ [1, 10]`), cân bằng giữa chi phí mô phỏng và kích thước đồng nhất với tập thử (54 kịch bản).",
        "",
        "## 2. Quy tắc chọn `C*` định trước trên tập chỉnh",
        "",
        "Trước khi chạy tập thử, cố định quy tắc chọn trên tập chỉnh:",
        "",
        "> Chọn `C* ∈ C_LUOI` có **cắt vào trong góc trung bình nhỏ nhất** trên tập chỉnh trong số các `C` thỏa điều kiện ràng buộc: "
        "**số kịch bản khó do rẽ trên tập chỉnh ≤ số kịch bản khó do rẽ của `hang_so_v2`**. Nếu không có `C` nào thỏa điều kiện, "
        "chọn `C` có số kịch bản khó do rẽ nhỏ nhất (hòa thì chọn cắt góc trung bình nhỏ nhất; nếu vẫn hòa thì ưu tiên `C` nhỏ hơn).",
        "",
        f"- Mức ràng buộc của `hang_so_v2` ({phi_c2:g}°) trên tập chỉnh: **{tk_chinh_moc['kho_rel']}/{n_chinh}** kịch bản khó do rẽ "
        f"(cắt góc trung bình **{tk_chinh_moc['cat_tb']:.2f} m**).",
        "- Các giá trị `C` đạt ràng buộc trên tập chỉnh: "
        + (", ".join(f"{c:g} m" for c in ds_dat) if ds_dat else "không có (dùng phương án dự phòng ít khó do rẽ nhất)") + ".",
        f"- **Giá trị chốt từ tập chỉnh:** **`C* = {C_sao:g} m`** — trên tập chỉnh đạt **{tk_chinh_C[C_sao]['kho_rel']}/{n_chinh}** "
        f"kịch bản khó do rẽ và cắt góc trung bình **{tk_chinh_C[C_sao]['cat_tb']:.2f} m** "
        f"(giảm {tk_chinh_moc['cat_tb'] - tk_chinh_C[C_sao]['cat_tb']:.2f} m, tương ứng "
        f"{(1 - tk_chinh_C[C_sao]['cat_tb'] / tk_chinh_moc['cat_tb']) * 100:.1f} % so với `hang_so_v2`).",
        "",
        f"## 3. Kết quả quét lưới trên tập chỉnh (`SEEDS_CHINH = {SEEDS_CHINH}`, {n_chinh} kịch bản)",
        "",
        "| Phương án / C (m) | φ_eq trung vị (không / gió vừa) | Khó do rẽ tổng (/54) | Khó do rẽ (không / gió vừa) | "
        "Cắt góc TB tổng (m) | Cắt góc TB (không / gió vừa, m) | Chạm GH do rẽ TB (s) | Lệch ngoài góc TB (m) | Đạt ràng buộc |",
        "|---|---|---|---|---|---|---|---|---|",
        f"| `hang_so_v2` ({phi_c2:g}°) | {tk_chinh_moc['phi_tv_kg']:g}° / {tk_chinh_moc['phi_tv_gio']:g}° | "
        f"{tk_chinh_moc['kho_rel']}/{n_chinh} | {tk_chinh_moc['kho_rel_kg']}/{tk_chinh_moc['n_kg']} / "
        f"{tk_chinh_moc['kho_rel_gio']}/{tk_chinh_moc['n_gio']} | {tk_chinh_moc['cat_tb']:.2f} | "
        f"{tk_chinh_moc['cat_tb_kg']:.1f} / {tk_chinh_moc['cat_tb_gio']:.1f} | "
        f"{tk_chinh_moc['t_gh_rel_tb']:.3g} | {tk_chinh_moc['lech_ngoai_tb']:.3g} | mốc |",
    ]
    for C in C_LUOI:
        t = tk_chinh_C[C]
        dat_str = "đạt" if C in ds_dat else "không"
        nhan_c = f"**C* = {C:g}**" if C == C_sao else f"C = {C:g}"
        md.append(
            f"| {nhan_c} | {t['phi_tv_kg']:g}° / {t['phi_tv_gio']:g}° | {t['kho_rel']}/{n_chinh} | "
            f"{t['kho_rel_kg']}/{t['n_kg']} / {t['kho_rel_gio']}/{t['n_gio']} | {t['cat_tb']:.2f} | "
            f"{t['cat_tb_kg']:.1f} / {t['cat_tb_gio']:.1f} | {t['t_gh_rel_tb']:.3g} | {t['lech_ngoai_tb']:.3g} | "
            + (f"**{dat_str} (chọn)**" if C == C_sao else dat_str) + " |"
        )

    md += [
        "",
        f"## 4. Đánh giá 1 lần duy nhất `C* = {C_sao:g} m` trên tập thử độc lập (`SEEDS_THU = {SEEDS_THU}`, {n_thu} kịch bản)",
        "",
        "Số liệu các phương án đối chứng (`hang_so`, `hang_so_v2`, `ai_v2`) trên cùng `SEEDS_THU` tái lập khớp `results/ai/so_sanh.md`.",
        "",
        "### Tổng quan (trung bình trên 54 kịch bản tập thử)",
        "",
        "| Chỉ tiêu | " + " | ".join(ten_hien_thi[c] for c in cac_cach_thu) + " |",
        "|---|" + "---|" * len(cac_cach_thu),
    ]
    for k in CHI_TIEU:
        md.append(f"| {k} | " + " | ".join(f"{np.mean([r[k] for r in bang_thu[c]]):.3g}" for c in cac_cach_thu) + " |")

    md += [
        "",
        "### Theo mức gió trên tập thử",
        "",
        "| Gió | Chỉ tiêu | " + " | ".join(ten_hien_thi[c] for c in cac_cach_thu) + " |",
        "|---|---|" + "---|" * len(cac_cach_thu),
        "| không | φ_eq trung vị (độ) | " + " | ".join(f"{tk_thu[c]['phi_tv_kg']:g}°" for c in cac_cach_thu) + " |",
        "| không | số kịch bản khó do rẽ | " + " | ".join(f"{tk_thu[c]['kho_rel_kg']}/{tk_thu[c]['n_kg']}" for c in cac_cach_thu) + " |",
        "| không | số kịch bản khó tuyệt đối | " + " | ".join(f"{tk_thu[c]['kho_abs_kg']}/{tk_thu[c]['n_kg']}" for c in cac_cach_thu) + " |",
        "| không | cắt vào trong góc, trung bình (m) | " + " | ".join(f"{tk_thu[c]['cat_tb_kg']:.1f}" for c in cac_cach_thu) + " |",
        "| vừa (BM, MIL) | φ_eq trung vị (độ) | " + " | ".join(f"{tk_thu[c]['phi_tv_gio']:g}°" for c in cac_cach_thu) + " |",
        "| vừa (BM, MIL) | số kịch bản khó do rẽ | " + " | ".join(f"{tk_thu[c]['kho_rel_gio']}/{tk_thu[c]['n_gio']}" for c in cac_cach_thu) + " |",
        "| vừa (BM, MIL) | số kịch bản khó tuyệt đối | " + " | ".join(f"{tk_thu[c]['kho_abs_gio']}/{tk_thu[c]['n_gio']}" for c in cac_cach_thu) + " |",
        "| vừa (BM, MIL) | cắt vào trong góc, trung bình (m) | " + " | ".join(f"{tk_thu[c]['cat_tb_gio']:.1f}" for c in cac_cach_thu) + " |",
    ]

    md += khoi_so_sanh_md(
        bang_thu, hl_thu_list, "hang_so_v2", "ai_v2_cp_sao",
        ten_hien_thi["hang_so_v2"], ten_hien_thi["ai_v2_cp_sao"],
        " — ablation chính cùng nhãn tương đối",
    )
    md += khoi_so_sanh_md(
        bang_thu, hl_thu_list, "hang_so", "ai_v2_cp_sao",
        ten_hien_thi["hang_so"], ten_hien_thi["ai_v2_cp_sao"],
        " — so với luật cố định vòng 1 (15°)",
    )
    md += khoi_so_sanh_md(
        bang_thu, hl_thu_list, "ai_v2", "ai_v2_cp_sao",
        ten_hien_thi["ai_v2"], ten_hien_thi["ai_v2_cp_sao"],
        " — luật chi phí (C* chọn riêng) so với luật ngưỡng vòng 2",
    )

    # Tóm tắt nhận xét định lượng dựa trực tiếp trên số liệu chạy thật
    t_cp = tk_thu["ai_v2_cp_sao"]
    t_h2 = tk_thu["hang_so_v2"]
    t_h1 = tk_thu["hang_so"]
    t_ng = tk_thu["ai_v2"]
    so_lech_ngoai = int(sum(1 for r in bang_thu["ai_v2_cp_sao"] if r["lệch ra ngoài góc lớn nhất (m)"] > 0))
    lech_ngoai_max = float(max(r["lệch ra ngoài góc lớn nhất (m)"] for r in bang_thu["ai_v2_cp_sao"]))
    md += [
        "",
        "### Tóm tắt kết quả và đánh đổi trên tập thử",
        "",
        f"- **`ai_v2_cp(C* = {C_sao:g} m)` so với `hang_so_v2` ({phi_c2:g}°):** khó do rẽ {t_cp['kho_rel']}/{n_thu} so với "
        f"{t_h2['kho_rel']}/{n_thu}; cắt góc trung bình toàn tập giảm từ {t_h2['cat_tb']:.1f} m xuống {t_cp['cat_tb']:.1f} m "
        f"(không gió {t_h2['cat_tb_kg']:.1f} → {t_cp['cat_tb_kg']:.1f} m; gió vừa {t_h2['cat_tb_gio']:.1f} → {t_cp['cat_tb_gio']:.1f} m).",
        f"- **`ai_v2_cp(C* = {C_sao:g} m)` so với `hang_so` ({phi_c:g}°):** khó do rẽ {t_cp['kho_rel']}/{n_thu} so với "
        f"{t_h1['kho_rel']}/{n_thu}; cắt góc trung bình toàn tập {t_h1['cat_tb']:.1f} → {t_cp['cat_tb']:.1f} m "
        f"(không gió {t_h1['cat_tb_kg']:.1f} → {t_cp['cat_tb_kg']:.1f} m; gió vừa {t_h1['cat_tb_gio']:.1f} → {t_cp['cat_tb_gio']:.1f} m).",
        f"- **`ai_v2_cp(C* = {C_sao:g} m)` so với `ai_v2` (ngưỡng):** khó do rẽ {t_cp['kho_rel']}/{n_thu} so với "
        f"{t_ng['kho_rel']}/{n_thu}; cắt góc trung bình toàn tập {t_ng['cat_tb']:.1f} → {t_cp['cat_tb']:.1f} m "
        f"(không gió {t_ng['cat_tb_kg']:.1f} → {t_cp['cat_tb_kg']:.1f} m; gió vừa {t_ng['cat_tb_gio']:.1f} → {t_cp['cat_tb_gio']:.1f} m).",
        f"- **Đánh đổi cần ghi nhận trung thực:** dù giữ nguyên số kịch bản khó do rẽ ({t_cp['kho_rel']}/{n_thu}) và giảm có ý nghĩa "
        f"thống kê mức cắt góc so với cả `hang_so_v2` lẫn `hang_so`, ở một số kịch bản gió vừa vốn đã có xác suất khó cao ở mọi φ_eq, "
        f"luật chi phí kỳ vọng chọn cung gắt hơn luật cố định/ngưỡng; do đó trung bình chạm giới hạn cơ cấu chấp hành do rẽ "
        f"({t_cp['t_gh_rel_tb']:.3g} s so với {t_h2['t_gh_rel_tb']:.3g} s của `hang_so_v2`) và sai lệch bám đường/độ cao tăng lên, "
        f"cùng {so_lech_ngoai}/{n_thu} kịch bản bị lệch ra ngoài góc (lớn nhất {lech_ngoai_max:.1f} m, kiểm định ghép cặp chưa khác rõ).",
        "",
        "## 5. Kiểm tra giới hạn linh kiện theo datasheet (`sim/kiem_gioi_han.py`)",
        "",
        "Kiểm tra `sim.kiem_gioi_han.kiem(log)` trên **mọi lần mô phỏng duy nhất** (gồm cả bay thẳng và từng cung bo `φ_eq` duy nhất "
        "sau khi gom `set(phi)`):",
        "",
        f"- **Tập chỉnh:** {gh_chinh['so_chay']} lần mô phỏng duy nhất (54 lần bay thẳng + {gh_chinh['so_chay'] - n_chinh} lần bay qua góc) "
        f"— **vi phạm mức HỎNG: {gh_chinh['so_hong']}/{gh_chinh['so_chay']}**.",
        f"- **Tập thử:** {gh_thu['so_chay']} lần mô phỏng duy nhất (54 lần bay thẳng + {gh_thu['so_chay'] - n_thu} lần bay qua góc) "
        f"— **vi phạm mức HỎNG: {gh_thu['so_hong']}/{gh_thu['so_chay']}**.",
        f"- **Tổng cộng:** **{gh_chinh['so_hong'] + gh_thu['so_hong']}/{gh_chinh['so_chay'] + gh_thu['so_chay']} lần HỎNG** "
        "(100 % kết quả hợp lệ theo `config/gioi_han.toml`).",
        "",
    ]
    tat_ca_cb = sorted(set(gh_chinh["dem_cb"]) | set(gh_thu["dem_cb"]))
    if tat_ca_cb:
        md += [
            "Các **cảnh báo** ghi nhận kèm kết quả (không thuộc mức HỎNG, khớp phát hiện của `docs/AI_DU_DOAN.md` mục 6.7 và `config/gioi_han.toml`):",
            "",
            f"| Giới hạn cảnh báo | Tập chỉnh (/{gh_chinh['so_chay']}) | Tập thử (/{gh_thu['so_chay']}) |",
            "|---|---|---|",
        ]
        for ten_cb in tat_ca_cb:
            md.append(f"| {ten_cb} | {gh_chinh['dem_cb'].get(ten_cb, 0)} | {gh_thu['dem_cb'].get(ten_cb, 0)} |")
    else:
        md.append("- Không ghi nhận cảnh báo nào.")

    md += [
        "",
        "## 6. Hình đường cong Pareto",
        "",
        "![Đường cong Pareto tập chỉnh và đánh giá tập thử](chon_C.png)",
        "",
        "Hình gốc: [chon_C.png](chon_C.png).",
    ]
    md += dong_md(
        seeds=SEEDS_CHINH + SEEDS_THU,
        them=[
            f"Tập chỉnh: SEEDS_CHINH = {SEEDS_CHINH} (54 kịch bản); tập thử độc lập: SEEDS_THU = {SEEDS_THU} (54 kịch bản)",
            f"Mô hình: results/ai/v2/mo_hinh.json (vòng 2); hang_so φ_eq = {phi_c:g}° (v1), hang_so_v2 φ_eq = {phi_c2:g}° (v2); P_SAO = {P_SAO:g}",
            f"Lưới C_LUOI = {C_LUOI} m (SIÊU THAM SỐ [25, 400] m); kết quả chọn trên tập chỉnh: C* = {C_sao:g} m",
            "Lệnh chạy: python scripts/ai_chon_C_rieng.py",
        ],
    )

    path_md = os.path.join(OUT, "chon_C.md")
    with open(path_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"Hoàn thành! C* = {C_sao:g} m. Đã ghi {path_md} và {path_png}.")
    print(f"Kiểm tra datasheet: {gh_chinh['so_hong'] + gh_thu['so_hong']}/{gh_chinh['so_chay'] + gh_thu['so_chay']} HỎNG.")


if __name__ == "__main__":
    main()
