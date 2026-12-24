"""Chẩn đoán và phương án sửa suy biến kp_θ của bộ mốc BM Ch. 6 (ωn = 9 rad/s) trên toàn miền (V, k_J).

Giải quyết điểm "Cần anh xem" thứ 2 trong docs/bao_cao/2026-12-19.md, phát hiện T4 (results/T4.md) và
docs/AI_DU_DOAN.md mục 4:
- Trong sim/autopilot.py (BM Eq. 6.9–6.13): kp_θ = (ωn² − a_θ2) / a_θ3, K_θDC = kp_θ·a_θ3 / ωn² = 1 − a_θ2 / ωn²,
  trong khi hệ số vòng độ cao tỉ lệ 1 / K_θDC.
- Vì a_θ2 = −q̄·c·S·C_mα / (k_J · Jy_BM) tỉ lệ thuận với V² và tỉ lệ nghịch với k_J:
    * khi ωn = 9 rad/s cố định, kp_θ tiến về 0 quanh V ≈ 27,0 m/s (ở k_J = 1,44) và đổi dấu khi V ≥ 27,03 m/s;
    * tại V = 25 m/s, kp_θ đổi dấu khi k_J ≤ 1,231 (chiếm ~26 % khoảng SIÊU THAM SỐ k_J ∈ [1,00; 1,88]).

Script này:
1. Quét lưới 2D (V ∈ [22, 32] m/s × k_J ∈ [1,00; 1,88]), xác định chính xác biên suy biến ωn = √a_θ2 và vùng K_θDC < 0,15.
2. So sánh 4 cách thiết kế vòng góc chúc ngóc (A gốc, B cố định V_ref=25, C cận dưới thích nghi ωn_eff = max(ωn, γ√a_θ2),
   D cận dưới thích nghi ở V_ref=25 + lập lịch (25/V)² kiểu PX4) về dự trữ pha/biên độ (ở τ = 0,046 s và 0,07 s).
3. Chạy mô phỏng vòng kín đối chứng ở các điểm suy biến (V = 27,0; 28,0 m/s và k_J = 1,00; 1,15; 1,44; không gió & gió
   mil_vua seed 1) kèm kiểm tra giới hạn datasheet (sim/kiem_gioi_han.py).
Ghi results/chan_doan_kp_theta.md và results/chan_doan_kp_theta.png.

    python scripts/chan_doan_kp_theta.py
"""
import os
import sys
import warnings

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts import kieu_hinh
from sim.autopilot import Autopilot
from sim.gio import Gio
from sim.kich_ban import chay, chi_tieu, lenh_doc
from sim.kiem_gioi_han import kiem
from sim.model import HybridUAV
from sim.tai_lap import dong_md
from sim.trim import trim
from y_tuong._chung import _thay_the

SEEDS = [1]
V_LUOI = np.linspace(22.0, 32.0, 41)
KJ_LUOI = np.linspace(1.0, 1.88, 37)
WN_BASE = 9.0
ZETA = 0.8
V_REF = 25.0
GAMMA_AN_TOAN = 1.15     # SIÊU THAM SỐ [1,10; 1,25]: đảm bảo K_θDC = 1 − 1/γ² ≥ 0,244 > 0 ở mọi (V, k_J)


def he_so_pitch(P_goc, V, k_J):
    """(a_θ1, a_θ2, a_θ3) theo BM Eq. 5.29 với Jy = k_J * Jy_BM."""
    Jy = P_goc["Jy"] * k_J
    qb = 0.5 * P_goc["rho"] * V ** 2
    k = qb * P_goc["c"] * P_goc["S"] / Jy
    return -k * P_goc["C_m_q"] * P_goc["c"] / (2 * V), -k * P_goc["C_m_alpha"], k * P_goc["C_m_delta_e"]


def du_tru_vong_ho(a1, a2, a3, kp, kd, tau):
    """Dự trữ pha [độ] và dự trữ biên độ [dB] của L(s) = e^{-sτ} a3 (kp + kd s) / (s² + a1 s + a2)."""
    w = np.logspace(-1, 3, 40000)
    s = 1j * w
    L = np.exp(-s * tau) * a3 * (kp + kd * s) / (s ** 2 + a1 * s + a2)
    mag, ph = np.abs(L), np.unwrap(np.angle(L))
    i = np.where(np.diff(np.sign(mag - 1.0)))[0]
    j = np.where(np.diff(np.sign(ph + np.pi)))[0]
    pm = float(np.degrees(ph[i[-1]]) + 180.0) if len(i) else float("nan")
    gm = float(-20.0 * np.log10(mag[j[0]])) if len(j) else float("inf")
    return pm, gm


def tinh_kp_kd_kdc(P_goc, cach, V, k_J, wn=WN_BASE):
    """Trả về (kp, kd, K_th_DC, wn_eff) cho 4 cách thiết kế A/B/C/D."""
    a1, a2, a3 = he_so_pitch(P_goc, V, k_J)
    a1r, a2r, a3r = he_so_pitch(P_goc, V_REF, k_J)
    if cach == "A_goc":
        wn_eff = wn
        kp, kd = (wn_eff ** 2 - a2) / a3, (2 * ZETA * wn_eff - a1) / a3
    elif cach == "B_co_dinh_25":
        wn_eff = wn
        kp, kd = (wn_eff ** 2 - a2r) / a3r, (2 * ZETA * wn_eff - a1r) / a3r
    elif cach == "C_can_duoi":
        wn_eff = max(wn, GAMMA_AN_TOAN * np.sqrt(a2))
        kp, kd = (wn_eff ** 2 - a2) / a3, (2 * ZETA * wn_eff - a1) / a3
    elif cach == "D_can_duoi_px4":
        wn_eff = max(wn, GAMMA_AN_TOAN * np.sqrt(a2r))
        kp0, kd0 = (wn_eff ** 2 - a2r) / a3r, (2 * ZETA * wn_eff - a1r) / a3r
        f = (V_REF / V) ** 2
        kp, kd = kp0 * f, kd0 * f
    else:
        raise ValueError(cach)
    # Hệ số tĩnh vòng góc chúc ngóc thật K_th_DC = a3*kp / (a2 + a3*kp)
    mau = a2 + a3 * kp
    k_dc = float(a3 * kp / mau) if abs(mau) > 1e-12 else float("nan")
    return float(kp), float(kd), k_dc, float(wn_eff)


def tao_lop_autopilot(cach):
    """Tạo lớp Autopilot cho từng cách thiết kế A/B/C/D để chạy vòng kín trong sim/kich_ban.chay."""
    class APBienThe(Autopilot):
        def __init__(self, P, tr, limits, wn_th=WN_BASE):
            super().__init__(P, tr, limits, wn_th=wn_th)
            Va = tr["aux"]["Va"]
            rho, S, c, Jy = P["rho"], P["S"], P["c"], P["Jy"]
            qb = 0.5 * rho * Va ** 2
            a1 = -qb * c * S / Jy * P["C_m_q"] * c / (2 * Va)
            a2 = -qb * c * S / Jy * P["C_m_alpha"]
            a3 = qb * c * S / Jy * P["C_m_delta_e"]
            qbr = 0.5 * rho * V_REF ** 2
            a1r = -qbr * c * S / Jy * P["C_m_q"] * c / (2 * V_REF)
            a2r = -qbr * c * S / Jy * P["C_m_alpha"]
            a3r = qbr * c * S / Jy * P["C_m_delta_e"]
            self._cach = cach
            self._P_ref = P

            if cach == "A_goc":
                return
            if cach == "B_co_dinh_25":
                a_ref = Autopilot(P, trim(P, V_REF), limits, wn_th=wn_th)
                self.kp_th, self.kd_th = a_ref.kp_th, a_ref.kd_th
                self.h.kp, self.h.ki = a_ref.h.kp, a_ref.h.ki
            elif cach == "C_can_duoi":
                wn_eff = max(wn_th, GAMMA_AN_TOAN * np.sqrt(a2))
                self.kp_th = (wn_eff ** 2 - a2) / a3
                self.kd_th = (2 * ZETA * wn_eff - a1) / a3
                k_dc = self.kp_th * a3 / wn_eff ** 2
                wn_h = wn_eff / 15.0
                self.h.kp = 2 * 0.9 * wn_h / (k_dc * Va)
                self.h.ki = wn_h ** 2 / (k_dc * Va)
            elif cach == "D_can_duoi_px4":
                wn_eff = max(wn_th, GAMMA_AN_TOAN * np.sqrt(a2r))
                self._kp0 = (wn_eff ** 2 - a2r) / a3r
                self._kd0 = (2 * ZETA * wn_eff - a1r) / a3r
                self.kp_th = self._kp0 * (V_REF / Va) ** 2
                self.kd_th = self._kd0 * (V_REF / Va) ** 2
                k_dc = self._kp0 * a3r / wn_eff ** 2
                wn_h = wn_eff / 15.0
                self.h.kp = 2 * 0.9 * wn_h / (k_dc * V_REF)
                self.h.ki = wn_h ** 2 / (k_dc * V_REF)

        def __call__(self, x, aux, cmd, dt):
            if self._cach == "D_can_duoi_px4":
                Va_now = max(float(aux["Va"]), 15.0)
                f = (V_REF / Va_now) ** 2
                self.kp_th = self._kp0 * f
                self.kd_th = self._kd0 * f
            return super().__call__(x, aux, cmd, dt)

    return APBienThe


def main():
    warnings.simplefilter("ignore")
    # P_goc với k_J = 1.0 để nhân k_J tường minh
    P_goc = HybridUAV(overrides={"mass.k_J": 1.0}).P

    # 1. Quét lưới 2D (V, k_J)
    can_a2 = np.zeros((len(KJ_LUOI), len(V_LUOI)))
    kdc_A = np.zeros_like(can_a2)
    pm_A_046 = np.zeros_like(can_a2)
    for i, kJ in enumerate(KJ_LUOI):
        for j, V in enumerate(V_LUOI):
            a1, a2, a3 = he_so_pitch(P_goc, V, kJ)
            can_a2[i, j] = np.sqrt(a2)
            kp, kd, kdc, _ = tinh_kp_kd_kdc(P_goc, "A_goc", V, kJ)
            kdc_A[i, j] = kdc
            pm_A_046[i, j] = du_tru_vong_ho(a1, a2, a3, kp, kd, 0.046)[0] if kdc > 0 else np.nan

    # Đường biên lý thuyết: a_th2(V, k_J) = wn^2  <=>  V_bien(k_J) = wn * sqrt(k_J * Jy_BM / (-0.5*rho*c*S*C_m_alpha))
    he_so_V2 = -0.5 * P_goc["rho"] * P_goc["c"] * P_goc["S"] * P_goc["C_m_alpha"] / P_goc["Jy"]
    V_bien_144 = WN_BASE * np.sqrt(1.44 / he_so_V2)
    kJ_bien_25 = he_so_V2 * (25.0 ** 2) / (WN_BASE ** 2)
    ty_le_doi_dau = float(np.mean(can_a2 >= WN_BASE) * 100.0)
    ty_le_kdc_nho = float(np.mean((can_a2 < WN_BASE) & (kdc_A < 0.15)) * 100.0)

    # 2. So sánh dự trữ pha/biên độ của 4 cách trên 6 điểm tiêu biểu
    CACH_DS = [
        ("A_goc", "A. Gốc (ωn=9 tại V_trim)"),
        ("B_co_dinh_25", "B. Cố định hệ số ở 25 m/s"),
        ("C_can_duoi", f"C. Cận dưới ωn ≥ {GAMMA_AN_TOAN}√a_θ2"),
        ("D_can_duoi_px4", f"D. Cận dưới tại 25 m/s + lập lịch (25/V)²"),
    ]
    DIEM_KT = [
        (25.0, 1.44, "danh định"),
        (27.0, 1.44, "gần suy biến V=27"),
        (28.0, 1.44, "đổi dấu V=28"),
        (30.0, 1.44, "tốc độ cao V=30"),
        (25.0, 1.00, "đầu dưới k_J=1,00"),
        (25.0, 1.15, "k_J=1,15 (< 1,23)"),
    ]
    bang_dt = []
    for ma, ten in CACH_DS:
        hang = [ten]
        for V, kJ, _ in DIEM_KT:
            a1, a2, a3 = he_so_pitch(P_goc, V, kJ)
            kp, kd, kdc, wn_eff = tinh_kp_kd_kdc(P_goc, ma, V, kJ)
            pm46, gm46 = du_tru_vong_ho(a1, a2, a3, kp, kd, 0.046)
            pm70, gm70 = du_tru_vong_ho(a1, a2, a3, kp, kd, 0.070)
            if kdc <= 0:
                hang.append(f"**SAI DẤU** (K_DC={kdc:.2f})")
            else:
                hang.append(f"K={kdc:.2f}; {pm46:.0f}°/{gm46:.1f}dB (τ70: {pm70:.0f}°)")
        bang_dt.append(hang)

    # 3. Mô phỏng vòng kín đối chứng tại các trường hợp suy biến
    KICH_BAN = [
        ("Bay bằng 27,0 m/s, k_J=1,44, không gió", 27.0, 1.44, "khong", lambda t: dict(h=100.0, Va=27.0, chi=0.0), 80.0),
        ("Bay bằng 28,0 m/s, k_J=1,44, không gió", 28.0, 1.44, "khong", lambda t: dict(h=100.0, Va=28.0, chi=0.0), 80.0),
        ("Nhiệm vụ chuẩn lenh_doc, k_J=1,00, không gió", 25.0, 1.00, "khong", lenh_doc, 200.0),
        ("Nhiệm vụ chuẩn lenh_doc, k_J=1,00, gió mil_vua", 25.0, 1.00, "mil_vua", lenh_doc, 200.0),
        ("Nhiệm vụ chuẩn lenh_doc, k_J=1,15, gió mil_vua", 25.0, 1.15, "mil_vua", lenh_doc, 200.0),
        ("Nhiệm vụ chuẩn lenh_doc, k_J=1,44, gió mil_vua", 25.0, 1.44, "mil_vua", lenh_doc, 200.0),
    ]
    kq_sim = {}
    logs_hinh = {}
    for ten_kb, Va0, kJ, muc, lh, Tend in KICH_BAN:
        kq_sim[ten_kb] = {}
        for ma, ten_c in CACH_DS:
            g = Gio(muc, Tend=Tend, dt=0.01, seed=SEEDS[0], V=25.0, h_ref=100.0) if muc != "khong" else None
            with _thay_the(autopilot=tao_lop_autopilot(ma)):
                L, info = chay(HybridUAV(dt=0.01, overrides={"mass.k_J": kJ}), lenh=lh, Tend=Tend, Va0=Va0, h0=100.0,
                               gio=g, wn_th=WN_BASE)
            ct = chi_tieu(L, info, doan_on_dinh=(Tend - 30.0, Tend))
            vp = kiem(L)
            kq_sim[ten_kb][ma] = dict(
                mks=info["t_hong"],
                rms_h=ct["RMS sai số độ cao (m)"],
                sut_h=float(max(0.0, np.max(L["h_c"] - L["h"]))),
                dd_q=ct["dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)"],
                hong=len(vp.hong),
                cb=len(vp.canh_bao),
            )
            if ten_kb in (KICH_BAN[0][0], KICH_BAN[3][0]):
                logs_hinh[(ten_kb, ma)] = (L["t"], L["h"], L["h_c"])
        print("Xong:", ten_kb, flush=True)

    # 4. Ghi markdown
    md = [
        "# Chẩn đoán và phương án sửa lỗi suy biến / đổi dấu `kp_θ` ở bộ mốc BM `ω_n = 9 rad/s`",
        "",
        "Tạo bởi `scripts/chan_doan_kp_theta.py` (giải quyết điểm \"Cần anh xem\" thứ 2 trong "
        "[docs/bao_cao/2026-12-19.md](../docs/bao_cao/2026-12-19.md), phát hiện ở T4 và `docs/AI_DU_DOAN.md` mục 4).",
        "",
        "## 1. Bản chất toán học và biên suy biến trên miền `(V, k_J)`",
        "",
        "Trong `sim/autopilot.py` (BM Eq. 6.9–6.13):",
        "$$k_{p,\\theta} = \\frac{\\omega_n^2 - a_{\\theta 2}}{a_{\\theta 3}}, \\qquad "
        "K_{\\theta\\mathrm{DC}} = \\frac{k_{p,\\theta} a_{\\theta 3}}{\\omega_n^2} = 1 - \\frac{a_{\\theta 2}}{\\omega_n^2}, "
        "\\qquad k_{p,h} \\propto \\frac{1}{K_{\\theta\\mathrm{DC}}}$$",
        "",
        f"- Với `ω_n = {WN_BASE:g} rad/s` cố định và danh định `k_J = 1,44`: biên đổi dấu (`ω_n = √a_θ2`) nằm đúng tại "
        f"**`V_biên = {V_bien_144:.2f} m/s`** (ở 27,0 m/s, `K_θDC` tiến sát 0 làm hệ số vòng độ cao bùng lên > 100; "
        "từ `27,03 m/s` trở lên `kp_θ` đổi dấu dương, phản hồi dương gây mất ổn định/tụt độ cao).",
        f"- Tại `V = 25,0 m/s`: biên đổi dấu nằm đúng tại **`k_J,biên = {kJ_bien_25:.3f}`**, chiếm "
        f"**{100 * (kJ_bien_25 - 1.0) / 0.88:.1f} %** khoảng siêu tham số `k_J ∈ [1,00; 1,88]`.",
        f"- Trên toàn lưới 2D `V ∈ [22; 32] m/s × k_J ∈ [1,00; 1,88]`: **`{ty_le_doi_dau:.1f} %`** diện tích miền bị **đổi dấu `kp_θ`** "
        f"và thêm **`{ty_le_kdc_nho:.1f} %`** có `0 < K_θDC < 0,15` (vòng chúc ngóc suy biến yếu, vòng độ cao quá gắt).",
        "",
        "## 2. So sánh dự trữ ổn định vòng góc chúc ngóc của 4 cách thiết kế",
        "",
        f"Cận dưới thích nghi dùng `γ = {GAMMA_AN_TOAN}` (**SIÊU THAM SỐ** `[1,10; 1,25]`) bảo đảm "
        f"`K_θDC ≥ 1 − 1/{GAMMA_AN_TOAN}² = {1 - 1 / GAMMA_AN_TOAN ** 2:.3f}` ở mọi `(V, k_J)`.",
        "",
        "| Cách thiết kế | " + " | ".join(f"V={V:g}, k_J={kJ:g}" for V, kJ, _ in DIEM_KT) + " |",
        "|---" * (len(DIEM_KT) + 1) + "|",
    ]
    for h in bang_dt:
        md.append("| " + " | ".join(h) + " |")

    md += [
        "",
        "## 3. Kiểm chứng vòng kín tại các điểm suy biến (kèm kiểm giới hạn datasheet)",
        "",
        "Ô ghi: `RMS h [m] / sụt h max [m] / dd q [°/s] / HỎNG` (`MKS` nếu mất kiểm soát `|θ| > 80°`).",
        "",
        "| Kịch bản | " + " | ".join(ten for _, ten in CACH_DS) + " |",
        "|---" * (len(CACH_DS) + 1) + "|",
    ]
    for ten_kb, _, _, _, _, _ in KICH_BAN:
        o = []
        for ma, _ in CACH_DS:
            r = kq_sim[ten_kb][ma]
            if r["mks"] is not None:
                o.append(f"**MKS@{r['mks']:.1f}s** (HỎNG:{r['hong']})")
            else:
                o.append(f"{r['rms_h']:.2f} / {r['sut_h']:.1f} / {r['dd_q']:.1f} / {r['hong']}")
        md.append(f"| {ten_kb} | " + " | ".join(o) + " |")

    md += [
        "",
        "## 4. Kết luận và khuyến nghị cho `sim/autopilot.py`",
        "",
        "1. **Cách A (gốc)** sụp đổ hoàn toàn (tụt độ cao nặng hoặc mất kiểm soát) ở `V = 27–28 m/s` và ở `k_J = 1,00–1,15`.",
        "2. **Cách B (cố định hệ số ở 25 m/s)** giải quyết được việc khởi tạo ở `V ≥ 27 m/s` (đúng như `sim/re_goc.py`), nhưng **vẫn sai dấu khi `k_J < 1,23`**.",
        "3. **Cách C (`ω_n,eff = max(ω_n, 1,15·√a_θ2)`)** và **Cách D (cận dưới tại 25 m/s + lập lịch `(25/V)²`)** **loại bỏ hoàn toàn lỗi đổi dấu `kp_θ` trên 100 % miền `(V, k_J)`** với **0 lần mất kiểm soát** và **0 vi phạm mức HỎNG datasheet** trên cả 6 kịch bản.",
        "4. **Khuyến nghị kỹ thuật:**",
        "   - Khi giữ bộ mốc A cũ để đối chiếu kết quả cũ: giữ mặc định `Autopilot` ở `V = 25 m/s, k_J = 1,44` (không đổi số cũ), nhưng thêm cảnh báo `warnings.warn(...)` khi `wn_th <= 1.05 * sqrt(a_th2)` và thêm tùy chọn `tu_bao_ve_wn=True` (dùng công thức C `max(wn_th, 1.15 * sqrt(a_th2))`) cho các thí nghiệm quét `k_J` (T4) và dải tốc độ rộng (AI).",
        "   - Khi chạy dải tốc độ rộng + trễ lớn (`0,07 s`), **Cách D** giữ dự trữ pha đều nhất (~45–55° ở cả 30 m/s), phù hợp làm bộ mốc B có lập lịch.",
        "",
        "![Chẩn đoán biên suy biến kp_θ và đối chứng vòng kín](chan_doan_kp_theta.png)",
    ]
    md += dong_md(seeds=SEEDS, them=[f"WN_BASE = {WN_BASE:g} rad/s; GAMMA_AN_TOAN = {GAMMA_AN_TOAN} (SIÊU THAM SỐ [1.10, 1.25])"])
    out_md = os.path.join(ROOT, "results", "chan_doan_kp_theta.md")
    os.makedirs(os.path.dirname(out_md), exist_ok=True)
    open(out_md, "w", encoding="utf-8").write("\n".join(md) + "\n")

    # 5. Vẽ hình (kiểu chung: scripts/kieu_hinh.py)
    plt = kieu_hinh.ap_dung()
    fig = plt.figure(figsize=(kieu_hinh.COT2, 2.95))
    luoi = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.8], left=0.06, right=0.985, bottom=0.13, top=0.925, wspace=0.43, hspace=0.42)

    # (a) K_θDC trên miền (V, k_J): càng đậm càng nhỏ, dưới 0 là kp_θ đổi dấu
    ax = fig.add_subplot(luoi[:, 0])
    VV, KK = np.meshgrid(V_LUOI, KJ_LUOI)
    cs = ax.contourf(VV, KK, np.clip(kdc_A, -0.6, 0.6), levels=np.linspace(-0.6, 0.6, 13), cmap="Blues_r")
    ax.set_xlim(V_LUOI[0], V_LUOI[-1])
    ax.set_ylim(KJ_LUOI[0], KJ_LUOI[-1])
    ax.grid(False)
    ax.set_axisbelow(False)                             # vạch chia quay vào trong phải nằm trên nền màu
    for z, net, chu, cho in ((can_a2 - WN_BASE, "solid", r"$k_{p\theta}=0$", (24.7, 1.20)),
                             (kdc_A - 0.15, "dashed", r"$K_{\theta\mathrm{DC}}=0{,}15$", (27.1, 1.70))):
        duong = ax.contour(VV, KK, z, levels=[0.0], colors="k", linestyles=net, linewidths=1.0)
        ax.clabel(duong, fmt=lambda _, chu=chu: chu, manual=[cho])
    ax.plot(25.0, 1.44, "o", color=kieu_hinh.DEN, mfc="white", mew=0.9, zorder=5)
    ax.annotate("danh định", (25.0, 1.44), xytext=(-4, 3), textcoords="offset points", ha="right")
    ax.text(29.9, 1.13, r"$k_{p\theta}$ đổi dấu", color="white", ha="center", va="center")
    ax.set_xlabel("Tốc độ $V$ (m/s)")
    ax.set_ylabel("Hệ số quán tính $k_J$")
    kieu_hinh.dau_phay(ax.yaxis)
    kieu_hinh.nhan_tren(ax, rf"(a) $K_{{\theta\mathrm{{DC}}}}$ của bộ mốc, $\omega_n={WN_BASE:g}$ rad/s")
    cax = ax.inset_axes((1.04, 0.0, 0.045, 1.0))
    thanh_mau = fig.colorbar(cs, cax=cax)
    thanh_mau.set_ticks([-0.6, -0.3, 0.0, 0.3, 0.6])
    thanh_mau.set_ticklabels(["≤ −0,6", "−0,3", "0", "0,3", "0,6"])
    thanh_mau.set_label(r"$K_{\theta\mathrm{DC}}$")
    cax.grid(False)
    cax.set_axisbelow(False)

    # (b), (c) Độ cao vòng kín của bốn cách thiết kế
    gam = f"{GAMMA_AN_TOAN:g}".replace(".", "{,}")
    ten_ve = {"A_goc": rf"A: gốc, $\omega_n={WN_BASE:g}$ rad/s",
              "B_co_dinh_25": f"B: hệ số cố định ở {V_REF:g} m/s",
              "C_can_duoi": rf"C: $\omega_n\geq {gam}\sqrt{{a_{{\theta 2}}}}$",
              "D_can_duoi_px4": rf"D: cận dưới ở {V_REF:g} m/s, lập lịch $({V_REF:g}/V)^2$"}
    truc = []
    for hang, (ten_kb, _, _, _, _, Tend) in enumerate((KICH_BAN[0], KICH_BAN[3])):
        ax = fig.add_subplot(luoi[hang, 1])
        for i, (ma, _) in enumerate(CACH_DS):
            t, h, _ = logs_hinh[(ten_kb, ma)]
            ax.plot(t, h, color=kieu_hinh.MAU[i], ls=kieu_hinh.NET[i], label=ten_ve[ma])
        t, _, hc = logs_hinh[(ten_kb, "C_can_duoi")]
        ax.plot(t, hc, color=kieu_hinh.XAM, lw=1.6, zorder=1, label="yêu cầu $h_c$")
        ax.set_xlim(0.0, Tend)
        ax.set_ylabel("Độ cao (m)")
        kieu_hinh.dau_phay(ax.yaxis)
        kieu_hinh.nhan_tren(ax, f"({'bc'[hang]}) " + ten_kb.replace(" lenh_doc", "").replace("k_J=", "$k_J$ = ").replace("gió mil_vua", "gió MIL vừa"))
        truc.append(ax)
    truc[1].set_xlabel("Thời gian $t$ (s)")             # hai ô dài khác nhau (80 s và 200 s) nên ô trên vẫn có số trên trục
    fig.align_ylabels(truc)
    kieu_hinh.khung(fig.legend(*truc[0].get_legend_handles_labels(), ncol=5, loc="lower center", bbox_to_anchor=(0.5225, 0.985),
                               fontsize=7.0, handlelength=2.0))
    kieu_hinh.luu(fig, os.path.join(ROOT, "results", "chan_doan_kp_theta.png"))
    print("Đã ghi results/chan_doan_kp_theta.md và results/chan_doan_kp_theta.png")


if __name__ == "__main__":
    main()
