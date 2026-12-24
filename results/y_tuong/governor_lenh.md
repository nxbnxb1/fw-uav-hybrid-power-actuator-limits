# Ý tưởng `governor_lenh`: Reference Governor (K4, bài 102): lọc lệnh thích nghi theo biên cánh lái & nguồn

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/governor_lenh.py](../../y_tuong/governor_lenh.py).

**Mô tả.** Giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS mốc; thêm tầng Reference Governor (K4) lọc lệnh (h, Va, χ) với hệ số bước κ tự co nhỏ khi |δ_e|, |δ_a| vượt 75 % giới hạn góc hoặc tải vượt 85 % công suất nguồn khả dụng. Chấm sai số theo lệnh gốc của nhiệm vụ.

**Nguồn.** Nhánh đối chứng K4 trong docs/PHUONG_AN_DIEU_KHIEN.md mục 2 (bài [102], [73], [75], [83]: reference governor gắn trước bộ lái sẵn có). Các tham số BIEN_LUI_CANH, NGUONG_NGUON, TAU_CO_BAN_* là SIÊU THAM SỐ.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s); thời gian rẽ tới hướng mới ±5° (s)
- Xấu hơn rõ: thêm 1 ca thất bại; RMS sai số độ cao (m)
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **80.0 %** (16/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 1 (McNemar p = 1, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 16.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 12.9 | 1.26 [-0.0825 – 3.23] | 2 / 18 / 0 | 6.16e-04 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 2.96 | 0.0217 [-0.083 – 0.499] | 8 / 12 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 14.9 | 0.955 [-2.68 – 7.24] | 8 / 12 / 0 | 0.53 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 35.7 | -0.0264 [-2.3 – 4.53] | 11 / 9 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 913 | 7.41 [-218 – 532] | 9 / 11 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 39.7 | -0.0431 [-3.99 – 1.5] | 12 / 6 / 2 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 24.9 | -1.67 [-4.17 – 1.65] | 18 / 2 / 0 | 0.0063 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 157 | -1.19 [-4.22 – 0.44] | 19 / 1 / 0 | 2.54e-04 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 75.3 | -3.77 [-10.8 – 0.73] | 18 / 2 / 0 | 4.81e-04 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 20.5 | -0.131 [-2.12 – 1.66] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 0 [-9.41e-04 – 0] | 4 / 0 / 16 | 0.68 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.704 | 0.704 | 3.21e-04 [-0.00153 – 0.00121] | 15 / 5 / 0 | 0.39 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0 | -0.31 [-0.41 – -0.25] | 20 / 0 / 0 | 0.0012 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.3 – -0.14] | 20 / 0 / 0 | 0.0013 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.4 | 44.7 | 0.347 [-7.84 – 2.77] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 6.12 | -0.461 [-7.7 – 3.34] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 7.37 | -0.84 [-3.28 – 0.67] | 17 / 3 / 0 | 0.015 | **tốt hơn** |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 10.5 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.47 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 12.1 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 22.4 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 76.8 |
| |de| lớn nhất (độ) | 26.7 | 27.4 |
| |lệnh de| lớn nhất (độ) | 26.7 | 27.4 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 89.1 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 90.9 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 16.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.696 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0 |
| |phi| lớn nhất (độ) | 44.7 | 44.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 6.78 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.34 |

Hình: [governor_lenh.png](governor_lenh.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`33aefc5`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/33aefc5f2f0da43c9df245b7461ce729039b58a2) <!-- tl -->
- Chạy lúc 2026-12-24 17:28 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51631254203) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
