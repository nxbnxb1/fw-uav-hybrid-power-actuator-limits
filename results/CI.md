# Kiểm tra và thí nghiệm tự động (tạo bởi scripts/ci.py)

Lần chạy: commit [`33aefc5`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/33aefc5f2f0da43c9df245b7461ce729039b58a2), 2026-12-24 17:08 UTC, [xem trên GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51631254203) <!-- tl -->

- Mục chạy được: 10/10
- Số liệu trong results/: **có thay đổi** so với bản đã commit: `results/ai/huan_luyen.md`, `results/ai/so_sanh.md`, `results/ai/v2/huan_luyen.md`, `results/gio_do.md`, `results/y_tuong/TONG_HOP.md`, `results/y_tuong/dieu_khien_tecs.md`, `results/y_tuong/doi_chung_wn15.md`, `results/y_tuong/ems_ac_quy_bu_fc.md`, `results/y_tuong/ems_ba_vong_p1.md`, `results/y_tuong/ems_ecms_p3.md`, `results/y_tuong/ems_va_re_deu.md`, `results/y_tuong/ga_loc_thong_thap.md`, `results/y_tuong/governor_lenh.md`, `results/y_tuong/lap_lich_px4.md`, `results/y_tuong/lenh_toc_do_doc.md`, `results/y_tuong/leo_theo_cong_suat.md`, `results/y_tuong/re_cong_dan.md`
- Môi trường: Python 3.13.18, Linux 7.0.0-1018-aws (x86_64); Linux 7.0.0-1020-azure (x86_64); numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)

| Mục | Lệnh | Seed chuỗi gió | Thời gian (s) | Kết quả |
|---|---|---|---|---|
| y_tuong | `python scripts/so_sanh_y_tuong.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 1218.6 | đạt |
| chung_minh_hong | `python scripts/chung_minh_hong.py` | 1, 2, 3 | 626.4 | đạt |
| ai | `python scripts/ai_chay.py` | 900001, 900002 | 351.8 | đạt |
| thu_gio | `python scripts/thu_gio.py` | 1, 2, 3, 4, 5 | 358.3 | đạt |
| gio_do | `python scripts/thu_gio_do.py` | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 | 474.4 | đạt |
| T1 | `python scripts/thi_nghiem_T1.py` | không dùng số ngẫu nhiên | 63.7 | đạt |
| du_tru_on_dinh | `python scripts/du_tru_on_dinh.py` | không dùng số ngẫu nhiên | 12.8 | đạt |
| run_check | `python scripts/run_check.py` | không dùng số ngẫu nhiên | 16.3 | đạt |
| so_sanh | `python scripts/so_sanh_phuong_phap.py tong_hop` | xem file kết quả | 7.7 | đạt |
| kiem_tra | `python -m pytest -q tests` | — | 314.1 | đạt — 219 passed in 313.31s (0:05:13) |

| File trong results/ | So với bản đã commit |
|---|---|
| `results/ai/huan_luyen.md` | đổi |
| `results/ai/so_sanh.md` | đổi |
| `results/ai/v2/huan_luyen.md` | đổi |
| `results/chung_minh_hong.md` | khớp |
| `results/gio_do.md` | đổi |
| `results/gio_do.png` | hình vẽ lại |
| `results/so_sanh_phuong_phap.md` | khớp |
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
