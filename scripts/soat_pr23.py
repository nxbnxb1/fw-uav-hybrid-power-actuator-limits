"""Phép thử xác nhận khi soát PR #23 (5 phương pháp so sánh trên đường bay). Không sửa code của PR, chỉ gọi lại.

Mỗi lệnh ghi results/soat_pr23/<tên>.json (mọi lần bay, không loại lần nào) và <tên>.md.

    python scripts/soat_pr23.py p5 <pp> [gió]     P5 (k_R = 1,0), bộ A 16,65 kg: bỏ riêng từng nhóm giới hạn
    python scripts/soat_pr23.py kr <pp>           P5 với bán kính rẽ rộng hơn (k_R = 1,5 và 2,0)
    python scripts/soat_pr23.py nguon <pp>        bộ B, đoạn leo của P3, ắc quy 31,2 %: tách SOC đầu với giới hạn nguồn
    python scripts/soat_pr23.py lang <pp>         P5 không gió rối, gió trung bình 0–6 m/s và 4 hướng gió
    python scripts/soat_pr23.py datasheet <pp>    P5, đủ giới hạn: chuyến nào vượt mức hỏng theo datasheet, có và không có giới hạn điện áp sạc

<pp>: một hoặc nhiều mã cách nhau bằng dấu phẩy trong B1, B3, B2, B4a, B4b. [gió]: ví dụ 0,4 (mặc định 0,4,7,10 m/s).

Biến thể giới hạn (BIEN_THE):
    du            đủ giới hạn (như PR)
    pr            đối chứng đúng như PR: bỏ góc, tốc độ, TRỄ servo, trần ga, tốc độ ga, nguồn và đặt SOC đầu 0,80
    ga_nguon      chỉ bỏ trần ga, tốc độ ga và giới hạn nguồn
    canh          chỉ bỏ giới hạn góc và tốc độ cánh lái (giữ trễ)
    tre0          chỉ đặt trễ servo = 0
    het_giu_tre   bỏ mọi giới hạn linh kiện nhưng giữ trễ servo và SOC đầu
    nghieng60     đủ giới hạn linh kiện, nới giới hạn góc nghiêng của bao bay từ 45° lên 60°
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
from scripts.so_sanh_phuong_phap import BO_HET_GIOI_HAN, DT, VA, _tao_bo_dieu_khien   # noqa: E402
from sim.bo_linh_kien import tao_uav                                                   # noqa: E402
from sim.duong_bay import DuongBay, chay_duong_bay, tao_duong_bay                      # noqa: E402
from sim.gio import Gio                                                                # noqa: E402
from sim.tai_lap import dong_md                                                        # noqa: E402

GA = {"actuators.throttle_max": 2.0, "actuators.throttle_slew": 100.0}
CANH = {"actuators.delta_max_deg": 80.0, "actuators.rate_max_deg_s": 5000.0}
BIEN_THE = {
    "du": dict(ov={}, nguon=True),
    "pr": dict(ov=dict(BO_HET_GIOI_HAN), nguon=False, soc0=0.80),
    "ga_nguon": dict(ov=GA, nguon=False),
    "canh": dict(ov=CANH, nguon=True),
    "tre0": dict(ov={"actuators.delay_servo": 0.0}, nguon=True),
    "het_giu_tre": dict(ov={**GA, **CANH}, nguon=False),
    "nghieng60": dict(ov={"envelope.phi_max_deg": 60.0}, nguon=True),
    # riêng cho chế độ nguon (bộ B, SOC đầu 0,312 trừ khi ghi khác)
    "chi_nguon": dict(ov={}, nguon=False),
    "khong_cv": dict(ov={"battery.v_chg_max_cell": 99.0}, nguon=True),
    "du_soc80": dict(ov={}, nguon=True, soc0=0.80),
}
TEN = {"du": "đủ giới hạn", "pr": "đối chứng kiểu PR", "ga_nguon": "bỏ ga + nguồn", "canh": "bỏ góc + tốc độ cánh lái", "tre0": "trễ servo = 0",
       "het_giu_tre": "bỏ hết, giữ trễ và SOC", "nghieng60": "nghiêng tới 60°", "chi_nguon": "chỉ bỏ giới hạn nguồn", "khong_cv": "đủ giới hạn, không giới hạn điện áp sạc", "du_soc80": "đủ giới hạn, SOC đầu 0,80"}


def mot(a):
    warnings.simplefilter("ignore")
    pp, ma, k_R, bo, khung, w, huong, roi, seed, t_max, soc0, bt = a
    v = BIEN_THE[bt]
    nhan = dict(pp=pp, ma_duong=ma, k_R=k_R, bo=bo, khung=khung, w=float(w), huong=float(huong), roi=roi, seed=int(seed), bien_the=bt)
    t_dau = time.perf_counter()
    try:
        uav = tao_uav(bo, khung=khung, dt=DT, them=dict(v["ov"]), gioi_han_nguon=v["nguon"])
        if ma == "P3_leo":
            p3 = tao_duong_bay("P3", Va=VA)
            duong = DuongBay("P3_leo", "P3 đoạn leo 120→300 m", p3.cac_doan[2:6], Va=VA)
        else:
            duong = tao_duong_bay(ma, Va=VA, k_R=k_R)
        hd = np.radians(huong)
        gio = Gio(roi, Tend=t_max + 2.0, dt=DT, seed=seed, V=VA, wind_ned=(float(w * np.cos(hd)), float(w * np.sin(hd)), 0.0))
        kq = chay_duong_bay(uav, _tao_bo_dieu_khien(pp), duong, gio=gio, dt=DT, t_max=t_max, soc0=v.get("soc0", soc0), giu_log=True)
    except Exception as e:                                           # ghi lại ngoại lệ như một lần thất bại, không bỏ
        return dict(nhan, that_bai=True, ly_do=["ngoai_le"], loi=repr(e)[:300], giay=time.perf_counter() - t_dau)
    L = kq.pop("log")
    if not v["nguon"] and "thieu_nguon" in kq["ly_do"]:              # như PR: lần bỏ giới hạn nguồn không tính lý do thiếu nguồn
        kq["ly_do"] = [x for x in kq["ly_do"] if x != "thieu_nguon"]
        kq["that_bai"] = bool(kq["ly_do"])
    t, lech = np.asarray(L["t"]), np.asarray(L["lech_m"])
    eh, phi = np.abs(np.asarray(L["h"]) - np.asarray(L["h_c"])), np.degrees(np.abs(np.asarray(L["phi"])))
    ga = np.asarray(L["dt_app"])
    dau = lambda m: float(t[int(np.argmax(m))]) if np.any(m) else None
    vg = np.hypot(np.diff(L["pn"]), np.diff(L["pe"])) / DT if len(t) > 2 else np.array([0.0])
    k60 = int(np.argmax(lech > 60.0)) if np.any(lech > 60.0) else None
    kq.update(nhan, t_lech60=dau(lech > 60.0), t_eh30=dau(eh > 30.0), t_eh20=dau(eh > 20.0),
              vi_tri_lech60=[float(L["pn"][k60]), float(L["pe"][k60])] if k60 is not None else None,
              t_phi44=float(np.sum(phi >= 44.0) * DT), ga_max=float(np.nanmax(ga)), t_ga_tran=float(np.sum(ga >= 0.999) * DT),
              vg_max=float(np.nanmax(vg)), vg_min=float(np.nanmin(vg)), giay=time.perf_counter() - t_dau)
    return kq


def f(x, n=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{n}f}".replace(".", ",")


def main():
    che_do, pps = sys.argv[1], sys.argv[2].split(",")
    viec = []
    if che_do == "p5":
        ws = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.0, 4.0, 7.0, 10.0]
        for pp in pps:
            for w in ws:
                roi, seeds = ("khong", [0]) if w == 0.0 else ("mil_vua", [1, 2, 3])
                for s in seeds:
                    for bt in ("du", "pr", "ga_nguon", "canh", "tre0", "het_giu_tre", "nghieng60"):
                        viec.append((pp, "P5", 1.0, "A", 11.0, w, 90.0, roi, s, 140.0, None, bt))
    elif che_do == "kr":
        for pp in pps:
            for k in (1.5, 2.0):
                for w in (7.0, 10.0):
                    for s in (1, 2, 3):
                        for bt in ("du", "het_giu_tre"):
                            viec.append((pp, "P5", k, "A", 11.0, w, 90.0, "mil_vua", s, 140.0, None, bt))
    elif che_do == "nguon":
        for pp in pps:
            for s in (1, 2, 3):
                for bt in ("du", "chi_nguon", "canh", "pr", "du_soc80"):
                    viec.append((pp, "P3_leo", 1.0, "B", 11.0, 4.0, 90.0, "mil_nhe", s, 200.0, 0.312, bt))
    elif che_do == "lang":
        for pp in pps:
            for w in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
                for bt in ("du", "het_giu_tre", "pr"):
                    viec.append((pp, "P5", 1.0, "A", 11.0, w, 90.0, "khong", 0, 140.0, None, bt))
            for hg in (0.0, 180.0, 270.0):
                for bt in ("du", "het_giu_tre", "pr"):
                    viec.append((pp, "P5", 1.0, "A", 11.0, 4.0, hg, "khong", 0, 140.0, None, bt))
    elif che_do == "datasheet":
        for pp in pps:
            for w in (0.0, 4.0, 7.0, 10.0):
                for s in ([0] if w == 0.0 else [1, 2, 3]):
                    for bt in ("du", "khong_cv"):
                        viec.append((pp, "P5", 1.0, "A", 11.0, w, 90.0, "khong" if w == 0.0 else "mil_vua", s, 140.0, None, bt))
    else:
        raise SystemExit("chế độ không hợp lệ")
    with Pool(os.cpu_count()) as p:
        R = p.map(mot, viec, chunksize=1)
    khoa = lambda r: (r["pp"], r["k_R"], r["w"], r["huong"], r["roi"], r["bien_the"])
    md = [f"# Soát PR #23: phép thử `{' '.join(sys.argv[1:])}` (tạo bởi scripts/soat_pr23.py)", "",
          "Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).", "",
          "| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | "
          "Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in dict.fromkeys(khoa(r) for r in R):
        q = [r for r in R if khoa(r) == k]
        ld = {}
        for r in q:
            for x in r["ly_do"]:
                ld[x] = ld.get(x, 0) + 1
        g = lambda ten, h=np.max: f(float(h([r[ten] for r in q if r.get(ten) is not None]))) if any(r.get(ten) is not None for r in q) else "—"
        md.append(f"| {k[0]} | {f(k[1])} | {f(k[2], 0)} | {f(k[3], 0)} | {k[4]} | {TEN[k[5]]} | **{sum(r['that_bai'] for r in q)}/{len(q)}** | "
                  f"{', '.join(f'{a} {b}' for a, b in ld.items()) or '—'} | {g('lech_duong_max_m')} | {g('lech_h_max_m')} | {g('t_phi44')} | {g('t_ga_tran')} | "
                  f"{g('n_bo_giai_loi')} | {g('hoan_thanh_pct', np.min)} | {g('giay')} |")
    if che_do == "datasheet":
        for bt in ("khong_cv", "du"):
            q, ds = [r for r in R if r["bien_the"] == bt], {}
            for r in q:
                for v in r.get("ds_hong", []):
                    ds.setdefault(v["ten"], []).append((v["xau_nhat"], v["giay"]))
            md += ["", f"**{TEN[bt]}:** {sum(bool(r.get('ds_hong')) for r in q)}/{len(q)} chuyến vượt mức hỏng theo datasheet. "
                   + ("; ".join(f"{t}: {len(v)} chuyến, xấu nhất {f(max(a for a, _ in v), 2)}, lâu nhất {f(max(b for _, b in v))} s" for t, v in ds.items()) or "—")]
        md.append("")
    md += dong_md(sorted({r["seed"] for r in R if r["seed"]}), [f"dt = {f(DT, 2)} s; tổng {len(R)} lần bay"])
    d = os.path.join(ROOT, "results", "soat_pr23")
    os.makedirs(d, exist_ok=True)
    ten = "_".join(sys.argv[1:]).replace(",", "-")
    with open(os.path.join(d, ten + ".md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(d, ten + ".json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("\n".join(md))


if __name__ == "__main__":
    main()
