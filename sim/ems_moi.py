"""Thư viện bộ quản lý năng lượng (EMS) có nguồn từ tài liệu đã đọc toàn văn
(xem docs/LITERATURE.md, docs/PHUONG_AN_EMS.md và docs/tom_tat/{44,13,38}.md).

Mặc định của repo vẫn giữ `FrequencySplitEMS` trong `sim/powertrain.py` để bảo toàn
tương thích ngược 100%. Mô-đun này cung cấp 3 bộ EMS tùy chọn có cùng giao diện
`update(self, p_load, dt) -> (i_fc_req, p_b_cmd)` với `FrequencySplitEMS`:

1. `CascadeEMS` (Phương án P1 — bài 44: Thounthong, Raël, Davat 2009,
   *J. Power Sources* 193, tr. 376–385):
   Ba vòng điều khiển lồng nhau theo tốc độ đáp ứng:
   SC giữ điện áp bus (đã do `Powertrain.step` thực hiện) → ắc quy giữ điện áp SC
   (vòng P + bù tải vượt FC qua bộ lọc bậc hai F2) → FC giữ SOC ắc quy
   (vòng P trên `soc_ref - soc` qua bộ lọc bậc hai F1, chặn `[i_min, i_max]` và `didt_max`).

2. `RuleBasedEMS` (Phương án P2 — bài 13: Lee, Kwon, Park, Kim 2014,
   *IEEE TAES* 50(4), tr. 3167–3177):
   Luật chia vùng theo công suất yêu cầu và cửa sổ SOC, quy đổi từ UAV EAV-2
   (18,5 kg, FC 200 W) sang cấu hình H-500 (500 W định mức), bổ sung phối hợp
   giữ điện áp SC và giới hạn tốc độ tăng dòng FC.

3. `ECMSEMS` (Phương án P3 — bài 38: Guo et al. 2025,
   *IEEE Trans. Transp. Electrif.* 11(1), tr. 2609–2618):
   Chiến lược cực tiểu hóa tiêu thụ hydro tương đương (ECMS) đa chế độ với hệ số
   phạt `k(SOC) = 1 - mu * (SOC - soc_mid) / half_span` (`mu = 0,6` đúng bài 38),
   ràng buộc tốc độ thay đổi dòng/công suất FC từ `didt_max`, cân bằng tải tức thời
   và bảo vệ đáy điện áp SC.

Mọi tham số không có trong bài báo gốc hoặc datasheet đều được đánh dấu rõ là
`SIÊU THAM SỐ [min, max]` kèm lý do vật lý/kỹ thuật trong bảng `SIEU_THAM_SO_EMS`
và trong docstring từng lớp.
"""
from collections import deque
import numpy as np

from .fuel_cell import F as FARADAY, M_H2
from .powertrain import FrequencySplitEMS, Powertrain

# Nhiệt trị thấp (LHV) tiêu chuẩn của hydro [J/kg] — hằng số vật lý dùng trong ECMS (bài 38).
LHV_H2 = 120.0e6

# Bảng tổng hợp siêu tham số thiết kế (không công bố trong bài báo gốc / datasheet):
# khóa -> (min, max, danh_dinh, don_vi, ly_do).
SIEU_THAM_SO_EMS = {
    # ---- P1: CascadeEMS (bài 44 không công bố hệ số PI/P và tham số F1, F2) ----
    "cascade.soc_ref": (
        0.60, 0.88, 0.85, "-",
        "Ngưỡng SOC tham chiếu cho vòng nạp FC; dưới soc_max=0,90 một dải an toàn và ở soc0=0,80 cho dòng trim ~35 A.",
    ),
    "cascade.k_soc_i": (
        200.0, 1200.0, 700.0, "A",
        "Độ lợi tỉ lệ vòng SOC -> dòng FC; dải 5 % SOC phủ toàn bộ 0–35 A, hằng số thời gian vòng kín ~70 s >> vòng SC.",
    ),
    "cascade.omega_n_fc": (
        0.2, 1.5, 0.5, "rad/s",
        "Tần số tự nhiên bộ lọc bậc hai F1 (bài 44 Eq. 6); chọn chậm hơn F2 ít nhất 4 lần để tách băng thông và phù hợp tau_fc=1 s.",
    ),
    "cascade.zeta_fc": (
        0.7, 1.2, 1.0, "-",
        "Hệ số tắt dần bộ lọc F1; 1,0 = tắt dần tới hạn, không vọt lố dòng FC.",
    ),
    "cascade.v_sc_ref_frac": (
        0.80, 0.92, 0.90, "-",
        "Tỉ lệ điện áp đặt SC so với v_max (bài 44 dùng 26/30=0,867); 0,90 khớp trạng thái đầu v_sc0=0,9 và chừa biên 5 V nạp / 20 V xả.",
    ),
    "cascade.k_vsc": (
        40.0, 250.0, 100.0, "W/V",
        "Độ lợi tỉ lệ vòng giữ điện áp SC bằng ắc quy; với C*v_ref≈196 J/V cho hằng số thời gian ~2,1 s, nhanh hơn vòng SOC >30 lần.",
    ),
    "cascade.omega_n_bat": (
        1.0, 5.0, 2.0, "rad/s",
        "Tần số tự nhiên bộ lọc bậc hai F2 (bài 44 Eq. 5); nhanh hơn F1 4 lần nhưng vẫn để SC gánh xung dưới ~0,5 s.",
    ),
    "cascade.zeta_bat": (
        0.7, 1.2, 1.0, "-",
        "Hệ số tắt dần bộ lọc F2; 1,0 = tắt dần tới hạn, tránh dao động điện áp SC.",
    ),
    "cascade.v_sc_guard_margin": (
        2.0, 10.0, 5.0, "V",
        "Biên bảo vệ trên v_min của SC; khi v_sc <= v_min + biên này, ắc quy bỏ qua trễ lọc để cứu SC khỏi tụt đáy.",
    ),
    # ---- P2: RuleBasedEMS (bài 13 quy đổi từ FC 200 W sang H-500 500 W + thêm SC) ----
    "rule_based.scale_fc": (
        2.0, 2.6, 2.5, "-",
        "Hệ số quy đổi công suất FC từ Aeropak 200 W (EAV-2, bài 13) sang H-500 500 W định mức (500/200 = 2,5).",
    ),
    "rule_based.p_fc_low": (
        75.0, 175.0, 125.0, "W",
        "Ngưỡng dưới cửa sổ hiệu suất FC = 50 W × 2,5 (25 % định mức, bài 13); dưới mức này FC chạy ở dòng tối thiểu i_min.",
    ),
    "rule_based.p_fc_high": (
        400.0, 484.5, 450.0, "W",
        "Ngưỡng trên FC ở hành trình bình thường = 180 W × 2,5 (90 % định mức, bài 13), tránh chạy sát trần 35 A kéo dài.",
    ),
    "rule_based.p_chg": (
        500.0, 3000.0, 2000.0, "W",
        "Hệ số nạp thermostat P_chg trong P_fc = P_req + P_chg*(soc_low - soc) (bài 13 Eq. 1); độ lệch 0,15 SOC tạo 300 W nạp.",
    ),
    "rule_based.tau_load": (
        1.0, 10.0, 3.0, "s",
        "Hằng số thời gian lọc tải trung bình cho FC; tránh chuyển vùng liên tục theo nhiễu tải cao tần.",
    ),
    "rule_based.k_vsc": (
        30.0, 200.0, 80.0, "W/V",
        "Độ lợi bù giữ điện áp SC (bổ sung vì bài 13 không có SC).",
    ),
    # ---- P3: ECMSEMS (bài 38 dùng mu=0,6; các tham số khác không công bố số trong bài) ----
    "ecms.eta_bat_dis": (
        0.88, 0.98, 0.95, "-",
        "Hiệu suất nội trung bình khi xả của ắc quy Li-ion A123 dùng tính hệ số quy đổi hydro tương đương.",
    ),
    "ecms.eta_bat_chg": (
        0.88, 0.98, 0.95, "-",
        "Hiệu suất nội trung bình khi sạc của ắc quy Li-ion A123 dùng tính hệ số quy đổi hydro tương đương.",
    ),
    "ecms.sigma_load": (
        15.0, 60.0, 25.0, "W",
        "Ngưỡng độ lệch chuẩn công suất tải nhận diện chế độ không bay bằng (bài 38 Eq. 21–22, ước lượng ~20 W từ Hình 7).",
    ),
    "ecms.tau_load": (
        1.0, 8.0, 3.0, "s",
        "Hằng số thời gian lọc tải cho bài toán ECMS ở chế độ không bay bằng để giảm ứng suất chuyển tải FC.",
    ),
    "ecms.tau_b": (
        0.1, 1.5, 0.4, "s",
        "Hằng số thời gian lọc nhẹ phần bù ắc quy để SC gánh xung dưới ~0,4 s khi v_sc còn cao.",
    ),
    "ecms.k_vsc": (
        40.0, 250.0, 100.0, "W/V",
        "Độ lợi giữ điện áp SC quanh v_sc_ref ở chế độ bình thường.",
    ),
    "ecms.v_sc_guard_margin": (
        2.0, 10.0, 5.0, "V",
        "Biên bảo vệ trên v_min của SC; khi v_sc <= v_min + biên này, ắc quy bù tức thời không qua lọc tau_b.",
    ),
}


class _BoLocBacHai:
    """Bộ lọc thông thấp bậc hai chuẩn 1 / ((s/omega_n)^2 + 2*zeta*(s/omega_n) + 1)
    (bài 44, Thounthong et al. 2009, Eq. 5–6).

    Dùng RK4 với bước con thích nghi theo `omega_n * dt` để ổn định số với mọi bước thời gian `dt`.
    """

    def __init__(self, omega_n: float, zeta: float = 1.0):
        if omega_n <= 0.0:
            raise ValueError("omega_n phải dương")
        if zeta <= 0.0:
            raise ValueError("zeta phải dương")
        self.omega_n = float(omega_n)
        self.zeta = float(zeta)
        self.y = None
        self.v = 0.0

    def reset(self, y0: float):
        """Khởi tạo không nhảy bước tại giá trị ban đầu y0."""
        self.y = float(y0)
        self.v = 0.0

    def step(self, u: float, dt: float, lo: float = None, hi: float = None) -> float:
        u = float(u)
        if self.y is None:
            self.reset(u)
            return self.y
        if dt <= 0.0:
            return self.y
        wn = self.omega_n
        wn2 = wn * wn
        two_z_wn = 2.0 * self.zeta * wn
        n_sub = max(1, int(np.ceil(wn * dt / 0.1)))
        h = dt / n_sub
        y, v = self.y, self.v
        for _ in range(n_sub):
            # dy/dt = v ; dv/dt = wn^2 * (u - y) - 2*zeta*wn*v
            k1_y = v
            k1_v = wn2 * (u - y) - two_z_wn * v

            y2 = y + 0.5 * h * k1_y
            v2 = v + 0.5 * h * k1_v
            k2_y = v2
            k2_v = wn2 * (u - y2) - two_z_wn * v2

            y3 = y + 0.5 * h * k2_y
            v3 = v + 0.5 * h * k2_v
            k3_y = v3
            k3_v = wn2 * (u - y3) - two_z_wn * v3

            y4 = y + h * k3_y
            v4 = v + h * k3_v
            k4_y = v4
            k4_v = wn2 * (u - y4) - two_z_wn * v4

            y += (h / 6.0) * (k1_y + 2.0 * k2_y + 2.0 * k3_y + k4_y)
            v += (h / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)

        # Chống bão hòa trạng thái bộ lọc nếu có cận [lo, hi]
        if lo is not None and y < lo:
            y = float(lo)
            if v < 0.0:
                v = 0.0
        if hi is not None and y > hi:
            y = float(hi)
            if v > 0.0:
                v = 0.0
        self.y, self.v = y, v
        return y


def _gioi_han_ac_quy_an_toan(pt: Powertrain):
    """Lấy cận công suất ắc quy (pb_lo, pb_hi) tuân thủ tuyệt đối cửa sổ SOC [soc_min, soc_max]."""
    pb_lo, pb_hi = pt.bat_power_limits()
    soc = pt.bat.soc
    if soc >= pt.prm.soc_max:
        pb_lo = max(pb_lo, 0.0)
    if soc <= pt.prm.soc_min:
        pb_hi = min(pb_hi, 0.0)
    return float(pb_lo), float(pb_hi)


def _quy_doi_bus_sang_ac_quy(p_bus: float, eta: float) -> float:
    """Quy đổi công suất cần thiết phía bus (W) sang công suất đầu cực ắc quy (W, >0 xả, <0 sạc)."""
    return p_bus / eta if p_bus >= 0.0 else p_bus * eta


def _gioi_han_toc_do_dong_fc(i_target: float, i_prev: float, pt: Powertrain, dt: float) -> float:
    """Chặn dòng yêu cầu FC trong [i_min, i_max] và giới hạn tốc độ |di/dt| <= didt_max * n_par."""
    fc = pt.fc
    i_target = float(np.clip(i_target, fc.i_min, fc.i_max))
    dmax = fc.prm.didt_max * fc.prm.n_par * max(float(dt), 0.0)
    i_new = i_prev + float(np.clip(i_target - i_prev, -dmax, dmax))
    return float(np.clip(i_new, fc.i_min, fc.i_max))


# =================================================================================================
# Phương án P1 — Bài 44 (Thounthong, Raël, Davat 2009): Ba vòng lồng nhau
# =================================================================================================
class CascadeEMS:
    """Phương án P1: Bộ EMS 3 vòng lồng nhau theo Thounthong, Raël & Davat (2009) [bài 44].

    Cấu trúc tách tầng theo băng thông (từ nhanh đến chậm):
      1. Vòng điện áp bus (nhanh nhất): do bộ biến đổi SC thực hiện trực tiếp trong `Powertrain.step`,
         kèm hàm giảm dòng tuyến tính gần biên điện áp SC (bài 44 Eq. 4, `Supercap.current_limits`).
      2. Vòng điện áp SC (trung gian — ắc quy): vòng P trên sai số `(v_sc_ref - v_sc)` cộng phần
         bù tải vượt công suất thực của FC, đưa qua bộ lọc bậc hai F2 (bài 44 Eq. 5) và chặn theo
         giới hạn ắc quy & cửa sổ SOC `[soc_min, soc_max]`.
      3. Vòng nạp ắc quy (chậm nhất — FC): dùng SOC của mô hình Li-ion thay cho điện áp ắc quy
         chì-axit của bài 44 (theo docs/PHUONG_AN_EMS.md mục 4); vòng P trên `(soc_ref - soc)`
         chặn `[i_min, i_max]`, đưa qua bộ lọc bậc hai F1 (bài 44 Eq. 6) và giới hạn tốc độ
         `didt_max` lấy từ `pt.fc.prm`.

    Mọi hệ số điều khiển và tham số lọc không được công bố trong bài 44 nên đều là SIÊU THAM SỐ:
      - `soc_ref`: SIÊU THAM SỐ [0,60; 0,88], mặc định 0,85 (nhỏ hơn `soc_max=0,90`).
      - `k_soc_i`: SIÊU THAM SỐ [200; 1200] A, mặc định 700 A (vòng SOC chậm, tau ~ 70 s).
      - `omega_n_fc`: SIÊU THAM SỐ [0,2; 1,5] rad/s, mặc định 0,5 rad/s (F1 chậm hơn F2 4 lần).
      - `zeta_fc`: SIÊU THAM SỐ [0,7; 1,2], mặc định 1,0.
      - `v_sc_ref_frac`: SIÊU THAM SỐ [0,80; 0,92], mặc định 0,90 (bài 44 dùng 26/30 ≈ 0,867).
      - `k_vsc`: SIÊU THAM SỐ [40; 250] W/V, mặc định 100 W/V (vòng SC nhanh hơn vòng SOC > 30 lần).
      - `omega_n_bat`: SIÊU THAM SỐ [1,0; 5,0] rad/s, mặc định 2,0 rad/s (bộ lọc F2).
      - `zeta_bat`: SIÊU THAM SỐ [0,7; 1,2], mặc định 1,0.
      - `v_sc_guard_margin`: SIÊU THAM SỐ [2,0; 10,0] V, mặc định 5,0 V (bảo vệ gần đáy `v_min`).
    """

    def __init__(
        self,
        pt: Powertrain,
        soc_ref: float = 0.85,
        k_soc_i: float = 700.0,
        omega_n_fc: float = 0.5,
        zeta_fc: float = 1.0,
        v_sc_ref_frac: float = 0.90,
        k_vsc: float = 100.0,
        omega_n_bat: float = 2.0,
        zeta_bat: float = 1.0,
        v_sc_guard_margin: float = 5.0,
    ):
        self.pt = pt
        # Đảm bảo soc_ref nằm trong cửa sổ [soc_min, soc_max] của powertrain
        self.soc_ref = float(np.clip(soc_ref, pt.prm.soc_min + 0.02, pt.prm.soc_max - 0.02))
        self.k_soc_i = float(k_soc_i)
        self.omega_n_fc = float(omega_n_fc)
        self.zeta_fc = float(zeta_fc)
        self.v_sc_ref_frac = float(v_sc_ref_frac)
        self.k_vsc = float(k_vsc)
        self.omega_n_bat = float(omega_n_bat)
        self.zeta_bat = float(zeta_bat)
        self.v_sc_guard_margin = float(v_sc_guard_margin)

        self._f1_fc = _BoLocBacHai(self.omega_n_fc, self.zeta_fc)
        self._f2_bat = _BoLocBacHai(self.omega_n_bat, self.zeta_bat)
        self._i_fc_prev = None

    def update(self, p_load: float, dt: float):
        pt = self.pt
        fc, bat, sc = pt.fc, pt.bat, pt.sc
        e = pt.prm.eta_conv
        soc = bat.soc
        pb_lo, pb_hi = _gioi_han_ac_quy_an_toan(pt)

        # ---- Vòng ngoài cùng: FC giữ SOC ắc quy (vòng P + chặn + lọc bậc hai F1 + didt_max) ----
        if self._i_fc_prev is None:
            self._i_fc_prev = float(np.clip(fc.i_cmd, fc.i_min, fc.i_max))
            self._f1_fc.reset(self._i_fc_prev)

        if soc >= pt.prm.soc_max:
            # Đã chạm trần SOC: tuyệt đối không sạc thêm ắc quy; FC không vượt quá nhu cầu tải
            i_load_cap = fc.current_for_power(max(p_load, 0.0) / e)
            i_fc_p = min(fc.i_min, i_load_cap)
        elif soc <= pt.prm.soc_min:
            # Chạm đáy SOC: ưu tiên công suất FC tối đa để bảo vệ ắc quy
            i_fc_p = fc.i_max
        else:
            i_fc_p = self.k_soc_i * (self.soc_ref - soc)
            i_fc_p = float(np.clip(i_fc_p, fc.i_min, fc.i_max))

        i_fc_filt = self._f1_fc.step(i_fc_p, dt, lo=fc.i_min, hi=fc.i_max)
        i_fc_req = _gioi_han_toc_do_dong_fc(i_fc_filt, self._i_fc_prev, pt, dt)
        self._i_fc_prev = i_fc_req

        # ---- Vòng trung gian: ắc quy giữ điện áp SC (vòng P + bù tải vượt FC + lọc bậc hai F2) ----
        p_fc_now = fc.power()
        p_excess_bus = p_load - e * p_fc_now
        p_excess_b = _quy_doi_bus_sang_ac_quy(p_excess_bus, e)

        v_sc_ref = self.v_sc_ref_frac * sc.v_max
        # Giới hạn phần bù nạp/xả SC ở mức hợp lý để tránh xung dòng SC quá lớn khi hồi phục áp
        p_sc_cap = 0.8 * sc.v_max * sc.prm.I_burst
        p_sc_p = float(np.clip(self.k_vsc * (v_sc_ref - sc.v), -p_sc_cap, p_sc_cap))
        p_b_target = float(np.clip(p_excess_b + p_sc_p, pb_lo, pb_hi))

        if self._f2_bat.y is None:
            self._f2_bat.reset(p_b_target)
        p_b_filt = self._f2_bat.step(p_b_target, dt, lo=pb_lo, hi=pb_hi)

        # Nếu điện áp SC tụt vào vùng bảo vệ gần v_min, ắc quy bù tức thời không chờ trễ lọc F2
        if sc.v <= sc.v_min + self.v_sc_guard_margin and p_b_target > p_b_filt:
            p_b_cmd = p_b_target
            self._f2_bat.reset(p_b_cmd)
        else:
            p_b_cmd = p_b_filt

        # Tuân thủ tuyệt đối cửa sổ SOC và giới hạn ắc quy
        p_b_cmd = float(np.clip(p_b_cmd, pb_lo, pb_hi))
        return i_fc_req, p_b_cmd


# =================================================================================================
# Phương án P2 — Bài 13 (Lee, Kwon, Park, Kim 2014): Luật chia vùng theo P_req và SOC
# =================================================================================================
class RuleBasedEMS:
    """Phương án P2: Bộ EMS dựa trên luật chia vùng theo công suất và SOC — Lee et al. (2014) [bài 13].

    Quy đổi từ UAV EAV-2 (18,5 kg, FC Horizon Aeropak 200 W, cửa sổ 50–180 W, SOC_L = 45 %)
    sang UAV Aerosonde lai H-500 (20,72 kg, FC 500 W định mức):
      - Hệ số quy đổi công suất: `scale_fc = 500 / 200 = 2,5` (THIẾT KẾ / SIÊU THAM SỐ [2,0; 2,6]).
      - Cửa sổ hiệu suất FC: `p_fc_low = 125 W` (50 × 2,5; SIÊU THAM SỐ [75; 175] W),
        `p_fc_high = 450 W` (180 × 2,5; SIÊU THAM SỐ [400; 484,5] W, chặn trên bởi `pt.fc.p_max`).
      - Ngưỡng SOC thấp: `soc_low = 0,45` (nguyên gốc bài 13, giữ dự trữ trên `soc_min = 0,30`).
      - Ngưỡng ngừng nạp: `soc_max = pt.prm.soc_max` (0,90 theo `config/hybrid.toml`, thay 0,95 của bài 13).

    Ba chế độ theo SOC:
      1. `soc >= soc_max`: ngừng nạp ắc quy tuyệt đối (`p_b_cmd >= 0`), FC không vượt tải yêu cầu.
      2. `soc < soc_low`: luật thermostat có ràng buộc (bài 13 Eq. 1 với P_pv = 0):
         `P_fc = P_req + P_chg * (soc_low - soc)`, cho phép FC tăng tới toàn công suất định mức `p_max`
         để vừa cấp tải vừa phục hồi SOC ắc quy.
      3. `soc_low <= soc < soc_max`: dưới `p_fc_low` FC chạy ở `i_min`; trong `[p_fc_low, p_fc_high]`
         FC bám tải trung bình; trên `p_fc_high` FC giữ ở `p_fc_high` và ắc quy bù ngay phần thiếu.

    Bổ sung thiết kế so với bài 13 (vì bài 13 không có SC và không giới hạn tốc độ tăng dòng FC):
      - Giới hạn tốc độ tăng dòng FC theo `didt_max` từ `pt.fc.prm`.
      - Ắc quy bù tức thời phần tải thiếu `p_load - eta * p_fc` cộng vòng P giữ điện áp SC (`k_vsc`),
        đảm bảo SC không bị cạn và luôn sẵn sàng gánh quá độ.
    """

    def __init__(
        self,
        pt: Powertrain,
        soc_low: float = 0.45,
        p_fc_low: float = 125.0,
        p_fc_high: float = 450.0,
        p_chg: float = 2000.0,
        tau_load: float = 3.0,
        v_sc_ref_frac: float = 0.90,
        k_vsc: float = 80.0,
    ):
        self.pt = pt
        # Giữ soc_low hợp lệ bên trong cửa sổ SOC của powertrain
        self.soc_low = float(np.clip(soc_low, pt.prm.soc_min + 0.02, pt.prm.soc_max - 0.05))
        p_max_fc = pt.fc.p_max
        p_min_fc = pt.fc.power(pt.fc.i_min)
        self.p_fc_low = float(np.clip(p_fc_low, p_min_fc, p_max_fc))
        self.p_fc_high = float(np.clip(p_fc_high, self.p_fc_low, p_max_fc))
        self.p_chg = float(p_chg)          # SIÊU THAM SỐ [500, 3000] W
        self.tau_load = float(tau_load)    # SIÊU THAM SỐ [1.0, 10.0] s
        self.v_sc_ref_frac = float(v_sc_ref_frac)  # SIÊU THAM SỐ [0.80, 0.92]
        self.k_vsc = float(k_vsc)          # SIÊU THAM SỐ [30, 200] W/V

        self._p_load_avg = None
        self._i_fc_prev = None
        self.vung_hien_tai = "binh_thuong"

    def update(self, p_load: float, dt: float):
        pt = self.pt
        fc, bat, sc = pt.fc, pt.bat, pt.sc
        e = pt.prm.eta_conv
        soc = bat.soc
        pb_lo, pb_hi = _gioi_han_ac_quy_an_toan(pt)

        if self._p_load_avg is None:
            self._p_load_avg = float(p_load)
        else:
            alpha = min(max(dt / self.tau_load, 0.0), 1.0)
            self._p_load_avg += alpha * (p_load - self._p_load_avg)

        if self._i_fc_prev is None:
            self._i_fc_prev = float(np.clip(fc.i_cmd, fc.i_min, fc.i_max))

        p_req = max(self._p_load_avg, 0.0) / e
        p_min_fc = fc.power(fc.i_min)
        p_max_fc = fc.p_max

        # ---- Luật chia vùng theo cửa sổ SOC và công suất yêu cầu (bài 13) ----
        if soc >= pt.prm.soc_max:
            # Ngừng nạp ắc quy: FC không vượt tải yêu cầu (và về tối thiểu khi tải nhẹ)
            self.vung_hien_tai = "soc_cao_ngung_nap"
            if p_req < self.p_fc_low:
                p_fc_ref = p_min_fc
            else:
                p_fc_ref = min(p_req, self.p_fc_high)
        elif soc < self.soc_low:
            # SOC thấp: luật thermostat có ràng buộc P_fc = P_req + P_chg * (soc_low - soc)
            self.vung_hien_tai = "soc_thap_nap_ac_quy" if soc > pt.prm.soc_min else "khan_cap_soc_min"
            p_fc_thermostat = p_req + self.p_chg * (self.soc_low - soc)
            # Ở vùng SOC thấp cho phép dùng toàn bộ dải tới p_max_fc để cứu SOC
            p_fc_ref = float(np.clip(p_fc_thermostat, self.p_fc_low, p_max_fc))
        else:
            # SOC bình thường: chia 3 khoảng công suất yêu cầu
            if p_req < self.p_fc_low:
                self.vung_hien_tai = "binh_thuong_tai_thap"
                p_fc_ref = p_min_fc
            elif p_req <= self.p_fc_high:
                self.vung_hien_tai = "binh_thuong_hieu_suat"
                p_fc_ref = p_req
            else:
                self.vung_hien_tai = "binh_thuong_tai_cao"
                p_fc_ref = self.p_fc_high

        i_fc_target = fc.current_for_power(p_fc_ref)
        i_fc_req = _gioi_han_toc_do_dong_fc(i_fc_target, self._i_fc_prev, pt, dt)
        self._i_fc_prev = i_fc_req

        # ---- Ắc quy bù ngay phần thiếu so với FC thực tế + giữ điện áp SC ----
        p_fc_now = fc.power()
        p_def_bus = p_load - e * p_fc_now
        p_b_def = _quy_doi_bus_sang_ac_quy(p_def_bus, e)

        v_sc_ref = self.v_sc_ref_frac * sc.v_max
        p_sc_cap = 0.8 * sc.v_max * sc.prm.I_burst
        p_b_sc = float(np.clip(self.k_vsc * (v_sc_ref - sc.v), -p_sc_cap, p_sc_cap))

        p_b_cmd = p_b_def + p_b_sc
        if soc >= pt.prm.soc_max:
            # Ngừng nạp ắc quy tuyệt đối (bài 13)
            p_b_cmd = max(p_b_cmd, 0.0)
        p_b_cmd = float(np.clip(p_b_cmd, pb_lo, pb_hi))
        return i_fc_req, p_b_cmd


# =================================================================================================
# Phương án P3 — Bài 38 (Guo et al. 2025): ECMS đa chế độ có ràng buộc ΔP_fc
# =================================================================================================
class ECMSEMS:
    """Phương án P3: Bộ EMS cực tiểu hóa tiêu thụ hydro tương đương (ECMS) — Guo et al. (2025) [bài 38].

    Hàm mục tiêu tại mỗi bước (bài 38 Eq. 23–31):
        min  C_fc(I_fc) + k(SOC) * C_bat(P_bat)
    trong đó:
      - `C_fc(I_fc) = n_cell * M_H2 * I_fc / (2 * F)` [kg H2 / s] theo Faraday (khớp `sim/fuel_cell.py`;
        lưu ý `docs/tom_tat/38.md` ghi Eq. 25 bài 38 thiếu thừa số 1/2 do dùng 2 stack song song).
      - Hệ số phạt SOC đúng bài 38:
            `k(SOC) = 1 - mu * (SOC - soc_mid) / half_span`
        với `mu = 0,6` (trích nguyên từ bài 38 Mục V-B), `soc_mid = (soc_min + soc_max) / 2`,
        `half_span = (soc_max - soc_min) / 2`.
      - Tiêu thụ hydro tương đương của ắc quy `C_bat(P_bat)` tính theo nhiệt trị thấp `LHV_H2 = 120 MJ/kg`,
        hiệu suất chuyển đổi FC trung bình `eta_fc_avg` (mặc định tính từ điểm định mức của `pt.fc`),
        hiệu suất DC/DC `eta_conv` và hiệu suất nội ắc quy `eta_bat_dis`, `eta_bat_chg`
        (SIÊU THAM SỐ [0,88; 0,98], mặc định 0,95).
      - Ràng buộc (bài 38 Eq. 24): dòng FC trong `[i_min, i_max]`, ràng buộc tốc độ thay đổi `ΔP_fc`
        quy đổi trực tiếp từ `didt_max` của `pt.fc.prm`, cận công suất ắc quy `[pb_lo, pb_hi]`, và
        cửa sổ SOC `[soc_min, soc_max]`.
      - Nhận diện đa chế độ (bài 38 Eq. 21–22): độ lệch chuẩn 10 mẫu công suất tải (chu kỳ lấy mẫu 1 s)
        vượt `sigma_load` (SIÊU THAM SỐ [15; 60] W, mặc định 25 W) thì giữ trạng thái không bay bằng
        trong `t_hold = 10 s` (bài 38), giải ECMS trên tải đã làm mượt (`tau_load`) kèm luật biên SOC
        nhằm giảm ứng suất FC.
      - Bổ sung cho cấu hình ba nguồn có SC: ắc quy bám cân bằng tải tức thời (lọc nhẹ `tau_b`)
        cộng vòng giữ điện áp SC `k_vsc * (v_sc_ref - v_sc)`; nếu `v_sc <= v_min + v_sc_guard_margin`
        (SC gần đáy), ắc quy bỏ qua bộ lọc và bù ngay tức thì để tránh cắt ga do SC cạn.
    """

    def __init__(
        self,
        pt: Powertrain,
        mu: float = 0.6,
        eta_fc_avg: float = None,
        eta_bat_dis: float = 0.95,
        eta_bat_chg: float = 0.95,
        sigma_load: float = 25.0,
        t_hold: float = 10.0,
        n_win: int = 10,
        dt_sample: float = 1.0,
        tau_load: float = 3.0,
        tau_b: float = 0.4,
        v_sc_ref_frac: float = 0.90,
        k_vsc: float = 100.0,
        v_sc_guard_margin: float = 5.0,
        n_grid: int = 121,
    ):
        self.pt = pt
        self.mu = float(mu)                        # Đúng bài 38 (Mục V-B): mu = 0.6
        self.eta_bat_dis = float(eta_bat_dis)      # SIÊU THAM SỐ [0.88, 0.98]
        self.eta_bat_chg = float(eta_bat_chg)      # SIÊU THAM SỐ [0.88, 0.98]
        self.sigma_load = float(sigma_load)        # SIÊU THAM SỐ [15, 60] W
        self.t_hold = float(t_hold)                # Bài 38: giữ 10 s
        self.n_win = int(n_win)                    # Bài 38: cửa sổ 10 mẫu
        self.dt_sample = float(dt_sample)          # Bài 38: lấy mẫu chế độ mỗi 1 s
        self.tau_load = float(tau_load)            # SIÊU THAM SỐ [1.0, 8.0] s
        self.tau_b = float(tau_b)                  # SIÊU THAM SỐ [0.1, 1.5] s
        self.v_sc_ref_frac = float(v_sc_ref_frac)  # SIÊU THAM SỐ [0.80, 0.92]
        self.k_vsc = float(k_vsc)                  # SIÊU THAM SỐ [40, 250] W/V
        self.v_sc_guard_margin = float(v_sc_guard_margin)  # SIÊU THAM SỐ [2, 10] V

        # Dựng sẵn lưới dòng FC và lưu lượng hydro để giải ECMS cực nhanh ở mỗi bước 0,01 s
        fc = pt.fc
        self._coeff_h2 = fc.prm.n_cell * M_H2 / (2.0 * FARADAY)   # kg H2 / (s * A)
        self._i_grid = np.linspace(fc.i_min, fc.i_max, int(n_grid))
        self._p_fc_grid = np.array([fc.power(i) for i in self._i_grid], dtype=float)
        self._c_fc_grid = self._coeff_h2 * self._i_grid

        # Hiệu suất chuyển đổi trung bình của stack FC tại điểm định mức nếu không chỉ định
        if eta_fc_avg is None:
            p_rated = fc.power(fc.i_max)
            p_chem_rated = self._coeff_h2 * fc.i_max * LHV_H2
            self.eta_fc_avg = float(p_rated / max(p_chem_rated, 1e-9))
        else:
            self.eta_fc_avg = float(eta_fc_avg)

        # Hệ số quy đổi công suất ắc quy sang hydro tương đương [kg H2 / J]
        e_dc = pt.prm.eta_conv
        self._e_dis = 1.0 / (self.eta_bat_dis * self.eta_bat_chg * (e_dc ** 2) * self.eta_fc_avg * LHV_H2)
        self._e_chg = (self.eta_bat_chg * self.eta_bat_dis) / (self.eta_fc_avg * LHV_H2)

        # Trạng thái nội bộ cho nhận diện chế độ, lọc và giới hạn tốc độ dòng FC
        self._i_fc_prev = None
        self._p_load_filt = None
        self._p_b_filt = None
        self._win = deque(maxlen=self.n_win)
        self._t_acc_sample = 0.0
        self._hold_rem = 0.0
        self.che_do = "bay_bang"

    def he_so_phat_soc(self, soc: float = None) -> float:
        """Tính hệ số phạt k(SOC) = 1 - mu * (SOC - soc_mid) / half_span (bài 38, mu = 0,6)."""
        if soc is None:
            soc = self.pt.bat.soc
        soc_min = self.pt.prm.soc_min
        soc_max = self.pt.prm.soc_max
        soc_mid = 0.5 * (soc_min + soc_max)
        half_span = max(0.5 * (soc_max - soc_min), 1e-6)
        z = (soc - soc_mid) / half_span
        return float(max(1.0 - self.mu * z, 0.05))

    def _cap_nhat_che_do(self, p_load: float, dt: float):
        """Nhận diện bay bằng / không bay bằng theo độ lệch chuẩn công suất tải (bài 38 Eq. 21–22)."""
        self._t_acc_sample += dt
        if not self._win or self._t_acc_sample >= self.dt_sample - 1e-12:
            self._win.append(float(p_load))
            self._t_acc_sample = 0.0
            if len(self._win) >= 3 and float(np.std(self._win)) > self.sigma_load:
                self._hold_rem = self.t_hold
        if self._hold_rem > 0.0:
            self._hold_rem = max(0.0, self._hold_rem - dt)
            self.che_do = "khong_bay_bang"
        else:
            self.che_do = "bay_bang"

    def _giai_ecms(self, p_load_opt: float, soc: float, pb_lo: float, pb_hi: float) -> float:
        """Tìm dòng FC tối ưu I_fc* cực tiểu hóa C_fc(I_fc) + k(SOC) * C_bat(P_bat)."""
        e = self.pt.prm.eta_conv
        k_soc = self.he_so_phat_soc(soc)

        # Thêm điểm I_zero tại đó P_bat = 0 (điểm gãy của hàm chi phí lồi theo chiều dòng ắc quy)
        i_zero = self.pt.fc.current_for_power(max(p_load_opt, 0.0) / e)
        p_zero = self.pt.fc.power(i_zero)
        c_zero = self._coeff_h2 * i_zero

        i_cand = np.append(self._i_grid, i_zero)
        p_fc_cand = np.append(self._p_fc_grid, p_zero)
        c_fc_cand = np.append(self._c_fc_grid, c_zero)

        p_bat_bus = p_load_opt - e * p_fc_cand
        p_bat = np.where(p_bat_bus >= 0.0, p_bat_bus / e, p_bat_bus * e)

        # Kiểm tra ràng buộc công suất ắc quy & cửa sổ SOC
        hop_le = (p_bat >= pb_lo - 1e-6) & (p_bat <= pb_hi + 1e-6)
        if soc >= self.pt.prm.soc_max:
            hop_le &= p_bat >= -1e-6
        elif soc <= self.pt.prm.soc_min:
            hop_le &= p_bat <= 1e-6

        if not np.any(hop_le):
            # Thiếu công suất thì chạy tối đa; thừa công suất (ắc quy không nhận thêm được) hoặc ắc quy đầy thì chạy tối thiểu
            if soc >= self.pt.prm.soc_max or np.all(p_bat < pb_lo):
                return float(self.pt.fc.i_min)
            return float(self.pt.fc.i_max)

        c_bat = np.where(p_bat >= 0.0, p_bat * self._e_dis, p_bat * self._e_chg)
        j_val = np.where(hop_le, c_fc_cand + k_soc * c_bat, np.inf)
        return float(i_cand[int(np.argmin(j_val))])

    def update(self, p_load: float, dt: float):
        pt = self.pt
        fc, bat, sc = pt.fc, pt.bat, pt.sc
        e = pt.prm.eta_conv
        soc = bat.soc
        pb_lo, pb_hi = _gioi_han_ac_quy_an_toan(pt)

        if self._i_fc_prev is None:
            self._i_fc_prev = float(np.clip(fc.i_cmd, fc.i_min, fc.i_max))
        if self._p_load_filt is None:
            self._p_load_filt = float(p_load)
        else:
            alpha_l = min(max(dt / self.tau_load, 0.0), 1.0)
            self._p_load_filt += alpha_l * (p_load - self._p_load_filt)

        self._cap_nhat_che_do(p_load, dt)

        # ---- Tầng tối ưu ECMS / đa chế độ chọn dòng FC mục tiêu ----
        if soc >= pt.prm.soc_max:
            i_fc_star = fc.i_min
        elif soc <= pt.prm.soc_min:
            i_fc_star = fc.i_max
        else:
            p_opt = p_load if self.che_do == "bay_bang" else self._p_load_filt
            i_fc_star = self._giai_ecms(p_opt, soc, pb_lo, pb_hi)

        # Ràng buộc tốc độ thay đổi ΔP_fc tương đương từ didt_max của stack H-500 (bài 38 Eq. 24)
        i_fc_req = _gioi_han_toc_do_dong_fc(i_fc_star, self._i_fc_prev, pt, dt)
        self._i_fc_prev = i_fc_req

        # ---- Cân bằng tải tức thời bằng ắc quy + bảo vệ điện áp SC ----
        p_fc_now = fc.power()
        p_def_bus = p_load - e * p_fc_now
        p_b_bal = _quy_doi_bus_sang_ac_quy(p_def_bus, e)

        v_sc_ref = self.v_sc_ref_frac * sc.v_max
        p_sc_cap = 0.8 * sc.v_max * sc.prm.I_burst
        p_b_sc = float(np.clip(self.k_vsc * (v_sc_ref - sc.v), -p_sc_cap, p_sc_cap))
        p_b_inst = float(np.clip(p_b_bal + p_b_sc, pb_lo, pb_hi))

        if self._p_b_filt is None:
            self._p_b_filt = p_b_inst
        else:
            alpha_b = min(max(dt / self.tau_b, 0.0), 1.0)
            self._p_b_filt += alpha_b * (p_b_inst - self._p_b_filt)

        # Bảo vệ SC: nếu v_sc gần đáy (v_min + biên), ắc quy bỏ qua lọc và bù ngay lập tức
        if sc.v <= sc.v_min + self.v_sc_guard_margin:
            p_b_cmd = p_b_inst
            self._p_b_filt = p_b_cmd
        else:
            p_b_cmd = self._p_b_filt

        if soc >= pt.prm.soc_max:
            p_b_cmd = max(p_b_cmd, 0.0)
        p_b_cmd = float(np.clip(p_b_cmd, pb_lo, pb_hi))
        return i_fc_req, p_b_cmd


# =================================================================================================
# Bảng đăng ký & tiện ích chạy vòng kín (giữ nguyên mặc định sim/kich_ban.py không thay đổi)
# =================================================================================================
BO_EMS = {
    "frequency_split": FrequencySplitEMS,
    "cascade": CascadeEMS,
    "rule_based": RuleBasedEMS,
    "ecms": ECMSEMS,
    "P1": CascadeEMS,
    "P2": RuleBasedEMS,
    "P3": ECMSEMS,
}


def tao_ems(ten_hoac_lop, pt: Powertrain, **kwargs):
    """Khởi tạo bộ EMS theo tên ('cascade'/'P1', 'rule_based'/'P2', 'ecms'/'P3', 'frequency_split')
    hoặc truyền thẳng lớp / hàm tạo `factory(pt, **kwargs)`."""
    if isinstance(ten_hoac_lop, str):
        if ten_hoac_lop not in BO_EMS:
            raise KeyError(f"Không có bộ EMS '{ten_hoac_lop}'; hợp lệ: {sorted(BO_EMS)}")
        cls = BO_EMS[ten_hoac_lop]
        return cls(pt, **kwargs)
    return ten_hoac_lop(pt, **kwargs)


def chay_voi_ems(
    m,
    ems_cls=FrequencySplitEMS,
    lenh=None,
    Tend: float = 200.0,
    Va0: float = 25.0,
    h0: float = 100.0,
    gio=None,
    wn_th: float = 9.0,
    soc0: float = None,
    v_sc0: float = 0.9,
    ems_kwargs=None,
):
    """Chạy nhiệm vụ vòng kín với bộ EMS tùy chọn, trả về `(L, info)` cùng định dạng `sim.kich_ban.chay`.

    Dùng được trực tiếp với `sim.kich_ban.chi_tieu(L, info)` và `sim.kiem_gioi_han.kiem_tra(L)`.
    Mặc định `wn_th = 9.0` rad/s theo bản mốc chính trong docs/THI_NGHIEM.md và scripts/run_check.py.
    """
    from .autopilot import Autopilot
    from .kich_ban import KEYS, lenh_doc

    if lenh is None:
        lenh = lenh_doc
    ems_kwargs = dict(ems_kwargs or {})

    t0 = m.reset(Va=Va0, h=h0, soc0=soc0, v_sc0=v_sc0)
    P = m.P
    ap = Autopilot(
        P,
        t0,
        dict(phi_max=np.radians(P["phi_max_deg"]), theta_max=np.radians(P["theta_max_deg"])),
        wn_th=wn_th,
    )
    ems = tao_ems(ems_cls, m.pt, **ems_kwargs)
    dt = m.dt
    nb = m.H["battery"]
    N = int(round(Tend / dt))
    L = {k: np.full(N, np.nan) for k in KEYS}
    t_hong = None
    k_last = 0
    for k in range(N):
        k_last = k
        t = k * dt
        c = lenh(t)
        u_cmd, _ = ap(m.x, m.aux, c, dt)
        i_fc_req, p_b_cmd = ems.update(m.p_load_now(), dt)
        w, g = gio(t) if gio is not None else (np.zeros(3), np.zeros(3))
        try:
            o = m.step(u_cmd, i_fc_req, p_b_cmd, w, g)
        except RuntimeError:
            t_hong = t
            break
        x = o["x"]
        row = dict(
            t=t,
            h=-x[2],
            h_c=c["h"],
            Va=o["Va"],
            Va_c=c["Va"],
            chi=x[8],
            phi=x[6],
            theta=x[7],
            q=x[10],
            de=o["delta"][0],
            da=o["delta"][1],
            de_cmd=u_cmd[0],
            dt_cmd=u_cmd[3],
            dt_app=o["delta"][3],
            P_mot=o["P_motor"],
            P_fc=o["p_fc"],
            P_b=o["p_b"],
            P_sc=o["p_sc"],
            i_fc=o["i_fc"],
            soc=o["soc"],
            v_sc=o["v_sc"],
            sat_e=o["sat_pos"][0],
            sat_a=o["sat_pos"][1],
            rate_e=o["sat_rate"][0],
            rate_a=o["sat_rate"][1],
            rate_t=o["sat_rate_throttle"],
            alpha=o["alpha"],
            short=o["short"],
            pwr_lim=o["power_limited"],
            i_m=m.aux["i_m"],
            Omega=m.aux["Omega"],
            i_b=o["i_b"],
            i_b_cell=o["i_b"] / nb["n_p"],
            v_b_cell=m.bat.voltage(o["i_b"]) / nb["n_s"],
            i_sc=o["i_sc"],
            v_fc=m.fc.v_stack(m.fc.i),
            m_h2=o["m_h2"],
            dong_lim=o.get("current_limited", False),
        )
        for kk, v in row.items():
            L[kk][k] = v
    n = k_last if t_hong is not None else N
    L = {kk: v[:n] for kk, v in L.items()}
    return L, dict(t_hong=t_hong, m_h2_g=m.fc.m_h2 * 1e3, C=m.constraints(), P=P, ems=ems)
