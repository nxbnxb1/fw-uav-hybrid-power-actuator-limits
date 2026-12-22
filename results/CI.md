# Kiểm tra và thí nghiệm tự động (tạo bởi scripts/ci.py)

Lần chạy: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2), 2026-12-21 17:49 UTC, [xem trên GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->

- Mục chạy được: 8/8
- Số liệu trong results/: **có thay đổi** so với bản đã commit: `results/ai/so_sanh.md`, `results/check.txt`, `results/gio_do.md`, `results/y_tuong/TONG_HOP.md`, `results/y_tuong/dieu_khien_tecs.md`, `results/y_tuong/doi_chung_wn15.md`, `results/y_tuong/ems_ac_quy_bu_fc.md`, `results/y_tuong/ems_ba_vong_p1.md`, `results/y_tuong/ems_ecms_p3.md`, `results/y_tuong/ems_va_re_deu.md`, `results/y_tuong/ga_loc_thong_thap.md`, `results/y_tuong/governor_lenh.md`, `results/y_tuong/lap_lich_px4.md`, `results/y_tuong/lenh_toc_do_doc.md`, `results/y_tuong/leo_theo_cong_suat.md`, `results/y_tuong/re_cong_dan.md`
- Môi trường: Python 3.13.18, Linux 7.0.0-1020-azure (x86_64); numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)

| Mục | Lệnh | Seed chuỗi gió | Thời gian (s) | Kết quả |
|---|---|---|---|---|
| y_tuong | `python scripts/so_sanh_y_tuong.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 2545.2 | đạt |
| ai | `python scripts/ai_chay.py` | 900001, 900002 | 1516.5 | đạt |
| thu_gio | `python scripts/thu_gio.py` | 1, 2, 3, 4, 5 | 1623.6 | đạt |
| gio_do | `python scripts/thu_gio_do.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 | 1629.1 | đạt |
| T1 | `python scripts/thi_nghiem_T1.py` | không dùng số ngẫu nhiên | 778.4 | đạt |
| du_tru_on_dinh | `python scripts/du_tru_on_dinh.py` | không dùng số ngẫu nhiên | 109.5 | đạt |
| run_check | `python scripts/run_check.py` | không dùng số ngẫu nhiên | 108.9 | đạt |
| kiem_tra | `python -m pytest -q tests` | — | 651.7 | đạt — 69 passed in 649.94s (0:10:49) |

| File trong results/ | So với bản đã commit |
|---|---|
| `results/T1.png` | hình vẽ lại |
| `results/T1_doc.png` | hình vẽ lại |
| `results/ai/huan_luyen.md` | khớp |
| `results/ai/so_sanh.md` | đổi |
| `results/ai/v2/huan_luyen.md` | khớp |
| `results/ai/vet_bay.png` | hình vẽ lại |
| `results/check.png` | hình vẽ lại |
| `results/check.txt` | đổi |
| `results/gio.png` | hình vẽ lại |
| `results/gio_do.md` | đổi |
| `results/gio_do.png` | hình vẽ lại |
| `results/gio_do_pho.png` | hình vẽ lại |
| `results/y_tuong/TONG_HOP.md` | đổi |
| `results/y_tuong/dieu_khien_tecs.md` | đổi |
| `results/y_tuong/dieu_khien_tecs.png` | hình vẽ lại |
| `results/y_tuong/doi_chung_wn15.md` | đổi |
| `results/y_tuong/doi_chung_wn15.png` | hình vẽ lại |
| `results/y_tuong/ems_ac_quy_bu_fc.md` | đổi |
| `results/y_tuong/ems_ac_quy_bu_fc.png` | hình vẽ lại |
| `results/y_tuong/ems_ba_vong_p1.md` | đổi |
| `results/y_tuong/ems_ba_vong_p1.png` | hình vẽ lại |
| `results/y_tuong/ems_ecms_p3.md` | đổi |
| `results/y_tuong/ems_ecms_p3.png` | hình vẽ lại |
| `results/y_tuong/ems_va_re_deu.md` | đổi |
| `results/y_tuong/ems_va_re_deu.png` | hình vẽ lại |
| `results/y_tuong/ga_loc_thong_thap.md` | đổi |
| `results/y_tuong/ga_loc_thong_thap.png` | hình vẽ lại |
| `results/y_tuong/governor_lenh.md` | đổi |
| `results/y_tuong/governor_lenh.png` | hình vẽ lại |
| `results/y_tuong/lap_lich_px4.md` | đổi |
| `results/y_tuong/lap_lich_px4.png` | hình vẽ lại |
| `results/y_tuong/lenh_toc_do_doc.md` | đổi |
| `results/y_tuong/lenh_toc_do_doc.png` | hình vẽ lại |
| `results/y_tuong/leo_theo_cong_suat.md` | đổi |
| `results/y_tuong/leo_theo_cong_suat.png` | hình vẽ lại |
| `results/y_tuong/re_cong_dan.md` | đổi |
| `results/y_tuong/re_cong_dan.png` | hình vẽ lại |

Quy ước: Actions chỉ commit results/ khi số liệu đổi; hình chỉ được commit cùng số liệu. Dòng có dấu `<!-- tl -->` (commit, thời điểm) không tính khi so. Xem docs/CI.md.
