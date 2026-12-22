# Soát PR #23, vòng 2: phép thử `bc_ngan mil_manh khi` (tạo bởi scripts/soat_pr23_v2.py)

| Chế độ | Bài hoặc bộ | SOC đầu | Gió | LQI | Biến thể | Thất bại | Lý do | Lệch độ cao lớn nhất (m) |
|---|---|---|---|---|---|---|---|---|
| ngan | 0 |  | mil_manh | khi | đủ giới hạn | **3/10** | độ cao 3 | 59,1 |
| ngan | 0 |  | mil_manh | khi | bỏ giới hạn nguồn | **3/10** | độ cao 3 | 59,1 |
| ngan | 0 |  | mil_manh | khi | bỏ trần ga | **3/10** | độ cao 3 | 31,8 |
| ngan | 0 |  | mil_manh | khi | bỏ giới hạn cánh lái | **3/10** | độ cao 3, góc tấn 2 | 163,9 |
| ngan | 0 |  | mil_manh | khi | bỏ ga, tốc độ ga, nguồn | **2/10** | độ cao 2 | 26,4 |
| ngan | 0 |  | mil_manh | khi | bỏ hết | **2/10** | độ cao 2 | 26,3 |
| ngan | 1 |  | mil_manh | khi | đủ giới hạn | **5/10** | độ cao 5 | 74,3 |
| ngan | 1 |  | mil_manh | khi | bỏ giới hạn nguồn | **5/10** | độ cao 5 | 74,3 |
| ngan | 1 |  | mil_manh | khi | bỏ trần ga | **4/10** | độ cao 4 | 44,7 |
| ngan | 1 |  | mil_manh | khi | bỏ giới hạn cánh lái | **4/10** | góc tấn 3, độ cao 3 | 128,0 |
| ngan | 1 |  | mil_manh | khi | bỏ ga, tốc độ ga, nguồn | **3/10** | độ cao 3 | 34,5 |
| ngan | 1 |  | mil_manh | khi | bỏ hết | **3/10** | độ cao 3 | 34,5 |
| ngan | 2 |  | mil_manh | khi | đủ giới hạn | **1/10** | độ cao 1 | 27,7 |
| ngan | 2 |  | mil_manh | khi | bỏ giới hạn nguồn | **1/10** | độ cao 1 | 27,7 |
| ngan | 2 |  | mil_manh | khi | bỏ trần ga | **0/10** | — | 18,0 |
| ngan | 2 |  | mil_manh | khi | bỏ giới hạn cánh lái | **1/10** | độ cao 1 | 25,9 |
| ngan | 2 |  | mil_manh | khi | bỏ ga, tốc độ ga, nguồn | **0/10** | — | 14,1 |
| ngan | 2 |  | mil_manh | khi | bỏ hết | **0/10** | — | 13,7 |
| ngan | 3 |  | mil_manh | khi | đủ giới hạn | **3/10** | độ cao 3 | 94,9 |
| ngan | 3 |  | mil_manh | khi | bỏ giới hạn nguồn | **3/10** | độ cao 3 | 94,9 |
| ngan | 3 |  | mil_manh | khi | bỏ trần ga | **3/10** | độ cao 3 | 44,7 |
| ngan | 3 |  | mil_manh | khi | bỏ giới hạn cánh lái | **3/10** | độ cao 3, góc tấn 2 | 144,3 |
| ngan | 3 |  | mil_manh | khi | bỏ ga, tốc độ ga, nguồn | **3/10** | độ cao 3 | 37,2 |
| ngan | 3 |  | mil_manh | khi | bỏ hết | **3/10** | độ cao 3 | 37,2 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 14:57 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- dt = 0,01 s; tổng 240 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
