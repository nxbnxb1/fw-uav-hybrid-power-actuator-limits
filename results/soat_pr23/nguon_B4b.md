# Soát PR #23: phép thử `nguon B4b` (tạo bởi scripts/soat_pr23.py)

Mỗi hàng gộp các chuỗi gió của cùng một cấu hình. Thất bại tính theo đúng tiêu chí của PR (sim/duong_bay.py).

| Phương pháp | k_R | Gió (m/s) | Hướng gió (°) | Gió rối | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Lệch độ cao lớn nhất (m) | Nghiêng ≥ 44° (s) | Ga ở trần (s) | Lỗi bộ giải (bước) | Hoàn thành (%) | Thời gian tính (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4b | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn | **3/3** | bo_giai_loi 3 | 16,4 | 29,2 | 0,0 | 0,0 | 10,0 | 23,7 | 40,7 |
| B4b | 1,0 | 4 | 90 | mil_nhe | chỉ bỏ giới hạn nguồn | **0/3** | — | 10,5 | 3,4 | 0,0 | 0,0 | 0,0 | 23,7 | 29,4 |
| B4b | 1,0 | 4 | 90 | mil_nhe | bỏ góc + tốc độ cánh lái | **3/3** | ngoai_bao_bay 3, lech_do_cao 1 | 19,0 | 212,1 | 0,0 | 0,0 | 0,0 | 23,7 | 52,5 |
| B4b | 1,0 | 4 | 90 | mil_nhe | đối chứng kiểu PR | **0/3** | — | 10,5 | 3,4 | 0,0 | 0,0 | 0,0 | 23,7 | 28,9 |
| B4b | 1,0 | 4 | 90 | mil_nhe | đủ giới hạn, SOC đầu 0,80 | **0/3** | — | 10,5 | 3,4 | 0,0 | 0,0 | 0,0 | 23,7 | 30,1 |

## Tái lập

- Code: commit [`6fc2efc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6fc2efca8e6061e282396b0d7e2b748834f3999e) <!-- tl -->
- Chạy lúc 2026-12-22 14:43 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 15 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
