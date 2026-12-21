"""Thử gió (BẢN NHÁP): nhiệm vụ chuẩn (sim/kich_ban.py) với mô hình đầy đủ (V5 của T1) dưới các mức gió của sim/gio.py.

    Mức: không gió; BM Bảng 4.1 nhẹ / vừa (LUA_CHON.md G1, G2); MIL-F-8785C nhẹ / vừa tại h_ref = 100 m (bài 113).
    Mỗi mức chạy SEEDS chuỗi gió; cùng seed thì cùng chuỗi nhiễu trắng cho mọi mức (so sánh ghép cặp).
    Bộ mốc: BM Ch. 6, ωn = 9 rad/s (THI_NGHIEM.md: dự trữ ≥ 51°/6,8 dB trong 22,3-30 m/s ở trễ 0,046 s), vì ωn = 15
    mặc định tự dao động ở 30 m/s do trễ servo, làm lẫn tác động của gió.
    Mỗi lần chạy được kiểm giới hạn datasheet (sim/kiem_gioi_han.kiem): lần có vi phạm mức "hong" bị đánh dấu HỎNG
    và loại khỏi thống kê các chỉ tiêu hợp lệ.
    Ghi results/gio.md (trung vị [nhỏ nhất – lớn nhất] qua các seed hợp lệ) và results/gio.png (seed đầu).

    python scripts/thu_gio.py
"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV
from sim.kich_ban import chay, chi_tieu
from sim.kiem_gioi_han import kiem
from sim.gio import Gio

ROOT = os.path.join(os.path.dirname(__file__), "..")
MUC = [("không gió", "khong"), ("BM nhẹ", "bm_nhe"), ("BM vừa", "bm_vua"), ("MIL nhẹ", "mil_nhe"), ("MIL vừa", "mil_vua")]
SEEDS = [1, 2, 3, 4, 5]
WN_TH, DT, TEND, H_REF = 9.0, 0.01, 200.0, 100.0


def o(vals):
    """Định dạng ô bảng: trung vị [nhỏ nhất – lớn nhất]; rỗng (mọi lần đều HỎNG) ghi '—'."""
    if not vals:
        return "—"
    if any(isinstance(v, str) for v in vals):
        mk = [v for v in vals if not isinstance(v, str)]
        return f"{len(mk)}/{len(vals)} lần" if mk else "-"
    v = np.array(vals, float)
    f = lambda x: f"{x:.2f}" if abs(x) < 1e4 else f"{x:.3g}"
    return f(np.median(v)) if len(v) == 1 or np.ptp(v) == 0 else f"{f(np.median(v))} [{f(v.min())}–{f(v.max())}]"


def o_mat_kiem_soat(rs):
    """Đếm số lần mất kiểm soát trên toàn bộ lần chạy của một mức."""
    mk = [r["ct"]["mất kiểm soát (s)"] for r in rs if not isinstance(r["ct"]["mất kiểm soát (s)"], str)]
    return f"{len(mk)}/{len(rs)} lần" if mk else "-"


def o_hong_gh(rs):
    """Số lần HỎNG vượt giới hạn datasheet trên toàn bộ lần chạy của một mức (dạng k/N lần hoặc 0)."""
    k = sum(1 for r in rs if r["hong_gh"])
    return f"{k}/{len(rs)} lần" if k else "0"


def o_canh_bao(rs):
    """Số cảnh báo datasheet (trung vị [nhỏ nhất – lớn nhất]) trên các lần chạy hợp lệ."""
    hl = [r["n_cb"] for r in rs if not r["hong_gh"]]
    if not hl:
        return "—"
    v = np.array(hl, float)
    f = lambda x: f"{x:g}"
    return f(np.median(v)) if len(v) == 1 or np.ptp(v) == 0 else f"{f(np.median(v))} [{f(v.min())}–{f(v.max())}]"


def tao_bang_md(kq, sig):
    """Tạo bảng báo cáo markdown, loại lần chạy hong_gh=True khỏi thống kê các chỉ tiêu hợp lệ."""
    ten_cot = [t for t, _ in MUC]
    keys = list(kq[ten_cot[0]][0]["ct"].keys())
    md = ["# Thử gió: nhiệm vụ chuẩn, mô hình đầy đủ, bộ mốc BM ωn = 9 (tạo bởi scripts/thu_gio.py)", "",
          f"Mỗi mức có gió chạy {len(SEEDS)} chuỗi gió (seed {SEEDS[0]}–{SEEDS[-1]}); ô ghi trung vị [nhỏ nhất – lớn nhất] "
          f"trên các lần chạy hợp lệ. Bộ lọc Dryden dùng V = 25 m/s; mức MIL tính tại h = {H_REF:.0f} m.", "",
          "Quy tắc kiểm giới hạn datasheet (`sim/kiem_gioi_han.py`, `config/gioi_han.toml`): lần chạy có ít nhất một vi phạm "
          "mức `hong` bị đánh dấu **HỎNG** (`hong_gh = True`) và **bị loại khỏi thống kê** (trung vị, nhỏ nhất, lớn nhất) của "
          "các chỉ tiêu hợp lệ; nếu mọi lần chạy ở một mức đều HỎNG thì ô ghi `—`. Vi phạm mức `canh_bao` không làm hỏng lần "
          "chạy và được ghi kèm ở hàng \"cảnh báo datasheet (trung vị)\".", "",
          "| Mức | σu, σv, σw (m/s) | Lu, Lv, Lw (m) |", "|---|---|---|"]
    md += [f"| {t} | {', '.join(f'{x:.2f}' for x in sig[t][0])} | {', '.join(f'{x:.0f}' for x in sig[t][1])} |"
           for t in ten_cot if t != "không gió"]
    md += ["", "| Chỉ tiêu | " + " | ".join(ten_cot) + " |", "|---" * (len(ten_cot) + 1) + "|"]
    for k in keys:
        if k == "mất kiểm soát (s)":
            md.append("| " + k + " | " + " | ".join(o_mat_kiem_soat(kq[t]) for t in ten_cot) + " |")
            md.append("| HỎNG vượt giới hạn datasheet | " + " | ".join(o_hong_gh(kq[t]) for t in ten_cot) + " |")
            md.append("| cảnh báo datasheet (trung vị) | " + " | ".join(o_canh_bao(kq[t]) for t in ten_cot) + " |")
        else:
            md.append("| " + k + " | " + " | ".join(
                o([r["ct"][k] for r in kq[t] if not r["hong_gh"]]) for t in ten_cot) + " |")
    cac_hong = [(t, r["seed"], r["ly_do_hong"]) for t in ten_cot for r in kq[t] if r["hong_gh"]]
    if cac_hong:
        md += ["", "Chi tiết các lần HỎNG đã bị loại khỏi thống kê:"]
        for t, s, ld in cac_hong:
            md.append(f"- {t} (seed {s}): {'; '.join(ld)}")
    return md


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    kq, log0, sig = {}, {}, {}
    for ten, muc in MUC:
        kq[ten] = []
        for s in (SEEDS if muc != "khong" else SEEDS[:1]):
            g = Gio(muc, Tend=TEND, dt=DT, seed=s, h_ref=H_REF)
            L, info = chay(HybridUAV(dt=DT, gioi_han_nguon=True), gio=g, Tend=TEND, wn_th=WN_TH)
            vp = kiem(L)
            hong_gh = bool(vp.hong)
            ly_do_hong = [f"{v['ten']} ({v['gia_tri_xau_nhat']:.4g} {v['don_vi']})" for v in vp.hong]
            kq[ten].append(dict(seed=s, ct=chi_tieu(L, info), hong_gh=hong_gh,
                                n_hong=len(vp.hong), n_cb=len(vp.canh_bao), ly_do_hong=ly_do_hong))
            if s == SEEDS[0]:
                log0[ten] = L
                sig[ten] = (g.sigma, g.L)
        n_h = sum(r["hong_gh"] for r in kq[ten])
        print(f"{ten} xong (HỎNG datasheet: {n_h}/{len(kq[ten])})")

    md = tao_bang_md(kq, sig)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    open(os.path.join(ROOT, "results/gio.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(9, 11), sharex=True)
    for ten in ["không gió", "BM vừa", "MIL vừa"]:
        L = log0[ten]
        ax[0].plot(L["t"], L["h"], label=ten, lw=1)
        ax[1].plot(L["t"], L["Va"], lw=1)
        ax[2].plot(L["t"], np.degrees(L["de"]), lw=1)
        ax[3].plot(L["t"], L["dt_app"], lw=1)
    L = log0["không gió"]
    ax[0].plot(L["t"], L["h_c"], "k--", lw=.7, label="lệnh")
    ax[1].plot(L["t"], L["Va_c"], "k--", lw=.7)
    ax[2].axhline(27.5, c="k", ls=":", lw=.7); ax[2].axhline(-27.5, c="k", ls=":", lw=.7)
    ax[0].set_ylabel("h [m]"); ax[1].set_ylabel("Va [m/s]"); ax[2].set_ylabel("de [độ]"); ax[3].set_ylabel("ga thực tế")
    ax[3].set_xlabel("t [s]"); ax[0].legend(fontsize=8, ncol=4)
    ax[0].set_title(f"Nhiệm vụ chuẩn, seed {SEEDS[0]}, bộ mốc ωn = {WN_TH:g}")
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "results/gio.png"), dpi=110)
    plt.close(fig)
