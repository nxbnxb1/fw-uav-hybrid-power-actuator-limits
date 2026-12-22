# So sánh các phương án giữ độ cao và tốc độ (tạo bởi scripts/so_sanh_giu_do_cao.py)

Bộ A, khung 11 kg (16,65 kg), mức khó 2 và 3, 24 lần bay cho mỗi phương án và mỗi bản giới hạn. Kênh ngang giống nhau. Yêu cầu đặt trước: bỏ hết giới hạn linh kiện thì 0 lần thất bại.

## Bỏ hết giới hạn linh kiện

| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |
|---|---|---|---|---|---|---|---|---|---|
| BM (hiện tại) | **7** | độ cao 7 | 11,8; 59,9 | 3,0 | 1,3 | 11,8 | 0,00 | 0,00 | 22 |
| BM + bù rẽ | **0** | — | 3,9; 17,4 | 1,5 | 1,3 | 15,4 | 0,00 | 0,00 | 22 |
| BM + tích phân | **24** | góc tấn 24, độ cao 15, hướng 9 | 23,4; 40,6 | 7,1 | 2,0 | 37,8 | 44,31 | 7,16 | 49 |
| BM sửa (cả hai) | **24** | góc tấn 24, độ cao 8, hướng 10 | 17,9; 31,3 | 5,3 | 1,9 | 39,3 | 39,83 | 6,12 | 46 |
| TECS, hệ số PX4 | **7** | độ cao 7 | 10,7; 30,9 | 4,4 | 0,9 | 16,0 | 0,00 | 0,00 | 22 |
| TECS, chỉnh | **4** | góc tấn 2, độ cao 2 | 8,9; 22,2 | 2,8 | 1,1 | 20,1 | 2,64 | 0,00 | 24 |
| LQI | **0** | — | 5,4; 8,3 | 1,7 | 1,1 | 12,5 | 0,00 | 0,00 | 5 |

Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).

| Bài bay, mức | BM (hiện tại) | BM + bù rẽ | BM + tích phân | BM sửa (cả hai) | TECS, hệ số PX4 | TECS, chỉnh | LQI |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, 2 | 4,9 (2,5) | 4,0 (2,0) | 25,6 (17,6) | 20,5 (8,4) | 8,7 (1,1) | 6,8 (1,2) | 3,9 (1,0) |
| Rẽ hình chữ S, 3 | 12,1 (11,5) | 4,1 (2,7) | 29,0 (10,8) | 20,7 (8,5) | 8,0 (1,7) | 8,0 (2,0) | 4,4 (1,2) |
| Leo 90 m, 2 | 3,7 (2,9) | 3,5 (2,9) | 24,8 (8,6) | 18,4 (8,5) | 11,1 (7,4) | 8,1 (2,1) | 5,1 (4,9) |
| Leo 90 m, 3 | 9,4 (8,7) | 7,3 (8,7) | 25,4 (8,5) | 18,2 (8,5) | 20,6 (20,2) | 14,2 (11,1) | 7,2 (7,3) |
| Vừa rẽ vừa leo, 2 | 26,0 (25,4) | 3,3 (3,3) | 22,1 (9,5) | 21,2 (8,5) | 10,6 (7,4) | 9,2 (2,2) | 5,7 (5,2) |
| Vừa rẽ vừa leo, 3 | 58,9 (56,2) | 11,3 (11,2) | 21,0 (8,5) | 17,6 (8,5) | 20,8 (20,0) | 14,5 (11,9) | 7,8 (7,9) |

## Đủ giới hạn

| Phương án | Thất bại / 24 | Lý do | Lệch độ cao lớn nhất: trung vị; xấu nhất (m) | RMS độ cao (m) | RMS tốc độ (m/s) | Góc tấn lớn nhất (°) | Ngoài bao bay, xấu nhất (s) | Cánh lái độ cao ở giới hạn, xấu nhất (s) | Tốc độ cánh lái trung bình (°/s) |
|---|---|---|---|---|---|---|---|---|---|
| BM (hiện tại) | **9** | độ cao 9 | 12,4; 64,0 | 3,9 | 1,3 | 11,5 | 0,00 | 2,23 | 22 |
| BM + bù rẽ | **3** | độ cao 3 | 5,0; 33,1 | 1,7 | 1,3 | 12,6 | 0,00 | 5,91 | 21 |
| BM + tích phân | **15** | góc tấn 15, độ cao 4 | 10,2; 32,5 | 3,6 | 1,7 | 13,2 | 2,60 | 29,86 | 20 |
| BM sửa (cả hai) | **16** | góc tấn 16, độ cao 4 | 9,8; 30,6 | 3,4 | 1,7 | 13,3 | 2,83 | 30,65 | 20 |
| TECS, hệ số PX4 | **8** | độ cao 8 | 11,4; 32,0 | 4,5 | 1,0 | 13,3 | 0,00 | 8,99 | 21 |
| TECS, chỉnh | **3** | độ cao 3 | 9,6; 23,1 | 2,8 | 1,1 | 13,1 | 0,00 | 12,58 | 21 |
| LQI | **0** | — | 5,6; 10,7 | 1,8 | 1,1 | 13,7 | 0,00 | 6,67 | 5 |

Lệch độ cao lớn nhất theo bài bay [m]: trung vị 3 chuỗi gió (trong ngoặc: không gió).

| Bài bay, mức | BM (hiện tại) | BM + bù rẽ | BM + tích phân | BM sửa (cả hai) | TECS, hệ số PX4 | TECS, chỉnh | LQI |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S, 2 | 5,0 (2,5) | 3,8 (2,0) | 11,2 (5,2) | 12,2 (2,3) | 8,0 (1,1) | 8,5 (1,2) | 3,9 (1,0) |
| Rẽ hình chữ S, 3 | 11,8 (11,5) | 3,7 (2,8) | 8,4 (4,6) | 9,9 (4,4) | 7,7 (2,4) | 6,7 (2,8) | 4,4 (1,2) |
| Leo 90 m, 2 | 5,6 (2,9) | 5,2 (2,9) | 9,5 (5,1) | 8,1 (5,1) | 11,4 (7,4) | 8,8 (2,3) | 5,2 (4,9) |
| Leo 90 m, 3 | 20,5 (9,4) | 18,3 (9,4) | 17,2 (4,8) | 14,9 (4,8) | 21,7 (20,1) | 18,1 (12,9) | 7,2 (9,1) |
| Vừa rẽ vừa leo, 2 | 25,4 (25,4) | 5,0 (3,3) | 10,4 (6,0) | 9,9 (3,5) | 12,0 (7,4) | 9,8 (2,4) | 5,7 (5,2) |
| Vừa rẽ vừa leo, 3 | 59,7 (56,4) | 25,0 (19,5) | 31,9 (16,9) | 23,7 (13,0) | 21,0 (20,1) | 20,4 (15,6) | 9,3 (9,7) |


## Tái lập

- Code: commit [`e6b973c`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/e6b973c36d22aeb271148f69019f480e46a470da) <!-- tl -->
- Chạy lúc 2026-12-22 06:55 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50993220410) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 336 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
