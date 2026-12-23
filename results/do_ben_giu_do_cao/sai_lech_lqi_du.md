# Mô hình sai lệch: LQI, đủ giới hạn (tạo bởi scripts/do_ben_giu_do_cao.py)

Bộ A, 16,65 kg. 16 mẫu; hệ số nhân ngẫu nhiên đều trong ±: C_L_alpha 10 %, C_m_alpha 20 %, C_m_delta_e 20 %, C_m_q 20 %, C_D_p 20 %, C_T0 5 %, mass 5 %; k_J trong [1,0; 1,51]. Độ rộng khoảng là giả định của nhóm. Bộ lái chỉ biết mô hình danh định.

| | Thất bại | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Ga tối đa, xấu nhất (s) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, mức 2 | **0/16** | — | 5,5; 14,4 | 1,0 | 11,7 | 13,31 | 2,09 |
| Rẽ hình chữ S, mức 3 | **0/16** | — | 4,2; 14,3 | 1,0 | 13,1 | 9,54 | 2,66 |
| Leo 90 m, mức 2 | **0/16** | — | 5,7; 8,7 | 1,1 | 11,3 | 2,34 | 15,09 |
| Leo 90 m, mức 3 | **0/16** | — | 9,6; 19,5 | 1,6 | 13,4 | 10,88 | 21,17 |
| Vừa rẽ vừa leo, mức 2 | **2/16** | độ cao 2 | 7,0; 25,0 | 1,1 | 12,0 | 19,37 | 16,80 |
| Vừa rẽ vừa leo, mức 3 | **5/16** | độ cao 5 | 15,1; 46,5 | 1,5 | 16,0 | 17,04 | 21,05 |
| **Tất cả** | **7/96** | độ cao 7 | 6,3; 46,5 | 1,1 | 16,0 | 19,37 | 21,17 |

## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:59 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 96 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
