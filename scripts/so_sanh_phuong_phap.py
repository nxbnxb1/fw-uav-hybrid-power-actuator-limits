"""So sánh 5 phương pháp bám quỹ đạo thông thường B1, B3, B2, B4a, B4b trên đường bay 3D P1–P5
kèm **đối chứng bỏ giới hạn linh kiện** (Bước 2 & Bước 3, docs/KE_HOACH.md mục 2–3, Issue #1 ngày 22/12).

Bốn phần thí nghiệm:
  1. **Thử nhẹ trên cả 5 đường bay P1–P5** (Bộ A `16,65 kg`, gió trung bình `4 m/s` + rối `mil_nhe`, đo lệch đường [m]).
  2. **Quét độ khó tăng dần theo gió `0, 4, 7, 10 m/s` + rối `mil_vua`** trên `P5` (`k_R = 1,0`, `SEEDS = [1, 2, 3]`):
     - Máy bay chính: Bộ A `16,65 kg` (`tao_uav("A", 11.0)`), chạy kèm Bộ A `13,65 kg` (`tao_uav("A", 8.0)`) kiểm độ bền.
     - **Đối chứng bắt buộc:** mọi ca thất bại đều chạy lại đúng đường bay + đúng chuỗi gió nhưng **bỏ hết giới hạn linh kiện**
       (`δ_max=80°`, `r_max=5000°/s`, `delay=0`, `throttle_slew=100`, `throttle_max=2,0`, `gioi_han_nguon=False`).
     - Không loại lần bay thất bại khỏi thống kê; báo cáo rõ: bay ổn / bay kém / thất bại, giới hạn nào chạm trước,
       chuyện gì xảy ra sau khi chạm, và tỉ lệ thất bại xác nhận do giới hạn.
  3. **Bay dài thử giới hạn nguồn (Bộ B `16,67 kg` Aerostak 500 W, `SOC₀ = 0,312`, đường bay P3 leo 120→300 m, `200 s`):**
     so sánh đủ giới hạn vs đối chứng bỏ mọi giới hạn và đặt ắc quy đầu 80 %.
  4. **Kiểm độ bền vòng dọc (`LQI` vs `BM + bù rẽ`)** cho B1–B3 trên `P5` gió `7 m/s` (theo `docs/GIU_DO_CAO.md` mục 4).

Ghi:
  - `results/so_sanh_phuong_phap.md`
  - `results/so_sanh_phuong_phap.png`

Chạy:
  python scripts/so_sanh_phuong_phap.py
  python scripts/so_sanh_phuong_phap.py --so-tien-trinh 8
"""
import argparse
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from sim.bo_linh_kien import tao_uav
from sim.duong_bay import DuongBay, chay_duong_bay, tao_duong_bay
from sim.gio import Gio
from sim.kiem_gioi_han import kiem  # noqa: F401 (gắn trực tiếp qua sim.duong_bay.chay_duong_bay)
from sim.phuong_phap_so_sanh import PHUONG_PHAP_SO_SANH, TEN_PHUONG_PHAP
from sim.tai_lap import dong_md

SEEDS = [1, 2, 3]
PP_LIST = ["B1", "B3", "B2", "B4a", "B4b"]
GIO_MUC = [0.0, 4.0, 7.0, 10.0]
DT = 0.01
VA = 24.0

BO_HET_GIOI_HAN = {
    "actuators.delta_max_deg": 80.0,
    "actuators.rate_max_deg_s": 5000.0,
    "actuators.delay_servo": 0.0,
    "actuators.throttle_slew": 100.0,
    "actuators.throttle_max": 2.0,
}

MAU_PP = {"B1": "#257de0", "B3": "#009e73", "B2": "#cc79a7", "B4a": "#e69f00", "B4b": "#d55e00"}
KDL_PP = {"B1": "-", "B3": "--", "B2": "-.", "B4a": ":", "B4b": "-"}
MKR_PP = {"B1": "o", "B3": "s", "B2": "D", "B4a": "v", "B4b": "^"}


def _tao_bo_dieu_khien(ma_pp, vong_doc="LQI"):
    cls = PHUONG_PHAP_SO_SANH[ma_pp]
    if ma_pp == "B4b":
        return lambda P, t0, lim: cls(P, t0, lim)
    return lambda P, t0, lim: cls(P, t0, lim, vong_doc=vong_doc)


def _chay_mot(viec):
    """Chạy một ca (có thể chạy thêm đối chứng bỏ giới hạn ngay nếu `chay_doi_chung=True` và ca thất bại)."""
    warnings.simplefilter("ignore")
    nhom, ma_pp, ma_duong, kw_duong, bo_lk, khung, w_mean, muc_roi, seed, t_max, soc0, vong_doc, chay_dc = viec

    def _run(bo_gh):
        ov = dict(BO_HET_GIOI_HAN) if bo_gh else {}
        uav = tao_uav(bo_lk, khung=khung, dt=DT, them=ov, gioi_han_nguon=not bo_gh)
        if ma_duong == "P3_leo":
            # Lấy đúng đoạn leo 120 -> 300 m (dài 3 km) + bằng 300 m của P3 (docs/KE_HOACH.md mục 3)
            p3_full = tao_duong_bay("P3", Va=VA)
            duong = DuongBay("P3_leo", "P3 đoạn leo 120→300 m", p3_full.cac_doan[2:6], Va=VA)
        else:
            duong = tao_duong_bay(ma_duong, Va=VA, **kw_duong)
        gio = Gio(muc_roi, Tend=t_max + 2.0, dt=DT, seed=seed, V=VA, wind_ned=(0.0, float(w_mean), 0.0))
        ap_fn = _tao_bo_dieu_khien(ma_pp, vong_doc=vong_doc)
        kq = chay_duong_bay(uav, ap_fn, duong, gio=gio, dt=DT, t_max=t_max,
                            soc0=(0.80 if bo_gh else soc0))
        if bo_gh and "thieu_nguon" in kq["ly_do"]:
            kq["ly_do"] = [x for x in kq["ly_do"] if x != "thieu_nguon"]
            kq["that_bai"] = bool(kq["ly_do"])
        return kq

    r = _run(False)
    r.update(nhom=nhom, pp=ma_pp, ma_duong=ma_duong, bo_lk=bo_lk, khung=khung,
             w_mean=float(w_mean), muc_roi=muc_roi, seed=int(seed), vong_doc=vong_doc)
    if chay_dc and r["that_bai"]:
        dc = _run(True)
        r["dc_that_bai"] = dc["that_bai"]
        r["dc_ly_do"] = dc["ly_do"]
        r["dc_lech_max"] = dc["lech_duong_max_m"]
        r["dc_eh_max"] = dc["lech_h_max_m"]
        r["do_gioi_han"] = bool(not dc["that_bai"])
    else:
        r["dc_that_bai"] = False
        r["dc_ly_do"] = []
        r["dc_lech_max"] = np.nan
        r["dc_eh_max"] = np.nan
        r["do_gioi_han"] = False
    return r


def _ve_hinh(rows, path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axs = plt.subplots(2, 2, figsize=(14.0, 9.2))

    # (a) Tỉ lệ thất bại & do giới hạn theo mức gió 0, 4, 7, 10 m/s trên P5 (Bộ A 16,65 kg)
    ax = axs[0, 0]
    p2 = [r for r in rows if r["nhom"] == "quet_gio_A11"]
    x = np.arange(len(GIO_MUC))
    for pp in PP_LIST:
        r_tb, r_gh = [], []
        for w in GIO_MUC:
            sub = [r for r in p2 if r["pp"] == pp and r["w_mean"] == w]
            r_tb.append(100.0 * sum(r["that_bai"] for r in sub) / max(len(sub), 1))
            r_gh.append(100.0 * sum(r["do_gioi_han"] for r in sub) / max(len(sub), 1))
        ax.plot(x, r_tb, ls=KDL_PP[pp], color=MAU_PP[pp], marker=MKR_PP[pp], lw=2.0, ms=6.0, label=f"{pp} (tổng)")
        ax.plot(x, r_gh, ls=":", color=MAU_PP[pp], marker=MKR_PP[pp], lw=1.2, ms=4.5, mfc="white", alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{w:g} m/s" for w in GIO_MUC])
    ax.set_ylim(-5, 108)
    ax.set_xlabel("Gió trung bình (+ rối mil_vua)")
    ax.set_ylabel("Tỉ lệ thất bại [%]")
    ax.set_title("(a) Tỉ lệ thất bại trên P5 (Bộ A 16,65 kg; nét chấm = do giới hạn)", fontsize=9.8, fontweight="bold")
    ax.grid(True, color="#e6e6e6")
    ax.legend(fontsize=8, ncol=2)

    # (b) Sai lệch đường ngang RMS [m] trên 5 đường bay P1–P5 (gió 4 m/s + mil_nhe)
    ax = axs[0, 1]
    p1 = [r for r in rows if r["nhom"] == "nam_duong"]
    duong_list = ["P1", "P2", "P3", "P4", "P5"]
    width = 0.15
    x_d = np.arange(len(duong_list))
    for j, pp in enumerate(PP_LIST):
        vals = []
        for md_name in duong_list:
            sub = [r for r in p1 if r["pp"] == pp and r["ma_duong"] == md_name]
            vals.append(sub[0]["lech_duong_rms_m"] if sub else np.nan)
        ax.bar(x_d + (j - 2) * width, vals, width=width, color=MAU_PP[pp], label=pp, alpha=0.88)
    ax.set_xticks(x_d)
    ax.set_xticklabels(duong_list)
    ax.set_ylabel("Lệch đường ngang RMS [m]")
    ax.set_title("(b) Lệch đường ngang RMS trên P1–P5 (Bộ A 16,65 kg, gió 4 m/s)", fontsize=9.8, fontweight="bold")
    ax.grid(True, axis="y", color="#e6e6e6")
    ax.legend(fontsize=8, ncol=5)

    # (c) Quỹ đạo 2D trên P5 (gió 7 m/s + mil_vua, seed 1) cho cả 5 phương pháp
    ax = axs[1, 0]
    duong_v = tao_duong_bay("P5", Va=VA, k_R=1.0)
    pts = duong_v.lay_mau_ve(buoc_m=15.0)
    ax.plot(pts[:, 1], pts[:, 0], "k--", lw=1.2, label="Quỹ đạo P5 gốc")
    for pp in PP_LIST:
        uav = tao_uav("A", khung=11.0, dt=DT)
        gio = Gio("mil_vua", Tend=155.0, dt=DT, seed=1, V=VA, wind_ned=(0.0, 7.0, 0.0))
        kq = chay_duong_bay(uav, _tao_bo_dieu_khien(pp, "LQI"), tao_duong_bay("P5", Va=VA, k_R=1.0),
                            gio=gio, dt=DT, t_max=150.0, giu_log=True)
        L = kq["log"]
        ax.plot(L["pe"], L["pn"], ls=KDL_PP[pp], color=MAU_PP[pp], lw=1.5,
                label=f"{pp} ({kq['xep_loai']}, max={kq['lech_duong_max_m']:.0f} m)")
    ax.set_xlabel("Đông p_e [m]"); ax.set_ylabel("Bắc p_n [m]")
    ax.set_title("(c) Vết bay 2D trên P5 (Bộ A 16,65 kg, gió 7 m/s + mil_vua, seed 1)", fontsize=9.8, fontweight="bold")
    ax.axis("equal"); ax.grid(True, color="#e6e6e6"); ax.legend(fontsize=7.6)

    # (d) Bay dài Bộ B 16,67 kg (SOC₀ = 0,312) trên đoạn leo 120->300 m của P3 (200 s): đủ GH vs bỏ GH nguồn
    ax = axs[1, 1]
    p3_full = tao_duong_bay("P3", Va=VA)
    for pp in ("B1", "B3", "B2"):
        uav_du = tao_uav("B", khung=11.0, dt=DT)
        uav_bo = tao_uav("B", khung=11.0, dt=DT, them=BO_HET_GIOI_HAN, gioi_han_nguon=False)
        gio1 = Gio("mil_nhe", Tend=205.0, dt=DT, seed=1, V=VA, wind_ned=(0.0, 4.0, 0.0))
        gio2 = Gio("mil_nhe", Tend=205.0, dt=DT, seed=1, V=VA, wind_ned=(0.0, 4.0, 0.0))
        d1 = DuongBay("P3_leo", "P3 đoạn leo 120→300 m", p3_full.cac_doan[2:6], Va=VA)
        d2 = DuongBay("P3_leo", "P3 đoạn leo 120→300 m", p3_full.cac_doan[2:6], Va=VA)
        k_du = chay_duong_bay(uav_du, _tao_bo_dieu_khien(pp, "LQI"), d1,
                              gio=gio1, dt=DT, t_max=200.0, soc0=0.312, giu_log=True)
        k_bo = chay_duong_bay(uav_bo, _tao_bo_dieu_khien(pp, "LQI"), d2,
                              gio=gio2, dt=DT, t_max=200.0, soc0=0.80, giu_log=True)
        if pp == "B1":
            ax.plot(k_bo["log"]["t"], k_bo["log"]["h_c"], "k--", lw=1.1, label="Độ cao P3 leo 120→300 m")
        ax.plot(k_du["log"]["t"], k_du["log"]["h"], ls="-", color=MAU_PP[pp], lw=1.7,
                label=f"{pp} Bộ B đủ GH (cắt ga={k_du['t_pwr_lim']:.0f} s, eh={k_du['lech_h_max_m']:.0f} m)")
        ax.plot(k_bo["log"]["t"], k_bo["log"]["h"], ls=":", color=MAU_PP[pp], lw=1.2, alpha=0.8,
                label=f"{pp} bỏ GH (eh={k_bo['lech_h_max_m']:.0f} m)")
    ax.set_xlabel("Thời gian t [s]"); ax.set_ylabel("Độ cao h [m]")
    ax.set_title("(d) Đối chứng giới hạn nguồn: Bộ B 500 W (SOC₀=0,312) leo P3 120→300 m", fontsize=9.8, fontweight="bold")
    ax.grid(True, color="#e6e6e6"); ax.legend(fontsize=7.3)

    for ax in axs.flat:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.suptitle("So sánh 5 phương pháp bám quỹ đạo thông thường B1–B4b trên đường bay 3D P1–P5 (có đối chứng giới hạn)",
                 fontsize=11.6, fontweight="bold", y=0.985)
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.96))
    fig.savefig(path_png, dpi=135)
    plt.close(fig)


def _ghi_md(rows, path_md):
    md = [
        "# So sánh 5 phương pháp bám quỹ đạo thông thường B1, B3, B2, B4a, B4b trên đường bay 3D P1–P5",
        "",
        "Tạo bởi `scripts/so_sanh_phuong_phap.py` (Bước 2 & Bước 3 theo [docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 2–3 "
        "và các bình luận Issue #1 ngày 22/12/2026).",
        "",
        "## 1. Thiết lập công bằng và tiêu chí đánh giá",
        "",
        "- **5 phương pháp (`sim/phuong_phap_so_sanh.py`):** " + "; ".join(f"`{k}` ({TEN_PHUONG_PHAP[k]})" for k in PP_LIST) + ".",
        "- **So công bằng (chốt `#7941062084` và [docs/GIU_DO_CAO.md](../docs/GIU_DO_CAO.md)):** B1, B3, B2 và B4a dùng chung vòng trong "
        "góc nghiêng + giảm chấn hướng và chung vòng giữ độ cao/tốc độ chính **`DocLQI`** (vòng phụ **`DocBMRe`** chạy đối chứng ở mục 5, "
        "chỉ tính những lần thất bại biến mất khi bỏ giới hạn linh kiện); dùng chung `CascadeEMS` (bài 44) và đúng cùng chuỗi gió nhân quả.",
        "- **Máy bay:** chính **Bộ A `16,65 kg`** (`tao_uav(\"A\", 11.0)`), kiểm độ bền **Bộ A `13,65 kg`** (`khung=8.0`), "
        "và thử nguồn yếu **Bộ B `16,67 kg`** (Aerostak 500 W, `SOC₀ = 0,312`, bay `200 s` trên đoạn leo `120 → 300 m` của `P3`).",
        "- **Không loại lần bay thất bại:** mọi lần mất kiểm soát, lỗi bộ giải (≥ 10 bước liên tiếp), ngoài bao bay (`α` ngoài F1 > 0,5 s / `α > 20°` / `Va < V_stall`), "
        "lệch đường ngang `> 60 m`, lệch độ cao `> 30 m`, hoặc thiếu công suất bus đều tính vào **tỉ lệ thất bại**. "
        "Mọi ca thất bại ở phần quét độ khó được **đối chứng bỏ giới hạn linh kiện** trên đúng chuỗi gió đó.",
        "",
        "## 2. Thử nhẹ cả 5 phương pháp trên 5 đường bay có tọa độ P1–P5 (Bộ A 16,65 kg, gió 4 m/s + mil_nhe)",
        "",
        "| Đường bay | Phương pháp | Xếp loại | Lệch đường RMS / max (m) | Lệch độ cao max (m) | Giới hạn chạm trước (thời điểm) | Chạm cánh lái / ga nguồn (s) |",
        "|---|---|---|---|---|---|---|",
    ]
    p1 = [r for r in rows if r["nhom"] == "nam_duong"]
    for md_name in ["P1", "P2", "P3", "P4", "P5"]:
        for pp in PP_LIST:
            sub = [r for r in p1 if r["ma_duong"] == md_name and r["pp"] == pp]
            if not sub:
                continue
            r = sub[0]
            gh = f"{r['gioi_han_cham_truoc']} ({r['t_cham_dau']:.1f} s)" if r["t_cham_dau"] is not None else "không chạm"
            md.append(
                f"| {md_name} | `{pp}` | {r['xep_loai']} | {r['lech_duong_rms_m']:.1f} / {r['lech_duong_max_m']:.1f} | "
                f"{r['lech_h_max_m']:.1f} | {gh} | {r['t_sat_e'] + r['t_sat_a']:.2f} / {r['t_pwr_lim']:.2f} |"
            )

    md += [
        "",
        "## 3. Quét độ khó tăng dần trên P5 (gió 0, 4, 7, 10 m/s + mil_vua) kèm đối chứng bỏ giới hạn",
        "",
        "### 3.1 Bộ A `16,65 kg` (máy bay chính, `SEEDS = [1, 2, 3]` ở các mức có gió)",
        "",
        "Mỗi ô: **tỉ lệ thất bại % (`tb/tổng`)** | lệch đường max trung vị (m) | **do giới hạn (đối chứng)** | giới hạn chạm đầu phổ biến.",
        "",
        "| Gió TB (+ mil_vua) | B1 (L1) | B3 (Bão hòa lồng) | B2 (Tối ưu + gió) | B4a (MPC lệnh) | B4b (NMPC cánh lái) |",
        "|---|---|---|---|---|---|",
    ]
    p2_11 = [r for r in rows if r["nhom"] == "quet_gio_A11"]
    for w in GIO_MUC:
        cells = []
        for pp in PP_LIST:
            sub = [r for r in p2_11 if r["pp"] == pp and r["w_mean"] == w]
            n_t = len(sub)
            n_tb = sum(r["that_bai"] for r in sub)
            n_gh = sum(r["do_gioi_han"] for r in sub)
            med_e = float(np.median([r["lech_duong_max_m"] for r in sub]))
            gh_list = [r["gioi_han_cham_truoc"] for r in sub if r["t_cham_dau"] is not None]
            gh_top = max(set(gh_list), key=gh_list.count) if gh_list else "không"
            cells.append(f"**{100.0 * n_tb / max(n_t, 1):.0f}%** ({n_tb}/{n_t}; GH {n_gh}/{n_tb}); max {med_e:.0f}m; đầu: {gh_top}")
        md.append(f"| {w:g} m/s | " + " | ".join(cells) + " |")

    md += [
        "",
        "### 3.2 Kiểm độ bền ở Bộ A `13,65 kg` (khung 8 kg, gió 7 & 10 m/s + mil_vua)",
        "",
        "| Gió TB | B1 | B3 | B2 | B4a | B4b |",
        "|---|---|---|---|---|---|",
    ]
    p2_8 = [r for r in rows if r["nhom"] == "quet_gio_A8"]
    for w in (7.0, 10.0):
        cells = []
        for pp in PP_LIST:
            sub = [r for r in p2_8 if r["pp"] == pp and r["w_mean"] == w]
            n_t, n_tb, n_gh = len(sub), sum(r["that_bai"] for r in sub), sum(r["do_gioi_han"] for r in sub)
            med_e = float(np.median([r["lech_duong_max_m"] for r in sub])) if sub else np.nan
            cells.append(f"**{100.0 * n_tb / max(n_t, 1):.0f}%** ({n_tb}/{n_t}; GH {n_gh}/{n_tb}); max {med_e:.0f}m")
        md.append(f"| {w:g} m/s | " + " | ".join(cells) + " |")

    md += [
        "",
        "## 4. Bay dài thử giới hạn nguồn trên Bộ B `16,67 kg` (Aerostak 500 W, `SOC₀ = 0,312`, đoạn leo P3 `120 → 300 m`, `200 s`)",
        "",
        "| Phương pháp | Đủ giới hạn (Bộ B, SOC₀=0,312) | Lệch h max (m) | Cắt ga nguồn (s) | SOC min | Giới hạn chạm đầu | Đối chứng bỏ mọi giới hạn, ắc quy đầu 80 % | Kết luận |",
        "|---|---|---|---|---|---|---|---|",
    ]
    p3_b = [r for r in rows if r["nhom"] == "nguon_B_P3"]
    for pp in PP_LIST:
        sub = [r for r in p3_b if r["pp"] == pp]
        if not sub:
            continue
        r = sub[0]
        if r["that_bai"]:
            dc_s = "**đạt** (eh={:.1f} m)".format(r["dc_eh_max"]) if not r["dc_that_bai"] else f"vẫn thất bại ({','.join(r['dc_ly_do'])})"
            kl = "**hết khi bỏ mọi giới hạn**" if r["do_gioi_han"] else "cần xem thêm bộ lái"
        else:
            dc_s = "không cần (đủ GH đã đạt)"
            kl = "đạt (cắt ga {:.1f} s)".format(r["t_pwr_lim"])
        md.append(
            f"| `{pp}` | {r['xep_loai']} ({','.join(r['ly_do']) or 'đạt'}) | {r['lech_h_max_m']:.1f} | "
            f"{r['t_pwr_lim']:.1f} | {r['soc_min']:.3f} | {r['gioi_han_cham_truoc']} | {dc_s} | {kl} |"
        )

    md += [
        "",
        "## 5. Vòng dọc phụ `DocBMRe` (`BM + bù rẽ`) đối chiếu với vòng chính `DocLQI` trên P5 (Bộ A 16,65 kg, gió 7 m/s, kèm đối chứng)",
        "",
        "| Phương pháp | Vòng chính `DocLQI` (thất bại / do GH / lệch max / eh max) | Vòng phụ `DocBMRe` (thất bại / do GH / lệch max / eh max) |",
        "|---|---|---|",
    ]
    p4_doc = [r for r in rows if r["nhom"] == "vong_doc_BMre"]
    for pp in ("B1", "B3", "B2"):
        s_lqi = [r for r in p2_11 if r["pp"] == pp and r["w_mean"] == 7.0]
        s_bm = [r for r in p4_doc if r["pp"] == pp]
        f_lqi = (f"{sum(r['that_bai'] for r in s_lqi)}/{len(s_lqi)} (GH {sum(r['do_gioi_han'] for r in s_lqi)}); "
                 f"{np.median([r['lech_duong_max_m'] for r in s_lqi]):.1f} m; {np.median([r['lech_h_max_m'] for r in s_lqi]):.1f} m")
        f_bm = (f"{sum(r['that_bai'] for r in s_bm)}/{len(s_bm)} (GH {sum(r['do_gioi_han'] for r in s_bm)}); "
                f"{np.median([r['lech_duong_max_m'] for r in s_bm]):.1f} m; {np.median([r['lech_h_max_m'] for r in s_bm]):.1f} m")
        md.append(f"| `{pp}` | {f_lqi} | {f_bm} |")

    tong_quet = p2_11 + p2_8 + p3_b
    p5 = p2_11 + p2_8
    n_tb_all = sum(r["that_bai"] for r in tong_quet)
    n_gh_all = sum(r["do_gioi_han"] for r in tong_quet)
    md += [
        "",
        "![So sánh 5 phương pháp B1–B4b trên P1–P5 và đối chứng giới hạn](so_sanh_phuong_phap.png)",
        "",
        "## 6. Tóm tắt phát hiện Bước 2–3",
        "",
        f"- Quét độ khó trên P5 và nguồn yếu trên bộ B: {len(tong_quet)} lượt bay ({sum(r['pp'] != 'B4b' for r in tong_quet)} lượt dùng vòng dọc `DocLQI`, "
        f"{sum(r['pp'] == 'B4b' for r in tong_quet)} lượt của `B4b` có vòng dọc riêng), ghi nhận **{n_tb_all}** ca thất bại, "
        f"trong đó đối chứng bỏ giới hạn xác nhận **{n_gh_all}/{n_tb_all}** ca (**{100.0 * n_gh_all / max(n_tb_all, 1):.1f} %**) "
        "hết thất bại ngay khi bỏ giới hạn linh kiện.",
        f"- Riêng P5: {sum(r['that_bai'] for r in p5)}/{len(p5)} chuyến thất bại, {sum(r['do_gioi_han'] for r in p5)} chuyến hết thất bại khi bỏ mọi giới hạn. "
        "Các chuyến còn lại chưa quy được cho linh kiện.",
        f"- Bộ B, đoạn thẳng của P3, ắc quy đầu 31,2 %: {sum(r['that_bai'] for r in p3_b)}/{len(p3_b)} chuyến thất bại, {sum(r['do_gioi_han'] for r in p3_b)} chuyến hết khi bỏ mọi giới hạn. Phép thử tách riêng ở [soat_pr23/](soat_pr23/) cho thấy chỉ cần bỏ giới hạn nguồn. "
        "`B1`, `B3`, `B2` dùng chung vòng `DocLQI` nên trên đoạn thẳng này chỉ là một thí nghiệm.",
        "- Mục 2 chỉ bay 150–160 s đầu của mỗi đường: trên P2 và P3 máy bay chưa rẽ lần nào.",
        "- **Chưa dùng các số này làm bằng chứng:** các điểm phải sửa ở [docs/SOAT_PR23.md](../docs/SOAT_PR23.md).",
    ]
    md += dong_md(
        seeds=SEEDS,
        them=[
            f"5 phương pháp: {', '.join(PP_LIST)}; đường bay: P1–P5 (sim/duong_bay.py, Va = {VA:g} m/s)",
            "Máy bay: Bộ A 16,65 kg (chính), Bộ A 13,65 kg (độ bền), Bộ B 16,67 kg (nguồn yếu); EMS: CascadeEMS (bài 44)",
            "Đối chứng: mọi ca thất bại chạy lại cùng đường bay & chuỗi gió khi bỏ hết giới hạn linh kiện",
        ],
    )
    with open(path_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


def main():
    ap = argparse.ArgumentParser(description="So sánh 5 phương pháp B1–B4b trên đường bay P1–P5 kèm đối chứng giới hạn")
    ap.add_argument("--so-tien-trinh", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()

    t0 = time.perf_counter()
    viec = []

    # 1. Thử nhẹ cả 5 phương pháp trên cả 5 đường bay P1–P5 (Bộ A 16,65 kg, gió 4 m/s + mil_nhe, vòng dọc chính LQI)
    for md_name, kw_d, tmax in (
        ("P1", {}, 150.0),
        ("P2", {}, 150.0),
        ("P3", {}, 160.0),
        ("P4", {"so_vong": 3}, 150.0),
        ("P5", {"k_R": 1.2}, 150.0),
    ):
        for pp in PP_LIST:
            viec.append(("nam_duong", pp, md_name, kw_d, "A", 11.0, 4.0, "mil_nhe", 1, tmax, None, "LQI", False))

    # 2a. Quét độ khó theo gió 0, 4, 7, 10 m/s (+ mil_vua) trên P5 (k_R=1,0) với Bộ A 16,65 kg + đối chứng (LQI chính)
    for w in GIO_MUC:
        seeds_w = [1] if w == 0.0 else SEEDS
        muc_r = "khong" if w == 0.0 else "mil_vua"
        for s in seeds_w:
            for pp in PP_LIST:
                viec.append(("quet_gio_A11", pp, "P5", {"k_R": 1.0}, "A", 11.0, w, muc_r, s, 140.0, None, "LQI", True))

    # 2b. Kiểm độ bền khối lượng Bộ A 13,65 kg (khung 8 kg) ở gió 7 & 10 m/s + đối chứng (LQI chính)
    for w in (7.0, 10.0):
        for s in SEEDS:
            for pp in PP_LIST:
                viec.append(("quet_gio_A8", pp, "P5", {"k_R": 1.0}, "A", 8.0, w, "mil_vua", s, 140.0, None, "LQI", True))

    # 3. Bay dài thử giới hạn nguồn: Bộ B 16,67 kg (500 W), SOC₀ = 0,312, đoạn leo 120->300 m của P3 (200 s) + đối chứng
    for pp in PP_LIST:
        viec.append(("nguon_B_P3", pp, "P3_leo", {}, "B", 11.0, 4.0, "mil_nhe", 1, 200.0, 0.312, "LQI", True))

    # 4. Vòng dọc phụ DocBMRe cho B1–B3 trên P5 gió 7 m/s kèm đối chứng bỏ giới hạn (chốt #7941062084)
    for s in SEEDS:
        for pp in ("B1", "B3", "B2"):
            viec.append(("vong_doc_BMre", pp, "P5", {"k_R": 1.0}, "A", 11.0, 7.0, "mil_vua", s, 140.0, None, "BM_re", True))

    print(f"Chạy {len(viec)} lượt cơ sở (+ đối chứng bỏ giới hạn cho mọi ca thất bại) trên {a.so_tien_trinh} tiến trình...", flush=True)
    rows = []
    with ProcessPoolExecutor(max_workers=max(1, a.so_tien_trinh)) as ex:
        for i, r in enumerate(ex.map(_chay_mot, viec), 1):
            rows.append(r)
            if i % 20 == 0 or i == len(viec):
                print(f"  Tiến độ: {i}/{len(viec)} ({time.perf_counter() - t0:.1f} s)", flush=True)

    out_dir = os.path.join(ROOT, "results")
    os.makedirs(out_dir, exist_ok=True)
    path_md = os.path.join(out_dir, "so_sanh_phuong_phap.md")
    path_png = os.path.join(out_dir, "so_sanh_phuong_phap.png")
    _ve_hinh(rows, path_png)
    _ghi_md(rows, path_md)
    print(f"Đã ghi {path_md} và {path_png} trong {time.perf_counter() - t0:.1f} s.", flush=True)


if __name__ == "__main__":
    main()
