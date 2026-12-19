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

Ô Dryden: trung vị [5 % – 95 %] qua 30 chuỗi. Cột "bách phân vị": vị trí của chuỗi đo (xuôi / đảo chiều) trong phân bố Dryden; dưới 5 hoặc trên 95 là nằm ngoài dải thường gặp của Dryden.

| Chỉ tiêu | Không gió | Đo, xuôi | Đo, đảo chiều | Dryden (σ, L tích phân) | bách phân vị | Dryden (σ, L khớp phổ) | bách phân vị | Dryden khớp phổ + lọc thông thấp | bách phân vị |
|---|---|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | 26.7 | 31.1 | 28.5 | 28.2 [26 – 30.6] | 100 / 53 | 27.6 [25.3 – 30.1] | 100 / 60 | 27.4 [25.1 – 29.8] | 100 / 67 |
| RMS sai số tốc độ (m/s) | 0.994 | 1.55 | 1.51 | 1.57 [1.46 – 1.74] | 47 / 23 | 1.41 [1.32 – 1.61] | 87 / 87 | 1.38 [1.29 – 1.58] | 90 / 87 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 1.91 | 3.36 | 2.22 | 3.54 [2.69 – 4.88] | 47 / 0 | 3.19 [2.23 – 4.12] | 60 / 3 | 3.09 [2.18 – 4.3] | 60 / 10 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 6.46 | 11 | 9.82 | 13.2 [10.8 – 16.9] | 10 / 3 | 12.2 [10.1 – 14.2] | 27 / 0 | 11.6 [9.62 – 13.4] | 33 / 13 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 156 | 1.19e+03 | 933 | 1.2e+03 [1.03e+03 – 1.43e+03] | 43 / 3 | 1.09e+03 [919 – 1.27e+03] | 83 / 10 | 1.03e+03 [881 – 1.26e+03] | 87 / 17 |
| |de| lớn nhất (độ) | 25.9 | 26.9 | 27.4 | 27.5 [26.7 – 27.5] | 13 / 43 | 27.1 [26.4 – 27.5] | 43 / 60 | 27.1 [26.3 – 27.5] | 43 / 60 |
| |lệnh de| lớn nhất (độ) | 25.9 | 27.1 | 27.4 | 27.9 [26.7 – 29.7] | 23 / 43 | 27.1 [26.4 – 29.6] | 50 / 57 | 27.1 [26.3 – 29.6] | 53 / 60 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 | 0 | 0.08 [0 – 0.77] | 22 / 22 | 0 [0 – 0.414] | 30 / 30 | 0 [0 – 0.763] | 32 / 32 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0.03 | 0.04 | 0.01 | 0.025 [0 – 0.0755] | 60 / 33 | 0.03 [0 – 0.0755] | 65 / 28 | 0.025 [0 – 0.0755] | 62 / 30 |
| thời gian ở giới hạn tốc độ ga (s) | 38.1 | 80.9 | 83.5 | 155 [153 – 156] | 0 / 0 | 139 [137 – 143] | 0 / 0 | 42.1 [33 – 49.6] | 100 / 100 |
| thời gian ga bị cắt do nguồn (s) | 37.6 | 31.7 | 33 | 25.4 [18.2 – 30.8] | 97 / 97 | 29.9 [19.9 – 38] | 70 / 83 | 31.5 [21.2 – 39.2] | 50 / 60 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| |theta| lớn nhất (độ) | 16.5 | 16.7 | 19.9 | 18 [16.9 – 19.2] | 3 / 100 | 17.9 [16.6 – 18.8] | 7 / 100 | 18 [16.6 – 19] | 7 / 100 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 | 0 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 | 0 [0 – 0] | 50 / 50 |
| H2 đã dùng (g) | 1.71 | 1.71 | 1.71 | 1.71 [1.7 – 1.72] | 13 / 37 | 1.71 [1.7 – 1.72] | 23 / 43 | 1.71 [1.7 – 1.72] | 20 / 43 |
| SOC cuối | 0.719 | 0.719 | 0.717 | 0.721 [0.717 – 0.724] | 27 / 3 | 0.72 [0.717 – 0.724] | 33 / 13 | 0.719 [0.715 – 0.723] | 43 / 27 |

## Kết luận tự động

- Mất kiểm soát: gió đo 0/2 lần; Dryden (σ, L tích phân) 0/30, Dryden (σ, L khớp phổ) 0/30, Dryden khớp phổ + lọc thông thấp 0/30.
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden (σ, L tích phân): RMS sai số độ cao (m); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); SOC cuối
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden (σ, L khớp phổ): RMS sai số độ cao (m); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); dao động q đỉnh-đỉnh, đoạn ổn định (độ/s); thời gian ở giới hạn tốc độ ga (s)
- Chỉ tiêu có xếp hạng mà ít nhất một chuỗi đo nằm ngoài dải 5–95 % của Dryden khớp phổ + lọc thông thấp: RMS sai số độ cao (m); thời gian ở giới hạn tốc độ ga (s)
- Đây là MỘT chuỗi đo, một kênh, cảm biến có dấu hiệu lọc tần cao (docs/GIO_DO.md): chỉ là kiểm chứng ban đầu.

## Tái lập

- Code: commit [`9ee4d57`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9ee4d57c495bb65b1d18f527d8c3b086238d5225) <!-- tl -->
- Chạy lúc 2026-12-17 15:44 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30
- Chuỗi đo: data/gio_do/mhkit_uWind_80m.csv; V = 25 m/s; lệnh lenh_chuan (bậc); bộ mốc ωn = 9; Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
