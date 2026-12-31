# Căn cứ chọn tốc độ bay 25 m/s

Trước ngày 30/12/2026 repo dùng 25 m/s mà không ghi lý do. Trang này ghi căn cứ, và kiểm xem bằng chứng của đề tài có đứng vững ở tốc độ khác không. Số liệu: [results/chon_toc_do.md](../results/chon_toc_do.md), do [scripts/chon_toc_do.py](../scripts/chon_toc_do.py) tạo ra.

**Kết luận:** 25 m/s hợp lý cho máy bay 16,65 kg với các bài bay của nhóm, nhưng không phải tốc độ tiết kiệm nhất, và chưa chứng minh là tốt nhất. Trần ga vẫn là nguyên nhân chính của chuyến hỏng từ 23 tới 27 m/s, nên luận điểm không phụ thuộc vào việc chọn 25 m/s.

## 1. Máy bay cùng cỡ bay bao nhiêu

| Nguồn | Máy bay | Tốc độ | Ghi chú |
|---|---|---|---|
| Mã nguồn đi kèm sách BM, [aerosonde_parameters.py](https://github.com/byu-magicc/mavsim_public/blob/main/mavsim_python/parameters/aerosonde_parameters.py) | Aerosonde 11 kg | 25 m/s (`u0 = 25.`) | cùng khung với nhóm, nhẹ hơn 5,65 kg |
| [[163]](tom_tat/163.md) Bảng 1 | ScanEagle, cất cánh tối đa 20 kg, sải 3,11 m | 48 knot = 25 m/s | số trong bảng thông số, không phải tốc độ đo khi khảo sát |
| [187] tr. 3 | khung Aerosonde (không ghi khối lượng) | 25 m/s | mô phỏng |
| [[156]](tom_tat/156.md) | hai máy bay 9,1 kg và 20 kg | khoảng 25 m/s | bay thật |
| [[131]](tom_tat/131.md) Bảng 1 | UAV giao hàng 19,96 kg, tải trên cánh 29,0 kg/m² | 28 m/s | mô phỏng, dựng từ ảnh; tải trên cánh gần của nhóm (30,3 kg/m²) |

Các UAV khác trong danh mục bay 12–20 m/s vì cánh lớn hơn so với khối lượng, ví dụ EAV-2 [[13]](tom_tat/13.md): 18,5 kg, 1,92 m², 12,1 m/s. Tốc độ phải so theo tải trên cánh, không so theo khối lượng.

## 2. Máy bay của nhóm bay được khoảng nào

Tính ở trạng thái cân bằng, không gió, bộ A 16,65 kg:

| Điều kiện | Tốc độ |
|---|---|
| Đủ cánh lái độ cao (27,5°) để bay bằng | từ 19,9 m/s |
| Đủ cánh lái để nghiêng 30° | từ 21,8 m/s |
| **Đủ cánh lái để nghiêng 45°** | **từ 24,5 m/s** |
| Đủ lực đẩy để leo 3 m/s khi nghiêng 45° | tới 25,5 m/s |
| **Đủ lực đẩy để leo thẳng 3 m/s** | **tới 27,0 m/s** |
| Pin nhiên liệu 800 W tự gánh được bay bằng | tới 31,1 m/s |
| Pin nhiên liệu 500 W (bộ B) tự gánh được bay bằng | tới 24,7 m/s |
| Ít điện nhất trên mỗi km | khoảng 20,1 m/s |

- Muốn làm được cả nghiêng 45° lẫn leo thẳng 3 m/s thì phải bay trong khoảng **24,5–27,0 m/s**. Muốn làm hai việc cùng lúc thì chỉ còn 24,5–25,5 m/s.
- 25 m/s nằm trong cả hai khoảng, tốn 5,68 Wh/km, nhiều hơn mức thấp nhất khoảng 9 %. Tốc độ tiết kiệm nhất gần như dùng hết cánh lái chỉ để bay bằng, nên không dùng được.
- Ở 13,65 kg khoảng này rộng hơn: 22,3–28,5 m/s.

![Căn cứ chọn tốc độ](../results/chon_toc_do.png)

## 3. Bằng chứng có đổi khi đổi tốc độ không

Bay lại bốn bài vừa sức của [BANG_CHUNG.md](BANG_CHUNG.md), cùng 10 chuỗi gió, 80 chuyến mỗi tốc độ:

| Tốc độ | Hỏng | Hết hỏng khi bỏ trần ga | Hết hỏng khi bỏ giới hạn cánh lái | Vẫn hỏng khi bỏ hết giới hạn |
|---|---|---|---|---|
| 22 m/s | 33/80 | 15 | 9 | 12/80 |
| 23 m/s | 23/80 | 15 | 5 | 1/80 |
| **25 m/s** | **14/80** | **12** | 2 | **0/80** |
| 27 m/s | 11/80 | 11 | 0 | 0/80 |

- **Bay chậm hơn không cứu được, mà còn hỏng nhiều hơn,** dù tính tĩnh thì leo khỏe hơn (4,48 m/s ở 22 m/s so với 3,76 m/s ở 25 m/s). Lý do chưa tách riêng; hai điều đã thấy là cánh lái chạm giới hạn lâu hơn và bộ LQI kém đi.
- **Dưới 23 m/s không nên dùng làm bằng chứng:** 12/80 chuyến vẫn hỏng dù đã bỏ hết giới hạn, tức là do bộ lái, không do linh kiện.
- **Từ 23 tới 27 m/s, trần ga vẫn là nguyên nhân chính** (15/23, 12/14, 11/11).
- **27 m/s hỏng ít hơn 25 m/s một chút** (11 so với 14). Cùng 10 chuỗi gió nên chưa kết luận được là tốt hơn.

Chuyến dài 600 s của [BANG_CHUNG.md](BANG_CHUNG.md) mục 2, 16 chuyến mỗi tốc độ:

| Tốc độ | Hỏng | Hết hỏng khi bỏ giới hạn nguồn |
|---|---|---|
| 22 m/s | 10/16 | 6 |
| 23 m/s | 10/16 | 6 |
| **25 m/s** | **9/16** | **9** |
| 27 m/s | 10/16 | 10 |

- **Hỏng do nguồn có ở mọi tốc độ,** với bộ A khi ắc quy đầu 33 % và bộ B khi ắc quy đầu 50 %.
- Ở 22 và 23 m/s, bốn chuyến không hết hỏng đều cùng một chuỗi gió (số 2) và chỉ lệch 20,8–21,9 m, sát ngưỡng 20 m. Các chuyến này có 88–91 s ga chạm trần.

## 4. Nói sao cho đúng khi viết bài

- Viết: "25 m/s là tốc độ hành trình của máy bay cùng cỡ, và nằm trong khoảng 24,5–27,0 m/s mà máy bay đủ cánh lái để nghiêng 45° và đủ lực đẩy để leo 3 m/s".
- **Không** viết "25 m/s là tốc độ tối ưu".
- Mức nghiêng 45° và leo 3 m/s do nhóm đặt khi đã dùng 25 m/s, nên mục 2 cho thấy tốc độ này **phù hợp**, không chứng minh phải là nó. Đường giao hàng P3 chỉ cần leo khoảng 1,4 m/s.
- Khoảng này hẹp vì góc cánh lái tối đa 27,5° (giả định, [25; 30]°) và khối lượng khung 11 kg (giả định, [8; 11] kg). Đổi một trong hai thì phải tính lại.
- **Năm phương pháp B1–B4b bay ở 24 m/s, không phải 25 m/s** (`VA` trong [so_sanh_phuong_phap.py](../scripts/so_sanh_phuong_phap.py), đường bay ở [KE_HOACH.md](KE_HOACH.md) mục 3 cũng tính cho 24 m/s). Ở 24 m/s, rẽ đều chỉ nghiêng được khoảng 43° trước khi hết cánh lái, leo thẳng nhanh nhất 4,05 m/s. Phải ghi rõ tốc độ của từng thí nghiệm, không gộp chung thành 25 m/s. Chưa bay năm phương pháp ở tốc độ khác.
