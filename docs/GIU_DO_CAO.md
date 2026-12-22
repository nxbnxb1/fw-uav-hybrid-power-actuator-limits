# Vòng giữ độ cao và tốc độ dùng chung: khảo sát và so sánh

Ngày 22/12/2026. Vòng này dùng chung cho các phương pháp so sánh B1–B3 và cho thuật toán của nhóm. Code: [sim/giu_do_cao.py](../sim/giu_do_cao.py), [scripts/so_sanh_giu_do_cao.py](../scripts/so_sanh_giu_do_cao.py).

## 1. Vì sao bản BM hiện tại tụt độ cao

Khi vừa nghiêng 45° vừa leo 4,5 m/s, máy bay tụt khoảng 56 m dù đã bỏ hết giới hạn linh kiện ([doi_chung_gioi_han.md](../results/doi_chung_gioi_han.md)).

- **Nguyên nhân chính, đã kiểm bằng mô phỏng: không bù khi rẽ.** Rẽ đều thì mũi phải quay lên với tốc độ q_r = (g/V)·sinφ·tanφ·cosθ (khoảng 16°/s ở 45°) và cần thêm lực nâng. Bộ lái BM coi q_r là dao động nên đẩy mũi xuống. Thêm riêng phần bù này thì thất bại giảm từ 7/24 xuống 0/24.
- **Vòng góc chúc ngóc không có tích phân,** nên góc thật thấp hơn lệnh. [166] gặp cùng hiện tượng khi leo: lệnh 30°, thật khoảng 12° (tr. 14). Nhưng thêm tích phân theo cách chỉnh của nhóm lại gây dao động (24/24 thất bại ở vòng thử đầu, trên mô hình lực cản cũ); chưa thử cách chỉnh khác.

## 2. Tài liệu

| Bài | Phương pháp | Bù khi rẽ | Góc tấn, ga bão hòa | Bằng chứng |
|---|---|---|---|---|
| [166] J. Intell. Robot. Syst. 2023 | PI nhiều vùng, TECS, TECSMOD (góc chúc ngóc chỉ giữ tốc độ) | không | TECSMOD luôn ưu tiên tốc độ | bay thật 10,65 kg; tắt động cơ thì PI và TECS thất tốc, TECSMOD không, nhưng TECSMOD giữ độ cao kém nhất |
| [104], [105] PX4, ArduPilot | TECS | **có**: q_r vào cánh lái, lực cản tăng thêm vào ga | chống bão hòa tích phân; không thấy chặn góc tấn trực tiếp | mã đang bay thật, không có số so sánh |
| [170] Aerosp. Sci. Technol. 2016 | nối tầng, thay vòng góc chúc ngóc bằng nghịch đảo động học có lọc | không | chống bão hòa cánh lái | bay thật 4,48 kg: sai số độ cao 10,90 → 3,60 m² và 7,09 → 2,47 m² (k = 30); k = 12 thì kém PI |
| [168] Automatica 2019 | phi tuyến thống nhất | có sẵn | có công thức chặn α_max (Eq. 43) | phần cứng trong vòng; không báo kết quả chặn α |
| [169] bản thảo 2025 | nối tầng bám hệ số tải | có sẵn (chia cos φ) | chặn hệ số tải | mô phỏng 6 bậc tự do |
| [171] ICAS 2020 | LQR quy đổi ra PID | không | không | mô phỏng dọc, 60 kg: **bằng chứng yếu** |
| [167] đồ án DLR | INDI so với TECS | không | không thử ga bão hòa | mô hình tuyến tính, không bình duyệt |

## 3. So sánh trên mô hình của nhóm

Bộ A, 24 lần bay mỗi ô (hai mức khó, không gió và 3 chuỗi gió). Số là **số lần thất bại**. Số liệu đầy đủ: [results/giu_do_cao/](../results/giu_do_cao/).

| Phương án | Bỏ hết giới hạn, 16,65 kg | Bỏ hết giới hạn, 13,65 kg | Đủ giới hạn, 16,65 kg | Như cột trước, trễ servo 0,07 s | Đủ giới hạn, 13,65 kg |
|---|---|---|---|---|---|
| BM hiện tại | 7 | 4 | 9 | 9 | 4 |
| **BM + bù khi rẽ** | **0** | **0** | 5 | 5 | 0 |
| TECS, hệ số gốc PX4 | 8 | 0 | 8 | 8 | 1 |
| TECS, chỉnh | 3 | 3 | 4 | 5 | 0 |
| TECS, chỉnh, không tích phân góc chúc ngóc | 2 | 0 | 5 | 5 | 0 |
| **LQI** | **0** | **0** | **0** | **0** | **0** |

Yêu cầu đặt trước là 0 lần thất bại khi bỏ hết giới hạn linh kiện. Chỉ **BM + bù khi rẽ** và **LQI** đạt ở cả hai khối lượng. Ở 16,65 kg đủ giới hạn, LQI lệch độ cao lớn nhất 13,2 m, BM + bù khi rẽ 33,8 m; tốc độ cánh lái độ cao trung bình 5 so với 21 °/s.

**Bằng chứng cho luận điểm của đề tài (mới ở mức sơ bộ):** với BM + bù khi rẽ ở 16,65 kg, 5/24 lần thất bại biến mất khi bỏ hết giới hạn linh kiện. Chưa tách được do giới hạn nào.

## 4. Quyết định (trưởng nhóm duyệt ngày 22/12/2026)

- **Vòng chính: LQI.** Mạnh nhất, nên không bị chê là so với đối thủ yếu; thất bại còn lại ở điều kiện khó hơn sẽ dễ quy cho giới hạn linh kiện hơn.
- **Vòng phụ: BM + bù khi rẽ.** Đơn giản, có gốc sách và mã đang bay; chạy kèm để kết luận không phụ thuộc vào một bộ lái.
- **Không dùng TECS làm vòng chính:** bản cài của nhóm chưa đạt yêu cầu ở 16,65 kg. Không kết luận TECS nói chung là kém; đây là bản rút gọn, hai bộ hệ số.

## 5. Hạn chế

- LQI được thiết kế từ đúng mô hình đang mô phỏng, ở 25 m/s; trọng số do nhóm đặt. Chưa thử khi hệ số khí động sai lệch, khi bay tốc độ khác, hay khi hạ độ cao. **Phải thử trước khi dùng cho thí nghiệm chính.**
- LQI vẫn để cánh lái độ cao chạm giới hạn tới 7,4 s trong 90 s. Không thất bại ở đây không có nghĩa là không chạm giới hạn.
- Bằng chứng tài liệu cho LQR kênh dọc còn yếu; cần đọc thêm bài có bay thật (số 172 ở [LITERATURE.md](LITERATURE.md) mục 9).
- Mới 3 chuỗi gió, một mức gió.
