# So sánh các phương án giữ độ cao và tốc độ (tạo bởi scripts/so_sanh_giu_do_cao.py)

Bộ A, đủ giới hạn, 13,65 kg. Mức khó 2 và 3, 24 lần bay cho mỗi phương án. Kênh ngang giống nhau. Yêu cầu đặt trước: bỏ hết giới hạn linh kiện thì 0 lần thất bại.

## Đủ giới hạn, 13,65 kg

| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |
|---|---|---|---|---|---|---|---|---|---|
| BM (hiện tại) | **4** | độ cao 4 | 7,1; 50,6 | 2,1 | 1,2 | 10,2 | 0,00 | 0,00 | 23 |
| BM + bù rẽ | **0** | — | 4,0; 16,6 | 1,4 | 1,2 | 11,7 | 0,00 | 2,73 | 23 |
| TECS, hệ số PX4 | **1** | độ cao 1 | 10,6; 20,2 | 4,3 | 0,8 | 12,0 | 0,00 | 2,16 | 21 |
| TECS, chỉnh | **0** | — | 7,6; 12,2 | 2,5 | 1,0 | 12,4 | 0,31 | 6,18 | 22 |
| TECS, chỉnh, không tích phân θ | **0** | — | 7,4; 10,9 | 2,5 | 1,0 | 10,3 | 0,00 | 0,24 | 21 |
| LQI | **0** | — | 5,2; 8,4 | 1,6 | 1,1 | 11,4 | 0,00 | 0,03 | 5 |

Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).

| Bài bay, mức | BM (hiện tại) | BM + bù rẽ | TECS, hệ số PX4 | TECS, chỉnh | TECS, chỉnh, không tích phân θ | LQI |
|---|---|---|---|---|---|---|
| Rẽ hình chữ S, 2 | 5,5 (3,2) | 3,6 (2,1) | 7,9 (1,0) | 7,8 (1,1) | 7,4 (1,2) | 3,5 (1,0) |
| Rẽ hình chữ S, 3 | 7,2 (6,8) | 3,7 (2,2) | 6,8 (1,7) | 6,6 (1,8) | 6,6 (1,0) | 4,0 (1,1) |
| Leo 90 m, 2 | 3,6 (2,4) | 3,5 (2,4) | 11,2 (7,5) | 7,6 (2,1) | 7,3 (3,0) | 4,8 (4,7) |
| Leo 90 m, 3 | 8,6 (5,2) | 7,6 (5,2) | 15,5 (10,8) | 8,8 (3,8) | 8,9 (5,4) | 6,8 (7,0) |
| Vừa rẽ vừa leo, 2 | 17,1 (12,8) | 4,7 (2,7) | 10,3 (7,4) | 7,9 (2,2) | 7,7 (3,3) | 5,5 (5,1) |
| Vừa rẽ vừa leo, 3 | 50,2 (44,1) | 10,9 (6,9) | 15,0 (10,6) | 9,4 (4,2) | 10,3 (6,6) | 7,8 (7,8) |


## Tái lập

- Code: commit [`a5117de`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/a5117de2e28fc39d9ceffa065b5b9afabdcc8874) <!-- tl -->
- Chạy lúc 2026-12-22 07:00 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50995209498) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 144 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
