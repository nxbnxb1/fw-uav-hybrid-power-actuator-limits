# Soát PR #23, vòng 2: phép thử `vet` (tạo bởi scripts/soat_pr23_v2.py)

| Phương pháp | k_R | Gió (m/s) | LQI | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Cao hơn lệnh nhiều nhất (m) | Thấp hơn lệnh nhiều nhất (m) |
|---|---|---|---|---|---|---|---|---|---|
| B1 | 2,0 | 10 | goc | đủ giới hạn | **1/1** | lech_do_cao 1 | 27,3 | 9,8 | 67,5 |
| B1 | 2,0 | 10 | goc | bỏ hết, giữ trễ và SOC | **1/1** | ngoai_bao_bay 1, lech_do_cao 1 | 12,5 | 8,2 | 39,4 |
| B1 | 2,0 | 10 | loc | đủ giới hạn | **0/1** | — | 26,8 | 5,1 | 18,2 |
| B1 | 2,0 | 10 | loc | bỏ hết, giữ trễ và SOC | **0/1** | — | 20,9 | 4,7 | 5,2 |
| B1 | 1,0 | 7 | goc | đủ giới hạn | **1/1** | lech_do_cao 1 | 43,6 | 152,2 | 26,3 |
| B1 | 1,0 | 7 | goc | bỏ hết, giữ trễ và SOC | **0/1** | — | 34,3 | 12,7 | 10,5 |
| B1 | 1,0 | 7 | loc | đủ giới hạn | **0/1** | — | 49,9 | 4,0 | 6,4 |
| B1 | 1,0 | 7 | loc | bỏ hết, giữ trễ và SOC | **0/1** | — | 49,7 | 4,0 | 6,4 |
| B4b | 1,0 | 7 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **1/1** | lech_do_cao 1 | 24,0 | 4,6 | 42,0 |
| B4b | 1,0 | 7 | goc | đủ giới hạn | **1/1** | bo_giai_loi 1 | 17,9 | 1,0 | 18,4 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 14:54 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2
- dt = 0,01 s; tổng 10 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
