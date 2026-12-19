# Ý tưởng `lap_lich_px4`: Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/lap_lich_px4.py](../../y_tuong/lap_lich_px4.py).

**Mô tả.** Nhân kp_θ, kd_θ của bộ mốc với (V_trim/Va)² theo tốc độ khí đo được. Kỳ vọng: ít dao động hơn ở 30 m/s (dự trữ pha 51° → 68° theo phân tích tuyến tính), các chỉ tiêu khác gần như không đổi.

**Nguồn.** scripts/du_tru_on_dinh.py, results/du_tru_on_dinh.md (cách chỉnh 'px4', theo bài 104, 105 về PX4/ArduPilot ghi trong docstring của script).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số tốc độ (m/s)
- Xấu hơn rõ: RMS sai số độ cao (m); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); SOC cuối; thời gian ở giới hạn tốc độ cánh liệng (s); thời gian rẽ tới hướng mới ±5° (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 8.71 | 1.54 [-0.622 – 9.64] | 2 / 18 / 0 | 8.11e-04 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.56 | -0.0426 [-0.18 – 0.0307] | 14 / 6 / 0 | 0.038 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 14.7 | 5.66 [-2.27 – 37] | 3 / 17 / 0 | 0.0027 | **xấu hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 30.6 | -1.75 [-7.5 – 3.79] | 14 / 6 / 0 | 0.14 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.04e+03 | -136 [-331 – 361] | 14 / 6 / 0 | 0.49 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 33.9 | 2.28 [0.282 – 6.78] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 4.96 | 1.53 [0.1 – 5] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [-0.03 – 0] | 1 / 0 / 19 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 139 | 0.505 [-1.88 – 2.89] | 5 / 15 / 0 | 0.1 | chưa khác rõ |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 30.1 | -0.065 [-3.64 – 4.92] | 10 / 9 / 1 | 1 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.2 | -0.0717 [-0.416 – 0.385] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 8.17e-04 [-0.0073 – 0.0148] | 4 / 16 / 0 | 0.24 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.719 | 0.716 | -0.00271 [-0.00818 – 0.00251] | 4 / 16 / 0 | 0.0059 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.3 | 0 [-0.02 – 0.01] | 8 / 3 / 9 | 0.53 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.28 | 0.01 [-0.01 – 0.02] | 2 / 15 / 3 | 0.022 | **xấu hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 45 | 0.337 [-0.391 – 3.59] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 2.27 | -1.42 [-5.3 – 2.76] | 14 / 6 / 0 | 0.14 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 8.93 | 0.45 [-0.09 – 2.37] | 5 / 15 / 0 | 0.0082 | **xấu hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 11.3 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.758 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 20.9 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 0.5 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 151 |
| |de| lớn nhất (độ) | 24.7 | 24.6 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.6 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 33.9 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 33.9 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.707 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 44.8 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 0 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 8.74 |

Hình: [lap_lich_px4.png](lap_lich_px4.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`edca340`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/edca34077f52e284f591b05b251081d1c6e0e0cd) <!-- tl -->
- Chạy lúc 2026-12-19 14:13 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50493961189) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
