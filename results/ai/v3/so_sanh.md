# Ablation AI Vòng 3: kịch bản đa cơ động 2 góc + leo/hạ + đổi tốc độ (tạo bởi scripts/ai_v3_chay.py)

So sánh có / không có AI Vòng 3 trên **24 kịch bản thử độc lập** (4 chế độ đa cơ động × 3 mức gió `{khong, bm_nhe, mil_vua}` × seed `[930001, 930002]`, không xuất hiện trong tập huấn luyện có seed `< 900000`). Trong từng kịch bản, cả ba cách bay trên **cùng điểm góc (`L1`, `L12`)**, **cùng thời điểm phát lệnh leo/hạ và đổi tốc (`t_bd`)**, **cùng cửa sổ chấm (`k0`)** và **cùng thời gian mô phỏng (`Tend`)** để gặp cùng chuỗi gió Dryden trên cả ba kênh `(u, v, w)`.

- **gap**: không AI, góc gấp (`R = 0`, đổi đoạn tại `w1` và `w2`).
- **hang_so**: không AI, φ cố định, `φ_eq = 10°` cho mọi kịch bản, chỉnh trên tập huấn luyện (tỉ lệ khó 18.2 % < 0.2).
- **ai_v3**: AI Vòng 3 (ngưỡng + dự phòng), chọn `φ_eq` lớn nhất trong `[10, 42]°` (bước 2°) có `P(khó Vòng 3) < 0.2`; không đạt thì rơi về dự phòng `φ_eq = 10°`. Phân bố `φ_eq` được AI chọn: trung vị 10° (nhỏ nhất 10°, lớn nhất 18°).
- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`)**: tổng số lần chạy HỎNG = **0/72** (`gap`: 0/24, `hang_so`: 0/24, `ai_v3`: 0/24); mất kiểm soát: `gap` 0/24, `hang_so` 0/24, `ai_v3` 0/24.

## Tổng quan (trung bình trên 24 kịch bản)

| Chỉ tiêu | gap | hang_so | ai_v3 |
|---|---|---|---|
| khó Vòng 3 (0/1) | 1 | 0.667 | 0.667 |
| chạm giới hạn cánh lái (s) | 1.65 | 0.208 | 0.211 |
| ga bị nguồn cắt (s) | 4.04 | 4.16 | 4.16 |
| lệch đường bo lớn nhất (m) | 102 | 11.3 | 11.4 |
| lệch độ cao so với lệnh dốc (m) | 40.5 | 7.64 | 7.85 |
| lệch ra ngoài góc lớn nhất (m) | 102 | 0 | 0 |
| cắt vào trong góc lớn nhất (m) | 101 | 104 | 94.8 |

## Theo mức gió

| Mức gió | Chỉ tiêu | gap | hang_so | ai_v3 |
|---|---|---|---|---|
| khong | số kịch bản khó Vòng 3 | 8/8 | 2/8 | 2/8 |
| khong | ga bị nguồn cắt TB (s) | 4.15 | 4.95 | 4.95 |
| khong | cắt vào trong góc TB (m) | 96.2 | 102.2 | 75.3 |
| bm_nhe | số kịch bản khó Vòng 3 | 8/8 | 6/8 | 6/8 |
| bm_nhe | ga bị nguồn cắt TB (s) | 3.77 | 2.96 | 2.96 |
| bm_nhe | cắt vào trong góc TB (m) | 103.0 | 104.0 | 104.0 |
| mil_vua | số kịch bản khó Vòng 3 | 8/8 | 8/8 | 8/8 |
| mil_vua | ga bị nguồn cắt TB (s) | 4.21 | 4.58 | 4.58 |
| mil_vua | cắt vào trong góc TB (m) | 104.4 | 105.2 | 105.2 |

## Theo chế độ đa cơ động

| Chế độ | Chỉ tiêu | gap | hang_so | ai_v3 |
|---|---|---|---|---|
| Hạ 25 m + giảm tốc 1 m/s (90°→75°) | số kịch bản khó Vòng 3 | 6/6 | 3/6 | 3/6 |
| Hạ 25 m + giảm tốc 1 m/s (90°→75°) | ga bị nguồn cắt TB (s) | 0.00 | 0.00 | 0.00 |
| Hạ 25 m + giảm tốc 1 m/s (90°→75°) | cắt vào trong góc TB (m) | 98.8 | 110.3 | 95.9 |
| Bay bằng + tăng tốc 1,5 m/s (75°→60°) | số kịch bản khó Vòng 3 | 6/6 | 4/6 | 4/6 |
| Bay bằng + tăng tốc 1,5 m/s (75°→60°) | ga bị nguồn cắt TB (s) | 0.00 | 0.00 | 0.00 |
| Bay bằng + tăng tốc 1,5 m/s (75°→60°) | cắt vào trong góc TB (m) | 82.3 | 73.4 | 61.5 |
| Leo 40 m + giữ tốc (80°→60°) | số kịch bản khó Vòng 3 | 6/6 | 3/6 | 3/6 |
| Leo 40 m + giữ tốc (80°→60°) | ga bị nguồn cắt TB (s) | 0.66 | 1.42 | 1.42 |
| Leo 40 m + giữ tốc (80°→60°) | cắt vào trong góc TB (m) | 95.3 | 95.3 | 85.8 |
| Leo 50 m + tăng tốc 2 m/s (95°→70°) | số kịch bản khó Vòng 3 | 6/6 | 6/6 | 6/6 |
| Leo 50 m + tăng tốc 2 m/s (95°→70°) | ga bị nguồn cắt TB (s) | 15.51 | 15.23 | 15.23 |
| Leo 50 m + tăng tốc 2 m/s (95°→70°) | cắt vào trong góc TB (m) | 128.4 | 136.2 | 136.2 |

## `ai_v3` so với `gap` (ghép cặp, `ai_v3 − gap`) — lợi ích của bo cung theo AI so với không bo

- Số cặp hợp lệ (không mất kiểm soát, 0 HỎNG datasheet): 24/24.
- khó Vòng 3: `gap` 24/24, `ai_v3` 16/24; `ai_v3` bỏ được ở 8 kịch bản, gây mới ở 0 (kiểm định dấu chính xác hai phía `p = 0.00781`).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Wilcoxon–Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cánh lái (s) | -1.16 [-4.77 – -0.89] | 24 / 0 / 0 | 7.3e-05 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-4.4 – 4.56] | 3 / 4 / 17 | 0.61 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | -86.8 [-125 – -55.9] | 24 / 0 / 0 | 8.3e-07 | tốt hơn |
| lệch độ cao so với lệnh dốc (m) | -26.8 [-76.2 – -11.9] | 24 / 0 / 0 | 8.3e-07 | tốt hơn |
| lệch ra ngoài góc lớn nhất (m) | -95.5 [-137 – -74.2] | 24 / 0 / 0 | 8.3e-07 | tốt hơn |
| cắt vào trong góc lớn nhất (m) | -2.66 [-42.6 – 14.2] | 14 / 10 / 0 | 0.53 | chưa khác rõ |

## `ai_v3` so với `hang_so` (ghép cặp, `ai_v3 − hang_so`) — ablation chính: AI Vòng 3 so với luật φ cố định tốt nhất

- Số cặp hợp lệ (không mất kiểm soát, 0 HỎNG datasheet): 24/24.
- khó Vòng 3: `hang_so` 16/24, `ai_v3` 16/24; `ai_v3` bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác hai phía `p = 1`).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Wilcoxon–Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cánh lái (s) | 0 [0 – 0.03] | 0 / 4 / 20 | 0.38 | chưa khác rõ |
| ga bị nguồn cắt (s) | 0 [0 – 0] | 0 / 0 / 24 | 1 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-0.36 – 0.651] | 2 / 4 / 18 | 0.58 | chưa khác rõ |
| lệch độ cao so với lệnh dốc (m) | 0 [-0.181 – 1.44] | 2 / 4 / 18 | 0.58 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 24 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | 0 [-43.1 – 0] | 6 / 0 / 18 | 0.19 | chưa khác rõ |

## `hang_so` so với `gap` (ghép cặp, `hang_so − gap`) — đối chứng: luật φ cố định so với không bo

- Số cặp hợp lệ (không mất kiểm soát, 0 HỎNG datasheet): 24/24.
- khó Vòng 3: `gap` 24/24, `hang_so` 16/24; `hang_so` bỏ được ở 8 kịch bản, gây mới ở 0 (kiểm định dấu chính xác hai phía `p = 0.00781`).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Wilcoxon–Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cánh lái (s) | -1.16 [-4.77 – -0.89] | 24 / 0 / 0 | 7.3e-05 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-4.4 – 4.56] | 3 / 4 / 17 | 0.61 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | -86.9 [-125 – -55.9] | 24 / 0 / 0 | 8.3e-07 | tốt hơn |
| lệch độ cao so với lệnh dốc (m) | -26.8 [-76.2 – -11.9] | 24 / 0 / 0 | 8.3e-07 | tốt hơn |
| lệch ra ngoài góc lớn nhất (m) | -95.5 [-137 – -74.2] | 24 / 0 / 0 | 8.3e-07 | tốt hơn |
| cắt vào trong góc lớn nhất (m) | 1.74 [-17.6 – 16.9] | 10 / 14 / 0 | 0.44 | chưa khác rõ |

## Chi tiết 24 kịch bản thử độc lập

| Chế độ | gió | seed | `φ_eq` (`hang_so` / `ai_v3`) | `P(khó)` AI | khó (`gap` / `hang_so` / `ai_v3`) | `t_pwr` (s): `gap` / `hang_so` / `ai_v3` | cắt góc (m): `gap` / `hang_so` / `ai_v3` |
|---|---|---|---|---|---|---|---|
| ha_giam_toc | khong | 930001 | 10° / 16° | 0.12 | có / không / không | 0.00 / 0.00 / 0.00 | 93 / 109 / 65 |
| ha_giam_toc | khong | 930002 | 10° / 16° | 0.12 | có / không / không | 0.00 / 0.00 / 0.00 | 92 / 108 / 65 |
| ha_giam_toc | bm_nhe | 930001 | 10° / 10° | 0.27 | có / có / có | 0.00 / 0.00 / 0.00 | 96 / 109 / 109 |
| ha_giam_toc | bm_nhe | 930002 | 10° / 10° | 0.27 | có / không / không | 0.00 / 0.00 / 0.00 | 105 / 113 / 113 |
| ha_giam_toc | mil_vua | 930001 | 10° / 10° | 0.98 | có / có / có | 0.00 / 0.00 / 0.00 | 94 / 109 / 109 |
| ha_giam_toc | mil_vua | 930002 | 10° / 10° | 0.98 | có / có / có | 0.00 / 0.00 / 0.00 | 113 / 115 / 115 |
| bang_tang_nhe | khong | 930001 | 10° / 18° | 0.13 | có / không / không | 0.00 / 0.00 / 0.00 | 79 / 72 / 36 |
| bang_tang_nhe | khong | 930002 | 10° / 18° | 0.13 | có / không / không | 0.00 / 0.00 / 0.00 | 79 / 72 / 36 |
| bang_tang_nhe | bm_nhe | 930001 | 10° / 10° | 0.12 | có / có / có | 0.00 / 0.00 / 0.00 | 81 / 72 / 72 |
| bang_tang_nhe | bm_nhe | 930002 | 10° / 10° | 0.12 | có / có / có | 0.00 / 0.00 / 0.00 | 87 / 75 / 75 |
| bang_tang_nhe | mil_vua | 930001 | 10° / 10° | 0.96 | có / có / có | 0.00 / 0.00 / 0.00 | 74 / 73 / 73 |
| bang_tang_nhe | mil_vua | 930002 | 10° / 10° | 0.96 | có / có / có | 0.00 / 0.00 / 0.00 | 94 / 76 / 76 |
| leo_giu_toc | khong | 930001 | 10° / 14° | 0.09 | có / không / không | 0.00 / 0.00 / 0.00 | 91 / 93 / 64 |
| leo_giu_toc | khong | 930002 | 10° / 14° | 0.09 | có / không / không | 0.00 / 0.00 / 0.00 | 91 / 93 / 64 |
| leo_giu_toc | bm_nhe | 930001 | 10° / 10° | 0.15 | có / không / không | 0.00 / 0.00 / 0.00 | 98 / 95 / 95 |
| leo_giu_toc | bm_nhe | 930002 | 10° / 10° | 0.15 | có / có / có | 0.00 / 0.00 / 0.00 | 98 / 95 / 95 |
| leo_giu_toc | mil_vua | 930001 | 10° / 10° | 0.89 | có / có / có | 0.00 / 0.00 / 0.00 | 93 / 99 / 99 |
| leo_giu_toc | mil_vua | 930002 | 10° / 10° | 0.89 | có / có / có | 3.93 / 8.49 / 8.49 | 100 / 97 / 97 |
| leo_tang_toc | khong | 930001 | 10° / 10° | 0.10 | có / có / có | 16.58 / 19.79 / 19.79 | 123 / 135 / 135 |
| leo_tang_toc | khong | 930002 | 10° / 10° | 0.10 | có / có / có | 16.60 / 19.78 / 19.78 | 123 / 135 / 135 |
| leo_tang_toc | bm_nhe | 930001 | 10° / 10° | 0.38 | có / có / có | 12.77 / 8.37 / 8.37 | 131 / 135 / 135 |
| leo_tang_toc | bm_nhe | 930002 | 10° / 10° | 0.38 | có / có / có | 17.39 / 15.34 / 15.34 | 128 / 139 / 139 |
| leo_tang_toc | mil_vua | 930001 | 10° / 10° | 0.84 | có / có / có | 7.45 / 4.72 / 4.72 | 137 / 134 / 134 |
| leo_tang_toc | mil_vua | 930002 | 10° / 10° | 0.84 | có / có / có | 22.28 / 23.41 / 23.41 | 129 / 140 / 140 |

Hình vết bay 2D và đáp ứng độ cao / cắt công suất nguồn: [vet_bay.png](vet_bay.png).

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 16:49 UTC <!-- tl -->
- Seed chuỗi gió: 930001, 930002
- Mô hình: results/ai/v3/mo_hinh.json; P_SAO = 0.2; φ cố định dự phòng = 10°
- Siêu tham số nhãn khó Vòng 3: T_GH = 0.1 s, T_PWR = 2 s, E_MAX = 10 m, H_MAX = 10 m
- scikit-learn ghim ở requirements.txt
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
