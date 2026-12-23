# Soát PR #23: phép thử `datasheet B2` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B2 | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 5,9 | 3,6 | 0,8 | 0,0 | 0,0 | 64,7 | 10,6 |
| B2 | 1,0 | 0 | 90 | khong | đủ giới hạn, không giới hạn điện áp sạc | **0/1** | — | 5,9 | 3,6 | 0,8 | 0,0 | 0,0 | 64,7 | 10,6 |
| B2 | 1,0 | 4 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_duong 1 | 65,4 | 8,1 | 16,9 | 7,5 | 0,0 | 64,7 | 10,9 |
| B2 | 1,0 | 4 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **1/3** | lech_duong 1 | 65,4 | 8,1 | 16,9 | 7,5 | 0,0 | 64,7 | 10,9 |
| B2 | 1,0 | 7 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_duong 1 | 92,5 | 9,2 | 20,3 | 6,0 | 0,0 | 64,7 | 10,9 |
| B2 | 1,0 | 7 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **1/3** | lech_duong 1 | 92,5 | 9,2 | 20,3 | 6,0 | 0,0 | 64,7 | 10,9 |
| B2 | 1,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_duong 3 | 116,2 | 10,4 | 21,7 | 5,4 | 0,0 | 64,7 | 10,9 |
| B2 | 1,0 | 10 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | lech_duong 3 | 116,2 | 10,4 | 21,7 | 5,4 | 0,0 | 64,7 | 10,9 |

**đủ giới hạn, không giới hạn điện áp sạc:** 4/10 chuyến vượt mức hỏng theo datasheet. Điện áp mỗi cell A123: 4 chuyến, xấu nhất 3,95, lâu nhất 29,9 s

**đủ giới hạn:** 0/10 chuyến vượt mức hỏng theo datasheet. —


## Tái lập

- Code: commit [`6680f28`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6680f286fc9b8794585e8ab16b0584843c83b150) <!-- tl -->
- Chạy lúc 2026-12-23 03:20 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51236480584) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 20 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
