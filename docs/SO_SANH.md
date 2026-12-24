# So sánh năm phương pháp bám đường: nhận xét của nhóm

Bước 2 và 3 của [KE_HOACH.md](KE_HOACH.md), bay ngày 24/12/2026. Mọi bảng số ở [results/so_sanh_phuong_phap.md](../results/so_sanh_phuong_phap.md), do script viết từ số liệu; trang này chỉ rút ra ý nghĩa cho đề tài.

**Trả lời ngắn:** có, giới hạn linh kiện làm hại phương pháp thông thường, nhưng chỉ khi quỹ đạo đòi gần hoặc quá khả năng của máy bay, hoặc khi ắc quy đã xuống mức dự trữ.
- **Đường bay kiểu nhiệm vụ thực tế:** cả năm phương pháp bay tốt trong gió trung bình tới 10 m/s, gió rối nhẹ, ắc quy đầu 80 %: 0/240 chuyến hỏng với bộ A.
- **Leo quá dốc:** phương pháp nào cũng có chuyến hỏng, từ 48/240 (B1) tới 78/240 (B2). Chỉ cần bỏ **trần ga** là 90 % số chuyến hỏng bay lại được. Đổi thuật toán bám chỉ giúp được một phần: ở bốn mức đòi leo quá sức nhất (leo cần / leo được từ 1,4), trong 61 trường hợp có hỏng thì 39 là cả năm cùng hỏng, nên đáng thử đổi quỹ đạo ở bước 4.
- **Nguồn yếu (bộ B), gió 4 m/s:** ắc quy đầu 40 % thì 6/60 chuyến hỏng, cả sáu do **nguồn**; ắc quy đầu 80 % và 50 % thì 0/120.
- **Rẽ quá gắt:** 387/1600 chuyến hỏng, nhưng linh kiện chưa phải thứ chặn đầu tiên. Trong 121 điều kiện có chuyến hỏng, 83 điều kiện có phương pháp khác bay đạt; nâng trần góc nghiêng từ 45° lên 55° thì cứu được 181/387 chuyến. Nghiêng sâu hơn nữa thì cánh lái độ cao hết góc và máy bay tụt độ cao.
- **Máy bay nhẹ hơn, 13,65 kg:** phải leo dốc hơn mới hỏng. Trần ga vẫn là thứ gây lệch độ cao: trong 189 chuyến hỏng vì độ cao, chỉ bỏ trần ga thì 188 chuyến hết lệch độ cao. Nhưng chỉ 116 chuyến hết hỏng hẳn, 72 chuyến vẫn hỏng vì góc tấn hoặc lệch ngang.

Vậy không phải dừng ở bước 3, nhưng phải nói đúng phạm vi như trên. Có một điểm chờ trưởng nhóm quyết: chạm giới hạn không có nghĩa là hỏng, nên mục tiêu "không chạm giới hạn" ở [MUC_DICH.md](MUC_DICH.md) có thể quá chặt (mục 5).

## 1. Đã bay gì

- **Năm phương pháp:** B1 dẫn đường L1 [156], B3 bão hòa lồng nhau [91], B2 bám đường tối ưu có quan sát gió [67], B4a MPC ở mức lệnh [157], B4b NMPC ra thẳng cánh lái và ga [98]. Không phương pháp nào biết giới hạn nguồn hay biết trước gió. Tham số chính của mỗi phương pháp được chỉnh cùng một cách, trên cùng các chuyến bay, với chuỗi gió không dùng lại khi so sánh.
- **Đường bay:** P1–P4 là đường bay kiểu nhiệm vụ thực tế dài 40–71 km, bay trọn, 27–57 phút mỗi chuyến, gió rối nhẹ. P5 là đường rẽ gắt hơn 4 km, chỉ để thử tới giới hạn, khó dần theo bán kính, độ cao phải leo và gió: 28 mức khó, 20 chuỗi gió mỗi mức, gió rối vừa (mạnh gấp đôi).
- **Đối chứng:** chuyến nào thất bại thì bay lại trên đúng chuỗi gió đó, mỗi lần bỏ một nhóm giới hạn. Chỉ nói "do giới hạn X" khi bỏ X thì hết thất bại. Tính cả đối chứng, chỉnh tham số và hai phép bay bổ sung là khoảng 18 000 chuyến.
- **Thất bại** nghĩa là lệch độ cao quá 20 m, lệch ngang quá 40 m, góc tấn ra ngoài bao bay quá 0,5 s, hoặc mất kiểm soát. Không có nghĩa là rơi.

![Tỉ lệ thất bại theo gió và mức khó](../results/so_sanh_do_kho.png)

*Hình 1. Tỉ lệ thất bại trên P5. (a)–(d) bán kính cung nhỏ dần; (e)–(g) độ cao phải leo tăng dần. Mỗi điểm 20 chuyến. Nền xám: mức gió mà phép tính tĩnh nói là quá sức máy bay. Các điểm xê dịch ngang một chút cho khỏi chồng nhau.*

## 2. Leo dốc: trần ga

- 295/1200 chuyến hỏng, 286 vì không giữ được độ cao. **Chỉ bỏ trần ga thì 265/295 chuyến hết hỏng; bỏ giới hạn nguồn thì không chuyến nào hết.**
- **Đổi thuật toán chỉ giúp được một phần.** B2 hỏng 78 chuyến, B1 hỏng 48. Ở bốn ô có leo cần / leo được từ 1,4, cả năm phương pháp cùng hỏng ở 39/80 điều kiện (mức khó, chuỗi gió), tức 39/61 nếu chỉ tính điều kiện có chuyến hỏng; thời điểm hỏng chênh nhau trung vị khoảng 6 s. Ở bốn ô từ 1,1 tới 1,4 thì không lần nào cả năm cùng hỏng.
- B4b không dùng chung vòng giữ độ cao với bốn phương pháp kia, và bộ tối ưu của nó biết trần ga trong suốt 3 s nhìn trước. Vậy mà trong 45 điều kiện cả bốn phương pháp kia cùng hỏng, B4b cũng hỏng 39.
- **Chạm giới hạn không có nghĩa là hỏng.** Cả 905 chuyến leo dốc bay đạt đều chạm trần ga hơn 5 s, trung vị 36 s. Cùng mức khó, cùng phương pháp, chỉ khác chuỗi gió mà lúc đạt lúc hỏng; nhóm chưa tách được là do thiếu lực đẩy lâu hơn hay do thời điểm gió giật.
- Cánh lái cũng góp phần: chỉ bỏ giới hạn cánh lái thì số chuyến lệch độ cao quá 20 m giảm từ 286 còn 104. Nhưng chỉ 35 chuyến hết hỏng, vì 144 chuyến chuyển sang hỏng kiểu khác, chủ yếu do góc tấn ra ngoài bao bay.
- **Ở máy bay 13,65 kg, trần ga vẫn là thứ gây lệch độ cao.** Máy bay nhẹ leo khỏe hơn, nên nhóm phải bay thêm tám mức dốc hơn (leo × 3,5 tới × 5), 400 chuyến: 212 chuyến hỏng, 189 vì độ cao. Chỉ bỏ trần ga thì 188/189 chuyến hết lệch độ cao, nhưng chỉ 116 chuyến đạt hẳn; 72 chuyến còn lại vẫn hỏng vì góc tấn hoặc lệch ngang.
- Máy bay nhẹ còn một kiểu hỏng khác: 19 chuyến chỉ hỏng vì văng ngang, đều ở cung rẽ ngay sau đỉnh dốc. Bỏ giới hạn tốc độ ga (0,3 mỗi giây) thì 14 chuyến hết hỏng, có lẽ vì khi bắt đầu xuống dốc, ga giảm không kịp nên máy bay lao nhanh.

![Cùng một chuyến bay bằng năm phương pháp](../results/so_sanh_vi_du.png)

*Hình 2. Cùng một chuyến leo dốc bay bằng năm phương pháp, vẽ theo quãng đường. Khi đủ giới hạn, ga nằm ở trần hơn 60 s và cả năm tụt quá 20 m (c). Chỉ bỏ trần ga, không đổi gì khác, thì cả năm đều đạt (d).*

## 3. Rẽ gắt: phương pháp bám và trần góc nghiêng trước, rồi mới tới cánh lái

- 387/1600 chuyến hỏng, 379 vì lệch ngang. Bỏ hết giới hạn linh kiện chỉ làm 76 chuyến hết hỏng, nên linh kiện chưa phải thứ chặn đầu tiên.
- **Phương pháp bám quyết định nhiều.** B1, B4a, B4b hỏng 47–62 chuyến trên 320, B3 và B2 hỏng 110 và 114. Trong 121 điều kiện (mức khó, chuỗi gió) có chuyến hỏng, 83 điều kiện vẫn có phương pháp khác bay đạt; chỉ 38 điều kiện là cả năm cùng hỏng.
- **Trần góc nghiêng 45° chặn trước linh kiện.** Trần này lấy theo [37], là giới hạn an toàn cho lệnh, không phải giới hạn linh kiện. Bay lại đúng 387 chuyến đó với trần cao hơn, giữ nguyên linh kiện:

  | Trần góc nghiêng | 45° | 50° | 55° | 60° | 65° |
  |---|---|---|---|---|---|
  | Chuyến đạt | 0 | 136 | **181** | 134 | 104 |
  | Lệch ngang quá 40 m | 379 | 235 | 159 | 115 | 86 |
  | Lệch độ cao quá 20 m | 72 | 78 | 131 | 244 | 283 |
  | Lệch độ cao, nếu chỉ bỏ giới hạn cánh lái | 14 | 6 | 2 | 2 | chưa bay |
  | Lệch độ cao, nếu chỉ bỏ trần ga | 75 | chưa bay | 105 | 191 | chưa bay |

- **Nghiêng sâu hơn thì cánh lái độ cao chặn tiếp.** Máy bay bớt văng ngang nhưng tụt độ cao. Chỉ bỏ giới hạn cánh lái thì gần như hết tụt, còn bỏ trần ga giúp ít. Phép tính tĩnh cũng cho thấy vậy: ở 24 m/s và 16,65 kg, rẽ đều nghiêng 43° đã dùng hết 27,5° cánh lái.
- Nhưng mới nói được cánh lái gây **lệch độ cao**, chưa nói được nó làm hỏng cả chuyến: bỏ giới hạn cánh lái thì góc tấn lại ra ngoài bao bay ở 223/387 chuyến (trần 55°) và 276/387 chuyến (trần 60°).
- **Số chỗ thật sự phải đổi đường bay hoặc tốc độ là ít.** Nếu được chọn phương pháp và mức trần tốt nhất cho từng điều kiện, với linh kiện thật, chỉ còn 6/121 điều kiện không bay đạt. Cách chọn này dùng kết quả đã biết, nên là mức tốt nhất có thể, không phải mức một thuật toán sẽ đạt.
- Giới hạn cánh lái có lúc còn giữ an toàn: với B4b, bỏ nó thì 14/40 chuyến đang đạt thành hỏng vì góc tấn ra ngoài bao bay (rẽ gắt 4/24, leo dốc 10/16; đếm ở gió từ 7 m/s, năm chuỗi gió đầu).
- 15 chuyến của B2 kết thúc bằng chạm đất: 14 ở gió 10 m/s, bán kính 84 và 70 m, một ở 70 m, gió 7 m/s. Chúng đã hỏng vì lệch ngang từ trước, rồi chìm dần với cánh lái độ cao nằm ở giới hạn phần lớn thời gian. Bỏ giới hạn cánh lái thì cả 15 giữ được độ cao, nhưng vẫn hỏng vì lệch ngang, 10 chuyến lạc hẳn khỏi đường.

![Phần trăm chuyến hỏng vẫn hỏng khi bỏ từng giới hạn](../results/so_sanh_doi_chung.png)

*Hình 3. Bay lại đúng các chuyến hỏng, mỗi lần bỏ một nhóm giới hạn. Cột thấp: bỏ giới hạn đó thì phần lớn chuyến hết hỏng. Phần trắng ở đầu cột: chuyến đã hết lý do hỏng cũ nhưng chuyển sang hỏng kiểu khác, chủ yếu là góc tấn ra ngoài bao bay.*

## 4. Nguồn yếu

Bộ B, bốn đường bay kiểu nhiệm vụ thực tế, gió 4 m/s. Ắc quy lúc đầu 80 % và 50 %: 0/120 chuyến hỏng. Ở 40 %: 6/60 chuyến hỏng, đều trên P3, đường duy nhất phải leo 180 m hai lần. **Cả sáu hết hỏng khi chỉ bỏ giới hạn nguồn.** Chúng hỏng ở lần leo thứ hai, phút 26–27, khi ắc quy đã xuống mức dự trữ 30 %; lệch độ cao tới 82 m.

Con số này nhỏ và chỉ từ hai chuỗi gió, nên chỉ nên dùng cùng [BANG_CHUNG.md](BANG_CHUNG.md), nơi 17/17 chuyến dài hỏng đều do nguồn.

## 5. Ý nghĩa cho bước 4 và 5

- **Đúng chỗ cho ý tưởng đổi quỹ đạo:** leo dốc trong gió, và leo khi ắc quy vơi. Đó là nơi phương pháp nào cũng có chuyến hỏng và nguyên nhân là linh kiện. Bước 4 phải so thêm với cách rẻ hơn là chỉ đổi sang phương pháp bám tốt nhất.
- **Một phép tính vật lý đơn giản đã tách được nhóm an toàn.** Chỉ cần so tốc độ leo mà đường bay đòi với tốc độ leo được ở ga tối đa, chưa kể gió giật:

  | Leo cần / leo được | Chuyến hỏng, cả năm phương pháp |
  |---|---|
  | dưới 1,1 | 0/400 |
  | 1,1–1,4 | 47/400 (12 %) |
  | từ 1,4 | 248/400 (62 %) |

  AI chỉ đáng dùng nếu hơn phép tính này. Chỗ còn trống là hai hàng dưới, nơi cùng một đường bay mà lúc đạt lúc hỏng. (Ranh giới 1,1 và 1,4 chia sau khi thấy số liệu, chỉ để mô tả, và chỉ đúng cho máy bay 16,65 kg: xem mục 6.)
- **Phép tính đó không dùng được cho nguồn.** Sáu chuyến hỏng vì nguồn trên P3 có leo cần / leo được chỉ 0,3–0,4. Với nguồn cần một mốc riêng: so năng lượng còn phải dùng với phần ắc quy trên mức dự trữ. Nhóm chưa tính.
- Rẽ gắt thì góc nghiêng cần tính được ngay từ bán kính và gió: dưới 42° chỉ hỏng 14/900 chuyến, từ 48° hỏng 330/500. Nhưng kết cục còn tùy phương pháp: từ 48°, B1 hỏng 44/100, B2 hỏng 91/100. Vì vậy ở bước 4, đổi đường bay khi rẽ gắt phải so với hai cách rẻ hơn: đổi phương pháp bám, và nâng trần góc nghiêng lên 55°.
- **Chờ trưởng nhóm quyết:** đổi mục tiêu "không chạm giới hạn" ở [MUC_DICH.md](MUC_DICH.md) mục 2 và H2, và ràng buộc "mức dư" ở [KE_HOACH.md](KE_HOACH.md) mục 4, thành "không hỏng": đoán lệch độ cao, lệch ngang và góc tấn. Lý do: nếu đòi không bao giờ chạm trần ga thì thuật toán phải sửa quỹ đạo ở cả 905 chuyến leo dốc vốn đã bay đạt.
- Mốc so sánh "ga chạm trần thì leo chậm lại" vẫn chờ trưởng nhóm quyết ([SOAT_PR23.md](SOAT_PR23.md) mục 5.1).

## 6. Hạn chế

- **Tỉ số leo cần / leo được không dùng chung cho hai khối lượng.** Ở tỉ số 1,4–1,6, trên cùng 10 chuỗi gió, máy bay 16,65 kg hỏng 78/150 chuyến còn máy bay 13,65 kg chỉ hỏng 43/200. Có lẽ vì máy bay nhẹ còn dư cánh lái và góc tấn để tụt tốc độ đổi lấy độ cao; nhóm chưa kiểm.
- **Đổi vòng giữ độ cao thì hỏng nhiều hơn,** nhưng trong các giới hạn linh kiện, trần ga vẫn là nguyên nhân lớn nhất (mục 6 của bảng kết quả).
- **P5 cố ý khó.** 17/28 mức khó đòi quá khả năng tính tĩnh, nên tỉ lệ hỏng ở P5 không phải xác suất hỏng khi bay thật. Ở 11 mức vừa sức chỉ hỏng 14/1100 chuyến.
- **P1–P4 còn xa giới hạn leo:** chỉ đòi tới khoảng 0,5 lần khả năng leo, và bay với gió rối nhẹ, nên con số 0/240 một phần là do cách đặt đường và gió.
- **Chuỗi gió dùng chung.** Trên P5, mọi mức khó và mọi phương pháp dùng lại 20 chuỗi gió, nên các chuyến không độc lập; khoảng tin cậy trong bảng tính theo chuỗi gió.
- **Lệch ngang phụ thuộc cách chọn tham số.** Tham số được chọn để ít chuyến hỏng nhất, không phải để bám sát nhất. Ví dụ B1 với L1 = 50 m bám sát hơn nhiều so với L1 = 100 m được chọn, và chỉ hỏng thêm 1/36 chuyến chỉnh. Vì vậy không dùng lệch ngang để xếp hạng năm phương pháp.
- **Không kiểm định lý của các bài gốc.** Với V là tốc độ so với mặt đất, [156] đòi V²/(g·tan 45°) ≤ L1 ≤ R để bắt được đường từ góc lệch dưới 90°; nhóm thay V + W cho lúc xuôi gió W, với V = 24 m/s so với không khí. [91] đòi (V² + V·W)/(g·tan 45°) < 0,7·R. Điều kiện của [156] không có L1 nào thỏa ở R = 112 m gió 10 m/s, R = 84 m gió từ 7 m/s và R = 70 m gió từ 4 m/s. Điều kiện của [91] không thỏa ở R = 112 m gió 10 m/s, R = 84 m gió từ 4 m/s và mọi ô R = 70 m. Riêng L1 = 100 m được chọn chỉ thỏa cả hai điều kiện của [156] ở R = 140 và 112 m, gió tới 7 m/s. Ngay trong phạm vi đó, định lý của hai bài cũng không áp dụng cho các chuyến ở đây: [156] coi tốc độ so với mặt đất không đổi, còn luật trên cung tròn của B3 là bản sửa của nhóm nên chứng minh của [91] không còn đúng.
- **Vòng giữ độ cao dùng chung (LQI)** của B1–B4a do nhóm thiết kế. Nó không chặn góc tấn và không ưu tiên tốc độ khi ga chạm trần, nên có lúc giữ độ cao bằng cách để tụt tốc độ. Bảng kết quả ghi kèm tốc độ thấp nhất.
- **B4b biết đúng mô hình** của máy bay đang mô phỏng, vậy mà trên P5 vẫn không ít chuyến hỏng hơn B1 (109 so với 95 trên 560), gần ngang B4a (119) và chỉ ít hơn hẳn B3 và B2 (167 và 192). Khi bay thật mô hình luôn sai lệch; nhóm chưa thử trường hợp đó.
- Mọi chuyến là mô phỏng. Gió rối theo mô hình Dryden của MIL-F-8785C, gió trung bình không đổi trong một chuyến.
- **Nhóm tự đặt:** ngưỡng 20 m, 40 m và 0,5 s (góc tấn); toàn bộ P2, P3, P5; khoảng cách dải, thứ tự dải và bán kính rẽ của P1; độ cao và số vòng của P4; mức ắc quy lúc đầu.
