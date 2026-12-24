# Nghiêng 30°, leo 3,0 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **2/10** | độ cao 2 | 6,6; 91,1 | 14,9 | 17,0 | 12,9 | 32,7 | 0,0 | 69,7 |
| bỏ giới hạn nguồn | **2/10** | độ cao 2 | 6,6; 91,1 | 14,9 | 17,0 | 12,9 | 32,7 | 0,0 | 69,7 |
| bỏ trần ga | **0/10** | — | 6,0; 7,9 | 11,2 | 20,7 | 0,3 | 20,3 | 1,9 | 68,0 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 6,6; 179,0 | 26,8 | 15,2 | 0,0 | 65,8 | 0,0 | 61,9 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 6,0; 7,9 | 11,2 | 20,7 | 0,3 | 20,3 | 0,0 | 68,2 |
| bỏ hết | **0/10** | — | 6,0; 7,9 | 11,2 | 20,7 | 0,0 | 20,3 | 0,0 | 68,2 |

Ghép cặp: 2 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 2; bỏ giới hạn cánh lái 0; bỏ ga, tốc độ ga, nguồn 2; bỏ hết 2.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`04d49fd`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/04d49fd71bfd6e550f015a04f3251f91df221d88) <!-- tl -->
- Chạy lúc 2026-12-24 08:56 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51536233708) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
