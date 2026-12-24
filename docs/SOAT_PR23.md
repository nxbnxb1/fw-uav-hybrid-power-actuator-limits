# Soát code PR #23: đường bay P1–P5, 5 phương pháp so sánh, thử 6 trục điều kiện khó

> **Cập nhật 24/12/2026:** 12 việc ở mục 3 đã làm xong; mỗi việc có một dòng ở mục 7. Kết quả bay lại với bản đã sửa: [SO_SANH.md](SO_SANH.md). Phần dưới giữ nguyên nội dung lúc soát.

Ngày 23/12/2026, soát trên commit `a37832e`. Các mã như b4b-1 trỏ tới danh sách đầy đủ, có dòng code và cách sửa: [results/soat_pr23/PHAT_HIEN.md](../results/soat_pr23/PHAT_HIEN.md).

## 1. Kết luận

**Nền code dùng được, nhưng bảng so sánh 5 phương pháp chưa dùng làm bằng chứng được.**

| Dùng được, giữ nguyên | Chưa dùng được |
|---|---|
| Hình học đường P1, P2, P3 và cách đo lệch đường | P4 gãy hướng ở mối nối; P5 quá gắt so với gió |
| Luật rẽ của B1, luật đoạn thẳng của B3, mô hình dự đoán của B4a và đạo hàm của nó | B2 và B4b chưa phải phương pháp của [67] và [98] |
| Cách đếm không loại chuyến hỏng, đối chứng đúng cùng chuỗi gió | Tỉ lệ thất bại trên P5: chỉ 7/42 chuyến hết thất bại khi bỏ mọi giới hạn |
| Bộ B, ắc quy đầu 31,2 % (sát mức dự trữ 30 %), đoạn thẳng của P3: hỏng ở cả 3 chuỗi gió, với vòng LQI lẫn với B4b; chỉ bỏ giới hạn nguồn thì hết (15/15 chuyến còn 0/15) | Tỉ lệ gộp 68/94 của `chung_minh_hong`: 57 chuyến đến từ trục trễ servo và trục nguồn, nơi mức thử xấu hơn linh kiện thật |

Bằng chứng chính của đề tài ở [BANG_CHUNG.md](BANG_CHUNG.md) không dựa vào các số này.

## 2. Ba lỗi ở phần dùng chung, đã sửa

1. **Vòng LQI phản hồi vận tốc theo mặt đất.** Ở gió trung bình 10 m/s, lệch độ cao tới 200–300 m dù đã bỏ hết giới hạn linh kiện. Đã sửa ở PR #24; xem [GIU_DO_CAO.md](GIU_DO_CAO.md) mục 6.
2. **Công thức sạc ắc quy sai dấu.** Công thức (4) của bài Tremblay–Dessaint in `it − 0,1Q`, trái với lời giải thích trong chính bài; tài liệu MathWorks của cùng tác giả ghi `it + 0,1Q`. Code chép dấu trừ, nên khi ắc quy trên 80 % điện áp sạc tính ra tới 3,95 V mỗi cell (datasheet A123: tối đa 3,8 V), ở 20/50 chuyến trên P5 ([số liệu trước khi sửa](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/tree/dfe816638bb60d805d99434c73f64cb5c34165c1/results/soat_pr23), các file `datasheet_*.md`). Đã sửa dấu, kiểm bằng cách sạc chuẩn của hãng (3 A tới 3,6 V trong 45 phút thì đầy): dấu mới cho 98 %, dấu cũ chỉ 88 %. Thêm giới hạn 3,6 V mỗi cell để dự phòng. Chạy lại 50 chuyến trên P5 với công thức đúng: không chuyến nào vượt 3,8 V, kể cả khi tắt giới hạn 3,6 V.
3. **Bus không cân bằng khi siêu tụ đầy.** Hệ số hiệu suất đặt ngược và phần công suất thừa bị bỏ mà không ghi lại. Đã sửa và thêm test; phần thừa nay nằm ở biến `p_du`.

Mọi số trong báo cáo này là số chạy lại sau khi sửa cả ba lỗi.

## 3. Việc phải sửa

Làm theo ba đợt, vì đợt sau dùng kết quả của đợt trước. Mỗi việc một PR riêng.

### Đợt 1: phần chung

| # | Vấn đề | Cách sửa | Xong khi | Mã |
|---|---|---|---|---|
| 1 | **P5 quá gắt so với gió.** Ở đoạn xuôi gió, cung 80 m cần nghiêng 45° ở gió 4 m/s, 51° ở 7 m/s, 56° ở 10 m/s. Lệnh nghiêng bị chặn ở 45°, và ở 24 m/s máy bay 16,65 kg chỉ giữ được khoảng 43° (tính tay) vì cánh lái độ cao đã tới 27,5°. | R ≥ 140 m ở mọi cung: gió 10 m/s cần 40°. `_noi_bo_cung` trong `sim/duong_bay.py` đang tự thu hai góc 120° còn 132 và 120 m mà không báo; cho phía vào dùng cả đoạn còn lại, phía ra giữ 45 %. Giữ P5 cũ thành nhóm "quá sức", báo riêng. | Bán kính bị thu nhỏ thì báo lỗi; có test | duong-1, duong-14, b3-1 |
| 2 | **P4 không đúng tâm như kế hoạch** và gãy hướng 11° và 22° ở bốn mối nối. | Giữ một tâm (0, 0), nối bằng hai nửa vòng tròn: R = 285 m (tâm lệch 40 m) từ vòng 245 ra 325 m, R = 245 m (tâm lệch 80 m) từ vòng 325 vào 165 m. | Test so hướng ở mọi mối nối của P1–P5 | duong-11 |
| 3 | **Mỗi script chấm thất bại một kiểu:** 30 m hoặc 20 m độ cao, 60 m hoặc 50 m lệch ngang. Ở bảng ý tưởng, TECS tụt hơn 500 m trong 20/20 chuyến mà vẫn ghi 0 % thất bại. | Viết `sim/cham_that_bai.py`, mọi script gọi hàm đó: lệch độ cao 20 m, góc tấn ngoài bao bay 0,5 s, mất kiểm soát; bay theo đường thì thêm lệch ngang (mục 5.3). Sai hướng 15° chỉ dùng cho bài bay theo lệnh hướng. | BANG_CHUNG ra lại đúng 21/100 và 17/32; TECS ra 20/20 | duong-10, cmh-moi-1, tk-1 |
| 4 | **Đối chứng bỏ mọi giới hạn cùng lúc,** ở cả `chung_minh_hong.py` và `so_sanh_phuong_phap.py`, nên không biết giới hạn nào gây hỏng. "Thiếu nguồn" tính là hỏng ở chuyến gốc nhưng bỏ ở chuyến đối chứng. | Dùng các biến thể `NGAN` của `scripts/bang_chung_gioi_han.py`: bỏ nguồn; bỏ trần ga; bỏ cánh lái; bỏ ga và nguồn; bỏ hết. Giữ nguyên trễ servo và ắc quy đầu. Hai bên chấm cùng tiêu chí về bay; thiếu nguồn và cắt ga chỉ ghi kèm. Trục trễ servo thì so với mức danh định 0,046 s. | Bảng có đủ các biến thể; in lý do hỏng của cả hai bên | cmh-1 đến cmh-4, kl-2, b2b4b-moi-1 |
| 5 | **Bảng ngưỡng datasheet chỉ có pin nhiên liệu H-500.** Các mức 35, 25 và 20 A của trục nguồn đều ra ngoài brochure Aerostak của bộ B (0–20 A, 28–42,8 V). | Thêm khóa `bo` cho từng mục pin nhiên liệu trong `config/gioi_han.toml`; `kiem()` chỉ xét mục chung và mục đúng bộ. Trục nguồn giữ dòng tối đa 17,857 A, chỉ quét ắc quy đầu. | 25 A trên bộ B bị báo vượt; bộ A ở 18 A không bị báo | cmh-6, kl-4 |
| 6 | **Ba lỗi ở khung chạy:** bộ lọc giảm chấn hướng cập nhật hai lần mỗi bước; gió trung bình bật đột ngột lúc xuất phát; quỹ đạo tham chiếu của B4a, B4b tiến theo 24 m/s thay vì tốc độ so với mặt đất. | Lấy lệnh cánh lái hướng từ vòng dùng chung; xuất phát với mũi chếch góc bù gió; cho `quy_dao_theo_thoi_gian` nhận tốc độ so với mặt đất. | Bay thẳng trong gió ngang đều, không rối: không có quá độ lúc đầu | b1-9, b1-6, duong-8, cmh-moi-2 |

### Đợt 2: từng phương pháp, làm song song được

| # | Vấn đề | Cách sửa | Xong khi | Mã |
|---|---|---|---|---|
| 7 | **B2 chưa phải luật của [67].** Code chỉ giữ phần sai lệch ngang; sau vài giây đầu, gió ước lượng không còn ảnh hưởng tới lệnh. | Cài đúng (16)/(24) và bộ quan sát (20), (22), (23), khởi tạo bằng gió đo lần đầu. **Lấy dấu theo (24):** công thức triển khai ở Phụ lục tr. 1007 in ngược dấu. | Gió ngang đều: gió ước lượng đúng, lệch ngang về 0 | b2-1 đến b2-4 |
| 8 | **B4a khác [157] ở năm chỗ:** dùng tốc độ đất thay tốc độ không khí nên phần ước lượng gió mất tác dụng; lệnh tốc độ tính ra nhưng không gửi đi; lệnh độ cao pha 0,55/0,45 không có nguồn; hàm mục tiêu khác bài nên lệnh nghiêng gắt hơn 2,1–2,5 lần (tính tay); nhìn trước 12 s thay vì 14 s. **Kết quả cũng không lặp lại được:** cùng cấu hình, gió 10 m/s, hai lần chạy cho 2/3 rồi 3/3 chuyến hỏng, nhiều khả năng vì bộ tối ưu dừng sớm sau 40 vòng lặp. | Bản chính theo đúng bài. Chuẩn hóa các biến, siết điều kiện dừng và ghi số lần chưa hội tụ. Khi gửi lệnh tốc độ thì nâng cận dưới lên ít nhất 22 m/s: ở 20 m/s, bay thẳng đã gần hết cánh lái độ cao (tính tay). Muốn chỉnh trọng số thì chạy thêm một bản riêng. | Gió đều: nhiễu ước lượng bằng gió × 1 s; trọng số trùng bài; hai lần chạy cho cùng số | b4a-1, 2, 3, 5, 6, 7; duong-moi-2 |
| 9 | **B4b là MPC tuyến tính, chưa phải NMPC của [98].** Phần khí động dùng vận tốc theo mặt đất, phần bám đường dùng hướng mũi. Ở một chuyến gió 7 m/s, khi xuôi gió tốc độ không khí có lúc còn 17,6 m/s và cánh lái độ cao kịch −27,5° suốt 23 s. | Trừ gió ước lượng cho phần khí động, như `DocLQI.van_toc_khi`; bám đường bằng hướng bay so với mặt đất. Hai chỗ này sửa cùng lúc. Thêm ràng buộc mềm cho tốc độ, góc tấn như [98], và góc nghiêng ±45°. Cài NMPC hay giữ bản tuyến tính: mục 5.2. | Gió xuôi đều 7 m/s: tốc độ không khí giữ quanh 24 m/s; gió ngang đều: lệch ngang gần 0 | b4b-1, 2, 5, 7, 9 |
| 10 | **B4b bị dừng quá sớm vì "lỗi bộ giải".** Bộ đếm tính bước mô phỏng 0,01 s nên hai lần giải chưa hội tụ là dừng; [98] dừng sau 10 lần liên tiếp. | Làm sau việc 9. Sửa bộ giải cho hội tụ (giữ biến đối ngẫu từ lần trước, đưa ràng buộc về cùng đơn vị), rồi đếm theo lần giải. | In số lần chưa hội tụ trên tổng số lần giải | b4b-3, duong-7 |

L1 của B1 chọn sau khi chốt P5, theo hai điều kiện của [156]: V²/(g·tan φ) ≤ L1 ≤ R nhỏ nhất. Với R = 140 m và gió 10 m/s thì L1 nằm trong 118–140 m; mức 110 m hiện nay không đạt. T_p của B2 quét 3–8 s. [b1-2, b2-5]

### Đợt 3: chạy lại một lần

| # | Vấn đề | Cách sửa | Xong khi | Mã |
|---|---|---|---|---|
| 11 | **Mỗi chuyến chỉ bay 140–160 s đầu.** Trên P2 và P3 máy bay chưa rẽ lần nào; trên P5 chưa chuyến nào bay hết đường. Mức gió 0 m/s không có gió rối như kế hoạch. | Bay trọn P1–P5 ở 4 mức gió, 1–3 chuỗi mỗi mức. So các phương pháp bằng 20–30 chuỗi gió trên P5: với 3 chuỗi, 0/3 và 3/3 cũng chưa phân biệt được (p = 0,25). Tính lại phần trăm đã bay từ `s_toan_cuc`; `hoan_thanh_pct` hiện bỏ sót đoạn đang bay. | Mọi chuyến bay hết đường hoặc có lý do dừng | duong-2, duong-12, b1-3, tk-4 |
| 12 | **Câu kết luận cuối hai báo cáo từng là chữ cố định trong script** và không khớp với bảng số. | Đã bỏ các câu này ngày 23/12. Còn phải chia kết quả đối chứng thành ba nhóm: hết hỏng; hỏng vì lý do khác; vẫn hỏng vì lý do cũ. | Mọi câu kết luận tính từ số liệu | duong-3, cmh-4 |

## 4. Nên sửa thêm

- **"Giới hạn chạm trước" và "thời gian chạm cánh lái" chưa đo đúng tác hại.** Mốc 13,8 s chỉ là lúc bộ chia công suất nạp ắc quy. B4b tự giữ lệnh trong giới hạn nên luôn ra 0 s. Nên đo trên góc cánh lái thật và bỏ quá độ lúc xuất phát. [duong-4, b4b-6]
- **Trên đoạn thẳng của P3, B1, B3 và B2 là cùng một thí nghiệm** vì dùng chung vòng LQI: ba hàng cho cùng số. Không đếm thành ba bằng chứng. [b1-1, duong-9]
- **B3 khi bay vòng** bỏ một lớp chặn lệnh của [91], nên chứng minh ổn định trong bài không còn áp dụng; cần ghi trong báo cáo. [b3-5]
- **Còn thiếu bản B4b ra lệnh góc nghiêng và góc chúc** như [KE_HOACH.md](KE_HOACH.md) mục 2, để tách phần lợi của dự đoán. [b4b-13]
- **12 ý tưởng trong `results/y_tuong/` vẫn chạy trên máy bay cũ 21,80 kg.** Hai kết luận "ắc quy bù phần pin nhiên liệu thiếu" và "rẽ với tốc độ quay không đổi" phải được chạy lại trên bộ A 16,65 kg. [tk-moi-1]
- **`results/T4.md`** in khoảng tham số mới cho dữ liệu của mô hình cũ: ghi rõ điều này, hoặc chạy lại trên bộ A. [tk-2]

## 5. Cần trưởng nhóm quyết

Chưa có ý kiến khác thì làm theo đề xuất.

**5.1. Thêm một mốc so sánh biết phản ứng với ga và nguồn.** B1, B3, B2 chỉ khác nhau ở cách rẽ, và không phương pháp nào biết giới hạn nguồn. Nhưng giới hạn gây hỏng lại là trần ga khi leo và nguồn khi bay lâu. Danh sách mốc ở [KE_HOACH.md](KE_HOACH.md) mục 4 cũng chưa có mốc nào chỉ phản ứng khi đã chạm giới hạn, nên chưa tách được lợi ích của **đoán trước**.

| Phương án | Đã có gì | Được | Mất |
|---|---|---|---|
| **A (đề xuất):** ga chạm trần thì leo chậm lại; ắc quy gần mức dự trữ thì ngừng leo | `y_tuong/leo_theo_cong_suat.py`, mới có phần theo công suất, trên máy bay cũ | so thẳng phản ứng với đoán trước, ít code | ngưỡng do nhóm đặt |
| B: bộ lọc lệnh kiểu reference governor | `y_tuong/governor_lenh.py`, bản rút gọn lấy ý từ [102], trên máy bay cũ | xét cả cánh lái | nhiều tham số phải chỉnh |
| C: không thêm | | không tốn công | không trả lời được có cần đoán trước không |

Cách chấm: mốc này và thuật toán của nhóm đều cố ý rời đường gốc, nên không chấm hỏng bằng ngưỡng 20 m so với đường gốc. Mỗi bên báo hai số trên cùng chuỗi gió: tỉ lệ chuyến không an toàn hoặc không tới được độ cao đích, và độ lệch lớn nhất. Hai bên dùng cùng số đo, được chỉnh trên cùng tập chuyến; chỉ thuật toán của nhóm được biết đoạn đường sắp tới.

**5.2. B2 và B4b: cài đúng bài hay đổi tên.** Kế hoạch đã duyệt B2 là [67] và B4b là NMPC [98].
- B2: đề xuất **cài đúng [67]**, vì luật là công thức đóng. Chỉ đổi tên thì trên đường thẳng B2 và B3 cùng một dạng luật.
- B4b: đề xuất **giữ MPC tuyến tính, sửa theo việc 9 và 10, gọi đúng tên**. Cài NMPC như [98] là việc lớn, và bài chỉ thử đường khép kín, không có gió trung bình.
- Quy tắc "bộ giải thất bại thì tính là thất bại" ở kế hoạch: đề xuất đổi thành B4b dừng sau 10 lần giải liên tiếp chưa hội tụ như [98]; B4a dùng chuỗi lệnh gần nhất như [157].

**5.3. Ngưỡng lệch ngang khi bay theo đường.** Nhóm chưa đặt; code đang dùng 60 m và 50 m. Đề xuất **40 m**, bằng nửa khoảng cách dải của P1 (giả định của nhóm).

**5.4. Điều kiện dừng của bước 3.** Kế hoạch ghi: nếu các phương pháp không bị hại khi gặp giới hạn thì phải sửa luận điểm. Hiện có hai phía: trên P5 chỉ 7/42 chuyến hỏng hết khi bỏ giới hạn; trên đoạn thẳng của P3 với bộ B thì cả 5 phương pháp hỏng vì nguồn. Đường bay và cách cài còn lỗi nên chưa kết luận được. Đề xuất **xét lại sau đợt 3**, trước khi sang bước 4.

## 6. Cách soát và phần chưa soát

- Code chia 9 mảng, mỗi mảng một lượt đọc và một lượt kiểm chứng độc lập, đều do Claude làm. Năm mảng phương pháp được đối chiếu với toàn văn bài gốc; bốn mảng còn lại (đường bay, `chung_minh_hong`, thống kê, câu chữ kết luận) chỉ đối chiếu code, số liệu và tài liệu của nhóm.
- Kết quả: 99 phát hiện (16 nặng, 46 vừa, 37 nhẹ), 94 được xác nhận, 5 ở mức "có thể". Vài lỗi được nhiều mảng cùng báo nên số lỗi khác nhau ít hơn 99. Mười hai phát hiện thêm chưa được kiểm chứng độc lập.
- Chính báo cáo này cũng được soát chéo một lượt trước khi gộp. Lượt đó tìm ra lỗi công thức sạc và lỗi cân bằng bus ở mục 2.
- Script [soat_pr23.py](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/blob/2514b2c/scripts/soat_pr23.py), [soat_pr23_v2.py](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/blob/2514b2c/scripts/soat_pr23_v2.py) (bản ở commit `2514b2c`; đã bỏ khỏi `main` ngày 24/12 vì chỉ chạy được với bản cài cũ); số liệu ở `results/soat_pr23/`. Mỗi file kết quả ghi commit và lần chạy GitHub Actions đã tạo ra nó.
- **Chưa soát:** các hình PNG; bộ lái kiểu PX4 và BM trong `sim/bo_dieu_khien_chuan.py` so với mã nguồn PX4 và sách BM. Chưa chạy bản đã sửa của B2, B4a, B4b, nên chưa biết các phương pháp này tốt tới đâu khi cài đúng.

## 7. Đã sửa thế nào (24/12/2026)

| Việc | Đã làm |
|---|---|
| 1 | P5: mọi cung cùng bán kính 140 m × k_R; hàm dựng đường báo lỗi khi không đủ chỗ, không tự thu nhỏ. Độ cao đổi đều theo quãng đường. Khó dần theo bán kính, độ cao phải leo và gió |
| 2 | P4: một tâm, nối bằng hai nửa vòng tròn tiếp xúc; có test so hướng ở mọi mối nối của P1–P5 |
| 3 | [sim/cham_that_bai.py](../sim/cham_that_bai.py) dùng chung cho mọi script. Chấm lại bằng chứng cũ: vẫn 21/100 và 17/32 |
| 4 | Mỗi chuyến thất bại bay lại sáu lần, mỗi lần bỏ một nhóm giới hạn; giữ nguyên trễ servo và ắc quy lúc đầu; hai bên chấm cùng tiêu chí. Trên P5, ở gió từ 7 m/s, năm chuỗi gió đầu bay đối chứng cả chuyến đạt, để biết bỏ giới hạn có làm chuyến đạt thành hỏng không |
| 5 | Ngưỡng datasheet theo từng bộ linh kiện ([GIOI_HAN.md](GIOI_HAN.md) mục 2.5b); trục nguồn chỉ quét ắc quy lúc đầu |
| 6 | Bộ lọc giảm chấn hướng cập nhật một lần mỗi bước; xuất phát với mũi chếch góc bù gió; điểm tham chiếu tiến theo tốc độ so với mặt đất; lệch ngang đo đúng cả trên đường nhiều vòng P4 |
| 7 | B2 cài lại theo [67]: điểm chạy trên đường, bộ quan sát gió, dấu theo (24). Sửa phương trình thứ hai của bộ quan sát và cách tính khi lệnh nghiêng bị chặn, lý do ghi trong code. B1: L1 chọn bằng kết quả bay nên nhỏ hơn khoảng 118–140 m ở mục 3, vì khoảng đó dành cho lúc bắt đường từ xa, còn ở đây máy bay xuất phát ngay trên đường |
| 8 | B4a cài lại theo [157]: tốc độ không khí, ước lượng nhiễu theo từng mẫu 0,1 s, trọng số theo bài (riêng k_Q là tham số được chỉnh), nhìn trước 14 s, gửi lệnh tốc độ; bộ giải chính xác nên hai lần chạy ra cùng số |
| 9, 10 | B4b cài lại thành NMPC phi tuyến theo [98], các chỗ khác bài ghi ở đầu [sim/nmpc_98.py](../sim/nmpc_98.py) (khác đề xuất ở mục 5.2 là giữ bản tuyến tính: kế hoạch đã duyệt là NMPC, và cài được với thời gian tính chấp nhận được). Đếm lỗi theo lần giải |
| 11 | Bay trọn P1–P4 ở 4 mức gió; P5 ở 28 mức khó, 20 chuỗi gió mỗi mức |
| 12 | Báo cáo do script sinh từ số liệu, không có câu kết luận viết sẵn; phần còn hỏng khi bỏ hết giới hạn chia theo lý do cũ và lý do khác; có test cho phần quy nguyên nhân |

Code mới được soát chéo thêm ba vòng trước khi bay lượt chính và một vòng sau khi có số liệu, đều do Claude làm ([danh sách](../results/soat_buoc_3/PHAT_HIEN.md)). Vòng đầu có bốn người soát và bốn người kiểm chứng độc lập, đối chiếu lại với toàn văn bài gốc; vòng hai chỉ xem các chỗ vừa sửa. Các lỗi tìm ra (hướng vận tốc và gió dùng trong B3, B2, B4a, B4b; cách quy nguyên nhân; B4b bay ngược đường khi thiếu lực đẩy) đã sửa và chỉnh lại tham số từ đầu.

Các câu ở mục 5: 5.2 và 5.3 làm như trên (ngưỡng lệch ngang 40 m); 5.4 xét ở [SO_SANH.md](SO_SANH.md); **5.1 còn chờ trưởng nhóm quyết**.
