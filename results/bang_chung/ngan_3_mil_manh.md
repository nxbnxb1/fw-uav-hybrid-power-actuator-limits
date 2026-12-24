# Nghiêng 0°, leo 3,0 m/s, gió mil_manh (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **2/10** | độ cao 2, góc tấn 1 | 9,6; 54,3 | 20,2 | 16,5 | 21,2 | 35,7 | 0,0 | 69,4 |
| bỏ giới hạn nguồn | **2/10** | độ cao 2, góc tấn 1 | 9,6; 54,3 | 20,2 | 16,5 | 21,2 | 35,7 | 0,0 | 69,4 |
| bỏ trần ga | **1/10** | độ cao 1 | 7,8; 21,2 | 13,3 | 18,7 | 0,0 | 25,1 | 6,6 | 64,8 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 2 | 9,9; 143,3 | 36,5 | 11,1 | 0,4 | 75,0 | 0,0 | 58,7 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 7,8; 10,4 | 13,2 | 18,7 | 0,0 | 22,6 | 0,0 | 66,5 |
| bỏ hết | **0/10** | — | 7,8; 13,5 | 13,2 | 18,7 | 0,0 | 23,3 | 0,0 | 65,7 |

Ghép cặp: 2 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 1; bỏ giới hạn cánh lái 0; bỏ ga, tốc độ ga, nguồn 2; bỏ hết 2.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`04d49fd`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/04d49fd71bfd6e550f015a04f3251f91df221d88) <!-- tl -->
- Chạy lúc 2026-12-24 09:05 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51536233708) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
