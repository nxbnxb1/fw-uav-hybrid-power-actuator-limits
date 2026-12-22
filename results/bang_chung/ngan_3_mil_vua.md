# Nghiêng 0°, leo 3,0 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **1/10** | độ cao 1 | 5,6; 23,1 | 15,0 | 17,3 | 11,8 | 28,9 | 0,0 | 70,9 |
| bỏ giới hạn nguồn | **1/10** | độ cao 1 | 5,6; 23,1 | 15,0 | 17,3 | 11,8 | 28,9 | 0,0 | 70,9 |
| bỏ trần ga | **0/10** | — | 5,5; 7,9 | 11,0 | 20,7 | 0,0 | 19,7 | 0,0 | 69,7 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 5,6; 163,4 | 20,5 | 15,8 | 0,0 | 55,0 | 0,0 | 63,7 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 5,5; 7,9 | 11,0 | 20,7 | 0,0 | 19,7 | 0,0 | 69,7 |
| bỏ hết | **0/10** | — | 5,5; 7,9 | 11,0 | 20,7 | 0,0 | 19,7 | 0,0 | 69,7 |

Ghép cặp: 1 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 1; bỏ giới hạn cánh lái 0; bỏ ga, tốc độ ga, nguồn 1; bỏ hết 1.


## Tái lập

- Code: commit [`c2cdf6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c2cdf6f0c37784b9092d83987fc8675a38d1150a) <!-- tl -->
- Chạy lúc 2026-12-22 07:24 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50999402206) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
