# Bảng các nghiên cứu liên quan

Lập ngày 31/12/2026. 29 bài đã đọc toàn văn (27 dòng, hai dòng gộp hai bài), chấm cùng một bộ tiêu chí; số trang là trang của file PDF. Số trong ngoặc vuông là số ở [LITERATURE.md](LITERATURE.md).

✓: có. (✓): chỉ một phần, ví dụ chỉ chặn lệnh, chỉ có gió đều, hoặc chỉ nhìn trước vài giây. –: không thấy trong bài. Không ghi gì thêm thì là mô phỏng.

| Nghiên cứu | Đối tượng | Giới hạn cánh lái, ga | Giới hạn nguồn điện | Có gió rối, giật | Chỉ rõ giới hạn gây hỏng | Đoán trước chạm giới hạn | Đổi quỹ đạo để tránh |
|---|---|---|---|---|---|---|---|
| *UAV cánh bằng nguồn lai: bay và chia nguồn điện* | | | | | | | |
| Gong 2018 [1] | UAV 6,5 kg, bay thật | – | (✓) | – | – | – | – |
| Gong 2018 [45] | UAV 6,2 kg, nguồn thật nối mô phỏng | (✓) | (✓) | ✓ | – | – | – |
| Tian 2022 [19] | UAV 13,5 kg | (✓) | (✓) | – | – | (✓) | – |
| Tian 2024 [20] | UAV 25 kg | (✓) | (✓) | – | – | (✓) | (✓) |
| Tian 2024 [21, 22] | UAV 25 kg | (✓) | ✓ | – | – | (✓) | (✓) |
| Gao 2023 [37] | UAV 40 kg | (✓) | (✓) | (✓) | – | (✓) | – |
| Rostami 2026 [24, 25] | UAV 15,6 kg | – | (✓) | (✓) | – | – | – |
| *Bám đường cho UAV cánh bằng* | | | | | | | |
| Park 2007 [156] | UAV 9,1 và 20 kg, bay thật | (✓) | – | (✓) | (✓) | – | – |
| Kang 2009 [123] | UAV nhỏ, 20 m/s | (✓) | – | (✓) | – | (✓) | (✓) |
| Beard 2014 [91] | cánh bay nhỏ, bay thật | (✓) | – | (✓) | (✓) | – | – |
| Gavilan 2015 [157] | UAV 23 kg | (✓) | – | ✓ | – | (✓) | – |
| Muniraj 2017 [160] | UAV 5,7 kg, bay thật | ✓ | – | ✓ | (✓) | – | – |
| Yang 2021 [67] | cánh bay X8, bay thật | – | – | ✓ | – | – | – |
| Reinhardt 2023 [98] | cánh bay X8 | ✓ | – | ✓ | – | (✓) | (✓) |
| Zhao 2024 [155] | UAV 4,2 kg, bay thật | (✓) | – | (✓) | – | – | – |
| *Đoán trước giới hạn hoặc đổi quỹ đạo: máy bay cánh bằng* | | | | | | | |
| Osborne 2005 [151] | khung Aerosonde | (✓) | – | (✓) | – | (✓) | (✓) |
| Oland 2014 [158] | UAV cánh bằng | (✓) | – | (✓) | – | – | ✓ |
| Norouzi 2024 [180] | máy bay thu nhỏ 26 kg, kẹt cánh lái | ✓ | – | – | (✓) | (✓) | ✓ |
| Deal 2024 [181] | UAV 0,27 kg, mất động cơ | (✓) | – | (✓) | – | (✓) | (✓) |
| Schopferer 2026 [182] | máy bay 4 kg | (✓) | – | (✓) | – | (✓) | ✓ |
| Iscan 2026 [164] | UAV 1,6 kg | ✓ | – | ✓ | – | (✓) | (✓) |
| *Đoán trước giới hạn hoặc đổi quỹ đạo: đối tượng khác* | | | | | | | |
| Nguyen 2022 [165] | quadrotor 1,2 kg, bay thật | – | – | – | – | (✓) | (✓) |
| Darrah 2023 [184] | UAV 8 động cơ, hỏng một cell pin | – | ✓ | (✓) | (✓) | ✓ | ✓ |
| Lim 2023 [152] | tàu vũ trụ | (✓) | – | – | – | ✓ | (✓) |
| Srikanthan 2025 [154] | quadrotor, bay thật | ✓ | – | – | (✓) | (✓) | ✓ |
| Ryou 2025 [183] | quadrotor, bay thật | ✓ | – | – | (✓) | ✓ | ✓ |
| Ayubirad 2025 [153] | pin nhiên liệu ô tô | – | (✓) | – | (✓) | ✓ | (✓) |
| **Bài này** | **UAV 16,65 kg** | **✓** | **✓** | **✓** | **✓** | **(✓)** | **(✓)** |

"Bài này": hai cột cuối mới là thử nghiệm ban đầu: đoán hết ắc quy đúng 31/32 chuyến, leo chậm và sớm hơn cứu 17/21 chuyến (docs/bao_cao/2026-12-26.md).

## Quy ước chấm

- **Giới hạn cánh lái, ga:** ✓ khi xét giới hạn vật lý của cả hai (góc, tốc độ quay hoặc trễ; trần hoặc tốc độ đổi ga). Chỉ chặn lệnh, hoặc chỉ một trong hai: (✓). Với quadrotor thì tính động cơ.
- **Giới hạn nguồn điện:** ✓ khi giới hạn nguồn có thể làm chuyến bay thay đổi. Chỉ dùng để chia công suất: (✓).
- **Có gió:** ✓ khi có kết quả trong gió rối, gió giật, hoặc bay thật có tách ảnh hưởng của gió. Chỉ gió đều: (✓).
- **Chỉ rõ giới hạn gây hỏng:** ✓ khi bay lại cùng điều kiện, có và không có giới hạn đó. Chỉ quan sát thấy: (✓).
- **Đoán trước:** ✓ khi báo được trước sẽ vượt giới hạn cơ cấu hoặc nguồn. Điều khiển dự báo có ràng buộc, hoặc đoán thứ khác: (✓).
- **Đổi quỹ đạo để tránh:** ✓ khi hình dạng hoặc tốc độ dọc đường được quyết định bởi giới hạn cơ cấu hoặc nguồn. Vì lý do khác, hoặc chỉ sửa lệnh tức thời: (✓).

## Căn cứ từng dòng

| Nghiên cứu | Căn cứ |
|---|---|
| Gong 2018 [1] | dòng, công suất từng nguồn (tr. 2–4, 6); không nhắc gió, không sửa đường bay |
| Gong 2018 [45] | trần ga (tr. 6, 12); điện áp nguồn thật tác động tới động cơ (tr. 6) nhưng chuyến bay không đổi; gió 6,2 m/s, giật 12,9 m/s (tr. 12–16) |
| Tian 2022 [19] | trần lực đẩy, không cánh lái (tr. 5–7); giới hạn nguồn chỉ để chia điện; bỏ qua gió (tr. 14); điều khiển dự báo có ràng buộc (tr. 7–8) |
| Tian 2024 [20] | lực đẩy tối đa 40 N (tr. 7); nguồn chỉ ở tầng chia điện; quỹ đạo tối ưu để tiết kiệm năng lượng, tránh vật cản (tr. 4, 7–8) |
| Tian 2024 [21, 22] | giới hạn nguồn nằm chung bài toán với quỹ đạo ([21] tr. 5, 8; [22] tr. 4, 6), kết quả không chạm giới hạn; tính trước cả chuyến; mục tiêu là giảm H₂ |
| Gao 2023 [37] | chỉ chặn góc bay (tr. 8); giới hạn nguồn để chia điện (tr. 7–8); gió chỉ khi huấn luyện (tr. 7, 9); đoán mức ắc quy một bước tới (tr. 7) |
| Rostami 2026 [24, 25] | giới hạn nguồn để chia điện ([24] tr. 11, 15, 19; [25] tr. 10–14); gió chỉ làm đổi công suất hoặc mức ắc quy, không tác động lên máy bay |
| Park 2007 [156] | chặn gia tốc ngang (tr. 8–10); gió đều (tr. 4–5, 10); so có và không chặn, nhưng là gia tốc, không phải cánh lái (tr. 8–10) |
| Kang 2009 [123] | chặn lệnh tốc độ quay (tr. 5–6); gió đều (tr. 5); dự báo 1–8 s (tr. 5–7); rẽ sớm theo bán kính nhỏ nhất (tr. 7) |
| Beard 2014 [91] | chặn lệnh góc nghiêng, góc leo (tr. 2–5, 8–10); gió khoảng 2 m/s (tr. 5–6, 13); quét mức chặn nhưng không kết luận nguyên nhân hỏng (tr. 5–6, 10–11) |
| Gavilan 2015 [157] | chặn lệnh tốc độ, góc leo, góc quay (tr. 6–7); gió 4 m/s cộng phần ngẫu nhiên (tr. 8–9); dự báo 14 s (tr. 7) |
| Muniraj 2017 [160] | trễ cánh lái, động học ga, trần lực đẩy (tr. 3–5); gió rối Dryden (tr. 10–14); thấy cánh lái hướng bão hòa làm bộ điều khiển thất bại ở vài đoạn, không có đối chứng (tr. 13–15) |
| Yang 2021 [67] | không xét giới hạn; bay trong gió khoảng 4 m/s, có so bật và tắt bù gió (tr. 10–11) |
| Reinhardt 2023 [98] | góc cánh lái, ga và tốc độ đổi nằm trong bộ điều khiển (tr. 3–4); gió Dryden (tr. 4–5); dự báo 1–4 s (tr. 4–5); chỉ đổi nhịp đi dọc đường |
| Zhao 2024 [155] | chặn lệnh, không phải cánh lái (tr. 6, 9, 11); nhiễu mô phỏng và bay ngoài trời, không đo gió (tr. 9–11) |
| Osborne 2005 [151] | góc nghiêng lớn nhất (tr. 5); kết quả bám đường chỉ có gió đều (tr. 8–9); tra bảng chỗ phải bắt đầu rẽ (tr. 5–7); rẽ sớm vì góc nghiêng (tr. 7–8) |
| Oland 2014 [158] | góc cánh lái 20°, lực đẩy không giới hạn (tr. 7–10); gió đều 10 m/s (tr. 8); tăng tốc độ yêu cầu khi lệnh cánh lái quá nửa giới hạn (tr. 7–8) |
| Norouzi 2024 [180] | giới hạn cánh lái và ga khi dựng vùng bay được (tr. 13); so vùng này theo góc kẹt (tr. 15–17); đường hạ cánh nằm trong vùng còn lại (tr. 26, 42–43) |
| Deal 2024 [181] | mất lực đẩy (tr. 24); bay thật khi gió nhẹ (tr. 28–29); mô phỏng trước cả đường còn lại xem có đủ độ cao không (tr. 17–18, 21) |
| Schopferer 2026 [182] | trần, sàn lực đẩy; không có cánh lái (tr. 15); gió đều tới 10 m/s (tr. 15); tính trước lực đẩy cần, không đủ thì thêm vòng lượn (tr. 10–12, 16) |
| Iscan 2026 [164] | góc, tốc độ, trễ cánh lái và ga (tr. 10); gió giật, Dryden (tr. 22, 45–47); đoán một bước (tr. 17–18); chọn 1 trong 7 cách sửa lệnh (tr. 15–19) |
| Nguyen 2022 [165] | đoán va chạm, không phải giới hạn linh kiện (tr. 3–4); đổi hướng tránh vật cản (tr. 4–6) |
| Darrah 2023 [184] | dung lượng pin giảm nên phải bỏ bớt điểm (tr. 5–7); dữ liệu có gió đổi (tr. 6); học máy đoán thời gian bay còn lại (tr. 6); chọn lại điểm (tr. 4–7) |
| Lim 2023 [152] | trần lực đẩy (tr. 6); mạng nơ-ron đoán mức vượt giới hạn (tr. 4, 6–7); sửa điểm đặt (tr. 5–7) |
| Srikanthan 2025 [154] | bão hòa động cơ (tr. 1–3); quy việc rơi cho bão hòa, chưa đối chứng (tr. 3–4); học mức khó bám rồi sửa đường trước khi bay (tr. 2–3) |
| Ryou 2025 [183] | tốc độ động cơ 0–2200 rad/s (tr. 11); sai số tăng khi lệnh chạm biên (tr. 7–8); học khả năng bay được (tr. 7, 9); chỉnh thời gian từng đoạn (tr. 13–18) |
| Ayubirad 2025 [153] | giới hạn oxy và máy nén (tr. 8–9); quan sát vượt giới hạn khi không sửa lệnh (tr. 9, 12); dự báo 5 s (tr. 3–5); sửa dòng yêu cầu |

## Đọc bảng này thế nào

- **Không bài nào trong 29 bài có đủ sáu cột.** Không bài nào đạt ✓ ở cột "chỉ rõ giới hạn gây hỏng".
- **Từng ý riêng lẻ đều đã có người làm,** nên không được viết là đầu tiên: lập đường bay cánh bằng trong giới hạn cánh lái [180] hoặc lực đẩy [182]; đổi tốc độ để cánh lái thoát bão hòa [158]; học khả năng bay được rồi sửa đường [154], [183]; đoán hết pin rồi đổi đường [184]; rẽ sớm theo gió [151].
- **Phần chưa thấy ở bài nào đã đọc:** UAV cánh bằng nguồn lai còn lành lặn, trong gió rối, đoán trước cả giới hạn cánh lái, ga và nguồn, rồi sửa đường người đặt sao cho lệch ít nhất.
- [180], [181] và [184] chỉ đổi đường sau khi máy bay đã hỏng một bộ phận.
- Không trích số kết quả của [24], [25]: nhiều số trong hai bài mâu thuẫn nhau.

## Phải đọc trước khi viết "chưa có công trình nào"

Mới biết qua tóm tắt, chưa đọc toàn văn nên chưa đưa vào bảng:

| Bài | DOI | Vì sao |
|---|---|---|
| Zogopoulos-Papaliakos, Karras, Kyriakopoulos, "A Fault-Tolerant Control Scheme for Fixed-Wing UAVs with Flight Envelope Awareness", J. Intell. Robot. Syst. 102(2), 2021 | 10.1007/s10846-021-01393-3 | tính vùng bay được ngay khi bay; bộ lập đường biết giới hạn |
| Cùng nhóm, "...with Flight Envelope Integration", ICUAS 2020 | 10.1109/ICUAS48674.2020.9214012 | bản hội nghị của bài trên |
| Shin và cộng sự, "Integrated reconfigurable control and guidance based on evaluation of degraded performance", ICUAS 2016 | 10.1109/ICUAS.2016.7502636 | cùng khung Aerosonde, hỏng cánh lái thì đổi bán kính rẽ |
| Di Donato và cộng sự, "Envelope-Aware Flight Management for Loss of Control Prevention Given Rudder Jam", JGCD 40(4), 2017 | 10.2514/1.G000252 | đoán nguy cơ rồi lập đường mới |
| Uppal, Raha, Srivastava, "Trajectory feasibility evaluation using path prescribed control...", Aeronautical Journal 121(1240), 2017 | 10.1017/aer.2017.36 | kiểm trước đường đặt sẵn có bay được không |
