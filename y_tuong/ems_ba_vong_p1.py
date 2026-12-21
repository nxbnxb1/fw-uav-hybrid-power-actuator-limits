"""Ý tưởng (EMS): phương án mốc đề xuất P1 — ba vòng lồng nhau theo bài 44 (Thounthong, Raël, Davat 2009).

Cấu trúc phân tầng theo tốc độ đáp ứng (SC nhanh > ắc quy trung gian > FC chậm), đúng cấu hình ba nguồn
chủ động hoàn toàn của mô hình (sim/powertrain.py, docs/PHUONG_AN_EMS.md mục 2 — P1):
  1. Vòng 1 (nhanh nhất) — Siêu tụ (SC) giữ điện áp bus DC:
     Trong mô hình nguồn lai (Powertrain.step), bus được ổn áp lý tưởng ở V_bus = 44,4 V, nên SC tự động
     nhận phần công suất còn lại (p_sc_bus = p_load − η·p_fc − p_b_bus) với hàm giảm dòng tuyến tính gần
     hai đầu cửa sổ điện áp [V_max/2, V_max] theo bài 44 Eq. 4 (Supercap.current_limits).
  2. Vòng 2 (trung gian) — Vòng điện áp SC → lệnh công suất ắc quy p_b_cmd:
     Bộ P trên sai lệch điện áp SC (v_sc_ref − v_sc) cộng phần bù tải vượt công suất FC (quy đổi qua
     hiệu suất DC/DC η), chặn trong giới hạn công suất ắc quy [p_b,min, p_b,max] và lọc qua bộ lọc bậc hai
     F2(s) = 1 / ((s/ω_b)² + 2·ζ_b·(s/ω_b) + 1) (bài 44 Eq. 5).
  3. Vòng 3 (chậm nhất) — Vòng SOC ắc quy → lệnh dòng pin nhiên liệu i_fc_req:
     Thay điện áp ắc quy chì trong bài 44 bằng SOC của mô hình Li-ion (như đề xuất ở docs/PHUONG_AN_EMS.md
     mục 4): bộ P kiểu nạp dòng hằng – áp hằng (CCCV) trên (soc_ref − soc), chặn trong [i_min, i_max] của
     stack H-500 và lọc qua bộ lọc bậc hai F1(s) = 1 / ((s/ω_fc)² + 2·ζ_fc·(s/ω_fc) + 1) (bài 44 Eq. 6).

Bài 44 không công bố hệ số điều khiển hay tham số bộ lọc (docs/tom_tat/44.md), nên mọi hệ số P và hằng số
thời gian / tắt dần của F1, F2 đều được ghi rõ là SIÊU THAM SỐ chọn theo nguyên tắc tách băng thông và
ổn định vòng kín. Cửa sổ SOC, giới hạn dòng ắc quy/FC/SC và didt_max lấy từ config/hybrid.toml qua Powertrain.
"""
import numpy as np

from ._chung import chay_voi

# =================================================================================================
# SIÊU THAM SỐ của EMSBaVongP1 (bài 44 không công bố hệ số P hay tham số bộ lọc F1, F2).
# Mọi giá trị được chọn theo nguyên tắc tách băng thông (SC tức thời >> ắc quy τ_b >> FC τ_fc),
# ổn định pha vòng kín và bảo vệ giới hạn vật lý của các nguồn trong config/hybrid.toml.
# =================================================================================================

# Tỉ lệ điện áp đặt SC so với V_max (50 V): SIÊU THAM SỐ [0,80; 0,92].
# Lý do: bài 44 Mục 3.1 dùng 26/30 V ≈ 0,87·V_max (gần đầu trên để tối đa năng lượng xả nhưng chừa biên
# hấp thụ nạp). Chọn 0,90 (45 V) trùng với v_sc0 = 0,90 trong HybridUAV.reset (không giật tại t = 0),
# giữ 3,05 kJ dự trữ xả tới 25 V và chừa 5 V (= 5·dv_derate) dưới V_max cho hấp thụ quá độ.
V_SC_REF_FRAC = 0.90

# Hằng số thời gian lọc bậc hai F2 của vòng ắc quy τ_b = 1/ω_b [s]: SIÊU THAM SỐ [0,3; 1,5] s.
# Lý do: SC gánh dao động gió tần cao (< 1 s), còn ắc quy theo kịp tải leo/tăng tốc để SC không cạn
# (năng lượng SC phải chịu khi gặp bậc tải ΔP là 2·ζ_b·τ_b·ΔP; với τ_b = 0,5 s, ζ_b = 1, bậc 800 W
# chỉ lấy ~800 J < 3,05 kJ nên v_sc giữ > 40 V), đồng thời nhanh hơn 10× vòng FC (τ_fc = 5,0 s).
TAU_B = 0.5

# Hệ số tắt dần bộ lọc bậc hai F2 [-]: SIÊU THAM SỐ [0,707; 1,2].
# Lý do: ζ = 1,0 (tắt dần tới hạn) cho đáp ứng bậc không vọt lố (0 %), tránh vượt giới hạn công suất
# ắc quy sau khâu chặn biên độ; 0,707 là Butterworth, 1,2 là quá tắt dần êm hơn.
ZETA_B = 1.0

# Hệ số tỉ lệ P của vòng điện áp SC [W/V]: SIÊU THAM SỐ [40,0; 150,0] W/V.
# Lý do: quanh V_0 = 45 V, hàm truyền Δp_b → Δv_sc là khâu tích phân 1/(C·V_0·s) với C·V_0 ≈ 196 J/V
# (ở đáy 25 V là 109 J/V). Với ω_b = 2,0 rad/s và ζ_b = 1, chọn k_vsc = 80 W/V cho tần số cắt vòng hở
# ω_c ≈ 0,41 rad/s ≈ 0,20·ω_b (dự trữ pha ≈ 67° ở 45 V, vẫn ≈ 50° ở 25 V); khi SC sụt 5 V thì ắc quy
# nạp hồi ~400 W (≈ 10 A, ngang dòng liên tục SC bài 1). Dưới 40 W/V hồi áp chậm; trên 150 W/V giảm biên pha.
K_VSC = 80.0

# Hệ số tỉ lệ P của vòng SOC ắc quy [A]: SIÊU THAM SỐ [150,0; 500,0] A.
# Lý do: tương ứng dải tỉ lệ ΔSOC = I_FC,max / k_soc = 35 / 350 = 0,10 (khoảng [0,07; 0,23]). Kết hợp
# điểm đặt soc_ref = soc_max = 0,90 (config/hybrid.toml, bài 37), khi soc ≤ 0,80 (= soc0 lúc khởi tạo)
# FC chạy chế độ dòng hằng ở 35 A; khi soc tiến từ 0,80 lên 0,90 dòng FC giảm tuyến tính mượt về i_min
# (kiểu nạp CCCV của bài 44 Mục 2.2.3). Tần số cắt vòng SOC ≈ 0,0065 rad/s ≪ ω_fc (dự trữ pha > 85°).
K_SOC = 350.0

# Hằng số thời gian lọc bậc hai F1 của vòng FC τ_fc = 1/ω_fc [s]: SIÊU THAM SỐ [4,0; 15,0] s.
# Lý do: tốc độ biến thiên cực đại của đáp ứng bậc toàn dải ΔI = 34 A (1 → 35 A) qua F1 (ζ = 1) là
# (ω_fc / e)·ΔI ≈ 2,50 A/s với τ_fc = 5,0 s, nhỏ hơn cả cận dưới siêu tham số didt_max ∈ [3,5; 7,0] A/s
# (config/hybrid.toml, quy đổi từ 4 A/s bài 44 và bài 37) nhằm tránh thiếu khí hại xúc tác, đồng thời
# chậm hơn 10× vòng ắc quy (τ_b = 0,5 s) để tách băng thông rõ rệt.
TAU_FC = 5.0

# Hệ số tắt dần bộ lọc bậc hai F1 [-]: SIÊU THAM SỐ [0,707; 1,2].
# Lý do: ζ = 1,0 (tắt dần tới hạn) không gây vọt lố vượt [i_min, i_max] của stack H-500.
ZETA_FC = 1.0

TEN = "EMS: ba vòng lồng nhau P1 (bài 44, Thounthong 2009)"
MO_TA = ("Thay EMS tạm chia theo tần số bằng cấu trúc ba vòng lồng nhau P1 (bài 44): SC giữ bus "
         "(Powertrain.step); vòng điện áp SC (P + bù phần tải vượt FC, chặn giới hạn ắc quy và lọc bậc hai F2 "
         f"τ_b = {TAU_B:g} s) ra p_b_cmd; vòng SOC ắc quy (P trên soc_max − soc, chặn [i_min, i_max] và lọc "
         f"bậc hai F1 τ_fc = {TAU_FC:g} s) ra i_fc_req. Kỳ vọng: bỏ cảnh SC cạn gây cắt ga khi leo/gió vì "
         "ắc quy chủ động giữ điện áp SC và bù tải vượt FC, đồng thời giữ dòng FC mượt trong giới hạn.")
NGUON = ("Bài 44: P. Thounthong, S. Raël, B. Davat, J. Power Sources 193 (2009) 376–385 "
         "(doi:10.1016/j.jpowsour.2008.12.120), Eq. 4–6, Mục 2.2 và 3.1; đề xuất P1 trong "
         "docs/PHUONG_AN_EMS.md (tóm tắt: docs/tom_tat/44.md). Cửa sổ SOC (0,3–0,9), giới hạn ắc quy "
         "và didt_max lấy từ config/hybrid.toml; các hệ số P và bộ lọc (V_SC_REF_FRAC, TAU_B, ZETA_B, "
         "K_VSC, K_SOC, TAU_FC, ZETA_FC) là SIÊU THAM SỐ chọn theo tách băng thông (bài 44 không công bố số).")
KY_VONG = {}


class _LocBacHai:
    """Bộ lọc thông thấp bậc hai chuẩn của bài 44 (Eq. 5, 6): F(s) = 1 / ((s/ω_n)² + 2ζ(s/ω_n) + 1).

    Rời rạc hóa bằng phép biến đổi hình thang (Tustin): chính xác bậc hai, ổn định vô điều kiện với
    mọi ω_n > 0, ζ > 0, dt > 0, và khởi tạo trơn tại giá trị ban đầu (không giật ở bước đầu).
    """

    def __init__(self, tau: float, zeta: float = 1.0, y0: float | None = None):
        if tau <= 0.0 or zeta <= 0.0:
            raise ValueError("tau và zeta của bộ lọc bậc hai phải dương")
        self.wn = 1.0 / float(tau)
        self.zeta = float(zeta)
        self.y = None if y0 is None else float(y0)
        self.yd = 0.0

    def step(self, u: float, dt: float) -> float:
        u = float(u)
        if self.y is None:
            self.y = u
            self.yd = 0.0
            return self.y
        if dt <= 0.0:
            return self.y
        h = 0.5 * float(dt)
        wn = self.wn
        wn2 = wn * wn
        c = 2.0 * self.zeta * wn * h
        mau = 1.0 + c + (h * wn) ** 2
        r1 = self.y + h * self.yd
        r2 = (1.0 - c) * self.yd + h * wn2 * (2.0 * u - self.y)
        self.y = ((1.0 + c) * r1 + h * r2) / mau
        self.yd = (r2 - h * wn2 * r1) / mau
        return self.y


class EMSBaVongP1:
    """Bộ quản lý năng lượng ba vòng lồng nhau P1 (bài 44, Thounthong, Raël, Davat 2009).

    Cài đặt độc lập theo giao diện EMS của sim/kich_ban.py (`EMSBaVongP1(pt)` và `update(p_load, dt)`):
      - Vòng 1 (SC giữ bus): thực hiện trong `Powertrain.step` cùng hàm giảm dòng bài 44 Eq. 4 ở `Supercap`.
      - Vòng 2 (điện áp SC → ắc quy): P trên (v_sc_ref − v_sc) + bù phần tải vượt công suất FC, chặn theo
        `pt.bat_power_limits()`, qua bộ lọc bậc hai F2 (`tau_b`, `zeta_b`) → `p_b_cmd`.
      - Vòng 3 (SOC ắc quy → FC): P trên (soc_ref − soc), chặn theo `[fc.i_min, fc.i_max]`, qua bộ lọc
        bậc hai F1 (`tau_fc`, `zeta_fc`) → `i_fc_req`.
    """

    def __init__(
        self,
        pt,
        v_sc_ref_frac: float = V_SC_REF_FRAC,
        tau_b: float = TAU_B,
        zeta_b: float = ZETA_B,
        k_vsc: float = K_VSC,
        soc_ref: float | None = None,
        k_soc: float = K_SOC,
        tau_fc: float = TAU_FC,
        zeta_fc: float = ZETA_FC,
    ):
        self.pt = pt
        # Điện áp tham chiếu SC nằm trong cửa sổ hoạt động [v_min, v_max] (bài 44 Mục 2.2.1, 3.1).
        self.v_sc_ref = float(np.clip(v_sc_ref_frac * pt.sc.v_max, pt.sc.v_min, pt.sc.v_max))
        # Điểm đặt SOC: mặc định lấy soc_max từ config/hybrid.toml (kiểu nạp CCCV bài 44 Mục 2.2.3).
        self.soc_ref = float(pt.prm.soc_max if soc_ref is None else soc_ref)
        self.k_vsc = float(k_vsc)
        self.k_soc = float(k_soc)
        self.f2 = _LocBacHai(tau=tau_b, zeta=zeta_b, y0=None)
        # Khởi tạo trơn F1 tại dòng FC hiện tại để không tạo bước giả ở t = 0.
        self.f1 = _LocBacHai(tau=tau_fc, zeta=zeta_fc, y0=pt.fc.i)

    def update(self, p_load: float, dt: float) -> tuple[float, float]:
        """Tính lệnh `(i_fc_req [A], p_b_cmd [W])` cho bước tiếp theo từ tải bus hiện tại `p_load` [W]."""
        pt = self.pt
        e = pt.prm.eta_conv

        # --- Vòng 2: giữ điện áp SC + bù phần tải vượt công suất FC → công suất ắc quy p_b_cmd ---
        # Quy đổi phần chênh tải bus − công suất FC phía bus sang công suất đầu cực ắc quy theo đúng chiều
        # xả (p_b_bus = η·p_b) / sạc (p_b_bus = p_b/η) của Powertrain.step.
        p_vuot_bus = float(p_load) - e * pt.fc.power()
        p_b_bu = p_vuot_bus / e if p_vuot_bus >= 0.0 else p_vuot_bus * e
        p_b_tho = self.k_vsc * (self.v_sc_ref - pt.sc.v) + p_b_bu
        pb_lo, pb_hi = pt.bat_power_limits()
        p_b_chan = float(np.clip(p_b_tho, pb_lo, pb_hi))
        p_b_cmd = float(np.clip(self.f2.step(p_b_chan, dt), pb_lo, pb_hi))

        # --- Vòng 3: giữ SOC ắc quy (CCCV theo SOC) → dòng pin nhiên liệu i_fc_req ---
        i_fc_tho = self.k_soc * (self.soc_ref - pt.bat.soc)
        i_fc_chan = float(np.clip(i_fc_tho, pt.fc.i_min, pt.fc.i_max))
        i_fc_req = float(np.clip(self.f1.step(i_fc_chan, dt), pt.fc.i_min, pt.fc.i_max))

        return i_fc_req, p_b_cmd


def chay(gio, lenh, Tend, dt):
    """Chạy nhiệm vụ chuẩn với EMS ba vòng P1 trên đúng vòng lặp và bộ lái tự động mốc (ωn = 9 rad/s)."""
    return chay_voi(gio, lenh, Tend, dt, ems=EMSBaVongP1)
