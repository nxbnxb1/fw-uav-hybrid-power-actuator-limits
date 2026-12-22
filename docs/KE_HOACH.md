# Kế hoạch và phương án (BẢN ĐỀ XUẤT, chờ trưởng nhóm duyệt)

Ngày 22/12/2026. Chưa mục nào được chốt, chưa mục nào được mô phỏng. Mục tiêu và định nghĩa: [MUC_DICH.md](MUC_DICH.md).

Mức đọc nguồn: **[Đ]** đọc phần phương pháp và kết quả trong toàn văn; **[P]** đọc một phần hoặc qua trích xuất trang; **[N]** theo tóm tắt đã có của nhóm; **[C]** chưa đọc toàn văn, chỉ biết qua trích dẫn hoặc tóm tắt, **chưa được dùng làm căn cứ trong bài báo**.

## 1. Bộ linh kiện

Repo hiện cộng cả hệ nguồn 9,72 kg vào 11 kg của Beard & McLain (BM). BM không ghi 11 kg gồm những gì. Các nguồn về Aerosonde thật không thống nhất: Mk 1 rỗng 8 kg, cất cánh 13 kg (Wikipedia [P]); Mk 4.3 cất cánh 15,4 kg (NASA [P]); README của mavsim_public lại ghi 25 kg [P]. Bộ A, B, D dưới đây tính từ khung khô 8 kg, là **giả thiết của nhóm**.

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
| Đã bay thật cả bộ | không | không | có (bài 1) | không |

- Linh kiện chung A, B, D: động cơ AXI 5345/20, cánh quạt APC 20x10E, ắc quy A123 13s1p, 2 siêu tụ Yunasko nối tiếp. Số là tính tay ở trạng thái cân bằng bằng hệ số BM, chưa mô phỏng.
- **Đề xuất:** A làm chính, B làm trường hợp nguồn yếu, C để đối chiếu mô hình nguồn với số đo.
- **Độ nhạy khối lượng:** nếu giữ 11 kg + hệ nguồn, bộ A nặng 16,65 kg; bay bằng dùng 55 % FC, rẽ 45° cần δe −26,2°. Chạy cả 13,65 và 16,65 kg.
- **Chưa kiểm được:** bình H₂ có vừa thân không; mô men bản lề và servo; quán tính, trọng tâm mới; tốc độ tăng công suất của IE-SOAR (hãng không công bố, để siêu tham số). Bộ IE 800 W nối ắc quy trực tiếp với đầu ra, khác bus nối chủ động của repo.

Nguồn: [datasheet IE-SOAR 800 W](https://www.intelligent-energy.com/wp-content/uploads/2024/02/IE-SOAR-800W-Gen2-DEC-2025.pdf) [Đ], [tài liệu kỹ thuật IE-SOAR](https://www.intelligent-energy.com/wp-content/uploads/2024/02/IE-SOAR-Techical-Brochure-digital.pdf) [Đ], [Aerostak](https://www.unmannedsystemstechnology.com/wp-content/uploads/2022/09/H3D_Brochure_AEROSTAK_compressed.pdf) [Đ], [Grob G109, ICAS 2018](https://www.icas.org/icas_archive/ICAS2018/data/papers/ICAS2018_0864_paper.pdf) [P, N bài 1].

## 2. Phương pháp thông thường để so sánh (thuần bám quỹ đạo)

| | Phương pháp | Bài | Xử lý giới hạn | Mức đọc |
|---|---|---|---|---|
| B1 | Dẫn đường L1 (+ TECS cho độ cao, tốc độ) | Park, Deyst, How, JGCD 30(6), 2007, doi:10.2514/1.28957 (bài 156) | cắt lệnh nghiêng | [C]; luật điều khiển đã đối chiếu với code ArduPilot |
| B2 | Bám đường tối ưu có bộ quan sát gió | Yang và cs., IEEE TCST 29(3), 2021, doi:10.1109/TCST.2020.2980727 (bài 67) | không có, phải cắt lệnh bên ngoài | [Đ] |
| B3 | Bão hòa lồng nhau, có xét giới hạn đầu vào | Beard, Ferrin, Humpherys, IEEE TCST 22(6), 2014, doi:10.1109/TCST.2014.2303787 (bài 91) | giới hạn góc nghiêng và góc leo nằm trong chứng minh | [C]; đã đọc bản hội nghị ACC 2011 |
| B4 | NMPC có ràng buộc góc và tốc độ cánh lái | Reinhardt, Gros, Johansen, CCTA 2023 (bài 98) | ràng buộc trực tiếp | [N]; **bài hội nghị**, cần bài tạp chí làm mốc |

- B1 đơn giản và phổ biến; B4 là đối thủ mạnh, biết giới hạn.
- Thay thế được cho B2: Lu và cs., Chinese J. Aeronautics 37(2), 2024, doi:10.1016/j.cja.2023.09.020 [Đ gần hết], backstepping trên chính Aerosonde 6 bậc tự do.
- **So công bằng:** cùng mô hình, giới hạn, chuỗi gió, thông tin gió, cách chia nguồn, công sức chỉnh; B1–B3 cùng vòng trong. B4 chạy thêm bản ra lệnh góc nghiêng/góc chúc để tách lợi ích của dự đoán. Bộ giải NMPC thất bại thì tính là thất bại.

**Cần tải:** hai bài [C] ở trên, và
- Zhao và cs., IEEE TAES 60(5), 2024, doi:10.1109/TAES.2024.3402656 (bài 155): bám quỹ đạo khi đầu vào bão hòa. **Đọc trước khi chốt**, có thể thay một phương pháp trong bảng.
- Gavilan, Vazquez, Camacho, IEEE TAES 51(3), 2015, doi:10.1109/TAES.2015.140153 (bài 157) và Kang, Hedrick, IEEE TCST 17(5), 2009, doi:10.1109/TCST.2008.2004878 (bài 123): mốc tạp chí cho B4.

## 3. Đường bay để thử

Tính cho 24 m/s; đổi tốc độ V thì nhân bán kính với (V/24)². Mỗi đường bay chạy ở gió trung bình 0, 4, 7, 10 m/s kèm gió rối.

| Đường bay | Nội dung | Dài | Chỗ khó |
|---|---|---|---|
| P1 Khảo sát | 10 dải × 1,8 km, cách 80 m, bay ở 150 m rồi 230 m; thứ tự dải 1, 6, 2, 7, 3, 8, 4, 9, 5, 10; rẽ R 200/160 m | ≈ 46 km, 33 phút | 9 lần quay đầu 180° mỗi lượt, có gió ngang dải |
| P2 Dọc tuyến | 12 điểm, bẻ góc 30–60°, cao 80–130 m | ≈ 40,5 km, 28 phút | rẽ hai hướng liên tiếp, vừa rẽ vừa đổi độ cao |
| P3 Giao hàng khứ hồi | 120 m → 300 m → 120 m → thả ở 80 m rồi quay về | ≈ 54 km, 38 phút | leo 180 m với khoảng 1,4 m/s, quay đầu ở độ cao thấp |
| P4 Bay vòng quan sát | R 245, 325, 165 m, mỗi bán kính 15 vòng | ≈ 69 km, 51 phút | đổi R 325 → 165 m; góc nghiêng dao động theo gió |

Tọa độ (Bắc, Đông, cao) [m]:
- **P1:** dải k = 1…10 ở Đông = 80(k − 1), Bắc 0 → 1800.
- **P2:** (0,0,80) → (5000,0,80) → (8000,1700,80) → (12000,1700,120) → (13500,3200,120) → (16500,3200,80) → (18000,5800,80) → (18000,9800,80) → (20500,12300,130) → (24500,12300,130) → (27500,14000,80) → (32500,14000,80); R = 200 m.
- **P3:** (0,0,120) → (4000,0,120) → (9000,3000,300) → (15000,3000,300) → (20000,6000,120) → (24000,6000,120) → (25500,6000,80), quay 180° R = 200 m rồi về; chỉ leo/hạ trong 3 km sát đoạn 300 m.
- **P4:** tâm (0,0); cao 120, 150, 120 m.

Căn cứ thật: P1 theo khảo sát bằng ScanEagle ở 25 m/s, 10 dải × 1,8 km, cách 72 m (Hodgson và cs., PLOS ONE 2013, doi:10.1371/journal.pone.0079556 [P]). P4 phóng theo bán kính thử của bài 67 [Đ]. Độ cao P3 theo Zipline [P], chiều dài P2 theo chuyến khảo sát đường ống của Event 38 [P]. **Tọa độ, góc bẻ của P2 và địa hình của P3 là nhóm tự đặt.** Nên có thêm P5: đường bay rẽ gắt để thử tới giới hạn.

## 4. Tự đổi quỹ đạo (đóng góp chính, một model AI)

**Quỹ đạo sửa bằng 6 số**, tất cả bằng 0 là đúng quỹ đạo người đặt: bán kính rẽ, điểm bắt đầu rẽ, độ dài đoạn vào nghiêng, tốc độ leo, điểm bắt đầu leo, thay đổi tốc độ (tăng hoặc giảm). Phần sửa giảm dần về 0 nên máy bay tự trở lại quỹ đạo gốc.

| | 1. AI đoán kết cục, mình chọn | 2. AI sửa thẳng quỹ đạo | 3. Vật lý + AI đoán theo thời gian, mình chọn (đề xuất) |
|---|---|---|---|
| AI cho ra | mức dư nhỏ nhất với từng giới hạn | 6 số sửa quỹ đạo | mức dư với từng giới hạn **theo thời gian**, kèm mức thận trọng |
| Ai đổi quỹ đạo | thuật toán của nhóm | AI | thuật toán của nhóm |
| Giải thích được vì sao đổi | có | khó | rõ nhất: giới hạn nào, khi nào |
| Rủi ro chính | thuật toán lợi dụng chỗ AI đoán sai | vẫn chạm giới hạn mà không biết trước | nhiều code hơn |
| Mới so với các bài đã đọc | vừa | thấp | cao nhất |

**Quy tắc chọn:** (1) quỹ đạo gốc an toàn thì giữ nguyên; (2) không thì chọn cách sửa ít nhất trong các cách được đoán là an toàn; (3) chỉ đổi khi lợi rõ, để không đổi vì nhiễu gió mà đổi quỹ đạo không chữa được; (4) không cách nào an toàn thì dùng quy tắc cố định đã chỉnh và ghi nhận.

**Đầu vào:** trạng thái bay, cánh lái, ga, nguồn, gió ước lượng, quỹ đạo 30–40 s sắp tới. Không dùng gió tương lai.

**Lưu ý hình học:** rẽ 90° ở 25 m/s, không gió, phải bắt đầu trước góc 64 m nếu nghiêng 45°, 110 m nếu nghiêng 30°. Bắt đầu trước 20 m thì phải nghiêng khoảng 72°.

**Bài gần nhất:** Quad-LCD, arXiv:2505.10228 [Đ] (AI đoán sai số bám khi lập quỹ đạo quadrotor); Iscan, Temiz, arXiv:2606.01397 [Đ] (học cách chỉnh lệnh cho UAV cánh bằng, chọn từ 7 mức có sẵn); ORACLE, arXiv:2201.03254 [Đ] (đoán rồi chọn, để tránh vật cản); Lim và cs., doi:10.1109/SMC53992.2023.10394046 [Đ] (đoán khoảng cách tới giới hạn tốt hơn phân loại an toàn/không). Trong các bài đã đọc, chưa bài nào gộp UAV cánh bằng 6 bậc tự do, giới hạn cánh lái, nguồn lai ba thành phần, gió và đổi quỹ đạo dự đoán.

**Huấn luyện:** nhiều bối cảnh giả định dài vài chục giây, đề xuất khoảng 30 % khó, 40 % sát ranh giới, 30 % dễ; trạng thái đầu lấy từ giữa các chuyến bay. Mỗi bối cảnh bay cả quỹ đạo gốc và các cách sửa trên cùng chuỗi gió. Chia tập theo bối cảnh và chuỗi gió. Huấn luyện tới khi xác lập, có đường học.

**Phải thắng được:** quỹ đạo gốc; quy tắc rẽ sớm cố định đã chỉnh; chỉ dùng phần vật lý, không AI; mô hình hồi quy đơn giản; mô phỏng rút gọn chạy trực tiếp khi bay.

## 5. Thứ tự làm

| Bước | Việc | Dừng lại xem nếu |
|---|---|---|
| 1 | Đổi bộ linh kiện, cài EMS đã công bố | bay bằng hoặc rẽ vừa vẫn sát giới hạn |
| 2 | Cài đường bay P1–P5; tính cả lần bay thất bại | |
| 3 | Cài B1–B4, tăng dần độ khó | các phương pháp không hại gì khi gặp giới hạn: phải sửa luận điểm |
| 4 | Thử giới hạn trên: mô phỏng hết các cách sửa quỹ đạo cho khoảng 200 tình huống | cách tốt nhất chỉ hơn quy tắc cố định chút ít: AI không giúp được |
| 5 | Quy tắc chọn chỉ dùng vật lý, rồi thêm AI phương án 1, rồi 3 | AI không hơn mô hình đơn giản |
| 6 | Thử trên các chuyến bay dài, tắt từng phần để so | |

## 6. Cần trưởng nhóm chốt

1. Bộ linh kiện (đề xuất A, kèm B).
2. Phương pháp so sánh (đề xuất B1–B4, chốt sau khi đọc các bài cần tải).
3. Đường bay (đề xuất P1–P4, thêm P5).
4. Cách đổi quỹ đạo (đề xuất phương án 3).
5. Được lệch quỹ đạo gốc tối đa bao nhiêu mét; được cắt góc hay phải bay đúng qua điểm; được đến trễ không.
