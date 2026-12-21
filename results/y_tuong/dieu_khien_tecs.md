# Ý tưởng `dieu_khien_tecs`: Điều khiển dọc: TECS tổng năng lượng (kiểu Lambregts / PX4, bài 107)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/dieu_khien_tecs.py](../../y_tuong/dieu_khien_tecs.py).

**Mô tả.** Thay hai vòng dọc tách kênh (độ cao -> θ_c, tốc độ -> ga) của bộ mốc BM Ch. 6 bằng TECS: ga điều khiển tốc độ tổng năng lượng riêng (ḣ/V + V̇/g), góc chúc ngóc điều khiển phân bố năng lượng (ḣ/V − V̇/g), có giới hạn ḣ/V̇ lệnh và ưu tiên tốc độ khi ga chạm biên. Giữ nguyên vòng trong ωn = 9, kênh ngang và EMS mốc.

**Nguồn.** Bài [107] (Lambregts, TECS; docs/PHUONG_AN_DIEU_KHIEN.md Quyết định 1, phương án C) và thực tiễn PX4/ArduPilot ([104], [105]). Các hệ số KP_E, KI_E, KP_B, KI_B, TAU_H, TAU_V, TAU_DERIV là SIÊU THAM SỐ.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); thời gian ga bị cắt do nguồn (s); H2 đã dùng (g); SOC cuối; thời gian ở giới hạn tốc độ cánh liệng (s)
- Xấu hơn rõ: RMS sai số độ cao (m); RMS sai số tốc độ (m/s); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ở giới hạn góc cánh liệng (s); độ cao thấp hơn lệnh lớn nhất khi rẽ (m); thời gian rẽ tới hướng mới ±5° (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 339 | 333 [287 – 374] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 3.53 | 1.87 [0.86 – 2.24] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 57.1 | 51 [10.9 – 70.3] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 44.7 | 13.6 [1.67 – 23.7] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 874 | -283 [-596 – 305] | 19 / 1 / 0 | 7.31e-04 | **tốt hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 36.2 | 4.44 [-1.52 – 8.75] | 2 / 18 / 0 | 2.67e-04 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 12.2 | 7.79 [4.03 – 13.5] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 44.9 | 44.9 [37.5 – 53.3] | 0 / 20 / 0 | 7.31e-04 | **xấu hơn** |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 198 | 59.4 [44.6 – 76.8] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 0 | -29.5 [-76.8 – 0] | 19 / 0 / 1 | 7.31e-04 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 10.8 | -8.54 [-9.96 – -6.27] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 0.189 | -1.5 [-1.56 – -1.37] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| SOC cuối | lớn hơn | 0.719 | 0.803 | 0.0867 [0.0656 – 0.105] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.335 | 0.03 [0.01 – 0.09] | 0 / 20 / 0 | 7.31e-04 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.23 | -0.03 [-0.13 – -0.01] | 20 / 0 / 0 | 7.31e-04 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 44.3 | -0.533 [-3.17 – 1.04] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 542 | 539 [470 – 611] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 8.8 | 0.335 [0.02 – 2.81] | 0 / 20 / 0 | 7.31e-04 | **xấu hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 5.55 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.849 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 3.65 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 0.236 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 99.8 |
| |de| lớn nhất (độ) | 24.7 | 20.5 |
| |lệnh de| lớn nhất (độ) | 24.7 | 20.5 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0.01 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 6.06 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 6.03 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 11.2 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.7 |
| SOC cuối | 0.718 | 0.723 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 44.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 8.87 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 8.39 |

Hình: [dieu_khien_tecs.png](dieu_khien_tecs.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
