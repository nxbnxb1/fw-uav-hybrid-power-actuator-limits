"""BẢN NHÁP. Thí nghiệm T2: quét mức hung hăng của lệnh ("liều") × mức gió, vẽ đường liều–đáp ứng.

Mục đích: một phần câu hỏi Q1 và giả thuyết H1 (docs/MUC_DICH.md mục 3, 4): hại khi chạm giới hạn cơ cấu chấp hành
có tăng theo mức hung hăng của lệnh và theo mức gió không. Khuôn theo bài [111] (docs/tom_tat/111.md): lưới mức hung
hăng của lệnh; đánh dấu lệnh nào đòi vượt giới hạn bằng cách chạy cùng bộ điều khiển đã bỏ ràng buộc; vẽ chỉ tiêu hỏng
theo mức hung hăng. Chỉ tiêu r_sat theo định nghĩa của bài [115] (docs/tom_tat/115.md, Eq. 62).

Thiết lập mặc định:
- Mô hình đầy đủ HybridUAV(gioi_han_nguon=True) (= V5 của T1). Bộ mốc BM Ch. 6 có chống bão hòa tích phân, ωn = 9 rad/s
  (docs/THI_NGHIEM.md: ωn = 15 tự dao động ở 30 m/s do trễ servo; ωn = 9 có dự trữ ≥ 51°/6,8 dB trong 22,3–30 m/s ở
  trễ 0,046 s). Quản lý năng lượng: chia tần số tạm thời (sim/powertrain.py), như mọi thí nghiệm khác.
- Bắt đầu bay bằng trim 25 m/s, 100 m. Tại t = 10 s đổi MỘT lệnh, hai lệnh còn lại giữ giá trị ban đầu; chạy 150 s.
  Nhiệm vụ viết ngay trong script này (hàm lenh), dùng lại sim/kich_ban.chay và chi_tieu, không sửa sim/kich_ban.py.
- Ba trục liều, quét riêng từng trục:
      dh   bậc độ cao Δh [m]          25, 50, 100, 150, 200
      dva  bậc tốc độ ΔVa [m/s]       −3, −2, −1, 3, 5, 7
      re   tốc độ rẽ lệnh ω [độ/s]    5, 10, 15, 20, 25  (lệnh hướng χ_c tăng đều với tốc độ ω trong 30 s rồi giữ)
  Lý do từng khoảng: LY_DO_KHOANG bên dưới (chép vào results/T2.md).
- Mức gió (sim/gio.py): "khong" và "mil_vua", seed 1. Cùng chuỗi gió cho mọi liều (ghép cặp).
- "Bộ bỏ giới hạn": cùng bộ điều khiển trên mô hình bỏ giới hạn góc, tốc độ, trễ cánh lái, tốc độ ga và nguồn cắt ga
  (= V0 của T1; ga vẫn trong 0..1). Chạy không gió; thêm dưới gió với --bo-gioi-han-co-gio. Theo khuôn [111], lệnh "đòi vượt
  giới hạn" nếu trong lần chạy này góc cánh lái vượt 27,5°, ga chạm 1 hoặc nguồn không cấp đủ tải. Tốc độ lệch cần
  thiết ghi riêng, không dùng để phân loại: lệnh bậc đi qua vòng tỉ lệ luôn đòi tốc độ lệch rất lớn trong một bước.

Chạy:
    python scripts/thi_nghiem_T2.py                    # mặc định: 16 liều × (2 mức gió + bỏ giới hạn) = 48 lần chạy
    python scripts/thi_nghiem_T2.py --muc khong mil_nhe mil_vua mil_manh --seeds 1 2 3 4 5 --jobs 4 --ra results/T2_lon
    python scripts/thi_nghiem_T2.py --bo-gioi-han-co-gio   # chạy thêm bộ bỏ giới hạn dưới gió (để tách phần hại do gió)
    python scripts/thi_nghiem_T2.py --chi-bao-cao      # vẽ lại hình và bảng từ <ra>.json, không chạy lại mô phỏng
    python scripts/thi_nghiem_T2.py --dh --re --dva -3 -2 -1 --bo-gioi-han-co-gio --tiep
                                                       # chỉ chạy thêm các lần còn thiếu, gộp vào <ra>.json
Ghi: <ra>.json (chỉ tiêu của mọi lần chạy), <ra>.md, <ra>.png; mặc định <ra> = results/T2.
"""
import argparse
import json
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts import kieu_hinh
from sim.model import HybridUAV
from sim.kich_ban import chay, chi_tieu
from sim.gio import MUC as MUC_GIO, Gio
from sim.trim import trim
from sim.kiem_gioi_han import kiem

VA0, H0, T_LENH, T_RE = 25.0, 100.0, 10.0, 30.0     # trạng thái đầu, lúc đổi lệnh, thời gian lệnh rẽ đều
DT, WN_TH, TEND = 0.01, 9.0, 150.0
VO_HAN = {"actuators.delta_max_deg": 1e3, "actuators.rate_max_deg_s": 1e6, "actuators.delay_servo": 0.0,
          "actuators.throttle_slew": 1e6}            # giống V0 của scripts/thi_nghiem_T1.py

TRUC = {
    "dh": dict(ten="Bậc độ cao Δh", dv="m", mac_dinh=[25, 50, 100, 150, 200]),
    "dva": dict(ten="Bậc tốc độ ΔVa", dv="m/s", mac_dinh=[-3, -2, -1, 3, 5, 7]),
    "re": dict(ten="Tốc độ rẽ lệnh ω", dv="độ/s", mac_dinh=[5, 10, 15, 20, 25]),
}
LY_DO_KHOANG = {
    "dh": "SIÊU THAM SỐ [25, 200] m. Không có nguồn cho độ lớn bậc độ cao điển hình. Giữa khoảng là bậc 100 m của nhiệm "
          "vụ chuẩn (sim/kich_ban.py). Đầu trên 200 m: lần thử nhanh trong docs/THI_NGHIEM.md đã thấy ga bị nguồn cắt "
          "37–51 s với lệnh leo 100–200 m. Đầu dưới 25 m để thấy liều nhỏ có còn chạm giới hạn hay không.",
    "dva": "[−3, +7] m/s quanh 25 m/s, tức 22–32 m/s. Cận dưới: trim dưới khoảng 22,3 m/s cần cánh lái độ cao quá "
           "27,5° (docs/MODEL.md mục 2.4; script tính bằng chia đôi trên sim/trim.py được {V_TRIM} m/s), nên 22 m/s là "
           "lệnh bất khả thi ngay cả khi bay bằng. +5 m/s là bước 25→30 m/s "
           "của nhiệm vụ chuẩn. Cận trên: trim ở 32 m/s cần ga ≈ 1 (cột trim trong bảng dưới, do script tính).",
    "re": "SIÊU THAM SỐ [5, 25] độ/s, rẽ đều 30 s. Rẽ phối hợp không gió: tan φ = ω·V/g. Đầu dưới 5 độ/s (φ ≈ 12,5°) "
          "là rẽ nhẹ, không có nguồn. Đầu trên: ở 25 m/s, giới hạn nghiêng 45° (bao bay F1, docs/LUA_CHON.md) cho ω lớn "
          "nhất ≈ 22,5 độ/s, nên 25 độ/s là lệnh vượt bao bay. Thời gian rẽ 30 s cũng là SIÊU THAM SỐ (chọn để mọi liều "
          "có cùng thời gian chịu tải, không có nguồn).",
}
TEN_MUC = {"khong": "không gió", "bm_nhe": "BM nhẹ", "bm_vua": "BM vừa", "mil_nhe": "MIL nhẹ", "mil_vua": "MIL vừa",
           "mil_manh": "MIL mạnh"}
# Số thứ tự màu và ký hiệu điểm trong scripts/kieu_hinh.py của từng mức gió, cố định (không theo thứ tự chọn)
SO_MUC = {"khong": 0, "mil_vua": 1, "mil_nhe": 2, "mil_manh": 3, "bm_nhe": 5, "bm_vua": 6}

K_CL = "cánh lái (độ cao hoặc liệng) ở giới hạn góc hoặc tốc độ (s)"
K_PW = "thời gian ga bị cắt do nguồn (s)"
K_RMS = {"dh": "RMS sai số độ cao (m)", "dva": "RMS sai số tốc độ (m/s)", "re": "RMS sai số hướng (độ)"}
K_SUT = "sụt độ cao dưới mức ban đầu 100 m (m)"
K_VMIN = "Va nhỏ nhất sau lệnh (m/s)"
K_RSAT = "r_sat sau lệnh, mọi kênh (%)"
K_MKS = "mất kiểm soát (s)"
K_HONG_DS = "HỎNG datasheet (số mục)"
K_CB_DS = "cảnh báo datasheet (số mục)"
BBGH = "[bỏ giới hạn] "


def lenh(truc, lieu):
    """Lệnh (h, Va, χ) theo thời gian cho một liều trên một trục; các lệnh khác giữ giá trị ban đầu."""
    if truc == "dh":
        return lambda t: dict(h=H0 + (lieu if t >= T_LENH else 0.0), Va=VA0, chi=0.0)
    if truc == "dva":
        return lambda t: dict(h=H0, Va=VA0 + (lieu if t >= T_LENH else 0.0), chi=0.0)
    w = np.radians(lieu)
    return lambda t: dict(h=H0, Va=VA0, chi=w * min(max(t - T_LENH, 0.0), T_RE))


def doan_dai_nhat(mask, dt):
    """Đoạn liên tục dài nhất mask = True [s] ([115] có báo "đoạn cắt liên tục dài nhất")."""
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best * dt


def chi_tieu_them(L, lh):
    """Chỉ tiêu bổ sung cho chi_tieu của sim/kich_ban.py."""
    dt = L["t"][1] - L["t"][0]
    sau = L["t"] >= T_LENH
    b = {k: L[k] > 0.5 for k in ("sat_e", "rate_e", "sat_a", "rate_a", "rate_t", "pwr_lim")}
    cl = b["sat_e"] | b["rate_e"] | b["sat_a"] | b["rate_a"]
    bat_ky = cl | b["rate_t"] | b["pwr_lim"]
    chi_c = np.array([lh(t)["chi"] for t in L["t"]])
    e_chi = np.arctan2(np.sin(chi_c - L["chi"]), np.cos(chi_c - L["chi"]))
    return {
        K_CL: float(np.sum(cl) * dt),
        "đoạn liên tục dài nhất cánh lái ở giới hạn (s)": doan_dai_nhat(cl, dt),
        "thời gian ở giới hạn góc cánh lái liệng (s)": float(np.sum(b["sat_a"]) * dt),
        "thời gian ở giới hạn tốc độ cánh lái liệng (s)": float(np.sum(b["rate_a"]) * dt),
        K_RSAT: float(100 * np.mean(bat_ky[sau])) if sau.any() else float("nan"),
        K_SUT: float(max(0.0, H0 - np.min(L["h"]))),
        K_VMIN: float(np.min(L["Va"][sau])) if sau.any() else float("nan"),
        "RMS sai số hướng (độ)": float(np.degrees(np.sqrt(np.mean(e_chi ** 2)))),
        "|phi| lớn nhất (độ)": float(np.degrees(np.max(np.abs(L["phi"])))),
    }


def doi_vuot(L, P):
    """Với lần chạy của bộ bỏ giới hạn: lệnh đòi cơ cấu chấp hành vượt giới hạn thật bao nhiêu, bao lâu."""
    dt = L["t"][1] - L["t"][0]
    dmax, rmax = P["delta_max_deg"], P["rate_max_deg_s"]
    de, da = np.degrees(L["de"]), np.degrees(L["da"])
    r_e, r_a = np.abs(np.diff(de)) / dt, np.abs(np.diff(da)) / dt
    r_t = np.abs(np.diff(L["dt_app"])) / dt
    return {
        BBGH + "|de| lớn nhất cần (độ)": float(np.max(np.abs(de))),
        BBGH + "thời gian |de| vượt giới hạn góc (s)": float(np.sum(np.abs(de) > dmax) * dt),
        BBGH + "|da| lớn nhất cần (độ)": float(np.max(np.abs(da))),
        BBGH + "thời gian |da| vượt giới hạn góc (s)": float(np.sum(np.abs(da) > dmax) * dt),
        BBGH + "thời gian tốc độ de vượt giới hạn (s)": float(np.sum(r_e > rmax) * dt),
        BBGH + "thời gian tốc độ da vượt giới hạn (s)": float(np.sum(r_a > rmax) * dt),
        BBGH + "thời gian ga = 1 (s)": float(np.sum(L["dt_app"] >= P["throttle_max"] - 1e-9) * dt),
        BBGH + "thời gian tốc độ ga vượt giới hạn (s)": float(np.sum(r_t > P["throttle_slew"]) * dt),
        BBGH + "thời gian nguồn không cấp đủ tải (s)": float(np.sum(L["short"] > 1e-6) * dt),
    }


def mot_lan(viec):
    """Một lần mô phỏng. viec = (truc, lieu, muc, seed, kieu, tend); kieu = "day_du" hoặc "bo_gioi_han".
    Đồng thời chạy kiểm tra giới hạn datasheet (sim.kiem_gioi_han.kiem) và lưu số mục HỎNG/cảnh báo vào chi_tieu."""
    truc, lieu, muc, seed, kieu, tend = viec
    warnings.simplefilter("ignore")
    P_that = HybridUAV(dt=DT).P
    m = (HybridUAV(dt=DT, overrides=VO_HAN, gioi_han_nguon=False) if kieu == "bo_gioi_han"
         else HybridUAV(dt=DT, gioi_han_nguon=True))
    g = Gio(muc, Tend=tend, dt=DT, seed=seed, V=VA0, h_ref=H0)
    lh = lenh(truc, lieu)
    L, info = chay(m, lenh=lh, Tend=tend, Va0=VA0, h0=H0, gio=g, wn_th=WN_TH)
    ct = chi_tieu(L, info, doan_on_dinh=(tend - 20.0, tend))
    ct.update(chi_tieu_them(L, lh))
    vp = kiem(L)
    ct[K_HONG_DS] = len(vp.hong)
    ct[K_CB_DS] = len(vp.canh_bao)
    hong_datasheet = bool(vp.hong)
    if kieu == "bo_gioi_han":
        ct.update(doi_vuot(L, P_that))
    return dict(truc=truc, lieu=lieu, muc=muc, seed=seed, kieu=kieu,
                hong_datasheet=hong_datasheet, chi_tieu=ct)


def v_trim_nho_nhat():
    """Tốc độ bay bằng nhỏ nhất mà trim còn trong giới hạn góc cánh lái độ cao (chia đôi trên sim/trim.py)."""
    warnings.simplefilter("ignore")
    P = HybridUAV(dt=DT).P
    lo, hi = 18.0, VA0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if abs(np.degrees(trim(P, mid)["u"][0])) <= P["delta_max_deg"] else (mid, hi)
    return hi


def thong_tin_lieu(truc, lieu):
    """Thông tin tĩnh của một liều (do code tính): trim ở tốc độ đích, góc nghiêng cần khi rẽ."""
    warnings.simplefilter("ignore")
    P = HybridUAV(dt=DT).P
    if truc == "dh":
        return f"h đích {H0 + lieu:.0f} m"
    if truc == "dva":
        V = VA0 + lieu
        t0 = trim(P, V)
        de, ga = np.degrees(t0["u"][0]), t0["u"][3]
        ok = abs(de) <= P["delta_max_deg"] and ga <= P["throttle_max"] and t0["residual"] < 1e-6
        return f"trim {V:g} m/s: de {de:.1f}°, ga {ga:.3f}" + ("" if ok else " (vượt giới hạn)")
    phi = np.degrees(np.arctan(np.radians(lieu) * VA0 / P["g"]))
    return f"φ cần {phi:.1f}°, n = {1 / np.cos(np.radians(phi)):.2f}" + (
        " (vượt 45°)" if phi > P["phi_max_deg"] else "")


# ------------------------------------------------------------------------------------------------- tổng hợp
def gom(lan_chay, truc, lieu, muc, kieu, k):
    """Các giá trị (qua các seed) của chỉ tiêu k cho một ô; chuỗi "-" của "mất kiểm soát" giữ nguyên."""
    return [r["chi_tieu"].get(k) for r in lan_chay
            if r["truc"] == truc and r["lieu"] == lieu and r["muc"] == muc and r["kieu"] == kieu]


def trung_vi(vals):
    v = [x for x in vals if not isinstance(x, str) and x is not None]
    return float(np.median(v)) if v else float("nan")


def so(x, nd=2):
    if isinstance(x, str):
        return x
    if x is None or not np.isfinite(x):
        return "–"
    return f"{x:.{nd}f}" if abs(x) < 1e4 else f"{x:.3g}"


def o_bang(vals, nd=2):
    """Trung vị [nhỏ nhất – lớn nhất] khi có nhiều seed (như scripts/thu_gio.py)."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return "–"
    if any(isinstance(v, str) for v in vals):
        mk = [v for v in vals if not isinstance(v, str)]
        return (so(mk[0], 1) if len(vals) == 1 else f"{len(mk)}/{len(vals)} lần") if mk else "-"
    v = np.array(vals, float)
    if len(v) == 1 or np.ptp(v) == 0:
        return so(float(v[0]), nd)
    return f"{so(float(np.median(v)), nd)} [{so(float(v.min()), nd)}–{so(float(v.max()), nd)}]"


def kha_thi(lan_chay, truc, lieu, muc="khong"):
    """Theo khuôn [111]: lệnh đòi vượt giới hạn biên độ (góc cánh lái, ga = 1, nguồn) trong lần chạy của bộ bỏ giới
    hạn ở mức gió muc. Trả về (True/False/None, mô tả, danh sách loại giới hạn bị đòi vượt)."""
    g = lambda k: trung_vi(gom(lan_chay, truc, lieu, muc, "bo_gioi_han", BBGH + k))
    if not np.isfinite(g("thời gian ga = 1 (s)")):
        return None, "chưa chạy", []
    phan, loai = [], []
    if g("thời gian |de| vượt giới hạn góc (s)") > 0:
        phan.append(f"góc de {g('|de| lớn nhất cần (độ)'):.1f}° trong {g('thời gian |de| vượt giới hạn góc (s)'):.1f} s")
    if g("thời gian |da| vượt giới hạn góc (s)") > 0:
        phan.append(f"góc da {g('|da| lớn nhất cần (độ)'):.1f}° trong {g('thời gian |da| vượt giới hạn góc (s)'):.1f} s")
    if phan:
        loai.append("góc cánh lái")
    if g("thời gian ga = 1 (s)") > 0:
        phan.append(f"ga = 1 trong {g('thời gian ga = 1 (s)'):.1f} s")
        loai.append("ga = 1")
    if g("thời gian nguồn không cấp đủ tải (s)") > 0:
        phan.append(f"nguồn thiếu {g('thời gian nguồn không cấp đủ tải (s)'):.1f} s")
        loai.append("nguồn thiếu")
    toc_do = (f"tốc độ de vượt {g('thời gian tốc độ de vượt giới hạn (s)'):.2f} s, "
              f"tốc độ ga vượt {g('thời gian tốc độ ga vượt giới hạn (s)'):.2f} s")
    return (not phan), ("khả thi" if not phan else "đòi vượt: " + "; ".join(phan)) + f" ({toc_do})", loai


def ket_qua_chinh(D):
    """Các gạch đầu dòng kết quả chính, viết từ số liệu (không gõ tay số)."""
    lc, meta = D["lan_chay"], D["meta"]
    f = lambda truc, x, m, kieu, k: trung_vi(gom(lc, truc, x, m, kieu, k))
    ds = lambda vals: ", ".join(so(v, 1) for v in vals)
    dong = []
    for truc in meta["truc"]:
        lieus, T = meta["lieu"][truc], TRUC[truc]
        if len(lieus) < 2:
            continue
        dem, bkt = {}, 0
        for x in lieus:
            loai = kha_thi(lc, truc, x)[2]
            bkt += bool(loai)
            for l in loai:
                dem[l] = dem.get(l, 0) + 1
        dd = lambda k: [f(truc, x, "khong", "day_du", k) for x in lieus]
        bb = lambda k: [f(truc, x, "khong", "bo_gioi_han", k) for x in lieus]
        hieu = [a - b for a, b in zip(dd(K_RMS[truc]), bb(K_RMS[truc]))]
        sut, sut0, vm, vm0 = dd(K_SUT), bb(K_SUT), dd(K_VMIN), bb(K_VMIN)
        i, j = int(np.nanargmax(sut)), int(np.nanargmin(vm))
        xu = lambda v: ("" if max(v) < 0.1 or min(lieus) < 0 else " (không giảm theo liều)"
                        if all(b >= a for a, b in zip(v, v[1:])) else " (có liều lớn hơn mà giá trị nhỏ hơn)")
        s = (f"**{T['ten']}** ({', '.join(f'{x:g}' for x in lieus)} {T['dv']}), không gió. Lệnh đòi vượt giới hạn "
             f"biên độ ở {bkt}/{len(lieus)} liều" + (" (" + "; ".join(f"{l}: {n} liều" for l, n in dem.items()) + ")"
                                                     if dem else "") + ". "
             f"Theo liều: cánh lái ở giới hạn {ds(dd(K_CL))} s{xu(dd(K_CL))}; ga bị nguồn cắt {ds(dd(K_PW))} s"
             f"{xu(dd(K_PW))}; {K_RMS[truc]} của mô hình đầy đủ trừ của bộ bỏ giới hạn: {ds(hieu)}. "
             + (f"Sụt độ cao lớn nhất {so(sut[i], 1)} m (liều {lieus[i]:g}), bộ bỏ giới hạn cùng liều {so(sut0[i], 1)} m; "
                if sut[i] >= 0.05 else "Không sụt dưới 100 m ở liều nào; ")
             + f"Va thấp nhất {so(vm[j], 1)} m/s (liều {lieus[j]:g}), bộ bỏ giới hạn cùng liều {so(vm0[j], 1)} m/s.")
        mks = sorted({x for x in lieus for m in meta["muc"]
                      if any(not isinstance(v, str) for v in gom(lc, truc, x, m, "day_du", K_MKS))})
        if mks:
            s += f" Mất kiểm soát (|θ| > 80°) ở liều {', '.join(f'{x:g}' for x in mks)} {T['dv']}."
        dong.append(s)
    for m in [m for m in meta["muc"] if m != "khong"]:
        o = []          # (trục, liều, Δ cánh lái ở giới hạn, Δ sụt độ cao, r_sat, thời gian giới hạn tốc độ ga)
        for truc in meta["truc"]:
            for x in meta["lieu"][truc]:
                a, b = f(truc, x, "khong", "day_du", K_CL), f(truc, x, m, "day_du", K_CL)
                if np.isfinite(a) and np.isfinite(b):
                    o.append((truc, x, b - a, f(truc, x, m, "day_du", K_SUT) - f(truc, x, "khong", "day_du", K_SUT),
                              f(truc, x, m, "day_du", K_RSAT), f(truc, x, m, "day_du", "thời gian ở giới hạn tốc độ ga (s)")))
        if not o:
            continue
        ten = lambda r: f"{TRUC[r[0]]['ten']} {r[1]:g} {TRUC[r[0]]['dv']}"
        rc, rs = max(o, key=lambda r: r[2]), max(o, key=lambda r: r[3])
        s = (f"Gió {TEN_MUC[m]} (seed {', '.join(map(str, meta['seeds']))}, cùng chuỗi gió cho mọi liều). Cánh lái ở "
             f"giới hạn lâu hơn không gió ở {sum(r[2] > 0 for r in o)}/{len(o)} liều, tăng nhiều nhất {so(rc[2], 1)} s "
             f"ở {ten(rc)}. Sụt độ cao tăng nhiều nhất ở {ten(rs)}: "
             f"{so(f(rs[0], rs[1], 'khong', 'day_du', K_SUT), 1)} → {so(f(rs[0], rs[1], m, 'day_du', K_SUT), 1)} m")
        s0 = f(rs[0], rs[1], m, "bo_gioi_han", K_SUT)
        s += (f"; bộ bỏ giới hạn dưới cùng chuỗi gió sụt {so(s0, 1)} m (không gió {so(f(rs[0], rs[1], 'khong', 'bo_gioi_han', K_SUT), 1)} m)."
              if np.isfinite(s0) else
              " (chưa chạy bộ bỏ giới hạn dưới gió ở liều này nên chưa tách được phần do giới hạn).")
        s += (f" r_sat có gió {so(min(r[4] for r in o), 0)}–{so(max(r[4] for r in o), 0)} % ở mọi liều; trong đó ga ở "
              f"giới hạn tốc độ {so(min(r[5] for r in o), 0)}–{so(max(r[5] for r in o), 0)} s.")
        dong.append(s)
    return dong


def _la_hong_ds(r):
    """True nếu lần chạy r vượt giới hạn datasheet mức HỎNG."""
    if "hong_datasheet" in r:
        return bool(r["hong_datasheet"])
    return bool(r["chi_tieu"].get(K_HONG_DS, 0))


def tong_ket_datasheet(lc):
    """Mục tổng kết kiểm tra giới hạn datasheet ở mô hình đầy đủ (tương thích ngược với JSON cũ)."""
    dd = [r for r in lc if r["kieu"] == "day_du"]
    da_kiem = [r for r in dd if "hong_datasheet" in r or K_HONG_DS in r["chi_tieu"]]
    if not da_kiem:
        return ["", "## Kiểm tra giới hạn datasheet (mô hình đầy đủ)", "",
                f"Dữ liệu `.json` chưa có trường kiểm tra giới hạn datasheet (`hong_datasheet` / `{K_HONG_DS}`) "
                "vì được tạo trước khi gắn `sim/kiem_gioi_han.py`. Chạy lại mô phỏng để ghi kiểm tra datasheet "
                "cho từng lần chạy."]
    hong = [r for r in da_kiem if _la_hong_ds(r)]
    cb = [r for r in da_kiem if (r["chi_tieu"].get(K_CB_DS) or 0) > 0]
    out = ["", "## Kiểm tra giới hạn datasheet (mô hình đầy đủ)", "",
           f"- Kiểm tra tự động bằng `sim/kiem_gioi_han.py` (bảng giới hạn: `config/gioi_han.toml`, `docs/GIOI_HAN.md`): "
           f"đã kiểm **{len(da_kiem)}/{len(dd)}** lần chạy mô hình đầy đủ.",
           f"- Số lần **HỎNG** vượt giới hạn datasheet: **{len(hong)}/{len(da_kiem)}**.",
           f"- Số lần có **cảnh báo** datasheet: **{len(cb)}/{len(da_kiem)}**."]
    if len(da_kiem) < len(dd):
        out.append(f"- Ghi chú: còn {len(dd) - len(da_kiem)} lần chạy cũ (gộp qua `--tiep`) chưa có trường kiểm tra datasheet.")
    if hong:
        out += ["",
                f"**CẢNH BÁO — KHÔNG DÙNG NHƯ KẾT QUẢ HỢP LỆ:** có **{len(hong)}/{len(da_kiem)}** lần chạy ở mô hình "
                "đầy đủ vượt giới hạn datasheet mức HỎNG (`sim/kiem_gioi_han.py`). Theo quy ước của đề tài "
                "(`docs/GIOI_HAN.md`), các lần chạy này **không được dùng như kết quả hợp lệ**:",
                "",
                "| Trục | Liều | Mức gió | Seed | HỎNG datasheet (số mục) | Cảnh báo datasheet (số mục) |",
                "|---|---|---|---|---|---|"]
        for r in hong:
            out.append(f"| {TRUC[r['truc']]['ten']} | {r['lieu']:g} {TRUC[r['truc']]['dv']} | "
                       f"{TEN_MUC.get(r['muc'], r['muc'])} | {r['seed']} | "
                       f"{r['chi_tieu'].get(K_HONG_DS, '–')} | {r['chi_tieu'].get(K_CB_DS, '–')} |")
    else:
        out.append(f"- Kết luận: **không có lần chạy nào HỎNG vượt giới hạn datasheet (0/{len(da_kiem)})** ở mô hình "
                   "đầy đủ; mọi lần chạy đều hợp lệ về giới hạn linh kiện.")
    return out


# ------------------------------------------------------------------------------------------------- báo cáo
def bao_cao(D, ra):
    lc, meta = D["lan_chay"], D["meta"]
    truc_ds, muc_ds = meta["truc"], meta["muc"]
    ten_muc = " / ".join(TEN_MUC[m] for m in muc_ds)
    md = [f"# T2: liều–đáp ứng (BẢN NHÁP, tạo bởi scripts/thi_nghiem_T2.py)", "",
          "## Mục đích",
          "Một phần câu hỏi Q1, giả thuyết H1 (docs/MUC_DICH.md mục 3–4): hại khi bộ mốc chạm giới hạn cơ cấu chấp "
          "hành có tăng theo mức hung hăng của lệnh và mức gió không. Khuôn theo [111] (docs/tom_tat/111.md): lưới mức "
          "hung hăng của lệnh, đánh dấu lệnh đòi vượt giới hạn bằng cách chạy cùng bộ điều khiển đã bỏ ràng buộc, "
          "vẽ chỉ tiêu theo mức hung hăng.", "",
          "## Thiết lập",
          f"- Mô hình đầy đủ `HybridUAV(gioi_han_nguon=True)`, dt = {DT} s. Bộ mốc BM Ch. 6 có chống bão hòa tích phân, "
          f"ωn = {WN_TH:g} rad/s (lý do: docs/THI_NGHIEM.md; ωn = 15 tự dao động ở 30 m/s do trễ servo). Quản lý năng "
          "lượng chia tần số tạm thời.",
          f"- Bay bằng trim {VA0:g} m/s, {H0:g} m. Tại t = {T_LENH:g} s đổi một lệnh, các lệnh khác giữ nguyên; chạy "
          f"{meta['tend']:g} s. Lệnh rẽ: χ_c tăng đều với tốc độ ω trong {T_RE:g} s rồi giữ.",
          f"- Mức gió: {ten_muc} (sim/gio.py, bộ lọc Dryden V = {VA0:g} m/s, h_ref = {H0:g} m); seed "
          f"{', '.join(map(str, meta['seeds']))}; cùng chuỗi gió cho mọi liều (ghép cặp).",
          "- Bộ bỏ giới hạn: cùng bộ điều khiển trên mô hình bỏ giới hạn góc, tốc độ, trễ cánh lái, tốc độ ga, nguồn "
          "cắt ga (= V0 của T1; ga vẫn 0..1). Chạy không gió ở mọi liều"
          + (" và dưới gió ở các liều trong mục “Tách phần hại do giới hạn dưới gió”" if meta.get("bo_gioi_han_co_gio")
             else "") + ". Lệnh **đòi vượt giới hạn** nếu ở lần chạy "
          "này góc cánh lái vượt 27,5°, ga chạm 1 hoặc nguồn không cấp đủ tải. Tốc độ lệch cần thiết ghi riêng, không "
          "dùng để phân loại (lệnh bậc qua vòng tỉ lệ luôn đòi tốc độ lệch rất lớn trong một bước).",
          "- Chỉ tiêu: `chi_tieu` của sim/kich_ban.py (đoạn ổn định = 20 s cuối) và thêm: cánh lái (độ cao hoặc liệng) ở "
          "giới hạn góc hoặc tốc độ; đoạn liên tục dài nhất ở giới hạn; r_sat = % thời gian sau lệnh có ít nhất một "
          "kênh (cánh lái, tốc độ ga, nguồn cắt ga) ở giới hạn ([115] Eq. 62); sụt độ cao dưới 100 m; Va nhỏ nhất "
          "sau lệnh; RMS sai số hướng.", "",
          "Khoảng liều:", ""]
    vt = f"{meta['V_trim_min']:.2f}" if meta.get("V_trim_min") else "?"
    md += [f"- {TRUC[t]['ten']} [{TRUC[t]['dv']}]: {', '.join(f'{x:g}' for x in meta['lieu'][t])}. "
           + LY_DO_KHOANG[t].replace("{V_TRIM}", vt) for t in truc_ds]
    md += ["", "## Kết quả chính (câu do script viết từ số liệu)", ""]
    md += [f"- {d}" for d in ket_qua_chinh(D)]
    md += tong_ket_datasheet(lc)
    md += ["", "## Giới hạn của bản nháp", "",
           f"- Mỗi mức gió chỉ {len(meta['seeds'])} chuỗi gió (seed {', '.join(map(str, meta['seeds']))}): kết quả có "
           "gió là một lần thử, chưa có khoảng tin cậy. Chạy nhiều seed bằng `--seeds`.",
           "- Quét từng trục riêng (một nhân tố mỗi lần), chưa quét lưới kết hợp các trục như [111].",
           "- Bộ lọc gió dùng V và h_ref cố định (sim/gio.py), trong khi liều làm đổi tốc độ và độ cao.",
           "- Chỉ một bộ mốc (A trong docs/PHUONG_AN_DIEU_KHIEN.md, chưa có lập lịch, chưa có TECS) và quản lý năng "
           "lượng tạm thời; các siêu tham số cơ cấu chấp hành ở giá trị chạy thử. Nhóm chưa chốt các mục này.",
           "- Phần hại do giới hạn tách được ở mọi liều khi không gió (so với bộ bỏ giới hạn); dưới gió chỉ ở các liều "
           "có trong mục “Tách phần hại do giới hạn dưới gió” (nếu có), các liều khác ghi số thô.",
           "- Bộ bỏ giới hạn vẫn giữ các giới hạn lệnh của bộ lái (góc chúc ngóc lệnh ±20°, góc nghiêng lệnh ±45°, "
           "ga 0..1). Khi bộ bỏ giới hạn cũng hỏng gần bằng mô hình đầy đủ, phần hại đó không do các giới hạn cơ cấu "
           "chấp hành đã mô hình (góc, tốc độ, trễ cánh lái, tốc độ ga, nguồn cắt ga). Log của sim/kich_ban.py không "
           "ghi lệnh góc chúc ngóc, góc nghiêng nên script chưa đo được thời gian các lệnh này bị cắt.",
           "- Mô phỏng không có mặt đất: “sụt độ cao” lớn hơn 100 m nghĩa là máy bay đã xuống dưới mặt đất.",
           "- Cánh lái hướng không được ghi trong log của sim/kich_ban.py nên không có trong chỉ tiêu.", ""]

    for truc in truc_ds:
        T, lieus = TRUC[truc], meta["lieu"][truc]
        md += [f"## {T['ten']} [{T['dv']}]", "",
               f"Ô có nhiều giá trị ghi theo thứ tự ở tiêu đề cột: “bỏ giới hạn” là bộ bỏ giới hạn không gió; "
               f"{ten_muc} là mô hình đầy đủ ở từng mức gió.", "",
               f"| Liều | Thông tin liều | Lệnh (bộ bỏ giới hạn, không gió) | Cánh lái ở giới hạn (s): {ten_muc} | "
               f"Ga bị nguồn cắt (s): {ten_muc} | r_sat (%): {ten_muc} | {K_RMS[truc]}: bỏ giới hạn / {ten_muc} | "
               f"Sụt độ cao (m): bỏ giới hạn / {ten_muc} | Va nhỏ nhất (m/s): bỏ giới hạn / {ten_muc} | "
               f"Mất kiểm soát (s): {ten_muc} |",
               "|---" * 10 + "|"]
        for x in lieus:
            dd = lambda k: " / ".join(o_bang(gom(lc, truc, x, m, "day_du", k), 1) for m in muc_ds)
            cg = lambda k: o_bang(gom(lc, truc, x, "khong", "bo_gioi_han", k), 1) + " / " + dd(k)
            md.append(f"| {x:g} | {meta['thong_tin'][truc][str(x)]} | {kha_thi(lc, truc, x)[1]} | {dd(K_CL)} | "
                      f"{dd(K_PW)} | {dd(K_RSAT)} | {cg(K_RMS[truc])} | {cg(K_SUT)} | {cg(K_VMIN)} | {dd(K_MKS)} |")
        md.append("")

    co_gio = sorted({(r["truc"], r["lieu"], r["muc"]) for r in lc if r["kieu"] == "bo_gioi_han" and r["muc"] != "khong"},
                    key=lambda r: (list(TRUC).index(r[0]), r[1], meta["muc"].index(r[2])))
    if co_gio:
        md += ["## Tách phần hại do giới hạn dưới gió", "",
               "Các liều đã chạy thêm bộ bỏ giới hạn dưới cùng chuỗi gió (`--bo-gioi-han-co-gio`). Ô: mô hình đầy đủ / "
               "bộ bỏ giới hạn.", "",
               "| Trục | Liều | Mức gió | Lệnh (bộ bỏ giới hạn, cùng gió) | Cánh lái ở giới hạn (s) | Ga bị nguồn cắt (s) "
               "| RMS sai số kênh được lệnh | Sụt độ cao (m) | Va nhỏ nhất (m/s) | Mất kiểm soát (s) |", "|---" * 10 + "|"]
        for truc, x, m in co_gio:
            c = lambda k: o_bang(gom(lc, truc, x, m, "day_du", k), 1) + " / " + o_bang(gom(lc, truc, x, m, "bo_gioi_han", k), 1)
            md.append(f"| {TRUC[truc]['ten']} | {x:g} {TRUC[truc]['dv']} | {TEN_MUC[m]} | {kha_thi(lc, truc, x, m)[1]} | "
                      f"{c(K_CL)} | {c(K_PW)} | {K_RMS[truc]}: {c(K_RMS[truc])} | {c(K_SUT)} | {c(K_VMIN)} | {c(K_MKS)} |")
        md.append("")

    md += ["## Phụ lục: mọi chỉ tiêu", "",
           f"Ô: {ten_muc} (mô hình đầy đủ) | bỏ giới hạn không gió"
           + (" / dưới gió" if meta.get("bo_gioi_han_co_gio") else "") + "; nhiều seed thì trung vị [nhỏ nhất – lớn nhất].", ""]
    for truc in truc_ds:
        T, lieus = TRUC[truc], meta["lieu"][truc]
        keys = list(dict.fromkeys(k for r in lc if r["truc"] == truc and r["kieu"] == "day_du" for k in r["chi_tieu"]))
        keys_bb = list(dict.fromkeys(k for r in lc if r["truc"] == truc and r["kieu"] == "bo_gioi_han"
                                     for k in r["chi_tieu"] if k.startswith(BBGH)))
        md += [f"### {T['ten']} [{T['dv']}]", "",
               "| Chỉ tiêu | " + " | ".join(f"{x:g} {T['dv']}" for x in lieus) + " |", "|---" * (len(lieus) + 1) + "|"]
        muc_bb = ["khong"] + ([m for m in muc_ds if m != "khong"] if meta.get("bo_gioi_han_co_gio") else [])
        for k in keys:
            o = []
            for x in lieus:
                a = " / ".join(o_bang(gom(lc, truc, x, m, "day_du", k)) for m in muc_ds)
                b = " / ".join(o_bang(gom(lc, truc, x, m, "bo_gioi_han", k)) for m in muc_bb)
                o.append(f"{a} \\| {b}")
            md.append(f"| {k.replace('|', chr(92) + '|')} | " + " | ".join(o) + " |")
        for k in keys_bb:
            md.append(f"| {k.replace('|', chr(92) + '|')} | " + " | ".join(
                " / ".join(o_bang(gom(lc, truc, x, m, "bo_gioi_han", k)) for m in muc_bb) for x in lieus) + " |")
        md.append("")
    lenh_ds = meta["lenh"] if isinstance(meta["lenh"], list) else [meta["lenh"]]
    md += ["Lệnh đã chạy để tạo file này: " + "; ".join(f"`{x.strip()}`" for x in lenh_ds)
           + f". Tổng {meta['so_lan']} lần mô phỏng, {meta['thoi_gian_s']:.0f} s.", ""]
    with open(ra + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    ve(D, ra)


def ve(D, ra):
    """Mỗi cột một trục liều, mỗi hàng một chỉ tiêu. Màu và ký hiệu theo mức gió. Điểm đặc, nét liền: mô hình đầy đủ. Điểm rỗng to hơn, nét
    đứt, vẽ nằm dưới: bộ bỏ giới hạn (hai bên trùng nhau thì thấy vòng rỗng bao quanh điểm đặc). Nền xám: liều mà lệnh đòi vượt giới hạn."""
    plt = kieu_hinh.ap_dung()
    lc, meta = D["lan_chay"], D["meta"]
    truc_ds, muc_ds, so_cot = meta["truc"], meta["muc"], len(meta["truc"])
    NHAN_X = {"dh": r"Bậc độ cao $\Delta h$ (m)", "dva": r"Bậc tốc độ $\Delta V_a$ (m/s)", "re": r"Tốc độ rẽ lệnh $\omega$ (°/s)"}
    O_RMS = {"dh": ("Sai số độ cao", "RMS (m)"), "dva": ("Sai số tốc độ", "RMS (m/s)"), "re": ("Sai số hướng", "RMS (°)")}
    # mỗi hàng: (trục liều -> tên ô, nhãn trục đứng, chỉ tiêu), có vẽ bộ bỏ giới hạn không
    HANG = [(lambda t: ("Cánh lái ở giới hạn", "Thời gian (s)", K_CL), False),
            (lambda t: ("Ga bị nguồn cắt", "Thời gian (s)", K_PW), False),
            (lambda t: (*O_RMS[t], K_RMS[t]), True),
            (lambda t: (f"Sụt dưới {H0:g} m", "Độ sụt (m)", K_SUT), True),
            (lambda t: ("Tốc độ nhỏ nhất", "$V_a$ (m/s)", K_VMIN), True)]
    TEN_NEN = "lệnh đòi vượt giới hạn"
    gh = dict(color=kieu_hinh.DO_GH, lw=0.8, ls=(0, (4, 2)), zorder=1.5)
    chu_gh = dict(ha="right", color=kieu_hinh.DO_GH, fontsize=7)
    fig, ax = plt.subplots(len(HANG), so_cot, figsize=(min(kieu_hinh.COT2, kieu_hinh.COT1 * so_cot), 6.4), squeeze=False, sharex="col",
                           width_ratios=[1.25 if t == "dva" else 1.0 for t in truc_ds])
    fig.subplots_adjust(wspace=0.27, hspace=0.12)
    for j, truc in enumerate(truc_ds):
        lieus = np.array(meta["lieu"][truc], float)
        kt = [kha_thi(lc, truc, x)[0] for x in meta["lieu"][truc]]
        bien = np.concatenate([[lieus[0] - (lieus[1] - lieus[0]) / 2 if len(lieus) > 1 else lieus[0] - 0.5],
                               (lieus[1:] + lieus[:-1]) / 2,
                               [lieus[-1] + (lieus[-1] - lieus[-2]) / 2 if len(lieus) > 1 else lieus[-1] + 0.5]])
        for i, (hang, co_bbgh) in enumerate(HANG):
            a, (ten, nhan, k) = ax[i, j], hang(truc)
            for n, ok in enumerate(kt):
                if ok is False:
                    a.axvspan(bien[n], bien[n + 1], color=kieu_hinh.NEN_XAM, lw=0, zorder=0, label=TEN_NEN if n == kt.index(False) else None)
            for m in (["khong"] + [m for m in muc_ds if m != "khong"]) if co_bbgh else []:
                xy = [(x, trung_vi(gom(lc, truc, x, m, "bo_gioi_han", k))) for x in meta["lieu"][truc]]
                xy = [(x, v) for x, v in xy if np.isfinite(v)]          # dưới gió chỉ có ở các liều đã chạy thêm bộ bỏ giới hạn
                if xy:
                    a.plot(*zip(*xy), color=kieu_hinh.MAU[SO_MUC[m]], ls=kieu_hinh.NET[1], lw=0.9, marker=kieu_hinh.KY_HIEU[SO_MUC[m]], ms=5.4,
                           mfc="white", mew=0.7, zorder=2, label=f"bỏ giới hạn, {TEN_MUC[m]}")
            if k == K_VMIN and meta.get("V_trim_min"):
                a.axhline(meta["V_trim_min"], **gh)
            for m in muc_ds:
                vals = [gom(lc, truc, x, m, "day_du", k) for x in meta["lieu"][truc]]
                y, mau = np.array([trung_vi(v) for v in vals]), kieu_hinh.MAU[SO_MUC[m]]
                a.plot(lieus, y, color=mau, ls="-", lw=1.1, marker=kieu_hinh.KY_HIEU[SO_MUC[m]], ms=3.2, zorder=3, label=f"đầy đủ, {TEN_MUC[m]}")
                if len(meta["seeds"]) > 1 and m != "khong":
                    lo = [np.nanmin([u for u in v if not isinstance(u, str)]) for v in vals]
                    hi = [np.nanmax([u for u in v if not isinstance(u, str)]) for v in vals]
                    a.fill_between(lieus, lo, hi, color=mau, alpha=0.15, lw=0, zorder=1)
                mk = [x for x in meta["lieu"][truc]
                      if any(not isinstance(v, str) for v in gom(lc, truc, x, m, "day_du", K_MKS))]
                for x in mk:
                    a.plot([x], [y[list(meta["lieu"][truc]).index(x)]], marker="X", ms=6.5, color=mau, mec="white", mew=0.5, zorder=4, ls="none",
                           label="mất kiểm soát" if (i == 0 and x == mk[0]) else None)
            a.margins(y=0.0)
            duoi, tren = a.get_ylim()
            cao = tren - duoi
            a.set_ylim(duoi - 0.08 * cao, tren + 0.42 * cao)             # chừa chỗ phía trên cho nhãn ô
            a.locator_params(axis="y", nbins=5)
            a.set_xlim(bien[0], bien[-1])
            a.set_xticks(lieus)
            kieu_hinh.dau_phay(a.xaxis, a.yaxis)
            kieu_hinh.nhan_trong(a, f"({chr(97 + i * so_cot + j)}) {ten}", x=0.035, nen="none")
            if j == 0 or nhan != hang(truc_ds[0])[1]:                      # chỉ hàng sai số RMS có đơn vị khác nhau giữa các cột
                a.set_ylabel(nhan)
            if k == K_VMIN and meta.get("V_trim_min") and truc == ("dva" if "dva" in truc_ds else truc_ds[-1]):
                a.text(0.985, meta["V_trim_min"] - 0.03 * cao, f"trim nhỏ nhất {meta['V_trim_min']:.1f} m/s".replace(".", ","), va="top",
                       transform=a.get_yaxis_transform(), **chu_gh)
        ax[-1, j].set_xlabel(NHAN_X[truc])
        kieu_hinh.nhan_tren(ax[0, j], NHAN_X[truc].rsplit(" (", 1)[0])           # tên cột: tên trục liều, bỏ đơn vị
    chu_giai = {}
    for a in ax.flat:
        for tay, ten in zip(*a.get_legend_handles_labels()):
            chu_giai.setdefault(ten, tay)
    if TEN_NEN in chu_giai:
        chu_giai[TEN_NEN] = chu_giai.pop(TEN_NEN)                        # ô nền xám đứng cuối chú giải
    fig.align_ylabels(ax[:, 0])
    kieu_hinh.khung(fig.legend(list(chu_giai.values()), list(chu_giai), loc="lower center", bbox_to_anchor=(0.512, 0.912),
                               ncol=min(len(chu_giai), 5 if so_cot > 1 else 2), handlelength=2.0, columnspacing=1.0, fontsize=7.0))
    kieu_hinh.luu(fig, ra + ".png")


# ------------------------------------------------------------------------------------------------- chạy
def main():
    ap = argparse.ArgumentParser(description="T2: quét liều lệnh × mức gió (BẢN NHÁP)")
    for t, T in TRUC.items():
        ap.add_argument(f"--{t}", type=float, nargs="*", default=T["mac_dinh"], help=f"{T['ten']} [{T['dv']}]")
    ap.add_argument("--muc", nargs="+", default=["khong", "mil_vua"], choices=MUC_GIO, help="mức gió (sim/gio.py)")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1], help="seed chuỗi gió (cùng cho mọi liều)")
    ap.add_argument("--tend", type=float, default=TEND, help="thời gian mỗi lần chạy [s]")
    ap.add_argument("--bo-gioi-han-co-gio", action="store_true", help="chạy thêm bộ bỏ giới hạn dưới các mức gió")
    ap.add_argument("--jobs", type=int, default=1, help="số tiến trình chạy song song")
    ap.add_argument("--ra", default=os.path.join(ROOT, "results", "T2"), help="tiền tố file kết quả")
    ap.add_argument("--chi-bao-cao", action="store_true", help="chỉ vẽ lại hình và bảng từ <ra>.json")
    ap.add_argument("--tiep", action="store_true",
                    help="đọc <ra>.json có sẵn, chỉ chạy các lần còn thiếu rồi gộp (cùng tend)")
    a = ap.parse_args()

    if a.chi_bao_cao:
        with open(a.ra + ".json", encoding="utf-8") as f:
            D = json.load(f)
        bao_cao(D, a.ra)
        print("đã ghi", a.ra + ".md", a.ra + ".png")
        return

    truc_ds = [t for t in TRUC if getattr(a, t)]
    lieu = {t: [float(x) for x in getattr(a, t)] for t in truc_ds}
    viec = []
    for t in truc_ds:
        for x in lieu[t]:
            for m in a.muc:
                for s in (a.seeds if m != "khong" else a.seeds[:1]):
                    viec.append((t, x, m, s, "day_du", a.tend))
            for m in (["khong"] + [m for m in a.muc if m != "khong"] if a.bo_gioi_han_co_gio else ["khong"]):
                for s in (a.seeds if m != "khong" else a.seeds[:1]):
                    viec.append((t, x, m, s, "bo_gioi_han", a.tend))
    cu = None
    if a.tiep and os.path.exists(a.ra + ".json"):          # chỉ chạy các lần còn thiếu, gộp vào file cũ
        with open(a.ra + ".json", encoding="utf-8") as f:
            cu = json.load(f)
        if cu["meta"]["tend"] != a.tend:
            sys.exit(f"--tiep: {a.ra}.json chạy với tend = {cu['meta']['tend']}, khác {a.tend}")
        da_co = {(r["truc"], r["lieu"], r["muc"], r["seed"], r["kieu"]) for r in cu["lan_chay"]}
        viec = [v for v in viec if v[:5] not in da_co]
    print(f"{len(viec)} lần chạy", flush=True)
    t0 = time.time()
    lan_chay = []
    if a.jobs > 1:
        with ProcessPoolExecutor(a.jobs) as ex:
            for n, r in enumerate(ex.map(mot_lan, viec)):
                lan_chay.append(r)
                print(f"[{n + 1}/{len(viec)}] {r['truc']} {r['lieu']:g} {r['muc']} seed {r['seed']} {r['kieu']}", flush=True)
    else:
        for n, v in enumerate(viec):
            lan_chay.append(mot_lan(v))
            print(f"[{n + 1}/{len(viec)}] {v[0]} {v[1]:g} {v[2]} seed {v[3]} {v[4]} ({time.time() - t0:.0f} s)", flush=True)
    lenh_nay = "python scripts/thi_nghiem_T2.py " + " ".join(sys.argv[1:])
    if cu is not None:
        mc = cu["meta"]
        lan_chay = cu["lan_chay"] + lan_chay
        truc_ds = [t for t in TRUC if t in mc["truc"] or t in truc_ds]
        lieu = {t: sorted(set(mc["lieu"].get(t, [])) | set(lieu.get(t, []))) for t in truc_ds}
        muc = mc["muc"] + [m for m in a.muc if m not in mc["muc"]]
        seeds = mc["seeds"] + [s for s in a.seeds if s not in mc["seeds"]]
        lenh_ds = (mc["lenh"] if isinstance(mc["lenh"], list) else [mc["lenh"]]) + [lenh_nay]
        so_lan, tg = mc["so_lan"] + len(viec), mc["thoi_gian_s"] + time.time() - t0
        bb_gio = mc.get("bo_gioi_han_co_gio", False) or a.bo_gioi_han_co_gio
    else:
        muc, seeds, lenh_ds, so_lan, tg, bb_gio = a.muc, a.seeds, lenh_nay, len(viec), time.time() - t0, a.bo_gioi_han_co_gio
    meta = dict(truc=truc_ds, lieu=lieu, muc=muc, seeds=seeds, tend=a.tend, bo_gioi_han_co_gio=bb_gio,
                thong_tin={t: {str(x): thong_tin_lieu(t, x) for x in lieu[t]} for t in truc_ds},
                V_trim_min=v_trim_nho_nhat(), so_lan=so_lan, thoi_gian_s=tg, lenh=lenh_ds,
                VA0=VA0, H0=H0, T_LENH=T_LENH, T_RE=T_RE, DT=DT, WN_TH=WN_TH)
    D = dict(meta=meta, lan_chay=lan_chay)
    os.makedirs(os.path.dirname(a.ra) or ".", exist_ok=True)
    with open(a.ra + ".json", "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=1)
    bao_cao(D, a.ra)
    print("đã ghi", a.ra + ".json", a.ra + ".md", a.ra + ".png")


if __name__ == "__main__":
    main()
