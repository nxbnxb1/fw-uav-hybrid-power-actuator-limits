# Mô hình sai lệch: LQI, bỏ hết giới hạn linh kiện (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. 16 mẫu; hệ số nhân ngẫu nhiên đều trong ±: C_L_alpha 10 %, C_m_alpha 20 %, C_m_delta_e 20 %, C_m_q 20 %, C_D_p 20 %, C_T0 5 %, mass 5 %; k_J trong [1,0; 1,51]. Độ rộng khoảng là giả định của nhóm. Bộ lái chỉ biết mô hình danh định.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, mức 2 | **0/16** | — | 4,0; 6,2 | 1,0 | 12,1 | 0,00 | 2,62 |
| Rẽ hình chữ S, mức 3 | **0/16** | — | 3,4; 5,5 | 1,0 | 13,9 | 0,00 | 3,00 |
| Leo 90 m, mức 2 | **0/16** | — | 5,7; 7,8 | 1,0 | 10,5 | 0,00 | 11,58 |
| Leo 90 m, mức 3 | **0/16** | — | 7,5; 10,1 | 1,0 | 10,9 | 0,00 | 15,06 |
| Vừa rẽ vừa leo, mức 2 | **0/16** | — | 5,9; 7,1 | 1,0 | 11,9 | 0,00 | 12,26 |
| Vừa rẽ vừa leo, mức 3 | **0/16** | — | 7,5; 9,5 | 1,0 | 13,6 | 0,00 | 14,65 |
| **Tất cả** | **0/96** | — | 5,8; 10,1 | 1,0 | 13,9 | 0,00 | 15,06 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 16:02 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 96 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
