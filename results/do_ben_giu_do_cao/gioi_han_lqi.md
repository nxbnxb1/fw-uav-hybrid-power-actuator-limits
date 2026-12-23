# Bỏ từng giới hạn: LQI (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Hai bài khó nhất: leo 4,5 m/s; nghiêng 45° + leo 4,5 m/s. Mỗi bài một lần không gió, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| đủ giới hạn | **7/22** | độ cao 7 | 14,6; 55,1 | 1,6 | 15,7 | 18,97 | 31,96 |
| bỏ trần ga và nguồn | **1/22** | độ cao 1 | 8,2; 22,3 | 1,0 | 13,0 | 5,28 | 20,41 |
| bỏ giới hạn tốc độ ga | **7/22** | độ cao 7 | 14,5; 55,1 | 1,6 | 15,7 | 18,97 | 31,96 |
| bỏ giới hạn cánh lái | **7/22** | độ cao 7, góc tấn 3 | 10,3; 108,8 | 1,8 | 34,0 | 0,00 | 41,97 |
| bỏ hết | **0/22** | — | 7,7; 12,2 | 1,0 | 13,5 | 0,00 | 20,85 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| đủ giới hạn: Leo 90 m, mức 3 | **2/11** | độ cao 2 | 9,5; 50,2 | 1,7 | 15,7 | 18,97 | 31,09 |
| đủ giới hạn: Vừa rẽ vừa leo, mức 3 | **5/11** | độ cao 5 | 19,0; 55,1 | 1,6 | 14,8 | 9,42 | 31,96 |
| bỏ trần ga và nguồn: Leo 90 m, mức 3 | **0/11** | — | 7,5; 12,2 | 1,0 | 11,0 | 0,00 | 20,41 |
| bỏ trần ga và nguồn: Vừa rẽ vừa leo, mức 3 | **1/11** | độ cao 1 | 8,6; 22,3 | 1,0 | 13,0 | 5,28 | 20,30 |
| bỏ giới hạn tốc độ ga: Leo 90 m, mức 3 | **2/11** | độ cao 2 | 9,5; 50,2 | 1,7 | 15,7 | 18,97 | 31,09 |
| bỏ giới hạn tốc độ ga: Vừa rẽ vừa leo, mức 3 | **5/11** | độ cao 5 | 19,0; 55,1 | 1,6 | 14,8 | 9,45 | 31,96 |
| bỏ giới hạn cánh lái: Leo 90 m, mức 3 | **2/11** | độ cao 2, góc tấn 1 | 10,2; 108,8 | 1,7 | 34,0 | 0,00 | 41,18 |
| bỏ giới hạn cánh lái: Vừa rẽ vừa leo, mức 3 | **5/11** | độ cao 5, góc tấn 2 | 18,5; 106,5 | 1,8 | 31,8 | 0,00 | 41,97 |
| bỏ hết: Leo 90 m, mức 3 | **0/11** | — | 7,5; 12,2 | 1,0 | 11,0 | 0,00 | 20,41 |
| bỏ hết: Vừa rẽ vừa leo, mức 3 | **0/11** | — | 7,9; 10,2 | 1,0 | 13,5 | 0,00 | 20,85 |

## Ghép cặp cùng chuyến bay, cùng chuỗi gió

7 chuyến thất bại khi đủ giới hạn. Trong đó, số chuyến hết thất bại khi:

- bỏ trần ga và nguồn: 6
- bỏ giới hạn tốc độ ga: 0
- bỏ giới hạn cánh lái: 1
- bỏ hết: 7

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:59 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 110 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
