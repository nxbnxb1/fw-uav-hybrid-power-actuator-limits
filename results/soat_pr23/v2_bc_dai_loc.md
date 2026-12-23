# Soát PR #23, vòng 2: phép thử `bc_dai loc` (tạo bởi scripts/soat_pr23_v2.py)

| Chế độ | Bài hoặc bộ | SOC đầu | Gió | LQI | Biến thể | Thất bại | Lý do | Lệch độ cao lớn nhất (m) |
|---|---|---|---|---|---|---|---|---|
| dai | A | 0.33 |  | loc | đủ giới hạn | **4/4** | độ cao 4 | 303,0 |
| dai | A | 0.33 |  | loc | bỏ giới hạn nguồn | **0/4** | — | 16,5 |
| dai | A | 0.33 |  | loc | bỏ hết | **0/4** | — | 9,0 |
| dai | A | 0.4 |  | loc | đủ giới hạn | **1/4** | độ cao 1 | 66,1 |
| dai | A | 0.4 |  | loc | bỏ giới hạn nguồn | **0/4** | — | 16,5 |
| dai | A | 0.4 |  | loc | bỏ hết | **0/4** | — | 9,0 |
| dai | B | 0.5 |  | loc | đủ giới hạn | **4/4** | độ cao 4 | 200,0 |
| dai | B | 0.5 |  | loc | bỏ giới hạn nguồn | **0/4** | — | 16,7 |
| dai | B | 0.5 |  | loc | bỏ hết | **0/4** | — | 9,0 |
| dai | B | 0.4 |  | loc | đủ giới hạn | **4/4** | độ cao 4, góc tấn 1 | 216,5 |
| dai | B | 0.4 |  | loc | bỏ giới hạn nguồn | **0/4** | — | 16,7 |
| dai | B | 0.4 |  | loc | bỏ hết | **0/4** | — | 9,0 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 15:01 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 48 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
