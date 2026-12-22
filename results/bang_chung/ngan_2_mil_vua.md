# Nghiêng 45°, leo 0,0 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **0/10** | — | 4,4; 9,2 | 13,1 | 20,7 | 4,0 | 9,5 | 0,0 | 76,7 |
| bỏ giới hạn nguồn | **0/10** | — | 4,4; 9,2 | 13,1 | 20,7 | 4,0 | 9,5 | 0,0 | 76,7 |
| bỏ trần ga | **0/10** | — | 4,2; 9,2 | 13,0 | 20,7 | 4,0 | 5,1 | 0,0 | 76,4 |
| bỏ giới hạn cánh lái | **0/10** | — | 4,1; 6,7 | 14,7 | 20,7 | 0,0 | 9,6 | 0,0 | 76,6 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 4,2; 9,2 | 13,0 | 20,7 | 4,1 | 5,1 | 0,0 | 76,4 |
| bỏ hết | **0/10** | — | 3,6; 6,7 | 13,3 | 20,7 | 0,0 | 5,2 | 0,0 | 76,4 |

Ghép cặp: 0 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: —.


## Tái lập

- Code: commit [`c2cdf6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c2cdf6f0c37784b9092d83987fc8675a38d1150a) <!-- tl -->
- Chạy lúc 2026-12-22 07:24 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50999402206) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
