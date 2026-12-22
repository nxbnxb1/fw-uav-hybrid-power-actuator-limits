# Nghiêng 30°, leo 3,0 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **1/10** | độ cao 1 | 5,9; 25,5 | 13,8 | 17,2 | 13,6 | 29,9 | 0,0 | 70,8 |
| bỏ giới hạn nguồn | **1/10** | độ cao 1 | 5,9; 25,5 | 13,8 | 17,2 | 13,6 | 29,9 | 0,0 | 70,8 |
| bỏ trần ga | **0/10** | — | 5,7; 7,3 | 11,5 | 20,7 | 0,4 | 19,7 | 2,1 | 68,4 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 5,8; 132,6 | 21,2 | 15,1 | 0,0 | 33,8 | 0,0 | 66,8 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 5,7; 7,3 | 11,5 | 20,7 | 0,4 | 19,7 | 0,0 | 68,6 |
| bỏ hết | **0/10** | — | 5,7; 7,3 | 11,5 | 20,7 | 0,0 | 19,7 | 0,0 | 68,6 |

Ghép cặp: 1 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 1; bỏ giới hạn cánh lái 0; bỏ ga, tốc độ ga, nguồn 1; bỏ hết 1.


## Tái lập

- Code: commit [`c2cdf6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c2cdf6f0c37784b9092d83987fc8675a38d1150a) <!-- tl -->
- Chạy lúc 2026-12-22 07:23 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50999402206) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
