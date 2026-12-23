# Soát PR #23, vòng 2: phép thử `bc_dai khi` (tạo bởi scripts/soat_pr23_v2.py)

| Chế độ | Bài hoặc bộ | SOC đầu | Gió | LQI | Biến thể | Thất bại | Lý do | Lệch độ cao lớn nhất (m) |
|---|---|---|---|---|---|---|---|---|
| dai | A | 0.33 |  | khi | đủ giới hạn | **4/4** | độ cao 4 | 137,4 |
| dai | A | 0.33 |  | khi | bỏ giới hạn nguồn | **1/4** | độ cao 1 | 189,5 |
| dai | A | 0.33 |  | khi | bỏ hết | **0/4** | — | 9,8 |
| dai | A | 0.4 |  | khi | đủ giới hạn | **2/4** | độ cao 2 | 82,3 |
| dai | A | 0.4 |  | khi | bỏ giới hạn nguồn | **1/4** | độ cao 1 | 189,5 |
| dai | A | 0.4 |  | khi | bỏ hết | **0/4** | — | 9,8 |
| dai | B | 0.5 |  | khi | đủ giới hạn | **4/4** | độ cao 4 | 179,9 |
| dai | B | 0.5 |  | khi | bỏ giới hạn nguồn | **1/4** | độ cao 1 | 187,8 |
| dai | B | 0.5 |  | khi | bỏ hết | **0/4** | — | 9,8 |
| dai | B | 0.4 |  | khi | đủ giới hạn | **4/4** | độ cao 4 | 208,8 |
| dai | B | 0.4 |  | khi | bỏ giới hạn nguồn | **1/4** | độ cao 1 | 187,8 |
| dai | B | 0.4 |  | khi | bỏ hết | **0/4** | — | 9,8 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 15:00 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 48 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
