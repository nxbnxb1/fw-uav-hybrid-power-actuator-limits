"""Đối chứng: thất bại ở results/bo_linh_kien.md là do giới hạn linh kiện hay do bộ lái?

Bay lại các mức khó 2 và 3 của bộ A (hai khối lượng), cùng chuỗi gió, lần lượt BỎ từng giới hạn. Bỏ giới hạn nào mà
hết thất bại thì giới hạn đó là nguyên nhân. Bỏ hết giới hạn linh kiện mà vẫn thất bại thì lỗi ở bộ lái hoặc ở lệnh.
Các bản bỏ giới hạn KHÔNG có thật, chỉ dùng để tìm nguyên nhân.

    python scripts/doi_chung_gioi_han.py      # ghi results/doi_chung_gioi_han.md, .json
"""
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
warnings.simplefilter("ignore")
from scripts.so_sanh_bo_linh_kien import (BoLai, DT, E_CHI, E_H, EMSP1, GIO, H0, MUC, ROOT, T_ALPHA, TEND, V, f,  # noqa: E402
                                          lenh)
from sim import kich_ban                                            # noqa: E402
from sim.bo_linh_kien import tao_uav                                # noqa: E402
from sim.gio import Gio                                             # noqa: E402
from sim.tai_lap import dong_md                                     # noqa: E402
from y_tuong._chung import _thay_the                                # noqa: E402

GA_LON = {"actuators.throttle_max": 2.0}
GA_NHANH = {"actuators.throttle_slew": 100.0}
CANH = {"actuators.delta_max_deg": 80.0, "actuators.rate_max_deg_s": 5000.0}
NGOC = {"envelope.theta_max_deg": 60.0}
# tên: (ghi đè, ga và nguồn không giới hạn)
BAN = {"đủ giới hạn": ({}, False),
       "bỏ trần ga và nguồn": (GA_LON, True),
       "bỏ giới hạn tốc độ ga": (GA_NHANH, False),
       "bỏ giới hạn cánh lái": (CANH, False),
       "bỏ hết giới hạn linh kiện": ({**GA_LON, **GA_NHANH, **CANH}, True),
       "nới lệnh góc chúc ngóc 20° → 60°": (NGOC, False),
       "bỏ hết và nới góc chúc ngóc": ({**GA_LON, **GA_NHANH, **CANH, **NGOC}, True)}
KHUNG = (8.0, 11.0)


class BoLaiGaLon(BoLai):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.V.hi = 2.0


def mot_lan(a):
    ban, khung, kb, i, gio, seed = a
    ov, lon = BAN[ban]
    m = tao_uav("A", khung, dt=DT, them=ov, gioi_han_nguon=not lon)
    c = lenh(*MUC[kb][i])
    with _thay_the(BoLaiGaLon if lon else BoLai, EMSP1):
        L, info = kich_ban.chay(m, lenh=c, Tend=TEND, Va0=V, h0=H0, gio=Gio(gio, Tend=TEND + 1, dt=DT, seed=seed, V=V), wn_th=9.0)
    C, n = info["C"], len(L["t"])
    e = np.array([L["chi"][k] - c(L["t"][k])["chi"] for k in range(max(n - 500, 0), n)])
    r = dict(ban=ban, khung=khung, kb=kb, muc=i, gio=gio, seed=seed, mat_ks=info["t_hong"] is not None,
             eh=float(np.max(np.abs(L["h"] - L["h_c"]))),
             echi=float(np.degrees(np.max(np.abs(np.arctan2(np.sin(e), np.cos(e)))))),
             t_alpha=float(np.sum((L["alpha"] > C["alpha"][1]) | (L["alpha"] < C["alpha"][0])) * DT),
             ga_max=float(np.max(L["dt_app"])), theta_max=float(np.degrees(np.max(L["theta"]))),
             va_min=float(np.min(L["Va"])))
    # không xét "nguồn không cấp đủ tải" vì bản bỏ giới hạn nguồn cố ý vượt; ở bản đủ giới hạn số này luôn bằng 0
    r["that_bai"] = bool(r["mat_ks"] or r["eh"] > E_H or r["echi"] > E_CHI or r["t_alpha"] > T_ALPHA)
    return r


def main():
    viec = [(b, k, kb, i, g, s) for b in BAN for k in KHUNG for kb in MUC for i in (1, 2) for g, s in GIO]
    with Pool(os.cpu_count()) as p:
        R = p.map(mot_lan, viec, chunksize=1)
    chon = lambda **k: [r for r in R if all(r[a] == b for a, b in k.items())]
    md = ["# Đối chứng: bỏ từng giới hạn để tìm nguyên nhân thất bại (tạo bởi scripts/doi_chung_gioi_han.py)", "",
          "Bộ A, mức khó 2 và 3 của [bo_linh_kien.md](bo_linh_kien.md), cùng bộ lái và chuỗi gió. Các bản bỏ giới hạn không có thật.", ""]
    for k in KHUNG:
        md += [f"## Khung {f(k, 0)} kg", "", "Mỗi ô: số lần thất bại / 4; lệch độ cao lớn nhất [m], trung vị 3 chuỗi gió (trong ngoặc: không gió).", "",
               "| Bài bay, mức | " + " | ".join(BAN) + " |", "|---|" + "---|" * len(BAN)]
        for kb in MUC:
            for i in (1, 2):
                o = []
                for b in BAN:
                    q = chon(ban=b, khung=k, kb=kb, muc=i)
                    o.append(f"**{sum(r['that_bai'] for r in q)}/4**; {f(np.median([r['eh'] for r in q if r['gio'] != 'khong']))} "
                             f"({f([r['eh'] for r in q if r['gio'] == 'khong'][0])})")
                md.append(f"| {kb}, {i + 1} | " + " | ".join(o) + " |")
        md += ["| **Tổng thất bại** | " + " | ".join(f"**{sum(r['that_bai'] for r in chon(ban=b, khung=k))}/24**" for b in BAN) + " |",
               "| Mất kiểm soát | " + " | ".join(str(sum(r["mat_ks"] for r in chon(ban=b, khung=k))) for b in BAN) + " |",
               "| Ga lớn nhất đã dùng | " + " | ".join(f(max(r["ga_max"] for r in chon(ban=b, khung=k)), 2) for b in BAN) + " |", ""]
    md += dong_md([1, 2, 3], ["Gió: không gió và mil_vua", f"Mỗi lần bay {f(TEND, 0)} s, dt = {f(DT, 2)} s; tổng {len(R)} lần"])
    with open(os.path.join(ROOT, "results", "doi_chung_gioi_han.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(ROOT, "results", "doi_chung_gioi_han.json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
