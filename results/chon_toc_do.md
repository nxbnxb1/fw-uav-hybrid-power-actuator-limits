# Căn cứ chọn tốc độ bay (tạo bởi scripts/chon_toc_do.py)

Nhận xét ở [docs/TOC_DO.md](../docs/TOC_DO.md). Bộ A, cân bằng ổn định, không gió. Công suất pin nhiên liệu = (động cơ + 20 W) / 0,95.

![Căn cứ chọn tốc độ](chon_toc_do.png)

Hình: máy bay 16,65 kg. Vùng xám: đủ cánh lái để nghiêng 45° và đủ lực đẩy để leo thẳng 3 m/s. Vạch chấm: 25 m/s.

## Khối lượng 16,65 kg

| Tốc độ (m/s) | Ga bay bằng (%) | Pin nhiên liệu cần (W) | Wh/km | Cánh lái: bay bằng (°) | Nghiêng 30° (°) | Nghiêng 45° (°) | Góc tấn khi nghiêng 45° (°) | Leo nhanh nhất, thẳng (m/s) | Leo nhanh nhất, nghiêng 45° (m/s) |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 68 | 375 | 5,21 | −27,1 | −33,9 | −44,7 | 15,1 | 4,70 | 3,88 |
| 21 | 70 | 396 | 5,23 | −23,9 | −30,1 | −40,0 | 13,5 | 4,62 | 3,86 |
| 22 | 72 | 419 | 5,30 | −21,2 | −26,7 | −35,8 | 12,1 | 4,48 | 3,77 |
| 23 | 75 | 447 | 5,39 | −18,7 | −23,8 | −32,2 | 10,9 | 4,29 | 3,63 |
| 24 | 77 | 477 | 5,53 | −16,6 | −21,3 | −28,9 | 9,8 | 4,05 | 3,42 |
| 25 | 80 | 512 | 5,68 | −14,7 | −19,0 | −26,1 | 8,9 | 3,76 | 3,15 |
| 26 | 83 | 549 | 5,87 | −13,0 | −17,0 | −23,6 | 8,0 | 3,40 | 2,83 |
| 27 | 86 | 590 | 6,07 | −11,5 | −15,2 | −21,3 | 7,3 | 2,99 | 2,44 |
| 28 | 88 | 635 | 6,30 | −10,2 | −13,6 | −19,3 | 6,6 | 2,52 | 1,98 |
| 29 | 91 | 684 | 6,55 | −8,9 | −12,2 | −17,5 | 6,0 | 1,99 | 1,47 |
| 30 | 94 | 736 | 6,81 | −7,9 | −10,9 | −15,8 | 5,4 | 1,40 | 0,89 |
| 31 | 97 | 792 | 7,10 | −6,9 | −9,7 | −14,3 | 4,9 | 0,74 | 0,24 |
| 32 | 100 | 852 | 7,39 | −6,0 | −8,6 | −13,0 | 4,5 | 0,02 | −0,47 |

Giới hạn cánh lái độ cao ±27,5°. Tốc độ ứng với từng mốc:

| Mốc | Tốc độ (m/s) |
|---|---|
| cánh lái đủ khi nghiêng 0° | 19,9 |
| cánh lái đủ khi nghiêng 30° | 21,8 |
| cánh lái đủ khi nghiêng 45° | 24,5 |
| leo 3 m/s khi nghiêng 0° | 27,0 |
| leo 3 m/s khi nghiêng 30° | 26,5 |
| leo 3 m/s khi nghiêng 45° | 25,5 |
| pin nhiên liệu 500 W tự gánh bay bằng | 24,7 |
| pin nhiên liệu 800 W tự gánh bay bằng | 31,1 |
| ít điện nhất trên mỗi km | 20,1 |

## Khối lượng 13,65 kg

| Tốc độ (m/s) | Ga bay bằng (%) | Pin nhiên liệu cần (W) | Wh/km | Cánh lái: bay bằng (°) | Nghiêng 30° (°) | Nghiêng 45° (°) | Góc tấn khi nghiêng 45° (°) | Leo nhanh nhất, thẳng (m/s) | Leo nhanh nhất, nghiêng 45° (m/s) |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 66 | 326 | 4,53 | −20,9 | −26,7 | −36,1 | 12,0 | 6,03 | 5,35 |
| 21 | 68 | 349 | 4,62 | −18,3 | −23,6 | −32,1 | 10,7 | 5,91 | 5,29 |
| 22 | 71 | 376 | 4,74 | −16,0 | −20,8 | −28,6 | 9,5 | 5,73 | 5,15 |
| 23 | 73 | 405 | 4,89 | −14,0 | −18,4 | −25,5 | 8,5 | 5,49 | 4,94 |
| 24 | 76 | 437 | 5,06 | −12,2 | −16,3 | −22,8 | 7,6 | 5,19 | 4,67 |
| 25 | 79 | 473 | 5,26 | −10,7 | −14,4 | −20,5 | 6,8 | 4,82 | 4,32 |
| 26 | 82 | 512 | 5,47 | −9,3 | −12,7 | −18,3 | 6,1 | 4,38 | 3,90 |
| 27 | 85 | 555 | 5,70 | −8,0 | −11,3 | −16,5 | 5,5 | 3,87 | 3,40 |
| 28 | 88 | 600 | 5,96 | −6,9 | −9,9 | −14,8 | 4,9 | 3,29 | 2,83 |
| 29 | 90 | 650 | 6,22 | −5,9 | −8,7 | −13,3 | 4,4 | 2,64 | 2,19 |
| 30 | 93 | 703 | 6,51 | −5,1 | −7,7 | −11,9 | 4,0 | 1,91 | 1,47 |
| 31 | 96 | 760 | 6,81 | −4,2 | −6,7 | −10,6 | 3,6 | 1,10 | 0,67 |
| 32 | 99 | 820 | 7,12 | −3,5 | −5,8 | −9,5 | 3,2 | 0,22 | −0,21 |

Giới hạn cánh lái độ cao ±27,5°. Tốc độ ứng với từng mốc:

| Mốc | Tốc độ (m/s) |
|---|---|
| cánh lái đủ khi nghiêng 0° | 18,0 |
| cánh lái đủ khi nghiêng 30° | 19,8 |
| cánh lái đủ khi nghiêng 45° | 22,3 |
| leo 3 m/s khi nghiêng 0° | 28,5 |
| leo 3 m/s khi nghiêng 30° | 28,2 |
| leo 3 m/s khi nghiêng 45° | 27,7 |
| pin nhiên liệu 500 W tự gánh bay bằng | 25,7 |
| pin nhiên liệu 800 W tự gánh bay bằng | 31,7 |
| ít điện nhất trên mỗi km | 18,3 |

Phần dư lớn nhất của các phép giải cân bằng: 7e-13.

## Bay lại các chuyến bằng chứng ở tốc độ khác

Chuyến ngắn: 4 bài (rẽ 30° + leo 3 m/s, rẽ 45° + leo 3 m/s, rẽ 45°, leo 3 m/s), gió vừa và mạnh, 10 chuỗi gió. Ba cột cuối: trong các chuyến hỏng, số chuyến hết hỏng khi bỏ giới hạn đó.

| Tốc độ (m/s) | Hỏng | Rẽ 45° | Leo 3 | Rẽ 30° + leo 3 | Rẽ 45° + leo 3 | Bỏ trần ga | Bỏ giới hạn cánh lái | Bỏ hết | Hỏng khi bỏ hết |
|---|---|---|---|---|---|---|---|---|---|
| 22 | **33/80** | 3/20 | 5/20 | 11/20 | 14/20 | 15 | 9 | 23 | 12/80 |
| 23 | **23/80** | 2/20 | 4/20 | 7/20 | 10/20 | 15 | 5 | 22 | 1/80 |
| 25 | **14/80** | 0/20 | 4/20 | 4/20 | 6/20 | 12 | 2 | 14 | 0/80 |
| 27 | **11/80** | 0/20 | 3/20 | 4/20 | 4/20 | 11 | 0 | 11 | 0/80 |

Chuyến dài 600 s, leo hạ 180 m ba lần với 3 m/s, không gió và 3 chuỗi gió vừa:

| Tốc độ (m/s) | Hỏng | Bộ A, ắc quy đầu 40 % | Bộ A, ắc quy đầu 33 % | Bộ B, ắc quy đầu 80 % | Bộ B, ắc quy đầu 50 % | Hết hỏng khi bỏ giới hạn nguồn |
|---|---|---|---|---|---|---|
| 22 | **10/16** | 1/4 | 4/4 | 1/4 | 4/4 | 6 |
| 23 | **10/16** | 1/4 | 4/4 | 1/4 | 4/4 | 6 |
| 25 | **9/16** | 1/4 | 4/4 | 0/4 | 4/4 | 9 |
| 27 | **10/16** | 2/4 | 4/4 | 0/4 | 4/4 | 10 |

Lý do hỏng khi đủ giới hạn: 22 m/s: độ cao 43, góc tấn 4; 23 m/s: độ cao 33, góc tấn 1; 25 m/s: độ cao 23, góc tấn 1; 27 m/s: độ cao 21, hướng 1, góc tấn 1.


## Tái lập

- Code: commit [`6d6db6d`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6d6db6d8c2a698917e9444a3e586939639044561) <!-- tl -->
- Chạy lúc 2026-12-30 08:04 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/52708346796) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- 1280 chuyến ngắn, 128 chuyến dài, dt = 0,01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
