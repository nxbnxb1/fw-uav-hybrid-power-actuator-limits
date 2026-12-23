# Đổi tốc độ 25 → 28 m/s, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,7; 7,1 | 1,1 | 9,4 | 0,00 | 23,95 |
| BM + bù rẽ | **0/20** | — | 3,2; 5,5 | 1,3 | 10,7 | 0,00 | 22,15 |
| LQI lập lịch theo tốc độ | **0/20** | — | 4,7; 7,2 | 1,1 | 9,4 | 0,00 | 24,23 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,2; 3,5 | 1,1 | 9,4 | 0,00 | 6,15 |
| LQI: leo 3 m/s | **0/4** | — | 5,3; 6,1 | 1,1 | 9,4 | 0,00 | 23,40 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 5,9; 7,1 | 1,1 | 9,4 | 0,00 | 23,95 |
| LQI: hạ 3 m/s | **0/4** | — | 4,7; 6,2 | 1,1 | 9,4 | 0,00 | 3,76 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,5; 5,7 | 1,1 | 9,4 | 0,00 | 3,75 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,3; 3,7 | 1,3 | 10,4 | 0,00 | 13,26 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 3,5; 4,9 | 1,3 | 10,4 | 0,00 | 20,75 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,6; 5,5 | 1,3 | 10,4 | 0,00 | 22,15 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 2,9; 4,6 | 1,3 | 10,7 | 0,00 | 10,07 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,3; 3,7 | 1,4 | 10,4 | 0,00 | 10,18 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 3,0; 3,6 | 1,1 | 9,4 | 0,00 | 7,27 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 5,3; 6,0 | 1,0 | 9,4 | 0,00 | 23,54 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 5,8; 7,2 | 1,1 | 9,4 | 0,00 | 24,23 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,8; 6,1 | 1,0 | 9,4 | 0,00 | 6,24 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,7; 5,9 | 1,1 | 9,4 | 0,00 | 6,23 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
