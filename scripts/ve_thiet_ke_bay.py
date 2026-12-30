"""Hai hình giải thích cách bay mô phỏng, vẽ từ số liệu đã có trong results/so_sanh/ (không bay lại chuyến nào).

    python scripts/ve_thiet_ke_bay.py     ghi results/thiet_ke_mot_chuyen.png, results/thiet_ke_thi_nghiem.png

Hình 1: chuyến ví dụ của scripts/so_sanh_vet_bay.py, phương pháp B1. Hình 2: 28 mức khó của P5 và số lượt mô phỏng từng nhóm.
"""
import glob
import json
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts import kieu_hinh as K                                  # noqa: E402
from sim.cham_that_bai import E_H                                   # noqa: E402
from sim.duong_bay import CungTron, tao_duong_bay                   # noqa: E402

RA = os.path.join(ROOT, "results", "so_sanh")
DU = "đủ giới hạn"
XANH, CAM, LUC = K.MAU[0], K.MAU[1], K.MAU[2]
TEN_BAN = {DU: "đủ mọi giới hạn", "bỏ giới hạn nguồn": "bỏ giới hạn nguồn", "bỏ tốc độ ga": "bỏ giới hạn tốc độ ga", "bỏ giới hạn cánh lái": "bỏ giới hạn cánh lái",
           "bỏ trần ga": "bỏ trần ga", "bỏ ga, tốc độ ga, nguồn": "bỏ ga, tốc độ ga và nguồn", "bỏ hết": "bỏ tất cả"}


def doc(mau):
    R = []
    for p in sorted(glob.glob(os.path.join(RA, mau))):
        with open(p, encoding="utf-8") as f:
            R += json.load(f)["chuyen"]
    return R


def hinh_mot_chuyen(plt, P5, pp="B1"):
    with open(os.path.join(RA, "vet_bay.json"), encoding="utf-8") as f:
        V = json.load(f)
    dk = {k: V[k] for k in ("k_R", "k_h", "gio", "seed")}
    L = {r["ban"]: r for r in V["chuyen"] if r["pp"] == pp}
    a, b = ({k: np.array(v) for k, v in L[x]["so"].items()} for x in (DU, "bỏ trần ga"))
    ta, tb, th = np.arange(len(a["h"])) * V["dt"], np.arange(len(b["h"])) * V["dt"], L[DU]["t_hong"]
    tran = a["ga"] >= 0.998
    fig = plt.figure(figsize=(K.COT2, 5.6), layout="constrained")
    gs = fig.add_gridspec(6, 2, width_ratios=[1.0, 1.25])
    m = fig.add_subplot(gs[:4, 0])
    d = tao_duong_bay("P5", Va=24.0, k_R=dk["k_R"], k_h=dk["k_h"])
    xy = d.mau(np.linspace(0.0, d.L_tong, 1500))[0]
    m.plot(xy[1], xy[0], color="#c4c4c4", lw=4.0, solid_capstyle="round", label="đường yêu cầu")
    m.plot(a["pe"], a["pn"], color=XANH, lw=1.0, label="đường máy bay bay")
    m.plot(np.where(tran, a["pe"], np.nan), np.where(tran, a["pn"], np.nan), color=CAM, lw=2.0, label="đoạn ga chạm trần")
    tam = list(dict.fromkeys((round(float(c.tam[1]), 1), round(float(c.tam[0]), 1)) for c in d.cac_doan if isinstance(c, CungTron)))     # một góc rẽ là hai nửa cung cùng tâm
    for i, c in enumerate(tam, 1):
        m.annotate(str(i), c, ha="center", va="center", fontsize=7.5, bbox=dict(boxstyle="circle,pad=0.2", fc="white", ec=K.DEN, lw=0.5))
    m.plot(xy[1, 0], xy[0, 0], "o", color=K.DEN, ms=5)
    m.annotate("xuất phát, cao 120 m", (xy[1, 0], xy[0, 0]), xytext=(7, -2), textcoords="offset points", va="center")
    i = int(round(th / V["dt"]))
    m.plot(a["pe"][i], a["pn"][i], "X", color=K.DO_GH, ms=7, mec="white", mew=0.5, zorder=6, label=f"hỏng ở giây {th:.0f}")
    m.annotate("", (1180, 250), (900, 250), arrowprops=dict(arrowstyle="-|>", color=K.DEN, lw=1.2))
    m.text(1040, 290, f"gió {dk['gio']:g} m/s", ha="center")
    m.set_aspect("equal")
    m.set_xlabel("Hướng Đông (m)")
    m.set_ylabel("Hướng Bắc (m)")
    m.margins(0.09)
    K.khung(m.legend(loc="lower center", bbox_to_anchor=(0.5, 1.07), ncols=2, columnspacing=1.0, handlelength=1.8))
    K.nhan_tren(m, "(a) nhìn từ trên xuống, số là góc rẽ")

    v = fig.add_subplot(gs[4:, 0])
    q = {r["ban"]: r for r in P5 if r["pp"] == pp and all(r[k] == x for k, x in dk.items())}
    for i, (ban, ten) in enumerate(reversed(TEN_BAN.items())):
        r = q[ban]
        v.barh(i, r["eh_max"], 0.7, color=CAM if r["that_bai"] else LUC, edgecolor=K.DEN)
        v.text(r["eh_max"] + 0.7, i, "đạt" if not r["that_bai"] else "hỏng" + ("" if "độ cao" in r["ly_do"] else ": " + ", ".join(r["ly_do"])), va="center", fontsize=7)
    v.axvline(E_H, color=K.DO_GH, ls="--", lw=1.0)
    v.set_yticks(range(len(TEN_BAN)), list(reversed(TEN_BAN.values())))
    v.tick_params(axis="y", length=0)
    v.grid(axis="y", visible=False)
    v.set_xlim(0, 40)
    v.set_xlabel("Lệch độ cao nhiều nhất (m)")
    K.nhan_tren(v, "(e) bay lại đúng chuỗi gió đó")

    A = [fig.add_subplot(gs[0:2, 1])]
    A += [fig.add_subplot(gs[2 * k:2 * k + 2, 1], sharex=A[0]) for k in (1, 2)]
    h = A[0]
    h.plot(ta, a["h_c"], color="#b0b0b0", lw=3.0, label="yêu cầu")
    h.plot(ta, a["h"], color=XANH, label="máy bay, đủ giới hạn")
    h.set_ylabel("Độ cao (m)")
    h.set_ylim(80, 430)
    K.khung(h.legend(loc="upper right"))
    K.nhan_tren(h, "(b) độ cao")
    e = A[1]                                                        # theo sai số vì mỗi chuyến tới cùng một chỗ ở giây khác nhau
    e.axhspan(-E_H, E_H, color=K.NEN_XAM, lw=0)
    e.plot(ta, a["h"] - a["h_c"], color=XANH, label="đủ giới hạn")
    e.plot(tb, b["h"] - b["h_c"], color=LUC, ls=K.NET[1], label="bỏ trần ga")
    e.set_ylabel("Lệch độ cao (m)")
    e.set_ylim(-36, 36)
    e.text(2, -E_H - 2, f"ngoài vùng xám (± {E_H:g} m) là hỏng", va="top", fontsize=7)
    K.khung(e.legend(loc="upper right", ncols=2))
    K.nhan_tren(e, "(c) cao hơn (+) hay thấp hơn (−) yêu cầu")
    g = A[2]
    g.plot(ta, 100 * a["ga"], color=XANH)
    g.plot(tb, 100 * b["ga"], color=LUC, ls=K.NET[1])
    g.axhline(100, color=K.DO_GH, ls="--", lw=1.0)
    g.text(204, 103, "trần ga", color=K.DO_GH, ha="right", va="bottom", fontsize=7)
    g.set_ylabel("Ga (%)")
    g.set_xlabel("Thời gian (s)")
    K.nhan_tren(g, "(d) ga")
    K.dau_phay(e.yaxis)
    for x in A:
        x.axvline(th, color=K.DO_GH, lw=0.8, ls=(0, (1, 1)))
        x.set_xlim(0, max(ta[-1], tb[-1]))
    for x in A[:2]:
        x.tick_params(labelbottom=False)
    K.luu(fig, os.path.join(ROOT, "results", "thiet_ke_mot_chuyen.png"))
    print(dk, "hỏng ở", th, {k: (r["eh_max"], r["that_bai"], r["ly_do"]) for k, r in q.items()})


def hinh_thiet_ke(plt, P5):
    muc = [(1.0, 1.0), (0.8, 1.0), (0.6, 1.0), (0.5, 1.0), (1.0, 2.0), (1.0, 2.5), (1.0, 3.0)]
    gio = (0.0, 4.0, 7.0, 10.0)
    o = [[[r["that_bai"] for r in P5 if r["ban"] == DU and (r["k_R"], r["k_h"], r["gio"]) == (*m, w)] for w in gio] for m in muc]
    assert all(len(x) == 100 for h in o for x in h)
    M = np.array([[sum(x) for x in h] for h in o])
    D, C, B, N, E = (doc(x) for x in ("dai_*", "chinh_*", "do_ben_*", "nghieng_*", "nhe_*"))
    with open(os.path.join(RA, "vet_bay.json"), encoding="utf-8") as f:
        vet = len(json.load(f)["chuyen"])
    goc = lambda R: sum(r["ban"] == DU for r in R)
    nhom = [("P5, 28 mức khó", goc(P5), 0), ("bốn đường dài P1–P4", goc(D), 0), ("chỉnh tham số", len(C), 0), ("máy bay 13,65 kg, bộ lái phụ", goc(B) + goc(E), 0),
            ("bỏ từng giới hạn", sum(len(R) - goc(R) for R in (P5, D, B, E)), 1), ("nới trần góc nghiêng", len(N), 1)]
    tong = sum(n for _, n, _ in nhom) + vet
    fig, (a, b) = plt.subplots(1, 2, figsize=(K.COT2, 2.9), layout="constrained", width_ratios=[1.0, 1.05])
    from matplotlib.colors import LinearSegmentedColormap
    a.imshow(M, cmap=LinearSegmentedColormap.from_list("x", ["#ffffff", "#f6c9a8", CAM]), vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            a.text(j, i, str(M[i, j]), ha="center", va="center")
    a.axhline(3.5, color=K.DEN, lw=1.0)
    a.set_xticks(range(4), [f"{w:g}" for w in gio])
    a.set_yticks(range(7), [f"R {140 * r:.0f} m, leo × {h:g}".replace(".", ",") for r, h in muc])
    a.tick_params(length=0)
    a.grid(False)
    a.set_xlabel("Gió trung bình (m/s)")
    K.nhan_tren(a, "(a) số chuyến hỏng trong 100 chuyến mỗi ô")
    y = np.arange(len(nhom))[::-1]
    for t, mau, ht, nhan in ((0, XANH, "", "chuyến gốc"), (1, CAM, "////", "bay lại để tìm nguyên nhân")):
        k = [i for i, x in enumerate(nhom) if x[2] == t]
        b.barh(y[k], [nhom[i][1] for i in k], 0.66, color=mau, edgecolor=K.DEN, hatch=ht, label=nhan)
    for i, (_, n, _) in enumerate(nhom):
        b.text(n + 120, y[i], f"{n:,}".replace(",", " "), va="center")
    b.set_yticks(y, [x[0] for x in nhom])
    b.tick_params(axis="y", length=0)
    b.grid(axis="y", visible=False)
    b.set_xlim(0, 9800)
    b.set_ylim(-0.6, 5.6)
    b.set_xlabel("Số lượt mô phỏng")
    K.khung(b.legend(loc="upper right"))
    K.nhan_tren(b, f"(b) {tong:,} lượt gồm những gì".replace(",", " "))
    K.luu(fig, os.path.join(ROOT, "results", "thiet_ke_thi_nghiem.png"))
    print(M.tolist(), nhom, "vết bay", vet, "tổng", tong)


if __name__ == "__main__":
    plt = K.ap_dung()
    P5 = doc("P5_*")
    hinh_mot_chuyen(plt, P5)
    hinh_thiet_ke(plt, P5)
