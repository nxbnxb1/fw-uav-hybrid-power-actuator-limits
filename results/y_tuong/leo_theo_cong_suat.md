# Ý tưởng `leo_theo_cong_suat`: Lập quỹ đạo: giới hạn tốc độ leo theo công suất nguồn khả dụng

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/leo_theo_cong_suat.py](../../y_tuong/leo_theo_cong_suat.py).

**Mô tả.** Giữ nguyên bộ lái BM Ch. 6 (ωn = 9) và EMS chia tần số mốc, chỉ điều biến tốc độ leo của lệnh độ cao theo công suất bus khả dụng (P_avail − P_trim − biên lùi) và mức điện áp siêu tụ (bắt đầu co dưới 32 V). Kỳ vọng: giảm mạnh thời gian ga bị nguồn cắt khi leo; đổi lại leo chậm hơn và RMS độ cao tăng nhẹ theo lệnh gốc.

**Nguồn.** Ý tưởng của nhóm (docs/Y_TUONG.md mục 'Ý tưởng tiếp theo'). Căn cứ vật lý: cân bằng năng lượng leo P_leo ≈ m·g·ḣ / η_prop và cơ chế cắt ga theo P_avail trong sim/model.py + sim/powertrain.py; ETA_PROP_EST, P_DU_PHONG_BUS, V_SC_GIAM_TOC là SIÊU THAM SỐ.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s)
- Xấu hơn rõ: thêm 4 ca thất bại; RMS sai số độ cao (m); độ cao thấp hơn lệnh lớn nhất khi rẽ (m)
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **95.0 %** (19/20); cặp ý tưởng cứu được / làm hỏng thêm: 0 / 4 (McNemar p = 0.12, chưa khác rõ). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 19.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 23.5 | 8.81 [2.86 – 12.8] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 2.48 | -0.209 [-1.41 – 0.717] | 11 / 9 / 0 | 1 | chưa khác rõ |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 15.6 | 4.99 [-30.6 – 12.9] | 9 / 11 / 0 | 1 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 36.8 | 0.708 [-11.2 – 7.55] | 8 / 12 / 0 | 1 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 842 | 24 [-454 – 901] | 9 / 11 / 0 | 1 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 37.8 | -2.2 [-8.3 – 3.16] | 16 / 3 / 1 | 0.027 | **tốt hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 20 | -7.43 [-16.5 – 6.54] | 16 / 4 / 0 | 0.0088 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 156 | -3.44 [-8.19 – 1.04] | 18 / 2 / 0 | 7.63e-04 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 77.1 | -9.64 [-23.1 – 3.9] | 19 / 1 / 0 | 3.24e-04 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 19.4 | -0.783 [-2.95 – 1.15] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 0 [-0.00154 – 0] | 1 / 0 / 19 | 1 | chưa khác rõ |
| SOC cuối | lớn hơn | 0.704 | 0.703 | 6.90e-04 [-0.00497 – 0.00361] | 12 / 8 / 0 | 1 | chưa khác rõ |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.31 | 0 [-0.05 – 0.03] | 8 / 7 / 5 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.26 | 0 [-0.05 – 0.14] | 7 / 8 / 5 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.7 | 7.31e-04 [-1.79 – 1.51] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 21.9 | 17.3 [-0.085 – 33.1] | 2 / 18 / 0 | 1.72e-04 | **xấu hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.31 | -0.01 [-1.98 – 1.42] | 10 / 10 / 0 | 1 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 20.6 |
| RMS sai số tốc độ (m/s) | 1.71 | 1.3 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 13 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 18.1 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 164 |
| |de| lớn nhất (độ) | 26.7 | 26.2 |
| |lệnh de| lớn nhất (độ) | 26.7 | 26.2 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 98.2 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 97.8 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.2 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.699 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.31 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.28 |
| |phi| lớn nhất (độ) | 44.7 | 42.9 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 19.7 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.89 |

Hình: [leo_theo_cong_suat.png](leo_theo_cong_suat.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:54 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
