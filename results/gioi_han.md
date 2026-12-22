# Kiểm tra giới hạn datasheet trên nhiệm vụ chuẩn (tạo bởi scripts/kiem_nhiem_vu_chuan.py)

| lần chạy | mất kiểm soát (s) | HỎNG | cảnh báo | i_m max (A) | Omega max (rad/s) | P_mot max (W) | i_fc max (A) | v_fc min (V) | i_b cell max/min (A) | v_b cell min/max (V) | |i_sc| max (A) | H2 (g) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| danh định | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |
| servo chậm 75 độ/s, trễ 0,07 s | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 15.1 | 1.50 |
| servo nhanh 235 độ/s, trễ 0,03 s | - | 0 | 1 | 32.5 | 656 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |
| tốc độ ga 0,5 /s (ESC) | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |
| danh định + giới hạn dòng động cơ 85 A bật | - | 0 | 1 | 32.5 | 659 | 1441 | 30.0 | 16.04 | 12.0 / 0.0 | 3.214 / 3.362 | 14.5 | 1.50 |

Vi phạm từng lần chạy:

### danh định

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 14.5 A | ≤ 10 A | 1.73 | 1.73 | 22.82 |

### servo chậm 75 độ/s, trễ 0,07 s

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 15.11 A | ≤ 10 A | 2.49 | 1.88 | 22.38 |

### servo nhanh 235 độ/s, trễ 0,03 s

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 14.52 A | ≤ 10 A | 1.73 | 1.73 | 22.80 |

### tốc độ ga 0,5 /s (ESC)

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 14.5 A | ≤ 10 A | 1.73 | 1.73 | 22.82 |

### danh định + giới hạn dòng động cơ 85 A bật

| mức | đại lượng | xấu nhất | giới hạn | tổng thời gian vượt (s) | đoạn dài nhất (s) | bắt đầu (s) |
|---|---|---|---|---|---|---|
| cảnh báo | Dòng siêu tụ so với dòng liên tục 10 A (`i_sc`) | 14.5 A | ≤ 10 A | 1.73 | 1.73 | 22.82 |

