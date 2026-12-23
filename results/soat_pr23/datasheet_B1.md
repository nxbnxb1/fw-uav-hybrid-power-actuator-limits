# Soát PR #23: phép thử `datasheet B1` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 19,0 | 3,2 | 0,0 | 0,0 | 0,0 | 64,7 | 8,4 |
| B1 | 1,0 | 0 | 90 | khong | đủ giới hạn, không giới hạn điện áp sạc | **0/1** | — | 19,0 | 3,2 | 0,0 | 0,0 | 0,0 | 64,7 | 8,4 |
| B1 | 1,0 | 4 | 90 | mil_vua | đủ giới hạn | **0/3** | — | 33,5 | 6,3 | 7,8 | 6,0 | 0,0 | 64,7 | 8,6 |
| B1 | 1,0 | 4 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **0/3** | — | 33,5 | 6,3 | 7,8 | 6,0 | 0,0 | 64,7 | 8,7 |
| B1 | 1,0 | 7 | 90 | mil_vua | đủ giới hạn | **0/3** | — | 49,9 | 6,4 | 11,0 | 6,3 | 0,0 | 64,7 | 8,6 |
| B1 | 1,0 | 7 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **0/3** | — | 49,9 | 6,4 | 11,0 | 6,3 | 0,0 | 64,7 | 8,5 |
| B1 | 1,0 | 10 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_duong 1 | 68,9 | 8,0 | 15,2 | 6,2 | 0,0 | 64,7 | 8,6 |
| B1 | 1,0 | 10 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **1/3** | lech_duong 1 | 68,9 | 8,0 | 15,2 | 6,2 | 0,0 | 64,7 | 8,6 |

**đủ giới hạn, không giới hạn điện áp sạc:** 7/10 chuyến vượt mức hỏng theo datasheet. Điện áp mỗi cell A123: 7 chuyến, xấu nhất 3,93, lâu nhất 29,8 s

**đủ giới hạn:** 0/10 chuyến vượt mức hỏng theo datasheet. —


## Tái lập

- Code: commit [`6680f28`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6680f286fc9b8794585e8ab16b0584843c83b150) <!-- tl -->
- Chạy lúc 2026-12-23 03:20 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51236480584) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 20 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
