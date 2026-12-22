# Kiểm tra và thí nghiệm tự động (tạo bởi scripts/ci.py)

Lần chạy: commit [`d6a9f65`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/d6a9f652964766392de5f129552c822b23e5c7bc), 2026-12-22 11:11 UTC, [xem trên GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51042599427) <!-- tl -->

- Mục chạy được: 9/9
- Số liệu trong results/: **có thay đổi** so với bản đã commit: `results/chung_minh_hong.md`, `results/y_tuong/TONG_HOP.md`, `results/y_tuong/dieu_khien_tecs.md`, `results/y_tuong/doi_chung_wn15.md`, `results/y_tuong/ems_ac_quy_bu_fc.md`, `results/y_tuong/ems_ba_vong_p1.md`, `results/y_tuong/ems_ecms_p3.md`, `results/y_tuong/ems_va_re_deu.md`, `results/y_tuong/ga_loc_thong_thap.md`, `results/y_tuong/governor_lenh.md`, `results/y_tuong/lap_lich_px4.md`, `results/y_tuong/lenh_toc_do_doc.md`, `results/y_tuong/leo_theo_cong_suat.md`, `results/y_tuong/re_cong_dan.md`
- Môi trường: Python 3.13.18, Linux 7.0.0-1020-azure (x86_64); numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)

| Mục | Lệnh | Seed chuỗi gió | Thời gian (s) | Kết quả |
|---|---|---|---|---|
| y_tuong | `python scripts/so_sanh_y_tuong.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 2827.7 | đạt |
| chung_minh_hong | `python scripts/chung_minh_hong.py` | 1, 2, 3 | 2262.7 | đạt |
| ai | `python scripts/ai_chay.py` | 900001, 900002 | 1480.3 | đạt |
| thu_gio | `python scripts/thu_gio.py` | 1, 2, 3, 4, 5 | 1912.6 | đạt |
| gio_do | `python scripts/thu_gio_do.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 | 2090.0 | đạt |
| T1 | `python scripts/thi_nghiem_T1.py` | không dùng số ngẫu nhiên | 794.8 | đạt |
| du_tru_on_dinh | `python scripts/du_tru_on_dinh.py` | không dùng số ngẫu nhiên | 114.9 | đạt |
| run_check | `python scripts/run_check.py` | không dùng số ngẫu nhiên | 129.8 | đạt |
| kiem_tra | `python -m pytest -q tests` | — | 903.4 | đạt — 89 passed in 901.66s (0:15:01) |

| File trong results/ | So với bản đã commit |
|---|---|
| `results/ai/huan_luyen.md` | khớp |
| `results/ai/so_sanh.md` | khớp |
| `results/ai/v2/huan_luyen.md` | khớp |
| `results/chung_minh_hong.md` | đổi |
| `results/chung_minh_hong.png` | hình vẽ lại |
| `results/chung_minh_hong_vet_bay.png` | hình vẽ lại |
| `results/gio_do.md` | khớp |
| `results/y_tuong/TONG_HOP.md` | đổi |
| `results/y_tuong/dieu_khien_tecs.md` | đổi |
| `results/y_tuong/doi_chung_wn15.md` | đổi |
| `results/y_tuong/ems_ac_quy_bu_fc.md` | đổi |
| `results/y_tuong/ems_ba_vong_p1.md` | đổi |
| `results/y_tuong/ems_ecms_p3.md` | đổi |
| `results/y_tuong/ems_va_re_deu.md` | đổi |
| `results/y_tuong/ga_loc_thong_thap.md` | đổi |
| `results/y_tuong/governor_lenh.md` | đổi |
| `results/y_tuong/lap_lich_px4.md` | đổi |
| `results/y_tuong/lenh_toc_do_doc.md` | đổi |
| `results/y_tuong/leo_theo_cong_suat.md` | đổi |
| `results/y_tuong/re_cong_dan.md` | đổi |

Quy ước: Actions chỉ commit results/ khi số liệu đổi; hình chỉ được commit cùng số liệu. Dòng có dấu `<!-- tl -->` (commit, thời điểm) không tính khi so. Xem docs/CI.md.
