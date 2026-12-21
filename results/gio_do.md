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
| RMS sai số độ cao (m) | 0.934 | 1.95 | 1.66 | 1.73 [1.27 – 2.38] | 73 / 37 | 1.5 [1.18 – 2.01] | 93 / 73 | 1.47 [1.18 – 1.99] | 93 / 73 |
| RMS sai số tốc độ (m/s) | 0.702 | 1.49 | 1.28 | 1.36 [1.26 – 1.58] | 87 / 17 | 1.21 [1.08 – 1.44] | 97 / 80 | 1.18 [1.04 – 1.41] | 97 / 83 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 2.54 | 2.64 | 3.79 [2.68 – 4.85] | 0 / 0 | 3.25 [2.4 – 4.52] | 10 / 13 | 3.17 [2.31 – 4.27] | 17 / 20 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 9.79 | 11.9 | 14.2 [10.6 – 16.5] | 0 / 20 | 12.2 [10.1 – 15] | 3 / 37 | 11.3 [9.18 – 14.5] | 17 / 63 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 1.16e+03 | 929 | 1.2e+03 [1.03e+03 – 1.43e+03] | 40 / 3 | 1.08e+03 [934 – 1.27e+03] | 87 / 3 | 1.05e+03 [880 – 1.26e+03] | 90 / 23 |
| |de| lớn nhất (độ) | 24.7 | 26.9 | 25.6 | 26.6 [25.9 – 27.5] | 67 / 3 | 26.1 [25.4 – 26.8] | 97 / 10 | 26 [25.5 – 26.6] | 100 / 17 |
| |lệnh de| lớn nhất (độ) | 24.7 | 26.9 | 25.6 | 26.6 [25.9 – 27.6] | 67 / 3 | 26.1 [25.4 – 26.8] | 97 / 10 | 26 [25.5 – 26.6] | 100 / 17 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 | 0 | 0 [0 – 0.0785] | 45 / 45 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 73.9 | 72.7 | 153 [150 – 156] | 0 / 0 | 136 [131 – 141] | 0 / 0 | 29.9 [17.5 – 47.3] | 100 / 100 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 22 | 18.9 | 15.7 [5.84 – 27.1] | 87 / 67 | 16.4 [3.63 – 33.9] | 70 / 57 | 18.7 [4.73 – 37.4] | 60 / 50 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| |theta| lớn nhất (độ) | 13.7 | 15.7 | 16.1 | 15.6 [14.5 – 17] | 57 / 70 | 15 [14.2 – 16.4] | 83 / 90 | 15.1 [14.2 – 16.4] | 80 / 90 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| H2 đã dùng (g) | 1.71 | 1.71 | 1.71 | 1.71 [1.7 – 1.72] | 23 / 37 | 1.71 [1.7 – 1.72] | 20 / 43 | 1.71 [1.7 – 1.72] | 20 / 47 |
| SOC cuối | 0.718 | 0.718 | 0.717 | 0.72 [0.717 – 0.723] | 17 / 10 | 0.719 [0.716 – 0.722] | 33 / 27 | 0.718 [0.715 – 0.721] | 40 / 37 |

## Kết luận tự động

- Mất kiểm soát: gió đo 0/2 lần; Dryden (σ, L tích phân) 0/30, Dryden (σ, L khớp phổ) 0/30, Dryden khớp phổ + lọc thông thấp 0/30.
- HỎNG vượt giới hạn datasheet (bị loại khỏi phân bố 5–95 % của Dryden): không gió 0/1 lần; gió đo 0/2 lần; Dryden (σ, L tích phân) 0/30, Dryden (σ, L khớp phổ) 0/30, Dryden khớp phổ + lọc thông thấp 0/30.
- Cảnh báo datasheet (không làm hỏng lần chạy): không gió 2; gió đo 2 / 2; Dryden (σ, L tích phân) trung vị 2, Dryden (σ, L khớp phổ) trung vị 2, Dryden khớp phổ + lọc thông thấp trung vị 2.
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden (σ, L tích phân): dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); |de| lớn nhất (độ); |lệnh de| lớn nhất (độ); thời gian ở giới hạn tốc độ ga (s)
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden (σ, L khớp phổ): RMS sai số tốc độ (m/s); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); |de| lớn nhất (độ); |lệnh de| lớn nhất (độ); thời gian ở giới hạn tốc độ ga (s)
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden khớp phổ + lọc thông thấp: RMS sai số tốc độ (m/s); |de| lớn nhất (độ); |lệnh de| lớn nhất (độ); thời gian ở giới hạn tốc độ ga (s)
- Đây là MỘT chuỗi đo, một kênh, cảm biến có dấu hiệu lọc tần cao (docs/GIO_DO.md): chỉ là kiểm chứng ban đầu.

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:16 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30
- Chuỗi đo: data/gio_do/mhkit_uWind_80m.csv; V = 25 m/s; lệnh lenh_doc (độ cao dốc khả thi); bộ mốc ωn = 9; Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
