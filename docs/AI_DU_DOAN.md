# Mô hình AI dự đoán tình huống khó và rẽ từ trước (Issue #1 mục 6)

Bản hoàn thiện: vòng 1 ngày 17/12/2026 (mục 1–5), vòng 2 ngày 18/12/2026 (mục 6), hiệu chỉnh độc lập siêu tham số C và vòng 3 đa cơ động ngày 21/12/2026 (mục 6.8 và mục 7). Ý tưởng của anh nxb: học các tình huống khó để biết trước đoạn quỹ đạo sắp tới máy bay có bay nổi không (chạm giới hạn cơ cấu chấp hành, bám được quỹ đạo không); nếu không thì bẻ lái từ trước, chấp nhận sai số ban đầu để dễ điều khiển rồi quay lại quỹ đạo.

## 1. Bài toán cụ thể đã làm

- **Tình huống:** bay bằng ở 100 m theo đường gấp khúc, đổi hướng Δχ tại một điểm góc ([sim/re_goc.py](../sim/re_goc.py)). Máy bay bám đường bằng dẫn đường BM Ch. 10 (đường thẳng, cung tròn) và bộ lái tự động mốc (BM Ch. 6, ωn = 9).
- **"Bẻ lái từ trước":** thay vì rẽ đúng tại góc, máy bay rời đoạn 1 sớm và đi một **cung bo** bán kính R tiếp xúc với hai đoạn (cách bám điểm có cung bo của BM Ch. 11). R viết qua góc nghiêng tương đương φ_eq = atan(V²/(gR)). φ_eq lớn thì cung gắt, bám sát đường gấp khúc nhưng khó bay. φ_eq nhỏ thì cung rộng, dễ bay nhưng cắt góc nhiều. Đây đúng là "chấp nhận một đoạn sai số để dễ điều khiển".
- **Nhãn "khó"** của một lần bay qua góc, chấm từ 100 m trước điểm vào cung:
  - cơ cấu chấp hành chạm giới hạn (cánh liệng hoặc cánh lái độ cao ở giới hạn góc, cánh liệng ở giới hạn tốc độ) tổng quá 0,1 s;
  - lệch khỏi cung bo đã định quá 10 m, hoặc lệch độ cao quá 10 m;
  - mất kiểm soát;
  - HỎNG theo giới hạn datasheet, khi đã có `sim/kiem_gioi_han.py` (PR #9).

  Các ngưỡng 0,1 s, 10 m, 10 m là SIÊU THAM SỐ do nhóm chọn.
- **Mô hình AI:** dự đoán xác suất khó từ (V, Δχ, φ_eq, σu, σw của gió). Mạng MLP 2 lớp ẩn × 32 ([scripts/ai_huan_luyen.py](../scripts/ai_huan_luyen.py)); trọng số lưu JSON, chạy bằng numpy ([sim/ai_du_doan.py](../sim/ai_du_doan.py)).
- **Bộ lập quỹ đạo dùng AI:** trước mỗi góc, thử φ_eq từ 45° xuống 10° và chọn φ_eq lớn nhất (cắt góc ít nhất) có xác suất khó < 0,2 (SIÊU THAM SỐ P_SAO).

## 2. Dữ liệu, huấn luyện, đường học

- **Dữ liệu** ([scripts/ai_sinh_du_lieu.py](../scripts/ai_sinh_du_lieu.py), [data/ai/re_goc.md](../data/ai/re_goc.md)): 1600 lần mô phỏng mô hình đầy đủ. Mỗi lần lấy ngẫu nhiên V ∈ [24, 29] m/s, Δχ ∈ [30, 120]°, φ_eq ∈ [10, 45]°, một trong 5 mức gió (không, BM nhẹ/vừa, MIL nhẹ/vừa) với chuỗi gió riêng. Sinh mất khoảng 25 phút trên 2 nhân.
  - Tỉ lệ khó: 75 %. Theo mức gió: không gió 50 %, mức nhẹ 69 %, mức vừa 93–94 %.
  - Theo φ_eq: 39–40 % ở 10–20°, 86 % ở 25–30°, 100 % từ 30°.
  - Không lần nào mất kiểm soát.
- **Tách:** 70 % huấn luyện, 15 % kiểm định, 15 % thử, rời nhau (seed 0).
- **Tiêu chí dừng ("học đến khi xác lập"):** dừng khi 50 vòng liên tiếp log-loss kiểm định không giảm quá 1e-4, rồi lấy lại trọng số tốt nhất. Kết quả: **dừng ở vòng 77, tốt nhất ở vòng 27.**
- **Đường học** ([results/ai/duong_hoc.png](../results/ai/duong_hoc.png)): log-loss kiểm định giảm nhanh tới khoảng vòng 15 rồi phẳng ở 0,18. Log-loss huấn luyện vẫn giảm tiếp, tức bắt đầu học thuộc, nên dừng ở chỗ kiểm định phẳng là đúng.
- **Tập thử** ([results/ai/huan_luyen.md](../results/ai/huan_luyen.md)):
  - MLP: log-loss 0,224, AUC 0,961, đúng 90,4 %.
  - Hồi quy logistic bậc hai tốt ngang (0,206; 0,962; 91,2 %).
  - Logistic tuyến tính kém hơn (0,290; 0,929).
  - Luật chỉ theo φ_eq kém hẳn (0,372; 0,860).

  Nghĩa là tốc độ, góc rẽ và gió đều mang thông tin. Nhưng **bài này chưa cần mạng sâu**: một mô hình bậc hai đủ.
- **Bản đồ xác suất** ([results/ai/ban_do.png](../results/ai/ban_do.png)): không gió, biên khả thi ở φ_eq khoảng 23–25°, gần như không đổi theo Δχ. Gió vừa: không φ_eq nào xuống dưới 0,2 (ở φ_eq 10° vẫn khoảng 0,4–0,8).

## 3. So sánh có / không có AI (ablation vòng 1)

[scripts/ai_so_sanh.py](../scripts/ai_so_sanh.py), [results/ai/so_sanh.md](../results/ai/so_sanh.md), [vết bay](../results/ai/vet_bay.png).

**Thiết kế:** 54 kịch bản (V 24,5 / 26,5 / 28,5 m/s × Δχ 45 / 75 / 105° × gió không / BM vừa / MIL vừa × 2 seed chưa dùng khi huấn luyện). Mỗi kịch bản chạy ba cách trên cùng chuỗi gió. Điểm góc đặt cùng chỗ và thời gian mô phỏng chung, để máy bay tới góc cùng lúc và gặp cùng gió ở cả ba kênh u, v, w:
- **gấp:** không AI, không bo;
- **hằng số:** không AI, φ_eq = 15° cho mọi góc. Đây là luật cố định tốt nhất, chỉnh trên chính tập huấn luyện: φ_eq có tỉ lệ khó thấp nhất. Không φ_eq nào xuống dưới 0,2;
- **AI:** chọn φ_eq cho từng góc.

> **Sửa ngày 18/12.** Bản 17/12 để thời gian mô phỏng theo độ dài cung của từng cách. `sim/gio.py` sinh kênh v, w sau kênh u từ cùng một bộ sinh số ngẫu nhiên, nên khác thời gian mô phỏng thì kênh v, w khác nhau dù cùng seed. Như vậy ba cách chỉ gặp cùng kênh u. Nay mọi cách trong một kịch bản dùng chung thời gian mô phỏng (`sim/re_goc.chay_goc(..., Tend=...)`). Số dưới đây là bản đã sửa. Không gió thì không đổi; gió vừa đổi nhẹ (số kịch bản khó: luật cố định 26 → 23, AI vẫn 25). Phần so ý tưởng (mục 5, `scripts/so_sanh_y_tuong.py`) dùng chung `TEND` nên không bị lỗi này.

| Chỉ tiêu (trung bình 54 kịch bản) | gấp | hằng số | AI |
|---|---|---|---|
| Số kịch bản khó | 54 | 23 | 25 |
| Lệch ra ngoài góc lớn nhất (m) | 81,7 | 0 | 0 |
| Lệch độ cao lớn nhất (m) | 25,8 | 5,7 | 6,2 |
| Chạm giới hạn cơ cấu chấp hành (s) | 1,98 | 0,97 | 0,98 |
| Cắt vào trong góc lớn nhất (m) | 80,5 | 56,7 | 70,3 |

- **AI so với không bo:** bỏ được khó ở 29/54 kịch bản, không gây khó mới (p = 4·10⁻⁹). Không còn lệch ra ngoài góc (82 → 0 m). Lệch độ cao và chạm giới hạn cơ cấu chấp hành giảm ở cả 54/54 kịch bản (Wilcoxon, Holm, p < 10⁻⁸). Đây là lợi ích của "bẻ lái từ trước" nói chung, AI hay luật cố định đều có.
- **AI so với luật cố định tốt nhất (ablation chính):**

  | Gió | Cắt góc: cố định → AI | Kịch bản khó: cố định / AI |
  |---|---|---|
  | Không gió | **57 → 32 m (−43 %)** | 0 / 0 |
  | Gió vừa | 57 → 89 m | 23 / 25 |

  Không gió: AI chọn φ_eq 20–25°, cắt góc ít hơn mà vẫn không khó. Gió vừa: AI không tìm được φ_eq nào dưới ngưỡng nên lấy cung rộng nhất, cắt góc nhiều hơn mà số kịch bản khó không giảm. Tính chung: số kịch bản khó không khác rõ (0 bỏ được, 2 mới, p = 0,5); cắt góc xấu hơn (p = 0,035).
- **Nguyên nhân kết quả xấu ở gió vừa:** nhãn "khó" ở gió vừa chủ yếu do chính nhiễu loạn (lệch > 10 m, độ cao > 10 m ngay cả khi bay thẳng), không do chọn cung. Lựa chọn φ_eq không cứu được, nên mô hình đúng khi báo khó. Nhưng quy tắc "lấy cung rộng nhất khi không đạt ngưỡng" chỉ làm cắt góc thêm. Vòng 2 đã đo trực tiếp: khi gió vừa, riêng lần bay thẳng cùng chuỗi gió đã khó ở 65–66 % số mẫu (mục 6.2).
- **Đề xuất vòng 2:**
  1. Nhãn tương đối: so với cùng chuỗi gió khi bay thẳng, chỉ tính phần lệch và chạm giới hạn do rẽ gây ra. **Đã làm (mục 6).**
  2. Thay ngưỡng cứng bằng chi phí kỳ vọng P(khó)·C + cắt góc, hoặc khi không đạt ngưỡng thì giữ luật cố định. **Đã làm cả hai (mục 6).**
  3. Thêm tình huống leo, hạ, đổi tốc độ và chuỗi nhiều góc, nơi giới hạn nguồn tham gia nhiều hơn (ở đây ga gần như không bị nguồn cắt). Chưa làm (mục 7).

## 4. Phát hiện phụ: bộ mốc ωn = 9 suy biến quanh 27 m/s

Khi tính lại hệ số bộ mốc BM Ch. 6 với ωn = 9 tại tốc độ trim 27 m/s thì kp_θ ≈ −0,001 và hệ số P vòng độ cao bằng 108,8 (ở 25 m/s là −0,46 và 0,30). Lý do: ωn² ≈ a_θ2 (BM Eq. 6.9), mà a_θ2 tỉ lệ V². Máy bay khi đó tụt độ cao đều khoảng 1,6 m/s dù lệnh θ đã bão hòa 20°. Trên khoảng 27,5 m/s kp_θ đổi dấu. Cùng hiện tượng mà PR #3 (T4) gặp khi đổi quán tính, và mà `scripts/du_tru_on_dinh.py` ghi là ràng buộc "ωn > √a2".

Vì vậy, kịch bản rẽ góc tính hệ số ở 25 m/s cho mọi tốc độ bay, giống nhiệm vụ chuẩn, và chỉ lượng trim lấy ở tốc độ bay thật. Không làm vậy thì AI sẽ học "27 m/s là khó", tức học một lỗi của bộ mốc chứ không phải giới hạn vật lý.

## 5. Nghiên cứu đã làm việc tương tự và điểm mới

Đọc ngày 17/12/2026 qua bản toàn văn công khai (arXiv, NSF PAR, trang của trường). Bốn bài đã đọc toàn văn đã được đánh số 151–154 trong [LITERATURE.md](LITERATURE.md) mục 13 (riêng Marque et al. 2024 chưa đọc toàn văn nên không đưa vào `LITERATURE.md`).

| Nguồn | Làm gì | Khác với nhóm |
|---|---|---|
| J. Osborne, R. Rysdyk, "Waypoint guidance for small UAVs in wind", Univ. Washington, bài AIAA (năm không ghi trên trang; tên file 2005) | Khoảng cách rẽ trước d_p lấy từ **bảng tra** dựng bằng mô phỏng rẽ ở góc nghiêng lớn nhất, tra theo Δχ, hướng và tốc độ gió, tốc độ khí. Aerosonde 6 bậc tự do. Kết quả chính không có nhiễu loạn, chỉ so định tính bằng hình | Cùng khung Aerosonde, cùng ý "rẽ trước". Nhóm thay bảng tra bằng **mô hình học dự đoán khả thi**, có nhiễu loạn, nhãn gồm cả **giới hạn cơ cấu chấp hành và nguồn**, so sánh định lượng có kiểm định |
| C. Y. Lim, H. Ossareh, I. Kolmanovsky, "Reference governors based on offline training of regression neural networks" (NSF PAR, năm/nơi đăng không ghi trên trang) | Mạng hồi quy học khoảng cách tới ràng buộc từ dữ liệu mô phỏng offline, dùng trực tuyến để chọn lệnh tham chiếu thỏa ràng buộc. Họ cài lại cách **phân loại** an toàn/không an toàn của Lanchares et al. và thấy cách đó không giữ được ràng buộc ở mọi trường hợp | Cùng tư tưởng "học offline rồi sửa lệnh". Cảnh báo cho nhóm: phân loại không cho bảo đảm, nên nhóm dùng như ngưỡng xác suất và chỉ kiểm định thống kê, không tuyên bố an toàn |
| M. Ayubirad, H. R. Ossareh, "A machine learning-based reference governor for nonlinear systems with application to automotive fuel cells", IEEE 2025, arXiv:2410.03894 | Mạng nơ-ron xấp xỉ bộ điều chỉnh tham chiếu dự đoán cho **pin nhiên liệu** (giới hạn tỉ lệ dư oxy), cộng bước hiệu chỉnh độ nhạy. Riêng mạng nơ-ron vẫn vi phạm ràng buộc | Gần phần nguồn của đề tài. Gợi ý nối tiếp: dùng cùng cách cho giới hạn dòng, tốc độ tăng dòng của FC |
| A. Srikanthan, H. Zhang, S. Folk, V. Kumar, N. Matni, "Quad-LCD: Layered control decomposition enables actuator-feasible quadrotor trajectory planning", arXiv:2505.10228, 2025 | MLP học "mức khó bám" từ 200 000 lần mô phỏng quadrotor, dùng làm phạt khi lập quỹ đạo để tránh bão hòa động cơ. Tỉ lệ rơi 6 % so với 41–54 % ở các cách đối chứng. Không có gió; không báo đường học | Gần nhất về ý tưởng. Khác: quadrotor, không gió, không có giới hạn nguồn; nhóm báo đường học, tiêu chí dừng, tập thử riêng |
| A. Marque, D. Delahaye, P. Maréchal, I. Berry, "The UAV feasibility trajectory prediction using convolution neural networks", 2024 (HAL hal-04844569) | Theo đoạn tóm tắt: CNN phân loại tính khả thi của quỹ đạo UAV từ lưới hiệp phương sai gió | **Chưa đọc được toàn văn** (trang HAL chặn truy cập tự động), chỉ biết qua đoạn tóm tắt |

**Điểm mới khả dĩ (nhỏ), để nhóm xem:** dự đoán bằng học máy khả năng bay qua góc của UAV cánh bằng khi có nhiễu loạn, với nhãn gồm đồng thời giới hạn cơ cấu chấp hành, giới hạn nguồn lai và bám quỹ đạo. Dùng dự đoán đó chọn bán kính cung bo cho từng góc. So với luật cố định tốt nhất chỉnh trên cùng dữ liệu (ablation trung thực), không chỉ so với "không làm gì". Trong các nguồn trên, chưa nguồn nào làm đúng tổ hợp này cho UAV cánh bằng; Osborne & Rysdyk gần nhất nhưng dùng bảng tra và không xét giới hạn.

## 6. Vòng 2: nhãn "khó do rẽ" và chọn cung theo chi phí (18/12/2026)

### 6.1 Nhãn tương đối

- Mỗi mẫu chạy thêm một lần **bay thẳng** cùng chuỗi gió, cùng thời gian mô phỏng, cùng chỗ xuất phát ([sim/re_goc.py](../sim/re_goc.py), `chay_thang`). Hai lần bay giống hệt nhau tới lúc vào cung, nên hiệu số giữa chúng là phần do rẽ gây ra (`tuong_doi`). So từng thời điểm trong cửa sổ chấm:
  - thời gian cơ cấu chấp hành chạm giới hạn lúc rẽ mà lần bay thẳng cùng lúc không chạm;
  - lệch khỏi đường đã định vượt quá lệch của lần bay thẳng cùng lúc;
  - chênh độ cao giữa hai lần bay cùng lúc.
- Ngưỡng giữ nguyên như nhãn tuyệt đối (0,1 s, 10 m, 10 m, các SIÊU THAM SỐ ở mục 1). Không gió thì hai nhãn trùng nhau.
- Giới hạn của cách đo: chạm giới hạn trùng lúc với lần bay thẳng thì không tính cho rẽ (đếm thiếu); hiệu của hai độ lệch không dấu chỉ là xấp xỉ phần lệch do rẽ.

### 6.2 Dữ liệu

[data/ai/re_goc_v2.md](../data/ai/re_goc_v2.md) (`python scripts/ai_sinh_du_lieu.py --vong2`): cùng 1600 điều kiện và cùng seed chuỗi gió như vòng 1, tổng 3200 lần mô phỏng, khoảng 25 phút trên 2 nhân.

- **Tái lập:** nhãn tuyệt đối trùng vòng 1 ở 1600/1600 mẫu.
- **Không gió:** hai nhãn trùng ở 322/324 mẫu. 2 mẫu lệch vì làm tròn số thực đúng ở ngưỡng 0,1 s (10 bước 0,01 s).

| Mức gió | Khó tuyệt đối | Bay thẳng đã khó | Khó do rẽ |
|---|---|---|---|
| không | 50 % | 0 % | 51 % |
| BM nhẹ | 69 % | 9 % | 67 % |
| BM vừa | 93 % | 66 % | 83 % |
| MIL nhẹ | 69 % | 14 % | 67 % |
| MIL vừa | 94 % | 65 % | 79 % |

Khi gió vừa, tỉ lệ khó do rẽ tăng rõ theo φ_eq: 41 % ở 10–15°, 49 % ở 15–20°, 74 % ở 20–25°, 98 % ở 25–30°, 100 % từ 30°. Nghĩa là chọn cung vẫn có tác dụng thật khi gió vừa; nhãn tuyệt đối đã che mất tác dụng đó.

### 6.3 Huấn luyện

Cùng MLP, cùng cách tách 70/15/15, cùng tiêu chí dừng ([results/ai/v2/huan_luyen.md](../results/ai/v2/huan_luyen.md), `python scripts/ai_huan_luyen.py --vong2`).

- **Dừng ở vòng 67, tốt nhất ở vòng 17** ([đường học](../results/ai/v2/duong_hoc.png)): log-loss kiểm định phẳng ở 0,156 từ khoảng vòng 12 rồi tăng nhẹ, còn log-loss huấn luyện vẫn giảm.
- **Tập thử:** MLP log-loss 0,213, AUC 0,973. Hồi quy logistic bậc hai tốt ngang (0,206; 0,975), tuyến tính kém hơn (0,268; 0,950), luật chỉ theo φ_eq kém hẳn (0,332; 0,905).
- **Mô hình vòng 1 đoán nhãn mới:** log-loss 0,355, AUC 0,942, kém hơn rõ. Vậy phải học lại trên nhãn mới, không chỉ đổi luật chọn.
- **Bản đồ** ([results/ai/v2/ban_do.png](../results/ai/v2/ban_do.png), V = 26,5 m/s): biên P = 0,2 ở φ_eq khoảng 23–24° khi không gió, 13–14° khi gió vừa. Ở vòng 1, khi gió vừa không có biên nào.

### 6.4 Hai luật chọn cung

- **ai_v2 (ngưỡng):** φ_eq lớn nhất có P(khó do rẽ) < 0,2. Không đạt thì **giữ φ_eq của luật cố định**, thay vì lấy cung rộng nhất như vòng 1 (`sim/ai_du_doan.chon_phi(..., du_phong=...)`).
- **ai_v2_cp (chi phí kỳ vọng):** φ_eq nhỏ nhất hóa C·P(khó do rẽ) + cắt góc hình học R(1 − cos(Δχ/2)) (`chon_phi_chi_phi`, `cat_goc`). **C = 100 m là SIÊU THAM SỐ, chọn trước khi chạy so sánh**: cỡ cắt góc của luật cố định ở góc 105°.
- **Luật cố định chỉnh trên nhãn tương đối:** φ_eq = 12,5°, φ lớn nhất có tỉ lệ khó do rẽ dưới 0,2 trên tập huấn luyện. Luật này cắt góc nhiều hơn luật 15° của vòng 1, nên ablation so với cả hai.

### 6.5 Ablation

Cùng 54 kịch bản, cùng chuỗi gió ở cả ba kênh như mục 3, thêm một lần bay thẳng mỗi kịch bản để chấm khó do rẽ ([results/ai/so_sanh.md](../results/ai/so_sanh.md), [vết bay](../results/ai/vet_bay.png)).

| Chỉ tiêu | gấp | cố định 15° (v1) | AI v1 | cố định 12,5° (v2) | **AI v2 ngưỡng** | AI v2 chi phí |
|---|---|---|---|---|---|---|
| Số kịch bản khó do rẽ (/54) | 54 | 15 | 14 | 14 | **14** | 17 |
| Số kịch bản khó tuyệt đối (/54) | 54 | 23 | 25 | 26 | **24** | 26 |
| Cắt góc trung bình, không gió (m) | 83 | 57 | 32 | 70 | **33** | 37 |
| Cắt góc trung bình, gió vừa (m) | 79 | 57 | 89 | 70 | **61** | 45 |
| Chạm giới hạn do rẽ, trung bình (s) | 1,26 | 0,22 | 0,15 | 0,14 | **0,16** | 1,09 |
| Lệch ra ngoài góc, trung bình (m) | 81,7 | 0 | 0 | 0 | **0** | 3,2 |

- **AI v2 ngưỡng so với luật cố định cùng nhãn (ablation chính):** số kịch bản khó do rẽ bằng nhau (14/14; không bỏ được, không gây mới). Cắt góc ít hơn ở 30/54 kịch bản, không kịch bản nào nhiều hơn (trung vị −9 m, p = 2·10⁻⁵). Đổi lại, lệch đường bo và chênh độ cao do rẽ tăng nhẹ (trung vị +0,1 m và +0,15 m, lớn nhất 4,9 m), vì cung gắt hơn.
- **So với AI vòng 1:** số kịch bản khó do rẽ bằng nhau (14/14). Khi gió vừa, cắt góc giảm từ 89 xuống 61 m, tức hết lỗi "lấy cung rộng nhất". Tính chung cắt góc ít hơn ở 36/54 kịch bản, nhiều hơn ở 2 (p = 1,5·10⁻⁶). Chênh độ cao do rẽ tăng nhẹ (trung vị +0,7 m).
- **So với luật cố định 15° của vòng 1:** chưa khác rõ (khó do rẽ 14 so với 15; cắt góc tính chung p = 1; lệch đường bo lớn nhất tăng trung vị 0,75 m, p = 0,002). Không gió, AI vẫn cắt góc ít hơn khoảng 42 % (57 → 33 m). **Gió vừa, AI cắt góc nhiều hơn một chút (57 → 61 m)**, vì lúc đó AI thường chọn 12,5°. Như vậy khi gió vừa, AI vòng 2 **vẫn chưa hơn** luật cố định tốt nhất; nó chỉ hết thua như vòng 1.
- **AI v2 chi phí (C = 100 m):** cắt góc ít nhất (gió vừa 45 m), nhưng thêm 3 kịch bản khó do rẽ (17 so với 14, p = 0,25). Có kịch bản chạm giới hạn thêm tới 8,8 s và vượt ra ngoài góc tới 40 m. Đánh đổi đúng như C quy định.
- **Độ nhạy với C** (số kịch bản khó do rẽ / cắt góc trung bình; không gió | gió vừa):

  | C (m) | φ_eq trung vị | Khó do rẽ | Cắt góc (m) |
  |---|---|---|---|
  | 25 | 22,5° \| 45° | 8/18 \| 30/36 | 29 \| 36 |
  | 50 | 22,5° \| 45° | 0/18 \| 25/36 | 34 \| 37 |
  | **100** | 20° \| 18,75° | 0/18 \| 17/36 | 37 \| 45 |
  | 200 | 20° \| 15° | 0/18 \| 14/36 | 40 \| 55 |

  Với C nhỏ (25–50 m), khi gió vừa P(khó do rẽ) cao ở mọi φ_eq, nên phần cắt góc chiếm ưu thế và luật chọn cung gắt nhất (45°). Đây là điểm yếu của chi phí kỳ vọng khi xác suất gần bão hòa. C = 200 m cho cùng số kịch bản khó với luật cố định (14/36) mà cắt góc ít hơn (55 so với 57 và 70 m). Nhưng C này chọn **sau** khi thấy kết quả nên chưa được tính là kết quả. Cách đúng: chọn C trên một tập kịch bản chỉnh riêng (seed khác) rồi mới chạy tập thử.

### 6.6 Kết luận vòng 2

- Nhãn tương đối sửa đúng nguyên nhân đã chẩn đoán ở vòng 1. Mô hình học được phần khó do rẽ khi gió vừa (biên 13–14°), và AI không còn làm xấu hơn luật cố định cùng nhãn.
- Lợi ích rõ vẫn chỉ ở không gió (cắt góc ít hơn khoảng 42 % so với luật cố định tốt nhất, không thêm khó). Khi gió vừa, ở bài một góc này, AI chưa hơn luật cố định tốt nhất: chọn cung lúc đó gần như chỉ là chọn giữa 12,5° và 15°.
- Đề nghị ghi trung thực trong bài: lợi ích của AI ở đây là **thích nghi theo điều kiện** (không gió dùng cung gắt, gió vừa dùng cung rộng), không phải giảm số tình huống khó so với một luật cố định chỉnh kỹ.

### 6.7 Kiểm dữ liệu theo giới hạn datasheet (ô 1 của mục 6 trong Issue #1)

Bộ kiểm tra giới hạn `sim/kiem_gioi_han.py` nằm ở PR #9, chưa gộp vào nhánh này. Nên mình kiểm trên một bản gộp thử (nhánh này + #9, không xung đột) bằng [scripts/ai_kiem_gioi_han.py](../scripts/ai_kiem_gioi_han.py): chạy lại đúng 1600 lần bay qua góc của dữ liệu (cùng điều kiện, cùng seed gió) và đưa log từng lần vào bộ kiểm tra. Ngày 18/12/2026:

- **Vi phạm mức HỎNG: 0/1600.** Dữ liệu huấn luyện không có lần chạy nào phải loại.
- Cảnh báo (không loại, nhưng nhóm cần biết):
  - dòng stack H-500 vượt ngưỡng 30 A của bộ điều khiển (sổ tay V1.3 tr. 32): 1425/1600 lần;
  - dòng siêu tụ vượt dòng liên tục 10 A: 1139/1600 lần.

  Đây đúng là hai cảnh báo PR #9 đã ghi cho nhiệm vụ chuẩn (pin nhiên liệu chạy khoảng 35 A, sổ tay tự mâu thuẫn giữa 30 A và 42 A).
- Nhãn khó trên bản gộp trùng `data/ai/re_goc.npz` ở 1600/1600 mẫu: #9 chỉ thêm khóa log, không đổi kết quả mô phỏng.
- Sau khi gộp #9, `scripts/ai_sinh_du_lieu.py` tự ghi cột `hong` và tính mẫu HỎNG là khó; chạy lại `scripts/ai_kiem_gioi_han.py` để kiểm lại.

### 6.8 Chọn siêu tham số C của luật chi phí trên tập chỉnh riêng (21/12/2026)

Để bỏ hẳn lỗi rò rỉ dữ liệu nêu ở mục 6.5 (chọn `C` sau khi xem tập thử), [scripts/ai_chon_C_rieng.py](../scripts/ai_chon_C_rieng.py) tách ba tập rời nhau theo seed chuỗi gió:
- **Tập huấn luyện:** `data/ai/re_goc_v2.npz` (1596 seed gió khác nhau, huấn luyện `results/ai/v2/mo_hinh.json`).
- **Tập chỉnh (calibration):** 54 kịch bản trên `SEEDS_CHINH = [800001, 800002]` (0 seed trùng tập huấn luyện/tập thử), quét `C ∈ [25, 50, 75, 100, 150, 200, 300, 400]` m (`SIÊU THAM SỐ [25, 400] m`) với quy tắc chốt trước: chọn `C` có cắt góc trung bình nhỏ nhất trong số các `C` có số kịch bản khó do rẽ `≤` luật cố định `hang_so_v2` (15/54 trên tập chỉnh).
- **Tập thử độc lập:** 54 kịch bản trên `SEEDS_THU = [900001, 900002]` (khớp `scripts/ai_so_sanh.py`), chỉ đánh giá đúng 1 lần sau khi khóa `C*`.

Kết quả ([results/ai/chon_C.md](../results/ai/chon_C.md), [Pareto](../results/ai/chon_C.png)):
- Trên tập chỉnh: chọn **`C* = 150 m`** (14/54 khó do rẽ, cắt góc trung bình 47,29 m so với 66,92 m của `hang_so_v2`).
- Trên tập thử độc lập (`SEEDS_THU`), `ai_v2_cp(C* = 150 m)` đạt **14/54** kịch bản khó do rẽ (bằng `hang_so_v2` 14/54 và `ai_v2` 14/54; `hang_so` 15° là 15/54):
  - Cắt góc trung bình toàn tập giảm từ **69,8 → 48,3 m** so với `hang_so_v2` (40/54 cặp tốt hơn, trung vị −22,7 m, p = 2,5·10⁻⁶) và từ **56,7 → 48,3 m** so với `hang_so` 15° (32/54 cặp tốt hơn, trung vị −6,78 m, p = 0,029; không gió 56,9 → 39,3 m, gió vừa 56,5 → 52,7 m).
  - Đánh đổi ghi nhận trung thực: do chọn cung gắt hơn ở một vài kịch bản gió vừa, thời gian chạm giới hạn cơ cấu chấp hành do rẽ (trung bình 0,818 s so với 0,144–0,216 s) và lệch đường bo/độ cao do rẽ tăng có ý nghĩa (p < 0,04; có 2/54 kịch bản lệch ngoài góc tối đa 40 m).
- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`):** **0/472 lần HỎNG** (0/246 trên tập chỉnh, 0/226 trên tập thử).

## 7. Vòng 3: kịch bản đa cơ động — 2 góc nối tiếp + leo/hạ + đổi tốc độ (21/12/2026)

Hoàn thiện mục mở rộng sang tình huống có giới hạn nguồn tham gia ([sim/re_goc_v3.py](../sim/re_goc_v3.py), [scripts/ai_v3_chay.py](../scripts/ai_v3_chay.py)):

- **Kịch bản:** đường bay gồm 3 đoạn, 2 góc rẽ nối tiếp (`Δχ₁, Δχ₂`), kết hợp lệnh dốc thay đổi độ cao `Δh ∈ [−30, +60]` m (1,5 m/s) và thay đổi tốc độ `ΔV ∈ [−2, +3]` m/s khởi phát đồng thời quanh góc đầu. Nhãn **khó Vòng 3** bật nếu chạm giới hạn cánh lái > 0,1 s, **ga bị nguồn cắt > 2 s** (`T_PWR = 2 s`, SIÊU THAM SỐ), lệch đường bo > 10 m, lệch độ cao so với lệnh dốc > 10 m, mất kiểm soát hoặc HỎNG datasheet.
- **Dữ liệu** ([data/ai/da_co_dong_v3.md](../data/ai/da_co_dong_v3.md)): 240 lần mô phỏng đầy đủ (`V₀ ∈ [24, 27]` m/s, 5 mức gió), tỉ lệ khó 85,4 %, **0/240 HỎNG datasheet**, trong đó riêng các pha leo + tăng tốc kích hoạt cắt ga do nguồn rõ rệt.
- **Huấn luyện** ([results/ai/v3/huan_luyen.md](../results/ai/v3/huan_luyen.md), [đường học](../results/ai/v3/duong_hoc.png)): MLP 32×32 trên 8 đặc trưng `(V₀, ΔV, Δh, Δχ₁, Δχ₂, φ_eq, σ_u, σ_w)`, tách 70/15/15 (seed 0), dừng sớm tại vòng **168** (tốt nhất vòng **118**, log-loss kiểm định 0,1211). Tập thử độc lập: MLP đạt **AUC 0,956**, log-loss 0,275, Brier 0,079, đúng 91,7 % (hồi quy logistic tuyến tính AUC 0,956, log-loss 0,213; luật chỉ theo `φ_eq` AUC 0,933, đúng 80,6 %).
- **Ablation trên 24 kịch bản thử độc lập** (`SEEDS = [930001, 930002]`, 4 chế độ đa cơ động × 3 mức gió, [results/ai/v3/so_sanh.md](../results/ai/v3/so_sanh.md), [vết bay](../results/ai/v3/vet_bay.png)): **0/72 HỎNG datasheet** (`gap` 0/24, `hang_so` 10° 0/24, `ai_v3` 0/24).
  - So với `gap` (không bo): `ai_v3` giảm số kịch bản khó từ 24/24 xuống 16/24 (p = 0,0078), giảm mạnh chạm giới hạn cánh lái (1,65 → 0,211 s), lệch đường bo (102 → 11,4 m), lệch độ cao (40,5 → 7,85 m) và lệch ngoài góc (102 → 0 m) ở cả 24/24 cặp (p < 10⁻⁴).
  - So với `hang_so` (`φ_eq = 10°` chỉnh trên tập huấn luyện): số kịch bản khó bằng nhau (16/24 vs 16/24); khi không gió ở 3 chế độ nhẹ hơn, `ai_v3` tự chọn cung gắt hơn (`14°–18°`), giảm cắt góc trung bình từ **102,2 → 75,3 m** (trên cả 24 kịch bản: 104 → 94,8 m, 6/24 tốt hơn, p = 0,19 chưa đạt ngưỡng ý nghĩa ở cỡ mẫu 24).
  - **Phát hiện quan trọng về nguồn:** ở chế độ leo 50 m + tăng tốc 2 m/s, **ga bị nguồn cắt 15,2–15,5 s ở cả 3 cách** (`gap`, `hang_so`, `ai_v3`). Chỉ thay đổi bán kính cung bo ngang `φ_eq` **không giải quyết được thiếu công suất nguồn dọc** — cần phối hợp đồng thời giới hạn tốc độ leo theo nguồn hoặc EMS ắc quy bù FC (xem [Y_TUONG.md](Y_TUONG.md)).

## 8. Giới hạn và việc tiếp

- Dữ liệu Vòng 3 hiện có 240 mẫu (cỡ thăm dò ban đầu để kiểm chứng khung đa cơ động); muốn phân giải ranh giới 8 chiều sắc hơn cần mở rộng lên 1000–2000 mẫu và tích hợp thêm biến điều khiển dọc (giới hạn tốc độ leo / gia tốc) thay vì chỉ chọn `φ_eq`.
- Mô hình cần biết σ của gió. Khi bay thật phải ước lượng σ trên máy bay; chưa làm.
- Nhãn phụ thuộc bộ mốc: thay bộ điều khiển thì phải sinh lại dữ liệu và huấn luyện lại.
- Phân loại không cho bảo đảm an toàn (xem Lim et al. ở trên). Nếu cần bảo đảm, chuyển sang hồi quy "khoảng cách tới giới hạn" hoặc thêm bước kiểm tra bằng mô phỏng nhanh trước khi chọn.
- Dữ liệu vòng 1 & 2 sinh mất khoảng 25 phút nên không chạy ở mỗi lần đẩy. Actions chạy lại huấn luyện cả hai vòng và so sánh (`scripts/ai_chay.py`, khoảng 4 phút trên 2 nhân); Vòng 3 chạy riêng qua `scripts/ai_v3_chay.py`.
