# Luận điểm: chạm giới hạn cơ cấu chấp hành gây hại, và vì sao cần dự đoán

Tài liệu này gom ý của các nghiên cứu khác thành các câu nhóm có thể viết trong luận văn/bài báo, mỗi câu kèm danh sách trích dẫn. Số trong ngoặc vuông là số tài liệu của nhóm; tóm tắt chi tiết từng bài ở [tom_tat/](tom_tat/README.md) (vị trí cụ thể trong bài ghi trong trang tóm tắt và trong các bảng dưới). Mọi bài đã được đọc toàn văn.

Quy ước khi viết:
- Câu nào có **điều kiện** thì phải viết kèm điều kiện, không viết tuyệt đối.
- Ý **phản bác** phải được nêu và trả lời, không bỏ qua.
- Nguồn đánh dấu † là bản thảo chưa bình duyệt, hoặc bài/slide hội thảo không qua bình duyệt: chỉ dùng làm nguồn phụ, không dùng một mình.

Đề tài của nhóm (một câu): lập quỹ đạo và điều khiển tối ưu có dự đoán để giảm tối thiểu khả năng chạm giới hạn cơ cấu chấp hành (góc, tốc độ lệch, trễ cánh lái; ga) và giới hạn nguồn (pin nhiên liệu, ắc quy, siêu tụ) mà vẫn đạt chất lượng bay.

---

## L1. Giới hạn cơ cấu chấp hành có mặt ở mọi hệ thật nhưng thường bị bỏ qua khi thiết kế

**Câu viết được:** Mọi cơ cấu chấp hành đều bị giới hạn về biên độ và tốc độ, nhưng các phương pháp thiết kế điều khiển bay thông dụng (tuyến tính hóa, PID nối tầng, tiêu chí chất lượng lái tuyến tính) thường bỏ qua các giới hạn này rồi xử lý sau bằng chống bão hòa hoặc kiểm tra bằng mô phỏng [47, 50, 51, 52, 54, 56, 58, 60†, 61†, 62, 63, 64, 65, 66, 71†, 73, 74, 75].

| Nguồn | Ý chính |
|---|---|
| [54] Hess & Snell 1997 | Động học tuyến tính của bộ chấp hành thường được mô hình, bão hòa hiếm khi được xét tường minh; chỉ dựa vào mô phỏng hậu kiểm. |
| [47] McRuer 1995 (NASA) | Hầu hết tiêu chí PIO dựa trên trễ tuyến tính, không chứa phi tuyến như giới hạn tốc độ. |
| [50] SHK 1993 (Gripen) | Hậu quả của giới hạn tốc độ và góc mặt lái chưa được phân tích đủ trên toàn bao bay (kết luận 23). |
| [64], [65] Reinhardt & Johansen | PID tách kênh của autopilot UAV không xét bão hòa; thiết kế tuyến tính buộc phải hạ hệ số để tránh bão hòa. |
| [74] Kapasouris và cộng sự 1988 | Bộ thiết kế tuyến tính cho AFTI-16 đòi flaperon khoảng 83° trong khi biên chỉ 25°. |
| [58] Sussmann, Sontag, Yang 1994 | Giới hạn cơ cấu chấp hành có mặt khắp nơi nhưng nằm ngoài lý thuyết tuyến tính chuẩn. |

---

## L2. Khi cơ cấu chấp hành bão hòa, chất lượng vòng kín suy giảm

**Câu viết được:** Khi lệnh vượt giới hạn, tín hiệu thực tế của cơ cấu chấp hành khác tín hiệu bộ điều khiển tính ra; hậu quả là tích phân bị bão hòa (windup), vọt lố lớn, đáp ứng chậm, thêm trễ pha và mất phối hợp giữa các kênh [48, 50, 53†, 54, 56, 59, 61†, 63, 74, 75, 78†, 79†].

| Nguồn | Ý chính (điều kiện) |
|---|---|
| [48] Smith 1981 (NASA, Shuttle ALT-5) | Lệnh lớn làm elevon bão hòa tốc độ: biên độ bị cắt và thêm khoảng 50–70° trễ pha; elevon dùng chung hai trục nên mất quyền lăn. |
| [50] SHK 1993 | Mô phỏng Saab: ở giới hạn tốc độ hơn khoảng 2 % thời gian nhiệm vụ là chất lượng lái xấu tới CHR > 8. |
| [63] Smith và cộng sự 2017 | Skywalker X8 (mô phỏng tuyến tính và X-Plane): bão hòa elevon/ga gây windup, vọt lố, hụt tốc độ và độ cao khi hạ cánh. Chỉ bão hòa biên độ. |
| [59] Brieger và cộng sự 2006 (bay thử ATTAS) | Bay thật: bão hòa tốc độ cánh liệng làm góc nghiêng vọt lố lớn và dao động. |
| [75] Menner & Lavretsky 2026 | PI + bão hòa cứng: windup, chậm đáp ứng tốc độ nghiêng, góc trượt vượt biên. |
| [79]† Gupta và cộng sự 2026 | Khi lực đẩy tổng bão hòa, phân bổ mô men tầng dưới hỏng, sai số bám tăng dần (multirotor). |

---

## L3. Bão hòa có thể gây mất ổn định hoặc dao động tự duy trì

**Câu viết được:** Với đối tượng hở không ổn định (hoặc có trễ), cơ cấu chấp hành bị giới hạn chỉ cho phép ổn định trong một vùng, với bất kỳ luật điều khiển nào; ngoài vùng đó hệ kín có thể phân kỳ hoặc rơi vào dao động tự duy trì, kể cả dao động "ẩn" mà phân tích tuyến tính hóa không phát hiện [47, 50, 51, 52, 54, 55†, 56, 57, 58, 60†, 63, 73, 74, 75].

| Nguồn | Ý chính (điều kiện) |
|---|---|
| [58] Sussmann, Sontag, Yang 1994 | Ổn định hóa toàn cục với điều khiển bị chặn chỉ làm được khi hệ hở không có cực ở nửa phải; hệ hở không ổn định chỉ ổn định được trong một vùng. |
| [74] Kapasouris và cộng sự 1988 | AFTI-16 hở không ổn định, giới hạn ±25°, lệnh chúc 10°: hệ kín có bão hòa mất ổn định. |
| [75] Menner & Lavretsky 2026 | Khi cánh liệng chạm biên, dự trữ biên độ và pha tụt về 0 (kênh thành hở vòng). |
| [55]† Andrievsky và cộng sự 2017 | Dao động ẩn: bộ khử flutter ổn định với nhiễu 7° nhưng dao động tự duy trì với 8°. |
| [50] SHK 1993 | Gripen mất ổn định khí động: khi mặt lái bão hòa, nhu cầu của phần ổn định vượt khả năng, dao động chúc ngóc lớn dần tới thất tốc trong khoảng 2,5 s. |
| [52]† Duda & Duus 2001 (ATTAS) | Cấu hình mất ổn định dễ PIO loại II kể cả với giới hạn tốc độ cao. |

**Phản bác / giới hạn:** [58] cũng chứng minh rằng với hệ hở **ổn định**, giới hạn biên độ không ngăn ổn định toàn cục nếu dùng luật phi tuyến phù hợp. [70] cho thấy ở F-16 mặt lái chạm biên xảy ra **sau** khi mất kiểm soát, nên phải viết "đòi mô men vượt khả năng cơ cấu chấp hành", không viết "chạm biên gây mất kiểm soát". Không viết "bão hòa luôn gây mất ổn định".

---

## L4. Giới hạn tốc độ thêm trễ pha tăng theo biên độ và đã gây tai nạn thật

**Câu viết được:** Khâu giới hạn tốc độ tạo trễ pha tăng theo tích biên độ × tần số của lệnh; đây là yếu tố có mặt trong hầu hết các vụ dao động do phi công gây ra (PIO) nghiêm trọng, và là nguyên nhân chính thức của tai nạn JAS 39 Gripen ở Stockholm năm 1993 [47, 48, 50, 52†, 53†, 54, 57, 59]. Chi tiết các vụ: [SU_CO.md](SU_CO.md).

| Nguồn | Ý chính |
|---|---|
| [59] Brieger và cộng sự 2006 (dẫn Duda 1997) | Hàm mô tả của khâu giới hạn tốc độ r với lệnh a·sin(ωt): độ lợi 4r/(πaω), pha −arccos(πr/(2aω)). |
| [47] McRuer 1995 | Giới hạn tốc độ làm trễ hiệu dụng tăng theo biên độ lệnh; có mặt trong hầu hết bản ghi PIO nghiêm trọng (X-15 15°/s, YF-12 12,6°/s, Shuttle 20°/s). |
| [50] SHK 1993 | Mặt lái chạy ở tốc độ tối đa gây trễ, sinh PIO và tai nạn (kết luận 15–16); cảnh báo chạm giới hạn tốc độ đến muộn 2 s. |
| [57] Katayanagi 2001 | Hầu hết PIO nghiêm trọng gần đây (YF-22, JAS 39, T-2CCV) có giới hạn tốc độ. |

**Phản bác / giới hạn:** [47] nói giới hạn tốc độ "chỉ thỉnh thoảng" là thủ phạm chính dù gần như luôn có mặt, và có PIO nghiêm trọng không có giới hạn tốc độ. [52] cho thấy máy bay ổn định rất khó sinh PIO loại II kể cả giới hạn 7°/s. [57] cho thấy vòng phản hồi thiết kế tốt giảm biên độ PIO khoảng một nửa. Với YF-22, nguồn đã đọc chỉ có [54] dẫn báo chí; [47] xếp vụ này vào loại do chuyển chế độ.

**Liên hệ với UAV của nhóm:** UAV không có phi công trong vòng, nhưng vòng ngoài (giữ độ cao, bám quỹ đạo) đóng vai trò tương tự: một vòng kín có hệ số cao gặp khâu giới hạn tốc độ và trễ. Thí nghiệm T1 của nhóm ([THI_NGHIEM.md](THI_NGHIEM.md)) cho thấy đúng cơ chế đó trên mô hình Aerosonde khi bộ điều khiển mốc chỉnh quá gắt.

---

## L5. Chống bão hòa (anti-windup) và bù sau khi bão hòa chỉ giảm nhẹ hậu quả

**Câu viết được:** Các biện pháp tác động sau khi bão hòa đã xảy ra (chống bão hòa tích phân, bộ lọc bù pha, giới hạn tốc độ phần mềm) cải thiện chất lượng nhưng chỉ bảo đảm ổn định trong một vùng, không giữ được đáp ứng thiết kế, và kém hiệu quả với giới hạn tốc độ; nhiều tác giả kết luận lời giải đúng là ngăn bão hòa xảy ra [49, 51, 54, 56, 59, 61†, 66, 73, 74, 75, 81].

| Nguồn | Ý chính (điều kiện) |
|---|---|
| [59] Brieger và cộng sự 2006 (bay thật) | Chống bão hòa giảm mạnh bão hòa và cải thiện điểm PIO, nhưng vẫn còn hai lần PIO khi tiếp cận, máy bay ì hơn, ổn định chỉ bảo đảm trong một tập con miền hút. |
| [54] Hess & Snell 1997 | Bộ giới hạn phần mềm cải thiện rõ nhưng không bảo đảm ổn định, không xử lý giới hạn biên độ. |
| [51]† Gibson 2001 | Chỉ giảm trễ pha do bão hòa là chưa đủ; phải ngăn bão hòa xảy ra. |
| [49] Smith & Edwards 1980 (NASA) | Bù tuyến tính ít tác dụng vì chính nó thêm trễ pha; bộ lọc thích nghi cần khoảng 3 chu kỳ để có tác dụng, tức phản ứng sau khi dao động đã bắt đầu. |
| [75] Menner & Lavretsky 2026 | Can thiệp trước khi chạm biên giữ dự trữ khoảng 20–28 dB / 57°, trong khi bão hòa cứng + chống bão hòa đưa dự trữ về 0. |
| [81] Pukrushpan và cộng sự (pin nhiên liệu) | Phần tụt oxy ngay sau bậc dòng không bộ điều khiển nhân quả nào tránh được; điều khiển chỉ rút ngắn thời gian phục hồi. |

**Phản bác / giới hạn:** [63] cho thấy chống bão hòa tĩnh khôi phục gần hết chất lượng danh định khi **chỉ có giới hạn biên độ** (không giới hạn tốc độ). [61]† cho thấy với hệ một vào một ra đơn giản, chống bão hòa một tham số bám ngang MPC. Vì vậy câu L5 phải gắn với giới hạn tốc độ, trễ, hệ nhiều vào nhiều ra và bão hòa kéo dài; đó cũng chính là đặc điểm của bài toán của nhóm (servo 178 °/s, trễ 0,046 s, ga 0,3 /s, nguồn có giới hạn tốc độ tăng dòng).

---

## L6. Đưa giới hạn vào thiết kế theo kiểu dự đoán giúp tránh bão hòa mà vẫn giữ chất lượng

**Câu viết được:** Khi giới hạn được đưa vào ngay trong thiết kế (MPC có ràng buộc, reference/command governor, định hình lệnh, lập quỹ đạo khả thi), hệ thống tránh được bão hòa, giữ được ổn định và đáp ứng gần với thiết kế, đổi lại thường là đáp ứng chậm hơn hoặc chi phí tính toán [49, 50, 51, 54, 61†, 64, 65, 70, 71†, 72†, 73, 74, 75, 79†, 82, 83].

| Nguồn | Ý chính (điều kiện) |
|---|---|
| [74] Kapasouris và cộng sự 1988 | Reference governor giữ điều khiển trong biên, khôi phục ổn định, đáp ứng gần trùng thiết kế tuyến tính, chỉ chậm hơn. |
| [70] Altunkaya và cộng sự 2025 | Giới hạn lệnh động theo khả năng cơ cấu chấp hành (gồm tốc độ lệch) tăng vùng thao diễn ổn định 33,66 % (mực nước biển) và 55,21 % (10 000 ft) cho F-16. |
| [64] Reinhardt & Johansen 2019 | NMPC có ràng buộc giữ góc tấn trong biên khi PID vượt, phản ứng sớm nhờ biết tham chiếu tương lai (Skywalker X8, mô phỏng). |
| [65] Reinhardt & Johansen 2021 | Lấy tốc độ lệch làm đầu vào NMPC để ràng buộc cả biên góc và biên tốc độ; chạy 10–100 Hz trên máy tính nhúng. |
| [73] Garone, Di Cairano, Kolmanovsky 2017 | Governor sửa tham chiếu chỉ khi cần, ít bảo thủ hơn lọc thông thấp; nhiều ứng dụng máy bay có ràng buộc biên độ và tốc độ cánh lái. |
| [79]† Gupta và cộng sự 2026 | NMPC biết lực đẩy cực đại theo pin giảm 25 % sai số vị trí; thêm lập lại quỹ đạo giảm 88 % (phần này mô phỏng). |
| [82] Vahidi, Stefanopoulou, Peng 2006 | MPC chia dòng FC/siêu tụ giữ hệ số dư oxy > 1,98, trong khi FC đứng một mình tụt về khoảng 1. |
| [50] SHK 1993 | Nhóm điều tra Saab/FMV: hệ thống phải tự hạn chế các lệnh quá lớn và quá nhanh so với khả năng. |
| [51]† Gibson 2001 | Đặt giới hạn tốc độ ở lệnh vòng hở được chịu đựng tốt hơn bão hòa trong vòng kín; các máy bay làm vậy không gặp PIO loại 2/3. |

**Phản bác / giới hạn (nhóm phải trả lời):**
- [59]: lọc hay giới hạn lệnh để tránh bão hòa làm giảm cơ động và không xử lý được gió giật.
- [64]: NMPC hội tụ tư thế chậm hơn PID, cũng vượt biên khi ràng buộc được nới mềm, chưa chạy được thời gian thực.
- [79]†: chỉ lập quỹ đạo bảo thủ vẫn vượt ngân sách lực đẩy khi có nhiễu, và chậm hơn 28 %; cần phản hồi giới hạn trực tuyến.
- [61]†: với hệ đơn giản, lợi ích của MPC phải chứng minh ở chỉ tiêu khác ngoài sai số bám (độ bền với trễ, mức dùng tốc độ cơ cấu chấp hành).

Từ đó, đóng góp của nhóm phải thể hiện qua: (1) dự đoán gió và tải nguồn chứ không chỉ lọc lệnh; (2) so sánh với bộ mốc **có** chống bão hòa, không phải bộ yếu; (3) chỉ tiêu gồm tần suất chạm giới hạn, dự trữ ổn định, độ bền với trễ, không chỉ sai số bám.

---

## L7. Giới hạn nguồn điện giới hạn trực tiếp lực đẩy và cơ cấu chấp hành

**Câu viết được:** Nguồn điện trên UAV không cấp được công suất tùy ý: sụt áp làm servo và động cơ mất tác dụng, điện trở trong làm lực đẩy khả dụng giảm theo trạng thái pin, còn pin nhiên liệu bị giới hạn chủ yếu bởi tốc độ tăng dòng (tăng nhanh gây thiếu oxy, sụt áp và suy giảm); vì vậy giới hạn nguồn trở thành giới hạn của chính cơ cấu chấp hành [2, 11, 12, 46, 76, 77, 78†, 79†, 81, 82, 83].

| Nguồn | Ý chính (điều kiện) |
|---|---|
| [76] Udris và cộng sự 2019 | UAV cánh bằng 14 kg rơi khi nguồn 5 V của servo sụt xuống 2,5–3 V. Sụt áp do một servo bị chập trên bộ hạ áp chung. |
| [77] Liller và cộng sự 2025 | UAV cánh bằng chạy siêu tụ + pin mặt trời: ga cao làm sụt áp bus tới mức bộ lái khởi động lại; phải giới hạn ga theo điện áp. Nguồn rất yếu (khoảng 40 W). |
| [79]† Gupta và cộng sự 2026 | Lực một động cơ 20 N trên nguồn bàn còn 17 N với pin; lực đẩy tổng cực đại giảm theo SOC (56 → 49 N). Multirotor. |
| [83] Vahidi, Kolmanovsky, Stefanopoulou 2007 | Giới hạn của FC là tốc độ tăng dòng: dòng lớn vẫn khả thi nếu tăng đủ chậm. FC ô tô có máy nén. |
| [12] Gong & Verstraete 2017 | Thang thời gian quá độ PEMFC; phải ràng buộc động học thay đổi tải hoặc thêm nguồn phụ đáp ứng nhanh. |
| [2] Verstraete và cộng sự 2012 | Đo thực: FC trễ theo bước công suất, ắc quy bù phần thiếu. |
| [11], [46] | Suy giảm FC tăng theo số lần và tốc độ thay đổi tải. |

**Phản bác / giới hạn:** [77] cho rằng ở UAV cánh bằng mất lực đẩy chưa chắc nguy cấp vì máy bay còn lượn được (không đo). [81–83] là FC ô tô có máy nén, chỉ dùng định tính cho FC UAV thở khí trời như H-500.

---

## L8. Ở UAV nhỏ, bão hòa cơ cấu chấp hành là vấn đề thực tế khi cơ động và có gió

**Câu viết được:** UAV cánh bằng cỡ nhỏ dùng servo rẻ, chậm, có trễ, và bay trong gió có tốc độ cùng cỡ tốc độ bay, nên khi cơ động hoặc gặp gió giật cơ cấu chấp hành dễ bị đẩy tới giới hạn; hỏng hóc servo và nguồn servo là nguyên nhân mất kiểm soát có rủi ro cao [60†, 62, 63, 66, 67, 68, 69†, 71†, 76].

| Nguồn | Ý chính |
|---|---|
| [62] Freeman 2014 | FMEA: hỏng servo/nguồn servo là nguyên nhân mất kiểm soát rủi ro cao; servo đo được là bậc nhất 8 Hz + trễ 40 ms. |
| [66] Bøhn và cộng sự 2024 (bay thật) | Gió trung bình khoảng 12,5 m/s, bằng 70 % tốc độ hành trình; trễ cơ cấu chấp hành chưa mô hình gây dao động mạnh. |
| [67] Yang và cộng sự 2021 (bay thật) | Gió 4 m/s bằng khoảng 30 % tốc độ khí, ảnh hưởng rõ tới bám đường. |
| [68] AAIB 2023, 2025 | Hai tai nạn UAV cánh bằng (Tekever AR3, WingtraOne) do hỏng servo cánh lái. |
| [63] Smith và cộng sự 2017 | UAV nhỏ nhẹ, chậm, gió giật cùng cỡ tốc độ bay nên cần lệch cánh lái nhiều, dễ bão hòa (lập luận, không đo). |

**Phản bác / giới hạn:** [62] đo thấy khi bay bằng danh định lệnh cánh lái độ cao chỉ dùng khoảng −11° đến −2° trong ±25°; [67] bay ổn trong gió nhẹ – vừa mà không xử lý bão hòa. Nên viết: bão hòa là vấn đề **khi cơ động, gió mạnh hoặc gần biên bao bay**, không phải khi bay hành trình êm. Với UAV của nhóm điều này càng rõ: ở cấu hình H-500 bảo thủ `21,80 kg` (`C_Dδe·|δe|`, `i_max_stack = 30 A`), cánh lái độ cao cần −29,95° ở 22 m/s (vượt biên ±27,5°; ở 25 m/s chỉ còn dư lượng 5,96°) và một stack H-500 không đủ duy trì bay bằng một mình ([MODEL.md](MODEL.md) mục 2.4). Với vòng LQI ([GIU_DO_CAO.md](GIU_DO_CAO.md)), đối chứng bỏ từng giới hạn ở [BANG_CHUNG.md](BANG_CHUNG.md) cho thấy giới hạn gây hại rõ nhất là **ga và nguồn**. Bộ A 16,65 kg, chuyến ngắn 90 s: 21/100 chuyến không giữ được độ cao (14/80 ở nhiệm vụ vừa sức), 18 chuyến trong đó hết khi chỉ bỏ trần ga; 10 chuỗi gió được dùng lại ở mọi nhiệm vụ nên không coi tỉ lệ này là xác suất. Chuyến dài 600 s: Bộ A thất bại 5/16, Bộ B (500 W) 12/16; cả 17 hết khi chỉ bỏ giới hạn nguồn. Giới hạn nguồn ở đây gồm công suất pin nhiên liệu và mức dự trữ ắc quy 30 % do nhóm đặt; mọi chuyến dài thất bại đều đã xuống tới mức dự trữ này. Cánh lái mới là nguyên nhân của 2 chuyến, nên chưa viết câu mạnh về bão hòa cánh lái dựa trên số của nhóm. Khi bay theo đường có gió trung bình 4 m/s, Bộ B với ắc quy đầu 31,2 % không leo nổi đoạn thẳng của P3 ở cả 3 chuỗi gió, với vòng LQI lẫn với MPC tới cánh lái; chỉ bỏ giới hạn nguồn thì không chuyến nào thất bại ([results/soat_pr23/](../results/soat_pr23/)). Các tỉ lệ khác trong [chung_minh_hong.md](../results/chung_minh_hong.md) và [so_sanh_phuong_phap.md](../results/so_sanh_phuong_phap.md) chưa dùng làm bằng chứng được, lý do ở [SOAT_PR23.md](SOAT_PR23.md).

---

## Đoạn mở đầu mẫu (ghép từ các câu trên)

Mọi cơ cấu chấp hành của máy bay đều bị giới hạn về góc lệch và tốc độ lệch, nhưng các phương pháp thiết kế điều khiển bay thông dụng thường bỏ qua các giới hạn này và chỉ xử lý sau [47, 54, 58, 64, 74]. Khi lệnh vượt giới hạn, chất lượng vòng kín suy giảm [48, 59, 63, 75]; với hệ không ổn định hoặc có trễ, hệ kín chỉ còn ổn định trong một vùng và có thể phân kỳ hoặc dao động tự duy trì [55, 58, 74, 75]. Riêng giới hạn tốc độ tạo trễ pha tăng theo biên độ lệnh và là nguyên nhân chính thức của tai nạn JAS 39 Gripen năm 1993 [47, 50, 59]. Các biện pháp tác động sau khi bão hòa đã xảy ra chỉ giảm nhẹ hậu quả, nhất là với giới hạn tốc độ [49, 54, 59, 75], trong khi đưa giới hạn vào thiết kế theo kiểu dự đoán tránh được bão hòa mà vẫn giữ chất lượng [64, 65, 70, 73, 74]. Trên UAV dùng nguồn lai, giới hạn của nguồn điện còn trở thành giới hạn của chính cơ cấu chấp hành [12, 76, 79, 83], và UAV nhỏ thường xuyên gặp gió có tốc độ cùng cỡ tốc độ bay [66, 67]. Chưa có nghiên cứu nào xét đồng thời giới hạn cánh lái thực đo (góc, tốc độ, trễ) và giới hạn nguồn lai pin nhiên liệu trong một bộ điều khiển dự đoán cho UAV cánh bằng ([LITERATURE.md](LITERATURE.md) mục 7).

## Nguồn quan trọng chưa đọc (cần tải)

Xem [LITERATURE.md](LITERATURE.md) mục 9.
