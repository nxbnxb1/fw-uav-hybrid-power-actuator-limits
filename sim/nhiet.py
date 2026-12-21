"""Mô hình nhiệt tập trung bậc nhất cho 4 linh kiện chính của hệ động lực – nguồn lai
(hoàn thiện phần nhiệt độ ở docs/GIOI_HAN.md mục 4, Issue #1 mục 1):

1. Động cơ AXI 5345/20 (`T_mot`):
   - Tổn hao đồng + không tải:
       P_loss_mot = i_m^2 * R_motor + max(V_in, 0) * i0
     với R_motor = 0,042 Ω và i0 = 1,5 A từ config/aerosonde.toml (BM Bảng E.1, khớp trang hãng AXI).
   - Trang sản phẩm hãng AXI 5345/20 không công bố giới hạn nhiệt cuộn dây/nam châm và thông số nhiệt:
     T_mot_max, R_th_mot, C_th_mot đều là SIÊU THAM SỐ (ước lượng cho động cơ outrunner ~0,5–0,6 kg
     được làm mát đối lưu cưỡng bức bởi gió bay ~25 m/s và luồng cánh quạt).

2. ESC đề xuất JETI SPIN 99/125 pro opto (`T_esc`):
   - Tổn hao dẫn + chuyển mạch:
       P_loss_esc = (1 - eta_esc) * max(P_mot, 0)
     với eta_esc là SIÊU THAM SỐ [0,95; 0,98] (danh định 0,97).
   - Sổ tay JETI SPIN pro (tr. PDF 21, 24) nêu ESC tự ngắt quá nhiệt nhưng không ghi giá trị số:
     T_esc_max là SIÊU THAM SỐ [70; 90] °C (danh định 80 °C); R_th_esc, C_th_esc là SIÊU THAM SỐ.

3. Stack pin nhiên liệu Horizon H-500 (`T_fc`):
   - Nhiệt độ vận hành & ngắt quá nhiệt: 65 °C (sổ tay H-500 V1.3 tr. PDF 8, 15; docs/GIOI_HAN.md mục 2.5).
   - Nhiệt độ môi trường vận hành: 5–30 °C, danh định T_amb = 25 °C (sổ tay H-500 V1.3 tr. PDF 15).
   - Nhiệt tỏa điện hóa mỗi stack:
       P_loss_fc = max(0, n_cell * E_th - v_fc) * (max(i_fc, 0) / n_par_fc)
     với n_cell = 24 (sổ tay H-500 tr. 15, config/hybrid.toml), thế nhiệt LHV của H2 cho PEMFC
     E_th = 1,254 V/cell (chuẩn nhiệt động lực học: -ΔH_LHV / (2F) ≈ 1,254 V).
     Ở điểm định mức 35 A / 14,4 V: P_loss_fc ≈ (24 × 1,254 − 14,4) × 35 ≈ 549,4 W.
   - Hằng số thời gian nhiệt tau_fc là SIÊU THAM SỐ [91; 191] s (danh định 140 s) theo Donateo et al.,
     Appl. Sci. 16(12) (2026) 5949, doi:10.3390/app16125949 (Donateo 2026b, docs/LITERATURE.md mục 5).
   - Điện trở nhiệt hiệu dụng R_th_fc là SIÊU THAM SỐ [0,054; 0,075] K/W (danh định 0,060 K/W) vì phụ thuộc
     lưu lượng quạt làm mát do SCU điều khiển:
       * Danh định 0,060 K/W (T_amb = 25 °C): nhiệt độ cân bằng ở 35 A / 14,4 V là ~58,0 °C (nằm giữa vùng
         vận hành 55–62 °C; nhiệt dung tương ứng C_th_fc = tau_fc / R_th_fc ≈ 2333 J/K, khớp khối lượng stack
         2,52 kg với c_p ≈ 926 J/(kg·K)).
       * Quạt tốt 0,054 K/W: cân bằng ~54,7 °C ở 35 A / 14,4 V.
       * Trường hợp xấu / quạt yếu 0,075 K/W: cân bằng ~66,2 °C ở 35 A / 14,4 V (vượt ngưỡng ngắt 65 °C).

4. Cell ắc quy A123 ANR26650M1A (`T_bat`):
   - Dải nhiệt độ làm việc: −30 … +60 °C (datasheet A123 MD100001-02, 4/2009; docs/GIOI_HAN.md mục 2.6).
   - Tổn hao Joule mỗi cell (dương cho cả xả và sạc):
       P_loss_cell = i_b_cell^2 * R_cell
     với R_cell = 0,010 Ω (config/hybrid.toml [battery] R) và khối lượng cell m_cell = 0,070 kg (70 g, datasheet).
   - Nhiệt dung mỗi cell C_th_cell = m_cell * c_p_cell là SIÊU THAM SỐ [63; 77] J/K (danh định 70 J/K, ứng với
     c_p_cell ∈ [900; 1100] J/(kg·K) của cell LiFePO4 26650); điện trở nhiệt R_th_cell là SIÊU THAM SỐ [6; 20] K/W
     (danh định 10 K/W) tùy mức thông gió của khối pack 13s2p trong thân UAV.

Phương trình nhiệt bậc nhất cho từng linh kiện k:
    C_th,k * dT_k/dt = P_loss,k - (T_k - T_amb) / R_th,k,    tau_k = R_th,k * C_th,k.
Tích phân trên mỗi bước dt bằng nghiệm hàm mũ chính xác (Zero-Order Hold, ổn định tuyệt đối với mọi dt > 0):
    T_eq,k = T_amb + R_th,k * P_loss,k
    T_k(t + dt) = T_k(t) + (T_eq,k - T_k(t)) * (1 - exp(-dt / tau_k)).

Cách dùng:
    from sim.nhiet import MoHinhNhiet, NhietParams, mo_phong_nhiet_tu_log
    # Trực tuyến theo từng bước:
    mh = MoHinhNhiet()
    T = mh.step(i_m, V_in, P_mot, i_fc, v_fc, i_b_cell, dt=0.01)
    # Hậu kiểm từ log L của sim.kich_ban.chay:
    T_log = mo_phong_nhiet_tu_log(L)
"""

from dataclasses import dataclass
import math
import os
from typing import Dict, List, Optional, Tuple, Union

import numpy as np

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib


CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "config")

# Bốn khóa trạng thái nhiệt độ dùng chung cho cả mô phỏng trực tuyến và hậu kiểm.
KHOA_NHIET: Tuple[str, ...] = ("T_mot", "T_esc", "T_fc", "T_bat")

# Khoảng SIÊU THAM SỐ nhiệt: ánh xạ <tên trường NhietParams> -> (cận dưới, cận trên, danh định).
# Mọi giá trị không có trong datasheet/sổ tay/bài báo đã đọc đều phải được liệt kê ở đây để khảo sát độ nhạy.
SIEU_THAM_SO_NHIET: Dict[str, Tuple[float, float, float]] = {
    # Điều kiện môi trường & trạng thái khởi đầu của stack FC
    "T_amb": (5.0, 30.0, 25.0),          # °C; dải môi trường vận hành H-500 V1.3 tr. PDF 15 (danh định 25 °C)
    "T_fc0": (35.0, 55.0, 45.0),         # °C; giả thiết nhiệt độ stack đã khởi động xong và đang bay hành trình
    # Động cơ AXI 5345/20 (trang hãng không cho thông số nhiệt)
    "R_th_mot": (0.20, 0.50, 0.30),      # K/W; đối lưu cưỡng bức gió bay 25 m/s + luồng cánh quạt (0,50 khi che mũi)
    "C_th_mot": (180.0, 360.0, 260.0),   # J/K; động cơ outrunner ~0,5–0,6 kg x c_p ~420–550 J/(kg·K)
    "T_mot_max": (80.0, 120.0, 100.0),   # °C; giới hạn khử từ nam châm NdFeB / cách điện cuộn dây
    # ESC đề xuất JETI SPIN 99/125 pro opto (sổ tay tr. PDF 21, 24 không ghi số nhiệt ngắt)
    "eta_esc": (0.95, 0.98, 0.97),       # -; hiệu suất dẫn + chuyển mạch của ESC công suất ~100 A
    "R_th_esc": (0.40, 1.00, 0.60),      # K/W; tản nhiệt nhôm trong khoang mũi (0,40 ống gió tốt; 1,00 khoang kín)
    "C_th_esc": (40.0, 120.0, 70.0),     # J/K; khối lượng cụm MOSFET + tản nhiệt ~0,08–0,15 kg
    "T_esc_max": (70.0, 90.0, 80.0),     # °C; ngưỡng ngắt quá nhiệt đề xuất cho ESC
    # Stack pin nhiên liệu Horizon H-500
    "tau_fc": (91.0, 191.0, 140.0),      # s; quá độ nhiệt stack hút khí trời cùng loại (Donateo 2026b)
    "R_th_fc": (0.054, 0.075, 0.060),    # K/W; quạt làm mát SCU (0,060 -> ~58 °C ở 35 A/14,4 V; 0,075 -> ~66,2 °C)
    # Cell ắc quy A123 ANR26650M1A (m_cell = 0,070 kg từ datasheet MD100001-02)
    "C_th_cell": (63.0, 77.0, 70.0),     # J/K; m_cell (0,070 kg) x c_p [900, 1100] J/(kg·K) của cell LiFePO4
    "R_th_cell": (6.0, 20.0, 10.0),      # K/W; đối lưu mỗi cell trong khối pack 13s2p (6 thoáng; 20 bọc kín)
}


@dataclass
class NhietParams:
    """Bộ tham số cho mô hình nhiệt bậc nhất của 4 linh kiện (đơn vị SI, nhiệt độ °C)."""

    # --- Môi trường, trạng thái khởi tạo và điện áp bus ---
    T_amb: float = 25.0          # °C; danh định trong dải vận hành 5–30 °C (sổ tay H-500 V1.3 tr. PDF 15)
    T_fc0: float = 45.0          # °C; SIÊU THAM SỐ [35, 55]: giả thiết stack đã khởi động xong và bay hành trình
    V_bus: float = 44.4          # V; config/hybrid.toml [bus] V_bus (= config/aerosonde.toml [motor] V_max)

    # --- 1. Động cơ AXI 5345/20 ---
    R_motor: float = 0.042       # ohm; config/aerosonde.toml [motor] R_motor (BM Bảng E.1, trang hãng AXI)
    i0: float = 1.5              # A; config/aerosonde.toml [motor] i0 (BM Bảng E.1, trang hãng AXI)
    R_th_mot: float = 0.30       # K/W; SIÊU THAM SỐ [0.20, 0.50] (đối lưu cưỡng bức gió bay 25 m/s + cánh quạt)
    C_th_mot: float = 260.0      # J/K; SIÊU THAM SỐ [180, 360] (khối lượng outrunner ~0,5–0,6 kg)
    T_mot_max: float = 100.0     # °C; SIÊU THAM SỐ [80, 120] (trang hãng AXI không công bố giới hạn nhiệt)

    # --- 2. ESC đề xuất JETI SPIN 99/125 pro opto ---
    eta_esc: float = 0.97        # -; SIÊU THAM SỐ [0.95, 0.98] (hiệu suất dẫn + chuyển mạch)
    R_th_esc: float = 0.60       # K/W; SIÊU THAM SỐ [0.40, 1.00] (tản nhiệt trong khoang điện tử UAV)
    C_th_esc: float = 70.0       # J/K; SIÊU THAM SỐ [40, 120] (nhiệt dung cụm MOSFET + tấm tản nhiệt)
    T_esc_max: float = 80.0      # °C; SIÊU THAM SỐ [70, 90] (sổ tay SPIN pro tr. PDF 21, 24 không cho số)

    # --- 3. Stack pin nhiên liệu Horizon H-500 ---
    n_cell: int = 24             # số cell nối tiếp; sổ tay H-500 tr. 15, config/hybrid.toml [fuel_cell]
    n_par_fc: int = 1            # số stack mắc song song; config/hybrid.toml [fuel_cell] n_par
    E_th: float = 1.254          # V/cell; thế nhiệt LHV chuẩn nhiệt động lực học của H2 trong PEMFC
    tau_fc: float = 140.0        # s; SIÊU THAM SỐ [91, 191] theo Donateo 2026b (docs/LITERATURE.md mục 5)
    R_th_fc: float = 0.060       # K/W; SIÊU THAM SỐ [0.054, 0.075] (phụ thuộc quạt SCU; danh định -> ~58 °C @ 35 A)
    T_fc_max: float = 65.0       # °C; nhiệt độ vận hành & ngắt quá nhiệt, sổ tay H-500 V1.3 tr. PDF 8, 15

    # --- 4. Cell ắc quy A123 ANR26650M1A ---
    R_cell: float = 0.010        # ohm; config/hybrid.toml [battery] R, datasheet MD100001-02
    m_cell: float = 0.070        # kg; 70 g mỗi cell, datasheet MD100001-02, config/hybrid.toml [mass] m_cell
    C_th_cell: float = 70.0      # J/K; SIÊU THAM SỐ [63, 77] (= m_cell * c_p với c_p ∈ [900, 1100] J/(kg·K))
    R_th_cell: float = 10.0      # K/W; SIÊU THAM SỐ [6, 20] (đối lưu của cell trong khối pack 13s2p)
    T_bat_min: float = -30.0     # °C; nhiệt độ làm việc nhỏ nhất, datasheet A123 MD100001-02
    T_bat_max: float = 60.0      # °C; nhiệt độ làm việc lớn nhất, datasheet A123 MD100001-02

    def __post_init__(self) -> None:
        if self.R_motor < 0.0 or self.i0 < 0.0 or self.R_cell < 0.0:
            raise ValueError("R_motor, i0 và R_cell phải >= 0")
        if self.m_cell <= 0.0 or self.V_bus <= 0.0 or self.E_th <= 0.0:
            raise ValueError("m_cell, V_bus và E_th phải > 0")
        if self.n_cell < 1 or self.n_par_fc < 1:
            raise ValueError("n_cell và n_par_fc phải >= 1")
        if not (0.0 < self.eta_esc <= 1.0):
            raise ValueError("eta_esc phải nằm trong (0, 1]")
        for ten in ("R_th_mot", "C_th_mot", "R_th_esc", "C_th_esc", "tau_fc", "R_th_fc", "C_th_cell", "R_th_cell"):
            if getattr(self, ten) <= 0.0:
                raise ValueError(f"tham số nhiệt {ten} phải > 0")
        if self.T_bat_min >= self.T_bat_max:
            raise ValueError("T_bat_min phải nhỏ hơn T_bat_max")

    # --- Các đại lượng dẫn xuất ---
    @property
    def tau_mot(self) -> float:
        """Hằng số thời gian nhiệt của động cơ [s]."""
        return self.R_th_mot * self.C_th_mot

    @property
    def tau_esc(self) -> float:
        """Hằng số thời gian nhiệt của ESC [s]."""
        return self.R_th_esc * self.C_th_esc

    @property
    def C_th_fc(self) -> float:
        """Nhiệt dung hiệu dụng của stack H-500 [J/K], suy từ tau_fc / R_th_fc."""
        return self.tau_fc / self.R_th_fc

    @property
    def tau_bat(self) -> float:
        """Hằng số thời gian nhiệt của mỗi cell ắc quy [s]."""
        return self.R_th_cell * self.C_th_cell

    @property
    def c_p_cell(self) -> float:
        """Nhiệt dung riêng tương đương của cell ắc quy [J/(kg·K)]."""
        return self.C_th_cell / self.m_cell

    @classmethod
    def tu_config(cls, config_dir: str = CONFIG_DIR, **kwargs) -> "NhietParams":
        """Đọc các tham số điện/khối lượng từ config/aerosonde.toml và config/hybrid.toml,
        sau đó áp các ghi đè tùy chọn qua `kwargs`."""
        with open(os.path.join(config_dir, "aerosonde.toml"), "rb") as f:
            aero = tomllib.load(f)
        with open(os.path.join(config_dir, "hybrid.toml"), "rb") as f:
            hyb = tomllib.load(f)
        base = dict(
            V_bus=float(hyb["bus"]["V_bus"]),
            R_motor=float(aero["motor"]["R_motor"]),
            i0=float(aero["motor"]["i0"]),
            n_cell=int(hyb["fuel_cell"]["n_cell"]),
            n_par_fc=int(hyb["fuel_cell"]["n_par"]),
            R_cell=float(hyb["battery"]["R"]),
            m_cell=float(hyb["mass"]["m_cell"]),
        )
        base.update(kwargs)
        return cls(**base)

    @classmethod
    def tu_uav(cls, uav, **kwargs) -> "NhietParams":
        """Tạo NhietParams đồng bộ với các tham số của một thực thể `sim.model.HybridUAV`."""
        base = dict(
            V_bus=float(uav.bus["V_bus"]),
            R_motor=float(uav.P["R_motor"]),
            i0=float(uav.P["i0"]),
            n_cell=int(uav.H["fuel_cell"]["n_cell"]),
            n_par_fc=int(uav.H["fuel_cell"]["n_par"]),
            R_cell=float(uav.H["battery"]["R"]),
            m_cell=float(uav.H["mass"]["m_cell"]),
        )
        base.update(kwargs)
        return cls(**base)

    @classmethod
    def quat_fc_yeu(cls, R_th_fc: float = 0.075, **kwargs) -> "NhietParams":
        """Cấu hình khảo sát trường hợp quạt làm mát H-500 yếu hoặc khoang bí gió
        (ở 35 A / 14,4 V và T_amb = 25 °C, nhiệt độ cân bằng ~66,2 °C > ngưỡng ngắt 65 °C)."""
        base = dict(R_th_fc=R_th_fc)
        base.update(kwargs)
        return cls(**base)

    @classmethod
    def truong_hop_xau(cls, **kwargs) -> "NhietParams":
        """Cấu hình trường hợp nhiệt bất lợi ở biên trên siêu tham số:
        môi trường nóng 30 °C (cận trên H-500 V1.3 tr. 15), quạt H-500 yếu (R_th_fc = 0,075 K/W),
        hằng số thời gian nhanh nhất (tau_fc = 91 s), làm mát động cơ/ESC/ắc quy kém và eta_esc = 0,95."""
        base = dict(
            T_amb=SIEU_THAM_SO_NHIET["T_amb"][1],
            T_fc0=SIEU_THAM_SO_NHIET["T_fc0"][1],
            R_th_mot=SIEU_THAM_SO_NHIET["R_th_mot"][1],
            C_th_mot=SIEU_THAM_SO_NHIET["C_th_mot"][0],
            eta_esc=SIEU_THAM_SO_NHIET["eta_esc"][0],
            R_th_esc=SIEU_THAM_SO_NHIET["R_th_esc"][1],
            C_th_esc=SIEU_THAM_SO_NHIET["C_th_esc"][0],
            tau_fc=SIEU_THAM_SO_NHIET["tau_fc"][0],
            R_th_fc=SIEU_THAM_SO_NHIET["R_th_fc"][1],
            C_th_cell=SIEU_THAM_SO_NHIET["C_th_cell"][0],
            R_th_cell=SIEU_THAM_SO_NHIET["R_th_cell"][1],
        )
        base.update(kwargs)
        return cls(**base)


def _cap_nhat_bac_nhat(T: float, T_amb: float, R_th: float, tau: float, P_loss: float, dt: float) -> float:
    """Nghiệm chính xác dạng hàm mũ (ZOH) của phương trình bậc nhất tau * dT/dt = (T_amb + R_th * P_loss) - T."""
    if dt == 0.0:
        return T
    T_eq = T_amb + R_th * P_loss
    # Dùng -expm1(-dt / tau) = 1 - exp(-dt / tau) để giữ độ chính xác khi dt / tau rất nhỏ.
    he_so = -math.expm1(-dt / tau)
    return T + (T_eq - T) * he_so


class MoHinhNhiet:
    """Mô hình nhiệt bậc nhất cho 4 linh kiện: động cơ, ESC, stack FC, cell ắc quy.

    Mặc định khi reset:
      - T_mot, T_esc, T_bat = prm.T_amb (25 °C);
      - T_fc = prm.T_fc0 (45 °C) với giả thiết stack H-500 đã hoàn tất giai đoạn khởi động (≤ 30 s)
        và đang trong chế độ bay hành trình. Có thể ghi đè bất kỳ thành phần nào qua `T0`.
    """

    def __init__(self, prm: Optional[NhietParams] = None, T0: Optional[Union[Dict[str, float], float]] = None):
        self.prm = NhietParams() if prm is None else prm
        self.T_mot = 0.0
        self.T_esc = 0.0
        self.T_fc = 0.0
        self.T_bat = 0.0
        self.P_loss: Dict[str, float] = {
            "P_loss_mot": 0.0,
            "P_loss_esc": 0.0,
            "P_loss_fc": 0.0,
            "P_loss_bat": 0.0,
        }
        self.reset(T0)

    def reset(self, T0: Optional[Union[Dict[str, float], float]] = None) -> Dict[str, float]:
        """Đặt lại nhiệt độ ban đầu [°C].

        `T0` có thể là:
          - None: dùng mặc định (T_amb cho động cơ/ESC/ắc quy; prm.T_fc0 = 45 °C cho stack FC);
          - một số thực: đặt cả 4 linh kiện bằng cùng giá trị đó;
          - dict: ghi đè toàn bộ hoặc một phần các khóa trong ('T_mot', 'T_esc', 'T_fc', 'T_bat').
        """
        p = self.prm
        mac_dinh = {
            "T_mot": float(p.T_amb),
            "T_esc": float(p.T_amb),
            "T_fc": float(p.T_fc0),
            "T_bat": float(p.T_amb),
        }
        if T0 is not None:
            if isinstance(T0, (int, float, np.floating, np.integer)):
                val = float(T0)
                for k in mac_dinh:
                    mac_dinh[k] = val
            elif isinstance(T0, dict):
                for k, v in T0.items():
                    if k not in mac_dinh:
                        raise KeyError(f"khóa nhiệt độ không hợp lệ: {k!r} (hợp lệ: {KHOA_NHIET})")
                    mac_dinh[k] = float(v)
            else:
                raise TypeError("T0 phải là None, số thực hoặc dict các khóa nhiệt độ")
        self.T_mot = mac_dinh["T_mot"]
        self.T_esc = mac_dinh["T_esc"]
        self.T_fc = mac_dinh["T_fc"]
        self.T_bat = mac_dinh["T_bat"]
        self.P_loss = {k: 0.0 for k in self.P_loss}
        return self.trang_thai()

    def trang_thai(self) -> Dict[str, float]:
        """Trả về dict nhiệt độ hiện tại [°C] của 4 linh kiện."""
        return {
            "T_mot": self.T_mot,
            "T_esc": self.T_esc,
            "T_fc": self.T_fc,
            "T_bat": self.T_bat,
        }

    def cong_suat_toa_nhiet(
        self,
        i_m: float,
        V_in: float,
        P_mot: float,
        i_fc: float,
        v_fc: float,
        i_b_cell: float,
    ) -> Dict[str, float]:
        """Tính công suất tỏa nhiệt tức thời [W] của 4 linh kiện (cell ắc quy tính trên từng cell)."""
        p = self.prm
        im = float(i_m)
        vin = max(float(V_in), 0.0)
        pmot = max(float(P_mot), 0.0)
        ifc_stack = max(float(i_fc), 0.0) / p.n_par_fc
        vfc = float(v_fc)
        ibc = float(i_b_cell)

        P_loss_mot = im * im * p.R_motor + vin * p.i0
        P_loss_esc = (1.0 - p.eta_esc) * pmot
        P_loss_fc = max(0.0, p.n_cell * p.E_th - vfc) * ifc_stack
        P_loss_bat = ibc * ibc * p.R_cell
        return {
            "P_loss_mot": P_loss_mot,
            "P_loss_esc": P_loss_esc,
            "P_loss_fc": P_loss_fc,
            "P_loss_bat": P_loss_bat,
        }

    def nhiet_do_can_bang(
        self,
        i_m: float,
        V_in: float,
        P_mot: float,
        i_fc: float,
        v_fc: float,
        i_b_cell: float,
    ) -> Dict[str, float]:
        """Nhiệt độ cân bằng tĩnh T_eq = T_amb + R_th * P_loss [°C] nếu giữ tải cố định vô hạn."""
        p = self.prm
        pl = self.cong_suat_toa_nhiet(i_m, V_in, P_mot, i_fc, v_fc, i_b_cell)
        return {
            "T_mot": p.T_amb + p.R_th_mot * pl["P_loss_mot"],
            "T_esc": p.T_amb + p.R_th_esc * pl["P_loss_esc"],
            "T_fc": p.T_amb + p.R_th_fc * pl["P_loss_fc"],
            "T_bat": p.T_amb + p.R_th_cell * pl["P_loss_bat"],
        }

    def step(
        self,
        i_m: float,
        V_in: float,
        P_mot: float,
        i_fc: float,
        v_fc: float,
        i_b_cell: float,
        dt: float,
    ) -> Dict[str, float]:
        """Tiến một bước tích phân thời gian `dt` [s] bằng nghiệm hàm mũ chính xác.

        Tham số:
            i_m      : dòng động cơ [A]
            V_in     : điện áp hiệu dụng đặt vào động cơ V_bus * delta_t [V]
            P_mot    : công suất điện vào động cơ [W]
            i_fc     : dòng pin nhiên liệu tổng [A]
            v_fc     : điện áp đầu cực mỗi stack pin nhiên liệu [V]
            i_b_cell : dòng mỗi cell ắc quy (> 0 xả, < 0 sạc) [A]
            dt       : bước thời gian [s] (>= 0)

        Trả về dict {"T_mot", "T_esc", "T_fc", "T_bat"} [°C].
        """
        dt_f = float(dt)
        if dt_f < 0.0:
            raise ValueError(f"bước thời gian dt phải >= 0, nhận {dt_f}")
        p = self.prm
        pl = self.cong_suat_toa_nhiet(i_m, V_in, P_mot, i_fc, v_fc, i_b_cell)
        self.P_loss = pl

        self.T_mot = _cap_nhat_bac_nhat(self.T_mot, p.T_amb, p.R_th_mot, p.tau_mot, pl["P_loss_mot"], dt_f)
        self.T_esc = _cap_nhat_bac_nhat(self.T_esc, p.T_amb, p.R_th_esc, p.tau_esc, pl["P_loss_esc"], dt_f)
        self.T_fc = _cap_nhat_bac_nhat(self.T_fc, p.T_amb, p.R_th_fc, p.tau_fc, pl["P_loss_fc"], dt_f)
        self.T_bat = _cap_nhat_bac_nhat(self.T_bat, p.T_amb, p.R_th_cell, p.tau_bat, pl["P_loss_bat"], dt_f)
        return self.trang_thai()

    def gioi_han(self) -> Dict[str, Tuple[Optional[float], float]]:
        """Giới hạn nhiệt độ (T_min, T_max) [°C] cho 4 linh kiện (None = không có cận dưới)."""
        p = self.prm
        return {
            "T_mot": (None, p.T_mot_max),
            "T_esc": (None, p.T_esc_max),
            "T_fc": (None, p.T_fc_max),
            "T_bat": (p.T_bat_min, p.T_bat_max),
        }


def _suy_ra_V_in(L: Dict[str, np.ndarray], i_m: np.ndarray, P_mot: np.ndarray, V_bus: float) -> np.ndarray:
    """Lấy chuỗi V_in [V] từ log: ưu tiên khóa 'V_in', tiếp theo V_bus * 'dt_app', cuối cùng P_mot / i_m."""
    if "V_in" in L:
        return np.asarray(L["V_in"], dtype=float)
    if "dt_app" in L:
        return V_bus * np.asarray(L["dt_app"], dtype=float)
    mask = i_m > 1e-6
    V_in = np.zeros_like(i_m, dtype=float)
    V_in[mask] = np.maximum(P_mot[mask] / i_m[mask], 0.0)
    return V_in


def mo_phong_nhiet_tu_log(
    L: Dict[str, np.ndarray],
    prm: Optional[NhietParams] = None,
    T0: Optional[Union[Dict[str, float], float]] = None,
) -> Dict[str, np.ndarray]:
    """Hậu kiểm nhiệt độ từ log `L` của `sim.kich_ban.chay` bằng đúng lớp `MoHinhNhiet`.

    Quy ước tích phân trên lưới thời gian `t = L['t']`:
      - Tại chỉ số k = 0 (t[0]): nhiệt độ bằng trạng thái ban đầu `T0`;
      - Với mỗi k = 1..N-1: tích phân trên khoảng [t[k-1], t[k]] với bước dt = t[k] - t[k-1]
        và tải tại chỉ số k - 1 (Zero-Order Hold, trùng khớp nghiệm giải tích cho tải hằng).

    Trả về dict gồm 4 mảng numpy cùng kích thước với `L['t']`:
        {"T_mot": ..., "T_esc": ..., "T_fc": ..., "T_bat": ...}.
    """
    bat_buoc = ("t", "i_m", "P_mot", "i_fc", "v_fc", "i_b_cell")
    thieu = [k for k in bat_buoc if k not in L]
    if thieu:
        raise KeyError(f"log thiếu các khóa bắt buộc cho mô hình nhiệt: {thieu}")

    p = NhietParams() if prm is None else prm
    t = np.asarray(L["t"], dtype=float)
    N = t.size
    if N == 0:
        return {k: np.empty(0, dtype=float) for k in KHOA_NHIET}

    i_m = np.asarray(L["i_m"], dtype=float)
    P_mot = np.asarray(L["P_mot"], dtype=float)
    i_fc = np.asarray(L["i_fc"], dtype=float)
    v_fc = np.asarray(L["v_fc"], dtype=float)
    i_b_cell = np.asarray(L["i_b_cell"], dtype=float)
    V_in = _suy_ra_V_in(L, i_m, P_mot, p.V_bus)

    for ten, arr in (
        ("i_m", i_m),
        ("V_in", V_in),
        ("P_mot", P_mot),
        ("i_fc", i_fc),
        ("v_fc", v_fc),
        ("i_b_cell", i_b_cell),
    ):
        if arr.size != N:
            raise ValueError(f"mảng {ten!r} có độ dài {arr.size} khác độ dài t ({N})")

    mh = MoHinhNhiet(p, T0)
    T_mot = np.empty(N, dtype=float)
    T_esc = np.empty(N, dtype=float)
    T_fc = np.empty(N, dtype=float)
    T_bat = np.empty(N, dtype=float)

    T_mot[0], T_esc[0], T_fc[0], T_bat[0] = mh.T_mot, mh.T_esc, mh.T_fc, mh.T_bat
    for k in range(1, N):
        dt_k = float(t[k] - t[k - 1])
        if dt_k < 0.0:
            raise ValueError(f"thời gian trong log giảm tại chỉ số {k}: {t[k]} < {t[k - 1]}")
        st = mh.step(i_m[k - 1], V_in[k - 1], P_mot[k - 1], i_fc[k - 1], v_fc[k - 1], i_b_cell[k - 1], dt_k)
        T_mot[k] = st["T_mot"]
        T_esc[k] = st["T_esc"]
        T_fc[k] = st["T_fc"]
        T_bat[k] = st["T_bat"]

    return {"T_mot": T_mot, "T_esc": T_esc, "T_fc": T_fc, "T_bat": T_bat}


def bang_kiem_nhiet(prm: Optional[NhietParams] = None) -> List[Dict]:
    """Tạo danh sách mục kiểm tra giới hạn nhiệt tương thích trực tiếp với `sim.kiem_gioi_han.kiem`.

    Mức phân loại tuân theo quy ước của config/gioi_han.toml và docs/GIOI_HAN.md:
      - 'hong': giới hạn có trong datasheet/sổ tay hãng (H-500 65 °C; A123 −30…+60 °C);
      - 'canh_bao': giới hạn là SIÊU THAM SỐ do datasheet không công bố số (động cơ AXI, ESC SPIN).
    """
    p = NhietParams() if prm is None else prm
    return [
        dict(
            ten="Nhiệt độ động cơ AXI 5345/20",
            khoa="T_mot",
            tren=p.T_mot_max,
            don_vi="°C",
            cho_phep_s=0.0,
            muc="canh_bao",
            nguon="SIÊU THAM SỐ [80, 120] °C (danh định 100 °C): trang hãng AXI 5345/20 không công bố nhiệt độ tối đa",
        ),
        dict(
            ten="Nhiệt độ ESC (đề xuất JETI SPIN 99/125)",
            khoa="T_esc",
            tren=p.T_esc_max,
            don_vi="°C",
            cho_phep_s=0.0,
            muc="canh_bao",
            nguon="SIÊU THAM SỐ [70, 90] °C (danh định 80 °C): sổ tay SPIN pro tr. PDF 21, 24 có ngắt nhiệt nhưng không ghi số",
        ),
        dict(
            ten="Nhiệt độ stack pin nhiên liệu Horizon H-500",
            khoa="T_fc",
            tren=p.T_fc_max,
            don_vi="°C",
            cho_phep_s=0.0,
            muc="hong",
            nguon="Sổ tay H-500 FCS-C500 V1.3, tr. PDF 8 (in 5) và tr. PDF 15 (in 12): vận hành và ngắt quá nhiệt 65 °C",
        ),
        dict(
            ten="Nhiệt độ mỗi cell ắc quy A123 ANR26650M1A",
            khoa="T_bat",
            duoi=p.T_bat_min,
            tren=p.T_bat_max,
            don_vi="°C",
            cho_phep_s=0.0,
            muc="hong",
            nguon="A123 ANR26650M1A, datasheet MD100001-02 (4/2009), tr. 1: Operating temperature −30 to +60 °C",
        ),
    ]


def tom_tat_nhiet(T_log: Dict[str, np.ndarray], prm: Optional[NhietParams] = None) -> Dict[str, Dict[str, float]]:
    """Tóm tắt min/max/cuối và biên độ dự trữ nhiệt so với giới hạn cho 4 linh kiện."""
    p = NhietParams() if prm is None else prm
    gh = MoHinhNhiet(p).gioi_han()
    kq: Dict[str, Dict[str, float]] = {}
    for k in KHOA_NHIET:
        arr = np.asarray(T_log[k], dtype=float)
        t_duoi, t_tren = gh[k]
        t_min = float(np.min(arr))
        t_max = float(np.max(arr))
        vuot = (t_max > t_tren) or (t_duoi is not None and t_min < t_duoi)
        kq[k] = {
            "T_dau": float(arr[0]),
            "T_min": t_min,
            "T_max": t_max,
            "T_cuoi": float(arr[-1]),
            "T_gioi_han_duoi": None if t_duoi is None else float(t_duoi),
            "T_gioi_han_tren": float(t_tren),
            "du_tru_tren": float(t_tren - t_max),
            "vuot": bool(vuot),
        }
    return kq


def _tu_kiem_tra() -> None:
    """Tự kiểm tra toán học, vật lý và chạy thử trên một lần mô phỏng thật của HybridUAV + kich_ban.chay."""
    import sys

    goc_repo = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if goc_repo not in sys.path:
        sys.path.insert(0, goc_repo)

    from sim.kich_ban import chay
    from sim.kiem_gioi_han import kiem
    from sim.model import HybridUAV

    # 1. Kiểm tra nhất quán siêu tham số và tham số từ config
    prm_cfg = NhietParams.tu_config()
    prm = NhietParams()
    assert prm == prm_cfg, "NhietParams mặc định phải khớp chính xác config/aerosonde.toml và config/hybrid.toml"
    for ten, (lo, hi, nom) in SIEU_THAM_SO_NHIET.items():
        assert hasattr(prm, ten), f"NhietParams thiếu siêu tham số {ten}"
        val = getattr(prm, ten)
        assert lo < nom < hi, f"Khoảng siêu tham số {ten} không hợp lệ: {(lo, hi, nom)}"
        assert math.isclose(val, nom, rel_tol=1e-12), f"Giá trị mặc định {ten}={val} khác nom={nom}"

    # 2. Kiểm tra vật lý cơ bản: tải cao -> tăng tiệm cận T_eq; tải thấp -> giảm về T_amb; độc lập dt
    mh = MoHinhNhiet(prm)
    T_eq_dinh_muc = mh.nhiet_do_can_bang(i_m=63.0, V_in=44.4, P_mot=2800.0, i_fc=35.0, v_fc=14.4, i_b_cell=20.0)
    assert 55.0 <= T_eq_dinh_muc["T_fc"] <= 62.0, (
        f"T_eq của H-500 ở 35 A / 14,4 V ({T_eq_dinh_muc['T_fc']:.2f} °C) phải nằm trong 55–62 °C"
    )
    # Kiểm tra tăng đơn điệu dưới tải cao hằng và sai số giữa dt=0.01s với dt=0.1s
    mh_a = MoHinhNhiet(prm, T0=prm.T_amb)
    mh_b = MoHinhNhiet(prm, T0=prm.T_amb)
    prev = mh_a.trang_thai()
    for _ in range(2000):  # 20 s với dt = 0.01 s
        cur = mh_a.step(63.0, 44.4, 2800.0, 35.0, 14.4, 20.0, 0.01)
        for k in KHOA_NHIET:
            assert cur[k] > prev[k] and math.isfinite(cur[k]), f"{k} phải tăng đơn điệu khi tải cao"
        prev = cur
    for _ in range(200):   # cùng 20 s với dt = 0.1 s
        cur_b = mh_b.step(63.0, 44.4, 2800.0, 35.0, 14.4, 20.0, 0.1)
    for k in KHOA_NHIET:
        assert abs(prev[k] - cur_b[k]) < 1e-10, f"Tích phân hàm mũ cho {k} phải độc lập dt trên tải hằng"

    # Kiểm tra giảm đơn điệu khi tắt tải (P_loss = 0)
    prev_nguoi = mh_a.trang_thai()
    for _ in range(500):   # 5 s nguội dần
        cur_nguoi = mh_a.step(0.0, 0.0, 0.0, 0.0, 21.5, 0.0, 0.01)
        for k in KHOA_NHIET:
            assert cur_nguoi[k] < prev_nguoi[k] and cur_nguoi[k] >= prm.T_amb - 1e-12, (
                f"{k} phải giảm đơn điệu về T_amb khi không tải"
            )
        prev_nguoi = cur_nguoi

    # Kiểm tra trường hợp quạt FC yếu: T_eq vượt ngưỡng ngắt 65 °C ở định mức 35 A / 14,4 V
    prm_yeu = NhietParams.quat_fc_yeu()
    T_eq_yeu = MoHinhNhiet(prm_yeu).nhiet_do_can_bang(0.0, 0.0, 0.0, 35.0, 14.4, 0.0)["T_fc"]
    assert T_eq_yeu > prm_yeu.T_fc_max, f"Quạt FC yếu phải vượt 65 °C ở 35 A (tính được {T_eq_yeu:.2f} °C)"

    # 3. Chạy thử trên 1 lần mô phỏng thật của HybridUAV + sim.kich_ban.chay (nhiệm vụ chuẩn 200 s)
    uav = HybridUAV(dt=0.01)
    prm_uav = NhietParams.tu_uav(uav)
    L, info = chay(uav)
    assert info["t_hong"] is None, f"Nhiệm vụ chuẩn bị hỏng tại t={info['t_hong']}"

    T_nom = mo_phong_nhiet_tu_log(L, prm=prm_uav)
    T_yeu = mo_phong_nhiet_tu_log(L, prm=NhietParams.quat_fc_yeu())
    T_xau = mo_phong_nhiet_tu_log(L, prm=NhietParams.truong_hop_xau())

    N = len(L["t"])
    for nhan, T_log in (("danh định", T_nom), ("quạt FC yếu", T_yeu), ("trường hợp xấu", T_xau)):
        for k in KHOA_NHIET:
            arr = T_log[k]
            assert arr.shape == (N,), f"{nhan}/{k}: kích thước {arr.shape} != {(N,)}"
            assert np.all(np.isfinite(arr)), f"{nhan}/{k}: chứa giá trị NaN hoặc Inf"
            assert np.min(arr) >= prm.T_amb - 1e-9, f"{nhan}/{k}: nhiệt độ thấp hơn T_amb bất hợp lý"

    # Kiểm tra hành vi vật lý trên nhiệm vụ chuẩn:
    # - Trong pha leo (t = 20..70 s, tải động cơ và ắc quy cao), T_mot, T_esc, T_fc, T_bat đều tăng rõ rệt.
    # - Khi tải giảm sau pha leo (t = 70..98 s): T_esc (vượt trên T_eq hành trình) giảm rõ rệt; tốc độ tăng
    #   nhiệt độ của T_mot giảm mạnh so với pha leo (vì T_mot mới đạt ~39 °C < T_eq hành trình ~43,2 °C).
    # - Nếu hậu kiểm cùng log L từ trạng thái nóng hơn T_eq hành trình (T0 = 55 °C), T_mot/T_esc/T_bat giảm
    #   rõ rệt trên pha bay bằng tải thấp t = 0..20 s, rồi T_mot tăng trở lại khi leo đỉnh t = 20..35 s.
    t = L["t"]
    i20 = int(np.argmin(np.abs(t - 20.0)))
    i35 = int(np.argmin(np.abs(t - 35.0)))
    i40 = int(np.argmin(np.abs(t - 40.0)))
    i70 = int(np.argmin(np.abs(t - 70.0)))
    i80 = int(np.argmin(np.abs(t - 80.0)))
    i98 = int(np.argmin(np.abs(t - 98.0)))
    assert T_nom["T_mot"][i70] > T_nom["T_mot"][i20], "T_mot phải tăng trong pha leo"
    assert T_nom["T_esc"][i70] > T_nom["T_esc"][i20], "T_esc phải tăng trong pha leo"
    assert T_nom["T_fc"][-1] > T_nom["T_fc"][0], "T_fc phải tăng khi H-500 chạy gần 35 A suốt nhiệm vụ"
    assert T_nom["T_bat"][i70] > T_nom["T_bat"][i20], "T_bat phải tăng khi ắc quy xả bù pha leo"
    idx_esc_max_leo = i20 + int(np.argmax(T_nom["T_esc"][i20:i98]))
    assert T_nom["T_esc"][i98] < T_nom["T_esc"][idx_esc_max_leo], "T_esc phải giảm khi tải giảm sau pha leo"
    toc_do_mot_leo = (T_nom["T_mot"][i40] - T_nom["T_mot"][i20]) / (t[i40] - t[i20])
    toc_do_mot_bang = (T_nom["T_mot"][i98] - T_nom["T_mot"][i80]) / (t[i98] - t[i80])
    assert toc_do_mot_bang < 0.3 * toc_do_mot_leo, "Tốc độ tăng T_mot phải giảm mạnh sau pha leo"
    assert T_nom["T_mot"][-1] < np.max(T_nom["T_mot"]), "T_mot giảm nhẹ ở cuối nhiệm vụ khi tải hạ dưới T_eq"

    T_nong = mo_phong_nhiet_tu_log(L, prm=prm_uav, T0=55.0)
    for k in ("T_mot", "T_esc", "T_bat"):
        assert T_nong[k][i20] < T_nong[k][0], f"{k} phải giảm trong pha bay bằng tải thấp khi khởi đầu nóng 55 °C"
    assert T_nong["T_mot"][i35] > T_nong["T_mot"][i20], "T_mot (khởi đầu 55 °C) phải tăng lại khi vào đỉnh tải leo"

    # Kiểm tra đồng nhất giữa gọi MoHinhNhiet.step trực tuyến và mo_phong_nhiet_tu_log
    mh_tt = MoHinhNhiet(prm_uav)
    V_in_log = prm_uav.V_bus * L["dt_app"]
    for k in range(1, 500):
        st = mh_tt.step(
            L["i_m"][k - 1],
            V_in_log[k - 1],
            L["P_mot"][k - 1],
            L["i_fc"][k - 1],
            L["v_fc"][k - 1],
            L["i_b_cell"][k - 1],
            t[k] - t[k - 1],
        )
    for k_ten in KHOA_NHIET:
        assert abs(st[k_ten] - T_nom[k_ten][499]) < 1e-12, f"{k_ten} phải trùng khớp giữa step và mo_phong_nhiet_tu_log"

    # Kiểm tra tương thích trực tiếp với sim.kiem_gioi_han.kiem
    vp_nom = kiem({**L, **T_nom}, bang=bang_kiem_nhiet(prm_uav))
    vp_xau = kiem({**L, **T_xau}, bang=bang_kiem_nhiet(NhietParams.truong_hop_xau()))
    assert len(vp_nom.hong) == 0, f"Trường hợp danh định không được vượt giới hạn cứng: {vp_nom.hong}"
    assert any(v["khoa"] == "T_fc" and v["muc"] == "hong" for v in vp_xau), (
        "Trường hợp xấu (T_amb=30 °C, quạt FC yếu) phải phát hiện quá nhiệt H-500 (> 65 °C)"
    )

    # In tóm tắt số liệu thật đo được
    print("=== Tự kiểm tra sim/nhiet.py: ĐẠT ===")
    print(f"Hằng số thời gian danh định [s]: tau_mot={prm_uav.tau_mot:.1f}, tau_esc={prm_uav.tau_esc:.1f}, "
          f"tau_fc={prm_uav.tau_fc:.1f} (C_th_fc={prm_uav.C_th_fc:.1f} J/K), tau_bat={prm_uav.tau_bat:.1f}")
    print(f"Điểm cân bằng H-500 @ 35 A / 14,4 V: danh định = {T_eq_dinh_muc['T_fc']:.2f} °C; "
          f"quạt yếu = {T_eq_yeu:.2f} °C")
    for nhan, T_log, p_use in (
        ("Danh định (T_amb=25 °C, R_th_fc=0,060)", T_nom, prm_uav),
        ("Quạt FC yếu (T_amb=25 °C, R_th_fc=0,075)", T_yeu, NhietParams.quat_fc_yeu()),
        ("Trường hợp xấu (T_amb=30 °C, biên siêu tham số)", T_xau, NhietParams.truong_hop_xau()),
    ):
        tt = tom_tat_nhiet(T_log, p_use)
        vp = kiem({**L, **T_log}, bang=bang_kiem_nhiet(p_use))
        print(f"\n--- {nhan} (HỎNG: {len(vp.hong)}, cảnh báo: {len(vp.canh_bao)}) ---")
        for k in KHOA_NHIET:
            s = tt[k]
            print(f"  {k:5s}: đầu={s['T_dau']:5.2f} °C | min={s['T_min']:5.2f} °C | "
                  f"max={s['T_max']:5.2f} °C | cuối={s['T_cuoi']:5.2f} °C | "
                  f"giới hạn={s['T_gioi_han_tren']:5.1f} °C | dự trữ={s['du_tru_tren']:+6.2f} °C")


if __name__ == "__main__":
    _tu_kiem_tra()
