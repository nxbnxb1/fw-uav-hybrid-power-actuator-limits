# Kiểm tra giới hạn datasheet trên nhiệm vụ chuẩn (tạo bởi scripts/kiem_nhiem_vu_chuan.py)

| lần chạy | mất kiểm soát (s) | HỎNG | cảnh báo | i_m max (A) | Omega max (rad/s) | P_mot max (W) | i_fc max (A) | v_fc min (V) | i_b cell max/min (A) | v_b cell min/max (V) | |i_sc| max (A) | H2 (g) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| danh định | - | 0 | 2 | 32.4 | 659 | 1438 | 35.0 | 14.42 | 11.7 / -0.5 | 3.212 / 3.362 | 20.2 | 1.71 |
| servo chậm 75 độ/s, trễ 0,07 s | - | 0 | 2 | 32.4 | 659 | 1438 | 35.0 | 14.42 | 11.7 / -0.6 | 3.212 / 3.362 | 22.0 | 1.71 |
| servo nhanh 235 độ/s, trễ 0,03 s | - | 0 | 2 | 32.4 | 658 | 1438 | 35.0 | 14.42 | 11.7 / -0.5 | 3.212 / 3.362 | 20.2 | 1.71 |
| tốc độ ga 0,5 /s (ESC) | - | 0 | 2 | 32.4 | 659 | 1438 | 35.0 | 14.42 | 11.7 / -0.5 | 3.212 / 3.362 | 21.9 | 1.71 |
| danh định + giới hạn dòng động cơ 85 A bật | - | 0 | 2 | 32.4 | 659 | 1438 | 35.0 | 14.42 | 11.7 / -0.5 | 3.212 / 3.362 | 20.2 | 1.71 |

Vi phạm từng lần chạy:

### danh định

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 178.32 | 176.52 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 20.24 A | ≤ 10 A | 3.18 | 1.61 | 22.66 |

### servo chậm 75 độ/s, trễ 0,07 s

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 177.86 | 176.06 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 22.04 A | ≤ 10 A | 3.32 | 1.67 | 23.12 |

### servo nhanh 235 độ/s, trễ 0,03 s

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 178.34 | 176.54 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 20.24 A | ≤ 10 A | 2.83 | 1.62 | 22.63 |

### tốc độ ga 0,5 /s (ESC)

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 178.32 | 176.52 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 21.93 A | ≤ 10 A | 2.83 | 1.61 | 22.66 |

### danh định + giới hạn dòng động cơ 85 A bật

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển (`i_fc`) | 35 A | ≤ 30 A | 178.32 | 176.52 | 0.00 |
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 20.24 A | ≤ 10 A | 3.18 | 1.61 | 22.66 |

