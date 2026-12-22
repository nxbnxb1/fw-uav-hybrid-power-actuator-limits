# Đổi tốc độ 25 → 30 m/s, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,4; 7,6 | 1,4 | 10,1 | 0,00 | 36,26 |
| BM + bù rẽ | **0/20** | — | 3,5; 4,3 | 1,6 | 11,0 | 0,47 | 26,39 |
| LQI lập lịch theo tốc độ | **0/20** | — | 4,9; 8,1 | 1,2 | 10,1 | 0,00 | 39,94 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,4; 6,0 | 1,4 | 9,7 | 0,00 | 16,04 |
| LQI: leo 3 m/s | **0/4** | — | 5,1; 6,6 | 1,8 | 9,7 | 0,00 | 36,23 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 5,9; 7,6 | 1,9 | 10,1 | 0,00 | 36,26 |
| LQI: hạ 3 m/s | **0/4** | — | 4,2; 6,2 | 1,2 | 9,7 | 0,00 | 13,47 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,2; 6,2 | 1,3 | 9,7 | 0,00 | 13,45 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,4; 3,9 | 1,5 | 10,7 | 0,00 | 4,88 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 4,1; 4,3 | 2,0 | 10,7 | 0,00 | 25,11 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,5; 4,1 | 2,0 | 11,0 | 0,47 | 26,39 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 3,2; 4,1 | 1,5 | 10,7 | 0,00 | 4,01 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,4; 3,9 | 1,4 | 10,7 | 0,00 | 3,99 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 3,5; 4,6 | 1,2 | 9,7 | 0,00 | 20,97 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 5,5; 6,9 | 1,6 | 9,7 | 0,00 | 39,94 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 5,8; 8,1 | 1,7 | 10,1 | 0,00 | 39,40 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,6; 6,4 | 1,2 | 9,7 | 0,00 | 18,41 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,6; 6,1 | 1,2 | 9,7 | 0,00 | 18,40 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
