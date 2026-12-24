# Ý tưởng `ga_loc_thong_thap`: Lọc thông thấp kênh ga (τ = 0.6 s, f_c ≈ 0.27 Hz)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ga_loc_thong_thap.py](../../y_tuong/ga_loc_thong_thap.py).

**Mô tả.** Cho sai số tốc độ (cmd['Va'] − aux['Va']) qua bộ lọc thông thấp bậc một hằng số thời gian τ = 0.6 s (f_c ≈ 0.27 Hz) trước khi vào bộ PI ga self.V; giữ nguyên mọi vòng khác và hệ số của bộ mốc. Kỳ vọng: loại nhiễu gió tần cao 1–3 Hz để giảm mạnh thời gian ga ở giới hạn tốc độ mà không mất bám tốc độ. Đánh đổi ghi nhận khi thử nhanh (6 cặp gió bm_vua/mil_vua × 3 seed): giảm mạnh thời gian ga ở giới hạn tốc độ (trung vị 137 → 30,9 s, 6/6 cặp) và dao động công suất động cơ đoạn ổn định (−75,5 W, 6/6 cặp), nhưng trễ pha của bộ lọc làm tăng nhẹ RMS sai số tốc độ (+0,041 m/s), RMS sai số độ cao (+0,275 m), thời gian ga bị cắt do nguồn (+6,2 s) và giảm nhẹ SOC cuối (−0,002).

**Nguồn.** Ý tưởng của nhóm (mục 3 'Ý tưởng tiếp theo' trong docs/Y_TUONG.md), dựa trên phát hiện ở docs/GIO_DO.md rằng thời gian ga ở giới hạn tốc độ (0,3 /s) phụ thuộc chủ yếu vào năng lượng gió 1–3 Hz. TAU_LOC_VA = 0,6 s là SIÊU THAM SỐ [0.2, 1.5] s (f_c ≈ 0,27 Hz, nằm dưới dải nhiễu 1–3 Hz và trên băng thông vòng PI tốc độ ~0,064 Hz).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); thời gian ở giới hạn tốc độ ga (s); H2 đã dùng (g)
- Xấu hơn rõ: thời gian ga bị cắt do nguồn (s); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **75.0 %** (15/20); cặp ý tưởng cứu được / làm hỏng thêm: 1 / 1 (McNemar p = 1, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 15.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 11.9 | -0.12 [-2.17 – 0.622] | 12 / 8 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 2.75 | -0.0246 [-0.111 – 0.0604] | 14 / 6 / 0 | 0.51 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 12.4 | 0.207 [-1.37 – 1.22] | 8 / 12 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 35 | -0.0669 [-2.1 – 1.32] | 15 / 5 / 0 | 0.76 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 464 | -51.3 [-652 – 58.7] | 16 / 4 / 0 | 0.035 | **tốt hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 40 | 0.117 [-1.27 – 0.631] | 5 / 15 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 27.9 | 0.045 [-1.31 – 1.42] | 9 / 11 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 95.1 | -60.1 [-101 – -12.4] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 94.1 | 16.3 [4 – 31.1] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 20.5 | 0.103 [-0.576 – 0.97] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | -9.75e-04 [-0.00325 – 0] | 16 / 0 / 4 | 0.007 | **tốt hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.703 | -0.00113 [-0.00198 – -1.21e-04] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.31 | 0 [-0.01 – 0.01] | 4 / 1 / 15 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.26 | 0 [-0.02 – 0.03] | 3 / 3 / 14 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.5 | -0.00801 [-1.27 – 0.652] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 4.93 | -0.118 [-4.4 – 3.01] | 13 / 7 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.18 | -0.005 [-0.41 – 1.78] | 10 / 8 / 2 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 5.1 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.72 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 3.93 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 18.7 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 137 |
| |de| lớn nhất (độ) | 26.7 | 26.6 |
| |lệnh de| lớn nhất (độ) | 26.7 | 26.6 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 102 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 103 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.697 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.28 |
| |phi| lớn nhất (độ) | 44.7 | 44.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 2.77 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.76 |

Hình: [ga_loc_thong_thap.png](ga_loc_thong_thap.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:54 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
