#!/usr/bin/env python3
"""按 scripts/lectures.json 建立课次文件夹，并下载已发布的课件 PDF。

用法：python3 scripts/fetch_slides.py [--force]
- 已存在的 PDF 默认跳过；--force 重新下载。
- 尚未发布的课件（slides_expected）会尝试下载，404 则跳过。
- 已存在的 notes.md 不会被覆盖。
- 课次文件夹里各 .md（notes.md、script.md 等）引用的幻灯片截图 slides/pNN.jpg 若不存在，
  会从 slides.pdf 重新导出（需要 pymupdf）。
- 同样，各 .md 引用的中文译制图 slides-zh/pNN.jpg 若不存在，会运行 slides-zh/src/build.py 重建
  （共享库在 scripts/zh_slides/；需要 pymupdf 和 Google Chrome）。
下载使用 curl，沿用环境变量 HTTP(S)_PROXY。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = "https://web.stanford.edu/class/cs329z/slides/"
ROOT = Path(__file__).resolve().parent.parent
LECTURES = ROOT / "lectures"


def folder_name(lec):
    return f"{lec['no']:02d}-{lec['slug']}"


def download(url, dest):
    tmp = dest.with_suffix(".part")
    r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "--retry-all-errors", "-m", "300", "-o", str(tmp), "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    if r.returncode != 0:
        tmp.unlink(missing_ok=True)
        return f"失败 (HTTP {r.stdout.strip() or '?'}) {r.stderr.strip()}"
    if not tmp.read_bytes()[:4] == b"%PDF":
        tmp.unlink()
        return "不是 PDF，已丢弃"
    tmp.replace(dest)
    return f"ok ({dest.stat().st_size / 1e6:.1f} MB)"


def referenced(d, pattern):
    """课次文件夹里所有 .md 中匹配 pattern 的引用（去重）。"""
    return {m for f in sorted(d.glob("*.md")) for m in re.findall(pattern, f.read_text(encoding="utf-8"))}


def render_referenced(d):
    """导出各 .md 中引用但本地缺失的 slides/pNN.jpg（宽 1280、JPEG 质量 80，与 slides.py --render 一致）。"""
    pdf = d / "slides.pdf"
    if not pdf.exists():
        return
    want = sorted(int(n) for n in referenced(d, r"slides/p(\d+)\.jpg"))
    missing = [n for n in want if not (d / "slides" / f"p{n:02d}.jpg").exists()]
    if not missing:
        return
    try:
        import pymupdf
    except ImportError:
        print(f"{d.name}: 缺 {len(missing)} 张截图，需要先 pip install pymupdf")
        return
    (d / "slides").mkdir(exist_ok=True)
    doc = pymupdf.open(pdf)
    for n in missing:
        page = doc[n - 1]
        z = 1280 / page.rect.width
        page.get_pixmap(matrix=pymupdf.Matrix(z, z)).save(d / "slides" / f"p{n:02d}.jpg", jpg_quality=80)
    print(f"{d.name}: 导出截图 {len(missing)} 张")


def render_zh(d):
    """重建各 .md 引用但缺失的中文译制图：build.py 生成 HTML、裁图，并用 Chrome 渲染缺失的页。"""
    zh = d / "slides-zh"
    if not ((zh / "src" / "build.py").exists() and (d / "slides.pdf").exists()):
        return
    want = referenced(d, r"slides-zh/(p\d+)\.jpg")
    missing = sorted(p for p in want if not (zh / f"{p}.jpg").exists())
    if not missing:
        return
    if not Path("/Applications/Google Chrome.app").exists():
        print(f"{d.name}: 缺 {len(missing)} 张中文译制图，需要 Google Chrome 才能渲染")
        return
    r = subprocess.run([sys.executable, "-I", "build.py", *missing], cwd=zh / "src", capture_output=True, text=True)
    print(f"{d.name}: 渲染中文译制图 {len(missing)} 张")
    if r.returncode != 0:  # build.py 渲染后会做版面检查，有错误时退出码为 1
        print(r.stdout + r.stderr)


def notes_template(lec):
    lines = [f"# Lecture {lec['no']:02d} · {lec['title']}", "",
             f"- 日期：{lec['date']}", f"- 单元：{lec['unit']}"]
    slides = lec.get("slides") or lec.get("slides_expected")
    if slides:
        lines.append(f"- 课件：[slides.pdf](slides.pdf)（[原始链接]({BASE}{slides})）")
    if lec.get("video"):
        lines.append(f"- 视频：{lec['video']}")
    if lec.get("code"):
        lines.append(f"- 代码：{lec['code']}")
    if lec["readings"]:
        lines += ["", "## 阅读材料", ""] + [f"- {u}" for u in lec["readings"]]
    lines += ["", "## 笔记", "", "", "## 疑问 / 待深入", "", ""]
    return "\n".join(lines)


def main():
    force = "--force" in sys.argv
    lectures = json.loads((ROOT / "scripts" / "lectures.json").read_text())
    for lec in lectures:
        d = LECTURES / folder_name(lec)
        d.mkdir(parents=True, exist_ok=True)
        notes = d / "notes.md"
        if not notes.exists():
            notes.write_text(notes_template(lec), encoding="utf-8")
        slides = lec.get("slides") or lec.get("slides_expected")
        if not slides:
            print(f"{d.name}: 无课件")
            continue
        pdf = d / "slides.pdf"
        if pdf.exists() and not force:
            print(f"{d.name}: 已存在，跳过")
        else:
            print(f"{d.name}: {download(BASE + slides, pdf)}")
        render_referenced(d)
        render_zh(d)


if __name__ == "__main__":
    main()
