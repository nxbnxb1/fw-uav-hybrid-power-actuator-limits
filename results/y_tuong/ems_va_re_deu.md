# Ý tưởng `ems_va_re_deu`: Kết hợp: EMS ắc quy bù FC + rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°)

Tạo bởi scripts/so_sanh_y_tuong.py. Code ý tưởng: [y_tuong/ems_va_re_deu.py](../../y_tuong/ems_va_re_deu.py).

**Mô tả.** Kết hợp đồng thời hai cải tiến Vòng 1: (1) EMSBuFC để lệnh công suất ắc quy ≥ max(0, P_tải lọc nhanh / η − P_FC hiện tại), và (2) nắn lệnh hướng quay đều tối đa 10.8 °/s (rẽ phối hợp φ_ref = 30° ở 30 m/s, rẽ 90° khoảng 8 s), chấm sai số theo lệnh gốc của nhiệm vụ. Kỳ vọng cộng dồn: vừa triệt tiêu cắt ga do nguồn khi leo vừa triệt tiêu bão hòa góc/tốc độ cánh liệng khi rẽ; đổi lại SOC cuối thấp hơn một chút (như ems_ac_quy_bu_fc).

**Nguồn.** Ý tưởng của nhóm (kết hợp hai ý tưởng hiệu quả Vòng 1 theo docs/Y_TUONG.md và docs/bao_cao/2026-12-19.md): (1) y_tuong/ems_ac_quy_bu_fc.py (cơ chế cắt ga sim/powertrain.py; giới hạn xả 30,4C / 70 A của A123 ANR26650M1A trong sim/powertrain.py; liên quan docs/PHUONG_AN_EMS.md); (2) y_tuong/re_cong_dan.py (rẽ phối hợp χ̇ = g tan φ / V trong BM — Beard & McLain 2012 Ch. 5–6; φ_ref = 30° là SIÊU THAM SỐ [20, 40]°, chọn 2/3 của φ_max = 45° trong config/aerosonde.toml, lựa chọn F1, để chừa phần dư cho gió).

**Bộ mốc.** Lái tự động BM Ch. 6, ωn = 9 rad/s, EMS tạm chia theo tần số, mô hình đầy đủ (y_tuong/__init__.py). Lệnh: lenh_doc (độ cao dốc khả thi), 200 s.

## Kết luận: đánh đổi

- Tốt hơn rõ: tỉ lệ thất bại (%); RMS sai số độ cao (m); RMS sai số tốc độ (m/s); dao động độ cao đỉnh-đỉnh, đoạn ổn định (m); |lệnh de| lớn nhất (độ); thời gian ở giới hạn góc cánh lái độ cao (s); thời gian ở giới hạn tốc độ ga (s); thời gian ga bị cắt do nguồn (s); thời gian ở giới hạn góc cánh liệng (s); thời gian ở giới hạn tốc độ cánh liệng (s); độ cao thấp hơn lệnh lớn nhất khi rẽ (m)
- Xấu hơn rõ: dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W); H2 đã dùng (g); SOC cuối
- **Tỉ lệ thất bại (toàn bộ 20 cặp gió, không loại lần hỏng):** bộ mốc **75.0 %** (15/20), ý tưởng **40.0 %** (8/20); cặp ý tưởng cứu được / làm hỏng thêm: 7 / 0 (McNemar p = 0.016, tốt hơn). Lý do thất bại: bộ mốc độ cao 15; ý tưởng độ cao 8.
- Cặp có số liệu trọn chuyến (dùng cho chỉ tiêu liên tục bên dưới): 20/20 (mức gió bm_vua, mil_vua × 10 seed). Mất kiểm soát: bộ mốc 0, ý tưởng 0 lần. Vượt datasheet mức HỎNG: bộ mốc 0, ý tưởng 0 lần.

## So sánh ghép cặp trên các chuỗi gió (chỉ tiêu liên tục trên cặp có số liệu trọn chuyến, p < 0.05 sau Holm)

| Chỉ tiêu | Hướng tốt | Bộ mốc (trung vị) | Ý tưởng (trung vị) | Chênh lệch ý tưởng − mốc: trung vị [nhỏ nhất – lớn nhất] | Cặp tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|---|---|---|
| RMS sai số độ cao (m) | nhỏ hơn | 12.1 | 4.92 | -7.01 [-31.3 – -0.155] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| RMS sai số tốc độ (m/s) | nhỏ hơn | 2.83 | 1.71 | -1.1 [-2.26 – 0.041] | 19 / 1 / 0 | 8.58e-05 | **tốt hơn** |
| dao động độ cao đỉnh-đỉnh, đoạn ổn định (m) | nhỏ hơn | 12.4 | 5.33 | -7.47 [-50.3 – 1.35] | 15 / 5 / 0 | 0.0024 | **tốt hơn** |
| dao động q đỉnh-đỉnh, đoạn ổn định (độ/s) | nhỏ hơn | 34.8 | 33.2 | -1.27 [-8.21 – 8.53] | 14 / 6 / 0 | 0.49 | chưa khác rõ |
| dao động công suất động cơ đỉnh-đỉnh, đoạn ổn định (W) | nhỏ hơn | 749 | 1.23e+03 | 381 [-38.6 – 1.28e+03] | 1 / 19 / 0 | 8.58e-05 | **xấu hơn** |
| |de| lớn nhất (độ) | nhỏ hơn | 27.5 | 27.5 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |lệnh de| lớn nhất (độ) | nhỏ hơn | 39.7 | 36.4 | -3.61 [-6.4 – 0] | 18 / 0 / 2 | 0.002 | **tốt hơn** |
| thời gian ở giới hạn góc cánh lái độ cao (s) | nhỏ hơn | 27.9 | 13.1 | -13.2 [-27.5 – -1.62] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh lái độ cao (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| thời gian ở giới hạn tốc độ ga (s) | nhỏ hơn | 158 | 128 | -28.2 [-60.7 – -9.77] | 20 / 0 / 0 | 3.62e-05 | **tốt hơn** |
| thời gian ga bị cắt do nguồn (s) | nhỏ hơn | 75.5 | 2.58 | -75.5 [-142 – -26.4] | 20 / 0 / 0 | 0.001 | **tốt hơn** |
| thời gian góc tấn ngoài bao bay (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| |theta| lớn nhất (độ) | — | 20.1 | 19.6 | -0.721 [-2.13 – 1.1] | — | — | không xếp hạng |
| thời gian nguồn không cấp đủ tải (s) | nhỏ hơn | 0 | 0 | 0 [0 – 0] | 0 / 0 / 20 | 1 | chưa khác rõ |
| H2 đã dùng (g) | nhỏ hơn | 1.5 | 1.5 | 6.88e-05 [0 – 2.02e-04] | 0 / 15 / 5 | 0.0052 | **xấu hơn** |
| SOC cuối | lớn hơn | 0.704 | 0.686 | -0.0147 [-0.0386 – -0.0038] | 0 / 20 / 0 | 3.62e-05 | **xấu hơn** |
| thời gian ở giới hạn góc cánh liệng (s) | nhỏ hơn | 0.31 | 0 | -0.31 [-0.41 – -0.25] | 20 / 0 / 0 | 0.001 | **tốt hơn** |
| thời gian ở giới hạn tốc độ cánh liệng (s) | nhỏ hơn | 0.26 | 0 | -0.26 [-0.3 – -0.14] | 20 / 0 / 0 | 0.001 | **tốt hơn** |
| |phi| lớn nhất (độ) | — | 44.4 | 44.2 | -0.0757 [-8.6 – 2.27] | — | — | không xếp hạng |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | nhỏ hơn | 4.94 | 3.07 | -1.73 [-28.6 – 2.09] | 16 / 4 / 0 | 0.0085 | **tốt hơn** |
| thời gian rẽ tới hướng mới ±5° (s) | nhỏ hơn | 8.19 | 7.94 | -0.205 [-2.24 – 1.22] | 13 / 7 / 0 | 0.38 | chưa khác rõ |

## Không gió (một lần, tất định)

| Chỉ tiêu | Bộ mốc | Ý tưởng |
|---|---|---|
| mất kiểm soát (s) | - | - |
| RMS sai số độ cao (m) | 5.11 | 0.997 |
| RMS sai số tốc độ (m/s) | 1.71 | 0.726 |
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
| SOC cuối | 0.697 | 0.684 |
| thời gian ở giới hạn góc cánh liệng (s) | 0.3 | 0 |
| thời gian ở giới hạn tốc độ cánh liệng (s) | 0.29 | 0 |
| |phi| lớn nhất (độ) | 44.7 | 44.6 |
| độ cao thấp hơn lệnh lớn nhất khi rẽ (m) | 2.7 | 3.64 |
| thời gian rẽ tới hướng mới ±5° (s) | 7.74 | 7.75 |

Hình: [ems_va_re_deu.png](ems_va_re_deu.png) (chuỗi gió mil_vua, seed 1).

## Tái lập

- Code: commit [`33aefc5`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/33aefc5f2f0da43c9df245b7461ce729039b58a2) <!-- tl -->
- Chạy lúc 2026-12-24 17:28 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51631254203) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua (sim/gio.py, V = 25 m/s, h_ref = 100 m) và một lần không gió
- Lệnh: lenh_doc (độ cao dốc khả thi); Tend = 200 s; dt = 0.01 s
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
