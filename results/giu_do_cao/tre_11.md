# So sánh các phương án giữ độ cao và tốc độ (tạo bởi scripts/so_sanh_giu_do_cao.py)

Bộ A, đủ giới hạn, 16,65 kg, trễ servo 0,07 s. Mức khó 2 và 3, 24 lần bay cho mỗi phương án. Kênh ngang giống nhau. Yêu cầu đặt trước: bỏ hết giới hạn linh kiện thì 0 lần thất bại.

## Đủ giới hạn, 16,65 kg, trễ servo 0,07 s

| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |
|---|---|---|---|---|---|---|---|---|---|
| BM (hiện tại) | **9** | độ cao 9 | 12,6; 65,1 | 4,2 | 1,3 | 11,6 | 0,00 | 2,63 | 26 |
| BM + bù rẽ | **5** | độ cao 5 | 5,3; 34,0 | 1,8 | 1,3 | 12,6 | 0,00 | 6,21 | 26 |
| TECS, hệ số PX4 | **8** | độ cao 8 | 11,7; 35,8 | 4,6 | 0,9 | 13,2 | 0,00 | 9,64 | 24 |
| TECS, chỉnh | **5** | độ cao 5 | 9,9; 27,5 | 2,9 | 1,1 | 13,2 | 0,00 | 13,50 | 24 |
| TECS, chỉnh, không tích phân θ | **5** | độ cao 5 | 9,2; 25,0 | 3,3 | 1,1 | 12,2 | 0,00 | 4,39 | 25 |
| LQI | **0** | — | 5,7; 13,4 | 1,8 | 1,1 | 15,2 | 0,00 | 7,37 | 5 |

Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).

| Bài bay, mức | BM (hiện tại) | BM + bù rẽ | TECS, hệ số PX4 | TECS, chỉnh | TECS, chỉnh, không tích phân θ | LQI |
|---|---|---|---|---|---|---|
| Rẽ hình chữ S, 2 | 5,3 (2,5) | 4,0 (2,1) | 8,3 (1,0) | 7,9 (1,2) | 7,6 (1,3) | 3,9 (1,0) |
| Rẽ hình chữ S, 3 | 11,8 (12,1) | 3,8 (2,8) | 7,9 (2,5) | 7,0 (2,8) | 6,7 (1,2) | 4,4 (1,2) |
| Leo 90 m, 2 | 6,6 (2,9) | 6,1 (2,9) | 11,8 (7,4) | 9,4 (2,3) | 9,1 (3,3) | 5,4 (4,9) |
| Leo 90 m, 3 | 22,8 (11,9) | 20,9 (11,9) | 24,3 (24,0) | 20,0 (17,2) | 21,6 (17,1) | 7,5 (9,5) |
| Vừa rẽ vừa leo, 2 | 25,1 (25,7) | 6,1 (3,4) | 12,3 (7,3) | 10,3 (2,4) | 9,8 (3,7) | 5,7 (5,3) |
| Vừa rẽ vừa leo, 3 | 60,3 (57,5) | 27,3 (21,6) | 24,1 (24,1) | 23,2 (20,4) | 24,2 (20,3) | 9,4 (10,1) |


## Tái lập

- Code: commit [`a5117de`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/a5117de2e28fc39d9ceffa065b5b9afabdcc8874) <!-- tl -->
- Chạy lúc 2026-12-22 07:00 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50995209498) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 144 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
