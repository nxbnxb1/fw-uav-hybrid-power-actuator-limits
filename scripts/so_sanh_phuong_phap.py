"""So sánh 5 phương pháp bám đường thông thường B1, B3, B2, B4a, B4b trên đường bay P1–P5 (docs/KE_HOACH.md bước 2 và 3).

    python scripts/so_sanh_phuong_phap.py chinh <pp> [giá trị]            chỉnh tham số chính ở sáu ô khó của P5, chuỗi gió riêng (101–106)
    python scripts/so_sanh_phuong_phap.py P5 <pp> <k_R> <k_h> [gió]       P5 theo độ khó: 4 mức gió × 20 chuỗi gió
    python scripts/so_sanh_phuong_phap.py dai <P1..P4> <pp> <A|B> <SOC đầu, %, vd 80 hoặc 80-50-40> [gió] [chuỗi gió]   bay trọn đường dài, 3 chuỗi gió
    python scripts/so_sanh_phuong_phap.py kiem_chinh                      kiểm THAM_SO đúng giá trị được chọn từ số liệu chỉnh; chạy trước khi bay chính
    python scripts/so_sanh_phuong_phap.py do_ben <pp> [ô 0..5]            P5 với máy bay 13,65 kg và với vòng dọc phụ BM + bù rẽ
    python scripts/so_sanh_phuong_phap.py tong_hop                        đọc results/so_sanh/*.json, viết báo cáo và hình
    python scripts/so_sanh_bo_sung.py ... ; python scripts/so_sanh_vet_bay.py     hai phép bay bổ sung; vết bay của hình ví dụ (chạy sau lượt P5)

Mỗi lệnh ở trên chạy được trên một máy riêng (.thu_nhe), ghi results/so_sanh/<tên>.json. Chuyến nào THẤT BẠI (sim/cham_that_bai.py) thì bay lại
trên đúng chuỗi gió đó khi bỏ từng giới hạn linh kiện; trễ servo và ắc quy lúc đầu giữ nguyên. Trên P5 ở gió từ 7 m/s, năm chuỗi gió đầu bay đối chứng
cả chuyến đạt, để biết bỏ giới hạn có làm chuyến đạt thành hỏng hay không. Không loại chuyến nào khỏi thống kê.
"""
import ast
import glob
import hashlib
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
warnings.simplefilter("ignore")
from scripts.bang_chung_gioi_han import EMSDai, NGAN                                   # noqa: E402
from scripts.doi_chung_gioi_han import GA_NHANH                                       # noqa: E402
from sim.bo_linh_kien import tao_uav                                                   # noqa: E402
from sim.duong_bay import chay_duong_bay, tao_duong_bay                                # noqa: E402
from sim.gio import Gio                                                                # noqa: E402
from sim.phuong_phap_so_sanh import CHINH, PHUONG_PHAP, THAM_SO, tao_bo                # noqa: E402
from sim.tai_lap import thong_tin                                                      # noqa: E402

DT, VA = 0.01, 24.0
GIO = (0.0, 4.0, 7.0, 10.0)                     # m/s, gió trung bình thổi về hướng Đông (docs/KE_HOACH.md mục 3)
HAT_CHINH, HAT_P5, HAT_DAI, HAT_HAI_CHIEU, HAT_BEN = range(101, 107), range(1, 21), range(1, 4), range(1, 6), range(1, 11)
T_GIO_P5 = 360.0                                # s, đủ cho đường P5 dài nhất; cùng độ dài thì cùng seed cho cùng chuỗi gió ở mọi bán kính
# (k_R, k_h, gió) để chỉnh tham số: ba ô rẽ gắt và ba ô leo dốc, chọn theo lượt dò với chuỗi gió 101–106. Ba ô rẽ chủ yếu phân biệt được B3 và B2; B1, B4a, B4b hầu
# như không hỏng ở đó với giá trị thử nào.
O_CHINH = ((0.8, 1.0, 10.0), (0.6, 1.0, 7.0), (0.5, 1.0, 4.0), (1.0, 2.5, 7.0), (1.0, 2.5, 10.0), (1.0, 3.0, 7.0))
RA = os.path.join(ROOT, "results", "so_sanh")
# Các bản giới hạn: NGAN của bằng chứng trước, thêm bản chỉ bỏ tốc độ ga. tên: (ghi đè, bỏ giới hạn công suất nguồn)
BAN = {**{k: NGAN[k] for k in ("đủ giới hạn", "bỏ giới hạn nguồn", "bỏ trần ga")}, "bỏ tốc độ ga": (GA_NHANH, False),
       **{k: NGAN[k] for k in ("bỏ giới hạn cánh lái", "bỏ ga, tốc độ ga, nguồn", "bỏ hết")}}


def bay(v, giu_log=False):
    """Một chuyến bay. v: dict(pp, duong, k_R, k_h, bo, khung, soc, gio, roi, seed, ban, vong_doc, tham_so). giu_log: kèm "log" theo thời gian để vẽ."""
    warnings.simplefilter("ignore")
    ov, bo_nguon = BAN[v["ban"]]
    uav = tao_uav(v["bo"], v["khung"], dt=DT, them=ov, gioi_han_nguon=not bo_nguon)
    duong = tao_duong_bay(v["duong"], Va=VA, **({"k_R": v["k_R"], "k_h": v["k_h"]} if v["duong"] == "P5" else {}))
    t_max = 1.6 * duong.L_tong / VA + 30.0
    gio = Gio(v["roi"], Tend=T_GIO_P5 if v["duong"] == "P5" else t_max + 1.0, dt=DT, seed=v["seed"], V=VA, wind_ned=(0.0, v["gio"], 0.0))
    t = time.perf_counter()
    r = chay_duong_bay(uav, tao_bo(v["pp"], vong_doc=v["vong_doc"], **v["tham_so"]), duong, gio=gio, ems_cls=EMSDai, dt=DT, t_max=t_max, soc0=v["soc"], giu_log=giu_log)
    return dict(v, giay_may=round(time.perf_counter() - t, 1), **{k: (round(x, 4) if isinstance(x, float) else x) for k, x in r.items() if k != "duong"})


def viec(pp, duong, gio, seed, k_R=1.0, k_h=1.0, bo="A", khung=11.0, soc=0.8, ban="đủ giới hạn", vong_doc="LQI", tham_so=None):
    return dict(pp=pp, duong=duong, k_R=k_R, k_h=k_h, bo=bo, khung=khung, soc=soc, gio=float(gio), roi="mil_vua" if duong == "P5" else "mil_nhe", seed=int(seed),
                ban=ban, vong_doc=vong_doc, tham_so=dict(tham_so or {}))


RIENG = {"mpc_157.py": "B4a", "nmpc_98.py": "B4b"}                                      # file chỉ một phương pháp dùng khi bay


def _cay(p):
    """Cây cú pháp của một file Python, bỏ docstring (chú thích vốn không nằm trong cây): sửa lời giải thích thì cây không đổi."""
    with open(p, encoding="utf-8") as f:
        t = ast.parse(f.read())
    for n in ast.walk(t):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and ast.get_docstring(n, clean=False) is not None:
            n.body = n.body[1:]
    return ast.dump(t).encode()


def ma_code(pp):
    """Mã của bản code quyết định một chuyến bay của phương pháp pp: "<mã phần chung>-<mã file riêng của pp, nếu có>". Không tính phuong_phap_so_sanh.py, nơi ghi
    THAM_SO (đã lưu trong file số liệu). tong_hop đòi mọi số liệu cùng một mã phần chung và mỗi phương pháp chỉ một mã, để số liệu chỉnh tham số và số liệu
    chính, của mọi phương pháp, đều thuộc cùng một bản code. Mã tính bằng Python 3.13; bản Python khác viết cây cú pháp khác nên ra mã khác. Mã không thấy
    thay đổi ở PHUONG_PHAP và tao_bo trong phuong_phap_so_sanh.py: đổi hai chỗ đó thì phải tự bay lại."""
    sim = sorted(glob.glob(os.path.join(ROOT, "sim", "*.py")))
    chung = [p for p in sim if os.path.basename(p) not in {*RIENG, "phuong_phap_so_sanh.py"}]
    chung += [os.path.join(ROOT, *p.split("/")) for p in ("scripts/so_sanh_phuong_phap.py", "scripts/bang_chung_gioi_han.py", "scripts/doi_chung_gioi_han.py", "y_tuong/ems_ba_vong_p1.py")]
    h = hashlib.sha256()
    for p in chung:
        h.update(os.path.relpath(p, ROOT).encode() + _cay(p))
    for p in sorted(glob.glob(os.path.join(ROOT, "config", "*.toml"))):
        with open(p, "rb") as f:
            h.update(os.path.relpath(p, ROOT).encode() + f.read())
    rieng = [hashlib.sha256(_cay(p)).hexdigest()[:8] for p in sim if RIENG.get(os.path.basename(p)) == pp]
    return "-".join([h.hexdigest()[:12], *rieng])


def ghi(ten, R):
    os.makedirs(RA, exist_ok=True)
    tt = thong_tin()
    dau = json.dumps(dict(commit=tt["commit"], ma_code=ma_code(R[0]["pp"]), lan_chay=tt["lan_chay"], thu_vien=tt["thu_vien"], tham_so_chung=THAM_SO), ensure_ascii=False)[:-1]
    with open(os.path.join(RA, ten + ".json"), "w", encoding="utf-8") as f:                              # mỗi chuyến một dòng
        f.write(dau + ', "chuyen": [\n' + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in R) + "\n]}\n")


def la_hai_chieu(r):
    """Chuyến P5 được bay đối chứng dù đạt hay hỏng: chuỗi gió 1–5, gió trung bình từ 7 m/s, nơi máy bay ở gần giới hạn."""
    return r["seed"] in HAT_HAI_CHIEU and r["gio"] >= 7.0


def chay(ten, V, doi_chung=True, hai_chieu=False):
    """Bay các chuyến trong V rồi bay đối chứng cho chuyến thất bại, và cho mọi chuyến thỏa la_hai_chieu nếu hai_chieu; ghi results/so_sanh/<ten>.json."""
    t = time.time()
    V = sorted(V, key=lambda v: -v["gio"])                          # chuyến khó (hay lâu) chạy trước để bốn nhân cùng xong
    with Pool(os.cpu_count()) as p:
        R = p.map(bay, V, chunksize=1)
        if doi_chung:
            ghi(ten, R)                                             # ghi trước để không mất chuyến gốc nếu máy bị ngắt lúc bay đối chứng
            D = p.map(bay, [dict({k: r[k] for k in V[0]}, ban=b) for r in R if r["that_bai"] or (hai_chieu and la_hai_chieu(r)) for b in list(BAN)[1:]], chunksize=1)
            R += [{k: r[k] for k in (*V[0], "that_bai", "ly_do", "t_hong", "hoan_thanh", "lech_max", "eh_max", "alpha_max")} for r in D]      # đủ cho phần tổng hợp
    ghi(ten, R)
    print(f"{ten}: {len(R)} chuyến, {time.time() - t:.0f} s")
    return R


def in_bang(R, khoa):
    """In gọn ra nhật ký: mỗi dòng một nhóm chuyến có cùng giá trị ở các khóa."""
    nhom = {}
    for r in R:
        nhom.setdefault(tuple(str(r[k]) for k in khoa), []).append(r)
    for k, q in nhom.items():
        ld = {}
        for r in q:
            for x in r["ly_do"]:
                ld[x] = ld.get(x, 0) + 1
        if "t_cham" not in q[0]:                                    # chuyến đối chứng
            print(f"{' '.join(k):60s} hỏng {sum(r['that_bai'] for r in q):2d}/{len(q):2d} | {ld or ''}")
            continue
        m = lambda c: np.median([r[c] for r in q])
        print(f"{' '.join(k):60s} hỏng {sum(r['that_bai'] for r in q):2d}/{len(q):2d} | lệch ngang RMS {m('lech_rms'):5.1f} max {m('lech_max'):6.1f} | độ cao max "
              f"{m('eh_max'):5.1f} | α {m('alpha_max'):4.1f} | φ {m('phi_max'):4.1f} | cánh lái {np.median([r['t_cham']['cánh lái độ cao'] for r in q]):5.1f} s, trần ga "
              f"{np.median([r['t_cham']['trần ga'] for r in q]):5.1f} s | {np.median([r['giay_may'] for r in q]):5.1f} s máy | {ld or ''}")


def main():
    che_do, a = sys.argv[1], sys.argv[2:]
    if che_do == "chinh":
        pp = a[0]
        ten, gia_tri = CHINH[pp]
        if len(a) > 1:
            gia_tri = [float(a[1])]
        R = chay("_".join(["chinh", *a]), [viec(pp, "P5", w, s, k_R=k, k_h=h, tham_so={ten: g}) for g in gia_tri for k, h, w in O_CHINH for s in HAT_CHINH],
                 doi_chung=False)
        in_bang(R, ["pp", "tham_so"])
        in_bang(R, ["pp", "tham_so", "k_R", "k_h", "gio"])
    elif che_do == "P5":
        pp, k, h = a[0], float(a[1]), float(a[2])
        gio = [float(a[3])] if len(a) > 3 else GIO
        R = chay("_".join(["P5", *a]), [viec(pp, "P5", w, s, k_R=k, k_h=h) for w in gio for s in HAT_P5], hai_chieu=True)
        in_bang(R, ["pp", "k_R", "k_h", "gio", "ban"])
    elif che_do == "dai":
        ma, pp, bo = a[:3]
        gio, hat = [float(a[4])] if len(a) > 4 else GIO, [int(a[5])] if len(a) > 5 else HAT_DAI
        R = chay("_".join(["dai", *a]), [viec(pp, ma, w, s, bo=bo, soc=float(q) / 100) for q in a[3].split("-") for w in gio for s in hat])
        in_bang(R, ["duong", "pp", "bo", "soc", "gio", "ban"])
    elif che_do == "do_ben":
        pp, o = a[0], O_CHINH[int(a[1]):int(a[1]) + 1] if len(a) > 1 else O_CHINH
        V = [viec(pp, "P5", w, s, k_R=k, k_h=h, khung=8.0) for k, h, w in o for s in HAT_BEN]
        if pp != "B4b":
            V += [viec(pp, "P5", w, s, k_R=k, k_h=h, vong_doc="BM_re") for k, h, w in o for s in HAT_BEN]
        R = chay("_".join(["do_ben", *a]), V)
        in_bang(R, ["pp", "khung", "vong_doc", "k_R", "k_h", "gio", "ban"])
    elif che_do == "kiem_chinh":
        from scripts.so_sanh_tong_hop import phan_chinh
        md = []
        c = phan_chinh(md)
        print("\n".join(md))
        cu = sorted({p for _, _, p, m in c if m != ma_code(p)})
        if cu:
            sys.exit(f"số liệu chỉnh của {', '.join(cu)} bay bằng bản code khác code hiện tại: phải chỉnh lại")
    elif che_do == "tong_hop":
        from scripts.so_sanh_tong_hop import tong_hop
        tong_hop()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
