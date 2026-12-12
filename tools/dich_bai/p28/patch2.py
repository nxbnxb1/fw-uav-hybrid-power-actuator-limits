p='make_trans.py'; s=open(p,encoding='utf-8').read()
R=[
("khối lượng tăng thêm cho máy bay. Tổn thất công suất khoảng 20% cũng không mong muốn. Vì vậy, kịch bản thứ hai (Hình 4) được xem là không phù hợp.",
 "khối lượng tăng thêm, và tổn thất công suất khoảng 20% là không mong muốn. Vì vậy, kịch bản thứ hai (Hình 4) không phù hợp."),
("Các phương pháp này có thể kết hợp để tăng hiệu suất. Hệ thống kết hợp nhiều nguồn năng lượng gọi là hệ thống nguồn lai [18]. Hệ thống lai",
 "Các phương pháp này có thể kết hợp để tăng hiệu suất; hệ thống kết hợp nhiều nguồn gọi là hệ thống nguồn lai [18]. Hệ thống lai"),
("Trong kịch bản thứ hai, điện áp đầu ra của pin nhiên liệu được tăng lên, tuy nhiên, như trường hợp đầu, phần công suất yêu cầu còn lại do ắc quy đáp ứng. Khi đó,",
 "Kịch bản thứ hai tăng điện áp đầu ra của pin nhiên liệu, nhưng như trường hợp đầu, phần công suất còn lại do ắc quy đáp ứng. Khi đó,"),
]
for a,b in R:
    assert s.count(a)==1,a; s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
