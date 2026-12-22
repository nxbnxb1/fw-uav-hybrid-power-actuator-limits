"""BẢN NHÁP: khung Monte Carlo ghép cặp trên các siêu tham số và gió (thí nghiệm T4, docs/MUC_DICH.md mục 6, câu Q4).

Còn chờ nhóm chốt: mức gió, bộ mốc, chỉ tiêu chính, độ rộng khoảng tin cậy mục tiêu
(docs/PHUONG_AN_DIEU_KHIEN.md, quyết định 1 và 3). Số [NN] là số bài trong docs/LITERATURE.md (tóm tắt ở docs/tom_tat/NN.md).

1. Lấy mẫu. Biến và khoảng lấy nguyên từ SIEU_THAM_SO của sim/model.py; lý do của hai đầu khoảng ghi trong
   config/*.toml và docs/LUA_CHON.md (bảng NGUON_KHOANG bên dưới). Có 6 biến nên dùng dãy Sobol' có xáo trộn
   (scipy.stats.qmc.Sobol): theo [116] dãy Sobol' là lựa chọn mặc định an toàn khi có từ 4 biến và cần ước lượng
   trung bình hay phân vị, và thêm điểm dần được (LHS thì không). Số mẫu nên là lũy thừa của 2 để giữ tính cân bằng
   của dãy (mỗi hình chiếu một chiều có đúng một điểm trong mỗi đoạn dài 1/n, kiểm trong tests/test_monte_carlo.py).
2. Ghép cặp. Mẫu i gồm bộ siêu tham số θ_i và seed gió s_i = seed_gio0 + i. Mọi cấu hình đem so chạy với cùng θ_i và
   cùng chuỗi gió Gio(muc, seed = s_i), nên chênh lệch trong một cặp chỉ do cấu hình. Căn cứ: [117] dùng cùng bộ hạt
   giống cho mọi thuật toán; [115] chạy Monte Carlo 200 kịch bản ghép cặp (cùng kịch bản cho mọi phương pháp).
   Giá trị mà một cấu hình tự đặt (ví dụ đối chứng bỏ giới hạn) ghi đè giá trị lấy mẫu.
3. Thống kê.
   - IQM = trung bình của 50 % giữa ([118]); cắt int(0,25·n) giá trị mỗi đầu, giống scipy.stats.trim_mean(x, 0.25).
   - Phân vị 25 / 50 / 75 %.
   - Khoảng tin cậy 95 % bằng bootstrap phần trăm ([117]: 10 000 lần lấy mẫu lại; [118]: khoảng [2,5; 97,5] phần trăm).
     Ghép cặp: lấy mẫu lại theo cặp, tức là bootstrap trên dãy chênh lệch d_i = X_A,i − X_B,i.
   - Xác suất cải thiện P(A tốt hơn B): [118] định nghĩa P(X > Y) cho hai mẫu độc lập. Ở đây dùng bản ghép cặp do nhóm
     đặt: tỉ lệ cặp mà A tốt hơn B, hòa tính 1/2; lần mất kiểm soát tính là kém nhất.
   - Power analysis: [117] khuyên chọn số lần chạy bằng power analysis chứ không theo thói quen. Các hàm so_lan_* dùng
     công thức xấp xỉ chuẩn thông dụng (không có nguồn riêng trong danh mục của nhóm), xem chú thích từng hàm.

Giới hạn của bản nháp:
- Bootstrap giả thiết các cặp độc lập, cùng phân bố. Seed gió thì độc lập, nhưng các điểm Sobol' không độc lập, nên
  CI bootstrap ở đây chỉ là xấp xỉ; chưa kiểm độ phủ trên mô phỏng của nhóm. Cách chặt hơn (chưa làm): lặp vài dãy
  Sobol' xáo trộn độc lập (seed_sobol khác nhau) và lấy khoảng tin cậy giữa các lần lặp.
- [118] cho thấy với rất ít lần chạy (3) bootstrap đánh giá thấp độ rộng; với n = 16 chưa kiểm.
- Trễ servo trong sim/actuators.py làm tròn về bội của dt (số bước trễ = round(τ/dt)); với dt = 0,01 s trễ chỉ nhận
  các giá trị 0,03; 0,04; …; 0,07 s.

Cách dùng (xem scripts/thi_nghiem_T4.py):
    from sim.monte_carlo import bien_mac_dinh, thiet_ke, CauHinh, chay_ghep_cap, so_sanh_ghep_cap
    tk = thiet_ke(bien_mac_dinh(), n=16, seed_sobol=0, seed_gio0=1)
    rows = chay_ghep_cap(tk, [CauHinh("A"), CauHinh("B", ghi_de={...}, gioi_han_nguon=False)], muc_gio="mil_vua")
"""
import time
import warnings
from dataclasses import dataclass, field

import numpy as np
from scipy.stats import qmc, norm, chi2

from .model import HybridUAV, SIEU_THAM_SO
from .kich_ban import chay, chi_tieu
from .gio import Gio
from .kiem_gioi_han import kiem

# Nguồn của khoảng từng siêu tham số (chỉ ghi chỗ đã có trong repo; lý do chi tiết ở đó).
NGUON_KHOANG = {
    "actuators.delta_max_deg": "config/aerosonde.toml [actuators]; LUA_CHON.md mục A",
    "actuators.rate_max_deg_s": "config/aerosonde.toml [actuators]; LUA_CHON.md mục B",
    "actuators.delay_servo": "config/aerosonde.toml [actuators]; LUA_CHON.md mục B",
    "fuel_cell.didt_max": "config/hybrid.toml [fuel_cell]; LUA_CHON.md mục D",
    "fuel_cell.p_bop_frac": "config/hybrid.toml [fuel_cell]",
    "mass.k_J": "config/hybrid.toml [mass]; LUA_CHON.md mục I (đã chốt I2)",
}

# Chỉ tiêu (từ sim/kich_ban.chi_tieu) đem so ghép cặp; cả năm đều "nhỏ hơn là tốt".
CHI_TIEU_SO_SANH = [
    "RMS sai số độ cao (m)",
    "RMS sai số tốc độ (m/s)",
    "dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)",
    "dao động độ cao đỉnh-đỉnh, đoạn ổn định (m)",
    "|theta| lớn nhất (độ)",
]
KENH_GIOI_HAN = ["sat_e", "sat_a", "rate_e", "rate_a", "rate_t", "pwr_lim"]   # các kênh có trong log của kich_ban.chay
KENH_CANH_LAI = ["sat_e", "sat_a", "rate_e", "rate_a"]                          # chỉ góc và tốc độ cánh lái độ cao, liệng


# ------------------------------------------------------------------------------------------------- lấy mẫu
def bien_mac_dinh():
    """[(khóa override, min, max)] cho mọi siêu tham số trong SIEU_THAM_SO của sim/model.py."""
    return [(k, float(v[0]), float(v[1])) for k, v in SIEU_THAM_SO.items()]


def mau_sobol(bien, n, seed=0):
    """Ma trận (n, d) các giá trị siêu tham số theo dãy Sobol' xáo trộn, đã co giãn về [min, max] của từng biến."""
    lo = np.array([b[1] for b in bien])
    hi = np.array([b[2] for b in bien])
    s = qmc.Sobol(d=len(bien), scramble=True, seed=seed)
    if n & (n - 1):
        warnings.warn(f"n = {n} không phải lũy thừa của 2: dãy Sobol' mất tính cân bằng")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")          # scipy cảnh báo khi n không là lũy thừa của 2 (đã cảnh báo ở trên)
        u = s.random(n)
    return qmc.scale(u, lo, hi)


@dataclass
class Mau:
    """Một mẫu Monte Carlo: bộ siêu tham số và seed gió dùng chung cho mọi cấu hình."""
    i: int
    seed_gio: int
    sieu_tham_so: dict


def thiet_ke(bien, n, seed_sobol=0, seed_gio0=1):
    """Danh sách n mẫu; mẫu i dùng seed gió seed_gio0 + i. Cùng (bien, n, seed_sobol, seed_gio0) thì cùng thiết kế."""
    X = mau_sobol(bien, n, seed_sobol)
    return [Mau(i, seed_gio0 + i, {b[0]: float(X[i, j]) for j, b in enumerate(bien)}) for i in range(n)]


# ------------------------------------------------------------------------------------------------- chạy
@dataclass
class CauHinh:
    """Một cấu hình đem so. ghi_de ghi đè giá trị lấy mẫu; wn_th là ωn vòng góc chúc ngóc của bộ mốc BM Ch. 6."""
    ten: str
    ghi_de: dict = field(default_factory=dict)
    gioi_han_nguon: bool = True
    wn_th: float = 9.0


def r_sat(L, kenh=KENH_GIOI_HAN):
    """(phần trăm thời gian có ít nhất một kênh trong `kenh` ở giới hạn, mặt nạ theo thời gian).
    Mặc định gồm góc, tốc độ cánh lái độ cao/liệng, tốc độ ga, ga bị nguồn cắt. Phỏng theo r_sat của [115] (Eq. 62: phần
    thời gian có ít nhất một kênh lệnh vượt biên); tách riêng cánh lái bằng kenh=KENH_CANH_LAI. Log chưa có cánh lái hướng."""
    m = np.zeros(len(L["t"]), bool)
    for k in kenh:
        m |= L[k] > 0.5
    return 100.0 * float(m.mean()) if len(m) else np.nan, m


def doan_dai_nhat(m, dt):
    """Độ dài [s] đoạn liên tục dài nhất mà m đúng ([115] báo đoạn cắt liên tục dài nhất)."""
    best = cur = 0
    for v in m:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best * dt


def a_theta(P, trim):
    """(a_θ1, a_θ2, a_θ3) của hàm truyền góc chúc ngóc tại điểm trim (BM tr.79), cùng công thức với sim/autopilot.py."""
    Va = trim["aux"]["Va"]
    k = 0.5 * P["rho"] * Va ** 2 * P["c"] * P["S"] / P["Jy"]
    return -k * P["C_m_q"] * P["c"] / (2 * Va), -k * P["C_m_alpha"], k * P["C_m_delta_e"]


def chan_doan_bo_moc(sieu_tham_so, wn_th=9.0, Va0=25.0):
    """Kiểm thiết kế vòng góc chúc ngóc của bộ mốc BM Ch. 6 cho một bộ siêu tham số (chỉ tính trim, không mô phỏng).
    kp_θ = (ωn² − a_θ2)/a_θ3 chỉ đúng dấu khi ωn > √a_θ2 (docs/PHUONG_AN_DIEU_KHIEN.md, quyết định 1). a_θ2 tỉ lệ với
    1/Jy, mà Jy nhân với k_J (lựa chọn I2), nên với ωn cố định thiết kế có thể sai dấu ở đầu dưới khoảng k_J."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = HybridUAV(overrides=sieu_tham_so)
        t0 = m.reset(Va=Va0)
    _, a2, a3 = a_theta(m.P, t0)
    kp = (wn_th ** 2 - a2) / a3
    # K_θDC = kp_θ·a_θ3/ωn² (sim/autopilot.py); hệ số vòng độ cao tỉ lệ 1/K_θDC (BM Eq. 6.12-6.13) nên K_θDC → 0 gần ranh giới
    return dict(can_a_th2=float(np.sqrt(a2)), kp_th=float(kp), K_th_DC=float(kp * a3 / wn_th ** 2),
                hop_le=bool(wn_th > np.sqrt(a2)))


def chay_mot(mau, ch, muc_gio="mil_vua", Tend=200.0, dt=0.01, h_ref=100.0, V_gio=25.0):
    """Chạy nhiệm vụ chuẩn (sim/kich_ban.py) cho một mẫu và một cấu hình; trả về một hàng kết quả (dict).
    Đồng thời gọi kiểm tra giới hạn datasheet (sim.kiem_gioi_han.kiem) và ghi hong_datasheet,
    so_hong_datasheet, so_canh_bao_datasheet vào kết quả."""
    t0 = time.perf_counter()
    ov = {**mau.sieu_tham_so, **ch.ghi_de}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g = Gio(muc_gio, Tend=Tend, dt=dt, seed=mau.seed_gio, V=V_gio, h_ref=h_ref)
        L, info = chay(HybridUAV(dt=dt, overrides=ov, gioi_han_nguon=ch.gioi_han_nguon), gio=g, Tend=Tend,
                       wn_th=ch.wn_th)
        ct = chi_tieu(L, info)
        vp = kiem(L)
    rs, m = r_sat(L)
    rs_cl, m_cl = r_sat(L, KENH_CANH_LAI)
    hong = info["t_hong"] is not None
    # Với cấu hình mô hình thật (ch.gioi_han_nguon=True), hong_datasheet=True đánh dấu lần chạy HỎNG vượt giới hạn
    # datasheet để loại khỏi thống kê hợp lệ (xem scripts/thi_nghiem_T4.py).
    hong_datasheet = bool(vp.hong)
    row = dict(i=mau.i, seed_gio=mau.seed_gio, cau_hinh=ch.ten, **mau.sieu_tham_so,
               tre_hieu_dung=round(ov["actuators.delay_servo"] / dt) * dt, hong=hong,
               t_hong=info["t_hong"] if hong else np.nan,
               hong_datasheet=hong_datasheet,
               so_hong_datasheet=len(vp.hong),
               so_canh_bao_datasheet=len(vp.canh_bao))
    for k, v in ct.items():
        if k != "mất kiểm soát (s)":
            row[k] = float(v)
    row["r_sat mọi kênh (%)"] = rs
    row["r_sat cánh lái (%)"] = rs_cl
    row["đoạn liên tục dài nhất ở giới hạn, mọi kênh (s)"] = doan_dai_nhat(m, dt)
    row["đoạn liên tục dài nhất ở giới hạn, cánh lái (s)"] = doan_dai_nhat(m_cl, dt)
    row["thời gian chạy (s)"] = time.perf_counter() - t0
    return row


def chay_ghep_cap(tk, cau_hinh, so_tien_trinh=1, in_tien_do=True, **kw):
    """Chạy mọi (mẫu, cấu hình). Trong một mẫu, mọi cấu hình dùng cùng siêu tham số và cùng seed gió.
    so_tien_trinh > 1: chạy song song bằng nhiều tiến trình (kết quả không đổi vì mỗi lần chạy tự tạo chuỗi gió từ seed)."""
    viec = [(m, c) for m in tk for c in cau_hinh]
    if so_tien_trinh > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(so_tien_trinh) as ex:
            fut = [ex.submit(chay_mot, m, c, **kw) for m, c in viec]
            rows = []
            for j, f in enumerate(fut):
                rows.append(f.result())
                if in_tien_do:
                    print(f"[{j + 1}/{len(viec)}] mẫu {viec[j][0].i}, {viec[j][1].ten} xong", flush=True)
        return rows
    rows = []
    for j, (m, c) in enumerate(viec):
        rows.append(chay_mot(m, c, **kw))
        if in_tien_do:
            print(f"[{j + 1}/{len(viec)}] mẫu {m.i}, {c.ten}: {rows[-1]['thời gian chạy (s)']:.1f} s", flush=True)
    return rows


# ------------------------------------------------------------------------------------------------- thống kê
def iqm(x, axis=-1):
    """Trung bình liên tứ phân vị: bỏ int(0,25·n) giá trị nhỏ nhất và lớn nhất rồi lấy trung bình ([118])."""
    x = np.sort(np.asarray(x, float), axis=axis)
    n = x.shape[axis]
    if n == 0:
        return np.full(x.shape[:axis] + x.shape[axis + 1:], np.nan) if x.ndim > 1 else np.nan
    k = int(0.25 * n)
    return np.take(x, np.arange(k, n - k), axis=axis).mean(axis=axis)


def phan_vi(x, q=(25, 50, 75)):
    x = np.asarray(x, float)
    return np.percentile(x, q) if len(x) else np.full(len(q), np.nan)


THONG_KE = {
    "trung_binh": lambda a: a.mean(axis=-1),
    "iqm": iqm,
    "trung_vi": lambda a: np.median(a, axis=-1),
}


def bootstrap_ci(x, thong_ke="trung_binh", B=10000, muc=0.95, seed=0):
    """(ước lượng, cận dưới, cận trên) của khoảng tin cậy bootstrap phần trăm cho thống kê của mẫu 1 chiều x.
    thong_ke: tên trong THONG_KE hoặc hàm f(mảng (..., n)) -> (...), tính theo trục cuối."""
    f = THONG_KE[thong_ke] if isinstance(thong_ke, str) else thong_ke
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    vals = f(x[rng.integers(0, n, size=(B, n))])
    a = 100 * (1 - muc) / 2
    lo, hi = np.percentile(vals, [a, 100 - a])
    return float(f(x)), float(lo), float(hi)


def diem_cai_thien(a, b, nho_hon_la_tot=True, hong_a=None, hong_b=None):
    """Điểm từng cặp: 1 nếu A tốt hơn B, 0,5 nếu hòa, 0 nếu kém hơn. Lần mất kiểm soát là kém nhất (hai bên cùng hỏng: hòa)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ha = np.zeros(len(a), bool) if hong_a is None else np.asarray(hong_a, bool)
    hb = np.zeros(len(b), bool) if hong_b is None else np.asarray(hong_b, bool)
    tot = (a < b) if nho_hon_la_tot else (a > b)
    s = np.where(tot, 1.0, np.where(a == b, 0.5, 0.0))
    s = np.where(ha & ~hb, 0.0, s)
    s = np.where(hb & ~ha, 1.0, s)
    return np.where(ha & hb, 0.5, s)


def so_sanh_ghep_cap(a, b, nho_hon_la_tot=True, hong_a=None, hong_b=None, B=10000, muc=0.95, seed=0):
    """So sánh ghép cặp hai cấu hình trên TOÀN BỘ n mẫu (không loại lần bay thất bại khỏi thống kê):
      - `ti_le_hong_a`, `ti_le_hong_b`, `chenh_ti_le_hong`: tỉ lệ thất bại (mất kiểm soát hoặc vượt giới hạn) kèm CI bootstrap trên đủ n mẫu.
      - `p_tot_hon`: P(A tốt hơn B) tính trên ĐỦ n cặp (lần thất bại tính là kém nhất).
      - `iqm_*`, `tb_d`, `iqm_d`: thống kê liên tục bổ sung trên các cặp cùng hoàn thành (tránh lấy số từ log bị cắt)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ha = np.zeros(len(a), bool) if hong_a is None else np.asarray(hong_a, bool)
    hb = np.zeros(len(b), bool) if hong_b is None else np.asarray(hong_b, bool)
    ok = ~(ha | hb)
    d = a[ok] - b[ok]
    s = diem_cai_thien(a, b, nho_hon_la_tot, ha, hb)
    fa, fb = ha.astype(float), hb.astype(float)
    return dict(
        n=len(a), n_hong_a=int(ha.sum()), n_hong_b=int(hb.sum()), n_cap_dung=int(ok.sum()),
        ti_le_hong_a=bootstrap_ci(fa, "trung_binh", B, muc, seed + 5),
        ti_le_hong_b=bootstrap_ci(fb, "trung_binh", B, muc, seed + 6),
        chenh_ti_le_hong=bootstrap_ci(fa - fb, "trung_binh", B, muc, seed + 7),
        iqm_a=bootstrap_ci(a[ok], "iqm", B, muc, seed), iqm_b=bootstrap_ci(b[ok], "iqm", B, muc, seed + 1),
        phan_vi_a=phan_vi(a[ok]), phan_vi_b=phan_vi(b[ok]),
        tb_d=bootstrap_ci(d, "trung_binh", B, muc, seed + 2), iqm_d=bootstrap_ci(d, "iqm", B, muc, seed + 3),
        sd_d=float(np.std(d, ddof=1)) if len(d) > 1 else np.nan, d=d, cap_dung=ok,
        p_tot_hon=bootstrap_ci(s, "trung_binh", B, muc, seed + 4),
    )


# ------------------------------------------------------------------------------------------------- power analysis
def _z(muc):
    return float(norm.ppf(0.5 + muc / 2))


def so_lan_cho_do_rong(sd, nua_do_rong, muc=0.95):
    """Số mẫu n để CI mức muc (xấp xỉ chuẩn) của trung bình có nửa độ rộng ≤ nua_do_rong: n = ⌈(z·sd/h)²⌉."""
    if not np.isfinite(sd) or nua_do_rong <= 0:
        return None
    return max(int(np.ceil((_z(muc) * sd / nua_do_rong) ** 2)), 2)


def sd_can_tren(sd, n, muc=0.8):
    """Cận trên một phía (mức muc) của độ lệch chuẩn ước lượng từ n mẫu thí điểm, theo phân bố χ² của phương sai mẫu
    (giả thiết chuẩn). Dùng để n tính từ thí điểm nhỏ không quá lạc quan."""
    return float(sd * np.sqrt((n - 1) / chi2.ppf(1 - muc, n - 1)))


def so_lan_theo_bootstrap(nua_do_rong_thi_diem, n_thi_diem, nua_do_rong):
    """Ngoại suy n từ nửa độ rộng CI bootstrap thí điểm, giả thiết độ rộng giảm theo 1/√n (dùng được cho IQM)."""
    if not np.isfinite(nua_do_rong_thi_diem) or nua_do_rong <= 0:
        return None
    return max(int(np.ceil(n_thi_diem * (nua_do_rong_thi_diem / nua_do_rong) ** 2)), 2)


def so_lan_phat_hien(sd, hieu_ung, alpha=0.05, luc=0.8):
    """Số cặp n (xấp xỉ chuẩn, kiểm định hai phía mức alpha) để phát hiện chênh lệch trung bình ghép cặp |hieu_ung|
    với lực luc: n = ⌈((z_{1−α/2} + z_luc)·sd/|δ|)²⌉. Trả về None khi hiệu ứng bằng 0."""
    if not np.isfinite(sd) or hieu_ung == 0 or not np.isfinite(hieu_ung):
        return None
    return max(int(np.ceil(((_z(1 - alpha) + float(norm.ppf(luc))) * sd / abs(hieu_ung)) ** 2)), 2)
