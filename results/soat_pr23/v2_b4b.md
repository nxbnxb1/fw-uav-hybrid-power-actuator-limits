# Soát PR #23, vòng 2: phép thử `b4b` (tạo bởi scripts/soat_pr23_v2.py)

| Phương pháp | k_R | Gió (m/s) | LQI | Biến thể | Thất bại | Lý do | Lệch ngang lớn nhất (m) | Cao hơn lệnh nhiều nhất (m) | Thấp hơn lệnh nhiều nhất (m) |
|---|---|---|---|---|---|---|---|---|---|
| B4b | 1,0 | 0 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **0/1** | — | 4,2 | 1,2 | 0,5 |
| B4b | 1,0 | 0 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **0/1** | — | 4,2 | 1,2 | 0,5 |
| B4b | 1,0 | 4 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **0/3** | — | 20,1 | 5,2 | 29,0 |
| B4b | 1,0 | 4 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **3/3** | ngoai_bao_bay 3 | 11,2 | 6,3 | 8,4 |
| B4b | 1,0 | 7 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **3/3** | lech_do_cao 3, ngoai_bao_bay 1 | 32,1 | 5,7 | 72,7 |
| B4b | 1,0 | 7 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **3/3** | ngoai_bao_bay 3, lech_do_cao 1 | 28,6 | 7,9 | 34,5 |
| B4b | 1,0 | 10 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **3/3** | ngoai_bao_bay 3, lech_do_cao 3 | 44,0 | 7,7 | 95,0 |
| B4b | 1,0 | 10 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **3/3** | ngoai_bao_bay 3, lech_do_cao 2 | 38,8 | 10,6 | 66,7 |
| B4b | 2,0 | 0 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **0/1** | — | 3,9 | 0,6 | 0,5 |
| B4b | 2,0 | 0 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **0/1** | — | 3,9 | 0,6 | 0,5 |
| B4b | 2,0 | 4 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **1/3** | lech_do_cao 1 | 18,6 | 3,3 | 30,6 |
| B4b | 2,0 | 4 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **1/3** | ngoai_bao_bay 1 | 11,1 | 3,7 | 10,8 |
| B4b | 2,0 | 7 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **1/3** | ngoai_bao_bay 1, lech_do_cao 1 | 26,5 | 5,2 | 43,8 |
| B4b | 2,0 | 7 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **3/3** | ngoai_bao_bay 3 | 19,7 | 5,3 | 13,7 |
| B4b | 2,0 | 10 | goc | đủ giới hạn (không dừng vì cờ bộ giải) | **3/3** | lech_do_cao 3, ngoai_bao_bay 1 | 39,9 | 6,1 | 56,3 |
| B4b | 2,0 | 10 | goc | bỏ hết, giữ trễ và SOC (không dừng vì cờ bộ giải) | **3/3** | ngoai_bao_bay 3 | 31,1 | 8,0 | 16,2 |

## Tái lập

- Code: commit [`bef5486`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/bef54863b6e85fdbc1e39f4649f5895856ba93e5) <!-- tl -->
- Chạy lúc 2026-12-22 14:58 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- dt = 0,01 s; tổng 40 lần bay
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
