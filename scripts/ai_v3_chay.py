"""Đường ống hoàn chỉnh AI Vòng 3: kịch bản đa cơ động (leo/hạ + đổi tốc độ + 2 góc liên tiếp).

Hoàn thiện mục 2 "Chuẩn bị làm tiếp" của docs/bao_cao/2026-12-19.md và docs/AI_DU_DOAN.md mục 7:
    1. Sinh dữ liệu N = 240 mẫu ngẫu nhiên (seed SEED_DATA = 300, max_workers = 2) trên mô hình đầy đủ
       HybridUAV(gioi_han_nguon=True) với sim/re_goc_v3.py; kiểm tra giới hạn datasheet (sim/kiem_gioi_han.py);
       lưu data/ai/da_co_dong_v3.npz và data/ai/da_co_dong_v3.md.
    2. Tách 70/15/15 (seed 0), huấn luyện MLP 2 lớp ẩn × 32 ReLU bằng partial_fit với tiêu chí dừng sớm y hệt
       scripts/ai_huan_luyen.py (kiên nhẫn 50 vòng, ngưỡng 1e-4), đối chứng với hồi quy logistic tuyến tính, bậc hai
       và luật chỉ theo φ_eq; lưu results/ai/v3/mo_hinh.json, huan_luyen.md, duong_hoc.png.
    3. Ablation có / không có AI Vòng 3 trên 24 kịch bản thử độc lập (seed 930001, 930002, không xuất hiện khi huấn
       luyện): so sánh gap (không bo), hang_so (φ cố định tốt nhất trên tập huấn luyện) và ai_v3 (chọn φ_eq theo ngưỡng
       xác suất khó P_SAO + dự phòng), kiểm định Wilcoxon + Holm + kiểm định dấu + kiểm 0 HỎNG datasheet;
       lưu results/ai/v3/so_sanh.md và results/ai/v3/vet_bay.png.

Cách chạy:
    python scripts/ai_v3_chay.py                   # sinh dữ liệu + huấn luyện + so sánh ablation
    python scripts/ai_v3_chay.py --chi-huan-luyen  # bỏ qua sinh dữ liệu, huấn luyện lại & so sánh từ .npz sẵn có
"""
import argparse
import copy
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from scipy.stats import binomtest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from scripts import kieu_hinh
from sim.ai_du_doan import MoHinh, P_SAO, luu
from sim.gio import Gio
from sim.re_goc import CUA_SO, E_MAX, H_MAX, T_GH, R_tu_phi
from sim.re_goc_v3 import (
    DuongBo2Goc,
    L_GIUA_MD,
    L_TRUOC,
    T_BD_MIN,
    T_PWR,
    TOC_DO_HA,
    TOC_DO_LEO,
    chay_v3,
    tend_v3,
)
from sim.so_sanh import ghep_cap
from sim.tai_lap import dong_md

# --- Đường dẫn đầu ra -------------------------------------------------------------------------------------------------
DATA_NPZ = os.path.join(ROOT, "data", "ai", "da_co_dong_v3.npz")
DATA_MD = os.path.join(ROOT, "data", "ai", "da_co_dong_v3.md")
OUT_V3 = os.path.join(ROOT, "results", "ai", "v3")
MO_HINH_V3 = os.path.join(OUT_V3, "mo_hinh.json")

# --- Hằng số và SIÊU THAM SỐ ------------------------------------------------------------------------------------------
N_MAU = 240
SEED_DATA = 300
MAX_WORKERS = 2   # giới hạn số tiến trình song song để chạy ổn định, không quá tải CPU
MUC_GIO = ["khong", "bm_nhe", "mil_vua"]

# Đặc trưng đầu vào của mô hình AI Vòng 3 (8 chiều)
COT = ["V0", "dV", "dh", "dchi1", "dchi2", "phi_eq", "sigma_u", "sigma_w"]
SO_DO = [
    "kho", "mat_kiem_soat", "hong_datasheet",
    "kho_canh_lai", "kho_nguon", "kho_duong", "kho_do_cao",
    "t_gh_tong", "t_gh_a", "t_toc_a", "t_gh_e",
    "t_ga_cat", "e_duong", "dh_err", "lech_ngoai", "cat_trong",
    "phi_max", "soc_min", "v_sc_min",
]

# Huấn luyện (y hệt scripts/ai_huan_luyen.py)
TACH, SEED_MLP = 0, 0
KIEN_NHAN, NGUONG, MAX_VONG = 50, 1e-4, 3000

# Lưới ứng viên φ_eq trong miền huấn luyện [10, 42]°: SIÊU THAM SỐ bước lưới [1.0, 2.5]°, chọn 2.0° (17 mức)
LUOI_PHI_V3 = np.arange(42.0, 9.99, -2.0)

# 24 kịch bản thử độc lập (4 chế độ đa cơ động × 3 mức gió × 2 seed chưa xuất hiện trong tập dữ liệu < 900000)
SEEDS_THU = [930001, 930002]
CHE_DO_THU = [
    # (tên ngắn, mô tả, V0, dV, dh, dchi1, dchi2)
    ("ha_giam_toc", "Hạ 25 m + giảm tốc 1 m/s (90°→75°)", 25.5, -1.0, -25.0, 90.0, 75.0),
    ("bang_tang_nhe", "Bay bằng + tăng tốc 1,5 m/s (75°→60°)", 25.0, 1.5, 0.0, 75.0, 60.0),
    ("leo_giu_toc", "Leo 40 m + giữ tốc (80°→60°)", 26.5, 0.0, 40.0, 80.0, 60.0),
    ("leo_tang_toc", "Leo 50 m + tăng tốc 2 m/s (95°→70°)", 27.0, 2.0, 50.0, 95.0, 70.0),
]
KICH_BAN_THU = [
    (ten, mo_ta, V0, dV, dh, c1, c2, muc, seed, i % 2 == 0, i % 2 != 0)
    for i, ((ten, mo_ta, V0, dV, dh, c1, c2), muc, seed) in enumerate(
        (cd, m, s) for cd in CHE_DO_THU for m in MUC_GIO for s in SEEDS_THU
    )
]

CACH = ["gap", "hang_so", "ai_v3"]
TEN_CACH = {
    "gap": "không AI, góc gấp",
    "hang_so": "không AI, φ cố định",
    "ai_v3": "AI Vòng 3 (ngưỡng + dự phòng)",
}
CHI_TIEU = {
    "khó Vòng 3 (0/1)": -1,
    "chạm giới hạn cánh lái (s)": -1,
    "ga bị nguồn cắt (s)": -1,
    "lệch đường bo lớn nhất (m)": -1,
    "lệch độ cao so với lệnh dốc (m)": -1,
    "lệch ra ngoài góc lớn nhất (m)": -1,
    "cắt vào trong góc lớn nhất (m)": -1,
}
NHI_PHAN = ("khó Vòng 3 (0/1)",)


def sigma_muc(muc):
    g = Gio(muc, Tend=1.0, dt=0.01, seed=0)
    return float(g.sigma[0]), float(g.sigma[2])


def tach(n, seed=TACH):
    """Tách 70 % huấn luyện, 15 % kiểm định, 15 % thử (y hệt scripts/ai_huan_luyen.py)."""
    p = np.random.default_rng(seed).permutation(n)
    a, b = int(0.70 * n), int(0.85 * n)
    return p[:a], p[a:b], p[b:]


# ======================================================================================================================
# 1. SINH DỮ LIỆU ĐA CƠ ĐỘNG VÒNG 3
# ======================================================================================================================
def lay_dieu_kien_v3(n=N_MAU, seed=SEED_DATA):
    """Lấy ngẫu nhiên n bộ điều kiện đa cơ động với seed cố định (seed gió < 900000 để rời với tập thử ablation)."""
    rng = np.random.default_rng(seed)
    dk = []
    for _ in range(n):
        V0 = float(rng.uniform(24.0, 28.0))
        dV = float(rng.uniform(-1.5, 3.5))
        dh = float(rng.uniform(-30.0, 60.0))
        dchi1 = float(rng.uniform(45.0, 110.0))
        dchi2 = float(rng.uniform(30.0, 90.0))
        phi_eq = float(rng.uniform(10.0, 42.0))
        muc = MUC_GIO[int(rng.integers(len(MUC_GIO)))]
        seed_gio = int(rng.integers(1, 900_000))
        trai1 = bool(rng.integers(2))
        trai2 = not trai1
        dk.append((V0, dV, dh, dchi1, dchi2, phi_eq, muc, seed_gio, trai1, trai2))
    return dk


def _chay_mot_mau(dk):
    V0, dV, dh, dchi1, dchi2, phi_eq, muc, seed_gio, trai1, trai2 = dk
    warnings.simplefilter("ignore")
    k = chay_v3(V0, dV, dh, dchi1, dchi2, phi_eq, muc_gio=muc, seed=seed_gio, trai1=trai1, trai2=trai2)
    return [float(k[s]) for s in SO_DO]


def sinh_du_lieu(n=N_MAU):
    print(f"[1/3] Sinh {n} mẫu dữ liệu đa cơ động Vòng 3 (SEED_DATA={SEED_DATA}, max_workers={MAX_WORKERS})...",
          flush=True)
    dk = lay_dieu_kien_v3(n, SEED_DATA)
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        kq = list(ex.map(_chay_mot_mau, dk, chunksize=4))

    sg = {m: sigma_muc(m) for m in MUC_GIO}
    X = np.array([[V0, dV, dh, c1, c2, phi, *sg[muc]] for V0, dV, dh, c1, c2, phi, muc, _, _, _ in dk], float)
    Y = np.array(kq, float)

    os.makedirs(os.path.dirname(DATA_NPZ), exist_ok=True)
    np.savez_compressed(
        DATA_NPZ,
        X=X,
        cot=np.array(COT),
        so_do=Y,
        ten_so_do=np.array(SO_DO),
        muc_gio=np.array([d[6] for d in dk]),
        seed=np.array([d[7] for d in dk]),
        trai1=np.array([d[8] for d in dk]),
        trai2=np.array([d[9] for d in dk]),
    )

    idx = {s: SO_DO.index(s) for s in SO_DO}
    kho = Y[:, idx["kho"]].astype(bool)
    mks = int(Y[:, idx["mat_kiem_soat"]].sum())
    hong = int(Y[:, idx["hong_datasheet"]].sum())
    k_cl = Y[:, idx["kho_canh_lai"]].astype(bool)
    k_pwr = Y[:, idx["kho_nguon"]].astype(bool)
    k_dg = Y[:, idx["kho_duong"]].astype(bool)
    k_h = Y[:, idx["kho_do_cao"]].astype(bool)
    t_pwr = Y[:, idx["t_ga_cat"]]
    chi_nguon = k_pwr & ~k_cl & ~k_dg & ~k_h

    md = [
        "# Dữ liệu đa cơ động Vòng 3 cho mô hình AI (tạo bởi scripts/ai_v3_chay.py)",
        "",
        f"{n} mẫu mô phỏng mô hình đầy đủ `HybridUAV(gioi_han_nguon=True)` qua kịch bản đa cơ động "
        "(`sim/re_goc_v3.py`): 2 góc rẽ chữ S liên tiếp (`w0 → w1 → w2 → w3`, khoảng thẳng giữa hai cung "
        f"`L_giua = {L_GIUA_MD:g} m`), kết hợp thay đổi độ cao bằng lệnh dốc `±{TOC_DO_LEO:g} m/s` và thay đổi tốc độ "
        "bắt đầu trước góc 1. Bộ lái tự động mốc `APDanDuong` tính hệ số tại `V_THIET_KE = 25 m/s`.",
        "",
        "## Miền lấy mẫu và tiêu chí nhãn \"khó Vòng 3\"",
        "",
        "- Miền lấy mẫu đều độc lập (`SEED_DATA = 300`): `V0 ∈ [24, 28] m/s`, `ΔV ∈ [-1,5; +3,5] m/s`, "
        "`Δh ∈ [-30, +60] m`, `Δχ1 ∈ [45, 110]°`, `Δχ2 ∈ [30, 90]°`, `φ_eq ∈ [10, 42]°`, 3 mức gió "
        "`{khong, bm_nhe, mil_vua}` với chuỗi gió riêng cho từng mẫu.",
        f"- **Nhãn `kho`** (đồng thời bốn nhóm ràng buộc): chạm giới hạn cánh lái (`sat_a`, `rate_a`, `sat_e`) > "
        f"{T_GH:g} s (SIÊU THAM SỐ `[0,05; 0,2] s`), HOẶC ga bị nguồn cắt (`pwr_lim`) > {T_PWR:g} s "
        "(SIÊU THAM SỐ `[1,0; 4,0] s`), HOẶC lệch đường bo > "
        f"{E_MAX:g} m (SIÊU THAM SỐ `[5; 15] m`), HOẶC lệch độ cao so với lệnh dốc > {H_MAX:g} m "
        "(SIÊU THAM SỐ `[5; 15] m`), HOẶC mất kiểm soát / HỎNG theo giới hạn datasheet (`sim/kiem_gioi_han.py`).",
        "",
        "## Tổng hợp nhãn và kiểm tra giới hạn datasheet",
        "",
        f"- **Số mẫu HỎNG theo giới hạn datasheet: {hong}/{n}**",
        f"- Số mẫu mất kiểm soát (`|θ| > 80°`): {mks}/{n}",
        f"- Tỉ lệ khó Vòng 3: **{kho.mean() * 100:.1f} %** ({int(kho.sum())}/{n})",
        f"- Phân rã theo điều kiện vi phạm (một mẫu có thể vi phạm nhiều điều kiện cùng lúc):",
        f"  - Chạm giới hạn cánh lái (> {T_GH:g} s): {int(k_cl.sum())}/{n} ({k_cl.mean() * 100:.1f} %)",
        f"  - Ga bị nguồn cắt (> {T_PWR:g} s): **{int(k_pwr.sum())}/{n} ({k_pwr.mean() * 100:.1f} %)** "
        f"(trong đó {int(chi_nguon.sum())} mẫu khó **duy nhất** do giới hạn nguồn)",
        f"  - Lệch đường bo (> {E_MAX:g} m): {int(k_dg.sum())}/{n} ({k_dg.mean() * 100:.1f} %)",
        f"  - Lệch độ cao so với lệnh dốc (> {H_MAX:g} m): {int(k_h.sum())}/{n} ({k_h.mean() * 100:.1f} %)",
        f"- Thời gian ga bị nguồn cắt (`t_ga_cat`): trung bình {t_pwr.mean():.2f} s, lớn nhất {t_pwr.max():.2f} s.",
        "",
        "## Theo mức gió",
        "",
        "| Mức gió | Số mẫu | Tỉ lệ khó | Khó do nguồn (> 2 s) | Ga bị nguồn cắt TB (s) |",
        "|---|---|---|---|---|",
    ]
    muc_arr = np.array([d[6] for d in dk])
    for m in MUC_GIO:
        s = muc_arr == m
        md.append(f"| {m} | {int(s.sum())} | {kho[s].mean() * 100:.1f} % | {k_pwr[s].mean() * 100:.1f} % | "
                  f"{t_pwr[s].mean():.2f} |")

    md += [
        "",
        "## Theo góc nghiêng tương đương `φ_eq`",
        "",
        "| `φ_eq` (độ) | Số mẫu | Tỉ lệ khó | Khó do cánh lái | Khó do nguồn (> 2 s) |",
        "|---|---|---|---|---|",
    ]
    for a in range(10, 42, 4):
        b = a + 4
        s = (X[:, 5] >= a) & (X[:, 5] < b + (1e-9 if b == 42 else 0.0))
        if s.any():
            md.append(f"| {a}–{b} | {int(s.sum())} | {kho[s].mean() * 100:.1f} % | "
                      f"{k_cl[s].mean() * 100:.1f} % | {k_pwr[s].mean() * 100:.1f} % |")

    md += [
        "",
        "## Theo chế độ thay đổi độ cao `Δh`",
        "",
        "| Nhóm `Δh` (m) | Số mẫu | Tỉ lệ khó | Khó do nguồn (> 2 s) | Ga bị nguồn cắt TB (s) |",
        "|---|---|---|---|---|",
    ]
    for ten_nh, s in [
        ("Hạ (`Δh < 0`)", X[:, 2] < 0.0),
        ("Leo vừa (`0 ≤ Δh < 30`)", (X[:, 2] >= 0.0) & (X[:, 2] < 30.0)),
        ("Leo cao (`30 ≤ Δh ≤ 60`)", X[:, 2] >= 30.0),
    ]:
        if s.any():
            md.append(f"| {ten_nh} | {int(s.sum())} | {kho[s].mean() * 100:.1f} % | "
                      f"{k_pwr[s].mean() * 100:.1f} % | {t_pwr[s].mean():.2f} |")

    md += dong_md(
        seeds=[SEED_DATA],
        them=[
            f"Seed bộ lấy mẫu điều kiện: {SEED_DATA}; seed chuỗi gió từng mẫu lưu trong {os.path.basename(DATA_NPZ)}",
            f"Siêu tham số nhãn: T_GH = {T_GH:g} s, T_PWR = {T_PWR:g} s, E_MAX = {E_MAX:g} m, H_MAX = {H_MAX:g} m, "
            f"L_giua = {L_GIUA_MD:g} m, tốc độ dốc ±{TOC_DO_LEO:g} m/s",
        ],
    )
    with open(DATA_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"Đã lưu {DATA_NPZ} và {DATA_MD} (khó: {int(kho.sum())}/{n}, HỎNG datasheet: {hong}/{n}).", flush=True)


# ======================================================================================================================
# 2. HUẤN LUYỆN MÔ HÌNH AI VÒNG 3 & ĐỐI CHỨNG
# ======================================================================================================================
def danh_gia(y, p):
    p = np.clip(p, 1e-7, 1.0 - 1e-7)
    auc = float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else float("nan")
    return dict(
        log_loss=float(log_loss(y, p, labels=[0, 1])),
        brier=float(brier_score_loss(y, p)),
        auc=auc,
        dung=float(np.mean((p > 0.5) == y)),
    )


def huan_luyen():
    print("[2/3] Huấn luyện mô hình AI Vòng 3 (MLP 32×32, partial_fit) và các mô hình đối chứng...", flush=True)
    warnings.simplefilter("ignore")
    d = np.load(DATA_NPZ)
    X = d["X"]
    cot = [str(c) for c in d["cot"]]
    ten_so_do = [str(t) for t in d["ten_so_do"]]
    y = d["so_do"][:, ten_so_do.index("kho")].astype(int)
    so_hong = int(d["so_do"][:, ten_so_do.index("hong_datasheet")].sum())

    itr, iva, ite = tach(len(y), seed=TACH)
    sc = StandardScaler().fit(X[itr])
    Ztr, Zva, Zte = sc.transform(X[itr]), sc.transform(X[iva]), sc.transform(X[ite])

    clf = MLPClassifier(
        hidden_layer_sizes=(32, 32),
        activation="relu",
        solver="adam",
        alpha=1e-3,
        batch_size=64,
        learning_rate_init=1e-3,
        random_state=SEED_MLP,
    )
    hist, tot, vong_tot, ko_giam, giu = [], np.inf, 0, 0, None
    for vong in range(1, MAX_VONG + 1):
        clf.partial_fit(Ztr, y[itr], classes=[0, 1])
        ltr = log_loss(y[itr], clf.predict_proba(Ztr)[:, 1], labels=[0, 1])
        lva = log_loss(y[iva], clf.predict_proba(Zva)[:, 1], labels=[0, 1])
        hist.append((vong, ltr, lva))
        if lva < tot - NGUONG:
            tot, vong_tot, ko_giam = lva, vong, 0
            giu = (copy.deepcopy(clf.coefs_), copy.deepcopy(clf.intercepts_))
        else:
            ko_giam += 1
        if ko_giam >= KIEN_NHAN:
            break

    clf.coefs_, clf.intercepts_ = giu
    hist = np.array(hist)
    os.makedirs(OUT_V3, exist_ok=True)
    luu(
        MO_HINH_V3,
        sc.mean_,
        sc.scale_,
        clf.coefs_,
        clf.intercepts_,
        cot,
        them=dict(
            vong_tot=int(vong_tot),
            vong_dung=int(hist[-1, 0]),
            nhan="kho_v3",
            log_loss_val_tot=float(tot),
            n_mau=int(len(y)),
            t_pwr=float(T_PWR),
        ),
    )
    mh = MoHinh.doc(MO_HINH_V3)
    assert np.allclose(mh.p_kho(X[ite]), clf.predict_proba(Zte)[:, 1], atol=1e-9), "Bản numpy lệch scikit-learn"

    # Đối chứng trên tập thử (chỉ dùng một lần)
    kq = {"MLP 32×32 (mô hình AI Vòng 3)": danh_gia(y[ite], mh.p_kho(X[ite]))}

    lr = LogisticRegression(max_iter=2000).fit(Ztr, y[itr])
    kq["Hồi quy logistic tuyến tính"] = danh_gia(y[ite], lr.predict_proba(Zte)[:, 1])

    pf = PolynomialFeatures(2, include_bias=False).fit(Ztr)
    lr2 = LogisticRegression(max_iter=5000).fit(pf.transform(Ztr), y[itr])
    kq["Hồi quy logistic bậc hai"] = danh_gia(y[ite], lr2.predict_proba(pf.transform(Zte))[:, 1])

    idx_phi = cot.index("phi_eq")
    bins = np.arange(10.0, 46.0, 4.0)
    mac_dinh = float(y[itr].mean())
    ti_le = []
    for a in bins[:-1]:
        s = (X[itr, idx_phi] >= a) & (X[itr, idx_phi] < a + 4.0 + (1e-9 if a + 4.0 >= 42.0 else 0.0))
        ti_le.append(float(y[itr][s].mean()) if s.any() else mac_dinh)
    p_phi = np.array([ti_le[min(max(int((v - 10.0) // 4.0), 0), len(ti_le) - 1)] for v in X[ite, idx_phi]])
    kq["Luật chỉ theo φ_eq (không AI)"] = danh_gia(y[ite], p_phi)

    md = [
        "# Huấn luyện mô hình AI Vòng 3: kịch bản đa cơ động (tạo bởi scripts/ai_v3_chay.py)",
        "",
        "Hoàn thiện Issue #1 mục 6 / [docs/AI_DU_DOAN.md](../../../docs/AI_DU_DOAN.md) mục 7. "
        "Dữ liệu: [data/ai/da_co_dong_v3.md](../../../data/ai/da_co_dong_v3.md). Nhãn học: **kho** (gồm cánh lái > 0,1 s, "
        f"ga bị nguồn cắt > {T_PWR:g} s, lệch đường bo > 10 m, lệch độ cao lệnh dốc > 10 m, mất kiểm soát/HỎNG datasheet).",
        "",
        f"- Dữ liệu: {len(y)} mẫu (HỎNG datasheet: {so_hong}/{len(y)}), tỉ lệ khó {y.mean() * 100:.1f} %. "
        f"Tách 70/15/15 (seed {TACH}): huấn luyện {len(itr)}, kiểm định {len(iva)}, thử {len(ite)}; ba tập rời nhau.",
        f"- Đặc trưng ({len(cot)} chiều): {', '.join(cot)} (chuẩn hóa `StandardScaler` theo tập huấn luyện).",
        "- Mô hình: MLP 2 lớp ẩn × 32 ReLU, Adam (`lr = 1e-3`), lô 64, phạt L2 `α = 1e-3`, seed 0 (`partial_fit`).",
        f"- **Tiêu chí dừng sớm** (y hệt `scripts/ai_huan_luyen.py`): dừng khi {KIEN_NHAN} vòng liên tiếp log-loss kiểm "
        f"định không giảm quá {NGUONG:g} so với giá trị tốt nhất (tối đa {MAX_VONG} vòng), lấy lại trọng số ở vòng tốt "
        f"nhất. **Dừng ở vòng {int(hist[-1, 0])}, tốt nhất ở vòng {vong_tot}** (log-loss kiểm định {tot:.4f}).",
        "- Kiểm tra nhất quán bản suy luận numpy thuần (`results/ai/v3/mo_hinh.json`) khớp `scikit-learn` sai số `< 1e-9`.",
        "- Đường học: [duong_hoc.png](duong_hoc.png).",
        "",
        "## Kết quả trên tập thử độc lập (dùng một lần, không dùng để chọn tham số)",
        "",
        "| Mô hình | log-loss | Brier | AUC | Tỉ lệ đúng (ngưỡng 0,5) |",
        "|---|---|---|---|---|",
    ]
    for ten_mh, v in kq.items():
        md.append(f"| {ten_mh} | {v['log_loss']:.3f} | {v['brier']:.3f} | {v['auc']:.3f} | {v['dung'] * 100:.1f} % |")
    md += [
        "",
        "Log-loss và Brier: nhỏ hơn là tốt. AUC: 0,5 là đoán ngẫu nhiên, 1,0 là phân biệt hoàn hảo.",
    ]
    md += dong_md(
        seeds=[TACH, SEED_MLP],
        them=[
            "Seed: tách dữ liệu (0), khởi tạo MLP (0)",
            "scikit-learn ghim ở requirements.txt",
        ],
    )
    with open(os.path.join(OUT_V3, "huan_luyen.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    plt = kieu_hinh.ap_dung()
    cuoi = int(hist[-1, 0])
    fig, ax = plt.subplots(figsize=(kieu_hinh.COT1, 2.1))               # cùng bố cục với đường học vòng 1, 2 (ai_huan_luyen.py)
    ax.plot(hist[:, 0], hist[:, 1], color=kieu_hinh.MAU[0], ls=kieu_hinh.NET[0], zorder=3, label="huấn luyện")
    ax.plot(hist[:, 0], hist[:, 2], color=kieu_hinh.MAU[1], ls=kieu_hinh.NET[1], zorder=3, label="kiểm định")
    ax.axvline(vong_tot, color=kieu_hinh.DEN, ls=(0, (4, 2)), lw=0.8, label=f"tốt nhất (vòng {vong_tot})")
    ax.axvline(cuoi, color=kieu_hinh.XAM, ls=(0, (1, 1.5)), lw=1.0, label=f"dừng sớm (vòng {cuoi})")
    ax.set_xscale("log")
    ax.set_xticks([v for v in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000) if v <= cuoi])
    ax.set_xlim(1, 1.15 * cuoi)
    ax.set_xlabel("Vòng huấn luyện")
    ax.set_ylabel("Log-loss")
    kieu_hinh.dau_phay(ax.xaxis, ax.yaxis)
    kieu_hinh.khung(fig.legend(*ax.get_legend_handles_labels(), ncol=2, loc="lower center", bbox_to_anchor=(0.512, 0.9)))
    kieu_hinh.luu(fig, os.path.join(OUT_V3, "duong_hoc.png"))
    print(f"Huấn luyện xong: dừng vòng {int(hist[-1, 0])}, tốt nhất vòng {vong_tot}, "
          f"MLP test AUC={kq['MLP 32×32 (mô hình AI Vòng 3)']['auc']:.3f}, "
          f"log-loss={kq['MLP 32×32 (mô hình AI Vòng 3)']['log_loss']:.3f}.", flush=True)
    return kq


# ======================================================================================================================
# 3. ABLATION CÓ / KHÔNG CÓ AI VÒNG 3 (24 KỊCH BẢN THỬ ĐỘC LẬP)
# ======================================================================================================================
def phi_hang_so_v3(data_path=DATA_NPZ):
    """φ_eq cố định tốt nhất không dùng AI, chỉnh hoàn toàn trên tập huấn luyện (itr của da_co_dong_v3.npz).

    Quy tắc (giống scripts/ai_so_sanh.py): chọn φ_eq lớn nhất trong LUOI_PHI_V3 có tỉ lệ khó (trong cửa sổ ±2,5°)
    < P_SAO; nếu không mức nào đạt dưới P_SAO thì lấy φ_eq có tỉ lệ khó nhỏ nhất.
    """
    d = np.load(data_path)
    X = d["X"]
    cot = [str(c) for c in d["cot"]]
    ten_so_do = [str(t) for t in d["ten_so_do"]]
    y = d["so_do"][:, ten_so_do.index("kho")]
    idx_phi = cot.index("phi_eq")
    itr = tach(len(y), seed=TACH)[0]

    ti_le = []
    for phi in LUOI_PHI_V3:
        s = np.abs(X[itr, idx_phi] - phi) <= 2.5
        ti_le.append(float(y[itr][s].mean()) if s.sum() >= 6 else np.inf)
        if ti_le[-1] < P_SAO:
            return float(phi), float(ti_le[-1])
    i = int(np.argmin(ti_le))
    return float(LUOI_PHI_V3[i]), float(ti_le[i])


def chon_phi_v3(mo_hinh, V0, dV, dh, dchi1, dchi2, sigma_u, sigma_w, du_phong, p_sao=P_SAO, luoi=LUOI_PHI_V3):
    """Chọn φ_eq [độ] lớn nhất trên lưới có P(khó Vòng 3) < p_sao; không mức nào đạt thì rơi về du_phong (φ cố định)."""
    luoi = np.asarray(luoi, float)
    n = len(luoi)
    X = np.column_stack([
        np.full(n, V0),
        np.full(n, dV),
        np.full(n, dh),
        np.full(n, dchi1),
        np.full(n, dchi2),
        luoi,
        np.full(n, sigma_u),
        np.full(n, sigma_w),
    ])
    p = mo_hinh.p_kho(X)
    ok = np.nonzero(p < p_sao)[0]
    if len(ok):
        return float(luoi[ok[0]]), float(p[ok[0]])
    X_dp = np.array([[V0, dV, dh, dchi1, dchi2, du_phong, sigma_u, sigma_w]], float)
    return float(du_phong), float(mo_hinh.p_kho(X_dp)[0])


def _ct_v3(k):
    return {
        "khó Vòng 3 (0/1)": float(k["kho"]),
        "chạm giới hạn cánh lái (s)": float(k["t_gh_tong"]),
        "ga bị nguồn cắt (s)": float(k["t_ga_cat"]),
        "lệch đường bo lớn nhất (m)": float(k["e_duong"]),
        "lệch độ cao so với lệnh dốc (m)": float(k["dh_err"]),
        "lệch ra ngoài góc lớn nhất (m)": float(k["lech_ngoai"]),
        "cắt vào trong góc lớn nhất (m)": float(k["cat_trong"]),
    }


def _chay_mot_kich_ban_ablation(viec):
    """Chạy cả 3 cách (gap, hang_so, ai_v3) trên CÙNG điểm góc (L1, L12), CÙNG t_bd, CÙNG k0 và CÙNG Tend
    (để chuỗi gió Dryden giống hệt ở cả 3 kênh u, v, w)."""
    kb, phi_cach = viec
    _, _, V0, dV, dh, c1, c2, muc, seed, trai1, trai2 = kb
    warnings.simplefilter("ignore")

    R_max = R_tu_phi(V0, float(LUOI_PHI_V3[-1]))
    d1_max = R_max * np.tan(np.radians(c1) / 2.0)
    d2_max = R_max * np.tan(np.radians(c2) / 2.0)
    L1 = float(d1_max + L_TRUOC)
    L12 = float(d1_max + d2_max + L_GIUA_MD)
    Tend = tend_v3(V0, dV, c1, c2, R_max, L1, L12, R_max=R_max)
    # Bắt đầu lệnh leo/hạ và đổi tốc độ trước góc 1, chung thời điểm cho cả 3 cách
    t_bd = max(T_BD_MIN, float((L1 - d1_max - 50.0) / V0))
    k0 = int(round(max(0.0, t_bd - 2.0) / 0.01))

    cache = {}
    for phi in set(phi_cach.values()):
        k = chay_v3(
            V0, dV, dh, c1, c2, phi,
            muc_gio=muc, seed=seed, trai1=trai1, trai2=trai2,
            L1=L1, L12=L12, Tend=Tend, t_bd=t_bd, k0=k0,
        )
        # Chỉ giữ gọn dữ liệu cần cho bảng và hình vẽ (tránh truyền mảng log khổng lồ qua pickle)
        t_log = k["log"]["t"]
        h_log = k["log"]["h"]
        hc_log = k["log"]["h_c"]
        pwr_log = k["log"]["pwr_lim"].astype(bool)
        buoc = max(1, len(t_log) // 400)
        pwr_sub = np.array([bool(pwr_log[i:i + buoc].any()) for i in range(0, len(t_log), buoc)], dtype=bool)
        W_ve = np.array([
            np.zeros(2),
            np.array([L1, 0.0]),
            k["waypoints"][2],
            k["waypoints"][2] + (d2_max + 250.0) * (k["waypoints"][3] - k["waypoints"][2])
            / np.linalg.norm(k["waypoints"][3] - k["waypoints"][2]),
        ])
        cache[phi] = dict(
            ct=_ct_v3(k),
            hong=bool(k["hong_datasheet"]),
            mat_kiem_soat=bool(k["mat_kiem_soat"]),
            kho_nguon=bool(k["kho_nguon"]),
            kho_canh_lai=bool(k["kho_canh_lai"]),
            vet=k["vet"][::buoc],
            waypoints=W_ve,
            t=t_log[::buoc],
            h=h_log[::buoc],
            h_c=hc_log[::buoc],
            pwr=pwr_sub,
        )
    return {c: cache[phi] for c, phi in phi_cach.items()}


def _kiem_dinh_dau(a, b):
    n_tot = int(np.sum((a == 1) & (b == 0)))
    n_xau = int(np.sum((a == 0) & (b == 1)))
    p = float(binomtest(n_tot, n_tot + n_xau, 0.5).pvalue) if (n_tot + n_xau) else 1.0
    return n_tot, n_xau, p


def so_sanh():
    print(f"[3/3] Chạy ablation trên {len(KICH_BAN_THU)} kịch bản thử độc lập (max_workers={MAX_WORKERS})...",
          flush=True)
    mh = MoHinh.doc(MO_HINH_V3)
    phi_c, ti_le_c = phi_hang_so_v3(DATA_NPZ)

    chon, viec = {}, []
    for kb in KICH_BAN_THU:
        _, _, V0, dV, dh, c1, c2, muc, _, _, _ = kb
        su, sw = sigma_muc(muc)
        c = {
            "gap": (None, np.nan),
            "hang_so": (phi_c, np.nan),
            "ai_v3": chon_phi_v3(mh, V0, dV, dh, c1, c2, su, sw, du_phong=phi_c),
        }
        chon[kb] = c
        viec.append((kb, {k: v[0] for k, v in c.items()}))

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        kq = dict(zip(KICH_BAN_THU, ex.map(_chay_mot_kich_ban_ablation, viec)))

    n = len(KICH_BAN_THU)
    bang = {c: [kq[kb][c]["ct"] for kb in KICH_BAN_THU] for c in CACH}
    hong_tong = {c: sum(int(kq[kb][c]["hong"]) for kb in KICH_BAN_THU) for c in CACH}
    mks_tong = {c: sum(int(kq[kb][c]["mat_kiem_soat"]) for kb in KICH_BAN_THU) for c in CACH}
    tong_lan_chay = n * len(CACH)
    tong_hong = sum(hong_tong.values())

    phi_ai = np.array([chon[kb]["ai_v3"][0] for kb in KICH_BAN_THU])
    md = [
        "# Ablation AI Vòng 3: kịch bản đa cơ động 2 góc + leo/hạ + đổi tốc độ (tạo bởi scripts/ai_v3_chay.py)",
        "",
        f"So sánh có / không có AI Vòng 3 trên **{n} kịch bản thử độc lập** (4 chế độ đa cơ động × 3 mức gió "
        f"`{{khong, bm_nhe, mil_vua}}` × seed `{SEEDS_THU}`, không xuất hiện trong tập huấn luyện có seed `< 900000`). "
        "Trong từng kịch bản, cả ba cách bay trên **cùng điểm góc (`L1`, `L12`)**, **cùng thời điểm phát lệnh leo/hạ và "
        "đổi tốc (`t_bd`)**, **cùng cửa sổ chấm (`k0`)** và **cùng thời gian mô phỏng (`Tend`)** để gặp cùng chuỗi gió "
        "Dryden trên cả ba kênh `(u, v, w)`.",
        "",
        f"- **gap**: {TEN_CACH['gap']} (`R = 0`, đổi đoạn tại `w1` và `w2`).",
        f"- **hang_so**: {TEN_CACH['hang_so']}, `φ_eq = {phi_c:g}°` cho mọi kịch bản, chỉnh trên tập huấn luyện "
        + (f"(tỉ lệ khó {ti_le_c * 100:.1f} % < {P_SAO:g})." if ti_le_c < P_SAO else
           f"(không mức `φ_eq` nào đạt tỉ lệ khó < {P_SAO:g}, lấy mức có tỉ lệ khó nhỏ nhất: {ti_le_c * 100:.1f} %)."),
        f"- **ai_v3**: {TEN_CACH['ai_v3']}, chọn `φ_eq` lớn nhất trong `[10, 42]°` (bước 2°) có `P(khó Vòng 3) < {P_SAO:g}`; "
        f"không đạt thì rơi về dự phòng `φ_eq = {phi_c:g}°`. Phân bố `φ_eq` được AI chọn: trung vị {np.median(phi_ai):g}° "
        f"(nhỏ nhất {np.min(phi_ai):g}°, lớn nhất {np.max(phi_ai):g}°).",
        f"- **Kiểm tra giới hạn datasheet (`sim/kiem_gioi_han.py`)**: tổng số lần chạy HỎNG = **{tong_hong}/{tong_lan_chay}** "
        f"(`gap`: {hong_tong['gap']}/{n}, `hang_so`: {hong_tong['hang_so']}/{n}, `ai_v3`: {hong_tong['ai_v3']}/{n}); "
        f"mất kiểm soát: `gap` {mks_tong['gap']}/{n}, `hang_so` {mks_tong['hang_so']}/{n}, `ai_v3` {mks_tong['ai_v3']}/{n}.",
        "",
        "## Tổng quan (trung bình trên 24 kịch bản)",
        "",
        "| Chỉ tiêu | " + " | ".join(CACH) + " |",
        "|---|" + "---|" * len(CACH),
    ]
    for k in CHI_TIEU:
        md.append(f"| {k} | " + " | ".join(f"{np.mean([r[k] for r in bang[c]]):.3g}" for c in CACH) + " |")

    md += [
        "",
        "## Theo mức gió",
        "",
        "| Mức gió | Chỉ tiêu | " + " | ".join(CACH) + " |",
        "|---|---|" + "---|" * len(CACH),
    ]
    for m in MUC_GIO:
        s = np.array([kb[7] == m for kb in KICH_BAN_THU])
        for ten_d, cot_k, fmt in [
            ("số kịch bản khó Vòng 3", "khó Vòng 3 (0/1)", lambda v: f"{int(np.sum(v))}/{len(v)}"),
            ("ga bị nguồn cắt TB (s)", "ga bị nguồn cắt (s)", lambda v: f"{np.mean(v):.2f}"),
            ("cắt vào trong góc TB (m)", "cắt vào trong góc lớn nhất (m)", lambda v: f"{np.mean(v):.1f}"),
        ]:
            md.append(f"| {m} | {ten_d} | "
                      + " | ".join(fmt(np.array([r[cot_k] for r in bang[c]])[s]) for c in CACH) + " |")

    md += [
        "",
        "## Theo chế độ đa cơ động",
        "",
        "| Chế độ | Chỉ tiêu | " + " | ".join(CACH) + " |",
        "|---|---|" + "---|" * len(CACH),
    ]
    for ten_cd, mo_ta, *_ in CHE_DO_THU:
        s = np.array([kb[0] == ten_cd for kb in KICH_BAN_THU])
        for ten_d, cot_k, fmt in [
            ("số kịch bản khó Vòng 3", "khó Vòng 3 (0/1)", lambda v: f"{int(np.sum(v))}/{len(v)}"),
            ("ga bị nguồn cắt TB (s)", "ga bị nguồn cắt (s)", lambda v: f"{np.mean(v):.2f}"),
            ("cắt vào trong góc TB (m)", "cắt vào trong góc lớn nhất (m)", lambda v: f"{np.mean(v):.1f}"),
        ]:
            md.append(f"| {mo_ta} | {ten_d} | "
                      + " | ".join(fmt(np.array([r[cot_k] for r in bang[c]])[s]) for c in CACH) + " |")

    def muc_so_sanh(doi, moi, ghi_chu=""):
        hop_le = [
            not (kq[kb][doi]["hong"] or kq[kb][moi]["hong"]
                 or kq[kb][doi]["mat_kiem_soat"] or kq[kb][moi]["mat_kiem_soat"])
            for kb in KICH_BAN_THU
        ]
        hang = ghep_cap(bang[doi], bang[moi], hop_le, huong=CHI_TIEU)
        out = ["", f"## `{moi}` so với `{doi}` (ghép cặp, `{moi} − {doi}`){ghi_chu}", ""]
        out.append(f"- Số cặp hợp lệ (không mất kiểm soát, 0 HỎNG datasheet): {sum(hop_le)}/{n}.")
        for k in NHI_PHAN:
            a = np.array([r[k] for r in bang[doi]])
            b = np.array([r[k] for r in bang[moi]])
            t, x, p = _kiem_dinh_dau(a, b)
            out.append(f"- {k[:-6]}: `{doi}` {int(a.sum())}/{n}, `{moi}` {int(b.sum())}/{n}; `{moi}` bỏ được ở {t} "
                       f"kịch bản, gây mới ở {x} (kiểm định dấu chính xác hai phía `p = {p:.3g}`).")
        out += [
            "",
            "| Chỉ tiêu | trung vị chênh lệch [nhỏ nhất – lớn nhất] | tốt hơn / xấu hơn / bằng | p (Wilcoxon–Holm) | Kết luận |",
            "|---|---|---|---|---|",
        ]
        for r in hang:
            if r["chi_tieu"] in NHI_PHAN:
                continue
            out.append(
                f"| {r['chi_tieu']} | {r['d_tv']:.3g} [{r['d_min']:.3g} – {r['d_max']:.3g}] | "
                f"{r['tot']} / {r['xau']} / {r['bang']} | {r['p_holm']:.2g} | {r['ket_luan']} |"
            )
        return out

    md += muc_so_sanh("gap", "ai_v3", " — lợi ích của bo cung theo AI so với không bo")
    md += muc_so_sanh("hang_so", "ai_v3", " — ablation chính: AI Vòng 3 so với luật φ cố định tốt nhất")
    md += muc_so_sanh("gap", "hang_so", " — đối chứng: luật φ cố định so với không bo")

    md += [
        "",
        "## Chi tiết 24 kịch bản thử độc lập",
        "",
        "| Chế độ | gió | seed | `φ_eq` (`hang_so` / `ai_v3`) | `P(khó)` AI | khó (`gap` / `hang_so` / `ai_v3`) | "
        "`t_pwr` (s): `gap` / `hang_so` / `ai_v3` | cắt góc (m): `gap` / `hang_so` / `ai_v3` |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for kb in KICH_BAN_THU:
        ten_cd, _, _, _, _, _, _, muc, seed, _, _ = kb
        r = {c: kq[kb][c]["ct"] for c in CACH}
        md.append(
            f"| {ten_cd} | {muc} | {seed} | {phi_c:g}° / {chon[kb]['ai_v3'][0]:g}° | {chon[kb]['ai_v3'][1]:.2f} | "
            + " / ".join("có" if r[c]["khó Vòng 3 (0/1)"] else "không" for c in CACH) + " | "
            + " / ".join(f"{r[c]['ga bị nguồn cắt (s)']:.2f}" for c in CACH) + " | "
            + " / ".join(f"{r[c]['cắt vào trong góc lớn nhất (m)']:.0f}" for c in CACH) + " |"
        )

    md += [
        "",
        "Hình vết bay 2D và đáp ứng độ cao / cắt công suất nguồn: [vet_bay.png](vet_bay.png).",
    ]
    md += dong_md(
        seeds=SEEDS_THU,
        them=[
            f"Mô hình: results/ai/v3/mo_hinh.json; P_SAO = {P_SAO:g}; φ cố định dự phòng = {phi_c:g}°",
            f"Siêu tham số nhãn khó Vòng 3: T_GH = {T_GH:g} s, T_PWR = {T_PWR:g} s, E_MAX = {E_MAX:g} m, H_MAX = {H_MAX:g} m",
            "scikit-learn ghim ở requirements.txt",
        ],
    )
    with open(os.path.join(OUT_V3, "so_sanh.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    # --- Vẽ vet_bay.png (hàng trên: vết bay 2 góc nhìn từ trên xuống; hàng dưới: độ cao và các đoạn nguồn cắt ga) -----
    plt = kieu_hinh.ap_dung()
    from matplotlib.ticker import MultipleLocator

    # Chọn 2 kịch bản tương phản: (1) hạ + giảm tốc không gió (dư nguồn, AI chọn cung gắt) và
    # (2) leo 50 m + tăng tốc 2 m/s, gió bm_nhe (tải nguồn cao, kiểm chứng giới hạn nguồn)
    kb_ve = [
        next(kb for kb in KICH_BAN_THU if kb[0] == "ha_giam_toc" and kb[7] == "khong" and kb[8] == SEEDS_THU[0]),
        next(kb for kb in KICH_BAN_THU if kb[0] == "leo_tang_toc" and kb[7] == "bm_nhe" and kb[8] == SEEDS_THU[0]),
    ]
    # Tên cách bay ở chú giải chung phía trên; φ_eq, kết quả và hai số đo của từng chuyến ở chú giải trong ô.
    phay = lambda x, dang="g": f"{x:{dang}}".replace(".", ",")
    ten_gio = {"khong": "không gió", "bm_nhe": "gió BM nhẹ", "mil_vua": "gió MIL vừa"}
    yeu_cau = dict(color=kieu_hinh.XAM, lw=1.6, zorder=1)
    to_dam = dict(lw=4.5, alpha=0.35, solid_capstyle="butt")           # các đoạn bị nguồn cắt ga (pwr_lim)

    fig, axs = plt.subplots(2, 2, figsize=(kieu_hinh.COT2, 4.7), height_ratios=[2.0, 1.1])
    fig.subplots_adjust(wspace=0.16, hspace=0.32)
    for col, kb in enumerate(kb_ve):
        ax_xy = axs[0, col]
        ax_h = axs[1, col]
        _, mo_ta, V0, dV, dh, c1, c2, muc, seed, _, _ = kb
        W = kq[kb]["gap"]["waypoints"]
        ref = kq[kb]["ai_v3"]
        duong, ket_qua = [], []
        for i, c in enumerate(CACH):
            kq_c = kq[kb][c]
            phi = chon[kb][c][0]
            ct_c = kq_c["ct"]
            kieu = dict(color=kieu_hinh.MAU[i], ls=kieu_hinh.NET[i])
            duong += ax_xy.plot(kq_c["vet"][:, 1], kq_c["vet"][:, 0], **kieu, label=TEN_CACH[c])
            ket_qua.append(
                ("góc gấp" if phi is None else f"{phay(phi)}°") + (": khó; " if ct_c["khó Vòng 3 (0/1)"] else ": đạt; ")
                + phay(ct_c["ga bị nguồn cắt (s)"], ".1f") + " s; "
                + phay(ct_c["lệch độ cao so với lệnh dốc (m)"], ".1f") + " m"
            )
            ax_h.plot(kq_c["t"], kq_c["h"], **kieu)
            if np.any(kq_c["pwr"]):
                cat = kq_c["pwr"].copy()
                cat[1:] |= kq_c["pwr"][:-1]        # kéo thêm một điểm để bước bị cắt đứng lẻ vẫn thành một đoạn
                ax_h.plot(kq_c["t"], np.where(cat, kq_c["h"], np.nan), color=kieu["color"], zorder=1.5, **to_dam)

        # Đường yêu cầu: đường gấp khúc w0→w1→w2→w3 và lệnh độ cao dốc dùng chung cho cả ba cách
        ax_xy.plot(W[:, 1], W[:, 0], **yeu_cau, label="yêu cầu (đường gấp khúc, lệnh độ cao)")
        ax_xy.plot(W[:3, 1], W[:3, 0], ls="none", marker="o", ms=2.6, color=kieu_hinh.DEN, zorder=3)
        for idx_w, (dx, dy, ha, va) in enumerate([(4, 0, "left", "center")] * 2 + [(0, -4, "center", "top")]):
            ax_xy.annotate(f"$w_{idx_w}$", (W[idx_w, 1], W[idx_w, 0]), xytext=(dx, dy), textcoords="offset points",
                           ha=ha, va=va)
        ax_h.plot(ref["t"], ref["h_c"], **yeu_cau)

        ax_xy.set_aspect("equal", adjustable="datalim")
        ax_xy.xaxis.set_major_locator(MultipleLocator(250))
        ax_xy.yaxis.set_major_locator(MultipleLocator(250))
        ax_xy.set_xlabel("Đông (m)")
        ax_xy.text(0.97, 0.96, f"$V_0$ = {phay(V0)} m/s\n{ten_gio[muc]}" + ("" if muc == "khong" else f", seed {seed}"),
                   transform=ax_xy.transAxes, ha="right", va="top")
        kieu_hinh.khung(ax_xy.legend(
            duong, ket_qua, loc="lower left", fontsize=7.0, title_fontsize=7.0, handlelength=1.9, alignment="left",
            title=r"$\varphi_{\mathrm{eq}}$: kết quả; nguồn cắt ga;" + "\nlệch độ cao lớn nhất"))
        kieu_hinh.nhan_tren(ax_xy, f"({'ab'[col]}) {mo_ta}")

        ax_h.margins(x=0)
        ax_h.set_xlabel(r"Thời gian $t$ (s)")
        kieu_hinh.nhan_tren(ax_h, f"({'cd'[col]}) Độ cao, chuyến ở ({'ab'[col]})")

    axs[0, 0].set_ylabel("Bắc (m)")
    axs[1, 0].set_ylabel("Độ cao (m)")
    tay, ten = axs[0, 0].get_legend_handles_labels()
    kieu_hinh.khung(fig.legend(tay + [plt.Line2D([], [], color=kieu_hinh.XAM, **to_dam)], ten + ["tô đậm: nguồn cắt ga"],
                               ncol=3, loc="lower center", bbox_to_anchor=(0.512, 0.918)))
    kieu_hinh.luu(fig, os.path.join(OUT_V3, "vet_bay.png"))
    print(f"Ablation xong: lưu {os.path.join(OUT_V3, 'so_sanh.md')} và vet_bay.png "
          f"(HỎNG datasheet: {tong_hong}/{tong_lan_chay}).", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Đường ống AI Vòng 3: sinh dữ liệu, huấn luyện và ablation đa cơ động.")
    parser.add_argument("--chi-huan-luyen", action="store_true",
                        help="Bỏ qua bước sinh dữ liệu; chỉ huấn luyện lại & so sánh từ data/ai/da_co_dong_v3.npz.")
    parser.add_argument("--n-mau", type=int, default=N_MAU, help="Số mẫu dữ liệu cần sinh (mặc định 240).")
    args = parser.parse_args()

    if not args.chi_huan_luyen:
        sinh_du_lieu(n=args.n_mau)
    elif not os.path.exists(DATA_NPZ):
        raise FileNotFoundError(f"Không thấy {DATA_NPZ} để chạy --chi-huan-luyen")
    huan_luyen()
    so_sanh()


if __name__ == "__main__":
    main()
