# Tổng hợp các ý tưởng so với bộ mốc (tạo bởi scripts/so_sanh_y_tuong.py)

Mỗi ý tưởng chạy cùng các chuỗi gió với bộ mốc (mức bm_vua, mil_vua × 10 seed); kết luận theo kiểm định ghép cặp, p < 0.05 sau hiệu chỉnh Holm (sim/so_sanh.py). Cách thêm ý tưởng: [y_tuong/README.md](../../y_tuong/README.md).

| Ý tưởng | Tên | Kết luận | Số chỉ tiêu tốt hơn rõ | Số chỉ tiêu xấu hơn rõ | Cặp hợp lệ |
|---|---|---|---|---|---|
| [doi_chung_wn15](doi_chung_wn15.md) | Đối chứng dương: bộ mốc cũ ωn = 15 | đánh đổi | 1 | 13 | 20/20 |
| [ems_ac_quy_bu_fc](ems_ac_quy_bu_fc.md) | EMS: ắc quy bù phần pin nhiên liệu không cấp được | đánh đổi | 5 | 2 | 20/20 |
| [lap_lich_px4](lap_lich_px4.md) | Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9 | đánh đổi | 1 | 7 | 20/20 |
| [lenh_toc_do_doc](lenh_toc_do_doc.md) | Lập quỹ đạo: lệnh tốc độ dốc 0.3 m/s² | đánh đổi | 3 | 1 | 20/20 |
| [re_cong_dan](re_cong_dan.md) | Lập quỹ đạo: rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°) | tốt hơn bộ mốc | 2 | 0 | 20/20 |

## Tái lập

- Code: commit [`edca340`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/edca34077f52e284f591b05b251081d1c6e0e0cd) <!-- tl -->
- Chạy lúc 2026-12-19 14:13 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50493961189) <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua; lệnh: lenh_doc (độ cao dốc khả thi)
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
