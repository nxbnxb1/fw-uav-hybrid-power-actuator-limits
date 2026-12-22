# Nghiêng 45°, leo 4,5 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **4/10** | độ cao 4 | 19,0; 52,3 | 15,3 | 17,3 | 12,4 | 30,2 | 0,0 | 71,1 |
| bỏ giới hạn nguồn | **4/10** | độ cao 4 | 19,0; 52,3 | 15,3 | 17,3 | 12,4 | 30,2 | 0,0 | 71,1 |
| bỏ trần ga | **0/10** | — | 8,9; 12,6 | 13,5 | 20,2 | 6,0 | 20,6 | 17,0 | 63,6 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 2 | 10,2; 63,7 | 22,6 | 13,7 | 0,0 | 37,0 | 0,0 | 68,1 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 8,1; 12,6 | 13,0 | 20,7 | 6,0 | 20,6 | 0,0 | 67,5 |
| bỏ hết | **0/10** | — | 7,7; 10,0 | 13,8 | 20,7 | 0,0 | 20,6 | 0,0 | 67,5 |

Ghép cặp: 4 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 4; bỏ giới hạn cánh lái 2; bỏ ga, tốc độ ga, nguồn 4; bỏ hết 4.


## Tái lập

- Code: commit [`c2cdf6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c2cdf6f0c37784b9092d83987fc8675a38d1150a) <!-- tl -->
- Chạy lúc 2026-12-22 07:25 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50999402206) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
