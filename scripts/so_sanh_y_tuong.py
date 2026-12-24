"""So sánh mọi ý tưởng trong y_tuong/ với bộ mốc trên CÙNG các chuỗi gió (Issue #1 mục 4). Chạy trong GitHub
Actions ở mỗi lần đẩy (scripts/ci.py); chạy tay:

    python scripts/so_sanh_y_tuong.py                    # mọi ý tưởng, ghi results/y_tuong/
    python scripts/so_sanh_y_tuong.py ten_y_tuong        # một ý tưởng, ghi results/y_tuong/ten_y_tuong.*
    python scripts/so_sanh_y_tuong.py ten_y_tuong --nhanh  # thử nhanh 3 seed, chỉ in ra, không ghi file

Thiết kế thí nghiệm:
    - Nhiệm vụ chuẩn sim/kich_ban.py với lệnh y_tuong.LENH, mô hình đầy đủ, 200 s, dt = 0,01 s.
    - Mức gió MUC_GIO × seed SEEDS; cùng (mức, seed) thì bộ mốc và ý tưởng gặp đúng cùng một chuỗi gió (sim/gio.py).
      Cả hai mức BM vừa và MIL vừa vì mức gió chưa chốt (LUA_CHON.md mục G); thêm một lần không gió.
    - Thống kê ghép cặp trên các cặp có gió: sim/so_sanh.py (Wilcoxon, hiệu chỉnh Holm). Lần không gió báo riêng.
    - Tỉ lệ thất bại chấm bằng sim/cham_that_bai.py như mọi thí nghiệm khác, trên toàn bộ các cặp gió. Các chỉ tiêu liên tục tính trên
      các cặp có số liệu trọn chuyến và hợp lệ ở cả hai bên: không mất kiểm soát, không vượt giới hạn datasheet mức "hong".
Ghi: results/y_tuong/<ten>.md, <ten>.png (chuỗi gió MIL vừa, seed đầu), results/y_tuong/TONG_HOP.md.
Mã thoát 1 nếu một ý tưởng có KY_VONG mà kết quả khác kỳ vọng, hoặc một ý tưởng chạy lỗi.
"""
import argparse
import os
import sys
import traceback
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts import kieu_hinh
from sim.cham_that_bai import cham
from sim.gio import Gio
from sim.kich_ban import chi_tieu
from sim.model import HybridUAV
from sim.kiem_gioi_han import kiem
from sim.so_sanh import ghep_cap, ket_luan_chung, chi_tieu_them, thong_ke_that_bai, ALPHA
from sim.tai_lap import dong_md
import y_tuong

MUC_GIO = ["bm_vua", "mil_vua"]
SEEDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
SEEDS_NHANH = [1, 2, 3]
TEND, DT = 200.0, 0.01
HINH = ("mil_vua", SEEDS[0])            # chuỗi gió dùng để vẽ hình
OUT = os.path.join(ROOT, "results", "y_tuong")


def _mot_lan(viec):
    """Một lần mô phỏng (chạy trong tiến trình con). viec = (ten ý tưởng hoặc None = bộ mốc, mức gió, seed, giữ log)."""
    ten, muc, seed, giu_log = viec
    warnings.simplefilter("ignore")
    g = Gio(muc, Tend=TEND, dt=DT, seed=seed)
    try:
        if ten is None:
            L, info = y_tuong.bo_moc(g, lenh=y_tuong.LENH, Tend=TEND, dt=DT)
        else:
            L, info = y_tuong.nap(ten).chay(g, y_tuong.LENH, TEND, DT)
    except Exception:
        return dict(viec=viec, loi=traceback.format_exc())
    ct = chi_tieu(L, info) | chi_tieu_them(L, y_tuong.LENH)
    hong = [f"{v['ten']} ({v['gia_tri_xau_nhat']:.4g} {v['don_vi']})" for v in kiem(L).hong]
    n = len(L["t"])
    e = np.array([L["chi"][k] - y_tuong.LENH(L["t"][k])["chi"] for k in range(max(n - int(round(5.0 / DT)), 0), n)])
    c = cham(L["t"], L["h"], np.array([y_tuong.LENH(t)["h"] for t in L["t"]]), L["alpha"], info["C"]["alpha"], phi=L["phi"],
             mat_ks=info["t_hong"] is not None, sai_huong_cuoi=float(np.degrees(np.max(np.abs(np.arctan2(np.sin(e), np.cos(e)))))))
    ra = dict(viec=viec, ct=ct, mat_kiem_soat=info["t_hong"] is not None, hong=hong, that_bai=c["that_bai"], ly_do=c["ly_do"], loi=None)
    if giu_log:
        ra["log"] = {k: L[k] for k in ("t", "h", "h_c", "Va", "Va_c", "de", "dt_app", "q")}
    return ra


def _fmt(x, nd=3):
    if x is None:
        return "—"
    if isinstance(x, str):
        return x
    if not np.isfinite(x):
        return "—"
    return f"{x:.{nd}g}" if abs(x) >= 1e-3 or x == 0 else f"{x:.2e}"


def _bang_md(hang):
    md = ["| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] "
          "| Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |", "|---|---|---|---|---|---|---|---|"]
    for r in hang:
        h = {-1: "nhỏ hơn", 1: "lớn hơn", 0: "—"}[r["huong"]]
        dem = f"{r['tot']} / {r['xau']} / {r['bang']}" if r["huong"] else "—"
        kl = r["ket_luan"]
        kl = f"**{kl}**" if kl in ("tốt hơn", "xấu hơn") else kl
        md.append(f"| {r['chi_tieu']} | {h} | {_fmt(r['moc_tv'])} | {_fmt(r['bt_tv'])} | "
                  f"{_fmt(r['d_tv'])} [{_fmt(r['d_min'])} – {_fmt(r['d_max'])}] | {dem} | {_fmt(r['p_holm'], 2)} | {kl} |")
    return md


def _ve(m, log_moc, log_bt, duong):
    """Bốn ô theo thời gian của bộ mốc và ý tưởng m trên cùng chuỗi gió HINH."""
    plt = kieu_hinh.ap_dung()
    fig, ax = plt.subplots(4, 1, figsize=(kieu_hinh.COT2, 4.4), sharex=True)
    fig.subplots_adjust(hspace=0.12)
    hai = (log_moc, log_bt)
    for i, (L, nhan) in enumerate(zip(hai, (rf"bộ mốc, $\omega_n$ = {y_tuong.WN_BO_MOC:g} rad/s", m.TEN))):
        kw = dict(color=kieu_hinh.MAU[i], ls=kieu_hinh.NET[i], lw=0.8)
        ax[0].plot(L["t"], L["h"], label=nhan, **kw)
        ax[1].plot(L["t"], L["Va"], **kw)
        ax[2].plot(L["t"], np.degrees(L["de"]), **kw)
        ax[3].plot(L["t"], L["dt_app"], **kw)
    lenh = dict(color=kieu_hinh.XAM, lw=1.6, zorder=1)
    ax[0].plot(log_moc["t"], log_moc["h_c"], label="lệnh", **lenh)
    ax[1].plot(log_moc["t"], log_moc["Va_c"], **lenh)

    # Giới hạn trục tính từ số liệu vì mỗi ý tưởng một khoảng khác, chừa chỗ ở trên cho nhãn ô. Cánh lái độ cao hầu như chỉ âm,
    # nên vạch +27,5° chỉ hiện khi có đường lên gần đó.
    duoi, tren = ax[1].get_ylim()
    ax[1].set_ylim(duoi, duoi + 1.1 * (tren - duoi))
    tren = max(np.degrees(L["de"].max()) for L in hai) + 10.0
    ax[2].set_ylim(*((-37.0, tren) if tren < 27.5 else (-46.0, 56.0)))             # thấy cả vạch +27,5° thì chừa chỗ cho nhãn ô ở trên và tên giới hạn ở dưới
    ga = min(L["dt_app"].min() for L in hai)                               # ga thực tế nhỏ nhất
    ax[3].set_ylim(ga - 0.08 * (1.0 - ga), 1.0 + 0.4 * (1.0 - ga))

    gh = dict(color=kieu_hinh.DO_GH, lw=0.8, ls=(0, (4, 2)), zorder=1.5)
    chu_gh = dict(ha="right", color=kieu_hinh.DO_GH, fontsize=7)
    ax[2].axhline(-27.5, **gh)
    ax[2].axhline(27.5, **gh)
    ax[2].text(0.99, -28.5, "giới hạn góc ±27,5°", va="top", transform=ax[2].get_yaxis_transform(), **chu_gh)
    ax[3].axhline(1.0, **gh)
    ax[3].text(0.99, 1.0 + 0.03 * (1.0 - ga), "trần ga", va="bottom", transform=ax[3].get_yaxis_transform(), **chu_gh)

    for truc, nhan, dai_luong in zip(ax, ("(a) Độ cao", "(b) Tốc độ không khí", "(c) Cánh lái độ cao", "(d) Ga thực tế"),
                                     (r"$h$ (m)", r"$V_a$ (m/s)", r"$\delta_e$ (°)", r"$\delta_t$")):
        kieu_hinh.nhan_trong(truc, nhan)
        truc.set_ylabel(dai_luong)
    for truc, so_vach in zip(ax, (4, 5, 5)):
        truc.locator_params(axis="y", nbins=so_vach)
    buoc = 0.1 if ga > 0.6 else 0.25
    ax[3].set_yticks([y for y in np.arange(0.0, 1.0 + 0.5 * buoc, buoc) if y > ax[3].get_ylim()[0]])
    kieu_hinh.dau_phay(*(truc.yaxis for truc in ax))
    ax[3].set_xlim(0.0, TEND)
    ax[3].set_xlabel(r"Thời gian $t$ (s)")
    fig.align_ylabels(ax)
    kieu_hinh.khung(fig.legend(*ax[0].get_legend_handles_labels(), ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.9)))
    kieu_hinh.luu(fig, duong)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ten", nargs="*", help="tên ý tưởng (file y_tuong/<ten>.py); mặc định tất cả")
    ap.add_argument("--nhanh", action="store_true", help="3 seed, chỉ in ra, không ghi file")
    ap.add_argument("--so-tien-trinh", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()
    ds = a.ten or y_tuong.danh_sach()
    for t in ds:
        y_tuong.nap(t)                                          # báo lỗi sớm nếu thiếu TEN, MO_TA, NGUON, chay
    seeds = SEEDS_NHANH if a.nhanh else SEEDS
    if a.nhanh:
        print(f"Chế độ nhanh: {len(seeds)} seed × {len(MUC_GIO)} mức gió = {len(seeds) * len(MUC_GIO)} cặp, quá ít để "
              "kiểm định có ý nghĩa sau hiệu chỉnh Holm (cần khoảng ≥ 10 cặp); chỉ để thử code chạy được.")
    cap = [("khong", 1)] + [(mu, s) for mu in MUC_GIO for s in seeds]
    viec = [(t, mu, s, (mu, s) == HINH and not a.nhanh) for t in [None, *ds] for mu, s in cap]
    with ProcessPoolExecutor(max_workers=max(1, a.so_tien_trinh)) as ex:
        kq = {r["viec"][:3]: r for r in ex.map(_mot_lan, viec)}

    loi = [r for r in kq.values() if r["loi"]]
    for r in loi:
        print(f"LỖI {r['viec'][:3]}:\n{r['loi']}", file=sys.stderr)
    if any(r["viec"][0] is None for r in loi):
        print("Bộ mốc chạy lỗi, dừng.", file=sys.stderr)
        return 1

    tong, sai_ky_vong = [], []
    if not a.nhanh:
        os.makedirs(OUT, exist_ok=True)
    for t in ds:
        m = y_tuong.nap(t)
        if any(r["viec"][0] == t for r in loi):
            tong.append((t, m, "**chạy lỗi**", 0, 0, 0, 0, None))
            sai_ky_vong.append(f"{t}: chạy lỗi")
            continue
        cap_gio = [c for c in cap if c[0] != "khong"]
        moc = [kq[(None, *c)] for c in cap_gio]
        bt = [kq[(t, *c)] for c in cap_gio]
        tb = thong_ke_that_bai([x["that_bai"] for x in moc], [y["that_bai"] for y in bt])
        hop_le = [not (x["mat_kiem_soat"] or x["hong"] or y["mat_kiem_soat"] or y["hong"]) for x, y in zip(moc, bt)]
        ly_do = ["; ".join(f"{k} {n}" for k, n in Counter(z for x in q for z in x["ly_do"]).items()) or "—" for q in (moc, bt)]
        hang = ghep_cap([x["ct"] for x in moc], [y["ct"] for y in bt], hop_le)
        kl, tot, xau = ket_luan_chung(hang, tb=tb)
        n_mk = (sum(x["mat_kiem_soat"] for x in moc), sum(y["mat_kiem_soat"] for y in bt))
        n_hong = (sum(bool(x["hong"]) for x in moc), sum(bool(y["hong"]) for y in bt))

        ky_vong = getattr(m, "KY_VONG", {}) or {}
        theo = {r["chi_tieu"]: r["ket_luan"] for r in hang}
        lech = [f"{k}: kỳ vọng {v}, được {theo.get(k, 'không có chỉ tiêu này')}" for k, v in ky_vong.items()
                if theo.get(k) != v]
        if lech and not a.nhanh:                               # chế độ nhanh quá ít cặp để xét kỳ vọng
            sai_ky_vong += [f"{t}: {x}" for x in lech]
        tong.append((t, m, kl, len(tot), len(xau), sum(hop_le), len(hop_le), tb))

        km, kb = kq[(None, "khong", 1)], kq[(t, "khong", 1)]
        md = [f"# Ý tưởng `{t}`: {m.TEN}", "", f"Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/{t}.py](../../y_tuong/{t}.py).", "",
              f"**Mô tả.** {m.MO_TA}", "", f"**Nguồn.** {m.NGUON}", "",
              f"**Bộ mốc.** Lái tự động BM Ch. 6, ωn = {y_tuong.WN_BO_MOC:g} rad/s, EMS tạm chia theo tần số, mô hình đầy đủ "
              f"(y_tuong/__init__.py). Lệnh: {y_tuong.TEN_LENH}, {TEND:g} s.", "",
              f"## Kết luận: {kl}", ""]
        if tot:
            md.append("- Tốt hơn rõ: " + "; ".join(tot))
        if xau:
            md.append("- Xấu hơn rõ: " + "; ".join(xau))
        md += [f"- **Tỉ lệ thất bại (toàn bộ {tb['n']} cặp gió, không loại lần hỏng):** bộ mốc **{tb['ti_le_moc_pct']:.1f} %** "
               f"({tb['n_tb_moc']}/{tb['n']}), ý tưởng **{tb['ti_le_bt_pct']:.1f} %** ({tb['n_tb_bt']}/{tb['n']}); "
               f"cặp ý tưởng cứu được / làm hỏng thêm: {tb['tot']} / {tb['xau']} (McNemar p = {tb['p_mcnemar']:.2g}, {tb['ket_luan']}). "
               f"Lý do thất bại: bộ mốc {ly_do[0]}; ý tưởng {ly_do[1]}.",
               f"- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): {sum(hop_le)}/{len(hop_le)} (mức gió {', '.join(MUC_GIO)} × {len(seeds)} seed). "
               f"Mất kiểm soát: bộ mốc {n_mk[0]}, ý tưởng {n_mk[1]} lần. "
               + f"Vượt datasheet mức HỎNG: bộ mốc {n_hong[0]}, ý tưởng {n_hong[1]} lần."]
        if ky_vong:
            md.append("- Kỳ vọng (KY_VONG): " + ("**đạt**" if not lech else "**KHÔNG ĐẠT** — " + "; ".join(lech)))
        md += ["", f"## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < {ALPHA} sau Holm)", ""] + _bang_md(hang)
        md += ["", "## Không gió (một lần, tất định)", "", "| Chỉ tiêu | Bộ mốc | Ý tưởng |", "|---|---|---|"]
        md += [f"| {k} | {_fmt(km['ct'][k])} | {_fmt(kb['ct'][k])} |" for k in km["ct"]]
        md += ["", f"Hình: [{t}.png]({t}.png) (chuỗi gió {HINH[0]}, seed {HINH[1]})."]
        md += dong_md(seeds=seeds, them=[f"Mức gió: {', '.join(MUC_GIO)} (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió",
                                         f"Lệnh: {y_tuong.TEN_LENH}; Tend = {TEND:g} s; dt = {DT:g} s"])
        if a.nhanh:
            print("\n".join(md))
            continue
        open(os.path.join(OUT, f"{t}.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
        _ve(m, kq[(None, *HINH)]["log"], kq[(t, *HINH)]["log"], os.path.join(OUT, f"{t}.png"))
        print(t, "xong:", kl)

    if not a.nhanh and not a.ten:
        md = ["# Tổng hợp các ý tưởng so với bộ mốc (tạo bởi scripts/so_sanh_y_tuong.py)", "",
              f"Mỗi ý tưởng chạy cùng các chuỗi gió với bộ mốc (mức {', '.join(MUC_GIO)} × {len(seeds)} seed); "
              f"kết luận theo kiểm định ghép cặp, p < {ALPHA} sau hiệu chỉnh Holm (sim/so_sanh.py). "
              f"Máy bay là cấu hình mặc định {HybridUAV().P['mass']:.2f} kg (H-500), chưa phải bộ A 16,65 kg của kế hoạch. Hai mức gió dùng chung seed nên 20 cặp không độc lập hoàn toàn. "
              "Cách thêm ý tưởng: [y_tuong/README.md](../../y_tuong/README.md).", "",
              "| Ý tưởng | Tên | Kết luận | Tỉ lệ thất bại (mốc / ý tưởng) | Số chỉ tiêu tốt hơn rõ | Số chỉ tiêu xấu hơn rõ | Cặp có số liệu trọn chuyến |",
              "|---|---|---|---|---|---|---|"]
        for t, m, kl, nt, nx, hl, n, tb in tong:
            s_tb = f"{tb['ti_le_moc_pct']:.0f} % / {tb['ti_le_bt_pct']:.0f} %" if tb is not None else "—"
            md.append(f"| [{t}]({t}.md) | {m.TEN} | {kl} | {s_tb} | {nt} | {nx} | {hl}/{n} |")
        md += dong_md(seeds=seeds, them=[f"Mức gió: {', '.join(MUC_GIO)}; lệnh: {y_tuong.TEN_LENH}"])
        open(os.path.join(OUT, "TONG_HOP.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")

    if sai_ky_vong:
        print("KẾT QUẢ KHÁC KỲ VỌNG hoặc LỖI:\n  " + "\n  ".join(sai_ky_vong), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
