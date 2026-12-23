# Bay dài 600 s, bộ A, ắc quy bắt đầu ở 80 % (tạo bởi scripts/bang_chung_gioi_han.py)

Khung 11 kg. Ba lần leo và hạ 180 m với 3 m/s. Một lần không gió, 3 chuỗi gió. Ắc quy không được xả dưới 30 %.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **0/4** | — | 8,6; 16,5 | 16,4 | 17,1 | 8,6 | 107,4 | 0,0 | 62,4 |
| bỏ giới hạn nguồn | **0/4** | — | 8,6; 16,5 | 16,4 | 17,1 | 8,6 | 107,4 | 0,0 | 62,4 |
| bỏ hết | **0/4** | — | 7,6; 9,0 | 11,8 | 20,6 | 0,0 | 72,3 | 0,0 | 61,2 |

Ghép cặp: 0 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: —.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): Điện áp mỗi cell A123: 1/4 chuyến, xấu nhất 3,82, lâu nhất 6,5 s.


## Tái lập

- Code: commit [`8e3a4f1`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/8e3a4f14acd99e1ee7172c5b9259f3395da666d2) <!-- tl -->
- Chạy lúc 2026-12-23 03:17 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51235813194) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 600 s, dt = 0,01 s; tổng 12 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
