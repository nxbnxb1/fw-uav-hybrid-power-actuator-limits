# Ý tưởng `re_cong_dan`: Lập quỹ đạo: rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/re_cong_dan.py](../../y_tuong/re_cong_dan.py).

**Mô tả.** Lệnh hướng quay đều tối đa 10.8 °/s (rẽ phối hợp với góc nghiêng 30° ở 30 m/s), rẽ 90° mất khoảng 8 s. Kỳ vọng: ít bão hòa cánh liệng, ít mất độ cao khi rẽ; đổi lại rẽ chậm hơn.

**Nguồn.** Rẽ phối hợp χ̇ = g tan φ / V: BM (Beard & McLain 2012) Ch. 5–6. φ_ref là SIÊU THAM SỐ [20, 40]°, chưa có nguồn: nhóm chọn 2/3 φ_max để chừa phần dư cho gió.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_chuan (bậc), 200 s.

## Kết luận: tốt hơn bộ mốc

- Tốt hơn rõ: thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Chưa kiểm giới hạn datasheet (chưa có sim/kiem_gioi_han.py).

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 31.2 | 31.2 | -0.0014 [-0.0164 – 0.00646] | 14 / 6 / 0 | 0.9 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.67 | 1.67 | 0.00121 [-0.0407 – 0.0557] | 9 / 11 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.78 | 5.78 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.2 | 30.2 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.2e+03 | 1.2e+03 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 33.3 | 33.3 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 4.64 | 4.59 | 0 [-0.11 – 0.1] | 4 / 5 / 11 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 140 | 140 | -0.01 [-0.62 – 0.35] | 10 / 10 / 0 | 1 | chưa khác rõ |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 34.5 | 34.5 | 0 [-1.54 – 0.24] | 3 / 2 / 15 | 1 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.5 | 20.5 | 0 [0 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 0 [-0.00364 – 6.16e-04] | 2 / 5 / 13 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.72 | 0.72 | 1.83e-04 [-4.97e-04 – 5.34e-04] | 15 / 5 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.305 | 0 | -0.305 [-0.36 – -0.25] | 20 / 0 / 0 | 0.0015 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.31 – -0.24] | 20 / 0 / 0 | 0.0015 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 44 | -0.917 [-6.67 – 2.12] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.24 | 2.21 | -0.814 [-3.72 – 2.51] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.01 | 7.94 | -0.005 [-1.53 – 0.98] | 10 / 10 / 0 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 26.7 | 26.7 |
| RMS sai số tốc độ (m/s) | 0.994 | 0.996 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 1.91 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 6.46 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156 | 156 |
| |de| lớn nhất (độ) | 25.9 | 25.9 |
| |lệnh de| lớn nhất (độ) | 25.9 | 25.9 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 0.03 |
| thời gian ở giới hạn tốc độ ga (s) | 38.1 | 38.1 |
| thời gian ga bị cắt do nguồn (s) | 37.6 | 37.6 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 16.5 | 16.5 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.719 | 0.719 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0 |
| |phi| lớn nhất (độ) | 43.6 | 43.4 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.39 | 2.88 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.73 | 7.73 |

Hình: [re_cong_dan.png](re_cong_dan.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`1a25263`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/1a25263531ef91a2f9324b21032d532658d532cd) <!-- tl -->
- Chạy lúc 2026-12-17 16:05 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_chuan (bậc); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
