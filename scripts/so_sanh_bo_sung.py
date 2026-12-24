"""Hai phép bay bổ sung cho phép so năm phương pháp, để trả lời hai câu mà lượt chính chưa trả lời được.

    python scripts/so_sanh_bo_sung.py nghieng <pp> <trần> [phần] [số phần]   chuyến rẽ gắt đã hỏng bị chặn bởi trần góc nghiêng 45° hay bởi linh kiện: bay lại đúng chuỗi gió đó với trần cao hơn
    python scripts/so_sanh_bo_sung.py nghieng_dat <pp> <trần> [phần] [số phần]   chiều ngược lại: chuyến rẽ gắt đang đạt có thành hỏng khi nâng trần không (các ô có ít nhất một chuyến hỏng)
    python scripts/so_sanh_bo_sung.py nhe <pp> [ô ...]                      kết luận về leo dốc có đúng ở máy bay 13,65 kg không: đường dốc hơn, đủ đối chứng

Trần góc nghiêng 45° là giới hạn an toàn đặt cho mọi phương pháp, không phải giới hạn linh kiện, nên lượt chính không có bản đối chứng cho nó. Đường bay trong gió đều cần
nghiêng nhiều nhất 59,3°. Tính tĩnh ở 24 m/s, 16,65 kg: rẽ đều ở 43° đã cần hết 27,5° cánh lái độ cao, ở 62° thì góc tấn chạm 16°. Vì vậy phải bay nhiều mức trần, và ở mỗi mức
bỏ riêng từng giới hạn linh kiện. Trần 65° bay trước (hai bản); sau khi thấy nó đã vượt góc tấn cho phép mới thêm 50°, 55°, 60°.

Ở 13,65 kg, các mức leo của lượt chính chỉ đòi tới 1,31 lần khả năng leo tính tĩnh. Bốn ô đầu dưới đây đòi 1,40–1,60 lần, ngang các ô khó của máy bay 16,65 kg. Chúng hỏng 43/200
chuyến, chỉ 22 vì độ cao, nên thêm bốn ô sau (1,80–2,00 lần).
"""
import glob
import json
import os
import sys
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
import scripts.so_sanh_phuong_phap as ss                                                      # noqa: E402

TRAN_NOI = (50.0, 55.0, 60.0, 65.0)                                                            # độ
_KEM = {50.0: ("bỏ giới hạn cánh lái", "bỏ hết"), 55.0: ("bỏ giới hạn cánh lái", "bỏ trần ga", "bỏ hết"), 60.0: ("bỏ giới hạn cánh lái", "bỏ trần ga", "bỏ hết"), 65.0: ("bỏ hết",)}


def ten_noi(tran, kem=None):
    return f"nới nghiêng {tran:g}°" + (f", {kem}" if kem else "")


# mỗi mức trần: chỉ nới trần, và nới trần kèm từng bản bỏ giới hạn của lượt chính
NOI = {ten_noi(t): ({"envelope.phi_max_deg": t}, False) for t in TRAN_NOI}
NOI.update({ten_noi(t, b): ({**ss.BAN[b][0], "envelope.phi_max_deg": t}, ss.BAN[b][1]) for t in TRAN_NOI for b in _KEM[t]})
O_NHE = ((1.0, 3.5, 7.0), (1.0, 3.5, 10.0), (1.0, 4.0, 4.0), (1.0, 4.0, 7.0), (1.0, 4.5, 7.0), (1.0, 4.5, 10.0), (1.0, 5.0, 4.0), (1.0, 5.0, 7.0))      # (k_R, k_h, gió)
HAT_NHE, KHUNG_NHE = range(1, 11), 8.0


def bay(v):
    ss.BAN.update(NOI)
    return ss.bay(v)


def nghieng(pp, tran, phan=0, so_phan=1):
    tran, phan, so_phan = float(tran), int(phan), int(so_phan)
    G = []
    for f in sorted(glob.glob(os.path.join(ss.RA, f"P5_{pp}_*.json"))):
        G += [r for r in json.load(open(f, encoding="utf-8"))["chuyen"] if r["ban"] == "đủ giới hạn" and r["that_bai"] and r["k_h"] == 1.0]
    khoa = list(ss.viec(pp, "P5", 0.0, 1))
    V = [dict({k: r[k] for k in khoa}, ban=ten_noi(tran, b)) for r in G[phan::so_phan] for b in (None, *_KEM[tran])]
    with Pool(os.cpu_count()) as p:
        R = p.map(bay, V, chunksize=1)
    ss.ghi(f"nghieng_{pp}_{phan}" if tran == 65.0 else f"nghieng_{pp}_{tran:g}_{phan}",
           [{k: r[k] for k in (*khoa, "that_bai", "ly_do", "t_hong", "hoan_thanh", "lech_max", "eh_max", "alpha_max", "phi_max")} for r in R])
    ss.in_bang(R, ["pp", "ban"])


def o_co_hong(R):
    """Các ô rẽ gắt (k_R, gió) có ít nhất một chuyến hỏng, tính trên cả năm phương pháp."""
    return {(r["k_R"], r["gio"]) for r in R if r["ban"] == "đủ giới hạn" and r["that_bai"] and r["k_h"] == 1.0}


def nghieng_dat(pp, tran, phan=0, so_phan=1):
    tran, phan, so_phan = float(tran), int(phan), int(so_phan)
    R = [r for f in sorted(glob.glob(os.path.join(ss.RA, "P5_*.json"))) for r in json.load(open(f, encoding="utf-8"))["chuyen"] if r["ban"] == "đủ giới hạn" and r["k_h"] == 1.0]
    o, khoa = o_co_hong(R), list(ss.viec(pp, "P5", 0.0, 1))
    G = [r for r in R if r["pp"] == pp and not r["that_bai"] and (r["k_R"], r["gio"]) in o]
    V = [dict({k: r[k] for k in khoa}, ban=ten_noi(tran)) for r in G[phan::so_phan]]
    with Pool(os.cpu_count()) as p:
        R = p.map(bay, V, chunksize=1)
    ss.ghi(f"nghieng_dat_{pp}_{tran:g}_{phan}", [{k: r[k] for k in (*khoa, "that_bai", "ly_do", "t_hong", "hoan_thanh", "lech_max", "eh_max", "alpha_max", "phi_max")} for r in R])
    ss.in_bang(R, ["pp", "ban"])


def nhe(pp, *o):
    O = [O_NHE[int(i)] for i in o] or O_NHE
    R = ss.chay("_".join(["nhe", pp, *o]), [ss.viec(pp, "P5", w, s, k_R=k, k_h=h, khung=KHUNG_NHE) for k, h, w in O for s in HAT_NHE])
    ss.in_bang(R, ["pp", "khung", "k_h", "gio", "ban"])


if __name__ == "__main__":
    che_do, pp, *a = sys.argv[1:]
    if che_do == "nghieng":
        nghieng(pp, *a)
    elif che_do == "nghieng_dat":
        nghieng_dat(pp, *a)
    elif che_do == "nhe":
        nhe(pp, *a)
    else:
        sys.exit(__doc__)
