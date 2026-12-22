# Mô hình sai lệch: BM + bù rẽ, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. 16 mẫu; hệ số nhân ngẫu nhiên đều trong ±: C_L_alpha 10 %, C_m_alpha 20 %, C_m_delta_e 20 %, C_m_q 20 %, C_D_p 20 %, C_T0 5 %, mass 5 %; k_J trong [1,0; 1,51]. Độ rộng khoảng là giả định của nhóm. Bộ lái chỉ biết mô hình danh định.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, mức 2 | **1/16** | độ cao 1 | 4,3; 32,4 | 1,2 | 12,4 | 21,32 | 0,75 |
| Rẽ hình chữ S, mức 3 | **1/16** | độ cao 1 | 4,3; 27,1 | 1,3 | 12,4 | 18,81 | 0,63 |
| Leo 90 m, mức 2 | **1/16** | độ cao 1 | 8,6; 22,5 | 1,3 | 12,0 | 8,23 | 2,84 |
| Leo 90 m, mức 3 | **7/16** | độ cao 7 | 18,5; 47,9 | 1,4 | 12,0 | 8,37 | 4,30 |
| Vừa rẽ vừa leo, mức 2 | **4/16** | độ cao 4 | 10,2; 83,7 | 1,3 | 12,5 | 19,23 | 2,85 |
| Vừa rẽ vừa leo, mức 3 | **11/16** | độ cao 11 | 34,0; 104,4 | 1,4 | 14,2 | 15,33 | 4,58 |
| **Tất cả** | **25/96** | độ cao 25 | 11,2; 104,4 | 1,3 | 14,2 | 21,32 | 4,58 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:15 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 96 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
