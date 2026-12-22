# Bỏ từng giới hạn: BM + bù rẽ (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. Hai bài khó nhất: leo 4,5 m/s; nghiêng 45° + leo 4,5 m/s. Mỗi bài một lần không gió, 10 chuỗi gió.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| đủ giới hạn | **16/22** | độ cao 16 | 23,9; 75,4 | 1,5 | 12,8 | 7,35 | 17,18 |
| bỏ trần ga và nguồn | **8/22** | độ cao 8 | 16,6; 53,3 | 1,4 | 12,5 | 7,16 | 22,99 |
| bỏ giới hạn tốc độ ga | **16/22** | độ cao 16 | 23,9; 75,2 | 1,5 | 12,8 | 7,36 | 17,18 |
| bỏ giới hạn cánh lái | **14/22** | độ cao 14 | 21,3; 71,2 | 1,6 | 15,4 | 0,00 | 18,81 |
| bỏ hết | **4/22** | độ cao 4 | 12,7; 50,3 | 1,4 | 14,6 | 0,00 | 22,74 |

## Theo bài bay

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| đủ giới hạn: Leo 90 m, mức 3 | **6/11** | độ cao 6 | 20,3; 65,9 | 1,5 | 12,8 | 0,47 | 17,18 |
| đủ giới hạn: Vừa rẽ vừa leo, mức 3 | **10/11** | độ cao 10 | 28,9; 75,4 | 1,5 | 12,7 | 7,35 | 16,88 |
| bỏ trần ga và nguồn: Leo 90 m, mức 3 | **2/11** | độ cao 2 | 13,4; 50,5 | 1,3 | 12,4 | 1,04 | 21,57 |
| bỏ trần ga và nguồn: Vừa rẽ vừa leo, mức 3 | **6/11** | độ cao 6 | 22,7; 53,3 | 1,4 | 12,5 | 7,16 | 22,99 |
| bỏ giới hạn tốc độ ga: Leo 90 m, mức 3 | **6/11** | độ cao 6 | 20,2; 65,7 | 1,5 | 12,8 | 0,43 | 17,18 |
| bỏ giới hạn tốc độ ga: Vừa rẽ vừa leo, mức 3 | **10/11** | độ cao 10 | 28,7; 75,2 | 1,5 | 12,7 | 7,36 | 16,88 |
| bỏ giới hạn cánh lái: Leo 90 m, mức 3 | **6/11** | độ cao 6 | 20,3; 65,9 | 1,5 | 12,8 | 0,00 | 17,18 |
| bỏ giới hạn cánh lái: Vừa rẽ vừa leo, mức 3 | **8/11** | độ cao 8 | 24,0; 71,2 | 1,7 | 15,4 | 0,00 | 18,81 |
| bỏ hết: Leo 90 m, mức 3 | **2/11** | độ cao 2 | 13,2; 50,3 | 1,3 | 12,4 | 0,00 | 21,53 |
| bỏ hết: Vừa rẽ vừa leo, mức 3 | **2/11** | độ cao 2 | 11,4; 47,9 | 1,4 | 14,6 | 0,00 | 22,74 |

## Ghép cặp cùng chuyến bay, cùng chuỗi gió

16 chuyến thất bại khi đủ giới hạn. Trong đó, số chuyến hết thất bại khi:

- bỏ trần ga và nguồn: 8
- bỏ giới hạn tốc độ ga: 0
- bỏ giới hạn cánh lái: 2
- bỏ hết: 12

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 110 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
