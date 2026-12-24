# Ý tưởng `ems_ecms_p3`: EMS: ECMS có phạt SOC P3 (bài 38, Guo et al. 2025)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_ecms_p3.py](../../y_tuong/ems_ecms_p3.py).

**Mô tả.** Thay EMS chia tần số bằng ECMS trực tuyến cực tiểu hóa m_dot_H2(I_fc) + k(SOC)*P_bat/(eta_eq*Q_LHV) với k(SOC) = 1 - 0,6*(SOC - soc_mid)/half_span (bài 38), tôn trọng giới hạn tốc độ dòng FC didt_max, giới hạn công suất ắc quy bat_power_limits() và thêm vòng hồi phục/bảo vệ điện áp siêu tụ v_sc quanh 0,9*V_max. Kỳ vọng: giảm thời gian ga bị nguồn cắt về 0 s và giảm tiêu thụ hydro (tránh chạy H-500 ở vùng bão hòa 35 A); đổi lại SOC cuối thấp hơn bộ mốc (do SOC đầu 0,8 > soc_mid 0,6 nên hệ số phạt ưu tiên dùng bớt ắc quy).

**Nguồn.** Bài 38: Guo et al., IEEE Trans. Transp. Electrif. 11(1) (2025) 2609–2618, doi:10.1109/TTE.2024.3422108 (ECMS Eq. 23–31, hệ số phạt SOC mu = 0,6 ở Mục V-B; tóm tắt ở docs/tom_tat/38.md và phương án P3 ở docs/PHUONG_AN_EMS.md). Cửa sổ SOC [0,3; 0,9], didt_max và eta_conv = 0,95 lấy từ config/hybrid.toml; giới hạn dòng/áp SC lấy từ bài 1, 43, 44, 45 (config/gioi_han.toml). Các tham số bổ sung eta_eq, k_vsc, v_sc_ref_frac, dv_sc_bao_ve là SIÊU THAM SỐ ghi rõ khoảng và lý do vật lý trong code.

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: tỉ lệ thất bại (%); RMS sai số độ cao (m); RMS sai số tốc độ (m/s); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); H2 đã dùng (g); thời gian ở giới hạn góc cánh liệng (s)
- Xấu hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **40.0 %** (8/20); cặp ý tưởng cứu được / làm hỏng thêm: 7 / 0 (McNemar p = 0.016, tốt hơn). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 8.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 4.93 | -7.01 [-31.3 – -0.0977] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 1.69 | -1.13 [-2.26 – -0.0476] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 5.29 | -7.48 [-50.3 – 1.35] | 15 / 5 / 0 | 0.0026 | **tốt hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 33.2 | -1.27 [-8.21 – 6.8] | 14 / 6 / 0 | 0.41 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 1.23e+03 | 419 [-38.6 – 1.28e+03] | 1 / 19 / 0 | 6.87e-05 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 36.4 | -3.61 [-6.4 – 0] | 18 / 0 / 2 | 0.0022 | **tốt hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 13.2 | -13.2 [-27.4 – -1.11] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 124 | -30.8 [-62.2 – -9.59] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 0 | -75.5 [-146 – -26.4] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 19.6 | -0.721 [-2.13 – 1.1] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 0.885 | -0.605 [-0.696 – -0.523] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.641 | -0.0625 [-0.0815 – -0.0547] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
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
| H2 đã dùng (g) | 1.5 | 0.909 |
| SOC cuối | 0.697 | 0.638 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0.3 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0.29 |
| |phi| lớn nhất (độ) | 44.7 | 43.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 1.58 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.81 |

Hình: [ems_ecms_p3.png](ems_ecms_p3.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:54 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
