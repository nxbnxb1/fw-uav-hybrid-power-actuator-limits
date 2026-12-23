# Soát PR #23: phép thử `nguon B1,B3,B2,B4a` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 1,8 | 60,9 | 0,0 | 0,0 | 0,0 | 23,7 | 22,9 |
| B1 | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,5 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 13,8 |
| B1 | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 9,9 | 167,0 | 0,0 | 0,0 | 0,0 | 23,7 | 23,1 |
| B1 | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,5 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 13,7 |
| B1 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,5 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 14,4 |
| B3 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 2,6 | 60,9 | 0,0 | 0,0 | 0,0 | 23,7 | 23,2 |
| B3 | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,7 | 3,1 | 0,0 | 0,0 | 0,0 | 23,7 | 14,1 |
| B3 | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 8,5 | 166,8 | 0,0 | 0,0 | 0,0 | 23,7 | 23,1 |
| B3 | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,7 | 3,1 | 0,0 | 0,0 | 0,0 | 23,7 | 14,3 |
| B3 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,7 | 3,1 | 0,0 | 0,0 | 0,0 | 23,7 | 14,9 |
| B2 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 1,9 | 60,9 | 0,0 | 0,0 | 0,0 | 23,7 | 22,6 |
| B2 | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,6 | 3,0 | 0,0 | 0,0 | 0,0 | 23,7 | 13,4 |
| B2 | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 6,2 | 167,9 | 0,0 | 0,0 | 0,0 | 23,7 | 22,9 |
| B2 | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,8 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 13,5 |
| B2 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,6 | 3,0 | 0,0 | 0,0 | 0,0 | 23,7 | 14,5 |
| B4a | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 2,5 | 63,1 | 0,0 | 0,0 | 0,0 | 23,7 | 27,6 |
| B4a | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,1 | 4,9 | 0,0 | 0,2 | 0,0 | 23,7 | 18,9 |
| B4a | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 6,2 | 152,2 | 0,0 | 0,0 | 0,0 | 23,7 | 27,5 |
| B4a | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,0 | 4,8 | 0,0 | 0,4 | 0,0 | 23,7 | 18,7 |
| B4a | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,1 | 4,9 | 0,0 | 0,2 | 0,0 | 23,7 | 19,5 |

## Tái lập

- Code: commit [`6fc2efc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6fc2efca8e6061e282396b0d7e2b748834f3999e) <!-- tl -->
- Chạy lúc 2026-12-22 14:46 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 60 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
