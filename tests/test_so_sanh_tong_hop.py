"""Kiểm tra phần tổng hợp của phép so năm phương pháp (scripts/so_sanh_tong_hop.py): quy nguyên nhân, khoảng tin cậy, xếp mức khó. Không cần mô phỏng dài."""
import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import so_sanh_tong_hop as th
from scripts.bang_chung_gioi_han import NGAN
from scripts.so_sanh_phuong_phap import BAN, viec
from sim.duong_bay import tao_duong_bay

RIENG = [b for b in BAN if b in th.DON]


def _chuyen(ban, hong, seed=1, pp="B1", **kw):
    """Một chuyến giả: hong = danh sách lý do thất bại (rỗng là đạt)."""
    return dict(viec(pp, "P5", 7.0, seed, ban=ban), that_bai=bool(hong), ly_do=list(hong), hoan_thanh=not hong, **kw)


def _tap(hong_khi, seed=1, pp="B1"):
    """Chuyến gốc hỏng vì độ cao; hong_khi: {bản giới hạn: lý do còn hỏng}, bản nào không ghi thì đạt."""
    return th.Tap([_chuyen(th.DU, ["độ cao"], seed, pp)] + [_chuyen(b, hong_khi.get(b, []), seed, pp) for b in list(BAN)[1:]])


@pytest.mark.parametrize("hong_khi, mong", [
    ({b: ["độ cao"] for b in RIENG if b != "bỏ trần ga"}, "trần ga"),
    ({**{b: ["độ cao"] for b in RIENG if b != "bỏ trần ga"}, "bỏ hết": ["góc tấn"]}, "trần ga"),          # bỏ hết hỏng kiểu khác không làm mất nguyên nhân
    ({b: ["độ cao"] for b in RIENG if b != "bỏ tốc độ ga"}, "tốc độ ga"),
    ({b: ["độ cao"] for b in RIENG if b not in ("bỏ trần ga", "bỏ giới hạn nguồn")}, th.VAI),
    ({b: ["độ cao"] for b in RIENG}, th.NHIEU),
    ({**{b: ["độ cao"] for b in RIENG}, th.BA: ["độ cao"]}, th.NHIEU),                                     # chỉ bản bỏ hết là đạt
    ({b: ["độ cao"] for b in list(BAN)[1:]}, th.CU),
    ({**{b: ["độ cao"] for b in list(BAN)[1:]}, "bỏ hết": ["góc tấn"]}, th.KHAC),
])
def test_nguyen_nhan(hong_khi, mong):
    t = _tap(hong_khi)
    assert t.nguyen_nhan(t.hong[0]) == mong and mong in th.MAU_NN


def test_dem_dieu_kien_khong_dem_trung_phuong_phap():
    """Bốn phương pháp cùng hỏng ở một điều kiện gió là một điều kiện, không phải bốn."""
    R = []
    for pp in ("B1", "B3", "B2", "B4a"):
        R += _tap({}, 1, pp).tra.values()
    R += _tap({}, 2, "B1").tra.values()
    t = th.Tap(R)
    assert len(t.hong) == 5 and t.dieu_kien() == 2 and t.chuoi_gio() == 2


def test_khoang_tin_cay():
    """0 % và 100 % phải có khoảng khác rỗng; ở giữa thì khoảng chứa tỉ lệ đo."""
    lam = lambda f: th.Tap([_chuyen(th.DU, ["độ cao"] if f(s) else [], s) for s in range(1, 21)])
    assert np.allclose(th.khoang_tin_cay(lam(lambda s: False)), (0.0, 0.0, 16.84), atol=0.01)
    assert np.allclose(th.khoang_tin_cay(lam(lambda s: True)), (100.0, 83.16, 100.0), atol=0.01)
    p, a, b = th.khoang_tin_cay(lam(lambda s: s <= 6))
    assert p == 30.0 and 5.0 < a < 20.0 and 40.0 < b < 60.0
    d, a, b = th.hieu_ghep_cap(lam(lambda s: s <= 6), lam(lambda s: s <= 6))
    assert d == 0.0 and np.allclose((a, b), (-16.84, 16.84), atol=0.01)                                    # giống nhau ở 20 chuỗi gió không có nghĩa là chắc chắn bằng nhau
    d, a, b = th.hieu_ghep_cap(lam(lambda s: s <= 10), lam(lambda s: s <= 4))
    assert d == 30.0 and 5.0 < a < 20.0 and 40.0 < b < 60.0


def test_muc_kho_p5():
    """So với số tính tay (docs/KE_HOACH.md mục 3): R = 140 m cần nghiêng 22,8° khi lặng gió và 40,1° ở gió 10 m/s; leo × 2 ở gió 7 m/s quá khả năng leo."""
    p = lambda k, h, w: th.do_kho(tao_duong_bay("P5", k_R=k, k_h=h), w)              # (nghiêng, leo, hạ, cánh lái)
    a, b = p(1.0, 1.0, 0.0), p(1.0, 1.0, 10.0)
    assert abs(a[0] - 22.8) < 0.2 and abs(b[0] - 40.1) < 0.3 and th.qua_suc(*a) == [] and th.qua_suc(*b) == []
    assert "nghiêng" in th.qua_suc(*p(0.6, 1.0, 10.0)) and th.qua_suc(*p(1.0, 2.0, 7.0)) == ["leo"]


def test_nam_phuong_phap_cung_hong():
    """Bốn điều kiện: cả năm cùng hỏng (chênh nhau 4 s), chỉ B4b đạt, chỉ B4b hỏng, không phương pháp nào hỏng."""
    R = []
    for s, hong in ((1, set(th.PP)), (2, set(th.PP) - {"B4b"}), (3, {"B4b"}), (4, set())):
        R += [dict(viec(p, "P5", 7.0, s, k_h=2.5), that_bai=p in hong, ly_do=["độ cao"] if p in hong else [], hoan_thanh=True, t_hong=40.0 + i if p in hong else None) for i, p in enumerate(th.PP)]
    md = []
    th.phan_cung_hong(md, th.Tap(R))
    assert sum(d.endswith("| 1 | 1 | 0 | 0 | 1 | 1 | 2 | 1 | 1 |") for d in md) == 2 and "4,0 s trên 1 điều kiện, từ 1 chuỗi gió" in md[-2], md


def test_ban_gioi_han_chi_doi_dung_khoa():
    """Mỗi bản đối chứng chỉ đổi đúng giới hạn đã nêu; không bản nào đổi trễ servo hay ắc quy lúc đầu."""
    khoa = {b: set(ov) for b, (ov, _) in BAN.items()}
    assert khoa["bỏ trần ga"] == {"actuators.throttle_max"} and khoa["bỏ tốc độ ga"] == {"actuators.throttle_slew"}
    assert khoa["bỏ giới hạn cánh lái"] == {"actuators.delta_max_deg", "actuators.rate_max_deg_s"}
    assert khoa["bỏ hết"] == set().union(*khoa.values()) and khoa["đủ giới hạn"] == khoa["bỏ giới hạn nguồn"] == set()
    assert [b for b, (_, nguon) in BAN.items() if nguon] == ["bỏ giới hạn nguồn", "bỏ ga, tốc độ ga, nguồn", "bỏ hết"]
    assert all(BAN[b] == NGAN[b] for b in NGAN)


def test_doc_chan_tham_so_cu_va_chuyen_trung(tmp_path, monkeypatch):
    """File bay bằng tham số khác hiện tại, hoặc một chuyến nằm ở hai file, thì phải dừng chứ không gộp lặng lẽ."""
    monkeypatch.setattr(th, "RA", str(tmp_path))
    ghi = lambda ten, ts, R: (tmp_path / f"{ten}.json").write_text(json.dumps(dict(commit="a" * 40, ma_code="x", thu_vien={}, tham_so_chung=ts, chuyen=R)), encoding="utf-8")
    ghi("P5_a", th.THAM_SO, [_chuyen(th.DU, [])])
    assert len(th.doc("P5_*")[0]) == 1
    ghi("P5_b", th.THAM_SO, [_chuyen(th.DU, [])])
    with pytest.raises(SystemExit, match="trùng"):
        th.doc("P5_*")
    ghi("P5_b", {**th.THAM_SO, "B1": {"L1": -1.0}}, [_chuyen(th.DU, [], 2)])
    with pytest.raises(SystemExit, match="tham số"):
        th.doc("P5_*")


def test_bao_cao_day_du_tu_so_lieu_gia(tmp_path, monkeypatch):
    """Dựng đủ mọi file JSON bằng số giả rồi viết báo cáo và bốn hình: mọi bảng phải ra được, và thiếu một ô thì phải dừng."""
    import itertools
    ra = tmp_path / "results" / "so_sanh"
    ra.mkdir(parents=True)
    monkeypatch.setattr(th, "RA", str(ra))
    monkeypatch.setattr(th, "ROOT", str(tmp_path))
    ts = {p: {ten: gt[2]} for p, (ten, gt) in th.CHINH.items()}
    monkeypatch.setattr(th, "THAM_SO", ts)
    rng = np.random.default_rng(0)

    def bay(v, hong):
        ld = ["độ cao"] if rng.random() < 0.7 else ["lệch ngang", "góc tấn"]
        cham = {g: float(rng.random()) for g in ("cánh lái độ cao", "trần ga", "nguồn cắt ga")}
        return dict(v, that_bai=hong, ly_do=ld if hong else [], hoan_thanh=not hong, hoan_thanh_pct=50.0 if hong else 100.0, s_hong=900.0 if hong else None, t_hong=40.0 if hong else None, lech_rms=float(rng.random()),
                    lech_p95=1.0, lech_max=5.0, eh_max=4.0, va_min=22.5, t_va_thap=0.0, t_cham_truoc_hong=cham, hong_datasheet=[], giai={})

    def ghi(ten, V, hai_chieu=False, p_hong=0.3):
        R = [bay(v, bool(rng.random() < p_hong)) for v in V]
        R += [bay(dict({k: r[k] for k in V[0]}, ban=b), bool(rng.random() < 0.4)) for r in R if r["that_bai"] or (hai_chieu and th.la_hai_chieu(r)) for b in list(BAN)[1:]]
        (ra / f"{ten}.json").write_text(json.dumps(dict(commit="b" * 40, ma_code="x", thu_vien={"numpy": "2"}, tham_so_chung=ts, chuyen=R)), encoding="utf-8")
    for p, (ten, gt) in th.CHINH.items():                           # giá trị giữa dải không hỏng chuyến nào nên phải được chọn
        for g in gt:
            ghi(f"chinh_{p}_{g}", [viec(p, "P5", w, s, k_R=k, k_h=h, tham_so={ten: g}) for k, h, w in th.O_CHINH for s in th.HAT_CHINH], p_hong=0.0 if g == gt[2] else 0.9)
        ghi(f"P5_{p}", [viec(p, "P5", w, s, k_R=k, k_h=h) for k, h in th.O_P5 for w in th.GIO for s in th.HAT_P5], True)
        ghi(f"dai_{p}", [viec(p, d, w, s) for d in ("P1", "P2", "P3", "P4") for w in th.GIO for s in th.HAT_DAI]
            + [viec(p, d, 4.0, s, bo="B", soc=q) for d in ("P1", "P2", "P3", "P4") for q in th.SOC_B for s in th.HAT_DAI])
        ghi(f"do_ben_{p}", [viec(p, "P5", w, s, k_R=k, k_h=h, **kw) for kw in (dict(khung=8.0), dict(vong_doc="BM_re"))[:1 if p == "B4b" else 2] for k, h, w in th.O_CHINH for s in th.HAT_BEN])
    t = np.arange(0.0, 60.0, 0.2)
    so = {k: (50.0 + t).tolist() for k in ("pn", "pe", "h", "h_c", "ga", "de", "phi", "Va")}
    (ra / "vet_bay.json").write_text(json.dumps(dict(k_R=1.0, k_h=3.0, gio=10.0, seed=7, so_dieu_kien=3, dt=0.2, chuyen=[
        dict(pp=p, ban=b, that_bai=b == th.DU, t_hong=30.0 if b == th.DU else None, eh_max=30.0, so=so) for p in th.PP for b in (th.DU, "bỏ trần ga")])), encoding="utf-8")
    th.tong_hop()
    t = (tmp_path / "results" / "so_sanh_phuong_phap.md").read_text(encoding="utf-8")
    assert all(x in t for x in ("## 2.", "## 3.", "## 4.", "## 5c.", "## 6.", "## 7.", "ô không dùng để chỉnh", "## Tái lập")) and "nan" not in t
    dong = [d for d in t.split("\n") if d.startswith("|")]
    for a, b in itertools.pairwise(dong):                          # mọi bảng có số cột nhất quán với hàng gạch ngang của nó
        if set(b) <= set("|-"):
            assert a.count("|") == b.count("|"), a
    assert all((tmp_path / "results" / f"so_sanh_{x}.png").stat().st_size > 10_000 for x in ("do_kho", "doi_chung", "vi_du", "duong_bay"))
    f = ra / "P5_B2.json"                                           # một file bay bằng bản code khác thì phải dừng, thiếu file cũng vậy
    f.write_text(f.read_text(encoding="utf-8").replace('"ma_code": "x"', '"ma_code": "y"'), encoding="utf-8")
    with pytest.raises(SystemExit, match="bản code khác nhau"):
        th.tong_hop()
    f.unlink()
    with pytest.raises(SystemExit, match="P5: thiếu"):
        th.tong_hop()


@pytest.mark.parametrize("ten, chon", [("P5_B1_1.0_1.0", 0), ("P5_B4a_0.8_1.0", 1), ("P5_B4b_0.8_1.0_7", 2)])
def test_so_lieu_da_luu_con_khop_code(ten, chon):
    """Bay lại một chuyến đã lưu ở results/so_sanh/ và so với số đã lưu. Trượt nghĩa là code bay đã đổi mà chưa chạy lại số liệu so sánh."""
    from scripts.so_sanh_phuong_phap import RA, bay
    f = os.path.join(RA, ten + ".json")
    if not os.path.exists(f):
        pytest.skip("chưa có số liệu")
    r = [x for x in json.load(open(f, encoding="utf-8"))["chuyen"] if x["ban"] == th.DU][chon]
    k = bay({x: r[x] for x in viec("B1", "P5", 0.0, 1)})
    assert k["that_bai"] == r["that_bai"] and k["hoan_thanh"] == r["hoan_thanh"], (k["ly_do"], r["ly_do"])
    assert abs(k["lech_rms"] - r["lech_rms"]) < 0.05 and abs(k["eh_max"] - r["eh_max"]) < 0.3, (k["lech_rms"], r["lech_rms"], k["eh_max"], r["eh_max"])
