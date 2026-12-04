"""CS329Z Lecture 09 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 09 · 优化")
crop, fig = d.crop, d.fig

BOTTOM = 650  # 图片底边不超过这里（下面是来源行和左下角译制标记）

# 本讲自己的样式：类名加前缀 l9-，不和共享库的绝对定位类重名
CSS = """
.l9-tab { position:absolute; border-collapse:collapse; }
.l9-tab th, .l9-tab td { border-bottom:1px solid #bbb; padding:8px 12px; font-size:19px; line-height:1.4; text-align:left; vertical-align:top; }
.l9-tab th { border-top:2px solid #111; border-bottom:2px solid #111; }
.l9-box { position:absolute; border:2px solid #555; border-radius:8px; text-align:center;
          display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.3; }
.l9-pill { position:absolute; border-radius:22px; padding:16px 22px; font-size:22px; line-height:1.45; }
.l9-code { position:absolute; background:#1e1e1e; color:#e8e8e8; border-radius:10px; padding:16px 20px;
           font-family:"SF Mono", Menlo, Consolas, monospace; font-size:15px; line-height:1.5; white-space:pre-wrap; }
.l9-q { position:absolute; font-size:24px; line-height:1.45; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def nbox(x, y, w, h, html, size=22, style=""):
    return f'<div class="l9-box" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def arrow(x1, y1, x2, y2, color="#555"):
    """水平或竖直箭头。"""
    if y1 == y2:
        return (box(min(x1, x2), y1, abs(x2 - x1), 0, f"border-top:3px solid {color}")
                + at(x2 - 8 if x2 > x1 else x2 - 2, y1 - 12, 20, "▶" if x2 > x1 else "◀", f"font-size:14px;color:{color}"))
    return (box(x1, min(y1, y2), 0, abs(y2 - y1), f"border-left:3px solid {color}")
            + at(x1 - 7, y2 - 13 if y2 > y1 else y2 - 4, 20, "▼" if y2 > y1 else "▲", f"font-size:14px;color:{color}"))


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=120, wmax=860, x=30, size=17, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y + 5, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, bx, notes, y=118, bottom=545, wmax=1180, size=17):
    """上图下注：图在 y..bottom 之间尽量大、水平居中，注释在图下面。"""
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    w = fit_w(bx, y, wmax, bottom)
    h = int(w * bh / bw)
    return fig(n, bx, (1280 - w) // 2, y, w) + at(50, y + h + 12, 1180, notes, f"font-size:{size}px")


def P(t):
    return f'<p class="h">{t}</p>'


def credit(url, word="图片来源"):
    return src_line(f"{word}：{url}")


def redline(y, text, size=24, color="var(--accent)"):
    return at(40, y, 1200, text, f"font-size:{size}px;color:{color};text-align:center")


def bigtitle(zh, en_title, y=250, size=54):
    return at(60, y, 1160, zh + "<br>" + en(en_title, 26), f"font-size:{size}px;font-weight:700;text-align:center;line-height:1.35")


def table(rows, x, y, w, head=True, size=19, widths=None, style="", bold_first=True):
    """rows：二维列表；第一行作表头。widths：各列宽度（百分比）。"""
    h = f'<table class="l9-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if (head and i == 0) else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            bold = "font-weight:700;" if (bold_first and j == 0 and tag == "td") else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{bold}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


# ---------------- 原图上盖中文标注 ----------------
def _lines(n):
    """原 PDF 第 n 页的文字行：(文字, 字号, 1280 宽坐标框)。"""
    out = []
    for b in d.doc[n - 1].get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = "".join(s["text"] for s in ln["spans"]).strip()
            if t:
                out.append((t, ln["spans"][0]["size"], [v / d.S for v in ln["bbox"]]))
    return out


def L(n, keys, zh, size=18, color="#111", bg="#fff", pad=3, idx=None, extra="", align="center"):
    """盖住原页上以 keys 中任一开头的文字行（idx 指定第几处；默认把所有命中合成一块），换成中文。"""
    rs = [r for t, s, r in _lines(n) if any(t.startswith(k) for k in keys)]
    assert rs, (n, keys)
    if idx is not None:
        rs = [rs[idx]]
    x0, y0 = min(r[0] for r in rs) - pad, min(r[1] for r in rs) - pad
    x1, y1 = max(r[2] for r in rs) + pad, max(r[3] for r in rs) + pad
    st = (f"background:{bg};color:{color};font-size:{size}px;line-height:1.2;display:flex;align-items:center;"
          f"justify-content:{align};text-align:{align};{extra}")
    return (int(x0), int(y0), int(x1), int(y1), zh, st)


def whole(n, x, y, w, covers=(), bx=(0, 0, 1280, 665)):
    """整页（或大块）原图 + 中文覆盖块。covers 的坐标是原图（1280 宽）坐标：(x0, y0, x1, y1, html, style)。"""
    s = w / (bx[2] - bx[0])
    h = fig(n, bx, x, y, w)
    for cx0, cy0, cx1, cy1, html, st in covers:
        px, py = x + (cx0 - bx[0]) * s, y + (cy0 - bx[1]) * s
        h += at(int(px), int(py), int((cx1 - cx0) * s), html,
                f"height:{int((cy1 - cy0) * s)}px;{st}")
    return h


def frame(n, zh, en_title, note, covers=(), top=110, bot=720, wmax=900, size=17):
    """MIPROv2 逐帧演示页：原图（去掉英文大标题）+ 中文标注 + 右侧说明。"""
    bx = (0, top, 1280, bot)
    w = fit_w(bx, 112, wmax, 655)
    return page(n, zh, en_title, whole(n, 30, 112, w, covers, bx) + at(30 + w + 30, 120, 1220 - w - 30, note, f"font-size:{size}px"))


# 各大节分隔页底部的进度条
TABS = [("条件", "Conditions"), ("上下文 / 提示词", "Context/Prompt"), ("权重", "Weights"),
        ("智能体", "Agents"), ("怎么选？", "Which to Use?")]
T_L8 = [("单 vs 多智能体", "SAS vs MAS"), ("编排", "Orchestration"), ("通信", "Communication"),
        ("协调", "Coordination"), ("失败模式", "Failure Modes")]


def divider(n, zh, en_title, active, tabs=TABS, sub=None):
    """大节分隔页：大标题 + 底部五段进度条（当前节红色；active=None 表示全黑）。"""
    bar = ""
    for i, (a, b) in enumerate(tabs):
        x = 60 + i * 236
        c = "var(--accent)" if i == active else "#111"
        bar += box(x, 560, 220, 0, f"border-top:5px solid {c}")
        bar += at(x, 574, 220, a + "<br>" + en(b, 14), "font-size:18px;text-align:center;line-height:1.35")
    body = bigtitle(zh, en_title, 210)
    if sub:
        body += at(60, 400, 1160, sub, "font-size:20px;text-align:center;color:#888")
    page(n, "", "", body + bar)


def section(n, zh, en_title):
    """小节标题页：左对齐大标题。"""
    page(n, "", "", at(60, 280, 1160, zh + "<br>" + en(en_title, 26), "font-size:60px;line-height:1.25"))


# ============================== 开场 ==============================
page(1, "", "",
     fig(1, (1123, 61, 1212, 192), 1123, 61, 89)
     + at(60, 200, 1160, "CS329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:36px;text-align:center")
     + at(60, 275, 1160, "优化<br>" + en("Optimization", 28),
          "font-size:60px;font-weight:700;color:#8c1515;text-align:center;line-height:1.3")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:28px;text-align:center")
     + at(60, 525, 1160, "第 9 讲 · 2026-10-21", "font-size:20px;color:#666;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 200, 1160, ["下周一有嘉宾讲座！", "作业 2 下周一发布。", "作业 1 下周五截止，期中报告（Midway report）在再下一周。"], 28))

POLL = [("A", "［数学题］Let's think step by step.", "（让我们一步一步地想。）", "71.8%", False),
        ("B", "［数学题］Take a deep breath and work on this problem step-by-step.", "（深呼吸，一步一步地解这道题。）", "80.2%", True),
        ("C", "［数学题］Let's combine our numerical command and clear thinking to quickly and accurately decipher the answer.",
         "（让我们结合数字功底和清晰思路，快速准确地破解答案。）", "74.5%", False)]
h3 = ""
for i, (k, e, z, v, best) in enumerate(POLL):
    y = 140 + i * 165
    h3 += at(90, y + 10, 90, k, "font-size:90px;line-height:1")
    h3 += nbox(220, y, 820, 130, f"<div style='font-size:21px'>{e}</div><div style='font-size:19px;color:#555;margin-top:6px'>{z}</div>", style="border-color:#111")
    h3 += at(1070, y + 45, 150, v, f"font-size:30px;{'font-weight:700' if best else ''}")
page(3, "投票：哪个提示词对 PaLM 2-L-IT 最好？", "Quick Poll", h3)

page(4, "", "",
     at(60, 130, 1160, "<b class='red'>优化</b>让我们通过<b class='red'>数据和评测</b><br>来表达意图，并改进系统。<br>"
        + en("Optimization enables us to specify intent through data and evals and improve our system.", 20),
        "font-size:46px;text-align:center;line-height:1.35")
     + at(60, 380, 1160, "今天我们来拆解<b class='red'>常见的优化算法</b>，<br>以及<b class='red'>什么时候用它们</b>。<br>"
        + en("Today we will break down common optimization algorithms and when to use them.", 20),
        "font-size:46px;text-align:center;line-height:1.35"))

page(5, "学习目标", "Learning Objectives",
     bul(60, 170, 1160, ["<b class='red'>识别</b>什么时候该对 AI 系统做优化。",
                         "<b class='red'>描述</b>各种常见的上下文 / 权重优化算法。",
                         "<b class='red'>区分</b>每种优化策略适用的时机。"], 29))

AGENDA = [("优化的条件", "Conditions for Optimization", 5),
          ("上下文优化", "Context Optimization", 25),
          ("权重优化", "Weight Optimization", 25),
          ("用智能体做优化", "Optimization with Agents", 10),
          ("该用哪种策略", "Which Strategy to Use", 10)]
page(6, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, 0, top=160, gap=22))

# ============================== 一、优化的条件 ==============================
divider(7, "优化的条件", "Conditions for Optimization", 0)


def pillar(x, color, bd, head, head_en, items):
    h = box(x, 125, 340, 400, f"background:{color};border:4px solid {bd};border-radius:30px")
    h += at(x, 140, 340, head + "<br>" + en(head_en, 16), f"font-size:30px;font-weight:700;text-align:center;color:{bd};line-height:1.2")
    h += bul(x + 25, 235, 300, items, 22)
    return h


page(8, "AI 系统的三根支柱", "Three Pillars of AI Systems",
     pillar(70, "#5bbcf7", "#1f5f9a", "数据", "Data", ["训练数据", "Rollout（运行轨迹）", "演示", "人类反馈", "……"])
     + pillar(470, "#5fd43a", "#2a7a17", "系统或模型", "System or Model", ["语言模型", "复合 AI 系统 / 工作流", "智能体系统", "……"])
     + pillar(870, "#f8998c", "#b81c0e", "评测 + 指标", "Evaluation + Metric", ["通过率", "精确匹配", "LLM 评审", "成本 / 延迟", "……"])
     + at(60, 560, 1160, "要优化一个 AI 系统，<b>三样都得有</b>！", "font-size:28px;text-align:center"))

page(9, "（上下文）优化还有必要吗？", "Is (Context) Optimization Necessary?",
     bul(56, 190, 780, ["我们真的还需要摆弄提示词吗？", "模型规模变大不就自然会变好吗？"], 25)
     + bul(56, 360, 820, [("优化适合做<b>最后一公里</b>适配。",
                            ["一旦知道你的具体场景，就能针对它做适配。", "模型给出很好的通用方案，我们针对具体需求做优化。"])], 25)
     + fig(9, (880, 155, 1253, 528), 890, 150, 360)
     + at(890, 515, 360, "插图：「最后一公里配送问题」——前 99% 的路程 vs 最后 1 英里", cls="cap", style="font-size:14px")
     + credit("https://msukhareva.substack.com/p/the-last-mile-problem"))

page(10, "什么时候优化", "When to Optimize",
     bul(56, 140, 760, ["你有适合自己领域的<b>数据和评测</b>。",
                        ("示例和反馈能传达很难在提示词 / 系统里完整写出来的要求。",
                         ["有时好的评测比文字更能传达意图，你可以让系统去拟合你的评测。"]),
                        "系统有很多复杂组件，很难手工调。"], 25)
     + fig(10, (839, 189, 1180, 531), 870, 180, 340))

page(11, "优化的好处", "Benefits of Optimization",
     bul(56, 135, 790, ["<b>更可靠</b>：减少反复出现的错误，提高跨任务的一致性。",
                        "<b>领域适配</b>：提升在专门任务、工作流和要求上的表现。",
                        "<b>更低的成本和延迟</b>：用更小的模型、更短的提示词或更少的工具调用保持质量。",
                        "<b>从经验中学习</b>：把成功的轨迹和失败的反馈变成长久的改进。",
                        "<b>适应变化</b>：模型、工具和任务要求变化时随之调整行为。"], 23)
     + fig(11, (790, 188, 1280, 561), 870, 190, 390))

# ============================== 二、上下文优化 ==============================
divider(12, "上下文优化", "Context Optimization", 1)
section(13, "Few-shot 优化", "Fewshot Optimization")

page(14, "Few-shot 提示", "Fewshot Prompting",
     fr(14, (163, 128, 1117, 660), "<p>除了任务描述，模型还能看到几个<b>任务示例</b>，<b>不做任何梯度更新</b>。</p>"
        + "<p>第 1 行：<b>任务描述</b>（Translate English to French，把英语译成法语）</p>"
        + "<p>第 2–4 行：<b>示例</b>（sea otter → loutre de mer 等）</p>"
        + "<p>第 5 行：<b>提示</b>（cheese => 等模型补全）</p>", y=120, wmax=820, size=19)
     + credit("https://arxiv.org/pdf/2005.14165"))

page(15, "排列得妙的提示词 [Lu et al., 2022]", "Fantastically Ordered Prompts",
     fig(15, (43, 146, 1237, 422), 60, 115, 900)
     + at(985, 120, 270, "<p>训练示例（Train 1–4）排成不同顺序 → 预训练语言模型 PLM → 在探测集（Probing Set，句子 + 标签）上逐条生成情感（Generation 1…N）。</p>", "font-size:16px")
     + at(60, 340, 1160, "在训练集上试很多种提示词顺序，测量它们怎样改变<b>探测集</b>上的标签。<br>"
          "有意思的是：我们<b>忽略</b>探测集上的真实标签。", "font-size:24px;line-height:1.5")
     + fig(15, (80, 550, 592, 655), 120, 480, 450) + fig(15, (636, 523, 1232, 643), 640, 465, 520)
     + at(120, 585, 450, "全局熵 GlobalE", cls="cap", style="text-align:center") + at(640, 585, 520, "局部熵 LocalE", cls="cap", style="text-align:center")
     + credit("https://arxiv.org/pdf/2005.14165"))


def ent_col(x, head, labels):
    revs = ["the ending is universally panned", "features multiple endings", "quite hard to sit through", "nice movie"]
    zhs = ["（结局遭到普遍差评）", "（有多个结局）", "（很难坚持看完）", "（不错的电影）"]
    h = at(x, 125, 560, head, "font-size:26px;font-weight:700;text-align:center")
    for i, (r, z, lb) in enumerate(zip(revs, zhs, labels)):
        y = 180 + i * 80
        h += nbox(x, y, 470, 66, f"<div style='font-size:20px'>{r}</div><div style='font-size:15px;color:#444'>{z}</div>",
                  style="background:#c5dbad;border-color:#8aa86e;align-items:flex-start;padding-left:12px")
        h += at(x + 485, y + 14, 80, f"→ {lb}", "font-size:26px")
    return h


page(16, "排列得妙的提示词：全局熵", "Fantastically Ordered Prompts [Lu et al., 2022]",
     ent_col(40, "高全局熵 " + en("High Global Entropy", 16), [0, 1, 0, 1])
     + ent_col(660, "低全局熵 " + en("Low Global Entropy", 16), [0, 0, 0, 0])
     + fig(16, (80, 550, 592, 655), 60, 520, 420)
     + at(520, 535, 720, "全局熵看整个探测集上预测标签的分布：有 0 有 1 → 高；全是 0（模型塌缩成一种答案）→ 低。", "font-size:19px"))

page(17, "排列得妙的提示词：局部熵", "Fantastically Ordered Prompts [Lu et al., 2022]",
     whole(17, 60, 110, 1160, [L(17, ["High Local Entropy"], "高局部熵&ensp;<span class='en' style='font-size:14px'>High Local Entropy</span>", 22),
                               L(17, ["Low Local Entropy"], "低局部熵&ensp;<span class='en' style='font-size:14px'>Low Local Entropy</span>", 22),
                               L(17, ["the ending"], "the ending is universally panned（结局遭到普遍差评）", 17, bg="#c5dbad", idx=0, pad=1),
                               L(17, ["the ending"], "the ending is universally panned（结局遭到普遍差评）", 17, bg="#c5dbad", idx=1, pad=1),
                               L(17, ["logprobs"], "对数概率", 20, idx=0), L(17, ["logprobs"], "对数概率", 20, idx=1),
                               L(17, ["Average over"], "在探测集上取平均", 22)],
           bx=(40, 115, 1280, 660))
     + at(60, 628, 1160, "单个样本：模型对 0 / 1 的对数概率接近 → 高局部熵；很确定其中一个 → 低局部熵。", "font-size:19px"))

page(18, "排列得妙的提示词：结果", "Fantastically Ordered Prompts [Lu et al., 2022]",
     fig(18, (36, 145, 1244, 515), 70, 115, 1140)
     + at(70, 470, 1140, "表：11 个分类数据集（SST-2、SST-5、DBPedia、MR、CR、MPQA、Subj、TREC、AGNews、RTE、CB）。"
          "行：多数类基线、全量微调；GPT-3 2.7B 和 175B 下的 LocalE（局部熵挑顺序）、GlobalE（全局熵挑顺序）、Oracle（在开发集上直接挑最好的顺序）。下标是标准差。", cls="cap")
     + at(70, 565, 1140, "用探测集测熵，可以<b>接近 Oracle 顺序</b>的准确率（Oracle = 把每种顺序都在开发集上试一遍、挑最好的）。", "font-size:24px")
     + credit("https://arxiv.org/pdf/2005.14165"))

page(19, "自举推理", "Bootstrap Reasoning",
     at(56, 115, 1170, "我们知道思维链推理很重要……但 few-shot 用的带标签示例<b>通常没有推理过程</b>。", "font-size:24px")
     + fr(19, (172, 227, 1049, 656), "<p><b>左：标准提示</b>。示例只给答案（The answer is 11），模型对新题直接答「27」✗。</p>"
          + "<p><b>右：思维链提示</b>。示例里写出推理（Roger 先有 5 个球，2 罐每罐 3 个是 6 个，5 + 6 = 11），模型对新题也先推理（23 − 20 = 3，3 + 6 = 9）✓。</p>",
          y=170, wmax=780, x=50, size=19)
     + credit("https://arxiv.org/pdf/2201.11903"))

page(20, "自举推理：STaR [Zelikman et al., 2022]", "Bootstrap Reasoning: STaR",
     at(56, 112, 1170, "可以靠<b>拒绝采样</b>挖出推理轨迹。", "font-size:24px")
     + fr(20, (48, 191, 1201, 647), "<p>问题 → 语言模型生成<b>推理 + 答案</b>：</p>"
          + "<p>✓ <b>答对</b>：把「问题、推理、答案」留下，用来<b>微调</b>（Finetune，虚线）。</p>"
          + "<p>✗ <b>答错</b>：给一个<b>提示</b>（Hint，标出正确答案），让模型据此补出推理（Rationalize），也留作训练数据。</p>"
          + "<p>右侧例子：「什么能用来装一只小狗？」答案选项 (a) 游泳池 (b) 篮子 (c) 狗展 (d) 后院 (e) 自己家；推理：答案必须能用来装小狗，篮子就是装东西的，所以选 (b)。</p>",
          y=160, wmax=820, size=17)
     + credit("https://arxiv.org/pdf/2203.14465"))

page(21, "自举推理：DSPy [Khattab et al., 2023]", "Bootstrap Reasoning: DSPy",
     whole(21, 30, 110, 1220,
           [L(21, ["We don"], "我们甚至不需要微调：只要拒绝采样出成功的推理。", 24),
            L(21, ["Input"], "输入", 20, idx=0), L(21, ["Input"], "输入", 20, idx=1),
            L(21, ["Model"], "模型", 20, idx=0), L(21, ["Model"], "模型", 20, idx=1),
            L(21, ["Reasoning"], "推理", 20, idx=0), L(21, ["Reasoning"], "推理", 20, idx=1),
            L(21, ["Output"], "输出", 20, idx=0), L(21, ["Output"], "输出", 20, idx=1),
            L(21, ["Metric"], "指标", 20, idx=0), L(21, ["Metric"], "指标", 20, idx=1),
            L(21, ["Keep"], "保留", 22, color="#1a8a1a"), L(21, ["Discard"], "丢弃", 22, color="#c00000"),
            L(21, ["Then try", "combinations", "the devset", "find best", "performing", "fewshot", "examples."],
              "然后在开发集上<br>试各种组合，<br>找出表现最好的<br>few-shot 示例。", 24)],
           bx=(40, 135, 1260, 660)))

page(22, "自举推理：DSPy [Khattab et al., 2023]", "Bootstrap Reasoning: DSPy",
     fig(22, (67, 125, 527, 662), 40, 115, 400)
     + fig(22, (552, 125, 1263, 458), 470, 115, 780)
     + at(470, 525, 780, "<b>先自举推理 / 输出，再在训练集上随机搜索</b>，可能比给人写的推理或标准答案还好。", "font-size:22px")
     + at(470, 595, 780, "左图 Bootstrap Random Search：① 对每个模块自举示例（N·K 次）；② 随机搜索组合（每种组合 m 个示例，分数 32% / 16% / 54%……）。"
          "右表：GSM8K 数学应用题的上下文学习结果（Program = 程序、Compilation = 编译方式、Training = 训练数据）。", cls="cap", style="font-size:14px")
     + src_line("图片来源：https://aclanthology.org/2024.emnlp-main.525.pdf · 表格来源：https://arxiv.org/pdf/2310.03714"))

section(23, "反思式优化", "Reflective Optimization")

page(24, "大模型当优化器 [Yang et al., 2024]", "LLMs as Optimizers",
     fig(24, (46, 156, 539, 421), 40, 120, 470)
     + at(40, 400, 470, "让 LLM 看到<b>以往的指令和它们的表现</b>，再让它写一条新指令。", "font-size:24px")
     + at(40, 510, 470, "左图：LLM 当优化器 → 生成解 → 目标函数评估器打分 → 「解-分数」对放回元提示词（meta-prompt，含任务描述）；结束时返回最好的解。", cls="cap", style="font-size:15px")
     + fig(24, (574, 130, 1225, 669), 545, 112, 380)
     + at(940, 118, 315, P("右：元提示词")
          + "<p><span style='color:#c55a11'>橙</span>：「我有一些文本和对应分数，按分数升序排列，分数越高质量越好。」</p>"
          + "<p><span style='color:#2e57c9'>蓝</span>：以往的指令和分数（Let's figure it out! 61；Let's solve the problem. 63……）</p>"
          + "<p><span style='color:#8a2a8a'>紫</span>：任务示例（把 &lt;INS&gt; 换成你的文本）</p>"
          + "<p><span style='color:#c55a11'>橙</span>：「写一条和旧文本不同、分数尽可能高的新文本，写在方括号里。」</p>", "font-size:15px")
     + credit("https://arxiv.org/pdf/2309.03409"))

page(25, "大模型当优化器 [Yang et al., 2024]", "LLMs as Optimizers",
     fig(25, (92, 156, 1188, 564), 100, 112, 1080)
     + at(60, 530, 1160, "表 1：用不同优化器 LLM 做提示词优化，GSM8K 零样本测试准确率最高的指令；打分模型都是预训练的 PaLM 2-L。"
          "Baselines = 基线，Ours = 本文搜出的指令（Source 列是用哪个模型优化的）。", cls="cap")
     + at(60, 590, 1160, "搜出了像「Take a deep breath……（深呼吸……）」这样有意思的策略。", "font-size:24px;text-align:center")
     + credit("https://arxiv.org/pdf/2309.03409"))

page(26, "MIPROv2 [Opsahl-Ong et al., 2024]", "MIPROv2",
     fig(26, (5, 155, 1275, 410), 30, 112, 1220)
     + at(30, 355, 1220, "① 自举示例　　　　　　　　　　　② 提出指令候选（程序摘要、数据摘要、示例、技巧 → N 条指令）　　③ 搜索组合（贝叶斯搜索）", cls="cap", style="font-size:15px")
     + at(110, 400, 1100, "1. 自举示例（程序是 CoT 时，自举推理 / 输出）<br>2. 基于反思提出指令<br>3. 搜索指令和示例的组合", "font-size:25px;line-height:1.9")
     + at(60, 595, 1160, "我们来走一遍例子！", "font-size:24px;font-weight:700;text-align:center")
     + credit("https://aclanthology.org/2024.emnlp-main.525.pdf"))

# ---------------- MIPROv2 逐帧演示（p27–63）：原图 + 中文标注 + 右侧说明 ----------------
BS = ("› 自举 few-shot 示例", "Bootstrap Fewshot Generation")
GI = ("› MIPROv2 的有依据指令提议", "Grounded Instruction Proposal with MIPROv2")
OC = ("› MIPROv2：优化指令与示例的组合", "Optimizing the Combination")
ORANGE = "#ff9300"


def prog_labels(n):
    """LM 程序示意图上的通用标注。"""
    cs = [L(n, ["LM Program"], "LM 程序", 20)]
    names = [t for t, s, r in _lines(n)]
    if any(t.startswith("Training") for t in names):
        cs.append(L(n, ["Training", "Input"], "训练<br>输入", 20))
    if "Metric" in names:
        cs.append(L(n, ["Metric"], "指标", 20))
    return cs


PROG_NOTE = ("<p><b>LM 程序</b>：<code>classify_iris(花瓣长, 花瓣宽, 萼片长, 萼片宽)</code>，里面只有一次 LLM 调用，输出鸢尾花品种 species。</p>")

page(27, *BS, at(80, 280, 1120, "我们把训练样本跑好几遍，收集程序的<b>成功轨迹</b>，<br>用作 few-shot 示例。<br>"
                                + en("We run training examples several times to collect successful traces of your program to use as few shot demonstrations.", 18),
                                "font-size:34px;text-align:center;line-height:1.5"))
frame(28, *BS, PROG_NOTE + "<p>这是一个很简单的程序；也可以是多次调用串起来的程序。</p>", prog_labels(28), top=150, bot=600)
frame(29, *BS, PROG_NOTE + "<p>左边出现<b>训练输入</b>：若干带标签的样本（四个尺寸 + 正确品种）。</p>", prog_labels(29), top=150, bot=600)
frame(30, *BS, PROG_NOTE + "<p>右边出现<b>指标</b>：这里就是精确匹配——品种猜对没有。</p>", prog_labels(30), top=120, bot=600)
frame(31, *BS, "<p>蓝色箭头：训练输入送进程序，程序的输出交给指标打分。</p>", prog_labels(31), top=120, bot=600)
frame(32, *BS, "<p>跑一遍：程序给出<b>品种预测、推理和输出</b>（橙色框）。</p><p>这次答错了（红色倒拇指）。</p>"
      + "<p><b>输出在指标上得分低，就丢弃这条轨迹。</b></p>",
      prog_labels(32) + [L(32, ["Species Prediction"], "品种预测、推理和输出", 20, bg=ORANGE, pad=0),
                         L(32, ["If the output"], "输出在指标上得分低，就丢弃这条轨迹", 22)], top=120, bot=720)
frame(33, *BS, "<p>再跑一遍：这次答对了（绿色拇指）。</p><p><b>输出在指标上得分高，就保留这条轨迹。</b></p>",
      prog_labels(33) + [L(33, ["Species Prediction"], "品种预测、推理和输出", 20, bg=ORANGE, pad=0),
                         L(33, ["If the output"], "输出在指标上得分高，就保留这条轨迹", 22)], top=120, bot=720)
page(34, *BS,
     fig(34, (55, 100, 1225, 680), 40, 115, 700)
     + at(770, 120, 470, P("保留下来的一条示例（橙色框）")
          + "<p>petal_length（花瓣长）1.4、petal_width（花瓣宽）0.2、sepal_length（萼片长）4.6、sepal_width（萼片宽）3.2</p>"
          + "<p>rationale（推理）：「我们一步一步地想，来预测鸢尾花品种。花瓣长 1.4 cm，比其他品种相对短；花瓣宽 0.2 cm，也相对窄；"
            "萼片长 4.6 cm，相对长；萼片宽 3.2 cm，相对宽。根据这些特征，可以判断这株鸢尾花很可能是 setosa。」</p>"
          + "<p>answer（答案）：setosa</p><p>这样的示例会放进提示词。</p>", "font-size:17px"))

page(35, *GI, at(80, 300, 1120, "我们收集关于你的任务的若干信息，<br>交给提出提示词的 LM 作参考。<br>"
                                + en("We collect several details about your task to inform the prompt proposal LM.", 18),
                                "font-size:34px;text-align:center;line-height:1.5"))
page(36, *GI, at(60, 140, 1160, "1. 程序感知 " + en("Program-Aware Grounding", 20), "font-size:34px;text-align:center"))
frame(37, *GI, "<p><b>1. 程序感知</b>：把你的 DSPy 程序代码交给模型去读。</p>",
      [L(37, ["1. Program"], "1. 程序感知&ensp;<span class='en' style='font-size:14px'>Program-Aware Grounding</span>", 26)], top=85, bot=640)
frame(38, *GI, "<p>模型写出的程序说明：</p><p>「这个程序要解决的任务，是根据花瓣和萼片的尺寸，把鸢尾花分成三个品种（setosa、versicolour 或 virginica）之一。"
      "程序用语言模型对给定的尺寸进行推理，来预测品种。」</p>",
      [L(38, ["1. Program"], "1. 程序感知&ensp;<span class='en' style='font-size:14px'>Program-Aware Grounding</span>", 26)], top=85, bot=720)


def iris_table(rows, y=200):
    head = ["萼片长", "萼片宽 (cm)", "花瓣长 (cm)", "花瓣宽 (cm)", "品种"]
    return table([[f"{h}" for h in head]] + rows + [["…", "", "", "", ""]], 160, y, 960, size=20, bold_first=False,
                 style="text-align:center")


page(39, *GI,
     at(60, 125, 1160, "2. 数据感知 " + en("Data-Aware Grounding", 20), "font-size:30px;text-align:center")
     + iris_table([["5.1", "3.5", "1.4", "0.2", "Iris-setosa"], ["6.3", "2.3", "4.4", "1.3", "Iris-versicolor"],
                   ["5.4", "3.7", "1.5", "0.2", "Iris-setosa"], ["6.9", "3.1", "5.1", "2.3", "Iris-virginica"]])
     + at(160, 520, 960, "注：原页表头把花瓣 Petal 误写成 Pedal。", cls="cap"))

page(40, *GI,
     at(60, 125, 1160, "2. 数据感知 " + en("Data-Aware Grounding", 20), "font-size:30px;text-align:center")
     + iris_table([["5.1", "3.5", "1.4", "0.2", "Iris-setosa"], ["6.3", "2.3", "4.4", "1.3", "Iris-versicolor"]], y=180)
     + at(120, 400, 1040, "「数据集看起来有三类：setosa、versicolor 和 virginica。每一类在 petal_length 和 petal_width 两个变量上的分布各不相同。"
          "不过 sepal_length 和 sepal_width 的趋势没那么分明。另外，species 变量和答案变量重复，提供不了多少额外信息。——"
          "这样对吗？我能改进吗？如果可以请告诉我。」", "font-size:20px;line-height:1.6;font-family:Menlo,monospace,sans-serif"))

TR = "3. 成功的自举轨迹&ensp;<span class='en' style='font-size:14px'>Successful Bootstrapped Program Traces</span>"
frame(41, *GI, "<p><b>3. 成功的自举轨迹</b>：</p><p><code>classify_iris(5.1, 3.5, 1.4, 0.2)</code> 输出 versicolor：错（红色倒拇指），丢弃。</p>"
      "<p><code>classify_iris(5.1, 1.8, 5.9, 3.0)</code> 输出 virginica：对（绿色拇指），保留。</p><p>注：原页把 virginica 拼成 verginica。</p>",
      [L(41, ["3. Successful"], TR, 24)], top=85, bot=720)
frame(42, *GI, "<p>只留下成功的那条：<code>classify_iris(5.1, 1.8, 5.9, 3.0)</code> → virginica。</p>",
      [L(42, ["3. Successful"], TR, 24)], top=85, bot=720)
page(43, *GI,
     at(60, 112, 1160, "3. 成功的自举轨迹 " + en("Successful Bootstrapped Program Traces", 18), "font-size:28px;text-align:center")
     + fig(43, (35, 235, 1262, 715), 50, 160, 900)
     + at(50, 525, 1180, "<p>这条成功轨迹的完整内容：花瓣长 5.1、花瓣宽 1.8、萼片长 5.9、萼片宽 3.0</p>"
          + "<p>推理：「一步一步地想。花瓣长 5.1，比通常约 4.8 的 setosa 相对长；花瓣宽 1.8 也比通常约 1.5 的 setosa 稍宽；"
            "萼片长和宽都比 setosa 相对长。因此可以判断很可能是 versicolor 或 virginica。不过萼片长 5.9、萼片宽 3.0 更像 virginica 的特征。因此……」</p>"
          + "<p>答案：virginia（原页如此，应为 virginica）</p>", "font-size:16px"))

TIPS = [("“Don't be afraid to be creative”", "「别怕有创意」", 80, 200),
        ("“The instruction should include a high stakes scenario in which the LM must solve the task!”", "「指令应包含一个高风险场景，LM 必须完成任务！」", 330, 290),
        ("“Provide the LM with a persona that is relevant to the task (ie. \"You are a …\")”", "「给 LM 一个和任务相关的人设（如『你是一个……』）」", 60, 420),
        ("“Keep the instruction clear and concise.”", "「指令要清楚简洁。」", 330, 545)]
page(44, *GI,
     at(60, 112, 1160, "4. 提示词技巧 " + en("Prompting Tips", 18) + "<br><span style='font-size:22px'>每次只给其中一条。</span>", "font-size:28px;text-align:center")
     + "".join(at(x, y, 880, z + "<br>" + en(e, 15), "font-size:26px;line-height:1.35") for e, z, x, y in TIPS))


def gather(n):
    h = at(60, 195, 380, "&lt;/&gt; 程序摘要 " + en("Program Summary", 14), "font-size:26px;color:#111")
    h += at(60, 300, 380, "📄 数据摘要 " + en("Data Summary", 14), "font-size:26px")
    h += at(30, 420, 380, "👍 成功轨迹 " + en("Successful Traces", 14), "font-size:26px")
    h += at(250, 560, 300, "💡 技巧 " + en("Tips", 14), "font-size:26px")
    h += fig(45, (651, 319, 790, 456), 575, 330, 139)
    h += at(470, 245, 100, "↘", "font-size:46px") + at(470, 335, 100, "→", "font-size:46px") + at(470, 430, 100, "↗", "font-size:46px") + at(510, 520, 100, "↗", "font-size:46px")
    h += at(740, 365, 80, "→", "font-size:46px")
    return h


page(45, *GI, gather(45) + at(830, 375, 300, "指令 " + en("Instructions", 16), "font-size:30px"))
page(46, *GI, at(830, 375, 300, "指令 " + en("Instructions", 16), "font-size:30px")
     + at(60, 200, 700, "（这一帧是过渡动画：左边的输入和 LLM 消失，只剩右边的「指令」，下一页展开。）", "font-size:20px;color:#888"))

INSTR = [("Using the provided petal length, petal width, sepal length, and sepal width measurements in cm, predict the iris species accurately to save a critically endangered species from extinction.",
          "用给定的花瓣长、花瓣宽、萼片长和萼片宽（厘米）准确预测鸢尾花品种，以拯救一个极度濒危的物种免于灭绝。"),
         ("Given the petal length, petal width, sepal length, and sepal width in centimeters, predict the species of the iris flower (setosa, versicolour, or virginica). Provide a step-by-step reasoning for your prediction based on the given measurements.",
          "给定花瓣长、花瓣宽、萼片长和萼片宽（厘米），预测鸢尾花的品种（setosa、versicolour 或 virginica），并根据给定测量值给出逐步推理。"),
         ("Given the critical situation in which a rare species of iris is on the brink of extinction, predict the iris species based on the dimensions of the petals and sepals in order to save it from extinction.",
          "鉴于一种稀有鸢尾花濒临灭绝的危急情况，根据花瓣和萼片的尺寸预测鸢尾花品种，以拯救它免于灭绝。")]
h47 = at(60, 108, 1160, "产出的指令 " + en("Instructions", 16), "font-size:26px;text-align:center")
for i, (e, z) in enumerate(INSTR):
    h47 += f'<div class="l9-pill" style="left:40px;top:{155 + i * 160}px;width:1200px;background:#0a6fb5;color:#fff;border:3px solid #333">{z}<br><span style="font-size:14px;color:#cfe3f5">{e}</span></div>'
page(47, *GI, h47 + at(60, 632, 1160, "……", "font-size:20px;text-align:center"))

page(48, *OC, at(80, 230, 1120, "有了前两步得到的指令集和示例集，我们<b>反复采样组合</b>，<br>用<b>贝叶斯代理模型</b>更新「某条指令或某组示例好不好」的信念。<br>"
                                + en("Given our set of instructions and demonstrations from the first two steps we iteratively sample combinations to update our belief that a given instruction or demonstration is good using a bayesian surrogate model.", 17),
                                "font-size:30px;text-align:center;line-height:1.55"))

BEL = [L(49, ["Beliefs"], "信念", 22)]
NOTE_B = "<p><b>Instruction 1…N</b>：第 2 步得到的指令候选；<b>Demo Set 1…N</b>：第 1 步得到的示例集。</p><p>中间的红绿滑条是对每一项「有多好」的<b>信念</b>。</p>"


def bframe(n, note, cap_keys, cap_zh, top=105):
    frame(n, *OC, NOTE_B + note, [L(n, ["Beliefs"], "信念", 22), L(n, cap_keys, cap_zh, 22)], top=top, bot=720, wmax=880)


bframe(49, "<p>信念<b>初始化为均匀分布</b>。</p><p>按信念给程序<b>采样参数</b>（用 tree-structured Parzen estimator；Optuna 库有实现）。</p>",
       ["Sample parameters"], "按信念给程序采样参数")
bframe(50, "<p>这一轮采样到 <b>Instruction 1</b> 和 <b>Demo Set 2</b>（红框）。</p>", ["Sample parameters"], "按信念给程序采样参数")
frame(51, *OC, "<p>取出采样到的指令 Instruction 1 和示例集 Demo Set 2。</p>", [], top=105, bot=720, wmax=880)
frame(52, *OC, "<p>把参数<b>填进程序</b>：只是换掉给 LM 的提示词（指令 + 示例）。</p>",
      [L(52, ["Slot parameters"], "把参数填进程序", 22)], top=105, bot=720, wmax=880)
frame(53, *OC, "<p>程序里的 LM 调用（橙框）现在用的是新的指令和示例。</p>",
      [L(53, ["Slot parameters"], "把参数填进程序", 22)], top=105, bot=720, wmax=880)
frame(54, *OC, "<p>从训练数据里<b>采一个小批量</b>。</p><p>*每隔几轮还做一次<b>全量评测</b>（什么时候做全量评测等细节见论文，主要是超参数）。</p>",
      [L(54, ["Sample minibatch", "*Every few"], "从训练数据采一个小批量<br>*每隔几轮还做一次全量评测", 26)], top=105, bot=720, wmax=880)
frame(55, *OC, "<p>在更新后的程序上<b>跑这个小批量</b>，用指标打分。</p><p>这次得分不错（绿色拇指）。</p>",
      prog_labels(55) + [L(55, ["Run the minibatch"], "在更新后的程序上跑小批量", 22)], top=105, bot=720, wmax=880)
bframe(56, "<p>根据小批量结果<b>更新信念</b>：结果好，就提高 Instruction 1 和 Demo Set 2 的信念。</p>",
       ["Update beliefs"], "根据小批量结果更新信念")
bframe(57, "<p>更新后：Instruction 1 和 Demo Set 2 的滑条更偏向绿色（更可信）。</p>", ["Update beliefs"], "根据小批量结果更新信念")
REP = "重复 num_batches 次，每隔几轮做一次全量评测"
bframe(58, "<p>重复这个过程 <b>num_batches</b> 次（超参数）。</p>", ["Repeat num_batches", "few iterations"], REP)
bframe(59, "<p>下一轮采样到 Instruction 2 + Demo Set N：结果差（红色倒拇指），<b>降低</b>它们的信念。</p>", ["Repeat num_batches", "few iterations"], REP)
bframe(60, "<p>再一轮：Instruction 1 + Demo Set 3，结果差，降低信念。</p>", ["Repeat num_batches", "few iterations"], REP)
bframe(61, "<p>再一轮：Instruction 3 + Demo Set 2，结果好，提高信念。</p>", ["Repeat num_batches", "few iterations"], REP)
bframe(62, "<p>再一轮：Instruction 1 + Demo Set 1，结果好，提高信念。</p><p>全量评测用来确认小批量的好结果不是噪声；最后交付全量评测里最好的那一对「指令 + 示例集」。</p>",
       ["Repeat num_batches", "few iterations"], REP)

page(63, "› MIPROv2：优化后的模块示例", "Example Optimized Module",
     at(60, 110, 1160, "优化后的模块示例 " + en("Example Optimized Module", 16), "font-size:24px;text-align:center")
     + nbox(200, 150, 880, 60, "优化前：「给定花瓣和萼片的尺寸（厘米），预测鸢尾花品种。」<br><span class='en' style='font-size:14px'>Given the petal and sepal dimensions in cm, predict the iris species.</span>", 18, "background:#f2f2f2;border-color:#999")
     + at(625, 215, 40, "⬇", "font-size:30px;color:#0a6fb5")
     + nbox(120, 260, 1040, 380,
            "<div style='text-align:left;font-size:17px;line-height:1.55'>"
            "<b>指令</b>：鉴于一种稀有鸢尾花濒临灭绝的危急情况，根据花瓣和萼片的尺寸预测鸢尾花品种，以拯救它免于灭绝。<br>"
            "<span class='en' style='font-size:13px'>Given the critical situation in which a rare species of iris is on the brink of extinction, predict the iris species based on the dimensions of the petals and sepals in order to save it from extinction.</span><br>"
            "—<br><b>示例</b>：petal_length 1.5、petal_width 0.1、sepal_length 5.2、sepal_width 4.1；<br>"
            "rationale：「……预测鸢尾花品种。花瓣长 1.5 cm，比其他品种相对短；花瓣宽 0.1 cm，也相对窄；萼片长 5.2 cm，相对长；萼片宽 4.1 cm，也相对宽。"
            "根据这些特征，可以判断这株鸢尾花很可能是 setosa。」<br>answer：setosa<br>—</div>", 18, "background:#f2f2f2;border-color:#999;align-items:flex-start;padding:16px 24px"))

page(64, "反馈梯度（TextGrad）", "Feedback Gradients [Yuksekgonul et al., 2024]",
     fig(64, (11, 189, 1278, 485), 30, 115, 1220)
     + at(50, 410, 1180, "让 LLM <b>反思输出有哪些地方可以改进</b>，再把这个反馈沿着系统里的各个提示词<b>传回去</b>。", "font-size:25px")
     + at(50, 480, 1180, "左图：输入（提示词 Prompt、查询 Query、工具提示 Tool Prompt）→ LLM / 搜索引擎 / 工具调用 → 中间输出 → LLM → 最终输出 → 按评估指令算损失 Loss。"
          "蓝色箭头是「梯度」：∂Loss/∂Response =「这个回答可以这样改进……」，∂Loss/∂Prompt =「这个提示词可以这样改进……」（都是文字，不是真导数）。", cls="cap")
     + at(50, 560, 1180, "右图：初始提示词「你将回答一个推理问题。一步一步地想。回答最后一行格式为『Answer: $VALUE』」准确率 <b>77.8%</b>；"
          "优化后的提示词（要求清楚列出每一项及数量、直接从列表求和、核对相关性、检查潜在错误、再次核对最终计数）准确率 <b>91.9%</b>。", cls="cap")
     + credit("https://arxiv.org/pdf/2406.07496"))

page(65, "遗传帕累托提示词进化（GEPA）", "[Agrawal et al., 2026]",
     fig(65, (149, 112, 1131, 675), 25, 110, 880)
     + at(925, 115, 330, "<p><b>初始化</b>候选池 P；预算 &gt; 0 时循环：</p>"
          + "<p><b>分数矩阵</b>：每个候选在每个任务上成败（✓ / ✗）。</p>"
          + "<p><b>基于帕累托的过滤</b>：每个任务取最佳候选，得到<b>过滤后的池（帕累托前沿）</b>。</p>"
          + "<p><b>提出新候选</b>（选一种策略）：</p>"
          + "<p>· <b>反思式提示词变异</b>：采 1 个候选；从 D_train 取小批量 M 执行 rollout；用 μ_f 拿到文本反馈；反思并提出新提示词。</p>"
          + "<p>· <b>系统感知合并</b>：采 2 个候选；有策略地为每个模块挑提示词——某模块在 P2 里进化过而 P3 没有，就取 P2 的，反之亦然。</p>"
          + "<p>对 P_new 做<b>小批量评测</b>：性能提升了吗？是 → 在所有任务上评测并加入池；否 → 丢弃 P_new。</p>", "font-size:14.5px")
     + credit("https://arxiv.org/pdf/2507.19457"))

page(66, "GEPA 例子：PAPILLON", "[Siyan et al., 2025]",
     fig(66, (60, 158, 578, 641), 40, 120, 480)
     + at(40, 575, 480, "PAPILLON 流水线：用户查询 → ① 提示词生成器 → 新的保护隐私的查询 → ② 基于 API 的 LLM → LLM 回复 → ③ 信息聚合器（也拿到原始查询）→ 最终输出。", cls="cap", style="font-size:14px")
     + at(560, 120, 690, "GEPA 论文用的基线提示词<br>" + en("（不是 PAPILLON 论文里的基线提示词）", 15), "font-size:22px;text-align:center")
     + nbox(560, 215, 690, 170, "<div style='text-align:left'><b>①</b> 给定一个私密的用户查询，为一个强大的外部 LLM 写一个保护隐私的请求。<br>"
            "这个 LLM 可以提供帮助，但不应得知用户的私密信息。</div>", 20, "background:#f2f2f2;border-color:#999;padding:12px 18px")
     + nbox(560, 410, 690, 150, "<div style='text-align:left'><b>③</b> 回答用户查询。<br>作为参考，我们找到了一个可能相关的、发给强大外部 LLM 的请求及其回复。</div>",
            20, "background:#f2f2f2;border-color:#999;padding:12px 18px")
     + credit("https://arxiv.org/pdf/2410.17127"))

page(67, "GEPA 例子", "GEPA Example",
     fig(67, (63, 135, 1217, 664), 25, 112, 840)
     + at(890, 115, 365, "<p>节点：候选编号（分数）。方框是对提示词改动的概括：</p>"
          + "<p><b>0（82.26）基础指令</b>：给定私密用户查询，写一个保护隐私的请求……</p>"
          + "<p><b>2（90.99）扩展隐私策略与任务理解</b>：详细指导如何识别、泛化 PII；强调分析查询意图，并给改写写出理由。</p>"
          + "<p><b>4（94.44）结构化输出与领域最佳实践</b>：把输出拆成推理和请求；明确禁止姓名 / 代码，说明抽象和示例用法；要求详细的隐私理由，并与任务质量平衡。</p>"
          + "<p><b>5（94.67）详细、透明的转换理由</b>：透明的隐私推理、谨慎抽象；细化去除位置 / 姓名 / 一般信息、职业场景和虚构角色的处理，始终附解释。</p>"
          + "<p><b>11（97.6）严格、穷尽的规程</b>：逐步抽象 PII 和专有信息；禁止部分遮盖；完整的最佳实践，始终说明理由；在可审计的隐私下最大化效用，零泄露。</p>", "font-size:14px")
     + credit("https://arxiv.org/pdf/2507.19457"))

page(68, "GEPA 结果", "GEPA Results",
     fig(68, (25, 167, 1255, 462), 40, 120, 1200)
     + at(60, 420, 1160, "GPT-4.1 Mini 在六个基准（HotpotQA、IFBench、Hover、PUPA、AIME-2025、LiveBench-Math）上的分数，Aggregate = 汇总，Improvement = 相对基线的提升。"
          "最后一行：用 Qwen3-8B 优化、在 GPT-4.1-Mini 上评测。", cls="cap")
     + at(60, 520, 1160, "用 GEPA 做<b>反思式提示词进化</b>，在各任务上都胜过基线方法。", "font-size:26px;text-align:center")
     + credit("https://arxiv.org/pdf/2507.19457"))

page(69, "上下文优化小结", "Context Optimization Summary",
     bul(56, 145, 720, [("<b>Few-shot 优化</b>：", ["<b>要点</b>：自举推理 / 输出，再搜索有用的 few-shot 示例，是提示词优化的一个强套路。"])], 24)
     + bul(56, 455, 1160, [("<b>反思式优化</b>：", ["<b>要点</b>：跑任务、反思要改什么，再把它写进提示词，是一个强套路。按帕累托前沿上的改进来进化提示词也有帮助。"])], 24)
     + fig(69, (770, 139, 1227, 482), 800, 120, 420))

# ============================== 三、权重优化 ==============================
divider(70, "权重优化", "Weight Optimization", 2)
section(71, "监督微调", "Supervised Finetuning")

page(72, "回顾：交叉熵损失", "Recall: Cross Entropy Loss",
     whole(72, 40, 110, 1200,
           [(60, 85, 620, 128, "", "background:#fff"),
            (440, 556, 712, 634, "对词表里的<br>每个 token", "background:#fff;color:#e5261b;font-size:24px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"),
            (706, 95, 964, 167, "数据里就是这个<br>token 时为 1", "background:#fff;color:#1f77b4;font-size:24px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"),
            (678, 194, 992, 266, "数据里不是这个<br>token 时为 0", "background:#fff;color:#1f77b4;font-size:24px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"),
            (762, 420, 1086, 500, "该 token 的<br>对数概率", "background:#fff;color:#1a8a1a;font-size:24px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center")],
           bx=(40, 85, 1240, 640)))


page(73, "回顾：指令微调", "Recall: Instruction Finetuning",
     fr(73, (170, 142, 1110, 626), "<p>多种指令（左）进同一个语言模型（中），学习输出期望回答（右）：</p>"
        + "<p>· 指令微调：「请回答下面的问题。氮的沸点是多少？」→「-320.4F」</p>"
        + "<p>· 思维链微调：「一步一步推理回答：食堂有 23 个苹果，午餐用掉 20 个，又买了 6 个，现在有几个？」→ 写出推理，答 9</p>"
        + "<p>多任务指令微调（1.8K 个任务）。</p>"
        + "<p>推理时：泛化到没见过的任务，例如「杰弗里·辛顿能和乔治·华盛顿对话吗？回答前先给出理由。」→「辛顿 1947 年出生，华盛顿 1799 年去世，所以不能。」</p>",
        y=115, wmax=800, size=16)
     + credit("https://arxiv.org/pdf/2210.11416"))


def vflow(x, items, y0=120, w=250, h=80, gap=95, labels=(), color="#c00000"):
    out = ""
    for i, t in enumerate(items):
        y = y0 + i * (h + gap)
        out += nbox(x, y, w, h, t, 26, "border:3px solid #111;border-radius:2px;font-weight:700")
        if i < len(items) - 1:
            out += arrow(x + w // 2, y + h, x + w // 2, y + h + gap, color)
            if i < len(labels):
                out += at(x + w // 2 + 15, y + h + gap // 2 - 15, 200, labels[i], "font-size:22px")
    return out


page(74, "面向智能体的 SFT", "SFT For Agents",
     bul(56, 220, 720, ["在智能体任务上让<b>教师</b>跑（rollout）。", "用教师完成的任务<b>后训练</b>学生模型。",
                        "注重任务和环境的<b>多样性</b>。", "学生学会执行任务。"], 26)
     + vflow(880, ["教师<br>" + en("Teacher", 15), "成功轨迹<br>" + en("Successful trajectories", 14), "学生<br>" + en("Student", 15)],
             y0=130, w=270, h=95, gap=80, labels=["跑 Roll out", "微调 Fine-tune"]))

page(75, "OpenThoughts-Agent 轨迹示例", "（原页无标题）",
     fig(75, (36, 15, 964, 662), 30, 108, 700)
     + at(755, 115, 500, "<p><b>USER</b>：找出当前目录下所有名字以 .example.com 结尾的文件（不区分大小写），但忽略 beta 子目录里的；把命令的 stdout 和 stderr 都写进指定的捕获文件，供生成任务使用。</p>"
          + "<p><b>AGENT</b>：我要把 stdout 和 stderr 都捕获到 /output/command_capture.txt。（执行 find … 2&gt;&amp;1，再 wc -c）</p>"
          + "<p><b>TERMINAL</b>：48 字节</p><p><b>AGENT</b>：我应该核实捕获文件的内容。（cat）</p>"
          + "<p><b>AGENT</b>：stdout 和 stderr 都已捕获，文件存在且内容符合预期。task_complete: true</p>", "font-size:15px")
     + at(755, 470, 500, "让教师模型完成任务，<b>在它的输出上训练</b>。<br>也可以设法验证模型的输出，用<b>拒绝采样</b>来训练。", "font-size:21px;line-height:1.5"))

page(76, "OpenThoughts-Agent [Raoof et al., 2026]", "OpenThoughts-Agent",
     fig(76, (150, 140, 1130, 625), 150, 110, 980)
     + at(60, 595, 1160, "六阶段 SFT 数据流水线：<b>来源任务 → 混合任务 → 过滤任务 → 选教师、生成 rollout → 过滤 rollout → 最终配方</b>（每一阶段都在论文 3.1–3.6 节单独做了消融）。"
          "敬请期待后面「智能体数据」那几讲！", "font-size:17px")
     + credit("https://arxiv.org/pdf/2606.24855"))

page(77, "OpenThoughts-Agent [Raoof et al., 2026]", "OpenThoughts-Agent",
     fig(77, (76, 126, 1204, 623), 120, 108, 1040)
     + at(60, 570, 1160, "图 1：OpenThoughts-Agent-SFT 数据集在大数据量时，在 Terminal-Bench 2.0 和 SWE-Bench Verified 的 100 题子集上达到最好水平；「All Average」是七个基准的平均。"
          "横轴数据集大小，纵轴准确率（%）。", cls="cap", style="font-size:15px")
     + redline(615, "<span style='color:#111'>在强教师的 rollout 上微调有帮助！</span>", 22)
     + credit("https://arxiv.org/pdf/2606.24855"))

page(78, "FireAct [Chen et al., 2023]", "FireAct",
     fig(78, (152, 141, 1128, 568), 150, 108, 980)
     + at(60, 545, 1160, "(a) 微调：多任务问题（HotpotQA、StrategyQA、MMLU）× 多种方法的提示（CoT、ReAct、Reflexion）→ 强 LM（如 GPT-4）生成轨迹 → 只留正确的（错误的去掉）→ 改成 ReAct 格式 → 微调 LM（如 Llama2）。"
          "(b) 推理：微调后的模型拿到测试问题，<b>隐式地选择</b>用哪种方法（简单题用 ReAct 格式的 CoT）。", cls="cap", style="font-size:15px")
     + at(60, 605, 1160, "用 GPT-4 在各种智能体推理设计模式下的 rollout 微调 Llama2；推理时让模型自己选怎么推理。", "font-size:19px;text-align:center")
     + credit("https://arxiv.org/pdf/2310.05915"))

page(79, "FireAct [Chen et al., 2023]", "FireAct",
     fig(79, (69, 202, 1211, 518), 70, 120, 1140)
     + at(60, 445, 1160, "表 1：提示结果（Prompt = 提示方法，EM = 精确匹配）。表 2：提示 vs 微调，及绝对 / 相对提升（ReAct = 提示，FireAct = 微调）。", cls="cap")
     + redline(520, "<span style='color:#111'>在 GPT-4 rollout 上微调的 <b>Llama2-13B</b>（34.4），<br>成了比用提示的 GPT-3.5（31.4）<b>更好的智能体</b>。</span>", 26)
     + credit("https://arxiv.org/pdf/2310.05915"))

section(80, "强化学习", "Reinforcement Learning")

page(81, "面向智能体的强化学习", "RL For Agents",
     bul(56, 210, 680, ["在智能体任务上让<b>学生</b>跑（rollout）。", "学生成功完成任务就给奖励。",
                        "注重变化的环境和任务复杂度。", "<b>可验证性是关键。</b>"], 26)
     + vflow(900, ["智能体<br>" + en("Agent", 15), "轨迹<br>" + en("Trajectories", 15), "奖励<br>" + en("Rewards", 15)],
             y0=115, w=300, h=95, gap=85, labels=["跑 Roll out", "评估 Evaluate"])
     + box(850, 162, 50, 0, "border-top:5px solid #c00000") + box(850, 162, 0, 360, "border-left:5px solid #c00000")
     + box(850, 522, 50, 0, "border-top:5px solid #c00000")
     + at(760, 320, 90, "更新<br>权重", "font-size:20px;text-align:center"))

page(82, "OpenThoughts-Agent 的 RL 环境", "（原页无标题）",
     fig(82, (30, 20, 936, 662), 30, 108, 690)
     + at(745, 115, 505, "<p>同一个任务（TASK），智能体的步骤和前面一样；多了一步 <b>VERIFIER（验证器）</b>：</p>"
          + "<p><code>cmp -s \"$EXPECTED\" \"$OUTPUT\"</code>：把输出和参考输出做精确匹配，终端奖励 = 1。</p>", "font-size:17px")
     + at(745, 330, 505, "<b>外部奖励</b>验证任务是否成功完成。<br><br>组内跑好几次，批内有好几组。", "font-size:23px;line-height:1.5"))

GRPO_SRC = "https://arxiv.org/pdf/2402.03300"
LEG = "右侧图例：黄 = 训练的模型（Trained Models），蓝 = 冻结的模型（Frozen Models）。"
page(83, "PPO 与 GRPO", "（原页无标题）",
     fig(83, (50, 64, 1230, 635), 60, 110, 1000)
     + at(60, 600, 1160, "图 4：PPO 和 GRPO 示意。GRPO 去掉了价值模型，改用组内分数估计基线，大大减少训练资源。q 问题，o 输出，r 奖励，v 价值，A 优势，GAE 广义优势估计。" + LEG, cls="cap", style="font-size:14px")
     + credit(GRPO_SRC))

page(84, "PPO 的流程", "（原页无标题）",
     whole(84, 90, 110, 1100,
           [L(84, ["One reward", "entire output"], "整个输出<br>一个奖励", 20, color="#e5261b"),
            L(84, ["KL per Token"], "逐 token 的 KL", 20, color="#e5261b"),
            L(84, ["Per token reward"], "逐 token 的奖励", 20, color="#e5261b"),
            L(84, ["Generate an Output"], "生成一个输出", 20, color="#e5261b"),
            L(84, ["Value per Token"], "逐 token 的价值", 20, color="#e5261b"),
            L(84, ["Per token value"], "逐 token 的价值", 20, color="#e5261b"),
            L(84, ["Generalized", "Advantage Estimate", "How useful", "token compared", "other possible", "tokens?"],
              "广义优势估计：<br>这个 token 比<br>其他可能的 token<br>有用多少？", 22, color="#e5261b")],
           bx=(40, 0, 1270, 560))
     + at(60, 625, 1160, LEG, cls="cap")
     + credit(GRPO_SRC))


def ppo_list(items):
    return "".join(at(90, 470 + i * 48, 1100, t, "font-size:25px") for i, t in enumerate(items))


PPO3 = ["1. 内存里要放<b>四个模型</b>！", "2. 每步要训练<b>两个模型</b>！", "3. 好几个（昂贵的）<b>逐 token 步骤</b>！"]
for k, n in enumerate((85, 86, 87)):
    page(n, "PPO 的代价", "（原页无标题）", fig(n, (50, 64, 1230, 320), 60, 115, 1100) + ppo_list(PPO3[:k + 1])
         + at(60, 400, 1160, "红框标出：" + ["四个模型（策略、参考、奖励、价值）", "两个要训练的模型（策略、价值）", "逐 token 的计算（KL、r、v、GAE、A）"][k] + "。" + LEG, cls="cap")
         + credit(GRPO_SRC))

page(88, "GRPO 的流程", "（原页无标题）",
     whole(88, 30, 110, 1220,
           [L(88, ["Generate a Group", "Outputs"], "生成一组<br>输出", 21, color="#e5261b"),
            L(88, ["Per Output Rewards"], "每个输出一个奖励", 21, color="#e5261b"),
            L(88, ["Token Level KL"], "token 级的 KL", 21, color="#e5261b"),
            L(88, ["Group", "Advantage"], "组优势", 22, color="#e5261b")],
           bx=(40, 0, 1270, 400))
     + at(60, 540, 1160, LEG, cls="cap")
     + credit(GRPO_SRC))

GR3 = ["1. 内存里只要<b>三个模型</b>！而且「奖励模型」不一定是模型。", "2. 每步只训练<b>一个模型</b>！", "3. <b>只有 KL</b> 是逐 token 的，其余都在序列层面！"]
for k, n in enumerate((89, 90, 91)):
    covers = [L(91, ["Token Level KL"], "token 级的 KL", 21, color="#e5261b")] if n == 91 else []
    page(n, "GRPO 的好处", "（原页无标题）", whole(n, 60, 115, 1100, covers, bx=(50, 0, 1230, 320)) + ppo_list(GR3[:k + 1])
         + at(60, 420, 1160, "红框标出：" + ["三个模型（策略、参考、奖励）", "唯一要训练的策略模型", "token 级的 KL（参考模型）"][k] + "。" + LEG, cls="cap")
         + credit(GRPO_SRC))

page(92, "GRPO：优势计算", "（原页无标题）",
     fig(92, (50, 0, 1230, 320), 60, 110, 1100)
     + at(60, 420, 1160, "优势计算 " + en("Advantage Calculation", 16), "font-size:28px;text-align:center")
     + fig(92, (326, 381, 918, 500), 380, 470, 520)
     + redline(590, "对每个输出的奖励算 <b>z 分数</b>！（减去组内均值，再除以组内标准差）", 26)
     + credit(GRPO_SRC))

page(93, "GRPO 的目标函数", "（原页无标题）",
     whole(93, 110, 108, 1060,
           [L(93, ["Expectation over", "group of sampled"], "对数据集里抽的一个提示词、以及为它采样的一组输出求期望", 22, color="#e5261b"),
            (16, 454, 148, 527, "组内<br>平均", "background:#fff;color:#1f4fa0;font-size:22px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"),
            (204, 511, 339, 618, "对回答里的<br>token 平均", "background:#fff;color:#1a8a1a;font-size:21px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"),
            L(93, ["How important", "token based", "new policy", "to our old"], "按新策略相比旧策略，<br>这个 token 有多重要", 21, color="#a0205a"),
            L(93, ["Advantage"], "优势", 24, color="#e07b00"),
            L(93, ["Don’t deviate", "from reference"], "别偏离参考模型太远", 22, color="#1a7a7a"),
            L(93, ["Don’t over update", "any one token"], "别在任何一个 token<br>上更新过头", 21, color="#666")],
           bx=(0, 0, 1280, 660))
     + credit("https://arxiv.org/pdf/2402.03300"))

page(94, "真实例子：DeepSeek-R1", "Real World Example",
     fr(94, (117, 157, 1163, 642), "<p>左：DeepSeek-V3 Base 直接 <b>RL</b>（推理提示，准确率与格式奖励）→ <b>DeepSeek-R1 Zero</b>；采样后过滤、精修（加 DeepSeek-V3 + 人工），得到推理提示数据。</p>"
        + "<p>中：V3 Base 用<b>冷启动长 CoT</b> 做 SFT → R1 Dev-1 → RL（推理提示，规则奖励 + 语言一致性）→ R1 Dev-2。</p>"
        + "<p>右：从 R1 Dev-2 和 DeepSeek-V3 采样 → V3 Base 做 SFT（推理 + 非推理数据）→ R1 Dev-3 → RL（多样提示，规则奖励 + 偏好奖励）→ <b>DeepSeek-R1</b>。</p>"
        + "<p>图例：模型、提示 + 回答、训练算法、提示、奖励、后处理。</p>", y=115, wmax=780, size=16)
     + credit("https://arxiv.org/pdf/2501.12948"))

page(95, "DeepSeek-R1：GRPO vs PPO", "GRPO vs PPO for DeepSeekR1",
     fr(95, (256, 125, 1024, 662), "<p>图 4：PPO 和 GRPO 在 MATH 任务上的表现。</p><p>横轴训练步数（Steps），纵轴准确率。</p>"
        + "<p>绿：GRPO；浅蓝：PPO（λ=1.0）；深蓝：PPO（λ=0.95）。</p><p><b>GRPO 一直最高</b>，最终约 0.55。</p>", y=115, wmax=720, x=60, size=19)
     + credit("https://arxiv.org/pdf/2501.12948"))

section(96, "在策略蒸馏", "On-Policy Distillation")

OPD = "https://thinkingmachines.ai/blog/on-policy-distillation/"
page(97, "下棋的比喻", "（原页无标题）",
     fig(97, (165, 18, 1115, 582), 240, 108, 620)
     + at(880, 120, 370, "<p>棋盘复盘界面：软件标出「Qe2 is brilliant」（妙着），右边是整盘棋谱。</p>", "font-size:17px")
     + at(60, 490, 1160, "在<b>自己真正下过的棋局</b>上接受指导，<br>比看一盘别人下的棋更有用。", "font-size:30px;text-align:center;line-height:1.5")
     + credit(OPD))

page(98, "SFT vs RL vs 在策略蒸馏", "SFT vs RL vs On Policy Distillation",
     whole(98, 140, 105, 1000,
           [(60, 218, 175, 278, "SFT", "background:#fff;font-size:26px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"), (60, 380, 175, 434, "RL", "background:#fff;font-size:26px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center"),
            (40, 503, 220, 594, "在策略<br>蒸馏", "background:#fff;font-size:26px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center")],
           bx=(40, 120, 1260, 665))
     + at(60, 570, 1160, "提示词：What is 5 + (2 × 3)? · SFT：教师轨迹，下面的百分比是<b>学生</b>对每个 token 的条件概率 · RL：学生轨迹，整条 reward: 0 · "
          "在策略蒸馏：学生轨迹，下面的百分比是<b>教师</b>对每个 token 的条件概率（「2」只有 5%）。", cls="cap", style="font-size:15px")
     + credit(OPD))

page(99, "SFT vs RL vs 在策略蒸馏", "SFT vs RL vs On Policy Distillation",
     table([["方法 " + en("Method", 14), "采样 " + en("Sampling", 14), "奖励信号 " + en("Reward signal", 14)],
            ["<span style='color:#1f5fbf'>■</span> 监督微调 " + en("Supervised finetuning", 14), "离策略 off-policy", "<span style='background:#dff3ee'>稠密 dense</span>"],
            ["<span style='color:#1f9fe0'>■</span> 强化学习 " + en("Reinforcement learning", 14), "<span style='background:#dff3ee'>在策略 on-policy</span>", "稀疏 sparse"],
            ["<span style='color:#1a9a70'>■</span> 在策略蒸馏 " + en("On-policy distillation", 14), "<span style='background:#dff3ee'>在策略 on-policy</span>", "<span style='background:#dff3ee'>稠密 dense</span>"]],
           120, 200, 1040, size=24, widths=[44, 28, 28], bold_first=False)
     + credit(OPD))

page(100, "在策略蒸馏的损失", "On Policy Distillation Loss",
     whole(100, 30, 110, 1220,
           [L(100, ["Student logprobs", "minus teacher", "logprobs for each", "token"], "每个 token 上：<br>学生 log 概率<br>减去教师 log 概率", 23, color="#1f4fa0"),
            L(100, ["Expectation over", "response sampled", "from policy"], "期望取在从（学生）<br>策略采样的回答上", 23, color="#e5261b")],
           bx=(40, 200, 1260, 520))
     + at(60, 520, 1160, "这是<b>反向 KL</b>：KL(π_θ ‖ π_teacher)。", "font-size:24px;text-align:center")
     + credit(OPD))

page(101, "在策略蒸馏例子", "On Policy Distillation Example",
     fr(101, (118, 129, 1162, 651), "<p>题目（大意）：选最符合现实的答案。Beth 在第 1 分钟开始时往煎锅里放 4 块完整冰块，第 2 分钟开始时放 5 块，第 3 分钟开始时又放了一些，第 4 分钟没放。"
        + "如果煎一个酥脆的鸡蛋期间平均每分钟放 5 块，第 3 分钟结束时锅里能找到几块完整的冰块？A. 30 B. 0 C. 20 D. 10 E. 11 F. 5</p>"
        + "<p>学生的回答：算出 4 + 5 + 11 = 20，还写「注意：冰块在煎的过程中没有被拿走……假设冰块没有融化」，最后选 C. 20。</p>"
        + "<p>红色深浅 = 教师对该 token 的惩罚。正确答案是 <b>B. 0</b>（锅在煎蛋，冰会化）。</p>", y=112, wmax=760, size=16)
     + credit(OPD))

page(102, "真实模型例子：Qwen3", "Real Model Example",
     fr(102, (89, 155, 1191, 644), "<p>图 1：Qwen3 系列的后训练流水线。</p>"
        + "<p><b>旗舰模型</b>：基座 → 阶段 1 长 CoT 冷启动 → 阶段 2 推理 RL → 阶段 3 思考模式融合 → 阶段 4 通用 RL → Qwen3-235B-A22B、Qwen3-32B。</p>"
        + "<p><b>轻量模型</b>：基座 → <b>强到弱蒸馏</b>（教师是旗舰模型）→ Qwen3-30B-A3B、14B / 8B / 4B / 1.7B / 0.6B。</p>", y=115, wmax=820, size=17)
     + credit(OPD))

page(103, "在策略蒸馏的结果", "On Policy Distillation Results",
     table([["方法 " + en("Method", 14), "AIME'24", "GPQA-Diamond", "GPU 小时 " + en("GPU Hours", 14)],
            ["<span style='color:#1f5fbf'>■</span> 离策略蒸馏 " + en("Off-policy distillation", 13), "55.0%", "55.6%", "未报告"],
            ["<span style='color:#1f9fe0'>■</span> + 强化学习 " + en("Reinforcement learning", 13), "67.6%", "61.3%", "17,920"],
            ["<span style='color:#1a9a70'>■</span> + 在策略蒸馏 " + en("On-policy distillation", 13), "74.4%", "63.3%", "1,800"]],
           100, 160, 1080, size=23, widths=[40, 18, 22, 20], bold_first=False)
     + at(100, 440, 1080, "图 8：出自 Qwen3 技术报告表 21。", cls="cap")
     + at(60, 510, 1160, "在策略蒸馏比 RL <b>更高效</b>，产出的模型也<b>更好</b>。", "font-size:27px;text-align:center")
     + credit(OPD))

page(104, "权重优化小结", "Weight Optimization Summary",
     table([["方法 " + en("Method", 14), "轨迹来源 " + en("Trajectory source", 14), "学习信号 " + en("Learning signal", 14), "训练目标 " + en("Training objective", 14)],
            ["监督微调", "收集的演示", "参考 token 和动作", "最大化演示行为的似然"],
            ["强化学习", "学生生成的轨迹", "任务奖励", "最大化期望奖励"],
            ["在策略蒸馏", "学生生成的轨迹", "教师在学生生成的前缀上给出的 token 概率", "最小化学生生成轨迹上与教师的差异"]],
           40, 160, 1200, size=22, widths=[18, 22, 30, 30]))

# ============================== 四、用智能体做优化 ==============================
divider(105, "用智能体做优化", "Optimization with Agents", 3)
section(106, "自我改进", "Self Improvement")

DGM = "https://arxiv.org/pdf/2505.22954"
page(107, "Darwin Gödel Machine", "[Zhang et al., 2026]",
     fig(107, (51, 163, 1229, 510), 50, 112, 1180)
     + at(50, 470, 1180, "<b>存档</b>（Archive）里是试过的编码智能体 → <b>选</b>一个父代 → <b>自我修改</b>（读编码智能体自己的仓库 + 自我改进指令 → 生成改进自身功能的代码差异）→ "
          "得到新的编码智能体，<b>在基准上评测</b>（任务仓库如 GitHub 仓库 + 任务说明如 GitHub issue → 解题的代码差异）→ 作为子代<b>加入</b>存档。", cls="cap")
     + at(60, 570, 1160, "选父代来自我修改：概率<b>正比于表现</b>，<b>反比于已有子代数</b>。", "font-size:25px;text-align:center")
     + credit(DGM))

page(108, "Darwin Gödel Machine", "[Zhang et al., 2026]",
     fig(108, (27, 158, 1253, 642), 40, 112, 1200)
     + at(50, 590, 1180, "左：DGM 存档树（节点颜色 = SWE-bench 分数；红圈 10 个任务都没过，黄圈 60 个任务，绿圈 200 个任务；☆ 最终最佳智能体）。"
          "右：DGM 进展（存档平均、最佳智能体、通向最终最佳的谱系）；途中发现的改进：更细粒度的文件编辑（字符串替换）、非空补丁校验和重试、到上下文上限时自动总结、生成多个补丁并排序、更细粒度的文件查看、参考历史生成补丁并排序。", cls="cap", style="font-size:14px")
     + credit(DGM))

page(109, "Darwin Gödel Machine", "[Zhang et al., 2026]",
     fig(109, (63, 143, 1217, 553), 70, 112, 1140)
     + at(60, 525, 1160, "左：SWE-bench 最佳智能体分数（红虚线：人工核对过的开源最好水平；黄：去掉开放式探索；绿：去掉自我改进；蓝：DGM）。右：Polyglot（紫虚线：代表性基线 Aider）。", cls="cap")
     + at(60, 580, 1160, "<b>自我改进</b>（父代改自己，而不是由元智能体去改）<b>和探索</b>（会回到以前的父代，而不总是在最新的上面继续）<b>都至关重要</b>。", "font-size:21px;text-align:center")
     + credit(DGM))

MH = "https://arxiv.org/pdf/2603.28052"
page(110, "Meta-Harness", "Meta-Harness",
     fig(110, (52, 136, 1228, 543), 60, 112, 1160)
     + at(60, 525, 1160, "① 元智能体看着存有全部经验的文件系统，<b>提出 harness 代码</b>（目标是最大化评测分数）→ ② harness + LLM 在任务上<b>评测</b> → ③ 把<b>所有</b>日志（提出的代码、推理轨迹、评测分数）存回文件系统。", cls="cap")
     + at(60, 585, 1160, "让元智能体看到<b>全部</b>以往经验，自己决定下一步改什么。", "font-size:25px;text-align:center")
     + credit(MH))

page(111, "Meta-Harness", "Meta-Harness",
     fig(111, (57, 186, 1223, 534), 60, 112, 1160)
     + at(60, 470, 1160, "左：harness 优化器搜索进展（横轴 harness 评测次数，纵轴最佳性能 %）：Meta-Harness 高于 TTT-Discover、OpenEvolve、ACE，以及 few-shot、zero-shot。"
          "右：TerminalBench-2 上各 harness 的通过率（%）：深蓝 = 人写的，红 = 模型优化的（本文）——Meta-Harness 37.6、Goose 35.5、Terminus-KIRA 33.7、Mini-SWE-Agent 29.8、Terminus-2 28.3、Claude Code 27.5。", cls="cap")
     + at(60, 575, 1160, "随着时间推移，元智能体能利用上下文，为解决特定领域问题的智能体搭出越来越好的 harness。", "font-size:22px;text-align:center")
     + credit(MH))

section(112, "自动研究（什么都能优化）", "Auto Research (Optimize Anything)")

page(113, "自动研究", "Auto-Research",
     fig(113, (60, 150, 1250, 525), 160, 120, 960)
     + at(140, 488, 1000, "读上下文 → 提出改动 → 提交并训练 → 指标变好了吗？是 → 接受（保留改动）；否 → 回退（git reset）→ 记录到 results.tsv → 重复", cls="cap", style="text-align:center")
     + at(60, 530, 1160, "让智能体访问仓库，让它构思、写一处改动。跑实验看改动有没有正面效果。指标变好就在它上面继续，否则重置。记录发现。", "font-size:22px;text-align:center")
     + src_line("图片来源：https://www.cerebras.ai/blog/how-to-stop-your-autoresearch-loop-from-cheating"))

page(114, "自动研究的提示词", "Auto-Research Prompt",
     fig(114, (170, 149, 1110, 605), 30, 112, 700)
     + at(760, 115, 495, "<p><b>实验循环</b>：实验在专门的分支上跑（如 autoresearch/mar5）。</p><p>永远循环：</p>"
          + "<p>1. 看 git 状态：当前在哪个分支 / 提交；2. 直接改 <code>train.py</code> 试一个实验想法；3. git commit；"
          + "4. 跑实验 <code>uv run train.py &gt; run.log 2&gt;&amp;1</code>（全部重定向，别用 tee，别让输出淹没上下文）；"
          + "5. 读结果（grep val_bpb 和 peak_vram_mb）；6. grep 为空说明跑崩了，看 run.log 最后 50 行的报错试着修，几次修不好就放弃；"
          + "7. 把结果记进 tsv（不要提交这个文件）；8. val_bpb 变好（更低）就「推进」分支，保留提交；9. 一样或更差就 git reset 回到起点。</p>"
          + "<p>「你是一个完全自主的研究者，在不断尝试。有用就留，没用就丢……卡住时可以回退，但应该很少这么做。」</p>", "font-size:14.5px")
     + src_line("图片来源：https://github.com/karpathy/autoresearch"))

page(115, "自动研究", "Auto-Research",
     fr(115, (97, 124, 1183, 662), "<p>「Autoresearch 进展：83 次实验，保留 15 次改进」。</p><p>横轴实验编号，纵轴验证集 BPB（越低越好）；绿点 = 保留，灰点 = 丢弃，绿线 = 当前最好。</p>"
        + "<p>保留的改动包括：总 batch 减半（524K → 262K）、调 warmdown、加一点 warmup、改窗口模式……最后甚至改了随机种子。</p>", y=115, wmax=880, size=17)
     + src_line("图片来源：https://github.com/karpathy/autoresearch"))

page(116, "用智能体做优化：小结", "Optimization with Agents Summary",
     bul(56, 180, 780, ["智能体是相当能干的优化器。",
                        "把它们放进一个能记录结果、构思、执行的环境，它们很擅长优化任何跑在软件上的东西。",
                        "<b>指标 / 评测</b>成了最需要把控的部分。"], 26)
     + fig(116, (779, 189, 1202, 612), 880, 180, 340))

# ============================== 五、怎么选 ==============================
divider(117, "该用哪种策略", "Which Strategy to Use", 4)

page(118, "BetterTogether [Soylu et al., 2024]", "BetterTogether",
     fig(118, (33, 164, 1261, 466), 30, 115, 1220)
     + at(50, 425, 1180, "左：算法 1 BetterTogether——交替做提示词优化和权重优化：Π′ ← 优化提示词；Θ′ ← 微调权重；Π″ ← 再优化提示词。"
          "右：三个模型（mistral-7b-instruct、llama-2-7b-chat、llama-3-8b-instruct）× 三个任务（HotpotQA、GSM8K、Iris）。"
          "基线策略：零样本、只优化提示词（Π）、只优化权重（Θ）、Π→Π、Θ→Θ；BetterTogether 策略：Π→Θ、Θ→Π、Π→Θ→Π。", cls="cap")
     + at(60, 540, 1160, "有时最好的是：<b>先优化提示词，再优化权重，再优化提示词</b>。", "font-size:26px;text-align:center")
     + credit("https://aclanthology.org/2024.emnlp-main.597.pdf"))

page(119, "GEPA [Agrawal et al., 2026]", "GEPA",
     fig(119, (52, 134, 1228, 562), 60, 112, 1160)
     + at(60, 540, 1160, "(a) HotpotQA、(b) IFBench，模型都是 Qwen3 8B；横轴 rollout 次数，纵轴分数。灰：基线，绿：MIPROv2，橙：GRPO，蓝：GEPA；圆点 = 验证集表现，星号 = 测试集表现。", cls="cap")
     + at(60, 595, 1160, "提示词优化比 RL <b>省样本得多</b>。", "font-size:25px;text-align:center")
     + credit("https://arxiv.org/pdf/2507.19457"))

page(120, "OpenThoughts-Agent [Raoof et al., 2026]", "OpenThoughts-Agent",
     fig(120, (32, 155, 1248, 562), 60, 112, 1160)
     + at(60, 540, 1160, "（同 p77 的图：横轴数据集大小 316 到 100K，纵轴准确率。）", cls="cap")
     + at(60, 580, 1160, "权重优化<b>更吃数据</b>，但能随着<b>成千上万</b>的样本有效地持续变好。", "font-size:25px;text-align:center")
     + credit("https://arxiv.org/pdf/2606.24855"))

page(121, "选上下文优化的理由", "Reasons to use context optimization",
     bul(56, 150, 760, ["<b>优化只能通过 API 使用的模型</b>。有些强模型不提供微调权限。",
                        "<b>需要频繁、快速地重跑优化</b>。上下文优化比权重优化跑得快，基础设施也更简单。",
                        "<b>环境交互很贵</b>。上下文优化更省样本。"], 25)
     + fig(121, (769, 203, 1226, 546), 840, 170, 400))

page(122, "选权重优化的理由", "Reasons to use weight optimization",
     bul(56, 135, 790, ["<b>上下文优化不管用</b>。尤其是小模型，有时指令遵循能力很弱。",
                        "<b>你有能干的教师，想要更便宜的模型</b>。直接蒸馏到学生模型往往有效。",
                        "<b>上下文越来越长</b>。上下文优化会给提示词增加更多复杂度；有时用权重优化来避免提示词优化带来的上下文膨胀。"], 24)
     + fig(122, (847, 264, 1279, 589), 870, 230, 380))

# ============================== 总结 ==============================
divider(123, "总结", "Summary", None, tabs=T_L8,
        sub="（原页如此：这张分隔页的进度条是上一讲「多智能体系统」的五个部分，应是沿用旧幻灯片时留下的。）")

page(124, "总结", "Summary",
     bul(60, 150, 1160, ["✅ 优化的条件", "✅ 上下文优化", "✅ 权重优化", "✅ 用智能体做优化", "✅ 该用哪种策略"], 29))

page(125, "", "",
     fig(125, (240, 63, 1040, 483), 240, 63, 800)
     + at(60, 545, 1160, "下周<b class='red'>一</b>有嘉宾讲座！<br>" + en("Guest Lecture next Monday!", 20), "font-size:48px;text-align:center;line-height:1.35"))

d.run()
