"""Huấn luyện mô hình AI dự đoán "khó" khi rẽ (Issue #1 mục 6) trên data/ai/re_goc.npz.

Tách dữ liệu (seed TACH): 70 % huấn luyện, 15 % kiểm định (chọn lúc dừng), 15 % thử (chỉ dùng một lần ở cuối).
Mô hình: MLP 2 lớp ẩn × 32 nơ-ron ReLU, Adam, lô 64, phạt L2 α = 1e-3 (scikit-learn MLPClassifier, huấn luyện từng vòng
bằng partial_fit để ghi đường học). Mất mát: log-loss (entropy chéo).
Tiêu chí dừng ("học đến khi xác lập"): sau mỗi vòng tính log-loss kiểm định; dừng khi KIEN_NHAN vòng liên tiếp không
giảm quá NGUONG so với giá trị tốt nhất (hoặc tới MAX_VONG), rồi lấy lại trọng số ở vòng tốt nhất.
Đối chứng trên tập thử: hồi quy logistic (tuyến tính và bậc hai), và luật "chỉ theo φ_eq" (tỉ lệ khó theo khoảng φ_eq trên
tập huấn luyện, bỏ qua tốc độ, góc rẽ, gió).
Ghi results/ai/mo_hinh.json, results/ai/huan_luyen.md, results/ai/duong_hoc.png, results/ai/ban_do.png.
Vòng 2 (--vong2): cùng mô hình, cùng cách tách, cùng tiêu chí dừng, nhưng học nhãn TƯƠNG ĐỐI kho_rel (chỉ phần khó do rẽ
gây ra) trên data/ai/re_goc_v2.npz; ghi vào results/ai/v2/. Có thêm đối chứng: mô hình vòng 1 (học nhãn tuyệt đối) dự
đoán nhãn tương đối.

    python scripts/ai_huan_luyen.py [--vong2]
"""
import copy
import os
import sys
import warnings

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from sim.ai_du_doan import MoHinh, luu
from sim.tai_lap import dong_md

DATA = os.path.join(ROOT, "data", "ai", "re_goc.npz")
OUT = os.path.join(ROOT, "results", "ai")
DATA_V2 = os.path.join(ROOT, "data", "ai", "re_goc_v2.npz")
OUT_V2 = os.path.join(OUT, "v2")
TACH, SEED_MLP = 0, 0
KIEN_NHAN, NGUONG, MAX_VONG = 50, 1e-4, 3000


def tach(n, seed=TACH):
    p = np.random.default_rng(seed).permutation(n)
    a, b = int(0.70 * n), int(0.85 * n)
    return p[:a], p[a:b], p[b:]


def danh_gia(y, p):
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return dict(log_loss=log_loss(y, p, labels=[0, 1]), brier=brier_score_loss(y, p), auc=roc_auc_score(y, p),
                dung=float(np.mean((p > 0.5) == y)))


def main(vong2=False):
    warnings.simplefilter("ignore")
    DATA_, OUT_ = (DATA_V2, OUT_V2) if vong2 else (DATA, OUT)
    d = np.load(DATA_)
    nhan = "kho_rel" if vong2 else "kho"
    X, cot = d["X"], [str(c) for c in d["cot"]]
    y = d["so_do"][:, [str(t) for t in d["ten_so_do"]].index(nhan)].astype(int)
    itr, iva, ite = tach(len(y))
    sc = StandardScaler().fit(X[itr])
    Ztr, Zva, Zte = sc.transform(X[itr]), sc.transform(X[iva]), sc.transform(X[ite])

    clf = MLPClassifier(hidden_layer_sizes=(32, 32), activation="relu", solver="adam", alpha=1e-3, batch_size=64,
                        learning_rate_init=1e-3, random_state=SEED_MLP)
    hist, tot, vong_tot, ko_giam = [], np.inf, 0, 0
    for vong in range(1, MAX_VONG + 1):
        clf.partial_fit(Ztr, y[itr], classes=[0, 1])
        ltr = log_loss(y[itr], clf.predict_proba(Ztr)[:, 1], labels=[0, 1])
        lva = log_loss(y[iva], clf.predict_proba(Zva)[:, 1], labels=[0, 1])
        hist.append((vong, ltr, lva))
        if lva < tot - NGUONG:
            tot, vong_tot, ko_giam, giu = lva, vong, 0, (copy.deepcopy(clf.coefs_), copy.deepcopy(clf.intercepts_))
        else:
            ko_giam += 1
        if ko_giam >= KIEN_NHAN:
            break
    clf.coefs_, clf.intercepts_ = giu
    hist = np.array(hist)
    os.makedirs(OUT_, exist_ok=True)
    luu(os.path.join(OUT_, "mo_hinh.json"), sc.mean_, sc.scale_, clf.coefs_, clf.intercepts_, cot,
        them=dict(vong_tot=vong_tot, vong_dung=int(hist[-1, 0]), nhan=nhan))
    mh = MoHinh.doc(os.path.join(OUT_, "mo_hinh.json"))
    assert np.allclose(mh.p_kho(X[ite]), clf.predict_proba(Zte)[:, 1], atol=1e-9)   # bản numpy khớp scikit-learn

    kq = {"MLP 32×32 (mô hình AI)": danh_gia(y[ite], mh.p_kho(X[ite]))}
    lr = LogisticRegression(max_iter=2000).fit(Ztr, y[itr])
    kq["Hồi quy logistic tuyến tính"] = danh_gia(y[ite], lr.predict_proba(Zte)[:, 1])
    pf = PolynomialFeatures(2, include_bias=False).fit(Ztr)
    lr2 = LogisticRegression(max_iter=5000).fit(pf.transform(Ztr), y[itr])
    kq["Hồi quy logistic bậc hai"] = danh_gia(y[ite], lr2.predict_proba(pf.transform(Zte))[:, 1])
    bins = np.arange(10, 50, 5.0)
    ti_le = [y[itr][(X[itr, 2] >= a) & (X[itr, 2] < a + 5)].mean() for a in bins[:-1]]
    p_phi = np.array([ti_le[min(int((v - 10) // 5), len(ti_le) - 1)] for v in X[ite, 2]])
    kq["Luật chỉ theo φ_eq (không AI)"] = danh_gia(y[ite], p_phi)
    if vong2 and os.path.exists(os.path.join(OUT, "mo_hinh.json")):
        kq["MLP vòng 1 (học nhãn tuyệt đối) dự đoán nhãn tương đối"] = danh_gia(
            y[ite], MoHinh.doc(os.path.join(OUT, "mo_hinh.json")).p_kho(X[ite]))

    up = "../../" if not vong2 else "../../../"
    md = [("# Huấn luyện mô hình AI vòng 2: nhãn tương đối (tạo bởi scripts/ai_huan_luyen.py --vong2)" if vong2 else
           "# Huấn luyện mô hình AI dự đoán khó khi rẽ (tạo bởi scripts/ai_huan_luyen.py)"), "",
          f"Issue #1 mục 6. Thiết kế, giới hạn, so sánh với nghiên cứu khác: [docs/AI_DU_DOAN.md]({up}docs/AI_DU_DOAN.md). "
          f"Dữ liệu: [data/ai/{os.path.basename(DATA_).replace('.npz', '.md')}]({up}data/ai/{os.path.basename(DATA_).replace('.npz', '.md')}). "
          f"Nhãn học: **{nhan}**.", "",
          f"- Dữ liệu: {len(y)} mẫu, tỉ lệ khó {y.mean() * 100:.1f} %. Tách (seed {TACH}): huấn luyện {len(itr)}, kiểm định {len(iva)}, "
          f"thử {len(ite)}; ba tập rời nhau, mỗi mẫu một chuỗi gió riêng.",
          f"- Đặc trưng: {', '.join(cot)} (chuẩn hóa theo tập huấn luyện).",
          "- Mô hình: MLP 2 lớp ẩn × 32 ReLU, Adam (tốc độ học 1e-3), lô 64, phạt L2 1e-3, seed 0.",
          f"- **Tiêu chí dừng:** dừng khi {KIEN_NHAN} vòng liên tiếp log-loss kiểm định không giảm quá {NGUONG:g} so với giá trị "
          f"tốt nhất (tối đa {MAX_VONG} vòng), lấy lại trọng số ở vòng tốt nhất. "
          f"**Dừng ở vòng {int(hist[-1, 0])}, tốt nhất ở vòng {vong_tot}** (log-loss kiểm định {tot:.4f}).",
          "- Đường học: [duong_hoc.png](duong_hoc.png). Bản đồ xác suất khó: [ban_do.png](ban_do.png).", "",
          "## Tập thử (dùng một lần, không dùng để chọn gì)", "",
          "| Mô hình | log-loss | Brier | AUC | Tỉ lệ đúng (ngưỡng 0,5) |", "|---|---|---|---|---|"]
    md += [f"| {k} | {v['log_loss']:.3f} | {v['brier']:.3f} | {v['auc']:.3f} | {v['dung'] * 100:.1f} % |" for k, v in kq.items()]
    md += ["", "Log-loss, Brier: nhỏ hơn là tốt. AUC: 0,5 là đoán bừa, 1 là phân biệt hoàn hảo."]
    md += dong_md(seeds=[TACH, SEED_MLP], them=["Seed: tách dữ liệu, khởi tạo MLP", "scikit-learn ghim ở requirements.txt"])
    open(os.path.join(OUT_, "huan_luyen.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(hist[:, 0], hist[:, 1], lw=1, label="huấn luyện")
    ax.plot(hist[:, 0], hist[:, 2], lw=1, label="kiểm định")
    ax.axvline(vong_tot, c="k", ls="--", lw=.8, label=f"tốt nhất (vòng {vong_tot})")
    ax.axvline(hist[-1, 0], c="0.5", ls=":", lw=.8, label=f"dừng (vòng {int(hist[-1, 0])})")
    ax.set_xlabel("vòng (epoch)"); ax.set_ylabel("log-loss"); ax.set_xscale("log"); ax.legend()
    ax.set_title("Đường học mô hình AI dự đoán khó khi rẽ" + (" (vòng 2, nhãn tương đối)" if vong2 else ""))
    fig.tight_layout(); fig.savefig(os.path.join(OUT_, "duong_hoc.png"), dpi=100); plt.close(fig)

    from sim.gio import Gio
    fig, axs = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    phi = np.linspace(10, 45, 71); dchi = np.linspace(30, 120, 61)
    P, D = np.meshgrid(phi, dchi)
    for ax, muc in zip(axs, ["khong", "bm_vua", "mil_vua"]):
        g = Gio(muc, Tend=1.0)
        Xg = np.column_stack([np.full(P.size, 26.5), D.ravel(), P.ravel(), np.full(P.size, g.sigma[0]), np.full(P.size, g.sigma[2])])
        cs = ax.contourf(P, D, mh.p_kho(Xg).reshape(P.shape), levels=np.linspace(0, 1, 11), cmap="RdYlGn_r")
        ax.contour(P, D, mh.p_kho(Xg).reshape(P.shape), levels=[0.2], colors="k", linewidths=1)
        ax.set_title(f"V = 26,5 m/s, gió {muc}"); ax.set_xlabel("φ_eq của cung bo [độ]")
    axs[0].set_ylabel("góc đổi hướng Δχ [độ]")
    fig.colorbar(cs, ax=axs, label=("xác suất khó DO RẼ" if vong2 else "xác suất khó") + " (đường đen: 0,2)")
    fig.savefig(os.path.join(OUT_, "ban_do.png"), dpi=100, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    main(vong2="--vong2" in sys.argv)
