# So sánh các phương án giữ độ cao và tốc độ (tạo bởi scripts/so_sanh_giu_do_cao.py)

Bộ A, bỏ hết giới hạn linh kiện, 16,65 kg. Mức khó 2 và 3, 24 lần bay cho mỗi phương án. Kênh ngang giống nhau. Yêu cầu đặt trước: bỏ hết giới hạn linh kiện thì 0 lần thất bại.

## Bỏ hết giới hạn linh kiện, 16,65 kg

| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |
|---|---|---|---|---|---|---|---|---|---|
| BM (hiện tại) | **7** | độ cao 7 | 12,0; 59,7 | 3,1 | 1,3 | 11,7 | 0,00 | 0,00 | 22 |
| BM + bù rẽ | **0** | — | 3,9; 17,2 | 1,5 | 1,3 | 15,3 | 0,00 | 0,00 | 22 |
| TECS, hệ số PX4 | **8** | độ cao 8 | 10,6; 34,6 | 4,4 | 0,9 | 15,4 | 0,00 | 0,00 | 21 |
| TECS, chỉnh | **3** | góc tấn 1, độ cao 2 | 8,9; 26,5 | 2,8 | 1,0 | 18,8 | 0,84 | 0,00 | 23 |
| TECS, chỉnh, không tích phân θ | **2** | độ cao 2 | 8,7; 24,5 | 3,1 | 1,0 | 12,4 | 0,00 | 0,00 | 21 |
| LQI | **0** | — | 5,7; 8,0 | 2,0 | 1,0 | 12,9 | 0,00 | 0,00 | 5 |

Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).

| Bài bay, mức | BM (hiện tại) | BM + bù rẽ | TECS, hệ số PX4 | TECS, chỉnh | TECS, chỉnh, không tích phân θ | LQI |
|---|---|---|---|---|---|---|
| Rẽ hình chữ S, 2 | 4,8 (2,5) | 3,8 (1,9) | 8,6 (1,0) | 6,7 (1,1) | 7,6 (1,3) | 5,9 (1,0) |
| Rẽ hình chữ S, 3 | 12,2 (11,8) | 4,1 (2,6) | 7,8 (1,8) | 7,8 (2,0) | 6,7 (1,1) | 4,2 (1,2) |
| Leo 90 m, 2 | 3,7 (2,9) | 3,5 (2,9) | 11,2 (7,4) | 8,3 (2,2) | 8,5 (3,0) | 5,7 (4,9) |
| Leo 90 m, 3 | 9,2 (8,7) | 7,1 (8,7) | 24,4 (24,0) | 16,4 (15,5) | 17,4 (15,8) | 7,2 (7,3) |
| Vừa rẽ vừa leo, 2 | 25,9 (25,4) | 3,3 (3,3) | 10,6 (7,3) | 9,4 (2,2) | 9,2 (3,3) | 5,7 (5,2) |
| Vừa rẽ vừa leo, 3 | 59,0 (56,2) | 11,4 (11,3) | 24,6 (23,8) | 17,2 (16,5) | 18,6 (16,5) | 7,4 (7,9) |


## Tái lập

- Code: commit [`6cb1774`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6cb1774456b5fb36c07f96797939a57a66554a6b) <!-- tl -->
- Chạy lúc 2026-12-22 15:59 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 144 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
