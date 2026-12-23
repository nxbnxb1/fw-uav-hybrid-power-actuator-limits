# Bay dài 600 s, bộ B, ắc quy bắt đầu ở 40 % (tạo bởi scripts/bang_chung_gioi_han.py)

Khung 11 kg. Ba lần leo và hạ 180 m với 3 m/s. Một lần không gió, 3 chuỗi gió. Ắc quy không được xả dưới 30 %.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **4/4** | độ cao 4, góc tấn 1 | 153,2; 216,5 | 18,7 | 13,7 | 300,6 | 377,0 | 358,7 | 30,0 |
| bỏ giới hạn nguồn | **0/4** | — | 8,6; 16,7 | 16,5 | 17,1 | 8,7 | 107,7 | 0,0 | 30,0 |
| bỏ hết | **0/4** | — | 7,6; 9,0 | 11,8 | 20,6 | 0,0 | 72,5 | 0,0 | 30,0 |

Ghép cặp: 4 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 4; bỏ hết 4.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`8e3a4f1`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/8e3a4f14acd99e1ee7172c5b9259f3395da666d2) <!-- tl -->
- Chạy lúc 2026-12-23 03:20 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51235813194) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 600 s, dt = 0,01 s; tổng 12 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
