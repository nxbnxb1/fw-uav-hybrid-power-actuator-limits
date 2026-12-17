# Có / không có mô hình AI khi rẽ, cùng kịch bản và cùng chuỗi gió (tạo bởi scripts/ai_so_sanh.py)

Issue #1 mục 6, ablation. 54 kịch bản: V ∈ {24,5; 26,5; 28,5} m/s × Δχ ∈ {45, 75, 105}° × gió {không, BM vừa, MIL vừa} × seed [900001, 900002] (chưa dùng khi huấn luyện), rẽ trái/phải xen kẽ. Mỗi kịch bản ba cách gặp cùng một chuỗi gió.

- **gap**: không AI, không bo (đổi đoạn khi qua điểm góc).
- **hang_so**: không AI, cung bo φ_eq = 15° cho mọi góc (luật cố định tốt nhất chỉnh trên tập huấn luyện: không φ_eq nào có tỉ lệ khó dưới 0.2 vì gió vừa làm khó gần hết, nên lấy φ_eq có tỉ lệ khó nhỏ nhất, 40 %).
- **ai**: mô hình AI chọn φ_eq cho từng góc (lớn nhất có xác suất khó < 0.2). φ_eq được chọn: trung vị 10°, từ 10 tới 25°.

## Tổng quan (trung bình trên các kịch bản)

| Chỉ tiêu | gap | hang_so | ai |
|---|---|---|---|
| khó (0/1) | 1 | 0.481 | 0.463 |
| chạm giới hạn cơ cấu chấp hành (s) | 1.62 | 0.95 | 0.975 |
| lệch đường bo lớn nhất (m) | 83.8 | 9.43 | 10.5 |
| lệch độ cao lớn nhất (m) | 26.5 | 5.39 | 6.21 |
| lệch ra ngoài góc lớn nhất (m) | 83.8 | 0 | 0 |
| cắt vào trong góc lớn nhất (m) | 82.7 | 57.2 | 70.3 |
| ga bị nguồn cắt (s) | 0 | 0 | 0.0224 |

## ai so với gap (ghép cặp, ai − gap)

Số kịch bản khó: gap 54/54, ai 25/54; ai bỏ được khó ở 29 kịch bản, gây khó mới ở 0 (kiểm định dấu chính xác p = 3.73e-09).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | ai tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành (s) | -0.55 [-4.96 – 2.31] | 49 / 5 / 0 | 8e-07 | tốt hơn |
| lệch đường bo lớn nhất (m) | -76.5 [-137 – -24.1] | 54 / 0 / 0 | 1.1e-09 | tốt hơn |
| lệch độ cao lớn nhất (m) | -18.6 [-73 – 5.61] | 52 / 2 / 0 | 1.2e-09 | tốt hơn |
| lệch ra ngoài góc lớn nhất (m) | -87.1 [-144 – -30.5] | 54 / 0 / 0 | 1.1e-09 | tốt hơn |
| cắt vào trong góc lớn nhất (m) | -10.2 [-76 – 54.5] | 40 / 14 / 0 | 0.014 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [0 – 1.21] | 0 / 1 / 53 | 0.32 | chưa khác rõ |

## ai so với hang_so (ghép cặp, ai − hang_so)

Số kịch bản khó: hang_so 26/54, ai 25/54; ai bỏ được khó ở 5 kịch bản, gây khó mới ở 4 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | ai tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành (s) | 0.03 [-1.81 – 2.12] | 11 / 41 / 2 | 0.15 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 1.31 [-5.05 – 6.9] | 14 / 40 / 0 | 0.01 | xấu hơn |
| lệch độ cao lớn nhất (m) | 1.25 [-9.96 – 8.63] | 18 / 36 / 0 | 0.072 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | 12.3 [-52.5 – 65] | 18 / 36 / 0 | 0.028 | xấu hơn |
| ga bị nguồn cắt (s) | 0 [0 – 1.21] | 0 / 1 / 53 | 0.95 | chưa khác rõ |

## Từng kịch bản

| V | Δχ | gió | seed | φ_eq AI chọn (P khó) | khó: gap / hang_so / ai | cắt vào trong (m): hang_so / ai |
|---|---|---|---|---|---|---|
| 24.5 | 45 | khong | 900001 | 20 (0.06) | có / không / không | 13 / 8 |
| 24.5 | 45 | khong | 900002 | 20 (0.06) | có / không / không | 13 / 8 |
| 24.5 | 45 | bm_vua | 900001 | 10 (0.96) | có / có / có | 14 / 25 |
| 24.5 | 45 | bm_vua | 900002 | 10 (0.96) | có / có / có | 13 / 18 |
| 24.5 | 45 | mil_vua | 900001 | 10 (0.97) | có / có / có | 14 / 26 |
| 24.5 | 45 | mil_vua | 900002 | 10 (0.97) | có / có / có | 14 / 18 |
| 24.5 | 75 | khong | 900001 | 22.5 (0.11) | có / không / không | 44 / 26 |
| 24.5 | 75 | khong | 900002 | 22.5 (0.11) | có / không / không | 44 / 26 |
| 24.5 | 75 | bm_vua | 900001 | 10 (0.97) | có / có / có | 43 / 68 |
| 24.5 | 75 | bm_vua | 900002 | 10 (0.97) | có / có / có | 43 / 69 |
| 24.5 | 75 | mil_vua | 900001 | 10 (0.98) | có / có / có | 43 / 68 |
| 24.5 | 75 | mil_vua | 900002 | 10 (0.98) | có / có / có | 43 / 68 |
| 24.5 | 105 | khong | 900001 | 22.5 (0.09) | có / không / không | 88 / 55 |
| 24.5 | 105 | khong | 900002 | 22.5 (0.09) | có / không / không | 88 / 55 |
| 24.5 | 105 | bm_vua | 900001 | 10 (0.99) | có / có / có | 88 / 137 |
| 24.5 | 105 | bm_vua | 900002 | 10 (0.99) | có / có / có | 88 / 137 |
| 24.5 | 105 | mil_vua | 900001 | 10 (0.99) | có / có / có | 88 / 136 |
| 24.5 | 105 | mil_vua | 900002 | 10 (0.99) | có / có / có | 87 / 137 |
| 26.5 | 45 | khong | 900001 | 22.5 (0.10) | có / không / không | 15 / 8 |
| 26.5 | 45 | khong | 900002 | 22.5 (0.10) | có / không / không | 15 / 8 |
| 26.5 | 45 | bm_vua | 900001 | 10 (0.62) | có / có / không | 18 / 30 |
| 26.5 | 45 | bm_vua | 900002 | 10 (0.62) | có / không / có | 15 / 23 |
| 26.5 | 45 | mil_vua | 900001 | 10 (0.72) | có / không / không | 17 / 30 |
| 26.5 | 45 | mil_vua | 900002 | 10 (0.72) | có / không / có | 16 / 22 |
| 26.5 | 75 | khong | 900001 | 22.5 (0.07) | có / không / không | 52 / 31 |
| 26.5 | 75 | khong | 900002 | 22.5 (0.07) | có / không / không | 52 / 31 |
| 26.5 | 75 | bm_vua | 900001 | 10 (0.73) | có / có / không | 52 / 82 |
| 26.5 | 75 | bm_vua | 900002 | 10 (0.73) | có / có / có | 50 / 81 |
| 26.5 | 75 | mil_vua | 900001 | 10 (0.81) | có / không / không | 52 / 82 |
| 26.5 | 75 | mil_vua | 900002 | 10 (0.81) | có / có / có | 50 / 80 |
| 26.5 | 105 | khong | 900001 | 25 (0.15) | có / không / không | 103 / 57 |
| 26.5 | 105 | khong | 900002 | 25 (0.15) | có / không / không | 103 / 57 |
| 26.5 | 105 | bm_vua | 900001 | 10 (0.83) | có / có / có | 105 / 161 |
| 26.5 | 105 | bm_vua | 900002 | 10 (0.83) | có / có / có | 105 / 158 |
| 26.5 | 105 | mil_vua | 900001 | 10 (0.89) | có / có / không | 105 / 161 |
| 26.5 | 105 | mil_vua | 900002 | 10 (0.89) | có / có / có | 105 / 159 |
| 28.5 | 45 | khong | 900001 | 22.5 (0.07) | có / không / không | 18 / 9 |
| 28.5 | 45 | khong | 900002 | 22.5 (0.07) | có / không / không | 18 / 9 |
| 28.5 | 45 | bm_vua | 900001 | 10 (0.37) | có / không / không | 22 / 34 |
| 28.5 | 45 | bm_vua | 900002 | 10 (0.37) | có / không / không | 17 / 29 |
| 28.5 | 45 | mil_vua | 900001 | 10 (0.48) | có / không / không | 22 / 34 |
| 28.5 | 45 | mil_vua | 900002 | 10 (0.48) | có / không / có | 18 / 29 |
| 28.5 | 75 | khong | 900001 | 25 (0.19) | có / không / không | 60 / 31 |
| 28.5 | 75 | khong | 900002 | 25 (0.19) | có / không / không | 60 / 31 |
| 28.5 | 75 | bm_vua | 900001 | 10 (0.47) | có / không / không | 59 / 94 |
| 28.5 | 75 | bm_vua | 900002 | 10 (0.47) | có / có / có | 59 / 96 |
| 28.5 | 75 | mil_vua | 900001 | 10 (0.59) | có / không / có | 60 / 93 |
| 28.5 | 75 | mil_vua | 900002 | 10 (0.59) | có / có / có | 59 / 95 |
| 28.5 | 105 | khong | 900001 | 25 (0.16) | có / không / không | 119 / 67 |
| 28.5 | 105 | khong | 900002 | 25 (0.16) | có / không / không | 119 / 67 |
| 28.5 | 105 | bm_vua | 900001 | 10 (0.58) | có / có / không | 123 / 185 |
| 28.5 | 105 | bm_vua | 900002 | 10 (0.58) | có / có / có | 117 / 182 |
| 28.5 | 105 | mil_vua | 900001 | 10 (0.67) | có / có / không | 123 / 185 |
| 28.5 | 105 | mil_vua | 900002 | 10 (0.67) | có / có / có | 117 / 182 |

Hình vết bay: [vet_bay.png](vet_bay.png).

## Tái lập

- Code: commit [`50d6d03`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/50d6d0365535536b9fec69133434f6110edf7bb1) <!-- tl -->
- Chạy lúc 2026-12-17 16:31 UTC <!-- tl -->
- Seed chuỗi gió: 900001, 900002
- Mô hình: results/ai/mo_hinh.json; P_SAO = 0.2; scikit-learn ghim ở requirements.txt
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
