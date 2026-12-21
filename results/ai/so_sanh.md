# Có / không có mô hình AI khi rẽ, cùng kịch bản và cùng chuỗi gió (tạo bởi scripts/ai_so_sanh.py)

Issue #1 mục 6, ablation vòng 1 và vòng 2. 54 kịch bản: V ∈ {24,5; 26,5; 28,5} m/s × Δχ ∈ {45, 75, 105}° × gió {không, BM vừa, MIL vừa} × seed [900001, 900002] (chưa dùng khi huấn luyện), rẽ trái/phải xen kẽ. Trong một kịch bản mọi cách gặp cùng một chuỗi gió (cùng seed, cùng điểm góc, cùng Tend nên giống cả ba kênh u, v, w), và có thêm một lần bay thẳng cùng chuỗi gió để chấm phần khó do rẽ gây ra (nhãn tương đối, sim/re_goc.tuong_doi).

- **gap**: không AI, góc gấp (đổi đoạn khi qua điểm góc).
- **hang_so**: φ_eq = 15° cho mọi góc, chỉnh trên nhãn tuyệt đối của tập huấn luyện (không φ_eq nào có tỉ lệ khó dưới 0.2, lấy φ_eq có tỉ lệ khó nhỏ nhất, 40 %).
- **ai**: mô hình vòng 1, φ_eq lớn nhất có P(khó) < 0.2, không đạt thì φ có P nhỏ nhất. Không gió: trung vị 22.5°; gió vừa: trung vị 10°.
- **hang_so_v2**: φ_eq = 12.5° cho mọi góc, chỉnh trên nhãn tương đối của tập huấn luyện (tỉ lệ khó do rẽ 20 % < 0.2).
- **ai_v2**: mô hình vòng 2, φ_eq lớn nhất có P(khó do rẽ) < 0.2, không đạt thì giữ 12.5° của hang_so_v2. Không gió: trung vị 22.5°; gió vừa: trung vị 12.5°.
- **ai_v2_cp**: mô hình vòng 2, φ_eq nhỏ nhất hóa 100·P(khó do rẽ) + cắt góc hình học [m]. Không gió: trung vị 20°; gió vừa: trung vị 18.75°.

Nhãn **khó do rẽ** (tương đối) dùng cùng ngưỡng với nhãn **khó tuyệt đối**, nhưng chỉ tính phần vượt lần bay thẳng cùng lúc. Khi không gió, hai nhãn trùng nhau.

## Tổng quan (trung bình trên các kịch bản)

| Chỉ tiêu | gap | hang_so | ai | hang_so_v2 | ai_v2 | ai_v2_cp |
|---|---|---|---|---|---|---|
| khó do rẽ (0/1) | 1 | 0.278 | 0.259 | 0.259 | 0.259 | 0.315 |
| khó tuyệt đối (0/1) | 1 | 0.426 | 0.463 | 0.481 | 0.444 | 0.481 |
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 1.26 | 0.216 | 0.148 | 0.144 | 0.158 | 1.09 |
| lệch đường bo do rẽ (m) | 78.5 | 5.1 | 5.55 | 4.61 | 5.4 | 15.4 |
| chênh độ cao do rẽ (m) | 25 | 3.5 | 2.97 | 2.68 | 3.91 | 12.5 |
| chạm giới hạn cơ cấu chấp hành (s) | 1.98 | 0.97 | 0.975 | 0.925 | 0.94 | 1.78 |
| lệch đường bo lớn nhất (m) | 81.7 | 9.2 | 10.5 | 9.39 | 9.77 | 18.5 |
| lệch độ cao lớn nhất (m) | 25.8 | 5.7 | 6.21 | 5.43 | 6.18 | 14.3 |
| lệch ra ngoài góc lớn nhất (m) | 81.7 | 0 | 0 | 0 | 0 | 3.21 |
| cắt vào trong góc lớn nhất (m) | 80.5 | 56.7 | 70.3 | 69.8 | 51.7 | 42.5 |
| ga bị nguồn cắt (s) | 0.203 | 0.0217 | 0.0224 | 0.0228 | 0.0211 | 0.121 |
| HỎNG datasheet (số kịch bản) | 0/54 | 0/54 | 0/54 | 0/54 | 0/54 | 0/54 |

## Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`)

Kiểm tra tự động giới hạn datasheet cho từng lần bay qua góc (`chay_goc`); nếu một cách HỎNG vượt giới hạn datasheet ở kịch bản nào thì cặp đó được đánh dấu `hop_le=False` và loại khỏi kiểm định ghép cặp `ghep_cap`.

| Cách | HỎNG datasheet / tổng kịch bản | Trạng thái |
|---|---|---|
| gap | 0/54 | đạt (0/54) |
| hang_so | 0/54 | đạt (0/54) |
| ai | 0/54 | đạt (0/54) |
| hang_so_v2 | 0/54 | đạt (0/54) |
| ai_v2 | 0/54 | đạt (0/54) |
| ai_v2_cp | 0/54 | đạt (0/54) |
| cp25 | 0/54 | đạt (0/54) |
| cp50 | 0/54 | đạt (0/54) |
| cp200 | 0/54 | đạt (0/54) |

Tổng số lần HỎNG vượt giới hạn datasheet trên 54 kịch bản: **0/54** ở mọi cách (tổng **0/486** lần chạy qua 9 cách).

## Theo mức gió

| Gió | Chỉ tiêu | gap | hang_so | ai | hang_so_v2 | ai_v2 | ai_v2_cp |
|---|---|---|---|---|---|---|---|
| không | số kịch bản khó do rẽ | 18/18 | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| không | số kịch bản khó tuyệt đối | 18/18 | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| không | cắt vào trong góc, trung bình (m) | 83 | 57 | 32 | 70 | 33 | 37 |
| vừa (BM, MIL) | số kịch bản khó do rẽ | 36/36 | 15/36 | 14/36 | 14/36 | 14/36 | 17/36 |
| vừa (BM, MIL) | số kịch bản khó tuyệt đối | 36/36 | 23/36 | 25/36 | 26/36 | 24/36 | 26/36 |
| vừa (BM, MIL) | cắt vào trong góc, trung bình (m) | 79 | 57 | 89 | 70 | 61 | 45 |

## ai so với gap (ghép cặp, ai − gap) — vòng 1

- khó do rẽ: gap 54/54, ai 14/54; ai bỏ được ở 40 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1.82e-12).
- khó tuyệt đối: gap 54/54, ai 25/54; ai bỏ được ở 29 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 3.73e-09).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | -0.42 [-6.53 – -0.35] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch đường bo do rẽ (m) | -76.8 [-137 – -29.9] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| chênh độ cao do rẽ (m) | -21.7 [-51.7 – -6.19] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| chạm giới hạn cơ cấu chấp hành (s) | -0.56 [-5.55 – -0.37] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch đường bo lớn nhất (m) | -73.7 [-137 – -27.2] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch độ cao lớn nhất (m) | -19.5 [-43.5 – -1.48] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch ra ngoài góc lớn nhất (m) | -84.7 [-144 – -33.2] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| cắt vào trong góc lớn nhất (m) | -11.4 [-76 – 62.3] | 36 / 18 / 0 | 0.08 | chưa khác rõ |
| ga bị nguồn cắt (s) | 0 [-3.32 – 0] | 4 / 0 / 50 | 0.08 | chưa khác rõ |

## ai so với hang_so (ghép cặp, ai − hang_so) — vòng 1, ablation chính

- khó do rẽ: hang_so 15/54, ai 14/54; ai bỏ được ở 1 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so 23/54, ai 25/54; ai bỏ được ở 0 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 0.5).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.02 [-1.66 – 0.12] | 12 / 39 / 3 | 0.78 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0.613 [-2.03 – 3.19] | 19 / 35 / 0 | 0.1 | chưa khác rõ |
| chênh độ cao do rẽ (m) | -0.709 [-5.04 – 4.87] | 33 / 21 / 0 | 0.78 | chưa khác rõ |
| chạm giới hạn cơ cấu chấp hành (s) | 0.025 [-0.83 – 0.87] | 11 / 40 / 3 | 0.076 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 1.1 [-2.9 – 6.08] | 13 / 41 / 0 | 1.2e-05 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.155 [-4.85 – 4.88] | 24 / 30 / 0 | 0.78 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | 13.3 [-52.5 – 66] | 18 / 36 / 0 | 0.035 | xấu hơn |
| ga bị nguồn cắt (s) | 0 [0 – 0.04] | 0 / 1 / 53 | 0.95 | chưa khác rõ |

## ai_v2 so với hang_so_v2 (ghép cặp, ai_v2 − hang_so_v2) — vòng 2, ablation chính

- khó do rẽ: hang_so_v2 14/54, ai_v2 14/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so_v2 26/54, ai_v2 24/54; ai_v2 bỏ được ở 2 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 0.5).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-0.01 – 0.06] | 3 / 22 / 29 | 0.00024 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0.0801 [-1.37 – 4.89] | 3 / 27 / 24 | 0.00024 | xấu hơn |
| chênh độ cao do rẽ (m) | 0.146 [-1.39 – 4.89] | 1 / 29 / 24 | 4.3e-05 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0 [-0.01 – 0.06] | 3 / 22 / 29 | 0.00024 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-5.19 – 2.32] | 6 / 24 / 24 | 0.088 | chưa khác rõ |
| lệch độ cao lớn nhất (m) | 0 [-3.32 – 4.89] | 4 / 26 / 24 | 0.0013 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -9.08 [-77.9 – 0] | 30 / 0 / 24 | 1.9e-05 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.09 – 0] | 1 / 0 / 53 | 0.95 | chưa khác rõ |

## ai_v2_cp so với hang_so_v2 (ghép cặp, ai_v2_cp − hang_so_v2) — vòng 2

- khó do rẽ: hang_so_v2 14/54, ai_v2_cp 17/54; ai_v2_cp bỏ được ở 0 kịch bản, gây mới ở 3 (kiểm định dấu chính xác p = 0.25).
- khó tuyệt đối: hang_so_v2 26/54, ai_v2_cp 26/54; ai_v2_cp bỏ được ở 2 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.02 [-0.02 – 8.83] | 5 / 42 / 7 | 2.3e-07 | xấu hơn |
| lệch đường bo do rẽ (m) | 1.45 [-1.37 – 53.8] | 5 / 49 / 0 | 4.9e-07 | xấu hơn |
| chênh độ cao do rẽ (m) | 1.88 [-4.47 – 60.7] | 4 / 50 / 0 | 2.3e-07 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0.02 [-0.05 – 8.25] | 5 / 41 / 8 | 5.1e-07 | xấu hơn |
| lệch đường bo lớn nhất (m) | 1.29 [-5.19 – 51.5] | 10 / 44 / 0 | 5.6e-06 | xấu hơn |
| lệch độ cao lớn nhất (m) | 1.15 [-0.746 – 59.5] | 7 / 47 / 0 | 5.1e-07 | xấu hơn |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 40] | 0 / 6 / 48 | 0.11 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -23.7 [-87.5 – 26] | 44 / 10 / 0 | 1.8e-06 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.09 – 3.31] | 1 / 2 / 51 | 0.57 | chưa khác rõ |

## ai_v2 so với hang_so (ghép cặp, ai_v2 − hang_so) — vòng 2 so với luật cố định của vòng 1 (φ_eq lớn hơn, cắt góc ít hơn)

- khó do rẽ: hang_so 15/54, ai_v2 14/54; ai_v2 bỏ được ở 1 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so 23/54, ai_v2 24/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 1 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.02 [-1.55 – 0.22] | 12 / 31 / 11 | 1 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0.261 [-2.16 – 1.88] | 23 / 31 / 0 | 0.27 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 0.787 [-4.07 – 4.87] | 20 / 34 / 0 | 1 | chưa khác rõ |
| chạm giới hạn cơ cấu chấp hành (s) | 0.02 [-1.38 – 0.35] | 11 / 31 / 12 | 0.48 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0.748 [-2.76 – 2.2] | 14 / 40 / 0 | 0.0023 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.389 [-5.37 – 4.88] | 19 / 35 / 0 | 0.55 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -4.22 [-52.5 – 23.1] | 30 / 24 / 0 | 1 | chưa khác rõ |
| ga bị nguồn cắt (s) | 0 [-0.03 – 0] | 1 / 0 / 53 | 1 | chưa khác rõ |

## ai_v2 so với ai (ghép cặp, ai_v2 − ai) — vòng 2 so với vòng 1

- khó do rẽ: ai 14/54, ai_v2 14/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: ai 25/54, ai_v2 24/54; ai_v2 bỏ được ở 1 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-0.16 – 0.29] | 22 / 10 / 22 | 1 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0 [-2.78 – 1.95] | 22 / 16 / 16 | 1 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 0.73 [-2.69 – 5.14] | 7 / 31 / 16 | 0.0005 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0 [-0.55 – 0.3] | 22 / 9 / 23 | 0.73 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-8.36 – 1.85] | 24 / 14 / 16 | 0.045 | chưa khác rõ |
| lệch độ cao lớn nhất (m) | 0 [-3.43 – 2.58] | 18 / 20 / 16 | 1 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -14.5 [-84.9 – 5.35] | 36 / 2 / 16 | 1.5e-06 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.07 – 0] | 1 / 0 / 53 | 1 | chưa khác rõ |

## ai_v2_cp so với ai (ghép cặp, ai_v2_cp − ai) — vòng 2 so với vòng 1

- khó do rẽ: ai 14/54, ai_v2_cp 17/54; ai_v2_cp bỏ được ở 0 kịch bản, gây mới ở 3 (kiểm định dấu chính xác p = 0.25).
- khó tuyệt đối: ai 25/54, ai_v2_cp 26/54; ai_v2_cp bỏ được ở 1 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-0.04 – 8.94] | 26 / 18 / 10 | 0.5 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0 [-2.78 – 52] | 23 / 25 / 6 | 0.03 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 1.36 [-3.21 – 61.4] | 17 / 31 / 6 | 0.0026 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0 [-0.08 – 7.81] | 25 / 19 / 10 | 0.5 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-8.36 – 48.9] | 23 / 25 / 6 | 0.52 | chưa khác rõ |
| lệch độ cao lớn nhất (m) | 0.179 [-3.21 – 59] | 20 / 28 / 6 | 0.1 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 40] | 0 / 6 / 48 | 0.19 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -5.86 [-122 – 21] | 28 / 20 / 6 | 0.0028 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.07 – 3.31] | 1 / 2 / 51 | 0.57 | chưa khác rõ |

## Độ nhạy của ai_v2_cp với C (SIÊU THAM SỐ; phương án chính C = 100 m chọn trước khi chạy)

| C (m) | φ_eq trung vị: không gió / gió vừa | khó do rẽ: không gió / gió vừa | cắt vào trong góc TB (m): không gió / gió vừa |
|---|---|---|---|
| 25 | 22.5° / 45° | 8/18 / 30/36 | 29 / 36 |
| 50 | 22.5° / 45° | 0/18 / 25/36 | 34 / 37 |
| 100 | 20° / 18.75° | 0/18 / 17/36 | 37 / 45 |
| 200 | 20° / 15° | 0/18 / 14/36 | 40 / 55 |

## Từng kịch bản

| V | Δχ | gió | seed | φ_eq: ai / ai_v2 / ai_v2_cp | P khó do rẽ (ai_v2_cp) | khó do rẽ: hang_so_v2 / ai / ai_v2 / ai_v2_cp | cắt vào trong (m): hang_so_v2 / ai / ai_v2 / ai_v2_cp |
|---|---|---|---|---|---|---|---|
| 24.5 | 45 | khong | 900001 | 20 / 20 / 17.5 | 0.03 | không / không / không / không | 17 / 8 / 8 / 10 |
| 24.5 | 45 | khong | 900002 | 20 / 20 / 17.5 | 0.03 | không / không / không / không | 17 / 8 / 8 / 10 |
| 24.5 | 45 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 19 / 25 / 19 / 28 |
| 24.5 | 45 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 13 / 18 / 13 / 39 |
| 24.5 | 45 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 19 / 26 / 19 / 29 |
| 24.5 | 45 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 13 / 18 / 13 / 38 |
| 24.5 | 75 | khong | 900001 | 22.5 / 22.5 / 20 | 0.07 | không / không / không / không | 54 / 26 / 26 / 30 |
| 24.5 | 75 | khong | 900002 | 22.5 / 22.5 / 20 | 0.07 | không / không / không / không | 54 / 26 / 26 / 31 |
| 24.5 | 75 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 54 / 68 / 54 / 22 |
| 24.5 | 75 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 53 / 69 / 53 / 64 |
| 24.5 | 75 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 54 / 68 / 54 / 30 |
| 24.5 | 75 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 52 / 68 / 52 / 61 |
| 24.5 | 105 | khong | 900001 | 22.5 / 22.5 / 22.5 | 0.15 | không / không / không / không | 106 / 55 / 55 / 55 |
| 24.5 | 105 | khong | 900002 | 22.5 / 22.5 / 22.5 | 0.15 | không / không / không / không | 106 / 55 / 55 / 55 |
| 24.5 | 105 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 109 / 137 / 109 / 59 |
| 24.5 | 105 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 107 / 137 / 107 / 36 |
| 24.5 | 105 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 108 / 136 / 108 / 58 |
| 24.5 | 105 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 108 / 137 / 108 / 41 |
| 26.5 | 45 | khong | 900001 | 22.5 / 22.5 / 17.5 | 0.01 | không / không / không / không | 20 / 8 / 8 / 12 |
| 26.5 | 45 | khong | 900002 | 22.5 / 22.5 / 17.5 | 0.01 | không / không / không / không | 20 / 8 / 8 / 12 |
| 26.5 | 45 | bm_vua | 900001 | 10 / 12.5 / 10 | 0.08 | không / không / không / không | 22 / 30 / 22 / 30 |
| 26.5 | 45 | bm_vua | 900002 | 10 / 12.5 / 10 | 0.08 | có / có / có / có | 17 / 23 / 17 / 23 |
| 26.5 | 45 | mil_vua | 900001 | 10 / 12.5 / 10 | 0.10 | không / không / không / không | 22 / 30 / 22 / 30 |
| 26.5 | 45 | mil_vua | 900002 | 10 / 12.5 / 10 | 0.10 | không / không / không / không | 16 / 22 / 16 / 22 |
| 26.5 | 75 | khong | 900001 | 22.5 / 22.5 / 20 | 0.03 | không / không / không / không | 64 / 31 / 31 / 36 |
| 26.5 | 75 | khong | 900002 | 22.5 / 22.5 / 20 | 0.03 | không / không / không / không | 64 / 31 / 31 / 36 |
| 26.5 | 75 | bm_vua | 900001 | 10 / 12.5 / 15 | 0.24 | không / không / không / không | 64 / 82 / 64 / 52 |
| 26.5 | 75 | bm_vua | 900002 | 10 / 12.5 / 15 | 0.24 | không / không / không / không | 64 / 81 / 64 / 52 |
| 26.5 | 75 | mil_vua | 900001 | 10 / 12.5 / 15 | 0.26 | không / không / không / không | 64 / 82 / 64 / 53 |
| 26.5 | 75 | mil_vua | 900002 | 10 / 12.5 / 15 | 0.26 | không / không / không / không | 63 / 80 / 63 / 50 |
| 26.5 | 105 | khong | 900001 | 25 / 25 / 22.5 | 0.06 | không / không / không / không | 125 / 57 / 57 / 65 |
| 26.5 | 105 | khong | 900002 | 25 / 25 / 22.5 | 0.06 | không / không / không / không | 125 / 57 / 57 / 65 |
| 26.5 | 105 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | không / không / không / có | 127 / 161 / 127 / 46 |
| 26.5 | 105 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 124 / 158 / 124 / 36 |
| 26.5 | 105 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | không / không / không / có | 127 / 161 / 127 / 48 |
| 26.5 | 105 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | không / không / không / có | 124 / 159 / 124 / 38 |
| 28.5 | 45 | khong | 900001 | 22.5 / 22.5 / 20 | 0.02 | không / không / không / không | 23 / 9 / 9 / 11 |
| 28.5 | 45 | khong | 900002 | 22.5 / 22.5 / 20 | 0.02 | không / không / không / không | 24 / 9 / 9 / 11 |
| 28.5 | 45 | bm_vua | 900001 | 10 / 17.5 / 15 | 0.03 | không / không / không / không | 25 / 34 / 15 / 19 |
| 28.5 | 45 | bm_vua | 900002 | 10 / 17.5 / 15 | 0.03 | không / không / không / không | 21 / 29 / 12 / 16 |
| 28.5 | 45 | mil_vua | 900001 | 10 / 17.5 / 15 | 0.04 | không / không / không / không | 25 / 34 / 15 / 19 |
| 28.5 | 45 | mil_vua | 900002 | 10 / 17.5 / 15 | 0.04 | không / không / không / không | 21 / 29 / 12 / 16 |
| 28.5 | 75 | khong | 900001 | 25 / 22.5 / 22.5 | 0.06 | không / không / không / không | 75 / 31 / 36 / 36 |
| 28.5 | 75 | khong | 900002 | 25 / 22.5 / 22.5 | 0.06 | không / không / không / không | 75 / 31 / 36 / 36 |
| 28.5 | 75 | bm_vua | 900001 | 10 / 17.5 / 17.5 | 0.08 | không / không / không / không | 74 / 94 / 51 / 51 |
| 28.5 | 75 | bm_vua | 900002 | 10 / 17.5 / 17.5 | 0.08 | không / không / không / không | 75 / 96 / 50 / 50 |
| 28.5 | 75 | mil_vua | 900001 | 10 / 17.5 / 17.5 | 0.10 | không / không / không / không | 74 / 93 / 51 / 51 |
| 28.5 | 75 | mil_vua | 900002 | 10 / 17.5 / 17.5 | 0.10 | không / không / không / không | 74 / 95 / 49 / 49 |
| 28.5 | 105 | khong | 900001 | 25 / 25 / 22.5 | 0.05 | không / không / không / không | 145 / 67 / 67 / 76 |
| 28.5 | 105 | khong | 900002 | 25 / 25 / 22.5 | 0.05 | không / không / không / không | 145 / 67 / 67 / 76 |
| 28.5 | 105 | bm_vua | 900001 | 10 / 17.5 / 20 | 0.23 | không / không / không / không | 145 / 185 / 100 / 86 |
| 28.5 | 105 | bm_vua | 900002 | 10 / 17.5 / 20 | 0.23 | không / không / không / không | 143 / 182 / 98 / 84 |
| 28.5 | 105 | mil_vua | 900001 | 10 / 17.5 / 17.5 | 0.11 | không / không / không / không | 146 / 185 / 100 / 100 |
| 28.5 | 105 | mil_vua | 900002 | 10 / 17.5 / 17.5 | 0.11 | không / không / không / không | 143 / 182 / 99 / 99 |

Hình vết bay: [vet_bay.png](vet_bay.png).

## Tái lập

- Code: commit [`ae9702e`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ae9702ef83ca7c106126a01827fcc59d2c4bd3b2) <!-- tl -->
- Chạy lúc 2026-12-21 18:14 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/50862016515) <!-- tl -->
- Seed chuỗi gió: 900001, 900002
- Mô hình: results/ai/mo_hinh.json (vòng 1), results/ai/v2/mo_hinh.json (vòng 2); P_SAO = 0.2; C = 100 m; scikit-learn ghim ở requirements.txt
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
