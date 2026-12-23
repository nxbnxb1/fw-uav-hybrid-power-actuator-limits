# Soát PR #23: phép thử `datasheet B3` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B3 | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 6,9 | 3,5 | 0,0 | 0,0 | 0,0 | 64,7 | 10,8 |
| B3 | 1,0 | 0 | 90 | khong | đủ giới hạn, không giới hạn điện áp sạc | **0/1** | — | 6,9 | 3,5 | 0,0 | 0,0 | 0,0 | 64,7 | 10,8 |
| B3 | 1,0 | 4 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_duong 1 | 74,8 | 7,9 | 16,0 | 7,9 | 0,0 | 64,7 | 11,1 |
| B3 | 1,0 | 4 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **1/3** | lech_duong 1 | 74,8 | 7,9 | 16,0 | 7,9 | 0,0 | 64,7 | 11,1 |
| B3 | 1,0 | 7 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_duong 1 | 113,6 | 6,6 | 17,6 | 6,1 | 0,0 | 64,7 | 11,0 |
| B3 | 1,0 | 7 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **1/3** | lech_duong 1 | 113,6 | 6,6 | 17,6 | 6,1 | 0,0 | 64,7 | 11,1 |
| B3 | 1,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_duong 3 | 155,7 | 10,5 | 20,0 | 5,6 | 0,0 | 64,7 | 11,0 |
| B3 | 1,0 | 10 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | lech_duong 3 | 155,7 | 10,5 | 20,0 | 5,6 | 0,0 | 64,7 | 11,1 |

**đủ giới hạn, không giới hạn điện áp sạc:** vượt mức hỏng theo datasheet: không chuyến nào.

**đủ giới hạn:** vượt mức hỏng theo datasheet: không chuyến nào.


## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:32 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 20 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
