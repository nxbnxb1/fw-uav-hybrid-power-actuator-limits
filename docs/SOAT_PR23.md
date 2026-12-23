# Soát code PR #23: 5 phương pháp so sánh, đường bay P1–P5, thí nghiệm chứng minh hỏng

Ngày 23/12/2026, soát trên commit `a37832e`. Danh sách đầy đủ kèm dòng code và cách sửa: [results/soat_pr23/PHAT_HIEN.md](../results/soat_pr23/PHAT_HIEN.md). Các mã như b4b-1 trỏ tới danh sách đó.

## 1. Kết luận

**Nền code dùng được, nhưng bảng so sánh 5 phương pháp chưa dùng làm bằng chứng được.**

| Dùng được | Chưa dùng được |
|---|---|
| Hình học đường P1, P2, P3, P5 và cách đo lệch đường | Tên gọi B2 [67] và B4b "NMPC [98]": code là luật khác, đơn giản hơn bài |
| Luật rẽ của B1, luật đoạn thẳng của B3, mô hình dự đoán và Jacobi của B4a | Tỉ lệ thất bại trên P5: chỉ 5/42 ca hết thất bại khi bỏ giới hạn linh kiện |
| Cách đếm không loại chuyến hỏng, đối chứng đúng cùng chuỗi gió | Câu "cả 5 phương pháp bám tốt trên P1–P5": mỗi chuyến chỉ bay 140–160 s đầu |
| Bộ B, ắc quy gần cạn: 15/15 chuyến hỏng, chỉ bỏ giới hạn nguồn thì còn 0/15 | Con số 68/94 ca "do giới hạn" của `chung_minh_hong`: 57 ca đến từ hai trục mà đối chứng xóa luôn điều kiện đang thử |

Bằng chứng chính của đề tài ở [BANG_CHUNG.md](BANG_CHUNG.md) không dựa vào các số này nên không bị ảnh hưởng.

## 2. Hai lỗi thuộc phần dùng chung, đã sửa

1. **Vòng LQI phản hồi vận tốc theo mặt đất.** Có gió trung bình và đổi hướng thì lệch độ cao 200–300 m. Đã sửa ở PR #24, chạy lại mọi bằng chứng; xem [GIU_DO_CAO.md](GIU_DO_CAO.md) mục 6. Các số trong báo cáo này là số sau khi sửa.
2. **Ắc quy bị sạc quá điện áp của hãng.** Mô hình chỉ giới hạn dòng sạc, không giới hạn điện áp. Khi ắc quy còn khoảng 80 % trở lên mà EMS vẫn sạc, điện áp cell lên tới 3,95 V, quá mức 3,8 V của datasheet A123, có chuyến kéo dài 30 s. Lỗi có ở 20/50 chuyến thử trên P5 và 1/32 chuyến dài của [BANG_CHUNG.md](BANG_CHUNG.md). Đã thêm giới hạn 3,6 V mỗi cell theo cách sạc của hãng (`v_chg_max_cell` trong `config/hybrid.toml`). Chạy lại: không chuyến nào vượt datasheet, số chuyến thất bại không đổi. Còn một điểm chưa sửa: khi ắc quy gần đầy mà pin nhiên liệu vẫn chạy cao, mô hình bỏ phần công suất thừa nên lượng H₂ tính ra hơi cao; BANG_CHUNG.md không dùng số H₂.

## 3. Phải sửa trước khi dùng số liệu

Xếp theo thứ tự nên làm.

| # | Vấn đề | Cách sửa | Mã |
|---|---|---|---|
| 1 | **Chuyến bay quá ngắn.** Trên P2 và P3 máy bay chưa rẽ lần nào; trên P5 chưa chuyến nào bay hết đường. | Bay trọn P1–P5 ở 4 mức gió như [KE_HOACH.md](KE_HOACH.md) mục 3; in phần trăm quãng đường đã bay. | duong-2, b1-3 |
| 2 | **P5 quá gắt so với gió.** Ở đoạn xuôi gió, cung 80 m cần nghiêng 45° ngay ở gió 4 m/s, 51° ở 7 m/s và 56° ở 10 m/s, trong khi giới hạn là 45°. Không luật rẽ nào bám đúng đường được. | Chọn R ≥ (V + W)²/(g·tan φ) với φ có dự trữ, W là gió lớn nhất; báo góc nghiêng cần ở từng mức gió. | duong-1, b3-1 |
| 3 | **Kết luận viết sẵn trong code** của `scripts/so_sanh_phuong_phap.py` và `scripts/chung_minh_hong.py`, trái với bảng do chính script in ra. | Các câu này đã được bỏ ngày 23/12. Còn phải in lý do thất bại của cả chuyến gốc lẫn chuyến đối chứng. | duong-3, b2b4b-moi-1, cmh-4 |
| 4 | **Ngưỡng thất bại khác ngưỡng nhóm đã đặt:** 30 m thay vì 20 m độ cao, thiếu tiêu chí sai hướng 15°. Ở bảng ý tưởng, TECS tụt hơn 500 m trong 20/20 chuyến mà vẫn ghi 0 % thất bại. | Viết một hàm chấm chung, mọi script gọi hàm đó. | duong-10, cmh-moi-1, tk-1 |
| 5 | **B4b không phải NMPC của [98].** Code là MPC tuyến tính quanh một điểm cân bằng, dùng vận tốc theo mặt đất và hướng mũi. Khi xuôi gió, tốc độ không khí tụt còn 17,6–21 m/s và cánh lái độ cao kịch −27,5°. | Dùng mô hình phi tuyến, vận tốc theo không khí, thêm ràng buộc tốc độ, góc tấn, góc nghiêng. Nếu giữ bản hiện tại thì đổi tên thành "MPC tuyến tính". | b4b-1, 2, 5, 9 |
| 6 | **Dừng chuyến bay vì "lỗi bộ giải" quá sớm.** Bộ đếm tính bước mô phỏng 0,01 s nên B4b bị dừng sau 2 lần giải, B4a sau 1 lần; [98] dừng sau 10 lần liên tiếp. Bài toán vẫn có nghiệm, bộ giải chỉ chưa hội tụ. | Sửa bộ giải cho hội tụ trước, rồi đếm theo lần giải. | b4b-3, duong-7 |
| 7 | **B2 không phải luật của [67].** Code chỉ giữ phần sai lệch ngang; gió ước lượng không ảnh hưởng tới lệnh. | Cài đúng công thức (16)/(24) và bộ quan sát (20)–(23), hoặc đổi tên. | b2-1, b2-3 |
| 8 | **B4a mất phần bù gió của [157]:** đưa tốc độ đất vào chỗ tốc độ không khí; lệnh tốc độ tính ra nhưng không gửi đi; trọng số gắt hơn bài 2,1–2,5 lần; nhìn trước 12 s thay vì 14 s đã duyệt. | Sửa cả bốn chỗ, kèm quỹ đạo tham chiếu tiến theo tốc độ đất. Chạy thêm bản đúng trọng số của bài. | b4a-1, 2, 5, 7; duong-8 |
| 9 | **Đối chứng của `chung_minh_hong` xóa luôn điều kiện đang thử:** đặt trễ servo về 0 ở trục trễ, bỏ mọi giới hạn cùng lúc, tắt tiêu chí thiếu nguồn. Ngoài hai trục trễ và nguồn, chỉ 11/37 ca hết hỏng. | Giữ nguyên điều kiện của mức, bỏ từng giới hạn một, chấm hai bên bằng cùng tiêu chí. Báo từng trục, bỏ tỉ lệ gộp. | cmh-1 đến cmh-4, kl-2 |
| 10 | **Bảng ngưỡng datasheet chỉ có pin nhiên liệu H-500,** không kiểm được pin của bộ A và B. Các mức 35, 25 và 20 A của trục nguồn đều ra ngoài brochure Aerostak (0–20 A, 28–42,8 V). | Thêm ngưỡng theo từng bộ linh kiện vào `config/gioi_han.toml`; in tên và thời gian vi phạm. | cmh-6, kl-4, duong-moi-1 |

## 4. Nên sửa

- **"Giới hạn chạm trước" và "thời gian chạm cánh lái" chưa đo đúng tác hại.** Mốc 13,8 s là lúc EMS nạp ắc quy. B4b tự kẹp lệnh nên luôn ra 0 s. Nên đo trên góc cánh lái thật và bỏ quá độ lúc xuất phát. [duong-4, b4b-6]
- **Ba chuỗi gió mỗi ô không đủ để xếp hạng phương pháp.** Ngay cả 0/3 so với 3/3 cũng chỉ cho p = 0,25 (McNemar). Cần 20–30 chuỗi, hoặc chỉ ghi số đếm. [tk-4]
- **Trên đoạn leo thẳng của P3, B1, B3 và B2 là cùng một thí nghiệm** vì dùng chung vòng LQI: ba hàng cho số giống hệt nhau. Không đếm thành ba bằng chứng. [b1-1, duong-9]
- **Tham số chưa có nguồn và chưa quét:** L1 = 110 m của B1, T_p = 4,5 s của B2. [b1-2, b2-5]
- **B3 khi bay vòng** bỏ một tầng bão hòa nên mất bảo đảm của [91]; cần ghi trong báo cáo. [b3-5]
- **12 ý tưởng trong `results/y_tuong/` vẫn chạy trên máy bay cũ 21,80 kg.** Kết luận về ắc quy bù và rẽ đều phải chạy lại trên bộ A 16,65 kg. [tk-moi-1]
- **`results/T4.md`** in khoảng tham số mới cho dữ liệu của mô hình cũ. [tk-2]

## 5. Cần trưởng nhóm quyết: thêm mốc so sánh biết xử lý ga và nguồn

Bốn trong năm phương pháp dùng chung vòng LQI để leo và giữ tốc độ, nên chúng chỉ khác nhau ở cách rẽ. Nhưng giới hạn gây hỏng lại là trần ga khi leo và nguồn khi bay lâu. So 5 phương pháp này vì vậy nói được ít về đóng góp của đề tài.

Đề xuất thêm một mốc đơn giản, không cần AI: ga chạm trần thì giảm tốc độ leo, ắc quy xuống thấp thì ngừng leo. Thuật toán của nhóm phải hơn được mốc này mới chứng minh được là cần đoán trước.

## 6. Cách soát và phần chưa soát

- Code được chia 9 mảng. Mỗi mảng có một lượt đọc đối chiếu với bài gốc và một lượt kiểm chứng độc lập, đều do Claude làm. Kết quả: 99 phát hiện (16 nặng, 46 vừa, 37 nhẹ); 94 được xác nhận, 5 mới ở mức "có thể". Mười hai phát hiện thêm chưa được kiểm chứng độc lập.
- Các lỗi ảnh hưởng tới số liệu được chạy lại trên GitHub Actions: [lần 1](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51085246332), [lần 2](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51088057989), [lần 3](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51102466216), [lần 4](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51235813194), [lần 5](https://github.com/nxbnxb1/fw-uav-hybrid-power-actuator-limits/actions/runs/51236480584). Script: `scripts/soat_pr23.py`, `scripts/soat_pr23_v2.py`; số liệu ở `results/soat_pr23/`.
- **Chưa soát:** các hình PNG; bộ lái kiểu PX4 và BM trong `sim/bo_dieu_khien_chuan.py` so với mã nguồn PX4 và sách BM. Chưa chạy bản đã sửa của B2, B4a, B4b, nên chưa biết các phương pháp này tốt tới đâu khi cài đúng.
