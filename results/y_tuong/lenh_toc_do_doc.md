# Ý tưởng `lenh_toc_do_doc`: Lập quỹ đạo: lệnh tốc độ dốc 0.3 m/s²

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/lenh_toc_do_doc.py](../../y_tuong/lenh_toc_do_doc.py).

**Mô tả.** Lệnh tốc độ khí tăng dần 0.3 m/s² (bước 5 m/s thành dốc khoảng 17 s). Kỳ vọng: ít thời gian ga ở giới hạn tốc độ và ít cắt ga do nguồn; đổi lại RMS sai số tốc độ so với lệnh bậc tăng.

**Nguồn.** Ý tưởng của nhóm (nắn tham chiếu theo giới hạn, cùng hướng với lệnh dốc độ cao của PR #7). GIA_TOC là SIÊU THAM SỐ [0,2; 0,5] m/s², chưa có nguồn: 0,5 m/s² ứng với khoảng 300 W cho tăng tốc ở 30 m/s (m·V·a, 20,7 kg), cỡ phần ắc quy và siêu tụ bù được; 0,2 m/s² là đầu chậm.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_chuan (bậc), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: SOC cuối
- Xấu hơn rõ: RMS sai số tốc độ (m/s)
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Chưa kiểm giới hạn datasheet (chưa có sim/kiem_gioi_han.py).

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 31.2 | 31.2 | 3.28e-04 [-0.0154 – 0.0138] | 8 / 12 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.67 | 1.88 | 0.188 [-4.42e-05 – 0.309] | 1 / 19 / 0 | 1.09e-04 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.78 | 5.62 | 0.256 [-1.89 – 1.25] | 7 / 13 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.2 | 30.9 | 0.0233 [-2.7 – 4.77] | 9 / 11 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.2e+03 | 1.26e+03 | 7.29 [-42.8 – 180] | 10 / 10 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 33.3 | 33.3 | 0 [0 – 0.587] | 0 / 2 / 18 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 4.64 | 4.65 | 0 [-0.04 – 0.51] | 4 / 7 / 9 | 0.65 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 140 | 139 | -0.03 [-2.04 – 1.12] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 34.5 | 34.4 | -0.02 [-4.06 – 0.38] | 10 / 1 / 9 | 0.17 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.5 | 20.5 | 0 [0 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.7 | 0 [-0.022 – 0.00334] | 5 / 4 / 11 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.72 | 0.721 | 0.00112 [-3.46e-05 – 0.00261] | 17 / 3 / 0 | 6.52e-04 | **tốt hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.305 | 0.3 | 0 [-0.01 – 0.01] | 3 / 1 / 16 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0 [-0.01 – 0.02] | 2 / 5 / 13 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.6 | -0.00883 [-0.592 – 0.0848] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.24 | 3.42 | 0.00487 [-0.826 – 1.5] | 7 / 13 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.01 | 8.01 | 0 [-0.08 – 0.82] | 6 / 8 / 6 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 26.7 | 26.7 |
| RMS sai số tốc độ (m/s) | 0.994 | 1.27 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 2.59 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 13.9 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156 | 446 |
| |de| lớn nhất (độ) | 25.9 | 25.9 |
| |lệnh de| lớn nhất (độ) | 25.9 | 25.9 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 0.03 |
| thời gian ở giới hạn tốc độ ga (s) | 38.1 | 37.4 |
| thời gian ga bị cắt do nguồn (s) | 37.6 | 37.6 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 16.5 | 16.5 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.71 |
| SOC cuối | 0.719 | 0.721 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.6 | 43.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.39 | 2.38 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.73 | 7.73 |

Hình: [lenh_toc_do_doc.png](lenh_toc_do_doc.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`1a25263`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/1a25263531ef91a2f9324b21032d532658d532cd) <!-- tl -->
- Chạy lúc 2026-12-17 16:05 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_chuan (bậc); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
