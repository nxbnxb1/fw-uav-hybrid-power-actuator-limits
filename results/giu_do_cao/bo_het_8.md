# So sánh các phương án giữ độ cao và tốc độ (tạo bởi scripts/so_sanh_giu_do_cao.py)

Bộ A, bỏ hết giới hạn linh kiện, 13,65 kg. Mức khó 2 và 3, 24 lần bay cho mỗi phương án. Kênh ngang giống nhau. Yêu cầu đặt trước: bỏ hết giới hạn linh kiện thì 0 lần thất bại.

## Bỏ hết giới hạn linh kiện, 13,65 kg

| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |
|---|---|---|---|---|---|---|---|---|---|
| BM (hiện tại) | **4** | độ cao 4 | 7,0; 50,6 | 2,0 | 1,2 | 10,3 | 0,00 | 0,00 | 23 |
| BM + bù rẽ | **0** | — | 3,8; 11,1 | 1,4 | 1,2 | 12,4 | 0,00 | 0,00 | 23 |
| TECS, hệ số PX4 | **0** | — | 10,5; 19,5 | 4,3 | 0,8 | 14,9 | 0,00 | 0,00 | 22 |
| TECS, chỉnh | **3** | góc tấn 3 | 6,9; 12,1 | 2,4 | 0,9 | 19,1 | 3,40 | 0,00 | 23 |
| TECS, chỉnh, không tích phân θ | **0** | — | 6,6; 11,5 | 2,5 | 1,0 | 10,1 | 0,00 | 0,00 | 21 |
| LQI | **0** | — | 5,4; 8,1 | 1,8 | 1,0 | 10,6 | 0,00 | 0,00 | 5 |

Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).

| Bài bay, mức | BM (hiện tại) | BM + bù rẽ | TECS, hệ số PX4 | TECS, chỉnh | TECS, chỉnh, không tích phân θ | LQI |
|---|---|---|---|---|---|---|
| Rẽ hình chữ S, 2 | 5,5 (3,2) | 3,6 (2,1) | 7,8 (1,0) | 7,8 (1,1) | 7,4 (1,2) | 5,4 (1,0) |
| Rẽ hình chữ S, 3 | 7,1 (6,8) | 3,7 (2,2) | 6,8 (1,7) | 6,4 (1,8) | 6,6 (1,0) | 3,7 (1,1) |
| Leo 90 m, 2 | 3,6 (2,4) | 3,5 (2,4) | 11,2 (7,5) | 7,5 (2,0) | 7,1 (2,8) | 5,4 (4,7) |
| Leo 90 m, 3 | 5,1 (5,2) | 5,0 (5,2) | 14,7 (10,9) | 9,1 (3,6) | 8,3 (4,9) | 6,8 (7,0) |
| Vừa rẽ vừa leo, 2 | 15,2 (12,8) | 4,7 (2,7) | 10,4 (7,4) | 7,7 (2,1) | 7,4 (3,2) | 5,4 (5,1) |
| Vừa rẽ vừa leo, 3 | 44,3 (44,1) | 8,7 (6,8) | 14,0 (10,5) | 8,0 (4,0) | 7,5 (5,9) | 7,1 (7,8) |


## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:59 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 144 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
