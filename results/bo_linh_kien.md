# So sánh bộ linh kiện và khối lượng (tạo bởi scripts/so_sanh_bo_linh_kien.py)

Lần chạy nhẹ để chọn bộ linh kiện ([docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 1, 6). Cùng bộ mốc BM (ωn = 9 rad/s, tự nâng để kp_θ không đổi dấu), cùng EMS ba vòng của bài 44, cùng chuỗi gió. Khung 8 kg là giả định của nhóm.

## 1. Trạng thái cân bằng ở 25 m/s

| Đại lượng | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|
| Khối lượng (kg) | 13,65 | 16,65 | 13,67 | 16,67 | 21,80 |
| Tải cánh (kg/m²) | 24,8 | 30,3 | 24,9 | 30,3 | 39,6 |
| Cánh lái độ cao, bay bằng (°) | −10,7 | −14,7 | −10,7 | −14,7 | −21,5 |
| Cánh lái độ cao, rẽ 30° (°) | −14,4 | −19,0 | −14,4 | −19,1 | −26,9 |
| Cánh lái độ cao, rẽ 45° (°), giới hạn 27,5 | −20,5 | −26,1 | −20,5 | −26,1 | −35,7 |
| Pin nhiên liệu, bay bằng (% định mức) | 59 | 64 | 95 | 102 | 129 |
| Pin nhiên liệu, rẽ 30° (%) | 63 | 69 | 100 | 110 | 144 |
| Pin nhiên liệu, rẽ 45° (%) | 69 | 79 | 111 | 126 | 174 |
| Leo lớn nhất chỉ bằng pin nhiên liệu (m/s) | 1,85 | 1,35 | 0,15 | — | — |
| Leo lớn nhất ở ga = 1 (m/s) | 4,80 | 3,75 | 4,80 | 3,70 | 2,55 |
| Dự trữ pha vòng chúc ngóc (°) | 59 | 60 | 59 | 60 | 60 |

## 2. Bay theo mức khó tăng dần

Mỗi ô: **số lần thất bại / 4** (1 lần không gió, 3 chuỗi gió MIL vừa); C = số lần chạm giới hạn cánh lái, N = số lần chạm giới hạn nguồn hoặc ga (cộng dồn quá 0,1 s).

| Bài bay | Mức | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|---|
| Rẽ hình chữ S | nghiêng 20° | **0/4**, C 0, N 2 | **0/4**, C 2, N 2 | **0/4**, C 0, N 2 | **0/4**, C 2, N 4 | **0/4**, C 4, N 4 |
| Rẽ hình chữ S | nghiêng 30° | **0/4**, C 1, N 2 | **0/4**, C 3, N 2 | **0/4**, C 1, N 2 | **0/4**, C 3, N 4 | **3/4**, C 4, N 4 |
| Rẽ hình chữ S | nghiêng 45° | **0/4**, C 2, N 2 | **0/4**, C 3, N 3 | **0/4**, C 2, N 3 | **0/4**, C 3, N 4 | **3/4**, C 4, N 4 |
| Leo 90 m | leo 1,5 m/s | **0/4**, C 0, N 3 | **0/4**, C 2, N 3 | **0/4**, C 0, N 4 | **0/4**, C 2, N 4 | **0/4**, C 4, N 4 |
| Leo 90 m | leo 3,0 m/s | **0/4**, C 0, N 3 | **0/4**, C 1, N 4 | **0/4**, C 0, N 4 | **0/4**, C 1, N 4 | **2/4**, C 4, N 4 |
| Leo 90 m | leo 4,5 m/s | **0/4**, C 0, N 4 | **2/4**, C 1, N 4 | **0/4**, C 0, N 4 | **2/4**, C 1, N 4 | **3/4**, C 4, N 4 |
| Vừa rẽ vừa leo | nghiêng 20°, leo 1,5 m/s | **0/4**, C 0, N 3 | **0/4**, C 1, N 3 | **0/4**, C 0, N 4 | **0/4**, C 1, N 4 | **2/4**, C 4, N 4 |
| Vừa rẽ vừa leo | nghiêng 30°, leo 3,0 m/s | **0/4**, C 1, N 4 | **3/4**, C 2, N 4 | **0/4**, C 1, N 4 | **3/4**, C 2, N 4 | **4/4**, C 4, N 4 |
| Vừa rẽ vừa leo | nghiêng 45°, leo 4,5 m/s | **4/4**, C 2, N 4 | **4/4**, C 3, N 4 | **4/4**, C 2, N 4 | **4/4**, C 3, N 4 | **4/4**, C 4, N 4 |

Thất bại khi: mất kiểm soát, hoặc lệch độ cao quá 20 m, hoặc sai hướng quá 15° ở 5 s cuối, hoặc góc tấn ngoài bao bay quá 0,5 s, hoặc nguồn không cấp đủ tải. Các ngưỡng do nhóm đặt trước khi chạy.

## 3. Thời gian ở giới hạn (s, trung vị 3 chuỗi gió; trong ngoặc: không gió)

| Bài bay | Mức | Đại lượng | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S | 1 | góc cánh lái độ cao | 0,0 (0,0) | 0,2 (0,0) | 0,0 (0,0) | 0,2 (0,0) | 27,8 (13,4) |
| Rẽ hình chữ S | 1 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 1 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 1 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 71,2 (90,0) | 79,1 (90,0) |
| Rẽ hình chữ S | 1 | lệch độ cao lớn nhất (m) | 4,7 (2,2) | 5,0 (2,2) | 4,8 (2,2) | 5,0 (2,2) | 13,5 (2,7) |
| Rẽ hình chữ S | 2 | góc cánh lái độ cao | 0,0 (0,0) | 0,7 (0,0) | 0,0 (0,0) | 0,7 (0,0) | 28,7 (19,2) |
| Rẽ hình chữ S | 2 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 2 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 2 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 75,4 (90,0) | 67,9 (90,0) |
| Rẽ hình chữ S | 2 | lệch độ cao lớn nhất (m) | 5,5 (3,2) | 4,8 (2,5) | 5,5 (3,2) | 4,8 (2,5) | 27,6 (11,4) |
| Rẽ hình chữ S | 3 | góc cánh lái độ cao | 0,0 (0,0) | 0,7 (0,0) | 0,0 (0,0) | 0,7 (0,0) | 29,6 (16,8) |
| Rẽ hình chữ S | 3 | cánh liệng (góc + tốc độ) | 0,3 (0,0) | 0,0 (0,0) | 0,3 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 3 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 3 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 1,6 (0,0) | 75,2 (75,1) | 81,0 (77,4) |
| Rẽ hình chữ S | 3 | lệch độ cao lớn nhất (m) | 7,2 (6,8) | 11,7 (11,8) | 7,2 (6,9) | 11,7 (11,9) | 21,2 (25,5) |
| Leo 90 m | 1 | góc cánh lái độ cao | 0,0 (0,0) | 0,1 (0,0) | 0,0 (0,0) | 0,1 (0,0) | 19,6 (2,2) |
| Leo 90 m | 1 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 1 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 1 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 2,6 (0,0) | 44,9 (46,5) | 90,0 (90,0) | 90,0 (90,0) |
| Leo 90 m | 1 | lệch độ cao lớn nhất (m) | 3,4 (2,2) | 3,4 (1,9) | 3,5 (2,2) | 3,4 (1,9) | 10,4 (1,8) |
| Leo 90 m | 2 | góc cánh lái độ cao | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 22,5 (6,4) |
| Leo 90 m | 2 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 2 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 2 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (29,4) | 47,9 (50,0) | 90,0 (90,0) | 90,0 (90,0) |
| Leo 90 m | 2 | lệch độ cao lớn nhất (m) | 3,6 (2,4) | 6,3 (2,9) | 3,6 (2,4) | 6,4 (2,9) | 26,7 (7,9) |
| Leo 90 m | 3 | góc cánh lái độ cao | 0,0 (0,0) | 0,1 (0,0) | 0,0 (0,0) | 0,1 (0,0) | 22,7 (6,5) |
| Leo 90 m | 3 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 3 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 3 | pin nhiên liệu ở mức tối đa | 0,0 (5,0) | 34,6 (30,8) | 49,6 (50,3) | 90,0 (90,0) | 90,0 (90,0) |
| Leo 90 m | 3 | lệch độ cao lớn nhất (m) | 8,6 (5,2) | 22,2 (11,9) | 8,7 (5,2) | 22,2 (12,0) | 46,1 (36,6) |
| Vừa rẽ vừa leo | 1 | góc cánh lái độ cao | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 26,5 (2,6) |
| Vừa rẽ vừa leo | 1 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 1 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 1 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 2,5 (0,0) | 43,9 (46,8) | 90,0 (90,0) | 90,0 (90,0) |
| Vừa rẽ vừa leo | 1 | lệch độ cao lớn nhất (m) | 4,2 (2,2) | 3,4 (1,9) | 4,2 (2,2) | 3,3 (1,9) | 21,1 (2,2) |
| Vừa rẽ vừa leo | 2 | góc cánh lái độ cao | 0,0 (0,0) | 0,1 (0,0) | 0,0 (0,0) | 0,2 (0,0) | 28,4 (12,7) |
| Vừa rẽ vừa leo | 2 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 2 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 2 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 23,1 (29,5) | 46,1 (48,6) | 90,0 (90,0) | 90,0 (90,0) |
| Vừa rẽ vừa leo | 2 | lệch độ cao lớn nhất (m) | 17,1 (12,8) | 25,5 (25,4) | 17,1 (12,9) | 25,5 (25,5) | 80,4 (53,6) |
| Vừa rẽ vừa leo | 3 | góc cánh lái độ cao | 0,0 (0,0) | 0,2 (0,0) | 0,0 (0,0) | 0,2 (0,0) | 27,4 (11,1) |
| Vừa rẽ vừa leo | 3 | cánh liệng (góc + tốc độ) | 0,3 (0,0) | 0,0 (0,0) | 0,3 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 3 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 3 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 24,0 (28,3) | 42,2 (43,2) | 90,0 (90,0) | 82,8 (90,0) |
| Vừa rẽ vừa leo | 3 | lệch độ cao lớn nhất (m) | 50,2 (44,1) | 59,8 (57,1) | 50,2 (44,1) | 59,8 (57,2) | 104,8 (93,9) |

## 4. Đối chiếu tiêu chí (đặt trước khi chạy)

1. **Còn dư khi bay thường:** bay bằng và rẽ 30° dùng không quá 80 % cánh lái độ cao và 80 % pin nhiên liệu.
2. **Mức dễ nhất, không gió, không chạm giới hạn cánh lái hay nguồn.**
3. **Khó dần thì chạm cả hai loại giới hạn:** có lần chạm cánh lái và có lần chạm nguồn ở mức khó nhất.

| | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|
| Tiêu chí 1 | đạt | đạt | **không** | **không** | **không** |
| Tiêu chí 2 | đạt | đạt | **không** | **không** | **không** |
| Tiêu chí 3 | đạt | đạt | đạt | đạt | đạt |
| Thất bại, mọi mức | 4/36 | 9/36 | 4/36 | 9/36 | 21/36 |

Vượt mức hỏng theo datasheet: không lần nào.

Giới hạn của phép so: một bộ điều khiển, 3 chuỗi gió, chưa quét siêu tham số; chỉ dùng để chọn bộ linh kiện.

## Tái lập

- Code: commit [`a5117de`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/a5117de2e28fc39d9ceffa065b5b9afabdcc8874) <!-- tl -->
- Chạy lúc 2026-12-22 07:02 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50995209498) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua (Dryden, V = 25 m/s, h_ref mặc định)
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 180 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
