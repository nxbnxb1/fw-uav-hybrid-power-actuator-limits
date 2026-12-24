# Nghiêng 45°, leo 3,0 m/s, gió mil_manh (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **4/10** | độ cao 4 | 15,3; 53,7 | 18,6 | 16,0 | 10,9 | 35,7 | 0,0 | 70,5 |
| bỏ giới hạn nguồn | **4/10** | độ cao 4 | 15,3; 53,7 | 18,6 | 16,0 | 10,9 | 35,7 | 0,0 | 70,5 |
| bỏ trần ga | **1/10** | độ cao 1 | 8,4; 24,4 | 15,1 | 18,7 | 5,8 | 25,2 | 11,0 | 64,2 |
| bỏ giới hạn cánh lái | **4/10** | độ cao 3, góc tấn 3 | 9,5; 85,2 | 35,7 | 12,0 | 0,0 | 43,3 | 0,0 | 65,0 |
| bỏ ga, tốc độ ga, nguồn | **1/10** | độ cao 1 | 8,0; 24,8 | 14,9 | 18,7 | 5,8 | 23,2 | 0,0 | 66,1 |
| bỏ hết | **0/10** | — | 7,6; 9,0 | 15,0 | 18,7 | 0,0 | 22,8 | 0,0 | 66,2 |

Ghép cặp: 4 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 3; bỏ giới hạn cánh lái 2; bỏ ga, tốc độ ga, nguồn 3; bỏ hết 4.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`04d49fd`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/04d49fd71bfd6e550f015a04f3251f91df221d88) <!-- tl -->
- Chạy lúc 2026-12-24 09:06 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51536233708) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
