# Đổi tốc độ 25 → 22 m/s, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 6,3; 8,2 | 1,2 | 16,1 | 0,00 | 6,53 |
| BM + bù rẽ | **12/20** | độ cao 12 | 28,1; 53,5 | 1,3 | 15,7 | 0,00 | 0,86 |
| LQI lập lịch theo tốc độ | **0/20** | — | 5,8; 7,6 | 1,0 | 16,2 | 0,00 | 6,46 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 4,0; 4,7 | 1,1 | 15,8 | 0,00 | 0,93 |
| LQI: leo 3 m/s | **0/4** | — | 6,5; 7,7 | 1,1 | 12,5 | 0,00 | 4,34 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 7,3; 8,2 | 1,1 | 16,1 | 0,00 | 6,53 |
| LQI: hạ 3 m/s | **0/4** | — | 6,8; 7,0 | 1,2 | 12,8 | 0,00 | 0,00 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 6,4; 6,9 | 1,3 | 15,3 | 0,00 | 0,00 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 9,4; 17,6 | 1,2 | 15,1 | 0,00 | 0,30 |
| BM + bù rẽ: leo 3 m/s | **4/4** | độ cao 4 | 34,6; 53,5 | 1,2 | 13,0 | 0,00 | 0,30 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **4/4** | độ cao 4 | 33,8; 49,5 | 1,2 | 15,7 | 0,00 | 0,86 |
| BM + bù rẽ: hạ 3 m/s | **2/4** | độ cao 2 | 24,6; 42,9 | 1,5 | 14,0 | 0,00 | 0,30 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **2/4** | độ cao 2 | 23,8; 41,7 | 1,5 | 14,8 | 0,00 | 0,30 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 4,0; 4,7 | 1,0 | 16,0 | 0,00 | 0,86 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 6,1; 7,4 | 0,9 | 12,5 | 0,00 | 4,74 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 7,1; 7,6 | 1,0 | 16,2 | 0,00 | 6,46 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 6,3; 6,9 | 1,0 | 12,6 | 0,00 | 0,00 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 5,8; 7,0 | 1,1 | 15,7 | 0,00 | 0,00 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 16:01 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
