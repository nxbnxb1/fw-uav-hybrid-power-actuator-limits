# Ý tưởng `ems_ac_quy_bu_fc`: EMS: ắc quy bù phần pin nhiên liệu không cấp được

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_ac_quy_bu_fc.py](../../y_tuong/ems_ac_quy_bu_fc.py).

**Mô tả.** Giữ nguyên EMS chia theo tần số, thêm một điều: lệnh công suất ắc quy ≥ max(0, P_tải lọc nhanh / η − P_FC hiện tại). Kỳ vọng: giảm thời gian ga bị nguồn cắt khi leo; đổi lại SOC cuối thấp hơn.

**Nguồn.** Ý tưởng của nhóm. Căn cứ: cơ chế cắt ga trong sim/powertrain.py; giới hạn xả 30C của A123 (sim/powertrain.py, datasheet ANR26650M1A). Liên quan phương án EMS trong PR #7 (docs/PHUONG_AN_EMS.md).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: tỉ lệ thất bại (%); RMS sai số độ cao (m); RMS sai số tốc độ (m/s); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian ở giới hạn góc cánh liệng (s)
- Xấu hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); H2 đã dùng (g); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **40.0 %** (8/20); cặp ý tưởng cứu được / làm hỏng thêm: 7 / 0 (McNemar p = 0.016, tốt hơn). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 8.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 4.94 | -7.01 [-31.3 – -0.0977] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 1.69 | -1.05 [-2.26 – -0.0476] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 5.33 | -7.47 [-50.3 – 1.35] | 15 / 5 / 0 | 0.0029 | **tốt hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 33.2 | -1.27 [-8.21 – 8.53] | 14 / 6 / 0 | 0.49 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 1.23e+03 | 381 [-38.6 – 1.28e+03] | 1 / 19 / 0 | 7.44e-05 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 36.4 | -3.61 [-6.4 – 0] | 18 / 0 / 2 | 0.0024 | **tốt hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 13.2 | -13.1 [-27.4 – -1.11] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 127 | -28.5 [-60.6 – -9.59] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 2.9 | -75.5 [-142 – -26.4] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 19.6 | -0.721 [-2.13 – 1.1] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 6.88e-05 [0 – 2.02e-04] | 0 / 15 / 5 | 0.0065 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.686 | -0.0148 [-0.0388 – -0.00346] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.31 | -0.01 [-0.05 – 0.01] | 12 / 1 / 7 | 0.038 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0.01 [-0.01 – 0.13] | 4 / 13 / 3 | 0.052 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.6 | 0.132 [-0.839 – 1.06] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 4.36 | -0.697 [-24.8 – 2.64] | 14 / 6 / 0 | 0.058 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.08 | -0.04 [-2.06 – 0.23] | 14 / 5 / 1 | 0.12 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 0.987 |
| RMS sai số tốc độ (m/s) | 1.71 | 0.721 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 2.8 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 12.1 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 365 |
| |de| lớn nhất (độ) | 26.7 | 26.8 |
| |lệnh de| lớn nhất (độ) | 26.7 | 26.8 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 0.67 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 0 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.684 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.29 |
| |phi| lớn nhất (độ) | 44.7 | 43.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 1.58 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.81 |

Hình: [ems_ac_quy_bu_fc.png](ems_ac_quy_bu_fc.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 08:07 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
