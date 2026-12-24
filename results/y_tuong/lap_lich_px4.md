# Ý tưởng `lap_lich_px4`: Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/lap_lich_px4.py](../../y_tuong/lap_lich_px4.py).

**Mô tả.** Nhân kp_θ, kd_θ của bộ mốc với (V_trim/Va)² theo tốc độ khí đo được. Kỳ vọng: ít dao động hơn ở 30 m/s (dự trữ pha 51° → 68° theo phân tích tuyến tính), các chỉ tiêu khác gần như không đổi.

**Nguồn.** scripts/du_tru_on_dinh.py, results/du_tru_on_dinh.md (cách chỉnh 'px4', theo bài 104, 105 về PX4/ArduPilot ghi trong docstring của script).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: xấu hơn bộ mốc

- Xấu hơn rõ: |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s)
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **75.0 %** (15/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 0 (McNemar p = 1, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 15.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 11.9 | 0.0159 [-0.353 – 0.523] | 8 / 12 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 2.86 | -0.0141 [-0.087 – 0.0779] | 14 / 6 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 13.1 | 0.31 [-1.18 – 10.8] | 4 / 16 / 0 | 0.12 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 35.6 | 0.802 [-1.9 – 5.69] | 9 / 11 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 690 | -3.39 [-258 – 123] | 10 / 10 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 45.9 | 5.53 [0.312 – 10.3] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 32.5 | 3.54 [0.61 – 7.54] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [-0.04 – 0] | 2 / 0 / 18 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 159 | 0.5 [-0.74 – 2.06] | 5 / 15 / 0 | 0.029 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 77.9 | 0.68 [-1.93 – 5.6] | 6 / 14 / 0 | 0.51 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 19.9 | -0.0636 [-1.52 – 0.535] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 0 [-2.13e-04 – 0.00141] | 8 / 7 / 5 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.704 | 0.703 | -3.69e-04 [-0.00213 – 6.34e-04] | 4 / 16 / 0 | 0.058 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.31 | 0 [-0.02 – 0.01] | 4 / 4 / 12 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0 [-0.03 – 0.02] | 4 / 9 / 7 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.2 | -0.0101 [-0.972 – 0.902] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 4.98 | -0.162 [-1.8 – 3.76] | 12 / 8 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.28 | -0.01 [-2.13 – 1.85] | 11 / 9 / 0 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 4.76 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.74 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 3.83 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 15.7 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 81 |
| |de| lớn nhất (độ) | 26.7 | 27.3 |
| |lệnh de| lớn nhất (độ) | 26.7 | 27.3 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 100 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 101 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.697 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.29 |
| |phi| lớn nhất (độ) | 44.7 | 44.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 4.51 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 8.08 |

Hình: [lap_lich_px4.png](lap_lich_px4.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:54 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
