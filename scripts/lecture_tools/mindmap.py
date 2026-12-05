"""按中文幻灯片生成一讲的 XMind 思维导图。

两个子命令：

  text  <slides-zh 目录>            逐页抽出中文幻灯片（src/pNN.html）的文字，供整理大纲用
  build <大纲.txt> <输出.xmind>      把缩进大纲生成 .xmind 文件（XMind 2020+ 的 content.json 格式）

大纲格式：每行一个主题，每级缩进两个空格；第一行是中心主题（例如「1. Agent 系统导论」）。
生成的导图用括号图结构（org.xmind.ui.brace.right），和总导图「CS329Z Agent 工程」一致。

用法示例：
  python3 -I mindmap.py text  ~/Claude/Stanford-Agent-Course/lectures/01-*/slides-zh > /tmp/l01.txt
  python3 -I mindmap.py build lectures/01-*/mindmap.txt lectures/01-*/mindmap.xmind
"""
import html
import json
import re
import sys
import uuid
import zipfile
from pathlib import Path


def page_text(path):
    t = path.read_text(encoding="utf-8")
    t = re.sub(r"(?s)<(style|script).*?</\1>", "", t)
    t = re.sub(r"<br\s*/?>|</(p|li|div|h\d|td|tr)>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    # 去掉每页左下角的「中文译制 · 原幻灯片 pN」和页码
    return [l for l in lines if not l.startswith("中文译制") and not l.isdigit()]


def cmd_text(deck):
    src = Path(deck).expanduser() / "src"
    pages = sorted(src.glob("p*.html"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
    if not pages:
        sys.exit(f"没找到 {src}/pNN.html")
    for p in pages:
        print(f"=== {p.stem}")
        print("\n".join(page_text(p)))


def topic(title):
    return {"id": uuid.uuid4().hex, "class": "topic", "title": title}


def parse(lines):
    root, stack = None, []
    for no, raw in enumerate(lines, 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if indent % 2:
            sys.exit(f"第 {no} 行缩进不是 2 的倍数：{raw!r}")
        depth, node = indent // 2, topic(raw.strip())
        if root is None:
            if depth:
                sys.exit("第一行（中心主题）不能缩进")
            root, stack = node, [node]
            continue
        if depth == 0 or depth > len(stack):
            sys.exit(f"第 {no} 行缩进层级不对：{raw!r}")
        stack = stack[:depth]
        stack[-1].setdefault("children", {"attached": []})["attached"].append(node)
        stack.append(node)
    if root is None:
        sys.exit("大纲是空的")
    return root


def count(t):
    return 1 + sum(count(c) for c in t.get("children", {}).get("attached", []))


def cmd_build(outline, out):
    root = parse(Path(outline).read_text(encoding="utf-8").splitlines())
    root["structureClass"] = "org.xmind.ui.brace.right"
    sheet = {"id": uuid.uuid4().hex, "class": "sheet", "title": "括号图", "rootTopic": root}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("content.json", json.dumps([sheet], ensure_ascii=False))
        z.writestr("metadata.json", json.dumps({"creator": {"name": "mindmap.py", "version": "1"}}))
        z.writestr("manifest.json", json.dumps({"file-entries": {"content.json": {}, "metadata.json": {}}}))
    first = [c["title"] for c in root.get("children", {}).get("attached", [])]
    print(f"已生成 {out}：中心主题「{root['title']}」，{len(first)} 个分支，共 {count(root)} 个主题")
    print("分支：" + "、".join(first))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "text":
        cmd_text(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "build":
        cmd_build(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
