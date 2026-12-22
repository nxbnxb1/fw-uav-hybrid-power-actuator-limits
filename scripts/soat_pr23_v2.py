"""Soát PR #23, vòng 2: kiểm giả thuyết về vòng giữ độ cao LQI khi có gió trung bình, và về cờ lỗi bộ giải của B4b.

Giả thuyết: DocLQI (sim/giu_do_cao.py) phản hồi theo vận tốc u, w SO VỚI MẶT ĐẤT. Khi có gió trung bình và máy bay đổi hướng,
thành phần gió dọc thân đổi dấu, LQI coi đó là sai số tốc độ nên đẩy cánh lái độ cao và ga sai, làm lệch độ cao kể cả khi
không có giới hạn linh kiện nào. Hai bản thử (chỉ dùng trong script này, không sửa code của repo):
    khi   u, w lấy theo không khí, tính thẳng từ Va, alpha, beta
    loc   u, w theo mặt đất trừ gió trung bình ước lượng (lọc thông thấp 5 s từ gió đo tức thời)
    goc   DocLQI trước khi sửa (nay là DocLQIMatDat); bản loc đã được đưa vào DocLQI ngày 22/12/2026

    python scripts/soat_pr23_v2.py lqi <pp>               P5 (k_R = 1,0 và 2,0), gió 0–10 m/s, ba bản LQI, bỏ riêng từng nhóm giới hạn
    python scripts/soat_pr23_v2.py vet                    chuỗi thời gian vài ca tiêu biểu
    python scripts/soat_pr23_v2.py b4b                    B4b khi KHÔNG dừng chuyến bay vì cờ lỗi bộ giải
    python scripts/soat_pr23_v2.py bc_ngan <gió> <lqi>    lặp lại bằng chứng chuyến ngắn của docs/BANG_CHUNG.md với bản LQI khác
    python scripts/soat_pr23_v2.py bc_dai <lqi>           lặp lại bằng chứng chuyến dài

Ghi results/soat_pr23/<tên>.json (mọi lần bay) và <tên>.md.
"""
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
warnings.simplefilter("ignore")
import scripts.bang_chung_gioi_han as bc                                               # noqa: E402
import sim.phuong_phap_so_sanh as pps                                                  # noqa: E402
from scripts.so_sanh_phuong_phap import DT, VA, _tao_bo_dieu_khien                     # noqa: E402
from scripts.soat_pr23 import BIEN_THE, TEN, f                                         # noqa: E402
from sim.bo_linh_kien import tao_uav                                                   # noqa: E402
from sim.duong_bay import chay_duong_bay, tao_duong_bay                                # noqa: E402
from sim.gio import Gio                                                                # noqa: E402
from sim.giu_do_cao import DocLQIMatDat as DocLQIGoc                                   # noqa: E402  (bản LQI trước khi sửa)
from sim.mav import rot_v_to_b                                                         # noqa: E402
from sim.tai_lap import dong_md                                                        # noqa: E402


def _khi(aux):
    Va, al, be = float(aux["Va"]), float(aux["alpha"]), float(aux["beta"])
    return np.array([Va * np.cos(al) * np.cos(be), Va * np.sin(be), Va * np.sin(al) * np.cos(be)])


class DocLQIKhi(DocLQIGoc):
    """u, w theo không khí, lấy thẳng từ dữ liệu khí (Va, alpha, beta)."""

    def __call__(self, x, aux, cmd, dt):
        x2, v = np.array(x, dtype=float), _khi(aux)
        x2[3], x2[5] = v[0], v[2]
        return super().__call__(x2, aux, cmd, dt)


class DocLQILoc(DocLQIGoc):
    """u, w theo mặt đất trừ gió trung bình ước lượng: gió đo tức thời (vận tốc mặt đất − vận tốc theo không khí) qua lọc thông thấp."""
    TAU = 5.0

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.w_loc = None

    def __call__(self, x, aux, cmd, dt):
        Rb = rot_v_to_b(float(x[6]), float(x[7]), float(x[8]))
        w_do = Rb.T @ (np.array([x[3], x[4], x[5]], dtype=float) - _khi(aux))
        self.w_loc = w_do if self.w_loc is None else self.w_loc + min(dt / self.TAU, 1.0) * (w_do - self.w_loc)
        wb = Rb @ self.w_loc
        x2 = np.array(x, dtype=float)
        x2[3] -= wb[0]
        x2[5] -= wb[2]
        return super().__call__(x2, aux, cmd, dt)


LQI = {"goc": DocLQIGoc, "khi": DocLQIKhi, "loc": DocLQILoc}


class MatNa:
    """Bọc B4b: đếm cờ lỗi bộ giải nhưng không báo ra ngoài, để chay_duong_bay không dừng chuyến bay."""
    la_bo_dieu_khien = True

    def __init__(self, ap):
        self.ap, self.n, self.lt, self.lt_max = ap, 0, 0, 0

    def __call__(self, x, aux, dinfo, duong, dt):
        u, extra = self.ap(x, aux, dinfo, duong, dt)
        if extra.get("solver_fail", False):
            self.n += 1
            self.lt += 1
            self.lt_max = max(self.lt_max, self.lt)
            extra = dict(extra, solver_fail=False)
        else:
            self.lt = 0
        return u, extra


def mot(a):
    warnings.simplefilter("ignore")
    pp, k_R, w, roi, seed, bt, lqi, mat_na, luu_vet = a
    v = BIEN_THE[bt]
    nhan = dict(pp=pp, k_R=k_R, w=float(w), roi=roi, seed=int(seed), bien_the=bt, lqi=lqi, mat_na=bool(mat_na))
    pps.DocLQI = LQI[lqi]
    t_dau, giu = time.perf_counter(), {}
    try:
        uav = tao_uav("A", khung=11.0, dt=DT, them=dict(v["ov"]), gioi_han_nguon=v["nguon"])
        duong = tao_duong_bay("P5", Va=VA, k_R=k_R)
        gio = Gio(roi, Tend=142.0, dt=DT, seed=seed, V=VA, wind_ned=(0.0, float(w), 0.0))
        if mat_na:
            def bo(P, t0, lim):
                giu["ap"] = MatNa(pps.PHUONG_PHAP_SO_SANH[pp](P, t0, lim))
                return giu["ap"]
        else:
            bo = _tao_bo_dieu_khien(pp)
        kq = chay_duong_bay(uav, bo, duong, gio=gio, dt=DT, t_max=140.0, soc0=v.get("soc0"), giu_log=True)
    except Exception as e:
        return dict(nhan, that_bai=True, ly_do=["ngoai_le"], loi=repr(e)[:300], giay=time.perf_counter() - t_dau)
    finally:
        pps.DocLQI = DocLQIGoc
    L = kq.pop("log")
    if not v["nguon"] and "thieu_nguon" in kq["ly_do"]:
        kq["ly_do"] = [x for x in kq["ly_do"] if x != "thieu_nguon"]
        kq["that_bai"] = bool(kq["ly_do"])
    t, lech = np.asarray(L["t"]), np.asarray(L["lech_m"])
    dh, phi = np.asarray(L["h"]) - np.asarray(L["h_c"]), np.degrees(np.abs(np.asarray(L["phi"])))
    ga = np.asarray(L["dt_app"])
    dau = lambda m: float(t[int(np.argmax(m))]) if np.any(m) else None
    kq.update(nhan, t_lech60=dau(lech > 60.0), t_eh30=dau(np.abs(dh) > 30.0), t_eh20=dau(np.abs(dh) > 20.0),
              cao_hon_max=float(np.nanmax(dh)), thap_hon_max=float(-np.nanmin(dh)), that_bai_20=bool(kq["that_bai"] or np.nanmax(np.abs(dh)) > 20.0),
              t_phi44=float(np.sum(phi >= 44.0) * DT), ga_max=float(np.nanmax(ga)), t_ga_tran=float(np.sum(ga >= 0.999) * DT),
              giay=time.perf_counter() - t_dau)
    if mat_na and "ap" in giu:
        kq.update(buoc_loi_giai=int(giu["ap"].n), lien_tiep_max=int(giu["ap"].lt_max))
    if luu_vet:
        c = lambda z, hs=1.0: [round(float(q) * hs, 3) for q in np.asarray(z)[::20]]
        kq["vet"] = dict(t=c(t), pn=c(L["pn"]), pe=c(L["pe"]), h=c(L["h"]), h_c=c(L["h_c"]), Va=c(L["Va"]), alpha=c(L["alpha"], 57.2958),
                         phi=c(L["phi"], 57.2958), de=c(L["de"], 57.2958), da=c(L["da"], 57.2958), ga=c(ga), lech=c(lech))
    return kq


def bc_mot(a):
    warnings.simplefilter("ignore")
    che_do, lqi, r = a
    bc.DocLQI = LQI[lqi]
    try:
        if che_do == "ngan":
            i, gio, s, ban = r
            phi, leo = bc.BAI[i]
            return bc.bay(("A", ban, bc.NGAN, (phi, leo), 90.0, bc.EMSP1, None, gio, s, dict(che_do=che_do, bai=i, phi=phi, leo=leo, lqi=lqi)))
        bo, soc, gio, s, ban = r
        return bc.bay((bo, ban, bc.DAI, None, 600.0, bc.EMSDai, soc, gio, s, dict(che_do=che_do, bo=bo, soc0=soc, lqi=lqi)))
    finally:
        bc.DocLQI = DocLQIGoc


def main():
    che_do, tham = sys.argv[1], sys.argv[2:]
    gs = lambda w: [("khong", 0)] if w == 0.0 else [("mil_vua", s) for s in (1, 2, 3)]
    ham, viec = mot, []
    if che_do == "lqi":
        for pp in tham[0].split(","):
            for k, ls in ((1.0, ("khi", "loc")), (2.0, ("goc", "khi", "loc"))):
                for w in (0.0, 4.0, 7.0, 10.0):
                    for roi, s in gs(w):
                        for lq in ls:
                            for bt in ("du", "canh", "ga_nguon", "het_giu_tre"):
                                viec.append((pp, k, w, roi, s, bt, lq, False, False))
    elif che_do == "vet":
        for w, k, s in ((10.0, 2.0, 1), (7.0, 1.0, 2)):
            for lq in ("goc", "loc"):
                for bt in ("du", "het_giu_tre"):
                    viec.append(("B1", k, w, "mil_vua", s, bt, lq, False, True))
        viec.append(("B4b", 1.0, 7.0, "mil_vua", 1, "du", "goc", True, True))
        viec.append(("B4b", 1.0, 7.0, "mil_vua", 1, "du", "goc", False, True))
    elif che_do == "b4b":
        for k in (1.0, 2.0):
            for w in (0.0, 4.0, 7.0, 10.0):
                for roi, s in gs(w):
                    for bt in ("du", "het_giu_tre"):
                        viec.append(("B4b", k, w, roi, s, bt, "goc", True, False))
    elif che_do == "bc_ngan":
        ham, gio, lq = bc_mot, tham[0], tham[1]
        for i in (range(6) if gio == "mil_vua" else range(4)):
            for s in range(1, 11):
                for ban in bc.NGAN:
                    viec.append(("ngan", lq, (i, gio, s, ban)))
    elif che_do == "bc_dai":
        ham, lq = bc_mot, tham[0]
        for bo, soc in (("A", 0.33), ("A", 0.40), ("B", 0.50), ("B", 0.40)):
            for gio, s in [("khong", 0)] + [("mil_vua", s) for s in (1, 2, 3)]:
                for ban in bc.DAI:
                    viec.append(("dai", lq, (bo, soc, gio, s, ban)))
    else:
        raise SystemExit("chế độ không hợp lệ")
    with Pool(os.cpu_count()) as p:
        R = p.map(ham, viec, chunksize=1)
    if ham is mot:
        khoa = lambda r: (r["pp"], r["k_R"], r["w"], r["lqi"], r["bien_the"], r["mat_na"])
        dau = "| Phương pháp | k_R | Gió (m/s) | LQI | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Cao hơn lệnh nhiều nhất (m) | Thấp hơn lệnh nhiều nhất (m) |"
        hang = lambda k, q, ld: (f"| {k[0]} | {f(k[1])} | {f(k[2], 0)} | {k[3]} | {TEN[k[4]]}{' (không dừng vì cờ bộ giải)' if k[5] else ''} | "
                                 f"**{sum(r['that_bai'] for r in q)}/{len(q)}** | {ld} | {f(max(r.get('lech_duong_max_m', np.nan) for r in q))} | "
                                 f"{f(max(r.get('cao_hon_max', np.nan) for r in q))} | {f(max(r.get('thap_hon_max', np.nan) for r in q))} |")
    else:
        khoa = lambda r: (r["che_do"], r.get("bai", r.get("bo")), r.get("soc0", ""), r["gio"] if r["che_do"] == "ngan" else "", r["lqi"], r["ban"])
        dau = "| Chế độ | Bài hoặc bộ | SOC đầu | Gió | LQI | Biến thể | Thất bại | Lý do | Lệch độ cao lớn nhất (m) |"
        hang = lambda k, q, ld: (f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {k[4]} | {k[5]} | **{sum(r['that_bai'] for r in q)}/{len(q)}** | {ld} | "
                                 f"{f(max(r['eh'] for r in q))} |")
    md = [f"# Soát PR #23, vòng 2: phép thử `{' '.join(sys.argv[1:])}` (tạo bởi scripts/soat_pr23_v2.py)", "", dau, "|" + "---|" * (dau.count("|") - 1)]
    for k in dict.fromkeys(khoa(r) for r in R):
        q = [r for r in R if khoa(r) == k]
        ld = {}
        for r in q:
            for x in r["ly_do"]:
                ld[x] = ld.get(x, 0) + 1
        md.append(hang(k, q, ", ".join(f"{a} {b}" for a, b in ld.items()) or "—"))
    md += dong_md(sorted({r["seed"] for r in R if r.get("seed")}), [f"dt = {f(DT, 2)} s; tổng {len(R)} lần bay"])
    d = os.path.join(ROOT, "results", "soat_pr23")
    os.makedirs(d, exist_ok=True)
    ten = "v2_" + "_".join(sys.argv[1:]).replace(",", "-")
    with open(os.path.join(d, ten + ".md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(d, ten + ".json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("\n".join(md))


if __name__ == "__main__":
    main()
