# Mục đích nghiên cứu

Trang này ghi điều nhóm muốn chứng minh và cách chứng minh. Mục nào ghi **"đang nghiên cứu"** là chưa chốt; nhóm chỉ chốt sau khi đọc tài liệu và có phương án kèm nguồn.

Cập nhật 01/01/2027 theo các quyết định đã duyệt ngày 22/12/2026 ([KE_HOACH.md](KE_HOACH.md)) và kết quả tới nay. Mục tiêu, câu hỏi và giả thuyết giữ nguyên.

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

Nhóm đã so 33 bài đọc toàn văn ở phụ lục của [BANG_LIEN_QUAN.md](BANG_LIEN_QUAN.md); bảng chính ở trang đó so 15 bài gần ý tưởng nhất:
- Các bài về UAV nguồn lai chủ yếu lo chia công suất; giới hạn cánh lái và ga chỉ được xét một phần hoặc không xét.
- Các bài về bám đường không xét giới hạn nguồn điện.
- Chưa bài nào trong số này gộp giới hạn cánh lái, ga và nguồn trong gió rối, chỉ rõ giới hạn nào gây hỏng, đoán trước, rồi đổi quỹ đạo để tránh.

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

### Kết quả tới nay

| Câu hỏi | Đã thấy gì | Còn thiếu |
|---|---|---|
| Q1, H1 | Giới hạn linh kiện làm phương pháp thông thường không giữ được độ cao khi quỹ đạo đòi gần hoặc quá khả năng máy bay (do trần ga), hoặc khi ắc quy đã vơi (do nguồn). Bỏ đúng giới hạn đó thì phần lớn chuyến hết hỏng. Cánh lái chỉ góp phần. Chi tiết: [BANG_CHUNG.md](BANG_CHUNG.md), [SO_SANH.md](SO_SANH.md) | Trên bộ A chưa tách riêng giới hạn góc, tốc độ và trễ của cánh lái, nên vế hai của H1 chưa trả lời được |
| Q2, H2 | Chưa có kết quả trên bộ A cho bộ dự đoán của kế hoạch; có thử nghiệm ban đầu ở [báo cáo 26/12](bao_cao/2026-12-26.md) | Bước 4–6 của [KE_HOACH.md](KE_HOACH.md) |
| Q3, H3 | Chưa có | Ablation ở bước 6 |
| Q4 | Mới kiểm phần phương pháp thông thường: LQI khi mô hình sai lệch, máy bay 13,65 kg, tốc độ khác | Kiểm cho bộ dự đoán của nhóm |

## 5. Phạm vi

| Mục | Chọn | Ghi chú |
|---|---|---|
| Máy bay | Aerosonde, **16,65 kg** làm chính (khung 11 kg); **13,65 kg** chạy kèm để kiểm độ bền. Mô hình 6 bậc tự do theo Beard & McLain [173] | [MODEL.md](MODEL.md), [LINH_KIEN.md](LINH_KIEN.md). Khối lượng khung 8 hay 11 kg là giả định của nhóm |
| Nguồn | **Bộ A:** pin nhiên liệu IE-SOAR 800 W + ắc quy A123 + siêu tụ, nối chủ động. **Bộ B:** Aerostak 500 W, 16,67 kg, cho thí nghiệm nguồn yếu | [config/bo_linh_kien.toml](../config/bo_linh_kien.toml) |
| Cơ cấu chấp hành | Góc ±27,5°; tốc độ 178 °/s, siêu tham số [75; 235]; trễ 0,046 s, siêu tham số [0,03; 0,07]; ga 0,3/s, siêu tham số [0,3; 0,5] | [LINH_KIEN.md](LINH_KIEN.md) |
| Tốc độ bay | 25 m/s ở thí nghiệm bằng chứng; 24 m/s ở phần so sánh năm phương pháp | [TOC_DO.md](TOC_DO.md) |
| Giữ độ cao và tốc độ | LQI làm chính; bộ lái Beard & McLain có bù khi rẽ làm phụ | [GIU_DO_CAO.md](GIU_DO_CAO.md) |
| Phương pháp | Chỉ mô phỏng | Không bay thật trong phạm vi này |
| Gió | Gió trung bình 0, 4, 7, 10 m/s kèm gió rối Dryden: nhẹ trên đường bay thực tế P1–P4, vừa trên đường rẽ gắt P5 | [sim/gio.py](../sim/gio.py), [KE_HOACH.md](KE_HOACH.md) mục 3; gió đo thật ở [GIO_DO.md](GIO_DO.md) |

Cấu hình cũ (21,80 kg, Horizon H-500, [config/hybrid.toml](../config/hybrid.toml)) là của các thí nghiệm trước ngày 22/12/2026, không dùng cho kết luận mới.

## 6. Cách chứng minh

**Phần A: chạm giới hạn gây hại (trả lời Q1).** Chi tiết ở [THI_NGHIEM.md](THI_NGHIEM.md).

| Thí nghiệm | Nội dung | Trạng thái |
|---|---|---|
| Trần ga và nguồn | Bay nhiệm vụ 90 s và 600 s, rồi bỏ từng giới hạn và bay lại | **Đã xong** trên bộ A và B ([BANG_CHUNG.md](BANG_CHUNG.md)): chuyến ngắn 21/100 hỏng, 18 chuyến hết hỏng khi chỉ bỏ trần ga; chuyến dài 17/32 hỏng, cả 17 hết hỏng khi chỉ bỏ giới hạn nguồn |
| Năm phương pháp bám đường | B1–B4b trên đường P1–P5, có đối chứng | **Đã xong** ([SO_SANH.md](SO_SANH.md)): đường bay thực tế 0/240 hỏng; leo quá dốc 295/1200, chủ yếu do trần ga; rẽ quá gắt 387/1600, phần lớn không do linh kiện; nguồn yếu 6/60, do nguồn |
| T1 | Cùng bộ điều khiển, thêm dần từng giới hạn | Thử trên cấu hình cũ ([results/T1.md](../results/T1.md)) |
| T2 | Quét mức hung hăng của lệnh, vẽ đường liều–đáp ứng | Bản nháp trên cấu hình cũ, 1 chuỗi gió ([results/T2.md](../results/T2.md)) |
| T3 | Hàm mô tả của vòng chúc ngóc có giới hạn tốc độ và trễ, so với mô phỏng | Bản nháp trên cấu hình cũ ([results/T3.md](../results/T3.md)) |
| T4 | Monte Carlo trên các siêu tham số và gió | Khung trên cấu hình cũ, mới chạy thử 16 mẫu, chưa phải kết quả ([results/T4.md](../results/T4.md)) |

Chỉ nói "giới hạn X gây hỏng" khi bay lại đúng chuyến đó, bỏ X thì hết hỏng. "Hỏng" là không giữ được quỹ đạo trong ngưỡng đã đặt, không có nghĩa là rơi.

Mọi thí nghiệm ở Phần A báo cáo cả tỉ lệ lần bay thất bại, không chỉ báo cáo các lần bay trọn vẹn.

**Phần B: bộ điều khiển của nhóm (trả lời Q2–Q4).**
- So với năm phương pháp đã công bố (B1, B2, B3, B4a, B4b), quy tắc rẽ sớm cố định, quy tắc tăng tốc của [158], và bản chỉ dùng vật lý không có AI ([KE_HOACH.md](KE_HOACH.md) mục 4); không so với bộ yếu.
- Ablation: tắt lần lượt từng thành phần.
- Chỉ tiêu gồm:
  - tần suất và thời gian ở giới hạn;
  - sai số bám;
  - dự trữ ổn định;
  - độ bền với trễ;
  - vi phạm giới hạn nguồn;
  - H₂ tiêu thụ;
  - thời gian tính.

**Đã chốt (22/12/2026):**
- bộ linh kiện A, khối lượng, bộ giữ độ cao LQI, năm phương pháp so sánh;
- cách đổi quỹ đạo: **một** mô hình AI đoán mức dư tới từng giới hạn theo thời gian; thuật toán của nhóm chọn cách sửa lệch ít nhất trong các cách được đoán là an toàn;
- được lệch, cắt góc hoặc đến trễ, nhưng mức lệch phải do phương pháp tính ra.

**Đang nghiên cứu:** đầu vào của bộ dự đoán, danh sách thành phần ablation, mốc đơn giản cho giới hạn nguồn. Bước 4–6 chưa bắt đầu; phần nghiên cứu cách đoán trước và đổi quỹ đạo ở [issue 22](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/issues/22).

## 7. Đóng góp dự kiến

1. **Mô hình mô phỏng** gộp bay 6 bậc tự do, giới hạn cánh lái (góc, tốc độ, trễ), ga và nguồn lai ba thành phần; mỗi tham số ghi nguồn hoặc ghi rõ là giả định. Đã có trong repo.
2. **Bằng chứng có đối chứng** trên UAV nhỏ nguồn lai: giới hạn nào gây hỏng, trong điều kiện nào. Đã có kết quả mô phỏng; trong 33 bài đã so, chưa bài nào làm đủ đối chứng này.
3. **Bộ đoán trước và đổi quỹ đạo** cho UAV cánh bằng nguồn lai còn lành lặn, trong gió rối: đoán giới hạn cánh lái, ga hay nguồn sẽ chạm và lúc nào, rồi sửa đường người đặt sao cho lệch ít nhất; kèm ablation. **Chưa có kết quả, mới là dự kiến.**

Không viết "đầu tiên đoán trước rồi đổi quỹ đạo cho UAV cánh bằng": [185] đã làm cho máy bay bị hỏng bộ phận. Cũng không viết "đầu tiên dùng AI đoán quỹ đạo bay không nổi rồi sửa": [154], [183], [190] đã làm trên quadrotor; [195], [196] đã dùng mô hình học đoán quỹ đạo có an toàn trong gió không rồi đổi, [196] còn trả về đường cũ, nhưng lý do là vật cản. Các ý riêng lẻ khác đã có người làm được liệt kê ở [BANG_LIEN_QUAN.md](BANG_LIEN_QUAN.md).
