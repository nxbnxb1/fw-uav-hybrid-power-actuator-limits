# Soát PR #23: phép thử `lang B4b` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4b | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 4,2 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 10,5 |
| B4b | 1,0 | 0 | 90 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 4,2 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 10,1 |
| B4b | 1,0 | 0 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 4,3 | 1,2 | 0,0 | 0,0 | 0,0 | 64,7 | 10,2 |
| B4b | 1,0 | 1 | 90 | khong | đủ giới hạn | **0/1** | — | 5,3 | 1,9 | 0,0 | 0,0 | 0,0 | 64,7 | 11,1 |
| B4b | 1,0 | 1 | 90 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 5,3 | 1,9 | 0,0 | 0,0 | 0,0 | 64,7 | 10,8 |
| B4b | 1,0 | 1 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 5,5 | 1,9 | 0,0 | 0,0 | 0,0 | 64,7 | 10,8 |
| B4b | 1,0 | 2 | 90 | khong | đủ giới hạn | **0/1** | — | 6,1 | 2,8 | 0,0 | 0,0 | 0,0 | 64,7 | 12,2 |
| B4b | 1,0 | 2 | 90 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 6,9 | 2,8 | 0,0 | 0,0 | 0,0 | 64,7 | 11,3 |
| B4b | 1,0 | 2 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 7,1 | 2,8 | 0,0 | 0,0 | 0,0 | 64,7 | 11,5 |
| B4b | 1,0 | 3 | 90 | khong | đủ giới hạn | **0/1** | — | 9,4 | 6,7 | 0,0 | 0,0 | 0,0 | 64,7 | 13,6 |
| B4b | 1,0 | 3 | 90 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 8,6 | 3,7 | 0,0 | 0,0 | 0,0 | 64,7 | 11,8 |
| B4b | 1,0 | 3 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 8,7 | 3,7 | 0,0 | 0,0 | 0,0 | 64,7 | 11,9 |
| B4b | 1,0 | 4 | 90 | khong | đủ giới hạn | **0/1** | — | 12,8 | 13,2 | 0,0 | 2,7 | 0,0 | 64,7 | 14,4 |
| B4b | 1,0 | 4 | 90 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 10,4 | 4,8 | 0,0 | 1,6 | 0,0 | 64,7 | 12,3 |
| B4b | 1,0 | 4 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 10,5 | 4,7 | 0,0 | 1,7 | 0,0 | 64,7 | 12,4 |
| B4b | 1,0 | 5 | 90 | khong | đủ giới hạn | **1/1** | bo_giai_loi 1 | 12,8 | 14,5 | 2,5 | 5,0 | 10,0 | 48,2 | 10,0 |
| B4b | 1,0 | 5 | 90 | khong | bỏ hết, giữ trễ và SOC | **1/1** | ngoai_bao_bay 1 | 12,1 | 6,2 | 1,6 | 4,2 | 0,0 | 64,7 | 12,5 |
| B4b | 1,0 | 5 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 12,1 | 6,1 | 1,5 | 4,0 | 0,0 | 64,7 | 12,4 |
| B4b | 1,0 | 6 | 90 | khong | đủ giới hạn | **1/1** | bo_giai_loi 1 | 12,4 | 16,8 | 4,3 | 7,8 | 10,0 | 35,0 | 8,6 |
| B4b | 1,0 | 6 | 90 | khong | bỏ hết, giữ trễ và SOC | **1/1** | ngoai_bao_bay 1 | 13,7 | 7,6 | 2,3 | 5,4 | 0,0 | 64,7 | 12,8 |
| B4b | 1,0 | 6 | 90 | khong | đối chứng kiểu PR | **1/1** | ngoai_bao_bay 1 | 13,8 | 7,5 | 2,4 | 5,2 | 0,0 | 64,7 | 12,7 |
| B4b | 1,0 | 4 | 0 | khong | đủ giới hạn | **0/1** | — | 12,8 | 5,3 | 0,0 | 5,4 | 0,0 | 64,7 | 14,2 |
| B4b | 1,0 | 4 | 0 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 12,7 | 5,6 | 0,0 | 4,0 | 0,0 | 64,7 | 12,2 |
| B4b | 1,0 | 4 | 0 | khong | đối chứng kiểu PR | **0/1** | — | 12,8 | 5,6 | 0,0 | 4,2 | 0,0 | 64,7 | 12,2 |
| B4b | 1,0 | 4 | 180 | khong | đủ giới hạn | **0/1** | — | 7,7 | 5,3 | 0,0 | 3,5 | 0,0 | 64,7 | 12,5 |
| B4b | 1,0 | 4 | 180 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 7,7 | 5,3 | 0,0 | 2,2 | 0,0 | 64,7 | 12,0 |
| B4b | 1,0 | 4 | 180 | khong | đối chứng kiểu PR | **0/1** | — | 7,8 | 5,4 | 0,0 | 2,3 | 0,0 | 64,7 | 11,9 |
| B4b | 1,0 | 4 | 270 | khong | đủ giới hạn | **0/1** | — | 8,4 | 4,7 | 0,0 | 4,2 | 0,0 | 64,7 | 12,4 |
| B4b | 1,0 | 4 | 270 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 8,4 | 4,9 | 0,0 | 2,8 | 0,0 | 64,7 | 9,0 |
| B4b | 1,0 | 4 | 270 | khong | đối chứng kiểu PR | **0/1** | — | 8,5 | 5,0 | 0,0 | 2,8 | 0,0 | 64,7 | 7,9 |

## Tái lập

- Code: commit [`6fc2efc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6fc2efca8e6061e282396b0d7e2b748834f3999e) <!-- tl -->
- Chạy lúc 2026-12-22 14:43 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332) <!-- tl -->
- Seed chuỗi gió: không dùng số ngẫu nhiên
- dt = 0,01 s; tổng 30 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
