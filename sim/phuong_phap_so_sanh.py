"""Năm phương pháp bám đường thông thường để so sánh (docs/KE_HOACH.md mục 2, bước 3).

    B1    dẫn đường L1                          sim/dan_duong.py    [156] Park, Deyst, How, JGCD 2007
    B3    bão hòa lồng nhau                     sim/dan_duong.py    [91]  Beard, Ferrin, Humpherys, IEEE TCST 2014
    B2    bám đường tối ưu, quan sát gió        sim/dan_duong.py    [67]  Yang và cộng sự, IEEE TCST 2021
    B4a   MPC ở mức lệnh                        sim/mpc_157.py      [157] Gavilan, Vazquez, Camacho, IEEE TAES 2015
    B4b   NMPC tới cánh lái                     sim/nmpc_98.py      [98]  Reinhardt, Gros, Johansen, CCTA 2023

So công bằng: cùng máy bay, giới hạn, chuỗi gió, bộ chia nguồn; không phương pháp nào biết gió tương lai. B1, B3, B2, B4a chỉ khác nhau ở lệnh góc
nghiêng (B4a thêm lệnh tốc độ); vòng góc nghiêng, vòng giữ độ cao và tốc độ dùng chung (sim/giu_do_cao.py: DocLQI làm chính, DocBMRe làm phụ).
B4b ra thẳng cánh lái và ga nên không dùng hai vòng này. Lệnh góc nghiêng của mọi phương pháp bị chặn ở ±45° (bao bay).

Tham số chính của mỗi phương pháp được chỉnh cùng một cách, trên cùng các chuyến bay (scripts/so_sanh_phuong_phap.py chinh).
"""
from .dan_duong import BoB1L1, BoB2BamToiUu, BoB3BaoHoaLong
from .mpc_157 import BoB4aMPC157
from .nmpc_98 import BoB4bNMPC98

PHUONG_PHAP = {"B1": BoB1L1, "B3": BoB3BaoHoaLong, "B2": BoB2BamToiUu, "B4a": BoB4aMPC157, "B4b": BoB4bNMPC98}
TEN = {"B1": "Dẫn đường L1 [156]", "B3": "Bão hòa lồng nhau [91]", "B2": "Bám đường tối ưu, quan sát gió [67]",
       "B4a": "MPC ở mức lệnh [157]", "B4b": "NMPC tới cánh lái [98]"}
# Tham số chính của từng phương pháp và các giá trị được thử khi chỉnh, đều có số của bài gốc: L1 = 150 m, k = 1, Tp = 20 s, k_Q = 30, k_p = 0,02.
# Mỗi phương pháp 5 giá trị; B3 thêm hai giá trị nhỏ, B4b thêm bốn giá trị lớn vì lượt đầu chọn trúng mép dải (0,7 và 0,04).
CHINH = {"B1": ("L1", (35.0, 50.0, 70.0, 100.0, 150.0)), "B3": ("k", (0.35, 0.5, 0.7, 1.0, 1.4, 2.0, 2.8)), "B2": ("Tp", (3.5, 5.0, 8.0, 12.0, 20.0)),
         "B4a": ("k_Q", (3.0, 10.0, 30.0, 100.0, 300.0)), "B4b": ("k_p", (0.01, 0.014, 0.02, 0.028, 0.04, 0.056, 0.08, 0.113, 0.16))}
THAM_SO = {"B1": {"L1": 100.0}, "B3": {"k": 0.7}, "B2": {"Tp": 8.0}, "B4a": {"k_Q": 100.0}, "B4b": {"k_p": 0.08}}


def tao_bo(ma, vong_doc="LQI", **tham_so):
    """Hàm tạo bộ điều khiển cho chay_duong_bay, dùng tham số đã chọn ở THAM_SO trừ khi ghi đè."""
    kw = {**THAM_SO[ma], **tham_so}
    if ma != "B4b":
        kw["vong_doc"] = vong_doc
    return lambda P, t0, lim: PHUONG_PHAP[ma](P, t0, lim, **kw)
