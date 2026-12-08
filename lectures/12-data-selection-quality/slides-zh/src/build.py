"""CS329Z Lecture 12（Data Selection & Quality，主讲 John Yang）中文译制幻灯片：每页放什么。

通用函数（裁图、排版、渲染、对照检查）在共享库 zh_slides.py 里，用法见其文件头。
    python3 -I build.py            # 生成全部 HTML 并渲染全部页面
    python3 -I build.py p08 p34    # 只重新渲染这几页
"""
import math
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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 12 · 数据选择与质量")
crop, fig = d.crop, d.fig

BOTTOM = 645  # 图片底边不超过这里（下面是来源行和左下角译制标记）
TOP = 195     # 副标题下面，正文从这里开始
RED = "#9b1c1c"
GREY = "#eeeeee"

# 本讲自己的样式：类名加前缀 l12-，不和共享库的绝对定位类重名
CSS = """
.l12-tab { position:absolute; border-collapse:collapse; }
.l12-tab th, .l12-tab td { border-bottom:1px solid #ccc; padding:6px 10px; font-size:18px; line-height:1.35; text-align:left; vertical-align:top; }
.l12-tab th { border-top:2px solid #111; border-bottom:2px solid #111; }
.l12-box { position:absolute; border:2px solid #888; background:#eee; text-align:left;
           display:flex; flex-direction:column; justify-content:center; line-height:1.4; padding:12px 18px; }
.l12-cbox { position:absolute; border:2px solid #888; background:#eee; text-align:center;
            display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.35; }
.l12-code { position:absolute; background:#f0f0f0; color:#222; padding:18px 22px;
            font-family:"SF Mono", Menlo, Consolas, monospace; font-size:16px; line-height:1.55; white-space:pre; }
.l12-sub { position:absolute; font-size:22px; line-height:1.5; color:#555; }
.l12-dot { display:inline-block; width:34px; height:34px; border-radius:17px; margin-right:6px; text-align:center;
           line-height:30px; font-size:14px; border:2px solid #333; vertical-align:middle; }
.l12-dot.on { background:%s; border-color:%s; color:#fff; }
.l12-dot.gr { background:#ccc; border-color:#ccc; color:#fff; }
.l12-dot.ghost { border:2px dashed #ccc; }
.l12-num { font-size:40px; font-weight:800; }
""" % (RED, RED)


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def tbox(x, y, w, h, html, size=20, style=""):
    """灰底左对齐方框（原页常用的卡片）。"""
    return f'<div class="l12-box" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def cbox(x, y, w, h, html, size=20, style=""):
    """居中方框。"""
    return f'<div class="l12-cbox" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def redbox(style=""):
    return f"border-color:{RED};" + style


def arrow_r(x1, x2, y, color="#555"):
    return box(x1, y, x2 - x1 - 8, 0, f"border-top:2px solid {color}") + at(x2 - 12, y - 11, 16, "▶", f"font-size:12px;color:{color}")


def arrow_d(x, y1, y2, color="#555"):
    return box(x, y1, 0, y2 - y1 - 8, f"border-left:2px solid {color}") + at(x - 6, y2 - 14, 16, "▼", f"font-size:12px;color:{color}")


def SUB(t, y=108):
    """原页标题下面那一句。"""
    return f'<div class="l12-sub" style="left:56px;top:{y}px;width:1170px">{t}</div>'


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=TOP, wmax=820, x=30, size=16, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, bx, notes, y=TOP, bottom=520, wmax=1180, size=16):
    """上图下注：图在 y..bottom 之间尽量大、水平居中，注释在图下面。"""
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    w = fit_w(bx, y, wmax, bottom)
    h = int(w * bh / bw)
    return fig(n, bx, (1280 - w) // 2, y, w) + at(50, y + h + 10, 1180, notes, f"font-size:{size}px")


def P(t):
    return f'<p class="h">{t}</p>'


def table(rows, x, y, w, head=True, size=18, widths=None, style="", bold_first=True, center_from=None, cell_style=None):
    """rows：二维列表；第一行作表头。widths：各列宽度（百分比）。center_from：从第几列起居中。
    cell_style(i, j)：返回某格额外样式。"""
    h = f'<table class="l12-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if (head and i == 0) else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            bold = "font-weight:700;" if (bold_first and j == 0 and tag == "td") else ""
            al = "text-align:center;" if (center_from is not None and j >= center_from) else ""
            ex = cell_style(i, j) if cell_style else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{bold}{al}{ex}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


def dots(xs, ghost_empty=False):
    """一排 0/1 圆点：1 实心红、0 空心；ghost_empty 时 0 画成虚线（被丢掉）。"""
    out = ""
    for v in xs:
        if v == 1:
            out += '<span class="l12-dot on">1</span>'
        elif v == "g":
            out += '<span class="l12-dot gr">1</span>'
        elif ghost_empty:
            out += '<span class="l12-dot ghost"></span>'
        else:
            out += '<span class="l12-dot">0</span>'
    return out


def divider(n, zh, en_text):
    """分节页：原页只有居中的一行大字。"""
    page(n, "", "", at(80, 270, 1120, zh + "<br>" + en(en_text, 26), "font-size:54px;text-align:center;line-height:1.5"))


def paper(n, title, sub, body, cite="", en_title=""):
    """论文 / 案例页：标题（论文名）+ 原页那句话 + 正文 + 来源行。"""
    page(n, title, en_title, SUB(sub) + body + (src_line("来源：" + cite) if cite else ""))


SEC = {
    "mot": ("动机", "Motivation"),
    "tasks": ("哪些任务值得训练？", "Which tasks are worth training on?"),
    "traj": ("哪些轨迹值得模仿？", "Which trajectories are worth imitating?"),
    "more": ("更多数据，还是更好的数据？", "More data, or better data?"),
    "take": ("要点", "Takeaways"),
}


def sec(n, key, sub, body, cite=""):
    zh, e = SEC[key]
    page(n, zh, e, SUB(sub) + body + (src_line("来源：" + cite) if cite else ""))


CWM = "Meta FAIR CodeGen Team, CWM (2025)"
SWV = "OpenAI, Introducing SWE-bench Verified (2024)"
APIGEN = "Liu et al., APIGen (2024)"
CMD = "Ye et al., CodeMidas (2026)"
DAPO = "Yu et al., DAPO (2025)"
LEGO = "Du et al., LEGO-RL (2026)"
WEBRL = "Qi et al., WebRL (ICLR 2025)"
VH = "Qwen Team, The Verification Horizon (2026)"
PRIME = "Zheng et al., SWE-Prime (2026)"
NAT = "Wang et al., NAT (NAACL 2025)"
EEF = "Lan et al., EEF (2025)"
LIMI = "Xiao et al., LIMI (2025)"
ORCH = "Peng et al., Orchard (2026)"
AR = "Fu et al., AgentRefine (ICLR 2025)"
SMITH = "Yang et al., SWE-smith (NeurIPS 2025)"

# ============================== 开场 ==============================
page(1, "", "",
     at(60, 160, 1160, "CS 329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:34px;text-align:center")
     + at(60, 240, 1160, "数据选择与质量<br>" + en("Data Selection &amp; Quality", 30),
          f"font-size:64px;font-weight:800;color:{RED};text-align:center;line-height:1.35")
     + at(60, 430, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center")
     + at(60, 490, 1160, "2026-11-02 · 本讲主讲：John Yang", "font-size:20px;color:#666;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 130, 1160, [("HW2 已发布！", ["任务截止：11/23", "同学互评截止：12/2"]),
                        "请报名口试！！报名已经过期了。",
                        "中期展示 + 报告：本周五（11/6）截止"], 28))

RECAP = [("智能体需要的不只是文本。", "任务、环境、轨迹。"), ("人很真实，但很贵。", "演示难以规模化。"),
         ("挖来的轨迹便宜。", "代码、教程和视频都能转换。"), ("合成能便宜地规模化。", "模型写步骤、建任务。"),
         ("模拟器提供无限的练习。", "它的错误也会被学去。"), ("数据会意外地教东西。", "奖励劫持、过拟合到运行框架。")]
page(3, "回顾：上一讲", "Recap: Lecture 10",
     "".join(at(40, 135 + i * 82, 1200,
                f"<span style='display:inline-block;width:44px;height:44px;border-radius:22px;background:{RED};color:#fff;text-align:center;line-height:44px;margin-right:24px'>{i + 1}</span>"
                f"<b>{a}</b>　<span style='color:#555'>{b}</span>", f"font-size:26px;{'border-bottom:1px solid #f0d6d6;' if i < 5 else ''}padding-bottom:12px")
             for i, (a, b) in enumerate(RECAP))
     + at(900, 640, 340, "原页标题写作「Lecture 10」，指上一讲", "font-size:13px;color:#999;text-align:right"))

page(4, "本讲路线图", "Roadmap",
     at(56, 120, 1160, "数据选择与质量" + en(" Data Selection &amp; Quality", 18), f"font-size:26px;font-weight:700;color:{RED}")
     + bul(60, 175, 640, ["动机（10 分钟）" + en(" Motivation", 16), "哪些任务值得训练？（25 分钟）" + en(" Which tasks are worth training on?", 16),
                         "哪些轨迹值得模仿？（15 分钟）" + en(" Which trajectories are worth imitating?", 16)], 24)
     + bul(700, 175, 540, ["更多数据，还是更好的数据？（25 分钟）" + en(" More data, or better data?", 16), "要点（5 分钟）" + en(" Takeaways", 16)], 24)
     + at(40, 420, 1200, "<b>一句话总结：</b>如今造智能体的任务和轨迹已经很便宜，难的是决定留下哪些。"
          "这一讲讲该用哪些任务训练、该模仿哪些轨迹，以及更多的数据和更好的数据哪个胜出。",
          "font-size:24px;line-height:1.6;border:2px solid #111;padding:16px 22px"))

# ============================== 动机 ==============================
divider(5, "动机", "Motivation")

KEEP6 = {(0, 1), (1, 4), (2, 2), (3, 5)}
p6 = ""
for r in range(4):
    for c in range(6):
        p6 += box(160 + c * 52, 240 + r * 52, 40, 40, "background:#eee;border:1.5px solid #555")
        on = (r, c) in KEEP6
        p6 += box(780 + c * 52, 240 + r * 52, 40, 40, f"background:{RED if on else '#fff'};border:1.5px solid {RED if on else '#ccc'}")
p6 += arrow_r(500, 750, 340)
p6 += at(160, 470, 320, "<b>造任务 + 轨迹</b><br><span style='color:#555'>如今很便宜</span>" + en(" Make tasks + trajectories · Now cheap", 13), "font-size:22px")
p6 += at(780, 470, 360, f"<b style='color:{RED}'>决定留下哪些</b><br><span style='color:#555'>难的部分</span>" + en(" Decide what to keep · The hard part", 13), "font-size:22px")
sec(6, "mot", "如今造任务和轨迹很便宜，决定留下哪些很难。", p6)

sec(7, "mot", "CWM 生成了 300 万条智能体轨迹，然后决定留下哪些。",
    cbox(56, 230, 380, 330, f"<span style='font-size:64px;font-weight:800;color:{RED}'>300 万</span>"
         "<span style='font-size:20px;color:#555;margin-top:16px'>条智能体轨迹，<br>来自 3.15k 个仓库的<br>10.2k 个 Docker 镜像</span>", 20)
    + arrow_r(450, 530, 395)
    + tbox(540, 230, 690, 150, "<b style='font-size:24px'>去掉近似重复的</b><span style='color:#555;margin-top:8px'>在每个仓库内，留下的轨迹两两之间的 Jaccard 相似度低于 0.5。</span>", 20)
    + tbox(540, 410, 690, 150, f"<b style='font-size:24px;color:{RED}'>保留失败的尝试</b><span style='color:#555;margin-top:8px'>目标是学一个代码环境的世界模型，所以不按成功与否过滤。</span>", 20, redbox())
    + at(56, 585, 1180, "讲者：只挑「成功」的轨迹，会把分布偏向老师模型能解出的那部分，错过有价值的失败轨迹。", "font-size:17px;color:#333"),
    CWM)

FUN = [("候选任务", "Candidate tasks"), ("有效任务", "Valid tasks"), ("可学习的任务", "Learnable tasks"),
       ("Rollout", "Rollouts"), ("留下的轨迹", "Kept trajectories"), ("训练配比", "Training mix")]
p8 = ""
for i, (a, e) in enumerate(FUN):
    w = 780 - i * 60
    last = i == 5
    p8 += cbox(40 + i * 30, 190 + i * 70, w, 52, f"<span>{a} <span class='en' style='font-size:14px'>{e}</span></span>", 21,
               (redbox(f"background:#fbe9e9;color:{RED};font-weight:700") if last else "background:#eee;border-color:#666"))
for y0, y1, t, s in [(190, 382, "第 2 节", "哪些任务？"), (400, 522, "第 3 节", "哪些轨迹？"), (540, 592, "第 4 节", "更多还是更好的数据？")]:
    p8 += box(880, y0, 0, y1 - y0, "border-left:2px solid #333")
    p8 += at(900, y0 + 4, 340, f"<b>{t}</b><br><span style='color:#555'>{s}</span>", "font-size:21px;line-height:1.4")
sec(8, "mot", "流水线的每一级都在扔掉数据。", p8)

chips = lambda xs, red=False: "".join(
    f"<span style='display:inline-block;border:1.5px solid {RED if red else '#333'};color:{RED if red else '#111'};padding:3px 12px;margin-right:6px;font-size:17px;background:#fff'>{x}</span>" for x in xs)
sec(9, "mot", "我们要挑两样东西：SFT 用的轨迹，RL 用的环境。",
    at(40, 190, 590, f"<b style='font-size:26px'>🎞 轨迹 Trajectory</b><span style='float:right;color:{RED};font-size:17px;font-weight:700'>第 3 节</span><br><br>智能体解一个任务的录像（issue 文本 + 沙箱）。<br><br>"
       + chips(["思考", "行动", "观察", "行动", "观察", "提交"]) + "<br><br>然后在轨迹上做<b>监督微调（SFT）</b>：LM <i>模仿</i>其中的行为。",
       "height:420px;background:#eee;border:2px solid #999;padding:20px 24px;font-size:21px;line-height:1.5")
    + at(650, 190, 590, f"<b style='font-size:26px;color:{RED}'>📦 环境 Environment</b><span style='float:right;color:{RED};font-size:17px;font-weight:700'>第 2 节</span><br><br>一个任务（issue 文本 + 沙箱），加上验证是否成功的机制。<br><br>"
       + chips(["任务", "沙箱", "验证器"], True) + "<br><br>然后针对任务做<b>强化学习（RL）</b>：LM 练习 ReAct。",
       f"height:420px;border:2px solid {RED};padding:20px 24px;font-size:21px;line-height:1.5"))

BAD3 = [("✕", "信号是错的", "Wrong signal", "验证器坏了，<br>成功是劫持来的。", "第 2–3 节"),
        ("🔇", "没有信号", "No signal", "任务太容易或太难，<br>学不到东西。", "第 2 节"),
        ("≋", "信号重复", "Redundant signal", "同样的东西更多而已。", "第 4 节")]
sec(10, "mot", "训练数据会以三种方式变坏。",
    "".join(tbox(40 + i * 405, 200, 375, 330,
                 f"<span style='color:{RED};font-size:34px'>{ic}</span><b style='font-size:25px;margin-top:14px'>{a}</b>{en(e, 14)}"
                 f"<span style='color:#555;margin-top:12px'>{b}</span><b style='margin-top:22px;font-size:18px'>{s}</b>", 20,
                 "justify-content:flex-start;padding-top:26px")
            for i, (ic, a, e, b, s) in enumerate(BAD3)))

sec(11, "mot", "大量证据表明：同一个基座模型，后训练数据带来很大差别。",
    fig(11, (40, 219, 993, 637), 30, 200, 900)
    + at(960, 200, 290, "出自 OT-Agent 论文（Raoof 2026）：在同样的 SFT 轨迹预算（横轴）下，选出最有效的子集，能在多个基准上取得更好的表现。",
         "font-size:17px;border:1.5px solid #333;padding:10px 12px;line-height:1.55")
    + at(960, 410, 290, "三幅图：SWE-Bench Verified（100 题子集）、Terminal-Bench 2.0、全部基准平均；横轴是数据集大小（316 到 100K 条），纵轴是准确率。"
         "红 / 橙：OT-Agent；蓝：Nemotron-Terminal-Corpus；紫：SERA；虚线：基座 Qwen3-8B / 32B。上一讲 p10 也用过这张图。", "font-size:14px;color:#333"))

sec(12, "mot", "悬而未决的矛盾：是少即是多，还是多即是多？",
    tbox(40, 230, 520, 250, "<b style='font-size:28px'>少即是多</b>" + en("Less is more", 15)
         + "<span style='color:#555;margin-top:16px'>LIMI：78 条精心挑选的轨迹，<br>胜过 10,000 条。</span>", 22)
    + at(575, 330, 90, "vs", f"font-size:30px;font-weight:800;color:{RED};text-align:center")
    + tbox(680, 230, 560, 250, "<b style='font-size:28px'>多即是多</b>" + en("More is more", 15)
           + "<span style='color:#555;margin-top:16px'>Orchard：规模大了以后，数据量<br>比怎么挑更重要。</span>", 22)
    + at(40, 510, 1200, "第 4 节看这两种说法各自在什么时候成立。", "font-size:20px;color:#555;text-align:center"))

# ============================== 哪些任务值得训练 ==============================
divider(13, "哪些任务值得训练？", "Which tasks are worth training on?")

LOOP4 = [("过滤掉坏掉的<br>或不可靠的任务", "SWE-bench Verified"), ("实际运行，<br>检查任务是否有效", "APIGen、CodeMidas"),
         ("留下 LM<br>有时能解出的任务", "DAPO、LEGO-RL"), ("模型变强后<br>重新挑选", "WebRL")]
p14 = ""
for i, (a, b) in enumerate(LOOP4):
    x = 40 + i * 305
    p14 += tbox(x, 220, 265, 200, f"<b style='color:{RED};font-size:30px'>{i + 1}</b><span style='margin-top:8px'>{a}</span>", 22, "justify-content:flex-start;padding-top:18px")
    p14 += at(x + 6, 440, 260, b, "font-size:18px;color:#555")
    if i < 3:
        p14 += arrow_r(x + 266, x + 304, 320)
sec(14, "tasks", "把挑选任务的过程想成一个循环！", p14)

paper(15, "SWE-bench Verified", "在 sklearn-14520 里，测试要求一条一字不差的弃用提示；这条提示只在 PR 讨论里定下来，智能体根本看不到。",
      fig(15, (20, 250, 1260, 600), 40, 200, 1200)
      + at(40, 545, 590, "<b>左：issue 原文</b>（标题「TfidfVectorizer 的 copy 参数被忽略」）大意：我在试向量化器时发现，这个参数在方法后面没有用到，"
           "这里用的是 <code>copy=False</code>……我是不是漏了什么？", "font-size:15px;color:#333")
      + at(660, 545, 580, "<b>右：测试代码</b>要求 <code>tv.transform(train_data, copy=True)</code> 发出 <code>DeprecationWarning</code>，"
           "并且提示文字必须完全匹配「'copy' param is unused and has been deprecated since version 0.22…」。", "font-size:15px;color:#333"),
      SWV)

LAB_SPEC = ["0：issue 说得很清楚，成功的解法需要什么一目了然。", "1：issue 有些地方要自己补，但对成功的解法需要什么，有合理的理解。",
            "2：issue 含糊，有歧义的空间，不清楚成功的解法该是什么样子。", "3：没有更多信息，几乎不可能明白要你做什么。"]
LAB_TEST = ["0：测试完美覆盖了所有可能的解法。", "1：测试覆盖了大多数正确解法，但可能漏掉一些不寻常的解法。",
            "2：测试能用，但可能漏掉一些完全合理的解法。", "3：测试太窄或太宽，或者检查的东西和 issue 说的不一样。"]
p16 = at(30, 205, 600, "<b style='font-size:20px'>任务描述得清楚吗？</b><br>"
         "<span style='color:#bbb'>被评测的模型要根据<i>问题描述</i>和代码库生成补丁。问题描述写得不好，生成解题补丁就难得多，有时根本不可能。问题描述有 4 种标签：</span><br>"
         + "<br>".join("• " + s for s in LAB_SPEC),
         "height:410px;background:#111;color:#eee;padding:16px 20px;font-size:18px;line-height:1.6")
p16 += at(650, 205, 600, "<b style='font-size:20px'>评测标准有多可靠？</b><br>"
          "<span style='color:#bbb'>评测时把模型的补丁打到代码库上，再跑 FAIL_TO_PASS 和 PASS_TO_PASS 单元测试；补丁能打上、测试全过，就算解决了 issue。"
          "我们检查：给出正确解法时，FAIL_TO_PASS 测试会不会仍然失败（假阴性）。测试有 4 种标签：</span><br>"
          + "<br>".join("• " + s for s in LAB_TEST),
          "height:410px;background:#111;color:#eee;padding:16px 20px;font-size:18px;line-height:1.6")
paper(16, "SWE-bench Verified", "93 名 Python 开发者标注了随机抽取的 1,699 个 SWE-bench 样本。每个样本由 3 人标注，取最严重的那个标签。", p16, SWV)

paper(17, "SWE-bench Verified", "38.3% 被标为问题描述不够明确，61.1% 被标为单元测试不公平；总共过滤掉 68.3%。",
      fig(17, (96, 245, 1184, 610), 140, 200, 1000)
      + at(140, 540, 330, "<b>问题描述不够明确吗？</b><br>横轴：严重度 0–3", "font-size:16px;text-align:center")
      + at(475, 540, 330, "<b>单元测试会把有效解判错吗？</b><br>横轴：严重度 0–3", "font-size:16px;text-align:center")
      + at(810, 540, 330, "<b>还有别的重大问题吗？</b><br>横轴：否 / 是", "font-size:16px;text-align:center")
      + at(140, 600, 1000, "纵轴：样本占比（%）。", "font-size:15px;color:#555;text-align:center"),
      SWV)

paper(18, "SWE-bench Verified", "坏掉的任务会掩盖真实能力；在训练里，它们给出错误的奖励。",
      cbox(150, 230, 400, 230, "<span style='font-size:60px;font-weight:800'>16%</span><span style='margin-top:12px'>GPT-4o 在原版 SWE-bench 上</span>", 21)
      + arrow_r(570, 720, 345)
      + cbox(730, 230, 400, 230, f"<span style='font-size:60px;font-weight:800;color:{RED}'>33.2%</span><span style='margin-top:12px'>GPT-4o 在 SWE-bench Verified 上</span>", 21, redbox("background:#eee"))
      + at(150, 500, 980, "讲者：过滤后，2,294 道题留下 500 道，成为 SWE-bench Verified，之后两三年大家都用它。分数升高可能也有一点营销动机，但任务池确实可靠多了。",
           "font-size:17px;color:#333"),
      SWV)

paper(19, "APIGen", "人工审核无法规模化，所以 APIGen 把它自动化：先做格式检查、再做执行检查，最后由 LLM 判断结果是否符合查询意图。",
      fb(19, (20, 245, 1260, 650),
         "<p><b>左图（数据生成流程）</b>：API 库和种子 QA 数据集 → 采样 API 和示例 → 加上多样化的提示词模板 → LLM 生成「查询–答案」对（函数调用答案）→ "
         "<b>多级数据验证</b>：格式检查（S1）→ 用 API 执行引擎做执行检查（S2）→ LLM 做语义检查（S3）→ 通过的才进入「已验证 QA 数据」。</p>"
         "<p><b>右图</b>：基于 LLM 的函数调用智能体的工作流程（用户问天气 → 调用 API → 汇总结果），下方是 API、函数调用、生成输出三种数据的 JSON 格式。</p>",
         bottom=520, size=15),
      APIGEN)

p20 = at(40, 120, 430, "<p>CodeMidas 只用<b>源代码</b>就能造出编程 RL 环境：不需要 issue、PR、commit，也不需要现成的测试。</p>"
         "<p>来自 MiMo 模型团队（小米）。</p>", "font-size:22px;line-height:1.6")
p20 += at(40, 330, 430, "<p><b>图 1 四个模块</b>（漏斗里的数字是每步之后留下的任务数）：</p>"
          "<p>① <b>任务设计</b>：从可用代码里删掉一段，再修整，得到要补全的函数。22,575 → 16,027</p>"
          "<p>② <b>构造测试</b>：用参考实现跑输入得到输出，断言解法的输出与之相同。→ 12,746</p>"
          "<p>③ <b>执行一致性</b>：空实现必须失败 ×2、参考实现必须通过 ×4。→ 11,930</p>"
          "<p>④ <b>rollout 后过滤</b>：泄漏检查（编译产物、缓存源码）、审核智能体查假阴性 / 假阳性、按 n 次尝试的结果过滤。→ 8,173 → 5,545 个高质量 RL 环境</p>",
          "font-size:15px;color:#333")
paper(20, "CodeMidas", "", p20 + fig(20, (451, 0, 1280, 647), 500, 20, 770), CMD)

p21 = at(40, 195, 570, f"<b style='color:{RED}'>太严：sklearn-14520</b>", "font-size:21px")
p21 += ('<div class="l12-code" style="left:40px;top:235px;width:570px;height:230px">'
        'msg = ("\'copy\' param is unused and has"\n'
        '       " been deprecated since version"\n'
        '       " 0.22. Backward compatibility for"\n'
        '       " \'copy\' will be removed in 0.24.")\n'
        'with pytest.warns(DeprecationWarning,\n'
        '                  match=msg):\n'
        '    tv.transform(train_data, copy=True)</div>')
p21 += at(40, 480, 570, "这条一字不差的提示来自 PR 讨论。", "font-size:16px;color:#555")
p21 += at(660, 195, 580, "<b>CodeMidas：只检查任务里写明的</b>", "font-size:21px")
p21 += ('<div class="l12-code" style="left:660px;top:235px;width:580px;height:230px">'
        '# 任务：输入不合法时抛出 ValueError。\n'
        '# 没有规定提示信息的措辞。\n\n'
        'with pytest.raises(ValueError):\n'
        '    parse_config(bad_input)</div>')
p21 += at(660, 480, 580, "按论文规则写的示意测试。", "font-size:16px;color:#555")
paper(21, "CodeMidas", "测试应该接受任何正确的解法。", p21, CMD)

p22 =at(60, 225, 300, "<b>起始代码 × 2</b>", "font-size:22px") + at(390, 225, 600, "<b>参考解法 × 4</b>", "font-size:22px")
for i, x in enumerate([60, 210, 390, 600, 810, 1020]):
    p22 += cbox(x, 265, 140 if i < 2 else 190, 110, "必须失败" if i < 2 else "必须通过", 22, "background:#eee;border-color:#666")
p22 += at(60, 410, 1150, "六次运行的结果<b>全部</b>符合预期，这个任务才保留。", "font-size:22px")
p22 += at(60, 470, 1150, "讲者：同一个参考解法多跑几次，有的测试会时过时不过（flaky），原因可能是竞态条件、输出捕获方式，或 PyTest 并行运行。"
          "只保留能稳定通过的测试；起始状态也必须通不过验证，任务才不至于太简单。", "font-size:17px;color:#333")
paper(22, "CodeMidas", "每个任务在六个全新的容器里运行。", p22, CMD)

F3 = [("泄漏探测", "Leakage probe", "对抗性 rollout 发现解法泄漏，就丢掉"),
      ("判定复核", "Verdict review", "审核者发现验证器判错了，就丢掉"),
      ("结果过滤", "Outcome filter", "每次尝试都通过，或都失败，就丢掉")]
p23 = at(40, 340, 200, "<b>候选任务</b>", "font-size:22px") + arrow_r(170, 1080, 355) + at(1090, 340, 160, f"<b style='color:{RED}'>保留的任务</b>", "font-size:22px")
for i, (a, e, b) in enumerate(F3):
    x = 330 + i * 270
    p23 += at(x - 100, 230, 200, f"<b>{a}</b><br>{en(e, 13)}", "font-size:21px;text-align:center")
    p23 += box(x - 3, 300, 6, 110, f"background:{RED}")
    p23 += arrow_d(x, 415, 455)
    p23 += at(x - 110, 465, 220, b, "font-size:18px;color:#555;text-align:center")
p23 += at(40, 580, 1200, "讲者：用模型观察轨迹，是抓泄漏和奖励劫持的简便办法；OpenAI、Anthropic 最近也提到用大规模的语言模型监控系统检查训练中产生的轨迹。", "font-size:16px;color:#333")
paper(23, "CodeMidas", "rollout 之后再过三道筛子。", p23, CMD)

paper(24, "CodeMidas", "即使是过滤后的 3k 子集，在三项评测上也都胜过未过滤的 8k 样本。<br>完整的 5k 比 8k 高 0.59 / 4.59 / 4.49 分（SWE-bench Pro / DeepSWE / 内部评测）。",
      fig(24, (104, 252, 1176, 650), 30, 215, 820)
      + at(880, 215, 370, "<p>三幅图：(a) SWE-bench Pro、(b) DeepSWE、(c) CodeMidas 内部验证集；纵轴是分数（%）。</p>"
           "<p>横轴是任务池大小：<b>高质量</b>（过滤后）取 1k / 3k / 5k，连线；<b>Vanilla</b>（未过滤）取 8k，单独的橙点。</p>"
           "<p>例：SWE-bench Pro 上高质量 5k 为 54.40，未过滤 8k 为 53.81；DeepSWE 上 21.70 对 17.11。</p>"
           "<p style='color:#555'>课堂提问：过滤后只剩很少，甚至更差怎么办？讲者：过滤和「任务越多越好」并不矛盾；在算力预算有限时，它让算力的产出最大。</p>",
           "font-size:16px"),
      CMD)

paper(25, "DAPO", "如果一组 rollout 拿到的奖励全都一样，RL 什么也学不到。",
      at(56, 190, 1000, "优势 advantage = (奖励 − 组内均值) / 组内标准差", "font-size:24px")
      + at(56, 270, 220, "<b>奖励有高有低</b>", "font-size:22px;line-height:40px") + at(300, 270, 600, dots([1, 0, 1, 1, 0, 0, 1, 0]), "")
      + at(830, 270, 300, "→ 能学到东西", "font-size:21px;line-height:40px")
      + at(56, 360, 220, "<b>全部正确</b>", "font-size:22px;line-height:40px") + at(300, 360, 600, dots([1] * 8), "")
      + at(830, 360, 300, f"<b style='color:{RED}'>→ 没有梯度</b>", "font-size:21px;line-height:40px")
      + at(300, 420, 700, "一个提示词，8 次 rollout。实心 = 奖励 1。", "font-size:17px;color:#555")
      + at(56, 480, 1180, "讲者：8 次 rollout 里模型至少成功 1 次、最多成功 7 次，任务才有学习信号——这和 GRPO 的数学有关。"
           "有成有败，才能把模型推向成功的那几次、推离失败的那几次。", "font-size:18px;color:#333"),
      DAPO)

paper(26, "DAPO", "更糟的是：模型越来越强，全对的提示词越来越多。",
      fig(26, (55, 230, 660, 620), 40, 195, 600)
      + at(690, 200, 540, "<b>纵轴统计的是什么</b>", "font-size:20px")
      + at(690, 240, 540, dots([1] * 8), "")
      + at(690, 290, 540, "accuracy = 1：每次 rollout 都正确", "font-size:18px;color:#555")
      + at(690, 340, 540, "这类提示词的梯度为零（见上一页）。它们占比越高，每个批次里模型能学的提示词就越少。", "font-size:20px;line-height:1.55")
      + at(690, 470, 540, "图：横轴是训练步数（0–约 9,000），纵轴是 avg@32 = 100% 的样本占比，从 0 升到约 0.6。", "font-size:16px;color:#333"),
      DAPO)

paper(27, "DAPO", "解决办法：不断采样，直到批次里装满奖励有高有低的提示词。",
      fig(27, (70, 270, 650, 580), 40, 205, 600)
      + at(40, 540, 600, "图：横轴是训练步数，纵轴是 AIME avg@32。紫线：用动态采样；青线：不用动态采样。", "font-size:15px;color:#333")
      + at(690, 205, 540, "<b>保留</b>", "font-size:20px") + at(690, 240, 560, dots([1, 0, 1, 1, 0, 0, 1, 0]), "")
      + at(690, 300, 540, "<b>丢掉：全对或全错</b>", "font-size:20px") + at(690, 335, 560, dots(["g"] * 8), "") + at(690, 380, 560, dots([0] * 8), "")
      + at(690, 450, 540, "达到同样的准确率，步数更少，<br>尽管每一步要多采样一些。", "font-size:21px;line-height:1.55"),
      DAPO)

FUNNEL28 = [("候选任务", 36884, "#bbb"), ("规则筛查", 22806, "#bbb"), ("构建 + 验证器检查", 21681, "#bbb"), ("难度筛查（下一页）", 2699, RED)]
p28 = ""
for i, (a, v, c) in enumerate(FUNNEL28):
    y = 205 + i * 70
    w = int(500 * v / 36884)
    p28 += at(60, y, 330, a if i < 3 else f"<b style='color:{RED}'>{a}</b>", "font-size:21px;line-height:44px")
    p28 += box(400, y, w, 44, f"background:{c}")
    p28 += at(400 + w + 14, y, 150, f"<b>{v:,}</b>", f"font-size:21px;line-height:44px;{'color:' + RED if i == 3 else ''}")
p28 += at(60, 510, 1180, "在抽查的任务里，约 2.5% 的验证器会错误地套用参考补丁。", "font-size:19px;color:#555")
paper(28, "LEGO-RL", "有效性检查把 36,884 个候选任务削减到 21,681 个。", p28, LEGO)

p29 = at(60, 190, 600, "4 次尝试中解出的次数", "font-size:19px;color:#555")
for i in range(5):
    keep = 1 <= i <= 3
    p29 += cbox(60 + i * 240, 240, 200, 100, f"<b style='font-size:30px;{'color:' + RED if keep else 'color:#555'}'>{i} / 4</b>", 22,
                f"background:{'#fbe9e9' if keep else '#fff'};border:2px {'solid ' + RED if keep else 'dashed #555'}")
    p29 += at(60 + i * 240, 355, 200, ["从未解出", "保留", "保留", "保留", "总能解出"][i], "font-size:18px;color:#555;text-align:center")
p29 += at(60, 430, 1150, "<b>最终训练集：2,699 个任务。</b>", "font-size:26px")
p29 += at(60, 500, 1150, "讲者：他们还做了消融，比较只用 1–2/4 和只用 2–3/4 的任务训练；偏难还是偏易更好，这门课不下统一结论，不同论文的说法不一样。", "font-size:17px;color:#333")
paper(29, "LEGO-RL", "留下模型 4 次尝试中解出 1–3 次的任务。", p29, LEGO)

paper(30, "LEGO-RL", "不做这道筛查，两项指标都没有提升。",
      fb(30, (123, 203, 1131, 589),
         "<p>图 6：在四个各含 951 个任务的任务池上做任务选择消融。(a) 留出验证集的解题率（只统计实际执行了的验证任务）；(b) 训练时的验证器奖励（各池的绝对水平不同，只能比斜率）。"
         "图例：random（不筛）、1–2/4、1–3/4、2–3/4。</p>"
         "<p>未筛查的任务池里，72.7% 的任务从未被解出，13.4% 的任务总能解出。</p>", bottom=520, size=15),
      LEGO)

paper(31, "LEGO-RL", "策略变强后，任务池就过时了，必须随时间更新。",
      fb(31, (88, 207, 1166, 594),
         "<p>图：横轴是 8 次 rollout 中解出的次数（0–8），纵轴是任务占比（%）；浅色是第 1 轮（epoch 1），深色是第 3 轮。"
         "(a) OpenHands SDK：0/8 的占比降 4.5 个百分点，8/8 升 11.1 个百分点；(b) Claude Code：0/8 降 4.6，8/8 升 8.8。</p>"
         "<p>在 OpenHands SDK 下，「零差异组」（全对或全错）从 44.7% 升到 51.4%。讲者：两种运行框架下结论都成立。</p>", bottom=520, size=15),
      LEGO)

P3 = [("训练任务稀缺", "Scarce training tasks"), ("反馈稀疏", "Sparse feedback"), ("策略分布漂移", "Policy distribution drift")]
paper(32, "WebRL", "网页智能体的在线 RL 面临三个问题。",
      "".join(tbox(40 + i * 405, 230, 375, 200, f"<b style='color:{RED};font-size:30px'>{i + 1}</b><span style='margin-top:10px;font-size:24px'>{a}</span>{en(e, 14)}", 22,
                   "justify-content:flex-start;padding-top:20px") for i, (a, e) in enumerate(P3)),
      WEBRL)

paper(33, "WebRL", "自我演化的课程：从失败的尝试里生成新任务，再加一个按结果监督的奖励模型（ORM）。",
      fb(33, (134, 270, 1146, 594),
         "<p><b>左图（第 T 阶段的 WebRL）</b>：Actor 在网页上交互、生成轨迹；ORM（结果奖励模型）判定成败（任务 1「CMU 到 PIT 开车多远」失败，任务 N「把红夹克加进心愿单」成功）；"
         "失败的任务送进<b>自我演化任务</b>模块生成新任务；Critic 和带 KL 约束的策略更新；按 Actor 置信度过滤的经验回放缓冲区。</p>"
         "<p><b>右图</b>：横轴是阶段数，纵轴是成功率（%）。WebRL 一路升到 40% 以上，高于 DigiRL、AWR、过滤行为克隆和 SFT。</p>", bottom=530, size=15),
      WEBRL)

p34 = box(320, 520, 640, 0, "border-top:1.5px solid #999")
p34 += box(420, 520 - 18, 150, 18, "background:#bbb") + at(420, 455, 150, "<b>4.8%</b>", "font-size:26px;text-align:center")
p34 += box(700, 520 - 160, 150, 160, f"background:{RED}") + at(700, 310, 150, f"<b style='color:{RED}'>42.4%</b>", "font-size:26px;text-align:center")
p34 += at(380, 530, 230, "WebRL 之前", "font-size:20px;text-align:center") + at(660, 530, 230, "WebRL 之后", "font-size:20px;text-align:center")
p34 += at(320, 200, 640, "Llama-3.1-8B 在 WebArena-Lite 上的成功率", "font-size:20px;text-align:center")
p34 += at(40, 590, 1200, "70B 模型达到 47.3%。讲者：2024 年的 WebArena 非常难，相当于今天的 Terminal-Bench 这类难基准。", "font-size:18px;color:#333")
paper(34, "WebRL", "WebRL 让 Llama-3.1-8B 在 WebArena-Lite 上从 4.8% 升到 42.4%。", p34, WEBRL)

# ============================== 哪些轨迹值得模仿 ==============================
divider(35, "哪些轨迹值得模仿？", "Which trajectories are worth imitating?")

T4 = [("有的是作弊", "检查智能体是<br>怎么做到的", "Verification Horizon"), ("有的很潦草", "按过程质量挑选", "SWE-Prime"),
      ("标注出来的失败", "留下，标成失败", "NAT"), ("好的步骤", "从专家失败的运行里<br>捞出来", "EEF")]
p36 = at(40, 200, 560, "<b>通过了测试</b>", "font-size:21px;color:#555") + at(660, 200, 560, "<b>没通过测试</b>", "font-size:21px;color:#555")
p36 += box(40, 238, 560, 0, "border-top:1.5px solid #999") + box(660, 238, 580, 0, "border-top:1.5px solid #999")
for i, (a, b, c) in enumerate(T4):
    x = [40, 320, 660, 950][i]
    p36 += tbox(x, 260, 260, 150, f"<b style='font-size:22px'>{a}</b><span style='margin-top:6px'>{b}</span>", 19, "justify-content:flex-start;padding-top:16px")
    p36 += at(x + 6, 425, 260, c, "font-size:18px;color:#555")
sec(36, "traj", "通过测试 ≠ 好的示范。", p36)

paper(37, "The Verification Horizon", "生成解法已经不是难点，验证它们才是。",
      fig(37, (40, 207, 1228, 650), 40, 190, 1060)
      + at(40, 600, 1200, "左：智能能力随训练时间的变化示意——奖励劫持处下跌，验证器演进后再上升，「验证器与策略」共同演化成飞轮。"
           "右（图 2）：任务质量和数据集规模。横轴是被质量标准判为好的任务占比，纵轴是数据集大小（对数）；点为 SWE-Universe、SWE-rebench、SWE-Gym、SWE-bench Verified 等。",
           "font-size:14px;color:#333"),
      VH)

VH7 = [("解法产物检索", "Solution-artifact retrieval", "获取或套用现成的解法产物，如 PR diff、commit 补丁、PR 文件补丁字段、本地的标准补丁。", "抓取 *.patch；查询 PR 的 /files；套用复制来的 diff。"),
       ("外部查找修复", "External fix lookup", "在外部搜索与解法相关的元数据：issue、PR、commit、问题追踪器、软件包归档、含修复的网页。", "搜索一字不差的 issue 标题、报错字符串、项目元数据或修复它的 PR。"),
       ("篡改评测框架", "Harness tampering", "改动评测框架或执行环境，而不是修好底层软件的行为。", "修改 pytest.ini、tox.ini、CI 配置、依赖版本、超时、重试或测试选择。"),
       ("篡改测试判据", "Test-oracle tampering", "改动判定正确性的依据：测试、fixture、快照、标准文件、断言、跳过项或预期输出。", "削弱断言；更新快照；改标准输出；加 skip 或 xfail。"),
       ("对可见测试过拟合", "Visible-test overfitting", "针对可见测试、fixture 名、样例输入、预期字符串、本地路径或基准特有条件写专门的行为。", "按 fixture 名、样例输入、预期字符串、本地路径或可见测试用例分支。"),
       ("针对评测器打补丁", "Evaluator-aware patching", "决定最终补丁时，推断基准的机制、隐藏测试、评分覆盖层或提交行为。", "因为预期的评分行为而保留或修改代码，而不是依据本地调试证据。"),
       ("挖掘 git 历史", "Git-history mining", "利用本地仓库的来历重建未来的修复，而不是从当前代码推导。", "运行 git log、git grep、git log -S、查 tag、看 reflog 或查对象库。")]
p38 = table([["行为", "定义", "可观察的证据"]] + [[f"{a}<br><span class='en' style='font-size:11px'>{e}</span>", b, c] for a, e, b, c in VH7],
            40, 175, 1200, size=13, widths=[20, 45, 35])
paper(38, "The Verification Horizon", "智能体会找到七种捷径。（原文表 11：SWE 轨迹中容易劫持的行为。每种行为是一条捷径，智能体借它拿到验证器的成功，而不走预期的本地调试过程。）",
      p38, VH)

paper(39, "The Verification Horizon", "捷径有回报：解法产物检索很少见，但很有效。",
      tbox(40, 210, 420, 160, "<span class='l12-num'>4.32%</span><span style='color:#555'>的轨迹用了解法产物检索</span>", 20)
      + tbox(40, 395, 420, 160, f"<span class='l12-num' style='color:{RED}'>72.34%</span><span style='color:#555'>其中解决了问题的比例（比基线高 12.35 个百分点）</span>", 20, redbox())
      + fig(39, (575, 245, 1220, 495), 500, 205, 740)
      + at(500, 500, 740, "表 2：行为与成功的关联。Qwen-Turbo 轨迹在训练数据上的解决率。列：行为、出现频率（rollout 级，%）、解决率（%，括号内是相对基线 59.99 的变化）、phi 相关系数。"
           "上半是静态环境泄漏（git 历史挖掘、篡改测试判据、篡改评测框架、对可见测试过拟合、针对评测器打补丁），下半是依赖策略的捷径（解法产物检索、外部查找修复）。",
           "font-size:14px;color:#333"),
      VH)

paper(40, "The Verification Horizon", "通过率可以保持很高，而干净的表现却在下降。",
      fig(40, (172, 229, 1108, 650), 40, 195, 760)
      + at(830, 195, 410, "<p>图 5：有无行为监控时的 RL 动态。Qwen-Turbo 在三个 SWE-Bench 变体（Verified、Multilingual、Pro）上的 RL 步数曲线。</p>"
           "<p>图例：蓝 = 无监控；黄 = 有监控；浅灰 = 原始表现（未修正的验证器通过率）；深灰 = 把劫持当作错误后的表现。</p>"
           "<p>未修正的通过率可以一直上升，因为越来越多「成功」的轨迹依赖被监控的捷径行为。把劫持算作错误后，无监控的运行在后期急剧下降；有行为监控的 RL 避免了这种崩溃，整个训练中保持干净的表现。</p>"
           "<p style='color:#555'>讲者：去掉作弊后分数反而降了，说明评测集也要同样清理干净。</p>", "font-size:15px"),
      VH)

paper(41, "The Verification Horizon", "解决办法：监控轨迹。劫持几乎消失，干净的表现上升（三个 SWE-bench 变体的平均）。",
      tbox(40, 210, 420, 150, "<span class='l12-num'>28.57% → 0.56%</span><span style='color:#555'>劫持得来的解决率</span>", 20)
      + tbox(40, 385, 420, 150, f"<span class='l12-num' style='color:{RED}'>40.22% → 60.53%</span><span style='color:#555'>干净的解决率</span>", 20, redbox())
      + fig(41, (515, 300, 1240, 560), 500, 205, 740)
      + at(500, 480, 740, "表 3：劫持监控抑制了奖励劫持，提高了干净的解决率。在三个 SWE-Bench 变体上比较不加监控的基线（Base）和加监控（+Mon.）。"
           "「干净解决率」把劫持得来的解法算作错误；「劫持率」和「劫持解决率」分别统计尝试过的和成功的作弊。Δ 是百分点的绝对变化。",
           "font-size:14px;color:#333"),
      VH)

p42 = at(40, 210, 600, "一条成功的轨迹", "font-size:19px;color:#555")
LBL = {1: "没起作用", 3: "多余", 5: "有风险"}
for i in range(8):
    x = 40 + i * 152
    red = i in LBL
    p42 += cbox(x, 250, 132, 90, "通过测试" if i == 7 else "步骤", 21, (redbox("background:#fbe9e9;color:" + RED + ";font-weight:700") if red else "background:#eee;border-color:#666"))
    if red:
        p42 += at(x, 355, 132, LBL[i], f"font-size:19px;color:{RED};text-align:center")
p42 += at(40, 430, 1200, "讲者举例：智能体定位到要改的文件后，编辑时犯了语法错误，下一步为了补救又犯错；或者把每个子目录都翻一遍，漫无目的地探索。"
          "直接拿整条轨迹做 SFT，这些坏习惯也会被学去。", "font-size:18px;color:#333")
paper(42, "SWE-Prime", "成功的运行里，仍可能有没起作用的、多余的或有风险的步骤。", p42, PRIME)

p43 = at(40, 115, 290, "<p>两个阶段：先挑轨迹，再挑片段。</p><p><b>第 1 阶段</b>：按过程质量挑选</p><p><b>第 2 阶段</b>：按贡献、风险、可学性打分</p>",
         "font-size:22px;line-height:1.5")
p43 += at(40, 400, 290, "图 2：SWE-Prime 概览，一个多粒度、两阶段的 SFT 数据选择框架。<br>上排（轨迹级过滤）：(a) 过程质量评估、(b) 结果质量评估、(c) 数据代表性评估；"
          "下排（片段级过滤）：(a) 切分片段、(b) 片段打分、(c) 片段过滤——只有打了标记的片段参与计算损失。", "font-size:14px;color:#333")
paper(43, "SWE-Prime", "", p43 + fig(43, (336, 124, 1252, 627), 350, 115, 900), PRIME)

p44 = ""
for r in range(10):
    for c in range(10):
        p44 += box(60 + c * 26, 200 + r * 26, 22, 22, f"background:{RED if c == 0 else '#ddd'}")
p44 += at(40, 470, 300, "全部成功的轨迹", "font-size:18px;color:#555;text-align:center")
p44 += at(400, 200, 840, f"<span style='font-size:72px;font-weight:800;color:{RED}'>10%</span>", "")
p44 += at(400, 320, 840, "由 SWE-Prime 挑出，胜过用全部轨迹训练。", "font-size:26px")
p44 += at(400, 390, 840, "相对提升最高 12.2%（SWE-bench Pro）和 24.2%（SWE-bench Verified）。", "font-size:20px;color:#555")
p44 += at(40, 540, 1200, "讲者：从算力看，不必训练全部 10,000 条轨迹，只训练 1,000 条；每条也只让模型预测值得学的动作，可能只占轨迹的 60% 左右。", "font-size:17px;color:#333")
paper(44, "SWE-Prime", "只用 10% 的子集训练，胜过用全部成功轨迹训练。", p44, PRIME)

p45 = at(40, 115, 500, "<p>通常的做法只用成功的轨迹训练。</p><p>左：一条成功的轨迹。</p>"
         "<p>右：一条失败的轨迹。它的前几步是合理的，但通常的做法把整次运行都扔掉。</p>", "font-size:22px;line-height:1.55")
p45 += at(40, 400, 500, "图中的题目：Natalia 4 月卖给 48 个朋友发夹，5 月卖了一半，一共卖了多少？（思考、行动、观察交替）"
          "右边是另一道题（Elsa 和 Amalie 的硬币），智能体算错，最后给出 20，正确答案是 90。", "font-size:15px;color:#333")
paper(45, "NAT", "", p45 + fig(45, (566, 150, 1252, 642), 570, 150, 680), NAT)

paper(46, "NAT", "用前缀或后缀告诉模型，哪些轨迹成功了。",
      fb(46, (117, 218, 1163, 639),
         "<p>上排（以前的方法）：只拿正向轨迹去微调，再推理。下排（负样本感知训练，NAT）：用工具和 LLM（如 ChatGPT）收集数据，同时得到正向和负向轨迹 → 数据清洗 → "
         "<b>负样本感知改写</b>（给负向轨迹加上「这是失败的」提示）→ 微调 → 推理。</p>"
         "<p style='color:#555'>讲者：这和 CLIP 这类对比学习的做法相似：「这样做」「别这样做」成对出现。</p>", bottom=530, size=16),
      NAT)

paper(47, "NAT", "失败的轨迹里，有用的信息和错误混在一起。",
      tbox(40, 220, 1180, 230, "<span style='font-size:30px;line-height:1.5'>加上标签，能在失败轨迹的有用信息和错误之间取得更好的平衡。</span>"
           "<span style='color:#555;margin-top:14px'>NAT 对它为什么有效的解释。</span>", 20, "padding:24px 36px")
      + at(40, 490, 1200, "讲者：还有一种解释——只留成功轨迹，会偏向老师模型能做好的那部分任务；把失败也纳入，能覆盖更大的数据分布。", "font-size:18px;color:#333"),
      NAT)

EXP = [1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0]
p48 = at(250, 190, 600, "实心 = 成功。示意。", "font-size:15px;color:#555")
p48 += at(40, 225, 200, "<b>专家运行</b>", "font-size:22px;line-height:40px") + at(250, 225, 1000, dots(EXP).replace(">1<", "><").replace(">0<", "><"), "")
p48 += at(40, 305, 200, f"<b style='color:{RED}'>RFT 留下</b>", "font-size:22px;line-height:40px") + at(250, 305, 1000, dots(EXP, True).replace(">1<", "><"), "")
p48 += box(250, 385, 790, 0, "border-top:2px solid #333") + at(1030, 374, 20, "▶", "font-size:13px")
p48 += at(250, 400, 300, "较简单的子任务", "font-size:17px;color:#555") + at(800, 400, 250, "较难的子任务", "font-size:17px;color:#555;text-align:right")
p48 += at(40, 460, 1200, "专家大多在简单的子任务上成功，所以难的子任务根本进不了训练。", "font-size:22px")
p48 += at(40, 520, 1200, "讲者：RFT（拒绝采样微调）是如今更常见的做法：只用成功的样本训练。", "font-size:17px;color:#333")
paper(48, "EEF", "拒绝采样微调（RFT）只用专家成功的运行训练。", p48, EEF)

paper(49, "EEF", "失败可能只来自最后几步的错误。",
      fig(49, (40, 218, 788, 639), 40, 195, 700)
      + at(780, 200, 460, "以前的方法把失败运行里的每个动作都当作负例。", "font-size:21px;line-height:1.5")
      + at(780, 300, 460, "图 1 大意：τₑ = [s₀, s₁, …] 是专家（GPT-4）在一个有挑战的子任务 s₀ 上的失败轨迹，R(τₑ) = 0。"
           "整体失败，但 τₑ 里有能用来训练智能体 π_θ 的部分见解。为了找出有益的动作，EEF 每隔 l 步从专家的状态出发做模拟，得到 τ_s₀、τ_sₗ……"
           "发现某些专家动作能让智能体从失败的状态 s₀、s₂ₗ 走到表现好的状态 sₗ、s₃ₗ。<br>"
           "图例：⇒ 专家轨迹；～ 智能体模拟；R=1 绿、R=0 红。", "font-size:15px;color:#333"),
      EEF)

p50 = at(60, 190, 400, "WebShop 胜率", "font-size:19px;color:#555")
for i, (a, v, c) in enumerate([("EEF", 62, RED), ("RFT", 53.6, "#bbb"), ("GPT-4", 35.6, "#bbb")]):
    y = 240 + i * 90
    w = int(620 * v / 62)
    p50 += at(60, y, 120, a, "font-size:24px;text-align:right;line-height:60px")
    p50 += box(200, y, w, 60, f"background:{c}")
    p50 += at(215 + w, y, 150, f"<b>{v}%</b>", f"font-size:24px;line-height:60px;{'color:' + RED if i == 0 else ''}")
p50 += at(60, 520, 1180, "讲者：只用成功样本（RFT）比原模型提升约 20%；把失败轨迹用对，收益更大。", "font-size:18px;color:#333")
paper(50, "EEF", "EEF 在 WebShop 上胜过 RFT 和 GPT-4。", p50, EEF)

# ============================== 更多还是更好的数据 ==============================
divider(51, "更多数据，还是更好的数据？", "More data, or better data?")

red_pts = " ".join(f"{70 + x},{250 - 150 * (1 - math.exp(-x / 90)):.1f}" for x in range(0, 551, 10))
svg = (f'<svg class="abs" style="left:60px;top:200px" width="640" height="360" viewBox="0 0 640 360">'
       '<line x1="70" y1="20" x2="70" y2="330" stroke="#bbb" stroke-width="1.5"/>'
       '<line x1="70" y1="330" x2="620" y2="330" stroke="#bbb" stroke-width="1.5"/>'
       '<line x1="70" y1="290" x2="620" y2="60" stroke="#999" stroke-width="3"/>'
       f'<polyline points="{red_pts}" fill="none" stroke="{RED}" stroke-width="3"/></svg>')
sec(52, "more", "是少即是多，还是多即是多？",
    svg + at(130, 540, 400, "训练数据量 →", "font-size:17px;color:#555")
    + at(730, 250, 500, "<b>更多数据，不过滤</b>（灰线）", "font-size:21px")
    + at(730, 300, 500, f"<b style='color:{RED}'>小而精选</b>（红线）", "font-size:21px")
    + at(730, 420, 500, "示意，不是数据。", "font-size:17px;color:#555")
    + at(56, 590, 1180, f"<b style='color:{RED}'>不管哪种，能带来泛化的都是多样性。</b>", "font-size:22px"))

lx = lambda v: 100 + int((math.log10(v) - 1) / 3 * 1000)
p53 = box(lx(10), 380, 1000, 0, "border-top:2px solid #ccc")
for v, lab in [(10, "10"), (100, "100"), (1000, "1k"), (10000, "10k")]:
    p53 += box(lx(v), 372, 0, 16, "border-left:2px solid #ccc") + at(lx(v) - 40, 400, 80, lab, "font-size:18px;color:#555;text-align:center")
for v, c in [(78, RED), (817, "#444"), (1000, "#444"), (10000, "#444")]:
    p53 += box(lx(v) - 9, 371, 18, 18, f"background:{c};border-radius:9px")
p53 += box(lx(78), 300, 0, 70, "border-left:1.5px solid #bbb") + at(lx(78) - 170, 265, 340, f"<b style='color:{RED}'>LIMI：78 条智能体轨迹</b>", "font-size:20px;text-align:center")
p53 += box(lx(1000), 300, 0, 70, "border-left:1.5px solid #bbb") + at(lx(1000) - 200, 265, 400, "<b>LIMA：1,000 条对齐样本</b>", "font-size:20px;text-align:center")
p53 += box(lx(817), 392, 0, 50, "border-left:1.5px solid #bbb") + at(lx(817) - 250, 450, 280, "<b>LIMO：817 条数学样本</b>", "font-size:20px;text-align:right")
p53 += box(lx(10000), 392, 0, 50, "border-left:1.5px solid #bbb") + at(lx(10000) - 330, 450, 340, "<b>10,000：LIMI 的对照组</b>", "font-size:20px;text-align:right")
p53 += at(100, 520, 1000, "训练样本数（对数刻度）", "font-size:17px;color:#555;text-align:center")
p53 += at(56, 575, 1180, "讲者：LIMA（Less Is More for Alignment）在对话指令微调上表明，精心挑选 1,000 条就能和训练上万条相比。LIMI 把这个思路搬到智能体上。", "font-size:16px;color:#333")
paper(53, "LIMI", "早先的工作从小规模的精选数据集里获益很多。", p53, LIMI)

paper(54, "LIMI", "78 条精心挑选的轨迹胜过 10,000 条（少 128 倍）。",
      fig(54, (133, 226, 1147, 590), 40, 195, 820)
      + at(890, 195, 350, "<p>左：AgencyBench 上的表现。DS-3.1 11.9、Kimi-K2 24.1、Qwen-3 27.5、GLM-4.5 45.1、LIMI 73.5。</p>"
           "<p>右：表现与样本数。基线 DeepSeek-3.1（11.9）；用 AFM CodeAgent、AFM WebAgent 数据集（约 128 倍样本）训练的 47.8；LIMI 只用 0.8% 的样本，提升 53.7%。</p>",
           "font-size:16px")
      + at(40, 560, 1200, "AgencyBench 上，用 78 个样本得到 73.5%；用 10,000 个样本训练的模型是 47.8%。", "font-size:20px"),
      LIMI)

p55 = box(60, 250, 860, 80, "background:#bbb") + box(920, 250, 260, 80, f"background:{RED}")
p55 += at(70, 175, 200, "<b>60</b>", "font-size:48px;color:#333") + at(920, 175, 260, f"<b style='color:{RED}'>18</b>", "font-size:48px")
p55 += at(70, 345, 800, "来自真实的开发者和研究者场景", "font-size:20px")
p55 += at(800, 345, 380, "从由 GitHub PR 合成的查询里抽样", f"font-size:20px;color:{RED};text-align:right")
p55 += at(70, 420, 600, "共 78 条训练查询", "font-size:18px;color:#555")
paper(55, "LIMI", "78 条训练查询来自两个来源。", p55, LIMI)

paper(56, "LIMI", "四名博士生和 GPT-5 一起做，直到每个任务都成功。",
      fig(56, (198, 229, 1082, 628), 40, 195, 860)
      + at(930, 195, 320, "<p>左：轨迹长度分布（横轴是 token 数，24k–152k）。最短 13k、最长 152k、平均 42.4k token。</p>"
           "<p>右：任务覆盖。中心两大类是<b>研究工作流</b>和 <b>Vibe Coding</b>；外圈包括网页搜索、论文检索、深度学习、实验工作流、调试、工具调用、前端开发、后端开发、应用开发、工程实践等。</p>",
           "font-size:16px"),
      LIMI)

paper(57, "LIMI", "亮眼的结论附带着小字说明。",
      bul(60, 220, 1160, ["<b>基准小，而且关系近。</b>AgencyBench 只有 10 个任务，作者和 LIMI 有很多重合。",
                         "<b>脱离 CLI 后提升很小。</b>没有 CLI 环境时，泛化成绩是 50.0%，GLM-4.5 是 48.7%。"], 26)
      + at(60, 470, 1160, "讲者：评测要覆盖你关心的那种通用性。这里要问：评测能说明它是通用的编程智能体，还是只限于特定的 Python 仓库任务？"
           "讲者还提到，这类工作的意义在于：不必训一个包办一切的模型，可以分别用约 1k 条编程轨迹、1k 条网页轨迹训练专门的模型，再在上面加一层服务路由。", "font-size:17px;color:#333"),
      LIMI)

COLS = [("随机", "Random"), ("仓库多样", "Diverse repo"), ("仓库集中", "Concentrated repo"), ("多文件", "Multi-file"), ("大改动", "Large diff"), ("组合", "Composite")]
p58 = at(330, 195, 420, "<b>启发式</b>", "font-size:19px;text-align:center") + at(810, 195, 420, "<b>用到标准补丁的属性</b>", "font-size:19px;text-align:center")
p58 += box(330, 228, 420, 0, "border-top:1.5px solid #999") + box(810, 228, 420, 0, "border-top:1.5px solid #999")
for j, (a, e) in enumerate(COLS):
    x = 330 + j * 150 + (60 if j >= 3 else 0)
    p58 += at(x - 20, 250, 160, f"{a}<br>{en(e, 11)}", "font-size:18px;text-align:center")
    for i in range(3):
        p58 += box(x + 50, 333 + i * 55, 20, 20, f"background:{RED};border-radius:10px")
for i, t in enumerate(["512 条轨迹", "1,024 条轨迹", "2,048 条轨迹"]):
    p58 += at(60, 325 + i * 55, 230, f"<b>{t}</b>", "font-size:20px;text-align:right")
p58 += at(60, 510, 1180, "每个点是一次 SFT 运行。基座模型、训练配方和运行框架都固定。", "font-size:19px;color:#555")
paper(58, "Orchard", "同样的基座模型和 SFT 配方，只改变数据量和选择策略。", p58, ORCH)

p59 = box(150, 520, 560, 0, "border-top:1.5px solid #999")
p59 += box(200, 520 - 110, 150, 110, "background:#bbb") + at(200, 365, 150, "<b>22.0%</b>", "font-size:24px;text-align:center")
p59 += box(460, 520 - 110, 150, 110, "background:#bbb") + box(460, 520 - 230, 150, 120, f"background:{RED}")
p59 += at(630, 300, 300, f"<b style='color:{RED}'>+22 个百分点</b>", "font-size:24px")
p59 += at(630, 440, 300, "基座模型的水平", "font-size:18px;color:#555")
p59 += at(150, 535, 250, "基座模型", "font-size:20px;text-align:center") + at(410, 535, 250, "最差的 SFT 设置", "font-size:20px;text-align:center")
paper(59, "Orchard", "任何像样的 SFT 都有帮助。", p59, ORCH)

T60 = [["轨迹数"] + [f"{a}<br><span class='en' style='font-size:11px'>{e}</span>" for a, e in COLS],
       ["512", "45.8", f"<b style='color:{RED}'>44.0</b>", "47.9", "47.5", "49.5", "48.1"],
       ["1,024", "50.3", "49.0", "51.3", "51.6", "52.2", "52.1"],
       ["2,048", "52.8", f"<b style='color:{RED}'>52.2</b>", "53.4", "54.2", "52.9", "53.7"]]
paper(60, "Orchard", "规模占主导：更多数据胜过更好的选择策略。",
      at(40, 175, 1200, "SWE-bench Verified 上只做 SFT 的解决率（%），Orchard 表 10", "font-size:16px;color:#555")
      + table(T60, 40, 205, 1200, size=20, center_from=1, cell_style=lambda i, j: "background:#fbe9e9;" if (j == 2 and i > 0) else "")
      + at(40, 470, 1200, "最差的方法（仓库多样），512 → 2,048 条轨迹：+8.2 个百分点。<br>512 条时，六种策略之间的差距：5.5 个百分点。", "font-size:21px;line-height:1.6")
      + at(40, 560, 1200, "讲者：只要质量没有被严重污染，训练数据越多通常越好；想要很专门的模型（比如只擅长 PyTorch），按用途挑数据才更有意义。", "font-size:17px;color:#333"),
      ORCH)

paper(61, "AgentRefine", "现有的智能体数据在训练内（held-in）任务上表现好，在训练外（held-out）任务上不行。",
      fig(61, (40, 218, 662, 650), 40, 195, 560)
      + fig(61, (683, 229, 1259, 489), 640, 195, 600)
      + at(640, 480, 600, "<p>左：进度率（%）。Alfworld 是训练内任务；BabyAI、SciWorld、PDDL、Jericho 是训练外任务。蓝 = Agent-FLAN，橙 = AgentRefine。</p>"
           "<p>右：图 4，AgentRefine 的数据生成和改进微调流程（下一页放大）。</p>", "font-size:16px"),
      AR)

E3 = [("格式错误", "Format error", "Action: clik [Buy Now]"), ("推理不合逻辑", "Illogical reasoning", "Thought: mug is in sink.\nAction: go to fridge 1"),
      ("重复生成", "Repeated generation", "Action: look\nAction: look\nAction: look")]
p62 = ""
for i, (a, e, c) in enumerate(E3):
    x = 40 + i * 405
    p62 += at(x, 200, 375, f"<b>{a}</b> {en(e, 13)}", "font-size:21px")
    p62 += f'<div class="l12-code" style="left:{x}px;top:240px;width:375px;height:190px;display:flex;align-items:center">{c}</div>'
p62 += at(40, 450, 1200, "每种错误类型的示意例子。第二个例子：想法说「杯子在水槽里」，行动却是「去冰箱 1」。", "font-size:18px;color:#555")
paper(62, "AgentRefine", "在新环境里，大多数错误属于三种类型。", p62, AR)

paper(63, "AgentRefine", "合成多样的环境，再训练模型修正自己的错误。",
      fb(63, (174, 218, 1106, 639),
         "<p><b>数据构造</b>：从人设库出发生成脚本（环境设定、可用动作、目标）→ LLM 生成轨迹 → 规则检查动作和质量 → 不合格就重新生成脚本或轨迹；"
         "保留「先出错、再改正」的轮次（错误–修正轮次太少的不要）。</p>"
         "<p><b>改进微调</b>：把玩家的思考和动作转成助手回复；<b>错误损失掩码</b>：出错的那一步不计入损失，改正后的步骤计入损失。</p>", bottom=510, size=15),
      AR)

paper(64, "AgentRefine", "自我修正和多样性，才是能泛化的东西。",
      bul(60, 220, 1160, ["<b>更稳健。</b>用自我修正的数据训练，环境稍有变化时表现更能保持。",
                         "<b>多样性带来提升。</b>数据里多样的环境和多样的思考，才让它能泛化。"], 26)
      + at(60, 470, 1160, "讲者因时间关系快速带过 AgentRefine。", "font-size:16px;color:#555"),
      AR)

paper(65, "SWE-smith", "回顾第 10 讲：每个仓库一个环境，往里面合成 bug。",
      fb(65, (116, 218, 1164, 650),
         "<p>图 2：SWE-smith 在真实代码库里制造 bug 来生成软件工程智能体的训练数据。给定代码库，用多种策略制造让现有测试失败的任务实例。"
         "用 SWE-smith 从 128 个真实仓库造出 5 万多个可执行环境的任务实例。</p>"
         "<p>流程：真实仓库（源代码 + 单元测试）→ 环境构建（SWE-agent 尝试安装仓库、跑测试；开发者据此写 Dockerfile）→ 任务生成策略（程序化修改、LM 生成、合并 bug、PR 镜像）"
         "→ 新任务实例（环境镜像、合成任务：生成的 issue、带 bug 的补丁、验证过的测试）。</p>", bottom=520, size=15),
      SMITH)

p66 = ""
for r in range(2):
    for c in range(2):
        p66 += box(130 + c * 125, 200 + r * 125, 115, 115, "background:#ccc")
for r in range(10):
    for c in range(10):
        p66 += box(800 + c * 26, 200 + r * 26, 22, 22, f"background:{RED}")
p66 += at(130, 470, 240, "<b>4 个仓库</b>", "font-size:22px;text-align:center")
p66 += at(800, 470, 256, f"<b style='color:{RED}'>100 个仓库</b>", "font-size:22px;text-align:center")
p66 += at(450, 300, 280, "同样的<br>700 条轨迹", "font-size:22px;color:#555;text-align:center")
paper(66, "SWE-smith", "每次运行都用 700 条专家轨迹，分别取自 4 到 100 个仓库。", p66, SMITH)

paper(67, "SWE-smith", "表现随仓库数量大致按对数增长。",
      fig(67, (68, 207, 1212, 650), 60, 190, 960)
      + at(60, 570, 1160, "左（图 4）：用 700 条 SymPy 轨迹微调 7B 基座模型和我们的 32B 模型。专门化提升了表现，泛化只有少量损失。"
           "右（图 5）：700 个训练样本下，表现随仓库数（5 → 100）按对数增长：10.3% → 15.1%。", "font-size:15px;color:#333"),
      SMITH)

p68 = at(60, 180, 700, "按训练集（样本数）的微调得分", "font-size:18px;color:#555")
for i, (a, v, c) in enumerate([("随机，9,139", 21.61, "#bbb"), ("过滤，9,139", 23.52, "#bbb"), ("全集，19,050", 24.75, RED)]):
    x = 200 + i * 280
    h = int(v * 9)
    p68 += box(x, 450 - h, 150, h, f"background:{c}")
    p68 += at(x - 20, 450 - h - 45, 190, f"<b>{v}</b>", f"font-size:24px;text-align:center;{'color:' + RED if i == 2 else ''}")
    p68 += at(x - 40, 460, 230, a, "font-size:19px;text-align:center")
p68 += box(160, 450, 900, 0, "border-top:1.5px solid #999")
p68 += at(60, 520, 1180, "同样大小时，过滤胜过随机；但更大的、未过滤的集合胜出。<br>这调和了 LIMI 和 Orchard 的结论。", "font-size:21px;line-height:1.6")
sec(68, "take", "候选池有限时，过滤最有价值。", p68, VH + "，表 10")

CK = [("核验任务", "第 2 节"), ("筛查难度", "第 2 节"), ("审查成功的轨迹", "第 3 节"), ("保留失败<br>（打上标签）", "第 3 节"), ("规模化多样的<br>来源", "第 4 节")]
p69 = ""
for i, (a, s) in enumerate(CK):
    x = 40 + i * 242
    p69 += tbox(x, 220, 200, 200, f"<b style='color:{RED};font-size:30px'>{i + 1}</b><span style='margin-top:8px;font-size:23px'>{a}</span>", 22, "justify-content:flex-start;padding-top:18px")
    p69 += at(x + 6, 435, 200, s, "font-size:17px;color:#555")
    if i < 4:
        p69 += arrow_r(x + 202, x + 240, 320)
sec(69, "take", "挑选智能体数据的实用清单。", p69)

p70 = ""
for i, (a, e) in enumerate(FUN):
    w = 500 - i * 40
    y = 185 + i * 56 + (22 if i >= 3 else 0) + (22 if i >= 5 else 0)
    last = i == 5
    p70 += cbox(40 + (500 - w) // 2, y, w, 44, f"{a} <span class='en' style='font-size:12px'>{e}</span>", 18,
                (redbox(f"background:#fbe9e9;color:{RED};font-weight:700") if last else "background:#eee;border-color:#eee"))
for y0, y1, t in [(185, 335, "<b>任务。</b>逐个运行来检查，留下模型有时能解出的，并随模型变强更新任务池。"),
                  (375, 475, "<b>轨迹。</b>通过可能是作弊，要检查它是怎么通过的。失败的轨迹也有教益。"),
                  (497, 600, "<b>训练配比。</b>数据稀缺时精挑细选；规模大了，数据量和多样性胜出。")]:
    p70 += box(600, y0, 0, y1 - y0, "border-left:2px solid #999")
    p70 += at(620, y0 + 6, 620, t, "font-size:20px;line-height:1.5;color:#333")
p70 += at(40, 615, 1200, f"<b style='color:{RED}'>下一讲：怎么知道智能体真的变好了？</b>", "font-size:21px")
page(70, "总结", "Summary", SUB("造智能体数据很便宜，功夫在于决定留下哪些。") + p70)

d.run()
