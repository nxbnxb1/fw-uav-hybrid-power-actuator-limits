# Mô hình AI dự đoán tình huống khó và rẽ từ trước (Issue #1 mục 6)

Bản nháp ngày 17/12/2026. Ý tưởng của anh nxb: học các tình huống khó để biết trước đoạn quỹ đạo sắp tới máy bay có bay nổi không (chạm giới hạn cơ cấu chấp hành, bám được quỹ đạo không); nếu không thì bẻ lái từ trước, chấp nhận sai số ban đầu để dễ điều khiển rồi quay lại quỹ đạo.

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

## 3. So sánh có / không có AI (ablation)

[scripts/ai_so_sanh.py](../scripts/ai_so_sanh.py), [results/ai/so_sanh.md](../results/ai/so_sanh.md), [vết bay](../results/ai/vet_bay.png).

**Thiết kế:** 54 kịch bản (V 24,5 / 26,5 / 28,5 m/s × Δχ 45 / 75 / 105° × gió không / BM vừa / MIL vừa × 2 seed chưa dùng khi huấn luyện). Mỗi kịch bản chạy ba cách trên cùng chuỗi gió, với điểm góc đặt cùng chỗ để máy bay tới góc cùng lúc:
- **gấp:** không AI, không bo;
- **hằng số:** không AI, φ_eq = 15° cho mọi góc. Đây là luật cố định tốt nhất, chỉnh trên chính tập huấn luyện: φ_eq có tỉ lệ khó thấp nhất. Không φ_eq nào xuống dưới 0,2;
- **AI:** chọn φ_eq cho từng góc.

| Chỉ tiêu (trung bình 54 kịch bản) | gấp | hằng số | AI |
|---|---|---|---|
| Số kịch bản khó | 54 | 26 | 25 |
| Lệch ra ngoài góc lớn nhất (m) | 83,8 | 0 | 0 |
| Lệch độ cao lớn nhất (m) | 26,5 | 5,4 | 6,2 |
| Chạm giới hạn cơ cấu chấp hành (s) | 1,62 | 0,95 | 0,98 |
| Cắt vào trong góc lớn nhất (m) | 82,7 | 57,2 | 70,3 |

- **AI so với không bo:** bỏ được khó ở 29/54 kịch bản, không gây khó mới (p = 4·10⁻⁹). Không còn lệch ra ngoài góc (84 → 0 m). Lệch độ cao, chạm giới hạn cơ cấu chấp hành đều giảm rõ (Wilcoxon, Holm, p < 10⁻⁶). Đây là lợi ích của "bẻ lái từ trước" nói chung, AI hay luật cố định đều có.
- **AI so với luật cố định tốt nhất (ablation chính):**

  | Gió | Cắt góc: cố định → AI | Kịch bản khó: cố định / AI |
  |---|---|---|
  | Không gió | **57 → 32 m (−43 %)** | 0 / 0 |
  | Gió vừa | 57 → 89 m | 26 / 25 |

  Không gió: AI chọn φ_eq 20–25°, cắt góc ít hơn mà vẫn không khó. Gió vừa: AI không tìm được φ_eq nào dưới ngưỡng nên lấy cung rộng nhất, cắt góc nhiều hơn mà số kịch bản khó không giảm. Tính chung: số kịch bản khó không khác rõ (5 bỏ được, 4 mới, p = 1); cắt góc xấu hơn (p = 0,03).
- **Nguyên nhân kết quả xấu ở gió vừa:** nhãn "khó" ở gió vừa chủ yếu do chính nhiễu loạn (lệch > 10 m, độ cao > 10 m ngay cả khi bay thẳng), không do chọn cung. Lựa chọn φ_eq không cứu được, nên mô hình đúng khi báo khó. Nhưng quy tắc "lấy cung rộng nhất khi không đạt ngưỡng" chỉ làm cắt góc thêm.
- **Đề xuất vòng 2 (chưa làm):**
  1. Nhãn tương đối: so với cùng chuỗi gió khi bay thẳng, chỉ tính phần lệch và chạm giới hạn do rẽ gây ra.
  2. Thay ngưỡng cứng bằng chi phí kỳ vọng P(khó)·C + cắt góc, hoặc khi không đạt ngưỡng thì giữ luật cố định.
  3. Thêm tình huống leo, hạ, đổi tốc độ và chuỗi nhiều góc, nơi giới hạn nguồn tham gia nhiều hơn (ở đây ga gần như không bị nguồn cắt).

## 4. Phát hiện phụ: bộ mốc ωn = 9 suy biến quanh 27 m/s

Khi tính lại hệ số bộ mốc BM Ch. 6 với ωn = 9 tại tốc độ trim 27 m/s thì kp_θ ≈ −0,001 và hệ số P vòng độ cao bằng 108,8 (ở 25 m/s là −0,46 và 0,30). Lý do: ωn² ≈ a_θ2 (BM Eq. 6.9), mà a_θ2 tỉ lệ V². Máy bay khi đó tụt độ cao đều khoảng 1,6 m/s dù lệnh θ đã bão hòa 20°. Trên khoảng 27,5 m/s kp_θ đổi dấu. Cùng hiện tượng mà PR #3 (T4) gặp khi đổi quán tính, và mà `scripts/du_tru_on_dinh.py` ghi là ràng buộc "ωn > √a2".

Vì vậy, kịch bản rẽ góc tính hệ số ở 25 m/s cho mọi tốc độ bay, giống nhiệm vụ chuẩn, và chỉ lượng trim lấy ở tốc độ bay thật. Không làm vậy thì AI sẽ học "27 m/s là khó", tức học một lỗi của bộ mốc chứ không phải giới hạn vật lý.

## 5. Nghiên cứu đã làm việc tương tự và điểm mới

Đọc ngày 17/12/2026 qua bản toàn văn công khai (arXiv, NSF PAR, trang của trường), bằng công cụ đọc web. Chưa thêm vào LITERATURE.md vì số thứ tự còn chờ các PR khác. Đề xuất đánh số khi gộp.

| Nguồn | Làm gì | Khác với nhóm |
|---|---|---|
| J. Osborne, R. Rysdyk, "Waypoint guidance for small UAVs in wind", Univ. Washington, bài AIAA (năm không ghi trên trang; tên file 2005) | Khoảng cách rẽ trước d_p lấy từ **bảng tra** dựng bằng mô phỏng rẽ ở góc nghiêng lớn nhất, tra theo Δχ, hướng và tốc độ gió, tốc độ khí. Aerosonde 6 bậc tự do. Kết quả chính không có nhiễu loạn, chỉ so định tính bằng hình | Cùng khung Aerosonde, cùng ý "rẽ trước". Nhóm thay bảng tra bằng **mô hình học dự đoán khả thi**, có nhiễu loạn, nhãn gồm cả **giới hạn cơ cấu chấp hành và nguồn**, so sánh định lượng có kiểm định |
| C. Y. Lim, H. Ossareh, I. Kolmanovsky, "Reference governors based on offline training of regression neural networks" (NSF PAR, năm/nơi đăng không ghi trên trang) | Mạng hồi quy học khoảng cách tới ràng buộc từ dữ liệu mô phỏng offline, dùng trực tuyến để chọn lệnh tham chiếu thỏa ràng buộc. Họ cài lại cách **phân loại** an toàn/không an toàn của Lanchares et al. và thấy cách đó không giữ được ràng buộc ở mọi trường hợp | Cùng tư tưởng "học offline rồi sửa lệnh". Cảnh báo cho nhóm: phân loại không cho bảo đảm, nên nhóm dùng như ngưỡng xác suất và chỉ kiểm định thống kê, không tuyên bố an toàn |
| M. Ayubirad, H. R. Ossareh, "A machine learning-based reference governor for nonlinear systems with application to automotive fuel cells", IEEE 2025, arXiv:2410.03894 | Mạng nơ-ron xấp xỉ bộ điều chỉnh tham chiếu dự đoán cho **pin nhiên liệu** (giới hạn tỉ lệ dư oxy), cộng bước hiệu chỉnh độ nhạy. Riêng mạng nơ-ron vẫn vi phạm ràng buộc | Gần phần nguồn của đề tài. Gợi ý nối tiếp: dùng cùng cách cho giới hạn dòng, tốc độ tăng dòng của FC |
| A. Srikanthan, H. Zhang, S. Folk, V. Kumar, N. Matni, "Quad-LCD: Layered control decomposition enables actuator-feasible quadrotor trajectory planning", arXiv:2505.10228, 2025 | MLP học "mức khó bám" từ 200 000 lần mô phỏng quadrotor, dùng làm phạt khi lập quỹ đạo để tránh bão hòa động cơ. Tỉ lệ rơi 6 % so với 41–54 % ở các cách đối chứng. Không có gió; không báo đường học | Gần nhất về ý tưởng. Khác: quadrotor, không gió, không có giới hạn nguồn; nhóm báo đường học, tiêu chí dừng, tập thử riêng |
| A. Marque, D. Delahaye, P. Maréchal, I. Berry, "The UAV feasibility trajectory prediction using convolution neural networks", 2024 (HAL hal-04844569) | Theo đoạn tóm tắt: CNN phân loại tính khả thi của quỹ đạo UAV từ lưới hiệp phương sai gió | **Chưa đọc được toàn văn** (trang HAL chặn truy cập tự động), chỉ biết qua đoạn tóm tắt |

**Điểm mới khả dĩ (nhỏ), để nhóm xem:** dự đoán bằng học máy khả năng bay qua góc của UAV cánh bằng khi có nhiễu loạn, với nhãn gồm đồng thời giới hạn cơ cấu chấp hành, giới hạn nguồn lai và bám quỹ đạo. Dùng dự đoán đó chọn bán kính cung bo cho từng góc. So với luật cố định tốt nhất chỉnh trên cùng dữ liệu (ablation trung thực), không chỉ so với "không làm gì". Trong các nguồn trên, chưa nguồn nào làm đúng tổ hợp này cho UAV cánh bằng; Osborne & Rysdyk gần nhất nhưng dùng bảng tra và không xét giới hạn.

## 6. Giới hạn và việc tiếp

- Mới chỉ một loại tình huống (một góc, bay bằng, tốc độ không đổi). Chưa có leo/hạ, đổi tốc độ, chuỗi nhiều góc.
- Mô hình cần biết σ của gió. Khi bay thật phải ước lượng σ trên máy bay; chưa làm.
- Nhãn phụ thuộc bộ mốc: thay bộ điều khiển thì phải sinh lại dữ liệu và huấn luyện lại.
- Phân loại không cho bảo đảm an toàn (xem Lim et al. ở trên). Nếu cần bảo đảm, chuyển sang hồi quy "khoảng cách tới giới hạn" hoặc thêm bước kiểm tra bằng mô phỏng nhanh trước khi chọn.
- Dữ liệu sinh mất khoảng 25 phút nên không chạy ở mỗi lần đẩy. Actions chỉ chạy lại huấn luyện và so sánh (`scripts/ai_chay.py`).
