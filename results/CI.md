# Kiểm tra và thí nghiệm tự động (tạo bởi scripts/ci.py)

Lần chạy: commit [`edca340`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/edca34077f52e284f591b05b251081d1c6e0e0cd), 2026-12-19 13:41 UTC, [xem trên GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50493961189) <!-- tl -->

- Mục chạy được: 8/8
- Số liệu trong results/: **có thay đổi** so với bản đã commit: `results/gio_do.md`, `results/y_tuong/TONG_HOP.md`, `results/y_tuong/doi_chung_wn15.md`, `results/y_tuong/ems_ac_quy_bu_fc.md`, `results/y_tuong/lap_lich_px4.md`, `results/y_tuong/lenh_toc_do_doc.md`, `results/y_tuong/re_cong_dan.md`
- Môi trường: Python 3.13.18, Linux 7.0.0-1020-azure (x86_64); numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)

| Mục | Lệnh | Seed chuỗi gió | Thời gian (s) | Kết quả |
|---|---|---|---|---|
| y_tuong | `python scripts/so_sanh_y_tuong.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 1902.5 | đạt |
| ai | `python scripts/ai_chay.py` | 900001, 900002 | 1571.7 | đạt |
| thu_gio | `python scripts/thu_gio.py` | 1, 2, 3, 4, 5 | 1699.8 | đạt |
| gio_do | `python scripts/thu_gio_do.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 | 1694.0 | đạt |
| T1 | `python scripts/thi_nghiem_T1.py` | không dùng số ngẫu nhiên | 791.1 | đạt |
| du_tru_on_dinh | `python scripts/du_tru_on_dinh.py` | không dùng số ngẫu nhiên | 129.7 | đạt |
| run_check | `python scripts/run_check.py` | không dùng số ngẫu nhiên | 106.7 | đạt |
| kiem_tra | `python -m pytest -q tests` | — | 278.7 | đạt — 57 passed in 276.82s (0:04:36) |

| File trong results/ | So với bản đã commit |
|---|---|
| `results/T1.png` | hình vẽ lại |
| `results/T1_doc.png` | hình vẽ lại |
| `results/ai/ban_do.png` | hình vẽ lại |
| `results/ai/duong_hoc.png` | hình vẽ lại |
| `results/ai/huan_luyen.md` | khớp |
| `results/ai/so_sanh.md` | khớp |
| `results/ai/v2/ban_do.png` | hình vẽ lại |
| `results/ai/v2/duong_hoc.png` | hình vẽ lại |
| `results/ai/v2/huan_luyen.md` | khớp |
| `results/ai/vet_bay.png` | hình vẽ lại |
| `results/check.png` | hình vẽ lại |
| `results/gio.png` | hình vẽ lại |
| `results/gio_do.md` | đổi |
| `results/gio_do.png` | hình vẽ lại |
| `results/gio_do_pho.png` | hình vẽ lại |
| `results/y_tuong/TONG_HOP.md` | đổi |
| `results/y_tuong/doi_chung_wn15.md` | đổi |
| `results/y_tuong/doi_chung_wn15.png` | hình vẽ lại |
| `results/y_tuong/ems_ac_quy_bu_fc.md` | đổi |
| `results/y_tuong/ems_ac_quy_bu_fc.png` | hình vẽ lại |
| `results/y_tuong/lap_lich_px4.md` | đổi |
| `results/y_tuong/lap_lich_px4.png` | hình vẽ lại |
| `results/y_tuong/lenh_toc_do_doc.md` | đổi |
| `results/y_tuong/lenh_toc_do_doc.png` | hình vẽ lại |
| `results/y_tuong/re_cong_dan.md` | đổi |
| `results/y_tuong/re_cong_dan.png` | hình vẽ lại |

Quy ước: Actions chỉ commit results/ khi số liệu đổi; hình chỉ được commit cùng số liệu. Dòng có dấu `<!-- tl -->` (commit, thời điểm) không tính khi so. Xem docs/CI.md.
