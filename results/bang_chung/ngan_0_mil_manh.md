# Nghiêng 30°, leo 3,0 m/s, gió mil_manh (tạo bởi scripts/bang_chung_gioi_han.py)

Bộ A, 16,65 kg, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | Góc tấn lớn nhất (°) | Tốc độ nhỏ nhất (m/s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) | Ga bị nguồn cắt, xấu nhất (s) | SOC nhỏ nhất (%) |
|---|---|---|---|---|---|---|---|---|---|
| đủ giới hạn | **2/10** | độ cao 2 | 12,0; 53,5 | 20,0 | 15,7 | 21,2 | 36,1 | 0,0 | 69,7 |
| bỏ giới hạn nguồn | **2/10** | độ cao 2 | 12,0; 53,5 | 20,0 | 15,7 | 21,2 | 36,1 | 0,0 | 69,7 |
| bỏ trần ga | **0/10** | — | 7,8; 18,1 | 14,2 | 17,9 | 1,6 | 24,8 | 13,2 | 63,1 |
| bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 2 | 9,3; 141,9 | 36,6 | 10,9 | 0,4 | 75,0 | 0,0 | 58,9 |
| bỏ ga, tốc độ ga, nguồn | **0/10** | — | 7,7; 9,2 | 13,8 | 18,7 | 1,6 | 21,6 | 0,0 | 66,2 |
| bỏ hết | **0/10** | — | 7,7; 9,2 | 13,8 | 18,7 | 0,0 | 21,6 | 0,0 | 66,2 |

Ghép cặp: 2 chuyến thất bại khi đủ giới hạn. Số chuyến hết thất bại khi: bỏ giới hạn nguồn 0; bỏ trần ga 2; bỏ giới hạn cánh lái 0; bỏ ga, tốc độ ga, nguồn 2; bỏ hết 2.

Vượt mức hỏng theo datasheet khi đủ giới hạn (sim/kiem_gioi_han.py): không chuyến nào.


## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:33 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
