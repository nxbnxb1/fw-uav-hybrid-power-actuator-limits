# Ý tưởng `lap_lich_px4`: Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/lap_lich_px4.py](../../y_tuong/lap_lich_px4.py).

**Mô tả.** Nhân kp_θ, kd_θ của bộ mốc với (V_trim/Va)² theo tốc độ khí đo được. Kỳ vọng: ít dao động hơn ở 30 m/s (dự trữ pha 51° → 68° theo phân tích tuyến tính), các chỉ tiêu khác gần như không đổi.

**Nguồn.** scripts/du_tru_on_dinh.py, results/du_tru_on_dinh.md (cách chỉnh 'px4', theo bài 104, 105 về PX4/ArduPilot ghi trong docstring của script).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_chuan (bậc), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số tốc độ (m/s)
- Xấu hơn rõ: dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); SOC cuối; thời gian ở giới hạn tốc độ cánh liệng (s); thời gian rẽ tới hướng mới ±5° (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Chưa kiểm giới hạn datasheet (chưa có sim/kiem_gioi_han.py).

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 31.2 | 30.8 | 0.113 [-0.752 – 2.02] | 9 / 11 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.67 | 1.6 | -0.0541 [-0.152 – 0.0174] | 15 / 5 / 0 | 0.0063 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.78 | 14.8 | 6.71 [-2.27 – 38.3] | 2 / 18 / 0 | 8.11e-04 | **xấu hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.2 | 29.9 | -0.939 [-7.72 – 3.7] | 12 / 8 / 0 | 0.74 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.2e+03 | 1.09e+03 | -98.5 [-347 – 361] | 16 / 4 / 0 | 0.39 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 33.3 | 36.8 | 3.49 [0.622 – 6.11] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 4.64 | 6.88 | 2.59 [0.38 – 5] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [-0.03 – 0.01] | 3 / 2 / 15 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 140 | 139 | 0.73 [-3.99 – 3.02] | 2 / 17 / 1 | 0.066 | chưa khác rõ |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 34.5 | 34.4 | 1.09 [-9.3 – 5.43] | 3 / 17 / 0 | 0.071 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.5 | 20.3 | -0.112 [-0.403 – 0.125] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 7.98e-04 [-0.011 – 0.0172] | 5 / 15 / 0 | 0.74 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.72 | 0.715 | -0.00271 [-0.00832 – 0.00283] | 3 / 17 / 0 | 0.011 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.305 | 0.3 | 0 [-0.02 – 0.01] | 9 / 1 / 10 | 0.13 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.28 | 0.01 [-0.01 – 0.02] | 2 / 14 / 4 | 0.036 | **xấu hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 45.1 | 0.278 [-0.502 – 2.8] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.24 | 2.14 | -0.903 [-4.94 – 1.98] | 14 / 6 / 0 | 0.17 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.01 | 8.93 | 0.39 [-0.1 – 2.34] | 4 / 16 / 0 | 0.015 | **xấu hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 26.7 | 28.7 |
| RMS sai số tốc độ (m/s) | 0.994 | 1.1 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 24.7 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 0.556 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156 | 145 |
| |de| lớn nhất (độ) | 25.9 | 25.9 |
| |lệnh de| lớn nhất (độ) | 25.9 | 25.9 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 0.03 |
| thời gian ở giới hạn tốc độ ga (s) | 38.1 | 45.4 |
| thời gian ga bị cắt do nguồn (s) | 37.6 | 45 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 16.5 | 16.6 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.719 | 0.708 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.6 | 44.8 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.39 | 0 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.73 | 8.72 |

Hình: [lap_lich_px4.png](lap_lich_px4.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`1a25263`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/1a25263531ef91a2f9324b21032d532658d532cd) <!-- tl -->
- Chạy lúc 2026-12-17 16:05 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_chuan (bậc); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
