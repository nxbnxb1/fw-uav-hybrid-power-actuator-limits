"""Thí nghiệm T1: cùng bộ điều khiển mốc (BM Ch. 6, có chống bão hòa tích phân) + cùng bộ quản lý năng lượng tạm,
cùng nhiệm vụ (sim/kich_ban.py), chỉ thêm dần từng giới hạn:

    V0 lý tưởng: cánh lái không giới hạn góc, tốc độ, không trễ; ga không giới hạn tốc độ; nguồn không cắt ga
    V1 + giới hạn góc cánh lái 27,5 độ
    V2 + giới hạn tốc độ cánh lái 178 độ/s
    V3 + trễ servo 0,046 s          (= servo đầy đủ, lựa chọn B1)
    V4 + giới hạn tốc độ ga 0,3 /s  (C2)
    V5 + nguồn cắt ga khi không cấp đủ (= mô hình đầy đủ)

Mọi khác biệt giữa các cột chỉ đến từ giới hạn được thêm. Chạy hai lệnh: lệnh bậc (lenh_chuan) và lệnh dốc
(lenh_doc, tốc độ leo giới hạn). Ghi results/T1.md (hai bảng + bảng so sánh RMS), results/T1.png (lệnh bậc),
results/T1_doc.png (lệnh dốc).

    python scripts/thi_nghiem_T1.py              # bộ mốc ω_n = 9 rad/s (bản chính, lý do: docs/THI_NGHIEM.md)
    python scripts/thi_nghiem_T1.py --wn 15      # bộ mốc cũ ω_n = 15 rad/s, ghi results/T1_wn15.* (không còn dùng)
"""
import argparse
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sim.model import HybridUAV
from sim.kich_ban import chay, chi_tieu, lenh_chuan, lenh_doc, rms_so_voi, TOC_DO_LEO

ROOT = os.path.join(os.path.dirname(__file__), "..")
VO_HAN = {"actuators.delta_max_deg": 1e3, "actuators.rate_max_deg_s": 1e6, "actuators.delay_servo": 0.0,
          "actuators.throttle_slew": 1e6}
BIEN_THE = [
    ("V0 lý tưởng", dict(VO_HAN), False),
    ("V1 +góc", {**VO_HAN, "actuators.delta_max_deg": 27.5}, False),
    ("V2 +tốc độ", {**VO_HAN, "actuators.delta_max_deg": 27.5, "actuators.rate_max_deg_s": 178.0}, False),
    ("V3 +trễ", {"actuators.throttle_slew": 1e6}, False),
    ("V4 +ga", {}, False),
    ("V5 +nguồn", {}, True),
]

LENH = [("lệnh bậc", lenh_chuan, ""), ("lệnh dốc", lenh_doc, "_doc")]
fmt = lambda v: v if isinstance(v, str) else (f"{v:.2f}" if abs(v) < 1e4 else f"{v:.3g}")


def bang(res, ten_cot):
    keys = list(res[0].keys())
    md = ["| Chỉ tiêu | " + " | ".join(ten_cot) + " |", "|---" * (len(ten_cot) + 1) + "|"]
    return md + ["| " + k + " | " + " | ".join(fmt(r[k]) for r in res) + " |" for k in keys]


def ve(logs, ten_cot, duong_dan):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(9, 11), sharex=True)
    for ten, L in zip(ten_cot, logs):
        ax[0].plot(L["t"], L["h"], label=ten, lw=1)
        ax[1].plot(L["t"], L["Va"], lw=1)
        ax[2].plot(L["t"], np.degrees(L["de"]), lw=1)
        ax[3].plot(L["t"], L["P_mot"], lw=1)
    ax[0].plot(logs[0]["t"], logs[0]["h_c"], "k--", lw=.7, label="lệnh")
    ax[1].plot(logs[0]["t"], logs[0]["Va_c"], "k--", lw=.7)
    ax[2].axhline(27.5, c="k", ls=":", lw=.7); ax[2].axhline(-27.5, c="k", ls=":", lw=.7)
    ax[0].set_ylabel("h [m]"); ax[1].set_ylabel("Va [m/s]"); ax[2].set_ylabel("de [độ]"); ax[3].set_ylabel("P động cơ [W]")
    ax[3].set_xlabel("t [s]"); ax[0].legend(fontsize=8, ncol=4)
    fig.tight_layout()
    fig.savefig(duong_dan, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    import warnings
    warnings.simplefilter("ignore")
    pa = argparse.ArgumentParser()
    pa.add_argument("--wn", type=float, default=9.0, help="ω_n vòng góc chúc ngóc của bộ mốc [rad/s], mặc định 9")
    WN = pa.parse_args().wn
    HAU_TO = "" if WN == 9.0 else f"_wn{WN:g}"
    ten_cot = [b[0] for b in BIEN_THE]
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    md = [f"# T1: thêm dần từng giới hạn, bộ mốc BM Ch. 6 với ω_n = {WN:g} rad/s (tạo bởi scripts/thi_nghiem_T1.py)", "",
          f"Lệnh dốc: độ cao tăng {TOC_DO_LEO:g} m/s từ 20 s (SIÊU THAM SỐ, lý do trong sim/kich_ban.py và "
          "results/kha_nang_leo.md); tốc độ và hướng giữ bậc như lệnh bậc. Không gió."]
    tat = {}
    for ten_lenh, lenh, duoi in LENH:
        res, logs = [], []
        for ten, ov, nguon in BIEN_THE:
            L, info = chay(HybridUAV(dt=0.01, overrides=ov, gioi_han_nguon=nguon), lenh=lenh, wn_th=WN)
            r = chi_tieu(L, info)
            r["RMS sai số độ cao so với lệnh dốc (m)"] = rms_so_voi(L, lenh_doc)
            res.append(r)
            logs.append(L)
            print(ten_lenh, ten, "xong")
        tat[ten_lenh] = res
        md += ["", f"## {ten_lenh.capitalize()}", ""] + bang(res, ten_cot)
        ve(logs, ten_cot, os.path.join(ROOT, f"results/T1{duoi}{HAU_TO}.png"))
    k_h, k_d, k_v = "RMS sai số độ cao (m)", "RMS sai số độ cao so với lệnh dốc (m)", "RMS sai số tốc độ (m/s)"
    md += ["", "## So sánh hai cách đo sai số", "",
           "Cột (a): chạy lệnh bậc, chấm so với lệnh bậc (cách cũ). (b): chạy lệnh bậc, chấm so với lệnh dốc "
           "(quỹ đạo tham chiếu khả thi). (c): chạy lệnh dốc, chấm so với lệnh dốc.", "",
           "| Biến thể | RMS độ cao (a) (m) | RMS độ cao (b) (m) | RMS độ cao (c) (m) | RMS tốc độ, lệnh bậc (m/s) | "
           "RMS tốc độ, lệnh dốc (m/s) | ga bị nguồn cắt, bậc / dốc (s) |", "|---|---|---|---|---|---|---|"]
    for i, ten in enumerate(ten_cot):
        b, d = tat["lệnh bậc"][i], tat["lệnh dốc"][i]
        md.append(f"| {ten} | {fmt(b[k_h])} | {fmt(b[k_d])} | {fmt(d[k_h])} | {fmt(b[k_v])} | {fmt(d[k_v])} | "
                  f"{fmt(b['thời gian ga bị cắt do nguồn (s)'])} / {fmt(d['thời gian ga bị cắt do nguồn (s)'])} |")
    open(os.path.join(ROOT, f"results/T1{HAU_TO}.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))
