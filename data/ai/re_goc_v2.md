# Dữ liệu rẽ góc vòng 2: nhãn tương đối (tạo bởi scripts/ai_sinh_du_lieu.py --vong2)

1600 mẫu, cùng điều kiện và cùng seed chuỗi gió như vòng 1 (data/ai/re_goc.md). Mỗi mẫu hai lần mô phỏng mô hình đầy đủ: bay qua góc, và bay thẳng cùng chuỗi gió, cùng Tend (sim/re_goc.chay_thang).

- **kho** (nhãn tuyệt đối, như vòng 1): chạm giới hạn cơ cấu chấp hành > 0.1 s, lệch đường bo > 10 m, lệch độ cao > 10 m, hoặc mất kiểm soát.
- **kho_thang**: chính lần bay THẲNG đã khó theo cùng tiêu chí, trong cùng cửa sổ thời gian (khó do nhiễu loạn, không do rẽ).
- **kho_rel** (nhãn tương đối, dùng cho mô hình vòng 2): cùng ngưỡng, nhưng chỉ tính phần vượt lần bay thẳng cùng lúc (sim/re_goc.tuong_doi).

- Kiểm tra tái lập: nhãn tuyệt đối trùng vòng 1 ở 1600/1600 mẫu.

- Tỉ lệ: kho 74.9 %, kho_thang 30.9 %, kho_rel 69.2 %
- Mất kiểm soát: 0; HỎNG theo giới hạn datasheet: 0

| Mức gió | Số mẫu | kho | kho_thang | kho_rel |
|---|---|---|---|---|
| khong | 324 | 50 % | 0 % | 51 % |
| bm_nhe | 312 | 69 % | 9 % | 67 % |
| bm_vua | 332 | 93 % | 66 % | 83 % |
| mil_nhe | 321 | 69 % | 14 % | 67 % |
| mil_vua | 311 | 94 % | 65 % | 79 % |

| φ_eq (độ) | Số mẫu | kho | kho_rel | kho_rel khi gió vừa |
|---|---|---|---|---|
| 10–15 | 221 | 39 % | 20 % | 41 % (91 mẫu) |
| 15–20 | 206 | 40 % | 23 % | 49 % (82 mẫu) |
| 20–25 | 236 | 52 % | 47 % | 74 % (92 mẫu) |
| 25–30 | 221 | 86 % | 86 % | 98 % (86 mẫu) |
| 30–35 | 230 | 100 % | 100 % | 100 % (90 mẫu) |
| 35–40 | 226 | 100 % | 100 % | 100 % (99 mẫu) |
| 40–45 | 260 | 100 % | 100 % | 100 % (103 mẫu) |

## Tái lập

- Code: commit [`3c053b4`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/3c053b443fde08704a2627b4fd0d9d5b59c89437) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-18 11:37 UTC <!-- tl -->
- Seed chuỗi gió: 2026
- Seed trên là seed bộ lấy mẫu điều kiện; seed chuỗi gió của từng mẫu lưu trong re_goc_v2.npz
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
