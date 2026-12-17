# BẢN NHÁP — Phương án để máy bay không chạm giới hạn vì thiết kế ("máy bay quá tải", "nguồn sát trần")

Việc của Issue #1, mục 2. Bản nháp, **chưa được trưởng nhóm duyệt; không chốt gì ở đây**. Mọi số lấy từ
[results/phuong_an_qua_tai.md](../results/phuong_an_qua_tai.md) (tạo bởi [scripts/phuong_an_qua_tai.py](../scripts/phuong_an_qua_tai.py)).
Phần dư lượng cánh lái và cỡ FC ở 20,72 kg dựa trên PR #5 (`results/du_luong_canh_lai.md`, nhánh `huy/du-luong-canh-lai`);
script này tái dùng hàm của PR #5 và kiểm chéo khớp (δe trim 25 m/s −20,15°, V_min bay bằng 22,22 m/s, V_max FC 24,18 m/s).

## 1. Vấn đề và tiêu chí

Ở 20,72 kg (11 kg của BM + 9,72 kg hệ nguồn, lựa chọn I2, khung và trọng tâm giữ như BM), máy bay chạm giới hạn **ngay ở
trạng thái cân bằng**, trước khi bộ điều khiển làm gì:
- **Máy bay quá tải:** bay bằng 25 m/s đã dùng δe = −20,15° trên δmax = 27,5° (dư 7,4°). Rẽ đều 45° ở 25 m/s cần δe = −33,8°
  (thiếu 6,3°): **cần thêm 13,6° so với bay bằng**. Rẽ 45° chỉ trim được từ 27,17 m/s.
- **Nguồn sát trần:** một H-500 cấp tối đa 484 W thực; bay bằng 25 m/s cần 511 W, 30 m/s cần 727 W. FC chỉ đủ tới 24,18 m/s.
- Hệ quả cho đề tài: nếu giữ nguyên, mọi bộ điều khiển đều chạm giới hạn vì **thiết kế** (không có dải tốc độ nào vừa rẽ 45°
  được vừa đủ FC), nên không tách được phần chạm giới hạn do **điều khiển**.

Tiêu chí dùng để so sánh (đều là lựa chọn của nhóm, chờ chốt):

| tiêu chí | giá trị danh định | khoảng | lý do |
|---|---|---|---|
| Điều khiển: rẽ đều ở φ_yc trim được với \|δe\|, \|δa\|, \|δr\| ≤ δmax, α ≤ 16°, θ ≤ 20° | φ_yc = 45° | **SIÊU THAM SỐ** [0; 45]° | 45° = φ_max của bao bay F1 (config `[envelope]`); nhiệm vụ chuẩn thực sự đạt 44,5° khi rẽ 90° (`results/check.txt`). 0° = chỉ bay bằng, tiêu chí của PR #5. Rẽ 45° ở 20,72 kg tương đương đòi dư lượng bay bằng ≥ 13,6° ở 25 m/s. |
| Nguồn: FC một mình đủ cho bay bằng | k_FC = 1 (484 W) | **SIÊU THAM SỐ** [0,9; 1] | 1 = chạy FC tới định mức (như PR #5); 0,9 chừa 10 % cho gió, cơ động, suy giảm — không có nguồn, lựa chọn của nhóm. |
| Tốc độ kiểm tra | 25 m/s | — | tốc độ đầu của nhiệm vụ chuẩn (`sim/kich_ban.lenh_chuan`); dư lượng nhỏ nhất trên dải 25–30 m/s nằm ở 25 m/s. |

## 2. Các phương án

### (a) Chỉnh khung theo khối lượng

**a-Δx. Lùi trọng tâm** (đặt hệ nguồn lùi về sau). Cách làm: dời tâm mô men như PR #5, ΔC_m = (Δx/c)·C_L.
Nguồn: hình học chuẩn của mô men (PR #5); Δx là SIÊU THAM SỐ (repo không có số đặt hệ nguồn).
- Số: Δx = +0,079 c (15 mm) là vừa đủ rẽ 45° ở 25 m/s; Δx = +0,1 c: dư lượng 25 m/s 13,1° (bằng) / 1,7° (rẽ 45°);
  Δx = +0,2 c: rẽ 45° trim được từ 21,52 m/s. V_max FC gần như không đổi (24,0–23,9 m/s): **không chữa được nguồn**.
- Ưu: không đổi khung, không thêm khối lượng. Nhược: giảm dự trữ ổn định tĩnh (0,488 → 0,388 c ở +0,1 c, 0,288 c ở +0,2 c);
  phải đo được trọng tâm khi lắp thật.

**a-C_m0. Đổi góc đặt đuôi ngang** (xấp xỉ của nhóm: tăng C_m0, bỏ qua thay đổi C_L0 và lực cản cân bằng).
ΔC_m0 tương đương một độ lệch cánh lái cố định δ0 = ΔC_m0/|C_mδe|; góc đặt đuôi thật cần thêm hệ số hiệu quả cánh lái
mà BM Bảng E.2 không cho, nên **chưa quy được ra độ của đuôi — dừng ở ΔC_m0**.
- Số: ΔC_m0 = +0,102 (δ0 ≈ 5,9°) vừa đủ rẽ 45° ở 25 m/s; +0,05 chưa đủ (thiếu 3,2°). V_max FC 24,0–24,1 m/s: không chữa nguồn.
- Ưu: không đổi dự trữ ổn định tĩnh (khác a-Δx). Nhược: chỉ đúng quanh một tốc độ (dư lượng ở tốc độ cao giảm theo), cần
  số hình học đuôi để làm thật.

**a-S. Phóng khung** (xấp xỉ của nhóm: phóng đồng dạng toàn khung theo diện tích k_S, giữ hệ số không thứ nguyên, động cơ
và cánh quạt BM, chưa cộng khối lượng cánh to hơn).
- Giữ W/S như Aerosonde BM 11 kg (20,0 kg/m², S = 1,036 m², k_S = 1,88): rẽ 45° từ 20,63 m/s nhưng **FC chỉ đủ tới 21,0 m/s**,
  bay 25 m/s cần 712 W, ở 30 m/s ga 1,02 (> 1, động cơ BM không đủ).
- W/S 29,0 kg/m² như UAV ~20 kg của bài 131 (tóm tắt 131, Bảng 1, §2.1; k_S = 1,30): rẽ 45° từ 24,14 m/s, FC đủ tới 23,0 m/s.
- Kết luận: cánh to chữa được cánh lái nhưng **làm nguồn tệ hơn** (lực cản ký sinh tỉ lệ S): sai hướng với "nguồn sát trần".

### (b) Giảm khối lượng hệ nguồn

Linh kiện và số lấy từ config `[mass]` (MODEL.md 2.4) và tóm tắt bài đã có:
- **b1. Bình H₂ nhỏ:** hệ bình Type III 5 L 35 MPa 1,85 kg + 0,12 kg H₂ của bài 29 (tóm tắt 29, Bảng 4–6) thay bình Ion Tiger
  3,80 kg (500 g H₂): −1,83 kg → 18,89 kg. Đổi lại thời gian H₂ ở 35 A giảm từ 15,8 h xuống 3,8 h (Faraday, script).
- **b2. Ắc quy 13s1p** thay 13s2p (cell A123 70 g, datasheet trong config): −0,91 kg → 19,81 kg. Năng lượng dùng được 98,7 → 49,3 Wh;
  dòng xả tối đa 70 A/nhánh vẫn ≈ 3 kW ở bus 44 V, dư cho đỉnh ≈ 1,37 kW của ga = 1 (PR #5 Bảng 5).
- **b3 = b1 + b2:** 17,98 kg. FC đủ tới 25,16 m/s (cần 479 W ở 25 m/s), nhưng rẽ 45° ở 25 m/s vẫn thiếu 1,2° (từ 25,41 m/s).
- Không giảm được: stack (đổi stack là đổi công suất, ngược mục tiêu), siêu tụ (2 module cần cho điện áp bus), DC/DC.
- Ưu: chữa cả hai giới hạn cùng lúc; không phải đổi mô hình khí động. Nhược: độ bền bay giảm ~4 lần (b1); ắc quy ít năng lượng
  hơn để bù khi FC thiếu (b2). Theo quét khối lượng, FC đủ ở 25 m/s cần m ≲ 18,5 kg (nội suy giữa 17,98 và 19,0 kg trong Bảng 3);
  với k_FC = 0,9 thì kể cả 16 kg cũng chỉ đủ tới 24,35 m/s.

### (c) Đổi sang khung khác cỡ ~20 kg

Các khung cỡ này trong `docs/tom_tat/`, **không khung nào có bộ hệ số khí động đầy đủ kiểu BM Bảng E.2** trong tóm tắt:

| khung | khối lượng, cánh | tốc độ | có gì | tóm tắt |
|---|---|---|---|---|
| UAV giao hàng dựng theo Zipline | 19,96 kg; tải cánh 29,0 kg/m² | 28 m/s | quán tính; khí động tính bằng CVLM, chưa có số hệ số trong tóm tắt | 131 (Bảng 1, §2.1) |
| EAV-2 (KARI) | 18,5 kg; S 1,92 m², sải 6,9 m, dây cung 0,32 m | hành trình 12,1, thất tốc 9,8 m/s | hình học, bay thật | 13 (Bảng I) |
| UAV FC 500 W của bài 29 | 22,14 kg; S 1,372 m², AR 11,66 | hành trình 15 m/s | C_Lmax 1,3, C_Dmin 0,04, e 0,75; tóm tắt ghi mâu thuẫn số liệu | 29 (Bảng 3) |
| Ion Tiger (NRL) | 15,9 kg; sải 5,2 m | — | không có S, không có hệ số | 12 |

Định lượng (chỉ diện tích cánh của khung thật + hệ số BM, nên chỉ để thấy xu hướng): c1 (S của bài 29) FC chỉ đủ tới 19,3 m/s,
c2 (S của EAV-2) tới 17,3 m/s — hai khung này là khung bay chậm, không hợp nhiệm vụ 25–30 m/s. Khung bài 131 hợp cỡ và tốc độ
nhất, nhưng **chưa có nguồn hệ số khí động đọc được: dừng ở đây**; cần tìm bài/bộ dữ liệu công khai có đủ hệ số và đọc
toàn văn trước khi dùng. Đổi khung cũng làm mất mốc kiểm chứng BM (sách, `mavsim_public`).

### (d) Giới hạn dải tốc độ nhiệm vụ theo cỡ nguồn ("nguồn sát trần")

Bay bằng, phương án G (20,72 kg) — Bảng 2 của kết quả:

| V_a [m/s] | dư lượng bằng [°] | φ lớn nhất trim được [°] | FC cần [W] | ắc quy 13s2p bù được |
|---|---|---|---|---|
| 22 | −0,7 | không trim được | 429 | không cần |
| 23 | 2,3 | 19,2 | 452 | không cần |
| 24 | 5,0 | 28,5 | 479 | không cần |
| 25 | 7,4 | 35,0 | 511 | 227 phút (thiếu 26 W) |
| 30 | 15,8 | 45 | 727 | 24 phút (thiếu 243 W) |

- Cách làm: đặt tốc độ hành trình trong [V_min; V_max FC] và giới hạn góc nghiêng theo tốc độ; đoạn 30 m/s của nhiệm vụ chuẩn
  để ắc quy bù (đúng kiểu "ắc quy bù đỉnh" của hệ lai). Không đổi phần cứng.
- Nhược: với khung gốc, ở 23–24 m/s chỉ rẽ được 19–28°, thấp hơn φ_max 45° mà bộ lái đang dùng; rẽ 90° của nhiệm vụ chuẩn sẽ
  chạm giới hạn cánh lái **vì thiết kế**. Ở b3 + Δx = +0,1 c (K3) rẽ 45° được từ 23 m/s.
- Ảnh hưởng đề tài: chỉ đổi nhiệm vụ (`sim/kich_ban`), không đổi mô hình; nhưng phải ghi rõ dải tốc độ là ràng buộc thiết kế.

## 3. Bảng tổng hợp (số của script)

Dư lượng ở 25 m/s (bay bằng / rẽ 45°); V_min rẽ 45° = tốc độ nhỏ nhất trim được rẽ 45°; V_max FC = tốc độ bay bằng lớn nhất FC
một mình đủ (484 W / 436 W).

| mã | phương án | m [kg] | dư lượng 25 m/s [°] | V_min rẽ 45° [m/s] | V_max FC 100 % / 90 % [m/s] | đạt ĐK / FC ở 25 m/s |
|---|---|---|---|---|---|---|
| G | gốc | 20,72 | 7,4 / −6,3 | 27,17 | 24,18 / 22,34 | không / không |
| a1 | Δx = +0,1 c | 20,72 | 13,1 / 1,7 | 24,39 | 24,02 / 22,18 | có / không |
| a2 | Δx = +0,2 c | 20,72 | 18,8 / 9,7 | 21,52 | 23,86 / 22,01 | có / không |
| a5 | ΔC_m0 = +0,102 | 20,72 | 13,6 / 0,0 | 25,00 | 24,02 / 22,20 | vừa đủ / không |
| a6 | W/S 29 kg/m² | 20,72 | 13,7 / 2,4 | 24,14 | 23,02 / 21,57 | có / không |
| a7 | W/S như BM | 20,72 | 20,4 / 11,2 | 20,63 | 21,00 / 19,85 | có / không |
| b1 | bình H₂ bài 29 | 18,89 | 9,8 / −2,9 | 26,01 | 24,88 / 23,34 | không / không |
| b3 | b1 + ắc quy 13s1p | 17,98 | 11,0 / −1,2 | 25,41 | 25,16 / 23,71 | không / có |
| K1 | b3 + ΔC_m0 = +0,019 | 17,98 | 12,2 / 0,0 | 25,00 | 25,13 / 23,68 | vừa đủ / có |
| **K3** | **b3 + Δx = +0,1 c** | 17,98 | 16,0 / 5,8 | **22,83** | **25,03** / 23,57 | **có / có** |
| K4 | b3 + ΔC_m0 = +0,15 | 17,98 | 20,3 / 8,1 | 22,58 | 24,91 / 23,48 | có / không (cần 488 W) |

Đầy đủ (a3, a4, b2, c1, c2, K2, ga ở 30 m/s, FC cần ở 30 m/s, bảng quét và hình): `results/phuong_an_qua_tai.md`, `.png`.

## 4. Đề xuất cho nhóm chốt (không tự chốt)

1. **Không phương án đơn lẻ nào đạt cả hai tiêu chí ở 25 m/s.** Chỉnh khung (Δx, C_m0, S) chỉ chữa cánh lái; giảm khối lượng
   (b) là cách duy nhất chữa nguồn, nhưng một mình chưa đủ cho cánh lái. Phóng cánh làm nguồn tệ hơn.
2. Ứng viên nhỏ nhất đạt cả hai: **K3 = bình H₂ nhỏ + ắc quy 13s1p + trọng tâm lùi 0,1 c** (17,98 kg; dải dùng được với rẽ 45°:
   22,83–25,03 m/s; dự trữ ổn định tĩnh 0,388 c). FC ở 25 m/s vẫn **sát trần** (483 W / 484 W); với k_FC = 0,9 chỉ tới 23,57 m/s.
   Cái giá: H₂ 3,8 h thay 15,8 h, ắc quy 49 Wh.
3. Kèm (d): đổi nhiệm vụ chuẩn sang hành trình ~23–24 m/s (trong dải K3, FC còn dư), đoạn tốc độ cao để ắc quy bù (30 m/s:
   thiếu ≈ 226 W, 13s1p chịu ≈ 13 phút). Như vậy chạm giới hạn ở đoạn tốc độ cao/rẽ gắt là **do điều khiển và nhiệm vụ đòi**,
   không phải do trim.
4. Nhóm cần chốt: φ_yc (45° hay nhỏ hơn), k_FC, Δx thật (cần bố trí hệ nguồn), có chấp nhận giảm độ bền bay (b1) không, và có
   tìm khung khác (c) không. Nếu không muốn đổi hệ nguồn thì phương án còn lại là (d) + a-Δx với khung gốc, chấp nhận dải
   22,2–24,2 m/s bay bằng và giới hạn góc nghiêng theo tốc độ.

## 5. Giới hạn của bản nháp
- Phóng khung, ΔC_m0, hình học khung khác: xấp xỉ của nhóm (ghi ở từng mục). Chưa cộng khối lượng cánh to hơn.
- Chỉ trim ổn định (bay bằng, rẽ đều); gió giật và chuyển tiếp chưa xét. Lực cản cánh lái theo C_Dδe·δe như repo (PR #5: V_max FC nhạy với lựa chọn này).
- Khối lượng bình của bài 29 lấy từ tóm tắt bài 29 (bài có ghi chú mâu thuẫn số liệu ở phần hiệu năng, không ở khối lượng).

## Nguồn mới cần thêm vào LITERATURE.md
Không có nguồn mới: bản nháp chỉ dùng các bài đã có tóm tắt trong `docs/tom_tat/` (12, 13, 29, 131) và BM. Phương án (c) cần
tìm thêm nguồn có bộ hệ số khí động đầy đủ cho UAV cánh bằng ~20 kg (chưa tìm, chưa đọc).
