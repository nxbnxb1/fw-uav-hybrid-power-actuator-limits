# Ý tưởng `lenh_toc_do_doc`: Lập quỹ đạo: lệnh tốc độ dốc 0.3 m/s²

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/lenh_toc_do_doc.py](../../y_tuong/lenh_toc_do_doc.py).

**Mô tả.** Lệnh tốc độ khí tăng dần 0.3 m/s² (bước 5 m/s thành dốc khoảng 17 s). Kỳ vọng: ít thời gian ga ở giới hạn tốc độ và ít cắt ga do nguồn; đổi lại RMS sai số tốc độ so với lệnh bậc tăng.

**Nguồn.** Ý tưởng của nhóm (nắn tham chiếu theo giới hạn, cùng hướng với lệnh dốc độ cao của PR #7). GIA_TOC là SIÊU THAM SỐ [0,2; 0,5] m/s², chưa có nguồn: 0,5 m/s² ứng với khoảng 300 W cho tăng tốc ở 30 m/s (m·V·a, 20,7 kg), cỡ phần ắc quy và siêu tụ bù được; 0,2 m/s² là đầu chậm.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); SOC cuối
- Xấu hơn rõ: RMS sai số tốc độ (m/s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 5 | -0.0014 [-0.244 – 0.113] | 11 / 9 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.82 | 0.131 [-4.42e-05 – 0.32] | 1 / 19 / 0 | 1.09e-04 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 5.31 | -0.249 [-1.82 – 1.41] | 11 / 9 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 31.6 | -0.00253 [-2.96 – 3.98] | 10 / 10 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.12e+03 | 13.7 [-36.7 – 163] | 8 / 12 / 0 | 0.61 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 32.8 | 0 [0 – 3.46] | 0 / 2 / 18 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 3.92 | 0 [-0.03 – 0.53] | 3 / 7 / 10 | 0.61 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 138 | -0.405 [-1.74 – 0.41] | 17 / 3 / 0 | 0.0063 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 28.6 | -1.21 [-4.83 – 0] | 17 / 0 / 3 | 0.005 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.4 | 0 [-0.736 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 0 [-5.54e-04 – 0.00611] | 3 / 3 / 14 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.719 | 0.72 | 4.17e-04 [-3.47e-05 – 0.00367] | 17 / 3 / 0 | 8.58e-04 | **tốt hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.305 | 0 [-0.01 – 0.01] | 2 / 2 / 16 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0 [0 – 0.02] | 0 / 8 / 12 | 0.1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.6 | -0.00273 [-0.684 – 0.114] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 3.43 | 0.0155 [-0.661 – 1.57] | 5 / 15 / 0 | 0.77 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 7.97 | 0.005 [-0.23 – 0.86] | 1 / 10 / 9 | 0.57 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 0.923 |
| RMS sai số tốc độ (m/s) | 0.702 | 1.06 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 3.22 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 13.4 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 483 |
| |de| lớn nhất (độ) | 24.7 | 24.7 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 14.1 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 14.5 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.718 | 0.72 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 43.8 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 3.3 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 7.77 |

Hình: [lenh_toc_do_doc.png](lenh_toc_do_doc.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
