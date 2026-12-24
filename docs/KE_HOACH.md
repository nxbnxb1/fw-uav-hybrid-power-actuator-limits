# Kế hoạch và phương án (đã duyệt 22/12/2026)

Trưởng nhóm duyệt cho làm ngày 22/12/2026; chỗ còn phân vân thì chạy nhẹ các phương án rồi phân tích. Bước 1 đã chạy, kết quả ở mục 1. Mục tiêu và định nghĩa: [MUC_DICH.md](MUC_DICH.md).

**Nguyên tắc tuyệt đối: chỉ dùng tài liệu đã đọc hiểu toàn văn.** Số trong ngoặc vuông là số bài ở [LITERATURE.md](LITERATURE.md), đều đã có tóm tắt. Chỗ nào không có nguồn như vậy thì ghi rõ là **giả định của nhóm**.

## 1. Bộ linh kiện

Repo hiện cộng cả hệ nguồn 9,72 kg vào 11 kg của Beard & McLain (BM), trong khi BM không ghi 11 kg gồm những gì. Bộ A, B, D dưới đây tính với phần khung (thân, servo, điện tử, động cơ) nặng **8 kg: giả định của nhóm, chưa có nguồn đạt yêu cầu**, nên để siêu tham số [8; 11] kg. Đầu 11 kg là trường hợp xấu nhất: cộng nguyên hệ nguồn vào số của BM.

| | A (đề xuất) | B | C | D |
|---|---|---|---|---|
| Khung | Aerosonde | Aerosonde | Grob G109 | Aerosonde |
| Pin nhiên liệu | IE-SOAR 800 W | Aerostak 500 W | FLY-150 150 W | H-500 |
| Bình H₂ | 3 L / 300 bar | 3 L / 300 bar | hydride kim loại | 5 L / 350 bar |
| Khối lượng [kg] | 13,65 | 13,67 | 6,48 | 15,03 |
| Bay bằng 25 m/s: % công suất FC | 52 | 88 (74 ở 23 m/s) | ≈ 67 ở 16–18 m/s (đo) | 93 (79 ở 23 m/s) |
| Bay bằng 25 m/s: δe (giới hạn 27,5°) | −10,7° | −10,7° | chưa có | −12,5° |
| Rẽ 45° ở 25 m/s: δe | −20,5° | −20,5° | chưa có | −23,1° |
| Leo tối đa chỉ bằng FC ở 25 m/s [m/s] | 2,35 | 0,4 | chưa có | 0,2 |
| Hệ số khí động | đủ (BM) | đủ (BM) | thiếu một phần | đủ (BM) |
| Đã bay thật cả bộ | không | không | có [1] | không |

- Linh kiện chung A, B, D: động cơ AXI 5345/20, cánh quạt APC 20x10E, ắc quy A123 13s1p, 2 siêu tụ Yunasko nối tiếp. Số là tính tay ở trạng thái cân bằng bằng hệ số BM, chưa mô phỏng.
- **Đề xuất:** A làm chính, B làm trường hợp nguồn yếu, C để đối chiếu mô hình nguồn với số đo.
- **Phải chạy cả hai đầu khối lượng:** với khung 11 kg, bộ A nặng 16,65 kg; bay bằng dùng 55 % FC, rẽ 45° cần δe −26,2°. Kết luận của đề tài phải đúng ở cả 13,65 và 16,65 kg.
- **Chưa kiểm được:** bình H₂ có vừa thân không; mô men bản lề và servo; quán tính, trọng tâm mới; tốc độ tăng công suất của IE-SOAR (hãng không công bố, để siêu tham số). Bộ IE 800 W nối ắc quy trực tiếp với đầu ra, khác bus nối chủ động của repo.

Nguồn đã đọc hết: [datasheet IE-SOAR 800 W](https://www.intelligent-energy.com/wp-content/uploads/2024/02/IE-SOAR-800W-Gen2-DEC-2025.pdf), [tài liệu kỹ thuật IE-SOAR](https://www.intelligent-energy.com/wp-content/uploads/2024/02/IE-SOAR-Techical-Brochure-digital.pdf), [Aerostak](https://www.unmannedsystemstechnology.com/wp-content/uploads/2022/09/H3D_Brochure_AEROSTAK_compressed.pdf), Grob G109 [1], linh kiện còn lại theo [GIOI_HAN.md](GIOI_HAN.md).

### Kết quả chạy nhẹ (22/12/2026) và lựa chọn

Số liệu: [results/bo_linh_kien.md](../results/bo_linh_kien.md) (180 lần bay), [results/doi_chung_gioi_han.md](../results/doi_chung_gioi_han.md) (336 lần bay). Số mô phỏng của A hơi khác bảng tính tay ở trên (bay bằng dùng 59 % FC thay vì 52 %, leo chỉ bằng FC 1,85 m/s thay vì 2,35) vì mô phỏng tính thêm hiệu suất DC/DC 0,95 và lực cản cánh lái mới (PR #18). Đã chạy lại trên mô hình mới, lựa chọn không đổi.

**Chọn: bộ A, khung 11 kg (tổng 16,65 kg) làm chính; 13,65 kg chạy kèm để kiểm; bộ B để dành cho thí nghiệm nguồn yếu.**

- A đạt cả ba tiêu chí đặt trước, ở cả hai khối lượng. B không đạt hai tiêu chí đầu: bay bằng đã dùng 95–102 % FC.
- Cả hai khối lượng của A đều đạt nên phải dùng thêm lý do, **chọn sau khi đã thấy kết quả**: (1) ở 16,65 kg cánh lái độ cao có chạm giới hạn góc (tới 2,2 s trong 90 s), ở 13,65 kg không lần nào (với bộ lái BM hiện tại); (2) 11 kg là số của BM, còn 8 kg là giả định chưa có nguồn. Nhược điểm: 11 kg có thể đã gồm một phần hệ động lực, nên 16,65 kg là phía nặng.

**Điều quan trọng hơn: ở phép thử này, giới hạn linh kiện CHƯA phải nguyên nhân chính gây thất bại.** Bộ A thất bại 13/48 lần ở hai mức khó, đều vì chậm độ cao quá 20 m, không lần nào mất kiểm soát. Bay lại và bỏ từng giới hạn:

- Bỏ trần ga và nguồn: hết 2 lần (leo 4,5 m/s, 16,65 kg). Hai lần này là do trần ga; nguồn không cắt ga lần nào.
- Bỏ giới hạn tốc độ ga, hoặc bỏ giới hạn góc và tốc độ cánh lái: không bớt lần nào.
- Bỏ hết giới hạn linh kiện: vẫn thất bại 11/48. Nới giới hạn **lệnh góc chúc ngóc 20°** của bộ lái thì độ lệch khi vừa rẽ vừa leo giảm từ khoảng 56 m xuống 10 m (16,65 kg, không gió), nhưng góc tấn lại ra ngoài bao bay ở đa số lần bay. Vậy 11 lần này do vòng độ cao của bộ lái BM.

**Hệ quả bắt buộc cho các bước sau:**

1. Vòng độ cao và tốc độ dùng chung cho B1–B3 **không dùng bản BM hiện tại**. Đã khảo sát và so sánh ở [GIU_DO_CAO.md](GIU_DO_CAO.md): **đã duyệt 22/12/2026: LQI làm chính, BM + bù khi rẽ làm phụ.**
2. Chỉ được nói "giới hạn gây ra thất bại" khi có đối chứng: cùng chuyến bay, bỏ giới hạn đó thì hết thất bại.
3. Bay 90 s không cho thấy tác hại của nguồn, vì ắc quy bù phần FC thiếu (A và B thất bại ở cùng số ô). Phải thử các chuyến dài, ắc quy bắt đầu ở mức thấp, và bộ B.

## 2. Phương pháp thông thường để so sánh (thuần bám quỹ đạo)

Chốt lại sau khi đọc toàn văn:

| | Phương pháp | Bài | Giới hạn được xét | Lưu ý khi cài |
|---|---|---|---|---|
| B1 | Dẫn đường L1 | [156] JGCD 2007 | không; chỉ phân tích bão hòa gia tốc ngang | chỉ phần ngang; bay thử thật ở khoảng 25 m/s |
| B2 | Bám đường tối ưu có ước lượng gió | [67] IEEE TCST 2021 | không, phải cắt lệnh bên ngoài | công thức ở phụ lục in ngược dấu, dùng (24); sửa một số mũ của bộ quan sát gió |
| B3 | Bão hòa lồng nhau | [91] IEEE TCST 2014 | **lệnh** góc nghiêng và góc leo, nằm trong thiết kế | luật vòng tròn khi có gió và công thức độ cao in trong bài có lỗi; dùng bản sửa của nhóm và ghi rõ |
| B4a | MPC ở mức lệnh | [157] IEEE TAES 2015 | **lệnh** tốc độ, độ cong | mỗi bước 1 s, nhìn trước 14 s; độ cao do vòng dùng chung giữ nên bỏ lệnh góc leo |
| B4b | NMPC tới cánh lái | [98] hội nghị CCTA 2023 | **góc và tốc độ cánh lái** | bài hội nghị; tự thêm bù trễ servo và gió ước lượng; cánh lái hướng chạy theo bộ giảm chấn dùng chung vì máy bay trong bài không có |

- Chỉ B4b biết giới hạn cánh lái. Không phương pháp nào trong bảng xét giới hạn nguồn. Trong các bài đã đọc, nhóm chưa có bài **tạp chí** nào về NMPC ràng buộc cánh lái cho UAV cánh bằng dùng được làm mốc.
- Phần độ cao và tốc độ dùng chung một bộ cho B1–B3: LQI làm chính, BM + bù khi rẽ làm phụ ([GIU_DO_CAO.md](GIU_DO_CAO.md), đã duyệt); không dùng bản BM hiện tại.
- **Phương án thay B2:** vòng ngoài của [162] (Chinese J. Aeronautics 2024), backstepping, đã mô phỏng trên Aerosonde 6 bậc tự do.
- **Đọc xong không chọn:** [155] (đầu vào bão hòa là lệnh dẫn đường, bám theo thời gian), [123] (2D, tốc độ cố định), [160] (phẳng, phải thiết kế lại), [161] (vai trò trùng L1). [159] để dự phòng nếu cần bản 3 chiều của L1.
- **So công bằng:** cùng mô hình, giới hạn, chuỗi gió, thông tin gió, cách chia nguồn, công sức chỉnh; B1–B3 và B4a cùng vòng trong. Lợi ích của dự đoán tách bằng cách so B4a (dự đoán, chỉ ra lệnh góc nghiêng và tốc độ, không biết giới hạn cánh lái) với B4b, nên không làm thêm bản B4b ra lệnh góc. B4b dừng sau 10 lần giải liên tiếp không ra nghiệm như [98] và tính là thất bại; B4a dùng chuỗi lệnh gần nhất như [157].

**Bằng chứng cho luận điểm "chạm giới hạn thì hại":** ở [160], khi bay thật đường số 8, đoạn rẽ gắt làm cánh lái hướng bão hòa, dẫn tới bộ điều khiển LTI thất bại ở một số đoạn (tr. 88); bài không nói máy bay rơi. Ở [91], lệnh nghiêng −45° nhưng góc thật chỉ khoảng −30 đến −35° (đọc từ hình). Mỗi bài là một trường hợp, không khái quát được.

## 3. Đường bay để thử

Tính cho 24 m/s; đổi tốc độ V thì nhân bán kính với (V/24)². Mỗi đường bay chạy ở gió trung bình 0, 4, 7, 10 m/s kèm gió rối.

| Đường bay | Nội dung | Dài | Chỗ khó |
|---|---|---|---|
| P1 Khảo sát | 10 dải × 1,8 km, cách 80 m, bay ở 150 m rồi 230 m; thứ tự dải 1, 6, 2, 7, 3, 8, 4, 9, 5, 10; rẽ R 200/160 m | ≈ 47 km, 33 phút | 9 lần quay đầu 180° mỗi lượt, có gió ngang dải |
| P2 Dọc tuyến | 12 điểm, bẻ góc 30–60°, cao 80–130 m | ≈ 40,5 km, 28 phút | rẽ hai hướng liên tiếp, vừa rẽ vừa đổi độ cao |
| P3 Giao hàng khứ hồi | 120 m → 300 m → 120 m → thả ở 80 m rồi quay về | ≈ 55 km, 38 phút | leo 180 m với khoảng 1,4 m/s, quay đầu ở độ cao thấp |
| P4 Bay vòng quan sát | một tâm; R 245, 325, 165 m, mỗi bán kính 15 vòng, nối bằng hai nửa vòng tròn | ≈ 71 km, 49 phút | đổi R 325 → 165 m; góc nghiêng dao động theo gió |
| P5 Rẽ gắt | 6 góc 90° và 120° liên tiếp, vừa rẽ vừa leo hoặc hạ | ≈ 4,2 km, 3 phút | khó dần theo bán kính (140, 112, 84, 70 m) và độ cao phải leo (× 1; 2; 2,5; 3) |

![Năm đường bay thử: nhìn từ trên xuống và độ cao theo quãng đường](../results/so_sanh_duong_bay.png)

Tọa độ (Bắc, Đông, cao) [m]:
- **P1:** dải k = 1…10 ở Đông = 80(k − 1), Bắc 0 → 1800.
- **P2:** (0,0,80) → (5000,0,80) → (8000,1700,80) → (12000,1700,120) → (13500,3200,120) → (16500,3200,80) → (18000,5800,80) → (18000,9800,80) → (20500,12300,130) → (24500,12300,130) → (27500,14000,80) → (32500,14000,80); R = 200 m.
- **P3:** (0,0,120) → (4000,0,120) → (9000,3000,300) → (15000,3000,300) → (20000,6000,120) → (24000,6000,120) → (25500,6000,80), quay 180° R = 200 m rồi về; chỉ leo/hạ trong 3 km sát đoạn 300 m.
- **P4:** tâm (0,0); cao 120, 150, 120 m. Nối 245 → 325 m bằng nửa vòng R 285 m tâm (0, 40); 325 → 165 m bằng nửa vòng R 245 m tâm (0, 80); đổi độ cao trên hai nửa vòng này.
- **P5:** (0,0) → (500,0) → (500,650) → (1150,650) → (800,1250) → (1450,1250) → (1450,400) → (2300,400); độ cao trên 120 m lần lượt 0, 0, 35, 70, 90, 55, 15, 0 m nhân hệ số leo; mọi cung cùng bán kính. Đoạn hạ không dốc hơn đoạn leo: bản trước hạ 9,5 %, nhân hệ số leo 2 trong gió xuôi thì quá khả năng hạ của máy bay, nên không còn thử đúng trần ga. Bản này tới hệ số leo 2,5 thì hạ kịp ở mọi mức gió; ở hệ số 3 khi có gió từ 4 m/s, một cung hạ quá khả năng 4–19 % trong 2–3 s, tính ra lệch cao không quá 2 m.

**Phần có nguồn:**
- P1: [163] khảo sát thật bằng ScanEagle, 10 dải × 1,8 km, cách nhau 72 m, ở 500, 750 và 1000 ft; gió trung bình 13 kt, khoảng 6–26 kt (3,1–13,4 m/s). Tốc độ hành trình 25 m/s là số trong bảng thông số máy bay, không phải tốc độ đo khi khảo sát.
- P4: tỉ lệ bán kính 75/100/50 m theo [67], phóng to cho tốc độ cao hơn.

**Phần nhóm tự đặt:** khoảng cách dải 80 m, thứ tự dải, bán kính rẽ của P1; toàn bộ P2, P3 và P5; độ cao và số vòng của P4. P5 không phải nhiệm vụ thực tế, chỉ để thử tới giới hạn: bán kính 140 m chọn để khi xuôi gió 10 m/s còn vừa sức (cần nghiêng 40°, lệnh bị chặn ở 45°).

## 4. Tự đổi quỹ đạo (đóng góp chính, một model AI)

**Quỹ đạo sửa bằng 6 số**, tất cả bằng 0 là đúng quỹ đạo người đặt: bán kính rẽ, điểm bắt đầu rẽ, độ dài đoạn vào nghiêng, tốc độ leo, điểm bắt đầu leo, thay đổi tốc độ (tăng hoặc giảm). Phần sửa giảm dần về 0 nên máy bay tự trở lại quỹ đạo gốc.

| | 1. AI đoán kết cục, mình chọn | 2. AI sửa thẳng quỹ đạo | 3. Vật lý + AI đoán theo thời gian, mình chọn (đề xuất) |
|---|---|---|---|
| AI cho ra | mức dư nhỏ nhất với từng giới hạn | 6 số sửa quỹ đạo | mức dư với từng giới hạn **theo thời gian**, kèm mức thận trọng |
| Ai đổi quỹ đạo | thuật toán của nhóm | AI | thuật toán của nhóm |
| Giải thích được vì sao đổi | có | khó | rõ nhất: giới hạn nào, khi nào |
| Rủi ro chính | thuật toán lợi dụng chỗ AI đoán sai | vẫn chạm giới hạn mà không biết trước | nhiều code hơn |
| Mới so với các bài đã đọc | ít: cách đoán rồi chọn đã có ở [165] | ít: gần với [164] | nhiều hơn, nhưng cách chọn cũng theo [165] |

**Quy tắc chọn:** (1) quỹ đạo gốc an toàn thì giữ nguyên; (2) không thì chọn cách sửa ít nhất trong các cách được đoán là an toàn; (3) chỉ đổi khi lợi rõ, để không đổi vì nhiễu gió mà đổi quỹ đạo không chữa được; (4) không cách nào an toàn thì dùng quy tắc cố định đã chỉnh và ghi nhận.

**Lệch bao nhiêu là do phương pháp tính ra, không đặt sẵn một con số** (trưởng nhóm quyết 22/12/2026: được đổi quỹ đạo tùy ý nhưng phải có phương pháp và cơ sở):

1. **Mức lệch bắt buộc theo vật lý.** Từ mức dư cánh lái, công suất và gió lúc đó, tính góc nghiêng lớn nhất φ còn dùng được, rồi bán kính rẽ nhỏ nhất R = V_g²/(g·tan φ), V_g là tốc độ so với mặt đất. Bo góc đổi hướng Δχ thì đường bay cách góc R·(1/cos(Δχ/2) − 1). Lệch ít hơn mức này thì chắc chắn chạm giới hạn. Tương tự với leo: tốc độ leo lớn nhất theo công suất còn dư cho mức chậm độ cao bắt buộc.
2. **Chọn cách lệch ít nhất.** Trong các quỹ đạo được đoán là giữ đủ mức dư với mọi giới hạn, chọn quỹ đạo lệch ít nhất. Mức dư là ràng buộc, độ lệch là thứ cần giảm.
3. **Chọn mức dư bằng đường đánh đổi.** Quét mức dư, vẽ độ lệch theo tỉ lệ thất bại, chọn ở chỗ lệch thêm mà gần như không an toàn hơn. Chỉ chọn trên tập hiệu chỉnh, không dùng tập thử.
4. **Kiểm lại.** Báo cáo cả độ lệch thật và mức lệch bắt buộc ở bước 1. Hai số càng gần nhau thì thuật toán càng ít sửa thừa.

**Đầu vào:** trạng thái bay, cánh lái, ga, nguồn, gió ước lượng, quỹ đạo 30–40 s sắp tới. Không dùng gió tương lai.

**Lưu ý hình học:** rẽ 90° ở 25 m/s, không gió, phải bắt đầu trước góc 64 m nếu nghiêng 45°, 110 m nếu nghiêng 30°. Bắt đầu trước 20 m thì phải nghiêng khoảng 72°.

**Cái gì đã có người làm** (không được nhận là mới):

| Bài | Đã làm | Khác của nhóm |
|---|---|---|
| [158] | UAV cánh bằng: tăng tốc độ tham chiếu khi lệnh cánh lái vượt ngưỡng | phản ứng, không đoán trước; chỉ đổi tốc độ; chỉ khẳng định tránh được khi lực đẩy không giới hạn |
| [164] | UAV cánh bằng 6 bậc tự do: học cách chỉnh lệnh phía trên bộ lái có sẵn, có gió và giới hạn cánh lái | chọn 1 trong 7 hành động, gồm cả không làm gì; không nhìn đoạn đường sắp tới; không có mô hình nguồn |
| [165] | đoán rủi ro theo từng bước, thêm mức thận trọng, loại phương án nguy hiểm rồi chọn cái ít lệch nhất | quadrotor tránh vật cản; không có giới hạn cơ cấu chấp hành, không gió |
| [154] | AI đoán mức khó bám để lập quỹ đạo tránh bão hòa động cơ | quadrotor; không gió, không giới hạn nguồn |
| [152] | mạng đoán khoảng cách tới giới hạn để chỉnh lệnh | không phải UAV cánh bằng bay theo đường |

**Phần mới có thể nhận, so với các bài đã đọc:** đoán mức dư tới **từng giới hạn cánh lái, ga và nguồn** trên đoạn đường sắp tới, rồi sửa **hình dạng đường bay, tốc độ leo và tốc độ** cho UAV cánh bằng nguồn lai trong gió. Không viết "đầu tiên" khi chưa tìm kiếm có hệ thống.

**Bài học từ [165]:** đoán đúng 98 % mà vẫn va chạm 10/20 lần ở môi trường khó. Vì vậy phải chấm AI bằng kết quả bay, không chấm bằng độ chính xác. Ngưỡng an toàn phải là ngưỡng tuyệt đối, để khi mọi phương án đều xấu thì thuật toán biết điều đó.

**Huấn luyện:** nhiều bối cảnh giả định dài vài chục giây, đề xuất khoảng 30 % khó, 40 % sát ranh giới, 30 % dễ; trạng thái đầu lấy từ giữa các chuyến bay. Mỗi bối cảnh bay cả quỹ đạo gốc và các cách sửa trên cùng chuỗi gió. Chia tập theo bối cảnh và chuỗi gió. Huấn luyện tới khi xác lập, có đường học.

**Phải thắng được:** quỹ đạo gốc; quy tắc rẽ sớm cố định đã chỉnh; quy tắc tăng tốc của [158], chạy với lực đẩy và nguồn có hạn; chỉ dùng phần vật lý, không AI; mô hình hồi quy đơn giản; mô phỏng rút gọn chạy trực tiếp khi bay.

## 5. Thứ tự làm

| Bước | Việc | Dừng lại xem nếu |
|---|---|---|
| 1 | Đổi bộ linh kiện, cài EMS đã công bố | bay bằng hoặc rẽ vừa vẫn sát giới hạn |
| 2 | Cài đường bay P1–P5; tính cả lần bay thất bại | |
| 3 | Cài B1–B4b, tăng dần độ khó | các phương pháp không hại gì khi gặp giới hạn: phải sửa luận điểm |
| 4 | Thử giới hạn trên: mô phỏng hết các cách sửa quỹ đạo cho khoảng 200 tình huống | cách tốt nhất chỉ hơn quy tắc cố định chút ít: AI không giúp được |
| 5 | Quy tắc chọn chỉ dùng vật lý, rồi thêm AI phương án 1, rồi 3 | AI không hơn mô hình đơn giản |
| 6 | Thử trên các chuyến bay dài, tắt từng phần để so | |

**Tiến độ cập nhật (24/12/2026):**
- **Bước 1:** đã xong (`sim/bo_linh_kien.py`, [results/bo_linh_kien.md](../results/bo_linh_kien.md), [GIU_DO_CAO.md](GIU_DO_CAO.md)).
- **Bước 2:** đã xong. Năm đường bay P1–P5 ở [sim/duong_bay.py](../sim/duong_bay.py), đúng tọa độ và bán kính ở mục 3; P5 khó dần theo bán kính, độ cao phải leo và gió. Mọi chuyến bay thất bại đều được đếm, chấm bằng một cách chung ([sim/cham_that_bai.py](../sim/cham_that_bai.py)).
- **Bước 3:** đã xong. Năm phương pháp cài lại theo bài gốc ([sim/phuong_phap_so_sanh.py](../sim/phuong_phap_so_sanh.py)), soát chéo ([danh sách phát hiện](../results/soat_buoc_3/PHAT_HIEN.md)), chỉnh cùng một cách, bay trọn P1–P4 và 28 mức khó của P5, có đối chứng bỏ từng giới hạn. Số liệu ở [results/so_sanh_phuong_phap.md](../results/so_sanh_phuong_phap.md), nhận xét và trả lời điều kiện dừng ở [SO_SANH.md](SO_SANH.md): **không phải dừng.** Leo quá dốc thì phương pháp nào cũng có chuyến hỏng (48–78 trên 240 chuyến) và 90 % số chuyến hỏng hết hỏng khi chỉ bỏ trần ga; máy bay 13,65 kg khi leo phải dốc hơn mới hỏng, ở đó chỉ bỏ trần ga thì 188/189 chuyến hết lệch độ cao nhưng chỉ 122/212 chuyến hết hỏng; nguồn yếu với ắc quy đầu 40 % thì 6/60 chuyến hỏng, đều do nguồn. Nhưng trên bốn đường bay kiểu nhiệm vụ thực tế với bộ A, ắc quy đầu 80 %, không chuyến nào hỏng (0/240). Rẽ quá gắt thì cách bám và trần góc nghiêng ảnh hưởng nhiều hơn giới hạn linh kiện: bỏ hết giới hạn linh kiện chỉ cứu 76/387 chuyến hỏng, trong khi 83/121 điều kiện có chuyến hỏng vẫn có phương pháp khác bay đạt, và nâng trần góc nghiêng từ 45° lên 55° làm số chuyến hỏng ở 10 mức khó đó giảm từ 387 còn 223 trên 1000, dù cánh lái độ cao đã hết góc từ khoảng 43°. Riêng B4a thì bỏ giới hạn cánh lái cứu được nhiều hơn nâng trần (26 so với 20 trên 62 chuyến). Luận điểm phải nói đúng phạm vi đó. Bước 4 phải so thêm với hai cách không đụng tới đường bay: chỉ đổi sang phương pháp bám tốt nhất, và (khi rẽ) nâng trần góc nghiêng; bước 5 phải so với phép tính tĩnh "leo cần / leo được": phép này tách được nhóm an toàn ở 12 mức leo dốc (leo × 2 tới × 3) của máy bay 16,65 kg: tỉ số dưới 1,1 thì 0/400 chuyến hỏng. Nhưng ở vùng khó nhất vẫn có 152/400 chuyến đạt, ranh giới không dùng chung cho 13,65 kg, và không dùng được cho rẽ gắt (387/1600 chuyến hỏng dù tỉ số dưới 1,1) hay cho nguồn.
- **Bước 4–6 (AI):** chưa bắt đầu; phần nghiên cứu cách đoán trước và đổi quỹ đạo ở [issue 22](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/issues/22).

## 6. Quyết định

| Mục | Trạng thái (22/12/2026) |
|---|---|
| Khối lượng | **Đã chạy cả hai và chọn** 16,65 kg làm chính, 13,65 kg làm phép thử độ bền (mục 1) |
| Lệch quỹ đạo, cắt góc, đến trễ | **Đã quyết:** được đổi tùy ý, theo phương pháp ở mục 4 |
| Bộ linh kiện | **Đã chọn:** A làm chính, B cho thí nghiệm nguồn yếu (mục 1) |
| Phương pháp so sánh | **Đã duyệt:** B1, B2, B3, B4a, B4b |
| Cách đổi quỹ đạo | **Đã duyệt:** phương án 3 |

**Tiêu chí chọn khối lượng** (đặt trước khi chạy để không chọn theo kết quả đẹp):
1. bay bằng và rẽ vừa (30°) còn dư rõ cả cánh lái và công suất;
2. khi tăng dần độ khó thì chạm được cả giới hạn cánh lái lẫn giới hạn nguồn;
3. khối lượng và quán tính giải thích được từ linh kiện và nguồn đã đọc.

Mức không được chọn vẫn báo cáo làm phép thử độ bền.
