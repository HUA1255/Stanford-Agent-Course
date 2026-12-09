"""CS329Z Lecture 15（LLM-as-Judge & Evaluation Infrastructure，主讲 John Yang）中文译制幻灯片：每页放什么。

通用函数（裁图、排版、渲染、对照检查）在共享库 zh_slides.py 里，用法见其文件头。
    python3 -I build.py            # 生成全部 HTML 并渲染全部页面
    python3 -I build.py p08 p34    # 只重新渲染这几页
"""
import os
import sys


def _find_lib():
    """共享库查找顺序：环境变量 ZH_SLIDES_LIB → 本讲所在仓库的 scripts/zh_slides（在仓库里运行时）→ 本机学习仓库（在 Obsidian 条目里运行时）。"""
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.environ.get("ZH_SLIDES_LIB", ""),
             os.path.join(here, "..", "..", "..", "..", "scripts", "zh_slides"),
             os.path.expanduser("~/Claude/Stanford-Agent-Course/scripts/zh_slides")]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "zh_slides.py")):
            return os.path.abspath(c)
    sys.exit("找不到共享库 zh_slides.py；可以用环境变量 ZH_SLIDES_LIB 指定所在目录")


sys.path.insert(0, _find_lib())
import zh_slides  # noqa: E402
from zh_slides import at, bul, en, src_line  # noqa: E402

d = zh_slides.Deck(__file__, title="CS329Z Lecture 15 · 大模型当评委与评测基础设施")
FOOT = (40, 648, 400, 700)  # 原页左下角的课程页脚（斯坦福标志 + 课程名），裁图时用白块盖住


def fig(n, r, x, y, w):
    """裁原图；裁剪框碰到原页页脚时，在对应位置盖一块白底。"""
    h = d.fig(n, r, x, y, w)
    k = w / (r[2] - r[0])
    x0, y0, x1, y1 = max(r[0], FOOT[0]), max(r[1], FOOT[1]), min(r[2], FOOT[2]), min(r[3], FOOT[3])
    if x0 < x1 and y0 < y1:
        h += (f'<div class="abs" style="left:{x + (x0 - r[0]) * k:.0f}px;top:{y + (y0 - r[1]) * k:.0f}px;'
              f'width:{(x1 - x0) * k:.0f}px;height:{(y1 - y0) * k + 1:.0f}px;background:#fff"></div>')
    return h


BOTTOM = 645  # 图片底边不超过这里（下面是来源行和左下角译制标记）
TOP = 185     # 副标题下面，正文从这里开始
RED = "#9b1c1c"
GREEN = "#2e7d32"
BLUE = "#1f5fbf"
PURPLE = "#7b1fa2"
ORANGE = "#c77700"

# 本讲自己的样式：类名加前缀 l15-，不和共享库的绝对定位类重名
CSS = """
.l15-tab { position:absolute; border-collapse:collapse; }
.l15-tab th, .l15-tab td { border:1px solid #bbb; padding:8px 12px; font-size:19px; line-height:1.35; text-align:left; vertical-align:middle; }
.l15-tab th { background:#f3f3f3; }
.l15-box { position:absolute; border:2px solid #888; background:#f3f3f3; text-align:left; border-radius:6px;
           display:flex; flex-direction:column; justify-content:flex-start; line-height:1.45; padding:12px 16px; }
.l15-cbox { position:absolute; border:2px solid #888; background:#f3f3f3; text-align:center; border-radius:6px;
            display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.35; }
.l15-code { position:absolute; background:#1e1e1e; color:#e6e6e6; padding:16px 20px; border-radius:6px;
            font-family:"SF Mono", Menlo, Consolas, monospace; font-size:16px; line-height:1.6; white-space:pre; }
.l15-sub { position:absolute; font-size:22px; line-height:1.5; color:#555; }
.l15-chip { display:inline-block; border:2px solid; border-radius:6px; text-align:center; font-weight:700; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def tbox(x, y, w, h, html, size=20, style=""):
    return f'<div class="l15-box" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def cbox(x, y, w, h, html, size=20, style=""):
    return f'<div class="l15-cbox" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def arrow_r(x1, x2, y, color="#555"):
    return box(x1, y, x2 - x1 - 8, 0, f"border-top:2px solid {color}") + at(x2 - 12, y - 11, 16, "▶", f"font-size:12px;color:{color}")


def arrow_d(x, y1, y2, color="#555"):
    return box(x, y1, 0, y2 - y1 - 8, f"border-left:2px solid {color}") + at(x - 6, y2 - 14, 16, "▼", f"font-size:12px;color:{color}")


def SUB(t, y=108):
    return f'<div class="l15-sub" style="left:56px;top:{y}px;width:1170px">{t}</div>'


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=TOP, wmax=820, x=30, size=16, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, bx, notes, y=TOP, bottom=520, wmax=1180, size=16):
    """上图下注。"""
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    w = fit_w(bx, y, wmax, bottom)
    h = int(w * bh / bw)
    return fig(n, bx, (1280 - w) // 2, y, w) + at(50, y + h + 12, 1180, notes, f"font-size:{size}px")


def table(rows, x, y, w, size=19, widths=None, cell_style=None, style=""):
    h = f'<table class="l15-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if i == 0 else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            ex = cell_style(i, j) if cell_style else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{ex}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


def divider(n, zh, en_text):
    page(n, "", "", at(80, 260, 1120, zh + "<br>" + en(en_text, 26), "font-size:54px;text-align:center;line-height:1.5"))


def paper(n, title, sub, body, cite="", en_title=""):
    """论文页：中文标题 + 副标题（动机 / 方法 / 发现）+ 图 + 来源行。"""
    page(n, title, en_title or title, SUB(sub) + body + (src_line("来源：" + cite) if cite else ""))


def M(t):
    return f"<u>动机</u>：{t}"


def ME(t):
    return f"<u>方法</u>：{t}"


def F(t):
    return f"<u>发现</u>：{t}"


def cards(items, y=TOP + 20, h=150, size=19, color=RED, bg="#fbe3e3", x0=50, gap=20, w=None):
    """一排带色边的卡片：items = [(标题, 正文)]。"""
    n = len(items)
    w = w or (1180 - (n - 1) * gap) // n
    s = ""
    for i, (t, body) in enumerate(items):
        s += tbox(x0 + i * (w + gap), y, w, h, f"<b style='color:{color};font-size:{size + 2}px'>{t}</b><span style='margin-top:8px'>{body}</span>",
                  size, f"background:{bg};border-color:{color}")
    return s


def spectrum(left, right, items, y=TOP + 40, h=200, lc=GREEN, rc=PURPLE, size=18):
    """上面一条从左到右的箭头轴，下面一排卡片：items = [(标题, 正文, 边框色, 底色)]。"""
    n = len(items)
    w = (1180 - (n - 1) * 16) // n
    s = at(56, y - 50, 1160, f"<b style='color:{lc}'>{left}</b><span style='float:right'><b style='color:{rc}'>{right}</b></span>", "font-size:19px")
    s += box(60, y - 16, 1150, 0, "border-top:2px solid #555") + at(1205, y - 27, 16, "▶", "font-size:12px;color:#555")
    for i, (t, body, c, bg) in enumerate(items):
        s += tbox(50 + i * (w + 16), y, w, h, f"<b style='color:{c};font-size:{size + 3}px'>{t}</b><span style='margin-top:6px;color:{c}'>{body}</span>",
                  size, f"background:{bg};border-color:{c}")
    return s


# ============================== 开场 ==============================
page(1, "", "",
     at(60, 150, 1160, "CS 329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:34px;text-align:center")
     + at(60, 225, 1160, "大模型当评委与评测基础设施<br>" + en("LLM-as-Judge &amp; Evaluation Infrastructure", 30),
          f"font-size:60px;font-weight:800;color:{RED};text-align:center;line-height:1.35")
     + at(60, 430, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center")
     + at(60, 490, 1160, "2026-11-11 · 本讲主讲：John Yang", "font-size:20px;color:#666;text-align:center"))

page(2, "本讲路线图", "Roadmap",
     at(56, 120, 1160, "大模型当评委与评测基础设施" + en(" LLM-as-Judge &amp; Evaluation Infrastructure", 18), f"font-size:26px;font-weight:700;color:{RED}")
     + bul(60, 175, 560, ["动机（7 分钟）" + en(" Motivation", 17),
                          "评分器类型（13 分钟）" + en(" Grader Types", 17),
                          "大模型当评委（35 分钟）" + en(" LM-as-a-Judge", 17)], 25)
     + bul(660, 175, 580, ["偏差与验证评判（20 分钟）" + en(" Biases + Validate Judgment", 17),
                           "处理非确定性（5 分钟）" + en(" Handle Nondeterminism", 17)], 25)
     + at(40, 400, 1200, "<b>一句话总结：</b>上一讲讨论了智能体基准的高层概念和最佳实践。这一讲深入<b>验证</b>的细节："
          "通用做法、它们的机制，以及怎样保证评判可靠、客观。",
          "font-size:24px;line-height:1.6;border:2px solid #111;padding:16px 22px"))

# ============================== 动机 ==============================
divider(3, "动机", "Motivation")


def formulation(hl=False):
    """上一讲的任务形式化总图（问题陈述 → 智能体 → 环境 → 提交 → 验证）；hl=True 时绿框标出验证。"""
    ICON = lambda t, w=240: f"<span style='display:inline-block;width:{w}px;background:#fff;border-radius:6px;padding:6px 10px;margin:4px 0;font-size:17px;text-align:left'>{t}</span>"
    s = at(40, 210, 250, "<b style='font-size:20px'>问题陈述</b>", "text-align:center")
    s += at(40, 250, 250, "我在跑这条命令：<br><code style='font-size:12px'>ffmpeg -i input.mp4 -vf scale=1280:720 output.mp4</code><br>"
            "我以为输出视频应该是 1280×720，结果太大了（1920×1080）。能帮我查一下吗？也许看看 <code style='font-size:12px'>parse_args.py</code>？",
            f"font-size:14px;line-height:1.5;background:#fbe3e3;color:{RED};padding:10px 12px;height:220px")
    s += at(40, 490, 250, "<i>描述要完成什么……</i>", "font-size:15px;text-align:center")
    s += arrow_r(295, 330, 360)
    s += cbox(335, 290, 150, 150, "<span style='font-size:50px'>🤖</span><b>智能体</b><span style='font-size:13px;color:#666'>ReAct！</span>", 18, "border-radius:75px;background:#f5f5f5")
    s += at(335, 490, 150, "<i>智能体读题</i>", "font-size:15px;text-align:center")
    s += arrow_r(490, 530, 360)
    s += at(530, 210, 280, "<b style='font-size:20px'>环境</b>", "text-align:center")
    s += cbox(530, 250, 280, 220, ICON("⌨️ 终端") + ICON("🌐 浏览器") + ICON("📦 模拟器") + ICON("🌄 真实世界"), 17, "background:#d6ecf7;border-color:#9cc9e3;border-radius:4px")
    s += at(530, 480, 280, "<i>在环境里工作</i><br><span style='font-size:12px'>（发出行动，接收观察）</span>", "font-size:15px;text-align:center")
    s += arrow_r(815, 850, 360)
    s += cbox(855, 290, 120, 120, "<span style='font-size:40px'>&lt;/&gt;</span><b>提交</b>", 18, "border-radius:60px;background:#f5f5f5")
    s += arrow_r(980, 1010, 360)
    s += at(1010, 210, 250, "<b style='font-size:20px'>验证</b>", "text-align:center")
    s += cbox(1010, 250, 250, 160, ICON("🧪 单元 / 端到端测试", 220) + ICON("⚖️ 评分细则 Rubrics", 220) + ICON("👍 偏好 Preference", 220),
              16, "background:#d4f0d8;border-color:#9fd3a6;border-radius:4px")
    s += at(1010, 420, 250, f"<span style='color:{GREEN}'>✓ 通过</span>　　<span style='color:{RED}'>✗ 失败</span>", "font-size:22px;text-align:center")
    s += at(1000, 480, 270, "<i>然后给智能体的工作打分</i>", "font-size:15px;text-align:center")
    if hl:
        s += box(996, 195, 272, 330, f"border:3px solid {GREEN}")
    return s


for n, hl in ((4, False), (5, True)):
    page(n, "动机", "Motivation", SUB("回顾上一讲：基准的<b>任务形式化</b>有 3 个组成部分。") + formulation(hl))

C6 = [("查找事实", "BrowseComp", "answer == gold"), ("修 bug", "SWE-bench", "pytest all pass"), ("下单", "Tau-bench", "order in orders.db?")]
p6 = ""
for i, (a, b, code) in enumerate(C6):
    x = 50 + i * 400
    p6 += at(x, 210, 380, f"<b style='font-size:22px'>{a}</b><br><span style='color:#666;font-size:18px'>{b}</span>")
    p6 += at(x, 290, 380, f"<code>{code}</code>", "background:#000;color:#fff;font-size:22px;padding:10px 14px;font-weight:700")
    p6 += at(x, 360, 380, "用代码检查", f"background:#e8f5e9;border:2px solid #9fd3a6;color:{GREEN};font-size:20px;padding:6px 14px")
p6 += at(50, 450, 1180, "但只用代码检查就够了吗？", "font-size:24px;text-align:center;border:2px solid #111;padding:10px")
page(6, "动机", "Motivation",
     SUB("有哪几类验证技术？一种流行的做法，是把期望的行为写成确定性的检查，也就是<b>单元测试</b>。") + p6)

YEL, YELB = "#9a7d00", "#fff3c4"
page(7, "动机", "Motivation",
     SUB("但很多智能体任务没有确定的、唯一的解。")
     + spectrum("确定性，用代码 Deterministic, Code", "抽象，靠判断 Abstract, Judgment",
                [("查找事实", "BrowseComp", GREEN, "#e8f5e9"), ("修 bug", "SWE-bench", GREEN, "#e8f5e9"),
                 ("写一篇论文", "Write a Paper", YEL, YELB), ("代码可读性更好", "Better Code Readability", YEL, YELB),
                 ("做一部好剧", "Make a great TV Show", PURPLE, "#f1e4f7")], y=225, h=120, size=17)
     + at(56, 385, 1160, "单元测试可能覆盖不到……", "font-size:22px")
     + bul(60, 430, 560, ["2 个以上有效答案，超出参考答案", "过程，超出结果"], 22)
     + bul(660, 430, 560, ["质量，超出正确性", "部分得分，超出通过 / 失败"], 22))

TP = "background:#e8f5e9;border-color:#9fd3a6;color:#2e7d32"
ER = f"background:#fbe3e3;border-color:{RED};color:{RED}"
page(8, "动机", "Motivation",
     SUB("评分器没校准好，也可能人为地压低或抬高基准分数。")
     + at(560, 185, 640, "评分器的判定", "font-size:22px;text-align:center")
     + at(560, 220, 320, "正确", "font-size:22px;font-weight:700;text-align:center")
     + at(880, 220, 320, "错误", "font-size:22px;font-weight:700;text-align:center")
     + at(240, 330, 300, "实际上，<br>解法是", "font-size:22px;text-align:center")
     + at(420, 280, 120, "正确", "font-size:22px;font-weight:700;text-align:right")
     + at(420, 420, 120, "错误", "font-size:22px;font-weight:700;text-align:right")
     + cbox(560, 260, 300, 120, "<b>真阳性</b>" + en("True Positive", 14), 24, TP)
     + tbox(880, 260, 320, 120, "<b>假阴性：</b>在 τ²-bench 上，Claude Opus 4.5 找到了一个更好的解法，评分器没有考虑到。[Anthropic 博客]", 16, ER)
     + tbox(560, 395, 300, 130, "<b>假阳性：</b>在 SWE-bench 上，有些补丁通过了 F2P 测试，却没通过没登记的 P2P 测试 [Wang 2025]", 16, ER)
     + cbox(880, 395, 320, 130, "<b>真阴性</b>" + en("True Negative", 14), 24, TP)
     + at(60, 560, 1160, "注：F2P = fail-to-pass，修复前失败、修复后应通过的测试；P2P = pass-to-pass，修复前后都应通过的测试。", "font-size:16px;color:#666"))

XS = "❌ ✅ ❌ ❌ ✅"
page(9, "动机", "Motivation",
     SUB("智能体是非确定性的。同一个任务尝试多次，有的会失败，有的会成功。怎样把这种方差算进去？")
     + box(140, 200, 1000, 0, "border-top:1.5px solid #aaa")
     + at(56, 230, 1160, f"假设你让智能体在一个任务上跑了 5 次（rollout / trial），结果是：{XS}", "font-size:24px")
     + at(56, 290, 1160, "这个结果怎么报告？", "font-size:24px")
     + bul(60, 345, 1160, ["<b>平均（40%）</b>：表达每次尝试的期望成功率。",
                           "<b>至少成功一次（是）</b>：说明智能体<i>到底</i>有没有能力解出这个任务。",
                           "<b>每次都成功（否）</b>：说明能不能放心依赖这个智能体。"], 23))


def hides(n, recall=False):
    pre = "<b>回顾</b>：" if recall else ""
    K = f"<b style='color:{GREEN}'>k</b>"
    page(n, "处理非确定性" if recall else "动机", "Handling Nondeterminism" if recall else "Motivation",
         at(56, 108, 1160, f"{pre}假设一个任务跑了 5 次，结果是：{XS}", "font-size:24px")
         + at(56, 160, 1160, "这个结果怎么报告？", "font-size:24px")
         + bul(60, 215, 1180, [f"<b>平均（40%）</b>：表达每次尝试的期望成功率。<br>⇒ <i>掩盖了</i>：每次尝试是在抛硬币？还是各个任务要么总通过、要么总失败？",
                               f"<b>至少成功一次（是）</b>：说明智能体<i>到底</i>有没有能力解出这个任务。<br>⇒ <i>掩盖了</i>：运气，以及重试的成本。如果重试次数 {K} 可以随便加呢？",
                               f"<b>每次都成功（否）</b>：说明能不能放心依赖这个智能体。<br>⇒ <i>掩盖了</i>：差一点就成功的情况，以及可能的基础设施故障。{K} 越大越趋近 0%。"], 23))


hides(10)

page(11, "动机", "Motivation",
     SUB("今天每一节都围绕几个关键问题：怎样为一个基准 / 任务搭建可靠、公平的验证器。")
     + bul(60, 200, 1160, ["<b>评分器类型</b>：有哪几种评分器？各在什么时候用？",
                           "<b>大模型当评委</b>：什么时候需要大模型当评委？怎么搭？",
                           "<b>偏差与验证评判</b>：怎样确保评判结果值得信任？",
                           "<b>处理非确定性</b>：多次运行之间有方差，怎么把它算进去？"], 25))

# ============================== 评分器类型 ==============================
divider(12, "评分器类型", "Grader Types")

G, R, Y = f"color:{GREEN}", f"color:#d32f2f", f"color:{ORANGE}"
T13 = [["", "成本", "速度", "可靠", "灵活性", "规模", "细腻度"],
       ["代码", "便宜", "快", "是", "低", "高", "低"],
       ["人工", "昂贵", "慢", "部分", "高", "低", "高"],
       ["LM 评委", "中等", "快", "部分", "高", "高", "高"]]
COL13 = {"便宜": G, "快": G, "是": G, "高": G, "低": R, "昂贵": R, "慢": R, "部分": Y, "中等": Y}
page(13, "评分器类型", "Grader Types",
     SUB("按任务不同，各种评分器在<b>有意义地分析任务产物</b>这件事上效果不一，成本也各不相同。")
     + table(T13, 50, 190, 1180, 21, cell_style=lambda i, j: (("font-weight:700;" if j == 0 else "") + COL13.get(T13[i][j], "")) if i else "")
     + at(56, 420, 1160, "每种评分器都可以看两样东西：", "font-size:22px")
     + cbox(50, 470, 570, 60, "<b>最终环境状态</b>" + en(" Final Environment State", 15), 22, "flex-direction:row;background:#d6e4f7;border-color:#1f3fbf;color:#1f3fbf")
     + cbox(660, 470, 570, 60, "<b>轨迹</b>" + en(" Trajectory", 15), 22, "flex-direction:row;background:#d6e4f7;border-color:#1f3fbf;color:#1f3fbf"))

CODE14 = """def grade(env, transcript):
  # 结果：修复生效了吗？
  ok = run('pytest tests/') == 0
  # 结果：订单在吗？
  ok &= env.db.has_order('u42')
  # 轨迹：核验过身份吗？
  ok &= 'verify_id' in transcript.tools
  return ok"""
page(14, "基于代码的评分器", "Code Based Graders",
     SUB("把确定性检查写成可运行的脚本，作用在环境或对话记录（transcript）上。")
     + at(60, 200, 500, "<b>常见检查</b>", "font-size:22px")
     + bul(60, 250, 560, ["字符串 / 正则匹配", "单元测试（F2P、P2P）", "环境状态检查", "静态分析", "工具调用检查（调用过 X 吗？）"], 22)
     + f'<div class="l15-code" style="left:660px;top:200px;width:540px">{CODE14}</div>')

BLU, BLUB = "#1f3fbf", "#d6e4f7"
OR, ORB = "#d4801f", "#fbe6d0"
page(15, "基于代码的评分器", "Code Based Graders",
     SUB("不同任务的单元测试，检查的是一次 rollout 里的不同部分。")
     + spectrum("检查代码库 Checks Codebase", "检查环境 Checks Environment",
                [("SWE-bench", "检查仓库自带的 F2P + P2P 测试", BLU, BLUB),
                 ("Terminal-Bench", "检查在容器里运行的、针对本任务的测试", BLU, BLUB),
                 ("τ-bench", "检查数据库最终状态是否等于期望状态", OR, ORB),
                 ("OSWorld", "检查每个任务的脚本，查看文件、配置、应用状态", OR, ORB)], y=240, h=200, lc=BLU, rc=OR, size=19))

page(16, "基于代码的评分器", "Code Based Graders",
     SUB("但面向代码的评分并不完美！它们只抓得到它们抓的东西，多一点也没有。")
     + cards([("规定性强 Prescriptive", "如果检查的是某个函数或类，解法就<i>必须</i>有这个函数或类。"),
              ("静态 Static", "测试不会随时间演进。一旦写好，就「定死了」。"),
              ("简化 Reductive", "测试没覆盖到的东西，都会默认被记为「通过」。")], y=210, h=200, size=21, color="#d32f2f"))

UI17 = (at(690, 200, 520, "<b>哪个回答更好？</b>", "font-size:21px")
        + cbox(710, 245, 230, 130, "<b style='font-size:16px'>回答 A</b>"
               + "<span style='display:block;width:180px;height:8px;background:#ddd;margin:8px'></span>" * 3, 16, "background:#fafafa;border-color:#999;justify-content:flex-start;padding-top:10px")
        + cbox(960, 245, 230, 130, "<b style='font-size:16px'>回答 B</b>"
               + "<span style='display:block;width:180px;height:8px;background:#ddd;margin:8px'></span>" * 3, 16, "background:#fafafa;border-color:#999;justify-content:flex-start;padding-top:10px")
        + cbox(710, 400, 150, 44, "<b>A 更好</b>", 16, f"border-radius:22px;background:#fff;border-color:{ORANGE};color:{ORANGE}")
        + cbox(875, 400, 150, 44, "<b>平局</b>", 16, f"border-radius:22px;background:#fff;border-color:{ORANGE};color:{ORANGE}")
        + cbox(1040, 400, 150, 44, "<b>B 更好</b>", 16, f"border-radius:22px;background:#fff;border-color:{ORANGE};color:{ORANGE}")
        + box(680, 190, 540, 280, f"border:3px solid #a0522d;border-radius:10px"))
page(17, "人工评分器", "Human Graders",
     SUB("由人直接评判工作成果，对更开放的任务很有效。")
     + at(60, 200, 560, "<b>常见形式</b>", "font-size:22px")
     + bul(60, 250, 580, ["专家评审（领域专家）", "众包投票（许多非专家）", "成对偏好：A 对 B", "实际使用：真实用户和智能体一起工作，然后打分"], 22)
     + UI17)

page(18, "人工评分器", "Human Graders",
     SUB("不同的评测，按主题去找不同的人群。")
     + cards([("Chatbot Arena", "<u>谁</u>：匿名大众<br><u>怎么评</u>：在两个匿名模型的回答之间投票<br><u>分数</u>：票数汇总成 Elo 等级分"),
              ("GDPval", "<u>谁</u>：44 个职业的从业专家<br><u>怎么评</u>：盲比模型和人类专家交付的成果<br><u>分数</u>：对专家的胜率"),
              ("Co-Gym（Real）", "<u>谁</u>：带着自己任务的真实用户<br><u>怎么评</u>：在共享工作区里和智能体协作，然后打分<br><u>分数</u>：结果 + 协作过程")],
             y=200, h=260, size=20, color="#7a5c00", bg=YELB))

page(19, "人工评分器", "Human Graders",
     SUB("人工投票是金标准（最贴近真实），但收集要花时间。")
     + cards([("昂贵 Expensive", "每个新模型都要重新找一轮评分人。<br>每次评测要几天或几周。"),
              ("意见不一 Disagreement", "两个评分人可能给出不同判定。<br>要报告标注者间一致性（inter-annotator agreement）。"),
              ("难以重跑 Hard to Rerun", "评分人群体和情境会变，结果无法精确复现。<br>会话无法重放。")], y=200, h=230, size=20, color="#d32f2f"))

page(20, "大模型当评委", "LM-as-a-Judge Graders",
     SUB("用 LM 代替人工评分！给 LM 一份评分细则（rubric）作为提示。")
     + at(60, 200, 520, "<b>常见检查</b>", "font-size:22px")
     + bul(60, 250, 560, ["基于参考：和标准答案一致吗？", "细则打分：打 1–10 分", "成对比较：哪个更好？", "断言：关于输出的这句话成立吗？"], 22)
     + tbox(660, 200, 560, 230, f"<b style='color:{PURPLE}'>评委提示 Judge prompt</b>"
            "<span>给定 [问题]、智能体的 [回答] 和 [正确答案]，只判断最终答案是否一致。</span>"
            f"<b style='color:{PURPLE};margin-top:10px'>评委输出 Judge output</b>"
            "<code style='font-size:15px'>extracted_answer: …<br>reasoning: …<br><b>correct: yes</b></code>", 17,
            f"background:#f6effb;border-color:{PURPLE};border-radius:12px"))

PU, PUB = PURPLE, "#efe4f7"
page(21, "大模型当评委", "LM-as-a-Judge Graders",
     SUB("各个基准要求模型做的判断有多少，差别很大。")
     + spectrum("具体：一致吗？ Specific: Does it match?", "开放式偏好 Open-ended Preferences",
                [("BrowseComp / HLE", "<u>评委看到</u><br><span style='color:#333'>回答 + 标准答案</span><br><u>判断</u><br><span style='color:#333'>最终答案是否等价？</span>", PU, PUB),
                 ("MT-bench", "<u>评委看到</u><br><span style='color:#333'>多轮对话</span><br><u>判断</u><br><span style='color:#333'>打 1–10 分，或从两个里挑更好的</span>", PU, PUB),
                 ("AlpacaEval", "<u>评委看到</u><br><span style='color:#333'>模型的回答 vs. 参考回答</span><br><u>判断</u><br><span style='color:#333'>哪个更好（长度控制胜率）</span>", PU, PUB)],
                y=240, h=230, lc="#111", rc="#111", size=19))

page(22, "大模型当评委", "LM-as-a-Judge Graders",
     SUB("规模化像代码，评判像人，但两者的问题它都继承了。")
     + cards([("非确定性 Non-deterministic", "同样的输入可能得到不同判定。<br>用多个评委，或多次采样。"),
              ("有偏差 Biased", "偏爱某些位置、更长的回答、它自己的风格。<br>偏差怎么处理？"),
              ("需要校准 Needs Calibration", "它的好坏取决于和人的一致程度。<br>后面会讲怎样让评判对齐。")], y=200, h=220, size=20, color="#d32f2f"))

DOT = lambda c: f"<span style='display:inline-block;width:22px;height:22px;border-radius:11px;background:{c}'></span>"
GR = "#e6e6e6"
ROWS23 = [("SWE-bench", 1, 0, 0), ("τ-bench", 1, 0, 0), ("OSWorld", 1, 0, 0), ("BrowseComp", 0, 0, 1), ("MT-Bench", 0, 0, 1),
          ("Chatbot Arena", 0, 1, 0), ("GDPval", 0, 1, 1), ("Co-Gym (Real)", 0, 1, 0)]
p23 = at(880, 190, 110, "<b style='color:#2a6fdb'>代码</b>", "font-size:18px;text-align:center")
p23 += at(990, 190, 110, "<b style='color:#a0571d'>人工</b>", "font-size:18px;text-align:center")
p23 += at(1100, 190, 110, f"<b style='color:{PURPLE}'>LM 评委</b>", "font-size:18px;text-align:center")
for i, (name, c, h, l) in enumerate(ROWS23):
    y = 228 + i * 48
    p23 += at(670, y, 210, name, "font-size:19px")
    for j, (on, col) in enumerate(((c, "#2a6fdb"), (h, "#a0571d"), (l, PURPLE))):
        p23 += at(924 + j * 110, y, 30, DOT(col if on else GR))
page(23, "小结", "Summary",
     SUB("评测有时会组合多种评分器：能用确定性的代码单元测试就用；必要时用 LM；人工要用得审慎。")
     + tbox(40, 200, 600, 300, "<span>把评测结果汇总到一起，有几种方式：</span>"
            "<span style='margin-top:10px'>• <b>全部通过</b>：测试通过，<i>并且</i> LM 按细则判断代码整洁</span>"
            "<span style='margin-top:6px'>• <b>加权</b>：各项分数加起来达到阈值</span>"
            "<span style='margin-top:6px'>• <b>校准</b>：人工抽查 LM 的评判，保持一致</span>", 21, "background:#fff;border-color:#333;border-radius:0")
     + p23)

# ============================== 大模型当评委 ==============================
divider(24, "大模型当评委", "LM-as-a-Judge")

page(25, "大模型当评委", "LM-as-a-Judge",
     SUB("回顾一下「大模型当评委」这种评分方式是怎样出现、怎样发展的。")
     + bul(60, 190, 1170, ["<b>[阶段 1] NLP 指标</b>：LM 能取代传统 NLP 任务（如对话生成、文本摘要）的指标吗？",
                           "<b>[阶段 2] 人类偏好</b>：LM 能以忠于人类倾向的方式，判断哪个补全更好吗？",
                           "<b>[阶段 3] 人类行动</b>：LM 能像人一样和数字世界或真实世界交互，并根据这些交互做出有意义的判断吗？"], 24))

divider(26, "[阶段 1] NLP 指标", "[Phase 1] NLP Metrics")

paper(27, "G-Eval", M("LLM 评价开放式文本，能比 n-gram 重叠做得更好吗？"),
      fb(27, (100, 215, 1180, 650), "<b>左：文本摘要</b>（文档 → 摘要）。<b>右：对话生成</b>：给出事实（如「蜘蛛侠由 Stan Lee 创作」），"
         "看一段围绕蜘蛛侠的多轮对话，上半段是收敛思维（Convergent Thinking），下半段是发散思维（Divergent Thinking）。",
         y=180, bottom=560, size=18),
      "Liu et al., “G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment,” EMNLP 2023")

paper(28, "G-Eval", ME("把评价标准（如「连贯性」）交给 GPT-4，让它先写出自己打算怎么评，再给 1–5 分。"
                      "最终分 = 按 1、2、3、4、5 各自的概率加权平均。"),
      fig(28, (70, 250, 715, 650), 30, 185, 620)
      + fig(28, (755, 255, 1140, 472), 680, 185, 400)
      + at(680, 420, 560, "<b>左：G-Eval 框架。</b>任务介绍 + 评价标准 → 自动生成思维链（Auto CoT）评价步骤；"
           "输入上下文是新闻文章，输入目标是摘要；G-Eval 给出各分值的概率，加权求和得到最终分（图中示例 2.59）。<br><br>"
           "<b>右上：提示开头。</b>「你会看到为一篇新闻文章写的一份摘要，任务是按一个指标给摘要打分……」<br><br>"
           "<b>例：</b>给定新闻文章 + AI 摘要，GPT-4 给事实一致性打 1–5 分。", "font-size:16px"))

paper(29, "G-Eval", F("在摘要任务上和人类评分的 Spearman 相关为 0.514，大幅领先以往指标。早期预警：它可能偏爱 LLM 写的文本。"),
      fb(29, (75, 250, 1205, 650), "<b>左（表 1）：</b>SummEval 上各指标与人类评分的摘要级 Spearman（ρ）和 Kendall-Tau（τ）相关，四个维度：连贯性、一致性、流畅度、相关性。"
         "ROUGE 系列平均 ρ 约 0.17–0.21，BERTScore 0.225，UniEval 0.474，<b>G-EVAL-4 平均 ρ 0.514</b>。"
         "<b>右（图 2）：</b>G-EVAL-4 给人写摘要和 GPT-3.5 摘要的平均分，按人类评委的偏好分三组（人写更好 / LLM 写更好 / 一样好）；三组里 GPT-3.5 摘要的分都更高。",
         y=180, bottom=540, size=16))

paper(30, "GPTScore", M("只给出某个方面的自然语言描述，生成式 LM 能给文本的任意方面打分吗？"),
      fb(30, (150, 245, 1130, 650), "<b>图 2：GPTScore 框架。</b>评估协议由任务说明（Task Specification）和方面定义（Aspect Definition）组成，"
         "填进模板，可以再加示范样本；输入要评的文本后，用 LM 算出分数。图中以摘要任务的相关性（REL）和信息量（INF）两个方面为例。",
         y=180, bottom=560, size=17),
      "Fu et al., “GPTScore: Evaluate as You Desire,” NAACL 2024 (arXiv Feb 2023)")

paper(31, "GPTScore", ME("用描述该方面的指令（如「为……写一份摘要」）提示 LM，再看 LM 认为候选文本作为续写的概率有多高，以此打分。"),
      fr(31, (180, 255, 1100, 650), "<b>表：GPTScore 考察的方面。</b>每行是一个方面、适用任务和定义。<br><br>"
         "任务缩写：Summ = 摘要，Diag = 对话，D2T = 数据到文本，MT = 机器翻译。<br><br>"
         "方面举例：语义覆盖（COV）、事实性（FAC）、一致性（CON）、信息量（INF）、连贯性（COH）、相关性（REL）、流畅度（FLU）、准确性（ACC）、"
         "多维质量指标（MQM）；对话类还有有趣（INT）、吸引人（ENG）、具体（SPE）、正确（COR）、语义得体（SEM）、可理解（UND）、"
         "纠错（ERR）、多样（DIV）、深度（DEP）、讨喜（LIK）、灵活（FLE）、好奇（INQ）。", wmax=760, size=16))

paper(32, "GPTScore", F("测了 19 个 LM（80M–175B）、4 类任务、22 个方面、37 个数据集：在指令里写明任务和方面，分数更可靠。"),
      fb(32, (140, 250, 1140, 650), "<b>左（图 4）：</b>基于 GPT3 的各变体在机器翻译（MQM-2020）上的结果，三个方面：准确性（ACC）、流畅度（FLU）、MQM；"
         "VAL / IST / IDM 是不同的提示设置，红线是各变体的平均表现。"
         "<b>右（表 5）：</b>GPT3、GPT2、OPT、FT5 在 BAGEL 和 SFRES（数据到文本）上的平均 Spearman 相关，分信息量（INF）、自然度（NAT）、流畅度（FLU）。",
         y=180, bottom=545, size=16))

paper(33, "LLM 能代替人工评测吗？", M("人工评测难以复现、也不稳定。LLM 能填写和人类评分员一模一样的问卷吗？"),
      fr(33, (250, 250, 1030, 650), "<b>图：</b>左边是任务说明、样本和问题（例：给一段故事片段打分，"
         "「这段故事的语法正确程度如何？1–5 分，1 最低」）。<br><br>右上：交给<b>人工评测</b>，评分员勾选 1–5。<br><br>"
         "右下：同样的内容交给 <b>LLM 评测</b>（如 GPT3），LLM 输出理由和分数（图中「我给这段的语法打 4 分，没有大的语法错误……」）。",
         wmax=780, size=17),
      "Chiang &amp; Lee, “Can Large Language Models Be an Alternative to Human Evaluations?” ACL 2023",
      "Can LLMs Replace Human Evaluation?")

paper(34, "LLM 能代替人工评测吗？", ME("把给专家评分员（英语教师）的同一套说明、样本和问题交给 LLM，任务是故事生成和对抗攻击。"),
      fr(34, (220, 268, 1070, 692), "<b>左：</b>开放式故事生成：按一个简短提示写一个短故事。用 WritingPrompts 数据集（短提示 + Reddit 上人写的故事）；"
         "实验里用 LLM 评测和人工评测，给人写的故事和故事生成模型写的故事打分。<br><br>"
         "<b>右：四个属性和对应问题</b><br>1. 语法正确性：故事片段的文字语法正确程度如何？<br>2. 衔接性：故事片段里的句子衔接得好吗？<br>"
         "3. 喜爱度：你有多喜欢这段故事？<br>4. 相关性：读一下写这段故事用的提示，故事片段和提示有多相关？", wmax=760, size=16),
      en_title="Can LLMs Replace Human Evaluation?")

paper(35, "LLM 能代替人工评测吗？", F("LLM 给文本排序的方式和专家一致，换指令措辞、换采样都很稳定。但对不自然的文本，它比专家宽松。"),
      fr(35, (285, 258, 995, 650), "<b>表 1：</b>LLM 评测和人工评测对人写故事、GPT-2 生成故事的结果。每个属性给出 Likert 平均分（下标是标准差）"
         "和三位标注者之间的一致性 IAA（Krippendorff α，下标 % 是三人完全一致的比例）。<br><br>"
         "评测者：Human（人）、T0、curie、davinci、ChatGPT。<br><br>"
         "例：语法正确性上，人给人写故事 3.76、给 GPT-2 故事 3.56；davinci 分别是 4.22 和 4.07，都比人打得高。", wmax=740, size=16),
      en_title="Can LLMs Replace Human Evaluation?")

# ---- 阶段 2 ----
divider(36, "[阶段 2] 人类偏好", "[Phase 2] Human Preferences")

page(37, "[阶段 2] 人类偏好", "[Phase 2] Human Preferences",
     at(56, 120, 1160, "阶段 1 问的是 LM 能不能取代文本指标。阶段 2 问：<b>LM 能判断人们会更喜欢哪个输出吗？</b>", "font-size:24px;line-height:1.5")
     + at(56, 200, 1160, "1. 能从人类偏好里学出一个评委吗？<br>2. 用提示驱动的 LM 能代替人类评分员吗？<br>3. 怎样让这些评委更好、更可信？", "font-size:24px;line-height:1.8")
     + at(56, 380, 1160, "<b>一句话</b>：同一个偏好评委，既可以给模型<b>打分</b>（评测），也可以给它<b>奖励</b>（训练）。接下来的论文两种用法都会讲！",
          "font-size:24px;line-height:1.6"))

paper(38, "简要回顾", "用神经方法模仿人类，已经有很长的历史。",
      fb(38, (40, 200, 1250, 620), "<b>左：</b>论文《Deep Reinforcement Learning from Human Preferences》（作者 Paul F Christiano、Jan Leike、Tom B Brown、"
         "Miljan Martic、Shane Legg、Dario Amodei；OpenAI / DeepMind）。<b>右（图 2）：</b>MuJoCo 模拟机器人任务（walker、hopper、swimmer、cheetah 等）上的结果，"
         "比较用真实人类反馈（紫）、用预言机给的合成反馈（蓝色系）和直接用真实奖励（橙）做强化学习。",
         y=150, bottom=520, size=17),
      "Christiano, Paul F., et al. “Deep reinforcement learning from human preferences.” NeurIPS 2017", "A Brief Primer")

paper(39, "从人类反馈中学习摘要", M("ROUGE 和参考摘要只是粗略的质量替代指标。能不能训练一个模型预测人类偏好，再针对它去优化？"),
      fb(39, (40, 255, 1240, 655), "<b>左：</b>论文首页（作者 Nisan Stiennon、Long Ouyang、Jeff Wu、Daniel M. Ziegler、Ryan Lowe、Chelsea Voss、Alec Radford、Dario Amodei、Paul Christiano），"
         "下面是同一批作者的后续工作《Training language models to follow instructions with human feedback》。"
         "<b>右（摘要，黄色高亮）：</b>用人类偏好训练模型去优化，可以显著提升摘要质量；在 Reddit 帖子 TL;DR 数据集上，"
         "这样训练的模型明显超过人写的参考摘要，也超过大得多、只做监督学习微调的模型。",
         y=180, bottom=520, size=16),
      "Stiennon et al., “Learning to summarize from human feedback,” NeurIPS 2020", "Learning to summarize from human feedback")

page(40, "从人类反馈中学习摘要", "Learning to summarize from human feedback",
     at(40, 120, 340, "<u>方法</u>：收集人类对摘要的两两比较，训练一个奖励模型来预测人更喜欢哪一个，再把它当作奖励，用强化学习微调摘要模型。", "font-size:23px;line-height:1.6")
     + fig(40, (360, 140, 1195, 655), 400, 110, 840)
     + at(40, 470, 340, "<b>图 2 三步：</b><br>① 收集人类反馈：从 TL;DR 取帖子，多个策略各写摘要，挑两份给人评哪份更好；<br>"
          "② 训练奖励模型：奖励模型给每份摘要算出 r，loss = log(σ(r<sub>j</sub> − r<sub>k</sub>))；<br>③ 用 PPO 训练策略：策略 π 写摘要，奖励模型打分，用 PPO 更新策略。",
          "font-size:15px"))

paper(41, "从人类反馈中学习摘要", F("摘要胜过人写的参考摘要和更大的监督学习模型；奖励模型比 ROUGE 更能预测人类偏好，并能迁移到新闻。"),
      fb(41, (100, 255, 1180, 655), "<b>左（图 1）：</b>在 TL;DR 数据集上，人们更喜欢模型摘要而不是人写参考摘要的比例，横轴是模型大小（1.3B–12.9B）。"
         "虚线 0.5 = 参考摘要；人类反馈（橙）在 0.6–0.7，监督学习（绿）约 0.4，只预训练（蓝）约 0.2–0.36。"
         "<b>右（图 3）：</b>四个维度（总体、覆盖度、连贯性、准确性）的评分，比较参考摘要、人类反馈、监督学习、只预训练。",
         y=180, bottom=530, size=16),
      en_title="Learning to summarize from human feedback")

paper(42, "InstructGPT", M("把「从人类反馈中学习摘要」的策略推广到摘要以外。"),
      fb(42, (40, 240, 1240, 650), "<b>左（摘要，黄色高亮）：</b>本文展示了一条让语言模型在大量任务上对齐用户意图的路：用人类反馈微调。"
         "先用标注员写的提示和通过 OpenAI API 提交的提示，收集标注员示范的期望行为，用来监督微调 GPT-3；再收集对模型输出的排序，进一步微调。"
         "<b>中（表 1）：</b>API 提示数据集的用途分布：生成 45.6%、开放问答 12.4%、头脑风暴 11.2%、聊天 8.4%、改写 6.6%、摘要 4.2%、分类 3.5%、其他 3.5%、封闭问答 2.6%、抽取 1.9%。"
         "<b>右（表 2）：</b>示例提示（头脑风暴、生成、改写）。",
         y=160, bottom=480, size=16),
      "Ouyang, Long, et al. “Training language models to follow instructions with human feedback.” NeurIPS 2022")

page(43, "InstructGPT", "InstructGPT",
     at(30, 200, 340, "<u>方法</u>：「从人类反馈中学习摘要」提出的 3 步，在通用场景下也行得通！", "font-size:26px;line-height:1.6")
     + fig(43, (380, 140, 1240, 655), 390, 100, 860)
     + at(30, 440, 340, "<b>三步：</b><br>① 收集示范数据，训练监督策略（SFT）；<br>② 收集比较数据（标注员把多个输出从好到差排序），训练奖励模型（RM）；<br>"
          "③ 用强化学习（PPO）针对奖励模型优化策略。", "font-size:16px"))

paper(44, "InstructGPT", F("标注员更喜欢 1.3B InstructGPT 的输出，而不是比它大 100 倍的 175B GPT-3。它也更真实、更少有害内容，退步很小。"),
      fb(44, (30, 255, 1250, 645), "<b>左：</b>各模型对 175B SFT 的胜率随模型大小（1.3B、6B、175B）变化；上下两排分别是留出标注员和训练标注员，左右两列是 GPT 分布和 Instruct 分布的提示。"
         "PPO、PPO-ptx（橙、红）最高。<b>右（图 4）：</b>API 分布上的元数据结果：尝试正确的指令、遵守明确约束、幻觉（越低越好）、使用适合客服助手的语言。"
         "和 GPT-3 相比，PPO 模型更适合客服场景，更能遵守约束，更少「幻觉」。",
         y=180, bottom=530, size=16))

paper(45, "MT-Bench + Chatbot Arena", M("评判聊天机器人时，LM 能代替人类偏好吗？"),
      fr(45, (200, 235, 1080, 640), "<b>上（论文节选）：</b>这些模型常用 RLHF 训练，本身就和人有很强的对齐。作者把这种做法叫做「<i>LLM-as-a-judge</i>」；"
         "以前的博客和其他工作里试过，但还没有系统研究。<br><br>"
         "<b>下（表 1）：MT-bench 的多轮问题示例</b><br>• 写作：第 1 轮写一篇夏威夷旅行博客；第 2 轮把回答改写成每句都以字母 A 开头。<br>"
         "• 数学：已知 f(x) = 4x³ − 9x − 14，求 f(2)；再找出使 f(x) = 0 的 x。<br>"
         "• 知识：讲讲 GDP、通胀、失业率之间的关系；再像对五岁小孩一样解释一遍。", wmax=720, size=16),
      "Zheng et al., “Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena,” NeurIPS 2023")

page(46, "MT-Bench + Chatbot Arena", "MT-Bench + Chatbot Arena",
     at(56, 110, 560, "<u>方法</u>：", "font-size:24px")
     + bul(60, 160, 540, ["收集人类偏好（80 道多轮 MT-Bench 题 + Chatbot Arena 投票）", "然后测试 3 种评委形式："], 24)
     + bul(80, 380, 520, ["<b>成对比较</b>：给 LLM 评委一个问题和两个回答，判断哪个更好，或判平局。",
                          "<b>单答打分</b>：让 LLM 评委直接给一个回答打分。",
                          "<b>参考引导打分</b>：有时给评委一份参考解法更好，例如数学题。"], 18)
     + fig(46, (600, 40, 1268, 650), 660, 100, 580)
     + src_line("右图：MMLU 题目（美联储在二级市场买债券会怎样？）和追问，LLaMA-13B（A）与 Vicuna-13B（B）作答，GPT-4 判断 B 更好，A 的回答重复、缺少例子。"))

paper(47, "MT-Bench + Chatbot Arena", F("GPT-4 和人的一致率超过 80%，和人与人之间的一致率相当。但它有位置偏差、冗长偏差、自我偏好偏差。"),
      fb(47, (130, 255, 1150, 615), "<b>表 2：不同 LLM 评委的位置偏差。</b>一致性 = 交换两个助手的顺序后判定不变的比例；「偏向第一个」= 评委偏爱第一个答案的比例；「错误」= 输出格式不对。"
         "例：Claude-v1 默认提示下一致性只有 23.8%，75.0% 的情况偏向第一个；GPT-4 一致性最高，65.0%。",
         y=185, bottom=530, size=17))

paper(48, "MT-Bench + Chatbot Arena", F("GPT-4 和人的一致率超过 80%，和人与人之间的一致率相当。但它有位置偏差、冗长偏差、自我偏好偏差。"),
      fb(48, (20, 290, 1260, 530), "<b>表 7：各模型分类别的胜率</b>（写作、角色扮演、推理、数学、编程、抽取、理工、人文）。"
         "GPT-4 在所有类别领先（如写作 61.2%、人文 72.2%），然后依次是 GPT-3.5、Vicuna-13B、LLaMA-13B。",
         y=200, bottom=470, size=18))

paper(49, "Prometheus", M("能训练一个开源模型按评分细则来评判吗？（而不用 GPT-4）"),
      fb(49, (20, 205, 1240, 650), "<b>左（摘要节选）：</b>用强大的闭源 LLM（如 GPT-4）当长文本评估器已成为事实标准，但它闭源、版本不受控、成本高。"
         "本文提出完全开源的 13B 评估模型 Prometheus，配上合适的参考材料时评估能力和 GPT-4 相当；训练数据是新构建的 Feedback Collection。"
         "<b>右：</b>三种评估方式对比：传统 LLM 评估（准确率、EM、Rouge）、粗粒度评估（GPT-4 按有用性 / 无害性打分）、"
         "细粒度评估（用户自定义评分细则，Prometheus）；后者开源、可复现、便宜。",
         y=165, bottom=500, size=16),
      "Kim et al., “Prometheus: Inducing Fine-grained Evaluation Capability in Language Models,” ICLR 2024")

paper(50, "Prometheus", ME("在 Feedback Collection（1K 条评分细则、20K 条指令、100K 条 GPT-4 反馈）上微调 Llama-2-Chat-13B；输入里包含评分细则和参考答案。"),
      fb(50, (50, 250, 1230, 668), "<b>左：</b>输入的四个部分：指令、待评回答、自定义评分细则、参考答案（5 分答案）；输出两部分：反馈（类似思维链的理由）和 1–5 的整数分。"
         "<b>右（图 2）：</b>Feedback Collection 一条样本的组成（例：为提供网上银行服务的金融科技创业公司写商业策略），加上评分细则和参考答案，用 GPT-4 的反馈训练，就能得到一个强的开源评估 LM。",
         y=185, bottom=530, size=16))

page(51, "Prometheus", "Prometheus",
     at(40, 105, 640, "<u>发现</u>：在 45 份自定义评分细则上和人的 Pearson 相关 0.897，与 GPT-4（0.882）相当，远高于 GPT-3.5（0.392）。", "font-size:22px;line-height:1.5")
     + fig(51, (40, 290, 670, 648), 30, 250, 620)
     + at(40, 610, 620, "<b>左：</b>LLM 评估器与人类评分的 Pearson 相关，列是 总体 / Feedback Collection（未见）/ MT Bench / Vicuna Bench。", "font-size:14px")
     + fig(51, (740, 28, 1240, 680), 690, 95, 360)
     + at(1060, 120, 200, "<b>右：</b>人类指出的反馈问题分布：<br>"
          f"■ 和分数不一致<br>■ 太笼统抽象<br>■ 过度乐观<br>■ 和回答无关<br>■ 过度苛刻<br>■ 和评分细则无关<br><br>"
          "（图例自上而下，颜色从深紫到黄）", "font-size:14px"))

page(52, "评分细则长什么样？", "Briefly, what do rubrics look like? [Pointwise vs. Pairwise]",
     SUB("逐点打分 vs. 成对比较：问评委有两种问法，「这个有多好？」或「哪个更好？」")
     + at(40, 160, 1200, "<b>提示</b>：给一个 10 岁小孩解释天为什么是蓝的。", "font-size:21px;background:#eee;border:1.5px solid #aaa;padding:8px 14px")
     + tbox(40, 225, 585, 105, "<span><b>回答 A</b>：「阳光照到空气分子上，波长越短的光瑞利散射越强，大约 ∝ 1/λ⁴。」</span>", 19, "background:#eee;border-color:#aaa")
     + tbox(655, 225, 585, 105, "<span><b>回答 B</b>：「阳光里混着所有颜色。空气把蓝光弹来弹去最多，所以天上到处都有蓝光照进你的眼睛。」</span>", 19, "background:#eee;border-color:#aaa")
     + tbox(40, 350, 585, 230, f"<span><b style='color:{BLUE}'>逐点打分</b>：给每个回答按量表打分</span>", 20, f"background:#dbe7f7;border-color:{BLUE}")
     + tbox(655, 350, 585, 230, f"<span><b style='color:{ORANGE}'>成对比较</b>：比较，哪个更好？</span>", 20, f"background:#fbe6d0;border-color:{ORANGE}")
     + "".join(cbox(70, y, 130, 40, "回答 " + t, 16, "background:#fff") + arrow_r(205, 245, y + 20) + cbox(250, y, 110, 40, "评委", 16, f"background:#f1e4f7;border-color:{PURPLE}")
               + arrow_r(365, 405, y + 20) + cbox(410, y, 120, 40, f"<b style='color:{BLUE}'>4 / 5</b>", 20, f"background:#fff;border-color:{BLUE}") for t, y in (("A", 420), ("B", 490)))
     + cbox(690, 450, 150, 44, "<b>A vs. B</b>", 18, "background:#fff") + arrow_r(845, 890, 472) + cbox(895, 450, 120, 44, "评委", 16, f"background:#f1e4f7;border-color:{PURPLE}")
     + arrow_r(1020, 1065, 472) + cbox(1070, 450, 130, 44, f"<b style='color:{GREEN}'>B ✓</b>", 20, f"background:#e8f5e9;border-color:{GREEN}"))

page(53, "[阶段 2] 人类偏好", "[Phase 2] Human Preferences",
     at(56, 120, 1160, "<b>LM 能判断人们会更喜欢哪个输出吗？</b>", "font-size:24px")
     + at(56, 175, 1160, "1. 能从人类偏好里学出一个评委吗？<br><span style='padding-left:60px;color:#555'>从人类反馈中学习摘要、InstructGPT</span><br>"
          "2. 用提示驱动的 LM 能代替人类评分员吗？<br><span style='padding-left:60px;color:#555'>MT-bench 与 Chatbot Arena</span><br>"
          "3. 怎样让这些评委更好、更可信？<br><span style='padding-left:60px;color:#555'>Prometheus</span>", "font-size:24px;line-height:1.9"))

# ---- 阶段 3 ----
divider(54, "[阶段 3] 人类行动", "[Phase 3] Human Actions")

page(55, "[阶段 3] 人类行动", "[Phase 3] Human Actions",
     at(56, 120, 1160, "阶段 2 基本是单轮、以对话为中心的。阶段 3 问：<b>LM 能评判智能体的行动及其效果，而不只是它说的话吗？</b>", "font-size:24px;line-height:1.5")
     + bul(60, 215, 1160, ["LM 能判断一条智能体轨迹有没有成功吗？", "评委能像智能体一样，自己去检查环境吗？", "和人类专家比，这些评委有多可靠？"], 23)
     + at(56, 400, 1160, "<b>一句话</b>：试着评判行动、环境和轨迹（不只是消息）。和阶段 2 一样，同一个评委既能给智能体打分（评测），也能给它奖励（训练）。",
          "font-size:23px;line-height:1.6"))

paper(56, "WebVoyager", M("真实网站没有答案表，也没有数据库可查。VLM 能看着智能体做了什么，判断它是否成功吗？"),
      fb(56, (180, 250, 1100, 650), "<b>图 1：WebVoyager 的整体流程。</b>它接收人分配的网页任务，自动在线浏览。每一步根据截图和网页元素文字（元素类型和内容）"
         "选择行动（思考 → 行动 → 观察）；任务完成后把答案返回给用户。例：用户问「在 Amazon 上买 PS4 的两年保修要多少钱？」，"
         "智能体在 Amazon 上操作，找到 PS4 的两年保修价格，返回「$30.99」。",
         y=185, bottom=540, size=17),
      "He et al., “WebVoyager: Building an End-to-End Web Agent with Large Multimodal Models,” ACL 2024")

paper(57, "WebVoyager", ME("保存智能体浏览过程的截图，再让 GPT-4V 评判这条轨迹和最终答案；同时请人给同样的任务打分，用来检验评委。"),
      fb(57, (30, 248, 1240, 715), "<b>左：</b>一条轨迹的截图序列（在 Apple 网站上：点击 → 输入「Smart Folio for iPad」→ 点击 → 输入邮编 → 给出答案）。"
         "<b>右（图 2）：</b>提供给智能体的网页截图示例：给网页上大部分可交互元素加边框，并在左上角标数字编号。",
         y=185, bottom=545, size=17))

paper(58, "WebVoyager", F("WebVoyager 在真实网站上成功率 59.1%（纯文本版 40.1%）；GPT-4V 评委给的分整体上和人的标注很接近（57.1%），"
                         "但个别网站能差 10 个百分点以上。"),
      fb(58, (25, 315, 1255, 580), "<b>表：各网站上的任务成功率</b>（节选 8 个网站：Allrecipes、Amazon、Apple、ArXiv、GitHub、Booking、ESPN、Coursera）。"
         "前三行是人工评测：GPT-4（All Tools）、纯文本 WebVoyager、WebVoyager；带 * 的行是自动评测，括号外是三次平均，下标是标准差。"
         "例：Booking 上人工评 WebVoyager 43.2%，GPT-4V 评委（WebVoyager*）给 32.6%。",
         y=210, bottom=480, size=17))

paper(59, "WebVoyager", F("GPT-4V 评委和人的一致率是 85.3%（κ = 0.70），让真实网站上的评测可以规模化。"),
      fb(59, (70, 255, 1210, 640), "<b>左（表 2）：GPT-4V 与人的一致性。</b>k 是给评委看的截图数（最后 k 张），Full 是看全部截图："
         "一致率 75.3% → 79.7% → 81.3% → 85.3%，κ 0.51 → 0.70。"
         "<b>右（表 3）：</b>用 GPT-4V、Claude-3-Opus、GPT-4o 分别做 WebVoyager 的骨干模型，再分别用这三个模型自动评测，得到的总体任务成功率。",
         y=180, bottom=530, size=17))

paper(60, "数字智能体的自主评测", M("网页和设备智能体只能靠人写的基准检查来打分。模型能评判一条轨迹，并用它来改进智能体吗？"),
      fb(60, (105, 250, 1175, 650), "<b>左（图 1）：方法概览。</b>基于模型的评估器给数字智能体的轨迹打分（策略评测）；"
         "它可以在推理时当作 Reflexion 的奖励，也可以用来筛选行为克隆的数据，提升模型表现（自主改进）。评估器有两种：模块化评估器（先描述再推理）和端到端评估器。"
         "<b>右（高亮）：</b>我们提出用通用领域的神经模型，自动评估用户指令和任意智能体轨迹。",
         y=185, bottom=530, size=16),
      "Pan et al., “Autonomous Evaluation and Refinement of Digital Agents,” COLM 2024", "Autonomous Evaluation of Digital Agents")

paper(61, "数字智能体的自主评测", ME("视觉-语言评估器读取指令和智能体轨迹的截图，输出成功或失败。"),
      fb(61, (50, 265, 1230, 592), "<b>左（图 6）：</b>任务「在 a11yproject 项目里，给语义化 HTML 的合并请求留言 lgtm」。智能体其实发了两次，评估器的思考指出了这一点，"
         "并<b>正确地</b>判定任务成功，尽管任务以异常结束。<b>右（图 8）：</b>任务「查一下从 5600 Fifth Avenue 能否在一小时内开车到匹兹堡的沃尔玛」。"
         "描述器把公共交通时间误读成驾车时间，导致<b>错误</b>判定；直接用 GPT-4V 时纠正了这个错误。",
         y=185, bottom=520, size=16),
      en_title="Autonomous Evaluation of Digital Agents")

page(62, "自主评测", "Autonomous Evaluation",
     at(40, 105, 640, "<u>方法</u>：视觉-语言评估器读取指令和智能体轨迹的截图，输出成功或失败。", "font-size:23px;line-height:1.5")
     + fig(62, (44, 300, 688, 648), 30, 210, 640)
     + at(40, 565, 640, "<b>左（图 12）：WebArena 中 VLM 评估器的提示。</b>系统提示：你是评估网页导航智能体表现的专家……任务分三类（信息查找、站点导航、内容修改），"
          "最后按「Thoughts: … Status: success / failure」两行输出。", "font-size:14px")
     + fig(62, (697, 28, 1268, 695), 700, 60, 500)
     + src_line("右（图 19）：iOS 逐步评估中 LM 推理器的提示：把每一步归为「接近目标 / 不确定 / 已达成 / 偏离目标」四类，并附 5 个示例。"))

paper(63, "数字智能体的自主评测", F("与预言机指标的一致率 74.4%–92.9%。用作奖励时，WebArena 智能体相对提升 29%，iOS 智能体提升约 75%。"),
      fb(63, (40, 250, 1230, 710), "<b>左（图 2）：</b>在 Android-in-the-Wild 上用不同评测方法评估各策略模型，以人工判定为参照；例：人工参照下 Human Reference 成功 64.2%，"
         "GPT-4V 评 52.5%。<b>右上（表 1）：</b>各评估器相对预言机评估器 / 人工判定的准确率：WebArena 上 GPT-4V 80.6%、Captioner + GPT-4 82.1%；"
         "Android 上 Captioner + Mixtral 92.9%。<b>右下（图 3）：</b>在 WebArena 上用不同评估系统做最多 3 轮 Reflexion：基线 15.6%，GPT-4V 评估器做奖励时升到约 20%，预言机评估器上限 25.9%。",
         y=185, bottom=540, size=16),
      en_title="Autonomous Evaluation of Digital Agents")

paper(64, "Agent-as-a-Judge", M("智能体产出的是工作区，不只是答案。评委本身能是智能体吗？"),
      fb(64, (40, 215, 1240, 650), "<b>左（摘要，高亮）：</b>当前的评测技术不适合智能体系统：要么只看最终结果，要么需要大量人工。本文把 Agent-as-a-Judge 用于代码生成任务，"
         "用三个流行的智能体系统做基准测试，发现它大幅超过 LLM-as-a-Judge，和人工评测基线一样可靠。"
         "<b>右（图 1）：</b>三种评判方式：LLM-as-a-Judge（LLM 评 LLM）、Agent-as-a-Judge（智能体评智能体，看工作区、轨迹）、Human-as-a-Judge（熟练的人手动评）。",
         y=185, bottom=530, size=16),
      "Zhuge et al., “Agent-as-a-Judge: Evaluate Agents with Agents,” ICML 2025")

paper(65, "Agent-as-a-Judge", ME("DevAI：55 个 AI 开发任务，共 365 条分层需求。评委智能体探索工作区（定位、读取、搜索、检查轨迹）来核验。"),
      fb(65, (35, 248, 1240, 700), "<b>左：</b>DevAI 的一个任务（Task 51）：按博客教程搭一个在图片里藏文字的脚本；下面列出需求 R0–R2（各带依赖关系）和可选偏好 P0、P1。"
         "<b>右上：</b>DevAI 每个任务包括：(1) 描述 AI 开发任务的纯文本用户查询；(2) 一组纯文本需求（共 365 条），需求之间有依赖；(3) 一组偏好（共 125 条），是更软的要求。"
         "<b>右下（表 2）：</b>人类专家评判（Human-as-a-Judge）MetaGPT、GPT-Pilot、OpenHands 的结果：需求满足率（独立 I / 考虑依赖 D）、自行终止、任务解决率。",
         y=185, bottom=530, size=16))

paper(66, "Agent-as-a-Judge", F("和人类专家的一致率约 90%，LLM-as-a-Judge 约 70%；时间和成本比三人专家组少约 97%。"),
      fb(66, (75, 255, 1205, 640), "<b>表：</b>用 LLM-as-a-Judge（上）和 Agent-as-a-Judge（下）评 MetaGPT、GPT-Pilot、OpenHands。"
         "<b>对齐率（Alignment Rate）</b>是和人类专家判定的一致率：LLM-as-a-Judge 为 84.15% / 65.30% / 60.38%，Agent-as-a-Judge 为 88.52% / 83.88% / 90.44%。"
         "括号里红字是和人类评判的差距。",
         y=180, bottom=530, size=17))

page(67, "[阶段 3] 人类行动", "[Phase 3] Human Actions",
     at(56, 120, 1160, "阶段 3：<b>LM 能评判智能体的行动及其效果，而不只是它说的话吗？</b>", "font-size:24px")
     + bul(60, 185, 1160, [("LM 能判断一条智能体轨迹有没有成功吗？",
                            ["WebVoyager：VLM 读截图，85% 的情况和人一致；和预言机检查的一致率 74–93%。"]),
                           ("评委能像智能体一样，自己去检查环境吗？",
                            ["Agent-as-a-Judge：让评委去探索工作区，和专家的一致率从约 70% 升到约 90%。"])], 24))

page(68, "[阶段 3] 人类行动", "[Phase 3] Human Actions",
     at(56, 120, 1160, "阶段 3：<b>LM 能评判智能体的行动及其效果，而不只是它说的话吗？</b>", "font-size:24px")
     + bul(60, 185, 1160, [("和人类专家比，这些评委有多可靠？",
                            ["够用来训练（Pan：WebArena 上 +29%），但在某些切片上会差 10 个百分点以上（WebVoyager 各网站之间的差距）。"])], 24))

# ============================== 偏差与验证评判 ==============================
divider(69, "偏差与验证评判", "Biases + Validating Judgment")

page(70, "偏差与验证评判", "Biases + Validating Judgment",
     SUB("LM 评委可能有各种随意的偏差。看看其中几种，以及大家是怎么处理的。")
     + bul(60, 200, 1160, ["LM 评委可能受答案<b>顺序</b>影响。", "LM 评委可能受答案<b>长度</b>影响。", "怎样为我的任务搭一个和人的判断一致的评委？"], 24))

paper(71, "LLM 不是公平的评估者", M("评委比较两个答案时，哪个先给出会有影响吗？"),
      fb(71, (55, 225, 1225, 632), "<b>左（摘要，高亮）：</b>我们发现，只要改变候选回答在上下文里的出现顺序，就很容易操纵回答质量的排名；"
         "例如用 ChatGPT 当评估者时，Vicuna-13B 在 80 道题里有 66 道能胜过 ChatGPT。"
         "<b>中：</b>评委提示模板（问题、助手 1 的回答、助手 2 的回答，要求按有用性、相关性、准确性、细节给 1–10 分，并说明「回答的顺序不影响你的判断」）。"
         "<b>右（图 1）：</b>只交换候选回答的顺序就会推翻比较结果（9 比 7 变成 7 比 9），即使提示里已经要求顺序不影响判断。",
         y=175, bottom=520, size=16),
      "Wang et al., “Large Language Models are not Fair Evaluators,” ACL 2024 (arXiv May 2023)", "LLMs Are Not Fair Evaluators")

ERR72 = "（原页副标题误贴了 Agent-as-a-Judge 的方法说明，讲者课上也指出了；这里按图里的内容写。）"
paper(72, "LLM 不是公平的评估者", ME("提出三种校准策略，并用「冲突率」衡量位置偏差。") + f"<span style='font-size:15px;color:#999'>{ERR72}</span>",
      fb(72, (40, 250, 1240, 648), "<b>左（论文节选）：</b>三种简单有效的校准策略：1）多证据校准（MEC）：评估模型先写出多条评估证据再打分；"
         "2）平衡位置校准（BPC）：把不同顺序下的结果汇总成最终分；3）人在回路校准（HITLC）：引入平衡位置多样性熵，衡量每个样本的难度，必要时请人帮忙。"
         "<b>右（表 2）：</b>Vicuna-13B 分别排在助手 1、助手 2 位置时，胜率大幅波动；冲突率 = 同一评估者只交换两个模型的位置就给出矛盾结果的比例"
         "（例：ChatGPT 评 Vicuna-13B vs. ChatGPT，冲突 66/80 = 82.5%）。",
         y=185, bottom=520, size=16),
      en_title="LLMs Are Not Fair Evaluators")

paper(73, "LLM 不是公平的评估者", ME("三种校准方法如何组合。") + f"<span style='font-size:15px;color:#999'>{ERR72}</span>",
      fb(73, (40, 250, 1240, 648), "<b>右（图 3）：校准框架。</b>(b) 平衡位置校准：用 (q, r1, r2) 和 (q, r2, r1) 两种顺序各问一次；"
         "(a) 多证据校准：每次让 LLM 先写评估证据，再给两个助手打分，得到 ER₁、ER₂、ER′₁、ER′₂；"
         "(c) 人在回路校准：由这些结果算出 BPDE（平衡位置多样性熵），≥ β 的交给人工标注，&lt; β 的直接用校准后的分数 CS<sub>r1</sub>、CS<sub>r2</sub> 比较。",
         y=185, bottom=530, size=17),
      en_title="LLMs Are Not Fair Evaluators")

ERR74 = "（原页副标题误贴了 Agent-as-a-Judge 的发现；这里按图里的内容写。）"
paper(74, "LLM 不是公平的评估者", F("校准后评估准确率明显提高。") + f"<span style='font-size:15px;color:#999'>{ERR74}</span>",
      fb(74, (40, 250, 1215, 680), "<b>左（表）：</b>各评估方法和人工标注的准确率、κ、成本。三个人平均 71.7%；GPT-4 原始（VANILLA）52.7%，"
         "加 MEC（k=3）+ BPC（k=3）后 62.5%，再加 HITLC（β = 20%）到 73.8%（成本 $23.1）；ChatGPT 原始 44.4%，全部加上后 71.3%。"
         "<b>右（图 5）：</b>用 ChatGPT 当评估者时，交给人工的比例（Top-β，0–50%）越高，准确率越高；按 BPDE 挑样本（红）比随机挑（灰）提升更多。",
         y=185, bottom=530, size=16),
      en_title="LLMs Are Not Fair Evaluators")

paper(75, "长度控制的 AlpacaEval", M("LLM 评委偏爱更长的回答，模型也学会了利用这一点。能不能事后去掉一个已知的偏差？"),
      fb(75, (30, 250, 1250, 655), "<b>上（摘要）：</b>AlpacaEval 和人类偏好高度相关，但众所周知它偏爱输出更长的模型。本文提出长度控制的 AlpacaEval，回答一个反事实问题："
         "「如果模型和基线的输出一样长，偏好会是什么？」"
         "<b>下：</b>各指标与 Chatbot Arena 的 Spearman 相关：输出长度 0.35 … MMLU 0.87、MT-bench 0.94、AlpacaEval 2.0 0.94，<b>长度控制版 AlpacaEval 2.0 最高，0.98</b>。",
         y=180, bottom=530, size=17),
      "Dubois et al., “Length-Controlled AlpacaEval: A Simple Way to Debias Automatic Evaluators,” COLM 2024", "Length-Controlled AlpacaEval")

paper(76, "长度控制的 AlpacaEval", ME("拟合一个回归，从模型、指令和长度差预测评委的偏好；然后问：如果长度相同，它会偏好哪一个？"),
      fb(76, (20, 255, 1260, 640), "用逻辑回归建模 AlpacaEval 的预测 f(z<sub>m</sub>, z<sub>b</sub>, x)，有三项："
         f"<b style='color:{BLUE}'>模型项</b>（θ<sub>m</sub> − θ<sub>b</sub>）、<b style='color:{ORANGE}'>长度项</b>（φ<sub>m,b</sub> · tanh(标准化后的长度差)）、"
         "<b>指令项</b>（(ψ<sub>m</sub> − ψ<sub>b</sub>)γ<sub>x</sub>）。把长度项置零，就得到「长度相同时」的偏好，即长度控制胜率。",
         y=195, bottom=500, size=19),
      en_title="Length-Controlled AlpacaEval")

paper(77, "长度控制的 AlpacaEval", F("用冗长来刷分难多了；和 Chatbot Arena 的 Spearman 相关从 0.94 升到 0.98。"),
      fr(77, (195, 250, 1085, 645), "<b>图 3：</b>让被测模型故意写得简短（concise）、标准（standard）、冗长（verbose），比较两种胜率。<br><br>"
         "<b>原 AlpacaEval：</b>gpt4_1106_preview 从 22.9 变到 64.3，随提示大幅波动。<br><br>"
         "<b>长度控制版：</b>同一模型只在 41.9–51.6 之间变化。<br><br>"
         "结论：长度控制降低了对「写短点 / 写长点」这类提示的敏感度。", wmax=780, size=17),
      en_title="Length-Controlled AlpacaEval")

paper(78, "长度控制的 AlpacaEval", F("用冗长来刷分难多了；和 Chatbot Arena 的 Spearman 相关从 0.94 升到 0.98。"),
      fb(78, (30, 260, 1250, 590), "<b>表 1：</b>在考虑的几种方法里，长度控制胜率和 Chatbot Arena 的相关最高（0.98）、可刷分程度最低（10%），对对抗攻击也比较稳健。"
         "每行是一种指标：原始胜率、长度控制、长度归一化、长度平衡；列是与 Chatbot Arena 的相关（↑越高越好）、可刷分程度（↓）、对抗攻击带来的胜率提升（↓）。",
         y=185, bottom=520, size=18),
      en_title="Length-Controlled AlpacaEval")

paper(79, "AutoMetrics", M("真实用户反馈是金标准，但新任务往往缺这种反馈。少量人工标签能做出一个和人的判断一致的评委吗？"),
      fb(79, (140, 255, 1140, 650), "<b>左：</b>人类反馈数据（Likert 量表、点赞 / 点踩、行为数据）：电商产品和 LLM 生成的商品描述，人给出 ✗ / ✓。"
         "<b>右：</b>为这个任务选出的前 5 个 AutoMetrics 及权重：禁止内容回避 26.3%、提示优化的 LLM 评委 23.6%、语气与措辞（细则）19.9%、"
         "搜索引擎优化 15.3%、基于示例的 LLM 评委 14.9%。",
         y=180, bottom=540, size=17),
      "Ryan et al., “AutoMetrics: Approximate Human Judgments with Automatically Generated Evaluators,” ICLR 2026")

paper(80, "AutoMetrics", ME("候选指标来自 48 个现有指标（MetricBank）加上自动生成的 LLM 评委标准。对人工标签拟合回归，挑出指标并给它们定权重。"),
      fb(80, (70, 250, 1210, 642), "<b>四步：</b>① 生成指标：根据人工数据自动生成评分细则类指标（如实际考虑、本地文化融入、住宿选项、安全与健康、具体程度），"
         "并和 Metric Bank 里的现有指标（INFORMRewardModel、LDLRewardModel、SummaQA、Toxicity……）放在一起，每个指标都附有说明文档便于检索；"
         "② 检索前 K 个指标；③ 在人工数据训练集上做 PLS 回归，保留前 N 个并给出权重（如本地文化融入 24.8%）；④ 输出报告（图中是「旅行规划指标」）。",
         y=185, bottom=530, size=16))

paper(81, "AutoMetrics", F("和人工评分的 Kendall 相关比 LLM-as-a-Judge 高 33.4%，只用不到 100 个标签；还能当代理奖励，效果和可验证奖励一样好。"),
      fb(81, (35, 250, 1245, 645), "<b>左：</b>任务分两类：分布内任务（Metric Bank 里有专门为它设计的指标）和分布外任务（没有专门指标）；所有任务都用人类反馈来评测（行为反馈、点赞点踩、Likert）。"
         "<b>右（表）：</b>各方法与人工评分的 Kendall 相关（±标准差）。分布内：SimpEval、HelpSteer2；分布外：EvalGen、RealHumanEval、CoGym。"
         "例：Qwen-3-32B 骨干上，AutoMetrics 在 SimpEval 0.316、EvalGen 0.382、CoGym 0.365，LLM-Judge 分别是 0.294、0.272、0.276。",
         y=185, bottom=530, size=16))

page(82, "偏差与验证评判", "Biases + Validating Judgment",
     bul(60, 120, 1170, [("LM 评委可能受答案<b>顺序</b>影响。", ["位置、长度、自我偏好：这些错误总是往同一个方向偏，所以多加样本也抵消不掉。"]),
                         ("LM 评委可能受答案<b>长度</b>影响。", ["Wang et al. 2023（位置）、长度控制的 AlpacaEval（长度）"]),
                         ("怎样为我的任务搭一个和人的判断一致的评委？", ["AutoMetrics：用一小批人工标签来搭建并检验评委。"])], 24))

# ============================== 处理非确定性 ==============================
divider(83, "处理非确定性", "Handling Nondeterminism")

hides(84, recall=True)


def chip(t, ok, w=56, h=62, fs=14):
    c, bg = (GREEN, "#e8f5e9") if ok else ("#c62828", "#fbe3e3")
    mark = "✓" if ok else "✗"
    return (f"<span class='l15-chip' style='width:{w}px;height:{h}px;border-color:{c};background:{bg};color:{c};font-size:{fs}px;line-height:1.4;padding-top:6px;margin-right:6px'>"
            f"<span style='color:#555;font-weight:400'>{t}</span><br><span style='font-size:22px'>{mark}</span></span>")


def combo(t, ok):
    c, bg = (GREEN, "#e8f5e9") if ok else ("#c62828", "#fbe3e3")
    return (f"<span class='l15-chip' style='width:78px;height:30px;line-height:30px;border-color:{c};background:{bg};color:{c};font-size:12px;margin:0 6px 6px 0'>{t}</span>")


def passk_page(n, zh, en_t, sub, quote_box, formula_box, trials, c_desc, combos_title, combos_legend, combos, res, legend):
    s = SUB(sub)
    s += fig(n, quote_box, 30, 195, 440)
    s += fig(n, formula_box, 30, 420, 440)
    s += box(495, 190, 0, 440, "border-left:1.5px solid #888")
    s += at(520, 190, 400, f"<b style='font-size:22px'>5 次尝试</b><br><span style='color:#666;font-size:17px'>{c_desc}</span>")
    s += at(520, 262, 420, "".join(chip(f"T{i + 1}", ok) for i, ok in enumerate(trials)))
    s += arrow_d(660, 340, 380)
    s += at(520, 385, 420, f"<b style='font-size:17px'>{combos_title}</b><br><span style='color:#666;font-size:13px'>{combos_legend}</span>")
    s += at(520, 445, 450, "".join(combo(t, ok) for t, ok in combos))
    s += box(920, 290, 0, 0) + arrow_r(905, 945, 230)
    s += cbox(950, 180, 280, 200, res, 18, f"background:#dbe7f7;border-color:{BLUE};border-radius:10px")
    s += tbox(950, 410, 290, 130, legend, 15, "background:#fff;border-color:#bbb")
    page(n, zh, en_t, s)


C3 = ["T1·T2·T3", "T1·T2·T4", "T1·T2·T5", "T1·T3·T4", "T1·T3·T5", "T1·T4·T5", "T2·T3·T4", "T2·T3·T5", "T2·T4·T5", "T3·T4·T5"]
passk_page(85, "pass@k", "pass@k",
           "由 HumanEval（Chen et al. 2023）提出：pass@k =「k 次独立求解尝试里<b>至少有一次</b>成功的概率」。",
           (32, 278, 474, 482), (32, 489, 474, 626),
           [False, True, False, False, True], "其中 2 次通过",
           "C(5, 3) = 10 种挑 k = 3 的方式", "绿 = 至少一个通过，红 = 一个都没通过",
           [(t, t != "T1·T3·T4") for t in C3],
           f"<b style='color:{BLUE};font-size:22px'>pass@3</b>= 1 − C(3,3) / C(5,3)<br>= 1 − 1/10<br><b style='color:{GREEN};font-size:34px'>= 90%</b>"
           "<i style='color:#666;font-size:14px'>10 种里有 9 种含有一次通过</i>",
           "<span><b>n = 5</b>：跑了几次</span><span><b>c = 2</b>：通过几次（观测值）</span><span><b>k = 3</b>：允许尝试几次（你来定）</span>")

C2 = [("T1·T2", True), ("T1·T3", False), ("T1·T4", True), ("T1·T5", False), ("T2·T3", False),
      ("T2·T4", True), ("T2·T5", False), ("T3·T4", False), ("T3·T5", False), ("T4·T5", False)]
passk_page(86, "pass^k", "pass^k",
           "由 tau-bench（Yao et al. 2024）提出：pass^k =「从 n 次尝试里挑 k 次的所有方式中，<b>全部通过</b>的组合占多少？」"
           "<span style='font-size:15px;color:#999'>（原页这里写成了 pass@k，是笔误）</span>",
           (44, 295, 474, 486), (44, 495, 474, 609),
           [True, True, False, True, False], "其中 3 次通过",
           "C(5, 2) = 10 种挑 k = 2 的方式", "绿 = 全部通过，红 = 至少一个失败",
           C2,
           f"<b style='color:{BLUE};font-size:22px'>pass^2</b>= C(3,2) / C(5,2)<br>= 3/10<br><b style='color:#c62828;font-size:34px'>= 30%</b>"
           "<i style='color:#666;font-size:14px'>10 种里有 3 种全部通过</i>",
           "<span><b>n = 5</b>：跑了几次</span><span><b>c = 3</b>：通过几次</span><span><b>k = 2</b>：必须全部成功的次数</span>")


def grid(x, y, title, sub, rows):
    s = at(x, y, 340, f"<b style='font-size:21px'>{title}</b><br><span style='color:#666;font-size:15px'>{sub}</span>")
    for i, r in enumerate(rows):
        s += at(x, y + 78 + i * 64, 60, f"任务 {i + 1}", "font-size:15px;color:#555;line-height:44px")
        s += at(x + 70, y + 66 + i * 64, 290, "".join(
            f"<span class='l15-chip' style='width:48px;height:48px;line-height:48px;font-size:22px;margin-right:8px;"
            f"border-color:{GREEN if ok else '#c62828'};background:{'#e8f5e9' if ok else '#fbe3e3'};color:{GREEN if ok else '#c62828'}'>{'✓' if ok else '✗'}</span>" for ok in r))
    s += at(x + 70, y + 330, 270, "<i>每个任务 4 次尝试</i>", "font-size:15px;color:#666;text-align:center")
    return s


A = [[1, 0, 1, 0], [0, 1, 0, 1], [1, 1, 0, 0], [0, 0, 1, 1]]
B = [[1, 1, 1, 1], [1, 1, 1, 1], [0, 0, 0, 0], [0, 0, 0, 0]]
T87 = [["", "平均", "pass@2", "pass^2"], ["A", "50%", f"<b style='color:{GREEN}'>83%</b>", "<b style='color:#c62828'>17%</b>"], ["B", "50%", "50%", "50%"]]
page(87, "为什么不只报告平均值？", "Why not just report the average?",
     SUB("两个智能体平均分可以一样，行为却完全不同。")
     + grid(30, 165, "智能体 A", "每个任务都像抛硬币", A)
     + grid(390, 165, "智能体 B", "2 个任务总成功，2 个任务总失败", B)
     + table(T87, 760, 175, 470, 22, cell_style=lambda i, j: "text-align:center;" + ("font-weight:700;" if j == 0 else "") + (f"color:{BLUE};" if i == 0 else ""))
     + tbox(760, 340, 470, 190, "<span><b>A</b>：重试很有帮助，但你没法指望任何一次单独运行。</span>"
            "<span style='margin-top:14px'><b>B</b>：重试没用，但它能解的，每次都能解。</span>", 21, "background:#fff;border-color:#333;border-radius:0"))

page(88, "该用哪一个？", "Which one should you use?",
     SUB("这真的取决于你的智能体怎么被使用。")
     + tbox(50, 190, 570, 260, f"<b style='color:#1f1fbf;font-size:22px'>pass@k</b><b>可以重试，再由一个检查挑出赢家。</b>"
            "<span style='margin-top:10px'>• <u>带测试的编程</u>：采样 k 个补丁，留下通过的那个</span>"
            "<span style='margin-top:6px'>• <u>研究或搜索</u>：找到任何一个正确结果就够了</span>", 21, "background:#dbe7f7;border-color:#1f1fbf;border-radius:0")
     + tbox(660, 190, 570, 260, f"<b style='color:{OR};font-size:22px'>pass^k</b><b>每次尝试都会直接到达用户，或改变世界。</b>"
            "<span style='margin-top:10px'>• <u>客服</u>：每位顾客只有 1 次机会</span>"
            "<span style='margin-top:6px'>• 一般来说，只要智能体会采取真实行动（购买、发邮件）</span>", 21, f"background:{ORB};border-color:{OR};border-radius:0")
     + at(50, 480, 1180, "不管用哪个：都要报告 k 和尝试次数 n。不写 k，这个数字就没有意义。",
          "font-size:23px;text-align:center;border:2px solid #333;padding:10px"))

d.run()
