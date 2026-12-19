"""Gió đo thật (Issue #1 mục 3; phương án P5 "phát lại chuỗi đo" và P3 "khớp Dryden từ dữ liệu" trong docs/GIO.md mục C).

Ba việc:
1. doc_csv: đọc chuỗi đo một điểm (cột t_s, u_m_s; có thể thêm v_m_s, w_m_s).
2. khop_dryden: tính thống kê và khớp tham số Dryden kênh dọc theo hai cách:
     - thang tích phân: T = ∫ R(τ) dτ tới lần đầu R cắt 0, L = U·T (giả thiết Taylor "đóng băng");
     - khớp phổ: bình phương tối thiểu trên log của phổ Welch một phía với phổ Dryden dọc đổi sang tần số thời gian
           S(f) = 4 σ² (L/U) / [1 + (2π f L/U)²],     ∫0^∞ S df = σ²
       (từ Φu(Ω) = σ² (2L/π) / [1 + (LΩ)²] của MIL-F-8785C, bài 113, với ω = UΩ, f = ω/2π; nhóm tự đổi).
3. ChuoiGio / phat_lai: dựng gió cho sim.kich_ban.chay từ một chuỗi đo. Giả thiết Taylor: chuỗi đo ở một điểm cố định
   với gió trung bình U là ảnh của trường gió đi qua với tốc độ U; máy bay bay với tốc độ khí V nên đi qua cùng cấu trúc
   nhanh hơn U/V lần: máy bay ở thời điểm t gặp giá trị đo ở thời điểm t_do = t0 + t·V/U. V cố định trong một lần chạy
   (như bộ lọc Dryden của sim/gio.py). Chuỗi hết thì nối bản đảo chiều thời gian (phản chiếu), để không có bước nhảy.
   Chỉ dùng phần dao động (trừ xu hướng tuyến tính), gió trung bình không đưa vào, để so được với Dryden (trung bình 0).
   Kênh dọc của chuỗi đo đặt vào trục thân x (như Dryden kênh u: coi máy bay bay dọc hướng gió trung bình).
"""
import numpy as np
from scipy import optimize, signal, stats


def doc_csv(path):
    """dict: t, fs, u (và v, w nếu có) dạng mảng numpy."""
    d = np.genfromtxt(path, delimiter=",", names=True)
    t = np.asarray(d["t_s"], float)
    ra = dict(t=t, fs=1.0 / float(np.median(np.diff(t))), u=np.asarray(d["u_m_s"], float))
    for k in ("v", "w"):
        if f"{k}_m_s" in d.dtype.names:
            ra[k] = np.asarray(d[f"{k}_m_s"], float)
    return ra


def pho_dryden_u(f, sigma, L, U):
    """Phổ một phía theo tần số f [Hz] của Dryden kênh dọc, quan sát ở điểm cố định với gió trung bình U."""
    a = L / U
    return 4.0 * sigma ** 2 * a / (1.0 + (2 * np.pi * f * a) ** 2)


def thang_tich_phan(x, dt):
    """Thang thời gian tích phân T [s]: tích phân hàm tự tương quan tới lần đầu cắt 0."""
    x = np.asarray(x, float) - np.mean(x)
    n = len(x)
    F = np.fft.rfft(x, 2 * n)
    ac = np.fft.irfft(F * np.conj(F))[:n] / np.arange(n, 0, -1)
    ac = ac / ac[0]
    k0 = int(np.argmax(ac <= 0)) if np.any(ac <= 0) else n
    return float(np.trapezoid(ac[:k0], dx=dt)), k0 * dt


def khop_dryden(u, fs, f_khop=(0.005, 0.1), nperseg=8192):
    """Thống kê chuỗi dọc u và tham số Dryden khớp. f_khop: dải tần [Hz, khung đo] dùng để khớp phổ (chọn tránh
    dải bị cảm biến làm suy giảm, xem docs/GIO_DO.md). Trả về dict."""
    u = np.asarray(u, float)
    U = float(np.mean(u))
    x = signal.detrend(u, type="linear")
    T, t0 = thang_tich_phan(x, 1.0 / fs)
    f, S = signal.welch(x, fs=fs, nperseg=min(nperseg, len(x)))
    m = (f >= f_khop[0]) & (f <= f_khop[1])

    def sai(p):
        s, L = np.exp(p)
        return np.log(pho_dryden_u(f[m], s, L, U)) - np.log(S[m])

    p0 = np.log([np.std(x), max(U * T, 1.0)])
    kq = optimize.least_squares(sai, p0)
    s_pho, L_pho = np.exp(kq.x)
    return dict(U=U, sigma=float(np.std(x)), TI=float(np.std(x) / U), lech=float(stats.skew(x)),
                nhon=float(stats.kurtosis(x)), T=T, t_cat_0=t0, L_tich_phan=U * T,
                sigma_pho=float(s_pho), L_pho=float(L_pho), f=f, S=S, f_khop=f_khop)


def khop_loc(k, f_dai=(0.005, 2.0)):
    """Tần số cắt f_c [Hz, khung đo] của bộ lọc thông thấp bậc một sao cho phổ Dryden (khớp phổ, k từ khop_dryden)
    qua bộ lọc khớp phổ đo trên dải f_dai: S_do ≈ S_Dryden / [1 + (f/f_c)²]. Dùng để kiểm giả thuyết chuỗi đo thiếu năng
    lượng tần cao (ví dụ do quán tính của phong kế chén: hằng số quãng đường d = U / (2π f_c))."""
    f, S = k["f"], k["S"]
    m = (f >= f_dai[0]) & (f <= f_dai[1])
    S0 = pho_dryden_u(f[m], k["sigma_pho"], k["L_pho"], k["U"])

    def sai(p):
        return np.log(S0 / (1 + (f[m] / np.exp(p[0])) ** 2)) - np.log(S[m])

    fc = float(np.exp(optimize.least_squares(sai, [np.log(0.3)]).x[0]))
    return fc, k["U"] / (2 * np.pi * fc)


def loc_thong_thap(x, dt, fc):
    """Lọc thông thấp bậc một rời rạc chính xác (bất biến bước) cho mảng x, tần số cắt fc [Hz]."""
    a = np.exp(-2 * np.pi * fc * dt)
    return signal.lfilter([1 - a], [1, -a], x, zi=[a * x[0]])[0]


class ChuoiGio:
    """Gió cho sim.kich_ban.chay từ một mảng có sẵn roi (N x 3, trục thân u, v, w) lấy mẫu dt: g(t) -> (wind_ned, gust_body).
    Cùng giao diện với sim.gio.Gio."""

    def __init__(self, roi, dt, ten=""):
        self.roi, self.dt, self.ten = np.asarray(roi, float), dt, ten
        self.wind_ned = np.zeros(3)

    def __call__(self, t):
        k = min(int(round(t / self.dt)), len(self.roi) - 1)
        return self.wind_ned, self.roi[k].copy()


def _phan_chieu(x, n):
    """Kéo dài x tới n mẫu bằng cách nối bản đảo chiều thời gian: x, x đảo, x, ..."""
    out = [x]
    k = len(x)
    lat = True
    while k < n:
        out.append(x[::-1] if lat else x)
        k += len(x)
        lat = not lat
    return np.concatenate(out)[:n]


def phat_lai(do, V=25.0, Tend=200.0, dt=0.01, t0=0.0, dao_chieu=False):
    """ChuoiGio phát lại chuỗi đo do (kết quả doc_csv) cho máy bay bay với tốc độ khí V, bắt đầu ở giây t0 của chuỗi.
    dao_chieu=True: phát chuỗi theo chiều thời gian ngược (một mẫu khác có cùng phổ)."""
    U = float(np.mean(do["u"]))
    tt = np.arange(int(round(Tend / dt)) + 1) * dt
    t_do = t0 + tt * V / U
    roi = np.zeros((len(tt), 3))
    n_can = int(np.ceil(t_do[-1] * do["fs"])) + 2
    for j, k in enumerate(("u", "v", "w")):
        if k not in do:
            continue
        x = signal.detrend(do[k], type="linear")
        if dao_chieu:
            x = x[::-1]
        x = _phan_chieu(x, max(n_can, len(x)))
        roi[:, j] = np.interp(t_do, np.arange(len(x)) / do["fs"], x)
    return ChuoiGio(roi, dt, ten=f"đo, V = {V:g} m/s" + (", đảo chiều" if dao_chieu else ""))
