# Ý tưởng `lenh_toc_do_doc`: Lập quỹ đạo: lệnh tốc độ dốc 0.3 m/s²

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/lenh_toc_do_doc.py](../../y_tuong/lenh_toc_do_doc.py).

**Mô tả.** Lệnh tốc độ khí tăng dần 0.3 m/s² (bước 5 m/s thành dốc khoảng 17 s). Kỳ vọng: ít thời gian ga ở giới hạn tốc độ và ít cắt ga do nguồn; đổi lại RMS sai số tốc độ so với lệnh bậc tăng.

**Nguồn.** Ý tưởng của nhóm (nắn tham chiếu theo giới hạn, cùng hướng với lệnh dốc độ cao của PR #7). GIA_TOC là SIÊU THAM SỐ [0,2; 0,5] m/s², chưa có nguồn: 0,5 m/s² ứng với khoảng 300 W cho tăng tốc ở 30 m/s (m·V·a, 20,7 kg), cỡ phần ắc quy và siêu tụ bù được; 0,2 m/s² là đầu chậm.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s)
- Xấu hơn rõ: RMS sai số độ cao (m); RMS sai số tốc độ (m/s)
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **75.0 %** (15/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 0 (McNemar p = 1, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 15.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 12.1 | 0.00642 [-0.0166 – 0.124] | 1 / 17 / 2 | 0.016 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 2.83 | 0.00612 [0 – 0.176] | 0 / 18 / 2 | 0.0037 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 12.4 | 0.0449 [-0.705 – 1.27] | 5 / 13 / 2 | 0.74 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 34.6 | -2.42e-04 [-1.95 – 4.37] | 10 / 8 / 2 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 745 | -0.0202 [-114 – 216] | 11 / 7 / 2 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 39.9 | 0 [-0.059 – 0.727] | 2 / 4 / 14 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 27.9 | 0 [-0.21 – 1.12] | 6 / 9 / 5 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 158 | -0.505 [-3.53 – 0.47] | 17 / 1 / 2 | 0.011 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 74.3 | -1.31 [-7.68 – 0] | 18 / 0 / 2 | 0.0037 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 20.1 | 0 [-0.719 – 0.00248] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.704 | 0.704 | 3.31e-05 [-1.35e-04 – 0.00147] | 15 / 3 / 2 | 0.085 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.31 | 0 [-0.01 – 0.01] | 1 / 3 / 16 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.265 | 0 [-0.01 – 0.01] | 2 / 1 / 17 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.4 | -8.12e-05 [-0.116 – 0.91] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 5.03 | 8.34e-04 [-1.14 – 0.544] | 6 / 12 / 2 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.52 | 0 [-0.1 – 2] | 3 / 5 / 12 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 5.11 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.71 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 3.93 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 18.7 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 188 |
| |de| lớn nhất (độ) | 26.7 | 26.7 |
| |lệnh de| lớn nhất (độ) | 26.7 | 26.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 99 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 99.9 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.697 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.29 |
| |phi| lớn nhất (độ) | 44.7 | 44.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 2.7 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.74 |

Hình: [lenh_toc_do_doc.png](lenh_toc_do_doc.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`33aefc5`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/33aefc5f2f0da43c9df245b7461ce729039b58a2) <!-- tl -->
- Chạy lúc 2026-12-24 17:28 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51631254203) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
