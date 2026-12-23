# Soát PR #23: phép thử `kr B4b` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4b | 1,5 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3 | 20,2 | 24,8 | 0,0 | 23,5 | 10,0 | 21,7 | 29,5 |
| B4b | 1,5 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3 | 19,9 | 14,4 | 1,8 | 20,9 | 0,0 | 77,9 | 32,2 |
| B4b | 1,5 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3, lech_do_cao 2 | 32,7 | 42,3 | 2,6 | 26,3 | 10,0 | 21,7 | 26,1 |
| B4b | 1,5 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3, lech_do_cao 1 | 38,8 | 36,4 | 3,7 | 53,1 | 0,0 | 83,5 | 35,9 |
| B4b | 2,0 | 7 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3 | 23,1 | 24,2 | 0,0 | 21,9 | 10,0 | 20,7 | 29,8 |
| B4b | 2,0 | 7 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3 | 19,7 | 13,7 | 2,3 | 22,9 | 0,0 | 76,8 | 32,2 |
| B4b | 2,0 | 10 | 90 | mil_vua | đủ giới hạn | **3/3** | bo_giai_loi 3, lech_do_cao 2 | 31,6 | 41,7 | 4,1 | 25,7 | 10,0 | 20,7 | 25,7 |
| B4b | 2,0 | 10 | 90 | mil_vua | bỏ hết, giữ trễ và SOC | **3/3** | ngoai_bao_bay 3 | 31,1 | 16,2 | 4,0 | 54,8 | 0,0 | 84,4 | 33,8 |

## Tái lập

- Code: commit [`6fc2efc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6fc2efca8e6061e282396b0d7e2b748834f3999e) <!-- tl -->
- Chạy lúc 2026-12-22 14:44 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 24 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
