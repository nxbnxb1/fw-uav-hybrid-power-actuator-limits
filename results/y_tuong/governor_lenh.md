# Ý tưởng `governor_lenh`: Reference Governor (K4, bài 102): lọc lệnh thích nghi theo biên cánh lái & nguồn

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/governor_lenh.py](../../y_tuong/governor_lenh.py).

**Mô tả.** Giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS mốc; thêm tầng Reference Governor (K4) lọc lệnh (h, Va, χ) với hệ số bước κ tự co nhỏ khi |δ_e|, |δ_a| vượt 75 % giới hạn góc hoặc tải vượt 85 % công suất nguồn khả dụng. Chấm sai số theo lệnh gốc của nhiệm vụ.

**Nguồn.** Nhánh đối chứng K4 trong docs/PHUONG_AN_DIEU_KHIEN.md mục 2 (bài [102], [73], [75], [83]: reference governor gắn trước bộ lái sẵn có). Các tham số BIEN_LUI_CANH, NGUONG_NGUON, TAU_CO_BAN_* là SIÊU THAM SỐ.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s); thời gian rẽ tới hướng mới ±5° (s)
- Xấu hơn rõ: RMS sai số độ cao (m)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 6.02 | 0.939 [-0.507 – 2.44] | 2 / 18 / 0 | 3.62e-04 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.59 | 0.0173 [-0.191 – 0.207] | 6 / 14 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 5.84 | -0.0881 [-2.17 – 3.85] | 12 / 8 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 30.4 | 0.00128 [-4.19 – 2.58] | 10 / 10 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.09e+03 | -2 [-69.7 – 163] | 11 / 9 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 31.9 | -0.106 [-4.28 – 0.642] | 11 / 5 / 4 | 0.29 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 3.55 | -0.28 [-1.77 – 0.26] | 16 / 3 / 1 | 0.041 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 137 | -0.72 [-4.03 – 0.43] | 15 / 5 / 0 | 0.025 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 25.2 | -1.56 [-10.7 – 2.42] | 15 / 4 / 1 | 0.056 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.8 | 9.56e-05 [-1.68 – 2.03] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | -5.08e-05 [-0.0109 – 0.00246] | 11 / 2 / 7 | 0.11 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.719 | 0.719 | 8.08e-05 [-5.77e-04 – 0.0013] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0 | -0.3 [-0.36 – -0.25] | 20 / 0 / 0 | 0.0014 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.31 – -0.24] | 20 / 0 / 0 | 0.0014 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 45 | 0.467 [-3.59 – 3.69] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 2.7 | -0.207 [-2.43 – 2.12] | 13 / 7 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 6.21 | -1.76 [-3.09 – -0.85] | 20 / 0 / 0 | 0.0014 | **tốt hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 2.22 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.701 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 2.2 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 7.82 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 238 |
| |de| lớn nhất (độ) | 24.7 | 24.9 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.9 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 7.33 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 7.65 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 15.4 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.719 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0 |
| |phi| lớn nhất (độ) | 43.7 | 45.1 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 1.26 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 6.02 |

Hình: [governor_lenh.png](governor_lenh.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
