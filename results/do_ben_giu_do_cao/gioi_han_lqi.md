# Bỏ từng giới hạn: LQI (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Hai bài khó nhất: leo 4,5 m/s; nghiêng 45° + leo 4,5 m/s. Mỗi bài một lần không gió, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| đủ giới hạn | **6/22** | độ cao 6 | 11,8; 52,3 | 1,7 | 16,5 | 17,64 | 30,19 |
| bỏ trần ga và nguồn | **0/22** | — | 7,8; 12,6 | 1,0 | 13,0 | 5,98 | 20,63 |
| bỏ giới hạn tốc độ ga | **6/22** | độ cao 6 | 11,8; 52,3 | 1,7 | 16,5 | 17,64 | 30,18 |
| bỏ giới hạn cánh lái | **4/22** | độ cao 4, góc tấn 3 | 9,8; 81,5 | 1,8 | 37,6 | 0,00 | 37,30 |
| bỏ hết | **0/22** | — | 7,8; 10,2 | 1,0 | 13,8 | 0,00 | 20,55 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| đủ giới hạn: Leo 90 m, mức 3 | **2/11** | độ cao 2 | 9,5; 50,4 | 1,7 | 16,5 | 17,64 | 30,18 |
| đủ giới hạn: Vừa rẽ vừa leo, mức 3 | **4/11** | độ cao 4 | 18,0; 52,3 | 1,7 | 15,3 | 12,43 | 30,19 |
| bỏ trần ga và nguồn: Leo 90 m, mức 3 | **0/11** | — | 7,7; 10,2 | 1,0 | 11,4 | 0,00 | 19,78 |
| bỏ trần ga và nguồn: Vừa rẽ vừa leo, mức 3 | **0/11** | — | 8,5; 12,6 | 1,0 | 13,0 | 5,98 | 20,63 |
| bỏ giới hạn tốc độ ga: Leo 90 m, mức 3 | **2/11** | độ cao 2 | 9,5; 50,4 | 1,7 | 16,5 | 17,64 | 30,18 |
| bỏ giới hạn tốc độ ga: Vừa rẽ vừa leo, mức 3 | **4/11** | độ cao 4 | 18,0; 52,3 | 1,7 | 15,3 | 12,46 | 30,06 |
| bỏ giới hạn cánh lái: Leo 90 m, mức 3 | **2/11** | độ cao 2, góc tấn 1 | 9,5; 81,5 | 1,7 | 37,6 | 0,00 | 37,30 |
| bỏ giới hạn cánh lái: Vừa rẽ vừa leo, mức 3 | **2/11** | độ cao 2, góc tấn 2 | 10,5; 63,7 | 1,8 | 22,6 | 0,00 | 37,01 |
| bỏ hết: Leo 90 m, mức 3 | **0/11** | — | 7,7; 10,2 | 1,0 | 11,4 | 0,00 | 19,78 |
| bỏ hết: Vừa rẽ vừa leo, mức 3 | **0/11** | — | 7,8; 10,0 | 1,0 | 13,8 | 0,00 | 20,55 |

## Ghép cặp cùng chuyến bay, cùng chuỗi gió

6 chuyến thất bại khi đủ giới hạn. Trong đó, số chuyến hết thất bại khi:

- bỏ trần ga và nguồn: 6
- bỏ giới hạn tốc độ ga: 0
- bỏ giới hạn cánh lái: 2
- bỏ hết: 6

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 110 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
