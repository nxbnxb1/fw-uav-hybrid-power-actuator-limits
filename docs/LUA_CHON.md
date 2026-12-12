# Các lựa chọn cần nhóm chốt cho mô hình động học

Mỗi phương án đều có nguồn đã đọc toàn văn (danh mục ở [LITERATURE.md](LITERATURE.md) mục 4). Code hiện tại dùng giá trị THIẾT KẾ tạm thời (±25°, 60°/s, trễ bậc nhất 0,05 s) cho đến khi nhóm chốt.

**Lưu ý chung:** không nguồn nào đo servo trên máy bay cỡ 11 kg như Aerosonde. Máy bay gần cỡ nhất là eSPAARO (≈20 kg, sải cánh 3,66 m) trong bài của Simmons và cộng sự (2023). Các nguồn còn lại đo trên UAV 1–5 kg hoặc trên cánh thử trong ống khí động.

## A. Giới hạn góc lệch cánh lái

| Mã | Giá trị | Nguồn | Ghi chú |
|---|---|---|---|
| A1 | ±25° cho cả cánh lái độ cao, cánh liệng, cánh lái hướng | Dorobantu et al. 2013, tr.7 (Ultra Stick 25e, 2 kg); cùng giá trị ±0,436 rad trong mô phỏng UMN (Murch 2011) | ghi rõ bằng chữ trong bài |
| A2 | cánh liệng ±27° | Simmons et al. 2023, Hình 17 (eSPAARO, 20 kg) | đọc từ đồ thị; không có số cho cánh lái độ cao và hướng |
| A3 | cánh liệng ±25°, cánh lái hướng ±30° | Steffensen et al. 2024, Hình 18–19 (Mini Talon, 1–2 kg) | đọc từ đồ thị (đường "50 % giới hạn") |

## B. Động học servo và giới hạn tốc độ lệch

| Mã | Mô hình | Giá trị | Nguồn | Ghi chú |
|---|---|---|---|---|
| B1 | giới hạn tốc độ + trễ thuần | 178 ± 21 độ/s, trễ 0,046 s (đo khi bay); trên mặt đất 235 độ/s, 0,068 s | Simmons et al. 2023, Bảng 4 | máy bay gần cỡ nhất (20 kg); tác giả coi đây là mô hình nên dùng; chỉ đo cánh liệng; khi bay chậm hơn trên mặt đất do tải khí động |
| B2 | bậc hai + trễ | ω = 50,27 rad/s, ζ = 0,80, trễ 0,05 s | Dorobantu et al. 2013, tr.18, Bảng 4 | UAV 2 kg; khớp trên dữ liệu bay; tác giả nói độ trễ đã "hấp thụ" ảnh hưởng của giới hạn tốc độ, nên không cộng thêm giới hạn tốc độ riêng |
| B3 | bậc hai + trễ, theo từng loại servo | MS320: ω0 46,4 rad/s, ζ 0,77, trễ 0,032 s; M5252H: ω0 88,1 rad/s, ζ 0,75, trễ 0,028 s (đo khi bay) | Steffensen et al. 2024, Bảng 3 | UAV 1–2 kg; không đo giới hạn tốc độ, chỉ có số không tải của nhà sản xuất (750 / 1200 độ/s) |
| B4 | phi tuyến đầy đủ: trễ chết → bậc nhất → giới hạn gia tốc → giới hạn tốc độ → khe hở → giới hạn góc | trễ 4,3 ms, cắt 25 Hz, gia tốc 79 540 độ/s², tốc độ 1129 độ/s (339 độ/s với bước nhỏ 7°), khe hở 1° | Tang et al. 2021, Hình 7, Bảng 1 | cánh thử trong ống khí động, tải gần như không đáng kể; giới hạn gia tốc phụ thuộc quán tính của cánh nhỏ đó |
| B1 + B3 | tổ hợp: phần tuyến tính của B3 + giới hạn tốc độ và trễ của B1 | — | Simmons 2023 + Steffensen 2024 | ghép hai nguồn, phải ghi rõ trong bài là lựa chọn của nhóm |

Thêm (chỉ định tính): Widodo et al. 2024 (mô phỏng) cho thấy mô men bản lề tăng theo V² làm servo chậm hơn; không có số dùng được cho 11 kg.

## C. Ga (throttle)

| Mã | Giá trị | Nguồn |
|---|---|---|
| C1 | chỉ giới hạn 0 ≤ δ_t ≤ 1 | BM tr.55 |
| C2 | 0 ≤ δ_t ≤ 1 và giới hạn tốc độ thay đổi ga 0,3 /s | BM tr.55 + tham số PX4 `FW_THR_SLEW_MAX = 0.3` dùng khi bay thử hệ lai trong luận án Gong (bài 43, Phụ lục K, tr.257) |

## D. Giới hạn tốc độ tăng dòng pin nhiên liệu

| Mã | Giá trị (mỗi stack FLY-150, 10 A định mức) | Nguồn |
|---|---|---|
| D1 | 0,1 × dòng định mức mỗi giây = 1 A/s | quy đổi từ 4 A/s cho stack ≈0,5 kW, 12,5 V mà bài 44 trích dẫn |
| D2 | 0,2 × dòng định mức mỗi giây = 2 A/s | quy đổi từ ±40 A/s cho hệ 8 kW, 0–200 A của bài 37 (UAV cánh bằng) |

Bài 43 (stack FLY-150 thật) không đo giới hạn A/s; cả hai phương án đều là quy đổi.

## E. Cấu hình hệ nguồn

| Mã | Cấu hình | Nguồn | Hệ quả |
|---|---|---|---|
| E1 | chủ động hoàn toàn (mỗi nguồn một DC/DC) | bài 11, 13, 44 | điều khiển được việc chia công suất giữa các nguồn |
| E2 | thụ động (nối thẳng bus, diode cho FC) | bài 1, 43, 45 (phần cứng đã bay thật) | công suất tự chia theo điện áp, không có biến điều khiển chia công suất |
| E3 | bán chủ động (chỉ một nguồn có DC/DC) | bài 11 | trung gian |

## F. Giới hạn bao bay (ràng buộc trạng thái)

| Mã | Giá trị | Nguồn |
|---|---|---|
| F1 | góc tấn α −5…16°, góc nghiêng ±45°, góc chúc ngóc ±20° | bài 37 (UAV cánh bằng, Bảng 3) |
| F2 | không ràng buộc riêng, chỉ dừng khi \|θ\| > 80° (giới hạn của mô hình góc Euler) | BM |

## G. Gió

| Mã | Giá trị | Nguồn |
|---|---|---|
| G1 | Dryden, độ cao thấp, nhẹ: σ_u = σ_v = 1,06 m/s, σ_w = 0,7 m/s, L_u = L_v = 200 m, L_w = 50 m | BM Bảng 4.1 |
| G2 | Dryden, độ cao thấp, vừa: σ_u = σ_v = 2,12 m/s, σ_w = 1,4 m/s | BM Bảng 4.1 |
| G1 + G2 | dùng cả hai làm hai kịch bản | BM Bảng 4.1 |

## H. Biểu diễn góc

| Mã | Cách | Nguồn |
|---|---|---|
| H1 | góc Euler (như hiện tại), dừng nếu \|θ\| > 80° | BM Eq. 3.13–3.16 |
| H2 | quaternion | BM khuyên dùng khi mô phỏng (tr.32, 39); phương trình ở BM Phụ lục B (chưa đọc, sẽ đọc nếu chọn) |
