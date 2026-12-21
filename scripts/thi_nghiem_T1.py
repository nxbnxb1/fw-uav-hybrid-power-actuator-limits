"""Thí nghiệm T1: cùng bộ điều khiển mốc (BM Ch. 6, có chống bão hòa tích phân) + cùng bộ quản lý năng lượng tạm,
cùng nhiệm vụ (sim/kich_ban.py), chỉ thêm dần từng giới hạn:

    V0 lý tưởng: cánh lái không giới hạn góc, tốc độ, không trễ; ga không giới hạn tốc độ; nguồn không cắt ga
    V1 + giới hạn góc cánh lái 27,5 độ
    V2 + giới hạn tốc độ cánh lái 178 độ/s
    V3 + trễ servo 0,046 s          (= servo đầy đủ, lựa chọn B1)
    V4 + giới hạn tốc độ ga 0,3 /s  (C2)
    V5 + nguồn cắt ga khi không cấp đủ (= mô hình đầy đủ)

Mọi khác biệt giữa các cột chỉ đến từ giới hạn được thêm. Chạy hai lệnh: lệnh bậc (lenh_chuan) và lệnh dốc
(lenh_doc, tốc độ leo giới hạn). Sau mỗi lần mô phỏng, kiểm tra toàn bộ giới hạn datasheet của linh kiện bằng
sim/kiem_gioi_han.py (Issue #1, mục 1): biến thể vượt mức HỎNG được đánh dấu trong bảng và liệt kê chi tiết ở cuối
báo cáo (vẫn chạy đủ V0–V5 để đối chứng, không dừng chương trình). Ghi results/T1.md (hai bảng + bảng so sánh RMS +
mục kiểm tra giới hạn datasheet), results/T1.png (lệnh bậc), results/T1_doc.png (lệnh dốc).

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
from sim.kiem_gioi_han import kiem, bao_cao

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
fmt = lambda v: (v if isinstance(v, str)
                 else (str(v) if isinstance(v, (int, np.integer)) and not isinstance(v, bool)
                       else (f"{v:.2f}" if abs(v) < 1e4 else f"{v:.3g}")))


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


def muc_kiem_gioi_han(tat_vp, ten_cot):
    """Tạo mục markdown '## Kiểm tra giới hạn datasheet' ở cuối báo cáo results/T1*.md."""
    md = [
        "",
        "## Kiểm tra giới hạn datasheet",
        "",
        "Kiểm tra tự động bằng `sim/kiem_gioi_han.py` theo bảng giới hạn linh kiện trong `config/gioi_han.toml` "
        "(chi tiết nguồn: `docs/GIOI_HAN.md`). **Quy tắc:** mọi lần mô phỏng vượt giới hạn datasheet mức **HỎNG** "
        "bị tính hỏng, **không được báo cáo như kết quả hợp lệ**. Vì T1 là thí nghiệm so sánh đối chứng V0–V5 "
        "(V0–V4 bỏ dần giới hạn phần mềm/nguồn), chương trình chạy đủ mọi biến thể, đánh dấu HỎNG trong bảng và "
        "liệt kê chi tiết vi phạm bên dưới.",
        "",
    ]
    ds_hong = []
    for ten_lenh, _, _ in LENH:
        for ten, vp in zip(ten_cot, tat_vp[ten_lenh]):
            if vp.hong:
                ds_hong.append((ten_lenh, ten, vp))
    if ds_hong:
        md += [f"**Phát hiện {len(ds_hong)} lần chạy HỎNG (vượt giới hạn datasheet, không hợp lệ):**", ""]
        for ten_lenh, ten, vp in ds_hong:
            md += [
                f"### {ten_lenh.capitalize()} — {ten} [HỎNG: {len(vp.hong)} vi phạm HỎNG, {len(vp.canh_bao)} cảnh báo]",
                "",
                bao_cao(vp),
                "",
            ]
    else:
        md += [
            "Không có biến thể nào vượt giới hạn datasheet mức **HỎNG** (0 lần chạy HỎNG ở cả lệnh bậc và lệnh dốc).",
            "",
        ]
    ds_cb = []
    for ten_lenh, _, _ in LENH:
        for ten, vp in zip(ten_cot, tat_vp[ten_lenh]):
            if not vp.hong and vp.canh_bao:
                ds_cb.append((ten_lenh, ten, vp))
    if ds_cb:
        md += [
            "### Tóm tắt cảnh báo (không làm hỏng lần chạy)",
            "",
            "| Lệnh | Biến thể | Trạng thái | Số cảnh báo | Chi tiết cảnh báo |",
            "|---|---|---|---|---|",
        ]
        for ten_lenh, ten, vp in ds_cb:
            ct = "; ".join(
                f"{v['ten']} (`{v['khoa']}`: {v['gia_tri_xau_nhat']:.4g} {v['don_vi']}, "
                f"vượt {v['thoi_gian_vuot_s']:.2f} s, dài nhất {v['chuoi_dai_nhat_s']:.2f} s)"
                for v in vp.canh_bao
            )
            md.append(f"| {ten_lenh} | {ten} | hợp lệ | {len(vp.canh_bao)} | {ct} |")
        md.append("")
    bo_qua = sorted({k for vps in tat_vp.values() for vp in vps for k in vp.bo_qua})
    if bo_qua:
        md += [f"Lưu ý: khóa thiếu bị bỏ qua khi kiểm tra: {', '.join(bo_qua)}.", ""]
    return md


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
    tat, tat_vp = {}, {}
    for ten_lenh, lenh, duoi in LENH:
        res, logs, vps = [], [], []
        for ten, ov, nguon in BIEN_THE:
            L, info = chay(HybridUAV(dt=0.01, overrides=ov, gioi_han_nguon=nguon), lenh=lenh, wn_th=WN)
            vp = kiem(L)
            r = chi_tieu(L, info)
            r["RMS sai số độ cao so với lệnh dốc (m)"] = rms_so_voi(L, lenh_doc)
            r["vi phạm datasheet HỎNG"] = f"HỎNG ({len(vp.hong)})" if vp.hong else "0"
            r["cảnh báo datasheet"] = len(vp.canh_bao)
            res.append(r)
            logs.append(L)
            vps.append(vp)
            trang_thai = f"HỎNG ({len(vp.hong)})" if vp.hong else "đạt"
            print(ten_lenh, ten, f"xong ({trang_thai}, {len(vp.canh_bao)} cảnh báo)", flush=True)
        tat[ten_lenh] = res
        tat_vp[ten_lenh] = vps
        ten_cot_bang = [f"{ten} [HỎNG]" if vp.hong else ten for ten, vp in zip(ten_cot, vps)]
        md += ["", f"## {ten_lenh.capitalize()}", ""] + bang(res, ten_cot_bang)
        ve(logs, ten_cot, os.path.join(ROOT, f"results/T1{duoi}{HAU_TO}.png"))
    k_h, k_d, k_v = "RMS sai số độ cao (m)", "RMS sai số độ cao so với lệnh dốc (m)", "RMS sai số tốc độ (m/s)"
    md += ["", "## So sánh hai cách đo sai số", "",
           "Cột (a): chạy lệnh bậc, chấm so với lệnh bậc (cách cũ). (b): chạy lệnh bậc, chấm so với lệnh dốc "
           "(quỹ đạo tham chiếu khả thi). (c): chạy lệnh dốc, chấm so với lệnh dốc.", "",
           "| Biến thể | RMS độ cao (a) (m) | RMS độ cao (b) (m) | RMS độ cao (c) (m) | RMS tốc độ, lệnh bậc (m/s) | "
           "RMS tốc độ, lệnh dốc (m/s) | ga bị nguồn cắt, bậc / dốc (s) | Trạng thái datasheet (bậc / dốc) |",
           "|---|---|---|---|---|---|---|---|"]
    for i, ten in enumerate(ten_cot):
        b, d = tat["lệnh bậc"][i], tat["lệnh dốc"][i]
        vb, vd = tat_vp["lệnh bậc"][i], tat_vp["lệnh dốc"][i]
        tb = f"**HỎNG ({len(vb.hong)})**" if vb.hong else "hợp lệ"
        td = f"**HỎNG ({len(vd.hong)})**" if vd.hong else "hợp lệ"
        md.append(f"| {ten} | {fmt(b[k_h])} | {fmt(b[k_d])} | {fmt(d[k_h])} | {fmt(b[k_v])} | {fmt(d[k_v])} | "
                  f"{fmt(b['thời gian ga bị cắt do nguồn (s)'])} / {fmt(d['thời gian ga bị cắt do nguồn (s)'])} | "
                  f"{tb} / {td} |")
    md += muc_kiem_gioi_han(tat_vp, ten_cot)
    with open(os.path.join(ROOT, f"results/T1{HAU_TO}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
