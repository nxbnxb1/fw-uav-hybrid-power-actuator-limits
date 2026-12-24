# Vòng giữ độ cao và tốc độ dùng chung: khảo sát và so sánh

Ngày 22/12/2026; **sửa 23/12/2026** vì bản LQI đầu tiên sai khi có gió trung bình (mục 6), mọi số của LQI dưới đây là số của bản đã sửa. Vòng này dùng chung cho các phương pháp so sánh B1–B3 và cho thuật toán của nhóm. Code: [sim/giu_do_cao.py](../sim/giu_do_cao.py), [scripts/so_sanh_giu_do_cao.py](../scripts/so_sanh_giu_do_cao.py).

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

Yêu cầu đặt trước là 0 lần thất bại khi bỏ hết giới hạn linh kiện. Chỉ **BM + bù khi rẽ** và **LQI** đạt ở cả hai khối lượng. Ở 16,65 kg đủ giới hạn, LQI lệch độ cao lớn nhất 17,6 m, BM + bù khi rẽ 33,8 m; tốc độ cánh lái độ cao trung bình 5 so với 21 °/s.

**Bằng chứng cho luận điểm của đề tài (mới ở mức sơ bộ):** với BM + bù khi rẽ ở 16,65 kg, 5/24 lần thất bại biến mất khi bỏ hết giới hạn linh kiện. Chưa tách được do giới hạn nào.

## 4. Quyết định (trưởng nhóm duyệt ngày 22/12/2026)

- **Vòng chính: LQI.** Mạnh nhất, nên không bị chê là so với đối thủ yếu; thất bại còn lại ở điều kiện khó hơn sẽ dễ quy cho giới hạn linh kiện hơn.
- **Vòng phụ: BM + bù khi rẽ.** Đơn giản, có gốc sách và mã đang bay; chạy kèm để kết luận không phụ thuộc vào một bộ lái.
- **Không dùng TECS làm vòng chính:** bản cài của nhóm chưa đạt yêu cầu ở 16,65 kg. Không kết luận TECS nói chung là kém; đây là bản rút gọn, hai bộ hệ số.

## 5. Độ bền và đối chứng từng giới hạn (22/12/2026)

Số liệu: [results/do_ben_giu_do_cao/](../results/do_ben_giu_do_cao/), script [do_ben_giu_do_cao.py](../scripts/do_ben_giu_do_cao.py). Bộ A, 16,65 kg. Số trong bảng là số lần thất bại.

| Phép thử | LQI, bỏ hết giới hạn | LQI, đủ giới hạn | BM + bù rẽ, bỏ hết giới hạn | BM + bù rẽ, đủ giới hạn |
|---|---|---|---|---|
| Mô hình sai lệch ngẫu nhiên, 16 mẫu × 6 bài | **0/96** | 7/96 | 11/96 | 25/96 |
| Đổi tốc độ sang 22 m/s | **0/20** | 1/20 | 12/20 | 16/20 |
| Đổi tốc độ sang 28 m/s | **0/20** | 0/20 | 0/20 | 0/20 |
| Đổi tốc độ sang 30 m/s | **0/20** | 0/20 | 0/20 | 0/20 |
| Hai bài khó nhất, 10 chuỗi gió và không gió | **0/22** | 7/22 | 4/22 | 16/22 |
| Gió đều 0, 5, 10 m/s, rẽ chữ S và rẽ kèm leo (mục 6) | **0/36** | 0/36 | 0/36 | 0/36 |

- **LQI giữ được yêu cầu trong mọi phép thử:** bỏ hết giới hạn thì 0 lần thất bại. Vì vậy mọi lần thất bại của LQI ở đây đều cần có giới hạn linh kiện mới xảy ra.
- **LQI lập lịch theo tốc độ** cho cùng số lần thất bại với LQI cố định, nên dùng bản cố định cho đơn giản.
- **BM + bù khi rẽ không đạt yêu cầu ngoài điều kiện danh định.** Kết quả 0/24 ở mục 3 chỉ đúng với 25 m/s, đúng mô hình và 3 chuỗi gió. Vẫn chạy kèm làm vòng phụ, nhưng chỉ được tính những lần thất bại biến mất khi bỏ giới hạn.

**Giới hạn nào gây thất bại (LQI, hai bài khó nhất).** 7 chuyến thất bại khi đủ giới hạn, ghép cặp cùng chuỗi gió:

| Bỏ | Số chuyến hết thất bại |
|---|---|
| trần ga và nguồn | 6/7 |
| giới hạn góc và tốc độ cánh lái | 1/7 |
| giới hạn tốc độ ga | 0/7 |
| tất cả | 7/7 |

Trần ga là nguyên nhân chính (đã tách khỏi nguồn ở [BANG_CHUNG.md](BANG_CHUNG.md)). Chuyến còn lại, vừa nghiêng 45° vừa leo, chỉ hết thất bại khi bỏ giới hạn cánh lái. Khi bỏ giới hạn cánh lái mà vẫn còn trần ga, góc tấn có lần lên 34°: LQI không có phần chặn góc tấn.

## 6. Lỗi đã sửa: LQI bị gió trung bình đánh lừa (23/12/2026)

**Lỗi.** Trạng thái u, w của mô hình tuyến tính là vận tốc theo **không khí**, nhưng bản LQI đầu tiên đưa vào u, w theo **mặt đất**. Khi có gió trung bình và máy bay đổi hướng, hai thứ lệch nhau cỡ tốc độ gió, nên LQI coi gió là sai số tốc độ và đẩy sai cánh lái độ cao, ga. Các phép thử ban đầu của nhóm không có gió trung bình nên không lộ. Lỗi chỉ lộ khi soát PR #23, nơi lần đầu có gió trung bình 4–10 m/s.

**Cỡ ảnh hưởng.** Đường P5 đặt hệ số bán kính 2 (hàm dựng đường tự thu nhỏ 4 trong 6 cung; hai góc 120° thật ra rộng 119 và 126 m, gấp 1,4–1,6 lần bản gốc), gió 10 m/s, 3 chuỗi gió, **đã bỏ hết giới hạn linh kiện** ([results/soat_pr23/](../results/soat_pr23/)):

| Luật ngang | Lệch độ cao lớn nhất, bản cũ (m) | Bản đã sửa (m) |
|---|---|---|
| B1 | 221 | 8 |
| B3 | 203 | 8 |
| B2 | 217 | 8 |
| B4a | 48 | 12 |

**Cách sửa.** Trừ gió trung bình ước lượng khỏi u, w. Gió đo tức thời = vận tốc theo mặt đất − vận tốc theo không khí (từ tốc độ khí, góc tấn, góc trượt cạnh), qua bộ lọc thông thấp 5 s. Đã thử hai cách:

| | Bỏ hết giới hạn, chuyến ngắn | Chỉ bỏ giới hạn nguồn, chuyến dài |
|---|---|---|
| Dùng thẳng dữ liệu khí, không lọc | thất bại 10/100 | 4/16 |
| **Trừ gió đã lọc 5 s (chọn)** | **0/100** | **0/16** |

Hằng số lọc 2, 5, 10 s đều đạt 0/72 ở phép thử gió đều, nên 5 s không phải lựa chọn nhạy.

**Kiểm.** [tests/test_giu_do_cao.py](../tests/test_giu_do_cao.py) bắt buộc lệnh không đổi khi thêm gió đều, kể cả sau khi đổi hướng. Chế độ `gio_deu` của [do_ben_giu_do_cao.py](../scripts/do_ben_giu_do_cao.py): bản đã sửa cho kết quả y hệt nhau ở gió đều 0, 5, 10 m/s; bản cũ thất bại 2/12 ở 10 m/s dù bỏ hết giới hạn.

**Hệ quả.** Mọi phép thử của mục 3, 5 và của [BANG_CHUNG.md](BANG_CHUNG.md) đã chạy lại với bản sửa. Các kết luận giữ nguyên, số từng ô đổi ít. Kết quả nào dùng bản cũ **kèm gió trung bình** thì không dùng được nữa. Bản cũ còn giữ dưới tên `DocLQIMatDat` để đối chiếu. Góc tấn và góc trượt cạnh ở đây lấy chính xác từ mô phỏng, chưa có nhiễu cảm biến.

## 7. Phần thiếu đã bổ sung: bù độ dốc (24/12/2026)

**Thiếu.** LQI so trạng thái với bay bằng, chặn sai số độ cao đưa vào phản hồi ở ±10 m và ngừng tích phân khi vượt mức đó. Với một đường xuống dốc 19 % (bản P5 lúc đó, leo × 2, hạ khoảng 4,4 m/s), vòng này hạ không kịp: B1 lệch cao tới 60 m dù **đã bỏ hết giới hạn linh kiện**, trong khi tốc độ vẫn đúng 24 m/s và ga còn thừa. Các nhiệm vụ trước chỉ leo và hạ 3 m/s nên không lộ. BM + bù khi rẽ cũng thiếu phần này.

**Cách bổ sung.** Luật dẫn đường gửi kèm tốc độ leo mà đường bay đòi hỏi ngay lúc đó (độ dốc × tốc độ dọc đường). Vòng dọc lấy trạng thái leo đều tương ứng làm mốc và cộng trước cánh lái, ga của trạng thái đó. Lệnh không kèm tốc độ leo thì cho kết quả giống hệt bản cũ, nên mọi số ở mục 3, 5, 6 và ở [BANG_CHUNG.md](BANG_CHUNG.md) không đổi.

**Kiểm.** Sáu ô khó của P5, 36 chuyến mỗi phương pháp, đủ giới hạn, cùng tham số. Hai cột khác nhau ở phần bù độ dốc và ở đoạn hạ của P5, cũng được làm thoải hơn cùng lúc vì bản cũ đòi hạ quá khả năng ([KE_HOACH.md](KE_HOACH.md) mục 3):

| | Thất bại vì độ cao, bản cũ | Bản mới |
|---|---|---|
| B1, L1 = 70 m | 6 | 0 |
| B3, k = 1 | 5 | 0 |
| B2, Tp = 8 s | 5 | 0 |
| B4a, k_Q = 30 | 5 | 0 |

Test `test_len_xuong_doc` ([tests/test_phuong_phap_so_sanh.py](../tests/test_phuong_phap_so_sanh.py)) bắt buộc mọi phương pháp lên xuống dốc này lệch không quá 10 m.

## 8. Hạn chế

- Độ rộng các khoảng sai lệch mô hình (5–20 %) và trọng số LQI do nhóm đặt.
- Mới 7 chuyến thất bại của LQI ở phép đối chứng, từ 2 bài bay và 10 chuỗi gió; chưa đủ để ước lượng tỉ lệ.
- Hai bài gây thất bại đều leo 4,5 m/s, cao hơn khả năng leo tối đa khi bay thẳng ở ga = 1 (3,75 m/s). Thất bại vì vậy có phần do nhiệm vụ đòi quá sức máy bay, đúng tình huống đề tài muốn đoán trước, nhưng phải nói rõ khi viết bài.
- LQI chưa có phần chặn góc tấn.
- Bằng chứng tài liệu cho LQR kênh dọc còn yếu; cần đọc thêm bài có bay thật (số 172 ở [LITERATURE.md](LITERATURE.md) mục 9).
- Mục 3 và 5 mới dùng một mức gió rối; gió đều mới thử tới 10 m/s, thổi ngang hướng xuất phát.
