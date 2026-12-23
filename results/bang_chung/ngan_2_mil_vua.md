# Nghiêng 45°, leo 0,0 m/s, gió mil_vua (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **0/10** | — | 3,5; 8,5 | 12,9 | 20,7 | 5,0 | 9,5 | 0,0 | 76,7 |
| bỏ giới hạn nguồn | **0/10** | — | 3,5; 8,5 | 12,9 | 20,7 | 5,0 | 9,5 | 0,0 | 76,7 |
| bỏ trần ga | **0/10** | — | 3,5; 7,9 | 12,8 | 20,7 | 5,0 | 5,7 | 0,0 | 76,4 |
| bỏ giới hạn cánh lái | **0/10** | — | 3,5; 6,0 | 14,7 | 20,7 | 0,0 | 9,9 | 0,0 | 76,6 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 3,5; 7,9 | 12,7 | 20,7 | 5,0 | 5,8 | 0,0 | 76,4 |
| bỏ hết | **0/10** | — | 3,5; 5,9 | 13,2 | 20,7 | 0,0 | 5,8 | 0,0 | 76,3 |

Ghép cặp: 0 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: —.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:33 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
