"""Đọc results/so_sanh/*.json (scripts/so_sanh_phuong_phap.py) và viết results/so_sanh_phuong_phap.md kèm bốn hình (kiểu vẽ: scripts/kieu_hinh.py).

Mọi con số và câu kết luận tính từ số liệu; không có câu kết luận viết sẵn."""
import glob
import json
import os
import sys
from collections import Counter

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from scripts.so_sanh_phuong_phap import BAN, GIO, HAT_BEN, HAT_CHINH, HAT_DAI, HAT_HAI_CHIEU, HAT_P5, O_CHINH, RA, VA, la_hai_chieu   # noqa: E402
from scripts.so_sanh_bo_sung import HAT_NHE, KHUNG_NHE, NOI, O_NHE, TRAN_NOI, o_co_hong, ten_noi  # noqa: E402
from scripts import kieu_hinh                                                                # noqa: E402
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
MOC_LEO = (1.1, 1.4)                    # ranh giới các nhóm leo cần / leo được trong phần mô tả, đặt sau khi thấy số liệu
TRAN_TOT = 55.0                        # độ: mức trần góc nghiêng cứu được nhiều chuyến nhất khi giữ nguyên linh kiện, bay cả chiều ngược lại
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
        P, phi, vz = tao_uav("A", khung).P, np.array([0.0, 15.0, 25.0, 35.0, 45.0, 55.0, 60.0]), np.array([-4.0, -2.0, 0.0, 2.0, 4.0])
        g = np.linspace(0.0, 0.5, 501)
        ga_ha = float(g[np.argmin(luc_day(P, VA, g)[0])])           # ga cho lực đẩy nhỏ nhất: hạ nhanh nhất
        leo, ha = [can_bang_re(P, VA, a)["leo"] for a in phi], [-can_bang_re(P, VA, a, ga=ga_ha)["leo"] for a in phi]
        de = np.array([[can_bang_re(P, VA, a, v)["de"] for v in vz] for a in phi])
        _KN[khung] = phi, np.array(leo), np.array(ha), RegularGridInterpolator((phi, vz), de)
    return _KN[khung]


def can_bang_re_deu(phi, khung=11.0):
    """Rẽ đều, bay bằng ở VA với góc nghiêng phi [độ], bộ A, không gió: góc cánh lái độ cao và góc tấn cần, tính tĩnh, không xét giới hạn."""
    from scripts.bang_chung_gioi_han import can_bang_re
    from sim.bo_linh_kien import tao_uav
    return can_bang_re(tao_uav("A", khung).P, VA, phi, 0.0)


def do_kho(duong, gio, khung=11.0):
    """Lớn nhất trên cả đường, để bay ĐÚNG trên đường ở VA trong gió đều về hướng Đông: (góc nghiêng [độ], leo cần / leo được, hạ cần / hạ được, góc cánh lái
    độ cao [độ])."""
    _, _, t, dh, k = duong.mau(np.arange(0.0, duong.L_tong, 5.0))
    vg = t[1] * gio + np.sqrt(VA ** 2 - (t[0] * gio) ** 2)
    phi, vz = np.degrees(np.arctan(vg ** 2 * np.abs(k) / 9.81)), dh * vg
    a, leo, ha, de = _kha_nang(khung)
    if np.max(phi) > a[-1]:
        raise SystemExit(f"đường bay đòi nghiêng {np.max(phi):.1f}°, quá bảng tính tĩnh ({a[-1]:g}°)")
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


def doi_kieu(t, ban):
    """Số chuyến hỏng mà bỏ giới hạn `ban` thì hết lý do hỏng cũ nhưng lại hỏng vì lý do khác."""
    return sum(t.dc(r, ban)["that_bai"] and not set(r["ly_do"]) & set(t.dc(r, ban)["ly_do"]) for r in t.hong)


def ly_do_moi(t, ban):
    """Đếm lý do hỏng của các chuyến mà bỏ giới hạn `ban` thì hết lý do cũ nhưng hỏng vì lý do khác."""
    return Counter(x for r in t.hong if t.dc(r, ban)["that_bai"] and not set(r["ly_do"]) & set(t.dc(r, ban)["ly_do"]) for x in t.dc(r, ban)["ly_do"])


def chu_thich_doi_kieu(ds):
    """Dòng giải thích số trong ngoặc, kèm lý do mới đếm từ số liệu; ds: các cặp (tên, Counter). Không có chuyến nào đổi kiểu thì trả về danh sách rỗng."""
    ds = [(ten, c) for ten, c in ds if c]
    if not ds:
        return []
    return ["", "Số trong ngoặc: chuyến hết lý do hỏng cũ nhưng lại hỏng vì lý do khác, không tính vào số hết hỏng. Lý do mới: "
            + "; ".join(f"{ten}: " + ", ".join(f"{x} {n}" for x, n in c.most_common()) for ten, c in ds) + "."]


def _o_het(t, ban):
    """Một ô bảng: số chuyến hết hỏng khi bỏ giới hạn `ban`, trong ngoặc là số chuyến đổi kiểu hỏng."""
    return f"{t.het(ban)}" + (f" (+{doi_kieu(t, ban)})" if doi_kieu(t, ban) else "")


def bang_nguyen_nhan(nhom):
    """Bảng: mỗi hàng một nhóm (tên, Tap); số chuyến hết hỏng khi bỏ từng giới hạn, trong ngoặc là số chuyến hết lý do cũ nhưng hỏng kiểu khác."""
    cot = list(BAN)[1:]
    md = ["| | Thất bại | " + " | ".join(c[0].upper() + c[1:] for c in cot) + " | Bỏ hết vẫn hỏng như cũ |", "|---|---|" + "---|" * (len(cot) + 1)]
    for ten, t in nhom:
        h = len(t.hong)
        md.append(f"| {ten} | **{h}/{len(t.goc)}** | " + " | ".join([_o_het(t, b) for b in cot] + [str(h - t.het(HET) - doi_kieu(t, HET))] if h else ["—"] * (len(cot) + 1)) + " |")
    rieng = [t for ten, t in nhom if ten != "Cả năm"]
    return md + chu_thich_doi_kieu([(b, sum((ly_do_moi(t, b) for t in rieng), Counter())) for b in cot])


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
    return md + ["", "Các số đo trong bảng là trung vị; hai cột cuối tính trên mọi chuyến, các cột vị trí hỏng và chạm giới hạn tính trên chuyến thất bại. Mất kiểm soát là góc chúc ngóc quá 80°, lật quá 90° hoặc chạm đất."]


# ------------------------------------------------------------------------------------------------------------------ hình
MAU_NN = ("trần ga", "nguồn", "cánh lái", "tốc độ ga", VAI, NHIEU, KHAC, CU)


def hinh_do_kho(T, qua, path):
    """Tỉ lệ thất bại theo gió, mỗi ô một mức khó của P5: hàng trên bán kính giảm dần, hàng dưới độ dốc tăng dần. Nền xám: mức gió mà phép tính tĩnh nói là quá sức."""
    plt = kieu_hinh.ap_dung()
    fig, axs = plt.subplots(2, 4, figsize=(kieu_hinh.COT2, 3.45), sharex=True, sharey=True)
    fig.subplots_adjust(wspace=0.07, hspace=0.27)
    o_ve = [(axs[0, i], k, h) for i, (k, h) in enumerate(O_RE)] + [(axs[1, i], k, h) for i, (k, h) in enumerate(O_LEO)]
    for n, (ax, k, h) in enumerate(o_ve):
        sat = [w for w in GIO if (k, h, w) in qua]
        if sat:
            ax.axvspan(0.5 * (min(sat) + max([w for w in GIO if w < min(sat)], default=-3.0)), 11.5, color=kieu_hinh.NEN_XAM, lw=0, zorder=0)
        for i, p in enumerate(PP):
            y = [100.0 * len(q.hong) / max(len(q.goc), 1) for q in (T.loc(pp=p, k_R=k, k_h=h, gio=w) for w in GIO)]
            v = kieu_hinh.PHUONG_PHAP[p]
            ax.plot(np.array(GIO) + 0.22 * (i - 2), y, color=v["color"], ls=v["ls"], marker=v["marker"], mfc="white", mew=0.8, clip_on=False, zorder=3 + i)
        kieu_hinh.nhan_tren(ax, f"({'abcdefg'[n]}) R = {gon(140 * k)} m" + (f", leo × {gon(h)}" if h > 1 else ""))
        ax.set_xlim(-1.5, 11.5)
        ax.set_ylim(-5, 105)
        ax.set_xticks(GIO)
        ax.set_yticks(range(0, 101, 25))
    axs[1, 3].axis("off")
    tay = [plt.Line2D([], [], color=v["color"], ls=v["ls"], marker=v["marker"], mfc="white", mew=0.8) for v in (kieu_hinh.PHUONG_PHAP[p] for p in PP)] + [plt.Rectangle((0, 0), 1, 1, fc=kieu_hinh.NEN_XAM, ec="none")]
    kieu_hinh.khung(axs[1, 3].legend(tay, [kieu_hinh.TEN_NGAN[p] for p in PP] + ["quá sức (tính tĩnh)"], loc="center right", bbox_to_anchor=(1.03, 0.42), handlelength=1.9, fontsize=7.0))
    axs[0, 3].tick_params(labelbottom=True)
    for ax in (axs[0, 0], axs[1, 0]):
        ax.set_ylabel("Thất bại (%)")
    for ax in (*axs[1, :3], axs[0, 3]):
        ax.set_xlabel("Gió trung bình (m/s)")
    kieu_hinh.luu(fig, path)


def hinh_doi_chung(leo, re, path):
    """Các chuyến hỏng bay lại sau khi bỏ từng nhóm giới hạn: phần đậm vẫn hỏng vì lý do cũ, phần trắng ở trên chuyển sang hỏng kiểu khác."""
    plt = kieu_hinh.ap_dung()
    ban = ["bỏ giới hạn nguồn", "bỏ tốc độ ga", "bỏ giới hạn cánh lái", "bỏ trần ga", "bỏ hết"]
    nhan = ["nguồn", "tốc độ ga", "cánh lái", "trần ga", "tất cả"]
    kieu = {"B1": ("#0072b2", ""), "B3": ("white", "/////"), "B2": ("white", "....."), "B4a": ("white", "xxxxx"), "B4b": ("#4d4d4d", "")}
    fig, axs = plt.subplots(1, 2, figsize=(kieu_hinh.COT2, 2.0), sharey=True)
    fig.subplots_adjust(wspace=0.05)
    for ax, t, chu in ((axs[0], leo, "(a) Leo dốc dần"), (axs[1], re, "(b) Rẽ gắt dần")):
        for i, p in enumerate(PP):
            q, (nen, gach), vien = t.loc(pp=p), kieu[p], kieu_hinh.PHUONG_PHAP[p]["color"]
            n, x = len(q.hong), np.arange(len(ban)) + 0.16 * (i - 2)
            if not n:
                continue
            khac = np.array([100.0 * doi_kieu(q, b) / n for b in ban])
            cu = np.array([100.0 * (1.0 - q.het(b) / n) for b in ban]) - khac
            ax.bar(x, cu, 0.16, facecolor=nen, edgecolor=vien, hatch=gach, lw=0.6, label=kieu_hinh.TEN_NGAN[p], zorder=3)
            ax.bar(x, khac, 0.16, bottom=cu, facecolor="white", edgecolor=vien, lw=0.6, zorder=3)
        ax.set_xticks(range(len(ban)), nhan)
        ax.tick_params(axis="x", length=0)
        ax.xaxis.grid(False)
        ax.set_ylim(0, 106)
        ax.set_yticks(range(0, 101, 25))
        ax.set_xlabel("Giới hạn được bỏ khi bay lại đúng chuyến đó")
        kieu_hinh.nhan_tren(ax, f"{chu}: {len(t.hong)}/{len(t.goc)} chuyến hỏng")
    axs[0].set_ylabel("Vẫn hỏng (%)")
    tay, ten = axs[0].get_legend_handles_labels()
    kieu_hinh.khung(fig.legend([*tay, plt.Rectangle((0, 0), 1, 1, fc="white", ec=kieu_hinh.DEN, lw=0.6)], [*ten, "chuyển sang hỏng kiểu khác"], ncol=6, loc="lower center", bbox_to_anchor=(0.512, 0.985),
                               handlelength=1.2, fontsize=6.4, columnspacing=0.8))
    kieu_hinh.luu(fig, path)


def hinh_vi_du(path, P, ma):
    """Cùng một chuyến leo dốc bay bằng cả năm phương pháp, có và không có trần ga (scripts/so_sanh_vet_bay.py), vẽ theo quãng đường trên đường bay để cả năm có chung một
    đường độ cao yêu cầu. Dừng nếu vet_bay.json không khớp số liệu P5. Trả về câu mô tả, hoặc None nếu chưa có số liệu."""
    f = os.path.join(RA, "vet_bay.json")
    if not os.path.exists(f):
        return None
    d = json.load(open(f, encoding="utf-8"))
    C = {(r["pp"], r["ban"]): r for r in d["chuyen"]}
    dk = P.loc(k_R=d["k_R"], k_h=d["k_h"], gio=d["gio"], seed=d["seed"])
    goc = {(r["pp"], b): (r if b == DU else P.dc(r, b)) for r in dk.goc for b in (DU, "bỏ trần ga") if b == DU or r["that_bai"]}
    if d["ma_code"] != ma or any(k not in goc or goc[k]["that_bai"] != r["that_bai"] or abs(goc[k]["eh_max"] - r["eh_max"]) > (0.06 if k[0] != "B4b" else 1.0) for k, r in C.items()):
        raise SystemExit("vet_bay.json không khớp số liệu P5, chạy lại scripts/so_sanh_vet_bay.py")
    plt = kieu_hinh.ap_dung()
    fig = plt.figure(figsize=(kieu_hinh.COT2, 4.0))
    g = fig.add_gridspec(4, 2, width_ratios=[1.0, 1.75], height_ratios=[1.15, 1.0, 1.0, 1.0], wspace=0.24, hspace=0.12)
    ban_do = fig.add_subplot(g[:, 0])
    truc = [fig.add_subplot(g[0, 1])]
    truc += [fig.add_subplot(g[i, 1], sharex=truc[0]) for i in (1, 2, 3)]
    duong = tao_duong_bay("P5", Va=VA, k_R=d["k_R"], k_h=d["k_h"])
    s_yc = np.arange(0.0, duong.L_tong, 5.0)
    xy, h_yc = duong.mau(s_yc)[:2]

    def quang(x):
        """Quãng đường trên đường bay [km] ứng với từng vị trí đã lưu."""
        duong.reset()
        return np.array([duong.cap_nhat(n, e)["s_toan_cuc"] for n, e in zip(x["pn"], x["pe"])]) / 1000.0
    lech, yeu_cau = lambda s: np.array(s["h"]) - np.array(s["h_c"]), dict(color=kieu_hinh.XAM, lw=1.6, ls="-", zorder=1)
    ban_do.plot(xy[1], xy[0], **yeu_cau)
    for p in PP:
        v, a, b = kieu_hinh.PHUONG_PHAP[p], C[p, DU]["so"], C[p, "bỏ trần ga"]["so"]
        kw, i, sa, sb = dict(color=v["color"], ls=v["ls"], lw=0.9), int(C[p, DU]["t_hong"] / d["dt"]), quang(a), quang(b)
        ban_do.plot(a["pe"], a["pn"], **kw)
        ban_do.plot(a["pe"][i], a["pn"][i], marker=v["marker"], color=v["color"], mfc="white", mew=0.9, zorder=6)
        truc[0].plot(sa, a["h"], **kw, label=kieu_hinh.TEN_NGAN[p])
        truc[1].plot(sa, lech(a), **kw)
        truc[1].plot(sa[i], lech(a)[i], marker=v["marker"], color=v["color"], mfc="white", mew=0.9, zorder=6)
        truc[2].plot(sb, lech(b), **kw)
        truc[3].plot(sa, a["ga"], **kw)
    truc[0].plot(s_yc / 1000.0, h_yc, **yeu_cau, label="yêu cầu")
    gh = dict(color=kieu_hinh.DO_GH, lw=0.8, ls=(0, (4, 2)), zorder=2)
    day = min(float(np.min(lech(r["so"]))) for r in d["chuyen"])
    for ax in truc[1:3]:
        ax.axhline(-E_H, **gh)
        ax.set_yticks(np.arange(-20.0 * np.ceil(-day / 20.0), 21.0, 20.0))
        ax.set_ylim(min(day, -E_H) - 6, 40)
        ax.set_ylabel(r"$h-h_c$ (m)")
    truc[3].axhline(1.0, **gh)
    truc[3].set_ylim(0, 1.45)
    truc[3].set_yticks((0.0, 0.5, 1.0))
    truc[0].set_ylabel(r"$h$ (m)")
    truc[3].set_ylabel(r"Ga $\delta_t$")
    truc[3].set_xlabel("Quãng đường trên đường bay (km)")
    for ax, chu in zip(truc, ("(b) đủ giới hạn", "(c) đủ giới hạn", "(d) chỉ bỏ trần ga", "(e) đủ giới hạn")):
        ax.tick_params(labelbottom=ax is truc[3])
        kieu_hinh.nhan_trong(ax, chu)
    truc[0].set_xlim(0.0, duong.L_tong / 1000.0)
    kieu_hinh.dau_phay(truc[3].yaxis, truc[3].xaxis)
    truc[1].text(0.99, -E_H - 1.5, "ngưỡng thất bại", transform=truc[1].get_yaxis_transform(), ha="right", va="top", color=kieu_hinh.DO_GH, fontsize=7)
    truc[3].text(0.99, 1.03, "trần ga", transform=truc[3].get_yaxis_transform(), ha="right", va="bottom", color=kieu_hinh.DO_GH, fontsize=7)
    kieu_hinh.khung(fig.legend(*truc[0].get_legend_handles_labels(), ncol=6, loc="lower center", bbox_to_anchor=(0.512, 0.9), handlelength=2.0, fontsize=6.6, columnspacing=0.9))
    ban_do.set_aspect("equal")
    ban_do.set_xlabel("Đông (m)")
    ban_do.set_ylabel("Bắc (m)")
    ban_do.annotate("", (0.62, 0.075), (0.42, 0.075), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", lw=0.9, color=kieu_hinh.DEN))
    ban_do.text(0.64, 0.075, f"gió {gon(d['gio'])} m/s", transform=ban_do.transAxes, va="center")
    kieu_hinh.nhan_trong(ban_do, "(a)", x=0.03, y=0.985)
    kieu_hinh.luu(fig, path)
    e = lambda b: [C[p, b]["eh_max"] for p in PP]
    tran = [d["dt"] * sum(x >= 0.998 for x in C[p, DU]["so"]["ga"]) for p in PP]
    return (f"P5 với bán kính {gon(140 * d['k_R'])} m, leo × {gon(d['k_h'])}, gió {gon(d['gio'])} m/s, chuỗi gió {d['seed']}. (a) Nhìn từ trên xuống; ký hiệu là chỗ từng phương pháp bắt đầu lệch độ cao quá {gon(E_H)} m. "
            f"(b) Độ cao. (c) Lệch độ cao khi đủ giới hạn: lớn nhất {so(min(e(DU)), 0)}–{so(max(e(DU)), 0)} m tùy phương pháp. (d) Cũng chuyến đó khi chỉ bỏ trần ga: {so(min(e('bỏ trần ga')), 0)}–{so(max(e('bỏ trần ga')), 0)} m. "
            f"(e) Ga khi đủ giới hạn: nằm ở trần {so(min(tran), 0)}–{so(max(tran), 0)} s. Chọn theo quy tắc, không chọn tay: trong {d['so_dieu_kien']} điều kiện mà cả năm phương pháp cùng hỏng và chỉ bỏ trần ga thì cả năm cùng đạt, lấy điều kiện có độ lệch độ cao đứng giữa.")


def hinh_duong_bay(path):
    """Năm đường bay thử: hàng trên nhìn từ trên xuống, hàng dưới độ cao theo quãng đường."""
    plt = kieu_hinh.ap_dung()
    fig, axs = plt.subplots(2, 5, figsize=(kieu_hinh.COT2, 2.95), height_ratios=[1.9, 1.0])
    fig.subplots_adjust(wspace=0.42, hspace=0.42)
    for i, ma in enumerate(("P1", "P2", "P3", "P4", "P5")):
        d = tao_duong_bay(ma, Va=VA)
        s = np.arange(0.0, d.L_tong, 5.0)
        xy, h = d.mau(s)[:2]
        a, b = axs[:, i]
        a.plot(xy[1] / 1000.0, xy[0] / 1000.0, color=kieu_hinh.DEN, lw=0.8)
        a.plot(xy[1][0] / 1000.0, xy[0][0] / 1000.0, "o", color=kieu_hinh.DO_GH, ms=3.2, zorder=4)
        a.set_aspect("equal", adjustable="datalim")
        a.margins(0.12)
        a.set_xlabel("Đông (km)")
        kieu_hinh.nhan_tren(a, f"({'abcde'[i]}) {ma}, {so(d.L_tong / 1000.0, 0 if ma != 'P5' else 1)} km")
        b.plot(s / 1000.0, h, color=kieu_hinh.DEN, lw=0.8)
        b.set_ylim(60, 320)
        b.set_yticks((100, 200, 300))
        b.set_xlim(0, d.L_tong / 1000.0)
        b.set_xlabel("Quãng đường (km)")
        kieu_hinh.dau_phay(a.xaxis, a.yaxis, b.xaxis)
        if i:
            b.tick_params(labelleft=False)
    axs[0, 0].set_ylabel("Bắc (km)")
    axs[1, 0].set_ylabel("Độ cao (m)")
    kieu_hinh.luu(fig, path)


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


_KHO = {}


def muc(r, i):
    """Phần tử i của do_kho cho mức khó của chuyến r: 0 góc nghiêng cần, 1 leo cần / leo được."""
    k = (r["k_R"], r["k_h"], r["gio"])
    if k not in _KHO:
        _KHO[k] = do_kho(_duong(r), r["gio"])
    return _KHO[k][i]


def phan_tinh(md, leo, re):
    """Số chuyến hỏng theo mức đòi hỏi tính tĩnh (không gió giật): cho biết một phép tính vật lý đơn giản đoán được tới đâu."""
    md += ["### Phép tính tĩnh đoán được tới đâu", "",
           "Gộp các ô theo mức đòi hỏi tính tĩnh ở bảng trên. Ranh giới các nhóm đặt sau khi thấy số liệu, chỉ để mô tả.", "", "| Đòi hỏi của đường bay | Số ô | " + " | ".join(PP) + " | Cả năm |", "|---|---|" + "---|" * (len(PP) + 1)]
    for t, i, ten, moc in ((leo, 1, "leo cần / leo được", (0.0, *MOC_LEO, 9.0)), (re, 0, "nghiêng cần (°)", (0.0, 42.0, 48.0, 90.0))):
        for a, b in zip(moc, moc[1:]):
            q = t.chon(lambda r: a <= muc(r, i) < b)
            ten_ = f"{ten} dưới {gon(b)}" if a == 0.0 else (f"{ten} từ {gon(a)}" if b == moc[-1] else f"{ten} {gon(a)}–{gon(b)}")
            md.append(f"| {ten_[0].upper() + ten_[1:]} | {len({(r['k_R'], r['k_h'], r['gio']) for r in q.goc})} | " + " | ".join(dem(q.loc(pp=p)) for p in PP) + f" | {dem(q)} ({so(100.0 * len(q.hong) / max(len(q.goc), 1), 0)} %) |")
    md.append("")


def phan_cung_hong(md, P):
    """Năm phương pháp có hỏng trên cùng một điều kiện (mức khó, chuỗi gió) không: cùng hỏng thì đổi thuật toán bám không giúp được."""
    md += ["### Năm phương pháp có hỏng ở cùng một chuyến không", "",
           "Đếm các điều kiện bay (mức khó, chuỗi gió) theo số phương pháp hỏng ở đó. Bốn phương pháp đầu dùng chung vòng giữ độ cao, còn B4b thì không, nên cột đáng xem nhất là B4b có hỏng cùng cả bốn "
           "phương pháp kia không.", "",
           "| Hướng khó dần | " + " | ".join(f"{n} phương pháp hỏng" for n in range(len(PP) + 1)) + " | Cả B1, B3, B2, B4a hỏng | trong đó B4b cũng hỏng | Chỉ B4b hỏng |", "|---|" + "---|" * (len(PP) + 4)]
    lech = []
    re, leo = (lambda r: r["k_h"] == 1.0), (lambda r: r["k_h"] > 1.0)
    a, b = MOC_LEO
    for ten, chon in (("Rẽ gắt dần, leo × 1", re), ("Leo dốc dần, R = 140 m", leo), (f"trong đó leo cần / leo được {gon(a)}–{gon(b)}", lambda r: leo(r) and a <= muc(r, 1) < b),
                      (f"trong đó leo cần / leo được từ {gon(b)}", lambda r: leo(r) and muc(r, 1) >= b)):
        dk = {}
        for r in P.goc:
            if chon(r):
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


def phan_noi_nghieng(md, P, R):
    """Chuyến rẽ gắt đã hỏng, bay lại với trần góc nghiêng cao hơn (scripts/so_sanh_bo_sung.py nghieng): trần 45° hay giới hạn linh kiện là thứ chặn máy bay."""
    re = P.chon(lambda r: r["k_h"] == 1.0)
    P.tra.update({(*[r[k] for k in KHOA], r["ban"]): r for r in R})
    cot = (None, "bỏ giới hạn cánh lái", "bỏ trần ga", HET)
    ten_ban = lambda tran, b: (b or DU) if tran == PHI_MAX else ten_noi(tran, b)
    ly = ("lệch ngang", "độ cao", "góc tấn")

    def o(tran, b):
        ban = ten_ban(tran, b)
        if tran == PHI_MAX and b is None:
            x = re.hong
        elif tran == PHI_MAX or ban in NOI:
            x = [re.dc(r, ban) for r in re.hong]
        else:
            return "—"
        c = Counter(y for q in x for y in q["ly_do"])
        return f"**{sum(not q['that_bai'] for q in x)}** ({', '.join(str(c[y]) for y in ly)})"
    md += ["### Khi rẽ gắt, trần góc nghiêng 45° hay linh kiện chặn máy bay", "",
           f"Trần 45° là giới hạn an toàn đặt cho mọi phương pháp, không phải giới hạn linh kiện. {len(re.hong)} chuyến rẽ gắt đã hỏng được bay lại trên đúng chuỗi gió đó với trần cao hơn, rồi bỏ thêm từng giới hạn linh kiện. "
           "Mỗi ô: số chuyến **đạt** (số chuyến lệch ngang, lệch độ cao, góc tấn ra ngoài bao bay; một chuyến có thể có vài lý do). Hai cột đầu tính tĩnh: rẽ đều, bay bằng 24 m/s, 16,65 kg, không gió; "
           f"giới hạn là {so(DE_MAX)}° cánh lái và 16° góc tấn.", "",
           "| Trần góc nghiêng | Cánh lái cần (°) | Góc tấn cần (°) | Đủ giới hạn linh kiện | Bỏ giới hạn cánh lái | Bỏ trần ga | Bỏ hết giới hạn linh kiện |", "|---|---|---|---|---|---|---|"]
    for tran in (PHI_MAX, *TRAN_NOI):
        c = can_bang_re_deu(tran)
        md.append(f"| {gon(tran)}° | {so(abs(c['de']))} | {so(c['alpha'])} | " + " | ".join(o(tran, b) for b in cot) + " |")
    dat = lambda r, bs: any(not re.dc(r, b)["that_bai"] for b in bs)
    nhom = [("chỉ nâng trần", [ten_ban(t, None) for t in TRAN_NOI]), ("nâng trần và bỏ giới hạn cánh lái", [b for t in TRAN_NOI for b in [ten_ban(t, "bỏ giới hạn cánh lái")] if b in NOI] + ["bỏ giới hạn cánh lái"]),
            ("nâng trần và bỏ hết giới hạn linh kiện", [ten_ban(t, HET) for t in TRAN_NOI] + [HET])]
    md += ["", "Chọn mức trần tốt nhất cho từng chuyến (45–65°), số chuyến đạt được là:", "", "| | Thất bại | " + " | ".join(t[0].upper() + t[1:] for t, _ in nhom) + " | Không bản nào đạt |", "|---|---|" + "---|" * (len(nhom) + 1)]
    moi_ban = [b for b in list(BAN)[1:]] + list(NOI)
    for ten, t in [(p, re.loc(pp=p)) for p in PP] + [("Cả năm", re)]:
        md.append(f"| {ten} | **{dem(t)}** | " + " | ".join(str(sum(dat(r, bs) for r in t.hong)) for _, bs in nhom) + f" | {sum(not dat(r, moi_ban) for r in t.hong)} |")
    dk = {}                                                         # điều kiện (mức khó, chuỗi gió) → các chuyến gốc của những phương pháp đã bay ở đó
    for r in re.goc:
        dk.setdefault((r["k_R"], r["gio"], r["seed"]), []).append(r)
    co_hong = [q for q in dk.values() if any(r["that_bai"] for r in q)]
    het = [q for q in co_hong if all(r["that_bai"] for r in q)]
    con = [q for q in het if not any(dat(r, nhom[0][1]) for r in q)]
    md += ["", f"Tính theo điều kiện bay (mức khó, chuỗi gió): {len(co_hong)} điều kiện có chuyến hỏng, {len(het)} điều kiện không phương pháp nào đạt ở trần {gon(PHI_MAX)}°. Khi được chọn mức trần tốt nhất trong {gon(TRAN_NOI[0])}–{gon(TRAN_NOI[-1])}°, "
           f"giữ nguyên linh kiện, còn {len(con)} điều kiện không phương pháp nào đạt" + (": " + "; ".join(f"R = {gon(140 * q[0]['k_R'])} m, gió {gon(q[0]['gio'])} m/s, chuỗi gió {q[0]['seed']}" for q in sorted(con, key=lambda q: (-q[0]["k_R"], q[0]["gio"], q[0]["seed"]))) if con else "")
           + ". Mức trần và phương pháp được chọn sau khi biết kết quả, nên đây là mức tốt nhất có thể.", ""]
    o, tot = o_co_hong(re.goc), ten_noi(TRAN_TOT)                   # chiều ngược lại: chuyến đang đạt có thành hỏng khi nâng trần không
    trong_o = [r for r in re.goc if (r["k_R"], r["gio"]) in o]
    dang_dat = [r for r in trong_o if not r["that_bai"]]
    thanh_hong = [re.dc(r, tot) for r in dang_dat if re.dc(r, tot)["that_bai"]]
    con_hong = sum(re.dc(r, tot)["that_bai"] for r in re.hong)
    c = Counter(x for r in thanh_hong for x in r["ly_do"])
    md += [f"Chiều ngược lại, ở {len(o)} ô có chuyến hỏng: {len(dang_dat)} chuyến đang đạt ở trần {gon(PHI_MAX)}° bay lại với trần {gon(TRAN_TOT)}°, {len(thanh_hong)} chuyến thành hỏng" + (f" ({', '.join(f'{x} {n}' for x, n in c.most_common())})" if c else "")
           + f". Vậy ở các ô này, nâng trần từ {gon(PHI_MAX)}° lên {gon(TRAN_TOT)}° đổi số chuyến hỏng từ {len(re.hong)}/{len(trong_o)} thành {con_hong + len(thanh_hong)}/{len(trong_o)}. Theo phương pháp: "
           + "; ".join(f"{p} {sum(r['pp'] == p for r in re.hong)} → {sum(re.dc(r, tot)['that_bai'] for r in trong_o if r['pp'] == p)}" for p in PP) + ".", ""]


def _bo_tran_ga(t, cao):
    """Hai ô bảng: trong các chuyến `cao` (hỏng vì độ cao), bỏ trần ga thì bao nhiêu chuyến hết lệch độ cao, bao nhiêu chuyến hết hỏng hẳn."""
    x = [t.dc(r, "bỏ trần ga") for r in cao]
    return f"{sum('độ cao' not in q['ly_do'] for q in x)} | {sum(not q['that_bai'] for q in x)}"


def phan_hai_chieu(md, P):
    """Bỏ giới hạn có làm chuyến đạt thành hỏng không: đếm trên các chuỗi gió bay đối chứng cả hai chiều."""
    t = P.chon(la_hai_chieu)
    cot = list(BAN)[1:]
    md += ["### Bỏ giới hạn có làm chuyến đạt thành hỏng không", "",
           f"Ở gió từ 7 m/s, chuỗi gió {HAT_HAI_CHIEU[0]}–{HAT_HAI_CHIEU[-1]} bay đối chứng cả chuyến đạt. Mỗi ô: số chuyến hỏng thành đạt / số chuyến hỏng; số chuyến đạt thành hỏng / số chuyến đạt. Chuyến đạt mà "
           "bỏ giới hạn lại thành hỏng có thể do đường bay đổi đôi chút, cũng có thể do chính giới hạn đó đang giữ máy bay trong bao bay.", "", "| | " + " | ".join(c[0].upper() + c[1:] for c in cot) + " |", "|---|" + "---|" * len(cot)]
    for p, huong, chon in [(p, h, c) for p in PP for h, c in (("leo dốc dần", lambda r: r["k_h"] > 1.0), ("rẽ gắt dần", lambda r: r["k_h"] == 1.0))]:
        q = t.loc(pp=p).chon(chon)
        dat = [r for r in q.goc if not r["that_bai"]]
        md.append(f"| {p}, {huong} | " + " | ".join(f"{q.het(b)}/{len(q.hong)}; {sum(q.dc(r, b)['that_bai'] for r in dat)}/{len(dat)}" for b in cot) + " |")
    ld = {b: Counter(x for r in t.goc if not r["that_bai"] for x in t.dc(r, b)["ly_do"]) for b in cot}
    md += ["", "Lý do hỏng của các chuyến đạt thành hỏng: " + ("; ".join(f"{b}: " + ", ".join(f"{x} {n}" for x, n in c.most_common()) for b, c in ld.items() if c) or "không có") + ".", ""]


def tong_hop():
    dai, c1 = doc("dai_*")
    p5, c2 = doc("P5_*")
    ben, c3 = doc("do_ben_*")
    noi, c5 = doc("nghieng_*")
    nhe, c6 = doc("nhe_*")
    D, P, B = Tap(dai), Tap(p5), Tap(ben)
    du_chuyen("P5", p5, ("pp", "k_R", "k_h", "gio", "seed"), [(p, k, h, w, s) for p in PP for k, h in O_P5 for w in GIO for s in HAT_P5])
    du_chuyen("P1–P4", dai, ("pp", "duong", "bo", "soc", "gio", "seed"),
              [(p, d, "A", 0.8, w, s) for p in PP for d in ("P1", "P2", "P3", "P4") for w in GIO for s in HAT_DAI]
              + [(p, d, "B", q, 4.0, s) for p in PP for d in ("P1", "P2", "P3", "P4") for q in SOC_B for s in HAT_DAI])
    du_chuyen("độ bền", ben, ("pp", "khung", "vong_doc", "k_R", "k_h", "gio", "seed"),
              [(p, kh, vd, k, h, w, s) for p in PP for kh, vd in ((8.0, "LQI"), (11.0, "BM_re")) if (p, vd) != ("B4b", "BM_re") for k, h, w in O_CHINH for s in HAT_BEN])
    du_chuyen("13,65 kg, đường dốc hơn", nhe, ("pp", "k_R", "k_h", "gio", "seed"), [(p, *o, s) for p in PP for o in O_NHE for s in HAT_NHE])
    md = ["# So sánh năm phương pháp bám đường trên P1–P5", "",
          "Tạo bởi [scripts/so_sanh_tong_hop.py](../scripts/so_sanh_tong_hop.py) từ số liệu ở [so_sanh/](so_sanh/); bay bằng "
          "[scripts/so_sanh_phuong_phap.py](../scripts/so_sanh_phuong_phap.py) trên GitHub Actions. Nhận xét của nhóm: [docs/SO_SANH.md](../docs/SO_SANH.md). Đường bay và phương pháp: "
          "[docs/KE_HOACH.md](../docs/KE_HOACH.md) mục 2, 3.", "",
          "## 1. Cách làm", "",
          "- **Phương pháp:** " + "; ".join(f"{k}: {v}" for k, v in TEN.items()) + ". B1, B3, B2, B4a dùng chung vòng góc nghiêng và vòng LQI giữ độ cao, tốc độ; B4b ra thẳng cánh lái và ga. "
          "Chỗ cài khác bài ghi ở đầu mỗi lớp trong `sim/`.",
          f"- **Máy bay:** bộ A 16,65 kg, bay {gon(VA)} m/s; bộ B (pin nhiên liệu 500 W) cho phần nguồn yếu. Cùng một bộ chia nguồn cho mọi chuyến.",
          "- **Gió:** gió trung bình về hướng Đông 0, 4, 7, 10 m/s, cộng gió rối Dryden theo MIL-F-8785C, mức nhẹ (`mil_nhe`) ở P1–P4 và mức vừa (`mil_vua`) ở P5. Cùng chuỗi gió cho cả năm phương pháp. Không phương pháp nào biết gió tương lai.",
          f"- **Thất bại** ([sim/cham_that_bai.py](../sim/cham_that_bai.py)): lệch độ cao quá {gon(E_H)} m, lệch ngang quá {gon(E_NGANG)} m, góc tấn ngoài bao bay quá {gon(T_ALPHA)} s trong 90 s, "
          "mất kiểm soát, hoặc bộ giải của B4b dừng. Ngưỡng do nhóm đặt trước. Tụt tốc độ không tính là thất bại nhưng có ghi, vì vòng LQI có thể đổi tốc độ lấy độ cao.",
          "- **Đối chứng:** mỗi chuyến thất bại bay lại trên đúng chuỗi gió đó sáu lần, mỗi lần bỏ một nhóm giới hạn linh kiện; trễ servo 0,046 s và ắc quy lúc đầu giữ nguyên.",
          "- **Không kiểm định lý của các bài gốc:** chứng minh của [156] coi tốc độ so với mặt đất không đổi; luật trên cung tròn của B3 là bản sửa của nhóm nên chứng minh ổn định của [91] không áp dụng. "
          "Chuyến hỏng ở đây không nói gì về các định lý đó.", "",
          "![Năm đường bay thử: nhìn từ trên xuống và độ cao theo quãng đường](so_sanh_duong_bay.png)", "",
          "Năm đường bay thử, chấm đỏ là chỗ xuất phát. P5 vẽ ở mức dễ nhất: bán kính 140 m, leo × 1.", ""]
    c4 = phan_chinh(md)
    nguon = c1 | c2 | c3 | c4 | c5 | c6
    ma = {p: sorted({m for _, _, q, m in nguon if q == p}) for p in PP}
    if any(len(m) != 1 for m in ma.values()) or len({m[0].split("-")[0] for m in ma.values()}) != 1:
        raise SystemExit(f"số liệu bay bằng nhiều bản code khác nhau {ma}, phải bay lại cho cùng một bản")
    ma = {p: m[0] for p, m in ma.items()}
    phan_dai(md, D, "A", 0.8, "## 3. Bốn đường bay kiểu nhiệm vụ thực tế, bộ A", "Bay trọn P1–P4, ắc quy đầu 80 %. Mỗi ô gồm 4 mức gió × 3 chuỗi gió.")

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
    md += ["", "![Tỉ lệ thất bại theo gió và mức khó](so_sanh_do_kho.png)", "",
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
    leo, re = P.chon(lambda r: r["k_h"] > 1.0), P.chon(lambda r: r["k_h"] == 1.0)
    phan_tinh(md, leo, re)
    nhom = [(f"{p}, leo dốc dần", leo.loc(pp=p)) for p in PP] + [(f"{p}, rẽ gắt dần", re.loc(pp=p)) for p in PP]
    md += ["### Thất bại kiểu gì", ""] + bang_ly_do(nhom) + [""]
    mk = [r for r in P.hong if "mất kiểm soát" in r["ly_do"]]
    if mk:
        x = [P.dc(r, "bỏ giới hạn cánh lái") for r in mk]
        md += [f"{len(mk)} chuyến mất kiểm soát ({', '.join(f'{p} {n}' for p, n in Counter(r['pp'] for r in mk).items())}). Bay lại khi bỏ riêng giới hạn cánh lái: {sum('mất kiểm soát' in r['ly_do'] for r in x)} "
               f"chuyến còn mất kiểm soát, {sum(r['that_bai'] for r in x)} chuyến vẫn hỏng, {sum(not r['hoan_thanh'] for r in x)} chuyến không bay hết đường, lệch độ cao lớn nhất {so(max(r['eh_max'] for r in x))} m.", ""]
    md += ["### Giới hạn nào gây thất bại", "", "Số chuyến hết hỏng khi bỏ từng nhóm giới hạn trên đúng chuỗi gió đó.", ""] + bang_nguyen_nhan(nhom) + [""]
    phan_noi_nghieng(md, P, noi)
    vd = hinh_vi_du(os.path.join(ROOT, "results", "so_sanh_vi_du.png"), P, ma)
    if vd:
        md += ["### Một chuyến ví dụ", "", "![Cùng một chuyến bay bằng năm phương pháp, có và không có trần ga](so_sanh_vi_du.png)", "", vd, ""]
    phan_cung_hong(md, P)
    phan_hai_chieu(md, P)

    for i, x in enumerate(SOC_B):
        phan_dai(md, D, "B", x, f"## 5{'abcdef'[i]}. Nguồn yếu: bộ B, ắc quy đầu {so(100 * x, 0)} %", "Bay trọn P1–P4 ở gió 4 m/s, 3 chuỗi gió mỗi ô.")

    nhom = [(f"{p}, cấu hình chính", o(set(O_CHINH), p).chon(lambda r: r["seed"] in HAT_BEN)) for p in PP] + [(f"{p}, máy bay 13,65 kg", B.loc(pp=p, khung=8.0)) for p in PP]
    nhom += [(f"{p}, vòng dọc phụ BM + bù rẽ", B.loc(pp=p, vong_doc="BM_re")) for p in PP if p != "B4b"]
    md += ["## 6. Kiểm độ bền trên P5", "", f"Sáu ô của mục 2, chuỗi gió {HAT_BEN[0]}–{HAT_BEN[-1]}. Cấu hình chính lấy từ mục 4, trên đúng các ô và chuỗi gió đó.", ""]
    md += bang_ly_do(nhom) + [""] + bang_nguyen_nhan(nhom) + [""]
    N, b8 = Tap(nhe), B.chon(lambda r: r["khung"] == KHUNG_NHE and r["k_h"] > 1.0)
    nhom = [(p, N.loc(pp=p)) for p in PP] + [("Cả năm", N)]
    md += ["### Máy bay 13,65 kg trên đường dốc hơn", "",
           f"Ở ba ô leo dốc phía trên, máy bay nhẹ hỏng {dem(b8)} chuyến, {sum('độ cao' in r['ly_do'] for r in b8.hong)} chuyến vì độ cao, quá ít để kiểm kết luận về trần ga. Vì vậy bay thêm {len(O_NHE)} ô dốc hơn: bán kính 140 m, "
           f"chuỗi gió {HAT_NHE[0]}–{HAT_NHE[-1]}. Bốn ô × 4,5 và × 5 thêm vào sau khi thấy kết quả bốn ô đầu. Ba cột cuối tính trên các chuyến hỏng vì độ cao.", "",
           "| Leo | Gió (m/s) | Leo cần / leo được | Hạ cần / hạ được | " + " | ".join(PP) + " | Hỏng vì độ cao | Chỉ bỏ trần ga: hết lệch độ cao | Chỉ bỏ trần ga: hết hỏng |", "|---|---|---|---|" + "---|" * (len(PP) + 3)]
    cao_gop = []
    for k, h, w in O_NHE:
        _, le, ha, _ = do_kho(tao_duong_bay("P5", Va=VA, k_R=k, k_h=h), w, khung=KHUNG_NHE)
        t = N.loc(k_h=h, gio=w)
        cao = [r for r in t.hong if "độ cao" in r["ly_do"]]
        cao_gop += cao
        md.append(f"| × {gon(h)} | {gon(w)} | {so(le, 2)} | {so(ha, 2)} | " + " | ".join(dem(t.loc(pp=p)) for p in PP) + f" | {len(cao)} | " + (_bo_tran_ga(t, cao) if cao else "— | —") + " |")
    md.append(f"| Cả {len(O_NHE)} ô | | | | " + " | ".join(dem(N.loc(pp=p)) for p in PP) + f" | {len(cao_gop)} | " + (_bo_tran_ga(N, cao_gop) if cao_gop else "— | —") + " |")
    md += [""] + bang_ly_do(nhom) + [""] + bang_nguyen_nhan(nhom) + [""]

    nhom = [("P1–P4, bộ A", D.loc(bo="A"))] + [(f"P1–P4, bộ B, ắc quy {so(100 * x, 0)} %", D.loc(bo="B", soc=x)) for x in SOC_B] + [("P5, leo dốc dần", leo), ("P5, rẽ gắt dần", re)]
    nhom = [(f"{t}: {n}", x.chon(dk)) for t, x in nhom for n, dk in (("B1–B4a", lambda r: r["pp"] != "B4b"), ("B4b", lambda r: r["pp"] == "B4b"))]
    hinh_do_kho(P, qua, os.path.join(ROOT, "results", "so_sanh_do_kho.png"))
    hinh_doi_chung(leo, re, os.path.join(ROOT, "results", "so_sanh_doi_chung.png"))
    hinh_duong_bay(os.path.join(ROOT, "results", "so_sanh_duong_bay.png"))
    md += ["## 7. Tổng hợp nguyên nhân", "", "![Phần trăm chuyến hỏng vẫn hỏng khi bỏ từng giới hạn](so_sanh_doi_chung.png)", "",
           "B1, B3, B2, B4a dùng chung vòng LQI giữ độ cao và chung chuỗi gió nên không phải bốn bằng chứng độc lập; cột thứ ba và thứ tư đếm số điều kiện bay và số chuỗi gió khác nhau có ít nhất một phương pháp hỏng.", "", "| Nhóm | Thất bại | Số điều kiện bay khác nhau | Số chuỗi gió khác nhau | " + " | ".join(MAU_NN) + " |", "|---|---|---|---|" + "---|" * len(MAU_NN)]
    for ten, t in nhom:
        c = Counter(t.nguyen_nhan(r) for r in t.hong)
        md.append(f"| {ten} | {dem(t)} | {t.dieu_kien()} | {t.chuoi_gio()} | " + " | ".join(str(c[n]) for n in MAU_NN) + " |")
    moi = [r for t in (D, P, B, N) for r in t.goc]
    md += ["", f"Vượt mức hỏng theo datasheet khi đủ giới hạn ({len(moi)} chuyến): " + gop_hong([r["hong_datasheet"] for r in moi]) + ".", "",
           f"Bộ giải khi đủ giới hạn: B4a {sum(r['giai'].get('chua_hoi_tu', 0) for r in moi)}/{sum(r['giai'].get('lan_giai', 0) for r in moi if r['pp'] == 'B4a')} lần chưa hội tụ sau 10 vòng; "
           f"B4b {sum(r['giai'].get('khong_ra_nghiem', 0) for r in moi)}/{sum(r['giai'].get('lan_giai', 0) for r in moi if r['pp'] == 'B4b')} lần không ra nghiệm."]
    md += dong_md([f"{HAT_P5[0]}–{HAT_P5[-1]} (P5)", f"{HAT_DAI[0]}–{HAT_DAI[-1]} (P1–P4)", f"{HAT_BEN[0]}–{HAT_BEN[-1]} (độ bền, 13,65 kg)", f"{HAT_CHINH[0]}–{HAT_CHINH[-1]} (chỉnh tham số)"],
                  ["Số liệu bay bằng code ở commit: " + "; ".join(f"{link_commit(c)} ({tv})" for c, tv in sorted({x[:2] for x in nguon})) + ". Mã phần code quyết định chuyến bay, không kể chú thích: "
                   + ", ".join(f"{p} `{m}`" for p, m in ma.items())])
    with open(os.path.join(ROOT, "results", "so_sanh_phuong_phap.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    tong_hop()
