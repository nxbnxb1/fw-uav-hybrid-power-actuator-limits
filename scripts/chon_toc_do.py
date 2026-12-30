"""Căn cứ chọn tốc độ bay 25 m/s (docs/TOC_DO.md): khoảng tốc độ bay được và kết luận có đổi khi đổi tốc độ không.

    python scripts/chon_toc_do.py tinh                            trạng thái cân bằng theo tốc độ, bộ A và B, hai khối lượng
    python scripts/chon_toc_do.py ngan <V> <mil_vua|mil_manh>     4 bài bay ngắn của docs/BANG_CHUNG.md mục 1, bay lại ở tốc độ V
    python scripts/chon_toc_do.py dai <V>                         chuyến 600 s của docs/BANG_CHUNG.md mục 2, bay lại ở tốc độ V
    python scripts/chon_toc_do.py tong_hop                        gộp, viết results/chon_toc_do.md và hình

Bài bay, chuỗi gió (seed), ngưỡng thất bại và bộ giữ độ cao lấy nguyên từ scripts/bang_chung_gioi_han.py, chỉ đổi tốc độ. LQI được
thiết kế lại ở từng tốc độ bằng cùng trọng số.
"""
import glob
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
warnings.simplefilter("ignore")
from scripts import bang_chung_gioi_han as B                        # noqa: E402
from scripts import so_sanh_bo_linh_kien as S                       # noqa: E402
from scripts.so_sanh_bo_linh_kien import ROOT, f                    # noqa: E402
from sim.bo_linh_kien import tao_uav                                # noqa: E402
from sim.tai_lap import dong_md                                     # noqa: E402
from sim.trim import trim                                           # noqa: E402

THU_MUC = os.path.join(ROOT, "results", "chon_toc_do")
BAI = B.BAI[:4]                                                     # các bài vừa sức ở 25 m/s khi không gió
TOC_DO = (22, 23, 25, 27)
LUOI = [float(v) for v in range(20, 33)]
KHUNG = (11.0, 8.0)
SEEDS = list(range(1, 11))
BAN_NGAN = ("đủ giới hạn", "bỏ trần ga", "bỏ giới hạn cánh lái", "bỏ hết")
BAN_DAI = ("đủ giới hạn", "bỏ giới hạn nguồn")
DAI = [("A", 0.40), ("A", 0.33), ("B", 0.80), ("B", 0.50)]


def ghi(ten, R):
    os.makedirs(THU_MUC, exist_ok=True)
    with open(os.path.join(THU_MUC, ten + ".json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1)


def mot(a):
    """Bay một chuyến của scripts/bang_chung_gioi_han.py ở tốc độ a[0]."""
    S.V = B.V = float(a[0])
    return B.bay(a[1:])


def can_bang(m, V):
    """Bay bằng, rẽ 30° và 45° giữ độ cao, leo nhanh nhất ở ga = 1 (thẳng và nghiêng 45°). Công suất: động cơ, và pin nhiên liệu nếu tự gánh hết."""
    P, H = m.P, m.H
    t = trim(P, V)
    p = float(t["aux"]["V_in"] * t["aux"]["i_m"])
    r = dict(V=V, du_trim=t["residual"], p_dong_co=p, p_fc=(p + H["bus"]["p_avionics"]) / H["bus"]["eta_conv"])
    r["wh_km"] = r["p_fc"] / V / 3.6
    for phi in (0, 30, 45):
        q = B.can_bang_re(P, V, phi, leo=0.0)
        r.update({f"de_{phi}": q["de"], f"ga_{phi}": q["ga"], f"alpha_{phi}": q["alpha"], f"du_{phi}": q["du"]})
    for phi in (0, 45):
        q = B.can_bang_re(P, V, phi)
        r.update({f"leo_{phi}": q["leo"], f"du_leo_{phi}": q["du"]})
    return r


def moc(m, ham, lo, hi):
    """Tốc độ mà ham(V) đổi dấu trong [lo; hi], chia đôi. None nếu không đổi dấu."""
    a, b = ham(lo), ham(hi)
    if a * b > 0:
        return None
    for _ in range(40):
        c = 0.5 * (lo + hi)
        v = ham(c)
        lo, hi, a = (c, hi, v) if a * v > 0 else (lo, c, a)
    return 0.5 * (lo + hi)


def tinh():
    R = {}
    for k in KHUNG:
        m = tao_uav("A", k)
        P = m.P
        lech = float(P["delta_max_deg"])
        d = dict(khoi_luong=float(P["mass"]), luoi=[can_bang(m, V) for V in LUOI], canh_lai=lech)
        # Dưới 19 m/s góc tấn khi rẽ 45° vượt 16°; khoảng tìm [19; 32] phủ hết các mốc cần.
        d["moc"] = {f"cánh lái đủ khi nghiêng {phi}°": moc(m, lambda V: abs(B.can_bang_re(P, V, phi, leo=0.0)["de"]) - lech, 16.0 if phi == 0 else 18.0, 32.0)
                    for phi in (0, 30, 45)}
        d["moc"].update({f"leo 3 m/s khi nghiêng {phi}°": moc(m, lambda V: B.can_bang_re(P, V, phi)["leo"] - 3.0, 21.0, 32.0) for phi in (0, 30, 45)})
        d["moc"].update({f"pin nhiên liệu {w} W tự gánh bay bằng": moc(m, lambda V: can_bang(m, V)["p_fc"] - w, 20.0, 31.9) for w in (500, 800)})
        v = np.arange(17.0, 26.01, 0.1)
        w = [(lambda t: (t["aux"]["V_in"] * t["aux"]["i_m"] + 20.0) / 0.95 / x / 3.6)(trim(P, float(x))) for x in v]
        d["moc"]["ít điện nhất trên mỗi km"] = float(v[int(np.argmin(w))])
        R[f"{k:g}"] = d
    ghi("tinh", R)
    print(json.dumps({k: d["moc"] for k, d in R.items()}, ensure_ascii=False, indent=1))


def bay(che_do, tham):
    V = float(tham[0])
    if che_do == "ngan":
        viec = [(V, "A", b, B.NGAN, bai, 90.0, B.EMSP1, None, tham[1], s, dict(V=V, phi=bai[0], leo=bai[1])) for bai in BAI for b in BAN_NGAN for s in SEEDS]
    else:
        viec = [(V, bo, b, B.DAI, None, 600.0, B.EMSDai, soc, g, s, dict(V=V, bo=bo, soc0=soc))
                for bo, soc in DAI for b in BAN_DAI for g, s in [("khong", 0)] + [("mil_vua", s) for s in (1, 2, 3)]]
    with Pool(os.cpu_count()) as p:
        R = p.map(mot, viec, chunksize=1)
    ghi("_".join([che_do, *tham]), R)
    for b in dict.fromkeys(r["ban"] for r in R):
        q = [r for r in R if r["ban"] == b]
        print(b, sum(r["that_bai"] for r in q), "/", len(q))


def doc(mau):
    R = []
    for p in sorted(glob.glob(os.path.join(THU_MUC, mau))):
        with open(p, encoding="utf-8") as fh:
            R += json.load(fh)
    return R


def dem(R, het=None, **loc):
    """Số chuyến thất bại khi đủ giới hạn, tổng; nếu có `het`: số chuyến trong đó đạt khi bay bản `het`."""
    khoa = lambda r: (r["V"], r.get("phi"), r.get("leo"), r.get("bo"), r.get("soc0"), r["gio"], r["seed"])
    q = [r for r in R if all(r.get(k) == v for k, v in loc.items())]
    goc = [r for r in q if r["ban"] == "đủ giới hạn"]
    hong = {khoa(r) for r in goc if r["that_bai"]}
    if het is None:
        return len(hong), len(goc)
    return sum(khoa(r) in hong and not r["that_bai"] for r in q if r["ban"] == het)


def hinh(T, N, D):
    from scripts import kieu_hinh as K
    plt = K.ap_dung()
    fig, ax = plt.subplots(2, 2, figsize=(K.COT2, 4.5), layout="constrained")
    d = T["11"]
    g = lambda k: np.array([r[k] for r in d["luoi"]])
    V = g("V")
    lo, hi = d["moc"]["cánh lái đủ khi nghiêng 45°"], d["moc"]["leo 3 m/s khi nghiêng 0°"]
    for a in ax.flat[:3]:
        a.axvspan(lo, hi, color=K.NEN_XAM, lw=0)
        a.axvline(25.0, color=K.DEN, lw=0.8, ls=(0, (1, 1)))
        a.set_xlim(20, 32)
        a.set_xlabel("Tốc độ bay (m/s)")
    a = ax[0, 0]
    a.plot(V, g("wh_km"), color=K.MAU[0], ls=K.NET[0], marker=K.KY_HIEU[0])
    a.set_ylabel("Điện mỗi km (Wh)")
    K.nhan_tren(a, "(a) điện tiêu thụ khi bay bằng")
    a = ax[0, 1]
    for i, phi in enumerate((0, 30, 45)):
        a.plot(V, np.abs(g(f"de_{phi}")), color=K.MAU[i], ls=K.NET[i], marker=K.KY_HIEU[i], label="bay bằng" if phi == 0 else f"nghiêng {phi}°")
    a.axhline(d["canh_lai"], color=K.DO_GH, ls="--", lw=1.0, label="giới hạn")
    a.set_ylim(0, 48)
    a.set_ylabel("Góc cánh lái độ cao cần (độ)")
    K.khung(a.legend(loc="upper right"))
    K.nhan_tren(a, "(b) cánh lái độ cao")
    a = ax[1, 0]
    for i, phi in enumerate((0, 45)):
        a.plot(V, g(f"leo_{phi}"), color=K.MAU[2 * i], ls=K.NET[2 * i], marker=K.KY_HIEU[2 * i], label="bay thẳng" if phi == 0 else "nghiêng 45°")
    a.axhline(3.0, color=K.DO_GH, ls="--", lw=1.0, label="cần 3 m/s")
    a.set_ylabel("Leo nhanh nhất (m/s)")
    a.set_ylim(-1.5, 5.5)
    K.khung(a.legend(loc="lower left"))
    K.nhan_tren(a, "(c) khả năng leo ở ga tối đa")
    a = ax[1, 1]
    x = np.arange(len(TOC_DO))
    for i, (nhan, R) in enumerate((("chuyến ngắn", N), ("chuyến dài", D))):
        y = [100.0 * np.divide(*dem(R, V=float(v))) for v in TOC_DO]
        a.bar(x + 0.2 * (2 * i - 1), y, 0.38, color=K.MAU[i], edgecolor=K.DEN, hatch=("", "////")[i], label=nhan)
        for xx, v, yy in zip(x, TOC_DO, y):
            a.text(xx + 0.2 * (2 * i - 1), yy + 1, "{}/{}".format(*dem(R, V=float(v))), ha="center", va="bottom", fontsize=6.5)
    a.set_xticks(x, [str(v) for v in TOC_DO])
    a.set_ylim(0, max(100.0 * np.divide(*dem(R, V=float(v))) for R in (N, D) for v in TOC_DO) * 1.45 + 5)
    a.set_xlabel("Tốc độ bay (m/s)")
    a.set_ylabel("Chuyến hỏng (%)")
    K.khung(a.legend(loc="upper left", ncols=2))
    K.nhan_tren(a, "(d) chuyến hỏng khi bay lại ở tốc độ khác")
    for a in ax.flat:
        K.dau_phay(a.yaxis)
    K.luu(fig, os.path.join(ROOT, "results", "chon_toc_do.png"))


def tong_hop():
    with open(os.path.join(THU_MUC, "tinh.json"), encoding="utf-8") as fh:
        T = json.load(fh)
    N, D = doc("ngan_*.json"), doc("dai_*.json")
    s = lambda v, n=1: "—" if v is None else f(v, n)
    md = ["# Căn cứ chọn tốc độ bay (tạo bởi scripts/chon_toc_do.py)", "",
          "Nhận xét ở [docs/TOC_DO.md](../docs/TOC_DO.md). Bộ A, cân bằng ổn định, không gió. Công suất pin nhiên liệu = (động cơ + 20 W) / 0,95.", "",
          "![Căn cứ chọn tốc độ](chon_toc_do.png)", "",
          f"Hình: máy bay {f(T['11']['khoi_luong'], 2)} kg. Vùng xám: đủ cánh lái để nghiêng 45° và đủ lực đẩy để leo thẳng 3 m/s. Vạch chấm: 25 m/s.", ""]
    for k in ("11", "8"):
        d = T[k]
        md += [f"## Khối lượng {f(d['khoi_luong'], 2)} kg", "",
               "| Tốc độ (m/s) | Ga bay bằng (%) | Pin nhiên liệu cần (W) | Wh/km | Cánh lái: bay bằng (°) | Nghiêng 30° (°) | Nghiêng 45° (°) | Góc tấn khi nghiêng 45° (°) | Leo nhanh nhất, thẳng (m/s) | Leo nhanh nhất, nghiêng 45° (m/s) |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        md += [f"| {f(r['V'], 0)} | {f(100 * r['ga_0'], 0)} | {f(r['p_fc'], 0)} | {f(r['wh_km'], 2)} | {f(r['de_0'])} | {f(r['de_30'])} | {f(r['de_45'])} | {f(r['alpha_45'])} | {f(r['leo_0'], 2)} | {f(r['leo_45'], 2)} |"
               for r in d["luoi"]]
        md += ["", f"Giới hạn cánh lái độ cao ±{f(d['canh_lai'])}°. Tốc độ ứng với từng mốc:", "", "| Mốc | Tốc độ (m/s) |", "|---|---|"]
        md += [f"| {t} | {s(v)} |" for t, v in d["moc"].items()] + [""]
    du = max(r[x] for d in T.values() for r in d["luoi"] for x in r if x.startswith("du_"))
    md += [f"Phần dư lớn nhất của các phép giải cân bằng: {du:.0e}.", "",
           "## Bay lại các chuyến bằng chứng ở tốc độ khác", "",
           "Chuyến ngắn: 4 bài (rẽ 30° + leo 3 m/s, rẽ 45° + leo 3 m/s, rẽ 45°, leo 3 m/s), gió vừa và mạnh, 10 chuỗi gió. "
           "Ba cột cuối: trong các chuyến hỏng, số chuyến hết hỏng khi bỏ giới hạn đó.", "",
           "| Tốc độ (m/s) | Hỏng | Rẽ 45° | Leo 3 | Rẽ 30° + leo 3 | Rẽ 45° + leo 3 | Bỏ trần ga | Bỏ giới hạn cánh lái | Bỏ hết | Hỏng khi bỏ hết |", "|---|---|---|---|---|---|---|---|---|---|"]
    ps = lambda c: "{}/{}".format(*c)
    for v in TOC_DO:
        v = float(v)
        o = [ps(dem(N, V=v, phi=p, leo=l)) for p, l in ((45, 0.0), (0, 3.0), (30, 3.0), (45, 3.0))]
        bh = [r for r in N if r["V"] == v and r["ban"] == "bỏ hết"]
        md.append(f"| {f(v, 0)} | **{ps(dem(N, V=v))}** | {' | '.join(o)} | {dem(N, 'bỏ trần ga', V=v)} | {dem(N, 'bỏ giới hạn cánh lái', V=v)} | {dem(N, 'bỏ hết', V=v)} | {sum(r['that_bai'] for r in bh)}/{len(bh)} |")
    md += ["", "Chuyến dài 600 s, leo hạ 180 m ba lần với 3 m/s, không gió và 3 chuỗi gió vừa:", "",
           "| Tốc độ (m/s) | Hỏng | " + " | ".join(f"Bộ {b}, ắc quy đầu {f(100 * q, 0)} %" for b, q in DAI) + " | Hết hỏng khi bỏ giới hạn nguồn |", "|" + "---|" * (len(DAI) + 3)]
    for v in TOC_DO:
        v = float(v)
        md.append(f"| {f(v, 0)} | **{ps(dem(D, V=v))}** | " + " | ".join(ps(dem(D, V=v, bo=b, soc0=q)) for b, q in DAI) + f" | {dem(D, 'bỏ giới hạn nguồn', V=v)} |")
    ld = {}
    for r in N + D:
        if r["ban"] == "đủ giới hạn":
            for t in r["ly_do"]:
                ld.setdefault(r["V"], {}).setdefault(t, 0)
                ld[r["V"]][t] += 1
    md += ["", "Lý do hỏng khi đủ giới hạn: " + "; ".join(f"{f(v, 0)} m/s: " + ", ".join(f"{t} {n}" for t, n in q.items()) for v, q in sorted(ld.items())) + ".", ""]
    md += dong_md(SEEDS, [f"{len(N)} chuyến ngắn, {len(D)} chuyến dài, dt = {f(S.DT, 2)} s"])
    hinh(T, N, D)
    with open(os.path.join(ROOT, "results", "chon_toc_do.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    che_do, tham = sys.argv[1], sys.argv[2:]
    {"tinh": tinh, "tong_hop": tong_hop}.get(che_do, lambda: bay(che_do, tham))()
