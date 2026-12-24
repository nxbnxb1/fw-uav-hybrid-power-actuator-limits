"""Thông tin tái lập của một lần chạy (Issue #1 mục 4): commit, seed, phiên bản Python và thư viện.

    from sim.tai_lap import dong_md
    md += dong_md(seeds=[1, 2, 3], them=["Mức gió: bm_vua, mil_vua"])   # khối "Tái lập" ở cuối file kết quả

Dòng nào đổi ở mọi lần chạy dù số liệu không đổi (commit, thời điểm, đường dẫn lần chạy Actions) được gắn dấu
DAU_TL ở cuối dòng. scripts/ci.py bỏ qua các dòng này khi so kết quả mới với bản đã commit, để chỉ commit khi số
liệu thật sự đổi (xem docs/CI.md).
"""
import datetime
import os
import platform
import subprocess
import sys
from importlib import metadata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
THU_VIEN = ["numpy", "scipy", "matplotlib", "daqp"]
DAU_TL = "<!-- tl -->"          # chú thích HTML: không hiện khi GitHub hiển thị file markdown
THU_MUC_CODE = ["sim", "config", "scripts", "y_tuong"]


def _git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def thong_tin():
    """dict: commit (đầy đủ), co_sua (code có sửa chưa commit không), python, he_dieu_hanh, thu_vien, luc (UTC),
    lan_chay (đường dẫn lần chạy GitHub Actions nếu có).

    Trong GitHub Actions, commit lấy từ biến CI_COMMIT (workflow đặt bằng commit của nhánh, không phải commit
    gộp tạm của pull request); chạy tay thì lấy git rev-parse HEAD."""
    commit = os.environ.get("CI_COMMIT") or _git("rev-parse", "HEAD") or "không rõ"
    sua = _git("status", "--porcelain", "--", *THU_MUC_CODE)
    tv = {}
    for ten in THU_VIEN:
        try:
            tv[ten] = metadata.version(ten)
        except metadata.PackageNotFoundError:
            tv[ten] = "chưa cài"
    return dict(commit=commit, co_sua=bool(sua), python=platform.python_version(),
                he_dieu_hanh=f"{platform.system()} {platform.release()} ({platform.machine()})", thu_vien=tv,
                luc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                lan_chay=os.environ.get("CI_RUN_URL", ""))


def link_commit(c):
    repo = os.environ.get("GITHUB_REPOSITORY", "nxbnxb1/fw-uav-hybrid-power-actuator-limits")
    return f"[`{c[:7]}`](https://github.com/{repo}/commit/{c})" if len(c) == 40 else f"`{c}`"


def dong_md(seeds=None, them=None, tt=None):
    """Khối markdown "Tái lập" để đặt ở cuối file kết quả. seeds: danh sách seed chuỗi gió (None = không dùng số
    ngẫu nhiên). them: các dòng mô tả thêm (mức gió, lệnh, ...), không đổi giữa các lần chạy."""
    tt = tt or thong_tin()
    tv = ", ".join(f"{k} {v}" for k, v in tt["thu_vien"].items())
    d = ["", "## Tái lập", ""]
    d.append(f"- Code: commit {link_commit(tt['commit'])}" + (" **có sửa chưa commit**" if tt["co_sua"] else "")
             + f" {DAU_TL}")
    d.append(f"- Chạy lúc {tt['luc']}" + (f", [lần chạy GitHub Actions]({tt['lan_chay']})" if tt["lan_chay"] else "")
             + f" {DAU_TL}")
    d.append("- Seed chuỗi gió: " + (", ".join(str(s) for s in seeds) if seeds else "không dùng số ngẫu nhiên"))
    d += [f"- {x}" for x in (them or [])]
    d.append(f"- Python {tt['python']}; {tv} (ghim ở requirements.txt)")
    return d


def bo_dong_tai_lap(text):
    """Nội dung số liệu của một file kết quả: bỏ các dòng có DAU_TL (để so hai lần chạy)."""
    return "\n".join(l for l in text.splitlines() if DAU_TL not in l)


if __name__ == "__main__":
    print("\n".join(dong_md()))
    sys.exit(0)
