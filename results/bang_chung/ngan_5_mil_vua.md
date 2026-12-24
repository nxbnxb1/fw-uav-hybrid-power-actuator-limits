# Nghiêng 45°, leo 4,5 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **5/10** | độ cao 5 | 22,1; 55,1 | 14,8 | 16,5 | 9,4 | 32,0 | 0,0 | 71,2 |
| bỏ giới hạn nguồn | **5/10** | độ cao 5 | 22,1; 55,1 | 14,8 | 16,5 | 9,4 | 32,0 | 0,0 | 71,2 |
| bỏ trần ga | **1/10** | độ cao 1 | 9,3; 22,3 | 13,2 | 20,7 | 5,3 | 20,3 | 13,8 | 64,6 |
| bỏ giới hạn cánh lái | **5/10** | độ cao 5, góc tấn 2 | 16,1; 106,5 | 31,8 | 13,7 | 0,0 | 42,0 | 0,0 | 64,3 |
| bỏ ga, tốc độ ga, nguồn | **1/10** | độ cao 1 | 8,7; 22,3 | 12,9 | 20,7 | 5,3 | 20,3 | 0,0 | 67,0 |
| bỏ hết | **0/10** | — | 7,9; 10,2 | 13,5 | 20,7 | 0,0 | 20,9 | 0,0 | 67,1 |

Ghép cặp: 5 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 4; bỏ giới hạn cánh lái 1; bỏ ga, tốc độ ga, nguồn 4; bỏ hết 5.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`04d49fd`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/04d49fd71bfd6e550f015a04f3251f91df221d88) <!-- tl -->
- Chạy lúc 2026-12-24 09:01 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51536233708) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
