# Ý tưởng `ems_ecms_p3`: EMS: ECMS có phạt SOC P3 (bài 38, Guo et al. 2025)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_ecms_p3.py](../../y_tuong/ems_ecms_p3.py).

**Mô tả.** Thay EMS chia tần số bằng ECMS trực tuyến cực tiểu hóa m_dot_H2(I_fc) + k(SOC)*P_bat/(eta_eq*Q_LHV) với k(SOC) = 1 - 0,6*(SOC - soc_mid)/half_span (bài 38), tôn trọng giới hạn tốc độ dòng FC didt_max, giới hạn công suất ắc quy bat_power_limits() và thêm vòng hồi phục/bảo vệ điện áp siêu tụ v_sc quanh 0,9*V_max. Kỳ vọng: giảm thời gian ga bị nguồn cắt về 0 s và giảm tiêu thụ hydro (tránh chạy H-500 ở vùng bão hòa 35 A); đổi lại SOC cuối thấp hơn bộ mốc (do SOC đầu 0,8 > soc_mid 0,6 nên hệ số phạt ưu tiên dùng bớt ắc quy).

**Nguồn.** Bài 38: Guo et al., IEEE Trans. Transp. Electrif. 11(1) (2025) 2609–2618, doi:10.1109/TTE.2024.3422108 (ECMS Eq. 23–31, hệ số phạt SOC mu = 0,6 ở Mục V-B; tóm tắt ở docs/tom_tat/38.md và phương án P3 ở docs/PHUONG_AN_EMS.md). Cửa sổ SOC [0,3; 0,9], didt_max và eta_conv = 0,95 lấy từ config/hybrid.toml; giới hạn dòng/áp SC lấy từ bài 1, 43, 44, 45 (config/gioi_han.toml). Các tham số bổ sung eta_eq, k_vsc, v_sc_ref_frac, dv_sc_bao_ve là SIÊU THAM SỐ ghi rõ khoảng và lý do vật lý trong code.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: RMS sai số độ cao (m); RMS sai số tốc độ (m/s); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); H2 đã dùng (g)
- Xấu hơn rõ: SOC cuối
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
| H2 đã dùng (g) | nhỏ hơn | 1.7 | 0.833 | -0.854 [-0.939 – -0.773] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| SOC cuối | lớn hơn | 0.719 | 0.662 | -0.0589 [-0.0658 – -0.0561] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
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
| H2 đã dùng (g) | 1.71 | 0.855 |
| SOC cuối | 0.718 | 0.661 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.28 | 0.28 |
| |phi| lớn nhất (độ) | 43.7 | 43.7 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 3.19 | 3.11 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.76 | 7.76 |

Hình: [ems_ecms_p3.png](ems_ecms_p3.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:31 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
