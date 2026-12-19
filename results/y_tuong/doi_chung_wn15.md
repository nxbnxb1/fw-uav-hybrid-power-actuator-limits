# Ý tưởng `doi_chung_wn15`: Đối chứng dương: bộ mốc cũ ωn = 15

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/doi_chung_wn15.py](../../y_tuong/doi_chung_wn15.py).

**Mô tả.** Chỉ đổi ωn vòng góc chúc ngóc từ 9 về 15 rad/s (giá trị cũ). Biết trước là xấu hơn: tự dao động ở 30 m/s do trễ servo. Dùng để kiểm tra khung so sánh, không phải ý tưởng để báo cáo.

**Nguồn.** docs/THI_NGHIEM.md (dự trữ ổn định của bộ mốc có trễ servo), scripts/du_tru_on_dinh.py

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_chuan (bậc), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số độ cao (m)
- Xấu hơn rõ: RMS sai số tốc độ (m/s); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian góc tấn ngoài bao bay (s); H2 đã dùng (g); SOC cuối; độ cao thấp hơn lệnh lớn nhất khi rẽ (m); thời gian rẽ tới hướng mới ±5° (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Chưa kiểm giới hạn datasheet (chưa có sim/kiem_gioi_han.py).
- Kỳ vọng (KY_VONG): **đạt**

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 31.2 | 26.7 | -3.65 [-6.5 – -1.66] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.67 | 2.04 | 0.399 [0.091 – 0.726] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.78 | 7.35 | 1.38 [-6.27 – 3.92] | 4 / 16 / 0 | 0.077 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.2 | 181 | 150 [132 – 171] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.2e+03 | 1.27e+03 | 94.5 [-80.5 – 384] | 3 / 17 / 0 | 0.0019 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 33.3 | 155 | 122 [108 – 155] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 4.64 | 113 | 108 [92.7 – 132] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 61.9 | 61.9 [43.3 – 68.5] | 0 / 20 / 0 | 8.84e-04 | **xấu hơn** |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 140 | 141 | 3.62 [-3.07 – 8.24] | 1 / 19 / 0 | 2.29e-04 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 34.5 | 41.8 | 8.29 [-7.21 – 16.8] | 1 / 19 / 0 | 3.99e-04 | **xấu hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 2.2 | 2.2 [1.59 – 3.57] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| |theta| lớn nhất (độ) | — | 20.5 | 21 | 0.383 [-2.22 – 2.16] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.71 | 0.00646 [-0.0083 – 0.0324] | 4 / 16 / 0 | 0.012 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.72 | 0.714 | -0.00562 [-0.00846 – -0.00192] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.305 | 0.31 | 0 [-0.02 – 0.05] | 4 / 8 / 8 | 0.52 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.28 | 0 [-0.05 – 0.15] | 8 / 9 / 3 | 0.52 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 45.3 | 1.29 [-0.494 – 3.8] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.24 | 4.89 | 1.02 [-1.15 – 5.02] | 4 / 16 / 0 | 0.0028 | **xấu hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.01 | 9.36 | 0.955 [-0.18 – 3.81] | 5 / 15 / 0 | 0.0021 | **xấu hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 26.7 | 23.4 |
| RMS sai số tốc độ (m/s) | 0.994 | 1.57 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 3.47 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 167 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156 | 343 |
| |de| lớn nhất (độ) | 25.9 | 27.5 |
| |lệnh de| lớn nhất (độ) | 25.9 | 130 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 86 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 57.6 |
| thời gian ở giới hạn tốc độ ga (s) | 38.1 | 38.4 |
| thời gian ga bị cắt do nguồn (s) | 37.6 | 37.8 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 2.07 |
| |theta| lớn nhất (độ) | 16.5 | 19.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.719 | 0.712 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.3 |
| |phi| lớn nhất (độ) | 43.6 | 45.1 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.39 | 3.96 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.73 | 8.58 |

Hình: [doi_chung_wn15.png](doi_chung_wn15.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`1a25263`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/1a25263531ef91a2f9324b21032d532658d532cd) <!-- tl -->
- Chạy lúc 2026-12-17 16:05 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_chuan (bậc); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
