# Đổi tốc độ 25 → 28 m/s, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,7; 7,7 | 1,2 | 11,0 | 0,10 | 24,91 |
| BM + bù rẽ | **0/20** | — | 3,3; 5,6 | 1,4 | 11,4 | 0,80 | 19,41 |
| LQI lập lịch theo tốc độ | **0/20** | — | 5,0; 8,1 | 1,1 | 11,0 | 0,34 | 25,34 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,4; 5,5 | 1,2 | 9,6 | 0,00 | 6,94 |
| LQI: leo 3 m/s | **0/4** | — | 5,2; 6,7 | 1,3 | 9,6 | 0,00 | 24,20 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 5,8; 7,7 | 1,4 | 11,0 | 0,10 | 24,91 |
| LQI: hạ 3 m/s | **0/4** | — | 4,5; 6,8 | 1,1 | 9,6 | 0,00 | 5,88 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,5; 6,5 | 1,1 | 9,6 | 0,00 | 5,88 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,2; 3,6 | 1,2 | 10,6 | 0,05 | 2,23 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 4,3; 4,9 | 1,5 | 10,6 | 0,00 | 15,06 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,9; 5,6 | 1,5 | 11,4 | 0,80 | 19,41 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 3,1; 4,6 | 1,4 | 10,7 | 0,08 | 2,04 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,5; 3,7 | 1,4 | 10,6 | 0,32 | 2,08 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 3,5; 4,7 | 1,1 | 9,6 | 0,00 | 8,48 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 5,3; 7,0 | 1,2 | 9,6 | 0,00 | 24,52 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 5,9; 8,1 | 1,3 | 11,0 | 0,34 | 25,34 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,7; 6,6 | 1,1 | 9,6 | 0,00 | 7,90 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,8; 6,4 | 1,1 | 9,6 | 0,00 | 7,90 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
