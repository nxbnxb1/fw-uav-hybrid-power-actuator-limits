# Mô hình sai lệch: LQI, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. 16 mẫu; hệ số nhân ngẫu nhiên đều trong ±: C_L_alpha 10 %, C_m_alpha 20 %, C_m_delta_e 20 %, C_m_q 20 %, C_D_p 20 %, C_T0 5 %, mass 5 %; k_J trong [1,0; 1,51]. Độ rộng khoảng là giả định của nhóm. Bộ lái chỉ biết mô hình danh định.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, mức 2 | **0/16** | — | 4,8; 12,3 | 1,0 | 11,2 | 12,24 | 2,18 |
| Rẽ hình chữ S, mức 3 | **0/16** | — | 4,2; 13,0 | 1,0 | 13,2 | 9,61 | 2,26 |
| Leo 90 m, mức 2 | **0/16** | — | 5,6; 8,7 | 1,1 | 11,3 | 1,67 | 14,47 |
| Leo 90 m, mức 3 | **0/16** | — | 8,4; 16,9 | 1,5 | 13,2 | 10,99 | 20,43 |
| Vừa rẽ vừa leo, mức 2 | **1/16** | độ cao 1 | 6,6; 20,6 | 1,1 | 11,9 | 18,43 | 18,13 |
| Vừa rẽ vừa leo, mức 3 | **5/16** | độ cao 5 | 13,9; 44,3 | 1,6 | 16,6 | 14,07 | 20,78 |
| **Tất cả** | **6/96** | độ cao 6 | 6,4; 44,3 | 1,1 | 16,6 | 18,43 | 20,78 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 96 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
