# Phương án bộ điều khiển, bộ mốc và thí nghiệm (để nhóm chọn)

Trang này gom kết quả đọc tài liệu ngày 13/12/2026 (bài 96–118, tóm tắt ở [tom_tat/](tom_tat/README.md)) cho ba quyết định còn mở trong [MUC_DICH.md](MUC_DICH.md). Mỗi phương án ghi nguồn ủng hộ, nguồn phản bác và điều kiện dùng. Nhóm chưa chốt phương án nào. Số [NN] là số bài trong [LITERATURE.md](LITERATURE.md).

## Quyết định 1: bộ mốc (baseline)

### Bằng chứng

- **Thực tiễn bộ lái.** PX4 và ArduPilot đều bật mặc định lập lịch hệ số theo tốc độ ([104], [105]), theo cùng một luật:
  - hệ số P/I/D của vòng tốc độ góc nhân (V_ref/V)²;
  - hệ số FF nhân V_ref/V.

  Lý do PX4 nêu là mô men cánh lái tỉ lệ áp suất động. Đây là lập luận vật lý, không có số đo so sánh có và không lập lịch.
- **Độ cao và tốc độ.** Cả hai bộ lái dùng TECS ([107]), không dùng các vòng tách kênh như BM. Lambregts chỉ ra rằng kiểu tách kênh mất điều khiển tốc độ khi ga chạm biên ([107]). Bộ TECS của PX4 có sẵn:
  - chống bão hòa tích phân;
  - giới hạn tốc độ năng lượng theo khả năng leo/hạ;
  - giới hạn gia tốc đứng.
- **Dự trữ ổn định.** MIL-F-9490D Bảng III ([106]) đòi 6 dB / 45° trong dải tốc độ khai thác, và chỉ 4,5 dB / 30° tại tốc độ giới hạn. Đường được xét gồm cả servo và trễ. Tiêu chuẩn này chính thức chỉ áp dụng cho máy bay có người lái; các bài UAV nhỏ vẫn dùng 6 dB / 45° ([108], [109]).
- **So sánh công bằng.**
  - [111]: phải trang bị bộ đối chứng tương đương (cũng biết giới hạn, cùng vòng trong) và chỉnh để hai bộ bằng nhau ở điều kiện danh định trước, rồi mới so độ bền. Làm vậy thì NMPC gần ngang ở danh định, nhưng kém hẳn khi có trễ 50 ms: rơi 68 % so với 6,7 %.
  - [112]: so ở cùng mức bền vững thì Smith predictor gần như không có lợi.
  - [109] là ví dụ bộ mốc yếu: so với hệ số mặc định chưa chỉnh.

### Kiểm trên mô hình nhóm

Kết quả từ [scripts/du_tru_on_dinh.py](../scripts/du_tru_on_dinh.py), ghi ở [results/du_tru_on_dinh.md](../results/du_tru_on_dinh.md). Vòng góc chúc ngóc, lưới V 22,3–30 m/s.

| Cách chỉnh | ωn lớn nhất đạt 45°/6 dB, trễ 0,03–0,046 s | ωn lớn nhất, trễ 0,03–0,07 s | Dự trữ theo tốc độ (ωn = 9, trễ 0,07 s) |
|---|---|---|---|
| Cố định (BM Ch. 6) | 9,54 | **không có** | 58° ở 22,3 m/s → 24° ở 30 m/s |
| Lập lịch kiểu PX4, nhân (25/V)² | 11,13 | 8,96 | 46–47° ở mọi tốc độ |

Kết luận:
- Lập luận "hệ số cố định thì tần số cắt tăng theo V², nên dự trữ xấu nhất ở tốc độ cao" đúng trên mô hình nhóm.
- Lập lịch kiểu PX4 giữ dự trữ gần như không đổi theo tốc độ.
- Muốn đạt tiêu chí trên **cả** khoảng trễ đến 0,07 s, ωn chỉ được nằm trong (8,33; 8,96]. Cận dưới 8,33 = √a2 để kp đúng dấu. Khi đó hệ số tĩnh K_θDC chỉ còn 0,10–0,16, tức vòng góc chúc ngóc rất "mềm", còn vòng độ cao phải bù bằng tích phân.

### Phương án

| | Bộ mốc | Ưu | Nhược | Nguồn |
|---|---|---|---|---|
| **A** | BM Ch. 6, hệ số cố định, ωn = 9 | đơn giản, nối thẳng với sách | Không đạt tiêu chí khi trễ 0,07 s. Khác thực tiễn bộ lái. Dễ bị chê là bộ mốc yếu | ủng hộ [108], [109]; phản bác [104], [105], [111] |
| **B** | BM Ch. 6 + lập lịch (25/V)² như PX4 | Giống thực tiễn, dự trữ đều theo tốc độ. Cùng tiêu chí dự trữ với bộ của nhóm | Vẫn không bù trễ. Muốn bền trên cả khoảng trễ thì vòng góc chúc ngóc rất mềm | [104], [105], [106]; kiểm ở trên |
| **C** | B + TECS + chống bão hòa có điều kiện + giới hạn lệnh (kiểu PX4 đầy đủ) | Đại diện đúng nhất bộ lái UAV nhỏ đang bay. TECS xử lý đúng tình huống ga bị nguồn cắt khi leo | Tốn công cài. Bộ mốc đã "tôn trọng giới hạn" một phần nên khoảng lợi ích của nhóm hẹp lại, nhưng thuyết phục hơn | [104], [105], [107], [111] |
| D | Smith predictor | — | Rất nhạy sai số trễ, mà khoảng trễ của nhóm lệch ±50 % | không khuyến nghị: [112] |

Câu hỏi đi kèm (bất kể chọn A, B hay C): ωn chỉnh theo **trễ danh định** (0,03–0,046 s, ωn ≤ 11,1 với B) rồi để T4 thử độ bền, hay chỉnh theo **cả khoảng trễ** (ωn ≤ 8,96, vòng mềm)?
- Theo [111], nên chỉnh ở danh định cho cả hai bộ rồi so độ bền trên cả khoảng trễ.
- Bộ của nhóm cũng phải được thử như vậy. [111] cho thấy MPC có thể kém bền hơn với trễ, nên đây là phép thử thật, không có lợi sẵn cho nhóm.

**Đề xuất:** C làm bộ mốc chính, A làm mốc phụ để nối với sách. ωn chỉnh ở trễ danh định và là siêu tham số trong [8,4; 11,1].

## Quyết định 2: kiến trúc bộ điều khiển của nhóm

### Bằng chứng

- **Chưa có so sánh trực tiếp** giữa các kiến trúc trên cùng máy bay.
- **Bay thật ngoài trời mới chỉ có hai tầng.** Ví dụ [97]: giải 16–23 ms trên Jetson, chân trời 5 s, chạy 10 Hz; xem thêm [96]. Hai bài này đều là MPC tầng trên ra lệnh tư thế cho bộ lái, tầng trên không thấy cánh lái.
- **Một tầng** ra thẳng tốc độ lệch cánh lái mới có mô phỏng:
  - [98] giải 10–20 ms trên laptop, có 3 % lần bộ giải thất bại;
  - [65] giải dưới 100 ms trên máy nhúng;
  - [64] chưa chạy được thời gian thực.

  [71] phải lùi về gửi tốc độ góc cho PX4 khi bay, nên mất bảo đảm giới hạn cánh lái.
- **Cách đưa giới hạn tốc độ lệch vào** đã thống nhất: góc lệch là trạng thái, tốc độ lệch là biến quyết định ([98], [100], [65]).
- **Trễ thuần của servo:** chưa nguồn nào đưa vào MPC cho UAV cánh bằng.
- **Biên lùi khỏi giới hạn:** chọn tay, từ 1 % ([102]) đến 30 % ([64]), không bài nào phân tích độ nhạy. [101] tính bằng tập ống (tube) nhưng không báo số.
- **Tầng dưới:** [100] có đối chứng: bỏ bộ bám nhanh ở tầng dưới thì thất bại ngay, có nó thì 10/10 lần thành công.
- **Ghép nguồn:** gần nhất là [103], với công suất từng nguồn là trạng thái và tốc độ tăng công suất là đầu vào có chặn. Nhưng [103] chỉ ở tầng kế hoạch, bước 10 s, không có cánh lái. **Chưa ai ghép nguồn với cánh lái trong cùng bài toán dự đoán.**

### Phương án

| | Kiến trúc | Ưu | Nhược | Nguồn |
|---|---|---|---|---|
| **K1** | Hai tầng: MPC tầng trên ra lệnh tư thế/tốc độ cho vòng BM | Đã bay thật, nhẹ | Không bảo đảm giới hạn cánh lái, chỉ gián tiếp; không đúng luận điểm của nhóm | [96], [97], [99]; phản bác [98], [71] |
| **K2** | Một tầng NMPC 6 bậc tự do: góc lệch là trạng thái, tốc độ lệch là biến quyết định, trễ servo tăng trạng thái | Ràng buộc trực tiếp mọi giới hạn. Trong mô phỏng thì mô hình đã biết | Chưa bay thật. Bộ giải có thể thất bại. Nặng. Ablation khó tách tầng | [98], [64], [65]; phản bác [97], [71] |
| **K3** | Hai tầng: tầng trên tối ưu quỹ đạo trên mô hình có trạng thái cánh lái, trễ và nguồn, với biên lùi; tầng dưới bám nhanh | Quỹ đạo đã khả thi cho cánh lái và nguồn; tầng dưới xử lý sai mô hình. Khớp chữ "lập quỹ đạo và dự đoán". Ablation tách được từng phần | Tầng dưới vẫn có thể đẩy cánh lái quá biên, nên cần biên lùi, chưa có giá trị kiểm chứng | [100], [101], [71] |
| **K4** | Governor gắn vào bộ lái sẵn có | Nhẹ, có lý thuyết bảo đảm (mô hình tuyến tính) | Bảo thủ khi gió lớn. Không tối ưu năng lượng. Chưa có số liệu trên UAV | [102], [73], [75], [83] |
| K5 | Ghép nguồn, đi kèm K2 hoặc K3: công suất từng nguồn là trạng thái, tốc độ tăng là đầu vào có chặn | Đóng góp mới | Không có đối chứng trong tài liệu | [103], [79] |

**Đề xuất:** K3 + K5 làm bộ của nhóm.
- Biên lùi là siêu tham số trong khoảng 0–30 % biên, có quét.
- K4 dùng làm một nhánh so sánh: lọc lệnh, không lập quỹ đạo.
- K2 nếu kịp thì làm "cận trên" trong mô phỏng.

Chưa có nguồn nào làm trễ servo, nên phần này phải tự làm và kiểm chứng.

## Quyết định 3: thí nghiệm, ablation và thống kê

### Bằng chứng

- **Chưa bài UAV cánh bằng nào làm ablation tắt từng thành phần.** Các bài chỉ quét một tham số hoặc chạy Monte Carlo khoảng 100 lần ([98], [114]); không bài nào giải thích vì sao chọn 100.
- **Khuôn tốt nhất là [111] (quadrotor):**
  - lưới 144 quỹ đạo theo mức hung hăng;
  - đánh dấu lệnh nào đòi vượt giới hạn bằng cách chạy bộ đã bỏ ràng buộc;
  - chỉnh hai bộ bằng nhau ở danh định rồi mới so độ bền;
  - bảng tắt thành phần.
- **Chỉ tiêu chạm giới hạn:**
  - r_sat: phần trăm thời gian có ít nhất một kênh vượt biên ([115]);
  - đoạn liên tục dài nhất ở giới hạn;
  - không nguồn nào tách riêng thời gian ở giới hạn **tốc độ** lệch, nên nhóm tự tách;
  - mốc tham chiếu: Saab thấy ở giới hạn tốc độ hơn khoảng 2 % thời gian là chất lượng lái xấu nghiêm trọng ([50]).
- **Gió:** công thức MIL-F-8785C §3.7 ([113]). Ở 50 m:
  - độ dài thang L_u ≈ 202 m, khớp 200 m của BM;
  - cường độ σ cao hơn bảng BM đang dùng (LUA_CHON.md mục G1/G2) khoảng 10–16 %. Chưa rõ vì sao.

  Có thêm giật "1 − cos" dùng làm "liều" nhiễu tăng dần được.
- **Lấy mẫu siêu tham số ([116]):**
  - dãy Sobol' khi có từ 4 biến trở lên;
  - lưới đều khi có 2–3 biến (dễ vẽ bản đồ);
  - LHS chỉ hơn khi ít điểm.
- **Thống kê ([117], [118]):**
  - cùng chuỗi gió cho mọi bộ (Monte Carlo ghép cặp);
  - khoảng tin cậy 95 % bằng bootstrap;
  - báo IQM hoặc phân vị, xác suất cải thiện;
  - số lần chạy chọn theo power analysis;
  - công bố đủ tham số và mã.

### Phương án

| Mục | Lựa chọn | Đề xuất |
|---|---|---|
| T2 liều–đáp ứng | lưới (bậc tốc độ, bậc độ cao, tốc độ rẽ) × mức gió, theo khuôn [111] | làm |
| Ablation | bộ đủ; bỏ dự đoán gió; bỏ ràng buộc tốc độ lệch và trễ; bỏ ràng buộc nguồn; bỏ tầng lập quỹ đạo; biên lùi 0 / 10 / 30 %; bộ mốc A và C; K4 | làm; chỉnh các biến thể bằng nhau ở danh định ([111]) |
| Mức gió | (a) bảng BM; (b) MIL-F-8785C theo độ cao; (c) thêm giật 1 − cos | (b) + (c); bảng BM để đối chiếu; cường độ σ là siêu tham số [giá trị BM; giá trị MIL] |
| Lấy mẫu | lưới đều (trễ × tốc độ lệch) cho hình chính; Sobol' cho Monte Carlo ≥ 4 biến | cả hai |
| Thống kê | trung bình ± SD; hoặc IQM + CI bootstrap + xác suất cải thiện | IQM + CI bootstrap, ghép cặp |
| Số lần chạy | 100 theo thói quen; hoặc theo power analysis | power analysis, khởi đầu 100 |

## Cần tải thêm (số 119–130)

Xem [LITERATURE.md](LITERATURE.md) mục 9. Quan trọng nhất:
- Poksawat 2018: lập lịch có trễ, thử trong hầm gió.
- Coates 2022: phần cứng và độ trễ của nền tảng NTNU.
- MIL-HDBK-1797: bản thay thế MIL-F-8785C.
