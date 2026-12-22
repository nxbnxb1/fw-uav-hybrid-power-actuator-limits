# Đổi tốc độ 25 → 22 m/s, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Bài bay: rẽ 30°; leo 3 m/s; rẽ 30° + leo 3 m/s; hạ 3 m/s; rẽ 30° + hạ 3 m/s. Mỗi bài một lần không gió, 3 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI | **0/20** | — | 5,8; 8,5 | 1,1 | 15,8 | 0,00 | 4,51 |
| BM + bù rẽ | **12/20** | độ cao 12 | 28,1; 53,5 | 1,3 | 15,7 | 0,00 | 0,86 |
| LQI lập lịch theo tốc độ | **0/20** | — | 5,5; 8,0 | 1,0 | 15,8 | 0,00 | 4,66 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| LQI: rẽ 30° | **0/4** | — | 3,8; 5,6 | 1,1 | 15,5 | 0,00 | 0,00 |
| LQI: leo 3 m/s | **0/4** | — | 5,8; 8,3 | 1,1 | 12,7 | 0,00 | 3,50 |
| LQI: rẽ 30° + leo 3 m/s | **0/4** | — | 6,7; 8,5 | 1,1 | 15,8 | 0,00 | 4,51 |
| LQI: hạ 3 m/s | **0/4** | — | 5,9; 7,3 | 1,2 | 13,5 | 0,00 | 0,00 |
| LQI: rẽ 30° + hạ 3 m/s | **0/4** | — | 5,9; 7,4 | 1,2 | 15,0 | 0,00 | 0,00 |
| BM + bù rẽ: rẽ 30° | **0/4** | — | 9,4; 17,6 | 1,2 | 15,1 | 0,00 | 0,30 |
| BM + bù rẽ: leo 3 m/s | **4/4** | độ cao 4 | 34,6; 53,5 | 1,2 | 13,0 | 0,00 | 0,30 |
| BM + bù rẽ: rẽ 30° + leo 3 m/s | **4/4** | độ cao 4 | 33,8; 49,5 | 1,2 | 15,7 | 0,00 | 0,86 |
| BM + bù rẽ: hạ 3 m/s | **2/4** | độ cao 2 | 24,6; 42,9 | 1,5 | 14,0 | 0,00 | 0,30 |
| BM + bù rẽ: rẽ 30° + hạ 3 m/s | **2/4** | độ cao 2 | 23,8; 41,7 | 1,5 | 14,8 | 0,00 | 0,30 |
| LQI lập lịch theo tốc độ: rẽ 30° | **0/4** | — | 4,0; 5,5 | 1,0 | 15,7 | 0,00 | 0,00 |
| LQI lập lịch theo tốc độ: leo 3 m/s | **0/4** | — | 5,4; 7,5 | 0,9 | 12,5 | 0,00 | 3,16 |
| LQI lập lịch theo tốc độ: rẽ 30° + leo 3 m/s | **0/4** | — | 6,3; 7,6 | 1,0 | 15,8 | 0,00 | 4,66 |
| LQI lập lịch theo tốc độ: hạ 3 m/s | **0/4** | — | 5,5; 7,9 | 1,0 | 13,1 | 0,00 | 0,00 |
| LQI lập lịch theo tốc độ: rẽ 30° + hạ 3 m/s | **0/4** | — | 5,5; 8,0 | 1,1 | 15,5 | 0,00 | 0,00 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:14 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 60 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
