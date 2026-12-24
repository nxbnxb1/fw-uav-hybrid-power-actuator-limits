# Huấn luyện mô hình AI dự đoán khó khi rẽ (tạo bởi scripts/ai_huan_luyen.py)

Issue #1 mục 6. Thiết kế, giới hạn, so sánh với nghiên cứu khác: [docs/AI_DU_DOAN.md](../../docs/AI_DU_DOAN.md). Dữ liệu: [data/ai/re_goc.md](../../data/ai/re_goc.md). Nhãn học: **kho**.

- Dữ liệu: 1600 mẫu, tỉ lệ khó 74.9 %. Tách (seed 0): huấn luyện 1120, kiểm định 240, thử 240; ba tập rời nhau, mỗi mẫu một chuỗi gió riêng.
- Đặc trưng: V, dchi, phi_eq, sigma_u, sigma_w (chuẩn hóa theo tập huấn luyện).
- Mô hình: MLP 2 lớp ẩn × 32 ReLU, Adam (tốc độ học 1e-3), lô 64, phạt L2 1e-3, seed 0.
- **Tiêu chí dừng:** dừng khi 50 vòng liên tiếp log-loss kiểm định không giảm quá 0.0001 so với giá trị tốt nhất (tối đa 3000 vòng), lấy lại trọng số ở vòng tốt nhất. **Dừng ở vòng 77, tốt nhất ở vòng 27** (log-loss kiểm định 0.1808).
- Đường học: [duong_hoc.png](duong_hoc.png). Bản đồ xác suất khó: [ban_do.png](ban_do.png).

## Tập thử (dùng một lần, không dùng để chọn gì)

| Mô hình | log-loss | Brier | AUC | Tỉ lệ đúng (ngưỡng 0,5) |
|---|---|---|---|---|
| MLP 32×32 (mô hình AI) | 0.224 | 0.070 | 0.961 | 90.4 % |
| Hồi quy logistic tuyến tính | 0.290 | 0.089 | 0.929 | 89.2 % |
| Hồi quy logistic bậc hai | 0.206 | 0.066 | 0.962 | 91.2 % |
| Luật chỉ theo φ_eq (không AI) | 0.372 | 0.129 | 0.860 | 78.8 % |

Log-loss, Brier: nhỏ hơn là tốt. AUC: 0,5 là đoán bừa, 1 là phân biệt hoàn hảo.

## Tái lập

- Code: commit [`f1ca064`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/f1ca0642ccf7fdb735df8df9caababe90ad131c4) <!-- tl -->
- Chạy lúc 2026-12-24 17:37 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51635908720) <!-- tl -->
- Seed chuỗi gió: 0, 0
- Seed: tách dữ liệu, khởi tạo MLP
- scikit-learn ghim ở requirements.txt
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
