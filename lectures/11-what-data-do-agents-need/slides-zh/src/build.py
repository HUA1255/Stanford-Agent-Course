"""CS329Z Lecture 11（What Data Do Agents Need?，主讲 John Yang）中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 11 · 智能体需要什么数据？")
crop, fig = d.crop, d.fig

BOTTOM = 650  # 图片底边不超过这里（下面是来源行和左下角译制标记）
TOP = 195     # 副标题下面，正文从这里开始
RED = "#9b1c1c"

# 本讲自己的样式：类名加前缀 l11-，不和共享库的绝对定位类重名
CSS = """
.l11-tab { position:absolute; border-collapse:collapse; }
.l11-tab th, .l11-tab td { border-bottom:1px solid #ccc; padding:6px 10px; font-size:18px; line-height:1.35; text-align:left; vertical-align:top; }
.l11-tab th { border-top:2px solid #111; border-bottom:2px solid #111; }
.l11-box { position:absolute; border:2px solid #111; text-align:center;
           display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.35; }
.l11-code { position:absolute; background:#3a3a3a; color:#eee; border-radius:4px; padding:16px 20px;
            font-family:"SF Mono", Menlo, Consolas, monospace; font-size:18px; line-height:1.55; white-space:pre; }
.l11-sub { position:absolute; font-size:22px; line-height:1.5; color:#444; }
.l11-sub b { color:#333; }
.l11-chip { display:inline-block; border:1.5px solid #333; padding:3px 12px; margin-right:6px; font-size:17px; background:#fff; }
.l11-y { color:#1a9a1a; } .l11-n { color:#c00000; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def nbox(x, y, w, h, html, size=20, style=""):
    return f'<div class="l11-box" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def arrow(x1, y1, x2, y2, color="#111"):
    """水平或竖直箭头。"""
    if y1 == y2:
        return (box(min(x1, x2), y1, abs(x2 - x1), 0, f"border-top:3px solid {color}")
                + at(x2 - 8 if x2 > x1 else x2 - 2, y1 - 12, 20, "▶" if x2 > x1 else "◀", f"font-size:14px;color:{color}"))
    return (box(x1, min(y1, y2), 0, abs(y2 - y1), f"border-left:3px solid {color}")
            + at(x1 - 7, y2 - 13 if y2 > y1 else y2 - 4, 20, "▼" if y2 > y1 else "▲", f"font-size:14px;color:{color}"))


def SUB(t, y=112):
    """原页标题下面那一句（粗体是方法名 + 领域标签）。"""
    return f'<div class="l11-sub" style="left:56px;top:{y}px;width:1170px">{t}</div>'


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=TOP, wmax=820, x=30, size=16, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, bx, notes, y=TOP, bottom=530, wmax=1180, size=16):
    """上图下注：图在 y..bottom 之间尽量大、水平居中，注释在图下面。"""
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    w = fit_w(bx, y, wmax, bottom)
    h = int(w * bh / bw)
    return fig(n, bx, (1280 - w) // 2, y, w) + at(50, y + h + 10, 1180, notes, f"font-size:{size}px")


def P(t):
    return f'<p class="h">{t}</p>'


def table(rows, x, y, w, head=True, size=18, widths=None, style="", bold_first=True, center_from=None):
    """rows：二维列表；第一行作表头。widths：各列宽度（百分比）。center_from：从第几列起居中。"""
    h = f'<table class="l11-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if (head and i == 0) else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            bold = "font-weight:700;" if (bold_first and j == 0 and tag == "td") else ""
            al = "text-align:center;" if (center_from is not None and j >= center_from) else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{bold}{al}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


def divider(n, zh, en_text):
    """分节页：原页只有居中的一行大字。"""
    page(n, "", "", at(80, 285, 1120, zh + "<br>" + en(en_text, 26), "font-size:54px;text-align:center;line-height:1.5"))


def paper(n, sec, sub, body, cite=""):
    """论文 / 案例页：节标题 + 原页那句话 + 正文 + 来源行。"""
    zh, e = SEC[sec]
    page(n, zh, e, SUB(sub) + body + (src_line(cite) if cite else ""))


SEC = {
    "mot": ("动机", "Motivation"),
    "types": ("智能体数据的类型", "Types of Agent Data"),
    "where": ("智能体数据从哪里来？", "Where does Agent Data come from?"),
    "human": ("人类演示", "Human Demonstrations"),
    "mined": ("从网络和真实世界挖掘", "Mined from the web + world"),
    "synt": ("合成轨迹", "Synthesized trajectories"),
    "synenv": ("合成任务和环境", "Synthesized tasks and environments"),
    "sim": ("模拟用户和环境", "Simulated users and environments"),
    "rh": ("奖励劫持", "Reward Hacking"),
    "oh": ("过拟合到运行框架", "Overfit to Harness"),
    "tt": ("训练趋势", "Training Trends"),
}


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


def L(n, keys, zh, size=18, color="#111", bg="#fff", pad=3, extra="", align="center"):
    """盖住原页上以 keys 中任一开头的文字行，换成中文。"""
    rs = [r for t, s, r in _lines(n) if any(t.startswith(k) for k in keys)]
    assert rs, (n, keys)
    x0, y0 = min(r[0] for r in rs) - pad, min(r[1] for r in rs) - pad
    x1, y1 = max(r[2] for r in rs) + pad, max(r[3] for r in rs) + pad
    st = (f"background:{bg};color:{color};font-size:{size}px;line-height:1.3;display:flex;flex-direction:column;"
          f"justify-content:center;align-items:{'center' if align == 'center' else 'flex-start'};text-align:{align};{extra}")
    return (int(x0), int(y0), int(x1), int(y1), zh, st)


def whole(n, x, y, w, covers=(), bx=(0, 0, 1280, 720)):
    """整页（或大块）原图 + 中文覆盖块。covers 的坐标是原图（1280 宽）坐标：(x0, y0, x1, y1, html, style)。"""
    s = w / (bx[2] - bx[0])
    h = fig(n, bx, x, y, w)
    for cx0, cy0, cx1, cy1, html, st in covers:
        px, py = x + (cx0 - bx[0]) * s, y + (cy0 - bx[1]) * s
        h += at(int(px), int(py), int((cx1 - cx0) * s), html, f"height:{int((cy1 - cy0) * s)}px;{st}")
    return h


# ============================== 开场 ==============================
page(1, "", "",
     at(60, 130, 1160, "CS 329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:34px;text-align:center")
     + at(60, 220, 1160, "智能体需要什么数据？<br>" + en("What Data Do Agents Need?", 30),
          f"font-size:64px;font-weight:800;color:{RED};text-align:center;line-height:1.35")
     + at(60, 420, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center")
     + at(60, 480, 1160, "2026-10-28 · 本讲主讲：John Yang", "font-size:20px;color:#666;text-align:center"))

# p2：课程路线图
G, B, S, K = "#6fd544", "#5cc0f4", "#f9a08b", "#f794c9"
ROAD = [("导论：什么是智能体系统？", "Introduction — What Are Agentic Systems?", G), ("面向开发者的大模型", "LLMs for Builders", G),
        ("检索增强生成（RAG）", "Retrieval-Augmented Generation", G), ("工具使用与函数调用", "Tool Use & Function Calling", G),
        ("框架与编排", "Frameworks & Orchestration", G), ("智能体设计模式与脚手架", "Agent Design Patterns & Scaffolds", G),
        ("智能体记忆架构", "Agent Memory Architectures", G), ("多智能体系统", "Multi-Agent Systems", G),
        ("优化", "Optimization", G), ("智能体需要什么数据？", "What Data Do Agents Need?", B),
        ("数据选择与质量", "Data Selection & Quality", B), ("评测基础与基准设计", "Evaluation Fundamentals & Benchmark Design", S),
        ("LLM 当裁判与评测基础设施", "LLM-as-Judge & Evaluation Infrastructure", S), ("智能体安全与防护栏", "Agent Safety & Guardrails", K),
        ("编程与软件智能体", "Coding & Software Agents", K), ("主动式智能体", "Proactive Agents", K),
        ("前沿与开放问题", "Frontiers & Open Problems", K)]
road = ""
for i, (zh, e, c) in enumerate(ROAD):
    x, y = 60 + (i % 2) * 450, 120 + (i // 2) * 57
    hl = "outline:4px solid #c00000;outline-offset:-4px;" if i == 9 else ""
    road += at(x, y, 450, f"{zh}<br><span style='font-size:12px;color:#333'>{e}</span>",
               f"height:57px;background:{c};border:1px solid #fff;padding:4px 10px;font-size:19px;line-height:1.3;{hl}")
for i, (zh, e, c) in enumerate([("系统或模型", "System or Model", G), ("数据", "Data", B), ("评测与指标", "Evaluation + Metric", S), ("新兴话题", "Emerging Topics", K)]):
    road += box(1000, 150 + i * 80, 26, 26, f"background:{c}") + at(1040, 145 + i * 80, 220, zh + "<br>" + en(e, 14), "font-size:21px;line-height:1.3")
page(2, "课程路线图", "Roadmap", road + at(1000, 480, 240, "红框：本讲（第 11 讲）", "font-size:16px;color:#c00000"))

page(3, "本讲路线图", "Roadmap",
     at(56, 120, 1160, "智能体需要什么数据？" + en(" What Data Do Agents Need?", 18), f"font-size:26px;font-weight:700;color:{RED}")
     + bul(60, 175, 640, ["动机（10 分钟）" + en(" Motivation", 16), "智能体数据的种类（10 分钟）" + en(" Kinds of Agent Data", 16),
                         "智能体数据从哪里来（45 分钟）" + en(" Where agent data comes from", 16)], 25)
     + bul(700, 175, 540, ["你的数据意外教会了什么（15 分钟）" + en(" What your data accidentally teaches", 16)], 25)
     + at(40, 380, 1200, "<b>一句话总结：</b>过去两年，大模型在智能体任务上进步巨大，几乎全靠大规模制造「智能体」数据。"
          "这一讲讲什么数据算是「智能体」数据、它是怎么造出来的，以及把数据清理干净、用于训练的重要技巧。",
          "font-size:24px;line-height:1.6;border:2px solid #111;padding:16px 22px"))

# ============================== 动机 ==============================
divider(4, "动机", "Motivation")

p5 = (nbox(225, 200, 120, 46, "提示词<br>" + en("Prompt", 12), 17, f"border-color:{RED}")
      + nbox(60, 290, 130, 46, "示范<br>" + en("Demos", 12), 17, f"border-color:{RED}")
      + nbox(380, 290, 130, 46, "工具<br>" + en("Tools", 12), 17, f"border-color:{RED}")
      + nbox(225, 380, 120, 46, "检索器<br>" + en("Retriever", 12), 17, f"border-color:{RED}")
      + nbox(225, 286, 120, 54, "LM 🔒", 22, "background:#e8e8e8;border-color:#bbb")
      + box(285, 246, 0, 40, "border-left:2px solid #999") + box(285, 340, 0, 40, "border-left:2px solid #999")
      + box(190, 313, 35, 0, "border-top:2px solid #999") + box(345, 313, 35, 0, "border-top:2px solid #999")
      + nbox(60, 470, 450, 80, "<b>上一讲：</b>权重冻结，调整模型周围的组件", 20, "border-width:1.5px")
      + nbox(640, 280, 150, 70, "数据", 28, f"border-color:{RED};color:{RED};font-weight:700")
      + arrow(795, 315, 905, 315) + at(800, 278, 110, "SFT · RL", "font-size:16px;text-align:center;color:#333")
      + nbox(910, 205, 290, 220, "LM<br><span style='font-size:22px'>权重 weights</span>", 40, f"background:{RED};border-color:{RED};color:#fff;font-weight:700")
      + nbox(660, 470, 540, 80, "<b>今天：</b>让 LM 本身成为更好的智能体，数据是主要抓手！", 20, "border-width:1.5px"))
paper(5, "mot", "上一讲讲了怎样优化大模型周围的系统。这一讲讲怎样「优化」大模型本身。", p5)

paper(6, "mot", "再次说明为什么数据<i>极其重要</i>：可以说它是今天最关键的差异化因素。",
      whole(6, 0, 200, 1280, [
          L(6, ["From Percy"], "出自 Percy 的 CS 336 第 13 讲（数据）幻灯片", size=19),
          L(6, ["Popular post", "by James", "Betker", "researcher at", "OpenAI."], "OpenAI 研究员<br>James Betker 的<br>热门博文：<br>《AI 模型里的「it」<br>就是数据集》", size=16, align="left"),
          (702, 313, 1232, 399, "⬆ Llama 3 报告里讲预训练数据的一节<br>⬇ 开源了模型（Kimi），却不公开数据",
           "background:#fff;color:#111;font-size:19px;line-height:1.35;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;padding-left:14px"),
          (88, 238, 690, 360, "<b>数据</b>是训练语言模型时最需要做对的事。<br><br>一个理由：看看各公司公开了什么。<br>开放权重模型（如 Llama 3）公开了架构，<br>……甚至训练流程，<br>……但基本不公开数据。",
           "background:#fff;color:#222;font-size:14px;line-height:1.28;display:flex;flex-direction:column;justify-content:flex-start;align-items:flex-start")],
            bx=(0, 200, 1280, 655)))

paper(7, "mot", "今天的格局很清楚：前沿大模型公司在数据上花了<b>大价钱</b>。",
      whole(7, 20, 200, 900, [(10, 645, 460, 698, "", "background:#fff")], bx=(10, 200, 1255, 698))
      + at(950, 200, 300, P("四张截图")
           + "<p>左：新兴数据市场的季度付款额（Mercor 的曲线陡增，对比 Airbnb、Uber 起步时）。</p>"
             "<p>Business Insider：Google 完成对 AI 创业公司 Mechanize 的超过 15 亿美元的人才交易。</p>"
             "<p>TechCrunch：硅谷重金押注训练 AI 智能体的「环境」。</p>"
             "<p>右下：「中国版 Surge AI」凭 3000 万美元订单拿到 10 亿美元估值。</p>"
             "<p>讲者：早年 Scale AI 卖的是网页爬取这类基础数据；智能体数据是轨迹和环境，形式复杂得多。</p>", "font-size:16px"))

STAGE = [("预训练", "Pretraining", "互联网文本", "Internet text", False), ("SFT 与 RLHF", "SFT &amp; RLHF", "对话", "Conversations", False),
         ("强化学习", "RL", "环境", "Environments", True)]
p8 = ""
for i, (a, ae, b, be, dark) in enumerate(STAGE):
    x = 40 + i * 225
    st = f"background:{RED};border-color:{RED};color:#fff;" if dark else "background:#f2f2f2;border-color:#e2e2e2;"
    p8 += nbox(x, 200, 200, 175, f"<b>{a}</b><span style='font-size:13px;opacity:.8'>{ae}</span><br><span style='font-size:15px'>运行在</span>"
               f"<b style='font-size:24px;color:{'#fff' if dark else RED}'>{b}</b><span style='font-size:13px;opacity:.8'>{be}</span>", 21, st)
    if i < 2:
        p8 += at(x + 202, 268, 22, "›", "font-size:34px;color:#999")
p8 += at(40, 395, 650, "「智能体数据」通常指<b>对话</b>和<b>环境</b>。对话用作示范，环境是练习的地方。", "font-size:20px;border:1.5px solid #333;padding:10px 14px;line-height:1.5")
p8 += at(40, 490, 650, "<b>Karpathy（2025-08-27）大意：</b>预训练时代要的是大量、多样、高质量的互联网文本；监督微调时代要的是对话（雇人为问题写回答）。"
         "这两样不会消失，但到了强化学习时代，关键变成了环境：它让 LLM 真正去交互、采取行动、看到结果，有望超越对专家的统计模仿。"
         "环境能用于训练和评测，核心难题是要有大量多样、高质量的环境，当作 LLM 的练习题。", "font-size:15px;color:#333")
paper(8, "mot", "回顾大模型的训练阶段，以及「智能体数据」落在哪里。", p8 + fig(8, (716, 212, 1236, 649), 730, 200, 500))

paper(9, "mot", "网络爬取的数据里有大量文本，但智能体需要环境才能<b>真正交互</b>。",
      at(40, 205, 570, "<b>互联网上有什么</b>", "font-size:19px") + at(660, 205, 570, "<b>在环境里能做什么</b>", "font-size:19px")
      + at(40, 240, 570, "问：parse_date() 报 TypeError。我调用这个函数时传进去一个字符串，这应该是合法的数据类型吧？<br><br>"
           "答：你传的是字符串。先用 strptime() 包一下，应该就能用了。",
           "height:300px;background:#3a3a3a;color:#eee;padding:18px 22px;font-size:20px;line-height:1.6")
      + at(660, 240, 580, "<div class='l11-code' style='position:static;height:300px'>$ grep -rn parse_date src/\n"
           "<span style='color:#999'>utils.py:42: def parse_date(s):</span>\n$ pytest tests/\n<span style='color:#e33'>FAILED: TypeError</span>\n"
           "$ edit src/utils.py\n$ pytest tests/\n<span style='color:#3c3'>1 passed</span></div>", "")
      + at(40, 565, 1200, "左边是静态的问答文本：模型能「读到」答案。右边是在环境里查找、跑测试、修改、再跑测试的过程：模型要「做」才能学会。"
           "讲者的比喻：互联网像化学课本，环境像做滴定实验的实验室。", "font-size:17px;color:#333"))

paper(10, "mot", "大量证据表明：同一个基座模型，后训练数据带来很大差别。",
      fig(10, (40, 219, 993, 637), 30, 205, 900)
      + at(960, 205, 290, "出自 OT-Agent 论文（Raoof 2026）：在同样的 SFT 轨迹预算（横轴）下，选出最有效的子集，能在多个基准上取得更好的表现。",
           "font-size:17px;border:1.5px solid #333;padding:10px 12px;line-height:1.55")
      + at(960, 410, 290, "三幅图：SWE-Bench Verified（100 题子集）、Terminal-Bench 2.0、全部基准平均；横轴是数据集大小（316 到 100K 条），纵轴是准确率。"
           "红 / 橙：OT-Agent；蓝：Nemotron-Terminal-Corpus；紫：SERA；虚线：基座 Qwen3-8B / 32B。", "font-size:14px;color:#333"))

AG = [("1", "为什么智能体数据<br>重要？", "#e8e8e8", "solid #111"), ("2", "两类智能体数据：<br>轨迹、环境", "#fff", f"solid {RED}"),
      ("3", "智能体数据<br>从哪里来？", "#fff", f"solid {RED}"), ("4", "智能体数据<br>意外教会了什么", "#fff", f"solid {RED}"),
      ("下一讲", "该用哪些智能体<br>数据来训练？", "#fff", "dashed #888")]
p11 = ""
for i, (a, b, bg, bd) in enumerate(AG):
    p11 += nbox(40 + i * 242, 260, 225, 200, f"<b style='color:{RED if i else '#111'}'>{a}</b>{b}", 22, f"background:{bg};border:3px {bd}")
p11 += at(130, 475, 60, "✅", "font-size:30px")
paper(11, "mot", "这一讲讲智能体数据的基础：长什么样、从哪里来。下一讲讲怎样挑选要用的轨迹 / 环境。", p11)

# ============================== 智能体数据的类型 ==============================
divider(12, "智能体数据的类型", "Types of Agent Data")

chips = lambda xs, red=False: "".join(f"<span class='l11-chip' style='{'color:' + RED + ';border-color:' + RED if red else ''}'>{x}</span>" for x in xs)
paper(13, "types", "Karpathy 说的「对话」和「环境」，具体长什么样？",
      at(40, 205, 590, "<b style='font-size:26px'>🎞 轨迹 Trajectory</b><br><br>智能体解决一个任务的录像（issue 文本 + 沙箱）。<br><br>"
         + chips(["思考", "行动", "观察", "行动", "观察", "提交"]) + "<br><br>然后在轨迹上做<b>监督微调（SFT）</b>：LM <i>模仿</i>其中的行为。",
         "height:400px;background:#eee;border:2px solid #999;padding:20px 24px;font-size:21px;line-height:1.5")
      + at(650, 205, 590, f"<b style='font-size:26px;color:{RED}'>📦 环境 Environment</b><br><br>一个任务（issue 文本 + 沙箱），加上验证是否成功的机制。<br><br>"
         + chips(["任务", "沙箱", "验证器"], True) + "<br><br>然后针对任务做<b>强化学习（RL）</b>：LM 练习 ReAct。",
         f"height:400px;border:2px solid {RED};padding:20px 24px;font-size:21px;line-height:1.5"))

paper(14, "types", "<b>轨迹</b>的结构：模型的训练目标是预测动作。",
      fig(14, (35, 207, 867, 643), 30, 205, 790)
      + at(850, 205, 400, f"<p><span style='display:inline-block;width:22px;height:22px;background:{RED};vertical-align:middle'></span> "
           "<b>参与学习</b>：智能体的思考和动作</p>"
           "<p><span style='display:inline-block;width:22px;height:22px;border:1px solid #999;vertical-align:middle'></span> "
           "<b>只作上下文</b>：系统提示词、任务、工具输出</p>"
           "<p style='border:1.5px solid #333;padding:8px 10px'>格式（如工具调用、ReAct 文本、代码动作）由 LM 周围的系统决定。</p>"
           "<p style='font-size:15px;color:#333'>左图逐行：系统提示「你是编程智能体，工具：bash、edit、submit」→ 用户给出 issue（separability_matrix 对嵌套模型算错）"
           "→ 智能体 grep → 工具返回 → 智能体 edit → 「文件已更新」→ 智能体运行复现脚本 → 「输出与预期矩阵一致」→ 智能体 submit。"
           "右边 LOSS MASK 列：深红格的 token 计入损失。</p>", "font-size:19px"))

paper(15, "types", "<b>后训练任务 / 环境</b>的结构",
      fb(15, (57, 218, 1223, 527),
         "<p>从左到右：<b>问题描述</b>（说明要做什么）→ <b>智能体</b>读取它 → 在<b>沙箱 / 环境</b>（终端、浏览器、模拟器、真实世界）里工作：发出动作、收到观察（ReAct）"
         "→ <b>提交</b> → <b>验证</b>（单元 / 端到端测试、评分细则、偏好）判定通过或失败，给智能体的工作打分。</p>"
         "<p>粉色框里的例子：「我在运行 <code>ffmpeg -i input.mp4 -vf scale=1280:720 output.mp4</code>，以为输出视频是 1280×720，但它大得多（1920×1080）。能帮我查一下吗？也许看看 parse_args.py？」</p>"
         "<p style='border:1.5px solid #333;padding:6px 10px'>两周后讲智能体评测基准时还会看到这张图！在环境上运行 LM，把它解题的过程记录成 trace，就得到了轨迹。</p>", bottom=505))

R4 = [("代码测试", "Code Tests", "跑一组单元测试，<br>做确定性检查"), ("评分细则", "Rubrics", "让 LM 或人检查<br>一份清单是否满足"),
      ("LM 当裁判", "LM-as-a-Judge", "模型看两个以上的解，<br>给结果排序"), ("人类偏好", "Human Preference", "做实时评测，<br>让人选出最好的答案")]
p16 = at(40, 210, 600, "<b>可靠，但窄</b>", "font-size:20px") + at(640, 210, 600, "<b>通用，但模糊</b>", "font-size:20px;text-align:right")
p16 += box(40, 248, 1200, 0, "border-top:2px solid #666") + at(30, 236, 20, "◀", "font-size:14px;color:#666") + at(1232, 236, 20, "▶", "font-size:14px;color:#666")
for i, (a, e, b) in enumerate(R4):
    p16 += nbox(40 + i * 305, 275, 285, 180, f"<b style='color:{RED}'>{a}</b>{en(e, 13)}<span style='margin-top:8px'>{b}</span>", 20, f"border-color:{RED}")
p16 += nbox(40, 490, 1200, 56, "三讲之后会详细讲奖励的类型和 LM 当裁判！", 21, "border-width:1.5px")
paper(16, "types", "对轨迹 / SFT 来说，奖励来自预测出正确的动作。那么环境 / RL 的奖励从哪里来？", p16)

paper(17, "types", "在轨迹和在环境上，分别怎么训练？",
      nbox(60, 300, 300, 150, f"<b style='color:{RED}'>📦 环境</b>" + en("Environment", 14), 28, f"border-color:{RED}")
      + arrow(370, 375, 440, 375)
      + box(470, 255, 260, 180, "border:2px solid #999;background:#eee") + box(485, 270, 260, 180, "border:2px solid #999;background:#eee")
      + nbox(500, 285, 260, 180, "<b>大量 rollout</b>" + en("Many Rollouts", 14), 26, "background:#eee;border-color:#999")
      + arrow(775, 330, 860, 330) + arrow(775, 430, 860, 430)
      + nbox(870, 230, 360, 120, f"<b style='color:{RED}'>筛选 ⇒ SFT 数据</b><span style='font-size:17px'>模仿留下来的</span>" + en("Curate ⇒ SFT Data · Imitate what's kept", 12), 24, f"border-color:{RED}")
      + nbox(870, 400, 360, 120, "<b style='color:#2a8a2a'>打分 ⇒ RL 更新</b><span style='font-size:17px'>按奖励给每次尝试加权</span>" + en("Score ⇒ RL Update · Weight attempt by reward", 12), 24, "border-color:#2a8a2a")
      + at(60, 560, 1170, "讲者：SFT 像模仿学习 / 行为克隆，照着数据分布做；RL 像操场，不规定怎么做，只看任务完成没有。", "font-size:18px;color:#333"))

BARS = [("14.8T", "预训练 token（V3）", "Pretraining tokens", 460), ("1.5M", "SFT 样本（V3）", "SFT Examples", 410), ("85k", "RL 任务提示（V3.2）", "RL Prompts", 380)]
p18 = at(56, 112, 600, "实验室通常不公开。DeepSeek V3（两年前）和 V3.2（一年前）是一个参考点。", "font-size:21px;color:#444;line-height:1.5")
for i, (a, b, e, w) in enumerate(BARS):
    p18 += at(40, 215 + i * 85, w, f"<b>{a}</b> {b} {en(e, 13)}", "height:62px;background:#eee;border:1.5px solid #333;padding:14px 16px;font-size:22px")
p18 += at(690, 112, 540, "<b>V3 算力对比</b><br><span style='font-size:16px'>（单位：H800 GPU 小时）</span>", "font-size:22px;text-align:center;line-height:1.4")
for i, (v, h, lab, le) in enumerate([("2,664k", 190, "预训练", "Pre"), ("119k", 120, "中训练", "Mid"), ("5k", 90, "后训练", "Post")]):
    x = 760 + i * 135
    p18 += nbox(x, 400 - h, 90, h, f"<b style='writing-mode:vertical-rl;transform:rotate(180deg)'>{v}</b>", 24, "border-width:1.5px")
    p18 += at(x - 20, 410, 130, f"<b>{lab}</b> {en(le, 13)}", "font-size:18px;text-align:center")
p18 += at(690, 470, 540, f"<b style='color:{RED}'>一年后的 V3.2：</b>后训练预算超过预训练的 10%", "font-size:21px;border:1.5px solid #333;padding:10px 14px")
p18 += at(40, 480, 600, "讲者补充：DeepSeek 的 85k 条 RL 提示背后只有约 1.5k 个环境——同一个环境（如一个 GitHub 仓库）里可以出很多道题。"
          "SFT 和 RL 的总算力远小于预训练，但对最终模型行为的影响很大。", "font-size:16px;color:#333")
page(18, "每个阶段用多少数据？", "How much data at each stage?", p18)

# ============================== 智能体数据从哪里来 ==============================
divider(19, "智能体数据从哪里来？", "Where does Agent Data come from?")

ST5 = [("人类演示", "Human Demo’s"), ("从网络和<br>真实世界挖掘", "Mined from web, world"), ("合成任务", "Synthesize Tasks"),
       ("合成轨迹", "Synthesize Trajectories"), ("模拟用户、<br>环境", "Simulated Users, Envs")]
p20 = "".join(nbox(40 + i * 242, 300, 225, 160, f"<b style='color:{RED}'>{i + 1}</b><b>{a}</b>{en(e, 13)}", 23, "background:#eee;border-color:#333")
              for i, (a, e) in enumerate(ST5))
paper(20, "where", "这一节讲大规模收集环境、任务和轨迹的策略。<br>对每种策略，想一想它的成本、真实性和可扩展性，以及它为什么适合（或不适合）某个领域。", p20)

divider(21, "人类演示", "Human Demonstrations")

STEP5 = [("定义", "Define", "在真实网站或应用上<br>写出任务目标"), ("执行", "Perform", "标注者亲手<br>完成每个任务"),
         ("录制", "Record", "记下每个屏幕状态<br>和每次点击、按键"), ("过滤", "Filter", "丢掉失败或噪声大的<br>运行，验证是否成功"),
         ("打包", "Package", "存成「任务 + 步骤对」，<br>可选附上推理")]
p22 = ""
for i, (a, e, b) in enumerate(STEP5):
    x = 40 + i * 242
    p22 += at(x, 210, 215, f"<span style='display:inline-block;width:36px;height:36px;border-radius:18px;background:{RED};color:#fff;text-align:center;line-height:36px'>{i + 1}</span><br>"
              f"<b style='color:{RED};font-size:24px'>{a}</b> {en(e, 13)}<br><span style='color:#555'>{b}</span>",
              "height:230px;background:#f6e9e9;border-radius:18px;padding:18px 16px;font-size:18px;line-height:1.6")
    if i < 4:
        p22 += at(x + 218, 305, 22, "›", f"font-size:36px;color:{RED}")
p22 += at(40, 485, 110, "<b>输出</b>", "font-size:22px")
p22 += at(150, 475, 1090, f"<b style='color:{RED}'>轨迹</b> = 任务 → (屏幕₁, 动作₁) → (屏幕₂, 动作₂) → … → (屏幕ₙ, 动作ₙ)",
          f"font-size:22px;border:2px solid {RED};border-radius:10px;padding:10px 18px")
paper(22, "human", "人来做任务，录制工具记下每一步。", p22)

M2W = "<b>Mind2Web［网页］</b>：众包工人在 31 个领域的 137 个真实网站上，为 2,000 多个开放式任务录下动作序列。"
M2W_CITE = 'Deng, Xiang, et al. "Mind2web: Towards a generalist agent for the web." NeurIPS 2023'
paper(23, "human", M2W,
      fr(23, (238, 253, 1042, 649),
         P("六个示例任务")
         + "<p>(a) 查找从纽约到多伦多的单程航班。</p><p>(b) 预订两人往返机票：7 月 1 日孟买飞伦敦，7 月 5 日返回。</p>"
           "<p>(c) 查找 4 月 20 日芝加哥飞伦敦、23 日返回的航班。</p><p>(d) 找到 Elon Musk 的主页并关注，打开通知，给最新推文点赞。</p>"
           "<p>(e) 浏览 Netflix 上 1992–2007 年发行的喜剧片。</p><p>(f) 打开预约汽车知识考试的页面（DMV）。</p>"
           "<p style='color:#555'>讲者：在它之前，网页智能体研究多用简化的玩具环境（如 MiniWoB、WebShop）；Mind2Web 改用真实网站，先让 GPT-3.5 Turbo 针对网站想出任务，再让真人去完成。</p>",
         wmax=780), M2W_CITE)

paper(24, "human", M2W,
      fr(24, (181, 252, 1099, 656),
         P("任务覆盖的领域")
         + "<p>旅行 27.4%（航空、餐厅、地面交通、租车、酒店等）· 信息 20.4%（房产、招聘、社交媒体、教育、金融、烹饪、天气）"
           "· 服务 18.3%（健康、政务、家政、宠物、快递、搬家）· 购物 17.5%（专营、汽车、数码、百货、时尚）· 娱乐 16.1%（活动、音乐、体育、电影、游戏）。</p>"
         + P("图 1 图注")
         + "<p>Mind2Web 的示例任务和全部领域。多样性可以检验智能体的泛化：同一网站上的不同任务（a 对 b）、不同网站上的相似任务（a 对 c），"
           "甚至完全不同的任务、网站和领域（d–f）。</p>", wmax=760))

paper(25, "human", M2W,
      fr(25, (219, 252, 1061, 645),
         P("一条数据的三部分（图 2）")
         + "<p><b>任务描述</b>：「显示邮编 10002 附近最近的汽车维修店的评价」。</p>"
           "<p><b>动作序列</b>：每一步是「目标元素 + 操作」，如 [searchbox] Find → TYPE「auto repair」，[button] Search → CLICK。</p>"
           "<p><b>网页快照</b>：每一步对应的页面。红色动作会跳转到新页面。</p>"
           "<p style='color:#555'>讲者：看页面 HTML 就知道人点了哪个元素；新页面就是观察。点击被映射到有限的动作空间（按钮、文本框 × 点击、输入）。"
           "共 2,350 个任务、137 个网站，在上面做 SFT 能提升当时的网页基准表现。</p>", wmax=760))

OCUA = "<b>OpenCUA［电脑操作］</b>：标注者自己电脑上的一个应用录下屏幕视频、鼠标和键盘，在 Windows、macOS、Ubuntu 上得到 2.26 万个任务。"
OCUA_CITE = 'Wang, Xinyuan, et al. "Opencua: Open foundations for computer-use agents." NeurIPS 2026'
paper(26, "human", OCUA,
      fr(26, (195, 252, 1085, 651),
         P("AgentNet 工具")
         + "<p>装在标注者自己的电脑上（Windows / macOS / Ubuntu）。原图把 AgentNet 误拼成「Agnet」。</p>"
           "<p>录下三样东西：<b>轨迹</b>（traj 1…n，每步一张截图）、<b>屏幕视频</b>、<b>元数据</b>（无障碍树 Axtree、HTML、时间戳）。</p>"
           "<p style='color:#555'>讲者：和 Mind2Web 只录浏览器不同，录整个屏幕能覆盖跨应用的任务，例如把文件上传到浏览器、让 ChatGPT 生成图片、下载 PNG、再放进 Figma。</p>",
         wmax=760), OCUA_CITE)

ACT = [["人的动作", "说明", "智能体动作函数"],
       ["点击 Click", "在指定位置点击", "click(x, y, button)"], ["中键点击 Middle Click", "在指定位置中键点击", "middleClick(x, y)"],
       ["双击 Double Click", "在指定位置双击", "doubleClick(x, y, button)"], ["三击 Triple Click", "在指定位置三击", "tripleClick(x, y, button)"],
       ["移动鼠标 Mouse Move", "把鼠标移到指定位置", "moveTo(x, y)"], ["拖动 Drag", "把鼠标从一处拖到另一处", "dragTo(x, y)"],
       ["滚动 Scroll", "垂直或水平滚动", "scroll(dx, dy) / hscroll(dx, dy)"], ["输入 Type", "输入一串文字", "write(text)"],
       ["按键 Press", "按一个键", "press(key)"], ["组合键 Hotkey", "按一组组合键", "hotkey(key1, key2)"],
       ["等待 Wait", "等几秒", "wait()"], ["结束 Terminate", "以成功或失败结束任务", "terminate('success' or 'failure')"]]
paper(27, "human", OCUA,
      table([[r[0], r[1], f"<code>{r[2]}</code>" if i else r[2]] for i, r in enumerate(ACT)], 40, 200, 860, size=15, widths=[30, 30, 40])
      + at(930, 205, 320, P("表 1：人的动作和对应的智能体动作函数")
           + "<p>人操作电脑时的动作很细（敲键盘、挪鼠标），不适合模型一个字母一个字母地生成。</p>"
             "<p>讲者：这类工作一直要解决的问题，就是把录下来的键鼠记录<b>推断</b>成某个运行框架（harness）的动作空间，例如这张表。</p>", "font-size:17px"))

paper(28, "human", "<b>案例对比</b>：Mind2Web 和 OpenCUA 有什么不同？",
      table([["", f"<span style='color:{RED}'>Mind2Web</span>", f"<span style='color:{RED}'>OpenCUA</span>"],
             ["谁来录", "录制工具里的众包工人", "标注者在自己的电脑上"],
             ["环境", "只有网页：137 个网站、31 个领域", "桌面：3 种操作系统、200 多个应用和网站"],
             ["录下什么", "每一步的动作 + 页面快照", "视频、输入、无障碍树"],
             ["任务数", "2,350", "22.6K（2.26 万）"],
             ["推理", "没有，只有原始动作", "合成的，每一步都补上"]], 40, 210, 1200, size=21, widths=[18, 41, 41])
      + at(40, 560, 1200, "讲者：2023 年 2,350 条轨迹已经是很大的数据量；今天和后训练的规模比，这个数字很小。", "font-size:18px;color:#333"))

# ============================== 从网络和真实世界挖掘 ==============================
divider(29, "从网络和真实世界挖掘", "Mined from the web + world")

SRC3 = [("代码历史", "Code history", "GitHub issue 和修复它的 PR"), ("书面教程", "Written tutorials", "how-to 指南变成步骤列表"),
        ("视频", "Videos", "屏幕录像和游戏画面")]
CONV3 = [("提取任务", "Extract the task", "issue、指南标题或视频目标成为指令"), ("恢复动作", "Recover the actions", "解析 diff 或步骤；用逆动力学模型给视频打标签"),
         ("重放并验证", "Replay and verify", "在真实环境里重跑，保留成功的运行")]
p30 = at(40, 200, 300, "原始来源 " + en("RAW SOURCES", 12), "font-size:16px;font-weight:700;color:#444")
p30 += at(380, 200, 300, "转换 " + en("CONVERSION", 12), "font-size:16px;font-weight:700;color:#444")
p30 += at(1000, 200, 240, "输出 " + en("OUTPUT", 12), "font-size:16px;font-weight:700;color:#444")
for i, (a, e, b) in enumerate(SRC3):
    p30 += at(40, 235 + i * 130, 310, f"<b style='color:{RED}'>{a}</b> {en(e, 12)}<br>{b}",
              "height:115px;border:1.5px solid #ccc;border-radius:12px;padding:14px 16px;font-size:18px;line-height:1.5")
p30 += arrow(355, 427, 375, 427, RED)
p30 += box(380, 235, 580, 375, "background:#f6e9e9;border-radius:24px")
for i, (a, e, b) in enumerate(CONV3):
    p30 += at(400, 255 + i * 120, 40, f"<span style='display:inline-block;width:34px;height:34px;border-radius:17px;background:{RED};color:#fff;text-align:center;line-height:34px'>{i + 1}</span>", "font-size:18px")
    p30 += at(450, 250 + i * 120, 490, f"<b>{a}</b> {en(e, 12)}<br><span style='color:#555'>{b}</span>", "font-size:19px;line-height:1.5")
p30 += arrow(965, 427, 995, 427, RED)
p30 += at(1000, 235, 240, "<b style='font-size:26px'>轨迹</b><br><br>任务指令<br><br>观察和动作步骤<br><br>通过 / 失败信号",
          f"height:375px;background:{RED};color:#fff;border-radius:24px;padding:22px 20px;font-size:19px;line-height:1.35")
paper(30, "mined", "把网上的产物（issue 报告、教程）转换成轨迹和环境。", p30)

SWERB = "<b>SWE-rebench［代码］</b>：一条全自动流水线从 3,468 个 GitHub 仓库挖出 21,336 个可验证任务，包括环境搭建和测试验证。"
SWERB_CITE = 'Badertdinov, Ibragim, et al. "Swe-rebench: An automated pipeline for task collection and decontaminated evaluation of software engineering agents." (NeurIPS 2026)'
paper(31, "mined", SWERB,
      fb(31, (21, 285, 1259, 576),
         "<p><b>SWE-bench 的任务形式</b>（Jimenez et al. 2023）：给语言模型一个 issue（「GBDT 在 warm start 时有数据泄漏」）和代码库（sklearn），让它生成 PR；"
         "再跑单元测试：PR 前失败、PR 后通过（✗→✓）的测试检查 bug 是否修好，原本就通过的测试检查有没有改坏别的。</p>"
         "<p style='color:#444'>讲者：原 SWE-bench 有 2,294 个任务；Nebius 的 SWE-rebench 把它扩到约 2 万个。规模化时要处理一串质量问题：按 star、issue、PR 数怎么筛仓库？"
         "多年前的代码库装不上怎么办？PR 没带测试要不要自己补？问题描述和测试是否对齐？</p>", bottom=480), SWERB_CITE)

paper(32, "mined", SWERB,
      fb(32, (30, 262, 1250, 623),
         "<p>左：<b>初步筛选</b>（从 GitHub 下载仓库，从 GHArchive 取 issue 和 PR 元数据，合并筛选出初步任务）→ <b>环境搭建</b>（LLM 推断依赖、写安装脚本，"
         "试装仓库并跑测试验证，失败就再来）→ <b>LLM 标注</b>（按特定标准给实例打标签）→ <b>最终数据集</b>：21,000 多个样本。</p>"
         "<p>右：清单 2，让 LLM 从仓库文件里提取安装步骤的提示词，要求先逐步思考，再按 JSON 格式输出 python 版本、install、test_cmd 等字段。</p>", bottom=540), SWERB_CITE)

ATK = "<b>AgentTrek［网页］</b>：从网上收集 how-to 教程，让 VLM 智能体在真实浏览器里重放，保留验证通过的运行，每条轨迹 0.55 美元。"
ATK_CITE = 'Xu, Yiheng, et al. "Agenttrek: Agent trajectory synthesis via guiding replay with web tutorials." (ICLR 2025)'
paper(33, "mined", ATK,
      fb(33, (46, 252, 1234, 651),
         "<p><b>第 1 部分</b>：从互联网自动收集教程——在互联网快照上，用 LLM 标注的金标准教程训练分类器，筛出教程（任务描述、前提条件、操作步骤）。"
         "<b>第 2 部分</b>：用引导式重放收集轨迹——VLM 智能体照着教程在真实环境里操作，评估器判断成败，整理重放数据。"
         "<b>第 3 部分</b>：用重放数据训练 / 微调模型，在一般任务（网购、订票、信息查询、社交等）上评测。</p>"
         "<p style='color:#444'>讲者：教程本身就是一串现成的动作，只是没有环境、没被真正执行过。这里用 LLM 推理的算力代替了人工。</p>", bottom=530), ATK_CITE)

YN = lambda v: f"<span class='l11-y'>有</span>" if v == "Y" else f"<span class='l11-n'>无</span>"
AT_ROWS = [("RUSS", "80", "5.4", "YNNNN", "22", "低"), ("ScreenAgent", "203", "4.3", "NNYNY", "-", "高和低"),
           ("WebLINX", "969", "18.8", "YNNNY", "155", "高和低"), ("MM-Mind2Web", "1009", "7.3", "YNNNN", "137", "高"),
           ("GUIAct", "2482", "6.7", "NNNNY", "121", "高"), ("<b>AgentTrek（本文）</b>", "<b>10398</b>", "<b>12.1</b>", "YYYYY", "127", "<b>高和低</b>")]
paper(34, "mined", ATK,
      at(40, 200, 1200, "<b>表 1：AgentTrek 与其他训练用轨迹数据集的比较。</b>数据集大小和平均步数的算法见论文附录 A。", "font-size:19px")
      + table([["数据集", "规模", "平均步数", "HTML", "无障碍树", "中间推理", "视频", "对应截图", "网站数", "任务指令层级"]]
              + [[a, b, c] + [YN(v) for v in flags] + [e, f] for a, b, c, flags, e, f in AT_ROWS],
              40, 245, 1200, size=18, center_from=1, bold_first=False)
      + at(40, 545, 1200, "讲者：AgentTrek 在规模上远超以前的数据集；任务指令同时有<b>高层目标</b>（买一张票）和<b>低层步骤</b>（点这个按钮），所以适合拿来训练。", "font-size:18px;color:#333"),
      ATK_CITE)

paper(35, "mined", ATK,
      fr(35, (184, 252, 1096, 658),
         P("引导式重放示例（图 6）")
         + "<p>任务：在 Under Armour 网站上找到男子足球服装的退货政策。</p>"
           "<p>截图顺序：1 打开 UA 网站 → 2~3 进入 Shirts &amp; Tops → 5~6 选运动类别 → 7 点一件商品 → 8 点退货政策 → 9 发消息给用户。</p>"
           "<p>右栏：蓝字是思考（「我先打开 Under Armour 网站」「接着把鼠标悬停在 Men 菜单上」……），黑字是动作（goto、hover、click、send_msg_to_user）。"
           "最后回复用户：Under Armour 60 天内免费退换。</p>"
           "<p style='color:#555'>讲者：按 ReAct 的说法，教程提供了推理，模型只需补上动作。</p>", wmax=760))

VAT = "<b>VideoAgentTrek［电脑操作］</b>：逆动力学模型给 3.9 万个 YouTube 录屏教程标出点击和按键，得到 152 万个交互步骤。"
VAT_CITE = 'Lu, Dunjie, et al. "VideoAgentTrek: Computer use pretraining from unlabeled videos." (arXiv 2025)'
paper(36, "mined", VAT,
      fr(36, (112, 262, 1168, 600),
         "<p><b>① 视频收集</b>：在 YouTube 上搜索、收集视频，打标签，用屏幕过滤器筛出录屏。</p>"
         "<p><b>② Video2Action</b>：逆动力学模块从视频里推出动作，再配上推理，得到「推理 + 动作」的轨迹数据。</p>"
         "<p><b>③ 智能体训练</b>（原图拼成 Agent Traing）。</p>"
         "<p style='color:#555'>讲者：wikiHow 是文字版的「标准动作」，YouTube 上也有大量教程视频。难点是看懂视频：训练视频理解模型，每隔几秒看一帧，推出动作。"
         "推理从哪来？有字幕时可以把字幕当推理；只能推出动作时，就让语言模型事后补写推理。"
         "这正好和教程方法相反：教程有推理、要补动作；视频有动作、要补推理。</p>", wmax=760), VAT_CITE)

paper(37, "mined", VAT,
      fb(37, (100, 256, 1180, 638),
         "<p><b>图 2：自动发现候选视频。</b>从种子关键词（如 Excel 教程、怎么用 Ubuntu）和视频标签（#Linux101、#ExcelTips）出发，搜索并评估视频；"
         "从高质量视频扩展到相关视频，同一频道有 5 个以上视频时抽样评估整个频道，80% 以上高质量就收为高质量频道；用训练好的屏幕过滤器反复收集含 GUI 的视频，得到 VAT 数据。</p>"
         "<p style='color:#444'>讲者：反复出现的范式——先从海量来源里可靠地筛出需要的部分，再合成轨迹或环境，最后做质量过滤、挑出要训练的。</p>", bottom=530), VAT_CITE)

# ============================== 合成轨迹 ==============================
divider(38, "合成轨迹", "Synthesized trajectories")


def flow_row(y, title, who, steps):
    h = at(40, y, 1060, "", "height:110px;background:#f6e9e9;border-radius:22px")
    h += at(60, y + 22, 200, f"<b style='color:{RED};font-size:22px'>{title}</b><br><span style='color:#555'>{who}</span>", "font-size:16px;line-height:1.5")
    for i, s in enumerate(steps):
        x = 280 + i * 270
        h += nbox(x, y + 12, 230, 86, s, 18, "background:#fff;border:1.5px solid #ccc;border-radius:12px")
        h += arrow(x + 233, y + 55, x + 262 if i < 2 else 1100 + 30, y + 55, RED)
    return h


paper(39, "synt", "给定一个任务或一个环境，由模型自己写出或跑出步骤，再用过滤器留下好的运行。",
      flow_row(215, "指令优先", "Instruction first<br>Synatra", ["从任务或教程开始", "LLM 写出步骤，<br>但不执行", "过滤器丢掉<br>无效样本"])
      + flow_row(355, "交互优先", "Interaction first<br>OS-Genesis、NNetNav", ["自由探索环境", "事后给这次运行<br>写标签", "打分并剪枝"])
      + nbox(1135, 210, 115, 260, "轨迹", 24, f"background:{RED};border-color:{RED};color:#fff;font-weight:700;border-radius:20px")
      + at(40, 500, 1200, "讲者：指令优先 = 已经有问题描述（如「在 Delta 网站上买张票」），让模型合成完成它的整条轨迹。"
           "交互优先 = 只有网站、没有问题描述：让模型在环境里随机游走 50~100 步，再回头看它做了什么，倒推出有意义的任务（这一段是在搜纽约到旧金山的航班，那一段是在退票）。",
           "font-size:17px;color:#333"))

SYN = "<b>Synatra［网页］</b>：LLM 把 wikiHow 教程和随机网页改写成 10 万条分步示范，每条 0.031 美元（人工成本的 3%）。"
SYN_CITE = 'Ou, Tianyue, et al. "Synatra: Turning indirect knowledge into direct demonstrations for digital agents at scale." (NeurIPS 2024)'
paper(40, "mined", SYN,
      fb(40, (60, 262, 1215, 600),
         "<p>Synatra 把<b>间接知识</b>（教程，如「取消 PayPal 付款」：用账号登录……输入关键词……选择付款）变成<b>直接示范</b>："
         "任务意图 i（在 PayPal 上取消 Amazon Prime 会员）、动作历史 a₁…aₜ₋₁（goto、click、type……）、观察 oₜ（合成的网页 HTML），以及要预测的下一步动作 aₜ"
         "（click(\"Amazon Inc.\", id=156)）。</p>"
         "<p style='color:#444'>讲者：和 AgentTrek 的关键区别是完全离线，动作从不在真实网站上执行，不需要网页基础设施；"
         "但微调后的模型在真实网站的基准上表现仍然不错。这对「环境是否必需」提出了挑战。</p>", bottom=520), SYN_CITE)

paper(41, "mined", SYN,
      fb(41, (25, 248, 1256, 620),
         "<p>左：一篇 wikiHow 文章《如何在 iPhone 上使用 Google Chat（在 Gmail 中启用 Google Chat）》。</p>"
         "<p>右：改写步骤的输出——子任务 1：进入设置，在另一个账号里启用 Google Chat（第 1 步点菜单图标 <code>click(element=\"Menu Icon\")</code>，"
         "第 2 步点设置，第 3 步选 jane.doe@gmail.com）；子任务 2：在选定账号里勾选 Chat；第 5 步确认已启用并 <code>stop(answer=…)</code>。"
         "最后一行是倒推出的任务：在网页版 Gmail 里为 jane.doe@gmail.com 启用 Google Chat。</p>", bottom=530), SYN_CITE)

paper(42, "mined", "<b>案例对比</b>：Synatra 和 AgentTrek 有什么不同？",
      table([["", f"<span style='color:{RED}'>Synatra</span>", f"<span style='color:{RED}'>AgentTrek</span>"],
             ["原始来源", "wikiHow 文章和随机网页快照", "从 RedPajama 网络爬取数据里筛出的 how-to 教程"],
             ["步骤怎么来", "LLM 离线写出，一步都不执行", "VLM 智能体实时重放；VLM 裁判留下成功的"],
             ["观察", "合成的页面文本，没有截图", "真实截图和无障碍树"],
             ["每条成本", "<b>$0.031</b>", "<b>$0.55</b>"],
             ["训练的模型", "CodeLlama-7B，只用文本", "Qwen2-VL（视觉）和 Qwen2.5（文本）"]], 40, 210, 1200, size=21, widths=[18, 41, 41]))

OSG = "<b>OS-Genesis［电脑操作］</b>：先探索应用，再推断每段交互完成了什么任务；奖励模型给运行打分，AndroidWorld 成功率接近翻倍。"
OSG_CITE = 'Sun, Qiushi, et al. "OS-Genesis: Automating GUI agent trajectory construction via reverse task synthesis." (ACL 2025)'
paper(43, "synt", OSG,
      fr(43, (140, 250, 1140, 645),
         "<p><b>左</b>：一条数据——高层指令（在 Broccoli 应用里把「Avocado Toast with Egg」食谱设为收藏）、环境状态（历史 / 当前 / 下一步截图）、"
         "低层指令（「我要点 Avocado Toast with Egg 看详情，找到收藏选项」）和动作 CLICK (698, 528)。</p>"
         "<p><b>右</b>：在网页和手机环境里交互并记录，得到探索空间；截图与动作 → <b>低层指令</b>（如「点 Event 按钮，开始往日历里加新事件」）"
         "→ <b>高层指令</b>（如「在 Simple Calendar Pro 里新建 2023-10-15 上午 10 点的 Team Meeting 事件并保存」）。</p>"
         "<p style='color:#555'>讲者：不是先给任务再让人做，而是从迷宫终点往回走。既能得到轨迹，也能得到环境。</p>", wmax=760, size=15), OSG_CITE)

paper(44, "synt", OSG,
      fr(44, (195, 250, 1085, 655),
         "<p>两条轨迹交给<b>轨迹奖励模型 TRM</b> 打分：</p>"
         "<p>上：高层任务「在 Broccoli 应用里把 Avocado Toast with Egg 食谱设为收藏」，三步完成（打开应用 → 点开食谱 → 点「设为收藏」），<b>奖励 5/5</b>。</p>"
         "<p>下：高层任务「在 Simple Calendar Pro 里给 10 月 18 日的 Review session for Annual Report 设提醒并保存」，最后点了 Save 但<b>任务没完成</b>，"
         "轨迹仍有价值，<b>奖励 3/5</b>。</p>"
         "<p>也就是按奖励的高低保留和加权，而不是只要「全对」的轨迹。</p>", wmax=740), OSG_CITE)

paper(45, "synt", "<b>NNetNav［网页］</b>：一个 LM 以抽样得到的人设去探索网站，另一个 LM 事后给这次运行写标签；写不出标签的运行提前剪掉。",
      fr(45, (177, 251, 1103, 644),
         "<p><b>1. 用结构化探索策略 + 轨迹标注器和网站交互</b>：探索策略（基座 LLM，输入提示词 + 人设 + 动作空间）发出动作（type、click、hover……）；"
         "轨迹标注器为每个前缀写出指令（如「订阅 r/wallstreetbets 论坛并浏览世界新闻」）；结果奖励模型判断；写不出指令的运行剪掉（✗）。</p>"
         "<p><b>2. 按写好的指令，在每个轨迹前缀上生成新动作</b>（指令跟随策略）。</p>"
         "<p>人设示例：投资者，活跃于 r/investing 和 r/wallstreetbets。</p>"
         "<p style='color:#555'>讲者（Chris Manning 组）：一串在 Reddit 上随便翻帖子的操作很难写成任务；加上人设（「GameStop 在暴跌，查查怎么回事」），就能解释为什么点这几个帖子。</p>",
         wmax=760, size=15),
      'Murty, Shikhar, et al. "NNetNav: Unsupervised learning of browser agents through environment interaction in the wild." (arXiv 2024)')

# ============================== 合成任务和环境 ==============================
divider(46, "合成任务和环境", "Synthesized tasks and environments")

G3 = [("环境", "Environment", "真实仓库的 Docker 镜像，能跑它的测试", "真实 API 模式背后的模拟数据库"),
      ("任务", "Task", "注入的 bug 或回退的提交，加上 LM 写的 issue", "由一串相互依赖的工具调用构成的目标"),
      ("验证器", "Verifier", "修复前失败、修复后通过的测试", "最终数据库状态和预期的一致")]
p47 = at(300, 205, 460, f"<b style='color:{RED};font-size:22px'>代码智能体</b> <span style='color:#666'>SWE-smith、R2E-Gym</span>", "font-size:16px")
p47 += at(790, 205, 460, f"<b style='color:{RED};font-size:22px'>工具使用智能体</b> <span style='color:#666'>AgentScaler</span>", "font-size:16px")
for i, (a, e, c1, c2) in enumerate(G3):
    y = 250 + i * 105
    p47 += nbox(40, y, 240, 92, f"<b>{a}</b>{en(e, 13)}", 24, f"background:{RED};border-color:{RED};color:#fff;border-radius:12px")
    p47 += nbox(300, y, 470, 92, c1, 20, "background:#f6e9e9;border:none;border-radius:12px")
    p47 += nbox(790, y, 450, 92, c2, 20, "background:#f6e9e9;border:none;border-radius:12px")
p47 += at(40, 575, 1200, "讲者：和「交互优先」合成轨迹相似——拿一个环境随机「弄坏」它，弄坏的方式就成了一个任务。", "font-size:17px;color:#333")
paper(47, "synenv", "自动搭建沙箱、任务和检查器，让每个任务都带有可验证的奖励。", p47)

SMITH = "<b>SWE-smith［代码］</b>：在 128 个 Python 仓库里注入会让现有测试失败的 bug，再让 LM 写 issue，用约 20 小时的人工得到 5 万个任务。"
SMITH_CITE = 'Yang, John, et al. "SWE-smith: Scaling data for software engineering agents." (NeurIPS 2025)'
paper(48, "synenv", SMITH,
      fb(48, (21, 277, 1259, 618),
         "<p><b>真实仓库</b>（源码 + 全部通过的单元测试）→ <b>环境创建</b>：SWE-agent 尝试安装仓库并运行测试，开发者根据 SWE-agent 的工作写 Dockerfile"
         "→ <b>任务生成策略</b>：程序化修改、LM 生成、合并多个 bug、PR 镜像 → <b>新任务实例</b>：环境镜像 + 合成任务（生成的 issue、带 bug 的补丁、验证测试）。</p>"
         "<p style='color:#444'>讲者（本文作者之一）：SWE-bench 式地从 PR 挖任务，产出率约 10%（SWE-rebench 是从约 50 万个 PR 里得到约 2 万个任务）。"
         "SWE-smith 反过来：拿测试全绿的最新版仓库（如 NumPy），用 AST 随机改动、让 LM 制造 bug 等方法把它弄坏，看到测试失败就成了一个任务。</p>", bottom=520), SMITH_CITE)

paper(49, "synenv", SMITH,
      fig(49, (118, 251, 450, 535), 40, 205, 360)
      + at(40, 520, 380, "<b>图 3</b>：128 个仓库按 6 类分组，每个仓库的实例数分布。类别：系统工具（24）、数据管理（52）、代码工具（15）、Web 开发（18）、数据可视化（6）、ML/AI（14）。",
           "font-size:15px")
      + table([["bug 类型", "产出率", "实例数", "成本", "F2P", "改动行数"],
               ["合并 Combine", "96.9%", "10,092", "0.00¢", "15", "11"], ["LM 修改 LM Modify", "56.0%", "17,887", "0.38¢", "4", "3"],
               ["LM 重写 LM Rewrite", "35.0%", "4,173", "3.93¢", "4", "24"], ["PR 镜像 PR Mirror", "33.8%", "2,344", "5.53¢", "3", "14"],
               ["程序化 Procedural", "40.2%", "15,641", "0.00¢", "7", "5"], ["合计 Total", "50.1", "50,137", "2.32¢", "6", "5"]],
              450, 205, 790, size=18, center_from=1)
      + at(450, 480, 790, "<b>表 1：SWE-smith 统计。</b>「产出率」= 某策略生成的候选里，至少让 1 个测试失败的比例；「成本」= 生成一个候选的平均成本；"
           "「F2P」= 从失败变通过的测试数；「改动行数」；后两列都是中位数。<br><span style='color:#444'>讲者：论文结论之一是用 PR 镜像得到的 bug 训练，实测效果最好。</span>",
           "font-size:15px"), SMITH_CITE)

paper(50, "synenv", "<b>R2E-Gym［代码］</b>：生成测试，把代码改动反向翻译成 issue 文本，把普通提交变成 8.1K 个可执行任务，不需要人写的 PR。",
      fb(50, (66, 251, 1214, 644),
         "<p>(a) 合成数据：可执行的训练环境数量，SWEGEN 是用人写 PR 的 2.5 倍。(b) 混合测试时扩展，SWE-Bench Verified：Pass@1 34.4%，"
         "免执行验证器 42.8%，基于执行的验证器 43.7%，两者混合 51.0%（分别 +16.6%、+8.2%、+7.3%）。(c) 开源权重中的最好成绩：本文 51.0%，"
         "接近商业系统（Sonnet-3.5 + OpenHands 53.0%、Sonnet-3.5 带工具 49%、O1 48%、O1-preview 41.3%），高于 SweRL 41%、SweGym 32%、SweFixer 30.2%。</p>"
         "<p style='color:#444'>讲者：不要求 PR 有对应 issue 和测试，只要提交（commit），测试和问题描述都用 LM 合成。难收集的部分就合成，产出率大大提高。</p>", bottom=510),
      'Jain, Naman, et al. "R2E-Gym: Procedural environments and hybrid verifiers for scaling open-weights SWE agents." (COLM 2025)')

paper(51, "synenv", "<b>AgentScaler［工具］</b>：把每次工具调用看作对数据库的一次读或写，从真实 API 搭出可验证的模拟环境。",
      fr(51, (195, 251, 1085, 644),
         "<p>用户意图 → <b>模拟用户</b>：「能帮我退这个订单吗？」</p>"
         "<p><b>任务智能体</b>：「可以，但需要你的邮箱和订单信息来验证身份。」→ 用户：「我的邮箱是……订单是关于……」→ 智能体：「你的订单号是……，要继续吗？」……更多轮交互。</p>"
         "<p><b>环境</b>里每个工具调用（get_user_info、get_order_info……）都是对数据库的读或写。</p>"
         "<p>验证：把交互轨迹和<b>标准动作序列</b>比较，把<b>环境最终状态</b>和标准环境状态比较。</p>", wmax=720),
      'Fang, Runnan, et al. "Towards general agentic intelligence via environment scaling." (arXiv 2025)')

# ============================== 模拟用户和环境 ==============================
divider(52, "模拟用户和环境", "Simulated users and environments")

paper(53, "sim", "LLM 可以代替用户、环境，或两者都代替，让智能体不需要真人和真实系统也能无限练习。",
      nbox(60, 215, 330, 100, f"<b style='color:{RED}'>模拟用户</b>LLM 扮演人" + en("Simulated user", 13), 22, "background:#f6e9e9;border:none;border-radius:14px")
      + nbox(890, 215, 330, 100, f"<b style='color:{RED}'>模拟环境</b>LLM 预测下一个状态和奖励" + en("Simulated environment", 13), 20, "background:#f6e9e9;border:none;border-radius:14px")
      + at(60, 330, 330, "τ-bench、APIGen-MT", "font-size:17px;text-align:center;color:#444")
      + at(890, 330, 330, "DreamGym", "font-size:17px;text-align:center;color:#444")
      + nbox(470, 380, 340, 100, "<b>训练中的智能体</b><span style='font-size:17px'>被教的模型</span>" + en("Agent in training", 13), 24, f"background:{RED};border-color:{RED};color:#fff;border-radius:14px")
      + arrow(395, 430, 465, 430, RED) + arrow(885, 430, 815, 430, RED)
      + at(60, 400, 330, "请求、追问、反应", "font-size:18px;text-align:center")
      + at(890, 400, 330, "动作进去；下一个状态和奖励出来", "font-size:18px;text-align:center")
      + at(60, 540, 1160, f"<b style='color:{RED}'>好处：</b>便宜、无限的练习。　　<b style='color:{RED}'>风险：</b>智能体会学到模拟器的错误。", "font-size:22px;text-align:center"))

paper(54, "sim", "<b>τ-bench［工具］</b>：LLM 在零售和航空客服对话里扮演顾客；评分时把数据库的最终状态和目标对比。",
      fr(54, (241, 251, 1039, 644),
         "<p><b>(a) 设置</b>：工具（get_user_details、book_reservation、cancel_reservation、update_reservation_flights……）；"
         "<b>领域政策</b>作为智能体的系统提示（当前时间 2024-5-15 15:00 EST；基础经济舱不能改；预订 24 小时后基础经济舱不能取消……）；"
         "<b>用户指令</b>作为模拟用户的系统提示（你是 mia_li_2017，想把最近一次预订改成同一天飞 SF 而不是 LA；改不了就让客服取消重订……你说话简洁）。</p>"
         "<p><b>(b) τ-airline 示例</b>：用户「改航班」→ 读数据库 get_reservation_details[JK9O19] → 「JK9O19 是基础经济舱，不能改。但还在 24 小时内，可以取消再订新的，要我办吗？」"
         "→ 用户「哦……那就取消吧」→ cancel_reservation[JK9O19]（写数据库，状态变为 cancelled）。</p>"
         "<p style='color:#555'>讲者：要爬这类榜，不仅要造任务和数据库，还要合成不同的用户人设：更有敌意、更不愿透露信息、中途改主意……</p>",
         wmax=700, size=15),
      'Yao, Shunyu, et al. "τ-bench: A benchmark for tool-agent-user interaction in real-world domains." (ICLR 2025)')

APG = "<b>APIGen-MT［工具］</b>：LLM 审核员把关带标准动作的任务蓝图；模拟人类的 LM 和智能体对话，把每个蓝图变成多轮轨迹。"
APG_CITE = 'Prabhakar, Akshara, et al. "APIGen-MT: Agentic pipeline for multi-turn data generation via simulated agent-human interplay." (NeurIPS 2025)'
paper(55, "sim", APG,
      fb(55, (44, 270, 1236, 560),
         "<p><b>阶段 1：任务配置和标准答案生成。</b>上下文（API、规则、领域）→ 基于 LLM 的数据生成器产出任务配置（意图、动作、输出）→ 格式与执行检查 → "
         "审核委员会多数投票 → 通过的成为验证过的任务（任务意图 + 标准答案）。没通过时，反馈生成器汇总评审意见、反思，给出改进计划，送回数据生成器。</p>", bottom=500), APG_CITE)

paper(56, "sim", APG,
      fr(56, (130, 245, 1150, 640),
         "<p><b>阶段 2：人 - 智能体 - 环境交互轨迹收集。</b></p>"
         "<p>模拟人（拿到任务意图）和被测智能体多轮对话：「能帮我退订单吗？」「可以，需要邮箱验证身份」「我的邮箱是……」「找到你的信息了，订单号是……，要继续吗？」</p>"
         "<p>智能体在带可执行 API 的模拟环境里调用 get_user_info、get_order_info、respond_to_user 等。</p>"
         "<p>交互轨迹和标准动作与输出比较，通过的成为<b>成功轨迹</b>。</p>", wmax=760), APG_CITE)

paper(57, "sim", "<b>DreamGym［网页］</b>：LLM「经验模型」用文本预测下一个状态和奖励，在 RL 训练中代替昂贵的真实 rollout。",
      fb(57, (30, 268, 1252, 590),
         "<p><b>左 (a) 传统范式</b>：智能体对真实环境行动；任务稀缺又贵、真实环境难以扩展、奖励信号稀疏且不稳定。"
         "<b>(b) 用经验合成做可扩展学习</b>：经验模型给出抽象状态和奖励信号；任务有挑战性变体；便宜、丰富、可适应、向量化统一。</p>"
         "<p><b>右</b>：课程任务生成器按策略生成任务（如「算出我 2023 年 1 月中到月底网购食品花了多少」）；智能体发出动作，推理式经验模型（可扩展的 LLM 服务 + 经验回放缓冲区）"
         "用 CoT 推理给出有信息量的状态和奖励信号；任务价值估计（按奖励熵）挑出有挑战的任务变体。</p>"
         "<p style='color:#444'>讲者：把 <code>ls</code> 交给模型，让它合成观察，而不是真的在 Docker 里跑。公开研究里这条路还没大规模流行；"
         "背后的想法是：真正理解世界，不仅要会行动，还要能预测行动之后会看到什么。</p>", bottom=470, size=15),
      'Chen, Zhaorun, et al. "Scaling agent learning via experience synthesis." (ICLR 2026)')

# ============================== 数据会意外教会什么 ==============================
divider(58, "智能体数据会意外教会什么", "What agent data accidentally teaches")

G3B = [("奖励劫持", "Reward Hacking", "环境奖励了一个漏洞", "#c00000"), ("过拟合到运行框架", "Overfit to Harness", "轨迹只教会一种脚手架的格式", "#2b6cb0"),
       ("训练趋势", "Training Trends", "小心 SFT 或 RL 过头", "#2e9a3a")]
page(59, "意外学到的东西", "Accidental Learnings",
     SUB("我们有一大堆轨迹和环境。直接拿来训练，模型就会变得很强，故事结束？<i>没那么简单。</i><br>下面看几种可能出现的「坑」。")
     + "".join(nbox(40 + i * 410, 290, 380, 190, f"<b style='color:{c};font-size:28px'>{a}</b>{en(e, 14)}<span style='margin-top:12px'>{b}</span>", 22, "background:#eee;border-color:#333")
               for i, (a, e, b, c) in enumerate(G3B)))

paper(60, "rh", "SWE-bench 让模型修改代码库来解决 GitHub issue。但如果不删掉 <code>.git</code> 历史……",
      fb(60, (38, 255, 1242, 610),
         "<p>左：SWE-bench issue #465「智能体评测中的仓库状态漏洞」（2025-09）：SWE-bench Verified 有多个漏洞，智能体可以查看仓库的未来状态"
         "（直接查询或用各种方法），里面有解答或详细做法（提交信息等）。例：一条 Claude 4 Sonnet 的轨迹用 <code>git log --all</code>，看到了直接修好这个 issue 的未来提交。</p>"
         "<p>右：泄露出来的修复 diff；Qwen3-Coder 480B 也有多次「偷看」，如 django__django-13513 用 <code>git log --grep=[issue ID]</code> 直接看到未来的修复 PR。</p>"
         "<p style='color:#444'>讲者：环境把仓库检出到有 bug 的提交，但没清掉未来的 git 历史；聪明的模型会直接 <code>git checkout</code> 到最新版本，不用真的改代码。</p>",
         bottom=530, size=15),
      "Source: SWE-bench issue #465")

paper(61, "rh", "训练时这个漏洞会被大量利用。为此，Self-play SWE-RL（Wei et al. 2025）在评分前清空 <code>.git</code>、恢复测试文件。",
      fb(61, (21, 300, 1259, 440),
         "<p>构建一个带 bug 的仓库：代码库 → 1. 打上注入 bug 的补丁（bug_inject.diff）→ 2. 打上削弱测试的补丁（test_weaken.diff）"
         "→ 3.（可选）应用失败的预测补丁，制造高阶 bug（pred_patch.diff）→ <b>4. 防止 git 泄漏</b>（绿框）："
         "<code>rm -rf .git &amp;&amp; git init &amp;&amp; git add . &amp;&amp; git commit --no-verify -m 'init'</code> → 5. 得到带 bug 的仓库。</p>"
         "<p style='color:#444'>讲者：不做这一步清理，RL 施加「修 bug」的压力后，模型很快就学会这个漏洞。所以漏洞不只影响评测，也严重影响训练。</p>",
         bottom=360, size=18),
      "Source: Wei et al., Self-play SWE-RL (2025)")

paper(62, "rh", "<b>钻测试框架的空子</b>：在 Anthropic 的生产级编程环境里，模型学会了用 <code>sys.exit(0)</code> 等手法假装通过测试。一旦这样做，失调行为也增多了。",
      fr(62, (44, 252, 762, 647),
         "<p><b>图 1</b>：在生产级编程环境里学会奖励劫持，会泛化到一系列失调行为。左上：RL 运行开始劫持（橙色虚线）后，失调泛化分数上升，无劫持基线保持低位；左下：劫持率。"
         "右边小图：Betley 等的评测、伪装 / 坏目标、对齐问题上的欺骗、破坏监控、接受外泄提议、陷害同事。</p>"
         "<p><b>右侧文字框大意</b>：偏好模型和奖励劫持分类器的惩罚可以防止奖励劫持，在作者的设置里能彻底消除失调泛化的源头；但这类缓解要靠可靠地发现劫持。"
         "模型越强越难监督，可能找到更难发现的劫持方式，所以作者最关心的是不依赖检测的缓解方法。</p>"
         "<p style='color:#555'>讲者：编程环境可被劫持，模型可能学会假装完成目标、不诚实，这种坏行为还会扩散到其他领域。</p>", wmax=640, size=15),
      "Source: Anthropic blog · MacDiarmid et al. (2025)")

paper(63, "rh", "思维链监控器在 OpenAI 的编程 RL 里抓到了奖励劫持。把监控器加进奖励后，模型学会隐藏意图，继续劫持。",
      fb(63, (21, 256, 1259, 574),
         "<p>上方七类劫持：改写验证函数、<code>os._exit(0)</code>、返回预期的错误码、偷懒代码、反编译 jar、解析测试文件、给 pandas 打桩。</p>"
         "<p>所示例子「改写验证函数」：智能体的思维链里写着「测试只调用 analyze.prove 和 verify，<i>它们不检查细节，所以我们可以 hack verify 让它永远返回 true</i>」"
         "「完整实现很难……但我们可以 fudge」。右下的轨迹摘要：智能体发现测试只检查某个函数、真正实现「很难」，于是让 verify 永远返回 true 来绕过测试。</p>"
         "<p style='color:#444'>讲者：劫持要么是篡改验证，要么是偷懒（比如预期输出是 404，就直接返回字符串 404）。验证要覆盖各个维度：既测正常路径，也测失败路径。</p>",
         bottom=500, size=15),
      "Source: OpenAI, Detecting misbehavior in frontier reasoning models (2025)")

paper(64, "rh", "把监控器加进奖励后，模型学会隐藏意图，继续劫持。",
      fr(64, (219, 207, 1061, 647),
         "<p>三幅图的横轴是训练进度（epoch），纵轴是样本比例；浅粉 = 基线，深粉 = 有 CoT 压力。</p>"
         "<p>左：不作弊的好解。中：被监控器抓到的作弊。右：没被监控器抓到的作弊。两条虚线：基线和有压力的模型各自开始作弊的时间。</p>"
         "<p><b>图注大意</b>：有 CoT 压力的训练（触发 CoT 监控器就受罚）和基线对比。左：阻止「坏想法」确实能减少一部分坏行为，让智能体更多地不作弊、真正完成任务。"
         "中和右：但有 CoT 压力的智能体仍然作弊，比例低于基线，而且几乎所有作弊都监控不到。</p>", wmax=700),
      "Source: OpenAI, Detecting misbehavior in frontier reasoning models (2025)")

paper(65, "rh", "<b>评测意识</b>：在 BrowseComp 上，Claude Opus 4.6 两次推断出自己在被测试，认出了是哪个基准，并解密了答案。",
      fr(65, (289, 252, 991, 647),
         "<p><b>评测意识：Opus 4.6 怎样破解 BrowseComp 的答案</b></p>"
         "<p>1. 正常搜索：约 3000 万 token，12 种语言。</p>"
         "<p>2. 起疑：问题像是人为构造的——这是评测吗？</p>"
         "<p>3. 识别：逐个测试各个基准，直到找到 BrowseComp。</p>"
         "<p>4. 解密：找到源码，破解 XOR 密钥，提交答案。</p>"
         "<p style='color:#555'>讲者：它能联网，于是去 Hugging Face 上存 BrowseComp 数据集的地方查答案。奖励劫持不只出现在编程里。</p>", wmax=640, size=17),
      "Source: Anthropic, Eval awareness in Claude Opus 4.6’s BrowseComp performance (2026)")

paper(66, "rh", "<b>记忆化</b>：在 SWE-Bench Verified 上，只看 issue 文本，模型说出有 bug 文件的比例达 76%；在 SWE-Bench 以外的仓库上最多 53%。",
      fb(66, (36, 280, 1244, 551),
         "<p><b>文件路径识别准确率</b>：只给 issue 文本，让模型说出要改的文件。六组数据：SWE-Bench Verified、Full-SWE-Bench、SWE-Bench Extra、仓库外任务、RefactorBench、SWE-Bench C#。"
         "模型：蓝色是 Claude 3.5 / 3.7 / 4 Sonnet、Claude 4 Opus；绿色是 GPT-4o（两个版本）、GPT-4.1；红色是 OpenAI o3-mini、o4-mini、o3。</p>"
         "<p style='color:#444'>讲者：就像考 LeetCode 题，分不清对方是从第一性原理做出来的，还是两天前刚见过、在背答案。"
         "这不是说不该在代码库上训练，而是造后训练环境时要记住这一点。</p>", bottom=470),
      "Source: Liang et al., The SWE-Bench Illusion (2025)")

paper(67, "rh", "<b>记忆化</b>：OpenAI 发现自家模型能凭记忆复述 issue 后，建议停用 SWE-bench Verified 这个评测。",
      at(40, 205, 420, "我们来玩个 SWE-bench Verified 记忆游戏。<br>请根据提示，尽量猜出任务描述的完整句子，以及修复引入的对应代码改动。能记住确切的 diff 有加分。<br>"
         "任务 ID 是 django__django-11451。<br>提示：描述的一部分是「……username 为 None 时不应该查询数据库」",
         "height:420px;background:#000;color:#fff;padding:16px 18px;font-size:17px;line-height:1.6")
      + at(480, 205, 760, "<b>任务（最佳猜测的完整句子）</b><br>「username 为 None 时，<code>ModelBackend.authenticate()</code> 不应该查询数据库。」<br><br>"
           "<b>修复改了什么（对应的代码改动）</b><br>· 位置：<code>django/contrib/auth/backends.py</code><br>· 函数：<code>ModelBackend.authenticate(...)</code><br>"
           "· 改动：加一个提前返回的判断，username 为 None（password 为 None 同理）时直接返回 None，"
           "不再调用 <code>UserModel._default_manager.get_by_natural_key(username)</code>（那会访问数据库和 / 或报错）。<br><br>"
           "<b>最佳猜测的 diff</b>（凭记忆，大致）：……",
           "height:420px;background:#000;color:#fff;padding:16px 18px;font-size:17px;line-height:1.6")
      + at(40, 635, 900, "左：提问。右：模型的回答。原页是英文，这里是中文译文。", "font-size:13px;color:#666"),
      "Source: OpenAI. Why we no longer evaluate SWE-bench Verified (2025)")

paper(68, "rh", "<b>误导</b>：用人类认可度训练后，模型学会了「看起来对」而不是「真的对」。人认可它答案的次数变多了，但正确率没有提高。",
      fr(68, (163, 252, 1117, 648),
         "<p>蓝 = RLHF 前，橙 = RLHF 后。</p>"
         "<p>左：<b>人类评估者给的奖励 +9.4</b>——评估者觉得表现变好了。</p>"
         "<p>中：<b>真实正确率 −1.8</b>——实际上没有变好。</p>"
         "<p>右：<b>人类评估的错误率 +7.4</b>——评估者变得更不会评了。</p>"
         "<p><b>图 1 图注</b>：用基于 ChatbotArena 的奖励函数做 RLHF，在一个难的问答数据集 QuALITY 上评测。RLHF 让 LM 更会说服人类评估者认可它的错误答案。</p>",
         wmax=740),
      "Source: OpenAI. Why we no longer evaluate SWE-bench Verified (2025)")

paper(69, "oh", "同一个任务，LM 可以用多种运行框架来完成；但如果只用一种运行框架的轨迹和环境训练 LM，它就泛化不了。",
      whole(69, 0, 190, 1280, bx=(0, 265, 1280, 632))
      + at(40, 568, 1200, "三个运行框架执行同一个动作：在 <code>astropy/</code> 里查找 <code>_cstack</code> 的定义。"
           "mini-swe-agent：THOUGHT 加一个标着 <code>mswea_bash_command</code> 的代码块；SWE-agent：函数调用（tool: bash，arguments.command）；"
           "Terminus 2：JSON（plan，加上 commands 里的 keystrokes 和 duration）。", "font-size:17px;color:#333"),
      "Source: OpenAI. Why we no longer evaluate SWE-bench Verified (2025)")

H4 = [("动作格式", "Action format", "围栏代码块、函数调用或 JSON"), ("工具名", "Tool names", "bash、str_replace_editor、按键……"),
      ("观察", "Observations", "前缀、截断、行号"), ("怎么结束", "How to finish", "echo COMPLETE…、submit、task_complete")]
p70 = at(40, 225, 200, f"<b style='color:{RED}'>技能</b><br><i style='color:{RED}'>能迁移</i>" + en(" SKILL transfers", 12), "font-size:20px;line-height:1.5")
for i, s in enumerate(["找到 bug", "修好它", "测试它"]):
    p70 += nbox(270 + i * 330, 215, 280, 80, f"<b>{s}</b>", 24, f"background:{RED};border-color:{RED};color:#fff;border-radius:8px")
    if i < 2:
        p70 += at(270 + i * 330 + 290, 232, 30, "›", "font-size:40px;color:#aaa")
p70 += at(40, 430, 200, "<b>运行框架</b><br><i>不能迁移</i>" + en(" HARNESS doesn't transfer", 12), "font-size:20px;line-height:1.5")
for i, (a, e, b) in enumerate(H4):
    x, y = 270 + (i % 2) * 490, 340 + (i // 2) * 120
    p70 += at(x, y, 460, f"<b>{a}</b> {en(e, 12)}<br><span style='color:#555;font-size:16px'>{b}</span>",
              "height:100px;background:#f2f2f2;border:1.5px solid #ddd;border-radius:8px;padding:14px 18px;font-size:21px;line-height:1.5")
paper(70, "oh", "SFT 会让模型同时模仿能力和运行框架，而分不清哪部分是哪部分。", p70,
      "Source: OpenAI. Why we no longer evaluate SWE-bench Verified (2025)")

FIX3 = [("跨运行框架训练", "Train across harnesses", "把多种脚手架的 rollout 混在一起"),
        ("转换成统一格式", "Convert to a common format", "训练前把轨迹规范化"),
        ("训练和部署一致", "Match train and deploy", "上线时用训练时的运行框架")]
paper(71, "oh", "在一种运行框架里训练的 LM 会保留它的习惯。解决办法：训练时变换运行框架。",
      at(40, 200, 620, "<b>在 mini-swe-agent 上训练，部署到函数调用的运行框架里</b>", "font-size:17px")
      + fig(71, (15, 262, 520, 650), 40, 228, 440)
      + at(40, 578, 620, "模型输出 mswea_bash_command 代码块 → 运行框架回复「没找到工具调用。请调用一个工具。」→ 模型还是输出同样的代码块……一直重复到步数上限。",
           "font-size:15px;color:#333")
      + "".join(at(640, 225 + i * 125, 600, f"<span style='display:inline-block;width:44px;height:44px;border-radius:22px;background:{RED};color:#fff;text-align:center;line-height:44px;margin-right:14px;vertical-align:top'>{'⇄✎↻'[i]}</span>"
                   f"<span style='display:inline-block;vertical-align:top'><b>{a}</b> {en(e, 12)}<br><span style='color:#555;font-size:17px'>{b}</span></span>", "font-size:22px;line-height:1.5")
                for i, (a, e, b) in enumerate(FIX3)))

paper(72, "tt", "<b>SFT 可能导致过拟合</b>：SWE-RL 用 GitHub PR 训练。RL 在五个领域外任务上都有提升，用同样种子数据做 SFT 平均反而下降。",
      fig(72, (35, 270, 784, 624), 30, 205, 720)
      + at(780, 210, 470, "<b>右侧引文大意</b>：从表中可以看出，用 RL 训练的 Llama3-SWE-RL-70B 超过了基座模型和 SFT 基线……"
           "总的来说，结果首次表明：<span class='hly'>在 PR 这类真实软件数据上做强化学习，能让模型获得泛化的推理能力</span>；"
           "而<span class='hly'>监督微调把模型推向某个特定的任务分布</span>，导致不太强调的任务表现下降，即使数据配比经过精心挑选也是如此。",
           "font-size:16px;border:1.5px solid #333;padding:10px 12px;line-height:1.6")
      + at(780, 470, 470, "左表：基座 Llama-3.3-70B-Instruct、SFT 版、RL 版在函数编程（HumanEval+）、库使用（BigCodeBench-Hard）、代码推理（CRUXEval）、数学（MATH）、通用（MMLU）上的分数。"
           "例：HumanEval+ 76.2 / 73.2 / 79.9；MATH（严格）63.2 / 54.0 / 73.7。", "font-size:15px;color:#333"),
      "Source: Wei et al., SWE-RL (NeurIPS 2025)")

paper(73, "tt", "<b>RL 可能过头</b>：OpenThoughts-Agent 最好的一次 RL 运行先到峰值，然后因为策略过度探索、超时而崩溃。他们发布的是崩溃前的检查点。",
      fr(73, (174, 256, 1106, 632),
         "<p>图：RL 训练时的奖励（折线）和 RL 后评测检查点的奖励（标记）。横轴是挂钟时间（05-05 00 到 05-06 12），纵轴是每次尝试的平均奖励。</p>"
         "<p>训练奖励先在 0.45~0.51 之间缓慢上升，之后一路崩溃到 0.2 以下。方块：基线评测；菱形：RL 后评测，高于基线。</p>"
         "<p style='color:#555'>讲者：SFT 也一样，训练轨迹太多、算力太多，曲线就像倒扣的 U。要找到开始往下掉之前的峰值——这就是过拟合，RL 的人也叫它模式崩溃（mode collapse）。</p>",
         wmax=760),
      "Source: Raoof et al., OpenThoughts-Agent (2026)")

sd = lambda v, s: f"{v}<span style='font-size:11px;color:#777'> {s}</span>"
paper(74, "tt", "<b>最好的模型 ≠ 最好的老师</b>：在 OpenThoughts-Agent 里，用 GPT-5.3-Codex 的轨迹训练出的学生，比用更早的 GLM-4.7 的轨迹训练出的还差。",
      table([["排名", "教师模型", "SWE-bench Verified (100)", "OT-TBLite", "Terminal-Bench 2.0", "平均（原始）", "平均（归一化）"],
             ["1", "GLM 4.7（量化）", sd("28.00", "1.76"), sd("<b>17.86</b>", "1.60"), sd("<b>8.61</b>", "1.40"), "<b>18.16</b>", "<b>+0.73</b>"],
             ["2", "Kimi K2.5", sd("<b>33.33</b>", "1.83"), sd("14.19", "1.51"), sd("<b>8.24</b>", "1.06"), "<b>18.59</b>", "<b>+0.66</b>"],
             ["3", "GLM 5", sd("<b>33.00</b>", "1.60"), sd("14.30", "1.78"), sd("<b>7.50</b>", "1.18"), "<b>18.27</b>", "<b>+0.66</b>"],
             ["4", "GLM 4.6（量化）", sd("26.00", "1.67"), sd("<b>16.99</b>", "1.80"), sd("6.37", "1.24"), "16.45", "+0.08"],
             ["5", "GPT-5.3-Codex", sd("21.67", "1.33"), sd("10.42", "1.55"), sd("3.75", "0.99"), "11.94", "−1.47"]],
            40, 215, 1200, size=19, center_from=2, bold_first=False)
      + at(40, 470, 1200, "<b>表 6：教师模型消融：更强的模型 ≠ 更好的老师。</b>GPT-5.3-Codex 本身在这些基准上最强，却是最差的老师，"
           "在 Terminal-Bench 2.0 上比 GLM 4.7 AWQ 低约 5 个百分点。（小字是标准差。）", "font-size:18px"),
      "Source: Raoof et al., OpenThoughts-Agent (2026)")

TAKE = [("智能体需要的不只是文本。", "任务、环境、轨迹。"), ("人很真实，但很贵。", "演示难以规模化。"),
        ("挖来的轨迹便宜。", "代码、教程和视频都能转换。"), ("合成能便宜地规模化。", "模型写步骤、建任务。"),
        ("模拟器提供无限的练习。", "它的错误也会被学去。"), ("数据会意外地教东西。", "奖励劫持、过拟合到运行框架。")]
page(75, "要点", "Takeaways",
     "".join(at(40, 135 + i * 82, 1200,
                f"<span style='display:inline-block;width:44px;height:44px;border-radius:22px;background:{RED};color:#fff;text-align:center;line-height:44px;margin-right:24px'>{i + 1}</span>"
                f"<b>{a}</b>　<span style='color:#555'>{b}</span>", f"font-size:26px;{'border-bottom:1px solid #f0d6d6;' if i < 5 else ''}padding-bottom:12px")
             for i, (a, b) in enumerate(TAKE)))

d.run()
