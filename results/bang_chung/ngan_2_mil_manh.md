# Nghiêng 45°, leo 0,0 m/s, gió mil_manh (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **0/10** | — | 6,2; 19,4 | 15,5 | 18,6 | 5,5 | 14,7 | 0,0 | 75,1 |
| bỏ giới hạn nguồn | **0/10** | — | 6,2; 19,4 | 15,5 | 18,6 | 5,5 | 14,7 | 0,0 | 75,1 |
| bỏ trần ga | **0/10** | — | 5,9; 14,3 | 14,6 | 18,7 | 5,3 | 12,2 | 1,7 | 73,3 |
| bỏ giới hạn cánh lái | **0/10** | — | 5,6; 14,9 | 17,2 | 18,3 | 0,0 | 15,5 | 0,0 | 74,7 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 5,8; 13,7 | 14,6 | 18,7 | 5,3 | 12,0 | 0,0 | 73,6 |
| bỏ hết | **0/10** | — | 5,5; 8,6 | 15,0 | 18,7 | 0,0 | 11,9 | 0,0 | 73,4 |

Ghép cặp: 0 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: —.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:33 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
