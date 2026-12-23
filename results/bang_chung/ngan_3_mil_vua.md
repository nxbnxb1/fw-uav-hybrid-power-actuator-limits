# Nghiêng 0°, leo 3,0 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **2/10** | độ cao 2 | 6,7; 68,8 | 15,3 | 17,3 | 7,8 | 31,4 | 0,0 | 70,8 |
| bỏ giới hạn nguồn | **2/10** | độ cao 2 | 6,7; 68,8 | 15,3 | 17,3 | 7,8 | 31,4 | 0,0 | 70,8 |
| bỏ trần ga | **0/10** | — | 6,2; 8,3 | 10,6 | 20,7 | 0,0 | 21,6 | 0,0 | 69,4 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 6,7; 152,2 | 20,3 | 16,0 | 0,0 | 50,4 | 0,0 | 64,3 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 6,2; 8,3 | 10,6 | 20,7 | 0,0 | 21,6 | 0,0 | 69,4 |
| bỏ hết | **0/10** | — | 6,2; 8,3 | 10,6 | 20,7 | 0,0 | 21,6 | 0,0 | 69,4 |

Ghép cặp: 2 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 2; bỏ giới hạn cánh lái 0; bỏ ga, tốc độ ga, nguồn 2; bỏ hết 2.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:33 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
