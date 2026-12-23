# Kiểm tra và thí nghiệm tự động (tạo bởi scripts/ci.py)

Lần chạy: commit [`de38a75`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/de38a75f64caf291d6777ead5ddb4b5ad9b7975f), 2026-12-23 06:52 UTC, [xem trên GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51269957510) <!-- tl -->

- Mục chạy được: 9/9
- Số liệu trong results/: **có thay đổi** so với bản đã commit: `results/chung_minh_hong.md`, `results/y_tuong/dieu_khien_tecs.md`, `results/y_tuong/doi_chung_wn15.md`, `results/y_tuong/ems_ac_quy_bu_fc.md`, `results/y_tuong/ems_va_re_deu.md`
- Môi trường: Python 3.13.18, Linux 7.0.0-1018-aws (x86_64); Linux 7.0.0-1020-azure (x86_64); numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)

| Mục | Lệnh | Seed chuỗi gió | Thời gian (s) | Kết quả |
|---|---|---|---|---|
| y_tuong | `python scripts/so_sanh_y_tuong.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 1060.0 | đạt |
| chung_minh_hong | `python scripts/chung_minh_hong.py` | 1, 2, 3 | 466.2 | đạt |
| ai | `python scripts/ai_chay.py` | 900001, 900002 | 206.5 | đạt |
| thu_gio | `python scripts/thu_gio.py` | 1, 2, 3, 4, 5 | 358.9 | đạt |
| gio_do | `python scripts/thu_gio_do.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 | 692.3 | đạt |
| T1 | `python scripts/thi_nghiem_T1.py` | không dùng số ngẫu nhiên | 81.6 | đạt |
| du_tru_on_dinh | `python scripts/du_tru_on_dinh.py` | không dùng số ngẫu nhiên | 12.5 | đạt |
| run_check | `python scripts/run_check.py` | không dùng số ngẫu nhiên | 13.9 | đạt |
| kiem_tra | `python -m pytest -q tests` | — | 73.2 | đạt — 122 passed in 72.72s (0:01:12) |

| File trong results/ | So với bản đã commit |
|---|---|
| `results/ai/huan_luyen.md` | khớp |
| `results/ai/so_sanh.md` | khớp |
| `results/ai/v2/huan_luyen.md` | khớp |
| `results/chung_minh_hong.md` | đổi |
| `results/chung_minh_hong.png` | hình vẽ lại |
| `results/gio_do.md` | khớp |
| `results/gio_do.png` | hình vẽ lại |
| `results/y_tuong/TONG_HOP.md` | khớp |
| `results/y_tuong/dieu_khien_tecs.md` | đổi |
| `results/y_tuong/doi_chung_wn15.md` | đổi |
| `results/y_tuong/ems_ac_quy_bu_fc.md` | đổi |
| `results/y_tuong/ems_ba_vong_p1.md` | khớp |
| `results/y_tuong/ems_ecms_p3.md` | khớp |
| `results/y_tuong/ems_va_re_deu.md` | đổi |
| `results/y_tuong/ga_loc_thong_thap.md` | khớp |
| `results/y_tuong/governor_lenh.md` | khớp |
| `results/y_tuong/lap_lich_px4.md` | khớp |
| `results/y_tuong/lenh_toc_do_doc.md` | khớp |
| `results/y_tuong/leo_theo_cong_suat.md` | khớp |
| `results/y_tuong/re_cong_dan.md` | khớp |

Quy ước: Actions chỉ commit results/ khi số liệu đổi; hình chỉ được commit cùng số liệu. Dòng có dấu `<!-- tl -->` (commit, thời điểm) không tính khi so. Xem docs/CI.md.
