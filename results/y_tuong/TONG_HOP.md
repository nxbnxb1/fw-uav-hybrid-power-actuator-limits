# Tổng hợp các ý tưởng so với bộ mốc (tạo bởi scripts/so_sanh_y_tuong.py)

Mỗi ý tưởng chạy cùng các chuỗi gió với bộ mốc (mức bm_vua, mil_vua × 10 seed); kết luận theo kiểm định ghép cặp, p < 0.05 sau hiệu chỉnh Holm (sim/so_sanh.py). Cách thêm ý tưởng: [y_tuong/README.md](../../y_tuong/README.md).

| Ý tưởng | Tên | Kết luận | Số chỉ tiêu tốt hơn rõ | Số chỉ tiêu xấu hơn rõ | Cặp hợp lệ |
|---|---|---|---|---|---|
| [doi_chung_wn15](doi_chung_wn15.md) | Đối chứng dương: bộ mốc cũ ωn = 15 | đánh đổi | 1 | 13 | 20/20 |
| [ems_ac_quy_bu_fc](ems_ac_quy_bu_fc.md) | EMS: ắc quy bù phần pin nhiên liệu không cấp được | đánh đổi | 6 | 1 | 20/20 |
| [lap_lich_px4](lap_lich_px4.md) | Lập lịch hệ số chúc ngóc (25/V)² kiểu PX4, ωn = 9 | đánh đổi | 1 | 6 | 20/20 |
| [lenh_toc_do_doc](lenh_toc_do_doc.md) | Lập quỹ đạo: lệnh tốc độ dốc 0.3 m/s² | đánh đổi | 1 | 1 | 20/20 |
| [re_cong_dan](re_cong_dan.md) | Lập quỹ đạo: rẽ đều χ̇ ≤ 10.8 °/s (φ_ref 30°) | tốt hơn bộ mốc | 2 | 0 | 20/20 |

## Tái lập

- Code: commit [`1a25263`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/1a25263531ef91a2f9324b21032d532658d532cd) <!-- tl -->
- Chạy lúc 2026-12-17 16:05 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua; lệnh: lenh_chuan (bậc)
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
