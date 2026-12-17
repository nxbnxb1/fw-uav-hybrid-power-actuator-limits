"""Kiểm tra tự động cho khung so sánh ý tưởng (y_tuong/, sim/so_sanh.py) và thông tin tái lập (sim/tai_lap.py).
Chạy:  python tests/test_y_tuong.py   (hoặc  pytest tests/)"""
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import y_tuong
from sim import kich_ban
from sim.gio import Gio
from sim.so_sanh import holm, ghep_cap, ket_luan_chung
from sim.tai_lap import dong_md, bo_dong_tai_lap, DAU_TL


def test_holm():
    """Ví dụ tính tay: p = (0,01; 0,04; 0,03) -> Holm (0,03; 0,06; 0,06)."""
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    assert np.allclose(holm([0.5, 0.9]), [1.0, 1.0])


def test_ghep_cap_phat_hien_dung_huong():
    """20 cặp: chỉ tiêu A của biến thể lớn hơn mốc 1 ở mọi cặp (nhỏ hơn là tốt -> xấu hơn), B nhỏ hơn 1 (tốt hơn),
    C giống hệt (chưa khác rõ), D không xếp hạng."""
    rng = np.random.default_rng(0)
    moc, bt = [], []
    for _ in range(20):
        a, b, c, d = rng.normal(size=4) * 5 + 50
        moc.append({"A": a, "B": b, "C": c, "D": d})
        bt.append({"A": a + 1.0, "B": b - 1.0, "C": c, "D": d + 3.0})
    hang = {r["chi_tieu"]: r for r in ghep_cap(moc, bt, [True] * 20, huong={"A": -1, "B": -1, "C": -1})}
    assert hang["A"]["ket_luan"] == "xấu hơn" and hang["A"]["xau"] == 20
    assert hang["B"]["ket_luan"] == "tốt hơn" and hang["B"]["tot"] == 20
    assert hang["C"]["ket_luan"] == "chưa khác rõ" and hang["C"]["bang"] == 20
    assert hang["D"]["ket_luan"] == "không xếp hạng"
    assert ket_luan_chung(list(hang.values()))[0] == "đánh đổi"


def test_ghep_cap_bo_cap_khong_hop_le():
    moc = [{"A": 1.0}] * 4
    bt = [{"A": 2.0}, {"A": 2.0}, {"A": 2.0}, {"A": 100.0}]
    r = ghep_cap(moc, bt, [True, True, True, False], huong={"A": -1})[0]
    assert r["n"] == 3 and r["d_max"] == 1.0


def test_moi_y_tuong_chay_duoc():
    """Mọi file trong y_tuong/ có đủ TEN, MO_TA, NGUON, chay; chạy 3 s với gió ra log đủ khóa để tính chỉ tiêu."""
    warnings.simplefilter("ignore")
    ds = y_tuong.danh_sach()
    assert "doi_chung_wn15" in ds and "_mau" not in ds
    for ten in ds + ["_mau"]:
        m = y_tuong.nap(ten)
        L, info = m.chay(Gio("mil_vua", Tend=3.0, dt=0.01, seed=1), y_tuong.LENH, 3.0, 0.01)
        assert set(kich_ban.KEYS) <= set(L), ten
        assert len(L["t"]) == 300 and info["t_hong"] is None, ten
        kich_ban.chi_tieu(L, info)
    L, _ = y_tuong.bo_moc(Gio("khong", Tend=3.0), Tend=3.0)
    assert len(L["t"]) == 300


def test_dong_tai_lap():
    """Dòng commit/thời điểm có dấu tl và bị bỏ khi so; dòng seed, phiên bản thì không."""
    d = dong_md(seeds=[1, 2])
    co_dau = [l for l in d if DAU_TL in l]
    assert len(co_dau) == 2 and any("commit" in l for l in co_dau)
    assert any("Seed chuỗi gió: 1, 2" in l and DAU_TL not in l for l in d)
    a = "x\n- Code: commit abc " + DAU_TL + "\ny"
    b = "x\n- Code: commit def " + DAU_TL + "\ny"
    assert bo_dong_tai_lap(a) == bo_dong_tai_lap(b) and bo_dong_tai_lap(a) != bo_dong_tai_lap(a + "1")


if __name__ == "__main__":
    for ten, f in list(globals().items()):
        if ten.startswith("test_"):
            f()
            print(ten, "đạt")
