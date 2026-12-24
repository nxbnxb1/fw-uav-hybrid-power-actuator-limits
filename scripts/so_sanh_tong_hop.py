"""Đọc results/so_sanh/*.json (scripts/so_sanh_phuong_phap.py) và viết results/so_sanh_phuong_phap.md kèm hai hình.

Mọi con số và câu kết luận tính từ số liệu; không có câu kết luận viết sẵn."""
import glob
import json
import os
import sys
from collections import Counter

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts.so_sanh_phuong_phap import BAN, DT, GIO, HAT_BEN, HAT_CHINH, HAT_DAI, HAT_HAI_CHIEU, HAT_P5, O_CHINH, RA, VA, bay, la_hai_chieu, ma_code   # noqa: E402
from sim.cham_that_bai import E_H, E_NGANG, T_ALPHA                                          # noqa: E402
from sim.duong_bay import T_TRUOC, V_THAP, tao_duong_bay                                     # noqa: E402
from sim.kiem_gioi_han import gop_hong                                                       # noqa: E402
from sim.phuong_phap_so_sanh import CHINH, TEN, THAM_SO                                      # noqa: E402
from sim.tai_lap import dong_md, link_commit                                                 # noqa: E402

PP = list(TEN)
DU, HET, BA = "đủ giới hạn", "bỏ hết", "bỏ ga, tốc độ ga, nguồn"
DON = {"bỏ giới hạn nguồn": "nguồn", "bỏ trần ga": "trần ga", "bỏ tốc độ ga": "tốc độ ga", "bỏ giới hạn cánh lái": "cánh lái"}
VAI, NHIEU, KHAC, CU = "một trong vài giới hạn", "chỉ hết khi bỏ nhiều giới hạn", "bỏ hết thì hỏng kiểu khác", "bỏ hết vẫn hỏng như cũ"
O_RE, O_LEO = [(k, 1.0) for k in (1.0, 0.8, 0.6, 0.5)], [(1.0, h) for h in (2.0, 2.5, 3.0)]     # (k_R, k_h) theo hai hướng khó dần của P5
O_P5 = O_RE + O_LEO
KHOA = ("pp", "duong", "k_R", "k_h", "bo", "khung", "soc", "gio", "roi", "seed", "vong_doc")
SOC_B = (0.8, 0.5, 0.4)                 # ắc quy lúc đầu ở phần nguồn yếu
PHI_MAX, DE_MAX = 45.0, 27.5            # độ: giới hạn lệnh góc nghiêng của mọi phương pháp; giới hạn góc cánh lái


def so(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def gon(x):
    return f"{x:g}".replace(".", ",")


def doc(mau):
    """(mọi chuyến trong các file khớp mau, tập (commit, phiên bản thư viện, phương pháp, mã code)). Dừng nếu file bay bằng tham số khác THAM_SO hiện tại (trừ
    file chỉnh tham số) hoặc có chuyến trùng."""
    R, commit, co = [], set(), set()
    for f in sorted(glob.glob(os.path.join(RA, mau + ".json"))):
        d = json.load(open(f, encoding="utf-8"))
        chinh = os.path.basename(f).startswith("chinh_")
        if not chinh and any(d["tham_so_chung"].get(p) != THAM_SO[p] for p in {r["pp"] for r in d["chuyen"]}):
            raise SystemExit(f"{f}: bay bằng tham số khác THAM_SO hiện tại, phải bay lại")
        for r in d["chuyen"]:
            k = (*[r[x] for x in KHOA], r["ban"], json.dumps(r["tham_so"], sort_keys=True))
            if k in co:
                raise SystemExit(f"{f}: chuyến trùng {k}")
            co.add(k)
        R += d["chuyen"]
        commit |= {(d["commit"], ", ".join(f"{k} {v}" for k, v in d["thu_vien"].items()), p, d["ma_code"]) for p in {r["pp"] for r in d["chuyen"]}}
    return R, commit


def du_chuyen(ten, R, khoa, mong):
    """Dừng nếu các chuyến đủ giới hạn không đúng bằng tập mong đợi: thiếu một file thì bản đồ nhiệt sẽ vẽ số 0 như thể không hỏng chuyến nào."""
    co, mong = {tuple(r[k] for k in khoa) for r in R if r["ban"] == DU}, set(mong)
    if co != mong:
        raise SystemExit(f"{ten}: thiếu {sorted(mong - co)[:6]} ({len(mong - co)} chuyến), thừa {sorted(co - mong)[:6]} ({len(co - mong)} chuyến)")


class Tap:
    """Một nhóm chuyến: goc là các chuyến đủ giới hạn; chuyến hỏng nào cũng có các chuyến đối chứng trên cùng chuỗi gió."""

    def __init__(self, R):
        self.tra = {(*[r[k] for k in KHOA], r["ban"]): r for r in R}
        self.goc = [r for r in R if r["ban"] == DU]

    def chon(self, dk):
        t = Tap([])
        t.tra, t.goc = self.tra, [r for r in self.goc if dk(r)]
        return t

    def loc(self, **dk):
        return self.chon(lambda r: all(r[k] == v for k, v in dk.items()))

    @property
    def hong(self):
        return [r for r in self.goc if r["that_bai"]]

    @property
    def het_duong(self):
        return [r for r in self.goc if r["hoan_thanh"]]

    def dc(self, r, ban):
        k = (*[r[k] for k in KHOA], ban)
        if k not in self.tra:
            raise SystemExit(f"thiếu chuyến đối chứng {k}")
        return self.tra[k]

    def het(self, ban):
        """Số chuyến hỏng hết hỏng khi bỏ giới hạn `ban`."""
        return sum(not self.dc(r, ban)["that_bai"] for r in self.hong)

    def nguyen_nhan(self, r):
        """Xếp một chuyến hỏng theo đối chứng. Trễ servo luôn giữ nguyên nên CU, KHAC chỉ nói về các giới hạn đã bỏ."""
        don = [t for b, t in DON.items() if not self.dc(r, b)["that_bai"]]
        if don:
            return don[0] if len(don) == 1 else VAI
        if not (self.dc(r, BA)["that_bai"] and self.dc(r, HET)["that_bai"]):
            return NHIEU
        return CU if set(r["ly_do"]) & set(self.dc(r, HET)["ly_do"]) else KHAC

    def dieu_kien(self):
        """Số điều kiện (đường, bộ linh kiện, ắc quy đầu, gió, chuỗi gió) khác nhau trong các chuyến hỏng: B1, B3, B2, B4a dùng chung vòng giữ độ cao nên
        cùng hỏng ở một điều kiện không phải là các bằng chứng độc lập."""
        return len({tuple(r[k] for k in KHOA if k != "pp") for r in self.hong})

    def chuoi_gio(self):
        """Số chuỗi gió rối khác nhau trong các chuyến hỏng. Trên một đường bay, cùng seed thì gặp cùng cơn gió giật ở cùng thời điểm; đường khác thì chuỗi dài
        khác nên gió khác."""
        return len({(r["duong"], r["seed"]) for r in self.hong})


_KN = {}


def _kha_nang(khung):
    """Bảng tính tĩnh ở VA, bộ A, không gió: tốc độ leo và tốc độ hạ lớn nhất theo góc nghiêng; góc cánh lái độ cao cần theo (góc nghiêng, tốc độ leo)."""
    if khung not in _KN:
        from scipy.interpolate import RegularGridInterpolator

        from scripts.bang_chung_gioi_han import can_bang_re
        from sim.bo_linh_kien import tao_uav
        from sim.nmpc_98 import luc_day
        P, phi, vz = tao_uav("A", khung).P, np.array([0.0, 15.0, 25.0, 35.0, 45.0, 55.0]), np.array([-4.0, -2.0, 0.0, 2.0, 4.0])
        g = np.linspace(0.0, 0.5, 501)
        ga_ha = float(g[np.argmin(luc_day(P, VA, g)[0])])           # ga cho lực đẩy nhỏ nhất: hạ nhanh nhất
        leo, ha = [can_bang_re(P, VA, a)["leo"] for a in phi], [-can_bang_re(P, VA, a, ga=ga_ha)["leo"] for a in phi]
        de = np.array([[can_bang_re(P, VA, a, v)["de"] for v in vz] for a in phi])
        _KN[khung] = phi, np.array(leo), np.array(ha), RegularGridInterpolator((phi, vz), de)
    return _KN[khung]


def do_kho(duong, gio, khung=11.0):
    """Lớn nhất trên cả đường, để bay ĐÚNG trên đường ở VA trong gió đều về hướng Đông: (góc nghiêng [độ], leo cần / leo được, hạ cần / hạ được, góc cánh lái
    độ cao [độ])."""
    _, _, t, dh, k = duong.mau(np.arange(0.0, duong.L_tong, 5.0))
    vg = t[1] * gio + np.sqrt(VA ** 2 - (t[0] * gio) ** 2)
    phi, vz = np.degrees(np.arctan(vg ** 2 * np.abs(k) / 9.81)), dh * vg
    a, leo, ha, de = _kha_nang(khung)
    return float(np.max(phi)), float(np.max(vz / np.interp(phi, a, leo))), float(np.max(-vz / np.interp(phi, a, ha))), float(np.max(np.abs(de(np.stack([np.minimum(phi, a[-1]), np.clip(vz, -4.0, 4.0)], axis=1)))))


def qua_suc(phi, leo, ha, de):
    """Những gì đường bay đòi quá khả năng tính tĩnh; danh sách rỗng là vừa sức."""
    return [t for t, c in (("nghiêng", phi > PHI_MAX), ("leo", leo > 1.0), ("hạ", ha > 1.0), ("cánh lái", de > DE_MAX)) if c]


def khoang_tin_cay(T, lan=4000):
    """Tỉ lệ thất bại (%) và khoảng 95 %. Lấy mẫu lại cả chuỗi gió (bootstrap) vì các ô dùng chung chuỗi gió. Khi 0 % hoặc 100 % thì bootstrap cho khoảng
    rỗng, nên dùng khoảng nhị thức chính xác với số chuỗi gió làm cỡ mẫu."""
    n, h = _theo_hat(T)
    if h.sum() in (0.0, n.sum()):
        rong = 100.0 * (1.0 - 0.025 ** (1.0 / len(n)))
        return (0.0, 0.0, rong) if h.sum() == 0 else (100.0, 100.0 - rong, 100.0)
    i = np.random.default_rng(0).integers(0, len(n), (lan, len(n)))
    q = 100.0 * h[i].sum(axis=1) / n[i].sum(axis=1)
    return 100.0 * h.sum() / n.sum(), float(np.percentile(q, 2.5)), float(np.percentile(q, 97.5))


def _theo_hat(T):
    hat = sorted({r["seed"] for r in T.goc})
    return (np.array([sum(r["seed"] == s for r in T.goc) for s in hat], float), np.array([sum(r["seed"] == s and r["that_bai"] for r in T.goc) for s in hat], float))


def hieu_ghep_cap(A, B, lan=4000):
    """Hiệu tỉ lệ thất bại A − B (điểm %) và khoảng 95 %, ghép cặp theo chuỗi gió."""
    (na, ha), (nb, hb) = _theo_hat(A), _theo_hat(B)
    d, rong = 100.0 * (ha.sum() / na.sum() - hb.sum() / nb.sum()), 100.0 * (1.0 - 0.025 ** (1.0 / len(na)))
    if np.ptp(ha / na - hb / nb) == 0.0:                            # mọi chuỗi gió cho cùng một hiệu: bootstrap cho khoảng rỗng, dùng chặn như khoang_tin_cay
        return d, max(d - rong, -100.0), min(d + rong, 100.0)
    i = np.random.default_rng(0).integers(0, len(na), (lan, len(na)))
    q = 100.0 * (ha[i].sum(axis=1) / na[i].sum(axis=1) - hb[i].sum(axis=1) / nb[i].sum(axis=1))
    return d, float(np.percentile(q, 2.5)), float(np.percentile(q, 97.5))


def bang_nguyen_nhan(nhom):
    """Bảng: mỗi hàng một nhóm (tên, Tap); số chuyến hết hỏng khi bỏ từng giới hạn; phần bỏ hết vẫn hỏng chia theo lý do."""
    cot = list(BAN)[1:]
    md = ["| | Thất bại | " + " | ".join(c[0].upper() + c[1:] for c in cot) + " | Bỏ hết vẫn hỏng: như cũ / kiểu khác |", "|---|---|" + "---|" * (len(cot) + 1)]
    for ten, t in nhom:
        h = t.hong
        con = [(r, t.dc(r, HET)) for r in h if t.dc(r, HET)["that_bai"]]
        cu = sum(bool(set(a["ly_do"]) & set(b["ly_do"])) for a, b in con)
        md.append(f"| {ten} | **{len(h)}/{len(t.goc)}** | " + " | ".join([str(t.het(b)) for b in cot] + [f"{cu} / {len(con) - cu}"] if h else ["—"] * (len(cot) + 1)) + " |")
    return md


def _duong(r):
    return tao_duong_bay(r["duong"], Va=VA, **({"k_R": r["k_R"], "k_h": r["k_h"]} if r["duong"] == "P5" else {}))


def bang_ly_do(nhom):
    """Bảng: mỗi hàng một nhóm; lý do thất bại, chuyến chưa bay hết đường, vị trí hỏng, giới hạn nào bị chạm trước lúc hỏng, tốc độ thấp nhất."""
    ld, gh = ["độ cao", "lệch ngang", "góc tấn", "mất kiểm soát", "bộ giải"], ["cánh lái độ cao", "trần ga", "nguồn cắt ga"]
    md = ["| | Thất bại | " + " | ".join(x[0].upper() + x[1:] for x in ld) + " | Chưa bay hết đường | Vị trí hỏng (% đường) | Chạm " + " / ".join(gh)
          + f" trong {gon(T_TRUOC)} s trước lúc hỏng (s) | Tốc độ thấp nhất (m/s) | Thời gian dưới {gon(V_THAP)} m/s (s) |", "|---|---|" + "---|" * (len(ld) + 5)]
    for ten, t in nhom:
        c = Counter(x for r in t.hong for x in r["ly_do"])
        la = set(c) - set(ld)
        if la:
            raise SystemExit(f"lý do thất bại chưa có cột: {la}")
        vt = [100.0 * r["s_hong"] / _duong(r).L_tong for r in t.hong if r["s_hong"] is not None]
        tr = [so(np.median([r["t_cham_truoc_hong"][g] for r in t.hong])) for g in gh] if t.hong else ["—"]
        md.append(f"| {ten} | **{dem(t)}** | " + " | ".join(str(c[x]) for x in ld) + f" | {len(t.goc) - len(t.het_duong)} | {so(np.median(vt), 0) if vt else '—'} | {' / '.join(tr)} | "
                  f"{so(_tv(t.goc, 'va_min'))} | {so(_tv(t.goc, 't_va_thap'))} |")
    return md + ["", "Các số đo trong bảng là trung vị; hai cột cuối tính trên mọi chuyến, các cột vị trí hỏng và chạm giới hạn tính trên chuyến thất bại."]


# ------------------------------------------------------------------------------------------------------------------ hình
MUC, NHAT, LUOI = "#191919", "#666666", "#e6e6e6"
THANG = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
MAU_NN = {"trần ga": "#257de0", "nguồn": "#f47230", "cánh lái": "#00b894", "tốc độ ga": "#f2a600", VAI: "#ee7fac", NHIEU: "#008a17", KHAC: "#d9d9d9", CU: "#a3a3a3"}


def _nen():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9.5, "text.color": MUC, "axes.labelcolor": MUC, "xtick.color": NHAT, "ytick.color": MUC, "axes.edgecolor": LUOI})
    return plt


def hinh_do_kho(T, qua, path):
    """Bản đồ nhiệt: số chuyến thất bại theo phương pháp (hàng) và mức khó của P5 (cột). qua: các ô (k_R, k_h, gió) quá sức máy bay."""
    plt = _nen()
    from matplotlib.colors import LinearSegmentedColormap
    cm = LinearSegmentedColormap.from_list("xanh", THANG)
    fig, axs = plt.subplots(1, 2, figsize=(2.65 * len(O_P5), 3.5), width_ratios=[len(O_RE), len(O_LEO)], sharey=True)
    for ax, o, ten in ((axs[0], O_RE, "Rẽ gắt dần"), (axs[1], O_LEO, "Leo dốc dần")):
        cot = [(k, h, w) for k, h in o for w in GIO]
        Z = np.array([[len(T.loc(pp=p, k_R=k, k_h=h, gio=w).hong) for k, h, w in cot] for p in PP], float)
        N = max(len(T.loc(pp=PP[0], k_R=cot[0][0], k_h=cot[0][1], gio=cot[0][2]).goc), 1)
        ax.imshow(Z, cmap=cm, vmin=0, vmax=N, aspect="auto")
        for i in range(len(PP)):
            for j in range(len(cot)):
                ax.text(j, i, f"{Z[i, j]:.0f}", ha="center", va="center", color="#ffffff" if Z[i, j] > 0.5 * N else MUC, fontsize=10)
        ax.set_xticks(range(len(cot)), [f"{w:g}" + ("\nquá sức" if (k, h, w) in qua else "") for k, h, w in cot], fontsize=8.5)
        ax.set_yticks(range(len(PP)), [f"{p}  {TEN[p].split(' [')[0]}" for p in PP])
        for i in range(len(PP) + 1):
            ax.axhline(i - 0.5, color="white", lw=2)
        for j in range(len(cot) + 1):
            ax.axvline(j - 0.5, color="white", lw=7 if j % len(GIO) == 0 else 2)
        for g, (k, h) in enumerate(o):
            ax.text(g * len(GIO) + 1.5, -0.72, f"bán kính {gon(140 * k)} m" if h == 1 else f"leo dốc gấp {gon(h)} lần", ha="center", fontsize=9.5, color=MUC)
        ax.set_xlabel("Gió trung bình (m/s)")
        ax.set_title(ten, fontsize=11, pad=22, loc="left")
        ax.tick_params(length=0)
        for x in ax.spines.values():
            x.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)


def hinh_nguyen_nhan(nhom, path):
    """Thanh ngang chồng: số chuyến thất bại của từng nhóm, chia theo giới hạn nào bỏ đi thì hết."""
    plt = _nen()
    nhom = [(t, x) for t, x in nhom if x.hong]
    fig, ax = plt.subplots(figsize=(10.5, 0.62 * len(nhom) + 1.9))
    dem_ = [Counter(T.nguyen_nhan(r) for r in T.hong) for _, T in nhom]
    for i, ((ten, T), c) in enumerate(zip(nhom, dem_)):
        trai = 0
        for n, mau in MAU_NN.items():
            if c[n]:
                ax.barh(i, c[n], left=trai, height=0.52, color=mau, edgecolor="white", linewidth=2)
                if c[n] >= 0.035 * max(len(x.hong) for _, x in nhom):
                    ax.text(trai + c[n] / 2, i, str(c[n]), ha="center", va="center", fontsize=9, color="white" if n in ("trần ga", NHIEU) else MUC)
                trai += c[n]
        ax.text(trai, i, f"  {len(T.hong)}/{len(T.goc)}", va="center", fontsize=9, color=NHAT)
    ax.set_yticks(range(len(nhom)), [t for t, _ in nhom])
    ax.invert_yaxis()
    ax.set_xlabel("Số chuyến thất bại")
    ax.xaxis.grid(True, color=LUOI, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    co = [n for n in MAU_NN if any(c[n] for c in dem_)]
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=MAU_NN[n]) for n in co], [f"hết khi chỉ bỏ {n}" if n in DON.values() else n for n in co], ncol=3, frameon=False,
              loc="lower left", bbox_to_anchor=(0.0, 1.0), fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)


def hinh_vi_du(T, path, ma):
    """Một chuyến hỏng do trần ga và đúng chuyến đó khi chỉ bỏ trần ga. Chọn theo quy tắc cố định, không chọn tay: chuyến đầu tiên theo thứ tự phương pháp,
    độ khó, gió, chuỗi gió. Bay lại cả hai để lấy số liệu theo thời gian; nếu code bay đã khác bản đã bay số liệu (ma[phương pháp]) thì giữ hình cũ. Trả về câu mô tả, hoặc
    None nếu không có chuyến nào như vậy."""
    q = sorted((r for r in T.hong if T.nguyen_nhan(r) == "trần ga"), key=lambda r: (PP.index(r["pp"]), -r["k_R"], r["k_h"], r["gio"], r["seed"]))
    if not q:
        return None
    a, b = q[0], T.dc(q[0], "bỏ trần ga")
    mo_ta = (f"{a['pp']}, bán kính {gon(140 * a['k_R'])} m, leo × {gon(a['k_h'])}, gió {gon(a['gio'])} m/s, chuỗi gió {a['seed']}. Đủ giới hạn thì lệch độ cao tới {so(a['eh_max'])} m; chỉ bỏ trần "
             f"ga thì còn {so(b['eh_max'])} m. Đây là chuyến đầu tiên theo thứ tự phương pháp, độ khó, gió, chuỗi gió trong các chuyến hỏng do trần ga ở ô vừa sức.")
    if ma[a["pp"]] != ma_code(a["pp"]):
        print("code bay đã khác bản đã bay số liệu: giữ hình ví dụ cũ")
        return mo_ta if os.path.exists(path) else None
    plt = _nen()
    v = {k: a[k] for k in (*KHOA, "ban", "tham_so")}
    L = [bay(dict(v, ban=x["ban"]), giu_log=True) for x in (a, b)]
    if [x["that_bai"] for x in L] != [True, False]:
        raise SystemExit(f"bay lại không ra kết quả đã lưu: {v}")
    duong = _duong(a)
    xy, _, _, _, _ = duong.mau(np.arange(0.0, duong.L_tong, 5.0))
    fig = plt.figure(figsize=(12.0, 5.2))
    g = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.55], height_ratios=[1.5, 1.0])
    ban_do, cao, ga = fig.add_subplot(g[:, 0]), fig.add_subplot(g[0, 1]), fig.add_subplot(g[1, 1])
    mau, ten = ("#257de0", "#f47230"), ("đủ giới hạn", "chỉ bỏ trần ga")
    ban_do.plot(xy[1], xy[0], color="#8c8c8c", lw=1.4, ls=(0, (4, 3)))
    for x, m in zip(L, mau):
        ban_do.plot(x["log"]["pe"], x["log"]["pn"], color=m, lw=1.8)
    i = int(round(L[0]["t_hong"] / DT))
    ban_do.plot(L[0]["log"]["pe"][i], L[0]["log"]["pn"][i], "o", ms=9, color=mau[0], mec="white", mew=2)
    ban_do.annotate("lệch quá 20 m\ntừ đây" if L[0]["ly_do"][0] == "độ cao" else "hỏng từ đây", (L[0]["log"]["pe"][i], L[0]["log"]["pn"][i]), xytext=(12, 8), textcoords="offset points", fontsize=9)
    ban_do.set_aspect("equal")
    ban_do.set_xlabel("Đông (m)")
    ban_do.set_ylabel("Bắc (m)")
    ban_do.set_title("Nhìn từ trên xuống", fontsize=10.5, loc="left")
    t = [x["log"]["t"] for x in L]
    cao.fill_between(t[0], L[0]["log"]["h_c"] - E_H, L[0]["log"]["h_c"] + E_H, color="#ececec", lw=0)
    cao.plot(t[0], L[0]["log"]["h_c"], color="#8c8c8c", lw=1.4, ls=(0, (4, 3)), label="độ cao yêu cầu (nền xám: ±20 m)")
    for x, tx, m, n in zip(L, t, mau, ten):
        cao.plot(tx, x["log"]["h"], color=m, lw=2.0, label=n)
        ga.plot(tx, x["log"]["ga"], color=m, lw=1.6)
    cao.set_ylabel("Độ cao (m)")
    cao.legend(frameon=False, fontsize=9, loc="upper right")
    ga.axhline(1.0, color="#8c8c8c", lw=1.0)
    ga.text(t[0][-1], 1.02, "trần ga", ha="right", va="bottom", fontsize=9, color=NHAT)
    ga.set_ylabel("Ga")
    ga.set_xlabel("Thời gian (s)")
    ga.set_ylim(0.0, max(1.25, 1.05 * float(np.max(L[1]["log"]["ga"]))))
    for ax in (ban_do, cao, ga):
        ax.grid(True, color=LUOI, lw=0.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=0)
    cao.sharex(ga)
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return mo_ta


# ------------------------------------------------------------------------------------------------------------------ báo cáo
def dem(T):
    return f"{len(T.hong)}/{len(T.goc)}"


def _tv(R, khoa):
    """Trung vị của một chỉ tiêu trên các chuyến R; không có chuyến nào thì NaN."""
    return float(np.median([r[khoa] for r in R])) if R else float("nan")


def phan_chinh(md):
    R, c = doc("chinh_*")
    md += ["## 2. Chỉnh tham số", "",
           f"Mỗi phương pháp được thử ít nhất 5 giá trị của một tham số chính (có tính cả giá trị của bài gốc) trên cùng {len(HAT_CHINH) * len(O_CHINH)} chuyến ở {len(O_CHINH)} ô khó của P5 ("
           + "; ".join(f"R {gon(140 * k)} m, leo × {gon(h)}, gió {gon(w)} m/s" for k, h, w in O_CHINH)
           + f"), chuỗi gió {HAT_CHINH[0]}–{HAT_CHINH[-1]} không dùng lại ở phần sau. Quy tắc chọn: ít chuyến thất bại nhất, vì đó là chỉ tiêu chính của phép so; bằng nhau thì lệch ngang RMS "
           "(trung vị) nhỏ nhất. Giá trị được chọn rơi vào mép dải thử thì nới dải rồi thử thêm, nên có phương pháp được thử nhiều giá trị hơn.", "",
           "| Phương pháp | Tham số | Giá trị thử: số chuyến hỏng, lệch ngang RMS | Chọn |", "|---|---|---|---|"]
    chon, phu = {}, []
    for p in PP:
        ten, gt = CHINH[p]
        o = []
        for g in gt:
            q = [r for r in R if r["pp"] == p and r["ban"] == DU and r["tham_so"].get(ten) == g]
            if len(q) != len(HAT_CHINH) * len(O_CHINH):
                raise SystemExit(f"{p} {ten} = {g}: có {len(q)} chuyến chỉnh, cần {len(HAT_CHINH) * len(O_CHINH)}")
            o.append((sum(r["that_bai"] for r in q), _tv(q, "lech_rms"), g, len(q)))
        chon[p] = min(o)[2]
        q = [r for r in R if r["pp"] == p and r["tham_so"].get(ten) == chon[p]]
        p95 = {g: _tv([r for r in R if r["pp"] == p and r["tham_so"].get(ten) == g], "lech_p95") for h, _, g, _ in o if h <= min(o)[0] + 1}
        g95 = min(p95, key=p95.get)
        kc = {}
        for r in R:
            if r["pp"] == p:
                kc.setdefault((r["k_R"], r["k_h"], r["gio"], r["seed"]), set()).add(r["that_bai"])
        phu.append(f"| {p} | " + " | ".join(f"{sum(r['that_bai'] for r in q if (r['k_R'], r['k_h'], r['gio']) == c)}/{len(HAT_CHINH)}" for c in O_CHINH)
                   + f" | {sum(len(x) == 2 for x in kc.values())}/{len(kc)} | {so(p95[chon[p]])} | {so(p95[g95])} ({ten} = {gon(g95)}) |")
        md.append(f"| {p} | {ten} | " + "; ".join(f"{gon(g)}: {h}/{n}, {so(l)} m" for h, l, g, n in o) + f" | **{gon(chon[p])}** |")
    lech = [p for p in PP if THAM_SO[p].get(CHINH[p][0]) != chon[p]]
    if lech:
        raise SystemExit(f"THAM_SO khác giá trị được chọn: { {p: (THAM_SO[p], chon[p]) for p in lech} }")
    bien = [p for p in PP if chon[p] in (CHINH[p][1][0], CHINH[p][1][-1])]
    md += ["", "Giá trị được chọn nằm ở mép dải thử: " + (", ".join(bien) if bien else "không có") + ".", "",
           "Số chuyến hỏng ở từng ô với giá trị được chọn, và lệch ngang ở phân vị 95 % (trung vị trên mọi chuyến chỉnh). Cột 'đổi kết cục' đếm số chuyến lúc đạt lúc hỏng tùy giá trị thử: con số này nhỏ thì tham số được chọn dựa trên rất ít chuyến. "
           "Quy tắc ưu tiên ít chuyến hỏng, nên lệch ngang ở các mục sau là của tham số được chọn như vậy, **không phải độ bám sát nhất mà phương pháp làm được**: cột cuối là giá trị nhỏ nhất nếu chấp nhận hỏng thêm "
           "nhiều nhất một chuyến.", "",
           "| Phương pháp | " + " | ".join(f"R {gon(140 * k)} m, leo × {gon(h)}, gió {gon(w)}" for k, h, w in O_CHINH) + " | Đổi kết cục | Lệch ngang p95 (m) | p95 nhỏ nhất (m) |", "|---|" + "---|" * (len(O_CHINH) + 3)] + phu + [""]
    return c


def phan_dai(md, T, bo, soc, tieu_de, mo):
    t = T.loc(bo=bo, soc=soc)
    if not t.goc:
        return
    md += [tieu_de, "", mo, "", "| Đường bay | " + " | ".join(PP) + " |", "|---|" + "---|" * len(PP)]
    for ma in ("P1", "P2", "P3", "P4"):
        o = []
        for p in PP:
            q = t.loc(duong=ma, pp=p)
            o.append(f"**{dem(q)}**; {so(_tv(q.goc, 'lech_p95'))}; {so(max(r['lech_max'] for r in q.goc))}; {so(max(r['eh_max'] for r in q.goc))}; {so(min(r['va_min'] for r in q.goc))}" if q.goc else "—")
        md.append(f"| {ma} | " + " | ".join(o) + " |")
    chua = [r for r in t.goc if not r["hoan_thanh"]]
    md += ["", "Mỗi ô: số chuyến thất bại / số chuyến; lệch ngang ở phân vị 95 % (trung vị các chuyến, m); lệch ngang lớn nhất (m); lệch độ cao lớn nhất (m); tốc độ không khí thấp nhất (m/s). "
           + "Lệch ngang phụ thuộc cách chọn tham số ở mục 2. " + ("Mọi chuyến bay hết đường." if not chua else f"{len(chua)} chuyến không bay hết đường: " + "; ".join(
               f"{r['duong']} {r['pp']} gió {gon(r['gio'])} chuỗi {r['seed']} ({', '.join(r['ly_do']) or 'hết giờ'}, {so(r['hoan_thanh_pct'], 0)} %)" for r in chua[:12])
              + (f"; và {len(chua) - 12} chuyến khác" if len(chua) > 12 else "") + "."), ""]
    if t.hong:
        nhom = [(f"{ma} {p}", t.loc(duong=ma, pp=p)) for ma in ("P1", "P2", "P3", "P4") for p in PP if t.loc(duong=ma, pp=p).hong]
        md += bang_nguyen_nhan(nhom) + [""] + bang_ly_do(nhom) + [""]


def phan_cung_hong(md, P):
    """Năm phương pháp có hỏng trên cùng một điều kiện (mức khó, chuỗi gió) không: cùng hỏng thì đổi thuật toán bám không giúp được."""
    md += ["### Năm phương pháp có hỏng ở cùng một chuyến không", "",
           "Đếm các điều kiện bay (mức khó, chuỗi gió) theo số phương pháp hỏng ở đó. Bốn phương pháp đầu dùng chung vòng giữ độ cao, còn B4b thì không, nên cột đáng xem nhất là B4b có hỏng cùng cả bốn "
           "phương pháp kia không.", "",
           "| Hướng khó dần | " + " | ".join(f"{n} phương pháp hỏng" for n in range(len(PP) + 1)) + " | Cả B1, B3, B2, B4a hỏng | trong đó B4b cũng hỏng | Chỉ B4b hỏng |", "|---|" + "---|" * (len(PP) + 4)]
    lech = []
    for ten, o in (("Rẽ gắt dần, leo × 1", O_RE), ("Leo dốc dần, R = 140 m", O_LEO)):
        dk = {}
        for r in P.goc:
            if (r["k_R"], r["k_h"]) in o:
                dk.setdefault((r["k_R"], r["k_h"], r["gio"], r["seed"]), {})[r["pp"]] = r
        hong = [{p for p, r in q.items() if r["that_bai"]} for q in dk.values()]
        bon = [h for h in hong if set(PP) - {"B4b"} <= h]
        n = Counter(len(h) for h in hong)
        md.append(f"| {ten} | " + " | ".join(str(n[i]) for i in range(len(PP) + 1)) + f" | {len(bon)} | {sum('B4b' in h for h in bon)} | {sum(h == {'B4b'} for h in hong)} |")
        t = {k: [r["t_hong"] for r in q.values()] for (k, q), h in zip(dk.items(), hong) if len(h) == len(PP)}
        if t:
            lech.append(f"{ten[0].lower() + ten[1:]}: {so(float(np.median([max(x) - min(x) for x in t.values()])))} s trên {len(t)} điều kiện, từ {len({k[3] for k in t})} chuỗi gió")
    md += ["", "Ở các điều kiện mà cả năm cùng hỏng, thời điểm hỏng của chúng chênh nhau (trung vị của hiệu giữa muộn nhất và sớm nhất): " + ("; ".join(lech) or "không có điều kiện nào")
           + ". Các điều kiện dùng chung chuỗi gió gặp cùng cơn gió giật nên không phải các lần thử độc lập.", ""]


def phan_hai_chieu(md, P):
    """Bỏ giới hạn có làm chuyến đạt thành hỏng không: đếm trên các chuỗi gió bay đối chứng cả hai chiều."""
    t = P.chon(la_hai_chieu)
    cot = list(BAN)[1:]
    md += ["### Bỏ giới hạn có làm chuyến đạt thành hỏng không", "",
           f"Ở gió từ 7 m/s, chuỗi gió {HAT_HAI_CHIEU[0]}–{HAT_HAI_CHIEU[-1]} bay đối chứng cả chuyến đạt. Mỗi ô: số chuyến hỏng thành đạt / số chuyến hỏng; số chuyến đạt thành hỏng / số chuyến đạt. Chuyến đạt mà "
           "bỏ giới hạn lại thành hỏng có thể do đường bay đổi đôi chút, cũng có thể do chính giới hạn đó đang giữ máy bay trong bao bay.", "", "| | " + " | ".join(c[0].upper() + c[1:] for c in cot) + " |", "|---|" + "---|" * len(cot)]
    for p in PP:
        q = t.loc(pp=p)
        dat = [r for r in q.goc if not r["that_bai"]]
        md.append(f"| {p} | " + " | ".join(f"{q.het(b)}/{len(q.hong)}; {sum(q.dc(r, b)['that_bai'] for r in dat)}/{len(dat)}" for b in cot) + " |")
    ld = {b: Counter(x for r in t.goc if not r["that_bai"] for x in t.dc(r, b)["ly_do"]) for b in cot}
    md += ["", "Lý do hỏng của các chuyến đạt thành hỏng: " + ("; ".join(f"{b}: " + ", ".join(f"{x} {n}" for x, n in c.most_common()) for b, c in ld.items() if c) or "không có") + ".", ""]


def tong_hop():
    dai, c1 = doc("dai_*")
    p5, c2 = doc("P5_*")
    ben, c3 = doc("do_ben_*")
    D, P, B = Tap(dai), Tap(p5), Tap(ben)
    du_chuyen("P5", p5, ("pp", "k_R", "k_h", "gio", "seed"), [(p, k, h, w, s) for p in PP for k, h in O_P5 for w in GIO for s in HAT_P5])
    du_chuyen("P1–P4", dai, ("pp", "duong", "bo", "soc", "gio", "seed"),
              [(p, d, "A", 0.8, w, s) for p in PP for d in ("P1", "P2", "P3", "P4") for w in GIO for s in HAT_DAI]
              + [(p, d, "B", q, 4.0, s) for p in PP for d in ("P1", "P2", "P3", "P4") for q in SOC_B for s in HAT_DAI])
    du_chuyen("độ bền", ben, ("pp", "khung", "vong_doc", "k_R", "k_h", "gio", "seed"),
              [(p, kh, vd, k, h, w, s) for p in PP for kh, vd in ((8.0, "LQI"), (11.0, "BM_re")) if (p, vd) != ("B4b", "BM_re") for k, h, w in O_CHINH for s in HAT_BEN])
    md = ["# So sánh năm phương pháp bám đường trên P1–P5", "",
          "Tạo bởi [scripts/so_sanh_tong_hop.py](../scripts/so_sanh_tong_hop.py) từ số liệu ở [so_sanh/](so_sanh/); bay bằng "
          "[scripts/so_sanh_phuong_phap.py](../scripts/so_sanh_phuong_phap.py) trên GitHub Actions. Nhận xét của nhóm: [docs/SO_SANH.md](../docs/SO_SANH.md). Đường bay và phương pháp: "
          "[docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 2, 3.", "",
          "## 1. Cách làm", "",
          "- **Phương pháp:** " + "; ".join(f"{k}: {v}" for k, v in TEN.items()) + ". B1, B3, B2, B4a dùng chung vòng góc nghiêng và vòng LQI giữ độ cao, tốc độ; B4b ra thẳng cánh lái và ga. "
          "Chỗ cài khác bài ghi ở đầu mỗi lớp trong `sim/`.",
          f"- **Máy bay:** bộ A 16,65 kg, bay {gon(VA)} m/s; bộ B (pin nhiên liệu 500 W) cho phần nguồn yếu. Cùng một bộ chia nguồn cho mọi chuyến.",
          "- **Gió:** gió trung bình về hướng Đông 0, 4, 7, 10 m/s, cộng gió rối `mil_nhe` ở P1–P4 và `mil_vua` ở P5. Cùng chuỗi gió cho cả năm phương pháp. Không phương pháp nào biết gió tương lai.",
          f"- **Thất bại** ([sim/cham_that_bai.py](../sim/cham_that_bai.py)): lệch độ cao quá {gon(E_H)} m, lệch ngang quá {gon(E_NGANG)} m, góc tấn ngoài bao bay quá {gon(T_ALPHA)} s trong 90 s, "
          "mất kiểm soát, hoặc bộ giải của B4b dừng. Ngưỡng do nhóm đặt trước. Tụt tốc độ không tính là thất bại nhưng có ghi, vì vòng LQI có thể đổi tốc độ lấy độ cao.",
          "- **Đối chứng:** mỗi chuyến thất bại bay lại trên đúng chuỗi gió đó sáu lần, mỗi lần bỏ một nhóm giới hạn linh kiện; trễ servo 0,046 s và ắc quy lúc đầu giữ nguyên.", ""]
    c4 = phan_chinh(md)
    nguon = c1 | c2 | c3 | c4
    ma = {p: sorted({m for _, _, q, m in nguon if q == p}) for p in PP}
    if any(len(m) != 1 for m in ma.values()) or len({m[0].split("-")[0] for m in ma.values()}) != 1:
        raise SystemExit(f"số liệu bay bằng nhiều bản code khác nhau {ma}, phải bay lại cho cùng một bản")
    ma = {p: m[0] for p, m in ma.items()}
    phan_dai(md, D, "A", 0.8, "## 3. Bốn đường bay thực tế, bộ A", "Bay trọn P1–P4, ắc quy đầu 80 %. Mỗi ô gồm 4 mức gió × 3 chuỗi gió.")

    md += ["## 4. Đường rẽ gắt P5, khó dần", "",
           f"Khó dần theo hai hướng: bán kính cung nhỏ dần ({', '.join(gon(140 * k) for k, _ in O_RE)} m) và độ cao phải leo tăng dần (× 1; {'; '.join(gon(h) for _, h in O_LEO)}), mỗi hướng ở bốn mức gió, {len(HAT_P5)} chuỗi gió mỗi ô. Một ô là **quá sức** khi bay đúng "
           f"trên đường ở {gon(VA)} m/s đã đòi nghiêng quá {gon(PHI_MAX)}° (giới hạn lệnh của mọi phương pháp), leo nhanh hơn khả năng ở ga tối đa, hạ nhanh hơn khả năng ở lực đẩy nhỏ nhất, hoặc cánh lái độ cao quá {gon(DE_MAX)}°. Mức này tính "
           "tĩnh trong gió đều, chưa kể gió rối, nên ô vừa sức mà các số gần giới hạn thì không còn dư bao nhiêu.", "",
           "| Bán kính (m) | Leo | Gió (m/s) | Nghiêng cần (°) | Leo cần / leo được | Hạ cần / hạ được | Cánh lái cần (°) | Quá sức vì | " + " | ".join(PP) + " |", "|---|---|---|---|---|---|---|---|" + "---|" * len(PP)]
    vua, qua = set(), set()
    for k, h in O_P5:
        for w in GIO:
            ph, le, ha, de = do_kho(tao_duong_bay("P5", Va=VA, k_R=k, k_h=h), w)
            q = qua_suc(ph, le, ha, de)
            (qua if q else vua).add((k, h, w))
            md.append(f"| {gon(140 * k)} | × {gon(h)} | {gon(w)} | {so(ph)} | {so(le, 2)} | {so(ha, 2)} | {so(de)} | {', '.join(q) or '—'} | " + " | ".join(dem(P.loc(pp=p, k_R=k, k_h=h, gio=w)) for p in PP) + " |")
    o = lambda c, p=None: P.chon(lambda r: (r["k_R"], r["k_h"], r["gio"]) in c and (p is None or r["pp"] == p))
    md += ["", "![Số chuyến thất bại trên 20 theo mức khó](so_sanh_do_kho.png)", "",
           f"**Tỉ lệ thất bại gộp** (khoảng 95 % theo {len(HAT_P5)} chuỗi gió) và hiệu so với B1 (điểm %, ghép cặp theo chuỗi gió):", "", "| | " + " | ".join(PP) + " |", "|---|" + "---|" * len(PP)]
    moi_o = qua - set(O_CHINH)
    for ten, c in ((f"{len(vua)} ô vừa sức", vua), (f"{len(qua)} ô quá sức", qua), (f"trong đó {len(moi_o)} ô không dùng để chỉnh tham số", moi_o)):
        md.append(f"| {ten} | " + " | ".join("{} % [{}; {}]".format(*map(so, khoang_tin_cay(o(c, p)))) for p in PP) + " |")
        md.append(f"| {ten}, hiệu so với B1 | " + " | ".join("—" if p == "B1" else "{} [{}; {}]".format(*map(so, hieu_ghep_cap(o(c, p), o(c, "B1")))) for p in PP) + " |")
    het = [{(r["k_R"], r["k_h"], r["gio"], r["seed"]) for r in o(vua, p).het_duong} for p in PP]
    chung = set.intersection(*het)
    md += ["", "Khi tỉ lệ là 0 % hoặc 100 %, hay hai phương pháp cho cùng hiệu ở mọi chuỗi gió, khoảng ghi trong bảng là chặn thận trọng theo số chuỗi gió; không so bề rộng của nó với các khoảng khác."]
    md += ["", f"Lệch ngang ở phân vị 95 %, trung vị trên {len(chung)} điều kiện (ô vừa sức, chuỗi gió) mà cả năm phương pháp cùng bay hết đường (m): "
           + "; ".join(f"{p} {so(_tv([r for r in o(vua, p).goc if (r['k_R'], r['k_h'], r['gio'], r['seed']) in chung], 'lech_p95'))}" for p in PP) + ". Thứ hạng này phụ thuộc cách chọn tham số ở mục 2.", ""]
    nhom = [(f"{p}, ô vừa sức", o(vua, p)) for p in PP] + [(f"{p}, ô quá sức", o(qua, p)) for p in PP]
    md += ["### Thất bại kiểu gì", ""] + bang_ly_do(nhom) + ["", "### Giới hạn nào gây thất bại", "", "Số chuyến hết hỏng khi bỏ từng nhóm giới hạn trên đúng chuỗi gió đó.", ""] + bang_nguyen_nhan(nhom) + [""]
    vd = hinh_vi_du(o(vua), os.path.join(ROOT, "results", "so_sanh_vi_du.png"), ma)
    if vd:
        md += ["### Một chuyến ví dụ", "", "![Một chuyến hỏng do trần ga và đúng chuyến đó khi bỏ trần ga](so_sanh_vi_du.png)", "", vd, ""]
    phan_cung_hong(md, P)
    phan_hai_chieu(md, P)

    for i, x in enumerate(SOC_B):
        phan_dai(md, D, "B", x, f"## 5{'abcdef'[i]}. Nguồn yếu: bộ B, ắc quy đầu {so(100 * x, 0)} %", "Bay trọn P1–P4 ở gió 4 m/s, 3 chuỗi gió mỗi ô.")

    nhom = [(f"{p}, cấu hình chính", o(set(O_CHINH), p).chon(lambda r: r["seed"] in HAT_BEN)) for p in PP] + [(f"{p}, máy bay 13,65 kg", B.loc(pp=p, khung=8.0)) for p in PP]
    nhom += [(f"{p}, vòng dọc phụ BM + bù rẽ", B.loc(pp=p, vong_doc="BM_re")) for p in PP if p != "B4b"]
    md += ["## 6. Kiểm độ bền trên P5", "", f"Sáu ô của mục 2, chuỗi gió {HAT_BEN[0]}–{HAT_BEN[-1]}. Cấu hình chính lấy từ mục 4, trên đúng các ô và chuỗi gió đó.", ""]
    md += bang_ly_do(nhom) + [""] + bang_nguyen_nhan(nhom) + [""]

    nhom = [("P1–P4, bộ A", D.loc(bo="A"))] + [(f"P1–P4, bộ B, ắc quy {so(100 * x, 0)} %", D.loc(bo="B", soc=x)) for x in SOC_B] + [("P5, ô vừa sức", o(vua)), ("P5, ô quá sức", o(qua))]
    nhom = [(f"{t}: {n}", x.chon(dk)) for t, x in nhom for n, dk in (("B1–B4a", lambda r: r["pp"] != "B4b"), ("B4b", lambda r: r["pp"] == "B4b"))]
    hinh_do_kho(P, qua, os.path.join(ROOT, "results", "so_sanh_do_kho.png"))
    hinh_nguyen_nhan(nhom, os.path.join(ROOT, "results", "so_sanh_nguyen_nhan.png"))
    md += ["## 7. Tổng hợp nguyên nhân", "", "![Số chuyến thất bại chia theo giới hạn gây ra](so_sanh_nguyen_nhan.png)", "",
           "B1, B3, B2, B4a dùng chung vòng LQI giữ độ cao và chung chuỗi gió nên không phải bốn bằng chứng độc lập; cột thứ ba và thứ tư đếm số điều kiện bay và số chuỗi gió khác nhau có ít nhất một phương pháp hỏng.", "", "| Nhóm | Thất bại | Số điều kiện bay khác nhau | Số chuỗi gió khác nhau | " + " | ".join(MAU_NN) + " |", "|---|---|---|---|" + "---|" * len(MAU_NN)]
    for ten, t in nhom:
        c = Counter(t.nguyen_nhan(r) for r in t.hong)
        md.append(f"| {ten} | {dem(t)} | {t.dieu_kien()} | {t.chuoi_gio()} | " + " | ".join(str(c[n]) for n in MAU_NN) + " |")
    moi = [r for t in (D, P, B) for r in t.goc]
    md += ["", f"Vượt mức hỏng theo datasheet khi đủ giới hạn ({len(moi)} chuyến): " + gop_hong([r["hong_datasheet"] for r in moi]) + ".", "",
           f"Bộ giải khi đủ giới hạn: B4a {sum(r['giai'].get('chua_hoi_tu', 0) for r in moi)}/{sum(r['giai'].get('lan_giai', 0) for r in moi if r['pp'] == 'B4a')} lần chưa hội tụ sau 10 vòng; "
           f"B4b {sum(r['giai'].get('khong_ra_nghiem', 0) for r in moi)}/{sum(r['giai'].get('lan_giai', 0) for r in moi if r['pp'] == 'B4b')} lần không ra nghiệm."]
    md += dong_md([f"{HAT_P5[0]}–{HAT_P5[-1]} (P5)", f"{HAT_DAI[0]}–{HAT_DAI[-1]} (P1–P4)", f"{HAT_BEN[0]}–{HAT_BEN[-1]} (độ bền)", f"{HAT_CHINH[0]}–{HAT_CHINH[-1]} (chỉnh tham số)"],
                  ["Số liệu bay bằng code ở commit: " + "; ".join(f"{link_commit(c)} ({tv})" for c, tv in sorted({x[:2] for x in nguon})) + ". Mã phần code quyết định chuyến bay, không kể chú thích: "
                   + ", ".join(f"{p} `{m}`" for p, m in ma.items())])
    with open(os.path.join(ROOT, "results", "so_sanh_phuong_phap.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    tong_hop()
