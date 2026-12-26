# Ý tưởng `doi_chung_wn15`: Đối chứng dương: bộ mốc cũ ωn = 15

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/doi_chung_wn15.py](../../y_tuong/doi_chung_wn15.py).

**Mô tả.** Chỉ đổi ωn vòng góc chúc ngóc từ 9 về 15 rad/s (giá trị cũ). Biết trước là xấu hơn: tự dao động ở 30 m/s do trễ servo. Dùng để kiểm tra khung so sánh, không phải ý tưởng để báo cáo.

**Nguồn.** docs/THI_NGHIEM.md (dự trữ ổn định của bộ mốc có trễ servo), scripts/du_tru_on_dinh.py

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: xấu hơn bộ mốc

- Xấu hơn rõ: thêm 5 ca thất bại; RMS sai số tốc độ (m/s); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian góc tấn ngoài bao bay (s); H2 đã dùng (g); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **100.0 %** (20/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 5 (McNemar p = 0.062, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 14; góc tấn 15.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.
- Kỳ vọng (KY_VONG): **đạt**

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 11.5 | -0.63 [-2.6 – 2.18] | 14 / 6 / 0 | 0.58 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 3.03 | 0.436 [0.189 – 0.65] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 12.7 | 1.57 [-2.98 – 3.51] | 5 / 15 / 0 | 0.096 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 142 | 106 [10.5 – 168] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 796 | 52 [-203 – 257] | 6 / 14 / 0 | 0.47 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 179 | 137 [116 – 163] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 130 | 104 [78.5 – 118] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 40.5 | 40.5 [8.85 – 64.1] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 162 | 3.11 [1.37 – 7.84] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 88.8 | 6.5 [1.66 – 20.3] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0.955 | 0.955 [0.06 – 2.14] | 0 / 20 / 0 | 9.73e-04 | **xấu hơn** |
| |theta| lớn nhất (độ) | — | 20.1 | 21.1 | 0.983 [-0.856 – 2.68] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 7.40e-04 [-6.03e-05 – 0.00701] | 1 / 14 / 5 | 0.0081 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.701 | -0.00274 [-0.00612 – -3.34e-05] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.32 | 0.01 [-0.04 – 0.12] | 6 / 11 / 3 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.275 | 0 [-0.09 – 0.1] | 9 / 7 / 4 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.7 | 0.667 [-0.761 – 2.7] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 5.25 | 0.389 [-2.86 – 4.82] | 9 / 11 / 0 | 0.86 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 9.09 | -0.01 [-0.97 – 2.64] | 12 / 8 / 0 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 4.16 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.8 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 3.33 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 163 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 242 |
| |de| lớn nhất (độ) | 26.7 | 27.5 |
| |lệnh de| lớn nhất (độ) | 26.7 | 123 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 93 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 45.7 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 123 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 124 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 1.14 |
| |theta| lớn nhất (độ) | 14.3 | 16.9 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.694 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.29 |
| |phi| lớn nhất (độ) | 44.7 | 44.4 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 4.58 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 9.12 |

Hình: [doi_chung_wn15.png](doi_chung_wn15.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 08:07 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
