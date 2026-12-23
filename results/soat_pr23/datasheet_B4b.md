# Soát PR #23: phép thử `datasheet B4b` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4b | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 4,2 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 10,9 |
| B4b | 1,0 | 0 | 90 | khong | đủ giới hạn, không giới hạn điện áp sạc | **0/1** | — | 4,2 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 11,0 |
| B4b | 1,0 | 4 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3 | 12,7 | 16,4 | 4,4 | 14,6 | 10,0 | 35,0 | 11,0 |
| B4b | 1,0 | 4 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | bo_giai_loi 3 | 12,7 | 16,4 | 4,4 | 14,6 | 10,0 | 35,0 | 11,1 |
| B4b | 1,0 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3 | 20,1 | 27,0 | 6,9 | 29,2 | 10,0 | 22,4 | 13,7 |
| B4b | 1,0 | 7 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | bo_giai_loi 3 | 20,1 | 27,0 | 6,9 | 29,2 | 10,0 | 22,4 | 13,7 |
| B4b | 1,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3, lech_do_cao 1 | 17,2 | 30,8 | 1,2 | 15,0 | 10,0 | 8,3 | 6,1 |
| B4b | 1,0 | 10 | 90 | mil_vua | đủ giới hạn, không giới hạn điện áp sạc | **3/3** | bo_giai_loi 3, lech_do_cao 1 | 17,2 | 30,8 | 1,2 | 15,0 | 10,0 | 8,3 | 6,3 |

**đủ giới hạn, không giới hạn điện áp sạc:** vượt mức hỏng theo datasheet: không chuyến nào.

**đủ giới hạn:** vượt mức hỏng theo datasheet: không chuyến nào.


## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:32 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 20 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
