# Soát PR #23: phép thử `nguon B1,B3,B2,B4a` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 1,8 | 61,7 | 0,0 | 0,0 | 0,0 | 23,7 | 34,8 |
| B1 | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,7 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 20,9 |
| B1 | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 9,9 | 171,6 | 0,0 | 0,0 | 0,0 | 23,7 | 35,2 |
| B1 | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,8 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 21,1 |
| B1 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,7 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 22,3 |
| B3 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 2,6 | 61,7 | 0,0 | 0,0 | 0,0 | 23,7 | 36,1 |
| B3 | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,9 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 21,7 |
| B3 | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 8,2 | 171,9 | 0,0 | 0,0 | 0,0 | 23,7 | 35,8 |
| B3 | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,9 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 21,5 |
| B3 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,9 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 22,8 |
| B2 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 2,0 | 61,7 | 0,0 | 0,0 | 0,0 | 23,7 | 36,3 |
| B2 | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,5 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 21,5 |
| B2 | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 5,9 | 162,7 | 0,0 | 0,0 | 0,0 | 23,7 | 36,1 |
| B2 | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,7 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 21,0 |
| B2 | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,5 | 2,9 | 0,0 | 0,0 | 0,0 | 23,7 | 22,3 |
| B4a | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | ngoai_bao_bay 1, lech_do_cao 3 | 2,2 | 62,9 | 0,0 | 0,0 | 0,0 | 23,7 | 42,4 |
| B4a | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 1,1 | 4,2 | 0,0 | 0,1 | 0,0 | 23,7 | 29,2 |
| B4a | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 28,8 | 194,6 | 2,5 | 0,0 | 0,0 | 23,7 | 42,2 |
| B4a | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 1,2 | 4,2 | 0,0 | 0,2 | 0,0 | 23,7 | 28,7 |
| B4a | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 1,1 | 4,2 | 0,0 | 0,1 | 0,0 | 23,7 | 30,0 |

## Tái lập

- Code: commit [`c428375`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/c42837508768f50db25fddf71010768cb3da2a6f) <!-- tl -->
- Chạy lúc 2026-12-23 06:40 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51266550534) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 60 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
