# Soát PR #23, vòng 2: phép thử `bc_ngan mil_manh loc` (tạo bởi scripts/soat_pr23_v2.py)

| Chế độ | Bài hoặc bộ | SOC đầu | Gió | LQI | Biến thể | Thất bại | Lý do | Lệch độ cao lớn nhất (m) |
|---|---|---|---|---|---|---|---|---|
| ngan | 0 |  | mil_manh | loc | đủ giới hạn | **2/10** | độ cao 2 | 53,5 |
| ngan | 0 |  | mil_manh | loc | bỏ giới hạn nguồn | **2/10** | độ cao 2 | 53,5 |
| ngan | 0 |  | mil_manh | loc | bỏ trần ga | **0/10** | — | 18,1 |
| ngan | 0 |  | mil_manh | loc | bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 2 | 141,9 |
| ngan | 0 |  | mil_manh | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 9,2 |
| ngan | 0 |  | mil_manh | loc | bỏ hết | **0/10** | — | 9,2 |
| ngan | 1 |  | mil_manh | loc | đủ giới hạn | **4/10** | độ cao 4 | 53,7 |
| ngan | 1 |  | mil_manh | loc | bỏ giới hạn nguồn | **4/10** | độ cao 4 | 53,7 |
| ngan | 1 |  | mil_manh | loc | bỏ trần ga | **1/10** | độ cao 1 | 24,4 |
| ngan | 1 |  | mil_manh | loc | bỏ giới hạn cánh lái | **4/10** | độ cao 3, góc tấn 3 | 85,2 |
| ngan | 1 |  | mil_manh | loc | bỏ ga, tốc độ ga, nguồn | **1/10** | độ cao 1 | 24,8 |
| ngan | 1 |  | mil_manh | loc | bỏ hết | **0/10** | — | 9,0 |
| ngan | 2 |  | mil_manh | loc | đủ giới hạn | **0/10** | — | 19,4 |
| ngan | 2 |  | mil_manh | loc | bỏ giới hạn nguồn | **0/10** | — | 19,4 |
| ngan | 2 |  | mil_manh | loc | bỏ trần ga | **0/10** | — | 14,3 |
| ngan | 2 |  | mil_manh | loc | bỏ giới hạn cánh lái | **0/10** | — | 14,9 |
| ngan | 2 |  | mil_manh | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 13,7 |
| ngan | 2 |  | mil_manh | loc | bỏ hết | **0/10** | — | 8,6 |
| ngan | 3 |  | mil_manh | loc | đủ giới hạn | **2/10** | độ cao 2, góc tấn 1 | 54,3 |
| ngan | 3 |  | mil_manh | loc | bỏ giới hạn nguồn | **2/10** | độ cao 2, góc tấn 1 | 54,3 |
| ngan | 3 |  | mil_manh | loc | bỏ trần ga | **1/10** | độ cao 1 | 21,1 |
| ngan | 3 |  | mil_manh | loc | bỏ giới hạn cánh lái | **2/10** | độ cao 2, góc tấn 2 | 143,3 |
| ngan | 3 |  | mil_manh | loc | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 10,4 |
| ngan | 3 |  | mil_manh | loc | bỏ hết | **0/10** | — | 13,5 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 14:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- dt = 0,01 s; tổng 240 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
