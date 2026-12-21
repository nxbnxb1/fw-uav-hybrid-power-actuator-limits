# Chọn siêu tham số C của luật chi phí `ai_v2_cp` trên tập chỉnh riêng (tạo bởi `scripts/ai_chon_C_rieng.py`)

Hoàn thiện mục 2 "Chuẩn bị làm tiếp" của [docs/bao_cao/2026-12-19.md](../../docs/bao_cao/2026-12-19.md) và [docs/AI_DU_DOAN.md](../../docs/AI_DU_DOAN.md) mục 6.5 & 7: tách hoàn toàn bước chọn siêu tham số `C` của luật chi phí kỳ vọng `C·P(khó do rẽ) + cắt góc hình học(φ_eq)` sang một **tập chỉnh độc lập** (seed khác tập huấn luyện và tập thử), rồi mới đánh giá đúng **1 lần duy nhất** giá trị `C*` đã chọn trên **tập thử độc lập**.

## 1. Thiết kế ba tập rời nhau và các siêu tham số

- **Mô hình AI vòng 2 đã huấn luyện:** `results/ai/v2/mo_hinh.json` (MLP 32×32, học nhãn tương đối `kho_rel` trên `data/ai/re_goc_v2.npz`, 1596 seed gió khác nhau).
- **Các luật cố định chỉnh thuần trên tập huấn luyện:** `hang_so` có φ_eq = 15° (nhãn tuyệt đối, tỉ lệ khó nhỏ nhất 40 %), `hang_so_v2` có φ_eq = 12.5° (nhãn tương đối, tỉ lệ khó do rẽ 20 % < 0.2).
- **Tập chỉnh (calibration set):** 54 kịch bản — V ∈ {24,5; 26,5; 28,5} m/s × Δχ ∈ {45, 75, 105}° × gió {không, BM vừa, MIL vừa} × `SEEDS_CHINH = [800001, 800002]`, rẽ trái/phải xen kẽ. Đã kiểm tra tự động: 0 seed trùng với tập huấn luyện và 0 seed trùng với tập thử.
- **Tập thử độc lập (test set):** 54 kịch bản — cùng lưới điều kiện, `SEEDS_THU = [900001, 900002]` (khớp hoàn toàn `scripts/ai_so_sanh.py`), chỉ dùng đúng 1 lần sau khi đã khóa `C*`.
- **Cùng chuỗi gió cả 3 kênh:** trong mỗi kịch bản, mọi cách bay dùng chung điểm góc `L1`, chung thời gian mô phỏng `Tend` (nên giống hệt cả 3 kênh gió u, v, w) và dùng chung 1 lần bay thẳng (`sim/re_goc.chay_thang`) để chấm nhãn tương đối `kho_rel`.
- **Các SIÊU THAM SỐ (không từ datasheet):**
  - `C_LUOI = [25, 50, 75, 100, 150, 200, 300, 400]` m — `SIÊU THAM SỐ [25, 400] m`: trọng số quy đổi 1 lần khó do rẽ sang mét cắt góc. Lý do kỹ thuật: cắt góc hình học của cung cố định 12,5°–15° trên dải bài toán nằm khoảng 15–145 m (trung bình ~57–70 m); dưới 25 m chi phí hình học lấn át đẩy về cung gắt 45°, còn trên 400 m phần phạt xác suất áp đảo khiến φ_eq hội tụ về biên thấp nhất.
  - `P_SAO = 0.2` (`SIÊU THAM SỐ [0.05, 0.5]` từ `sim/ai_du_doan.py`): ngưỡng xác suất khó do rẽ của luật `ai_v2` và chọn `phi_c2`.
  - Ngưỡng nhãn khó: `T_GH = 0.1 s`, `E_MAX = 10 m`, `H_MAX = 10 m` (`SIÊU THAM SỐ` của `sim/re_goc.py`, `docs/AI_DU_DOAN.md`).
  - Số seed tập chỉnh: 2 seed/điều kiện (`SIÊU THAM SỐ [1, 10]`), cân bằng giữa chi phí mô phỏng và kích thước đồng nhất với tập thử (54 kịch bản).

## 2. Quy tắc chọn `C*` định trước trên tập chỉnh

Trước khi chạy tập thử, cố định quy tắc chọn trên tập chỉnh:

> Chọn `C* ∈ C_LUOI` có **cắt vào trong góc trung bình nhỏ nhất** trên tập chỉnh trong số các `C` thỏa điều kiện ràng buộc: **số kịch bản khó do rẽ trên tập chỉnh ≤ số kịch bản khó do rẽ của `hang_so_v2`**. Nếu không có `C` nào thỏa điều kiện, chọn `C` có số kịch bản khó do rẽ nhỏ nhất (hòa thì chọn cắt góc trung bình nhỏ nhất; nếu vẫn hòa thì ưu tiên `C` nhỏ hơn).

- Mức ràng buộc của `hang_so_v2` (12.5°) trên tập chỉnh: **15/54** kịch bản khó do rẽ (cắt góc trung bình **66.92 m**).
- Các giá trị `C` đạt ràng buộc trên tập chỉnh: 150 m, 200 m.
- **Giá trị chốt từ tập chỉnh:** **`C* = 150 m`** — trên tập chỉnh đạt **14/54** kịch bản khó do rẽ và cắt góc trung bình **47.29 m** (giảm 19.63 m, tương ứng 29.3 % so với `hang_so_v2`).

## 3. Kết quả quét lưới trên tập chỉnh (`SEEDS_CHINH = [800001, 800002]`, 54 kịch bản)

| Phương án / C (m) | φ_eq trung vị (không / gió vừa) | Khó do rẽ tổng (/54) | Khó do rẽ (không / gió vừa) | Cắt góc TB tổng (m) | Cắt góc TB (không / gió vừa, m) | Chạm GH do rẽ TB (s) | Lệch ngoài góc TB (m) | Đạt ràng buộc |
|---|---|---|---|---|---|---|---|---|
| `hang_so_v2` (12.5°) | 12.5° / 12.5° | 15/54 | 0/18 / 15/36 | 66.92 | 69.9 / 65.4 | 0.273 | 0 | mốc |
| C = 25 | 22.5° / 45° | 37/54 | 8/18 / 29/36 | 39.87 | 29.4 / 45.1 | 1.51 | 5.82 | không |
| C = 50 | 22.5° / 45° | 24/54 | 0/18 / 24/36 | 41.00 | 34.2 / 44.4 | 1.3 | 5.82 | không |
| C = 75 | 22.5° / 32.5° | 19/54 | 0/18 / 19/36 | 42.47 | 36.1 / 45.6 | 1.16 | 4.7 | không |
| C = 100 | 20° / 18.75° | 18/54 | 0/18 / 18/36 | 44.31 | 37.0 / 48.0 | 1.13 | 4.7 | không |
| **C* = 150** | 20° / 15° | 14/54 | 0/18 / 14/36 | 47.29 | 39.3 / 51.3 | 0.815 | 1.45 | **đạt (chọn)** |
| C = 200 | 20° / 15° | 15/54 | 0/18 / 15/36 | 48.87 | 39.6 / 53.5 | 0.816 | 1.45 | đạt |
| C = 300 | 17.5° / 12.5° | 16/54 | 0/18 / 16/36 | 51.75 | 42.1 / 56.6 | 0.704 | 0.716 | không |
| C = 400 | 17.5° / 12.5° | 16/54 | 0/18 / 16/36 | 54.76 | 43.3 / 60.5 | 0.584 | 0 | không |

## 4. Đánh giá 1 lần duy nhất `C* = 150 m` trên tập thử độc lập (`SEEDS_THU = [900001, 900002]`, 54 kịch bản)

Số liệu các phương án đối chứng (`hang_so`, `hang_so_v2`, `ai_v2`) trên cùng `SEEDS_THU` tái lập khớp `results/ai/so_sanh.md`.

### Tổng quan (trung bình trên 54 kịch bản tập thử)

| Chỉ tiêu | hang_so (15°) | hang_so_v2 (12.5°) | ai_v2 (ngưỡng) | ai_v2_cp(C*=150 m) |
|---|---|---|---|---|
| khó do rẽ (0/1) | 0.278 | 0.259 | 0.259 | 0.259 |
| khó tuyệt đối (0/1) | 0.426 | 0.481 | 0.444 | 0.426 |
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.216 | 0.144 | 0.158 | 0.818 |
| lệch đường bo do rẽ (m) | 5.1 | 4.61 | 5.4 | 10.9 |
| chênh độ cao do rẽ (m) | 3.5 | 2.68 | 3.91 | 8.41 |
| chạm giới hạn cơ cấu chấp hành (s) | 0.97 | 0.925 | 0.94 | 1.52 |
| lệch đường bo lớn nhất (m) | 9.2 | 9.39 | 9.77 | 14.4 |
| lệch độ cao lớn nhất (m) | 5.7 | 5.43 | 6.18 | 10.4 |
| lệch ra ngoài góc lớn nhất (m) | 0 | 0 | 0 | 1.45 |
| cắt vào trong góc lớn nhất (m) | 56.7 | 69.8 | 51.7 | 48.3 |
| ga bị nguồn cắt (s) | 0.0217 | 0.0228 | 0.0211 | 0.0211 |

### Theo mức gió trên tập thử

| Gió | Chỉ tiêu | hang_so (15°) | hang_so_v2 (12.5°) | ai_v2 (ngưỡng) | ai_v2_cp(C*=150 m) |
|---|---|---|---|---|---|
| không | φ_eq trung vị (độ) | 15° | 12.5° | 22.5° | 20° |
| không | số kịch bản khó do rẽ | 0/18 | 0/18 | 0/18 | 0/18 |
| không | số kịch bản khó tuyệt đối | 0/18 | 0/18 | 0/18 | 0/18 |
| không | cắt vào trong góc, trung bình (m) | 56.9 | 69.9 | 33.0 | 39.3 |
| vừa (BM, MIL) | φ_eq trung vị (độ) | 15° | 12.5° | 12.5° | 15° |
| vừa (BM, MIL) | số kịch bản khó do rẽ | 15/36 | 14/36 | 14/36 | 14/36 |
| vừa (BM, MIL) | số kịch bản khó tuyệt đối | 23/36 | 26/36 | 24/36 | 23/36 |
| vừa (BM, MIL) | cắt vào trong góc, trung bình (m) | 56.5 | 69.7 | 61.0 | 52.7 |

### ai_v2_cp(C*=150 m) so với hang_so_v2 (12.5°) (ghép cặp, ai_v2_cp(C*=150 m) − hang_so_v2 (12.5°), 54/54 cặp hợp lệ) — ablation chính cùng nhãn tương đối

- khó do rẽ: hang_so_v2 (12.5°) 14/54, ai_v2_cp(C*=150 m) 14/54; ai_v2_cp(C*=150 m) bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so_v2 (12.5°) 26/54, ai_v2_cp(C*=150 m) 23/54; ai_v2_cp(C*=150 m) bỏ được ở 3 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 0.25).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.02 [-0.29 – 8.83] | 9 / 34 / 11 | 0.0012 | xấu hơn |
| lệch đường bo do rẽ (m) | 0.788 [-1.37 – 53.8] | 9 / 41 / 4 | 0.00015 | xấu hơn |
| chênh độ cao do rẽ (m) | 0.192 [-4.47 – 60.7] | 8 / 42 / 4 | 0.00028 | xấu hơn |
| chạm giới hạn cơ cấu chấp hành (s) | 0.02 [-0.19 – 8.25] | 9 / 33 / 12 | 0.0012 | xấu hơn |
| lệch đường bo lớn nhất (m) | 0.788 [-5.19 – 51.5] | 9 / 41 / 4 | 0.0012 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.0342 [-3.4 – 59.5] | 12 / 38 / 4 | 0.0036 | xấu hơn |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 40] | 0 / 2 / 52 | 0.54 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -22.7 [-70.8 – 10.5] | 40 / 10 / 4 | 2.5e-06 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.09 – 0] | 1 / 0 / 53 | 0.63 | chưa khác rõ |

### ai_v2_cp(C*=150 m) so với hang_so (15°) (ghép cặp, ai_v2_cp(C*=150 m) − hang_so (15°), 54/54 cặp hợp lệ) — so với luật cố định vòng 1 (15°)

- khó do rẽ: hang_so (15°) 15/54, ai_v2_cp(C*=150 m) 14/54; ai_v2_cp(C*=150 m) bỏ được ở 1 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: hang_so (15°) 23/54, ai_v2_cp(C*=150 m) 23/54; ai_v2_cp(C*=150 m) bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0.01 [-0.66 – 7.35] | 7 / 31 / 16 | 0.028 | xấu hơn |
| lệch đường bo do rẽ (m) | 0.404 [-1.87 – 53.4] | 14 / 32 / 8 | 0.037 | xấu hơn |
| chênh độ cao do rẽ (m) | 0.031 [-3.21 – 56.9] | 11 / 35 / 8 | 0.096 | chưa khác rõ |
| chạm giới hạn cơ cấu chấp hành (s) | 0.015 [-0.43 – 7.07] | 6 / 32 / 16 | 0.0024 | xấu hơn |
| lệch đường bo lớn nhất (m) | 0.424 [-2.76 – 51.6] | 9 / 37 / 8 | 0.00043 | xấu hơn |
| lệch độ cao lớn nhất (m) | 0.0508 [-2.93 – 54.1] | 8 / 38 / 8 | 0.0022 | xấu hơn |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 40] | 0 / 2 / 52 | 0.72 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | -6.78 [-51.3 – 21.6] | 32 / 14 / 8 | 0.029 | tốt hơn |
| ga bị nguồn cắt (s) | 0 [-0.03 – 0] | 1 / 0 / 53 | 0.95 | chưa khác rõ |

### ai_v2_cp(C*=150 m) so với ai_v2 (ngưỡng) (ghép cặp, ai_v2_cp(C*=150 m) − ai_v2 (ngưỡng), 54/54 cặp hợp lệ) — luật chi phí (C* chọn riêng) so với luật ngưỡng vòng 2

- khó do rẽ: ai_v2 (ngưỡng) 14/54, ai_v2_cp(C*=150 m) 14/54; ai_v2_cp(C*=150 m) bỏ được ở 0 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).
- khó tuyệt đối: ai_v2 (ngưỡng) 24/54, ai_v2_cp(C*=150 m) 23/54; ai_v2_cp(C*=150 m) bỏ được ở 1 kịch bản, gây mới ở 0 (kiểm định dấu chính xác p = 1).

| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Holm) | Kết luận |
|---|---|---|---|---|
| chạm giới hạn cơ cấu chấp hành do rẽ (s) | 0 [-0.29 – 8.83] | 24 / 15 / 15 | 1 | chưa khác rõ |
| lệch đường bo do rẽ (m) | -0.13 [-1.18 – 53.8] | 28 / 14 / 12 | 1 | chưa khác rõ |
| chênh độ cao do rẽ (m) | -0.129 [-4.47 – 60.7] | 29 / 13 / 12 | 1 | chưa khác rõ |
| chạm giới hạn cơ cấu chấp hành (s) | 0 [-0.19 – 8.25] | 24 / 14 / 16 | 1 | chưa khác rõ |
| lệch đường bo lớn nhất (m) | 0 [-2.2 – 51.5] | 23 / 19 / 12 | 1 | chưa khác rõ |
| lệch độ cao lớn nhất (m) | -0.000956 [-3.52 – 59.5] | 27 / 15 / 12 | 1 | chưa khác rõ |
| lệch ra ngoài góc lớn nhất (m) | 0 [0 – 40] | 0 / 2 / 52 | 1 | chưa khác rõ |
| cắt vào trong góc lớn nhất (m) | 3.81 [-70.8 – 10.5] | 10 / 32 / 12 | 1 | chưa khác rõ |
| ga bị nguồn cắt (s) | 0 [0 – 0] | 0 / 0 / 54 | 1 | chưa khác rõ |

### Tóm tắt kết quả trên tập thử

- **`ai_v2_cp(C* = 150 m)` so với `hang_so_v2` (12.5°):** khó do rẽ 14/54 so với 14/54; cắt góc trung bình toàn tập giảm từ 69.8 m xuống 48.3 m (không gió 69.9 → 39.3 m; gió vừa 69.7 → 52.7 m).
- **`ai_v2_cp(C* = 150 m)` so với `hang_so` (15°):** khó do rẽ 14/54 so với 15/54; cắt góc trung bình toàn tập 56.7 → 48.3 m (không gió 56.9 → 39.3 m; gió vừa 56.5 → 52.7 m).
- **`ai_v2_cp(C* = 150 m)` so với `ai_v2` (ngưỡng):** khó do rẽ 14/54 so với 14/54; cắt góc trung bình toàn tập 51.7 → 48.3 m (không gió 33.0 → 39.3 m; gió vừa 61.0 → 52.7 m).

## 5. Kiểm tra giới hạn linh kiện theo datasheet (`sim/kiem_gioi_han.py`)

Kiểm tra `sim.kiem_gioi_han.kiem(log)` trên **mọi lần mô phỏng duy nhất** (gồm cả bay thẳng và từng cung bo `φ_eq` duy nhất sau khi gom `set(phi)`):

- **Tập chỉnh:** 246 lần mô phỏng duy nhất (54 lần bay thẳng + 192 lần bay qua góc) — **vi phạm mức HỎNG: 0/246**.
- **Tập thử:** 226 lần mô phỏng duy nhất (54 lần bay thẳng + 172 lần bay qua góc) — **vi phạm mức HỎNG: 0/226**.
- **Tổng cộng:** **0/472 lần HỎNG** (100 % kết quả hợp lệ theo `config/gioi_han.toml`).

Các **cảnh báo** ghi nhận kèm kết quả (không thuộc mức HỎNG, khớp phát hiện của `docs/AI_DU_DOAN.md` mục 6.7 và `config/gioi_han.toml`):

| Giới hạn cảnh báo | Tập chỉnh (/246) | Tập thử (/226) |
|---|---|---|
| Dòng siêu tụ so với dòng liên tục 10 A | 154 | 136 |
| Dòng stack H-500 so với ngưỡng 30 A của bộ điều khiển | 214 | 198 |

## 6. Hình đường cong Pareto

![Đường cong Pareto tập chỉnh và đánh giá tập thử](chon_C.png)

Hình gốc: [chon_C.png](chon_C.png).

## Tái lập

- Code: commit [`9cbfe22`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9cbfe229bff8493a44e05c10426398882c0c356e) **có sửa chưa commit** <!-- tl -->
- Chạy lúc 2026-12-21 11:29 UTC <!-- tl -->
- Seed chuỗi gió: 800001, 800002, 900001, 900002
- Tập chỉnh: SEEDS_CHINH = [800001, 800002] (54 kịch bản); tập thử độc lập: SEEDS_THU = [900001, 900002] (54 kịch bản)
- Mô hình: results/ai/v2/mo_hinh.json (vòng 2); hang_so φ_eq = 15° (v1), hang_so_v2 φ_eq = 12.5° (v2); P_SAO = 0.2
- Lưới C_LUOI = [25.0, 50.0, 75.0, 100.0, 150.0, 200.0, 300.0, 400.0] m (SIÊU THAM SỐ [25, 400] m); kết quả chọn trên tập chỉnh: C* = 150 m
- Lệnh chạy: python scripts/ai_chon_C_rieng.py
- Python 3.14.3; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (ghim ở requirements.txt)
