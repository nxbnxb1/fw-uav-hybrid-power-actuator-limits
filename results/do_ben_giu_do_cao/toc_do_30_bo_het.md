# Đổi tốc độ 25 → 30 m/s, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 4,5; 7,0 | 1,2 | 9,4 | 0,00 | 30,10 |
| BM + bù rẽ | **0/20** | — | 3,6; 5,0 | 1,3 | 10,5 | 0,00 | 36,98 |
| LQI lập lịch theo tốc độ | **0/20** | — | 4,6; 6,9 | 1,1 | 9,4 | 0,00 | 33,61 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,0; 3,4 | 1,2 | 9,4 | 0,00 | 18,01 |
| LQI: leo 3 m/s | **0/4** | — | 5,2; 5,7 | 1,2 | 9,4 | 0,00 | 30,10 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 5,7; 7,0 | 1,2 | 9,4 | 0,00 | 29,49 |
| LQI: hạ 3 m/s | **0/4** | — | 4,3; 5,6 | 1,2 | 9,4 | 0,00 | 13,64 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,3; 5,2 | 1,2 | 9,4 | 0,00 | 13,81 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 3,3; 3,8 | 1,3 | 10,5 | 0,00 | 23,92 |
| BM + bù rẽ: leo 3 m/s | **0/4** | — | 3,6; 4,7 | 1,2 | 10,5 | 0,00 | 36,98 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **0/4** | — | 3,7; 5,0 | 1,2 | 10,5 | 0,00 | 36,97 |
| BM + bù rẽ: hạ 3 m/s | **0/4** | — | 3,6; 4,4 | 1,3 | 10,5 | 0,00 | 19,93 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **0/4** | — | 3,6; 4,4 | 1,3 | 10,5 | 0,00 | 20,44 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 2,8; 3,6 | 1,1 | 9,4 | 0,00 | 21,53 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 5,0; 5,7 | 1,1 | 9,4 | 0,00 | 33,07 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 5,5; 6,9 | 1,1 | 9,4 | 0,00 | 33,61 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 4,7; 5,8 | 1,1 | 9,4 | 0,00 | 17,53 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 4,6; 5,5 | 1,1 | 9,4 | 0,00 | 17,56 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
