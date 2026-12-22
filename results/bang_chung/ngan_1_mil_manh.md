# Nghiêng 45°, leo 3,0 m/s, gió mil_manh (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **4/10** | độ cao 4 | 13,9; 52,0 | 20,6 | 16,3 | 15,8 | 35,0 | 0,0 | 70,1 |
| bỏ giới hạn nguồn | **4/10** | độ cao 4 | 13,9; 52,0 | 20,6 | 16,3 | 15,8 | 35,0 | 0,0 | 70,1 |
| bỏ trần ga | **0/10** | — | 7,1; 16,3 | 15,3 | 18,4 | 5,3 | 22,5 | 13,4 | 63,6 |
| bỏ giới hạn cánh lái | **3/10** | góc tấn 3, độ cao 2 | 9,2; 76,0 | 35,0 | 12,0 | 0,0 | 41,5 | 0,0 | 65,5 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 6,9; 16,8 | 15,2 | 18,7 | 5,3 | 21,7 | 0,0 | 66,5 |
| bỏ hết | **0/10** | — | 6,9; 9,2 | 15,7 | 18,7 | 0,0 | 21,7 | 0,0 | 66,6 |

Ghép cặp: 4 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 4; bỏ giới hạn cánh lái 1; bỏ ga, tốc độ ga, nguồn 4; bỏ hết 4.


## Tái lập

- Code: commit [`c2cdf6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c2cdf6f0c37784b9092d83987fc8675a38d1150a) <!-- tl -->
- Chạy lúc 2026-12-22 07:25 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50999402206) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
