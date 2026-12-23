# Soát PR #23, vòng 2: phép thử `bc_ngan mil_vua loc` (tạo bởi scripts/soat_pr23_v2.py)

| Chế độ | Bài hoặc bộ | SOC đầu | Gió | LQI | Biến thể | Thất bại | Lý do | Lệch độ cao lớn nhất (m) |
|---|---|---|---|---|---|---|---|---|
| ngan | 0 |  | mil_vua | loc | đủ giới hạn | **2/10** | độ cao 2 | 91,1 |
| ngan | 0 |  | mil_vua | loc | bỏ giới hạn nguồn | **2/10** | độ cao 2 | 91,1 |
| ngan | 0 |  | mil_vua | loc | bỏ trần ga | **0/10** | — | 7,9 |
| ngan | 0 |  | mil_vua | loc | bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 179,0 |
| ngan | 0 |  | mil_vua | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 7,9 |
| ngan | 0 |  | mil_vua | loc | bỏ hết | **0/10** | — | 7,9 |
| ngan | 1 |  | mil_vua | loc | đủ giới hạn | **2/10** | độ cao 2 | 31,0 |
| ngan | 1 |  | mil_vua | loc | bỏ giới hạn nguồn | **2/10** | độ cao 2 | 31,0 |
| ngan | 1 |  | mil_vua | loc | bỏ trần ga | **0/10** | — | 12,2 |
| ngan | 1 |  | mil_vua | loc | bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 118,1 |
| ngan | 1 |  | mil_vua | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 12,1 |
| ngan | 1 |  | mil_vua | loc | bỏ hết | **0/10** | — | 7,9 |
| ngan | 2 |  | mil_vua | loc | đủ giới hạn | **0/10** | — | 8,5 |
| ngan | 2 |  | mil_vua | loc | bỏ giới hạn nguồn | **0/10** | — | 8,5 |
| ngan | 2 |  | mil_vua | loc | bỏ trần ga | **0/10** | — | 7,9 |
| ngan | 2 |  | mil_vua | loc | bỏ giới hạn cánh lái | **0/10** | — | 6,0 |
| ngan | 2 |  | mil_vua | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 7,9 |
| ngan | 2 |  | mil_vua | loc | bỏ hết | **0/10** | — | 5,9 |
| ngan | 3 |  | mil_vua | loc | đủ giới hạn | **2/10** | độ cao 2 | 68,8 |
| ngan | 3 |  | mil_vua | loc | bỏ giới hạn nguồn | **2/10** | độ cao 2 | 68,8 |
| ngan | 3 |  | mil_vua | loc | bỏ trần ga | **0/10** | — | 8,3 |
| ngan | 3 |  | mil_vua | loc | bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 152,2 |
| ngan | 3 |  | mil_vua | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 8,3 |
| ngan | 3 |  | mil_vua | loc | bỏ hết | **0/10** | — | 8,3 |
| ngan | 4 |  | mil_vua | loc | đủ giới hạn | **2/10** | độ cao 2 | 50,2 |
| ngan | 4 |  | mil_vua | loc | bỏ giới hạn nguồn | **2/10** | độ cao 2 | 50,2 |
| ngan | 4 |  | mil_vua | loc | bỏ trần ga | **0/10** | — | 12,2 |
| ngan | 4 |  | mil_vua | loc | bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 1 | 108,8 |
| ngan | 4 |  | mil_vua | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 12,2 |
| ngan | 4 |  | mil_vua | loc | bỏ hết | **0/10** | — | 12,2 |
| ngan | 5 |  | mil_vua | loc | đủ giới hạn | **5/10** | độ cao 5 | 55,1 |
| ngan | 5 |  | mil_vua | loc | bỏ giới hạn nguồn | **5/10** | độ cao 5 | 55,1 |
| ngan | 5 |  | mil_vua | loc | bỏ trần ga | **1/10** | độ cao 1 | 22,3 |
| ngan | 5 |  | mil_vua | loc | bỏ giới hạn cánh lái | **5/10** | độ cao 5, góc tấn 2 | 106,5 |
| ngan | 5 |  | mil_vua | loc | bỏ ga, tốc độ ga, nguồn | **1/10** | độ cao 1 | 22,3 |
| ngan | 5 |  | mil_vua | loc | bỏ hết | **0/10** | — | 10,2 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 15:01 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- dt = 0,01 s; tổng 360 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
