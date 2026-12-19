# Dữ liệu rẽ góc cho mô hình AI (tạo bởi scripts/ai_sinh_du_lieu.py)

1600 mẫu, mỗi mẫu một lần mô phỏng mô hình đầy đủ qua một góc (sim/re_goc.py). Nhãn khó: chạm giới hạn cơ cấu chấp hành > 0.1 s, lệch đường bo > 10 m, lệch độ cao > 10 m, hoặc mất kiểm soát.

- Tỉ lệ khó: 74.9 % (1198/1600)
- Mất kiểm soát: 0; HỎNG theo giới hạn datasheet: 0

| Mức gió | Số mẫu | Tỉ lệ khó |
|---|---|---|
| khong | 324 | 50 % |
| bm_nhe | 312 | 69 % |
| bm_vua | 332 | 93 % |
| mil_nhe | 321 | 69 % |
| mil_vua | 311 | 94 % |

| φ_eq (độ) | Tỉ lệ khó |
|---|---|
| 10–15 | 39 % (221 mẫu) |
| 15–20 | 40 % (206 mẫu) |
| 20–25 | 52 % (236 mẫu) |
| 25–30 | 86 % (221 mẫu) |
| 30–35 | 100 % (230 mẫu) |
| 35–40 | 100 % (226 mẫu) |
| 40–45 | 100 % (260 mẫu) |

## Tái lập

- Code: commit [`ee1caa1`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ee1caa106634dd5c32cd52f88963ed25ac9a912c) <!-- tl -->
- Chạy lúc 2026-12-17 16:26 UTC <!-- tl -->
- Seed chuỗi gió: 2026
- Seed trên là seed bộ lấy mẫu điều kiện; seed chuỗi gió của từng mẫu lưu trong re_goc.npz
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
