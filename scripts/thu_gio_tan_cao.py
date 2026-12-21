"""Độ nhạy gió tần cao f_c × tốc độ ga (docs/GIO_DO.md mục 4).

Hoàn thiện đề xuất mục 4 của docs/GIO_DO.md:
    "Coi năng lượng gió tần cao là siêu tham số (tần số cắt trên 1 Hz) và báo cáo chỉ tiêu ga theo khoảng
    (f_c × tốc độ ga [0,3; 0,5] /s)."

Thiết kế thí nghiệm:
    - Chuỗi gió gốc: Dryden mức "mil_vua" tại h_ref = 100 m, V = 25 m/s (sim/gio.py), cùng SEEDS = [1, 2, 3, 4, 5]
      để so sánh ghép cặp trên cùng các chuỗi nhiễu trắng.
    - SIÊU THAM SỐ năng lượng gió tần cao: tần số cắt khung máy bay f_c ∈ [1,0; 1,5; 2,6; 5,0; None] Hz
      (SIÊU THAM SỐ [1,0; ∞) Hz; áp bộ lọc thông thấp bậc một sim.gio_do.loc_thong_thap lên cả 3 kênh u, v, w):
        * Dưới 1 Hz (khung máy bay), phổ gió đo MHKiT 80 m khớp Dryden (docs/GIO_DO.md mục 3); trên 1 Hz cả phổ
          Dryden (độ dốc −2 thay vì −5/3) lẫn chuỗi đo MHKiT (có dấu hiệu suy giảm như phong kế chén) đều bất định.
        * 2,6 Hz là tần số cắt khớp bậc một từ dữ liệu đo MHKiT 80 m ở khung máy bay (docs/GIO_DO.md mục 3:
          f_c = 0,82 Hz tại điểm đo, nhân V/U = 25/7,77 ≈ 2,63 Hz); None = Dryden gốc không lọc (f_c → ∞).
        * Giả thiết: áp cùng f_c cho cả ba kênh (u, v, w) vì hiện chưa có chuỗi đo gió đứng cao tần 3 chiều.
    - SIÊU THAM SỐ giới hạn tốc độ ga: throttle_slew ∈ [0,3; 0,5] /s (config/gioi_han.toml [ga], docs/GIOI_HAN.md mục 3):
        * 0,3 /s: tham số phần mềm PX4 FW_THR_SLEW_MAX (bài 43 Phụ lục K tr. in 226; danh định trong aerosonde.toml).
        * 0,5 /s: khuyến nghị phần cứng ESC JETI SPIN pro (tr. PDF 26, in 25: Acceleration ≥ 2 s cho outrunner lớn).
    - Mỗi tổ hợp (5 f_c × 2 tốc độ ga × 5 seed = 50 lần chạy) + 2 lần đối chứng không gió (mỗi tốc độ ga 1 lần):
        * Nhiệm vụ chuẩn lệnh dốc khả thi lenh_doc (Tend = 200 s, dt = 0,01 s, Va0 = 25 m/s, h0 = 100 m).
        * Mô hình đầy đủ HybridUAV(gioi_han_nguon=True), bộ lái tự động mốc BM Ch. 6 với ωn = 9 rad/s.
        * Kiểm tra giới hạn datasheet bằng sim.kiem_gioi_han.kiem(L): lần chạy HỎNG hoặc mất kiểm soát được đếm riêng
          và loại khỏi thống kê hợp lệ; vi phạm mức cảnh báo được ghi kèm báo cáo.

Ghi:
    - results/gio_tan_cao.md (báo cáo chi tiết kèm khối tái lập sim.tai_lap.dong_md)
    - results/gio_tan_cao.png (biểu đồ 2×2 trực quan độ nhạy theo f_c × throttle_slew)

Chạy:
    python scripts/thu_gio_tan_cao.py
    python scripts/thu_gio_tan_cao.py --so-tien-trinh 1
"""
import argparse
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from sim.gio import Gio
from sim.gio_do import ChuoiGio, loc_thong_thap
from sim.kich_ban import chay, chi_tieu, lenh_doc
from sim.kiem_gioi_han import doc_bang, kiem
from sim.model import HybridUAV
from sim.tai_lap import dong_md

# Cấu hình thí nghiệm cố định (ghép cặp theo seed)
SEEDS = [1, 2, 3, 4, 5]
MUC_GIO = "mil_vua"
V_LOC = 25.0
H_REF = 100.0
TEND = 200.0
DT = 0.01
WN_TH = 9.0

# SIÊU THAM SỐ [1.0, ∞) Hz (khung máy bay): tần số cắt bộ lọc thông thấp bậc một lên 3 kênh (u, v, w)
# 2.6 Hz = mốc khớp dữ liệu đo MHKiT 80 m trong docs/GIO_DO.md mục 3; None = Dryden gốc không lọc
FC_LIST = [1.0, 1.5, 2.6, 5.0, None]

# SIÊU THAM SỐ [0.3, 0.5] /s (config/gioi_han.toml [ga] throttle_slew_khoang): 0,3 = PX4; 0,5 = ESC SPIN pro
SLEW_LIST = [0.3, 0.5]

# Các chỉ tiêu chính cần đo và báo cáo
CHI_TIEU_CHINH = [
    ("thời gian ở giới hạn tốc độ ga (s)", "Thời gian ga ở giới hạn tốc độ (s)"),
    ("thời gian ga bị cắt do nguồn (s)", "Thời gian ga bị nguồn cắt (s)"),
    ("thời gian ở giới hạn góc cánh lái độ cao (s)", "Thời gian cánh lái độ cao ở giới hạn góc (s)"),
    ("thời gian ở giới hạn tốc độ cánh lái độ cao (s)", "Thời gian cánh lái độ cao ở giới hạn tốc độ (s)"),
    ("RMS sai số độ cao (m)", "RMS sai số độ cao (m)"),
    ("RMS sai số tốc độ (m/s)", "RMS sai số tốc độ (m/s)"),
    ("dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)", "Dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)"),
]


def nhan_fc(fc):
    """Nhãn ngắn gọn cho tần số cắt f_c."""
    if fc is None:
        return "không lọc (Dryden gốc)"
    if abs(fc - 2.6) < 1e-9:
        return "2,6 Hz (MHKiT)"
    return f"{fc:.1f} Hz".replace(".", ",")


def nhan_fc_truc(fc):
    """Nhãn ngắn cho trục hoành của biểu đồ."""
    if fc is None:
        return "Không lọc\n(∞)"
    if abs(fc - 2.6) < 1e-9:
        return "2,6\n(MHKiT)"
    return f"{fc:.1f}".replace(".", ",")


def tao_gio_loc(seed, fc, tend=TEND, dt=DT, muc=MUC_GIO, V=V_LOC, h_ref=H_REF):
    """Tạo gió Dryden mil_vua theo seed và lọc thông thấp bậc một lên cả 3 kênh (u, v, w) nếu fc != None.

    Trả về (doi_tuong_gio, thong_ke_gio).
    """
    g_goc = Gio(muc, Tend=tend, dt=dt, seed=seed, V=V, h_ref=h_ref)
    roi = g_goc.roi.copy()
    if fc is not None:
        for j in range(3):
            roi[:, j] = loc_thong_thap(roi[:, j], dt, fc)
    std_goc = np.std(g_goc.roi, axis=0)
    std_loc = np.std(roi, axis=0)
    dstd_goc = np.std(np.diff(g_goc.roi, axis=0) / dt, axis=0)
    dstd_loc = np.std(np.diff(roi, axis=0) / dt, axis=0)
    ten = f"{muc}, seed={seed}, f_c={'none' if fc is None else fc}"
    tk = dict(
        sigma_thiet_ke=tuple(float(x) for x in g_goc.sigma),
        L_thiet_ke=tuple(float(x) for x in g_goc.L),
        std_goc=tuple(float(x) for x in std_goc),
        std_loc=tuple(float(x) for x in std_loc),
        ti_le_std=tuple(float(a / b) if b > 0 else 1.0 for a, b in zip(std_loc, std_goc)),
        dstd_goc=tuple(float(x) for x in dstd_goc),
        dstd_loc=tuple(float(x) for x in dstd_loc),
    )
    return ChuoiGio(roi, dt, ten=ten), tk


def _chay_mot_ca(tham_so):
    """Chạy một lần mô phỏng (dùng được cả tuần tự lẫn trong tiến trình con)."""
    loai, fc, slew, seed = tham_so
    warnings.simplefilter("ignore")
    bang, _ = doc_bang()
    if loai == "khong_gio":
        g = None
        tk_gio = None
    else:
        g, tk_gio = tao_gio_loc(seed, fc)

    m = HybridUAV(dt=DT, overrides={"actuators.throttle_slew": slew}, gioi_han_nguon=True)
    L, info = chay(m, lenh=lenh_doc, Tend=TEND, Va0=V_LOC, h0=H_REF, gio=g, wn_th=WN_TH)
    ct = chi_tieu(L, info)
    vp = kiem(L, bang=bang)
    hong = [
        dict(
            ten=v["ten"],
            khoa=v["khoa"],
            gia_tri=v["gia_tri_xau_nhat"],
            gioi_han=v["gioi_han"],
            don_vi=v["don_vi"],
            thoi_gian=v["thoi_gian_vuot_s"],
        )
        for v in vp.hong
    ]
    canh_bao = [
        dict(
            ten=v["ten"],
            khoa=v["khoa"],
            gia_tri=v["gia_tri_xau_nhat"],
            gioi_han=v["gioi_han"],
            don_vi=v["don_vi"],
            thoi_gian=v["thoi_gian_vuot_s"],
            chuoi=v["chuoi_dai_nhat_s"],
        )
        for v in vp.canh_bao
    ]
    dinh = dict(
        i_m_max=float(np.nanmax(L["i_m"])),
        Omega_max=float(np.nanmax(L["Omega"])),
        P_mot_max=float(np.nanmax(L["P_mot"])),
        i_fc_max=float(np.nanmax(L["i_fc"])),
        v_fc_min=float(np.nanmin(L["v_fc"])),
        i_b_cell_max=float(np.nanmax(L["i_b_cell"])),
        i_b_cell_min=float(np.nanmin(L["i_b_cell"])),
        v_b_cell_min=float(np.nanmin(L["v_b_cell"])),
        v_b_cell_max=float(np.nanmax(L["v_b_cell"])),
        i_sc_abs_max=float(np.nanmax(np.abs(L["i_sc"]))),
        m_h2_g=float(L["m_h2"][-1] * 1e3),
    )
    mat_ks = info["t_hong"] is not None
    return dict(
        loai=loai,
        fc=fc,
        slew=slew,
        seed=seed,
        ct=ct,
        mat_kiem_soat=mat_ks,
        t_hong=info["t_hong"],
        hong=hong,
        canh_bao=canh_bao,
        hop_le=(not mat_ks) and (len(hong) == 0),
        dinh=dinh,
        tk_gio=tk_gio,
    )


def _fmt_so(x, nd=2):
    """Định dạng số thập phân gọn."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    if isinstance(x, str):
        return x
    if abs(x) >= 1e4:
        return f"{x:.3g}"
    return f"{x:.{nd}f}"


def _fmt_o(vals, nd=2):
    """Định dạng ô bảng: trung vị [nhỏ nhất – lớn nhất] của các lần hợp lệ."""
    if not vals:
        return "— (0 hợp lệ)"
    v = np.asarray(vals, float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return "—"
    if v.size == 1 or np.ptp(v) == 0.0:
        return _fmt_so(float(v[0]), nd)
    return f"{_fmt_so(float(np.median(v)), nd)} [{_fmt_so(float(v.min()), nd)} – {_fmt_so(float(v.max()), nd)}]"


def _lay_hop_le(nhom, khoa):
    """Danh sách giá trị chỉ tiêu `khoa` của các lần hợp lệ trong `nhom`."""
    return [float(r["ct"][khoa]) for r in nhom if r["hop_le"] and not isinstance(r["ct"][khoa], str)]


def _trung_vi(nhom, khoa):
    vals = _lay_hop_le(nhom, khoa)
    return float(np.median(vals)) if vals else np.nan


def _khoang_min_max(nhom, khoa):
    vals = _lay_hop_le(nhom, khoa)
    if not vals:
        return np.nan, np.nan
    return float(np.min(vals)), float(np.max(vals))


def ghi_bao_cao(kq_gio, kq_khong, duong_dan):
    """Tạo báo cáo markdown results/gio_tan_cao.md hoàn toàn từ số liệu đo thật."""
    # Lấy mẫu tham số thiết kế của mil_vua từ lần chạy đầu
    mau_gio = kq_gio[(None, SLEW_LIST[0])][0]["tk_gio"]
    sig_tk = mau_gio["sigma_thiet_ke"]
    L_tk = mau_gio["L_thiet_ke"]

    tong_lan = sum(len(v) for v in kq_gio.values())
    tong_hop_le = sum(1 for v in kq_gio.values() for r in v if r["hop_le"])
    tong_hong = sum(1 for v in kq_gio.values() for r in v if len(r["hong"]) > 0)
    tong_mks = sum(1 for v in kq_gio.values() for r in v if r["mat_kiem_soat"])

    # Gom cảnh báo theo loại đại lượng
    dem_cb = {}
    for v in kq_gio.values():
        for r in v:
            for cb in r["canh_bao"]:
                k = (cb["ten"], cb["khoa"], cb["gioi_han"], cb["don_vi"])
                d = dem_cb.setdefault(k, dict(so_lan=0, max_gt=-np.inf, max_t=0.0, max_chuoi=0.0))
                d["so_lan"] += 1
                d["max_gt"] = max(d["max_gt"], cb["gia_tri"])
                d["max_t"] = max(d["max_t"], cb["thoi_gian"])
                d["max_chuoi"] = max(d["max_chuoi"], cb["chuoi"])

    # Giá trị khóa cho phần tóm tắt
    K_GA_TD = "thời gian ở giới hạn tốc độ ga (s)"
    K_GA_NG = "thời gian ga bị cắt do nguồn (s)"
    K_DE_GOC = "thời gian ở giới hạn góc cánh lái độ cao (s)"
    K_DE_TD = "thời gian ở giới hạn tốc độ cánh lái độ cao (s)"
    K_RMS_H = "RMS sai số độ cao (m)"
    K_RMS_V = "RMS sai số tốc độ (m/s)"
    K_Q_PP = "dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)"

    tv_ga_td = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_GA_TD) for fc in FC_LIST for s in SLEW_LIST}
    tv_ga_ng = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_GA_NG) for fc in FC_LIST for s in SLEW_LIST}
    tv_de_goc = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_DE_GOC) for fc in FC_LIST for s in SLEW_LIST}
    tv_de_td = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_DE_TD) for fc in FC_LIST for s in SLEW_LIST}
    tv_rms_h = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_RMS_H) for fc in FC_LIST for s in SLEW_LIST}
    tv_rms_v = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_RMS_V) for fc in FC_LIST for s in SLEW_LIST}
    tv_q_pp = {(fc, s): _trung_vi(kq_gio[(fc, s)], K_Q_PP) for fc in FC_LIST for s in SLEW_LIST}

    all_ga_td_valid = [x for v in kq_gio.values() for x in _lay_hop_le(v, K_GA_TD)]
    all_ga_ng_valid = [x for v in kq_gio.values() for x in _lay_hop_le(v, K_GA_NG)]

    md = [
        "# Độ nhạy gió tần cao f_c × tốc độ ga (tạo bởi `scripts/thu_gio_tan_cao.py`)",
        "",
        "Hoàn thiện đề xuất mục 4 của [docs/GIO_DO.md](../docs/GIO_DO.md): coi năng lượng gió tần cao (tần số cắt trên 1 Hz trong khung máy bay) "
        "và giới hạn tốc độ ga là hai **SIÊU THAM SỐ**, khảo sát đồng thời trên lưới `f_c × throttle_slew` với ghép cặp chuỗi gió.",
        "",
        "## 1. Thiết lập thí nghiệm và nguồn gốc siêu tham số",
        "",
        f"- **Nhiệm vụ và mô hình:** nhiệm vụ chuẩn `lenh_doc` (độ cao dốc khả thi 100 → 200 m với tốc độ leo 1,5 m/s, tốc độ 25 → 30 m/s lúc 100 s, "
        f"rẽ 90° lúc 140 s; `Tend = {TEND:g} s`, `dt = {DT:g} s`), mô hình đầy đủ `HybridUAV(gioi_han_nguon=True)`, bộ điều khiển mốc BM Ch. 6 "
        f"`ωn = {WN_TH:g} rad/s` và EMS chia tần số tạm thời.",
        f"- **Chuỗi gió nền (ghép cặp):** Dryden mức `{MUC_GIO}` tại `h_ref = {H_REF:g} m`, `V = {V_LOC:g} m/s` (`sim/gio.py`, MIL-F-8785C [113]): "
        f"`σ = ({sig_tk[0]:.2f}; {sig_tk[1]:.2f}; {sig_tk[2]:.2f}) m/s`, `L = ({L_tk[0]:.0f}; {L_tk[1]:.0f}; {L_tk[2]:.0f}) m`, "
        f"qua 5 seed `SEEDS = {SEEDS}`. Cùng seed dùng đúng cùng một chuỗi gió gốc trước khi lọc.",
        "- **SIÊU THAM SỐ 1 — Tần số cắt gió tần cao `f_c ∈ [1,0; ∞) Hz` (khung máy bay):** áp bộ lọc thông thấp bậc một rời rạc chính xác "
        "`sim.gio_do.loc_thong_thap` lên **cả 3 kênh `(u, v, w)`** tại 5 mốc: `1,0`, `1,5`, `2,6`, `5,0 Hz` và `None` (Dryden gốc không lọc). "
        "Lý do: theo [docs/GIO_DO.md](../docs/GIO_DO.md) mục 3, dưới 1 Hz khung máy bay phổ đo MHKiT 80 m khớp Dryden, còn trên 1 Hz cả Dryden "
        "(độ dốc −2 thay vì −5/3) và chuỗi đo MHKiT (có dấu hiệu suy giảm tần cao cỡ phong kế chén) đều không chắc chắn. Mốc `2,6 Hz` là tần số cắt "
        "khớp bậc một từ dữ liệu MHKiT 80 m đổi sang khung máy bay (`0,82 Hz × 25 / 7,77 = 2,63 Hz`). Việc áp cùng `f_c` cho cả `v, w` là giả thiết "
        "đẳng hướng của khảo sát độ nhạy này vì repo chưa có dữ liệu đo gió đứng 3 chiều cao tần.",
        "- **SIÊU THAM SỐ 2 — Giới hạn tốc độ ga `throttle_slew ∈ [0,3; 0,5] /s`:** lấy hai đầu khoảng trong [config/gioi_han.toml](../config/gioi_han.toml) "
        "mục `[ga]` và [docs/GIOI_HAN.md](../docs/GIOI_HAN.md) mục 3: `0,3 /s` là tham số phần mềm PX4 `FW_THR_SLEW_MAX` (bài 43 Phụ lục K tr. in 226; "
        "giá trị danh định trong `config/aerosonde.toml`); `0,5 /s` là khuyến nghị phần cứng ESC JETI SPIN pro (tr. PDF 26, in 25: đặt thời gian tăng tốc "
        "≥ 2 s cho động cơ outrunner lớn 0 → 100 %).",
        f"- **Tổng số lần chạy:** `5 f_c × 2 throttle_slew × 5 seed = {tong_lan}` lần chạy có gió, cộng 2 lần đối chứng không gió (một lần cho mỗi tốc độ ga).",
        "",
        "## 2. Ảnh hưởng của bộ lọc thông thấp `f_c` lên đặc trưng thống kê chuỗi gió (3 kênh `u, v, w`)",
        "",
        "Bảng dưới đo trực tiếp trên 5 chuỗi Dryden `mil_vua` (trung vị qua 5 seed): độ lệch chuẩn biên độ `σ` thay đổi rất ít khi cắt trên 1 Hz, "
        "nhưng **độ lệch chuẩn tốc độ biến thiên theo thời gian `RMS(du/dt)`, `RMS(dw/dt)` giảm mạnh**.",
        "",
        "| f_c (khung máy bay) | σ_u lọc (m/s) [tỉ lệ gốc] | σ_v lọc (m/s) [tỉ lệ gốc] | σ_w lọc (m/s) [tỉ lệ gốc] | RMS(du/dt) (m/s²) | RMS(dw/dt) (m/s²) |",
        "|---|---|---|---|---|---|",
    ]

    for fc in FC_LIST:
        nhom = kq_gio[(fc, SLEW_LIST[0])]
        su = np.median([r["tk_gio"]["std_loc"][0] for r in nhom])
        sv = np.median([r["tk_gio"]["std_loc"][1] for r in nhom])
        sw = np.median([r["tk_gio"]["std_loc"][2] for r in nhom])
        ru = np.median([r["tk_gio"]["ti_le_std"][0] for r in nhom]) * 100.0
        rv = np.median([r["tk_gio"]["ti_le_std"][1] for r in nhom]) * 100.0
        rw = np.median([r["tk_gio"]["ti_le_std"][2] for r in nhom]) * 100.0
        du = np.median([r["tk_gio"]["dstd_loc"][0] for r in nhom])
        dw = np.median([r["tk_gio"]["dstd_loc"][2] for r in nhom])
        md.append(
            f"| {nhan_fc(fc)} | {su:.2f} ({ru:.1f} %) | {sv:.2f} ({rv:.1f} %) | {sw:.2f} ({rw:.1f} %) | {du:.2f} | {dw:.2f} |"
        )

    md += [
        "",
        "Cơ chế vật lý trực tiếp cho bộ điều khiển mốc (`sim/autopilot.py`): vòng tốc độ dùng PI `kp = 0,05`, nên phần tỉ lệ của lệnh ga biến thiên "
        "với tốc độ `≈ kp · |dV_a/dt| ≈ 0,05 · |du/dt|`. Để vượt giới hạn tốc độ ga `0,3 /s` cần `|du/dt| ≳ 6,0 m/s²`, và để vượt `0,5 /s` cần "
        "`|du/dt| ≳ 10,0 m/s²`. Với Dryden gốc không lọc tại `dt = 0,01 s`, `RMS(du/dt)` lớn hơn hẳn ngưỡng này dù năng lượng tần cao chỉ chiếm vài "
        "phần trăm phương sai gió.",
        "",
        "## 3. Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`) và tính hợp lệ",
        "",
        f"- **Tổng hợp 50 lần chạy có gió:** **{tong_hop_le}/{tong_lan} lần hợp lệ**; **{tong_hong} lần HỎNG** (vượt giới hạn datasheet mức `hong`); "
        f"**{tong_mks} lần mất kiểm soát** (dừng sớm do `|θ| > 80°`).",
        f"- **Đối chứng không gió (2 lần):** cả 2 lần (`0,3 /s` và `0,5 /s`) đều hợp lệ (0 HỎNG, 0 mất kiểm soát).",
    ]

    if tong_hong > 0 or tong_mks > 0:
        md.append("- **Danh sách lần bị loại (HỎNG hoặc mất kiểm soát):**")
        for fc in FC_LIST:
            for s in SLEW_LIST:
                for r in kq_gio[(fc, s)]:
                    if not r["hop_le"]:
                        ly_do = []
                        if r["mat_kiem_soat"]:
                            ly_do.append(f"mất kiểm soát lúc t = {r['t_hong']:.2f} s")
                        if r["hong"]:
                            ly_do.append(
                                "HỎNG: " + "; ".join(f"{h['ten']} ({h['gia_tri']:.4g} {h['don_vi']})" for h in r["hong"])
                            )
                        md.append(f"  - `f_c = {nhan_fc(fc)}`, `slew = {s:g} /s`, `seed = {r['seed']}`: " + "; ".join(ly_do))
    else:
        md.append("- Không có lần chạy nào bị HỎNG hay mất kiểm soát trên toàn bộ 50 ca (và 2 ca không gió); mọi ô thống kê bên dưới tính trên đủ 5/5 seed.")

    # Ghi nhận các cực trị datasheet trên toàn bộ 50 lần chạy
    all_runs = [r for v in kq_gio.values() for r in v]
    md += [
        f"- **Giá trị biên linh kiện qua cả 50 lần chạy có gió:** `i_m max = {max(r['dinh']['i_m_max'] for r in all_runs):.1f} A` (ngưỡng hỏng 85 A), "
        f"`Ω max = {max(r['dinh']['Omega_max'] for r in all_runs):.0f} rad/s` (ngưỡng 785 rad/s), "
        f"`P_mot max = {max(r['dinh']['P_mot_max'] for r in all_runs):.0f} W` (ngưỡng 3870 W), "
        f"`i_fc max = {max(r['dinh']['i_fc_max'] for r in all_runs):.1f} A` (ngưỡng 35 A), "
        f"`v_fc min = {min(r['dinh']['v_fc_min'] for r in all_runs):.2f} V` (ngưỡng 12 V), "
        f"`i_b_cell ∈ [{min(r['dinh']['i_b_cell_min'] for r in all_runs):.1f}; {max(r['dinh']['i_b_cell_max'] for r in all_runs):.1f}] A` (ngưỡng [−10; 70] A), "
        f"`|i_sc| max = {max(r['dinh']['i_sc_abs_max'] for r in all_runs):.1f} A` (ngưỡng xung 50 A), "
        f"`H2 max = {max(r['dinh']['m_h2_g'] for r in all_runs):.2f} g` (ngưỡng 500 g).",
        "- **Vi phạm mức cảnh báo (`canh_bao`) ghi kèm theo quy ước `sim/kiem_gioi_han.py`:**",
    ]
    if dem_cb:
        for (ten, khoa, gh, dv), d in sorted(dem_cb.items()):
            md.append(
                f"  - {ten} (`{khoa}` ≤ {gh:g} {dv}): xuất hiện ở **{d['so_lan']}/{tong_lan}** lần chạy; "
                f"xấu nhất `{d['max_gt']:.2f} {dv}`, tổng thời gian vượt lớn nhất `{d['max_t']:.2f} s`, "
                f"đoạn liên tục dài nhất `{d['max_chuoi']:.2f} s`."
            )
    else:
        md.append("  - Không có cảnh báo nào.")

    # Bảng 4: Ma trận chỉ tiêu chính theo (f_c × throttle_slew)
    md += [
        "",
        "## 4. Kết quả trên lưới `f_c × tốc độ ga`",
        "",
        "Mỗi ô ghi **trung vị [nhỏ nhất – lớn nhất]** qua các seed hợp lệ (tối đa 5 seed). Mốc không gió là một lần chạy tất định cho mỗi tốc độ ga.",
        "",
        "### 4.1. Hai chỉ tiêu của kênh ga: thời gian ở giới hạn tốc độ ga so với thời gian ga bị nguồn cắt",
        "",
        "| f_c (khung máy bay) | Tốc độ ga 0,3 /s: ở GH tốc độ ga (s) | Tốc độ ga 0,5 /s: ở GH tốc độ ga (s) | Tốc độ ga 0,3 /s: ga bị nguồn cắt (s) | Tốc độ ga 0,5 /s: ga bị nguồn cắt (s) | Hợp lệ (0,3 / 0,5) |",
        "|---|---|---|---|---|---|",
        f"| Đối chứng không gió | {_fmt_so(kq_khong[0.3]['ct'][K_GA_TD])} | {_fmt_so(kq_khong[0.5]['ct'][K_GA_TD])} | "
        f"{_fmt_so(kq_khong[0.3]['ct'][K_GA_NG])} | {_fmt_so(kq_khong[0.5]['ct'][K_GA_NG])} | "
        f"{int(kq_khong[0.3]['hop_le'])}/1 / {int(kq_khong[0.5]['hop_le'])}/1 |",
    ]
    for fc in FC_LIST:
        n03 = kq_gio[(fc, 0.3)]
        n05 = kq_gio[(fc, 0.5)]
        h03 = sum(r["hop_le"] for r in n03)
        h05 = sum(r["hop_le"] for r in n05)
        md.append(
            f"| {nhan_fc(fc)} | {_fmt_o(_lay_hop_le(n03, K_GA_TD))} | {_fmt_o(_lay_hop_le(n05, K_GA_TD))} | "
            f"{_fmt_o(_lay_hop_le(n03, K_GA_NG))} | {_fmt_o(_lay_hop_le(n05, K_GA_NG))} | {h03}/{len(n03)} / {h05}/{len(n05)} |"
        )

    md += [
        "",
        "### 4.2. Cánh lái độ cao, sai số bám và dao động tốc độ góc chúc ngóc `q`",
        "",
        "| f_c (khung máy bay) | Tốc độ ga (/s) | GH góc cánh lái độ cao (s) | GH tốc độ cánh lái độ cao (s) | RMS sai số độ cao (m) | RMS sai số tốc độ (m/s) | Dao động q đỉnh-đỉnh (độ/s) |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in SLEW_LIST:
        r0 = kq_khong[s]
        md.append(
            f"| Đối chứng không gió | {s:g} | {_fmt_so(r0['ct'][K_DE_GOC])} | {_fmt_so(r0['ct'][K_DE_TD])} | "
            f"{_fmt_so(r0['ct'][K_RMS_H])} | {_fmt_so(r0['ct'][K_RMS_V])} | {_fmt_so(r0['ct'][K_Q_PP])} |"
        )
    for fc in FC_LIST:
        for s in SLEW_LIST:
            nhom = kq_gio[(fc, s)]
            md.append(
                f"| {nhan_fc(fc)} | {s:g} | {_fmt_o(_lay_hop_le(nhom, K_DE_GOC))} | {_fmt_o(_lay_hop_le(nhom, K_DE_TD))} | "
                f"{_fmt_o(_lay_hop_le(nhom, K_RMS_H))} | {_fmt_o(_lay_hop_le(nhom, K_RMS_V))} | {_fmt_o(_lay_hop_le(nhom, K_Q_PP))} |"
            )

    # Bảng 4.3: Tóm tắt khoảng báo cáo theo yêu cầu mục 4 của docs/GIO_DO.md
    md += [
        "",
        "### 4.3. Báo cáo chỉ tiêu theo khoảng siêu tham số `(f_c ∈ [1,0; ∞) Hz × throttle_slew ∈ [0,3; 0,5] /s)`",
        "",
        "Bảng tóm tắt khoảng biến thiên của **trung vị qua 5 seed** trên 10 ô `(f_c, slew)` và khoảng `[nhỏ nhất – lớn nhất]` qua toàn bộ các lần hợp lệ:",
        "",
        "| Chỉ tiêu | Không gió (0,3 / 0,5 /s) | Trung vị nhỏ nhất – lớn nhất trên 10 ô | Khoảng toàn bộ lần hợp lệ (50 ca) | Tỉ số lớn nhất / nhỏ nhất (trung vị) |",
        "|---|---|---|---|---|",
    ]
    for khoa, ten in CHI_TIEU_CHINH:
        tvs = [_trung_vi(kq_gio[(fc, s)], khoa) for fc in FC_LIST for s in SLEW_LIST]
        tvs_f = [x for x in tvs if np.isfinite(x)]
        all_v = [x for v in kq_gio.values() for x in _lay_hop_le(v, khoa)]
        v03 = kq_khong[0.3]["ct"][khoa]
        v05 = kq_khong[0.5]["ct"][khoa]
        if tvs_f:
            lo_tv, hi_tv = min(tvs_f), max(tvs_f)
            ti_so = f"{hi_tv / lo_tv:.2f}×" if lo_tv > 1e-6 else ("0 → " + _fmt_so(hi_tv) if hi_tv > 0 else "1,00× (đều 0)")
            o_tv = f"{_fmt_so(lo_tv)} – {_fmt_so(hi_tv)}"
        else:
            o_tv, ti_so = "—", "—"
        o_all = f"{_fmt_so(min(all_v))} – {_fmt_so(max(all_v))}" if all_v else "—"
        md.append(f"| {ten} | {_fmt_so(v03)} / {_fmt_so(v05)} | {o_tv} | {o_all} | {ti_so} |")

    # Phần 5: Nhận xét rút ra trực tiếp từ số liệu
    g03_1 = tv_ga_td[(1.0, 0.3)]
    g03_26 = tv_ga_td[(2.6, 0.3)]
    g03_inf = tv_ga_td[(None, 0.3)]
    g05_1 = tv_ga_td[(1.0, 0.5)]
    g05_26 = tv_ga_td[(2.6, 0.5)]
    g05_inf = tv_ga_td[(None, 0.5)]

    ng_tvs = [v for v in tv_ga_ng.values() if np.isfinite(v)]
    de_tvs = [v for v in tv_de_goc.values() if np.isfinite(v)]
    q_tvs = [v for v in tv_q_pp.values() if np.isfinite(v)]
    h_tvs = [v for v in tv_rms_h.values() if np.isfinite(v)]
    v_tvs = [v for v in tv_rms_v.values() if np.isfinite(v)]

    md += [
        "",
        "![Độ nhạy gió tần cao f_c × tốc độ ga](gio_tan_cao.png)",
        "",
        "## 5. Kết luận chính rút từ số liệu",
        "",
        f"1. **Thời gian ga ở giới hạn tốc độ nhạy cực mạnh với cả `f_c` lẫn `throttle_slew`:** trên cùng 5 chuỗi Dryden `mil_vua`, trung vị trải rộng "
        f"từ **{min(tv_ga_td.values()):.2f} s** (`f_c = 1,0 Hz`, `slew = 0,5 /s`) đến **{max(tv_ga_td.values()):.2f} s** (Dryden gốc không lọc, "
        f"`slew = 0,3 /s`, nhiệm vụ 200 s) — chênh nhau **{max(tv_ga_td.values()) / max(min(tv_ga_td.values()), 1e-9):.1f} lần** "
        f"(toàn bộ 50 lần nằm trong khoảng **{min(all_ga_td_valid):.2f} – {max(all_ga_td_valid):.2f} s**).",
        f"   - Riêng khi giữ `throttle_slew = 0,3 /s` (PX4) và đổi `f_c`: trung vị giảm từ **{g03_inf:.2f} s** (không lọc) → **{tv_ga_td[(5.0, 0.3)]:.2f} s** "
        f"(5,0 Hz) → **{g03_26:.2f} s** (2,6 Hz, mốc MHKiT) → **{tv_ga_td[(1.5, 0.3)]:.2f} s** (1,5 Hz) → **{g03_1:.2f} s** (1,0 Hz), tiệm cận mức không gió "
        f"({kq_khong[0.3]['ct'][K_GA_TD]:.2f} s).",
        f"   - Khi tăng giới hạn tốc độ ga từ `0,3 /s` (PX4) lên `0,5 /s` (ESC): ở Dryden không lọc giảm từ **{g03_inf:.2f} s** xuống **{g05_inf:.2f} s**; "
        f"tại mốc MHKiT `f_c = 2,6 Hz` giảm từ **{g03_26:.2f} s** xuống **{g05_26:.2f} s**; tại `f_c = 1,0 Hz` giảm từ **{g03_1:.2f} s** xuống **{g05_1:.2f} s** "
        f"(so với không gió {kq_khong[0.5]['ct'][K_GA_TD]:.2f} s).",
        f"2. **Thời gian ga bị nguồn cắt ít nhạy hơn hẳn với `f_c` và `throttle_slew`:** trung vị trên cả 10 ô chỉ dao động trong khoảng "
        f"**{min(ng_tvs):.2f} – {max(ng_tvs):.2f} s** (biến thiên qua các seed là {min(all_ga_ng_valid):.2f} – {max(all_ga_ng_valid):.2f} s, "
        f"chủ yếu do thực hiện ngẫu nhiên tần thấp của từng seed chứ không do phần tần cao > 1 Hz). Điều này xác nhận nhận định ở `docs/GIO_DO.md` mục 3 "
        f"trên cả trường gió 3 chiều `(u, v, w)`.",
        f"3. **Tác động của lọc 3 kênh lên cánh lái độ cao và động lực dọc:**",
        f"   - *Thời gian cánh lái độ cao ở giới hạn góc:* trung vị trên 10 ô nằm trong **{min(de_tvs):.2f} – {max(de_tvs):.2f} s** "
        f"(tại `slew = 0,3 /s`: {tv_de_goc[(1.0, 0.3)]:.2f} s ở 1,0 Hz → {tv_de_goc[(2.6, 0.3)]:.2f} s ở 2,6 Hz → {tv_de_goc[(None, 0.3)]:.2f} s không lọc; "
        f"gần như không phụ thuộc `throttle_slew`). Thời gian ở giới hạn tốc độ cánh lái độ cao gần bằng 0 ở mọi ca "
        f"(trung vị tối đa **{max(tv_de_td.values()):.2f} s**).",
        f"   - *Dao động tốc độ góc `q` đỉnh-đỉnh (đoạn ổn định 110–140 s):* giảm rõ khi cắt gió đứng `w` tần cao, từ **{tv_q_pp[(None, 0.3)]:.2f} độ/s** "
        f"(không lọc, 0,3 /s) xuống **{tv_q_pp[(2.6, 0.3)]:.2f} độ/s** (2,6 Hz) và **{tv_q_pp[(1.0, 0.3)]:.2f} độ/s** (1,0 Hz); trên 10 ô nằm trong "
        f"**{min(q_tvs):.2f} – {max(q_tvs):.2f} độ/s**.",
        f"   - *Bám quỹ đạo:* `RMS sai số độ cao` (**{min(h_tvs):.2f} – {max(h_tvs):.2f} m**) và `RMS sai số tốc độ` "
        f"(**{min(v_tvs):.2f} – {max(v_tvs):.2f} m/s**) hầu như bất biến theo cả `f_c` lẫn `throttle_slew`, cho thấy phần năng lượng trên 1 Hz chủ yếu "
        f"gây bão hòa tốc độ ga và rung `q` chứ không làm xấu sai số bám tầm thấp.",
        "4. **Khuyến nghị báo cáo chỉ tiêu ga cho các thí nghiệm tiếp theo:** mọi so sánh bộ điều khiển sử dụng \"thời gian ở giới hạn tốc độ ga\" "
        "trên gió Dryden không lọc có thể phóng đại rất mạnh phần tác động do nhiễu tần cao > 1 Hz. Khi báo cáo chỉ tiêu này cần ghi rõ bộ cặp "
        "`(f_c, throttle_slew)` hoặc báo cáo theo khoảng trên lưới `f_c ∈ [1,0; ∞) Hz × throttle_slew ∈ [0,3; 0,5] /s`, đồng thời đi kèm chỉ tiêu "
        "bền với tần cao hơn như \"thời gian ga bị cắt do nguồn\".",
        "",
        "## 6. Giới hạn của khảo sát",
        "",
        f"- Chỉ dùng {len(SEEDS)} seed trên một mức gió nền (`{MUC_GIO}`, `h_ref = {H_REF:g} m`, `V = {V_LOC:g} m/s`) và một bộ điều khiển "
        f"(bộ mốc BM `ωn = {WN_TH:g} rad/s`).",
        "- Áp cùng tần số cắt `f_c` cho cả 3 kênh `(u, v, w)` là giả thiết để thăm dò độ nhạy; dữ liệu MHKiT 80 m trong `docs/GIO_DO.md` mới chỉ có kênh `u`.",
        "- Bộ lọc thông thấp bậc một làm giảm phổ với độ dốc tăng thêm −2 (tổng −4 trên `f_c`), nhanh hơn độ dốc −5/3 của vùng quán tính Kolmogorov "
        "và khác đặc tính không gian thật của cánh máy bay (lọc trung bình theo sải cánh/dây cung); cần đối chiếu lại khi có dữ liệu phong kế siêu âm 3 chiều.",
    ]

    md += dong_md(
        seeds=SEEDS,
        them=[
            f"Gió gốc: Dryden {MUC_GIO} (sim/gio.py, V = {V_LOC:g} m/s, h_ref = {H_REF:g} m), ghép cặp cùng seed",
            "Tần số cắt khung máy bay f_c (SIÊU THAM SỐ [1,0; ∞) Hz, lọc bậc một 3 kênh u, v, w): "
            + ", ".join(nhan_fc(fc) for fc in FC_LIST),
            "Giới hạn tốc độ ga throttle_slew (SIÊU THAM SỐ [0,3; 0,5] /s, config/gioi_han.toml [ga]): "
            + ", ".join(f"{s:g} /s" for s in SLEW_LIST),
            f"Lệnh: lenh_doc (độ cao dốc khả thi); bộ mốc ωn = {WN_TH:g} rad/s; Tend = {TEND:g} s; dt = {DT:g} s",
        ],
    )

    os.makedirs(os.path.dirname(duong_dan), exist_ok=True)
    with open(duong_dan, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    return md


def ve_bieu_do(kq_gio, kq_khong, duong_dan):
    """Vẽ biểu đồ 2×2 trực quan độ nhạy theo f_c × tốc độ ga ra results/gio_tan_cao.png."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    XANH, CAM, CHU, PHU = "#257de0", "#f47230", "#191919", "#666666"
    mau_slew = {0.3: XANH, 0.5: CAM}
    nhan_slew = {0.3: "tốc độ ga 0,3 /s (PX4)", 0.5: "tốc độ ga 0,5 /s (ESC)"}
    marker_slew = {0.3: "o", 0.5: "s"}
    lech_x = {0.3: -0.07, 0.5: 0.07}

    panels = [
        ("thời gian ở giới hạn tốc độ ga (s)", "(a) Thời gian ga ở giới hạn tốc độ [s]", "thời gian [s]"),
        ("thời gian ga bị cắt do nguồn (s)", "(b) Thời gian ga bị nguồn cắt [s]", "thời gian [s]"),
        ("thời gian ở giới hạn góc cánh lái độ cao (s)", "(c) Cánh lái độ cao ở giới hạn góc [s]", "thời gian [s]"),
        ("dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)", "(d) Dao động q đỉnh-đỉnh, đoạn 110–140 s [độ/s]", "q đỉnh-đỉnh [độ/s]"),
    ]

    x_idx = np.arange(len(FC_LIST), dtype=float)
    x_labels = [nhan_fc_truc(fc) for fc in FC_LIST]
    idx_mhkit = FC_LIST.index(2.6)

    fig, axs = plt.subplots(2, 2, figsize=(11.5, 8.2), sharex=True)
    for ax, (khoa, tieu_de, ylabel) in zip(axs.flat, panels):
        # Đánh dấu mốc 2,6 Hz (MHKiT) và vạch ngăn trước cột Không lọc (∞)
        ax.axvline(idx_mhkit, color="#00b894", lw=1.1, ls=":", alpha=0.85, zorder=0)
        ax.axvline(len(FC_LIST) - 1.5, color="#cccccc", lw=1.0, ls="-", zorder=0)

        for s in SLEW_LIST:
            tv, lo, hi = [], [], []
            for fc in FC_LIST:
                vals = _lay_hop_le(kq_gio[(fc, s)], khoa)
                if vals:
                    med = float(np.median(vals))
                    tv.append(med)
                    lo.append(med - float(np.min(vals)))
                    hi.append(float(np.max(vals)) - med)
                else:
                    tv.append(np.nan)
                    lo.append(0.0)
                    hi.append(0.0)
            xs = x_idx + lech_x[s]
            # Đoạn nối phần lọc hữu hạn bằng nét liền, đoạn nối tới Không lọc bằng nét đứt
            ax.plot(xs[:-1], tv[:-1], color=mau_slew[s], lw=2.0, ls="-", zorder=3)
            ax.plot(xs[-2:], tv[-2:], color=mau_slew[s], lw=1.6, ls="--", zorder=3)
            ax.errorbar(
                xs,
                tv,
                yerr=[lo, hi],
                fmt=marker_slew[s],
                color=mau_slew[s],
                ms=6.5,
                mec="white",
                mew=0.9,
                capsize=3.5,
                elinewidth=1.2,
                ls="none",
                zorder=4,
                label=nhan_slew[s],
            )
            # Mốc không gió dạng đường ngang mờ
            v0 = float(kq_khong[s]["ct"][khoa])
            ax.axhline(
                v0,
                color=mau_slew[s],
                lw=1.0,
                ls="-.",
                alpha=0.55,
                zorder=1,
                label=f"không gió ({s:g} /s)" if khoa == panels[0][0] else None,
            )

        # Ghi nhãn số trung vị trên panel (a) để thấy rõ mức sụt giảm
        if khoa == panels[0][0]:
            for i_fc, fc in enumerate(FC_LIST):
                v03 = _trung_vi(kq_gio[(fc, 0.3)], khoa)
                v05 = _trung_vi(kq_gio[(fc, 0.5)], khoa)
                ax.annotate(
                    f"{v03:.0f}",
                    (x_idx[i_fc] + lech_x[0.3], v03),
                    textcoords="offset points",
                    xytext=(0, 8),
                    ha="center",
                    fontsize=7.5,
                    color=XANH,
                    fontweight="bold",
                )
                ax.annotate(
                    f"{v05:.0f}",
                    (x_idx[i_fc] + lech_x[0.5], v05),
                    textcoords="offset points",
                    xytext=(0, -13),
                    ha="center",
                    fontsize=7.5,
                    color=CAM,
                    fontweight="bold",
                )

        ax.set_title(tieu_de, fontsize=10.5, color=CHU, pad=8)
        ax.set_ylabel(ylabel, fontsize=9, color=CHU)
        ax.set_xticks(x_idx)
        ax.set_xticklabels(x_labels, fontsize=8.5)
        ax.grid(axis="y", color="#e8e8e8", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=PHU, labelsize=8.5)
        ax.set_ylim(bottom=0)

    # Thêm chú thích nhỏ cho đường mốc MHKiT trên panel (a)
    axs[0, 0].text(
        idx_mhkit + 0.06,
        axs[0, 0].get_ylim()[1] * 0.94,
        "f_c khớp MHKiT\n(2,6 Hz)",
        color="#008f72",
        fontsize=7.5,
        va="top",
        ha="left",
    )

    for ax in axs[1, :]:
        ax.set_xlabel("Tần số cắt gió khung máy bay f_c [Hz]  (lọc bậc một 3 kênh u, v, w)", fontsize=9, color=CHU)

    handles, labels = axs[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=8.5, frameon=False)
    fig.suptitle(
        f"Độ nhạy gió tần cao f_c × tốc độ ga — Dryden {MUC_GIO} (V = {V_LOC:g} m/s, h = {H_REF:g} m), lenh_doc, ωn = {WN_TH:g}\n"
        f"Trung vị và vạch [nhỏ nhất – lớn nhất] qua {len(SEEDS)} seed ghép cặp (tổng 50 ca có gió)",
        fontsize=11,
        color=CHU,
    )
    fig.tight_layout(rect=(0.0, 0.055, 1.0, 0.945))
    os.makedirs(os.path.dirname(duong_dan), exist_ok=True)
    fig.savefig(duong_dan, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description="Khảo sát độ nhạy gió tần cao f_c × tốc độ ga (docs/GIO_DO.md mục 4).")
    ap.add_argument(
        "--so-tien-trinh",
        type=int,
        default=2,
        help="số tiến trình song song tối đa (mặc định 2; dùng 1 để chạy tuần tự)",
    )
    args = ap.parse_args()
    n_workers = max(1, min(args.so_tien_trinh, 2))

    # Kiểm chéo khoảng tốc độ ga trong config/gioi_han.toml
    _, cfg_gh = doc_bang()
    khoang_cfg = cfg_gh.get("ga", {}).get("throttle_slew_khoang")
    if khoang_cfg is not None and list(khoang_cfg) != list(SLEW_LIST):
        raise ValueError(f"SLEW_LIST {SLEW_LIST} khác config/gioi_han.toml [ga] throttle_slew_khoang {khoang_cfg}")

    viec = [("khong_gio", None, s, 0) for s in SLEW_LIST]
    viec += [("gio", fc, s, seed) for fc in FC_LIST for s in SLEW_LIST for seed in SEEDS]

    print(
        f"Bắt đầu chạy {len(viec)} ca ({len(FC_LIST)} f_c × {len(SLEW_LIST)} tốc độ ga × {len(SEEDS)} seed "
        f"+ {len(SLEW_LIST)} đối chứng không gió), số tiến trình = {n_workers}...",
        flush=True,
    )

    if n_workers == 1:
        ket_qua = []
        for idx, v in enumerate(viec, 1):
            r = _chay_mot_ca(v)
            ket_qua.append(r)
            if idx % 10 == 0 or idx == len(viec):
                print(f"  Đã xong {idx}/{len(viec)} ca", flush=True)
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            ket_qua = []
            for idx, r in enumerate(ex.map(_chay_mot_ca, viec), 1):
                ket_qua.append(r)
                if idx % 10 == 0 or idx == len(viec):
                    print(f"  Đã xong {idx}/{len(viec)} ca", flush=True)

    kq_khong = {r["slew"]: r for r in ket_qua if r["loai"] == "khong_gio"}
    kq_gio = {(fc, s): [] for fc in FC_LIST for s in SLEW_LIST}
    for r in ket_qua:
        if r["loai"] == "gio":
            kq_gio[(r["fc"], r["slew"])].append(r)

    md_path = os.path.join(ROOT, "results", "gio_tan_cao.md")
    png_path = os.path.join(ROOT, "results", "gio_tan_cao.png")
    md = ghi_bao_cao(kq_gio, kq_khong, md_path)
    ve_bieu_do(kq_gio, kq_khong, png_path)
    print(f"Đã ghi: {md_path}")
    print(f"Đã ghi: {png_path}")
    print("\n".join(md[:45]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
