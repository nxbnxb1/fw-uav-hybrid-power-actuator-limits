# Ý tưởng `leo_theo_cong_suat`: Lập quỹ đạo: giới hạn tốc độ leo theo công suất nguồn khả dụng

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/leo_theo_cong_suat.py](../../y_tuong/leo_theo_cong_suat.py).

**Mô tả.** Giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS chia tần số mốc, chỉ điều biến tốc độ leo của lệnh độ cao theo công suất bus khả dụng (P_avail − P_trim − biên lùi) và mức điện áp siêu tụ (bắt đầu co dưới 32 V). Kỳ vọng: giảm mạnh thời gian ga bị nguồn cắt khi leo; đổi lại leo chậm hơn và RMS độ cao tăng nhẹ theo lệnh gốc.

**Nguồn.** Ý tưởng của nhóm (docs/Y_TUONG.md mục 'Ý tưởng tiếp theo'). Căn cứ vật lý: cân bằng năng lượng leo P_leo ≈ m·g·ḣ / η_prop và cơ chế cắt ga theo P_avail trong sim/model.py + sim/powertrain.py; ETA_PROP_EST, P_DU_PHONG_BUS, V_SC_GIAM_TOC là SIÊU THAM SỐ.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s)
- Xấu hơn rõ: RMS sai số độ cao (m); độ cao thấp hơn lệnh lớn nhất khi rẽ (m)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 11.4 | 5.46 [0.0582 – 12.5] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.61 | -0.0158 [-0.783 – 0.157] | 13 / 7 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 11.5 | 3.24 [-2.86 – 13.2] | 7 / 13 / 0 | 0.1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 30.3 | -0.033 [-5.28 – 4.06] | 11 / 9 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.13e+03 | -15.8 [-211 – 394] | 11 / 9 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 31.5 | 0 [-6.43 – 2.07] | 9 / 7 / 4 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 2.51 | -0.625 [-3.77 – 0.22] | 17 / 3 / 0 | 0.013 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 134 | -4.79 [-17.4 – 1.84] | 17 / 3 / 0 | 0.003 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 15.4 | -12.6 [-43.4 – 4.03] | 16 / 3 / 1 | 0.013 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19 | -0.00464 [-2.93 – 5.68e-14] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 0 [-0.00395 – 0.00827] | 4 / 6 / 10 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.719 | 0.719 | -5.24e-04 [-0.00442 – 8.85e-04] | 7 / 13 / 0 | 0.69 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.3 | 0 [-0.01 – 0.01] | 2 / 4 / 14 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0 [-0.02 – 0.02] | 4 / 7 / 9 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.5 | -0.00151 [-0.678 – 2.69] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 3.75 | 0.501 [-1.03 – 29.9] | 3 / 17 / 0 | 0.01 | **xấu hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 8.05 | 0.005 [-0.2 – 1.77] | 5 / 10 / 5 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 6.49 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.71 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 2.46 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 8.68 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 420 |
| |de| lớn nhất (độ) | 24.7 | 23.9 |
| |lệnh de| lớn nhất (độ) | 24.7 | 23.9 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 5.93 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 5.65 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.719 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 43.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 2.43 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 7.73 |

Hình: [leo_theo_cong_suat.png](leo_theo_cong_suat.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
