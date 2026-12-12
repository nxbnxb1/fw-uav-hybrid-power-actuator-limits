"""Trích đường đặc tính U-I và P-I của stack Horizon H-500 từ đồ thị vector trong sổ tay của hãng, rồi khớp
mô hình V = V0 - B ln I - R I - m exp(n I) (cùng dạng bài 43 Eq. 4.1).

Nguồn: Horizon Fuel Cell Technologies, "H-500 Fuel Cell Stack User Manual", Model FCS-C500, V1.1 (14/8/2013),
trang 29 ("9. Polarization curves", điều kiện mặt biển, nhiệt độ phòng). Sổ tay không có ở repo (bản quyền của hãng);
tải tại https://www.fuelcellstore.com/manuals/horizon-pem-fuel-cell-h-500-manual.pdf rồi chạy:
    python scripts/so_hoa_h500.py duong/dan/h500.pdf
Đường cong là nét vẽ dày: lấy đường giữa của hai mép nét; quy đổi tọa độ theo tâm các nhãn số trên trục.
Kiểm tra chéo: V·I từ đồ thị U-I so với đồ thị P-I lệch tối đa 2,4 % trên 5-40 A.
"""
import sys, os
import numpy as np
import fitz                      # PyMuPDF
from scipy.optimize import curve_fit

d = fitz.open(sys.argv[1]); p = d[28]; dr = p.get_drawings()


def duong_giua(g):
    P = np.array([(q.x, q.y) for it in g['items'] for q in it[1:] if hasattr(q, 'x')])
    k = int(np.argmin(P[:, 0]))                  # đầu trái của nét
    a, b = P[:k + 1][::-1], P[k:]                # hai mép, cùng đi từ trái sang phải
    xs = np.linspace(max(a[0, 0], b[0, 0]), min(a[:, 0].max(), b[:, 0].max()), 400)
    ia, ib = np.argsort(a[:, 0]), np.argsort(b[:, 0])
    return xs, 0.5 * (np.interp(xs, a[ia, 0], a[ia, 1]) + np.interp(xs, b[ib, 0], b[ib, 1]))


# Đồ thị U-I (nét màu hồng): tâm nhãn trục x 0 A -> 167.55, 45 A -> 460.2; trục y 0 V -> 309.5, 25 V -> 174.6
x, y = duong_giua(dr[45]); I = (x - 167.55) / ((460.2 - 167.55) / 45); V = (309.5 - y) / ((309.5 - 174.6) / 25)
# Đồ thị P-I: trục x 0 A -> 174.05, 45 A -> 458.4; trục y 0 W -> 723.05, 600 W -> 590.55
x2, y2 = duong_giua(dr[73]); I2 = (x2 - 174.05) / ((458.4 - 174.05) / 45); P2 = (723.05 - y2) / ((723.05 - 590.55) / 600)

Ig = np.round(np.arange(0.5, 40.01, 0.5), 2)
Vg, Pg = np.interp(Ig, I, V), np.interp(Ig, I2, P2)
os.makedirs("data", exist_ok=True)
np.savetxt("data/h500_iv.csv", np.c_[Ig, Vg, Pg], delimiter=",", fmt="%.3f",
           header="I_A,V_V,P_W_do_thi_P-I  (so hoa tu so tay Horizon H-500 V1.1 tr.29)", comments="")

f = lambda i, V0, B, R, m, n: V0 - B * np.log(i) - R * i - m * np.exp(n * i)
sel = I >= 1.0
po, _ = curve_fit(f, I[sel], V[sel], p0=[21, 0.5, 0.05, 0.01, 0.1],
                  bounds=([10, 0, 0, 0, 0], [30, 3, 1, 5, 1]), maxfev=50000)
r = V[sel] - f(I[sel], *po)
print("V0, B, R, m, n =", ", ".join("%.5g" % v for v in po))
print("sai số RMS %.3f V, lớn nhất %.3f V trên 1-40 A" % (np.sqrt(np.mean(r ** 2)), np.abs(r).max()))
print("lệch V·I so với đồ thị P-I: lớn nhất %.1f %% (5-40 A)"
      % (100 * np.max(np.abs(Ig * Vg - Pg)[Ig >= 5] / Pg[Ig >= 5])))
