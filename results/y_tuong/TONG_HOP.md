# Tổng hợp các ý tưởng so với bộ mốc (tạo bởi scripts/so_sanh_y_tuong.py)

Mỗi ý tưởng chạy cùng các chuỗi gió với bộ mốc (mức bm_vua, mil_vua × 10 seed); kết luận theo kiểm định ghép cặp, p < 0.05 sau hiệu chỉnh Holm (sim/so_sanh.py). Cách thêm ý tưởng: [y_tuong/README.md](../../y_tuong/README.md).

| Ý tưởng | Tên | Kết luận | Số chỉ tiêu tốt hơn rõ | Số chỉ tiêu xấu hơn rõ | Cặp hợp lệ |
|---|---|---|---|---|---|
| [doi_chung_wn15](doi_chung_wn15.md) | Đối chứng dương: bộ mốc cũ ωn = 15 | đánh đổi | 1 | 12 | 20/20 |

## Tái lập

- Code: commit [`4590968`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/4590968e2977d8867b75459b18244ccb58982095) <!-- tl -->
- Chạy lúc 2026-12-17 14:41 UTC <!-- tl -->
- Seed chuỗi gió: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
- Mức gió: bm_vua, mil_vua; lệnh: lenh_chuan (bậc)
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
