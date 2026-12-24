# Ý tưởng `ems_ba_vong_p1`: EMS: ba vòng lồng nhau P1 (bài 44, Thounthong 2009)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_ba_vong_p1.py](../../y_tuong/ems_ba_vong_p1.py).

**Mô tả.** Thay EMS tạm chia theo tần số bằng cấu trúc ba vòng lồng nhau P1 (bài 44): SC giữ bus (Powertrain.step); vòng điện áp SC (P + bù phần tải vượt FC, chặn giới hạn ắc quy và lọc bậc hai F2 τ_b = 0.5 s) ra p_b_cmd; vòng SOC ắc quy (P trên soc_max − soc, chặn [i_min, i_max] và lọc bậc hai F1 τ_fc = 5 s) ra i_fc_req. Kỳ vọng: bỏ cảnh SC cạn gây cắt ga khi leo/gió vì ắc quy chủ động giữ điện áp SC và bù tải vượt FC, đồng thời giữ dòng FC mượt trong giới hạn.

**Nguồn.** Bài 44: P. Thounthong, S. Raël, B. Davat, J. Power Sources 193 (2009) 376–385 (doi:10.1016/j.jpowsour.2008.12.120), Eq. 4–6, Mục 2.2 và 3.1; đề xuất P1 trong docs/PHUONG_AN_EMS.md (tóm tắt: docs/tom_tat/44.md). Cửa sổ SOC (0,3–0,9), giới hạn ắc quy và didt_max lấy từ config/hybrid.toml; các hệ số P và bộ lọc (V_SC_REF_FRAC, TAU_B, ZETA_B, K_VSC, K_SOC, TAU_FC, ZETA_FC) là SIÊU THAM SỐ chọn theo tách băng thông (bài 44 không công bố số).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: tỉ lệ thất bại (%); RMS sai số độ cao (m); RMS sai số tốc độ (m/s); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian ở giới hạn góc cánh liệng (s)
- Xấu hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); H2 đã dùng (g); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **40.0 %** (8/20); cặp ý tưởng cứu được / làm hỏng thêm: 7 / 0 (McNemar p = 0.016, tốt hơn). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 8.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 4.93 | -7.01 [-31.3 – -0.0977] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 1.69 | -1.13 [-2.26 – -0.0476] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 5.29 | -7.48 [-50.3 – 1.35] | 15 / 5 / 0 | 0.0029 | **tốt hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 33.2 | -1.27 [-8.21 – 6.8] | 14 / 6 / 0 | 0.41 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 1.23e+03 | 419 [-38.6 – 1.28e+03] | 1 / 19 / 0 | 7.44e-05 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 36.4 | -3.61 [-6.4 – 0] | 18 / 0 / 2 | 0.0024 | **tốt hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 13.2 | -13.2 [-27.4 – -1.11] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 124 | -30.8 [-62.2 – -9.59] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 0 | -75.5 [-146 – -26.4] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 19.6 | -0.721 [-2.13 – 1.1] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 0.00436 [0 – 0.0441] | 0 / 15 / 5 | 0.0065 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.683 | -0.019 [-0.0435 – -0.00732] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0.31 | -0.01 [-0.05 – 0.01] | 12 / 1 / 7 | 0.038 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0.01 [-0.01 – 0.13] | 4 / 12 / 4 | 0.066 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.4 | 44.6 | 0.149 [-0.839 – 1.06] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 4.32 | -0.701 [-24.8 – 2.48] | 14 / 6 / 0 | 0.066 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 8.08 | -0.04 [-2.06 – 0.23] | 14 / 5 / 1 | 0.14 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 0.987 |
| RMS sai số tốc độ (m/s) | 1.71 | 0.721 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 3.93 | 2.8 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 18.7 | 12.1 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 188 | 365 |
| |de| lớn nhất (độ) | 26.7 | 26.8 |
| |lệnh de| lớn nhất (độ) | 26.7 | 26.8 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 99 | 0.67 |
| thời gian ga bị cắt do nguồn (s) | 99.9 | 0 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 14.3 | 14.3 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.5 | 1.5 |
| SOC cuối | 0.697 | 0.682 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.29 |
| |phi| lớn nhất (độ) | 44.7 | 43.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 1.58 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.81 |

Hình: [ems_ba_vong_p1.png](ems_ba_vong_p1.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`33aefc5`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/33aefc5f2f0da43c9df245b7461ce729039b58a2) <!-- tl -->
- Chạy lúc 2026-12-24 17:28 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51631254203) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
