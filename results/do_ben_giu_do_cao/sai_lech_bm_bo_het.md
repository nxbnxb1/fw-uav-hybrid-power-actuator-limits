# Mô hình sai lệch: BM + bù rẽ, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. 16 mẫu; hệ số nhân ngẫu nhiên đều trong ±: C_L_alpha 10 %, C_m_alpha 20 %, C_m_delta_e 20 %, C_m_q 20 %, C_D_p 20 %, C_T0 5 %, mass 5 %; k_J trong [1,0; 1,51]. Độ rộng khoảng là giả định của nhóm. Bộ lái chỉ biết mô hình danh định.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, mức 2 | **0/16** | — | 3,7; 5,9 | 1,2 | 13,4 | 0,00 | 3,96 |
| Rẽ hình chữ S, mức 3 | **0/16** | — | 3,8; 5,9 | 1,2 | 14,2 | 0,00 | 5,50 |
| Leo 90 m, mức 2 | **1/16** | độ cao 1 | 7,5; 20,1 | 1,2 | 11,8 | 0,00 | 13,88 |
| Leo 90 m, mức 3 | **4/16** | độ cao 4 | 15,5; 45,0 | 1,4 | 11,8 | 0,00 | 16,09 |
| Vừa rẽ vừa leo, mức 2 | **1/16** | độ cao 1 | 6,5; 21,1 | 1,3 | 12,6 | 0,00 | 15,43 |
| Vừa rẽ vừa leo, mức 3 | **5/16** | độ cao 5 | 15,0; 44,7 | 1,4 | 14,8 | 0,00 | 17,95 |
| **Tất cả** | **11/96** | độ cao 11 | 5,8; 45,0 | 1,3 | 14,8 | 0,00 | 17,95 |

## Tái lập

- Code: commit [`5c7436a`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/5c7436ac6918baefd9a2e5a7596f13d67674ce19) <!-- tl -->
- Chạy lúc 2026-12-22 07:16 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50997893042) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 96 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
