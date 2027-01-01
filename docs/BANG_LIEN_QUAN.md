# Bảng các nghiên cứu liên quan

Làm lại ngày 01/01/2027: trưởng nhóm thấy bảng trước gồm nhiều bài không liên quan tới ý tưởng chính. Bảng mới chấm theo chính ý tưởng đó: **có quỹ đạo đặt sẵn, đoán trước đoạn sẽ bay không nổi, đổi quỹ đạo từ trước, lệch ít nhất rồi quay về.** Số trong ngoặc vuông là số ở [LITERATURE.md](LITERATURE.md). Mọi bài đều đã đọc toàn văn.

| Nghiên cứu | Đối tượng | Có quỹ đạo đặt sẵn | Đoán trước đoạn khó | Đoán bằng AI | Do giới hạn cơ cấu, nguồn | Có gió | Đổi quỹ đạo từ trước | Lệch ít, quay về | Giống ý tưởng của nhóm ở chỗ nào |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---|
| Osborne 2005 [151] | khung Aerosonde, mô phỏng | (✓) | (✓) | – | (✓) | ✓ | (✓) | (✓) | Rẽ sớm trước góc, khoảng rẽ tính theo gió và góc rẽ sắp tới |
| Uppal 2017 [189] | UAV khoảng 800 kg, mô phỏng | ✓ | ✓ | – | ✓ | – | – | – | Kiểm trước đường đặt sẵn có bay được trong giới hạn cánh lái và ga không |
| Di Franco 2020 [196] | quadrotor, bay thật | ✓ | ✓ | ✓ | – | ✓ | ✓ | (✓) | Đang bay thì AI đoán đoạn sắp tới không an toàn vì gió, dời quỹ đạo sang bên, qua chỗ khó thì trả về đường cũ |
| Yel 2020a [195] | quadrotor, bay thật | – | ✓ | ✓ | – | ✓ | ✓ | (✓) | Mạng nơ-ron đoán quỹ đạo sắp bay có an toàn trong gió không; không an toàn thì lập lại cho tới khi an toàn |
| Yel 2020b [197] | quadrotor, bay thật | (✓) | ✓ | ✓ | (✓) | – | ✓ | (✓) | Mô hình học đoán độ tụt độ cao theo tải và tốc độ rồi chọn tốc độ vừa sức trước khi bay |
| Yel 2021 [192] | quadrotor, bay thật | ✓ | (✓) | ✓ | (✓) | (✓) | (✓) | (✓) | AI đoán độ lệch rồi dời điểm tham chiếu để máy bay vẫn bám đường gốc |
| Bérard 2022 [194] | UAV cánh bằng, mô phỏng | ✓ | (✓) | (✓) | – | (✓) | (✓) | ✓ | Mạng nơ-ron báo trước đoạn có vấn đề; máy bay chỉ lệch khi vượt ngưỡng rồi quay về đường cũ |
| Darrah 2023 [184] | UAV 8 động cơ, mô phỏng | (✓) | ✓ | ✓ | ✓ | (✓) | ✓ | (✓) | AI đoán không đủ điện để bay hết đường rồi đổi đường trước khi cạn |
| Mao 2024 [193] | quadrotor, bay thật | ✓ | ✓ | – | ✓ | – | ✓ | (✓) | Tính trước chỗ nào trên đường cho sẵn vượt lực đẩy động cơ rồi chọn lại tốc độ cho vừa sức |
| Ryou 2025 [183] | quadrotor, bay thật | (✓) | (✓) | ✓ | (✓) | – | ✓ | – | Mô hình học đoán quỹ đạo có bay nổi không; đổi tốc độ đoạn phía trước ngay khi đang bay |
| Sanghvi 2025 [190] | quadrotor, sửa quỹ đạo chỉ mô phỏng | ✓ | (✓) | ✓ | (✓) | – | ✓ | (✓) | AI nhận trạng thái và đoạn đường sắp tới, đoán sai số bám, rồi uốn lại đoạn đó |
| Srikanthan 2025 [154] | quadrotor, chủ yếu mô phỏng | (✓) | ✓ | ✓ | ✓ | – | ✓ | – | AI đoán quỹ đạo nào sẽ làm động cơ bão hòa rồi đổi sang quỹ đạo bay được |
| Bobbili 2026 [71] | UAV cánh bằng, bay thật | ✓ | (✓) | – | (✓) | ✓ | (✓) | ✓ | Gặp chỗ không bay nổi trên đường cho sẵn thì cắt góc, bám sát rồi nhập lại đường cũ |
| Gupta 2026 [79] | quadrotor đua, lập lại chỉ mô phỏng | (✓) | (✓) | – | ✓ | (✓) | ✓ | – | Pin yếu làm lực đẩy giảm thì lập lại phần đường phía trước cho vừa sức |
| Ren 2026 [191] | quadrotor, bay thật | ✓ | (✓) | ✓ | (✓) | ✓ | ✓ | (✓) | Giữ nguyên hình đường bay; mô hình học đoán sai số bám khi có gió rồi chỉnh tốc độ bay trên đường |
| **Đề tài này** | **UAV cánh bằng 16,65 kg, nguồn lai** | **✓** | **○** | **○** | **✓** | **✓** | **○** | **○** | |

✓: có. (✓): chỉ một phần. –: không có. ○: mục tiêu của đề tài, chưa xong. "bay thật": phương pháp chính có bay thật; không phải cột nào cũng được kiểm bằng bay thật.

## Cách chấm

- **Có quỹ đạo đặt sẵn:** ✓ khi phương pháp giữ quỹ đạo cho trước làm gốc. Chỉ cho điểm mốc rồi nối lại: (✓).
- **Đoán trước đoạn khó:** ✓ khi tính hoặc đoán được, trước khi xảy ra, rằng đường sắp bay vượt giới hạn hoặc không bám nổi. Chỉ nhìn trước một hai giây, hoặc đoán mà không kết luận: (✓).
- **Đoán bằng AI:** ✓ khi phần đoán do mô hình học từ dữ liệu. AI làm việc khác: (✓).
- **Do giới hạn cơ cấu, nguồn:** ✓ khi lý do phải đổi là giới hạn cánh lái, động cơ hoặc pin. Có xét nhưng không phải lý do chính: (✓).
- **Có gió:** ✓ khi có kết quả trong gió. Chỉ nhắc tới, chỉ gió trong dữ liệu học, hoặc gió không tác động lên đường bay: (✓).
- **Đổi quỹ đạo từ trước:** ✓ khi hình dạng, độ cao hoặc tốc độ của đường phía trước được sửa trước khi bay tới. Chỉ sửa lệnh từng bước: (✓).
- **Lệch ít, quay về:** ✓ khi vừa bám gần đường gốc vừa trở lại đường đó. Chỉ một trong hai: (✓).

## Khác đề tài ở chỗ nào, căn cứ

| Nghiên cứu | Khác đề tài ở chỗ nào | Căn cứ (trang PDF) |
|---|---|---|
| Osborne 2005 [151] | Góc nào cũng rẽ sớm theo bảng tra; giới hạn chính là góc nghiêng | bảng tra khoảng rẽ sớm (tr. 2, 6); gió 10 m/s thì không văng khỏi đường (tr. 8); nghiêng tối đa là giới hạn chính (tr. 2) |
| Uppal 2017 [189] | Chỉ trả lời được hay không, không tự sửa đường; không gió | đường bay cho sẵn là ràng buộc (tr. 1); hết cánh lái độ cao nên không bay được (tr. 14); kết luận dựa vào lời giải không hội tụ (tr. 12) |
| Di Franco 2020 [196] | Lý do là gió đẩy vào vật cản, không phải giới hạn máy bay; dời một khoảng đặt sẵn, không tìm mức lệch ít nhất | cây quyết định học từ các chuyến bay mẫu (tr. 2, 4); quỹ đạo mới = quỹ đạo gốc + một khoảng dời đặt sẵn, sửa trước vật cản 0,5 m, qua rồi thì bỏ phần dời (tr. 6); gió từ quạt (tr. 7); 150 lần mô phỏng không va, 28/134 lần sửa là thừa (tr. 7) |
| Yel 2020a [195] | Lý do là gió đẩy vào vật cản, không phải giới hạn máy bay; cho điểm đầu và điểm đích rồi tự lập đường; gió coi như không đổi | đoán an toàn hay không trước khi bay (tr. 1, 2); tăng khoảng né từng 0,1 m tới khi an toàn, vài mili giây mỗi lần (tr. 10); gió từ quạt (tr. 10); bỏ qua cảnh báo thì va vật cản (tr. 11) |
| Yel 2020b [197] | Nhiễu là tải chưa biết, không có gió; chỉ đổi tốc độ cả chuyến, không chỉ ra đoạn khó; mục tiêu là không va cửa sổ | đoán độ lệch cao lớn nhất (tr. 3); chọn tốc độ lớn nhất mà độ lệch còn dưới ngưỡng (tr. 4); tụt do lực đẩy có hạn (tr. 3); gió là việc sau này (tr. 8) |
| Yel 2021 [192] | Chỉ đoán một bước; lý do là động cơ hỏng, không phải đoạn đường khó | đoán vị trí bước kế tiếp (tr. 4); tham chiếu mới = đường gốc + phần bù (tr. 4); hỏng cánh quạt (tr. 5) |
| Bérard 2022 [194] | Lý do lệch là nguy hiểm cho người dưới đất, không phải giới hạn máy bay | đoán rủi ro của đường sắp tới (tr. 1); lệch cục bộ rồi trở lại, khoảng 160 m (tr. 7, 8); gió đều 5 m/s, chỉ tác động lên vùng rơi (tr. 6) |
| Darrah 2023 [184] | Chỉ khi pin hỏng một cell; bỏ bớt điểm ghé rồi bay về, không sửa từng đoạn | Bi-LSTM đoán thời gian bay còn lại (tr. 4); ngắn hơn đường cũ thì lập lại (tr. 5); ưu tiên điểm cũ (tr. 4); gió chỉ có trong dữ liệu học (tr. 6) |
| Mao 2024 [193] | Tính trước khi bay, không theo trạng thái thật và gió; mục tiêu là bay nhanh nhất | giữ nguyên hình đường (tr. 3); tính lực đẩy từng động cơ, nhiều đường vượt giới hạn (tr. 5); đổi tốc độ dọc đường (tr. 1); mất cỡ nửa phút (tr. 7) |
| Ryou 2025 [183] | Mô hình đoán chỉ dùng lúc huấn luyện; đổi vì điểm mốc bị dời | bộ đoán khả thi (tr. 6, 10), chỉ dùng khi huấn luyện (tr. 19); động cơ chạm giới hạn thì sai số tăng (tr. 7); chỉnh thời gian từng đoạn (tr. 13) |
| Sanghvi 2025 [190] | Chỉ nhìn trước 1 giây; sửa mọi đoạn, không báo đoạn nào quá sức; không gió | mạng học từ dữ liệu đoán sai số bám (tr. 3), nhìn trước 1 giây (tr. 5); không đưa giới hạn cơ cấu vào thẳng (tr. 4); uốn lại đoạn sắp tới, vẫn qua các điểm mốc (tr. 7) |
| Srikanthan 2025 [154] | Làm một lần trước khi bay, chấm cả quỹ đạo chứ không chỉ ra đoạn khó; không gió; không giữ đường gốc | đoán tổng sai số bám từ quỹ đạo, học từ 200 000 chuyến mô phỏng (tr. 2); lý do là động cơ bão hòa (tr. 1); rơi 6 % so với 41 % của cách thông dụng (tr. 3) |
| Bobbili 2026 [71] | Chỉ nhìn trước 2 giây; không AI; không báo trước và không sửa đường | nhìn trước 2 giây (tr. 5); chỗ gãy vượt độ cong và giới hạn cơ cấu, vẫn bám gần đường gốc (tr. 7); gió 3–10 m/s (tr. 7) |
| Gupta 2026 [79] | Lập lại đều ở mỗi điểm mốc, không đoán đoạn nào khó; không giữ đường cũ | đoán giới hạn lực đẩy trong 1 giây tới (tr. 2, 8); lập lại phần còn lại theo lực đẩy mới (tr. 13); sai số giảm 88 % cuối dung lượng pin (tr. 16) |
| Ren 2026 [191] | Chỉnh tốc độ của cả quỹ đạo, không báo đoạn nào khó; mục tiêu là bay nhanh nhất | chỉnh hệ số thời gian α bằng mô hình lai học được, ngưỡng sai số 0,35 m (tr. 5, 8); bay trong gió quạt (tr. 7), mô phỏng gió 5 m/s (tr. 8); chỉ đổi thời gian, giữ hình đường (tr. 9); giới hạn là của lệnh điều khiển, không phải của động cơ (tr. 9) |

## Rút ra

- **Chưa bài nào trong 15 bài có ✓ ở cả bảy cột.** Hai bài có ✓ ở cả bốn cột "đoán trước, bằng AI, do giới hạn, đổi quỹ đạo" là [154] và [184]; cả hai là máy bay nhiều cánh quạt, không báo cáo kết quả đổi quỹ đạo theo gió, và không bám sát đường gốc rồi quay về.
- **Trong bảng này chưa có bài UAV cánh bằng nào dùng AI đoán giới hạn cơ cấu chấp hành hoặc nguồn.** Bài cánh bằng duy nhất có AI là [194], đoán nguy hiểm cho người dưới đất.
- **Không được viết:** "đầu tiên dùng AI đoán quỹ đạo bay không nổi rồi sửa". [154], [183], [190] đã làm trên quadrotor. Cũng không nhận là mới cách làm "mạng nơ-ron đoán quỹ đạo sắp bay có an toàn trong gió không, không thì lập lại": [195], [196] đã làm từ năm 2020, trên quadrotor, để khỏi va vật cản. [196] còn theo dõi khi bay, chỉ dời quỹ đạo khi cần, qua chỗ khó thì trả về đường cũ và nêu lý do đoán.
- **Phần còn mới, so với các bài đã đọc:** (1) lý do phải đổi là giới hạn cánh lái, ga và nguồn của UAV cánh bằng nguồn lai; (2) chỉ ra giới hạn nào sẽ chạm và lúc nào; (3) tính mức lệch ít nhất cần có, thay vì dời một khoảng đặt sẵn. Việc "chỉ đổi khi cần rồi quay về đường cũ" không còn là điểm mới. Các phần (2), (3) là mục tiêu, chưa có kết quả.

## Đã đọc nhưng không đưa vào bảng chính

- **[185], [187], [188]:** chỉ đổi đường sau khi máy bay hỏng bộ phận, không đoán đoạn đường khó. [185] vẫn phải trích khi viết về việc lập lại đường trong vùng bay được của UAV cánh bằng.
- **[158]:** chỉ phản ứng khi cánh lái đã vượt ngưỡng; dùng làm quy tắc đối chứng.
- **[165]:** đoán va chạm từ ảnh camera, không liên quan tới việc máy bay có bám nổi quỹ đạo không (khác [195], nơi va chạm là do gió đẩy lệch khỏi quỹ đạo). **[164]:** chỉ phản ứng khi đã lệch. **[70]:** hạn chế lệnh phi công tức thời.
- Các bài chia công suất nguồn lai và các bài thuần bám đường: dùng cho mô hình và phương pháp so sánh, không chung ý tưởng chính.
- Đọc thêm nhưng chưa đánh số vì chỉ chung một ý: [Li 2017](https://arxiv.org/abs/1610.06283) (mạng nơ-ron chỉnh tham chiếu để giảm trễ), [Bezzo, Online Planning](https://georgejpappas.org/papers/C222.pdf) (chọn đích theo năng lượng và gió), [Toulabi 2026](https://www.nature.com/articles/s41598-026-65823-8) (sửa tham chiếu khi động cơ đã bão hòa), [Raguse 2026](https://arxiv.org/abs/2609.29319) (bù sai lệch mô hình cho cánh bằng).

Chỉ viết "trong các bài đã đọc, chưa bài nào…", không viết "chưa có công trình nào": nhóm chưa tìm kiếm có hệ thống.

---

## Phụ lục: bảng kỹ thuật cũ (31/12/2026)

Giữ lại để tra các bài về giới hạn linh kiện, bám đường và nguồn lai. Không dùng bảng này để định vị ý tưởng chính.

Lập ngày 31/12/2026. 33 bài đã đọc toàn văn (31 dòng, hai dòng gộp hai bài), chấm cùng một bộ tiêu chí; số trang là trang của file PDF. Số trong ngoặc vuông là số ở [LITERATURE.md](LITERATURE.md).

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
| Shin 2016 [187] | khung Aerosonde, kẹt cánh lái đuôi | (✓) | – | – | (✓) | (✓) | ✓ |
| Di Donato 2017 [188] | máy bay Twin Otter, kẹt cánh lái hướng | ✓ | – | – | – | ✓ | ✓ |
| Uppal 2017 [189] | UAV khoảng 800 kg | ✓ | – | – | (✓) | ✓ | – |
| Zogopoulos 2021 [185] | UAV 2 kg, có hỏng hóc | ✓ | – | (✓) | (✓) | ✓ | ✓ |
| Norouzi 2024 [180] | máy bay thu nhỏ 26 kg, kẹt cánh lái | ✓ | – | – | (✓) | (✓) | ✓ |
| Deal 2024 [181] | UAV 0,27 kg, mất động cơ | (✓) | – | (✓) | – | (✓) | (✓) |
| Schopferer 2026 [182] | máy bay 4 kg | (✓) | – | (✓) | – | ✓ | ✓ |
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

### Quy ước chấm

- **Giới hạn cánh lái, ga:** ✓ khi xét giới hạn vật lý của cả hai (góc, tốc độ quay hoặc trễ; trần hoặc tốc độ đổi ga). Chỉ chặn lệnh, hoặc chỉ một trong hai: (✓). Với quadrotor thì tính động cơ.
- **Giới hạn nguồn điện:** ✓ khi giới hạn nguồn có thể làm chuyến bay thay đổi. Chỉ dùng để chia công suất: (✓).
- **Có gió:** ✓ khi có kết quả trong gió rối, gió giật, hoặc bay thật có tách ảnh hưởng của gió. Chỉ gió đều: (✓).
- **Chỉ rõ giới hạn gây hỏng:** ✓ khi bay lại cùng điều kiện, có và không có giới hạn đó. Chỉ quan sát thấy: (✓).
- **Đoán trước:** ✓ khi báo được trước sẽ vượt giới hạn cơ cấu hoặc nguồn, kể cả tính trước khi bay xem một đường có bay được không. Điều khiển dự báo có ràng buộc, hoặc đoán thứ khác: (✓).
- **Đổi quỹ đạo để tránh:** ✓ khi hình dạng hoặc tốc độ dọc đường được quyết định bởi giới hạn cơ cấu hoặc nguồn. Vì lý do khác, hoặc chỉ sửa lệnh tức thời: (✓).

### Căn cứ từng dòng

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
| Shin 2016 [187] | kẹt cánh lái ở nhiều góc, không cho số giới hạn (tr. 3); không nói tới gió; đo bán kính rẽ nhỏ nhất theo góc kẹt (tr. 3–4); mức thiếu mô men tính tại chỗ dùng để giảm yêu cầu rẽ (tr. 3); bắt đầu rẽ sớm hơn, giới hạn bán kính rẽ (tr. 3–5) |
| Di Donato 2017 [188] | giới hạn cánh lái độ cao, cánh liệng, công suất (tr. 13); giả thiết không gió (tr. 8); tập trạng thái an toàn cho biết trước có vượt giới hạn không (tr. 3–4), giành quyền điều khiển trước khi mất kiểm soát (tr. 6–7, 11); lập đường hạ cánh mới (tr. 5, 10–11) |
| Uppal 2017 [189] | giới hạn góc, tốc độ cánh lái và ga (tr. 9, 13); bỏ qua gió, trễ cơ cấu (tr. 19); vòng tròn dưới 300 m hoặc bay quá cao thì không giải được, nhưng không đối chứng (tr. 14); kiểm đường đặt sẵn có bay được không trước khi bay (tr. 1, 12, 17–18); không tự sửa đường, chỉ khuyên bo góc (tr. 18) |
| Zogopoulos 2021 [185] | giới hạn cánh lái và ga dùng để tính vùng bay được ngay khi bay (tr. 5–6, 9, 12); một số lần chạy có gió giật (tr. 25, 30); so bật và tắt vùng bay được, không phải bỏ giới hạn thật (tr. 15–16, 21–23); hỏng thì xét lại đường cũ còn bay được không (tr. 16–17); tìm đường mới trong vùng còn lại, mới ở bước lập đường (tr. 20–22, 30) |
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

### Đọc bảng này thế nào

- **Không bài nào trong 33 bài có đủ sáu cột.** Không bài nào đạt ✓ ở cột "chỉ rõ giới hạn gây hỏng".
- **Trong bảng phụ lục này, gần nhất là [185]** (chỉ về kỹ thuật, xem lý do không đưa vào bảng chính ở trên)**:** UAV cánh bằng, tính vùng bay được từ giới hạn cánh lái và ga ngay khi bay, thấy đường cũ không còn bay được thì tìm đường mới. Khác bài này ở năm điểm:
  - chỉ đổi đường sau khi máy bay hỏng một bộ phận;
  - vùng bay được tính ở trạng thái bay đều, không cho biết giới hạn nào sẽ chạm và lúc nào;
  - không có giới hạn nguồn điện;
  - không xét lệch đường gốc ít nhất;
  - hai lần tìm đường mới chỉ chạy bộ lập đường (Sim39, Sim40, tr. 30), chưa bay theo.
- **Từng ý riêng lẻ đều đã có người làm,** nên không được viết là đầu tiên: kiểm trước đường đặt sẵn có bay được không với giới hạn cánh lái và ga [189]; đoán sắp mất kiểm soát rồi lập đường mới [188]; hỏng cánh lái thì rẽ sớm và rộng hơn, trên cùng khung Aerosonde [187]; lập đường trong giới hạn cánh lái [180] hoặc lực đẩy [182]; đổi tốc độ để cánh lái thoát bão hòa [158]; học khả năng bay được rồi sửa đường [154], [183]; đoán hết pin rồi đổi đường [184]; rẽ sớm theo gió [151].
- **Phần chưa thấy ở bài nào đã đọc:** UAV cánh bằng nguồn lai còn lành lặn, trong gió rối, đoán trước cả giới hạn cánh lái, ga và nguồn trên đoạn đường sắp tới, rồi sửa đường người đặt sao cho lệch ít nhất; kèm đối chứng chỉ ra giới hạn nào gây hỏng.
- [180], [181], [184], [185], [187], [188] chỉ đổi đường sau khi máy bay đã hỏng một bộ phận.
- Không trích số kết quả của [24], [25]: nhiều số trong hai bài mâu thuẫn nhau.
- Chưa đọc: bản hội nghị cùng nhóm với [185], "...with Flight Envelope Integration", ICUAS 2020, doi:10.1109/ICUAS48674.2020.9214012. Trưởng nhóm quyết định dùng bản tạp chí [185] là đủ.
