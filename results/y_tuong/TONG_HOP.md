# Tổng hợp các ý tưởng so với bộ mốc (tạo bởi scripts/so_sanh_y_tuong.py)

Mỗi ý tưởng chạy cùng các chuỗi gió với bộ mốc (mức bm_vua, mil_vua × 10 seed); kết luận theo kiểm định ghép cặp, p < 0.05 sau hiệu chỉnh Holm (sim/so_sanh.py). Máy bay là cấu hình mặc định 21.80 kg (H-500), chưa phải bộ A 16,65 kg của kế hoạch. Hai mức gió dùng chung seed nên 20 cặp không độc lập hoàn toàn. Cách thêm ý tưởng: [y_tuong/README.md](../../y_tuong/README.md).

| Ý tưởng | Tên | Kết luận | Tỉ lệ thất bại (mốc / ý tưởng) | Số chỉ tiêu tốt hơn rõ | Số chỉ tiêu xấu hơn rõ | Cặp có số liệu trọn chuyến |
|---|---|---|---|---|---|---|
| [dieu_khien_tecs](dieu_khien_tecs.md) | Điều khiển dọc: TECS tổng năng lượng (kiểu Lambregts / PX4, bài 107) | đánh đổi | 75 % / 100 % | 3 | 11 | 20/20 |
| [doi_chung_wn15](doi_chung_wn15.md) | Đối chứng dương: bộ mốc cũ ωn = 15 | xấu hơn bộ mốc | 75 % / 100 % | 0 | 11 | 20/20 |
| [ems_ac_quy_bu_fc](ems_ac_quy_bu_fc.md) | EMS: ắc quy bù phần pin nhiên liệu không cấp được | đánh đổi | 75 % / 40 % | 9 | 3 | 20/20 |
| [ems_ba_vong_p1](ems_ba_vong_p1.md) | EMS: ba vòng lồng nhau P1 (bài 44, Thounthong 2009) | đánh đổi | 75 % / 40 % | 9 | 3 | 20/20 |
| [ems_ecms_p3](ems_ecms_p3.md) | EMS: ECMS có phạt SOC P3 (bài 38, Guo et al. 2025) | đánh đổi | 75 % / 40 % | 10 | 2 | 20/20 |
| [ems_va_re_deu](ems_va_re_deu.md) | Kết hợp: EMS ắc quy bù FC + rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°) | đánh đổi | 75 % / 40 % | 11 | 3 | 20/20 |
| [ga_loc_thong_thap](ga_loc_thong_thap.md) | Lọc thông thấp kênh ga (τ = 0.6 s, f_c ≈ 0.27 Hz) | đánh đổi | 75 % / 75 % | 3 | 2 | 20/20 |
| [governor_lenh](governor_lenh.md) | Reference Governor (K4, bài 102): lọc lệnh thích nghi theo biên cánh lái & nguồn | đánh đổi | 75 % / 80 % | 6 | 2 | 20/20 |
| [lap_lich_px4](lap_lich_px4.md) | Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9 | xấu hơn bộ mốc | 75 % / 75 % | 0 | 3 | 20/20 |
| [lenh_toc_do_doc](lenh_toc_do_doc.md) | Lập quỹ đạo: lệnh tốc độ dốc 0.3 m/s² | đánh đổi | 75 % / 75 % | 2 | 2 | 20/20 |
| [leo_theo_cong_suat](leo_theo_cong_suat.md) | Lập quỹ đạo: giới hạn tốc độ leo theo công suất nguồn khả dụng | đánh đổi | 75 % / 95 % | 4 | 3 | 20/20 |
| [re_cong_dan](re_cong_dan.md) | Lập quỹ đạo: rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°) | tốt hơn bộ mốc | 75 % / 75 % | 2 | 0 | 20/20 |

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 08:07 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua; lệnh: lenh_doc (độ cao dốc khả thi)
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
