# Đổi tốc độ 25 → 30 m/s, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,5; 7,1 | 1,2 | 9,7 | 0,00 | 30,59 |
| BM + bù rẽ | **0/20** | — | 3,6; 5,0 | 1,3 | 10,5 | 0,00 | 36,98 |
| LQI lập lịch theo tốc độ | **0/20** | — | 4,5; 7,0 | 1,1 | 9,7 | 0,00 | 33,34 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,3; 5,7 | 1,2 | 9,7 | 0,00 | 14,61 |
| LQI: leo 3 m/s | **0/4** | — | 4,8; 6,3 | 1,2 | 9,7 | 0,00 | 30,46 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 5,9; 7,1 | 1,2 | 9,7 | 0,00 | 30,59 |
| LQI: hạ 3 m/s | **0/4** | — | 4,2; 6,2 | 1,2 | 9,7 | 0,00 | 12,77 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,2; 6,2 | 1,2 | 9,7 | 0,00 | 12,81 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,3; 3,8 | 1,3 | 10,5 | 0,00 | 23,92 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 3,6; 4,7 | 1,2 | 10,5 | 0,00 | 36,98 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,7; 5,0 | 1,2 | 10,5 | 0,00 | 36,97 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 3,6; 4,4 | 1,3 | 10,5 | 0,00 | 19,93 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,6; 4,4 | 1,3 | 10,5 | 0,00 | 20,44 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 3,4; 4,6 | 1,1 | 9,7 | 0,00 | 19,05 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 4,5; 6,3 | 1,1 | 9,7 | 0,00 | 33,22 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 5,5; 7,0 | 1,1 | 9,7 | 0,00 | 33,34 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,6; 6,1 | 1,1 | 9,7 | 0,00 | 16,77 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,6; 5,9 | 1,2 | 9,7 | 0,00 | 16,88 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:14 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
