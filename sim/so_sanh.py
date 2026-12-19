"""So sánh ghép cặp một biến thể với bộ mốc trên cùng các chuỗi gió (Issue #1 mục 4, dùng ở scripts/so_sanh_y_tuong.py).

Thiết kế: mỗi chuỗi gió (mức, seed) chạy cả bộ mốc lẫn biến thể, nên chênh lệch d = biến thể − bộ mốc của từng cặp
đã loại phần biến động do gió. Với mỗi chỉ tiêu của sim.kich_ban.chi_tieu:
    - trung vị và [nhỏ nhất – lớn nhất] của d qua các cặp hợp lệ;
    - số cặp biến thể tốt hơn / xấu hơn theo HUONG;
    - p của kiểm định dấu-hạng Wilcoxon hai phía trên d (không giả thiết phân bố chuẩn), hiệu chỉnh Holm trên các
      chỉ tiêu có xếp hạng (nhiều chỉ tiêu cùng lúc thì một số sẽ "có ý nghĩa" do ngẫu nhiên nếu không hiệu chỉnh).
Kết luận một chỉ tiêu: "tốt hơn" / "xấu hơn" khi p (Holm) < ALPHA và trung vị d khác 0 theo hướng tương ứng;
ngược lại "chưa khác rõ".

Cặp không hợp lệ (bị loại khỏi thống kê, đếm riêng): một trong hai lần chạy mất kiểm soát (log bị cắt) hoặc HỎNG
(vượt giới hạn datasheet mức "hong", khi đã có sim/kiem_gioi_han.py).
"""
import numpy as np
from scipy.stats import wilcoxon

ALPHA = 0.05

# Hướng tốt của từng chỉ tiêu: -1 nhỏ hơn là tốt, +1 lớn hơn là tốt, 0 không xếp hạng (chỉ báo số).
HUONG = {
    "RMS sai số độ cao (m)": -1,
    "RMS sai số tốc độ (m/s)": -1,
    "dao động độ cao đỉnh-đỉnh, đoạn ổn định (m)": -1,
    "dao động q đỉnh-đỉnh, đoạn ổn định (độ/s)": -1,
    "dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W)": -1,
    "|de| lớn nhất (độ)": -1,
    "|lệnh de| lớn nhất (độ)": -1,
    "thời gian ở giới hạn góc cánh lái độ cao (s)": -1,
    "thời gian ở giới hạn tốc độ cánh lái độ cao (s)": -1,
    "thời gian ở giới hạn tốc độ ga (s)": -1,
    "thời gian ga bị cắt do nguồn (s)": -1,
    "thời gian góc tấn ngoài bao bay (s)": -1,
    "|theta| lớn nhất (độ)": 0,               # phụ thuộc quỹ đạo bay, không tốt/xấu tự thân
    "thời gian nguồn không cấp đủ tải (s)": -1,
    "H2 đã dùng (g)": -1,
    "SOC cuối": +1,
    # chi_tieu_them (khi rẽ, cánh liệng)
    "thời gian ở giới hạn góc cánh liệng (s)": -1,
    "thời gian ở giới hạn tốc độ cánh liệng (s)": -1,
    "|phi| lớn nhất (độ)": 0,                 # giới hạn lệnh 45°; lớn hơn chưa chắc xấu
    "độ cao thấp hơn lệnh lớn nhất khi rẽ (m)": -1,
    "thời gian rẽ tới hướng mới ±5° (s)": -1,
}
T_RE = 140.0          # lúc bắt đầu rẽ của nhiệm vụ chuẩn (sim/kich_ban.py)
KHONG_SO_SANH = {"mất kiểm soát (s)"}       # dùng để xét cặp hợp lệ, không thống kê


def chi_tieu_them(L, lenh, t_re=T_RE):
    """Chỉ tiêu bổ sung cho cánh liệng và đoạn rẽ (sim.kich_ban.chi_tieu chưa có). lenh: lệnh gốc của nhiệm vụ."""
    t = L["t"]
    dt = t[1] - t[0]
    s = t >= t_re
    chi_moi = lenh(t[-1])["chi"]
    lech = np.degrees(np.abs(np.arctan2(np.sin(L["chi"] - chi_moi), np.cos(L["chi"] - chi_moi))))
    toi = np.nonzero(s & (lech < 5.0))[0]
    return {
        "thời gian ở giới hạn góc cánh liệng (s)": float(np.sum(L["sat_a"]) * dt),
        "thời gian ở giới hạn tốc độ cánh liệng (s)": float(np.sum(L["rate_a"]) * dt),
        "|phi| lớn nhất (độ)": float(np.degrees(np.max(np.abs(L["phi"])))),
        "độ cao thấp hơn lệnh lớn nhất khi rẽ (m)": float(max(0.0, np.max(L["h_c"][s] - L["h"][s]))) if s.any() else np.nan,
        "thời gian rẽ tới hướng mới ±5° (s)": float(t[toi[0]] - t_re) if len(toi) else np.nan,
    }


def holm(p):
    """Hiệu chỉnh Holm–Bonferroni cho mảng p (giữ nguyên thứ tự)."""
    p = np.asarray(p, float)
    m = len(p)
    if m == 0:
        return p
    thu_tu = np.argsort(p)
    q = np.empty(m)
    chay = 0.0
    for r, i in enumerate(thu_tu):
        chay = max(chay, min(1.0, (m - r) * p[i]))
        q[i] = chay
    return q


def _p_wilcoxon(d):
    d = np.asarray(d, float)
    if len(d) == 0 or np.all(d == 0):
        return 1.0
    try:
        return float(wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)
    except ValueError:           # quá ít cặp khác 0
        return 1.0


def ghep_cap(moc, bt, hop_le, huong=None):
    """moc, bt: danh sách dict chỉ tiêu (cùng thứ tự cặp). hop_le: danh sách bool cho từng cặp.
    Trả về danh sách dict theo từng chỉ tiêu: chi_tieu, huong, moc_tv, bt_tv, d_tv, d_min, d_max, tot, xau,
    bang, p, p_holm, ket_luan."""
    huong = HUONG if huong is None else huong
    idx = [i for i, h in enumerate(hop_le) if h]
    hang = []
    for k in moc[0]:
        if k in KHONG_SO_SANH:
            continue
        a = np.array([moc[i][k] for i in idx], float)
        b = np.array([bt[i][k] for i in idx], float)
        d = b - a
        ok = np.isfinite(d)
        a, b, d = a[ok], b[ok], d[ok]
        h = huong.get(k, 0)
        r = dict(chi_tieu=k, huong=h, n=len(d),
                 moc_tv=float(np.median(a)) if len(a) else np.nan, bt_tv=float(np.median(b)) if len(b) else np.nan,
                 d_tv=float(np.median(d)) if len(d) else np.nan, d_min=float(d.min()) if len(d) else np.nan,
                 d_max=float(d.max()) if len(d) else np.nan,
                 tot=int(np.sum(h * d > 0)) if h else None, xau=int(np.sum(h * d < 0)) if h else None,
                 bang=int(np.sum(d == 0)), p=_p_wilcoxon(d) if h else None)
        hang.append(r)
    co_hang = [r for r in hang if r["huong"]]
    for r, q in zip(co_hang, holm([r["p"] for r in co_hang])):
        r["p_holm"] = float(q)
        if q < ALPHA and r["huong"] * r["d_tv"] > 0:
            r["ket_luan"] = "tốt hơn"
        elif q < ALPHA and r["huong"] * r["d_tv"] < 0:
            r["ket_luan"] = "xấu hơn"
        else:
            r["ket_luan"] = "chưa khác rõ"
    for r in hang:
        r.setdefault("p_holm", None)
        r.setdefault("ket_luan", "không xếp hạng")
    return hang


def ket_luan_chung(hang):
    """Một dòng kết luận cho cả biến thể, từ kết luận từng chỉ tiêu."""
    tot = [r["chi_tieu"] for r in hang if r["ket_luan"] == "tốt hơn"]
    xau = [r["chi_tieu"] for r in hang if r["ket_luan"] == "xấu hơn"]
    if tot and not xau:
        return "tốt hơn bộ mốc", tot, xau
    if xau and not tot:
        return "xấu hơn bộ mốc", tot, xau
    if tot and xau:
        return "đánh đổi", tot, xau
    return "chưa khác rõ bộ mốc", tot, xau
