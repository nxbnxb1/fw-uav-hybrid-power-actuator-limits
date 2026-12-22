# Đổi tốc độ 25 → 22 m/s, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **1/20** | độ cao 1 | 6,4; 42,5 | 1,2 | 16,1 | 14,46 | 4,31 |
| BM + bù rẽ | **16/20** | độ cao 16 | 35,3; 90,6 | 1,2 | 13,7 | 21,80 | 0,09 |
| LQI lập lịch theo tốc độ | **1/20** | độ cao 1 | 6,1; 35,3 | 1,1 | 16,3 | 13,95 | 5,23 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 6,1; 12,4 | 1,3 | 13,7 | 13,00 | 0,00 |
| LQI: leo 3 m/s | **0/4** | — | 5,9; 8,6 | 1,1 | 13,1 | 4,86 | 3,71 |
| LQI: rẽ 30° + leo 3 m/s | **1/4** | độ cao 1 | 11,4; 42,5 | 1,2 | 16,1 | 14,46 | 4,31 |
| LQI: hạ 3 m/s | **0/4** | — | 5,9; 9,2 | 1,2 | 13,3 | 5,93 | 0,00 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 6,7; 9,0 | 1,3 | 13,3 | 7,99 | 0,00 |
| BM + bù rẽ: rẽ 30° | **2/4** | độ cao 2 | 21,3; 31,2 | 1,2 | 13,4 | 15,97 | 0,09 |
| BM + bù rẽ: leo 3 m/s | **4/4** | độ cao 4 | 35,6; 56,5 | 1,2 | 12,6 | 4,78 | 0,09 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **4/4** | độ cao 4 | 78,4; 90,6 | 1,2 | 13,5 | 14,24 | 0,09 |
| BM + bù rẽ: hạ 3 m/s | **3/4** | độ cao 3 | 33,2; 45,0 | 1,4 | 13,5 | 16,02 | 0,09 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **3/4** | độ cao 3 | 31,5; 47,1 | 1,5 | 13,7 | 21,80 | 0,09 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 5,6; 11,5 | 1,1 | 14,1 | 12,83 | 0,35 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 5,6; 7,8 | 1,0 | 13,4 | 3,02 | 4,02 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **1/4** | độ cao 1 | 10,8; 35,3 | 1,1 | 16,3 | 13,95 | 5,23 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 5,5; 8,0 | 1,0 | 13,1 | 2,73 | 0,00 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 6,4; 8,0 | 1,2 | 13,3 | 8,11 | 0,00 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
