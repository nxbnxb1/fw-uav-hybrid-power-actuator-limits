"""Hai phép bay bổ sung cho phép so năm phương pháp, để trả lời hai câu mà lượt chính chưa trả lời được.

    python scripts/so_sanh_bo_sung.py nghieng <pp> [phần] [số phần]     chuyến rẽ gắt đã hỏng có do trần góc nghiêng 45° không: bay lại đúng chuỗi gió đó khi nới lên 65°
    python scripts/so_sanh_bo_sung.py nhe <pp> [ô ...]                  kết luận về leo dốc có đúng ở máy bay 13,65 kg không: đường dốc hơn, đủ đối chứng

Trần góc nghiêng 45° là giới hạn an toàn đặt cho mọi phương pháp, không phải giới hạn linh kiện, nên lượt chính không có bản đối chứng cho nó. 65° đủ cho mọi mức khó đã
bay (cần nhiều nhất 59,3° khi bay đúng trên đường trong gió đều). Ở 13,65 kg, các mức leo của lượt chính chỉ đòi tới 1,31 lần khả năng leo tính tĩnh. Bốn ô đầu dưới đây đòi
1,40–1,60 lần, ngang bốn ô khó nhất của máy bay 16,65 kg. Bốn ô sau (1,80–2,00 lần) thêm vào sau khi thấy bốn ô đầu gần như không làm hỏng chuyến nào.
"""
import glob
import json
import os
import sys
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
import scripts.so_sanh_phuong_phap as ss                                                      # noqa: E402

PHI_NOI = 65.0
NOI = {f"nới nghiêng {PHI_NOI:g}°": ({"envelope.phi_max_deg": PHI_NOI}, False), f"nới nghiêng {PHI_NOI:g}°, bỏ hết": ({**ss.BAN["bỏ hết"][0], "envelope.phi_max_deg": PHI_NOI}, True)}
O_NHE = ((1.0, 3.5, 7.0), (1.0, 3.5, 10.0), (1.0, 4.0, 4.0), (1.0, 4.0, 7.0), (1.0, 4.5, 7.0), (1.0, 4.5, 10.0), (1.0, 5.0, 4.0), (1.0, 5.0, 7.0))      # (k_R, k_h, gió)
HAT_NHE, KHUNG_NHE = range(1, 11), 8.0


def bay(v):
    ss.BAN.update(NOI)
    return ss.bay(v)


def nghieng(pp, phan=0, so_phan=1):
    G = []
    for f in sorted(glob.glob(os.path.join(ss.RA, f"P5_{pp}_*.json"))):
        G += [r for r in json.load(open(f, encoding="utf-8"))["chuyen"] if r["ban"] == "đủ giới hạn" and r["that_bai"] and r["k_h"] == 1.0]
    khoa = list(ss.viec(pp, "P5", 0.0, 1))
    V = [dict({k: r[k] for k in khoa}, ban=b) for r in G[phan::so_phan] for b in NOI]
    with Pool(os.cpu_count()) as p:
        R = p.map(bay, V, chunksize=1)
    ss.ghi(f"nghieng_{pp}_{phan}", [{k: r[k] for k in (*khoa, "that_bai", "ly_do", "t_hong", "hoan_thanh", "lech_max", "eh_max", "alpha_max", "phi_max")} for r in R])
    ss.in_bang(R, ["pp", "ban"])


def nhe(pp, *o):
    O = [O_NHE[int(i)] for i in o] or O_NHE
    R = ss.chay("_".join(["nhe", pp, *o]), [ss.viec(pp, "P5", w, s, k_R=k, k_h=h, khung=KHUNG_NHE) for k, h, w in O for s in HAT_NHE])
    ss.in_bang(R, ["pp", "khung", "k_h", "gio", "ban"])


if __name__ == "__main__":
    che_do, pp, *a = sys.argv[1:]
    if che_do == "nghieng":
        nghieng(pp, *map(int, a))
    elif che_do == "nhe":
        nhe(pp, *a)
    else:
        sys.exit(__doc__)
