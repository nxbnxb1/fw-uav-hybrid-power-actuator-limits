# Ý tưởng `doi_chung_wn15`: Đối chứng dương: bộ mốc cũ ωn = 15

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/doi_chung_wn15.py](../../y_tuong/doi_chung_wn15.py).

**Mô tả.** Chỉ đổi ωn vòng góc chúc ngóc từ 9 về 15 rad/s (giá trị cũ). Biết trước là xấu hơn: tự dao động ở 30 m/s do trễ servo. Dùng để kiểm tra khung so sánh, không phải ý tưởng để báo cáo.

**Nguồn.** docs/THI_NGHIEM.md (dự trữ ổn định của bộ mốc có trễ servo), scripts/du_tru_on_dinh.py

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: xấu hơn bộ mốc

- Xấu hơn rõ: RMS sai số tốc độ (m/s); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian góc tấn ngoài bao bay (s); H2 đã dùng (g); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **0.0 %** (0/20), ý tưởng **0.0 %** (0/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 0 (McNemar p = 1, chưa khác rõ).
- Cặp cùng hoàn thành (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.
- Kỳ vọng (KY_VONG): **đạt**

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp cùng hoàn thành, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 11.5 | -0.588 [-2.57 – 2.18] | 14 / 6 / 0 | 0.58 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 3.03 | 0.43 [0.188 – 0.65] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 12.7 | 1.53 [-2.85 – 4.41] | 5 / 15 / 0 | 0.085 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 144 | 106 [10.5 – 166] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 813 | 53.5 [-203 – 257] | 4 / 16 / 0 | 0.29 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 179 | 137 [110 – 163] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 127 | 103 [79.4 – 118] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 40.1 | 40.1 [8.94 – 63.9] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 162 | 2.8 [1.03 – 8.98] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 89.2 | 6.84 [1.46 – 23.1] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 1.15 | 1.15 [0.1 – 2.17] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| |theta| lớn nhất (độ) | — | 20.1 | 21.1 | 1.04 [-0.856 – 3.39] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 7.40e-04 [-6.03e-05 – 0.00701] | 1 / 14 / 5 | 0.0081 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.701 | -0.00247 [-0.00616 – -9.88e-05] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.32 | 0.01 [-0.04 – 0.12] | 4 / 12 / 4 | 0.58 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.26 | -0.005 [-0.09 – 0.09] | 10 / 7 / 3 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.6 | 0.403 [-0.761 – 2.7] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 5.09 | 0.968 [-3.25 – 4.81] | 6 / 14 / 0 | 0.58 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 9.11 | 0.1 [-0.46 – 2.61] | 9 / 10 / 1 | 0.58 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 4.16 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.79 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 3.08 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 168 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 196 |
| |de| lớn nhất (độ) | 26.7 | 27.5 |
| |lệnh de| lớn nhất (độ) | 26.7 | 137 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 92.6 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 45.3 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 122 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 123 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 1.13 |
| |theta| lớn nhất (độ) | 14.3 | 17 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.694 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.31 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.36 |
| |phi| lớn nhất (độ) | 44.7 | 45.5 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 4.11 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 8.99 |

Hình: [doi_chung_wn15.png](doi_chung_wn15.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`d6a9f65`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/d6a9f652964766392de5f129552c822b23e5c7bc) <!-- tl -->
- Chạy lúc 2026-12-22 11:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51042599427) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
