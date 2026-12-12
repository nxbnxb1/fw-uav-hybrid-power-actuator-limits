p='make_trans.py'; s=open(p,encoding='utf-8').read()
R=[
("Như đã nêu, các phương pháp này có thể được kết hợp để tăng hiệu suất. Các hệ thống kết hợp nhiều nguồn năng lượng khác nhau được gọi là hệ thống nguồn lai [18]. Các hệ thống lai",
 "Các phương pháp này có thể kết hợp để tăng hiệu suất. Hệ thống kết hợp nhiều nguồn năng lượng gọi là hệ thống nguồn lai [18]. Hệ thống lai"),
("Mô tả nền tảng UAV thử nghiệm, các thử nghiệm tiêu thụ công suất của UAV, thử nghiệm lực đẩy tĩnh chỉ dùng ắc quy và bay thử UAV chỉ dùng ắc quy đã được thực hiện và trình bày cho nhiệm vụ thứ nhất.",
 "Nền tảng UAV thử nghiệm, thử nghiệm tiêu thụ công suất, thử nghiệm lực đẩy tĩnh và bay thử chỉ dùng ắc quy được thực hiện và trình bày cho nhiệm vụ thứ nhất."),
("khối lượng tăng thêm cho máy bay. Việc gây tổn thất công suất khoảng 20% cũng là điều không mong muốn. Vì vậy, kịch bản thứ hai trình bày trong Hình 4 được xem là không phù hợp.",
 "khối lượng tăng thêm cho máy bay. Tổn thất công suất khoảng 20% cũng không mong muốn. Vì vậy, kịch bản thứ hai (Hình 4) được xem là không phù hợp."),
("Các tác giả tuyên bố không có xung đột lợi ích tài chính hay quan hệ cá nhân nào có thể ảnh hưởng đến công trình được trình bày trong bài báo này.",
 "Các tác giả tuyên bố không có lợi ích tài chính hay quan hệ cá nhân nào có thể ảnh hưởng đến công trình trong bài báo này."),
("(i) ắc quy có xuống dưới điện áp làm việc tới hạn (23.8V) hay không,","(i) ắc quy có xuống dưới điện áp tới hạn (23.8V) không,"),
("(ii) pin nhiên liệu có thể tạo ra dòng điện đủ đưa máy bay tới pha hạ cánh hay không,","(ii) pin nhiên liệu có tạo đủ dòng để máy bay tới pha hạ cánh không,"),
("(iii) trạng thái nhiên liệu (SOF) trong bình hydro và trạng thái sạc của ắc quy (SOC).","(iii) trạng thái nhiên liệu bình hydro (SOF) và trạng thái sạc ắc quy (SOC)."),
("<b>Bảng 2</b> –<b> Kết quả thử nghiệm lực đẩy tĩnh.</b>","<b>Bảng 2</b> –<b> Kết quả thử lực đẩy tĩnh.</b>"),
("<i>Nền tảng UAV thử nghiệm</i> ","<i>Nền tảng UAV thử nghiệm</i><br>"),
("<i>Thử nghiệm tiêu thụ công suất của UAV</i> ","<i>Thử nghiệm tiêu thụ công suất của UAV</i><br>"),
("<i>Kịch bản 1</i> ","<i>Kịch bản 1</i><br>"),("<i>Kịch bản 2</i> ","<i>Kịch bản 2</i><br>"),
("<i>Kịch bản 3</i> ","<i>Kịch bản 3</i><br>"),("<i>Lựa chọn ắc quy</i> ","<i>Lựa chọn ắc quy</i><br>"),
]
for a,b in R:
    assert s.count(a)==1,a; s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
