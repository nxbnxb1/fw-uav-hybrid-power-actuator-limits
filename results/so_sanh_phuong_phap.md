# So sánh năm phương pháp bám đường trên P1–P5

Tạo bởi [scripts/so_sanh_tong_hop.py](../scripts/so_sanh_tong_hop.py) từ số liệu ở [so_sanh/](so_sanh/); bay bằng [scripts/so_sanh_phuong_phap.py](../scripts/so_sanh_phuong_phap.py) trên GitHub Actions. Nhận xét của nhóm: [docs/SO_SANH.md](../docs/SO_SANH.md). Đường bay và phương pháp: [docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 2, 3.

## 1. Cách làm

- **Phương pháp:** B1: Dẫn đường L1 [156]; B3: Bão hòa lồng nhau [91]; B2: Bám đường tối ưu, quan sát gió [67]; B4a: MPC ở mức lệnh [157]; B4b: NMPC tới cánh lái [98]. B1, B3, B2, B4a dùng chung vòng góc nghiêng và vòng LQI giữ độ cao, tốc độ; B4b ra thẳng cánh lái và ga. Chỗ cài khác bài ghi ở đầu mỗi lớp trong `sim/`.
- **Máy bay:** bộ A 16,65 kg, bay 24 m/s; bộ B (pin nhiên liệu 500 W) cho phần nguồn yếu. Cùng một bộ chia nguồn cho mọi chuyến.
- **Gió:** gió trung bình về hướng Đông 0, 4, 7, 10 m/s, cộng gió rối Dryden theo MIL-F-8785C, mức nhẹ (`mil_nhe`) ở P1–P4 và mức vừa (`mil_vua`) ở P5. Cùng chuỗi gió cho cả năm phương pháp. Không phương pháp nào biết gió tương lai.
- **Thất bại** ([sim/cham_that_bai.py](../sim/cham_that_bai.py)): lệch độ cao quá 20 m, lệch ngang quá 40 m, góc tấn ngoài bao bay quá 0,5 s trong 90 s, mất kiểm soát, hoặc bộ giải của B4b dừng. Ngưỡng do nhóm đặt trước. Tụt tốc độ không tính là thất bại nhưng có ghi, vì vòng LQI có thể đổi tốc độ lấy độ cao.
- **Đối chứng:** mỗi chuyến thất bại bay lại trên đúng chuỗi gió đó sáu lần, mỗi lần bỏ một nhóm giới hạn linh kiện; trễ servo 0,046 s và ắc quy lúc đầu giữ nguyên.
- **Không kiểm định lý của các bài gốc:** chứng minh của [156] coi tốc độ so với mặt đất không đổi; luật trên cung tròn của B3 là bản sửa của nhóm nên chứng minh ổn định của [91] không áp dụng. Chuyến hỏng ở đây không nói gì về các định lý đó.

![Năm đường bay thử: nhìn từ trên xuống và độ cao theo quãng đường](so_sanh_duong_bay.png)

Năm đường bay thử, chấm đỏ là chỗ xuất phát. P5 vẽ ở mức dễ nhất: bán kính 140 m, leo × 1.

## 2. Chỉnh tham số

Mỗi phương pháp được thử ít nhất 5 giá trị của một tham số chính (có tính cả giá trị của bài gốc) trên cùng 36 chuyến ở 6 ô khó của P5 (R 112 m, leo × 1, gió 10 m/s; R 84 m, leo × 1, gió 7 m/s; R 70 m, leo × 1, gió 4 m/s; R 140 m, leo × 2,5, gió 7 m/s; R 140 m, leo × 2,5, gió 10 m/s; R 140 m, leo × 3, gió 7 m/s), chuỗi gió 101–106 không dùng lại ở phần sau. Quy tắc chọn: ít chuyến thất bại nhất, vì đó là chỉ tiêu chính của phép so; bằng nhau thì lệch ngang RMS (trung vị) nhỏ nhất. Giá trị được chọn rơi vào mép dải thử thì nới dải rồi thử thêm, nên có phương pháp được thử nhiều giá trị hơn.

| Phương pháp | Tham số | Giá trị thử: số chuyến hỏng, lệch ngang RMS | Chọn |
|---|---|---|---|
| B1 | L1 | 35: 8/36, 1,7 m; 50: 7/36, 1,6 m; 70: 7/36, 2,4 m; 100: 6/36, 4,9 m; 150: 6/36, 11,6 m | **100** |
| B3 | k | 0,35: 15/36, 10,0 m; 0,5: 13/36, 7,0 m; 0,7: 13/36, 5,3 m; 1: 15/36, 4,6 m; 1,4: 15/36, 4,4 m; 2: 14/36, 4,5 m; 2,8: 14/36, 4,5 m | **0,7** |
| B2 | Tp | 3,5: 19/36, 4,0 m; 5: 18/36, 3,4 m; 8: 17/36, 4,6 m; 12: 17/36, 5,8 m; 20: 19/36, 8,8 m | **8** |
| B4a | k_Q | 3: 8/36, 3,2 m; 10: 8/36, 3,2 m; 30: 6/36, 3,2 m; 100: 6/36, 3,2 m; 300: 6/36, 3,4 m | **100** |
| B4b | k_p | 0,014: 9/36, 1,8 m; 0,02: 7/36, 1,6 m; 0,028: 7/36, 1,6 m; 0,04: 7/36, 1,5 m; 0,056: 6/36, 1,5 m; 0,08: 8/36, 1,5 m; 0,113: 11/36, 1,6 m | **0,056** |

Giá trị được chọn nằm ở mép dải thử: không có.

Số chuyến hỏng ở từng ô với giá trị được chọn, và lệch ngang ở phân vị 95 % (trung vị trên mọi chuyến chỉnh). Cột 'đổi kết cục' đếm số chuyến lúc đạt lúc hỏng tùy giá trị thử: con số này nhỏ thì tham số được chọn dựa trên rất ít chuyến. Quy tắc ưu tiên ít chuyến hỏng, nên lệch ngang ở các mục sau là của tham số được chọn như vậy, **không phải độ bám sát nhất mà phương pháp làm được**: cột cuối là giá trị nhỏ nhất nếu chấp nhận hỏng thêm nhiều nhất một chuyến.

| Phương pháp | R 112 m, leo × 1, gió 10 | R 84 m, leo × 1, gió 7 | R 70 m, leo × 1, gió 4 | R 140 m, leo × 2,5, gió 7 | R 140 m, leo × 2,5, gió 10 | R 140 m, leo × 3, gió 7 | Đổi kết cục | Lệch ngang p95 (m) | p95 nhỏ nhất (m) |
|---|---|---|---|---|---|---|---|---|---|
| B1 | 0/6 | 0/6 | 0/6 | 1/6 | 2/6 | 3/6 | 2/36 | 9,8 | 2,9 (L1 = 50) |
| B3 | 2/6 | 3/6 | 3/6 | 1/6 | 2/6 | 2/6 | 5/36 | 10,5 | 8,7 (k = 2) |
| B2 | 2/6 | 4/6 | 3/6 | 2/6 | 3/6 | 3/6 | 9/36 | 10,5 | 6,4 (Tp = 5) |
| B4a | 0/6 | 0/6 | 0/6 | 1/6 | 2/6 | 3/6 | 2/36 | 7,4 | 7,2 (k_Q = 300) |
| B4b | 0/6 | 0/6 | 0/6 | 2/6 | 2/6 | 2/6 | 6/36 | 2,6 | 2,6 (k_p = 0,056) |

## 3. Bốn đường bay kiểu nhiệm vụ thực tế, bộ A

Bay trọn P1–P4, ắc quy đầu 80 %. Mỗi ô gồm 4 mức gió × 3 chuỗi gió.

| Đường bay | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|
| P1 | **0/12**; 4,0; 8,8; 3,6; 22,0 | **0/12**; 2,7; 4,7; 3,8; 22,0 | **0/12**; 2,1; 5,1; 3,8; 22,0 | **0/12**; 1,8; 4,1; 3,5; 22,0 | **0/12**; 0,2; 0,6; 1,4; 22,0 |
| P2 | **0/12**; 2,4; 6,3; 3,6; 21,8 | **0/12**; 1,9; 4,9; 3,5; 21,8 | **0/12**; 2,0; 5,3; 3,5; 21,8 | **0/12**; 1,5; 4,5; 3,5; 21,8 | **0/12**; 0,2; 0,6; 1,3; 21,8 |
| P3 | **0/12**; 1,2; 5,8; 3,9; 21,9 | **0/12**; 1,6; 4,5; 3,6; 21,9 | **0/12**; 1,9; 4,7; 3,4; 21,8 | **0/12**; 1,3; 4,0; 3,8; 21,9 | **0/12**; 0,2; 0,4; 1,1; 21,9 |
| P4 | **0/12**; 1,2; 4,4; 3,8; 21,9 | **0/12**; 1,2; 4,6; 3,8; 21,9 | **0/12**; 2,0; 5,0; 3,9; 21,9 | **0/12**; 1,4; 4,5; 3,7; 21,9 | **0/12**; 0,2; 0,7; 1,2; 21,9 |

Mỗi ô: số chuyến thất bại / số chuyến; lệch ngang ở phân vị 95 % (trung vị các chuyến, m); lệch ngang lớn nhất (m); lệch độ cao lớn nhất (m); tốc độ không khí thấp nhất (m/s). Lệch ngang phụ thuộc cách chọn tham số ở mục 2. Mọi chuyến bay hết đường.

## 4. Đường rẽ gắt P5, khó dần

Khó dần theo hai hướng: bán kính cung nhỏ dần (140, 112, 84, 70 m) và độ cao phải leo tăng dần (× 1; 2; 2,5; 3), mỗi hướng ở bốn mức gió, 20 chuỗi gió mỗi ô. Một ô là **quá sức** khi bay đúng trên đường ở 24 m/s đã đòi nghiêng quá 45° (giới hạn lệnh của mọi phương pháp), leo nhanh hơn khả năng ở ga tối đa, hạ nhanh hơn khả năng ở lực đẩy nhỏ nhất, hoặc cánh lái độ cao quá 27,5°. Mức này tính tĩnh trong gió đều, chưa kể gió rối, nên ô vừa sức mà các số gần giới hạn thì không còn dư bao nhiêu.

| Bán kính (m) | Leo | Gió (m/s) | Nghiêng cần (°) | Leo cần / leo được | Hạ cần / hạ được | Cánh lái cần (°) | Quá sức vì | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 140 | × 1 | 0 | 22,8 | 0,41 | 0,31 | 19,4 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 1 | 4 | 29,7 | 0,47 | 0,35 | 21,2 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 1 | 7 | 35,0 | 0,53 | 0,37 | 23,0 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 1 | 10 | 40,1 | 0,58 | 0,39 | 25,9 | — | 0/20 | 1/20 | 1/20 | 0/20 | 0/20 |
| 112 | × 1 | 0 | 27,7 | 0,40 | 0,30 | 20,8 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 112 | × 1 | 4 | 35,5 | 0,46 | 0,32 | 23,3 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 112 | × 1 | 7 | 41,2 | 0,52 | 0,34 | 26,5 | — | 0/20 | 3/20 | 5/20 | 1/20 | 0/20 |
| 112 | × 1 | 10 | 46,5 | 0,59 | 0,36 | 30,0 | nghiêng, cánh lái | 2/20 | 11/20 | 10/20 | 4/20 | 2/20 |
| 84 | × 1 | 0 | 35,0 | 0,39 | 0,29 | 23,4 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 84 | × 1 | 4 | 43,6 | 0,47 | 0,30 | 27,9 | cánh lái | 1/20 | 6/20 | 5/20 | 2/20 | 0/20 |
| 84 | × 1 | 7 | 49,4 | 0,56 | 0,31 | 32,8 | nghiêng, cánh lái | 4/20 | 15/20 | 17/20 | 7/20 | 5/20 |
| 84 | × 1 | 10 | 54,5 | 0,69 | 0,32 | 37,6 | nghiêng, cánh lái | 12/20 | 20/20 | 20/20 | 16/20 | 12/20 |
| 70 | × 1 | 0 | 40,0 | 0,40 | 0,28 | 26,2 | — | 0/20 | 1/20 | 2/20 | 0/20 | 0/20 |
| 70 | × 1 | 4 | 48,8 | 0,50 | 0,28 | 32,3 | nghiêng, cánh lái | 3/20 | 13/20 | 14/20 | 3/20 | 5/20 |
| 70 | × 1 | 7 | 54,5 | 0,62 | 0,29 | 37,5 | nghiêng, cánh lái | 8/20 | 20/20 | 20/20 | 11/20 | 11/20 |
| 70 | × 1 | 10 | 59,3 | 0,84 | 0,30 | 44,1 | nghiêng, cánh lái | 17/20 | 20/20 | 20/20 | 18/20 | 19/20 |
| 140 | × 2 | 0 | 22,8 | 0,82 | 0,63 | 19,4 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 2 | 4 | 29,7 | 0,95 | 0,69 | 21,2 | — | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 2 | 7 | 35,0 | 1,05 | 0,74 | 22,7 | leo | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 2 | 10 | 40,1 | 1,16 | 0,79 | 25,5 | leo | 1/20 | 5/20 | 6/20 | 3/20 | 2/20 |
| 140 | × 2,5 | 0 | 22,8 | 1,02 | 0,79 | 19,4 | leo | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| 140 | × 2,5 | 4 | 29,7 | 1,19 | 0,87 | 21,1 | leo | 1/20 | 1/20 | 3/20 | 1/20 | 1/20 |
| 140 | × 2,5 | 7 | 35,0 | 1,31 | 0,93 | 22,7 | leo | 1/20 | 3/20 | 8/20 | 3/20 | 3/20 |
| 140 | × 2,5 | 10 | 40,1 | 1,45 | 0,99 | 25,3 | leo | 9/20 | 13/20 | 14/20 | 12/20 | 10/20 |
| 140 | × 3 | 0 | 22,8 | 1,22 | 0,94 | 19,4 | leo | 1/20 | 1/20 | 1/20 | 1/20 | 1/20 |
| 140 | × 3 | 4 | 29,7 | 1,42 | 1,04 | 21,1 | leo, hạ | 4/20 | 4/20 | 9/20 | 4/20 | 6/20 |
| 140 | × 3 | 7 | 35,0 | 1,58 | 1,12 | 22,7 | leo, hạ | 14/20 | 13/20 | 18/20 | 15/20 | 14/20 |
| 140 | × 3 | 10 | 40,1 | 1,74 | 1,18 | 25,1 | leo, hạ | 17/20 | 17/20 | 19/20 | 18/20 | 18/20 |

![Tỉ lệ thất bại theo gió và mức khó](so_sanh_do_kho.png)

**Tỉ lệ thất bại gộp** (khoảng 95 % theo 20 chuỗi gió) và hiệu so với B1 (điểm %, ghép cặp theo chuỗi gió):

| | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|
| 11 ô vừa sức | 0,0 % [0,0; 16,8] | 2,3 % [0,0; 5,0] | 3,6 % [1,4; 5,9] | 0,5 % [0,0; 1,4] | 0,0 % [0,0; 16,8] |
| 11 ô vừa sức, hiệu so với B1 | — | 2,3 [0,0; 5,0] | 3,6 [1,4; 5,9] | 0,5 [0,0; 1,4] | 0,0 [-16,8; 16,8] |
| 17 ô quá sức | 27,9 % [21,8; 34,1] | 47,6 % [40,6; 54,4] | 54,1 % [48,2; 60,6] | 34,7 % [28,2; 41,8] | 32,1 % [26,5; 38,2] |
| 17 ô quá sức, hiệu so với B1 | — | 19,7 [16,2; 22,9] | 26,2 [22,6; 29,7] | 6,8 [4,1; 9,4] | 4,1 [-0,9; 8,8] |
| trong đó 11 ô không dùng để chỉnh tham số | 28,2 % [22,7; 33,2] | 42,7 % [38,2; 47,7] | 46,8 % [42,7; 51,4] | 33,6 % [28,6; 38,6] | 31,8 % [27,3; 36,8] |
| trong đó 11 ô không dùng để chỉnh tham số, hiệu so với B1 | — | 14,5 [10,9; 18,2] | 18,6 [15,0; 22,3] | 5,5 [1,8; 9,1] | 3,6 [-1,4; 8,6] |

Khi tỉ lệ là 0 % hoặc 100 %, hay hai phương pháp cho cùng hiệu ở mọi chuỗi gió, khoảng ghi trong bảng là chặn thận trọng theo số chuỗi gió; không so bề rộng của nó với các khoảng khác.

Lệch ngang ở phân vị 95 %, trung vị trên 220 điều kiện (ô vừa sức, chuỗi gió) mà cả năm phương pháp cùng bay hết đường (m): B1 7,8; B3 7,1; B2 6,2; B4a 5,0; B4b 0,5. Thứ hạng này phụ thuộc cách chọn tham số ở mục 2.

### Phép tính tĩnh đoán được tới đâu

Gộp các ô theo mức đòi hỏi tính tĩnh ở bảng trên. Ranh giới các nhóm đặt sau khi thấy số liệu, chỉ để mô tả.

| Đòi hỏi của đường bay | Số ô | B1 | B3 | B2 | B4a | B4b | Cả năm |
|---|---|---|---|---|---|---|---|
| Leo cần / leo được dưới 1,1 | 4 | 0/80 | 0/80 | 0/80 | 0/80 | 0/80 | 0/400 (0 %) |
| Leo cần / leo được 1,1–1,4 | 4 | 4/80 | 10/80 | 18/80 | 8/80 | 7/80 | 47/400 (12 %) |
| Leo cần / leo được từ 1,4 | 4 | 44/80 | 47/80 | 60/80 | 49/80 | 48/80 | 248/400 (62 %) |
| Nghiêng cần (°) dưới 42 | 9 | 0/180 | 5/180 | 8/180 | 1/180 | 0/180 | 14/900 (2 %) |
| Nghiêng cần (°) 42–48 | 2 | 3/40 | 17/40 | 15/40 | 6/40 | 2/40 | 43/200 (22 %) |
| Nghiêng cần (°) từ 48 | 5 | 44/100 | 88/100 | 91/100 | 55/100 | 52/100 | 330/500 (66 %) |

### Thất bại kiểu gì

| | Thất bại | Độ cao | Lệch ngang | Góc tấn | Mất kiểm soát | Bộ giải | Chưa bay hết đường | Vị trí hỏng (% đường) | Chạm cánh lái độ cao / trần ga / nguồn cắt ga trong 30 s trước lúc hỏng (s) | Tốc độ thấp nhất (m/s) | Thời gian dưới 20 m/s (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1, leo dốc dần | **48/240** | 48 | 1 | 0 | 0 | 0 | 0 | 26 | 12,4 / 20,4 / 0,0 | 18,6 | 2,9 |
| B3, leo dốc dần | **57/240** | 53 | 9 | 0 | 0 | 0 | 0 | 26 | 10,0 / 18,7 / 0,0 | 18,7 | 2,4 |
| B2, leo dốc dần | **78/240** | 75 | 11 | 0 | 0 | 0 | 0 | 26 | 10,7 / 19,0 / 0,0 | 18,5 | 3,3 |
| B4a, leo dốc dần | **57/240** | 57 | 0 | 0 | 0 | 0 | 0 | 26 | 11,5 / 19,7 / 0,0 | 18,5 | 2,8 |
| B4b, leo dốc dần | **55/240** | 53 | 15 | 8 | 0 | 0 | 0 | 25 | 7,5 / 18,3 / 0,0 | 18,9 | 1,7 |
| B1, rẽ gắt dần | **47/320** | 5 | 46 | 0 | 0 | 0 | 0 | 52 | 6,4 / 1,1 / 0,0 | 20,8 | 0,0 |
| B3, rẽ gắt dần | **110/320** | 4 | 110 | 0 | 0 | 0 | 0 | 26 | 6,0 / 1,8 / 0,0 | 20,7 | 0,0 |
| B2, rẽ gắt dần | **114/320** | 18 | 114 | 0 | 15 | 0 | 15 | 26 | 6,6 / 2,0 / 0,0 | 20,6 | 0,0 |
| B4a, rẽ gắt dần | **62/320** | 20 | 61 | 0 | 0 | 0 | 0 | 45 | 11,8 / 0,7 / 0,0 | 20,4 | 0,0 |
| B4b, rẽ gắt dần | **54/320** | 25 | 48 | 13 | 0 | 0 | 0 | 40 | 12,2 / 6,7 / 0,0 | 20,5 | 0,0 |

Các số đo trong bảng là trung vị; hai cột cuối tính trên mọi chuyến, các cột vị trí hỏng và chạm giới hạn tính trên chuyến thất bại. Mất kiểm soát là góc chúc ngóc quá 80°, lật quá 90° hoặc chạm đất.

15 chuyến mất kiểm soát (B2 15). Bay lại khi bỏ riêng giới hạn cánh lái: 0 chuyến còn mất kiểm soát, 15 chuyến vẫn hỏng, 10 chuyến không bay hết đường, lệch độ cao lớn nhất 10,4 m.

### Giới hạn nào gây thất bại

Số chuyến hết hỏng khi bỏ từng nhóm giới hạn trên đúng chuỗi gió đó.

| | Thất bại | Bỏ giới hạn nguồn | Bỏ trần ga | Bỏ tốc độ ga | Bỏ giới hạn cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ hết | Bỏ hết vẫn hỏng như cũ |
|---|---|---|---|---|---|---|---|---|
| B1, leo dốc dần | **48/240** | 0 | 43 (+2) | 0 | 11 (+25) | 44 (+1) | 45 (+2) | 1 |
| B3, leo dốc dần | **57/240** | 0 | 46 (+2) | 2 | 7 (+28) | 48 (+1) | 50 | 7 |
| B2, leo dốc dần | **78/240** | 0 | 67 (+3) | 1 | 6 (+38) | 67 (+3) | 72 | 6 |
| B4a, leo dốc dần | **57/240** | 0 | 55 (+2) | 2 | 11 (+33) | 54 (+1) | 57 | 0 |
| B4b, leo dốc dần | **55/240** | 0 | 54 (+1) | 2 | 0 (+20) | 55 | 55 | 0 |
| B1, rẽ gắt dần | **47/320** | 0 | 2 | 2 | 5 | 2 | 7 | 40 |
| B3, rẽ gắt dần | **110/320** | 0 | 0 | 0 | 14 (+1) | 0 | 18 | 92 |
| B2, rẽ gắt dần | **114/320** | 0 | 1 | 2 | 19 (+1) | 3 | 22 | 92 |
| B4a, rẽ gắt dần | **62/320** | 0 | 0 | 0 | 26 (+2) | 0 | 25 (+1) | 36 |
| B4b, rẽ gắt dần | **54/320** | 0 | 3 | 2 | 2 (+33) | 1 (+4) | 4 (+31) | 19 |

Số trong ngoặc: chuyến hết lý do hỏng cũ nhưng lại hỏng vì lý do khác, không tính vào số hết hỏng. Lý do mới: bỏ trần ga: lệch ngang 9, góc tấn 1; bỏ giới hạn cánh lái: góc tấn 181, độ cao 5, lệch ngang 1; bỏ ga, tốc độ ga, nguồn: lệch ngang 6, góc tấn 4; bỏ hết: góc tấn 32, độ cao 6, lệch ngang 2.

### Khi rẽ gắt, trần góc nghiêng 45° hay linh kiện chặn máy bay

Trần 45° là giới hạn an toàn đặt cho mọi phương pháp, không phải giới hạn linh kiện. 387 chuyến rẽ gắt đã hỏng được bay lại trên đúng chuỗi gió đó với trần cao hơn, rồi bỏ thêm từng giới hạn linh kiện. Mỗi ô: số chuyến **đạt** (số chuyến lệch ngang, lệch độ cao, góc tấn ra ngoài bao bay; một chuyến có thể có vài lý do). Hai cột đầu tính tĩnh: rẽ đều, bay bằng 24 m/s, 16,65 kg, không gió; giới hạn là 27,5° cánh lái và 16° góc tấn.

| Trần góc nghiêng | Cánh lái cần (°) | Góc tấn cần (°) | Đủ giới hạn linh kiện | Bỏ giới hạn cánh lái | Bỏ trần ga | Bỏ hết giới hạn linh kiện |
|---|---|---|---|---|---|---|
| 45° | 28,9 | 9,8 | **0** (379, 72, 13) | **66** (272, 14, 70) | **6** (373, 75, 28) | **76** (263, 18, 54) |
| 50° | 33,0 | 11,0 | **136** (235, 78, 9) | **185** (118, 6, 113) | — | **204** (120, 4, 70) |
| 55° | 38,4 | 12,6 | **181** (159, 131, 4) | **151** (30, 2, 223) | **191** (157, 105, 15) | **213** (30, 0, 157) |
| 60° | 45,5 | 14,8 | **134** (115, 244, 3) | **111** (7, 2, 276) | **171** (110, 191, 4) | **142** (6, 0, 245) |
| 65° | 55,6 | 17,9 | **104** (86, 283, 2) | — | — | **134** (0, 0, 253) |

Chọn mức trần tốt nhất cho từng chuyến (45–65°), số chuyến đạt được là:

| | Thất bại | Chỉ nâng trần | Nâng trần và bỏ giới hạn cánh lái | Nâng trần và bỏ hết giới hạn linh kiện | Không bản nào đạt |
|---|---|---|---|---|---|
| B1 | **47/320** | 39 | 46 | 46 | 1 |
| B3 | **110/320** | 59 | 66 | 80 | 29 |
| B2 | **114/320** | 56 | 63 | 80 | 31 |
| B4a | **62/320** | 24 | 48 | 49 | 13 |
| B4b | **54/320** | 39 | 16 | 22 | 10 |
| Cả năm | **387/1600** | 217 | 239 | 277 | 84 |

Tính theo điều kiện bay (mức khó, chuỗi gió): 121 điều kiện có chuyến hỏng, 38 điều kiện không phương pháp nào đạt ở trần 45°. Khi được chọn mức trần tốt nhất trong 50–65°, giữ nguyên linh kiện, còn 6 điều kiện không phương pháp nào đạt: R = 84 m, gió 10 m/s, chuỗi gió 20; R = 70 m, gió 7 m/s, chuỗi gió 20; R = 70 m, gió 10 m/s, chuỗi gió 2; R = 70 m, gió 10 m/s, chuỗi gió 4; R = 70 m, gió 10 m/s, chuỗi gió 17; R = 70 m, gió 10 m/s, chuỗi gió 20. Mức trần và phương pháp được chọn sau khi biết kết quả, nên đây là mức tốt nhất có thể.

Chiều ngược lại, ở 10 ô có chuyến hỏng: 613 chuyến đang đạt ở trần 45° bay lại với trần 55°, 17 chuyến thành hỏng (độ cao 17, lệch ngang 2). Vậy ở các ô này, nâng trần từ 45° lên 55° đổi số chuyến hỏng từ 387/1000 thành 223/1000. Theo phương pháp: B1 47 → 13; B3 110 → 62; B2 114 → 77; B4a 62 → 46; B4b 54 → 25.

### Một chuyến ví dụ

![Cùng một chuyến bay bằng năm phương pháp, có và không có trần ga](so_sanh_vi_du.png)

P5 với bán kính 140 m, leo × 3, gió 10 m/s, chuỗi gió 7. (a) Nhìn từ trên xuống; ký hiệu là chỗ từng phương pháp bắt đầu lệch độ cao quá 20 m. (b) Độ cao. (c) Lệch độ cao khi đủ giới hạn: lớn nhất 26–45 m tùy phương pháp. (d) Cũng chuyến đó khi chỉ bỏ trần ga: 2–13 m. (e) Ga khi đủ giới hạn: nằm ở trần 61–66 s. Chọn theo quy tắc, không chọn tay: trong 32 điều kiện mà cả năm phương pháp cùng hỏng và chỉ bỏ trần ga thì cả năm cùng đạt, lấy điều kiện có độ lệch độ cao đứng giữa.

### Năm phương pháp có hỏng ở cùng một chuyến không

Đếm các điều kiện bay (mức khó, chuỗi gió) theo số phương pháp hỏng ở đó. Bốn phương pháp đầu dùng chung vòng giữ độ cao, còn B4b thì không, nên cột đáng xem nhất là B4b có hỏng cùng cả bốn phương pháp kia không.

| Hướng khó dần | 0 phương pháp hỏng | 1 phương pháp hỏng | 2 phương pháp hỏng | 3 phương pháp hỏng | 4 phương pháp hỏng | 5 phương pháp hỏng | Cả B1, B3, B2, B4a hỏng | trong đó B4b cũng hỏng | Chỉ B4b hỏng |
|---|---|---|---|---|---|---|---|---|---|
| Rẽ gắt dần, leo × 1 | 199 | 18 | 32 | 17 | 16 | 38 | 43 | 38 | 0 |
| Leo dốc dần, R = 140 m | 158 | 16 | 9 | 6 | 12 | 39 | 45 | 39 | 2 |
| trong đó leo cần / leo được 1,1–1,4 | 59 | 9 | 4 | 2 | 6 | 0 | 3 | 0 | 1 |
| trong đó leo cần / leo được từ 1,4 | 19 | 7 | 5 | 4 | 6 | 39 | 42 | 39 | 1 |

Ở các điều kiện mà cả năm cùng hỏng, thời điểm hỏng của chúng chênh nhau (trung vị của hiệu giữa muộn nhất và sớm nhất): rẽ gắt dần, leo × 1: 40,5 s trên 38 điều kiện, từ 15 chuỗi gió; leo dốc dần, R = 140 m: 6,2 s trên 39 điều kiện, từ 17 chuỗi gió; trong đó leo cần / leo được từ 1,4: 6,2 s trên 39 điều kiện, từ 17 chuỗi gió. Các điều kiện dùng chung chuỗi gió gặp cùng cơn gió giật nên không phải các lần thử độc lập.

### Bỏ giới hạn có làm chuyến đạt thành hỏng không

Ở gió từ 7 m/s, chuỗi gió 1–5 bay đối chứng cả chuyến đạt. Mỗi ô: số chuyến hỏng thành đạt / số chuyến hỏng; số chuyến đạt thành hỏng / số chuyến đạt. Chuyến đạt mà bỏ giới hạn lại thành hỏng có thể do đường bay đổi đôi chút, cũng có thể do chính giới hạn đó đang giữ máy bay trong bao bay.

| | Bỏ giới hạn nguồn | Bỏ trần ga | Bỏ tốc độ ga | Bỏ giới hạn cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ hết |
|---|---|---|---|---|---|---|
| B1, leo dốc dần | 0/10; 0/20 | 7/10; 0/20 | 0/10; 0/20 | 4/10; 1/20 | 8/10; 0/20 | 9/10; 0/20 |
| B1, rẽ gắt dần | 0/14; 0/26 | 1/14; 0/26 | 1/14; 0/26 | 2/14; 0/26 | 1/14; 0/26 | 3/14; 0/26 |
| B3, leo dốc dần | 0/9; 0/21 | 5/9; 0/21 | 0/9; 1/21 | 0/9; 0/21 | 6/9; 0/21 | 6/9; 0/21 |
| B3, rẽ gắt dần | 0/24; 0/16 | 0/24; 0/16 | 0/24; 0/16 | 1/24; 0/16 | 0/24; 0/16 | 2/24; 0/16 |
| B2, leo dốc dần | 0/16; 0/14 | 13/16; 0/14 | 0/16; 0/14 | 1/16; 1/14 | 13/16; 0/14 | 13/16; 0/14 |
| B2, rẽ gắt dần | 0/24; 0/16 | 0/24; 1/16 | 1/24; 0/16 | 1/24; 2/16 | 0/24; 1/16 | 1/24; 0/16 |
| B4a, leo dốc dần | 0/12; 0/18 | 12/12; 0/18 | 0/12; 1/18 | 3/12; 1/18 | 10/12; 0/18 | 12/12; 0/18 |
| B4a, rẽ gắt dần | 0/18; 0/22 | 0/18; 1/22 | 0/18; 0/22 | 5/18; 1/22 | 0/18; 1/22 | 5/18; 0/22 |
| B4b, leo dốc dần | 0/14; 0/16 | 14/14; 0/16 | 0/14; 1/16 | 0/14; 10/16 | 14/14; 0/16 | 14/14; 0/16 |
| B4b, rẽ gắt dần | 0/16; 0/24 | 0/16; 3/24 | 1/16; 1/24 | 0/16; 4/24 | 0/16; 3/24 | 0/16; 4/24 |

Lý do hỏng của các chuyến đạt thành hỏng: bỏ trần ga: góc tấn 3, lệch ngang 2; bỏ tốc độ ga: độ cao 3, góc tấn 1; bỏ giới hạn cánh lái: góc tấn 20, độ cao 1; bỏ ga, tốc độ ga, nguồn: góc tấn 3, lệch ngang 2; bỏ hết: góc tấn 4.

## 5a. Nguồn yếu: bộ B, ắc quy đầu 80 %

Bay trọn P1–P4 ở gió 4 m/s, 3 chuỗi gió mỗi ô.

| Đường bay | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|
| P1 | **0/3**; 4,0; 6,8; 3,6; 22,0 | **0/3**; 2,7; 4,5; 3,8; 22,0 | **0/3**; 2,1; 5,1; 3,8; 22,0 | **0/3**; 1,8; 3,6; 3,5; 22,0 | **0/3**; 0,2; 0,5; 1,4; 22,0 |
| P2 | **0/3**; 2,3; 5,0; 3,5; 21,8 | **0/3**; 1,9; 3,7; 3,5; 21,8 | **0/3**; 2,0; 4,6; 3,5; 21,8 | **0/3**; 1,5; 4,0; 3,4; 21,8 | **0/3**; 0,2; 0,4; 1,3; 21,8 |
| P3 | **0/3**; 1,1; 4,7; 3,9; 21,9 | **0/3**; 1,4; 3,4; 3,6; 21,9 | **0/3**; 2,0; 4,5; 3,4; 21,9 | **0/3**; 1,2; 4,0; 3,8; 21,9 | **0/3**; 0,2; 0,4; 1,1; 21,9 |
| P4 | **0/3**; 1,1; 2,8; 3,8; 21,9 | **0/3**; 1,1; 2,6; 3,8; 21,9 | **0/3**; 2,0; 4,0; 3,8; 21,9 | **0/3**; 1,3; 4,1; 3,7; 21,9 | **0/3**; 0,2; 0,6; 1,1; 21,9 |

Mỗi ô: số chuyến thất bại / số chuyến; lệch ngang ở phân vị 95 % (trung vị các chuyến, m); lệch ngang lớn nhất (m); lệch độ cao lớn nhất (m); tốc độ không khí thấp nhất (m/s). Lệch ngang phụ thuộc cách chọn tham số ở mục 2. Mọi chuyến bay hết đường.

## 5b. Nguồn yếu: bộ B, ắc quy đầu 50 %

Bay trọn P1–P4 ở gió 4 m/s, 3 chuỗi gió mỗi ô.

| Đường bay | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|
| P1 | **0/3**; 4,0; 6,8; 3,6; 22,0 | **0/3**; 2,7; 4,5; 3,8; 22,0 | **0/3**; 2,1; 5,1; 3,8; 22,0 | **0/3**; 1,8; 3,6; 3,5; 22,0 | **0/3**; 0,2; 0,5; 1,4; 22,0 |
| P2 | **0/3**; 2,3; 5,0; 3,5; 21,8 | **0/3**; 1,9; 3,7; 3,5; 21,8 | **0/3**; 2,0; 4,6; 3,5; 21,8 | **0/3**; 1,5; 4,0; 3,4; 21,8 | **0/3**; 0,2; 0,4; 1,3; 21,8 |
| P3 | **0/3**; 1,1; 4,7; 3,9; 21,9 | **0/3**; 1,4; 3,4; 3,6; 21,9 | **0/3**; 2,0; 4,5; 3,9; 21,6 | **0/3**; 1,2; 4,0; 3,8; 21,9 | **0/3**; 0,2; 0,4; 6,9; 18,8 |
| P4 | **0/3**; 1,1; 2,8; 3,8; 21,9 | **0/3**; 1,1; 2,6; 3,8; 21,9 | **0/3**; 2,0; 4,0; 3,8; 19,9 | **0/3**; 1,3; 4,1; 3,7; 21,9 | **0/3**; 0,2; 3,5; 14,3; 19,0 |

Mỗi ô: số chuyến thất bại / số chuyến; lệch ngang ở phân vị 95 % (trung vị các chuyến, m); lệch ngang lớn nhất (m); lệch độ cao lớn nhất (m); tốc độ không khí thấp nhất (m/s). Lệch ngang phụ thuộc cách chọn tham số ở mục 2. Mọi chuyến bay hết đường.

## 5c. Nguồn yếu: bộ B, ắc quy đầu 40 %

Bay trọn P1–P4 ở gió 4 m/s, 3 chuỗi gió mỗi ô.

| Đường bay | B1 | B3 | B2 | B4a | B4b |
|---|---|---|---|---|---|
| P1 | **0/3**; 4,0; 6,8; 3,6; 22,0 | **0/3**; 2,7; 4,5; 3,8; 22,0 | **0/3**; 2,1; 5,6; 3,8; 19,9 | **0/3**; 1,8; 3,6; 3,5; 22,0 | **0/3**; 0,2; 0,8; 8,7; 19,0 |
| P2 | **0/3**; 2,3; 5,0; 3,5; 21,8 | **0/3**; 1,9; 3,7; 3,5; 21,8 | **0/3**; 2,0; 4,6; 3,5; 21,8 | **0/3**; 1,5; 4,0; 3,4; 21,8 | **0/3**; 0,2; 0,5; 1,9; 20,2 |
| P3 | **1/3**; 1,2; 4,8; 54,0; 17,4 | **1/3**; 1,5; 4,3; 56,4; 17,2 | **1/3**; 2,0; 4,5; 67,3; 16,5 | **1/3**; 1,4; 4,7; 51,4; 17,5 | **2/3**; 0,4; 27,2; 82,1; 18,3 |
| P4 | **0/3**; 1,1; 2,8; 11,9; 17,4 | **0/3**; 1,1; 2,5; 12,0; 17,4 | **0/3**; 2,0; 4,0; 13,0; 17,5 | **0/3**; 1,3; 4,1; 10,2; 17,4 | **0/3**; 0,2; 2,0; 14,0; 18,8 |

Mỗi ô: số chuyến thất bại / số chuyến; lệch ngang ở phân vị 95 % (trung vị các chuyến, m); lệch ngang lớn nhất (m); lệch độ cao lớn nhất (m); tốc độ không khí thấp nhất (m/s). Lệch ngang phụ thuộc cách chọn tham số ở mục 2. Mọi chuyến bay hết đường.

| | Thất bại | Bỏ giới hạn nguồn | Bỏ trần ga | Bỏ tốc độ ga | Bỏ giới hạn cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ hết | Bỏ hết vẫn hỏng như cũ |
|---|---|---|---|---|---|---|---|---|
| P3 B1 | **1/3** | 1 | 0 | 0 | 0 | 1 | 1 | 0 |
| P3 B3 | **1/3** | 1 | 0 | 0 | 0 | 1 | 1 | 0 |
| P3 B2 | **1/3** | 1 | 0 | 0 | 0 | 1 | 1 | 0 |
| P3 B4a | **1/3** | 1 | 0 | 0 | 0 | 1 | 1 | 0 |
| P3 B4b | **2/3** | 2 | 0 | 0 | 0 | 2 | 2 | 0 |

| | Thất bại | Độ cao | Lệch ngang | Góc tấn | Mất kiểm soát | Bộ giải | Chưa bay hết đường | Vị trí hỏng (% đường) | Chạm cánh lái độ cao / trần ga / nguồn cắt ga trong 30 s trước lúc hỏng (s) | Tốc độ thấp nhất (m/s) | Thời gian dưới 20 m/s (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P3 B1 | **1/3** | 1 | 0 | 0 | 0 | 0 | 0 | 70 | 30,0 / 0,0 / 30,0 | 18,6 | 15,0 |
| P3 B3 | **1/3** | 1 | 0 | 0 | 0 | 0 | 0 | 70 | 30,0 / 0,0 / 30,0 | 18,5 | 17,7 |
| P3 B2 | **1/3** | 1 | 0 | 0 | 0 | 0 | 0 | 69 | 16,5 / 0,0 / 21,8 | 17,0 | 40,5 |
| P3 B4a | **1/3** | 1 | 0 | 0 | 0 | 0 | 0 | 70 | 30,0 / 0,0 / 30,0 | 18,8 | 10,8 |
| P3 B4b | **2/3** | 2 | 0 | 0 | 0 | 0 | 0 | 69 | 14,1 / 0,0 / 29,4 | 18,6 | 74,7 |

Các số đo trong bảng là trung vị; hai cột cuối tính trên mọi chuyến, các cột vị trí hỏng và chạm giới hạn tính trên chuyến thất bại. Mất kiểm soát là góc chúc ngóc quá 80°, lật quá 90° hoặc chạm đất.

## 6. Kiểm độ bền trên P5

Sáu ô của mục 2, chuỗi gió 1–10. Cấu hình chính lấy từ mục 4, trên đúng các ô và chuỗi gió đó.

| | Thất bại | Độ cao | Lệch ngang | Góc tấn | Mất kiểm soát | Bộ giải | Chưa bay hết đường | Vị trí hỏng (% đường) | Chạm cánh lái độ cao / trần ga / nguồn cắt ga trong 30 s trước lúc hỏng (s) | Tốc độ thấp nhất (m/s) | Thời gian dưới 20 m/s (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1, cấu hình chính | **15/60** | 11 | 4 | 0 | 0 | 0 | 0 | 27 | 10,9 / 20,6 / 0,0 | 20,1 | 0,0 |
| B3, cấu hình chính | **28/60** | 11 | 18 | 0 | 0 | 0 | 0 | 26 | 8,7 / 7,4 / 0,0 | 20,0 | 0,0 |
| B2, cấu hình chính | **39/60** | 18 | 23 | 0 | 0 | 0 | 0 | 26 | 8,9 / 6,3 / 0,0 | 19,9 | 0,1 |
| B4a, cấu hình chính | **20/60** | 13 | 7 | 0 | 0 | 0 | 0 | 31 | 12,4 / 18,8 / 0,0 | 19,3 | 0,7 |
| B4b, cấu hình chính | **23/60** | 16 | 8 | 4 | 0 | 0 | 0 | 29 | 10,8 / 18,3 / 0,0 | 19,9 | 0,0 |
| B1, máy bay 13,65 kg | **6/60** | 0 | 6 | 0 | 0 | 0 | 0 | 52 | 0,1 / 0,6 / 0,0 | 20,5 | 0,0 |
| B3, máy bay 13,65 kg | **18/60** | 0 | 18 | 0 | 0 | 0 | 0 | 45 | 0,2 / 0,2 / 0,0 | 20,5 | 0,0 |
| B2, máy bay 13,65 kg | **19/60** | 0 | 19 | 0 | 0 | 0 | 0 | 50 | 0,2 / 0,1 / 0,0 | 20,4 | 0,0 |
| B4a, máy bay 13,65 kg | **6/60** | 0 | 6 | 0 | 0 | 0 | 0 | 52 | 2,0 / 0,0 / 0,0 | 20,0 | 0,0 |
| B4b, máy bay 13,65 kg | **3/60** | 1 | 0 | 3 | 0 | 0 | 0 | 53 | 11,8 / 3,4 / 0,0 | 20,0 | 0,0 |
| B1, vòng dọc phụ BM + bù rẽ | **33/60** | 29 | 4 | 0 | 0 | 0 | 0 | 24 | 3,0 / 0,7 / 0,0 | 19,5 | 0,5 |
| B3, vòng dọc phụ BM + bù rẽ | **50/60** | 34 | 22 | 0 | 0 | 0 | 0 | 25 | 5,0 / 0,5 / 0,0 | 19,8 | 0,1 |
| B2, vòng dọc phụ BM + bù rẽ | **53/60** | 38 | 23 | 0 | 0 | 0 | 0 | 25 | 6,0 / 0,6 / 0,0 | 19,5 | 0,4 |
| B4a, vòng dọc phụ BM + bù rẽ | **52/60** | 52 | 10 | 0 | 0 | 0 | 0 | 18 | 5,2 / 0,1 / 0,0 | 18,8 | 2,9 |

Các số đo trong bảng là trung vị; hai cột cuối tính trên mọi chuyến, các cột vị trí hỏng và chạm giới hạn tính trên chuyến thất bại. Mất kiểm soát là góc chúc ngóc quá 80°, lật quá 90° hoặc chạm đất.

| | Thất bại | Bỏ giới hạn nguồn | Bỏ trần ga | Bỏ tốc độ ga | Bỏ giới hạn cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ hết | Bỏ hết vẫn hỏng như cũ |
|---|---|---|---|---|---|---|---|---|
| B1, cấu hình chính | **15/60** | 0 | 10 | 0 | 5 (+5) | 10 | 12 | 3 |
| B3, cấu hình chính | **28/60** | 0 | 10 | 0 | 6 (+7) | 10 | 15 | 13 |
| B2, cấu hình chính | **39/60** | 0 | 18 | 0 | 9 (+10) | 19 | 25 | 14 |
| B4a, cấu hình chính | **20/60** | 0 | 13 | 0 | 7 (+6) | 12 | 16 | 4 |
| B4b, cấu hình chính | **23/60** | 0 | 16 | 1 | 0 (+14) | 16 | 17 (+5) | 1 |
| B1, máy bay 13,65 kg | **6/60** | 0 | 0 | 3 | 0 | 3 | 3 | 3 |
| B3, máy bay 13,65 kg | **18/60** | 0 | 0 | 0 | 2 | 0 | 3 | 15 |
| B2, máy bay 13,65 kg | **19/60** | 0 | 0 | 1 | 3 | 1 | 3 | 16 |
| B4a, máy bay 13,65 kg | **6/60** | 0 | 0 | 0 | 1 | 0 | 2 | 4 |
| B4b, máy bay 13,65 kg | **3/60** | 0 | 1 | 1 | 0 | 1 | 1 | 2 |
| B1, vòng dọc phụ BM + bù rẽ | **33/60** | 0 | 24 (+1) | 0 | 1 | 26 (+1) | 29 | 4 |
| B3, vòng dọc phụ BM + bù rẽ | **50/60** | 0 | 25 (+1) | 1 | 6 (+1) | 27 (+1) | 33 | 17 |
| B2, vòng dọc phụ BM + bù rẽ | **53/60** | 0 | 24 (+1) | 0 | 8 (+2) | 25 (+1) | 37 | 16 |
| B4a, vòng dọc phụ BM + bù rẽ | **52/60** | 0 | 22 | 0 | 15 (+5) | 24 | 38 (+8) | 6 |

Số trong ngoặc: chuyến hết lý do hỏng cũ nhưng lại hỏng vì lý do khác, không tính vào số hết hỏng. Lý do mới: bỏ trần ga: lệch ngang 3; bỏ giới hạn cánh lái: góc tấn 50, độ cao 1; bỏ ga, tốc độ ga, nguồn: lệch ngang 3; bỏ hết: góc tấn 13, độ cao 1.

### Máy bay 13,65 kg trên đường dốc hơn

Ở ba ô leo dốc phía trên, máy bay nhẹ hỏng 3/150 chuyến, 0 chuyến vì độ cao, quá ít để kiểm kết luận về trần ga. Vì vậy bay thêm 8 ô dốc hơn: bán kính 140 m, chuỗi gió 1–10. Bốn ô × 4,5 và × 5 thêm vào sau khi thấy kết quả bốn ô đầu. Ba cột cuối tính trên các chuyến hỏng vì độ cao.

| Leo | Gió (m/s) | Leo cần / leo được | Hạ cần / hạ được | B1 | B3 | B2 | B4a | B4b | Hỏng vì độ cao | Chỉ bỏ trần ga: hết lệch độ cao | Chỉ bỏ trần ga: hết hỏng |
|---|---|---|---|---|---|---|---|---|---|---|---|
| × 3,5 | 7 | 1,40 | 1,12 | 1/10 | 1/10 | 2/10 | 0/10 | 1/10 | 2 | 2 | 2 |
| × 3,5 | 10 | 1,53 | 1,20 | 3/10 | 2/10 | 4/10 | 0/10 | 3/10 | 5 | 5 | 5 |
| × 4 | 4 | 1,46 | 1,19 | 1/10 | 0/10 | 2/10 | 0/10 | 5/10 | 2 | 2 | 2 |
| × 4 | 7 | 1,60 | 1,29 | 3/10 | 3/10 | 4/10 | 1/10 | 7/10 | 13 | 13 | 11 |
| × 4,5 | 7 | 1,80 | 1,45 | 6/10 | 7/10 | 9/10 | 8/10 | 9/10 | 38 | 38 | 23 |
| × 4,5 | 10 | 1,97 | 1,54 | 9/10 | 9/10 | 9/10 | 9/10 | 10/10 | 46 | 45 | 25 |
| × 5 | 4 | 1,82 | 1,49 | 7/10 | 6/10 | 7/10 | 7/10 | 10/10 | 36 | 36 | 23 |
| × 5 | 7 | 2,00 | 1,61 | 10/10 | 9/10 | 9/10 | 9/10 | 10/10 | 47 | 47 | 25 |
| Cả 8 ô | | | | 40/80 | 37/80 | 46/80 | 34/80 | 55/80 | 189 | 188 | 116 |

| | Thất bại | Độ cao | Lệch ngang | Góc tấn | Mất kiểm soát | Bộ giải | Chưa bay hết đường | Vị trí hỏng (% đường) | Chạm cánh lái độ cao / trần ga / nguồn cắt ga trong 30 s trước lúc hỏng (s) | Tốc độ thấp nhất (m/s) | Thời gian dưới 20 m/s (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | **40/80** | 33 | 14 | 2 | 0 | 0 | 0 | 26 | 8,1 / 22,2 / 0,0 | 15,4 | 28,9 |
| B3 | **37/80** | 31 | 10 | 3 | 0 | 0 | 0 | 25 | 8,6 / 22,1 / 0,0 | 15,4 | 27,2 |
| B2 | **46/80** | 40 | 8 | 2 | 0 | 0 | 0 | 25 | 7,7 / 20,8 / 0,0 | 15,5 | 31,7 |
| B4a | **34/80** | 33 | 0 | 2 | 0 | 0 | 0 | 24 | 9,1 / 21,7 / 0,0 | 15,2 | 32,8 |
| B4b | **55/80** | 52 | 10 | 35 | 0 | 0 | 0 | 23 | 1,9 / 16,2 / 0,0 | 18,3 | 12,7 |
| Cả năm | **212/400** | 189 | 42 | 44 | 0 | 0 | 0 | 25 | 6,8 / 20,9 / 0,0 | 16,1 | 22,3 |

Các số đo trong bảng là trung vị; hai cột cuối tính trên mọi chuyến, các cột vị trí hỏng và chạm giới hạn tính trên chuyến thất bại. Mất kiểm soát là góc chúc ngóc quá 80°, lật quá 90° hoặc chạm đất.

| | Thất bại | Bỏ giới hạn nguồn | Bỏ trần ga | Bỏ tốc độ ga | Bỏ giới hạn cánh lái | Bỏ ga, tốc độ ga, nguồn | Bỏ hết | Bỏ hết vẫn hỏng như cũ |
|---|---|---|---|---|---|---|---|---|
| B1 | **40/80** | 0 | 22 (+5) | 11 | 3 (+12) | 34 (+1) | 34 (+1) | 5 |
| B3 | **37/80** | 0 | 22 (+6) | 6 (+1) | 2 (+13) | 30 (+2) | 28 (+4) | 5 |
| B2 | **46/80** | 0 | 29 (+10) | 5 | 1 (+13) | 36 (+5) | 37 (+5) | 4 |
| B4a | **34/80** | 0 | 19 (+13) | 3 | 1 (+9) | 30 (+4) | 29 (+4) | 1 |
| B4b | **55/80** | 0 | 30 (+4) | 2 | 0 (+2) | 30 (+4) | 27 (+5) | 23 |
| Cả năm | **212/400** | 0 | 122 (+38) | 27 (+1) | 7 (+49) | 160 (+16) | 155 (+19) | 38 |

Số trong ngoặc: chuyến hết lý do hỏng cũ nhưng lại hỏng vì lý do khác, không tính vào số hết hỏng. Lý do mới: bỏ trần ga: lệch ngang 28, góc tấn 28; bỏ tốc độ ga: góc tấn 1; bỏ giới hạn cánh lái: góc tấn 49, lệch ngang 6; bỏ ga, tốc độ ga, nguồn: góc tấn 11, lệch ngang 6; bỏ hết: góc tấn 13, lệch ngang 7.

## 7. Tổng hợp nguyên nhân

![Phần trăm chuyến hỏng vẫn hỏng khi bỏ từng giới hạn](so_sanh_doi_chung.png)

B1, B3, B2, B4a dùng chung vòng LQI giữ độ cao và chung chuỗi gió nên không phải bốn bằng chứng độc lập; cột thứ ba và thứ tư đếm số điều kiện bay và số chuỗi gió khác nhau có ít nhất một phương pháp hỏng.

| Nhóm | Thất bại | Số điều kiện bay khác nhau | Số chuỗi gió khác nhau | trần ga | nguồn | cánh lái | tốc độ ga | một trong vài giới hạn | chỉ hết khi bỏ nhiều giới hạn | bỏ hết thì hỏng kiểu khác | bỏ hết vẫn hỏng như cũ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1–P4, bộ A: B1–B4a | 0/192 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ A: B4b | 0/48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ B, ắc quy 80 %: B1–B4a | 0/48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ B, ắc quy 80 %: B4b | 0/12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ B, ắc quy 50 %: B1–B4a | 0/48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ B, ắc quy 50 %: B4b | 0/12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ B, ắc quy 40 %: B1–B4a | 4/48 | 1 | 1 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| P1–P4, bộ B, ắc quy 40 %: B4b | 2/12 | 2 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| P5, leo dốc dần: B1–B4a | 240/960 | 80 | 19 | 181 | 0 | 5 | 0 | 31 | 7 | 2 | 14 |
| P5, leo dốc dần: B4b | 55/240 | 55 | 18 | 52 | 0 | 0 | 0 | 2 | 1 | 0 | 0 |
| P5, rẽ gắt dần: B1–B4a | 333/1280 | 121 | 20 | 0 | 0 | 60 | 2 | 4 | 12 | 1 | 254 |
| P5, rẽ gắt dần: B4b | 54/320 | 54 | 19 | 3 | 0 | 2 | 2 | 0 | 3 | 27 | 17 |

Vượt mức hỏng theo datasheet khi đủ giới hạn (4160 chuyến): không chuyến nào.

Bộ giải khi đủ giới hạn: B4a 81/336167 lần chưa hội tụ sau 10 vòng; B4b 282/6478467 lần không ra nghiệm.

## Tái lập

- Code: commit [`befb410`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/befb410fdd1be38b9947e2d4427a54cf3f42638b) <!-- tl -->
- Chạy lúc 2026-12-26 07:38 UTC, [lần chạy GitHub Actions](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51916573390) <!-- tl -->
- Seed chuỗi gió: 1–20 (P5), 1–3 (P1–P4), 1–10 (độ bền, 13,65 kg), 101–106 (chỉnh tham số)
- Số liệu bay bằng code ở commit: [`04d49fd`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/04d49fd71bfd6e550f015a04f3251f91df221d88) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`225f11d`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/225f11dcd2a6ff273a52af84bd7994d80906f1ab) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`6566565`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/656656508b0ce2eb1e70bd5c2784a5f05e21e6ab) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`6f2d1cc`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/6f2d1cc33bcfb72d3d44ad4b14c4d33afc63d236) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`7ac7837`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/7ac7837b6861cf2821234470d88d8a450f430233) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`7ea42ee`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/7ea42ee03ce5d9a2da16d44d119c16d684e8662a) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`9a52a93`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/9a52a93b3c3374ea22b49a6d1db22f2d80062c3f) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1); [`ee38f6f`](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/commit/ee38f6f73b89caba621ecb0d1cfa0bc2b24a7813) (numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1). Mã phần code quyết định chuyến bay, không kể chú thích: B1 `02eb277393b0`, B3 `02eb277393b0`, B2 `02eb277393b0`, B4a `02eb277393b0-0b1af974`, B4b `02eb277393b0-ed092815`
- Python 3.13.18; numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, daqp 0.12.1 (ghim ở requirements.txt)
