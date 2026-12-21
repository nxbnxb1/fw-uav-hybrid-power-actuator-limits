# Ý tưởng `re_cong_dan`: Lập quỹ đạo: rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/re_cong_dan.py](../../y_tuong/re_cong_dan.py).

**Mô tả.** Lệnh hướng quay đều tối đa 10.8 °/s (rẽ phối hợp với góc nghiêng 30° ở 30 m/s), rẽ 90° mất khoảng 8 s. Kỳ vọng: ít bão hòa cánh liệng, ít mất độ cao khi rẽ; đổi lại rẽ chậm hơn.

**Nguồn.** Rẽ phối hợp χ̇ = g tan φ / V: BM (Beard & McLain 2012) Ch. 5–6. φ_ref là SIÊU THAM SỐ [20, 40]°, chưa có nguồn: nhóm chọn 2/3 φ_max để chừa phần dư cho gió.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: tốt hơn bộ mốc

- Tốt hơn rõ: thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 4.98 | -0.00587 [-0.173 – 0.056] | 16 / 4 / 0 | 0.41 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.62 | 8.75e-04 [-0.0459 – 0.0551] | 9 / 11 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 5.76 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 30.6 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.08e+03 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 32.2 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 3.68 | 0 [-0.06 – 0.09] | 2 / 5 / 13 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 138 | -0.05 [-0.86 – 0.39] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 29.5 | 0 [-2 – 0.1] | 5 / 3 / 12 | 1 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.4 | 0 [0 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 0 [-0.00246 – 7.01e-04] | 2 / 4 / 14 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.719 | 0.72 | 1.83e-04 [-4.97e-04 – 5.34e-04] | 14 / 6 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0 | -0.3 [-0.36 – -0.25] | 20 / 0 / 0 | 0.0015 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.31 – -0.24] | 20 / 0 / 0 | 0.0015 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.8 | 44.2 | -0.807 [-6.8 – 3.35] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 2.96 | -0.771 [-3.72 – 1.86] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 7.96 | 0.005 [-1.44 – 1] | 10 / 10 / 0 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 0.966 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.702 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 2.01 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 7.42 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 167 |
| |de| lớn nhất (độ) | 24.7 | 24.7 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 17.7 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 18.2 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.719 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0 |
| |phi| lớn nhất (độ) | 43.7 | 40.9 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 2.14 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 8.24 |

Hình: [re_cong_dan.png](re_cong_dan.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
