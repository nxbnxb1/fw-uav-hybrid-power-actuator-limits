# Ý tưởng `ga_loc_thong_thap`: Lọc thông thấp kênh ga (τ = 0.6 s, f_c ≈ 0.27 Hz)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ga_loc_thong_thap.py](../../y_tuong/ga_loc_thong_thap.py).

**Mô tả.** Cho sai số tốc độ (cmd['Va'] − aux['Va']) qua bộ lọc thông thấp bậc một hằng số thời gian τ = 0.6 s (f_c ≈ 0.27 Hz) trước khi vào bộ PI ga self.V; giữ nguyên mọi vòng khác và hệ số của bộ mốc. Kỳ vọng: loại nhiễu gió tần cao 1–3 Hz để giảm mạnh thời gian ga ở giới hạn tốc độ mà không mất bám tốc độ. Đánh đổi ghi nhận khi thử nhanh (6 cặp gió bm_vua/mil_vua × 3 seed): giảm mạnh thời gian ga ở giới hạn tốc độ (trung vị 137 → 30,9 s, 6/6 cặp) và dao động công suất động cơ đoạn ổn định (−75,5 W, 6/6 cặp), nhưng trễ pha của bộ lọc làm tăng nhẹ RMS sai số tốc độ (+0,041 m/s), RMS sai số độ cao (+0,275 m), thời gian ga bị cắt do nguồn (+6,2 s) và giảm nhẹ SOC cuối (−0,002).

**Nguồn.** Ý tưởng của nhóm (mục 3 'Ý tưởng tiếp theo' trong docs/Y_TUONG.md), dựa trên phát hiện ở docs/GIO_DO.md rằng thời gian ga ở giới hạn tốc độ (0,3 /s) phụ thuộc chủ yếu vào năng lượng gió 1–3 Hz. TAU_LOC_VA = 0,6 s là SIÊU THAM SỐ [0.2, 1.5] s (f_c ≈ 0,27 Hz, nằm dưới dải nhiễu 1–3 Hz và trên băng thông vòng PI tốc độ ~0,064 Hz).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); thời gian ở giới hạn tốc độ ga (s); H2 đã dùng (g)
- Xấu hơn rõ: |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ga bị cắt do nguồn (s); SOC cuối
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 5.69 | 0.214 [-2.13 – 0.764] | 6 / 14 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.65 | 0.0223 [-0.0964 – 0.0708] | 4 / 16 / 0 | 0.32 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 6.57 | -0.00117 [-2.93 – 1.29] | 10 / 10 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 30.3 | -0.142 [-2.05 – 1.29] | 12 / 8 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 992 | -97.4 [-269 – 21.7] | 18 / 2 / 0 | 1.43e-04 | **tốt hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 32.9 | 0.199 [-0.349 – 1.09] | 1 / 19 / 0 | 0.0023 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 3.83 | 0.315 [-0.14 – 0.55] | 2 / 18 / 0 | 0.0047 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 38.8 | -96.1 [-131 – -53.4] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 38.5 | 9.98 [0.7 – 20.3] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.7 | 0.105 [-1.71 – 0.658] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | -0.00256 [-0.00701 – -7.60e-04] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| SOC cuối | lớn hơn | 0.719 | 0.718 | -0.00185 [-0.00293 – -0.00119] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.3 | 0 [-0.01 – 0.01] | 1 / 2 / 17 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0 [-0.02 – 0.02] | 3 / 7 / 10 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.7 | 0.0261 [-0.471 – 0.699] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 3.75 | -0.0975 [-0.671 – 1.92] | 10 / 10 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 8.14 | 0.025 [-0.09 – 2.54] | 5 / 15 / 0 | 0.36 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 0.912 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.738 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 2.1 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 7.18 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 169 |
| |de| lớn nhất (độ) | 24.7 | 24.8 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.8 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 19.3 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 19.3 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.718 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 43.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 2.4 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 7.75 |

Hình: [ga_loc_thong_thap.png](ga_loc_thong_thap.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
