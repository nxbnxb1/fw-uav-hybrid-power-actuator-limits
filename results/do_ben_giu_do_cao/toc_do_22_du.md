# Đổi tốc độ 25 → 22 m/s, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **1/20** | độ cao 1 | 7,0; 24,3 | 1,2 | 14,9 | 12,89 | 5,79 |
| BM + bù rẽ | **16/20** | độ cao 16 | 35,3; 90,6 | 1,2 | 13,7 | 21,80 | 0,09 |
| LQI lập lịch theo tốc độ | **1/20** | độ cao 1 | 6,6; 20,5 | 1,0 | 15,5 | 14,17 | 6,79 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 8,1; 11,6 | 1,2 | 14,1 | 11,53 | 0,25 |
| LQI: leo 3 m/s | **0/4** | — | 6,8; 8,2 | 1,1 | 12,8 | 2,48 | 5,79 |
| LQI: rẽ 30° + leo 3 m/s | **1/4** | độ cao 1 | 12,4; 24,3 | 1,2 | 14,9 | 12,89 | 3,86 |
| LQI: hạ 3 m/s | **0/4** | — | 6,8; 7,0 | 1,2 | 12,8 | 1,04 | 0,00 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 6,6; 7,2 | 1,3 | 13,4 | 7,25 | 0,00 |
| BM + bù rẽ: rẽ 30° | **2/4** | độ cao 2 | 21,3; 31,2 | 1,2 | 13,4 | 15,97 | 0,09 |
| BM + bù rẽ: leo 3 m/s | **4/4** | độ cao 4 | 35,6; 56,5 | 1,2 | 12,6 | 4,78 | 0,09 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **4/4** | độ cao 4 | 78,4; 90,6 | 1,2 | 13,5 | 14,24 | 0,09 |
| BM + bù rẽ: hạ 3 m/s | **3/4** | độ cao 3 | 33,2; 45,0 | 1,4 | 13,5 | 16,02 | 0,09 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **3/4** | độ cao 3 | 31,5; 47,1 | 1,5 | 13,7 | 21,80 | 0,09 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 7,4; 10,9 | 1,0 | 14,4 | 11,55 | 0,68 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 6,4; 7,6 | 1,0 | 14,1 | 2,70 | 6,00 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **1/4** | độ cao 1 | 11,4; 20,5 | 1,1 | 15,5 | 14,17 | 6,79 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 6,3; 6,9 | 1,0 | 12,6 | 0,11 | 0,00 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 5,9; 7,6 | 1,1 | 13,1 | 8,14 | 0,00 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
