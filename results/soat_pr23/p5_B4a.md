# Soát PR #23: phép thử `p5 B4a` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4a | 1,0 | 0 | 90 | khong | đủ giới hạn | **0/1** | — | 4,6 | 5,2 | 0,7 | 0,0 | 0,0 | 64,7 | 10,6 |
| B4a | 1,0 | 0 | 90 | khong | đối chứng kiểu PR | **0/1** | — | 3,2 | 5,0 | 0,8 | 0,0 | 0,0 | 64,7 | 10,3 |
| B4a | 1,0 | 0 | 90 | khong | bỏ ga + nguồn | **0/1** | — | 4,5 | 5,3 | 0,7 | 0,0 | 0,0 | 64,7 | 10,1 |
| B4a | 1,0 | 0 | 90 | khong | bỏ góc + tốc độ cánh lái | **0/1** | — | 3,4 | 5,0 | 0,9 | 0,0 | 0,0 | 64,7 | 10,8 |
| B4a | 1,0 | 0 | 90 | khong | trễ servo = 0 | **0/1** | — | 4,2 | 5,1 | 0,8 | 0,0 | 0,0 | 64,7 | 10,6 |
| B4a | 1,0 | 0 | 90 | khong | bỏ hết, giữ trễ và SOC | **0/1** | — | 3,5 | 5,0 | 0,9 | 0,0 | 0,0 | 64,7 | 10,3 |
| B4a | 1,0 | 0 | 90 | khong | nghiêng tới 60° | **0/1** | — | 4,5 | 5,0 | 1,2 | 0,0 | 0,0 | 64,7 | 10,7 |
| B4a | 1,0 | 4 | 90 | mil_vua | đủ giới hạn | **2/3** | lech_duong 2 | 78,6 | 23,5 | 30,2 | 16,3 | 0,0 | 64,7 | 10,9 |
| B4a | 1,0 | 4 | 90 | mil_vua | đối chứng kiểu PR | **0/3** | — | 57,7 | 12,2 | 17,5 | 6,8 | 0,0 | 64,7 | 10,3 |
| B4a | 1,0 | 4 | 90 | mil_vua | bỏ ga + nguồn | **1/3** | lech_do_cao 1, lech_duong 1 | 122,6 | 65,1 | 29,5 | 9,1 | 0,0 | 64,7 | 10,4 |
| B4a | 1,0 | 4 | 90 | mil_vua | bỏ góc + tốc độ cánh lái | **0/3** | — | 56,8 | 12,3 | 17,9 | 9,2 | 0,0 | 64,7 | 11,0 |
| B4a | 1,0 | 4 | 90 | mil_vua | trễ servo = 0 | **1/3** | lech_do_cao 1, lech_duong 1 | 100,8 | 30,1 | 35,8 | 15,7 | 0,0 | 64,7 | 10,9 |
| B4a | 1,0 | 4 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 58,4 | 12,3 | 18,5 | 7,0 | 0,0 | 64,7 | 10,4 |
| B4a | 1,0 | 4 | 90 | mil_vua | nghiêng tới 60° | **3/3** | ngoai_bao_bay 1, lech_do_cao 3, mat_kiem_soat 2, lech_duong 2 | 132,4 | 199,3 | 48,6 | 18,6 | 0,0 | 52,0 | 10,9 |
| B4a | 1,0 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3, lech_duong 2 | 105,0 | 132,7 | 42,6 | 41,9 | 0,0 | 64,7 | 10,9 |
| B4a | 1,0 | 7 | 90 | mil_vua | đối chứng kiểu PR | **2/3** | ngoai_bao_bay 2, lech_duong 1 | 109,4 | 19,1 | 27,1 | 13,3 | 0,0 | 64,7 | 10,3 |
| B4a | 1,0 | 7 | 90 | mil_vua | bỏ ga + nguồn | **3/3** | lech_do_cao 3, lech_duong 2 | 178,8 | 181,3 | 42,4 | 27,3 | 0,0 | 61,5 | 10,1 |
| B4a | 1,0 | 7 | 90 | mil_vua | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3 | 31,8 | 17,9 | 22,6 | 22,0 | 0,0 | 64,7 | 10,9 |
| B4a | 1,0 | 7 | 90 | mil_vua | trễ servo = 0 | **2/3** | lech_do_cao 2, lech_duong 1 | 167,7 | 122,5 | 41,6 | 39,7 | 0,0 | 48,2 | 10,8 |
| B4a | 1,0 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **2/3** | ngoai_bao_bay 2 | 25,7 | 20,0 | 21,8 | 13,9 | 0,0 | 64,7 | 10,5 |
| B4a | 1,0 | 7 | 90 | mil_vua | nghiêng tới 60° | **3/3** | mat_kiem_soat 3, lech_do_cao 3, lech_duong 3 | 133,3 | 192,2 | 41,7 | 24,4 | 0,0 | 26,0 | 6,8 |
| B4a | 1,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | mat_kiem_soat 2, lech_do_cao 3, lech_duong 2 | 92,7 | 205,5 | 31,6 | 52,1 | 0,0 | 39,0 | 10,6 |
| B4a | 1,0 | 10 | 90 | mil_vua | đối chứng kiểu PR | **3/3** | ngoai_bao_bay 3, lech_do_cao 3, lech_duong 2 | 156,9 | 220,0 | 35,9 | 38,8 | 0,0 | 64,7 | 10,3 |
| B4a | 1,0 | 10 | 90 | mil_vua | bỏ ga + nguồn | **3/3** | mat_kiem_soat 1, lech_do_cao 3, lech_duong 1 | 229,2 | 203,0 | 32,7 | 25,8 | 0,0 | 48,2 | 10,2 |
| B4a | 1,0 | 10 | 90 | mil_vua | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3, lech_duong 2 | 155,0 | 194,3 | 40,1 | 58,7 | 0,0 | 52,0 | 10,6 |
| B4a | 1,0 | 10 | 90 | mil_vua | trễ servo = 0 | **3/3** | mat_kiem_soat 2, lech_do_cao 3, lech_duong 1 | 95,1 | 206,0 | 31,4 | 52,4 | 0,0 | 39,0 | 9,3 |
| B4a | 1,0 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 3, lech_duong 3 | 175,0 | 226,8 | 38,1 | 40,2 | 0,0 | 52,0 | 10,1 |
| B4a | 1,0 | 10 | 90 | mil_vua | nghiêng tới 60° | **3/3** | mat_kiem_soat 3, lech_do_cao 3, lech_duong 3 | 94,9 | 160,5 | 23,7 | 9,3 | 0,0 | 12,9 | 4,3 |

## Tái lập

- Code: commit [`6fc2efc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6fc2efca8e6061e282396b0d7e2b748834f3999e) <!-- tl -->
- Chạy lúc 2026-12-22 14:44 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 70 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
