"""课堂笔记版 PPT：把课堂笔记（notes.md）里插入的中文幻灯片，按笔记中的顺序集合成一个翻页页面。

翻页页面和 slides-zh/index.html 完全一样（← → 翻页、E 英文原图、F 全屏），只是页序换成笔记里出现的页。
录课时讲这个版本，不用从头讲原 PPT。生成物 slides-zh/notes-deck.html 只留本地，不上传（.gitignore）。

用法：
    python3 -I notes_deck.py ~/Claude/Stanford-Agent-Course/lectures/01-*
（参数是讲次目录；要求 notes.md 和 slides-zh/index.html 都已存在）
"""
import json
import re
import sys
from pathlib import Path


def main(lecture_dir):
    d = Path(lecture_dir).expanduser()
    notes = (d / "notes.md").read_text(encoding="utf-8")
    full = (d / "slides-zh" / "index.html").read_text(encoding="utf-8")

    m = re.search(r"^const PAGES = (\[.*\]);$", full, re.M)
    if not m:
        sys.exit("slides-zh/index.html 里找不到 PAGES 列表，翻页页面的格式可能变了")
    same_as = {n: k for n, k in json.loads(m.group(1))}  # 原页码 → 实际显示的中文页（处理 d.skip）

    order = []
    for n in re.findall(r"slides-zh/p(\d+)\.jpg", notes):
        n = int(n)
        if n not in order:
            order.append(n)
    if not order:
        sys.exit("notes.md 里没有插入中文幻灯片（slides-zh/pNN.jpg）")
    missing = [n for n in order if n not in same_as]
    if missing:
        sys.exit(f"笔记引用的页在 index.html 里没有：{missing}")

    pages = json.dumps([[n, same_as[n]] for n in order])
    out = full.replace(m.group(0), f"const PAGES = {pages};")
    out = re.sub(r"<title>(.*?)</title>", r"<title>\1 · 课堂笔记版</title>", out, count=1)
    out = re.sub(r'(<span id="title">)(.*?)(</span>)', r"\1\2 · 课堂笔记版\3", out, count=1)
    dst = d / "slides-zh" / "notes-deck.html"
    dst.write_text(out, encoding="utf-8")
    print(f"已生成 {dst}：{len(order)} 页（原 PPT 共 {len(same_as)} 页）")
    print("页序：" + " ".join(f"p{n}" for n in order))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
