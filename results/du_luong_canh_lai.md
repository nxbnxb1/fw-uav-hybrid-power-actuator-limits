# BẢN NHÁP — Dư lượng cánh lái độ cao và cỡ pin nhiên liệu theo vận tốc

Tạo bởi `scripts/du_luong_canh_lai.py` (mọi số và bảng dưới đây do script tính). Bản nháp, chưa được trưởng nhóm duyệt.

## Mục đích
Làm việc còn mở ở [docs/MODEL.md](../docs/MODEL.md) mục 6: kiểm tra lại (1) dư lượng cánh lái độ cao ở 20,72 kg khi trọng tâm dịch do lắp hệ nguồn, và (2) cỡ pin nhiên liệu (một stack H-500) so với vận tốc hành trình.

## Thiết lập
- Mô hình: máy bay 6 bậc tự do BM của repo (`sim/mav.py`), khối lượng 11 kg (BM Bảng E.1, chưa có hệ nguồn) và 20,72 kg (lựa chọn I2). Trim như `sim/trim.py` (BM mục 5.3), cánh thăng bằng, không gió; cận δe nới ra ±1,2 rad để giải được cả trim vượt giới hạn. δe trim không phụ thuộc quán tính, nên không cần quét k_J.
- Quy ước dấu (BM): δe > 0 là mép sau cánh lái xuống, gây mô men chúc mũi (C_mδe = −0,99). δe trim âm = cánh lái đang nâng mũi. **Dư lượng lên** (còn lại để nâng mũi) = δmax − |δe| khi δe < 0, tức δmax + δe; **dư lượng xuống** = δmax − δe.
- Giới hạn góc cánh lái δmax = 27,5° (config `[actuators]`), siêu tham số [25,0; 30,0]°. Hợp lệ khi đồng thời |δe| ≤ δmax, 0 ≤ ga ≤ 1, α ≤ 16° và θ ≤ 20° (bao bay F1).
- Dịch trọng tâm Δx (dương = về phía đuôi), dịch tâm mô men chuẩn: M_y += −Δx·F_z, M_z += Δx·F_y trong hệ trục thân của `sim/mav.py`, tức ΔC_m ≈ (Δx/c)·C_L. Làm trong script (hàm bọc), không sửa `sim/*.py`.
- **Δx là siêu tham số, giả thiết của bản nháp** (repo không có nguồn cho vị trí trọng tâm khi lắp hệ nguồn): Δx ∈ ±(m_thêm/m)·c = ±0,469 c = ±89 mm, tức khối tâm của 9,72 kg hệ nguồn nằm trong phạm vi một dây cung trung bình c = 0,19 m trước hoặc sau trọng tâm BM. Đầu sau gần điểm trung hòa: dự trữ ổn định tĩnh của BM là −C_mα/C_Lα = 0,488 c, còn 0,019 c ở Δx = +0,469 c. Đầu trước đối xứng. Dự trữ ổn định tĩnh ở mỗi Δx (tuyến tính) = 0,488 − Δx/c.
- Góc leo theo nhiệm vụ chuẩn (`sim/kich_ban.lenh_chuan`): lệnh độ cao +100 m lúc 20 s, tốc độ 25 m/s tới lúc 100 s → góc leo trung bình nhỏ nhất để xong trước khi đổi tốc độ **γ_nv = 2,87°**. Thêm 8° (docs/LUA_CHON.md mục J), góc ứng với θ = θ_max = 20° (vòng độ cao của bộ lái mốc bão hòa ở đây khi lệnh bước 100 m) và góc lớn nhất ở ga = 1.
- Công suất FC phải cấp nếu một mình lo toàn tải = (P_động cơ + 20 W thiết bị điện tử)/η, η = 0,95 (cùng cách tính cột "cần ở bus" của MODEL.md 2.4). FC cấp tối đa = stack H-500 ở 35 A định mức (505 W thô theo đường U-I đã khớp) trừ phụ trợ: 484 W với 4 % (danh định), [474; 495] W với phụ trợ [6; 2] %.

## Kết quả chính
1. **Kiểm chéo đạt.** Ở Δx = 0, δe trim của script trùng `sim/trim.py` chạy lại (lệch 1e-14° ở 20,72 kg, 2e-14° ở 11 kg) và trùng `results/check.txt` tới 0,005° (check.txt làm tròn 0,01°) ở mọi tốc độ mà trim của repo hội tụ. Công suất động cơ ở 11 kg: 382 W (25 m/s), 611 W (30 m/s), 848 W (leo 8° ở 25 m/s), như MODEL.md 2.3 và LUA_CHON.md mục J (382, 611, 848 W).
2. **Ở 20,72 kg, trọng tâm như BM (Δx = 0):** dư lượng lên 7,4° ở 25 m/s, 15,8° ở 30 m/s, và về 0 ở **22,22 m/s** (δmax 27,5°; 21,46–23,06 m/s với δmax 30–25°). Ở 11 kg dư lượng lên còn 12,1° ngay ở 20 m/s. Dư lượng xuống luôn ≥ 20,4° trên cả lưới Δx × V_a: chiều bị giới hạn là chiều nâng mũi.
3. **δe trim rất nhạy với trọng tâm:** mỗi 0,1 c (= 19 mm) dịch về sau làm δe trim bớt âm 5,7° ở 25 m/s và 7,3° ở 22 m/s. Dư lượng lên hết khi trọng tâm dịch lên trước 24 mm (0,129 c) ở 25 m/s và 75 mm (0,397 c) ở 30 m/s; ở 22,3 m/s chỉ cần 0,7 mm. Ở đầu trước của khoảng (Δx = −0,469 c) chỉ trim được từ 31,21 m/s.
4. **Trọng tâm lùi làm rộng dải bay:** tốc độ nhỏ nhất trim được (δmax 27,5°, gồm cả α ≤ 16°) là 19,81 m/s ở Δx = +0,1 c và 18,12 m/s ở +0,2 c (dự trữ ổn định tĩnh còn 0,29 c); từ Δx = +0,2 c giới hạn ở tốc độ thấp là góc tấn 16° (F1), không còn là cánh lái.
5. **Pin nhiên liệu (một H-500, 484 W thực) đủ cho bay bằng tới 24,18 m/s** ở 20,72 kg, Δx = 0 (23,83–24,50 m/s với phụ trợ 6–2 %; 23,44–24,90 m/s trên cả khoảng Δx). Số này **cao hơn 23,3 m/s ở MODEL.md 2.4**: 23,3 m/s được tái tạo (23,32 m/s) khi so (P_đc + 20 W)/η với η·P_FC = 460 W, tức hiệu suất bộ biến đổi bị tính hai lần. `sim/model.py` chỉ tính một lần: giữ trim 20 s với FC ở 35 A, ắc quy 0 W, ở 24,0 m/s siêu tụ trung bình −4,7 W (không phải xả), ở 24,5 m/s siêu tụ phải xả 10,0 W. Vậy dải bay bằng chỉ bằng FC ở Δx = 0 là **22,22–24,18 m/s** (cận dưới khớp 22,3 m/s của MODEL.md trong 0,1 m/s). Ở 25 m/s FC thiếu 26 W, ở 30 m/s thiếu 243 W. Ở 11 kg cùng stack đủ tới 26,46 m/s.
6. **Leo và độ nhạy công suất:** ở 20,72 kg, leo γ_nv = 2,87° ở 25 m/s cần 845 W từ nguồn, FC thiếu 361 W; leo 8° (LUA_CHON.md mục J) không trim được (cần ga 1,03); góc leo ổn định lớn nhất ở ga = 1 là 6,92°. Câu trả lời về cỡ FC nhạy với dấu của lực cản cánh lái độ cao: nếu dùng C_Dδe·|δe| (BM Eq. 4.7) thay cho C_Dδe·δe (Eq. 4.25, repo đang dùng), FC chỉ đủ tới 21,57 m/s ở Δx = 0, thấp hơn tốc độ nhỏ nhất trim được, nên dải bay chỉ bằng FC rỗng.

## Bảng 1. Trim bay bằng, trọng tâm như BM (Δx = 0)

δmax = 27,5°. "FC cần" = (P_động cơ + 20 W)/0,95; "FC dư" = 484 W − FC cần (âm: ắc quy phải bù đúng chừng ấy ở đầu cực, vì bộ biến đổi của ắc quy cùng η).

| Khối lượng | V_a [m/s] | α [°] | δe [°] | dư lên [°] | dư xuống [°] | ga | P_động cơ [W] | FC cần [W] | FC dư [W] | hợp lệ |
|---|---|---|---|---|---|---|---|---|---|---|
| 11 kg | 20,0 | 5,85 | −15,42 | 12,08 | 42,92 | 0,630 | 233 | 267 | 218 | có |
| 11 kg | 22,0 | 4,41 | −11,41 | 16,09 | 38,91 | 0,686 | 284 | 320 | 165 | có |
| 11 kg | 22,3 | 4,22 | −10,90 | 16,60 | 38,40 | 0,695 | 292 | 329 | 156 | có |
| 11 kg | 23,0 | 3,82 | −9,79 | 17,71 | 37,29 | 0,715 | 314 | 351 | 133 | có |
| 11 kg | 25,0 | 2,85 | −7,10 | 20,40 | 34,60 | 0,774 | 382 | 423 | 61 | có |
| 11 kg | 28,0 | 1,76 | −4,10 | 23,40 | 31,60 | 0,864 | 509 | 557 | −72 | có |
| 11 kg | 30,0 | 1,21 | −2,57 | 24,93 | 30,07 | 0,925 | 611 | 665 | −180 | có |
| 20,72 kg | 20,0 | 13,15 | −35,61 | −8,11 | 63,11 | 0,685 | 355 | 395 | 90 | không |
| 20,72 kg | 22,0 | 10,47 | −28,19 | −0,69 | 55,69 | 0,727 | 387 | 429 | 56 | không |
| 20,72 kg | 22,3 | 10,12 | −27,24 | 0,26 | 54,74 | 0,734 | 393 | 435 | 49 | có |
| 20,72 kg | 23,0 | 9,37 | −25,16 | 2,34 | 52,66 | 0,751 | 409 | 452 | 33 | có |
| 20,72 kg | 25,0 | 7,56 | −20,15 | 7,35 | 47,65 | 0,801 | 465 | 511 | −26 | có |
| 20,72 kg | 28,0 | 5,53 | −14,52 | 12,98 | 42,02 | 0,882 | 577 | 628 | −144 | có |
| 20,72 kg | 30,0 | 4,49 | −11,66 | 15,84 | 39,16 | 0,939 | 671 | 727 | −243 | có |

## Bảng 2. δe trim bay bằng ở 20,72 kg theo dịch trọng tâm Δx (ô: δe [°] / dư lên [°])

Dư lên âm = không trim được với δmax 27,5°. Δx > 0 là trọng tâm lùi về sau.

| Δx/c | Δx [mm] | dự trữ ổn định tĩnh [c] | 20,0 m/s | 22,0 m/s | 22,3 m/s | 23,0 m/s | 25,0 m/s | 28,0 m/s | 30,0 m/s |
|---|---|---|---|---|---|---|---|---|---|
| −0,469 | −89 | 0,957 | −68,8 / −41,3 | −62,4 / −34,9 | −60,6 / −33,1 | −56,6 / −29,1 | −46,9 / −19,4 | −36,0 / −8,5 | −30,4 / −2,9 |
| −0,200 | −38 | 0,688 | −53,1 / −25,6 | −42,8 / −15,3 | −41,5 / −14,0 | −38,6 / −11,1 | −31,6 / −4,1 | −23,7 / 3,8 | −19,6 / 7,9 |
| −0,100 | −19 | 0,588 | −44,4 / −16,9 | −35,5 / −8,0 | −34,4 / −6,9 | −31,9 / −4,4 | −25,9 / 1,6 | −19,1 / 8,4 | −15,6 / 11,9 |
| 0,000 | 0 | 0,488 | −35,6 / −8,1 | −28,2 / −0,7 | −27,2 / 0,3 | −25,2 / 2,3 | −20,1 / 7,4 | −14,5 / 13,0 | −11,7 / 15,8 |
| 0,100 | 19 | 0,388 | −26,8 / 0,7 | −20,9 / 6,6 | −20,1 / 7,4 | −18,4 / 9,1 | −14,4 / 13,1 | −9,9 / 17,6 | −7,7 / 19,8 |
| 0,200 | 38 | 0,288 | −18,0 / 9,5 | −13,5 / 14,0 | −13,0 / 14,5 | −11,7 / 15,8 | −8,7 / 18,8 | −5,4 / 22,1 | −3,7 / 23,8 |
| 0,300 | 57 | 0,188 | −9,2 / 18,3 | −6,2 / 21,3 | −5,8 / 21,7 | −5,0 / 22,5 | −3,0 / 24,5 | −0,8 / 26,7 | 0,3 / 27,8 |
| 0,400 | 76 | 0,088 | −0,4 / 27,1 | 1,2 / 28,7 | 1,4 / 28,9 | 1,8 / 29,3 | 2,7 / 30,2 | 3,8 / 31,3 | 4,3 / 31,8 |
| 0,469 | 89 | 0,019 | 5,7 / 33,2 | 6,2 / 33,7 | 6,3 / 33,8 | 6,4 / 33,9 | 6,7 / 34,2 | 7,0 / 34,5 | 7,1 / 34,6 |

## Bảng 3. Dịch trọng tâm làm hết dư lượng (bay bằng, 20,72 kg)

Δx [mm] (âm = lên trước) mà tại đó δe trim = −δmax (hết dư lượng lên). Trọng tâm ở trước giá trị này thì không trim được ở tốc độ đó. Cột cuối: Δx làm hết dư lượng xuống (δe = +δmax) trước điểm trung hòa.

| V_a [m/s] | δmax 25° | δmax 27,5° | δmax 30° | hết dư lượng xuống (27,5°) |
|---|---|---|---|---|
| 20,0 | 23,0 (0,121 c) | 17,6 (0,092 c) | 12,1 (0,064 c) | không có (Δx < điểm trung hòa) |
| 22,0 | 8,3 (0,044 c) | 1,8 (0,009 c) | −4,7 (−0,025 c) | không có (Δx < điểm trung hòa) |
| 22,3 | 6,0 (0,031 c) | −0,7 (−0,004 c) | −7,4 (−0,039 c) | không có (Δx < điểm trung hòa) |
| 23,0 | 0,5 (0,002 c) | −6,6 (−0,035 c) | −13,7 (−0,072 c) | không có (Δx < điểm trung hòa) |
| 25,0 | −16,1 (−0,085 c) | −24,5 (−0,129 c) | −32,8 (−0,173 c) | không có (Δx < điểm trung hòa) |
| 28,0 | −43,6 (−0,229 c) | −53,9 (−0,284 c) | −64,3 (−0,339 c) | không có (Δx < điểm trung hòa) |
| 30,0 | −63,5 (−0,334 c) | −75,4 (−0,397 c) | −87,4 (−0,460 c) | không có (Δx < điểm trung hòa) |

## Bảng 4. Dải bay bằng dùng được chỉ bằng pin nhiên liệu theo Δx (20,72 kg)

V_min = tốc độ nhỏ nhất trim được (|δe| ≤ δmax và α ≤ 16°); V_max FC = tốc độ lớn nhất mà FC một mình cấp đủ. Dải dùng được (danh định: δmax 27,5°, phụ trợ 4 %) = [V_min; V_max FC]. Tốc độ lớn nhất ở ga = 1: 32,08 m/s (Δx = 0), 32,34–31,82 m/s ở hai đầu khoảng Δx; 11 kg: 32,44 m/s.

| Δx/c | Δx [mm] | V_min δmax 25° | V_min 27,5° | V_min 30° | V_max FC phụ trợ 6 % | 4 % | 2 % | 4 %, nếu C_Dδe·\|δe\| | dải danh định [m/s] |
|---|---|---|---|---|---|---|---|---|---|
| −0,469 | −89 | không có | 31,21 | 30,15 | 24,57 | 24,90 | 25,23 | không có | rỗng |
| −0,200 | −38 | 27,42 | 26,42 | 25,52 | 24,15 | 24,49 | 24,81 | 19,82 | rỗng |
| −0,100 | −19 | 25,33 | 24,40 | 23,57 | 23,99 | 24,33 | 24,66 | 20,82 | rỗng |
| 0,000 | 0 | 23,06 | 22,22 | 21,46 | 23,83 | 24,18 | 24,50 | 21,57 | 22,22–24,18 |
| 0,100 | 19 | 20,56 | 19,81 | 19,14 | 23,67 | 24,02 | 24,35 | 22,21 | 19,81–24,02 |
| 0,200 | 38 | 18,12 | 18,12 | 18,12 | 23,52 | 23,86 | 24,19 | 22,77 | 18,12–23,86 |
| 0,300 | 57 | 18,00 | 18,00 | 18,00 | 23,36 | 23,71 | 24,04 | 23,28 | 18,00–23,71 |
| 0,400 | 76 | 17,88 | 17,88 | 17,88 | 23,20 | 23,55 | 23,88 | 23,55 | 17,88–23,55 |
| 0,469 | 89 | 17,79 | 17,79 | 17,79 | 23,09 | 23,44 | 23,78 | 23,44 | 17,79–23,44 |
| 11 kg, 0 | 0 | | 16,19 | | | 26,46 | | | 16,19–26,46 |

"không có": ở cột V_min là không trim được ở tốc độ nào có ga ≤ 1; ở cột V_max FC là FC không đủ ở tốc độ nào trong 18–36 m/s. V_max FC tăng khi trọng tâm lên trước chủ yếu vì số hạng C_Dδe·δe có dấu: δe càng âm thì lực cản càng giảm (xem Giả thiết và giới hạn); với C_Dδe·|δe| xu hướng đảo lại.

Kiểm tra bằng mô hình đầy đủ `sim/model.HybridUAV` (Δx = 0, giữ lệnh trim 20 s, FC được yêu cầu 35 A, ắc quy 0 W; công suất siêu tụ trung bình 5 s cuối, dương = siêu tụ phải xả bù):

| V_a [m/s] | V_a cuối [m/s] | công suất siêu tụ [W] | số bước ga bị cắt vì nguồn |
|---|---|---|---|
| 24,0 | 24,00 | −4,7 | 0 |
| 24,5 | 24,50 | 10,0 | 0 |

## Bảng 5. Leo ở 25 m/s (tốc độ leo của nhiệm vụ chuẩn), Δx = 0

Công suất FC tối đa 484 W (phụ trợ 4 %). "Phần ắc quy" = FC cần − FC tối đa = công suất đầu cực mà ắc quy phải bù (bộ biến đổi của ắc quy cùng η = 0,95). Lực đẩy BM nằm trên trục x_b qua trọng tâm nên leo không thêm mô men chúc ngóc: δe khi leo ít âm hơn khi bay bằng (lực nâng cần = W cos γ).

| Khối lượng | góc leo | γ [°] | tốc độ lên [m/s] | α [°] | θ [°] | δe [°] | ga | P_động cơ [W] | FC cần [W] | phần ắc quy [W] | hợp lệ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 kg | γ_nv | 2,87 | 1,25 | 2,83 | 5,69 | −7,05 | 0,824 | 540 | 590 | 106 | có |
| 11 kg | 8° (LUA_CHON J) | 8,00 | 3,48 | 2,76 | 10,76 | −6,86 | 0,905 | 848 | 913 | 429 | có |
| 11 kg | θ = θ_max | 17,47 | 7,50 | 2,53 | 20,00 | −6,22 | 1,04 (> 1) | — | — | — | không |
| 11 kg | ga = 1 | 14,72 | 6,35 | 2,61 | 17,33 | −6,44 | 1,000 | 1283 | 1372 | 888 | có |
| 20,72 kg | γ_nv | 2,87 | 1,25 | 7,48 | 10,35 | −19,93 | 0,890 | 783 | 845 | 361 | có |
| 20,72 kg | 8° (LUA_CHON J) | 8,00 | 3,48 | 7,29 | 15,29 | −19,38 | 1,03 (> 1) | — | — | — | không |
| 20,72 kg | θ = θ_max | 12,97 | 5,61 | 7,03 | 20,00 | −18,67 | 1,14 (> 1) | — | — | — | không |
| 20,72 kg | ga = 1 | 6,92 | 3,01 | 7,33 | 14,25 | −19,51 | 1,000 | 1283 | 1372 | 888 | có |

Tốc độ lên cao ổn định mà FC một mình cấp được (bay bằng còn dư công suất), Δx = 0, phụ trợ 4 %:

| V_a [m/s] | 20,0 | 22,0 | 22,3 | 23,0 | 25,0 | 28,0 | 30,0 |
|---|---|---|---|---|---|---|---|
| 11 kg [m/s] | 1,53 | 1,20 | 1,14 | 0,99 | 0,47 | FC thiếu | FC thiếu |
| 20,72 kg [m/s] | 0,32 | 0,21 | 0,19 | 0,12 | FC thiếu | FC thiếu | FC thiếu |

## Kiểm chéo với kết quả trim đang có trong repo

20,72 kg, Δx = 0: `results/check.txt` (tạo bởi `scripts/run_check.py` qua `sim/trim.py`) so với script này.

| V_a [m/s] | δe check.txt [°] | δe sim/trim.py chạy lại [°] | δe script [°] | α check.txt / script [°] | P_động cơ check.txt / script [W] | phần dư check.txt / script |
|---|---|---|---|---|---|---|
| 20,0 | −34,38 | −34,38 | −35,61 | 12,88 / 13,15 | 373 / 355 | 1.6e-01 / 4.9e-15 |
| 22,0 | −28,19 | −28,19 | −28,19 | 10,47 / 10,47 | 387 / 387 | 8.2e-15 / 8.9e-15 |
| 25,0 | −20,15 | −20,15 | −20,15 | 7,56 / 7,56 | 465 / 465 | 5.5e-15 / 5.5e-15 |
| 28,0 | −14,52 | −14,52 | −14,52 | 5,53 / 5,53 | 577 / 577 | 1.8e-15 / 1.2e-14 |
| 30,0 | −11,66 | −11,66 | −11,66 | 4,49 / 4,49 | 671 / 671 | 8.0e-15 / 4.4e-15 |

Ở 20 m/s `sim/trim.py` dừng ở cận δe = −0,6 rad (−34,38°) với phần dư 1,6e−01 (chưa hội tụ); với cận rộng, trim hội tụ ở −35,61°. Cả hai đều vượt giới hạn, kết luận của MODEL.md 2.4 không đổi; chỉ con số "−34°" là cận của bộ giải, không phải δe trim.

11 kg, Δx = 0: `sim/trim.py` so với script.

| V_a [m/s] | δe sim/trim.py [°] | δe script [°] | P_động cơ sim/trim.py / script [W] |
|---|---|---|---|
| 20,0 | −15,418 | −15,418 | 233,2 / 233,2 |
| 22,0 | −11,413 | −11,413 | 283,9 / 283,9 |
| 25,0 | −7,102 | −7,102 | 382,0 / 382,0 |
| 28,0 | −4,098 | −4,098 | 509,1 / 509,1 |
| 30,0 | −2,575 | −2,575 | 611,3 / 611,3 |

## Giả thiết và giới hạn
- Khoảng Δx = ±0,469 c là giả thiết của bản nháp (không có nguồn trong repo); chỉ xét dịch dọc x_b, không dịch theo z_b. Giả thiết hệ số khí động BM lấy quanh trọng tâm của chính BM và không đổi khi lắp hệ nguồn (hình dạng ngoài không đổi). Đường lực đẩy đi qua trọng tâm (như BM); nếu lệch thì có thêm mô men không xét ở đây.
- Chỉ là trim ổn định. Cơ động (kéo lên, rẽ có hệ số tải > 1) và gió giật cần thêm cánh lái nâng mũi, nên dư lượng ở đây là cận trên của phần còn lại cho điều khiển.
- Lực cản cánh lái độ cao theo BM Eq. 4.25 (C_Dδe·δe, lựa chọn của repo, MODEL.md 2.2): với δe âm số hạng này làm giảm lực cản. Nếu dùng Eq. 4.7 (C_Dδe·|δe|), công suất động cơ ở 25 m/s, 20,72 kg, Δx = 0 là 527 W thay vì 465 W (13,3 %). Một phần chênh lệch công suất theo Δx (Bảng 4) đến từ số hạng này.
- Công suất: ESC không tổn hao, hiệu suất bộ biến đổi không đổi 0,95, thiết bị điện tử 20 W (giá trị THIẾT KẾ chưa có nguồn, LUA_CHON.md mục K). Công suất FC lấy ở 35 A trên đường U-I của sổ tay (mặt biển, nhiệt độ vận hành); không xét quá độ nhiệt và suy giảm tuổi thọ.
- 11 kg là máy bay BM chưa có hệ nguồn nào, chỉ để so sánh; trường hợp này không có Δx.
- γ_nv là góc trung bình nhỏ nhất; bộ lái mốc của repo lệnh θ tới θ_max, tức leo dốc hơn nhiều (dòng "θ = θ_max" ở Bảng 5 cần ga > 1, không leo ổn định được).

![δe trim, dư lượng, dải bay, công suất](du_luong_canh_lai.png)
