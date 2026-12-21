# Ý tưởng `doi_chung_wn15`: Đối chứng dương: bộ mốc cũ ωn = 15

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/doi_chung_wn15.py](../../y_tuong/doi_chung_wn15.py).

**Mô tả.** Chỉ đổi ωn vòng góc chúc ngóc từ 9 về 15 rad/s (giá trị cũ). Biết trước là xấu hơn: tự dao động ở 30 m/s do trễ servo. Dùng để kiểm tra khung so sánh, không phải ý tưởng để báo cáo.

**Nguồn.** docs/THI_NGHIEM.md (dự trữ ổn định của bộ mốc có trễ servo), scripts/du_tru_on_dinh.py

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số độ cao (m)
- Xấu hơn rõ: RMS sai số tốc độ (m/s); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian góc tấn ngoài bao bay (s); H2 đã dùng (g); SOC cuối; độ cao thấp hơn lệnh lớn nhất khi rẽ (m); thời gian rẽ tới hướng mới ±5° (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.
- Kỳ vọng (KY_VONG): **đạt**

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 3.1 | -1.66 [-4.37 – -0.608] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.92 | 0.311 [0.00723 – 0.725] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 6.97 | 1.42 [-6.35 – 5.1] | 7 / 13 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 182 | 151 [123 – 165] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.16e+03 | 57 [-67.1 – 382] | 3 / 17 / 0 | 0.0097 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 150 | 118 [104 – 147] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 105 | 103 [75 – 127] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 61 | 61 [42.8 – 73.4] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 141 | 3.39 [0.7 – 8.16] | 0 / 20 / 0 | 8.84e-04 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 38.5 | 7.54 [0 – 18.9] | 0 / 19 / 1 | 0.0012 | **xấu hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 2.07 | 2.07 [0.74 – 3.46] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| |theta| lớn nhất (độ) | — | 19.4 | 20.9 | 1.35 [-0.999 – 2.25] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.71 | 0.00967 [3.65e-04 – 0.0294] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.719 | 0.714 | -0.00569 [-0.00852 – -0.00199] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.3 | 0 [-0.03 – 0.02] | 6 / 9 / 5 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.28 | 0.015 [-0.05 – 0.44] | 8 / 11 / 1 | 0.43 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.9 | 0.444 [-0.453 – 3.45] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 4.96 | 1.76 [-1.32 – 7.26] | 6 / 14 / 0 | 0.012 | **xấu hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 9.14 | 0.86 [-1.44 – 4.1] | 5 / 15 / 0 | 0.01 | **xấu hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 0.983 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.683 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 3.3 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 168 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 316 |
| |de| lớn nhất (độ) | 24.7 | 27.5 |
| |lệnh de| lớn nhất (độ) | 24.7 | 126 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 54.9 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 59.4 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 15 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 15.1 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 2.1 |
| |theta| lớn nhất (độ) | 13.7 | 17 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.711 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.31 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.3 |
| |phi| lớn nhất (độ) | 43.7 | 44.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 3.77 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 8.7 |

Hình: [doi_chung_wn15.png](doi_chung_wn15.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
