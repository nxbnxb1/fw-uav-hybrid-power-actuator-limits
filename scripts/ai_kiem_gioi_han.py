"""Kiểm dữ liệu huấn luyện AI theo giới hạn datasheet (Issue #1 mục 6, ô 1: dữ liệu "đã qua kiểm tra giới hạn ở mục 1").

Chạy lại đúng các lần bay qua góc của scripts/ai_sinh_du_lieu.py (cùng điều kiện, cùng seed chuỗi gió) và đưa log từng lần
vào sim/kiem_gioi_han.kiem (PR #9). Đếm số lần có vi phạm mức "hong" (HỎNG) và "canh_bao", theo từng giới hạn, và kiểm
rằng nhãn khó trùng data/ai/re_goc.npz (PR #9 chỉ thêm khóa log, không đổi kết quả mô phỏng).
Cần sim/kiem_gioi_han.py: khi chưa gộp PR #9 thì script báo rồi thoát. Không chạy trong Actions (khoảng 25 phút trên
2 nhân). Kết quả ghi ở cuối docs/AI_DU_DOAN.md.

    python scripts/ai_kiem_gioi_han.py [số mẫu]
"""
import os
import sys
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))
try:
    from sim.kiem_gioi_han import kiem
except ImportError:
    print("Chưa có sim/kiem_gioi_han.py (PR #9, Issue #1 mục 1): gộp PR #9 rồi chạy lại.")
    sys.exit(0)
from ai_sinh_du_lieu import lay_dieu_kien, N_MAU, SEED_CHUNG, OUT
from sim.re_goc import chay_goc, R_tu_phi


def _mot(dk):
    V, dchi, phi, muc, seed, trai = dk
    warnings.simplefilter("ignore")
    k = chay_goc(V, dchi, R_tu_phi(V, phi), muc, seed, trai)
    vp = kiem(k["log"])
    return bool(k["kho"]), [v["ten"] for v in vp.hong], [v["ten"] for v in vp.canh_bao]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else N_MAU
    dk = lay_dieu_kien(n, np.random.default_rng(SEED_CHUNG))
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        kq = list(ex.map(_mot, dk, chunksize=4))
    kho = np.array([k[0] for k in kq])
    hong = Counter(t for k in kq for t in set(k[1]))
    cb = Counter(t for k in kq for t in set(k[2]))
    print(f"{n} lần bay qua góc. Có vi phạm mức HỎNG: {sum(bool(k[1]) for k in kq)}; có cảnh báo: {sum(bool(k[2]) for k in kq)}")
    print("HỎNG theo giới hạn:", dict(hong) or "không")
    print("Cảnh báo theo giới hạn:", dict(cb) or "không")
    d = np.load(OUT)
    if len(d["so_do"]) == n:
        print(f"Nhãn khó trùng data/ai/re_goc.npz: {int(np.sum(d['so_do'][:, 0].astype(bool) == kho))}/{n}")
