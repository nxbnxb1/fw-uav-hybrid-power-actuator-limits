# Đổi tốc độ 25 → 28 m/s, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,7; 7,7 | 1,2 | 11,1 | 0,00 | 24,90 |
| BM + bù rẽ | **0/20** | — | 3,3; 5,6 | 1,4 | 11,4 | 0,80 | 19,41 |
| LQI lập lịch theo tốc độ | **0/20** | — | 4,8; 8,1 | 1,1 | 11,0 | 0,08 | 25,35 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,2; 3,6 | 1,2 | 9,4 | 0,00 | 5,48 |
| LQI: leo 3 m/s | **0/4** | — | 5,7; 7,4 | 1,3 | 9,4 | 0,00 | 24,20 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 6,2; 7,7 | 1,4 | 11,1 | 0,00 | 24,90 |
| LQI: hạ 3 m/s | **0/4** | — | 4,7; 6,2 | 1,1 | 9,4 | 0,00 | 3,72 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,5; 5,7 | 1,1 | 9,4 | 0,00 | 3,73 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,2; 3,6 | 1,2 | 10,6 | 0,05 | 2,23 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 4,3; 4,9 | 1,5 | 10,6 | 0,00 | 15,06 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,9; 5,6 | 1,5 | 11,4 | 0,80 | 19,41 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 3,1; 4,6 | 1,4 | 10,7 | 0,08 | 2,04 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,5; 3,7 | 1,4 | 10,6 | 0,32 | 2,08 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 3,1; 3,7 | 1,1 | 9,5 | 0,00 | 6,26 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 6,0; 7,6 | 1,2 | 9,4 | 0,00 | 24,53 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 6,4; 8,1 | 1,3 | 11,0 | 0,08 | 25,35 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,8; 6,2 | 1,0 | 9,4 | 0,00 | 6,38 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,7; 5,9 | 1,1 | 9,4 | 0,00 | 6,39 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
