"""Mô hình AI dự đoán "khó" khi rẽ và bộ lập quỹ đạo dùng nó (Issue #1 mục 6).

Mô hình: mạng nơ-ron truyền thẳng (MLP) phân loại hai lớp, huấn luyện bằng scripts/ai_huan_luyen.py trên dữ liệu mô phỏng
data/ai/re_goc.npz, lưu trọng số dạng JSON ở results/ai/mo_hinh.json (không dùng pickle, chạy lại bằng numpy thuần).
Đầu vào: V [m/s], Δχ [độ], φ_eq [độ] của cung bo định dùng, σu, σw của gió [m/s]. Đầu ra: xác suất khó.

Bộ lập quỹ đạo chon_phi: trước mỗi góc, thử các φ_eq từ lớn (cung gắt, bám sát đường gấp khúc) tới nhỏ (cung rộng, cắt góc
nhiều) và chọn φ_eq lớn nhất có xác suất khó < P_SAO; không φ nào đạt thì chọn φ có xác suất khó nhỏ nhất (vòng 1), hoặc
giữ φ của luật cố định (vòng 2, tham số du_phong).

Vòng 2 có thêm chon_phi_chi_phi: chọn φ_eq nhỏ nhất hóa chi phí kỳ vọng C·P(khó) + cắt góc(φ_eq), thay cho ngưỡng cứng.
"""
import json

import numpy as np

P_SAO = 0.2                                          # SIÊU THAM SỐ: ngưỡng chấp nhận xác suất khó
LUOI_PHI = np.arange(45.0, 9.99, -2.5)               # độ, các cung bo được xét (từ gắt tới rộng)
C_CHINH = 100.0      # m, SIÊU THAM SỐ (vòng 2): một lần khó do rẽ "đắt" bằng C mét cắt góc. Chọn TRƯỚC khi chạy so sánh:
                     # cỡ cắt góc của luật cố định ở góc 105°; scripts/ai_so_sanh.py báo thêm độ nhạy với C khác
G = 9.81


def cat_goc(V, dchi, phi):
    """Cắt vào trong góc của cung bo [m]: khoảng cách lớn nhất từ cung tới đường gấp khúc, R (1 − cos(Δχ/2)),
    R = V² / (g tan φ_eq). Đây là phần hình học của chỉ tiêu "cắt vào trong góc lớn nhất" (sim/re_goc.py)."""
    return V ** 2 / (G * np.tan(np.radians(phi))) * (1 - np.cos(np.radians(dchi) / 2))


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


def _p_luoi(mo_hinh, V, dchi, sigma_u, sigma_w, luoi):
    X = np.column_stack([np.full(len(luoi), V), np.full(len(luoi), dchi), luoi, np.full(len(luoi), sigma_u),
                         np.full(len(luoi), sigma_w)])
    return mo_hinh.p_kho(X)


def chon_phi(mo_hinh, V, dchi, sigma_u, sigma_w, p_sao=P_SAO, luoi=LUOI_PHI, du_phong=None):
    """φ_eq [độ] lớn nhất có xác suất khó < p_sao, và xác suất đó. Không φ nào đạt: du_phong=None thì lấy φ có xác suất
    khó nhỏ nhất (vòng 1); du_phong là một φ thì giữ φ đó (vòng 2: rơi về luật cố định thay vì lấy cung rộng nhất)."""
    luoi = np.asarray(luoi, float)
    p = _p_luoi(mo_hinh, V, dchi, sigma_u, sigma_w, luoi)
    ok = np.nonzero(p < p_sao)[0]
    if len(ok):
        return float(luoi[ok[0]]), float(p[ok[0]])
    if du_phong is not None:
        return float(du_phong), float(_p_luoi(mo_hinh, V, dchi, sigma_u, sigma_w, np.array([du_phong]))[0])
    i = int(np.argmin(p))
    return float(luoi[i]), float(p[i])


def chon_phi_chi_phi(mo_hinh, V, dchi, sigma_u, sigma_w, C=C_CHINH, luoi=LUOI_PHI):
    """φ_eq [độ] nhỏ nhất hóa chi phí kỳ vọng C·P(khó) + cat_goc(φ_eq), và xác suất khó ở φ đó."""
    luoi = np.asarray(luoi, float)
    p = _p_luoi(mo_hinh, V, dchi, sigma_u, sigma_w, luoi)
    i = int(np.argmin(C * p + cat_goc(V, dchi, luoi)))
    return float(luoi[i]), float(p[i])
