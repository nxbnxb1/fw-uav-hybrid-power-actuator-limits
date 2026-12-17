"""Mô hình AI dự đoán "khó" khi rẽ và bộ lập quỹ đạo dùng nó (Issue #1 mục 6).

Mô hình: mạng nơ-ron truyền thẳng (MLP) phân loại hai lớp, huấn luyện bằng scripts/ai_huan_luyen.py trên dữ liệu mô phỏng
data/ai/re_goc.npz, lưu trọng số dạng JSON ở results/ai/mo_hinh.json (không dùng pickle, chạy lại bằng numpy thuần).
Đầu vào: V [m/s], Δχ [độ], φ_eq [độ] của cung bo định dùng, σu, σw của gió [m/s]. Đầu ra: xác suất khó.

Bộ lập quỹ đạo chon_phi: trước mỗi góc, thử các φ_eq từ lớn (cung gắt, bám sát đường gấp khúc) tới nhỏ (cung rộng, cắt góc
nhiều) và chọn φ_eq lớn nhất có xác suất khó < P_SAO; không φ nào đạt thì chọn φ có xác suất khó nhỏ nhất.
"""
import json

import numpy as np

P_SAO = 0.2                                          # SIÊU THAM SỐ: ngưỡng chấp nhận xác suất khó
LUOI_PHI = np.arange(45.0, 9.99, -2.5)               # độ, các cung bo được xét (từ gắt tới rộng)


class MoHinh:
    def __init__(self, d):
        self.mu, self.sd = np.array(d["mu"]), np.array(d["sd"])
        self.W = [np.array(w) for w in d["W"]]
        self.b = [np.array(b) for b in d["b"]]
        self.cot = d["cot"]

    @classmethod
    def doc(cls, path):
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f))

    def p_kho(self, X):
        """X: mảng (n, 5) theo thứ tự self.cot. Trả về xác suất khó (n,)."""
        a = (np.atleast_2d(np.asarray(X, float)) - self.mu) / self.sd
        for W, b in zip(self.W[:-1], self.b[:-1]):
            a = np.maximum(a @ W + b, 0.0)                     # ReLU
        z = (a @ self.W[-1] + self.b[-1]).ravel()
        return 1.0 / (1.0 + np.exp(-z))


def luu(path, scaler_mu, scaler_sd, coefs, intercepts, cot, them=None):
    d = dict(mu=list(map(float, scaler_mu)), sd=list(map(float, scaler_sd)),
             W=[w.tolist() for w in coefs], b=[b.tolist() for b in intercepts], cot=list(cot), **(them or {}))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def chon_phi(mo_hinh, V, dchi, sigma_u, sigma_w, p_sao=P_SAO, luoi=LUOI_PHI):
    """φ_eq [độ] lớn nhất có xác suất khó < p_sao, và xác suất đó."""
    X = np.column_stack([np.full(len(luoi), V), np.full(len(luoi), dchi), luoi, np.full(len(luoi), sigma_u),
                         np.full(len(luoi), sigma_w)])
    p = mo_hinh.p_kho(X)
    ok = np.nonzero(p < p_sao)[0]
    i = int(ok[0]) if len(ok) else int(np.argmin(p))
    return float(luoi[i]), float(p[i])
