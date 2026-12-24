# Ý tưởng `re_cong_dan`: Lập quỹ đạo: rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/re_cong_dan.py](../../y_tuong/re_cong_dan.py).

**Mô tả.** Lệnh hướng quay đều tối đa 10.8 °/s (rẽ phối hợp với góc nghiêng 30° ở 30 m/s), rẽ 90° mất khoảng 8 s. Kỳ vọng: ít bão hòa cánh liệng, ít mất độ cao khi rẽ; đổi lại rẽ chậm hơn.

**Nguồn.** Rẽ phối hợp χ̇ = g tan φ / V: BM (Beard & McLain 2012) Ch. 5–6. φ_ref là SIÊU THAM SỐ [20, 40]°, chưa có nguồn: nhóm chọn 2/3 φ_max để chừa phần dư cho gió.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: tốt hơn bộ mốc

- Tốt hơn rõ: thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s)
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **75.0 %** (15/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 0 (McNemar p = 1, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 15.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 12.1 | -0.00788 [-0.146 – 0.053] | 13 / 7 / 0 | 1 | chưa khác rõ |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 2.8 | 0.00267 [-0.0896 – 0.1] | 9 / 11 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 12.4 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 34.8 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 749 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 39.7 | 0 [-3.96 – 0] | 2 / 0 / 18 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 28.2 | -0.085 [-2.26 – 1.18] | 12 / 8 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 159 | 0.115 [-1.29 – 1.58] | 8 / 12 / 0 | 1 | chưa khác rõ |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 76 | 0 [-2.53 – 2.76] | 9 / 9 / 2 | 1 | chưa khác rõ |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 20.1 | 0 [-1.21 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.704 | 0.704 | 3.72e-05 [-4.58e-04 – 7.87e-04] | 11 / 9 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0 | -0.31 [-0.41 – -0.25] | 20 / 0 / 0 | 0.0015 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.3 – -0.14] | 20 / 0 / 0 | 0.0015 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.4 | 43.7 | -1.43 [-11.5 – 2.71] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 4.84 | -0.638 [-9.41 – 3.08] | 10 / 10 / 0 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 7.98 | -0.295 [-2.26 – 1.12] | 12 / 7 / 1 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 5.12 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.72 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 3.93 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 18.7 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 188 |
| |de| lớn nhất (độ) | 26.7 | 26.7 |
| |lệnh de| lớn nhất (độ) | 26.7 | 26.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 98.7 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 99.5 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.696 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0 |
| |phi| lớn nhất (độ) | 44.7 | 44.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 3.78 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.72 |

Hình: [re_cong_dan.png](re_cong_dan.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:54 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
