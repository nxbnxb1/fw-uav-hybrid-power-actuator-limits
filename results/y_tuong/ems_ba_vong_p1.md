# Ý tưởng `ems_ba_vong_p1`: EMS: ba vòng lồng nhau P1 (bài 44, Thounthong 2009)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_ba_vong_p1.py](../../y_tuong/ems_ba_vong_p1.py).

**Mô tả.** Thay EMS tạm chia theo tần số bằng cấu trúc ba vòng lồng nhau P1 (bài 44): SC giữ bus (Powertrain.step); vòng điện áp SC (P + bù phần tải vượt FC, chặn giới hạn ắc quy và lọc bậc hai F2 τ_b = 0.5 s) ra p_b_cmd; vòng SOC ắc quy (P trên soc_max − soc, chặn [i_min, i_max] và lọc bậc hai F1 τ_fc = 5 s) ra i_fc_req. Kỳ vọng: bỏ cảnh SC cạn gây cắt ga khi leo/gió vì ắc quy chủ động giữ điện áp SC và bù tải vượt FC, đồng thời giữ dòng FC mượt trong giới hạn.

**Nguồn.** Bài 44: P. Thounthong, S. Raël, B. Davat, J. Power Sources 193 (2009) 376–385 (doi:10.1016/j.jpowsour.2008.12.120), Eq. 4–6, Mục 2.2 và 3.1; đề xuất P1 trong docs/PHUONG_AN_EMS.md (tóm tắt: docs/tom_tat/44.md). Cửa sổ SOC (0,3–0,9), giới hạn ắc quy và didt_max lấy từ config/hybrid.toml; các hệ số P và bộ lọc (V_SC_REF_FRAC, TAU_B, ZETA_B, K_VSC, K_SOC, TAU_FC, ZETA_FC) là SIÊU THAM SỐ chọn theo tách băng thông (bài 44 không công bố số).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số độ cao (m); RMS sai số tốc độ (m/s); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s)
- Xấu hơn rõ: H2 đã dùng (g); SOC cuối
- Cặp hợp lệ: 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. HỎNG (vượt giới hạn datasheet): bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (p < 0.05 sau hiệu chỉnh Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 4.98 | 4.45 | -0.459 [-13.9 – 8.91e-04] | 18 / 1 / 1 | 0.0023 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 1.62 | 1.5 | -0.16 [-1.08 – 0.0106] | 17 / 2 / 1 | 0.0065 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 5.76 | 5.5 | -0.17 [-17.2 – 0.674] | 13 / 6 / 1 | 0.17 | chưa khác rõ |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 30.6 | 29.9 | -0.329 [-8.76 – 1.34] | 15 / 4 / 1 | 0.07 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 1.08e+03 | 1.26e+03 | 43.3 [-40.4 – 573] | 6 / 13 / 1 | 0.051 | chưa khác rõ |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 32.2 | 30.8 | -0.118 [-7.11 – 0] | 10 / 0 / 10 | 0.056 | chưa khác rõ |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 3.68 | 2.31 | -0.82 [-5.14 – 0] | 14 / 0 / 6 | 0.013 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 138 | 126 | -11.1 [-32.4 – 0] | 19 / 0 / 1 | 0.0022 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 29.5 | 0 | -29.5 [-76.8 – 0] | 19 / 0 / 1 | 0.0022 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 19.4 | 19.1 | 0 [-2.75 – 0] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 1.75 | 0.0491 [0.0296 – 0.11] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.719 | 0.714 | -0.00415 [-0.0191 – -5.99e-04] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.3 | 0.31 | 0 [-0.01 – 0.01] | 1 / 5 / 14 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0.27 | 0 [-0.02 – 0.01] | 2 / 3 / 15 | 1 | chưa khác rõ |
| |phi| lớn nhất (độ) | — | 44.8 | 44.9 | 0.0127 [-0.229 – 0.472] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 3.34 | 3.19 | 0.0443 [-3.06 – 1.2] | 6 / 13 / 1 | 1 | chưa khác rõ |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 7.95 | 8.07 | 0.01 [-0.03 – 1.87] | 3 / 13 / 4 | 0.13 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 0.934 | 0.907 |
| RMS sai số tốc độ (m/s) | 0.702 | 0.658 |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | 2.01 | 1.75 |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | 7.42 | 6.69 |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | 167 | 160 |
| |de| lớn nhất (độ) | 24.7 | 24.7 |
| |lệnh de| lớn nhất (độ) | 24.7 | 24.7 |
| thời gian ở giới hạn góc cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | 0 | 0 |
| thời gian ở giới hạn tốc độ ga (s) | 17.7 | 0.76 |
| thời gian ga bị cắt do nguồn (s) | 18.2 | 0 |
| thời gian góc tấn ngoài bao bay (s) | 0 | 0 |
| |theta| lớn nhất (độ) | 13.7 | 13.7 |
| thời gian nguồn không cấp đủ tải (s) | 0 | 0 |
| H2 đã dùng (g) | 1.71 | 1.76 |
| SOC cuối | 0.718 | 0.716 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 43.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 3.11 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 7.76 |

Hình: [ems_ba_vong_p1.png](ems_ba_vong_p1.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
