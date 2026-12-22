# So sánh bộ linh kiện và khối lượng (tạo bởi scripts/so_sanh_bo_linh_kien.py)

Lần chạy nhẹ để chọn bộ linh kiện ([docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 1, 6). Cùng bộ mốc BM (ωn = 9 rad/s, tự nâng để kp_θ không đổi dấu), cùng EMS ba vòng của bài 44, cùng chuỗi gió. Khung 8 kg là giả định của nhóm.

## 1. Trạng thái cân bằng ở 25 m/s

| Đại lượng | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|
| Khối lượng (kg) | 13,65 | 16,65 | 13,67 | 16,67 | 20,72 |
| Tải cánh (kg/m²) | 24,8 | 30,3 | 24,9 | 30,3 | 37,7 |
| Cánh lái độ cao, bay bằng (°) | −10,7 | −14,7 | −10,7 | −14,7 | −20,1 |
| Cánh lái độ cao, rẽ 30° (°) | −14,4 | −19,1 | −14,4 | −19,1 | −25,3 |
| Cánh lái độ cao, rẽ 45° (°), giới hạn 27,5 | −20,5 | −26,2 | −20,5 | −26,2 | −33,8 |
| Pin nhiên liệu, bay bằng (% định mức) | 55 | 58 | 88 | 93 | 105 |
| Pin nhiên liệu, rẽ 30° (%) | 57 | 61 | 91 | 98 | 114 |
| Pin nhiên liệu, rẽ 45° (%) | 61 | 68 | 98 | 109 | 134 |
| Leo lớn nhất chỉ bằng pin nhiên liệu (m/s) | 2,05 | 1,55 | 0,35 | 0,15 | — |
| Leo lớn nhất ở ga = 1 (m/s) | 5,00 | 3,95 | 5,00 | 3,95 | 3,00 |
| Dự trữ pha vòng chúc ngóc (°) | 59 | 60 | 59 | 60 | 60 |

## 2. Bay theo mức khó tăng dần

Mỗi ô: **số lần thất bại / 4** (1 lần không gió, 3 chuỗi gió MIL vừa); C = số lần chạm giới hạn cánh lái, N = số lần chạm giới hạn nguồn hoặc ga (cộng dồn quá 0,1 s).

| Bài bay | Mức | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|---|
| Rẽ hình chữ S | nghiêng 20° | **0/4**, C 0, N 1 | **0/4**, C 3, N 2 | **0/4**, C 0, N 1 | **0/4**, C 3, N 2 | **0/4**, C 4, N 4 |
| Rẽ hình chữ S | nghiêng 30° | **0/4**, C 1, N 1 | **0/4**, C 3, N 2 | **0/4**, C 1, N 1 | **0/4**, C 3, N 2 | **1/4**, C 4, N 4 |
| Rẽ hình chữ S | nghiêng 45° | **0/4**, C 2, N 1 | **0/4**, C 3, N 2 | **0/4**, C 2, N 1 | **0/4**, C 3, N 3 | **2/4**, C 4, N 4 |
| Leo 90 m | leo 1,5 m/s | **0/4**, C 0, N 3 | **0/4**, C 2, N 3 | **0/4**, C 0, N 4 | **0/4**, C 2, N 4 | **0/4**, C 4, N 4 |
| Leo 90 m | leo 3,0 m/s | **0/4**, C 0, N 3 | **0/4**, C 0, N 4 | **0/4**, C 0, N 4 | **0/4**, C 0, N 4 | **1/4**, C 4, N 4 |
| Leo 90 m | leo 4,5 m/s | **0/4**, C 0, N 4 | **2/4**, C 0, N 4 | **0/4**, C 0, N 4 | **2/4**, C 0, N 4 | **3/4**, C 4, N 4 |
| Vừa rẽ vừa leo | nghiêng 20°, leo 1,5 m/s | **0/4**, C 0, N 2 | **0/4**, C 1, N 3 | **0/4**, C 0, N 4 | **0/4**, C 1, N 4 | **0/4**, C 4, N 4 |
| Vừa rẽ vừa leo | nghiêng 30°, leo 3,0 m/s | **0/4**, C 1, N 4 | **3/4**, C 2, N 4 | **0/4**, C 1, N 4 | **3/4**, C 2, N 4 | **4/4**, C 4, N 4 |
| Vừa rẽ vừa leo | nghiêng 45°, leo 4,5 m/s | **4/4**, C 2, N 4 | **4/4**, C 3, N 4 | **4/4**, C 2, N 4 | **4/4**, C 3, N 4 | **4/4**, C 4, N 4 |

Thất bại khi: mất kiểm soát, hoặc lệch độ cao quá 20 m, hoặc sai hướng quá 15° ở 5 s cuối, hoặc góc tấn ngoài bao bay quá 0,5 s, hoặc nguồn không cấp đủ tải. Các ngưỡng do nhóm đặt trước khi chạy.

## 3. Thời gian ở giới hạn (s, trung vị 3 chuỗi gió; trong ngoặc: không gió)

| Bài bay | Mức | Đại lượng | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|---|---|
| Rẽ hình chữ S | 1 | góc cánh lái độ cao | 0,0 (0,0) | 0,2 (0,0) | 0,0 (0,0) | 0,2 (0,0) | 18,1 (1,9) |
| Rẽ hình chữ S | 1 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 1 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 1 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 48,1 (90,0) |
| Rẽ hình chữ S | 1 | lệch độ cao lớn nhất (m) | 4,8 (2,2) | 5,1 (2,2) | 4,8 (2,2) | 5,1 (2,2) | 7,5 (2,4) |
| Rẽ hình chữ S | 2 | góc cánh lái độ cao | 0,0 (0,0) | 0,7 (0,0) | 0,0 (0,0) | 0,7 (0,0) | 17,8 (3,8) |
| Rẽ hình chữ S | 2 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 2 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 2 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 55,9 (90,0) |
| Rẽ hình chữ S | 2 | lệch độ cao lớn nhất (m) | 5,6 (3,2) | 5,0 (2,5) | 5,6 (3,2) | 5,0 (2,5) | 20,0 (4,7) |
| Rẽ hình chữ S | 3 | góc cánh lái độ cao | 0,0 (0,0) | 0,6 (0,0) | 0,0 (0,0) | 0,6 (0,0) | 17,3 (7,0) |
| Rẽ hình chữ S | 3 | cánh liệng (góc + tốc độ) | 0,3 (0,0) | 0,0 (0,0) | 0,3 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 3 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Rẽ hình chữ S | 3 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 2,6 (0,0) | 50,0 (68,7) |
| Rẽ hình chữ S | 3 | lệch độ cao lớn nhất (m) | 6,9 (6,6) | 11,8 (11,5) | 6,9 (6,6) | 11,7 (11,6) | 14,1 (20,0) |
| Leo 90 m | 1 | góc cánh lái độ cao | 0,0 (0,0) | 0,1 (0,0) | 0,0 (0,0) | 0,1 (0,0) | 9,1 (1,2) |
| Leo 90 m | 1 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 1 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 1 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 17,6 (31,2) | 37,3 (44,9) | 90,0 (90,0) |
| Leo 90 m | 1 | lệch độ cao lớn nhất (m) | 3,4 (2,3) | 3,4 (2,0) | 3,4 (2,3) | 3,4 (1,9) | 8,0 (2,7) |
| Leo 90 m | 2 | góc cánh lái độ cao | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 11,4 (1,7) |
| Leo 90 m | 2 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 2 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 2 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (12,8) | 39,8 (42,7) | 45,7 (48,1) | 90,0 (90,0) |
| Leo 90 m | 2 | lệch độ cao lớn nhất (m) | 3,6 (2,4) | 5,6 (2,9) | 3,6 (2,4) | 5,6 (2,9) | 19,6 (4,2) |
| Leo 90 m | 3 | góc cánh lái độ cao | 0,0 (0,0) | 0,1 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 11,6 (1,0) |
| Leo 90 m | 3 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 3 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Leo 90 m | 3 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (18,0) | 42,3 (44,2) | 48,0 (48,2) | 90,0 (90,0) |
| Leo 90 m | 3 | lệch độ cao lớn nhất (m) | 7,9 (5,1) | 20,5 (9,4) | 8,0 (5,1) | 20,5 (9,5) | 38,1 (29,3) |
| Vừa rẽ vừa leo | 1 | góc cánh lái độ cao | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 12,0 (1,1) |
| Vừa rẽ vừa leo | 1 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 1 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 1 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (0,0) | 17,0 (32,3) | 37,6 (45,1) | 90,0 (90,0) |
| Vừa rẽ vừa leo | 1 | lệch độ cao lớn nhất (m) | 4,4 (2,2) | 3,4 (2,0) | 4,4 (2,2) | 3,4 (1,9) | 13,3 (2,7) |
| Vừa rẽ vừa leo | 2 | góc cánh lái độ cao | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 14,1 (0,8) |
| Vừa rẽ vừa leo | 2 | cánh liệng (góc + tốc độ) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 2 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 2 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (16,4) | 36,8 (39,5) | 41,1 (44,5) | 74,1 (90,0) |
| Vừa rẽ vừa leo | 2 | lệch độ cao lớn nhất (m) | 16,7 (12,8) | 25,4 (25,4) | 16,8 (12,8) | 25,5 (25,4) | 56,4 (41,1) |
| Vừa rẽ vừa leo | 3 | góc cánh lái độ cao | 0,0 (0,0) | 0,2 (0,0) | 0,0 (0,0) | 0,2 (0,0) | 14,9 (5,9) |
| Vừa rẽ vừa leo | 3 | cánh liệng (góc + tốc độ) | 0,3 (0,0) | 0,0 (0,0) | 0,3 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 3 | ga bị nguồn cắt | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) | 0,0 (0,0) |
| Vừa rẽ vừa leo | 3 | pin nhiên liệu ở mức tối đa | 0,0 (0,0) | 0,0 (23,8) | 35,6 (36,4) | 37,2 (38,6) | 72,0 (75,0) |
| Vừa rẽ vừa leo | 3 | lệch độ cao lớn nhất (m) | 49,5 (43,9) | 59,7 (56,4) | 49,6 (43,9) | 59,8 (56,5) | 85,0 (81,9) |

## 4. Đối chiếu tiêu chí (đặt trước khi chạy)

1. **Còn dư khi bay thường:** bay bằng và rẽ 30° dùng không quá 80 % cánh lái độ cao và 80 % pin nhiên liệu.
2. **Mức dễ nhất, không gió, không chạm giới hạn cánh lái hay nguồn.**
3. **Khó dần thì chạm cả hai loại giới hạn:** có lần chạm cánh lái và có lần chạm nguồn ở mức khó nhất.

| | A, khung 8 kg | A, khung 11 kg | B, khung 8 kg | B, khung 11 kg | bộ cũ (H-500) |
|---|---|---|---|---|---|
| Tiêu chí 1 | đạt | đạt | **không** | **không** | **không** |
| Tiêu chí 2 | đạt | đạt | **không** | **không** | **không** |
| Tiêu chí 3 | đạt | đạt | đạt | đạt | đạt |
| Thất bại, mọi mức | 4/36 | 9/36 | 4/36 | 9/36 | 15/36 |

Vượt mức hỏng theo datasheet: không lần nào.

Giới hạn của phép so: một bộ điều khiển, 3 chuỗi gió, chưa quét siêu tham số; chỉ dùng để chọn bộ linh kiện.

## Tái lập

- Code: commit [`5816557`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/581655728fc12ba595c8ef94d5aad345b5615216) <!-- tl -->
- Chạy lúc 2026-12-22 06:22 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50988964707) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3
- Gió: không gió và mil_vua (Dryden, V = 25 m/s, h_ref mặc định)
- Mỗi lần bay 90 s, dt = 0,01 s; tổng 180 lần
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
