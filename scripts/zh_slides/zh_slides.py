"""课程幻灯片中文译制：通用构建库 + 版面检查 + 对照检查命令。

本文件的唯一正本在学习仓库 Stanford-Agent-Course/scripts/zh_slides/，改完在仓库里 commit。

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
每次运行都会同时生成 slides-zh/index.html：浏览器打开即可翻页浏览全部中文页
（← → / 空格 / 点击左右半边 / 滑动翻页，Home / End，E 切换 ../slides/ 下的英文原图，F 全屏，#p37 直达某页）。
渲染完会自动对渲染过的页做版面检查（见下），有错误时 build.py 以退出码 1 结束。

全量译制（覆盖检查）：中文版必须覆盖原 PDF 的每一页，页码与原版一一对应。build.py 每次运行都会列出
还没写的页；全量渲染（不带页码参数）时只要有缺页就以退出码 1 结束。
唯一允许不译的是「和前面重复的组件总图」：用 d.skip(18, same_as=3) 声明，覆盖检查放行，
翻页浏览页在 p18 的位置显示 p3 的中文版（声明记在生成物 src/skips.json 里）。也可以单独查：
    python3 -I zh_slides.py coverage <条目>/slides-zh

版面检查（在 Chrome 里实测文字位置，找出机器能判定的排版错误）：
    python3 -I zh_slides.py layout <条目>/slides-zh [5,6,29-31]
  错误：两块文字互相重叠；文字超出 1280×720 画面；文字被某个 overflow:hidden 的容器裁掉。
  提醒：文字压在图片上（文字或其容器有底色的视为有意遮盖，不提醒）；标题被省略号截断。
  只要有错误就以退出码 1 结束。没有错误才进入人工对照检查和插图。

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
from html import escape as html_escape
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


def agenda(items, done=0, objective=None, objective_en=None, top=160, gap=22, size=None):
    """「本讲概览」正文：items 为 [(中文, English, 分钟), …]；前 done 项已讲完（灰色）；objective 为学习目标。"""
    st = f"font-size:{size}px;" if size else ""
    lis = "".join(f'<li style="color:var(--accent);margin-bottom:{gap}px;{st}"><span style="color:{"#bbb" if i < done else "var(--ink)"}">{zh}（{m} 分钟）'
                  f' <span class="en" style="font-size:19px;{"color:#ccc" if i < done else ""}">{e}</span></span></li>'
                  for i, (zh, e, m) in enumerate(items))
    h = f'<ul class="bul" style="left:60px;top:{top}px;width:1160px">{lis}</ul>'
    if objective:
        h += at(60, 560, 1160, "<b class='red'>学习目标：</b>" + objective + ("<br>" + en("Learning Objective: " + objective_en, 17) if objective_en else ""),
                "font-size:24px;line-height:1.5")
    return h


def components(tools, hl=None, done=()):
    """智能体关键组件总图（Agents: Key Components）正文。tools：工具框里的斜体说明；
    hl：本节要讲的组件（红框），done：已讲过的组件（灰框）；取值 plan / mem / core / tools。"""
    frames = {"plan": (50, 130, 360, 80), "mem": (440, 130, 390, 80), "core": (50, 270, 780, 85), "tools": (50, 415, 780, 100)}
    frame = lambda k, c: (lambda x, y, w, h: f'<div class="abs" style="left:{x - 7}px;top:{y - 7}px;width:{w + 14}px;height:{h + 14}px;border:4px solid {c};border-radius:16px"></div>')(*frames[k])
    box = lambda x, y, w, h, bg, html: f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg};border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-size:24px">{html}</div>'
    vline = lambda x, y1, y2: f'<div class="abs" style="left:{x}px;top:{y1}px;height:{y2 - y1}px;border-left:2px solid #222"></div><div class="abs" style="left:{x - 6}px;top:{y2 - 4}px;font-size:12px">▼</div>'
    h = box(50, 130, 360, 80, "#8fd3f4", "<b>规划与推理</b>" + en("Planning &amp; Reasoning", 16))
    h += box(440, 130, 390, 80, "#bfe3a3", "<b>记忆</b>" + en("Memory", 16))
    h += box(50, 270, 780, 85, "#fbe0d3", "<b>LLM 核心</b>" + en("LLM Core", 16))
    h += box(50, 415, 780, 100, "#c9e8f5", f"<b>工具</b> <span class='en' style='font-size:16px'>Tools</span><i style='font-size:21px'>{tools}</i>")
    h += box(50, 575, 780, 70, "#d9cdea", "<div><b>智能体行动：</b><i>工具调用、交互、回复用户</i></div>")
    h += box(1000, 130, 240, 515, "#f6dede", "<b>环境</b><b style='font-size:20px'>（外部世界）</b>" + en("Environment", 16) + "<br><i style='font-size:21px;line-height:1.6'>桌面操作系统、<br>网页浏览器、<br>手机应用、<br>游戏、<br>数据库等</i>")
    h += vline(230, 210, 268) + vline(635, 210, 268) + vline(440, 355, 413) + vline(440, 515, 573)
    h += '<div class="abs" style="left:845px;top:300px;width:145px;border-top:2px solid #222"></div><div class="abs" style="left:838px;top:290px;font-size:14px">◀</div>'
    h += at(855, 255, 140, "观察 " + en("observe", 16), "font-size:22px;text-align:center")
    h += '<div class="abs" style="left:845px;top:610px;width:145px;border-top:2px solid #222"></div><div class="abs" style="left:982px;top:600px;font-size:14px">▶</div>'
    h += at(855, 565, 140, "行动 " + en("act", 16), "font-size:22px;text-align:center")
    h += "".join(frame(k, "#777") for k in done) + (frame(hl, "#c00000") if hl else "")
    return h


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


VIEWER = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
html, body { margin: 0; height: 100%; background: #1f1f1f; color: #ddd; overflow: hidden;
  font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", sans-serif; }
#stage { position: absolute; left: 0; right: 0; top: 0; bottom: 48px; display: flex; align-items: center; justify-content: center; }
#box { width: 1280px; height: 720px; flex: none; position: relative; background: #fff; box-shadow: 0 4px 24px rgba(0,0,0,.5); }
#box iframe, #box img { position: absolute; left: 0; top: 0; width: 1280px; height: 720px; border: 0; pointer-events: none; background: #fff; }
#bar { position: absolute; left: 0; right: 0; bottom: 0; height: 48px; display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 14px; }
#bar button, #bar select { background: #333; color: #eee; border: 1px solid #555; border-radius: 6px; padding: 5px 12px; font-size: 14px; cursor: pointer; }
#bar button:disabled { opacity: .35; cursor: default; }
#bar button.on { background: #8a2be2; border-color: #a76ee6; }
#title { position: absolute; left: 16px; color: #999; max-width: 30%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#help { position: absolute; right: 16px; color: #777; font-size: 12px; }
@media (max-width: 1250px) { #help { display: none; } }
@media (max-width: 900px) { #title { display: none; } #full { display: none; } }
</style></head><body>
<div id="stage"><div id="box"><iframe id="zh" title="中文幻灯片"></iframe><img id="en" alt="英文原图" hidden></div></div>
<div id="bar">
  <span id="title">__TITLE__</span>
  <button id="prev" title="上一页（←）">←</button>
  <select id="sel" title="跳到某页"></select>
  <span id="pos"></span>
  <button id="next" title="下一页（→）">→</button>
  <button id="lang" title="切换英文原图（E）">英文原图</button>
  <button id="full" title="全屏（F）">全屏</button>
  <span id="help">← → 翻页 · Home / End · E 原图 · F 全屏</span>
</div>
<script>
const PAGES = __PAGES__;
const $ = id => document.getElementById(id);
const pad = n => String(n).padStart(2, "0");
let i = 0, showEn = false, hasEn = true;

PAGES.forEach(([n, m]) => { const o = document.createElement("option"); o.value = n; o.textContent = "p" + n + (n === m ? "" : `（同 p${m}）`); $("sel").appendChild(o); });

function fit() {
  const st = $("stage"), s = Math.min(st.clientWidth / 1280, st.clientHeight / 720) * 0.97;
  $("box").style.transform = `scale(${s})`;
}
function show(k) {
  i = Math.max(0, Math.min(PAGES.length - 1, k));
  const [n, m] = PAGES[i];
  $("zh").src = `src/p${pad(m)}.html`;
  $("en").src = `../slides/p${pad(n)}.jpg`;
  $("en").hidden = !(showEn && hasEn);
  $("sel").value = n;
  $("pos").textContent = `${i + 1} / ${PAGES.length}`;
  $("prev").disabled = i === 0;
  $("next").disabled = i === PAGES.length - 1;
  history.replaceState(null, "", "#p" + n);
}
function toggleEn() {
  if (!hasEn) return;
  showEn = !showEn;
  $("lang").classList.toggle("on", showEn);
  $("lang").textContent = showEn ? "中文版" : "英文原图";
  $("en").hidden = !showEn;
}
$("en").onerror = () => { hasEn = false; showEn = false; $("en").hidden = true; $("lang").disabled = true; $("lang").title = "没有找到 ../slides/ 下的英文原图"; };
$("en").onload = () => { hasEn = true; $("lang").disabled = false; };
$("prev").onclick = () => show(i - 1);
$("next").onclick = () => show(i + 1);
const idx = n => PAGES.findIndex(p => p[0] === n);
$("sel").onchange = e => show(idx(+e.target.value));
$("lang").onclick = toggleEn;
$("full").onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
document.addEventListener("keydown", e => {
  if (e.target.tagName === "SELECT") return;
  const k = e.key;
  if (["ArrowRight", "ArrowDown", "PageDown", " "].includes(k)) { show(i + 1); e.preventDefault(); }
  else if (["ArrowLeft", "ArrowUp", "PageUp"].includes(k)) { show(i - 1); e.preventDefault(); }
  else if (k === "Home") show(0);
  else if (k === "End") show(PAGES.length - 1);
  else if (k === "e" || k === "E") toggleEn();
  else if (k === "f" || k === "F") $("full").click();
});
let x0 = null;
$("stage").addEventListener("touchstart", e => { x0 = e.touches[0].clientX; }, { passive: true });
$("stage").addEventListener("touchend", e => {
  if (x0 === null) return;
  const dx = e.changedTouches[0].clientX - x0; x0 = null;
  if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1));
});
$("stage").addEventListener("click", e => show(i + (e.clientX > innerWidth / 2 ? 1 : -1)));
addEventListener("resize", fit);
fit();
const h = /^#p(\\d+)$/.exec(location.hash);
show(h && idx(+h[1]) >= 0 ? idx(+h[1]) : 0);
</script>
</body></html>
"""


class Deck:
    def __init__(self, build_file, title="中文译制幻灯片"):
        self.title = title
        self.src = os.path.dirname(os.path.abspath(build_file))   # slides-zh/src
        self.root = os.path.dirname(self.src)                      # slides-zh
        self.pdf = _find_pdf(self.root)
        self.doc = pymupdf.open(self.pdf)
        self.S = self.doc[0].rect.width / 1280
        self.pages = {}
        self.skips = {}   # 页码 → 与之重复、沿用其中文版的前面某页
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

    def skip(self, n, same_as):
        """声明第 n 页是和前面第 same_as 页重复的组件总图，不单独译制。"""
        self.skips[n] = same_as

    def write(self):
        shutil.copyfile(os.path.join(LIB, "zh_slide.css"), os.path.join(self.src, "slide.css"))
        for n, html in self.pages.items():
            with open(os.path.join(self.src, f"p{n:02d}.html"), "w", encoding="utf-8") as f:
                f.write(html)
        stale = [p for p in glob.glob(os.path.join(self.src, "p*.html"))
                 if int(os.path.basename(p)[1:-5]) not in self.pages]
        for p in stale:
            os.remove(p)
        # 浏览页按原 PDF 顺序排：[页码, 中文 HTML 的页码]；重复页指向它沿用的那一页
        seq = sorted([[n, n] for n in self.pages] + [[n, m] for n, m in self.skips.items()])
        import json
        with open(os.path.join(self.src, "skips.json"), "w", encoding="utf-8") as f:
            json.dump({str(n): m for n, m in sorted(self.skips.items())}, f)
        viewer = VIEWER.replace("__TITLE__", html_escape(self.title)).replace("__PAGES__", str(seq))
        with open(os.path.join(self.root, "index.html"), "w", encoding="utf-8") as f:
            f.write(viewer)
        print(f"生成 HTML {len(self.pages)} 页" + (f"，删除过期 {len(stale)} 页" if stale else "") + "；翻页浏览：slides-zh/index.html")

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

    def missing(self):
        """原 PDF 里还没有登记中文页的页码。"""
        return [n for n in range(1, len(self.doc) + 1) if n not in self.pages and n not in self.skips]

    def run(self):
        args = sys.argv[1:]
        extra = sorted(n for n in self.pages if n > len(self.doc))
        if extra:
            sys.exit(f"页码超出原 PDF（共 {len(self.doc)} 页）：{_spec(extra)}")
        for n, m in self.skips.items():
            if n in self.pages or m not in self.pages or m >= n:
                sys.exit(f"skip({n}, same_as={m}) 不成立：第 {n} 页不能同时有中文版，且第 {m} 页必须在它前面、已有中文版")
        self.write()
        miss = self.missing()
        if miss:
            print(f"✗ 覆盖检查：原 PDF 共 {len(self.doc)} 页，还缺 {len(miss)} 页没有中文版：{_spec(miss)}")
        else:
            print(f"覆盖检查：原 PDF {len(self.doc)} 页全部有中文版"
                  + (f"（其中 {len(self.skips)} 页是重复的组件总图，沿用前面的中文版：" + "，".join(f"p{n}=p{m}" for n, m in sorted(self.skips.items())) + "）" if self.skips else ""))
        if "--no-render" not in args:
            only = [a for a in args if a.startswith("p")]
            self.render(only)
            nums = sorted(self.pages) if not only else sorted(int(p.lstrip("p")) for p in only)
            ok = layout(self.root, nums)
            if not ok or (miss and not only):
                sys.exit(1)


# ---------------- 对照检查 ----------------
def _pages(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def _spec(nums):
    """[1,2,3,5] → '1-3,5'。"""
    out, nums = [], sorted(nums)
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ",".join(f"{a}" if a == b else f"{a}-{b}" for a, b in out)


def coverage(slides_zh):
    """对照原 PDF 页数，列出 slides-zh 里还没有渲染图（pNN.jpg）或 HTML 的页；全部齐全时返回 True。"""
    total = len(pymupdf.open(_find_pdf(slides_zh)))
    jpg = set(_nums(glob.glob(os.path.join(slides_zh, "p*.jpg"))))
    html = set(_nums(glob.glob(os.path.join(slides_zh, "src", "p*.html"))))
    import json
    sk = os.path.join(slides_zh, "src", "skips.json")
    skips = {int(k): v for k, v in json.load(open(sk, encoding="utf-8")).items()} if os.path.exists(sk) else {}
    miss = [n for n in range(1, total + 1) if n not in skips and (n not in jpg or n not in html)]
    print(f"覆盖检查：原 PDF {total} 页，中文 HTML {len(html)} 页、渲染图 {len(jpg)} 页"
          + (f"，重复页沿用 {len(skips)} 页" if skips else "")
          + (f"；缺 {len(miss)} 页：{_spec(miss)}" if miss else "；全部齐全"))
    return not miss


def _nums(paths):
    """pNN.jpg / pNNN.html → 页码列表（页码可以是两位或三位）。"""
    stems = (os.path.splitext(os.path.basename(p))[0][1:] for p in paths)
    return sorted(int(s) for s in stems if s.isdigit())


def check(slides_zh, out, spec=None):
    """左原版、右中文的逐页对照图，每张 4 页，存为 <输出目录>/对照_N.png。"""
    doc = pymupdf.open(_find_pdf(slides_zh))
    have = _nums(glob.glob(os.path.join(slides_zh, "p*.jpg")))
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


# ---------------- 版面检查 ----------------
# 在页面里实测每段文字的实际位置（Range.getClientRects），按「最近的块级祖先」分组后两两比较。
LAYOUT_JS = r"""<script>
window.addEventListener("load", () => document.fonts.ready.then(function () {
  const W = 1280, H = 720, EPS = 2;
  const isBlock = el => !getComputedStyle(el).display.startsWith("inline");
  const blockOf = el => { while (el.parentElement && !isBlock(el)) el = el.parentElement; return el; };
  const opaque = el => { for (; el && el !== document.body; el = el.parentElement) {
    const c = getComputedStyle(el).backgroundColor; if (c && c !== "transparent" && !/,\s*0\)$/.test(c)) return true; } return false; };
  const desc = el => { const cls = typeof el.className === "string" && el.className ? "." + el.className.trim().split(/\s+/).join(".") : "";
    return el.tagName.toLowerCase() + cls; };
  const snip = el => el.textContent.replace(/\s+/g, " ").trim().slice(0, 18);
  const inter = (a, b) => { const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
    const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); return w > EPS && h > EPS; };
  // 收集文字块
  const blocks = new Map();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let t; (t = walker.nextNode());) {
    if (!t.nodeValue.trim()) continue;
    const p = t.parentElement; if (!p || ["SCRIPT", "STYLE"].includes(p.tagName)) continue;
    const st = getComputedStyle(p); if (st.visibility === "hidden" || st.display === "none") continue;
    const r = document.createRange(); r.selectNodeContents(t);
    // 行框比字形高：上下各收 15%，避免相邻行、箭头符号「碰边」误报
    const rects = [...r.getClientRects()].filter(x => x.width > 0.5 && x.height > 0.5)
      .map(x => ({left: x.left, right: x.right, top: x.top + x.height * 0.15, bottom: x.bottom - x.height * 0.15}));
    if (!rects.length) continue;
    const b = blockOf(p);
    if (!blocks.has(b)) blocks.set(b, []);
    blocks.get(b).push(...rects);
  }
  const errs = [], warns = [];
  const list = [...blocks.entries()];
  // 1. 文字与文字重叠
  for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
    const [a, ra] = list[i], [b, rb] = list[j];
    if (a.contains(b) || b.contains(a)) continue;
    if (ra.some(x => rb.some(y => inter(x, y))))
      errs.push(`文字重叠：${desc(a)}「${snip(a)}」 ↔ ${desc(b)}「${snip(b)}」`);
  }
  for (const [b, rs] of list) {
    // 2. 被 overflow:hidden 的容器裁掉（标题 h1 的省略号截断是有意设计，只提醒）
    let clipped = false;
    for (let el = b; el && el !== document.body && el !== document.documentElement; el = el.parentElement) {
      const st = getComputedStyle(el);
      if (st.overflowX === "visible" && st.overflowY === "visible") continue;
      const c = el.getBoundingClientRect();
      if (rs.some(x => x.left < c.left - EPS || x.right > c.right + EPS || x.top < c.top - EPS || x.bottom > c.bottom + EPS)) {
        if (el.tagName === "H1") warns.push(`标题被省略号截断：「${snip(el)}」`);
        else errs.push(`被容器裁掉：${desc(b)}「${snip(b)}」（容器 ${desc(el)}）`);
        clipped = true;
        break;
      }
    }
    // 3. 超出画面
    if (!clipped && rs.some(x => x.left < -EPS || x.top < -EPS || x.right > W + EPS || x.bottom > H + EPS))
      errs.push(`超出画面：${desc(b)}「${snip(b)}」`);
  }
  // 4. 文字压在图片上（有底色的视为有意遮盖）
  const imgs = [...document.images].map(im => im.getBoundingClientRect()).filter(x => x.width > 4);
  for (const [b, rs] of list) {
    if (opaque(b)) continue;
    if (rs.some(x => imgs.some(y => inter(x, y)))) warns.push(`文字压在图片上：${desc(b)}「${snip(b)}」`);
  }
  const pre = document.createElement("pre"); pre.id = "zh-layout"; pre.hidden = true;
  pre.textContent = JSON.stringify({errs, warns});
  document.body.appendChild(pre);
}));
</script>"""


def _layout_one(slides_zh, n):
    src = os.path.join(os.path.abspath(slides_zh), "src")
    html = os.path.join(src, f"p{n:02d}.html")
    tmp = os.path.join(src, f"_layout_p{n:02d}.html")
    with open(html, encoding="utf-8") as f:
        page = f.read()
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(page.replace("</body>", LAYOUT_JS + "</body>"))
    try:
        out = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                              "--window-size=1280,720", "--virtual-time-budget=2000", "--dump-dom", "file://" + tmp],
                             capture_output=True, text=True).stdout
    finally:
        os.remove(tmp)
    import json
    import re
    m = re.search(r'<pre id="zh-layout" hidden="">(.*?)</pre>', out, re.S)
    if not m:
        return {"errs": ["版面检查没有拿到结果（Chrome 未能打开页面？）"], "warns": []}
    from html import unescape
    return json.loads(unescape(m.group(1)))


def layout(slides_zh, nums=None):
    """逐页实测版面，打印错误和提醒；全部无错误时返回 True。"""
    from concurrent.futures import ThreadPoolExecutor
    if not os.path.exists(CHROME):
        sys.exit("版面检查需要 Google Chrome：" + CHROME)
    have = _nums(glob.glob(os.path.join(slides_zh, "src", "p*.html")))
    nums = [n for n in (nums or have) if n in have]
    with ThreadPoolExecutor(4) as ex:
        results = dict(zip(nums, ex.map(lambda n: _layout_one(slides_zh, n), nums)))
    bad = 0
    for n, r in results.items():
        for e in r["errs"]:
            print(f"  ✗ p{n:02d} {e}")
        for w in r["warns"]:
            print(f"  · p{n:02d} {w}")
        bad += bool(r["errs"])
    nwarn = sum(len(r["warns"]) for r in results.values())
    print(f"版面检查 {len(nums)} 页：" + (f"{bad} 页有错误（✗），需修好再插图" if bad else "无错误")
          + (f"；{nwarn} 条提醒（·），对照原页确认是否有意" if nwarn else ""))
    return bad == 0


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
    elif len(sys.argv) == 3 and sys.argv[1] == "coverage":
        sys.exit(0 if coverage(sys.argv[2]) else 1)
    elif len(sys.argv) in (3, 4) and sys.argv[1] == "layout":
        sys.exit(0 if layout(sys.argv[2], _pages(sys.argv[3]) if len(sys.argv) == 4 else None) else 1)
    else:
        print(__doc__)
