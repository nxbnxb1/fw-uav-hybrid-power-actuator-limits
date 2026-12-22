# Đổi tốc độ 25 → 28 m/s, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,6; 7,1 | 1,1 | 9,6 | 0,00 | 23,95 |
| BM + bù rẽ | **0/20** | — | 3,2; 5,5 | 1,3 | 10,7 | 0,00 | 22,15 |
| LQI lập lịch theo tốc độ | **0/20** | — | 4,7; 7,3 | 1,1 | 9,6 | 0,00 | 24,20 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,4; 5,5 | 1,1 | 9,6 | 0,00 | 5,18 |
| LQI: leo 3 m/s | **0/4** | — | 4,8; 6,4 | 1,1 | 9,6 | 0,00 | 23,40 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 5,8; 7,1 | 1,1 | 9,6 | 0,00 | 23,95 |
| LQI: hạ 3 m/s | **0/4** | — | 4,5; 6,8 | 1,1 | 9,6 | 0,00 | 4,14 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,5; 6,5 | 1,1 | 9,6 | 0,00 | 4,14 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,3; 3,7 | 1,3 | 10,4 | 0,00 | 13,26 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 3,5; 4,9 | 1,3 | 10,4 | 0,00 | 20,75 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,6; 5,5 | 1,3 | 10,4 | 0,00 | 22,15 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 2,9; 4,6 | 1,3 | 10,7 | 0,00 | 10,07 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,3; 3,7 | 1,4 | 10,4 | 0,00 | 10,18 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 3,4; 4,7 | 1,1 | 9,6 | 0,00 | 7,16 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 4,7; 6,6 | 1,1 | 9,6 | 0,00 | 23,52 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 5,7; 7,3 | 1,1 | 9,6 | 0,00 | 24,20 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,7; 6,5 | 1,1 | 9,6 | 0,00 | 6,35 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,8; 6,3 | 1,1 | 9,6 | 0,00 | 6,35 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
