"""课程幻灯片中文译制：通用构建库 + 对照检查命令。

每讲只写一个 build.py（放在 <条目>/slides-zh/src/），内容只有「每页放什么」：

    import zh_slides                      # 查找顺序见 _find_lib()；build.py 开头有现成的样板
    d = zh_slides.Deck(__file__)
    d.page(5, "中文标题", "English title", zh_slides.bul(60, 150, 1160, ["要点 1", "要点 2"]))
    d.page(7, "…", "…", d.fig(7, (64, 236, 597, 547), 50, 175, 540) + zh_slides.at(50, 510, 540, "图注", cls="cap"))
    d.run()

运行 build.py：
    python3 -I build.py               # 生成全部 HTML、裁图，并渲染全部页面 → slides-zh/pNN.jpg
    python3 -I build.py p08 p34       # 生成全部 HTML，只渲染这几页（改完个别页时用）
    python3 -I build.py --no-render   # 只生成 HTML 和裁图

列出各页嵌入图片的位置（定裁剪框用）：
    python3 -I zh_slides.py boxes <条目>/lecture01.pdf 7,14,20-27

对照检查（左原版、右中文，每张 4 页）：
    python3 -I zh_slides.py check <条目>/slides-zh <输出目录> [5,6,29-31]

约定：
- 所有坐标都是「1280×720 渲染图」里的像素；裁剪框会按比例换算到 PDF 坐标。
- 原 PDF 在 slides-zh 的上一级：Obsidian 条目里叫 lectureNN.pdf，学习仓库里叫 slides.pdf。
- 生成物（src/*.html、src/slide.css、src/img/、pNN.jpg）都能由 build.py 重建；需要保存的只有 build.py。
- 依赖：pymupdf；渲染用 Google Chrome（headless）和 macOS 自带的 sips。
"""
import glob
import os
import shutil
import subprocess
import sys

import pymupdf

LIB = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


# ---------------- 纯 HTML 片段 ----------------
def at(x, y, w, html, style="", cls="note"):
    """绝对定位的文字块。cls：note（正文注释）/ cap（图注）。"""
    return f'<div class="{cls}" style="left:{x}px;top:{y}px;width:{w}px;{style}">{html}</div>'


def en(s, size=None):
    """灰色英文对照小字。"""
    st = f' style="font-size:{size}px"' if size else ""
    return f'<span class="en"{st}>{s}</span>'


def bul(x, y, w, items, size=None):
    """要点列表；元素可以是字符串，或 (要点, [子要点…])。"""
    st = f"font-size:{size}px;" if size else ""
    lis = []
    for it in items:
        if isinstance(it, tuple):
            head, subs = it
            lis.append(f'<li style="{st}">{head}<ul>' + "".join(f"<li>{s}</li>" for s in subs) + "</ul></li>")
        else:
            lis.append(f'<li style="{st}">{it}</li>')
    return f'<ul class="bul" style="left:{x}px;top:{y}px;width:{w}px">' + "".join(lis) + "</ul>"


def src_line(text):
    """左下角来源行。"""
    return f'<div class="src">{text}</div>'


# ---------------- 页面集合 ----------------
def _find_pdf(slides_zh):
    up = os.path.dirname(os.path.abspath(slides_zh))
    for pat in ("lecture*.pdf", "slides.pdf"):
        hits = sorted(glob.glob(os.path.join(up, pat)))
        if hits:
            return hits[0]
    sys.exit(f"找不到原 PDF：{up} 下应有 lectureNN.pdf 或 slides.pdf")


class Deck:
    def __init__(self, build_file):
        self.src = os.path.dirname(os.path.abspath(build_file))   # slides-zh/src
        self.root = os.path.dirname(self.src)                      # slides-zh
        self.pdf = _find_pdf(self.root)
        self.doc = pymupdf.open(self.pdf)
        self.S = self.doc[0].rect.width / 1280
        self.pages = {}
        os.makedirs(os.path.join(self.src, "img"), exist_ok=True)

    def crop(self, n, r, name=None, dpi=200):
        """从原 PDF 第 n 页裁出矩形 r=(x0,y0,x1,y1)，返回 HTML 里用的相对路径。"""
        name = name or f"p{n:02d}_{r[0]}_{r[1]}_{r[2]}_{r[3]}"
        path = os.path.join(self.src, "img", name + ".png")
        if not os.path.exists(path):
            self.doc[n - 1].get_pixmap(clip=pymupdf.Rect(*[v * self.S for v in r]), dpi=dpi).save(path)
        return f"img/{name}.png"

    def fig(self, n, r, x, y, w):
        """裁原图并放到 (x, y)，宽 w。"""
        return f'<div class="fig" style="left:{x}px;top:{y}px;width:{w}px"><img src="{self.crop(n, r)}"></div>'

    def page(self, n, zh, en_title, body, css=""):
        """登记一页：中文标题、英文对照标题、正文 HTML、本页额外 CSS。"""
        self.pages[n] = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><link rel="stylesheet" href="slide.css"><style>{css}</style></head><body>
<h1>{zh}<span class="en">{en_title}</span></h1>
{body}
<div class="zh-mark">中文译制 · 原幻灯片 p{n}</div><div class="pageno">{n}</div>
</body></html>"""

    def write(self):
        shutil.copyfile(os.path.join(LIB, "zh_slide.css"), os.path.join(self.src, "slide.css"))
        for n, html in self.pages.items():
            with open(os.path.join(self.src, f"p{n:02d}.html"), "w", encoding="utf-8") as f:
                f.write(html)
        stale = [p for p in glob.glob(os.path.join(self.src, "p*.html"))
                 if int(os.path.basename(p)[1:-5]) not in self.pages]
        for p in stale:
            os.remove(p)
        print(f"生成 HTML {len(self.pages)} 页" + (f"，删除过期 {len(stale)} 页" if stale else ""))

    def render(self, only=None):
        if not os.path.exists(CHROME):
            sys.exit("渲染需要 Google Chrome：" + CHROME)
        nums = sorted(self.pages) if not only else sorted(int(p.lstrip("p")) for p in only)
        for n in nums:
            html = os.path.join(self.src, f"p{n:02d}.html")
            png, jpg = os.path.join(self.root, f"p{n:02d}.png"), os.path.join(self.root, f"p{n:02d}.jpg")
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--window-size=1280,720", "--virtual-time-budget=2000", f"--screenshot={png}", "file://" + html],
                           capture_output=True)
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", png, "--out", jpg], capture_output=True, check=True)
            os.remove(png)
        print(f"渲染 {len(nums)} 页 → {self.root}/pNN.jpg")

    def run(self):
        args = sys.argv[1:]
        self.write()
        if "--no-render" not in args:
            self.render([a for a in args if a.startswith("p")])


# ---------------- 对照检查 ----------------
def _pages(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def check(slides_zh, out, spec=None):
    """左原版、右中文的逐页对照图，每张 4 页，存为 <输出目录>/对照_N.png。"""
    doc = pymupdf.open(_find_pdf(slides_zh))
    have = sorted(int(os.path.basename(p)[1:3]) for p in glob.glob(os.path.join(slides_zh, "p[0-9][0-9].jpg")))
    pages = [n for n in (_pages(spec) if spec else have) if n in have]
    os.makedirs(out, exist_ok=True)
    W, H, per = 640, 360, 4
    for k in range(0, len(pages), per):
        chunk = pages[k:k + per]
        sheet = pymupdf.open()
        pg = sheet.new_page(width=W * 2 + 30, height=(H + 24) * len(chunk))
        for i, n in enumerate(chunk):
            y = i * (H + 24) + 20
            left, right = pymupdf.Rect(10, y, 10 + W, y + H), pymupdf.Rect(20 + W, y, 20 + 2 * W, y + H)
            pg.show_pdf_page(left, doc, n - 1)
            pg.insert_image(right, filename=os.path.join(slides_zh, f"p{n:02d}.jpg"))
            for r in (left, right):
                pg.draw_rect(r, color=(.75, .75, .75), width=.5)
            pg.insert_text((10, y - 5), f"p{n}", fontsize=12, color=(1, 0, 0))
        path = os.path.join(out, f"对照_{k // per + 1}.png")
        pg.get_pixmap(dpi=110).save(path)
        print("对照图:", path, "页:", chunk)


def boxes(pdf, spec):
    """列出各页嵌入图片的位置（1280 宽坐标），作为 fig / crop 裁剪框的起点，比目测准。"""
    doc = pymupdf.open(pdf)
    s = 1280 / doc[0].rect.width
    for n in _pages(spec):
        bs = []
        for info in doc[n - 1].get_image_info():
            b = (pymupdf.Rect(info["bbox"]) * s) & pymupdf.Rect(0, 0, 1280, 720)
            if b.width > 15 and b.height > 15:
                bs.append(f"({b.x0:.0f}, {b.y0:.0f}, {b.x1:.0f}, {b.y1:.0f})")
        print(f"p{n}:", " ".join(bs) or "（无嵌入图片）")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "check":
        check(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif len(sys.argv) == 4 and sys.argv[1] == "boxes":
        boxes(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
