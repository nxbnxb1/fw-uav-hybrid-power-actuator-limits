# Gió đo thật so với Dryden khớp từ chính chuỗi đó (tạo bởi scripts/thu_gio_do.py)

Issue #1 mục 3. Giải thích, giới hạn của dữ liệu: [docs/GIO_DO.md](../docs/GIO_DO.md). Dữ liệu: [data/gio_do/](../data/gio_do/README.md).

## Chuỗi đo và tham số Dryden khớp

| Đại lượng | Giá trị |
|---|---|
| Gió trung bình U | 7.77 m/s |
| σu (sau khi trừ xu hướng tuyến tính) | 1.52 m/s (cường độ rối 20 %) |
| Độ lệch (skewness), độ nhọn dư (kurtosis) | 0.29; 0.06 (Gauss: 0; 0) |
| Thang thời gian tích phân T (R cắt 0 sau 22.8 s) | 8.78 s → Lu = U·T = 68 m |
| Khớp phổ trên 0.005–0.1 Hz | σu = 1.45 m/s, Lu = 98 m |
| Lọc thông thấp bậc một khớp phần tần cao (0,005–2 Hz) | f_c = 0.82 Hz ở điểm đo (= 2.63 Hz với máy bay); nếu do phong kế chén thì d = U/(2π f_c) = 1.5 m |
| Độ dài chuỗi đo theo quãng đường (Taylor) | 4.66 km; máy bay 25 m/s đi hết trong 187 s, sau đó phát bản phản chiếu |

Phổ: [gio_do_pho.png](gio_do_pho.png). Diễn biến: [gio_do.png](gio_do.png).

## Bộ mốc chịu gió đo và gió Dryden (chỉ kênh dọc)

Ô Dryden: trung vị [5 % – 95 %] qua các chuỗi hợp lệ (tối đa 30 chuỗi; lần chạy HỎNG vượt giới hạn datasheet mức `hong` bị loại khỏi phân bố). Cột "bách phân vị": vị trí của chuỗi đo (xuôi / đảo chiều) trong phân bố Dryden; dưới 5 hoặc trên 95 là nằm ngoài dải thường gặp của Dryden.

| Chỉ tiêu | Không gió | Đo, xuôi | Đo, đảo chiều | Dryden (σ, L tích phân) | bách phân vị | Dryden (σ, L khớp phổ) | bách phân vị | Dryden khớp phổ + lọc thông thấp | bách phân vị |
|---|---|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | 5.11 | 6.71 | 7.65 | 6.77 [3.92 – 11.3] | 47 / 67 | 6.2 [3.25 – 10.6] | 60 / 73 | 6.17 [3.22 – 10.5] | 60 / 73 |
| RMS sai số tốc độ (m/s) | 1.71 | 2.39 | 2.33 | 2.28 [1.79 – 2.74] | 57 / 53 | 2.09 [1.59 – 2.6] | 70 / 63 | 2.06 [1.55 – 2.58] | 77 / 67 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 13.4 | 5.92 | 5.86 [4.07 – 10.6] | 100 / 53 | 5.28 [4.09 – 9.96] | 100 / 57 | 5.36 [4.12 – 9.83] | 100 / 57 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 20.6 | 19.8 | 20.6 [18.5 – 22] | 50 / 23 | 19.6 [18 – 21.7] | 63 / 57 | 19.3 [17.5 – 21.5] | 70 / 60 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 881 | 493 | 1.01e+03 [672 – 1.16e+03] | 37 / 0 | 826 [581 – 1.06e+03] | 63 / 0 | 775 [499 – 1e+03] | 70 / 7 |
| |de| lớn nhất (độ) | 26.7 | 27.5 | 27.5 | 27.5 [27.5 – 27.5] | 50 / 50 | 27.5 [27.5 – 27.5] | 50 / 50 | 27.5 [27.5 – 27.5] | 50 / 50 |
| |lệnh de| lớn nhất (độ) | 26.7 | 34.2 | 32.5 | 32.1 [30.1 – 34.9] | 90 / 60 | 31.1 [29.4 – 33] | 100 / 80 | 31 [29.3 – 32.9] | 100 / 90 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 10.3 | 12.2 | 11.7 [6.55 – 19.9] | 37 / 57 | 9.32 [4.46 – 16.2] | 60 / 67 | 9.2 [4.45 – 16] | 60 / 67 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 120 | 123 | 167 [163 – 170] | 0 / 0 | 157 [152 – 162] | 0 / 0 | 94.2 [79.2 – 107] | 100 / 100 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 87.6 | 87.9 | 72.1 [56.6 – 83.4] | 97 / 97 | 81.5 [63.7 – 95.4] | 83 / 87 | 87.8 [71.7 – 102] | 50 / 50 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| |theta| lớn nhất (độ) | 14.3 | 16.4 | 18.6 | 17.2 [15.6 – 18.8] | 23 / 93 | 16.7 [15.6 – 18.1] | 40 / 100 | 16.7 [15.6 – 18.1] | 33 / 97 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| H2 đã dùng (g) | 1.5 | 1.5 | 1.5 | 1.5 [1.5 – 1.5] | 13 / 65 | 1.5 [1.5 – 1.5] | 13 / 62 | 1.5 [1.5 – 1.5] | 13 / 62 |
| SOC cuối | 0.697 | 0.699 | 0.698 | 0.7 [0.697 – 0.703] | 10 / 10 | 0.7 [0.696 – 0.702] | 27 / 27 | 0.699 [0.696 – 0.702] | 40 / 37 |

## Kết luận tự động

- Mất kiểm soát: gió đo 0/2 lần; Dryden (σ, L tích phân) 0/30, Dryden (σ, L khớp phổ) 0/30, Dryden khớp phổ + lọc thông thấp 0/30.
- HỎNG vượt giới hạn datasheet (bị loại khỏi phân bố 5–95 % của Dryden): không gió 0/1 lần; gió đo 0/2 lần; Dryden (σ, L tích phân) 0/30, Dryden (σ, L khớp phổ) 0/30, Dryden khớp phổ + lọc thông thấp 0/30.
- Cảnh báo datasheet (không làm hỏng lần chạy): không gió 0; gió đo 1 / 1; Dryden (σ, L tích phân) trung vị 1, Dryden (σ, L khớp phổ) trung vị 1, Dryden khớp phổ + lọc thông thấp trung vị 1.
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden (σ, L tích phân): dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s)
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden (σ, L khớp phổ): dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); |lệnh de| lớn nhất (độ); thời gian ở giới hạn tốc độ ga (s)
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden khớp phổ + lọc thông thấp: dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn tốc độ ga (s)
- Đây là MỘT chuỗi đo, một kênh, cảm biến có dấu hiệu lọc tần cao (docs/GIO_DO.md): chỉ là kiểm chứng ban đầu.

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 07:46 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30
- Chuỗi đo: data/gio_do/mhkit_uWind_80m.csv; V = 25 m/s; lệnh lenh_doc (độ cao dốc khả thi); bộ mốc ωn = 9; Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
