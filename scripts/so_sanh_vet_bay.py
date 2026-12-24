"""Bay lại một điều kiện leo dốc của P5 bằng cả năm phương pháp, có và không có trần ga, và lưu số theo thời gian để vẽ hình.

    python scripts/so_sanh_vet_bay.py        đọc results/so_sanh/P5_*.json, bay 10 chuyến, ghi results/so_sanh/vet_bay.json

Điều kiện chọn theo quy tắc cố định, không chọn tay: trong các điều kiện (độ dốc, gió, chuỗi gió) mà cả năm phương pháp cùng hỏng và chỉ bỏ trần ga thì cả năm cùng
hết hỏng, lấy điều kiện có độ lệch độ cao lớn nhất (trung bình năm phương pháp) đứng giữa.
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts.so_sanh_phuong_phap import DT, RA, bay, ma_code, viec                          # noqa: E402
from scripts.so_sanh_tong_hop import DU, PP, Tap, doc                                         # noqa: E402
from sim.tai_lap import thong_tin                                                             # noqa: E402

BUOC = 20                                                                                      # lưu mỗi 0,2 s
BIEN = {"pn": (1.0, 1), "pe": (1.0, 1), "h": (1.0, 1), "h_c": (1.0, 1), "ga": (1.0, 3), "de": (180.0 / np.pi, 1), "phi": (180.0 / np.pi, 1), "Va": (1.0, 1)}     # (đổi đơn vị, số chữ số)


def chon_dieu_kien():
    T, dk = Tap(doc("P5_*")[0]), {}
    for r in T.goc:
        if r["k_h"] > 1.0:
            dk.setdefault((r["k_R"], r["k_h"], r["gio"], r["seed"]), []).append(r)
    dk = {k: q for k, q in dk.items() if len(q) == len(PP) and all(r["that_bai"] and not T.dc(r, "bỏ trần ga")["that_bai"] for r in q)}
    if not dk:
        raise SystemExit("không có điều kiện nào thỏa quy tắc chọn")
    xep = sorted(dk, key=lambda k: (float(np.mean([r["eh_max"] for r in dk[k]])), k))
    return xep[(len(xep) - 1) // 2], len(xep)


def mot_chuyen(v):
    r = bay(v, giu_log=True)
    L = {k: np.round(np.asarray(r["log"][k])[::BUOC] * s, n).tolist() for k, (s, n) in BIEN.items()}
    return dict(pp=v["pp"], ban=v["ban"], that_bai=r["that_bai"], ly_do=r["ly_do"], t_hong=r["t_hong"], eh_max=round(r["eh_max"], 1), so=L)


if __name__ == "__main__":
    (k_R, k_h, gio, seed), n = chon_dieu_kien()
    V = [viec(p, "P5", gio, seed, k_R=k_R, k_h=k_h, ban=b) for p in reversed(PP) for b in (DU, "bỏ trần ga")]
    with Pool(os.cpu_count()) as p:
        R = p.map(mot_chuyen, V, chunksize=1)
    tt = thong_tin()
    with open(os.path.join(RA, "vet_bay.json"), "w", encoding="utf-8") as f:
        json.dump(dict(commit=tt["commit"], lan_chay=tt["lan_chay"], ma_code={p: ma_code(p) for p in PP}, k_R=k_R, k_h=k_h, gio=gio, seed=seed, so_dieu_kien=n, dt=BUOC * DT, chuyen=R),
                  f, ensure_ascii=False, separators=(",", ":"))
    print(f"R {140 * k_R:g} m, leo × {k_h:g}, gió {gio:g} m/s, chuỗi gió {seed}; chọn trong {n} điều kiện")
    for r in R:
        print(r["pp"], r["ban"], r["that_bai"], r["ly_do"], r["t_hong"], r["eh_max"])
