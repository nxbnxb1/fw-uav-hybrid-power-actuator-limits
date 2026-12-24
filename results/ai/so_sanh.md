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
| khó do rẽ (0/1) | 1 | 0.519 | 0.519 | 0.519 | 0.537 | 0.519 |
| khó tuyệt đối (0/1) | 1 | 0.667 | 0.685 | 0.685 | 0.685 | 0.685 |
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 3.33 | 0.633 | 0.546 | 0.47 | 0.591 | 2.15 |
| lệch đường bo do rẽ (m) | 77.5 | 5.19 | 5.63 | 4.73 | 5.47 | 14.9 |
| chênh độ cao do rẽ (m) | 24.8 | 3.69 | 2.59 | 2.68 | 3.49 | 13.5 |
| chạm giới hạn cơ cấu chấp hành (s) | 5.71 | 3.33 | 3.5 | 3.3 | 3.43 | 4.68 |
| lệch đường bo lớn nhất (m) | 80.7 | 9.28 | 10.6 | 9.48 | 9.8 | 18.1 |
| lệch độ cao lớn nhất (m) | 25.9 | 6.32 | 6.26 | 5.89 | 6.31 | 15.8 |
| lệch ra ngoài góc lớn nhất (m) | 80.7 | 0 | 0 | 0 | 0 | 3.13 |
| cắt vào trong góc lớn nhất (m) | 79.6 | 56.5 | 70.2 | 69.7 | 51.6 | 42 |
| ga bị nguồn cắt (s) | 1.27 | 1.13 | 0.994 | 1.04 | 1.07 | 1.39 |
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
| không | số kịch bản khó do rẽ | 18/18 | 6/18 | 6/18 | 6/18 | 6/18 | 6/18 |
| không | số kịch bản khó tuyệt đối | 18/18 | 6/18 | 6/18 | 6/18 | 6/18 | 6/18 |
| không | cắt vào trong góc, trung bình (m) | 82 | 57 | 32 | 70 | 33 | 37 |
| vừa (BM, MIL) | số kịch bản khó do rẽ | 36/36 | 22/36 | 22/36 | 22/36 | 23/36 | 22/36 |
| vừa (BM, MIL) | số kịch bản khó tuyệt đối | 36/36 | 30/36 | 31/36 | 31/36 | 31/36 | 31/36 |
| vừa (BM, MIL) | cắt vào trong góc, trung bình (m) | 78 | 56 | 89 | 70 | 61 | 45 |

## ai so với gap (ghép cặp, ai − gap) — vòng 1

- khó do rẽ: gap 54/54, ai 28/54; ai bỏ được ở 26 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 2.98e-08).
- khó tuyệt đối: gap 54/54, ai 37/54; ai bỏ được ở 17 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1.53e-05).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | -0.695 [-13 – -0.38] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch đường bo do rẽ (m) | -74.9 [-133 – -29.9] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| chênh độ cao do rẽ (m) | -19.3 [-63.5 – -5.66] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| chạm giới hạn cơ cấu chấp hành (s) | -0.725 [-11.7 – 0.29] | 53 / 1 / 0 | 1.8e-09 | tốt hơn |
| lệch đường bo lớn nhất (m) | -71.8 [-133 – -27.3] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch độ cao lớn nhất (m) | -17.4 [-53.2 – -0.00685] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| lệch ra ngoài góc lớn nhất (m) | -83.3 [-141 – -33.3] | 54 / 0 / 0 | 1.8e-09 | tốt hơn |
| cắt vào trong góc lớn nhất (m) | -9 [-72.6 – 66.5] | 36 / 18 / 0 | 0.089 | chưa khác rõ |
| ga bị nguồn cắt (s) | 0 [-3.12 – 4.83] | 9 / 3 / 42 | 0.089 | chưa khác rõ |

## ai so với hang_so (ghép cặp, ai − hang_so) — vòng 1, ablation chính

- khó do rẽ: hang_so 28/54, ai 28/54; ai bỏ được ở 2 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so 36/54, ai 37/54; ai bỏ được ở 0 kịch bản, gây mới ở 1 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.02 [-3.27 – 1.33] | 18 / 35 / 1 | 1 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0.771 [-2.02 – 3.48] | 21 / 33 / 0 | 0.11 | chưa khác rõ |
| chênh độ cao do rẽ (m) | -0.922 [-8.97 – 3.17] | 35 / 19 / 0 | 0.028 | tốt hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0.035 [-1.5 – 1.33] | 10 / 41 / 3 | 0.0029 | xấu hơn |
| lệch đường bo lớn nhất (m) | 1.16 [-2.75 – 6.3] | 12 / 42 / 0 | 1.2e-05 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.0864 [-8.68 – 3.38] | 23 / 31 / 0 | 1 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | 13.3 [-52.5 – 65.9] | 18 / 36 / 0 | 0.028 | xấu hơn |
| ga bị nguồn cắt (s) | 0 [-3.11 – 0.75] | 7 / 3 / 44 | 0.84 | chưa khác rõ |

## ai_v2 so với hang_so_v2 (ghép cặp, ai_v2 − hang_so_v2) — vòng 2, ablation chính

- khó do rẽ: hang_so_v2 28/54, ai_v2 29/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 1 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so_v2 37/54, ai_v2 37/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-0.03 – 1.54] | 6 / 22 / 26 | 0.001 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0 [-1.67 – 4.57] | 4 / 26 / 24 | 0.00087 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 0.0214 [-0.613 – 3.45] | 2 / 28 / 24 | 7e-05 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0 [-0.03 – 1.54] | 6 / 22 / 26 | 0.0016 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-5.1 – 2.2] | 7 / 23 / 24 | 0.13 | chưa khác rõ |
| lệch độ cao lớn nhất (m) | 0 [-2.21 – 3.18] | 8 / 22 / 24 | 0.02 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -9.01 [-77.9 – 0] | 30 / 0 / 24 | 1.9e-05 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.6 – 1.66] | 2 / 4 / 48 | 1 | chưa khác rõ |

## ai_v2_cp so với hang_so_v2 (ghép cặp, ai_v2_cp − hang_so_v2) — vòng 2

- khó do rẽ: hang_so_v2 28/54, ai_v2_cp 28/54; ai_v2_cp bỏ được ở 2 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so_v2 37/54, ai_v2_cp 37/54; ai_v2_cp bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.025 [-0.27 – 13.4] | 9 / 41 / 4 | 2.4e-05 | xấu hơn |
| lệch đường bo do rẽ (m) | 1.39 [-1.67 – 51.6] | 6 / 48 / 0 | 9.2e-07 | xấu hơn |
| chênh độ cao do rẽ (m) | 1.21 [-2.51 – 84.8] | 6 / 48 / 0 | 5.7e-07 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0.025 [-0.39 – 11.1] | 8 / 40 / 6 | 2.4e-05 | xấu hơn |
| lệch đường bo lớn nhất (m) | 1.23 [-5.18 – 49.2] | 10 / 44 / 0 | 1e-05 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.606 [-0.401 – 78.9] | 10 / 44 / 0 | 5.8e-06 | xấu hơn |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 37.6] | 0 / 6 / 48 | 0.11 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -23.6 [-90 – 26.3] | 44 / 10 / 0 | 2.3e-06 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-1.25 – 5.91] | 4 / 10 / 40 | 0.12 | chưa khác rõ |

## ai_v2 so với hang_so (ghép cặp, ai_v2 − hang_so) — vòng 2 so với luật cố định của vòng 1 (φ_eq lớn hơn, cắt góc ít hơn)

- khó do rẽ: hang_so 28/54, ai_v2 29/54; ai_v2 bỏ được ở 1 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so 36/54, ai_v2 37/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 1 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.02 [-2.8 – 1.33] | 18 / 30 / 6 | 1 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0.312 [-2.2 – 1.75] | 23 / 31 / 0 | 0.25 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 0.0498 [-8.06 – 3.17] | 23 / 31 / 0 | 1 | chưa khác rõ |
| chạm giới hạn cơ cấu chấp hành (s) | 0.02 [-1.47 – 1.33] | 14 / 33 / 7 | 0.88 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0.776 [-2.79 – 2.23] | 14 / 40 / 0 | 0.0041 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.105 [-7.45 – 3.17] | 23 / 31 / 0 | 1 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -4.21 [-52.5 – 23] | 30 / 24 / 0 | 1 | chưa khác rõ |
| ga bị nguồn cắt (s) | 0 [-2.91 – 1.24] | 4 / 7 / 43 | 1 | chưa khác rõ |

## ai_v2 so với ai (ghép cặp, ai_v2 − ai) — vòng 2 so với vòng 1

- khó do rẽ: ai 28/54, ai_v2 29/54; ai_v2 bỏ được ở 1 kịch bản, gây mới ở 2 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: ai 37/54, ai_v2 37/54; ai_v2 bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-0.47 – 1.18] | 20 / 18 / 16 | 1 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0 [-3.14 – 2.16] | 23 / 15 / 16 | 1 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 0.596 [-1.29 – 5.07] | 9 / 29 / 16 | 0.00042 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | -0.005 [-0.99 – 0.83] | 27 / 10 / 17 | 0.057 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | -0.018 [-8.51 – 1.61] | 28 / 10 / 16 | 0.0087 | tốt hơn |
| lệch độ cao lớn nhất (m) | 0 [-2.47 – 2.78] | 16 / 22 / 16 | 1 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -14.5 [-84.9 – 5.24] | 36 / 2 / 16 | 1.5e-06 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.14 – 2.12] | 3 / 8 / 43 | 0.43 | chưa khác rõ |

## ai_v2_cp so với ai (ghép cặp, ai_v2_cp − ai) — vòng 2 so với vòng 1

- khó do rẽ: ai 28/54, ai_v2_cp 28/54; ai_v2_cp bỏ được ở 1 kịch bản, gây mới ở 1 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: ai 37/54, ai_v2_cp 37/54; ai_v2_cp bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-1.37 – 13.9] | 24 / 24 / 6 | 0.22 | chưa khác rõ |
| lệch đường bo do rẽ (m) | 0 [-3.14 – 49.8] | 23 / 25 / 6 | 0.041 | chưa khác rõ |
| chênh độ cao do rẽ (m) | 1.07 [-2.49 – 85.7] | 16 / 32 / 6 | 0.0009 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0 [-1.37 – 10.4] | 23 / 22 / 9 | 0.17 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-8.51 – 46.7] | 24 / 24 / 6 | 0.5 | chưa khác rõ |
| lệch độ cao lớn nhất (m) | 0.0369 [-2.49 – 80.2] | 20 / 28 / 6 | 0.036 | xấu hơn |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 37.6] | 0 / 6 / 48 | 0.17 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -7.81 [-125 – 21.4] | 28 / 20 / 6 | 0.0022 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-1.26 – 5.85] | 2 / 11 / 41 | 0.075 | chưa khác rõ |

## Độ nhạy của ai_v2_cp với C (SIÊU THAM SỐ; phương án chính C = 100 m chọn trước khi chạy)

| C (m) | φ_eq trung vị: không gió / gió vừa | khó do rẽ: không gió / gió vừa | cắt vào trong góc TB (m): không gió / gió vừa |
|---|---|---|---|
| 25 | 22.5° / 45° | 12/18 / 33/36 | 28 / 34 |
| 50 | 22.5° / 45° | 6/18 / 29/36 | 34 / 35 |
| 100 | 20° / 18.75° | 6/18 / 22/36 | 37 / 45 |
| 200 | 20° / 15° | 6/18 / 21/36 | 39 / 55 |

## Từng kịch bản

| V | Δχ | gió | seed | φ_eq: ai / ai_v2 / ai_v2_cp | P khó do rẽ (ai_v2_cp) | khó do rẽ: hang_so_v2 / ai / ai_v2 / ai_v2_cp | cắt vào trong (m): hang_so_v2 / ai / ai_v2 / ai_v2_cp |
|---|---|---|---|---|---|---|---|
| 24.5 | 45 | khong | 900001 | 20 / 20 / 17.5 | 0.03 | có / có / có / có | 17 / 8 / 8 / 10 |
| 24.5 | 45 | khong | 900002 | 20 / 20 / 17.5 | 0.03 | có / có / có / có | 17 / 8 / 8 / 10 |
| 24.5 | 45 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 19 / 25 / 19 / 28 |
| 24.5 | 45 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 13 / 18 / 13 / 40 |
| 24.5 | 45 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 19 / 26 / 19 / 29 |
| 24.5 | 45 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 13 / 18 / 13 / 38 |
| 24.5 | 75 | khong | 900001 | 22.5 / 22.5 / 20 | 0.07 | có / có / có / có | 54 / 26 / 26 / 30 |
| 24.5 | 75 | khong | 900002 | 22.5 / 22.5 / 20 | 0.07 | có / có / có / có | 54 / 26 / 26 / 30 |
| 24.5 | 75 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 54 / 68 / 54 / 20 |
| 24.5 | 75 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 53 / 69 / 53 / 61 |
| 24.5 | 75 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 54 / 68 / 54 / 28 |
| 24.5 | 75 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 52 / 68 / 52 / 59 |
| 24.5 | 105 | khong | 900001 | 22.5 / 22.5 / 22.5 | 0.15 | có / có / có / có | 106 / 55 / 55 / 55 |
| 24.5 | 105 | khong | 900002 | 22.5 / 22.5 / 22.5 | 0.15 | có / có / có / có | 106 / 55 / 55 / 55 |
| 24.5 | 105 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 108 / 137 / 108 / 57 |
| 24.5 | 105 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 107 / 137 / 107 / 39 |
| 24.5 | 105 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 108 / 136 / 108 / 55 |
| 24.5 | 105 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 108 / 137 / 108 / 44 |
| 26.5 | 45 | khong | 900001 | 22.5 / 22.5 / 17.5 | 0.01 | không / không / không / không | 20 / 8 / 8 / 12 |
| 26.5 | 45 | khong | 900002 | 22.5 / 22.5 / 17.5 | 0.01 | không / không / không / không | 20 / 8 / 8 / 12 |
| 26.5 | 45 | bm_vua | 900001 | 10 / 12.5 / 10 | 0.08 | có / không / có / không | 22 / 30 / 22 / 30 |
| 26.5 | 45 | bm_vua | 900002 | 10 / 12.5 / 10 | 0.08 | có / có / có / có | 17 / 23 / 17 / 23 |
| 26.5 | 45 | mil_vua | 900001 | 10 / 12.5 / 10 | 0.10 | không / không / không / không | 22 / 30 / 22 / 30 |
| 26.5 | 45 | mil_vua | 900002 | 10 / 12.5 / 10 | 0.10 | có / có / có / có | 16 / 22 / 16 / 22 |
| 26.5 | 75 | khong | 900001 | 22.5 / 22.5 / 20 | 0.03 | không / không / không / không | 64 / 31 / 31 / 36 |
| 26.5 | 75 | khong | 900002 | 22.5 / 22.5 / 20 | 0.03 | không / không / không / không | 64 / 31 / 31 / 36 |
| 26.5 | 75 | bm_vua | 900001 | 10 / 12.5 / 15 | 0.24 | có / có / có / có | 64 / 82 / 64 / 52 |
| 26.5 | 75 | bm_vua | 900002 | 10 / 12.5 / 15 | 0.24 | có / có / có / không | 64 / 81 / 64 / 52 |
| 26.5 | 75 | mil_vua | 900001 | 10 / 12.5 / 15 | 0.26 | có / có / có / có | 64 / 82 / 64 / 52 |
| 26.5 | 75 | mil_vua | 900002 | 10 / 12.5 / 15 | 0.26 | không / không / không / có | 63 / 80 / 63 / 50 |
| 26.5 | 105 | khong | 900001 | 25 / 25 / 22.5 | 0.06 | không / không / không / không | 125 / 57 / 57 / 65 |
| 26.5 | 105 | khong | 900002 | 25 / 25 / 22.5 | 0.06 | không / không / không / không | 125 / 57 / 57 / 65 |
| 26.5 | 105 | bm_vua | 900001 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 127 / 161 / 127 / 43 |
| 26.5 | 105 | bm_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 124 / 158 / 124 / 34 |
| 26.5 | 105 | mil_vua | 900001 | 10 / 12.5 / 45 | 1.00 | không / có / không / có | 127 / 161 / 127 / 44 |
| 26.5 | 105 | mil_vua | 900002 | 10 / 12.5 / 45 | 1.00 | có / có / có / có | 124 / 159 / 124 / 35 |
| 28.5 | 45 | khong | 900001 | 22.5 / 22.5 / 20 | 0.02 | không / không / không / không | 23 / 9 / 9 / 11 |
| 28.5 | 45 | khong | 900002 | 22.5 / 22.5 / 20 | 0.02 | không / không / không / không | 23 / 9 / 9 / 11 |
| 28.5 | 45 | bm_vua | 900001 | 10 / 17.5 / 15 | 0.03 | không / không / không / không | 25 / 34 / 15 / 19 |
| 28.5 | 45 | bm_vua | 900002 | 10 / 17.5 / 15 | 0.03 | không / không / có / không | 21 / 29 / 12 / 16 |
| 28.5 | 45 | mil_vua | 900001 | 10 / 17.5 / 15 | 0.04 | không / không / không / không | 25 / 34 / 15 / 19 |
| 28.5 | 45 | mil_vua | 900002 | 10 / 17.5 / 15 | 0.04 | có / có / có / có | 21 / 29 / 12 / 16 |
| 28.5 | 75 | khong | 900001 | 25 / 22.5 / 22.5 | 0.06 | không / không / không / không | 74 / 31 / 36 / 36 |
| 28.5 | 75 | khong | 900002 | 25 / 22.5 / 22.5 | 0.06 | không / không / không / không | 74 / 31 / 36 / 36 |
| 28.5 | 75 | bm_vua | 900001 | 10 / 17.5 / 17.5 | 0.08 | không / không / không / không | 74 / 94 / 51 / 51 |
| 28.5 | 75 | bm_vua | 900002 | 10 / 17.5 / 17.5 | 0.08 | không / không / không / không | 75 / 96 / 50 / 50 |
| 28.5 | 75 | mil_vua | 900001 | 10 / 17.5 / 17.5 | 0.10 | không / không / không / không | 74 / 93 / 51 / 51 |
| 28.5 | 75 | mil_vua | 900002 | 10 / 17.5 / 17.5 | 0.10 | không / không / không / không | 74 / 95 / 50 / 50 |
| 28.5 | 105 | khong | 900001 | 25 / 25 / 22.5 | 0.05 | không / không / không / không | 145 / 67 / 67 / 76 |
| 28.5 | 105 | khong | 900002 | 25 / 25 / 22.5 | 0.05 | không / không / không / không | 145 / 67 / 67 / 76 |
| 28.5 | 105 | bm_vua | 900001 | 10 / 17.5 / 20 | 0.23 | không / không / không / không | 145 / 185 / 100 / 86 |
| 28.5 | 105 | bm_vua | 900002 | 10 / 17.5 / 20 | 0.23 | không / không / không / không | 143 / 182 / 98 / 84 |
| 28.5 | 105 | mil_vua | 900001 | 10 / 17.5 / 17.5 | 0.11 | không / không / không / không | 146 / 185 / 100 / 100 |
| 28.5 | 105 | mil_vua | 900002 | 10 / 17.5 / 17.5 | 0.11 | không / không / không / không | 143 / 182 / 99 / 99 |

Hình vết bay: [vet_bay.png](vet_bay.png).

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:41 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 900001, 900002
- Mô hình: results/ai/mo_hinh.json (vòng 1), results/ai/v2/mo_hinh.json (vòng 2); P_SAO = 0.2; C = 100 m; scikit-learn ghim ở requirements.txt
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
