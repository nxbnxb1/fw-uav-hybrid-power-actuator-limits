# Soát PR #23: phép thử `datasheet B4b` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4b | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 4,2 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 16,1 |
| B4b | 1,0 | 0 | 90 | khong | đủ giới hạn, không giới hạn điện áp sạc | **0/1** | — | 4,2 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 16,0 |
| B4b | 1,0 | 4 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3 | 12,7 | 16,4 | 4,4 | 14,6 | 10,0 | 35,0 | 16,4 |
| B4b | 1,0 | 4 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | bo_giai_loi 3 | 12,7 | 16,4 | 4,4 | 14,6 | 10,0 | 35,0 | 16,4 |
| B4b | 1,0 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3 | 20,1 | 27,0 | 6,9 | 29,2 | 10,0 | 22,4 | 20,3 |
| B4b | 1,0 | 7 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | bo_giai_loi 3 | 20,1 | 27,0 | 6,9 | 29,2 | 10,0 | 22,4 | 20,4 |
| B4b | 1,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3, lech_do_cao 1 | 17,2 | 30,8 | 1,2 | 15,0 | 10,0 | 8,3 | 9,2 |
| B4b | 1,0 | 10 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | bo_giai_loi 3, lech_do_cao 1 | 17,2 | 30,8 | 1,2 | 15,0 | 10,0 | 8,3 | 9,2 |

**đủ giới hạn, không giới hạn điện áp sạc:** 1/10 chuyến vượt mức hỏng theo datasheet. Điện áp mỗi cell A123: 1 chuyến, xấu nhất 3,92, lâu nhất 21,9 s

**đủ giới hạn:** 0/10 chuyến vượt mức hỏng theo datasheet. —


## Tái lập

- Code: commit [`6680f28`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6680f286fc9b8794585e8ab16b0584843c83b150) <!-- tl -->
- Chạy lúc 2026-12-23 03:20 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51236480584) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 20 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
