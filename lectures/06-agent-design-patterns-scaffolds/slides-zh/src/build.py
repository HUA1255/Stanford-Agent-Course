"""CS329Z Lecture 06 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 06 · 智能体设计模式与脚手架")
crop, fig, page = d.crop, d.fig, d.page

BOTTOM = 650  # 图片底边不超过这里（下面是来源行和左下角译制标记）

# 本讲自己的样式：类名加前缀 l6-，不和共享库的绝对定位类重名
CSS = """
.l6-nd { position:absolute; display:flex; align-items:center; justify-content:center; text-align:center;
  font-size:19px; line-height:1.25; border:2px solid; }
.l6-io { background:#fdeee8; border-color:#f0c4b4; color:#c0573a; border-radius:28px; }
.l6-llm { background:#eef5e4; border-color:#c4dcaa; color:#4f8a22; border-radius:4px; }
.l6-agg { background:#f1effb; border-color:#c9c3ea; color:#5b4fc0; border-radius:4px; }
.l6-pipe { background:#eef0fb; border-color:#9aa3d8; color:#222; border-radius:4px; font-size:17px; }
.l6-lab { position:absolute; font-size:16px; color:#555; text-align:center; line-height:1.25; }
.l6-tab { position:absolute; border-collapse:collapse; }
.l6-tab th, .l6-tab td { border:1px solid #888; padding:6px 10px; font-size:18px; line-height:1.35; text-align:center; }
.l6-tab th { background:#d9d9d9; }
.l6-ins { position:absolute; background:#4dbcf5; border:3px solid #0b4f8a; border-radius:14px; padding:14px 16px;
  font-size:23px; line-height:1.4; }
.l6-mono td { font-family:"SF Mono", Menlo, monospace; }
.l6-dark { background:#22272e; color:#ddd; }
.l6-dark td { border:1px solid #444 !important; text-align:left !important; font-size:18px !important; }
.l6-ov { position:absolute; background:#fff; color:#e5261b; text-align:center; white-space:nowrap; line-height:1.2; }
"""


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def nd(x, y, w, h, label, kind="llm", size=None):
    st = f"font-size:{size}px;" if size else ""
    return f'<div class="l6-nd l6-{kind}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}"><div>{label}</div></div>'


def lab(x, y, w, text, style=""):
    return f'<div class="l6-lab" style="left:{x}px;top:{y}px;width:{w}px;{style}">{text}</div>'


def svg(paths, color="#888"):
    """paths：[(SVG path d, 是否虚线), …]，都带箭头。"""
    s = ('<svg class="abs" style="left:0;top:0" width="1280" height="720"><defs>'
         f'<marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8" fill="none" stroke="{color}" stroke-width="1.6"/></marker>'
         '</defs>')
    for dd, dash in paths:
        da = 'stroke-dasharray="6 5"' if dash else ""
        s += f'<path d="{dd}" fill="none" stroke="{color}" stroke-width="2" {da} marker-end="url(#ah)"/>'
    return s + "</svg>"


def ov(x, y, w, text, size=22, style=""):
    """白底红字，盖住原图上的英文红字标注。"""
    return f'<div class="l6-ov" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;padding:2px 0 8px;{style}">{text}</div>'


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=120, wmax=860, x=30, size=17, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y + 5, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, bx, notes, y=120, w=1150, size=17, x=None):
    """上图下注（图水平居中）。"""
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    h = int(w * bh / bw)
    x = (1280 - w) // 2 if x is None else x
    return fig(n, bx, x, y, w) + at(50, y + h + 12, 1180, notes, f"font-size:{size}px")


def P(t):
    return f'<p class="h">{t}</p>'


def credit(url):
    return src_line("图片来源：" + url)


def bigtitle(zh, en_title, y=250, size=54):
    return at(60, y, 1160, zh + "<br>" + en(en_title, 26), f"font-size:{size}px;font-weight:700;text-align:center;line-height:1.35")


TABS = [("工作流与智能体", "Workflows vs Agents"), ("工作流设计", "Workflow Designs"), ("推理设计", "Reasoning Designs"),
        ("上下文设计", "Context Designs"), ("案例研究", "Case Study")]


def divider(n, zh, en_title, active):
    """大节分隔页：大标题 + 底部五段进度条（当前节红色；active=None 表示全黑）。"""
    bar = ""
    for i, (a, b) in enumerate(TABS):
        x = 60 + i * 236
        c = "var(--accent)" if i == active else "#111"
        bar += box(x, 560, 220, 0, f"border-top:5px solid {c}")
        bar += at(x, 574, 220, a + "<br>" + en(b, 14), "font-size:18px;text-align:center;line-height:1.35")
    page(n, "", "", bigtitle(zh, en_title, 230) + bar)


def section(n, zh, en_title, sub=None, sub_en=None):
    """小节标题页：左对齐大标题 + 一行「核心洞见」副标题（贴近原页版式）。"""
    h = at(60, 290, 1160, zh + " " + en(en_title, 26), "font-size:64px;line-height:1.2")
    if sub:
        h += at(60, 385, 1160, sub + ("<br>" + en(sub_en, 18) if sub_en else ""), "font-size:28px;line-height:1.45")
    page(n, "", "", h)


# ---------------- 智能体循环图（p32 / p56） ----------------
def agent_loop(ctx=False):
    h = svg([("M520,335 Q640,235 755,345", False), ("M755,370 Q640,470 525,370", False),
             ("M450,392 L450,462", True), ("M300,357 L362,357", True), ("M362,357 L302,357", True)])
    h += nd(160, 330, 140, 55, "人 Human", "io") + nd(370, 325, 150, 65, "LLM 调用<br>" + en("LLM Call", 14))
    h += nd(760, 330, 200, 55, "环境 Environment", "io") + nd(390, 465, 120, 55, "停止 Stop", "agg")
    h += lab(560, 232, 160, "行动 Action", "font-size:19px") + lab(560, 448, 160, "反馈 Feedback", "font-size:19px")
    if ctx:
        h += box(345, 170, 200, 240, "border:4px solid #187a18")
        h += at(350, 185, 190, "上下文管理器<br>" + en("Context Manager", 14), "font-size:23px;color:#187a18;font-weight:700;text-align:center;line-height:1.3")
    return h


# ---------------- 工作流与智能体小图（LangGraph 风格） ----------------
WF_GRAPH = (228, 145, 450, 625)
AG_GRAPH = (697, 167, 1076, 603)

# ============================== 开场 ==============================
page(1, "", "",
     fig(1, (1123, 61, 1212, 192), 1123, 61, 89)
     + at(60, 200, 1160, "CS329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:36px;text-align:center")
     + at(60, 275, 1160, "智能体设计模式与脚手架<br>" + en("Agent Design Patterns and Scaffolds", 28),
          "font-size:56px;font-weight:700;color:#8c1515;text-align:center;line-height:1.3")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:28px;text-align:center")
     + at(60, 525, 1160, "第 6 讲 · 2026-10-12", "font-size:20px;color:#666;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 140, 1160, ["Google 额度申请要<b>尽快</b>提交。还没交的，今天就交！细节见 Ed。",
                         "注意 ICLR 投稿格式。这次的项目提案基本从宽处理，但中期报告和最终报告会严格要求。",
                         "作业 1 于 10 月 30 日（周五）截止。",
                         "中期演示 11 月 4 日截止，中期报告 11 月 6 日截止。"], 27))

page(3, "软件设计模式", "（原页无标题）",
     fig(3, (72, 29, 531, 642), 60, 115, 330)
     + fig(3, (597, 126, 1209, 545), 560, 130, 600)
     + at(60, 562, 380, "《设计模式：可复用面向对象软件的基础》（GoF 四人组：Gamma、Helm、Johnson、Vlissides）", cls="cap", style="font-size:14px")
     + at(560, 555, 660,
          "单例模式 <b>Singleton</b> 的类图：类自己持有唯一实例 <code>instance</code>，构造函数私有；客户端通过 "
          "<code>getInstance()</code> 取实例，实例为空时才创建（代码注释：多线程应用要在这里加线程锁）。软件工程里这本书列了二十多种这样的模式。",
          cls="cap", style="font-size:17px")
     + credit("https://refactoring.guru/design-patterns/singleton"))

page(4, "", "",
     at(100, 230, 1080, "「模式都是半成品——意思是你总得自己把它做完，并让它适应你自己的环境。」", "font-size:40px;line-height:1.45")
     + at(100, 375, 1080, en("“Patterns are half-baked—meaning you always have to finish them yourself and adapt them to your own environment.”", 20), "")
     + at(130, 460, 1000, "—— Martin Fowler，《企业应用架构模式》<span class='en'>Patterns of Enterprise Application Architecture</span> 作者", "font-size:20px;font-weight:600"))

page(5, "", "",
     at(60, 130, 1160, "构建智能体系统时，你必须做<b>很多设计决策</b>。<br>" + en("When building an agent system you must make many design decisions.", 20), "font-size:44px;text-align:center;line-height:1.35")
     + at(60, 300, 1160, "今天介绍<b class='red'>设计模式</b>。<br>" + en("Today we’ll introduce design patterns.", 20), "font-size:44px;text-align:center;line-height:1.35")
     + at(60, 440, 1160, "实践中，你要<b class='red'>定制自己的方案</b>。<br>" + en("In practice you will customize your solutions.", 20), "font-size:44px;text-align:center;line-height:1.35"))

page(6, "学习目标", "Learning Objectives",
     bul(60, 190, 1160, ["<b class='red'>定义</b>工作流和智能体的常见设计模式。",
                         "<b class='red'>比较</b>智能体上下文管理的不同设计模式。",
                         "<b class='red'>分析</b>一个生产级智能体运行框架（harness，如 Pi）里的设计决策。"], 29))

AGENDA = [("回顾：工作流与智能体", "Review: Workflows vs Agents", 5), ("工作流设计模式", "Workflow Design Patterns", 15),
          ("智能体设计模式：推理 / 行动", "Agent Design Patterns: Reasoning/Acting", 20),
          ("智能体设计模式：上下文", "Agent Design Patterns: Context", 20), ("案例研究：Pi", "Case Study: Pi", 10)]
page(7, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, 0, top=190, gap=24))

# ============================== 一、回顾 ==============================
divider(8, "回顾：工作流与智能体", "Review: Workflows and Agents", 0)

SPEC = svg([]) + box(200, 300, 880, 0, "border-top:6px solid #111")
for x, desc, name, ex in [(200, "大系统里的<br>一小部分", "模型 " + en("Model", 17), "GPT-6 Sol<br>Claude Fable 5.1"),
                          (640, "逻辑与编排<br>写在程序里", "工作流 / 复合 AI 系统<br>" + en("Workflow or Compound AI System", 15), "邮件分类器<br>新闻流摘要器"),
                          (1080, "控制流<br>由 AI 模型负责", "智能体 " + en("Agent", 17), "客服智能体<br>编程智能体")]:
    SPEC += at(x - 120, 195, 240, desc, "font-size:20px;text-align:center;line-height:1.3")
    SPEC += f'<div class="abs" style="left:{x - 14}px;top:289px;width:28px;height:28px;border-radius:50%;background:#111"></div>'
    SPEC += at(x - 160, 330, 320, name, "font-size:24px;text-align:center;line-height:1.3")
    SPEC += at(x - 140, 440, 280, "例：<br>" + ex, "font-size:22px;text-align:center;line-height:1.5")
page(9, "控制流在哪里？", "Where does the control flow lie?", SPEC)

page(10, "控制流在哪里？", "Where does the control flow lie?",
     fig(10, (40, 180, 625, 600), 40, 150, 520)
     + at(70, 540, 560, "手绘示意：纵轴“可预测性” predictability，横轴“自主程度” agency；工作流在左上，智能体在右下。", cls="cap")
     + bul(700, 170, 540, ["<b>工作流</b>比智能体更<b>可预测</b>：控制流在程序逻辑里。",
                           "<b>智能体</b>比工作流更<b>灵活、适应性强</b>：控制流在 LLM 的决策里。"], 25)
     + credit("https://www.langchain.com/blog/how-to-think-about-agent-frameworks"))

page(11, "工作流 vs 智能体（例子）", "Workflows vs Agents (Example)",
     fig(11, WF_GRAPH, 200, 120, 222) + fig(11, AG_GRAPH, 690, 135, 380)
     + at(80, 610, 480, "<b>工作流</b>：上一讲的邮件例子。extract（抽取事件）→ pick_emoji（选表情）→ add_to_calendar（加入日历），顺序写死在代码里。", cls="cap")
     + at(660, 590, 520, "<b>智能体</b>：model 反复调用 tools、拿回观察，自己决定什么时候走到 __end__。", cls="cap"))

T12 = """<table class="l6-tab" style="left:150px;top:120px;width:980px">
<tr><th></th><th>工作流 Workflows</th><th>智能体 Agents</th></tr>
<tr><th>控制流</th><td>代码</td><td>LLM</td></tr>
<tr><th>适应方式</th><td>固定（写在程序里）的分支、路由和循环</td><td>根据观察选择下一步</td></tr>
<tr><th>最适合</th><td>结构清楚、可重复的任务</td><td>需要探索、灵活决策的任务</td></tr>
<tr><th>例子</th><td>给工单分类 → 检索政策 → 起草自动回复</td><td>用工具调查并解决工单里的问题</td></tr></table>"""
page(12, "工作流 vs 智能体", "Workflows vs Agents",
     T12.replace("<td>", '<td style="font-size:22px;padding:18px 14px">').replace("<th>", '<th style="font-size:22px;padding:16px 12px">')
     + at(60, 560, 1160, "真实系统常常把工作流和智能体结合起来。", "font-size:26px;text-align:center"), css=CSS)

# ============================== 二、工作流设计模式 ==============================
divider(13, "工作流设计模式", "Workflow Design Patterns", 1)

page(14, "", "",
     at(60, 300, 1160, "Anthropic 的工作流分类 " + en("Anthropic Workflow Taxonomy", 26), "font-size:60px")
     + at(60, 395, 1160, "出自 Anthropic 博客《Building effective agents》：https://www.anthropic.com/engineering/building-effective-agents", "font-size:22px"))

page(15, "工作流设计模式", "Workflow Design Patterns",
     bul(50, 140, 1180, ["<b>提示链 Prompt Chaining</b>：把问题拆成更小的步骤。",
                         "<b>路由 Routing</b>：把任务分派给合适的 LLM。",
                         "<b>并行化 Parallelization</b>：把工作分给多个线程。",
                         "<b>编排者-工作者 Orchestrator-Workers</b>：识别子任务，派工作者去完成。",
                         "<b>评估者-优化者 Evaluator-Optimizer</b>：生成输出，再评判或回应，在输出上迭代。"], 26))

ANT = credit("https://www.anthropic.com/engineering/building-effective-agents")

page(16, "提示链", "Prompt Chaining",
     svg([("M165,280 L222,280", False), ("M382,280 L472,280", False), ("M592,268 Q630,205 682,200", False),
          ("M592,292 Q640,350 692,360", True), ("M842,200 L922,200", False), ("M1082,200 L1142,200", False)])
     + nd(90, 255, 75, 50, "输入", "io") + nd(225, 250, 155, 60, "LLM 调用 1") + nd(475, 255, 115, 50, "关卡<br>" + en("Gate", 13), "agg", 18)
     + nd(685, 170, 155, 60, "LLM 调用 2") + nd(925, 170, 155, 60, "LLM 调用 3") + nd(1145, 175, 80, 50, "输出", "io")
     + nd(695, 335, 90, 50, "退出", "io")
     + lab(385, 290, 90, "输出 1") + lab(600, 190, 60, "通过") + lab(610, 345, 60, "失败") + lab(845, 210, 80, "输出 2")
     + bul(90, 440, 1120, ["把一个大任务拆成<b>一串更小的步骤</b>。", "用<b>延迟换准确率</b>。", "适合复杂、能从拆分中受益的任务。"], 25)
     + ANT, css=CSS)

ROUTE = svg([("M165,280 L222,280", False), ("M382,265 Q430,175 492,170", False), ("M382,280 L492,280", True),
             ("M382,295 Q430,385 492,390", True), ("M652,170 Q720,175 760,265", False), ("M652,280 L757,280", True),
             ("M652,390 Q720,385 760,295", True)])
page(17, "路由", "Routing",
     ROUTE + nd(90, 255, 75, 50, "输入", "io") + nd(225, 240, 155, 80, "LLM 调用<br>路由器 " + en("Router", 13))
     + nd(495, 140, 155, 60, "LLM 调用 1") + nd(495, 250, 155, 60, "LLM 调用 2") + nd(495, 360, 155, 60, "LLM 调用 3")
     + nd(760, 255, 80, 50, "输出", "io")
     + bul(90, 450, 1120, ["给输入分类，再分派给合适的 LLM（可以按模型或提示词区分，分别处理不同情况）。",
                           "适合一个复杂任务里有几类输入、各类要分别处理的时候。",
                           "也能用来省钱、省时间（简单的情况交给较弱的模型）。"], 23)
     + ANT, css=CSS)

PAR = svg([("M165,268 Q210,175 292,170", False), ("M165,280 L292,280", False),
          ("M165,292 Q210,385 292,390", False), ("M452,170 Q520,175 552,262", False), ("M452,280 L552,280", False),
          ("M452,390 Q520,385 552,298", False), ("M732,280 L812,280", False)])
page(18, "并行化", "Parallelization",
     PAR + nd(90, 255, 75, 50, "输入", "io") + nd(295, 140, 155, 60, "LLM 调用 1") + nd(295, 250, 155, 60, "LLM 调用 2")
     + nd(295, 360, 155, 60, "LLM 调用 3") + nd(555, 250, 175, 60, "聚合器<br>" + en("Aggregator", 13), "agg")
     + nd(815, 255, 80, 50, "输出", "io")
     + bul(90, 450, 1120, ["<b>分段 Sectioning</b>：拆开互相独立、可并行的工作（例如一边判断查询是否安全，一边同时处理这个查询）。",
                           "<b>投票 Voting</b>：推理时扩展——同一输入处理多次，由聚合器得出最终结论。",
                           "让每次调用专注于一个方面。"], 22)
     + ANT, css=CSS)

ORC = svg([("M140,280 L182,280", False), ("M352,268 Q400,175 452,170", True), ("M352,280 L452,280", True),
           ("M352,292 Q400,385 452,390", True), ("M612,170 Q660,175 690,262", True), ("M612,280 L688,280", True),
           ("M612,390 Q660,385 690,298", True), ("M862,280 L932,280", False)])
page(19, "编排者-工作者", "Orchestrator-Workers",
     ORC + nd(65, 255, 75, 50, "输入", "io") + nd(185, 250, 165, 60, "编排者<br>" + en("Orchestrator", 13))
     + nd(455, 140, 155, 60, "LLM 调用 1") + nd(455, 250, 155, 60, "LLM 调用 2") + nd(455, 360, 155, 60, "LLM 调用 3")
     + nd(692, 250, 168, 60, "综合者<br>" + en("Synthesizer", 13)) + nd(935, 255, 80, 50, "输出", "io")
     + bul(90, 450, 1120, ["一个 LLM <b>动态地</b>拆分任务，再委派给工作者 LLM。",
                           "适合难以事先预料需要哪些子任务、需要多少个子任务的时候。",
                           "和并行化相似，区别在于这里的子任务是<b>动态</b>生成的。"], 23)
     + ANT, css=CSS)

page(20, "评估者-优化者", "Evaluator-Optimizer",
     svg([("M165,250 L222,250", False), ("M330,205 Q450,120 565,205", False), ("M565,295 Q450,380 330,295", False),
          ("M722,250 L842,250", False)])
     + nd(90, 225, 75, 50, "输入", "io") + nd(225, 210, 160, 80, "LLM 调用<br>生成器 " + en("Generator", 13))
     + nd(560, 210, 160, 80, "LLM 调用<br>评估器 " + en("Evaluator", 13)) + nd(845, 225, 80, 50, "输出", "io")
     + lab(380, 128, 140, "方案 Solution") + lab(360, 345, 180, "拒绝 + 反馈<br>Rejected + Feedback") + lab(722, 258, 120, "接受 Accepted")
     + bul(90, 440, 1120, ["一个 LLM 生成回答，另一个 LLM 在循环里给出评估和反馈。",
                           "两个必要条件：(1) 反馈能清楚地表达出来；(2) 有 LLM 能给出这种反馈。",
                           "生成器能根据反馈改进，同样重要。"], 23)
     + ANT, css=CSS)

page(21, "", "",
     at(60, 300, 1160, "工作流模式的组合 " + en("Composition of Workflow Patterns", 26), "font-size:58px")
     + at(60, 395, 1160, "真实系统是这些基本模式的组合。" + en("Real systems are compositions of these basic patterns.", 18), "font-size:28px"))

STORM_CREDIT = credit("https://arxiv.org/pdf/2402.14207")
page(22, "例子：STORM", "Example: STORM",
     fig(22, (70, 130, 1138, 605), 120, 120, 900)
     + at(120, 530, 1040,
          "用户输入「我想了解：<b>2024 花莲市地震</b>」→ STORM 生成目录（背景、地震本身、影响、应对、灾后恢复……），"
          "再写出一篇带引用的维基百科式长文。截图里是英文目录和文章。", cls="cap", style="font-size:18px")
     + credit("https://github.com/stanford-oval/storm/tree/NAACL-2024-code-backup"))

page(23, "例子：STORM", "Example: STORM",
     fig(23, (97, 161, 1183, 638), 30, 130, 800)
     + at(860, 130, 390,
          P("大纲生成流程（图中英文）")
          + "① Survey 调研：检索相关文章（Related Articles）<br>② Identify Perspectives 识别视角 𝒫<br>"
            "③ Read &amp; Ask 阅读并提问：Wikipedia Writer（维基作者）向 Expert（专家）提问题 q<br>"
            "④ Split Queries 拆分查询 ⑤ Search &amp; Sift 搜索并筛选 ⑥ Synthesize 综合：专家给出回答 a<br>"
            "Add Trusted Sources：把可信来源加入参考文献 ℛ<br>"
            "Gather：汇集多段对话 {𝒞₀…𝒞ₙ}<br>⑦ Direct Generate：从主题直接生成草稿大纲 𝒪_D<br>⑧ Refine 精修：合并成大纲 𝒪",
          "font-size:16px")
     + STORM_CREDIT)

page(24, "例子：STORM", "Example: STORM",
     fig(24, (0, 128, 1280, 625), 0, 128, 1280)
     + ov(560, 108, 380, "编排者-工作者*", 24)
     + ov(590, 186, 540, "近似于「评估者-优化者」", 24, "background:#fbf6e2")
     + ov(112, 581, 260, "提示链", 26) + ov(770, 581, 220, "并行化", 26)
     + at(700, 630, 560, "*在这个例子里它更接近并行化", "font-size:18px;color:#e5261b;text-align:right")
     + STORM_CREDIT, css=CSS)

page(25, "例子：STORM", "Example: STORM",
     fig(25, (83, 205, 1197, 515), 90, 130, 1100)
     + at(90, 450, 1100,
          "表 2：文章质量的自动评测。左半「与人工撰写文章比较」：ROUGE-1、ROUGE-L、实体召回率（Entity Recall）；"
          "右半「评分量表打分」（1–5 分）：有趣程度、组织、相关性、覆盖面。"
          "基线：Direct Gen（直接生成）、RAG、oRAG。STORM 多数指标最高；去掉大纲阶段（w/o Outline Stage）后明显下降。"
          "† 表示与最强基线 oRAG 的配对 t 检验差异显著（p &lt; 0.05）。", cls="cap", style="font-size:18px")
     + STORM_CREDIT)

ARCHON = credit("https://arxiv.org/pdf/2409.15254")
page(26, "Archon：架构搜索框架", "An Architecture Search Framework for Inference-Time Techniques",
     fig(26, (124, 200, 1156, 530), 190, 120, 900)
     + at(140, 425, 1000,
          "图 2：<b>Archon 框架概览</b>。<b>输入</b>（左）：目标基准、推理调用预算、可用的 LLM、可用的推理时技术"
          "（生成器、融合器、批评者、排序器、验证器、单元测试生成器、单元测试评估器）。"
          "<b>优化器</b>（中）：用贝叶斯优化（Snoek et al., 2012）提出候选 Archon 配置，在基准上采样评测结果，再提出新的配置。"
          "<b>输出</b>（右）：为目标基准优化好的 Archon 架构（一层层的 G、C、R、F 等）。",
          cls="cap", style="font-size:19px")
     + ARCHON)

T27 = """<table class="l6-tab" style="left:40px;top:118px;width:1200px">
<tr><th>推理时技术</th><th>定义</th><th>输入</th><th>输出</th><th>推理开销</th><th>适用领域</th></tr>
<tr><td>生成器 Generator</td><td>根据指令提示生成候选回答</td><td>指令提示</td><td>候选回答</td><td>每个候选 1 次调用</td><td>全部领域</td></tr>
<tr><td>融合器 Fuser</td><td>把多个候选回答合并成一个回答</td><td>指令提示 + 候选回答</td><td>融合后的候选回答</td><td>每个输出 1 次调用</td><td>全部领域</td></tr>
<tr><td>批评者 Critic</td><td>为每个候选回答列出优点 / 缺点</td><td>指令提示 + 候选回答</td><td>候选回答 + 优缺点</td><td>1 次调用</td><td>全部领域</td></tr>
<tr><td>排序器 Ranker</td><td>返回前 K 个候选回答</td><td>指令提示 + 候选回答</td><td>排好序的候选回答</td><td>1 次调用</td><td>全部领域</td></tr>
<tr><td>验证器 Verifier</td><td>返回经过验证推理的候选回答</td><td>指令提示 + 候选回答</td><td>验证过的候选回答</td><td>每个候选 2 次调用</td><td>推理任务</td></tr>
<tr><td>单元测试生成器<br>Unit Test Generator</td><td>生成用来评估候选回答的单元测试</td><td>指令提示</td><td>指令提示 + 单元测试</td><td>1 次调用</td><td>推理任务</td></tr>
<tr><td>单元测试评估器<br>Unit Test Evaluator</td><td>用生成的单元测试评估候选回答</td><td>指令提示 + 单元测试 + 候选回答</td><td>打过分的候选回答</td><td>每个候选 1 次调用</td><td>推理任务</td></tr></table>"""
page(27, "Archon", "Archon", T27.replace("<td>", '<td style="font-size:17px;padding:8px 8px">') + src_line("表格来源：https://arxiv.org/pdf/2409.15254"), css=CSS)

page(28, "Archon", "Archon",
     fig(28, (41, 204, 1195, 520), 60, 130, 1160)
     + at(60, 460, 1160,
          "图 15：<b>数学题的「全来源」Archon 架构</b>。用 Archon 的架构搜索找到，这个配置在考察过的数学基准（MATH）上都有效。<br>"
          "流程：4 个生成器（GPT-4o、Llama 3.1 405B、Qwen 2.5 72B、Wizard 8x22B，<b>各采样 n = 5 个</b>）→ "
          "批评者（Claude 3.5 Sonnet）→ 排序器（Claude 3.5 Sonnet）→ 4 个融合器（GPT-4o、Llama 3.1 405B、Qwen 2.5 72B、Wizard 8x22B）→ "
          "验证器（GPT-4o）→ 融合器（Claude 3.5 Sonnet）→ 输出。",
          cls="cap", style="font-size:19px")
     + ARCHON)

page(29, "Archon", "Archon",
     fig(29, (286, 75, 999, 470), 60, 120, 700)
     + at(800, 140, 440,
          P("平均表现：ArenaHardAuto、MATH、CodeContests")
          + "横轴：最大输入 / 输出 token 预算（10K–100K）；纵轴：得分（%）。<br>"
            "图例：Archon（蓝）、AFlow（橙）、ADAS（绿）、MoA（红色虚线）、O1（紫色点线）。<br><br>"
            "图 1：<b>Archon 的表现随推理预算增加而有效提升。</b>各数据集的单独分析见论文图 8。<br><br>"
            "讲者：预算放到一定程度以上，搜出来的架构在他们的实验里超过了当时的前沿模型 o1。",
          "font-size:18px")
     + ARCHON)

page(30, "小结", "Recap",
     bul(60, 140, 780, ["工作流比智能体<b>更容易复现和调试</b>。",
                        "讲了五种常见工作流模式：提示链、路由、并行化、编排者-工作者、评估者-优化者。",
                        "实践中，真实的工作流往往是这些单个组件更大规模的组合。"], 27)
     + fig(30, (905, 120, 1127, 600), 930, 130, 230))

# ============================== 三、推理 / 行动 ==============================
divider(31, "智能体设计模式：推理 / 行动", "Agent Design Patterns: Reasoning/Acting", 2)

page(32, "智能体", "Agents",
     agent_loop()
     + box(345, 195, 630, 240, "border:4px solid #e5261b;border-radius:22px")
     + at(560, 505, 680, "除了工具本身，我们还要设计 LLM <b>如何</b>推理、如何与环境交互。", "font-size:26px;color:#e5261b;line-height:1.4")
     + ANT, css=CSS)

section(33, "ReAct（2023）", "ReAct (2023)", "核心洞见：先推理，再行动", "Key Insight: reason before taking actions")

REACT = credit("https://arxiv.org/pdf/2210.03629")
page(34, "ReAct：推理 + 行动", "ReAct: Reason + Act",
     fig(34, (106, 161, 1174, 613), 20, 120, 830)
     + at(870, 120, 385,
          P("HotpotQA 问题")
          + "「除了 Apple Remote，还有什么设备能控制 Apple Remote 最初设计用来交互的那个程序？」<br><br>"
            "<b>(1a) 标准提示</b>：答 iPod ✗<br>"
            "<b>(1b) 只有思维链 CoT</b>：凭记忆推理，答 iPhone、iPad、iPod Touch ✗<br>"
            "<b>(1c) 只有行动 Act-Only</b>：搜索 3 次，最后答 yes ✗<br>"
            "<b>(1d) ReAct</b>：想好要搜什么 → 搜 Apple Remote，得知最初用来控制 Front Row 媒体中心 → 搜 Front Row 没找到 → "
            "改搜 Front Row (software) → 得知它能用 Apple Remote 或<b>键盘功能键</b>控制 → 答「keyboard function keys」✓",
          "font-size:16px")
     + REACT)

page(35, "ReAct：为智能体做微调", "ReAct: Finetuning for Agents",
     fig(35, (83, 139, 1197, 575), 100, 115, 840)
     + at(970, 130, 280,
          "左：提示学习（learning = prompt）；右：微调（learning = finetune）。<br>纵轴 HotpotQA EM，横轴模型规模 8b / 62b / 540b。<br>"
          "方法：Standard（标准）、CoT、Act（只行动）、ReAct。<br>（微调没有 540b 的结果。）", cls="cap", style="font-size:16px")
     + at(60, 455, 1160, "有意思的是，原论文发现要<b>微调</b>才能得到最好的效果：只靠提示时，模型越大 ReAct 越落后于 Standard / CoT；微调后 Act 和 ReAct 明显领先。<br>"
          "现在，在后训练阶段把模型微调成会当智能体，已经是常规做法。", "font-size:22px;line-height:1.5")
     + REACT)

T36 = """<table class="l6-tab" style="left:60px;top:170px;width:620px">
<tr><th>提示方法</th><th>HotpotQA（EM）</th><th>Fever（准确率）</th></tr>
<tr><td class="mono">Act</td><td>25.7</td><td>58.9</td></tr>
<tr><td class="mono">ReAct</td><td>27.4</td><td>60.9</td></tr></table>"""
page(36, "ReAct：推理的重要性", "ReAct: Importance of Reasoning",
     T36.replace("<td", '<td style="font-size:26px;padding:12px 20px"').replace("<th>", '<th style="font-size:24px;padding:12px 16px">')
     + at(60, 380, 620, "表 1：PaLM-540B 在 HotpotQA 和 Fever 上的提示结果（Act = 只行动，ReAct = 先想再做）。", "font-size:22px")
     + bul(740, 180, 500, ["先推理再行动，有用。", "在行动前写出思考，今天依然很常见。"], 27)
     + src_line("表格来源：https://arxiv.org/pdf/2210.03629"), css=CSS)

section(37, "Reflexion（2023）", "Reflexion (2023)", "核心洞见：自我反思有用", "Key Insight: self-reflection is useful")

REFL = credit("https://arxiv.org/pdf/2303.11366")
page(38, "Reflexion：算法", "Reflexion: Algorithm",
     fig(38, (80, 143, 649, 624), 40, 120, 440) + fig(38, (642, 44, 1211, 604), 760, 105, 470)
     + at(490, 130, 255,
          "左图：<b>Actor（LM）</b>与环境交互，产生<b>轨迹</b>（短期记忆）；<b>Evaluator（LM）</b>给出内部反馈；"
          "<b>Self-reflection（LM）</b>结合外部反馈（观察 / 奖励）写出反思文本，存进<b>经验</b>（长期记忆），供 Actor 下次使用。<br><br>"
          "右：算法 1「通过自我反思强化」：生成轨迹 → 评估 → 写反思、追加进 mem → 直到评估通过或达到最大尝试次数。",
          cls="cap", style="font-size:15px")
     + at(40, 590, 1200, "核心洞见：把评估 / 反思变成执行者 LLM 的「记忆」（上下文）。", "font-size:24px"))

page(39, "Reflexion：示例轨迹", "Reflexion: Example Trajectories",
     fig(39, (71, 137, 1209, 629), 60, 115, 860)
     + at(950, 120, 300,
          P("三类任务")
          + "<b>1. 决策</b>：在房间里找锅放到台面；启发式评估判为幻觉，反思「锅不在 1 号灶台」，下一轮去 2 号灶台。<br><br>"
            "<b>2. 编程</b>：判断两串括号能否拼成合法序列；自生成的单元测试失败，反思「只检查了左右括号的总数，没检查顺序」，下一轮改正。<br><br>"
            "<b>3. 推理</b>：John Lanchester 和 Alan Dean Foster 共同的职业；环境给 0 分，反思「误以为两人都有多个职业」，下一轮答 novelist。",
          "font-size:15px")
     + at(60, 595, 860, "图 1：Reflexion 在决策（4.1）、编程（4.3）和推理（4.2）任务上都有效。", cls="cap")
     + REFL)

page(40, "Reflexion", "Reflexion",
     fig(40, (42, 135, 613, 595), 40, 120, 560) + fig(40, (675, 129, 1266, 595), 650, 120, 580)
     + at(40, 585, 560, "<b class='red'>Reflexion 随尝试次数提高准确率</b>（HotPotQA 成功率；横轴尝试次数）", cls="cap", style="font-size:17px")
     + at(650, 585, 580, "<b class='red'>起作用的是 LLM 的反思，不只是过去的轨迹</b>（EPM = 情景记忆；GT = 给定真实上下文）", cls="cap", style="font-size:17px")
     + REFL)

page(41, "自我反思的局限", "Limitations of Self-Reflection",
     fig(41, (68, 148, 689, 312), 40, 115, 560) + fig(41, (81, 305, 675, 650), 40, 272, 560)
     + bul(640, 120, 600, ["让 LLM 评估<b>自己</b>的回答，会导致表现<b>下降</b>。",
                           "Reflexion 绕过这一点的办法是用<b>外部环境</b>的反馈。",
                           "这个发现早于推理模型；推理模型在推理过程中自我纠正的能力很强。",
                           "今天的自我反思通常<b>内置在 LLM 的推理里</b>，而不是显式强加一步。"], 22)
     + at(640, 520, 600, "左：论文《大语言模型还不能自我纠正推理》（Google DeepMind 等）表 5：GPT-4-Turbo 用三种反馈提示做自我纠正，GSM8K 和 CommonsenseQA 上的结果大多低于标准提示（91.5 / 84.0）。", cls="cap", style="font-size:15px")
     + src_line("表格来源：https://arxiv.org/pdf/2310.01798"))

page(42, "CRITIC（2024）", "CRITIC (2024)",
     fig(42, (7, 150, 868, 552), 20, 130, 800) + fig(42, (860, 140, 1253, 560), 840, 120, 410)
     + at(20, 520, 800, "黑盒 LLM 的输出 → 借助<b>外部工具</b>（知识库 Wikipedia、代码解释器 / 计算器、文本 API / 搜索引擎）<b>验证</b> → 写出批评 → <b>纠正</b>，循环。", cls="cap", style="font-size:17px")
     + at(840, 560, 410, "右图：AmbigNQ（F1）随迭代次数；CRITIC w/o Tool（不用工具）几乎不涨。", cls="cap", style="font-size:15px")
     + at(60, 600, 1160, "给验证器加上外部工具很有用！（做一个智能体式的验证器）", "font-size:24px;color:#e5261b;text-align:center")
     + src_line("图片来源：https://arxiv.org/pdf/2310.01798"))

section(43, "CodeAct（2024）", "CodeAct (2024)", "核心洞见：代码是行动的合适形式", "Key Insight: code is the right form factor for actions")

INSTR = ('<div class="l6-ins" style="left:30px;top:150px;width:330px">'
         '<b>指令：</b><br>找出购买手机型号「CodeAct 1」最划算的国家。要考虑的国家是美国、日本、德国和印度。</div>')
CODEACT = credit("https://arxiv.org/pdf/2402.01030")
page(44, "JSON 动作", "JSON Actions",
     INSTR + fig(44, (415, 42, 1227, 621), 420, 105, 740)
     + at(30, 420, 340, "右图：用文本 / JSON 当动作的 ReAct 智能体。每次只调一个工具：查德国汇率 → 查德国手机价格 → 换算并加税……每个国家都要重复（中间省略），最后回答「最划算的是日本，904.00 美元」。", cls="cap", style="font-size:16px")
     + CODEACT, css=CSS)

page(45, "代码动作", "Code Actions",
     INSTR + fig(45, (421, 45, 1226, 621), 420, 105, 740)
     + at(30, 420, 340, "右图：用代码当动作。一段程序就<b>用循环遍历所有国家</b>，调用同样的 API 函数，再用 Python 自带的 <code>min</code> 选出最便宜的；"
          "绿色标注：「代码的控制流和数据流简化复杂操作」「复用现有软件基础设施里的 min 函数（Python 库）」。环境返回 Japan 904.0。", cls="cap", style="font-size:16px")
     + CODEACT, css=CSS)

page(46, "CodeAct：更准确、更高效", "CodeAct: More Accurate and More Efficient",
     fig(46, (47, 160, 1233, 575), 60, 120, 1160)
     + at(60, 535, 1160, "左：成功率（%）；右：平均交互轮数。动作模式：代码（绿）、JSON（红）、文本（紫）。模型从 gpt-4-1106-preview 到 Llama-2-70b-chat-hf。", cls="cap", style="font-size:18px")
     + at(60, 585, 1160, "把代码当动作，成功率更高，完成任务用的轮数更少。", "font-size:24px;color:#e5261b;text-align:center")
     + CODEACT)

section(47, "先规划，后执行", "Planning then executing", "核心洞见：有了规划，就能把智能体的动作执行重新变回工作流",
        "Key Insight: planning enables turning agent action execution back into workflows")

REWOO = credit("https://arxiv.org/pdf/2305.18323")
page(48, "ReWOO（2023）", "Reasoning WithOut Observation：不依赖观察的推理",
     fig(48, (262, 120, 1018, 674), 30, 110, 640)
     + at(700, 120, 550,
          P("问题：做 The Hennchata 主要原料的是哪家干邑酒庄？")
          + "<b>Planner 规划器</b>：一次写好全部计划，并用 #E1…#E4 引用前一步的结果：<br>"
            "#E1 = Wikipedia[The Hennchata]<br>#E2 = LLM[它的主要原料是什么？上下文：#E1]<br>"
            "#E3 = Wikipedia[#E2]<br>#E4 = LLM[做这种原料的干邑酒庄叫什么？上下文：#E3]<br><br>"
            "<b>Worker 执行器</b>：按顺序跑这些工具，把结果填进去（Hennchata 是一种含 Hennessy 干邑的鸡尾酒 → Hennessy cognac → Jas Hennessy &amp; Co.）。<br><br>"
            "<b>Solver 求解器</b>：拿计划和证据，给出答案 <b>Jas Hennessy &amp; Co.</b>",
          "font-size:16px")
     + REWOO)

page(49, "ReWOO", "ReWOO",
     fig(49, (280, 75, 1000, 625), 60, 110, 640)
     + at(740, 140, 500, "纵轴：准确率（越高越好）；横轴：token 消耗（越低越好）。<br>方法：Direct（直接）、CoT、ReAct、ReWOO；"
          "基准：● 公开 Public、▲ 自建 Curated。<br><br>红色箭头：从 ReAct 换成 ReWOO，两种基准上都是<b>准确率更高、token 更少</b>。", "font-size:19px")
     + at(60, 615, 1160, "先规划、后执行：用更少的 token 得到更高的准确率。", "font-size:24px;color:#e5261b;text-align:center")
     + REWOO)

LLMC = credit("https://arxiv.org/pdf/2312.04511")
page(50, "LLMCompiler（2024）", "LLMCompiler (2024)",
     fig(50, (97, 200, 1187, 520), 60, 115, 1160)
     + at(60, 470, 1160, "用户输入：「微软的市值要涨多少才能超过苹果？」→ <b>函数调用规划器</b>生成任务 DAG："
          "$1 = search(微软市值)，$2 = search(苹果市值)，$3 = math($1 / $2)，$4 = llm($3) → "
          "<b>任务获取单元</b>处理依赖、取出可执行的任务 → <b>执行器</b>并行调用工具（search、math、llm）。", cls="cap", style="font-size:18px")
     + at(60, 560, 1160, "和 ReWOO 的区别：<b>并行执行</b>和<b>动态重新规划</b>。", "font-size:26px;color:#e5261b")
     + LLMC)

page(51, "LLMCompiler", "LLMCompiler",
     fig(51, (104, 152, 1176, 617), 30, 115, 860)
     + at(920, 130, 330,
          P("问题：Scott Derrickson 和 Ed Wood 国籍相同吗？")
          + "<b>ReAct（左）</b>：思考 → 搜 Scott Derrickson → 结果追加进提示 → 再思考 → 搜 Ed Wood → 追加 → 回答 yes。<b>一步一步串行。</b><br><br>"
            "<b>LLMCompiler（右）</b>：规划器一次列出 $1、$2 两个搜索，执行器<b>并行</b>调用，最后 LLM 回答「都是美国电影人」。<br><br>"
            "延迟加速 1.8 倍。",
          "font-size:17px")
     + LLMC)

page(52, "LLMCompiler", "LLMCompiler",
     fig(52, (86, 179, 1194, 625), 60, 115, 900)
     + at(985, 120, 270,
          "四个基准：HotpotQA、Movie Rec.（电影推荐）、ParallelQA、Game of 24。<br><br>"
          "分别用 GPT（闭源）和 LLaMA-2 70B（开源）比较<b>准确率（%）</b>、<b>延迟（秒）</b>和<b>加速比</b>。<br><br>"
          "LLMCompiler 准确率和 ReAct / OpenAI 并行函数调用相当或更高，延迟明显更低："
          "如 GPT 上 Movie Rec. 加速 3.74 倍，Game of 24 比 Tree-of-Thoughts 快 2.89 倍。",
          "font-size:17px")
     + LLMC)

page(53, "", "", at(60, 300, 1160, "小结 " + en("Recap", 28), "font-size:64px"))

page(54, "小结", "Recap",
     bul(50, 135, 720, ["<b>ReAct</b>：先推理再行动，有用。",
                        "<b>Reflexion</b>：自我反思如今已融入推理过程。",
                        "<b>CodeAct</b>：代码是行动的好形式。",
                        ("<b>ReWOO / LLMCompiler</b>：「编译」工作流今天主要靠并行工具调用来做。规划依然重要。",
                         ["有时工作流仍用于「子智能体」的编排。"])], 25)
     + fig(54, (785, 150, 1164, 586), 830, 140, 350))

# ============================== 四、上下文管理 ==============================
divider(55, "智能体设计模式：上下文管理", "Agent Design Patterns: Context Management", 3)

page(56, "智能体：上下文", "Agents: Context", agent_loop(ctx=True) + ANT, css=CSS)

page(57, "上下文工程", "Context Engineering",
     fig(57, (208, 142, 1072, 629), 30, 115, 760)
     + at(820, 125, 430,
          P("提示工程 vs. 上下文工程")
          + "<b>左：单轮查询的提示工程</b>——上下文窗口里只有系统提示和用户消息，模型给出助手消息。<br><br>"
            "<b>右：智能体的上下文工程</b>——可以给模型的候选上下文很多：文档、工具、记忆文件、全面的指令、领域知识、消息历史。"
            "经过<b>筛选（Curation）</b>只放一部分进上下文窗口；模型发出工具调用，工具结果又回到候选池。剪刀表示裁掉放不下的部分。",
          "font-size:17px")
     + credit("https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents"))

page(58, "大海捞针压力测试", "（原页无标题）",
     fig(58, (98, 59, 1182, 661), 20, 115, 860)
     + at(900, 120, 350,
          P("用「大海捞针」给 Claude 2.1（200K）做压力测试")
          + "在文档里放一个事实，问 Claude 2.1 能不能检索出来，由 GPT-4 判断对错。<br><br>"
            "横轴：上下文长度（1K 到 200K 以上 token，35 档）；纵轴：事实放在文档里的深度（顶部 → 底部，35 档，按 sigmoid 分布）。<br><br>"
            "<b>绿 = 检索正确，红 = 失败</b>。右侧注：上下文越长，检索准确率逐渐下降。",
          "font-size:17px")
     + credit("https://github.com/gkamradt/needle-in-a-haystack"))

page(59, "上下文工程：原则", "Context Engineering: Principles",
     at(60, 140, 540, "聚焦上下文 " + en("Focus the Context", 18), "font-size:36px")
     + bul(60, 215, 540, ["上下文窗口里只放手头任务需要的东西。", "不需要把全部历史放进上下文。", "多余的信息就是上下文膨胀（context bloat）。"], 25)
     + box(635, 140, 0, 470, "border-left:5px solid #111")
     + at(680, 140, 560, "保持连续性 " + en("Preserve Continuity", 18), "font-size:36px")
     + bul(680, 215, 560, ["处理上下文时，要保住需求、目标、约束、进度等。", "落到实践上，这也意味着要保住 KV 缓存。"], 25))

page(60, "", "", at(60, 320, 1160, "上下文管理模式 " + en("Context Management Patterns", 26), "font-size:60px"))

page(61, "上下文模式概览", "Context Patterns Overview",
     bul(60, 140, 1160, ["<b>持久事件日志 Persistent Event Log</b>：从系统事件重建上下文。",
                         "<b>记忆卸载 Memory Offloading</b>：把知识存进记忆，以便裁剪上下文。",
                         "<b>压缩 Compaction</b>：把之前的上下文摘要成一段压缩的描述。",
                         "<b>观察遮蔽 Observation Masking</b>：隐藏 / 截断工具调用的旧输出。",
                         "<b>上下文隔离 Context Isolation</b>：用子智能体做具体任务；上下文里只放手头任务真正需要的东西。"], 25))

page(62, "持久事件日志：OpenHands", "Persistent Event Log: OpenHands",
     fig(62, (10, 80, 1275, 660), 15, 110, 970)
     + at(1000, 115, 255,
          "<b>左</b>：用户界面（命令行、Web UI、IDE 插件）和智能体多轮交互；智能体读<b>事件历史</b>（过去的动作和观察），产生新动作。<br><br>"
          "<b>中</b>：<b>事件流</b>记录所有「动作—观察」。例子：用户让它「列出 1 到 10 并做个网页显示在 5000 端口」→ 写 app.py → 启动服务器 → 用浏览器打开验证。<br><br>"
          "<b>右</b>：Agent Runtime 在 Docker 沙箱里执行动作（IPython、Bash、浏览器），返回观察。",
          "font-size:15px")
     + credit("https://arxiv.org/pdf/2407.16741v3"))

PIPE = svg([("M200,185 L228,185", False), ("M488,185 L516,185", False), ("M766,185 L794,185", False), ("M1024,185 L1052,185", False)])
page(63, "持久事件日志：OpenHands", "Persistent Event Log: OpenHands",
     PIPE + nd(50, 150, 150, 70, "事件列表<br>" + en("Event List", 13), "pipe")
     + nd(230, 150, 258, 70, "过滤：只留能转给 LLM 的事件<br>" + en("Filter LLMConvertibleEvent", 13), "pipe", 16)
     + nd(518, 150, 248, 70, "按 llm_response_id<br>分组动作事件", "pipe", 16)
     + nd(796, 150, 228, 70, "转换成消息<br>" + en("Convert to Messages", 13), "pipe")
     + nd(1054, 150, 170, 70, "LLM 输入<br>" + en("LLM Input", 13), "pipe")
     + bul(60, 290, 1160, ["所有事情都按发生时的原样保存下来，即使给 LLM 的输入必须改变。事件日志可以是不可变的（只追加）。",
                           "每次调用 LLM，都从事件日志重新构造输入。",
                           "事件日志还让外部观察者可以挂钩子（hook）监控系统状态。"], 25)
     + credit("https://docs.openhands.dev/sdk/arch/events"), css=CSS)

page(64, "记忆卸载：MemGPT", "Memory Offloading: MemGPT",
     fig(64, (43, 199, 580, 521), 40, 120, 520) + fig(64, (633, 197, 1171, 540), 700, 120, 520)
     + at(40, 440, 560, "某个 2 月 7 日：「今天过得怎么样？」—「好玩，我男朋友 James 给我烤了生日蛋糕」—「哇，生日快乐！」。"
          "系统提醒「记忆压力」，智能体把「生日是 2 月 7 日」「男朋友叫 James」写进工作上下文。", cls="cap", style="font-size:16px")
     + at(700, 470, 520, "另一个 2 月 7 日：「生日还做了别的庆祝吗？」—「我们去了 Six Flags（六旗乐园）！」。"
          "智能体用 recall_storage.search(\"six flags\") 从存储里找到 3 条旧对话，回复「你和 James 一起去的吗？你们俩就是在那儿认识的，好甜！」", cls="cap", style="font-size:16px")
     + at(60, 590, 1160, "把东西存进记忆或文件，就能腾出上下文里可以裁掉的部分。", "font-size:24px;color:#e5261b;text-align:center")
     + credit("https://arxiv.org/pdf/2310.08560"))

page(65, "压缩", "Compaction",
     fig(65, (76, 122, 580, 664), 60, 110, 420)
     + bul(540, 150, 700, ["让 LLM 把之前的「推理—行动—观察」摘要起来。", "把历史压成更少的 token。", "让压缩过程本身是智能体式的（能调用工具），可能有帮助。"], 26)
     + at(540, 430, 700, "左图：Raw Agent（原始智能体）保留每一轮 T₁、T₂、T₃ 的推理、行动、观察；LLM-Summary 把 T₁、T₂ 摘要成 Summary 1，只保留最近一轮原文。", cls="cap", style="font-size:17px"))

OBS = credit("https://arxiv.org/pdf/2508.21433v3")
page(66, "观察遮蔽", "Observation Masking",
     fig(66, (374, 154, 906, 641), 300, 110, 480)
     + at(820, 200, 420, P("原始智能体的 token 类型分布") + "观察 Observation：<b>83.9%</b><br>推理 Reasoning：9.6%<br>行动 Action：6.5%<br><br>"
          "上下文预算的大头是观察（工具返回的内容），不是推理和行动。", "font-size:21px")
     + OBS)

page(67, "观察遮蔽", "Observation Masking",
     fig(67, (77, 122, 745, 664), 30, 110, 530)
     + bul(590, 140, 650, ["不必让 LLM 把上下文压缩成摘要，可以直接把<b>旧的观察截断</b>。", "对编程智能体尤其有用，因为它们的观察可能很长。"], 26)
     + at(590, 400, 650, "左图：(a) 原始智能体；(b) 观察遮蔽——旧轮次的观察换成 Mask 1、Mask 2 这样的占位符，推理和行动原样保留；(c) LLM 摘要。", cls="cap", style="font-size:17px")
     + OBS)

page(68, "观察遮蔽", "Observation Masking",
     fig(68, (45, 204, 1235, 595), 50, 130, 1180)
     + at(60, 540, 1160, "横轴：每个实例的成本（美元）；纵轴：解决率（%）。● 原始智能体　▲ 观察遮蔽　■ LLM 摘要。"
          "(a) Gemini 2.5 Flash　(b) Gemini 2.5 Flash（Thinking）　(c) Qwen3-Coder 480B。<br>"
          "三种模型上，观察遮蔽和 LLM 摘要的解决率相近，成本都明显低于原始智能体。", cls="cap", style="font-size:18px")
     + OBS)

page(69, "上下文隔离", "Context Isolation",
     fig(69, (104, 128, 1201, 650), 140, 120, 760)
     + at(930, 200, 320, "Plan（计划）分派给 Agent 1 和 Agent 2，各自有独立的上下文窗口。<br><br>图下手写字：「用隔离的上下文窗口并行计算」。", "font-size:20px")
     + credit("https://www.langchain.com/blog/context-engineering-for-agents"))

page(70, "上下文隔离：渐进式披露", "Context Isolation: Progressive Disclosure",
     fig(70, (82, 125, 888, 653), 30, 110, 760)
     + at(820, 130, 420, "初始提示里不需要放全部工具和上下文，可以<b>以后按需再披露</b>（例如 skill 文件）。", "font-size:25px;line-height:1.5")
     + at(820, 320, 420, "左图是 pdf/SKILL.md：上半是 YAML 头（name: pdf；description：处理 PDF 的全面工具包，能抽取文本和表格、合并 / 拆分文档、填写表单）；"
          "下半是 Markdown 正文（概览、快速上手代码）。平时只有名字和描述在上下文里，用到时才加载正文。", cls="cap", style="font-size:17px")
     + credit("https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills"))

page(71, "上下文管理", "Context Management",
     at(100, 220, 1080, "<b class='red'>注意：</b>这些策略都能一起用。可以先把知识卸载到记忆，再压缩上下文；"
        "也可以既用事件日志构建上下文，又截断观察。真实系统往往是其中很多甚至全部策略的组合。", "font-size:34px;line-height:1.55"))

page(72, "", "", at(60, 300, 1160, "小结 " + en("Recap", 28), "font-size:64px"))

TAXO = ("写入 Write：长期记忆（跨会话）、草稿本 Scratchpad（会话内）、状态 State（会话内）。"
        "选择 Select：检索相关工具、从草稿本取、检索长期记忆、检索相关知识。"
        "压缩 Compress：摘要以保留相关 token、裁剪以去掉无关 token。"
        "隔离 Isolate：在状态里分区、放进环境 / 沙箱、在多个智能体之间分区。")
K = 1000 / 1280
page(73, "上下文管理分类", "Context Management Taxonomy",
     fig(73, (0, 140, 1280, 630), 140, 110, 1000)
     + at(80, 520, 1120, "LangChain 把上下文管理分成四类（灰色方块 = LLM 上下文）：<br>" + TAXO, cls="cap", style="font-size:18px")
     + credit("https://www.langchain.com/blog/context-engineering-for-agents"))

page(74, "上下文管理分类", "Context Management Taxonomy",
     fig(74, (0, 140, 1280, 630), 140, 110, 1000)
     + ov(int(140 + 225 * K), int(110 + (598 - 140) * K), 160, "本周三（记忆）", 17)
     + ov(int(140 + 1045 * K), int(110 + (598 - 140) * K), 165, "下周一（多智能体）", 17)
     + at(80, 520, 1120, "红框：长期记忆和检索长期记忆<b>本周三</b>讲（记忆一讲）；在多智能体之间分区<b>下周一</b>讲（多智能体一讲）。<br>" + TAXO, cls="cap", style="font-size:17px")
     + credit("https://www.langchain.com/blog/context-engineering-for-agents"), css=CSS)

page(75, "小结", "Recap",
     bul(50, 140, 740, ["事件日志、记忆、压缩、观察遮蔽、上下文隔离，是上下文管理的几个关键设计模式。",
                        "真实系统把这些模式组合起来管理上下文。",
                        "上下文工程由两条核心原则驱动：<b>保持上下文聚焦</b>，<b>保持连续性</b>。"], 25)
     + box(860, 175, 330, 375, "border:6px solid #187a18")
     + at(870, 190, 310, "上下文管理器<br>" + en("Context Manager", 16), "font-size:34px;font-weight:700;color:#187a18;text-align:center;line-height:1.25")
     + nd(890, 400, 270, 110, "LLM 调用<br>" + en("LLM Call", 15), "llm", 30)
     + ANT, css=CSS)

# ============================== 五、案例：Pi ==============================
divider(76, "案例研究：Pi", "Case Study: Pi", 4)

PI_LOGO = (483, 203, 796, 517)
page(77, "Pi：极简的智能体运行框架", "Pi Minimalist Agent Harness", fig(77, PI_LOGO, 483, 203, 313))

page(78, "Pi 的设计哲学", "Pi Design Philosophy",
     at(60, 130, 1160, "「Pi 是一个极简的智能体运行框架。让 Pi 适应你的工作流，而不是反过来。」", "font-size:27px")
     + at(60, 200, 1160, "Pi 是一个极其基础的运行框架，大家在它上面做了大量扩展，补上其他主流运行框架的全部功能。", "font-size:25px")
     + at(60, 290, 1160, "Pi 缺少的东西：", "font-size:25px")
     + bul(60, 340, 1160, ["没有子智能体", "没有权限检查", "没有计划模式（plan mode）", "没有智能体待办清单", "没有后台运行 bash"], 25))

T79 = """<table class="l6-tab l6-dark" style="left:60px;top:125px;width:740px">
<tr><td style="font-weight:700">内置工具</td><td style="font-weight:700">用途</td></tr>
<tr><td class="mono">read</td><td>读取文本文件和支持的图片</td></tr>
<tr><td class="mono">bash</td><td>运行 shell 命令</td></tr>
<tr><td class="mono">powershell</td><td>在 Windows 上运行 PowerShell 命令</td></tr>
<tr><td class="mono">edit</td><td>对已有文件做精确的文本替换</td></tr>
<tr><td class="mono">write</td><td>创建或覆盖文件</td></tr>
<tr><td class="mono">grep</td><td>搜索文件内容</td></tr>
<tr><td class="mono">find</td><td>用 glob 模式查找路径</td></tr>
<tr><td class="mono">ls</td><td>列出目录内容</td></tr></table>"""
page(79, "Pi 的工具", "Pi Tools",
     T79.replace("<td", '<td style="padding:12px 16px"')
     + bul(850, 140, 400, ["默认只启用 read、bash、edit、write。", "工具膨胀极少。", "其他工具都是 bash 的子集。"], 25)
     + credit("https://pi.dev/docs/latest/cli#tools"), css=CSS)

page(80, "Pi 的智能体循环", "Pi Agent Loop",
     at(100, 150, 1080, "Pi 是 ReAct 式循环：先推理，再执行 JSON 工具调用。", "font-size:27px")
     + at(100, 230, 1080, "上下文按<b>树</b>构建：可以回到之前的某个分支，继续对话的另一条线。", "font-size:27px")
     + fig(80, (180, 393, 944, 588), 260, 400, 764))

page(81, "Pi 的上下文管理", "Pi Context Management",
     at(80, 140, 1100, "1. 事件日志 → LLM 输入的转换<br>2. 通过 skill 文件做渐进式披露<br>3. 压缩", "font-size:30px;line-height:1.75")
     + fig(81, (322, 455, 958, 642), 250, 400, 636)
     + at(250, 600, 760, "LLM 看到的：system（系统提示）｜summary（压缩得到的摘要）｜从 firstKeptEntryId 开始原样保留的消息（usr 用户、ass 助手、tool 工具结果）。", cls="cap")
     + credit("https://pi.dev/docs/latest/compaction"))

page(82, "Pi 的安全", "Pi Safety",
     box(60, 230, 1160, 200, "border:5px solid #f5b400;border-radius:30px")
     + fig(82, (69, 283, 237, 437), 95, 255, 150)
     + at(285, 262, 900, "Pi 以进程本身的权限运行，也没有请求许可的弹窗，所以可以看作一直处在<b>自动模式</b>，没有任何防护。", "font-size:31px;line-height:1.45"))

page(83, "小结", "Recap",
     bul(50, 135, 700, ["Pi 被设计成一个极简的运行框架。", "社区做了好几个扩展。", "默认工具是 bash、read、write 和 edit。",
                        "Pi 是 ReAct 式智能体。", "上下文靠事件日志、渐进式披露和压缩来管理。", "Pi 没有内置任何安全防护。"], 24)
     + fig(83, (850, 203, 1168, 517), 840, 210, 318))

# ============================== 总结 ==============================
divider(84, "总结", "Summary", None)

page(85, "总结", "Summary",
     bul(60, 150, 1160, ["✅ 回顾：工作流与智能体", "✅ 工作流设计模式", "✅ 智能体设计模式：推理 / 行动",
                         "✅ 智能体设计模式：上下文", "✅ 案例研究：Pi"], 29))

page(86, "", "",
     at(60, 270, 1160, "<i class='red' style='font-weight:700'>记得</i>周三来上课，我们讲<b class='red'>记忆</b>！<br>"
        + en("Remember to come to class Wednesday where we will talk about Memory!", 22), "font-size:50px;text-align:center;line-height:1.4"))

d.run()
