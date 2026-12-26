# Ý tưởng `dieu_khien_tecs`: Điều khiển dọc: TECS tổng năng lượng (kiểu Lambregts / PX4, bài 107)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/dieu_khien_tecs.py](../../y_tuong/dieu_khien_tecs.py).

**Mô tả.** Thay hai vòng dọc tách kênh (độ cao -> θ_c, tốc độ -> ga) của bộ mốc BM Ch. 6 bằng TECS: ga điều khiển tốc độ tổng năng lượng riêng (ḣ/V + V̇/g), góc chúc ngóc điều khiển phân bố năng lượng (ḣ/V − V̇/g), có giới hạn ḣ/V̇ lệnh và ưu tiên tốc độ khi ga chạm biên. Giữ nguyên vòng trong ωn = 9, kênh ngang và EMS mốc.

**Nguồn.** Bài [107] (Lambregts, TECS; docs/PHUONG_AN_DIEU_KHIEN.md Quyết định 1, phương án C) và thực tiễn PX4/ArduPilot ([104], [105]). Các hệ số KP_E, KI_E, KP_B, KI_B, TAU_H, TAU_V, TAU_DERIV là SIÊU THAM SỐ.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: thời gian ga bị cắt do nguồn (s); H2 đã dùng (g); SOC cuối
- Xấu hơn rõ: thêm 5 ca thất bại; RMS sai số độ cao (m); RMS sai số tốc độ (m/s); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ở giới hạn góc cánh liệng (s); độ cao thấp hơn lệnh lớn nhất khi rẽ (m)
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **100.0 %** (20/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 5 (McNemar p = 0.062, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng mất kiểm soát 20; độ cao 20.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 364 | 351 [309 – 390] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 3.48 | 0.712 [-0.585 – 1.75] | 4 / 16 / 0 | 0.011 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 64.1 | 46.3 [3.88 – 77.8] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 50.2 | 15.2 [7.22 – 24.4] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 867 | 65.4 [-433 – 849] | 9 / 11 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 41.7 | 2.33 [-2.92 – 6.64] | 3 / 17 / 0 | 0.014 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 35.2 | 8.45 [-9.31 – 27.1] | 5 / 15 / 0 | 0.026 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 58.4 | 58.4 [51.4 – 65.7] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 198 | 39.8 [19.1 – 66.5] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 0 | -75.5 [-146 – -26.4] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 11 | -9.25 [-11.3 – -5.65] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 0.213 | -1.28 [-1.33 – -1.17] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.804 | 0.104 [0.0878 – 0.119] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.34 | 0.025 [-0.01 – 0.08] | 1 / 18 / 1 | 0.0025 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.24 | -0.025 [-0.06 – 0.09] | 14 / 4 / 2 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.2 | -0.0733 [-2.82 – 0.763] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 585 | 579 [510 – 653] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.8 | 0.11 [-0.48 – 2.51] | 7 / 13 / 0 | 0.32 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 12 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.27 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 8.54 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 0.108 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 14.9 |
| |de| lớn nhất (độ) | 26.7 | 22.7 |
| |lệnh de| lớn nhất (độ) | 26.7 | 22.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0.04 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 121 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 121 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 11.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.698 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.31 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.28 |
| |phi| lớn nhất (độ) | 44.7 | 44.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 11.9 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 8.31 |

Hình: [dieu_khien_tecs.png](dieu_khien_tecs.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 08:07 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
