# Mục đích nghiên cứu

Trang này ghi điều nhóm muốn chứng minh và cách chứng minh. Mục nào ghi **"đang nghiên cứu"** là chưa chốt; nhóm chỉ chốt sau khi đọc tài liệu và có phương án kèm nguồn.

## 1. Vấn đề

UAV cánh bằng nhỏ có giới hạn ở các cơ cấu chấp hành, kể cả giới hạn do nguồn điện gây ra:

| Nhóm giới hạn | Gồm |
|---|---|
| Cánh lái | góc lệch tối đa, tốc độ lệch tối đa, trễ servo |
| Ga | tốc độ thay đổi ga |
| Nguồn lai | Pin nhiên liệu: giới hạn công suất, dòng và tốc độ tăng dòng (vượt thì thiếu oxy). Ắc quy: dòng xả, SOC. Siêu tụ: điện áp |

Bộ lái thông dụng là các vòng PID nối tầng. Bộ này phản hồi theo sai số và không biết trước các giới hạn. Khi lệnh vượt giới hạn, tín hiệu thật khác tín hiệu bộ điều khiển "nghĩ" là đã xuất. Hậu quả có thể là:
- chất lượng bám kém;
- dao động, mất ổn định;
- mất độ cao, ra ngoài bao bay;
- vi phạm giới hạn nguồn.

Tài liệu và các vụ thực tế xem [LUAN_DIEM.md](LUAN_DIEM.md) và [SU_CO.md](SU_CO.md).

Các nghiên cứu về UAV dùng pin nhiên liệu lai coi công suất bộ lái yêu cầu là đầu vào cố định. Các nghiên cứu này dùng mô hình chất điểm và không có giới hạn cánh lái. Chưa công trình nào nhóm đã đọc gộp đủ mô hình bay 6 bậc tự do, giới hạn cánh lái, ba nguồn FC/ắc quy/SC và điều khiển tối ưu chung (xem [LITERATURE.md](LITERATURE.md) mục 7).

## 2. Mục đích

Xây dựng bộ điều khiển **lập kế hoạch và dự đoán** cho UAV cánh bằng dùng nguồn lai pin nhiên liệu + ắc quy + siêu tụ. Bộ này phải:
1. **Không chạm giới hạn cơ cấu chấp hành**, hoặc giảm tối thiểu khả năng chạm. Giới hạn ở đây gồm cả cánh lái, ga và nguồn.
2. **Vẫn đạt hiệu suất bay**, so với bộ điều khiển thông thường: bám độ cao, tốc độ và hướng; hoàn thành nhiệm vụ; tiêu thụ H₂.

Ý chính: biết trước giới hạn thì lập lệnh và quỹ đạo nằm trong khả năng thật của máy bay và nguồn. Cách này thay cho việc xuất lệnh rồi mới xử lý khi đã bão hòa.

### Hướng làm (trưởng nhóm làm rõ 22/12/2026)

1. **Chọn bộ linh kiện hợp lí.** Dùng bộ phổ biến, đã có người ghép và bay thật; hoặc nhóm tự ghép nhưng các linh kiện phải tương thích và vừa với máy bay. Không cố ý chọn bộ quá yếu để dễ thấy giới hạn.
2. **Bay bằng phương pháp thông thường.** Giới hạn linh kiện tác động ngay trong mô phỏng: cánh lái kẹt ở góc tối đa, ga đổi chậm, nguồn cắt bớt công suất. Xem khi bị giới hạn thì máy bay ra sao, có bay ổn không.
3. **Đề xuất thuật toán đoán trước.** Bộ dự đoán dùng trạng thái máy bay và ngoại cảnh để biết sắp gặp giới hạn, rồi lập quỹ đạo khác trước khi chạm.

**Giới hạn linh kiện không phải bộ lọc kết quả.** Lần bay chạm giới hạn, mất kiểm soát hoặc vượt mức hỏng là kết quả cần báo cáo và được tính vào tỉ lệ thất bại, không bị loại khỏi thống kê.

Đầu vào dự kiến của bộ dự đoán (danh sách cụ thể đang nghiên cứu, chọn bằng ablation):

| Nhóm | Ví dụ |
|---|---|
| Trạng thái bay | tốc độ, độ cao, góc nghiêng, góc chúc, góc tấn, tốc độ góc |
| Cơ cấu chấp hành | góc cánh lái, ga, phần còn lại tới giới hạn |
| Nguồn | công suất và dòng pin nhiên liệu, SOC ắc quy, điện áp siêu tụ, nhiệt độ |
| Ngoại cảnh | gió ước lượng (trung bình và mức rối), nhiệt độ, mật độ không khí |
| Quỹ đạo sắp bay | góc rẽ, độ cao và tốc độ sắp tới |

### Quỹ đạo, huấn luyện và thử (trưởng nhóm chốt 22/12/2026)

- **Quỹ đạo ban đầu do người đặt**, là đường bay có tọa độ, độ cao và tốc độ.
- **Khi bay, đến đoạn khó thì thuật toán tự điều chỉnh quỹ đạo đó**, qua đoạn khó thì quay về quỹ đạo ban đầu. Đoạn không khó thì giữ nguyên.
- **Huấn luyện AI** trên các đoạn ngắn vài chục giây quanh tình huống khó.
- **Thử** trên các chuyến bay dài, nhiều bối cảnh giống thực tế, để đánh giá khách quan. Quỹ đạo và chuỗi gió dùng để thử không được xuất hiện khi huấn luyện.

## 3. Câu hỏi nghiên cứu

- **Q1.** Khi bộ điều khiển thông thường (có chống bão hòa) xuất lệnh chạm giới hạn cơ cấu chấp hành thì hại tới đâu? Hại trong điều kiện nào: mức hung hăng của lệnh, gió, tốc độ bay, trễ, tốc độ lệch servo?
- **Q2.** Bộ lập kế hoạch và dự đoán của nhóm giảm được tần suất và thời gian chạm giới hạn bao nhiêu? Hiệu suất bay mất bao nhiêu, nếu có?
- **Q3.** Thành phần nào của bộ điều khiển tạo ra lợi ích đó? Câu này trả lời bằng ablation.
- **Q4.** Kết quả có bền khi các siêu tham số không chắc chắn thay đổi trong khoảng của chúng không? Các siêu tham số gồm trễ servo, tốc độ lệch, tốc độ tăng dòng pin nhiên liệu và gió.

## 4. Giả thuyết

- **H1.** Hại khi chạm giới hạn tăng theo mức hung hăng của lệnh và mức gió. Giới hạn tốc độ lệch cộng trễ gây hại nhiều hơn giới hạn góc đơn thuần. Cơ sở: L3, L4 trong [LUAN_DIEM.md](LUAN_DIEM.md).
- **H2.** Bộ dự đoán giảm rõ thời gian ở giới hạn, mà sai số bám không tệ hơn bộ mốc một cách đáng kể. Cơ sở: L6.
- **H3.** Thiếu dự đoán gió và tải nguồn, hoặc thiếu ràng buộc tốc độ lệch và trễ, thì phần lớn lợi ích mất đi.

Đây là giả thuyết cần kiểm, chưa phải kết quả.

## 5. Phạm vi

| Mục | Chọn | Ghi chú |
|---|---|---|
| Máy bay | Aerosonde, 21,80 kg (bảo thủ theo H-500 V1.3; cận dưới V1.1: 20,72 kg), mô hình 6 bậc tự do theo Beard & McLain | [MODEL.md](MODEL.md), [LUA_CHON.md](LUA_CHON.md) |
| Nguồn | 1 stack Horizon H-500 + ắc quy A123 + siêu tụ, nối chủ động | config/hybrid.toml |
| Cơ cấu chấp hành | Góc ±27,5°; tốc độ 178 °/s, siêu tham số [75, 235]; trễ 0,046 s, siêu tham số [0,03; 0,07]; ga 0,3/s | B1, C2 |
| Phương pháp | Chỉ mô phỏng | Không bay thật trong phạm vi này |
| Nhiễu | Gió rối Dryden + giật rời rạc 1 − cos; mức gió là siêu tham số | Đã có [sim/gio.py](../sim/gio.py) (Dryden theo MIL-F-8785C, giật 1 − cos; kết quả [results/gio.md](../results/gio.md)); chưa chốt mức |

## 6. Cách chứng minh

**Phần A: chạm giới hạn gây hại (trả lời Q1).** Chi tiết ở [THI_NGHIEM.md](THI_NGHIEM.md).

| Thí nghiệm | Nội dung | Trạng thái |
|---|---|---|
| T1 | Cùng bộ điều khiển, thêm dần từng giới hạn | Đã chạy lại với ω_n = 9 rad/s, lệnh bậc và lệnh dốc ([results/T1.md](../results/T1.md)); chạy lại lần nữa khi chốt bộ mốc, EMS mốc và mức gió |
| T2 | Quét mức hung hăng của lệnh, vẽ đường liều–đáp ứng | Có bản nháp, 1 chuỗi gió ([results/T2.md](../results/T2.md)) |
| T3 | Phân tích hàm mô tả của vòng chúc ngóc có giới hạn tốc độ và trễ, so với mô phỏng | Có bản nháp ([results/T3.md](../results/T3.md)) |
| T4 | Monte Carlo trên các siêu tham số và gió | Đã có khung, mới chạy thử 16 mẫu, chưa phải kết quả ([results/T4.md](../results/T4.md)) |

Mọi thí nghiệm ở Phần A báo cáo cả tỉ lệ lần bay thất bại, không chỉ báo cáo các lần bay trọn vẹn.

**Phần B: bộ điều khiển của nhóm (trả lời Q2–Q4).**
- So với bộ mốc **có** chống bão hòa, không so với bộ yếu.
- Ablation: tắt lần lượt từng thành phần.
- Chỉ tiêu gồm:
  - tần suất và thời gian ở giới hạn;
  - sai số bám;
  - dự trữ ổn định;
  - độ bền với trễ;
  - vi phạm giới hạn nguồn;
  - H₂ tiêu thụ;
  - thời gian tính.

**Đang nghiên cứu:** bộ linh kiện. Bộ hiện tại đặt 9,72 kg hệ nguồn lên khung 11 kg nên máy bay quá tải ngay từ thiết kế ([PHUONG_AN_QUA_TAI.md](PHUONG_AN_QUA_TAI.md)); cần đưa phương án bộ hợp lí kèm nguồn.

**Đang chờ nhóm chọn** (đã đọc tài liệu; phương án kèm nguồn ở [PHUONG_AN_DIEU_KHIEN.md](PHUONG_AN_DIEU_KHIEN.md)):
- kiến trúc bộ điều khiển: một tầng NMPC, hai tầng (lập quỹ đạo + bám), hoặc governor;
- cách chỉnh bộ mốc: hệ số cố định hay lập lịch theo tốc độ;
- danh sách thành phần ablation, chỉ tiêu và mức gió chuẩn.

## 7. Đóng góp dự kiến

1. Mô hình mô phỏng gộp bay 6 bậc tự do, giới hạn cánh lái (góc, tốc độ, trễ) và nguồn lai ba thành phần, mỗi tham số ghi nguồn. Mô hình này đã có trong repo.
2. Bằng chứng định lượng trên UAV nhỏ có nguồn lai: chạm giới hạn gây hại trong điều kiện nào và tới mức nào. Tài liệu đã đọc chưa có bằng chứng như vậy (khoảng trống ghi ở [LUAN_DIEM.md](LUAN_DIEM.md)).
3. Bộ điều khiển lập kế hoạch và dự đoán xử lý chung giới hạn cánh lái và giới hạn nguồn, kèm ablation cho thấy thành phần nào mang lại lợi ích.
