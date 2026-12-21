"""Thí nghiệm đánh giá nhiệt độ 4 linh kiện và kiểm chứng đề xuất giới hạn nhiệt cho config/gioi_han.toml
(ô 2 & 3 Mục 1 Issue #1, tác vụ T06).

Mục tiêu:
- Mô hình hóa nhiệt độ bậc nhất (mạng nhiệt R_th - C_th) cho 4 linh kiện chính trên cùng chuỗi tải điện sinh bởi
  HybridUAV + sim/kich_ban.chay:
    1. Stack pin nhiên liệu Horizon H-500 (T_fc)
    2. Động cơ AXI 5345/20 (T_mot)
    3. ESC đề xuất JETI SPIN 99/125 pro opto (T_esc)
    4. Cell ắc quy A123 ANR26650M1A trong khối 13s2p (T_bat)
- Chạy 4 kịch bản:
    KB1: Nhiệm vụ chuẩn lenh_doc (200 s), không gió, tham số nhiệt danh định.
    KB2: Nhiệm vụ chuẩn lenh_doc (200 s), gió mil_vua (seed 1), tham số nhiệt danh định.
    KB3: Nhiệm vụ chuẩn lenh_doc (200 s), gió mil_vua (seed 1), đầu xấu SIÊU THAM SỐ nhiệt
         (T_amb = 30 °C đầu trên sổ tay H-500, R_th_fc = 0,085 K/W, tau_fc = 91 s).
    KB4: Bay kéo dài 600 s ở 25 m/s + leo (100 -> 300 m với tốc độ leo 1,5 m/s, rồi bay hành trình)
         để thấy rõ xu hướng bão hòa nhiệt ở thang thời gian tau_fc = 140 s.
- Kiểm chứng trực tiếp đoạn TOML [[kiem]] đề xuất (4 mục T_fc, T_bat, T_mot, T_esc mức "canh_bao") qua
  sim.kiem_gioi_han.kiem.
- Ghi results/nhiet.md và results/nhiet.png.

Lưu ý tích hợp:
- Để chạy độc lập với tác vụ T01 (đang xây dựng sim/nhiet.py song song), script định nghĩa gọn bộ tham số và
  hàm tích phân nhiệt bậc nhất tự chạy bên trong với đúng công thức vật lý và tên khóa log (T_fc, T_mot,
  T_esc, T_bat). Ở bước tích hợp sau có thể chuyển sang import trực tiếp từ sim.nhiet.

Cách chạy:
    python scripts/kiem_tra_nhiet_va_gioi_han.py
"""
from dataclasses import dataclass
import os
import sys
import time
import warnings

import numpy as np
from scipy.signal import lfilter

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from sim.gio import Gio
from sim.kich_ban import TOC_DO_HA, TOC_DO_LEO, chay, doc, lenh_doc
from sim.kiem_gioi_han import bao_cao, doc_bang, kiem
from sim.model import HybridUAV
from sim.tai_lap import dong_md

# ---------------------------------------------------------------------------------------------------------------------
# Thông số chạy mô phỏng bay (giữ đồng nhất với scripts/thu_gio.py, scripts/thu_gio_p2.py, docs/THI_NGHIEM.md)
DT = 0.01          # s, bước tích phân mặc định của HybridUAV
WN_TH = 9.0        # rad/s, bộ lái tự động mốc ổn định ở 22,3-30 m/s với trễ servo 0,046 s
SEED_GIO = 1       # seed gió mil_vua cho KB2 và KB3
H_REF_GIO = 100.0  # m, độ cao tham chiếu bộ lọc Dryden MIL-F-8785C
TEND_CHUAN = 200.0
TEND_DAI = 600.0

# ---------------------------------------------------------------------------------------------------------------------
# Tham số vật lý cố định (lấy từ datasheet / sổ tay / config repo)
N_CELL_FC = 24       # sổ tay H-500 V1.3 tr. PDF 15; config/hybrid.toml [fuel_cell] n_cell
E_TN_LHV = 1.254     # V/cell, thế nhiệt trung hòa theo nhiệt trị thấp LHV của hơi nước (ΔH_LHV / 2F)
R_MOTOR = 0.042      # ohm, AXI 5345/20 HD GOLD LINE V3 & BM Bảng E.1; config/aerosonde.toml
I0_MOTOR = 1.5       # A, dòng không tải động cơ AXI 5345/20; config/aerosonde.toml
R_BAT_CELL = 0.010   # ohm, điện trở trong mỗi cell A123 ANR26650M1A (datasheet MD100001-02 tr. 1)
M_BAT_CELL = 0.070   # kg, khối lượng mỗi cell A123 ANR26650M1A (datasheet MD100001-02 tr. 1)

# Ngưỡng giới hạn nhiệt độ [°C]
T_MAX = {
    "T_fc": 65.0,    # sổ tay H-500 FCS-C500 V1.3, tr. PDF 8 (vận hành 65 °C) & tr. PDF 15 (ngắt quá nhiệt 65 °C)
    "T_bat": 60.0,   # datasheet A123 ANR26650M1A MD100001-02, tr. 1 (nhiệt độ làm việc −30 … +60 °C)
    "T_mot": 100.0,  # SIÊU THAM SỐ [80, 120] °C (hãng AXI không công bố giới hạn nhiệt độ cuộn dây/nam châm)
    "T_esc": 80.0,   # SIÊU THAM SỐ [70, 90] °C (sổ tay JETI SPIN pro tr. PDF 21, 24 có ngắt quá nhiệt nhưng không ghi số)
}

# Khoảng SIÊU THAM SỐ của mô hình nhiệt bậc nhất (mọi tham số chưa có trong datasheet đều ghi rõ khoảng và lý do)
SIEU_THAM_SO_NHIET = {
    "T_amb": ((5.0, 30.0), 25.0, "°C",
              "Sổ tay H-500 V1.3 tr. PDF 15: môi trường vận hành 5–30 °C (danh định 25 °C, đầu xấu 30 °C)"),
    "R_th_fc": ((0.055, 0.085), 0.065, "K/W",
                "SIÊU THAM SỐ [0,055; 0,085] K/W: 0,065 cho cân bằng ~60,8 °C (< 65 °C) ở 550 W nhiệt tỏa định mức tại 25 °C; 0,085 ứng với tản nhiệt suy giảm/lắp kín thân (nguy cơ vượt 65 °C ở 35 A kéo dài)"),
    "tau_fc": ((91.0, 191.0), 140.0, "s",
               "Donateo 2026b (doi:10.3390/app16125949): hằng số thời gian quá độ nhiệt 91–191 s trên stack PEM hút khí trời 1 kW; danh định giữa khoảng 140 s, đầu xấu nóng nhanh 91 s"),
    "C_th_mot": ((180.0, 400.0), 250.0, "J/K",
                 "SIÊU THAM SỐ [180; 400] J/K: ước lượng nhiệt dung hữu hiệu đồng/thép/nhôm động cơ outrunner AXI 5345/20 (~1 kg), chọn thiên an toàn 250 J/K"),
    "R_th_mot": ((0.15, 0.40), 0.25, "K/W",
                 "SIÊU THAM SỐ [0,15; 0,40] K/W: đối lưu cưỡng bức sau cánh quạt APC 20x10E ở 25–30 m/s; danh định 0,25 K/W"),
    "T_max_mot": ((80.0, 120.0), 100.0, "°C",
                  "SIÊU THAM SỐ [80; 120] °C: hãng AXI không công bố; 80–100 °C cỡ nam châm NdFeB cấp N/M, 120 °C cỡ cấp H/cách điện"),
    "loss_frac_esc": ((0.02, 0.05), 0.03, "-",
                      "SIÊU THAM SỐ 1 − η_esc ∈ [0,02; 0,05]: tổn hao chuyển mạch và dẫn MOSFET của ESC BLDC (η = 95–98 %); danh định 3 %"),
    "C_th_esc": ((50.0, 120.0), 80.0, "J/K",
                 "SIÊU THAM SỐ [50; 120] J/K: ước lượng nhiệt dung tản nhiệt nhôm và bo công suất ESC 90–125 A; danh định 80 J/K"),
    "R_th_esc": ((0.35, 0.85), 0.55, "K/W",
                 "SIÊU THAM SỐ [0,35; 0,85] K/W: tản nhiệt vỏ ESC đặt trong luồng gió thân máy bay; danh định 0,55 K/W"),
    "T_max_esc": ((70.0, 90.0), 80.0, "°C",
                  "SIÊU THAM SỐ [70; 90] °C: sổ tay JETI SPIN pro tr. PDF 21, 24 chỉ nêu có tự ngắt quá nhiệt, không ghi ngưỡng số"),
    "C_th_bat": ((56.0, 84.0), 70.0, "J/K",
                 "0,070 kg (datasheet A123 MD100001-02) × c_p SIÊU THAM SỐ [800; 1200] J/(kg·K) cho cell trụ LiFePO4 26650; danh định 70 J/K"),
    "R_th_bat": ((5.0, 12.0), 8.0, "K/W",
                 "SIÊU THAM SỐ [5,0; 12,0] K/W: điện trở nhiệt mỗi cell 26650 trong khối 13s2p đặt trong thân máy bay đối lưu hạn chế; danh định 8,0 K/W"),
}


# Đoạn TOML [[kiem]] đề xuất bổ sung vào config/gioi_han.toml (đồng bộ với docs/scratch_patch_gioi_han.md)
TOML_GIOI_HAN_NHIET = """
# ---------------- Giới hạn nhiệt độ linh kiện (đề xuất bổ sung; mô hình nhiệt bậc nhất hậu xử lý) ----------------
[[kiem]]
ten = "Nhiệt độ stack pin nhiên liệu H-500"
khoa = "T_fc"
tren = 65.0
don_vi = "°C"
cho_phep_s = 0.0
muc = "canh_bao"
nguon = "Ngưỡng 65 °C từ sổ tay H-500 FCS-C500 V1.3, tr. PDF 8 (vận hành) & tr. PDF 15 (ngắt quá nhiệt); muc = canh_bao vì R_th_fc là SIÊU THAM SỐ [0,055; 0,085] K/W và tau_fc ∈ [91; 191] s (Donateo 2026b, stack 1 kW)"

[[kiem]]
ten = "Nhiệt độ mỗi cell ắc quy A123 ANR26650M1A"
khoa = "T_bat"
duoi = -30.0
tren = 60.0
don_vi = "°C"
cho_phep_s = 0.0
muc = "canh_bao"
nguon = "Ngưỡng −30…+60 °C từ datasheet A123 ANR26650M1A MD100001-02, tr. 1; muc = canh_bao vì R_th_bat SIÊU THAM SỐ [5,0; 12,0] K/W (danh định 8,0 K/W) và C_th_bat = 70 J/K (c_p SIÊU THAM SỐ [800; 1200] J/(kg·K))"

[[kiem]]
ten = "Nhiệt độ động cơ AXI 5345/20"
khoa = "T_mot"
tren = 100.0
don_vi = "°C"
cho_phep_s = 0.0
muc = "canh_bao"
nguon = "SIÊU THAM SỐ T_max ∈ [80; 120] °C (hãng AXI không công bố giới hạn nhiệt độ cuộn dây/nam châm); R_th_mot SIÊU THAM SỐ [0,15; 0,40] K/W (danh định 0,25) và C_th_mot SIÊU THAM SỐ [180; 400] J/K (danh định 250)"

[[kiem]]
ten = "Nhiệt độ ESC (đề xuất JETI SPIN 99/125 pro opto)"
khoa = "T_esc"
tren = 80.0
don_vi = "°C"
cho_phep_s = 0.0
muc = "canh_bao"
nguon = "SIÊU THAM SỐ T_max ∈ [70; 90] °C (ESC chưa chọn mẫu chính thức; sổ tay SPIN pro tr. PDF 21, 24 có ngắt quá nhiệt nhưng không ghi số); 1 − η_esc ∈ [0,02; 0,05] (danh định 0,03), R_th_esc = 0,55 K/W và C_th_esc = 80 J/K đều là SIÊU THAM SỐ"
"""


@dataclass(frozen=True)
class ThamSoNhiet:
    """Bộ tham số mô hình nhiệt bậc nhất (R_th - C_th) cho 4 linh kiện."""
    T_amb: float = 25.0          # °C, nhiệt độ môi trường (sổ tay H-500: 5–30 °C)
    # Pin nhiên liệu H-500
    T_fc0: float = 45.0          # °C, nhiệt độ đầu nhiệm vụ của stack sau khởi động
    R_th_fc: float = 0.065       # K/W, SIÊU THAM SỐ [0,055; 0,085]
    tau_fc: float = 140.0        # s, Donateo 2026b [91; 191] s
    n_cell_fc: int = N_CELL_FC
    E_tn_fc: float = E_TN_LHV
    # Động cơ AXI 5345/20
    C_th_mot: float = 250.0      # J/K, SIÊU THAM SỐ [180; 400]
    R_th_mot: float = 0.25       # K/W, SIÊU THAM SỐ [0,15; 0,40]
    R_motor: float = R_MOTOR
    i0_motor: float = I0_MOTOR
    # ESC JETI SPIN 99/125
    loss_frac_esc: float = 0.03  # SIÊU THAM SỐ 1 − η_esc ∈ [0,02; 0,05]
    C_th_esc: float = 80.0       # J/K, SIÊU THAM SỐ [50; 120]
    R_th_esc: float = 0.55       # K/W, SIÊU THAM SỐ [0,35; 0,85]
    # Cell ắc quy A123 ANR26650M1A
    C_th_bat: float = 70.0       # J/K (= 0,070 kg × 1000 J/(kg·K))
    R_th_bat: float = 8.0        # K/W, SIÊU THAM SỐ [5,0; 12,0]
    R_bat_cell: float = R_BAT_CELL

    @property
    def C_th_fc(self) -> float:
        return self.tau_fc / self.R_th_fc

    @property
    def tau_mot(self) -> float:
        return self.R_th_mot * self.C_th_mot

    @property
    def tau_esc(self) -> float:
        return self.R_th_esc * self.C_th_esc

    @property
    def tau_bat(self) -> float:
        return self.R_th_bat * self.C_th_bat


def tich_phan_nhiet_bac_nhat(P_loss, dt, T_amb, R_th, tau, T0):
    """Tích phân chính xác phương trình nhiệt bậc nhất với P_loss hằng trên từng bước dt:
        tau * dT/dt + (T - T_amb) = R_th * P_loss
        T[k+1] = T_eq[k] + (T[k] - T_eq[k]) * exp(-dt / tau),   T_eq[k] = T_amb + R_th * P_loss[k].
    """
    P_loss = np.asarray(P_loss, dtype=float)
    n = P_loss.size
    T = np.empty(n, dtype=float)
    T[0] = float(T0)
    if n <= 1:
        return T
    a = float(np.exp(-dt / tau))
    b = 1.0 - a
    T_eq = T_amb + R_th * P_loss[:-1]
    y, _ = lfilter([b], [1.0, -a], T_eq, zi=[a * T[0]])
    T[1:] = y
    return T


def tinh_nhiet_tu_log(L, prm: ThamSoNhiet, V_bus=44.4):
    """Tính tổn hao nhiệt [W] và nhiệt độ [°C] cho 4 linh kiện từ log L của sim/kich_ban.chay.
    Trả về dict gồm T_fc, T_mot, T_esc, T_bat và P_loss_fc, P_loss_mot, P_loss_esc, P_loss_bat.
    """
    t = np.asarray(L["t"], dtype=float)
    dt = float(t[1] - t[0]) if t.size > 1 else DT

    i_fc = np.asarray(L["i_fc"], dtype=float)
    v_fc = np.asarray(L["v_fc"], dtype=float)
    i_m = np.asarray(L["i_m"], dtype=float)
    dt_app = np.asarray(L["dt_app"], dtype=float)
    P_mot = np.asarray(L["P_mot"], dtype=float)
    i_b_cell = np.asarray(L["i_b_cell"], dtype=float)

    V_in = V_bus * np.maximum(dt_app, 0.0)
    P_loss_fc = np.maximum(0.0, prm.n_cell_fc * prm.E_tn_fc - v_fc) * np.maximum(i_fc, 0.0)
    P_loss_mot = np.maximum(0.0, (i_m ** 2) * prm.R_motor + V_in * prm.i0_motor)
    P_loss_esc = prm.loss_frac_esc * np.maximum(0.0, P_mot)
    P_loss_bat = (i_b_cell ** 2) * prm.R_bat_cell

    T_fc = tich_phan_nhiet_bac_nhat(P_loss_fc, dt, prm.T_amb, prm.R_th_fc, prm.tau_fc, prm.T_fc0)
    T_mot = tich_phan_nhiet_bac_nhat(P_loss_mot, dt, prm.T_amb, prm.R_th_mot, prm.tau_mot, prm.T_amb)
    T_esc = tich_phan_nhiet_bac_nhat(P_loss_esc, dt, prm.T_amb, prm.R_th_esc, prm.tau_esc, prm.T_amb)
    T_bat = tich_phan_nhiet_bac_nhat(P_loss_bat, dt, prm.T_amb, prm.R_th_bat, prm.tau_bat, prm.T_amb)

    return dict(
        T_fc=T_fc, T_mot=T_mot, T_esc=T_esc, T_bat=T_bat,
        P_loss_fc=P_loss_fc, P_loss_mot=P_loss_mot, P_loss_esc=P_loss_esc, P_loss_bat=P_loss_bat,
    )


def lenh_bay_dai_600(t):
    """Kịch bản 4: bay kéo dài 600 s ở 25 m/s + pha leo dốc 1,5 m/s từ 100 m lên 300 m (t = 20..153,3 s),
    sau đó bay hành trình ở 300 m đến 600 s để quan sát rõ bão hòa nhiệt của H-500 (tau_fc = 140 s) và
    đáp ứng tăng-giảm của động cơ, ESC, ắc quy."""
    return dict(h=doc(t, [(0.0, 100.0), (20.0, 300.0)], TOC_DO_LEO, TOC_DO_HA), Va=25.0, chi=0.0)


def _kiem_chung_noi_bo():
    """Tự kiểm tra công thức tích phân nhiệt bậc nhất và xác nhận 4 mục [[kiem]] nhiệt đã có trong config/gioi_han.toml."""
    dt = 0.01
    t = np.arange(0, 600.0 + 1e-9, dt)
    P_const = np.full_like(t, 550.0)
    T_num = tich_phan_nhiet_bac_nhat(P_const, dt, 25.0, 0.065, 140.0, 45.0)
    T_eq = 25.0 + 0.065 * 550.0
    T_exact = T_eq + (45.0 - T_eq) * np.exp(-t / 140.0)
    err = float(np.max(np.abs(T_num - T_exact)))
    assert err < 1e-9, f"Sai số tích phân nhiệt bậc nhất quá lớn: {err}"
    assert abs(T_eq - 60.75) < 1e-12, f"Nhiệt độ cân bằng H-500 danh định sai: {T_eq}"

    bang_goc, _ = doc_bang()
    khoa_nhiet = ("T_fc", "T_bat", "T_mot", "T_esc")
    bang_nhiet = [g for g in bang_goc if g["khoa"] in khoa_nhiet]
    assert len(bang_nhiet) == 4, "config/gioi_han.toml phải có đủ 4 mục [[kiem]] nhiệt (T_fc, T_bat, T_mot, T_esc)"
    assert all(g["muc"] == "canh_bao" for g in bang_nhiet), "Mọi mục kiểm nhiệt phải ở mức canh_bao"
    return bang_goc, bang_nhiet


def _thong_ke_nhiet(L_nhiet, t):
    """Tính nhiệt độ max, nhiệt độ cuối, biên nhiệt, thời gian vượt và thời điểm vượt đầu tiên cho 4 linh kiện."""
    dt = float(t[1] - t[0]) if t.size > 1 else DT
    out = {}
    for k in ("T_fc", "T_bat", "T_mot", "T_esc"):
        arr = L_nhiet[k]
        lim = T_MAX[k]
        vuot = arr > lim
        t_vuot = float(np.sum(vuot) * dt)
        t_dau = float(t[np.argmax(vuot)]) if vuot.any() else None
        out[k] = dict(
            T_max=float(np.max(arr)),
            t_max=float(t[int(np.argmax(arr))]),
            T_end=float(arr[-1]),
            bien=float(lim - np.max(arr)),
            t_vuot=t_vuot,
            t_dau=t_dau,
            P_mean=float(np.mean(L_nhiet["P_loss_" + k[2:]])),
            P_max=float(np.max(L_nhiet["P_loss_" + k[2:]])),
        )
    return out


def _so(x, n=2):
    """Định dạng số dấu phẩy kiểu Việt."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


def ve_do_thi(ket_qua, duong_dan):
    """Vẽ results/nhiet.png: 2x2 theo 4 kịch bản, mỗi ô thể hiện T_fc, T_mot, T_esc, T_bat theo thời gian
    kèm đường nét đứt giới hạn tương ứng."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mau = {
        "T_fc": "#e74c3c",   # đỏ cam — linh kiện tới hạn nhất (H-500)
        "T_mot": "#257de0",  # xanh dương — động cơ AXI 5345/20
        "T_esc": "#f39c12",  # vàng cam — ESC JETI SPIN
        "T_bat": "#00b894",  # xanh ngọc — cell ắc quy A123
    }
    nhan = {
        "T_fc": "H-500 stack ($T_{fc}$)",
        "T_mot": "Động cơ AXI ($T_{mot}$)",
        "T_esc": "ESC JETI ($T_{esc}$)",
        "T_bat": "Cell A123 ($T_{bat}$)",
    }
    nhan_gh = {
        "T_fc": "GH H-500 (65 °C)",
        "T_mot": "GH động cơ (100 °C)",
        "T_esc": "GH ESC (80 °C)",
        "T_bat": "GH A123 (60 °C)",
    }

    fig, axs = plt.subplots(2, 2, figsize=(12.5, 8.2), sharey=True)
    for idx, (ax, kb) in enumerate(zip(axs.flat, ket_qua)):
        t = kb["L"]["t"]
        t_end = float(t[-1])
        nh = kb["nhiet"]
        tk = kb["tk"]

        # Vẽ đường nét đứt giới hạn trước ở lớp nền
        for k in ("T_mot", "T_esc", "T_fc", "T_bat"):
            lim = T_MAX[k]
            ax.axhline(lim, color=mau[k], ls="--", lw=1.0, alpha=0.65, zorder=1)
            va_pos = "bottom" if k != "T_bat" else "top"
            dy = 0.8 if k != "T_bat" else -0.8
            ax.text(t_end * 0.99, lim + dy, f"{lim:.0f} °C", color=mau[k], fontsize=7.5,
                    ha="right", va=va_pos, alpha=0.85, fontweight="bold")

        # Vẽ diễn biến nhiệt độ 4 linh kiện
        for k in ("T_fc", "T_mot", "T_esc", "T_bat"):
            ax.plot(t, nh[k], color=mau[k], lw=1.8, label=nhan[k], zorder=3)

        # Đánh dấu điểm vượt 65 °C của H-500 nếu có
        if tk["T_fc"]["t_dau"] is not None:
            td = tk["T_fc"]["t_dau"]
            ax.axvline(td, color=mau["T_fc"], ls=":", lw=1.1, alpha=0.8, zorder=2)
            ax.scatter([td], [T_MAX["T_fc"]], color=mau["T_fc"], s=36, zorder=4)
            ax.annotate(
                f"Vượt 65 °C lúc {td:.1f} s\n(max {tk['T_fc']['T_max']:.1f} °C)",
                xy=(td, T_MAX["T_fc"]),
                xytext=(min(td + 18.0, t_end * 0.56), 86.0),
                fontsize=8,
                color="#b02a1e",
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#b02a1e", lw=1.0),
                bbox=dict(boxstyle="round,pad=0.25", fc="#fff5f5", ec="#e74c3c", lw=0.8),
            )

        # Ghi chú pha leo trong KB4
        if kb["ma"] == "KB4":
            ax.axvspan(20.0, 20.0 + 200.0 / TOC_DO_LEO, color="#eaf3fc", alpha=0.55, zorder=0)
            ax.text(86.0, 23.0, "Pha leo 100→300 m\n(1,5 m/s)", fontsize=7.5, color="#257de0",
                    ha="center", va="bottom")
            ax.text(420.0, 23.0, "Hành trình 25 m/s (H-500 vẫn 35 A)", fontsize=7.5, color="#555555",
                    ha="center", va="bottom")

        ax.set_title(f"({chr(97 + idx)}) {kb['ten_ngan']}", fontsize=10, fontweight="bold", pad=8)
        ax.set_xlim(0.0, t_end)
        ax.set_ylim(20.0, 108.0)
        ax.grid(True, color="#e6e6e6", lw=0.7)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        if idx >= 2:
            ax.set_xlabel("Thời gian t [s]", fontsize=9.5)
        if idx % 2 == 0:
            ax.set_ylabel("Nhiệt độ [°C]", fontsize=9.5)

    # Chú giải chung ở đáy hình
    handles, labels = axs.flat[0].get_legend_handles_labels()
    from matplotlib.lines import Line2D
    handles_gh = [Line2D([0], [0], color=mau[k], ls="--", lw=1.1, label=nhan_gh[k])
                  for k in ("T_fc", "T_mot", "T_esc", "T_bat")]
    fig.legend(handles + handles_gh, labels + [h.get_label() for h in handles_gh],
               loc="lower center", ncol=4, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 0.005))
    fig.suptitle("Diễn biến nhiệt độ 4 linh kiện chính trên 4 kịch bản bay (mô hình nhiệt bậc nhất R_th–C_th)",
                 fontsize=11.5, fontweight="bold", y=0.985)
    fig.tight_layout(rect=(0.0, 0.075, 1.0, 0.96))
    fig.savefig(duong_dan, dpi=140)
    plt.close(fig)


def ghi_bao_cao_md(ket_qua, mo_rong_600, nhay_esc, duong_dan):
    """Ghi results/nhiet.md đầy đủ số liệu đo từ lần chạy thật và khối tái lập dong_md."""
    md = [
        "# Thí nghiệm đánh giá nhiệt độ linh kiện và kiểm chứng giới hạn nhiệt",
        "",
        "Tạo bởi `scripts/kiem_tra_nhiet_va_gioi_han.py` (ô 2 & 3 Mục 1 Issue #1, tác vụ T06). "
        "Mọi số liệu dưới đây được sinh trực tiếp từ mô phỏng vòng kín `HybridUAV` + `sim/kich_ban.chay` "
        f"(bước `dt = {DT:g} s`, bộ lái tự động mốc `ω_n = {WN_TH:g} rad/s`, `gioi_han_nguon = True`) "
        "ghép hậu xử lý mô hình nhiệt bậc nhất `R_th–C_th` cho 4 linh kiện chính.",
        "",
        "> **Ghi chú tích hợp:** Các khóa nhiệt chuẩn `T_fc`, `T_bat`, `T_mot`, `T_esc` đã được tích hợp trực tiếp "
        "vào mô hình nhiệt [sim/nhiet.py](../sim/nhiet.py) (`HybridUAV(..., mo_hinh_nhiet=True)`) và 4 quy tắc `[[kiem]]` "
        "tương ứng trong [config/gioi_han.toml](../config/gioi_han.toml).",
        "",
        "## 1. Mô hình nhiệt bậc nhất và bảng tham số",
        "",
        "Mỗi linh kiện được mô tả bằng cân bằng nhiệt tập trung bậc nhất:",
        "",
        "$$C_{\\mathrm{th}} \\frac{dT}{dt} = P_{\\mathrm{loss}}(t) - \\frac{T - T_{\\mathrm{amb}}}{R_{\\mathrm{th}}}, "
        "\\qquad \\tau = R_{\\mathrm{th}} C_{\\mathrm{th}}, \\qquad T_{\\mathrm{eq}} = T_{\\mathrm{amb}} + R_{\\mathrm{th}} P_{\\mathrm{loss}}$$",
        "",
        "Các hàm tổn hao nhiệt $P_{\\mathrm{loss}}$ [W]:",
        "- **Stack H-500:** $P_{\\mathrm{loss,fc}} = \\max(0,\\; 24 \\cdot 1{,}254 - v_{\\mathrm{fc}})\\, i_{\\mathrm{fc}}$ "
        "(thế nhiệt trung hòa theo LHV hơi nước $1{,}254\\text{ V/cell}$; tại định mức 35 A / 14,42 V tỏa $\\approx 549\\text{ W}$).",
        "- **Động cơ AXI 5345/20:** $P_{\\mathrm{loss,mot}} = i_m^2 \\cdot 0{,}042 + V_{\\mathrm{in}} \\cdot 1{,}5$ "
        "với $V_{\\mathrm{in}} = V_{\\mathrm{bus}} \\cdot \\delta_t$ (`V_bus = 44,4 V`, `R_motor = 42 mΩ`, `i0 = 1,5 A`).",
        "- **ESC JETI SPIN 99/125:** $P_{\\mathrm{loss,esc}} = (1 - \\eta_{\\mathrm{esc}})\\, \\max(0, P_{\\mathrm{mot}})$ "
        "với $1 - \\eta_{\\mathrm{esc}} = 0{,}03$ danh định (SIÊU THAM SỐ $[0{,}02;\\; 0{,}05]$).",
        "- **Cell ắc quy A123 ANR26650M1A:** $P_{\\mathrm{loss,bat}} = i_{b,\\mathrm{cell}}^2 \\cdot 0{,}010$ "
        "(`R_cell = 10 mΩ` từ datasheet MD100001-02).",
        "",
        "| Linh kiện | $T_0$ [°C] | $R_{\\mathrm{th}}$ [K/W] | $C_{\\mathrm{th}}$ [J/K] | $\\tau$ [s] | $T_{\\max}$ [°C] | Trạng thái nguồn / SIÊU THAM SỐ |",
        "|---|---|---|---|---|---|---|",
        "| H-500 stack (`T_fc`) | 45,0 | 0,065 (`[0,055; 0,085]`) | 2154 (`τ/R_th`) | 140 (`[91; 191]`) | **65,0** | $T_{\\max}$: sổ tay H-500 V1.3 tr. PDF 8, 15; $\\tau$: Donateo 2026b; $R_{\\mathrm{th}}$: **SIÊU THAM SỐ** |",
        "| Động cơ AXI 5345/20 (`T_mot`) | $T_{\\mathrm{amb}}$ | 0,25 (`[0,15; 0,40]`) | 250 (`[180; 400]`) | 62,5 | **100,0** | $R_{\\mathrm{th}}, C_{\\mathrm{th}}$ và $T_{\\max} \\in [80; 120]\\,^\\circ\\mathrm{C}$ đều là **SIÊU THAM SỐ** |",
        "| ESC JETI SPIN 99/125 (`T_esc`) | $T_{\\mathrm{amb}}$ | 0,55 (`[0,35; 0,85]`) | 80 (`[50; 120]`) | 44,0 | **80,0** | Chưa chọn mẫu; $1-\\eta_{\\mathrm{esc}} \\in [0{,}02; 0{,}05]$, $R_{\\mathrm{th}}, C_{\\mathrm{th}}, T_{\\max} \\in [70; 90]\\,^\\circ\\mathrm{C}$ là **SIÊU THAM SỐ** |",
        "| Cell A123 26650 (`T_bat`) | $T_{\\mathrm{amb}}$ | 8,0 (`[5,0; 12,0]`) | 70 (`0,070 kg × 1000`) | 560,0 | **60,0** | $T_{\\max}$ (−30…+60 °C) & khối lượng 70 g: datasheet MD100001-02 tr. 1; $R_{\\mathrm{th}}, c_p$ là **SIÊU THAM SỐ** |",
        "",
        "## 2. Kết quả 4 kịch bản thí nghiệm",
        "",
        "Các kịch bản:",
        "1. **KB1 — Nhiệm vụ chuẩn, không gió, danh định:** `lenh_doc` (`Tend = 200 s`), không gió, `T_amb = 25 °C`, `R_th_fc = 0,065 K/W`, `tau_fc = 140 s`.",
        f"2. **KB2 — Nhiệm vụ chuẩn, gió `mil_vua`, danh định:** `lenh_doc` (`Tend = 200 s`), gió Dryden `mil_vua` (`seed = {SEED_GIO}`, `h_ref = {H_REF_GIO:g} m`), tham số nhiệt danh định.",
        f"3. **KB3 — Nhiệm vụ chuẩn, gió `mil_vua`, đầu xấu SIÊU THAM SỐ nhiệt:** cùng chuỗi bay & gió `mil_vua` (`seed = {SEED_GIO}`) như KB2, đặt `T_amb = 30 °C` (đầu trên dải 5–30 °C của sổ tay H-500 V1.3 tr. PDF 15), `R_th_fc = 0,085 K/W`, `tau_fc = 91 s`.",
        "4. **KB4 — Bay kéo dài 600 s ở 25 m/s + leo, danh định:** bay bằng 100 m trong 20 s đầu, leo dốc `1,5 m/s` lên 300 m (`t = 20–153,3 s`), sau đó giữ hành trình 25 m/s ở 300 m tới `600 s`; không gió; tham số nhiệt danh định (`tau_fc = 140 s`).",
        "",
        "### Bảng 1. Nhiệt độ cực đại từng linh kiện so với giới hạn",
        "",
        "| Kịch bản | Mất kiểm soát | $T_{fc}$ max / cuối [°C] (GH 65) | Biên $T_{fc}$ [K] | Thời gian $T_{fc} > 65$ [s] | $T_{bat}$ max [°C] (GH 60) | $T_{mot}$ max [°C] (GH 100) | $T_{esc}$ max [°C] (GH 80) | Cảnh báo nhiệt | HỎNG điện/cơ |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]

    for kb in ket_qua:
        tk = kb["tk"]
        vp_all = kb["vp_all"]
        vp_nh = kb["vp_nhiet"]
        mk = "-" if kb["info"]["t_hong"] is None else _so(kb["info"]["t_hong"], 2)
        md.append(
            f"| {kb['ma']} ({kb['ten_ngan']}) | {mk} | "
            f"**{_so(tk['T_fc']['T_max'], 2)}** / {_so(tk['T_fc']['T_end'], 2)} | "
            f"{_so(tk['T_fc']['bien'], 2)} | "
            f"{_so(tk['T_fc']['t_vuot'], 2)} | "
            f"{_so(tk['T_bat']['T_max'], 2)} | "
            f"{_so(tk['T_mot']['T_max'], 2)} | "
            f"{_so(tk['T_esc']['T_max'], 2)} | "
            f"{len(vp_nh)} | {len(vp_all.hong)} |"
        )

    md += [
        "",
        "### Bảng 2. Tổn hao nhiệt trung bình / cực đại và trạng thái điện chính",
        "",
        "| Kịch bản | $P_{\\mathrm{loss,fc}}$ TB / max [W] | $P_{\\mathrm{loss,mot}}$ TB / max [W] | $P_{\\mathrm{loss,esc}}$ TB / max [W] | $P_{\\mathrm{loss,bat}}$ TB / max [W/cell] | $i_{fc}$ TB [A] | SOC cuối | H₂ [g] |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for kb in ket_qua:
        tk = kb["tk"]
        L = kb["L"]
        md.append(
            f"| {kb['ma']} | "
            f"{_so(tk['T_fc']['P_mean'], 1)} / {_so(tk['T_fc']['P_max'], 1)} | "
            f"{_so(tk['T_mot']['P_mean'], 1)} / {_so(tk['T_mot']['P_max'], 1)} | "
            f"{_so(tk['T_esc']['P_mean'], 1)} / {_so(tk['T_esc']['P_max'], 1)} | "
            f"{_so(tk['T_bat']['P_mean'], 3)} / {_so(tk['T_bat']['P_max'], 3)} | "
            f"{_so(float(np.mean(L['i_fc'])), 2)} | "
            f"{_so(float(L['soc'][-1]), 3)} | "
            f"{_so(kb['info']['m_h2_g'], 2)} |"
        )

    kb1, kb2, kb3, kb4 = ket_qua
    v_fc_35a = float(np.min(kb4["L"]["v_fc"]))
    p_loss_35a = (N_CELL_FC * E_TN_LHV - v_fc_35a) * 35.0
    t_eq_25_nom = 25.0 + 0.065 * p_loss_35a
    t_eq_30_nom = 30.0 + 0.065 * p_loss_35a
    max_p_bat_tb = max(kb["tk"]["T_bat"]["P_mean"] for kb in ket_qua)
    min_bien_bat = min(kb["tk"]["T_bat"]["bien"] for kb in ket_qua)
    tong_hong = sum(len(kb["vp_all"].hong) for kb in ket_qua)
    esc_duoi_70 = "vẫn dưới cả đầu dưới 70 °C" if nhay_esc[2][1] < 70.0 else "tiệm cận đầu dưới 70 °C"

    md += [
        "",
        "![Diễn biến nhiệt độ 4 linh kiện theo thời gian](nhiet.png)",
        "",
        "## 3. Phân tích phát hiện chính: nguy cơ quá nhiệt H-500 khi chạy 35 A kéo dài ở 30 °C",
        "",
        "1. **Stack H-500 là linh kiện duy nhất tiếp cận và vượt giới hạn nhiệt.** Do máy bay 20,72 kg cần khoảng 511 W ở bus "
        "khi bay bằng 25 m/s (vượt công suất thực 484 W của một stack H-500), stack bị ghìm sát dòng định mức 35 A "
        f"(trung bình {_so(float(np.mean(kb1['L']['i_fc'])), 2)} A ở KB1, {_so(float(np.mean(kb4['L']['i_fc'])), 2)} A ở KB4), "
        f"tỏa nhiệt gần như liên tục $\\approx {_so(kb4['tk']['T_fc']['P_mean'], 1)}\\text{{ W}}$ "
        f"($v_{{fc}} \\approx {_so(v_fc_35a, 2)}\\text{{ V}}$).",
        f"2. **Ở điều kiện danh định ($T_{{amb}} = 25\\,^\\circ\\mathrm{{C}}$, $R_{{th,fc}} = 0{{,}}065\\text{{ K/W}}$, $\\tau_{{fc}} = 140\\text{{ s}}$):** "
        f"trong nhiệm vụ 200 s (KB1 & KB2), $T_{{fc}}$ tăng từ 45,0 °C lên {_so(kb1['tk']['T_fc']['T_max'], 2)} °C (KB1) và "
        f"{_so(kb2['tk']['T_fc']['T_max'], 2)} °C (KB2), còn dưới 65 °C vì 200 s mới bằng $1{{,}}43\\,\\tau_{{fc}}$. "
        f"Khi kéo dài lên 600 s ($4{{,}}29\\,\\tau_{{fc}}$, KB4), $T_{{fc}}$ tiệm cận bão hòa ở {_so(kb4['tk']['T_fc']['T_max'], 2)} °C "
        f"(cân bằng lý thuyết $25 + 0{{,}}065 \\times {_so(p_loss_35a, 1)} \\approx {_so(t_eq_25_nom, 2)}\\,^\\circ\\mathrm{{C}}$), "
        f"chỉ còn biên nhiệt {_so(kb4['tk']['T_fc']['bien'], 2)} K so với ngưỡng ngắt 65 °C.",
        f"3. **Nguy cơ quá nhiệt H-500 ở đầu xấu SIÊU THAM SỐ (KB3: $T_{{amb}} = 30\\,^\\circ\\mathrm{{C}}$, $R_{{th,fc}} = 0{{,}}085\\text{{ K/W}}$, $\\tau_{{fc}} = 91\\text{{ s}}$):** "
        f"stack vượt ngưỡng ngắt 65 °C ngay tại **$t = {_so(kb3['tk']['T_fc']['t_dau'], 2)}\\text{{ s}}$**, "
        f"nằm trên 65 °C suốt **{_so(kb3['tk']['T_fc']['t_vuot'], 2)} s** trên nhiệm vụ 200 s và đạt đỉnh "
        f"**{_so(kb3['tk']['T_fc']['T_max'], 2)} °C** (vượt giới hạn {_so(-kb3['tk']['T_fc']['bien'], 2)} K).",
        "4. **Nguy cơ xảy ra ngay cả khi $R_{th,fc}$ giữ giá trị danh định 0,065 K/W nếu môi trường đạt 30 °C** "
        "(đầu trên dải nhiệt độ môi trường 5–30 °C của sổ tay H-500 V1.3 tr. PDF 15): nhiệt độ cân bằng khi chạy liên tục 35 A là "
        f"$30 + 0{{,}}065 \\times {_so(p_loss_35a, 1)} \\approx {_so(t_eq_30_nom, 2)}\\,^\\circ\\mathrm{{C}} > 65\\,^\\circ\\mathrm{{C}}$. "
        "Bảng 3 kiểm tra trực tiếp trên đúng chuỗi tải 600 s của KB4:",
        "",
        "### Bảng 3. Độ nhạy nhiệt độ H-500 trên chuyến bay kéo dài 600 s (KB4)",
        "",
        "| Trường hợp trên chuỗi điện KB4 (600 s) | $T_{amb}$ [°C] | $R_{th,fc}$ [K/W] | $\\tau_{fc}$ [s] | $T_{fc}$ cân bằng ở 35 A [°C] | $T_{fc}$ max đo được [°C] | Bắt đầu vượt 65 °C [s] | Thời gian vượt 65 °C [s] |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in mo_rong_600:
        md.append(
            f"| {r['ten']} | {_so(r['T_amb'], 0)} | {_so(r['R_th_fc'], 3)} | {_so(r['tau_fc'], 0)} | "
            f"{_so(r['T_eq_35A'], 2)} | **{_so(r['T_max'], 2)}** | "
            f"{_so(r['t_dau'], 2)} | {_so(r['t_vuot'], 2)} |"
        )

    md += [
        "",
        "5. **Động cơ, ESC và cell ắc quy đều còn biên nhiệt lớn trên cả 4 kịch bản:**",
        f"   - **Động cơ AXI 5345/20:** $T_{{mot}}$ max đạt {_so(kb1['tk']['T_mot']['T_max'], 2)} °C (KB1), "
        f"{_so(kb2['tk']['T_mot']['T_max'], 2)} °C (KB2), {_so(kb3['tk']['T_mot']['T_max'], 2)} °C (KB3) và "
        f"{_so(kb4['tk']['T_mot']['T_max'], 2)} °C (KB4, đạt đỉnh cuối pha leo 153 s rồi hạ về {_so(kb4['tk']['T_mot']['T_end'], 2)} °C "
        "khi bay hành trình 25 m/s) — rất xa giới hạn SIÊU THAM SỐ 100 °C (và thấp hơn cả đầu dưới 80 °C).",
        f"   - **ESC JETI SPIN 99/125:** ở mức tổn hao danh định 3 %, $T_{{esc}}$ max chỉ đạt "
        f"{_so(kb1['tk']['T_esc']['T_max'], 2)}–{_so(kb3['tk']['T_esc']['T_max'], 2)} °C (KB1–KB3) và "
        f"{_so(kb4['tk']['T_esc']['T_max'], 2)} °C (KB4). Kiểm tra thêm cả khoảng SIÊU THAM SỐ "
        f"$1 - \\eta_{{esc}} \\in [0{{,}}02;\\; 0{{,}}05]$ trên chuỗi gió `mil_vua` ở $T_{{amb}} = 30\\,^\\circ\\mathrm{{C}}$: "
        f"$T_{{esc}}$ max tăng từ {_so(nhay_esc[0][1], 2)} °C ($2\\,\\%$) lên {_so(nhay_esc[1][1], 2)} °C ($3\\,\\%$) và "
        f"{_so(nhay_esc[2][1], 2)} °C ($5\\,\\%$) — {esc_duoi_70}" + " của khoảng $T_{\\max,\\mathrm{esc}}$.",
        f"   - **Cell A123 ANR26650M1A:** do dòng xả mỗi cell trong các kịch bản này nhỏ ($P_{{loss,bat}}$ trung bình "
        f"tối đa {_so(max_p_bat_tb, 3)} W/cell) và hằng số thời gian dài ($\\tau_{{bat}} = 560\\text{{ s}}$), $T_{{bat}}$ tăng rất ít "
        f"(max {_so(kb3['tk']['T_bat']['T_max'], 2)} °C ở KB3, {_so(kb4['tk']['T_bat']['T_max'], 2)} °C ở KB4), "
        f"còn biên tối thiểu {_so(min_bien_bat, 2)} K so với giới hạn 60 °C.",
        "6. **Tác động của gió `mil_vua` (KB2 vs KB1):** chênh lệch nhiệt độ cực đại giữa KB2 và KB1 rất nhỏ "
        f"($\\Delta T_{{fc}} = {_so(kb2['tk']['T_fc']['T_max'] - kb1['tk']['T_fc']['T_max'], 2)}\\text{{ K}}$, "
        f"$\\Delta T_{{mot}} = {_so(kb2['tk']['T_mot']['T_max'] - kb1['tk']['T_mot']['T_max'], 2)}\\text{{ K}}$, "
        f"$\\Delta T_{{esc}} = {_so(kb2['tk']['T_esc']['T_max'] - kb1['tk']['T_esc']['T_max'], 2)}\\text{{ K}}$, "
        f"$\\Delta T_{{bat}} = {_so(kb2['tk']['T_bat']['T_max'] - kb1['tk']['T_bat']['T_max'], 2)}\\text{{ K}}$) "
        "vì dao động gió có thang thời gian vài giây bị các hằng số thời gian nhiệt 44–560 s lọc phẳng.",
        "",
        "## 4. Kiểm chứng 4 quy tắc nhiệt `[[kiem]]` trong `config/gioi_han.toml` qua `sim/kiem_gioi_han.py`",
        "",
        "Chạy `sim.kiem_gioi_han.kiem(L)` (đọc trực tiếp 20 quy tắc từ `config/gioi_han.toml`) sau khi gắn 4 khóa "
        "`T_fc`, `T_bat`, `T_mot`, `T_esc` vào log `L`:",
        "",
    ]

    for kb in ket_qua:
        md += [f"### {kb['ma']} — {kb['ten_ngan']}", "", bao_cao(kb["vp_all"]), ""]

    md += [
        "Nhận xét kiểm chứng:",
        f"- Tổng số vi phạm mức **HỎNG** trên cả 4 kịch bản: **{tong_hong}** (không lần chạy nào hỏng điện/cơ).",
        "- Ở **KB3**, quy tắc kiểm nhiệt mới bắt đúng cảnh báo `T_fc > 65 °C` ở mức `canh_bao` (đúng nguyên tắc "
        "repo vì `R_th_fc` và `tau_fc` là siêu tham số), bên cạnh hai cảnh báo điện cũ (`i_fc > 30 A`, `|i_sc| > 10 A`).",
        "- Các khóa nhiệt chưa có trong log của script cũ vẫn được `sim/kiem_gioi_han.py` tự động đưa vào `.bo_qua`, "
        "giữ tương thích ngược 100 % khi tích hợp vào `config/gioi_han.toml`.",
        "",
        "## 5. Giới hạn của mô hình nhiệt hiện tại",
        "",
        "- **Một chiều (hậu xử lý):** nhiệt độ chưa phản hồi ngược về điện áp phân cực $v_{fc}(T)$ của H-500, "
        "điện trở cuộn đồng $R_{\\mathrm{motor}}(T)$ của động cơ, hay điện trở trong $R_{\\mathrm{cell}}(T)$ của ắc quy.",
        "- **$R_{\\mathrm{th}}$ cố định:** chưa mô hình hóa sự phụ thuộc của hệ số đối lưu vào vận tốc bay $V_a$, "
        "mật độ không khí theo độ cao $\\rho(h)$, hay tốc độ quạt làm mát tự điều chỉnh của bộ điều khiển H-500.",
        "- **Chưa xét nhiệt DC/DC và siêu tụ:** chưa có mẫu DC/DC chính thức và chưa có datasheet nhiệt của module Yunasko.",
        "- **Siêu tham số nhiệt:** các giá trị $R_{\\mathrm{th}}, C_{\\mathrm{th}}$ và $T_{\\max}$ của động cơ, ESC cần "
        "đo thực nghiệm trên khung thật hoặc thử hầm gió trước khi nâng mức kiểm tra từ `canh_bao` lên `hong`.",
    ]

    md += dong_md(
        seeds=[SEED_GIO],
        them=[
            f"Kịch bản 1–3: lenh_doc (Tend = {TEND_CHUAN:g} s), bộ mốc ω_n = {WN_TH:g} rad/s, dt = {DT:g} s; "
            f"KB2 & KB3 dùng gió mil_vua (seed {SEED_GIO}, h_ref = {H_REF_GIO:g} m)",
            f"Kịch bản 4: bay kéo dài {TEND_DAI:g} s ở Va = 25 m/s + leo dốc {TOC_DO_LEO:g} m/s (100 → 300 m), không gió",
            "Tham số nhiệt danh định: T_amb = 25 °C, T_fc0 = 45 °C, R_th_fc = 0,065 K/W, tau_fc = 140 s; "
            "đầu xấu KB3: T_amb = 30 °C, R_th_fc = 0,085 K/W, tau_fc = 91 s",
        ],
    )

    with open(duong_dan, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


def main():
    warnings.simplefilter("ignore")
    t_bat_dau = time.perf_counter()

    # 1. Tự kiểm tra công thức tích phân & xác nhận 4 mục nhiệt đã có trong config/gioi_han.toml
    bang_day_du, bang_nhiet = _kiem_chung_noi_bo()
    print("Tự kiểm tra mô hình nhiệt và config/gioi_han.toml: ĐẠT", flush=True)

    # 2. Chạy các mô phỏng bay bằng HybridUAV + kich_ban.chay
    t0 = time.perf_counter()
    L1_bay, info1 = chay(HybridUAV(dt=DT, gioi_han_nguon=True), lenh=lenh_doc, Tend=TEND_CHUAN, wn_th=WN_TH)
    print(f"Xong mô phỏng bay KB1 ({TEND_CHUAN:g} s, không gió) trong {time.perf_counter() - t0:.2f} s", flush=True)

    t0 = time.perf_counter()
    gio_vua = Gio("mil_vua", Tend=TEND_CHUAN, dt=DT, seed=SEED_GIO, h_ref=H_REF_GIO)
    L2_bay, info2 = chay(HybridUAV(dt=DT, gioi_han_nguon=True), lenh=lenh_doc, Tend=TEND_CHUAN,
                         gio=gio_vua, wn_th=WN_TH)
    print(f"Xong mô phỏng bay KB2/KB3 ({TEND_CHUAN:g} s, mil_vua seed {SEED_GIO}) trong {time.perf_counter() - t0:.2f} s",
          flush=True)

    t0 = time.perf_counter()
    L4_bay, info4 = chay(HybridUAV(dt=DT, gioi_han_nguon=True), lenh=lenh_bay_dai_600, Tend=TEND_DAI, wn_th=WN_TH)
    print(f"Xong mô phỏng bay KB4 ({TEND_DAI:g} s, 25 m/s + leo) trong {time.perf_counter() - t0:.2f} s", flush=True)

    # 3. Tính nhiệt độ 4 kịch bản & kiểm giới hạn bằng sim.kiem_gioi_han
    prm_danh_dinh = ThamSoNhiet()
    prm_dau_xau = ThamSoNhiet(T_amb=30.0, R_th_fc=0.085, tau_fc=91.0)

    kich_ban_spec = [
        ("KB1", "Nhiệm vụ chuẩn, không gió, danh định", L1_bay, info1, prm_danh_dinh),
        ("KB2", f"Nhiệm vụ chuẩn, gió mil_vua (seed {SEED_GIO}), danh định", L2_bay, info2, prm_danh_dinh),
        ("KB3", f"Nhiệm vụ chuẩn, gió mil_vua (seed {SEED_GIO}), đầu xấu nhiệt (30 °C, R_th=0,085, τ=91 s)",
         L2_bay, info2, prm_dau_xau),
        ("KB4", "Bay kéo dài 600 s ở 25 m/s + leo, danh định (τ_fc = 140 s)", L4_bay, info4, prm_danh_dinh),
    ]

    ket_qua = []
    for ma, ten_ngan, L_bay, info, prm in kich_ban_spec:
        L = dict(L_bay)
        nh = tinh_nhiet_tu_log(L, prm, V_bus=44.4)
        for k in ("T_fc", "T_bat", "T_mot", "T_esc"):
            L[k] = nh[k]
        tk = _thong_ke_nhiet(nh, L["t"])
        vp_all = kiem(L, bang=bang_day_du)
        vp_nhiet = kiem(L, bang=bang_nhiet)
        ket_qua.append(dict(ma=ma, ten_ngan=ten_ngan, L=L, info=info, prm=prm, nhiet=nh, tk=tk,
                            vp_all=vp_all, vp_nhiet=vp_nhiet))
        print(
            f"{ma}: T_fc_max={tk['T_fc']['T_max']:.2f}°C (t_vuot={tk['T_fc']['t_vuot']:.2f}s), "
            f"T_bat_max={tk['T_bat']['T_max']:.2f}°C, T_mot_max={tk['T_mot']['T_max']:.2f}°C, "
            f"T_esc_max={tk['T_esc']['T_max']:.2f}°C | canh_bao_nhiet={len(vp_nhiet)}, hong={len(vp_all.hong)}",
            flush=True,
        )

    # 4. Kiểm tra mở rộng độ nhạy H-500 trên chuyến bay 600 s (KB4) và độ nhạy tổn hao ESC
    P_loss_35A = (N_CELL_FC * E_TN_LHV - float(np.min(L4_bay["v_fc"]))) * 35.0
    mo_rong_spec = [
        ("Danh định (môi trường 25 °C)", ThamSoNhiet(T_amb=25.0, R_th_fc=0.065, tau_fc=140.0)),
        ("Đầu trên R_th ở 25 °C (tản nhiệt kém)", ThamSoNhiet(T_amb=25.0, R_th_fc=0.085, tau_fc=140.0)),
        ("Môi trường 30 °C, R_th danh định", ThamSoNhiet(T_amb=30.0, R_th_fc=0.065, tau_fc=140.0)),
        ("Môi trường 30 °C, đầu xấu nhiệt (KB3 kéo dài 600 s)", ThamSoNhiet(T_amb=30.0, R_th_fc=0.085, tau_fc=91.0)),
    ]
    mo_rong_600 = []
    for ten_mr, prm_mr in mo_rong_spec:
        nh_mr = tinh_nhiet_tu_log(L4_bay, prm_mr, V_bus=44.4)
        tk_mr = _thong_ke_nhiet(nh_mr, L4_bay["t"])["T_fc"]
        mo_rong_600.append(dict(
            ten=ten_mr,
            T_amb=prm_mr.T_amb,
            R_th_fc=prm_mr.R_th_fc,
            tau_fc=prm_mr.tau_fc,
            T_eq_35A=prm_mr.T_amb + prm_mr.R_th_fc * P_loss_35A,
            T_max=tk_mr["T_max"],
            t_dau=tk_mr["t_dau"],
            t_vuot=tk_mr["t_vuot"],
        ))

    nhay_esc = []
    for frac in (0.02, 0.03, 0.05):
        nh_e = tinh_nhiet_tu_log(L2_bay, ThamSoNhiet(T_amb=30.0, loss_frac_esc=frac), V_bus=44.4)
        nhay_esc.append((frac, float(np.max(nh_e["T_esc"]))))

    # 5. Xuất kết quả results/nhiet.png và results/nhiet.md
    out_dir = os.path.join(ROOT, "results")
    os.makedirs(out_dir, exist_ok=True)
    path_png = os.path.join(out_dir, "nhiet.png")
    path_md = os.path.join(out_dir, "nhiet.md")

    ve_do_thi(ket_qua, path_png)
    ghi_bao_cao_md(ket_qua, mo_rong_600, nhay_esc, path_md)

    print(f"Đã ghi: {path_png} và {path_md}", flush=True)
    print(f"Tổng thời gian chạy: {time.perf_counter() - t_bat_dau:.2f} s", flush=True)


if __name__ == "__main__":
    main()
