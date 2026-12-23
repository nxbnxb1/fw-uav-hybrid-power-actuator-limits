# Soát PR #23: phép thử `kr B1,B3,B2,B4a` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 1,5 | 7 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_do_cao 1 | 13,3 | 38,9 | 7,3 | 10,7 | 0,0 | 64,5 | 12,2 |
| B1 | 1,5 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 13,5 | 12,4 | 4,4 | 7,6 | 0,0 | 64,5 | 11,6 |
| B1 | 1,5 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3 | 27,2 | 96,4 | 10,4 | 42,5 | 0,0 | 64,5 | 12,3 |
| B1 | 1,5 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 2, lech_do_cao 3 | 15,0 | 197,8 | 6,6 | 19,2 | 0,0 | 64,5 | 11,6 |
| B1 | 2,0 | 7 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_do_cao 1 | 19,0 | 46,0 | 7,0 | 8,6 | 0,0 | 76,8 | 12,4 |
| B1 | 2,0 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 12,3 | 12,7 | 4,2 | 6,3 | 0,0 | 76,8 | 11,6 |
| B1 | 2,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3 | 34,6 | 67,5 | 10,5 | 29,6 | 0,0 | 65,6 | 12,2 |
| B1 | 2,0 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 12,5 | 221,3 | 5,5 | 16,0 | 0,0 | 65,6 | 11,5 |
| B3 | 1,5 | 7 | 90 | mil_vua | đủ giới hạn | **1/3** | lech_do_cao 1 | 29,6 | 45,3 | 10,5 | 16,0 | 0,0 | 64,5 | 12,5 |
| B3 | 1,5 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 18,8 | 14,5 | 4,0 | 9,6 | 0,0 | 64,5 | 11,8 |
| B3 | 1,5 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3 | 59,9 | 131,3 | 16,3 | 48,2 | 0,0 | 64,5 | 12,5 |
| B3 | 1,5 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 2, lech_do_cao 3 | 34,3 | 232,6 | 9,7 | 26,0 | 0,0 | 64,5 | 11,8 |
| B3 | 2,0 | 7 | 90 | mil_vua | đủ giới hạn | **2/3** | lech_do_cao 2 | 24,0 | 58,1 | 12,8 | 13,2 | 0,0 | 65,6 | 12,5 |
| B3 | 2,0 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 19,3 | 14,5 | 4,1 | 7,7 | 0,0 | 65,6 | 11,8 |
| B3 | 2,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3, ngoai_bao_bay 1 | 59,5 | 96,9 | 13,9 | 41,6 | 0,0 | 65,6 | 12,5 |
| B3 | 2,0 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 2 | 25,2 | 202,7 | 10,2 | 18,9 | 0,0 | 65,6 | 11,7 |
| B2 | 1,5 | 7 | 90 | mil_vua | đủ giới hạn | **2/3** | lech_do_cao 2 | 28,8 | 49,6 | 14,1 | 19,5 | 0,0 | 64,5 | 12,2 |
| B2 | 1,5 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 14,6 | 15,4 | 7,9 | 9,6 | 0,0 | 64,5 | 11,5 |
| B2 | 1,5 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3 | 53,3 | 139,5 | 17,0 | 50,0 | 0,0 | 64,5 | 12,5 |
| B2 | 1,5 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 29,7 | 242,9 | 11,9 | 29,1 | 0,0 | 64,5 | 11,6 |
| B2 | 2,0 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3 | 22,3 | 61,3 | 13,2 | 13,8 | 0,0 | 65,6 | 12,3 |
| B2 | 2,0 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 13,3 | 15,4 | 7,7 | 7,0 | 0,0 | 76,8 | 11,5 |
| B2 | 2,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3 | 44,1 | 107,9 | 14,1 | 43,2 | 0,0 | 65,6 | 12,4 |
| B2 | 2,0 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 2 | 22,3 | 216,7 | 11,6 | 18,7 | 0,0 | 65,6 | 11,6 |
| B4a | 1,5 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3, lech_duong 3 | 173,5 | 73,6 | 40,0 | 34,8 | 0,0 | 59,5 | 16,2 |
| B4a | 1,5 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 59,5 | 19,4 | 17,2 | 14,3 | 0,0 | 64,5 | 15,9 |
| B4a | 1,5 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3, lech_duong 3 | 375,0 | 146,5 | 39,4 | 55,5 | 0,0 | 59,5 | 15,6 |
| B4a | 1,5 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 2, lech_do_cao 3, lech_duong 1 | 343,2 | 261,8 | 26,0 | 33,9 | 0,0 | 46,3 | 15,7 |
| B4a | 2,0 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3, lech_duong 2 | 122,2 | 76,6 | 34,1 | 29,2 | 0,0 | 65,6 | 16,1 |
| B4a | 2,0 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **0/3** | — | 32,6 | 20,2 | 15,7 | 16,0 | 0,0 | 65,6 | 15,6 |
| B4a | 2,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | lech_do_cao 3, lech_duong 2 | 124,5 | 152,5 | 29,4 | 52,0 | 0,0 | 65,6 | 16,3 |
| B4a | 2,0 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 1 | 49,6 | 47,4 | 22,1 | 18,0 | 0,0 | 65,6 | 15,6 |

## Tái lập

- Code: commit [`6fc2efc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6fc2efca8e6061e282396b0d7e2b748834f3999e) <!-- tl -->
- Chạy lúc 2026-12-22 14:46 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 96 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
