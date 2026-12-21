# Huấn luyện mô hình AI Vòng 3: kịch bản đa cơ động (tạo bởi scripts/ai_v3_chay.py)

Hoàn thiện Issue #1 mục 6 / [docs/AI_DU_DOAN.md](../../../docs/AI_DU_DOAN.md) mục 7. Dữ liệu: [data/ai/da_co_dong_v3.md](../../../data/ai/da_co_dong_v3.md). Nhãn học: **kho** (gồm cánh lái > 0,1 s, ga bị nguồn cắt > 2 s, lệch đường bo > 10 m, lệch độ cao lệnh dốc > 10 m, mất kiểm soát/HỎNG datasheet).

- Dữ liệu: 240 mẫu (HỎNG datasheet: 0/240), tỉ lệ khó 85.4 %. Tách 70/15/15 (seed 0): huấn luyện 168, kiểm định 36, thử 36; ba tập rời nhau.
- Đặc trưng (8 chiều): V0, dV, dh, dchi1, dchi2, phi_eq, sigma_u, sigma_w (chuẩn hóa `StandardScaler` theo tập huấn luyện).
- Mô hình: MLP 2 lớp ẩn × 32 ReLU, Adam (`lr = 1e-3`), lô 64, phạt L2 `α = 1e-3`, seed 0 (`partial_fit`).
- **Tiêu chí dừng sớm** (y hệt `scripts/ai_huan_luyen.py`): dừng khi 50 vòng liên tiếp log-loss kiểm định không giảm quá 0.0001 so với giá trị tốt nhất (tối đa 3000 vòng), lấy lại trọng số ở vòng tốt nhất. **Dừng ở vòng 168, tốt nhất ở vòng 118** (log-loss kiểm định 0.1211).
- Kiểm tra nhất quán bản suy luận numpy thuần (`results/ai/v3/mo_hinh.json`) khớp `scikit-learn` sai số `< 1e-9`.
- Đường học: [duong_hoc.png](duong_hoc.png).

## Kết quả trên tập thử độc lập (dùng một lần, không dùng để chọn tham số)

| Mô hình | log-loss | Brier | AUC | Tỉ lệ đúng (ngưỡng 0,5) |
|---|---|---|---|---|
| MLP 32×32 (mô hình AI Vòng 3) | 0.275 | 0.079 | 0.956 | 91.7 % |
| Hồi quy logistic tuyến tính | 0.213 | 0.071 | 0.956 | 88.9 % |
| Hồi quy logistic bậc hai | 0.447 | 0.098 | 0.817 | 88.9 % |
| Luật chỉ theo φ_eq (không AI) | 0.211 | 0.078 | 0.933 | 80.6 % |

Log-loss và Brier: nhỏ hơn là tốt. AUC: 0,5 là đoán ngẫu nhiên, 1,0 là phân biệt hoàn hảo.

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 16:47 UTC <!-- tl -->
- Seed chuỗi gió: 0, 0
- Seed: tách dữ liệu (0), khởi tạo MLP (0)
- scikit-learn ghim ở requirements.txt
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
