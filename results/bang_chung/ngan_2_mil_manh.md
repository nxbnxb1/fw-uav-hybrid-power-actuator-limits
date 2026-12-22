# Nghiêng 45°, leo 0,0 m/s, gió mil_manh (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **0/10** | — | 7,0; 17,6 | 15,6 | 18,4 | 4,5 | 16,2 | 0,0 | 74,9 |
| bỏ giới hạn nguồn | **0/10** | — | 7,0; 17,6 | 15,6 | 18,4 | 4,5 | 16,2 | 0,0 | 74,9 |
| bỏ trần ga | **0/10** | — | 6,2; 14,5 | 15,2 | 18,7 | 4,1 | 10,1 | 1,0 | 73,3 |
| bỏ giới hạn cánh lái | **1/10** | góc tấn 1 | 6,4; 14,4 | 27,1 | 15,5 | 0,0 | 18,5 | 0,0 | 73,9 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 6,2; 15,2 | 15,1 | 18,7 | 4,2 | 10,4 | 0,0 | 73,4 |
| bỏ hết | **0/10** | — | 5,7; 10,0 | 15,3 | 18,7 | 0,0 | 10,3 | 0,0 | 73,3 |

Ghép cặp: 0 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: —.


## Tái lập

- Code: commit [`c2cdf6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c2cdf6f0c37784b9092d83987fc8675a38d1150a) <!-- tl -->
- Chạy lúc 2026-12-22 07:23 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50999402206) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
