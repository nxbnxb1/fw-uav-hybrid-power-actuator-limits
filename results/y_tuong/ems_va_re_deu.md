# Ý tưởng `ems_va_re_deu`: Kết hợp: EMS ắc quy bù FC + rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_va_re_deu.py](../../y_tuong/ems_va_re_deu.py).

**Mô tả.** Kết hợp đồng thời hai cải tiến Vòng 1: (1) EMSBuFC để lệnh công suất ắc quy ≥ max(0, P_tải lọc nhanh / η − P_FC hiện tại), và (2) nắn lệnh hướng quay đều tối đa 10.8 °/s (rẽ phối hợp φ_ref = 30° ở 30 m/s, rẽ 90° khoảng 8 s), chấm sai số theo lệnh gốc của nhiệm vụ. Kỳ vọng cộng dồn: vừa triệt tiêu cắt ga do nguồn khi leo vừa triệt tiêu bão hòa góc/tốc độ cánh liệng khi rẽ; đổi lại SOC cuối thấp hơn một chút (như ems_ac_quy_bu_fc).

**Nguồn.** Ý tưởng của nhóm (kết hợp hai ý tưởng hiệu quả Vòng 1 theo docs/Y_TUONG.md và docs/bao_cao/2026-12-19.md): (1) y_tuong/ems_ac_quy_bu_fc.py (cơ chế cắt ga sim/powertrain.py; giới hạn xả 30,4C / 70 A của A123 ANR26650M1A trong sim/powertrain.py; liên quan docs/PHUONG_AN_EMS.md); (2) y_tuong/re_cong_dan.py (rẽ phối hợp χ̇ = g tan φ / V trong BM — Beard & McLain 2012 Ch. 5–6; φ_ref = 30° là SIÊU THAM SỐ [20, 40]°, chọn 2/3 của φ_max = 45° trong config/aerosonde.toml, lựa chọn F1, để chừa phần dư cho gió).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số độ cao (m); RMS sai số tốc độ (m/s); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s)
- Xấu hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); SOC cuối
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 4.42 | -0.47 [-14 – 0.0226] | 19 / 1 / 0 | 9.73e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.49 | -0.161 [-0.999 – 0.0488] | 15 / 5 / 0 | 0.02 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 5.5 | -0.17 [-17.2 – 0.674] | 13 / 6 / 1 | 0.15 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 29.9 | -0.329 [-8.76 – 1.34] | 15 / 4 / 1 | 0.063 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.26e+03 | 43.3 [-40.4 – 573] | 6 / 13 / 1 | 0.047 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 30.8 | -0.118 [-7.11 – 0] | 10 / 0 / 10 | 0.051 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 2.29 | -0.82 [-5.14 – 0.09] | 15 / 3 / 2 | 0.0096 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 126 | -10.9 [-32.3 – 0.17] | 19 / 1 / 0 | 6.87e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 0 | -29.5 [-76.8 – 0] | 19 / 0 / 1 | 0.0018 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.1 | 0 [-2.75 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 1.38e-04 [-0.00218 – 0.00134] | 2 / 18 / 0 | 0.063 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.719 | 0.716 | -0.00414 [-0.0176 – -1.67e-04] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0 | -0.3 [-0.36 – -0.25] | 20 / 0 / 0 | 0.0013 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.31 – -0.24] | 20 / 0 / 0 | 0.0012 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 44.3 | -0.812 [-6.73 – 2.13] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 2.91 | -0.548 [-3.52 – 1.6] | 12 / 8 / 0 | 0.5 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 7.92 | 0.035 [-1.44 – 1] | 9 / 11 / 0 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 0.94 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.658 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 1.75 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 6.69 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 160 |
| |de| lớn nhất (độ) | 24.7 | 24.7 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 0.76 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 0 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.717 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0 |
| |phi| lớn nhất (độ) | 43.7 | 40 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 2.03 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 8.19 |

Hình: [ems_va_re_deu.png](ems_va_re_deu.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
