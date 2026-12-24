"""Chạy kiểm tra tự động và toàn bộ thí nghiệm của repo, ghi thông tin tái lập (Issue #1 mục 4).
GitHub Actions chạy file này ở mỗi lần đẩy (.github/workflows/thi_nghiem.yml, docs/CI.md). Chạy tay cũng được:

    python scripts/ci.py                       # mọi mục trong THI_NGHIEM
    python scripts/ci.py kiem_tra thu_gio      # chỉ một số mục

Trên Actions mỗi mục chạy ở một máy riêng rồi gộp lại, để mục nặng không bị các mục khác chiếm máy:

    python scripts/ci.py --liet-ke             # in tên các mục dạng JSON (workflow dùng để chia máy)
    python scripts/ci.py y_tuong --dong-goi    # chạy một mục, chép file kết quả đổi vào .ci_log/ket_qua/
    python scripts/ci.py --gop .ci_manh        # không chạy gì, gộp .ci_log của các máy rồi làm bước 2–4 dưới đây

Làm gì:
1. Chạy song song các mục trong THI_NGHIEM. Mỗi script ghi kết quả vào results/ như khi chạy tay; nhật ký từng
   mục ở .ci_log/<tên>.log (không commit).
2. So mọi file số liệu trong results/ (.md, .txt, .csv, .json) với bản đã commit: giống hệt sau khi bỏ các dòng
   thông tin tái lập (dấu <!-- tl -->, sim/tai_lap.py) là "khớp", khác là "đổi", chưa có trong git là "mới".
3. Ghi .ci_log/CI.md và .ci_log/ci.json: commit, phiên bản Python và thư viện, seed, thời gian chạy, trạng thái
   từng mục và từng file. Chép CI.md vào tóm tắt lần chạy Actions ($GITHUB_STEP_SUMMARY) nếu có.
4. Có số liệu đổi: chép CI.md, ci.json vào results/ để commit cùng kết quả. Không có: với --hoan-lai (workflow dùng),
   hoàn lại các file trong results/ mà lần chạy này vẽ lại (hình) về bản đã commit, để không tạo commit thừa;
   chạy tay không có --hoan-lai thì không hoàn lại gì.
Mã thoát 1 nếu có mục chạy lỗi (kể cả kiểm tra tự động không đạt hoặc ý tưởng khác kỳ vọng).
"""
import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from sim.tai_lap import thong_tin, bo_dong_tai_lap, link_commit

LOG = os.path.join(ROOT, ".ci_log")
DUOI_SO_LIEU = (".md", ".txt", ".csv", ".json")
BO_QUA = {"results/CI.md", "results/ci.json"}       # chính file của bộ chạy này

# (tên, lệnh). Thí nghiệm mới: thêm một dòng. Ý tưởng mới không cần thêm gì: đặt file vào y_tuong/.
# Thứ tự: mục chạy lâu trước để tận dụng song song.
THI_NGHIEM = [
    ("y_tuong", ["scripts/so_sanh_y_tuong.py"]),
    ("chung_minh_hong", ["scripts/chung_minh_hong.py"]),
    ("ai", ["scripts/ai_chay.py"]),
    ("thu_gio", ["scripts/thu_gio.py"]),
    ("gio_do", ["scripts/thu_gio_do.py"]),
    ("T1", ["scripts/thi_nghiem_T1.py"]),
    ("du_tru_on_dinh", ["scripts/du_tru_on_dinh.py"]),
    ("run_check", ["scripts/run_check.py"]),
    ("so_sanh", ["scripts/so_sanh_phuong_phap.py", "tong_hop"]),      # chỉ viết lại báo cáo từ results/so_sanh/; các chuyến bay chạy qua .thu_nhe
    ("kiem_tra", ["-m", "pytest", "-q", "tests"]),
]


def _git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout


def _seed(lenh):
    """Seed chuỗi gió đọc tĩnh (không chạy file) từ biến SEEDS ở đầu script; không có thì xét script có dùng gió
    ngẫu nhiên không."""
    if lenh[0] == "-m":
        return "—"
    src = open(os.path.join(ROOT, lenh[0]), encoding="utf-8").read()
    for n in ast.parse(src).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "SEEDS" for t in n.targets):
            try:
                return ", ".join(str(s) for s in ast.literal_eval(n.value))
            except ValueError:
                return "xem file kết quả"
    return "không dùng số ngẫu nhiên" if "Gio(" not in src and "random" not in src else "xem file kết quả"


def _chay(ten, lenh, moi_truong):
    t0 = time.time()
    with open(os.path.join(LOG, f"{ten}.log"), "w", encoding="utf-8") as f:
        try:
            ma = subprocess.run([sys.executable, *lenh], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT,
                                env=moi_truong, timeout=3600).returncode
        except subprocess.TimeoutExpired:
            ma = "quá 60 phút"
    return dict(ten=ten, lenh=" ".join(["python", *lenh]), seed=_seed(lenh), giay=round(time.time() - t0, 1), ma_thoat=ma)


def _dong_cuoi(ten, n=1):
    try:
        dong = [l for l in open(os.path.join(LOG, f"{ten}.log"), encoding="utf-8").read().splitlines() if l.strip()]
        return dong[-n:]
    except OSError:
        return []


def so_voi_git():
    """{đường dẫn: trạng thái} cho các file trong results/ khác bản đã commit. File số liệu: "khớp" (giống sau khi bỏ
    dòng tái lập), "đổi", "mới", "bị xóa"; file khác (hình): "hình vẽ lại" hoặc "hình mới"."""
    out = {}
    for dong in _git("status", "--porcelain", "--untracked-files=all", "--", "results").splitlines():
        ma, p = dong[:2], dong[3:].strip().strip('"')
        if p in BO_QUA:
            continue
        so_lieu = p.endswith(DUOI_SO_LIEU)
        if ma == "??":
            out[p] = "mới" if so_lieu else "hình mới"
        elif "D" in ma:
            out[p] = "bị xóa"
        elif not so_lieu:
            out[p] = "hình vẽ lại"
        else:
            cu = subprocess.run(["git", "show", f"HEAD:{p}"], cwd=ROOT, capture_output=True, text=True).stdout
            moi = open(os.path.join(ROOT, p), encoding="utf-8").read()
            out[p] = "khớp" if bo_dong_tai_lap(cu) == bo_dong_tai_lap(moi) else "đổi"
    return out


def dong_goi(file):
    """Chép các file trong results/ khác bản đã commit vào .ci_log/ket_qua/ để máy gộp lấy lại."""
    for p, s in file.items():
        if s != "bị xóa":
            dich = os.path.join(LOG, "ket_qua", p)
            os.makedirs(os.path.dirname(dich), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, p), dich)


def gop(thu_muc):
    """Gộp .ci_log của các máy (mỗi máy một thư mục con có ci.json): chép kết quả vào results/, nhật ký vào .ci_log/.
    Trả về (kết quả các mục theo thứ tự THI_NGHIEM, thông tin tái lập, pip freeze). Mục không có kết quả tính là lỗi."""
    theo_ten, tt, pip, may = {}, None, [], set()
    for goc, _, ten_file in sorted(os.walk(thu_muc)):
        if "ci.json" not in ten_file or "ket_qua" in os.path.relpath(goc, thu_muc).split(os.sep):
            continue
        d = json.load(open(os.path.join(goc, "ci.json"), encoding="utf-8"))
        tt, pip = tt or d["thong_tin"], pip or d["pip_freeze"]
        may.add(d["thong_tin"]["he_dieu_hanh"])
        for r in d["thi_nghiem"]:
            theo_ten[r["ten"]] = r
            log = os.path.join(goc, f"{r['ten']}.log")
            if os.path.exists(log):
                shutil.copyfile(log, os.path.join(LOG, f"{r['ten']}.log"))
        for p, s in d["file"].items():
            dich = os.path.join(ROOT, p)
            if s == "bị xóa":
                if os.path.exists(dich):
                    os.remove(dich)
            else:
                os.makedirs(os.path.dirname(dich), exist_ok=True)
                shutil.copyfile(os.path.join(goc, "ket_qua", p), dich)
    if tt:
        tt = dict(tt, he_dieu_hanh="; ".join(sorted(may)))                     # các máy có thể khác bản hệ điều hành
    thieu = lambda ten, lenh: dict(ten=ten, lenh=" ".join(["python", *lenh]), seed=_seed(lenh), giay=0.0, ma_thoat="không có kết quả")
    return [theo_ten.get(t) or thieu(t, l) for t, l in THI_NGHIEM], tt or thong_tin(), pip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("muc", nargs="*", help="tên mục trong THI_NGHIEM; mặc định tất cả")
    ap.add_argument("--hoan-lai", action="store_true",
                    help="không có số liệu đổi thì hoàn lại results/ về bản đã commit (dùng trong Actions)")
    ap.add_argument("--liet-ke", action="store_true", help="in tên các mục dạng JSON rồi thoát")
    ap.add_argument("--dong-goi", action="store_true", help="chép file kết quả đổi vào .ci_log/ket_qua/ để gộp ở máy khác")
    ap.add_argument("--gop", metavar="THU_MUC", help="không chạy; gộp kết quả các máy đã tải về THU_MUC")
    a = ap.parse_args()
    if a.liet_ke:
        print(json.dumps([t for t, _ in THI_NGHIEM]))
        return 0
    la = [m for m in a.muc if m not in {t for t, _ in THI_NGHIEM}]
    if la:
        ap.error("không có mục: " + ", ".join(la))
    ds = [x for x in THI_NGHIEM if not a.muc or x[0] in a.muc]
    os.makedirs(LOG, exist_ok=True)
    mt = dict(os.environ, PYTHONHASHSEED="0", MPLBACKEND="Agg", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
              MKL_NUM_THREADS="1")
    if a.gop:
        kq, tt, pip = gop(a.gop)
    else:
        tt = thong_tin()
        with ThreadPoolExecutor(max_workers=len(ds)) as ex:
            kq = list(ex.map(lambda x: _chay(x[0], x[1], mt), ds))
        pip = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout.split()
    for r in kq:
        print(f"{r['ten']}: mã thoát {r['ma_thoat']}, {r['giay']} s")

    file = so_voi_git()
    doi = sorted(p for p, s in file.items() if s in ("đổi", "mới", "bị xóa"))
    loi = [r for r in kq if r["ma_thoat"] != 0]
    if a.dong_goi:
        dong_goi(file)

    md = ["# Kiểm tra và thí nghiệm tự động (tạo bởi scripts/ci.py)", "",
          f"Lần chạy: commit {link_commit(tt['commit'])}" + (" (có sửa chưa commit)" if tt["co_sua"] else "")
          + f", {tt['luc']}" + (f", [xem trên GitHub Actions]({tt['lan_chay']})" if tt["lan_chay"] else "") + " <!-- tl -->", "",
          f"- Mục chạy được: {len(kq) - len(loi)}/{len(kq)}" + (" — **LỖI: " + ", ".join(r["ten"] for r in loi) + "**" if loi else ""),
          "- Số liệu trong results/: " + ("**có thay đổi** so với bản đã commit: " + ", ".join(f"`{p}`" for p in doi)
                                         if doi else "khớp bản đã commit (tái lập được)"),
          f"- Môi trường: Python {tt['python']}, {tt['he_dieu_hanh']}; "
          + ", ".join(f"{k} {v}" for k, v in tt["thu_vien"].items()) + " (ghim ở requirements.txt)", "",
          "| Mục | Lệnh | Seed chuỗi gió | Thời gian (s) | Kết quả |", "|---|---|---|---|---|"]
    for r in kq:
        ket = "đạt" if r["ma_thoat"] == 0 else f"**lỗi** (mã {r['ma_thoat']})"
        if r["ten"] == "kiem_tra":
            ket += " — " + " ".join(_dong_cuoi("kiem_tra"))
        md.append(f"| {r['ten']} | `{r['lenh']}` | {r['seed']} | {r['giay']} | {ket} |")
    if file:
        md += ["", "| File trong results/ | So với bản đã commit |", "|---|---|"]
        md += [f"| `{p}` | {s} |" for p, s in sorted(file.items())]
    for r in loi:
        md += ["", f"<details><summary>Nhật ký lỗi: {r['ten']}</summary>", "", "```", *_dong_cuoi(r["ten"], 40), "```",
               "", "</details>"]
    md += ["", "Quy ước: Actions chỉ commit results/ khi số liệu đổi; hình chỉ được commit cùng số liệu. "
               "Dòng có dấu `<!-- tl -->` (commit, thời điểm) không tính khi so. Xem docs/CI.md."]

    ci = dict(thong_tin=tt, thi_nghiem=kq, file=file, so_lieu_doi=bool(doi), file_doi=doi, pip_freeze=pip)
    open(os.path.join(LOG, "CI.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    json.dump(ci, open(os.path.join(LOG, "ci.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if os.environ.get("GITHUB_STEP_SUMMARY") and not a.dong_goi:       # máy chạy một mục thì để máy gộp viết tóm tắt
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

    if doi:
        for f in ("CI.md", "ci.json"):
            open(os.path.join(ROOT, "results", f), "w", encoding="utf-8").write(
                open(os.path.join(LOG, f), encoding="utf-8").read())
    elif a.hoan_lai and file:
        da_co = [p for p, s in file.items() if s in ("khớp", "hình vẽ lại")]
        if da_co:
            subprocess.run(["git", "checkout", "--", *da_co], cwd=ROOT, check=True)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
