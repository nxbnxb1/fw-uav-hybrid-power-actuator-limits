# Ý tưởng `ems_ac_quy_bu_fc`: EMS: ắc quy bù phần pin nhiên liệu không cấp được

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_ac_quy_bu_fc.py](../../y_tuong/ems_ac_quy_bu_fc.py).

**Mô tả.** Giữ nguyên EMS chia theo tần số, thêm một điều: lệnh công suất ắc quy ≥ max(0, P_tải lọc nhanh / η − P_FC hiện tại). Kỳ vọng: giảm thời gian ga bị nguồn cắt khi leo; đổi lại SOC cuối thấp hơn.

**Nguồn.** Ý tưởng của nhóm. Căn cứ: cơ chế cắt ga trong sim/powertrain.py; giới hạn xả 30C của A123 (sim/powertrain.py, datasheet ANR26650M1A). Liên quan phương án EMS trong PR #7 (docs/PHUONG_AN_EMS.md).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_chuan (bậc), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số độ cao (m); RMS sai số tốc độ (m/s); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s)
- Xấu hơn rõ: SOC cuối
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Chưa kiểm giới hạn datasheet (chưa có sim/kiem_gioi_han.py).

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 31.2 | 28.7 | -0.648 [-9.53 – 0.00486] | 19 / 1 / 0 | 9.16e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.67 | 1.56 | -0.107 [-0.983 – 0.00317] | 19 / 1 / 0 | 9.16e-05 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.78 | 5.28 | -0.0165 [-17.2 – 1.07] | 13 / 7 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.2 | 30.5 | -0.00227 [-2.78 – 2.4] | 11 / 9 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.2e+03 | 1.24e+03 | 0.481 [-73.2 – 587] | 9 / 11 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 33.3 | 32 | -1.35 [-5.62 – 0] | 15 / 0 / 5 | 0.0085 | **tốt hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 4.64 | 2.58 | -1.37 [-4.43 – 0.34] | 17 / 3 / 0 | 5.07e-04 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 140 | 125 | -11.8 [-32.6 – -1.06] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 34.5 | 0 | -34.5 [-76.8 – -2.87] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.5 | 20.2 | 0 [-1.25 – 0.746] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 8.11e-05 [-0.00789 – 0.00188] | 7 / 13 / 0 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.72 | 0.716 | -0.00419 [-0.0173 – -0.00107] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.305 | 0.305 | 0 [-0.01 – 0.01] | 2 / 3 / 15 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.265 | 0 [-0.02 – 0.01] | 3 / 4 / 13 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.9 | -1.44e-05 [-0.403 – 0.543] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.24 | 3.22 | 0.00367 [-2.07 – 1.31] | 7 / 13 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.01 | 8.06 | 0 [-0.13 – 1.87] | 5 / 9 / 6 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 26.7 | 25.8 |
| RMS sai số tốc độ (m/s) | 0.994 | 0.776 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 1.94 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 6.61 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156 | 172 |
| |de| lớn nhất (độ) | 25.9 | 25.9 |
| |lệnh de| lớn nhất (độ) | 25.9 | 25.9 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 0.03 |
| thời gian ở giới hạn tốc độ ga (s) | 38.1 | 0.69 |
| thời gian ga bị cắt do nguồn (s) | 37.6 | 0 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 16.5 | 16.5 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.719 | 0.714 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.6 | 44.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.39 | 2.79 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.73 | 7.79 |

Hình: [ems_ac_quy_bu_fc.png](ems_ac_quy_bu_fc.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`1a25263`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/1a25263531ef91a2f9324b21032d532658d532cd) <!-- tl -->
- Chạy lúc 2026-12-17 16:05 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_chuan (bậc); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
