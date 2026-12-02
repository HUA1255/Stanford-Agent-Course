"""CS329Z Lecture 05 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 05 · 框架与编排")
crop, fig, page = d.crop, d.fig, d.page

BOTTOM = 655  # 图片底边不超过这里（下面是左下角译制标记）

# 本讲自己的样式：类名加前缀 l5-，不和共享库的绝对定位类重名
CSS = """
.l5-card { position:absolute; border-radius:22px; border:3px solid; padding:18px 22px; }
.l5-card h3 { font-size:30px; text-align:center; line-height:1.2; margin-bottom:14px; }
.l5-card li { font-size:21px; line-height:1.45; margin-left:24px; }
.l5-dot { position:absolute; border-radius:50%; display:flex; align-items:center; justify-content:center;
  color:#fff; font-size:17px; text-align:center; line-height:1.2; }
.l5-tab td { border:1px solid #888; padding:7px 10px; font-size:17px; }
.l5-box { position:absolute; border:2.5px solid #111; border-radius:14px; }
.l5-pill { position:absolute; color:#fff; font-size:17px; border-radius:8px; border:2px solid #111;
  display:flex; align-items:center; justify-content:center; }
"""


def fit_w(box, y, wmax):
    bw, bh = box[2] - box[0], box[3] - box[1]
    return min(wmax, int((BOTTOM - y) * bw / bh))


def fr(n, box, notes, y=120, wmax=860, x=30, size=17, gap=30):
    """左图右注。"""
    w = fit_w(box, y, wmax)
    nx = x + w + gap
    return fig(n, box, x, y, w) + at(nx, y + 5, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, box, notes, y=120, w=1150, size=17, x=None):
    """上图下注（图水平居中）。"""
    bw, bh = box[2] - box[0], box[3] - box[1]
    h = int(w * bh / bw)
    x = (1280 - w) // 2 if x is None else x
    return fig(n, box, x, y, w) + at(50, y + h + 15, 1180, notes, f"font-size:{size}px")


def P(t):
    return f'<p class="h">{t}</p>'


def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


# 原页右下角的红色「备用页」标签
BACKUP = at(690, 675, 470, "备用页：现场演示做不了时才用 " + en("backup slide", 13),
            "background:var(--accent);color:#fff;font-size:15px;padding:4px 14px;border-radius:16px 0 0 0;text-align:center")


def demo(n, zh, en_title, body):
    """现场演示的备用页：代码截图 + 中文说明 + 「备用页」标签。代码原样保留英文。"""
    page(n, zh, en_title, body + BACKUP, css=CSS)


def bigtitle(zh, en_title, y=250):
    return at(60, y, 1160, zh + "<br>" + en(en_title, 26), "font-size:54px;font-weight:700;text-align:center;line-height:1.35")


TABS = [("“工程化”智能体？", "“Engineer” Agents?"), ("工作流", "Workflows"), ("智能体运行框架", "Agent Harnesses"),
        ("编排", "Orchestration"), ("最佳实践", "Best Practices")]


def divider(n, zh, en_title, active):
    """大节分隔页：大标题 + 底部五段进度条（当前节红色；active=None 表示全黑）。"""
    bar = ""
    for i, (a, b) in enumerate(TABS):
        x = 60 + i * 236
        c = "var(--accent)" if i == active else "#111"
        bar += box(x, 560, 220, 0, f"border-top:5px solid {c}")
        bar += at(x, 574, 220, a + "<br>" + en(b, 14), "font-size:18px;text-align:center;line-height:1.35")
    page(n, "", "", bigtitle(zh, en_title, 230) + bar)


def section(n, zh, en_title, backup=False, y=280):
    """小节标题页（原页只有一行标题）。"""
    body = bigtitle(zh, en_title, y) + (BACKUP if backup else "")
    page(n, "", "", body)


def live(n):
    page(n, "", "", '<div class="l5-dot" style="left:300px;top:322px;width:56px;height:56px;background:#e8251a"></div>'
         + at(380, 300, 700, "现场编程演示<br>" + en("Live Programming Demo", 24), "font-size:48px;line-height:1.3"), css=CSS)


# ---------------- 框架全景（光谱）图 ----------------
COLS = [(200, "大系统里的<br>一小部分", "模型 " + en("Model", 17), "OpenAI API<br>Anthropic API<br>LiteLLM<br>…"),
        (640, "逻辑与编排<br>写在程序里", "工作流 / 复合 AI 系统<br>" + en("Workflow or Compound AI System", 15), "DSPy<br>LangGraph<br>…"),
        (1080, "控制流<br>由 AI 模型负责", "智能体 " + en("Agent", 17), "SWE-agent<br>OpenHands<br>…")]
FRAMES = {"all": (25, 178, 1230, 470), "top": (25, 112, 1230, 56),
          "wf": (470, 178, 340, 470), "ag": (915, 178, 335, 470)}


def frame(k, label=None, lx=None, ly=None):
    x, y, w, h = FRAMES[k]
    h_ = box(x, y, w, h, "border:4px solid var(--accent);border-radius:22px")
    if label:
        h_ += at(lx, ly, 160, label, "font-size:20px;font-weight:700;color:var(--accent);text-align:center")
    return h_


def here(x, y):
    return at(x, y, 120, "📍 你在这里", "font-size:18px;font-weight:700;color:#fff;background:var(--accent);border-radius:14px;padding:6px 8px;text-align:center")


def landscape(top=True, extra="", tools=True, ytop=0, label=True):
    h = ""
    if top:
        h += at(45, 122, 560, "<b class='red'>可靠性 " + en("Reliability", 15) + "：</b>Temporal、…", "font-size:22px")
        h += at(630, 122, 450, "<b class='red'>可观测性 " + en("Observability", 15) + "：</b>Langfuse、MLflow、…", "font-size:22px")
    elif label:
        h += at(200, 120, 880, "控制流（自主程度）的光谱 " + en("Spectrum of Control Flow (Agency)", 16), "font-size:22px;text-align:center")
        h += box(200, 160, 880, 0, "border-top:3px solid #111") + at(1070, 147, 20, "▶", "font-size:18px")
    y = 300 + ytop
    h += box(200, y, 880, 0, "border-top:6px solid #111")
    for x, desc, name, tl in COLS:
        h += at(x - 120, y - 105 + (0 if desc.count("<br>") else 20), 240, desc, "font-size:19px;text-align:center;line-height:1.3")
        h += f'<div class="l5-dot" style="left:{x - 14}px;top:{y - 11}px;width:28px;height:28px;background:#111"></div>'
        h += at(x - 150, y + 28, 300, name, "font-size:23px;text-align:center;line-height:1.3")
        if tools:
            h += at(x - 120, y + 110, 240, tl, "font-size:20px;text-align:center;line-height:1.5")
    return h + extra


def lpage(n, extra, top=True, zh="框架全景", en_title="Framework Landscape"):
    page(n, zh, en_title, landscape(top) + extra, css=CSS)


# ---------------- AI 系统三支柱 ----------------
PILLARS = [("数据<br>" + en("Data", 18), "#56bdf9", "#0b4f8a", ["训练数据", "Rollout（轨迹）", "示范", "人类反馈", "…"]),
           ("系统或模型<br>" + en("System or Model", 18), "#5fd33a", "#1d6b0a", ["语言模型", "复合 AI 系统 / 工作流", "智能体系统", "…"]),
           ("评测 + 指标<br>" + en("Evaluation + Metric", 18), "#fa9b8c", "#b3140a", ["通过率", "精确匹配", "LLM 评审", "成本 / 延迟", "…"])]


def pillars(focus=None, label=None, y=125):
    h = ""
    for i, (t, bg, bd, items) in enumerate(PILLARS):
        op = 1 if (focus is None or i == focus) else 0.25
        h += (f'<div class="l5-card" style="left:{70 + i * 395}px;top:{y}px;width:355px;height:440px;background:{bg};border-color:{bd};opacity:{op}">'
              f'<h3 style="color:{bd}">{t}</h3><ul>' + "".join(f"<li>{s}</li>" for s in items) + "</ul></div>")
    if label:
        h += at(60, y + 460, 1160, label, "font-size:28px;font-weight:700;color:var(--accent);text-align:center")
    return h


# ---------------- LangGraph 示意图 ----------------
NODES = {"S": (130, 400), "E": (1150, 400), "A": (450, 290), "B": (790, 290), "C": (450, 510)}


def svg_lines(lines):
    s = '<svg class="abs" style="left:0;top:0" width="1280" height="720">'
    for a, b, dash, color in lines:
        (x1, y1), (x2, y2) = a, b
        da = 'stroke-dasharray="8 6"' if dash else ""
        s += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3" {da}/>'
    return s + "</svg>"


def lg(step):
    """LangGraph 工作流示意：1 只有状态；2 加开始/结束；3 加节点（读写状态）；4 加边；5 完整图。"""
    h = at(330, 118, 620, "<b>状态 State</b> 是整张图共享的工作区。可以把它看成图会修改的一个对象。",
           "background:#0aa5f5;color:#fff;font-size:21px;padding:8px 16px;border:2px solid #0b4f8a;border-radius:6px;line-height:1.4")
    h += box(40, 215, 1200, 370, "border:4px solid #1b4f8a;border-radius:30px")
    lines = [((640, 196), (640, 213), False, "#1b4f8a")]
    if step == 3:
        lines += [((560, 200), (NODES["A"][0] + 20, NODES["A"][1] - 30), False, "#e8251a"),
                  ((600, 200), (NODES["C"][0] + 10, NODES["C"][1] - 35), False, "#e8251a"),
                  ((720, 200), (NODES["B"][0] - 10, NODES["B"][1] - 35), False, "#e8251a")]
    if step >= 4:
        S, E, A, B, C = (NODES[k] for k in "SEABC")
        lines += [(S, A, False, "#111"), (S, C, False, "#111"), (A, B, False, "#111"), (B, E, False, "#111"),
                  (C, B, True, "#111"), (C, E, True, "#111")]
    h += svg_lines(lines)
    if step >= 2:
        for k, t in (("S", "开始<br>Start"), ("E", "结束<br>End")):
            x, y = NODES[k]
            h += f'<div class="l5-dot" style="left:{x - 50}px;top:{y - 50}px;width:100px;height:100px;background:#111">{t}</div>'
    if step >= 3:
        for k in "ABC":
            x, y = NODES[k]
            h += f'<div class="l5-dot" style="left:{x - 35}px;top:{y - 35}px;width:70px;height:70px;background:#e8251a"></div>'
    if step == 2:
        h += at(300, 380, 680, "每张图都需要一个开始节点和一个结束节点", "font-size:24px;text-align:center")
    if step == 3:
        h += at(330, 600, 900, "节点是函数：从共享状态读、向共享状态写", "font-size:22px;color:var(--accent)")
    if step == 4:
        h += at(560, 540, 500, "边定义控制流", "font-size:22px")
        h += at(560, 600, 500, "有些边是<u>条件边</u>（虚线）", "font-size:22px")
    return h


# ---------------- Temporal 执行模型 ----------------
def temporal(step):
    h = at(110, 112, 400, "你的代码（客户端）" + en(" Your Code (Client)", 15), "font-size:22px;text-align:center")
    h += box(60, 150, 500, 130, "border:2.5px solid #111;border-radius:14px")
    pts = [(130, 225), (240, 185), (350, 225), (460, 190)]
    if step >= 2:
        h += svg_lines([(pts[i], pts[i + 1], False, "#12a58c") for i in range(3)])
    for x, y in pts:
        h += f'<div class="l5-dot" style="left:{x - 30}px;top:{y - 30}px;width:60px;height:60px;background:#e8251a;border:2px solid #111"></div>'
    h += at(40, 290, 540, "活动（Activity）是可能失败的功能单元。", "font-size:20px;color:#e8251a;text-align:center")
    if step >= 2:
        h += at(40, 322, 540, "工作流（Workflow）把活动串起来。", "font-size:20px;color:#12a58c;text-align:center")
    h += box(640, 120, 0, 530, "border-left:3px solid #111")
    if step >= 3:
        h += at(820, 112, 300, "服务端 " + en("Server", 15), "font-size:24px;text-align:center")
        h += box(130, 380, 380, 250, "border:2.5px solid #111;border-radius:14px")
        for i, (c, t) in enumerate((("#e8251a", "活动 Worker<br>" + en("Activity Workers", 13)), ("#12a58c", "工作流 Worker<br>" + en("Workflow Workers", 13)))):
            x = 160 + i * 180
            for k in range(3):
                h += box(x + 12 - k * 6, 395 + k * 6, 110, 110, f"background:{c};border:2px solid #111;border-radius:8px")
            h += at(x - 15, 530, 170, t, "font-size:17px;text-align:center;line-height:1.3")
        h += at(130, 596, 380, "Workers（执行代码的进程）", "font-size:15px;text-align:center")
    if step >= 4:
        h += box(760, 160, 380, 170, "border:2.5px solid #111;border-radius:14px")
        h += f'<div class="l5-pill" style="left:775px;top:172px;width:350px;height:56px;background:#e8251a">活动队列 Activity Queue</div>'
        h += f'<div class="l5-pill" style="left:775px;top:238px;width:350px;height:56px;background:#12a58c">工作流队列 Workflow Queue</div>'
        h += at(760, 300, 380, "任务队列 Task Queue", "font-size:16px;text-align:center")
        h += at(855, 350, 190, "执行历史<br>与状态", "font-size:18px;text-align:center;line-height:1.3;border:2.5px solid #111;border-radius:12px;padding:12px 0")
        h += svg_lines([((940, 440), (940, 500), False, "#111"), ((960, 500), (960, 440), False, "#111")])
        h += box(890, 505, 120, 80, "border:2.5px solid #111;border-radius:50% / 25%;background:#fff")
        h += at(830, 595, 240, "存储 Storage", "font-size:20px;text-align:center")
    return h


# ================= 开场 =================
page(1, "CS 329Z：AI 智能体工程", "CS 329Z: Engineering AI Agents",
     fig(1, (1123, 61, 1212, 192), 1100, 40, 90)
     + at(60, 250, 1160, "框架与编排", "font-size:64px;font-weight:700;color:var(--accent);text-align:center")
     + at(60, 345, 1160, en("Frameworks &amp; Orchestration", 28), "text-align:center")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 150, 1160, [("项目提案 <b>10 月 9 日（周五）23:59</b> 前在 Gradescope 提交！", ["按小组提交，请不要每人各交一份同样的提案！"]),
                         ("本周五前申请 Google 额度！选课学生应该已收到 John 的邮件。", ["你们应该已经能用 Laude 赞助的 OpenRouter 额度！"]),
                         ("作业 1 已发布，<b>10 月 30 日（周五）23:59</b> 截止。", ["尽早开始！这是新作业，而且相当长！"])], 26))

page(3, "快速调查", "Quick Poll",
     at(60, 250, 1160, "这个教室里，谁用过", "font-size:44px;text-align:center")
     + fig(3, (392, 361, 816, 465), 420, 340, 400) + at(830, 350, 60, "？", "font-size:64px"))

page(4, "框架里的抽象", "Abstractions in Frameworks",
     at(44, 130, 556, "手写反向传播（Python + NumPy）", "font-size:22px;text-align:center")
     + fig(4, (44, 231, 600, 568), 44, 175, 556)
     + at(719, 130, 469, "用 PyTorch 写反向传播", "font-size:22px;text-align:center")
     + fig(4, (719, 231, 1188, 568), 719, 175, 469)
     + at(44, 540, 556, "前向计算之后，要自己推导并写出 d_pred、d_w、d_b，再手动更新 w、b。", cls="cap")
     + at(719, 540, 469, "前向计算之后只要 loss.backward()，求导由框架完成；optimizer.step() 负责更新。", cls="cap"))

page(5, "", "",
     at(60, 150, 1160, "框架把一部分底层系统细节<b>抽象掉了</b>。", "font-size:40px;text-align:center")
     + at(60, 300, 1160, "在本课程其余部分，你必须实现 / 理解这些<b class='red'>系统细节</b>。", "font-size:40px;text-align:center")
     + at(60, 450, 1160, "今天的目标是学会这些<b class='red'>抽象</b>。", "font-size:40px;text-align:center"))

page(6, "学习目标", "Learning Objectives",
     bul(60, 190, 1160, ["<b class='red'>识别</b>智能体系统工程里常用的框架。",
                         "把这些框架引入的抽象，<b class='red'>对应</b>回本课程讨论过的底层系统设计。",
                         "<b class='red'>评估</b>不同工具对智能体编排和可靠性的用处。"], 28))

AGENDA = [("什么叫“工程化”智能体？", "What does it mean to “Engineer” Agents?", 10),
          ("工作流与程序的框架", "Frameworks for Workflows and Programs", 25),
          ("开源智能体运行框架（harness）", "Open Source Agent Harnesses", 15),
          ("编排与遥测", "Orchestration and Telemetry", 15),
          ("最佳实践与挑战", "Best Practices and Challenges", 15)]
page(7, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, 0, top=170, gap=22))

page(8, "今天想跟着跑代码吗？", "Want to follow along with code today?",
     fig(8, (88, 229, 1192, 491), 88, 190, 1104)
     + at(60, 480, 1160, "本讲的 notebook 大约会用掉不超过 1 美元的 OpenRouter 额度。", "font-size:24px;text-align:center"))

# ================= 一、什么叫“工程化”智能体 =================
divider(9, "什么叫“工程化”智能体？", "What does it mean to “Engineer” Agents?", 0)
page(10, "AI 系统的三根支柱", "Three Pillars of AI Systems", pillars(), css=CSS)
page(11, "AI 系统的三根支柱", "Three Pillars of AI Systems", pillars(1, "AI 系统 " + en("AI System", 18)), css=CSS)
page(12, "AI 系统的三根支柱", "Three Pillars of AI Systems", pillars(None, "AI 系统工程 " + en("AI System Engineering", 18)), css=CSS)

G, B, R, K = "#5fd33a", "#56bdf9", "#fa9b8c", "#fb8fc8"
COURSE = [(("导论：什么是智能体系统？", G), ("面向开发者的 LLM", G)), (("检索增强生成（RAG）", G), ("工具使用与函数调用", G)),
          (("<b>框架与编排</b>（本讲）", G), ("智能体设计模式与脚手架", G)), (("智能体记忆架构", G), ("多智能体系统", G)),
          (("优化", G), ("智能体需要什么数据？", B)), (("数据选择与质量", B), ("评测基础与基准设计", R)),
          (("LLM 评审与评测基础设施", R), ("智能体安全与护栏", K)), (("编程与软件智能体", K), ("主动式智能体", K)),
          (("前沿与开放问题", K), ("", "#fff"))]
tab = "<table class='l5-tab' style='width:860px'>" + "".join(
    "<tr>" + "".join(f"<td style='background:{c};width:50%'>{t}</td>" for t, c in row) + "</tr>" for row in COURSE) + "</table>"
legend = "".join(box(960, 150 + i * 90, 36, 36, f"background:{c}") + at(1010, 148 + i * 90, 240, t, "font-size:22px;line-height:1.3")
                 for i, (c, t) in enumerate(((G, "系统或模型"), (B, "数据"), (R, "评测 + 指标"), (K, "新兴主题"))))
page(13, "本课程", "This Course", at(50, 130, 860, tab, "") + legend, css=CSS)

page(14, "框架全景", "Framework Landscape", landscape(top=False), css=CSS)
lpage(15, frame("all"))
lpage(16, frame("top", "第 3 部分", 1085, 124) + frame("wf", "第 1 部分", 560, 650) + frame("ag", "第 2 部分", 1003, 650))

page(17, "这些框架真的有人用吗？", "Are these frameworks actually used?",
     fig(17, (140, 160, 670, 535), 40, 150, 530)
     + fig(17, (695, 170, 1262, 552), 610, 150, 560)
     + at(40, 540, 530, "GitHub 星标：dspy 38.5k；langgraph 42.8k；temporal 23.5k", cls="cap")
     + at(610, 540, 630, "搜索结果：旧金山 DSPy 开发者职位（1,135 个职位列表，年薪 26–32 万美元一档）；Indeed「现招 2000 个 LangGraph 职位」（共 2610 个）。", cls="cap"))

page(18, "小结", "Recap",
     bul(60, 160, 1160, ["工程化 AI 系统需要三个核心组件：<b>数据、系统、评测</b>。",
                         "AI 系统的自主程度光谱：模型 ➡ 工作流 ➡ 智能体。",
                         "光谱的每一层都有对应的框架。",
                         "有些框架专门用来提高智能体的<b>可靠性</b>和<b>可观测性</b>。"], 27))

# ================= 二、工作流与程序的框架 =================
divider(19, "工作流与程序的框架", "Frameworks for Workflows and Programs", 1)
lpage(20, frame("wf") + here(830, 520))
page(21, "", "", fig(21, (268, 240, 1012, 480), 268, 240, 744))

CARDS = [("签名 Signatures", "（What：做什么）", "严格定义语言模型的输入 / 输出。"),
         ("模块 Modules", "（How：怎么做）", "把签名和程序逻辑组合成可调用的函数。"),
         ("优化器 Optimizers", "", "改进程序的提示词或权重，让指标最大化。")]
page(22, "DSPy 的三个核心概念", "Signatures · Modules · Optimizers",
     "".join(at(100, 130 + i * 175, 1080, f"<span style='font-size:34px'>{a}</span> <i class='red' style='font-size:26px'>{b}</i><br>{c}",
                "font-size:24px;line-height:1.6;border:2.5px solid #111;border-radius:20px;padding:14px 30px;height:155px")
             for i, (a, b, c) in enumerate(CARDS)))
live(23)

section(24, "签名", "Signatures", backup=True)
demo(25, "签名", "Signatures",
     fr(25, (126, 158, 1226, 596), "最简单的签名是<b>字符串签名</b>：<span class='mono'>\"message -> response\"</span>（输入 message，输出 response）。<br><br>"
        "用 <span class='mono'>dspy.Predict</span> 包起来，就是一个小聊天程序。<br><br>输入：Hello, how are you?<br>输出：Hello! I'm doing well—thanks for asking. How are you today?"))
demo(26, "签名", "Signatures",
     fr(26, (75, 149, 1196, 608), "签名很适合<b>结构化</b>输入输出：<span class='mono'>\"message -> sentiment\"</span>。<br><br>"
        "三句话（I am very happy / angry / confused today!）的输出：positive、Negative、negative。<br><br>"
        "<span class='red'>图中红字：这几个输出格式不统一，不好……</span>（大小写不一致）"))
demo(27, "签名", "Signatures",
     fr(27, (303, 137, 977, 624), "可以给字段加<b>类型</b>：<br><span class='mono'>sentiment: Literal['positive','negative','neutral']</span>，再加一个 <span class='mono'>confidence: float</span>。<br><br>"
        "同样三句话的输出：<br>positive，置信度 0.98<br>negative，0.9<br>negative，0.86"))
demo(28, "签名", "Signatures",
     fr(28, (337, 31, 1244, 640), "签名复杂起来时，改用<b>签名类</b> <span class='mono'>ExtractEvent(dspy.Signature)</span>。<br><br>"
        "docstring「Extract event details from an email.」的作用相当于系统提示词。<br><br>"
        "输入：email<br>输出：event_name、date、start（描述「24-hour clock」）、duration_minutes，都可以是 None。<br><br>"
        "例：We have a meeting scheduled for this Friday, October 9th at 10 AM PST.<br>→ meeting，2026-10-09，10:00，时长 None。", size=16))

section(29, "模块", "Modules", backup=True)
demo(30, "模块", "Modules",
     fb(30, (91, 174, 1189, 546), "有时你想换掉默认的 Predict，用别的推理策略：<span class='mono'>dspy.ChainOfThought(ExtractEvent)</span>。"
        "输出多了一个 reasoning 字段：先推理，再给其他字段。抽取结果与 Predict 相同：meeting、2026-10-09、10:00。", w=1100))
demo(31, "模块", "Modules",
     fb(31, (79, 200, 1201, 585), "第二个很小的 LLM 调用，后面要和第一个组合：签名 <span class='mono'>PickEmoji</span>——为日历事件挑一个最能代表它的 emoji。"
        "输入 event_name，输出 emoji（描述「exactly one emoji character」）。输入「Dentist」→ 推理：看牙是医疗类事件，牙齿主题的 emoji 最合适 → 🦷。", w=1100))
demo(32, "模块", "Modules",
     fr(32, (290, 29, 1261, 628), "模块<b>可以组合</b>，也可以包含 Python 逻辑。<br><br>"
        "<span class='mono'>UpdateCalendarFromEmail(dspy.Module)</span>：__init__ 里放两个 ChainOfThought（LLM 调用 1：extract；调用 2：pick_emoji）。<br><br>"
        "forward()：先抽取；事件名、日期、开始时间任一为空 → 返回「no event found in email」。"
        "否则挑 emoji，调用 tinycal.add_event 写入日历（没写时长时 tinycal 默认 1 小时），返回「added to calendar」。", size=16, wmax=760))
demo(33, "模块", "Modules",
     fb(33, (68, 179, 1212, 541), "调用组合模块：会议邮件 → 写入日历（📅 meeting，2026-10-09 10:00），status = added to calendar；"
        "感谢邮件「Thanks for sending the slides, they look great!」→ event = None，status = no event found in email。", w=1100))
demo(34, "模块", "Modules",
     fb(34, (63, 142, 1217, 578), "tinycal 日历（2026 年 10 月 4–10 日）：周五 9 日出现 10:00–11:00 的 meeting。", w=1100))

section(35, "优化器", "Optimizers", backup=True)
demo(36, "优化器", "Optimizers", pillars() )
demo(37, "优化器：数据", "Optimizers: The Data",
     fb(37, (53, 186, 1227, 534), "1. 数据：50 封贴近真实的邮件，带标准答案（gold label，见 data/emails.json）。"
        "示例：Appointment reminder: haircut with Jesse on Wednesday, October 28, 2026 at 2:45pm. It will run for one hour. "
        "→ GOLD：event_name = haircut，date = 2026-10-28，start = 14:45，duration_minutes = 60。"))
demo(38, "优化器：数据", "Optimizers: The Data",
     fb(38, (46, 187, 1234, 533), "转成 dspy.Example：输入是 email，其余字段都是标签。用固定随机种子 0 打乱，前 30 条作训练集，后 20 条作测试集 → 30 train / 20 test。"))
demo(39, "优化器：指标", "Optimizers: The Metric",
     fr(39, (46, 136, 1234, 616), "2. 指标：日期、开始时间、时长<b>三项全部</b>与标准答案一致记 1 分，否则 0 分。event_name 是自由文本，不评分。<br><br>"
        "还返回反馈文字：答错时列出「期望值 / 实际值」。GEPA 会把这段反馈交给反思模型。<br><br>"
        "最后用 dspy.Evaluate 在测试集上评估（8 线程，显示进度条）。", size=16))
demo(40, "优化器", "Optimizers",
     fb(40, (44, 177, 1236, 504), "先做合理性检查：大模型（gpt-5.4-nano，默认 LM）应该能做好。用同一个签名直接预测，测试集 20/20（100.0%）。"))
demo(41, "优化器", "Optimizers",
     fb(41, (18, 189, 1262, 531), "3. 小模型：Gemma 3 12B（经 OpenRouter 调用）。签名不变，只把这个预测器的 LM 换成小模型。"
        "4. 优化前打分：11/20（55.0%）。"))
demo(42, "优化器", "Optimizers",
     fb(42, (40, 273, 1240, 447), "5. 用 GEPA 优化，预算较小（100 次指标调用，约 3 分钟）。大模型（dspy_llm）做反思模型，分析小模型的错误；被调优的是小模型这一边。", w=1180))
demo(43, "优化器", "Optimizers",
     fb(43, (46, 193, 1234, 527), "6. 优化后打分：20/20（100.0%）。输出：small model before: 55.0%　after: 100.0%。"))
demo(44, "优化器", "Optimizers",
     fr(44, (112, 128, 1168, 652), "GEPA 唯一改动的是<b>指令文本</b>。新指令（节选中译）：<br>"
        "给你一封纯文本邮件，从中抽取一个日历事件并输出结构化字段。<br>"
        "<b>输入格式</b>：正文可能有问候、签名、多句话，有时是「预约提醒」。事件名如「Phone Interview」「haircut with Jesse」；"
        "日期如「5 November 2026」「Wednesday, October 28, 2026」；时间如「10:00 AM」「2:45pm」，有时不带时区；时长如「45 minutes」「run for one hour」；没写时区就用 UTC（+00:00）。<br>"
        "<b>输出格式</b>：event_name 用简短标题；date 用 ISO 格式 YYYY-MM-DD；start 用 HH:MM:SS（没时区写 +00:00）；duration_minutes 为整数，邮件没写才输出 null……", size=14))

section(45, "智能体", "Agents", backup=True)
demo(46, "智能体", "Agents",
     fb(46, (33, 185, 1247, 535), "一行代码就是一个智能体：指定输入输出和可用工具，<span class='mono'>dspy.ReAct(\"request -> summary\", tools=tinycal.TOOLS)</span>。"
        "请求：10 月 7 日下午我讲完课后安排 30 分钟和 John 喝咖啡，并给那一周我的每节课加上书本 emoji。（用时 8.3 秒）"
        "结果：给 10 月 5 日、7 日 13:30–14:50 的两节 CS329Z 课加了 📚；安排 10 月 7 日 15:00–15:30 和 John 喝咖啡。", size=16))
demo(47, "智能体", "Agents",
     fb(47, (49, 147, 1231, 595), "日历结果：周一 5 日、周三 7 日的 CS329Z Lecture 带上 📚；周三新增 15:00–15:30 Coffee with John；周五仍是 meeting。", w=1100))
demo(48, "智能体", "Agents",
     fb(48, (48, 187, 1232, 533), "RLM 能处理长上下文：把 data/emails.json 里的所有邮件用分隔线拼成一个 inbox 字符串。"
        "<span class='mono'>dspy.RLM(\"inbox, question -> event_names: list[str], dates: list[str]\", max_iters=8)</span>。"
        "问题：哪些活动在 Gates 楼举行，在哪天？（用时 9.1 秒）答案：['The thesis defense for Wei Zhang']，['Monday, December 7, 2026']。", size=16))

page(49, "ReAct", "ReAct",
     fr(49, (269, 24, 1011, 664), P("ReAct（推理 + 行动）示例") +
        "<p>问题：除了 Apple Remote，还有什么设备能控制它最初设计用来交互的程序？</p>"
        "<p>思考 1：搜索 Apple Remote → 观察：它最初用来控制 Front Row 媒体中心程序。</p>"
        "<p>思考 2：搜索 Front Row → 观察：没找到，相似结果里有「Front Row (software)」。</p>"
        "<p>思考 3：搜索 Front Row (software) → 观察：已停止开发的媒体中心软件。</p>"
        "<p>思考 4：它可以用 Apple Remote 或<b>键盘功能键</b>控制 → 结束，答案：keyboard function keys ✓</p>"
        "<p>注：dspy.ReAct 就是按这种「思考—行动—观察」格式运行。</p>", y=115, size=16)
     + src_line("图片来源：https://arxiv.org/pdf/2210.03629"))
page(50, "RLM（递归语言模型）", "RLM",
     fr(50, (234, 55, 1046, 665), P("RLM 的做法") +
        "<p>超长提示词不直接塞给模型，而是<b>作为变量</b>载入一个 Python 环境（REPL）。</p>"
        "<p>根模型（depth=0）写代码操作这个变量：print 前 100 个字符、按「Chapter 2」切分……</p>"
        "<p>对切出来的片段再调用子 RLM（depth=1），子 RLM 返回的结果回到环境里。</p>"
        "<p>最后 print(FINAL_ANSWER) 给出最终回答。</p>", y=115, size=17)
     + src_line("图片来源（原页所标）：https://arxiv.org/pdf/2210.03629"))

page(51, "DSPy 小结", "DSPy Summary",
     bul(60, 150, 1160, ["<b>签名</b>定义输入 / 输出契约",
                         ("<b>模块</b>负责组合，并规定签名契约用什么方式完成", ["dspy.Predict、dspy.ChainOfThought、dspy.BestOfN……"]),
                         "给定数据和指标，<b>优化器</b>可以改进程序的提示词 / 权重。",
                         ("DSPy 内置了让<b>智能体</b>完成签名的模块", ["dspy.ReAct、dspy.RLM"])], 27))

page(52, "", "", fig(52, (219, 0, 1061, 720), 360, 110, 560))
page(53, "LangGraph 工作流的结构", "Outline of a LangGraph Workflow", lg(1), css=CSS)
page(54, "LangGraph 工作流的结构", "Outline of a LangGraph Workflow", lg(2), css=CSS)
page(55, "LangGraph 工作流的结构", "Outline of a LangGraph Workflow", lg(3), css=CSS)
page(56, "LangGraph 工作流的结构", "Outline of a LangGraph Workflow", lg(4), css=CSS)
page(57, "LangGraph 工作流的结构", "Outline of a LangGraph Workflow", lg(5), css=CSS)

ag = at(330, 118, 620, "<b>状态 State</b>（可以是消息历史）",
        "background:#0aa5f5;color:#fff;font-size:24px;padding:12px 16px;border:2px solid #0b4f8a;border-radius:6px;text-align:center")
ag += box(40, 215, 1200, 370, "border:4px solid #1b4f8a;border-radius:30px")
ag += svg_lines([((640, 190), (640, 213), False, "#1b4f8a"), ((130, 400), (640, 290), False, "#111"),
                 ((640, 290), (1150, 400), True, "#111"), ((610, 300), (610, 480), True, "#111"), ((670, 480), (670, 300), True, "#111")])
for (x, y, t, dd) in ((130, 400, "开始<br>Start", 100), (1150, 400, "结束<br>End", 100)):
    ag += f'<div class="l5-dot" style="left:{x - dd // 2}px;top:{y - dd // 2}px;width:{dd}px;height:{dd}px;background:#111">{t}</div>'
for (x, y, t) in ((640, 290, "LLM"), (640, 490, "工具<br>Tools")):
    ag += f'<div class="l5-dot" style="left:{x - 45}px;top:{y - 45}px;width:90px;height:90px;background:#e8251a">{t}</div>'
ag += at(700, 380, 400, "LLM 和工具之间可以循环任意多次（虚线 = 条件边），最后决定结束", "font-size:18px;color:#444")
page(58, "LangGraph 智能体的结构", "Outline of a LangGraph Agent", ag, css=CSS)
live(59)

section(60, "构建图", "Building the Graph", backup=True)
demo(61, "结构化输入输出", "Structured I/O",
     fb(61, (79, 167, 1201, 553), "LangGraph 里也能用结构化输出：用 pydantic 的 BaseModel 定义 ExtractEvent（字段与 DSPy 版相同，每个字段用 Field(description=…) 说明，"
        "如「short title for the event, e.g. 'Dentist' or 'Meeting'」「24-hour clock」）。<span class='mono'>langchain_llm.with_structured_output(ExtractEvent)</span> 得到输出受约束的 extract_llm。", w=1080))
demo(62, "状态", "State",
     fr(62, (184, 128, 1096, 592), "第一步：定义<b>状态</b>。<br><br><span class='mono'>State(TypedDict)</span> 有两个字段：<br>email: str<br>details: ExtractEvent | None"))
demo(63, "节点", "Node",
     fb(63, (67, 225, 1213, 495), "下一步：写一个<b>节点</b>。节点读入状态，做一些计算，只返回它改动的那部分。"
        "extract 节点用 extract_llm 处理 state[\"email\"]，返回 {\"details\": …}。"))
demo(64, "图", "Graph",
     fig(64, (27, 162, 899, 558), 30, 130, 760)
     + at(30, 490, 760, "构建图：<span class='mono'>StateGraph(State)</span>；add_node(\"extract\", extract)；边 START → extract、extract → END；compile() 编译。", "font-size:17px")
     + fig(64, (964, 102, 1198, 618), 860, 120, 230)
     + at(1100, 300, 160, "可视化结果：<br>__start__<br>→ extract<br>→ __end__", "font-size:16px"))
demo(65, "图", "Graph",
     fb(65, (31, 274, 1249, 446), "调用图：<span class='mono'>graph.invoke({\"email\": \"We have a meeting scheduled for this Friday, October 9th at 10 AM PST.\"})</span>。"
        "返回的是<b>状态</b>：email 原文，加上 details = ExtractEvent(event_name='Meeting', date=2026-10-09, start=10:00 …)。", w=1180))

section(66, "条件边与工作流", "Conditional Edges and Workflows", backup=True)
demo(67, "状态", "State",
     fr(67, (250, 177, 1030, 543), "定义新状态：<span class='mono'>CalendarState</span> 继承 State，再加两个字段：<br>emoji: str<br>status: str", wmax=760))
demo(68, "节点", "Nodes",
     fb(68, (34, 203, 1246, 517), "两个新节点：pick_emoji 让 langchain_llm 只回复一个 emoji 字符，返回 {\"emoji\": …}；"
        "add_to_calendar 取 state[\"details\"]，调用 tinycal.add_event（事件名、日期、开始时间、时长、emoji），返回 {\"status\": \"added to calendar\"}。"))
demo(69, "条件边", "Conditional Edge",
     fb(69, (53, 252, 1227, 468), "条件边：写一个普通 Python 函数 route(state)，返回下一个节点的名字（类型 Literal[\"pick_emoji\", \"__end__\"]）。"
        "事件名、日期、开始时间都有 → \"pick_emoji\"；否则 → END。由普通 Python 决定下一步去哪。"))
demo(70, "图", "Graph",
     fig(70, (64, 143, 846, 611), 30, 125, 700)
     + at(30, 555, 700, "构建图：三个节点 extract、pick_emoji、add_to_calendar；START → extract；extract 之后接条件边 route；pick_emoji → add_to_calendar → END；compile() 得到 update_calendar。", "font-size:16px")
     + fig(70, (970, 72, 1214, 599), 780, 120, 240)
     + at(1040, 200, 210, "实线：普通边<br>虚线：条件边<br><br>extract 之后要么去 pick_emoji，要么直接到 __end__。", "font-size:16px"))
demo(71, "图", "Graph",
     fb(71, (48, 164, 1232, 572), "上：「Dentist Appointment Confirmed, Wednesday October 7th at 11am.」→ 抽出 Dentist Appointment、2026-10-07、11:00，emoji 🦷，status = added to calendar。"
        "下：「CS329Z Open Router Credits have arrived! Please check your inbox.」→ details 各字段都是 None，走条件边直接结束，不写日历。", w=1080, size=16))
demo(72, "图", "Graph",
     fb(72, (41, 135, 1239, 585), "日历：周三 7 日新增 11:00–12:00 🦷 Dentist Appointment。", w=1100))

section(73, "智能体", "Agents", backup=True)
demo(74, "智能体", "Agents",
     fig(74, (25, 284, 863, 436), 30, 200, 780)
     + at(30, 360, 780, "和 DSPy 一样，两行就能做一个智能体：<span class='mono'>from langchain.agents import create_agent</span>；"
          "<span class='mono'>create_agent(langchain_llm, tools=tinycal.TOOLS)</span>。<br><br>右图：__start__ → model；model 和 tools 之间循环（虚线 = 条件边）；最后到 __end__。", "font-size:17px")
     + fig(74, (875, 159, 1253, 595), 860, 125, 330))
demo(75, "智能体", "Agents",
     fb(75, (56, 132, 1224, 643), "请求：「Please move my coffee with John on Oct 7th to be 30 minutes later」（用时 2.7 秒）。日历上 Coffee with John 从 15:00–15:30 改到 15:30–16:00。", w=1000))

page(76, "LangGraph 小结", "LangGraph Summary",
     bul(60, 160, 1160, ["LangGraph 在一张<b>图</b>上操作<b>共享状态</b>",
                         "<b>节点</b>读写状态",
                         "<b>边</b>定义节点之间的控制流",
                         "有些边可以是<b>条件边</b>（用来做分支工作流）",
                         "LangGraph 内置了创建智能体的工具 <span class='red mono'>create_agent</span>"], 27))
page(77, "小结", "Recap",
     bul(50, 150, 760, ["<b>工作流</b>把模型调用、工具和<b>程序逻辑组合</b>成更大的 AI 系统。",
                        "<b>不同框架暴露不同的抽象</b>：DSPy 用签名和模块；LangGraph 用状态、节点和边。",
                        "<b>控制流由我们设计</b>，并决定在哪里交给模型做决定。",
                        "<b>改进需要数据和评测</b>。DSPy 用优化器把这一点做成显式的。"], 24)
     + fig(77, (790, 55, 1200, 640), 870, 110, 350)
     + at(870, 620, 350, "DSPy、LangGraph、LlamaIndex、crewAI……", cls="cap", style="text-align:center"))

# ================= 三、开源智能体运行框架 =================
divider(78, "开源智能体运行框架（harness）", "Open Source Agent Harnesses", 2)
lpage(79, frame("ag") + here(780, 560))
page(80, "什么是智能体运行框架（harness）？", "What is an Agent Harness?",
     zh_slides.components("检索、计算器、代码、搜索、读写记忆……")
     + box(36, 116, 808, 543, "border:4px solid var(--accent);border-radius:16px")
     + src_line("图片来源：CS329Z 第 1 讲 · 导论：什么是智能体系统？"))
page(81, "智能体运行框架之间差在哪？", "What differentiates Agent Harnesses?",
     bul(60, 160, 1160, ["<b>做一个智能体要做很多设计选择</b>：工具、记忆、上下文管理、执行方式。",
                         "<b>不同的运行框架做不同的取舍</b>，以适应各自的任务和运行环境。",
                         "<b>好的运行框架要在任务成功率、成本、延迟和用户控制之间取得平衡。</b>怎样平衡才对，取决于用途。"], 27))
page(82, "Mini SWE-agent", "Mini SWE-Agent",
     fig(82, (350, 155, 915, 370), 420, 110, 440)
     + bul(60, 310, 1160, ["<b>除了 bash 没有任何工具</b>",
                           "<b>历史完全是线性的</b>——智能体的每一步只是追加到消息列表里，仅此而已。",
                           "<b>用 subprocess.run 执行动作</b>——每个动作完全独立（而不是一直开着一个有状态的 shell 会话）"], 25))
page(83, "OpenHands", "Open Hands",
     fig(83, (290, 158, 990, 258), 330, 115, 560)
     + bul(60, 240, 1160, ["<b>每一步都存成一个事件</b>——磁盘上每个事件一个 JSON 文件；每一步发给模型的消息都由这些事件重新构建。",
                           "<b>保持一个持久终端</b>——一个 tmux 会话，所以 cd、环境变量和虚拟环境在命令之间延续。",
                           "<b>卡住时会自己停下</b>——同样的动作和结果重复 4 次，检测器就结束这次运行。"], 25))
page(84, "Pi Agent", "Pi Agent",
     fig(84, (575, 98, 705, 219), 1080, 30, 100)
     + bul(60, 160, 1160, ["<b>只有四个工具</b>——read、write、edit、bash，系统提示词不到 1,000 个 token。",
                           "<b>没有权限系统</b>——你用什么权限启动它，它就带着什么权限运行。",
                           "<b>历史存成树，不是列表</b>——可以回到更早的某条消息，从那里分叉。",
                           "<b>刻意保持简单</b>——没有计划模式，也没有子智能体工具。"], 25))
page(85, "OpenClaw", "Open Claw",
     fig(85, (383, 80, 897, 225), 880, 30, 330)
     + bul(60, 165, 1160, ["<b>每 30 分钟自己醒一次</b>——按计划运行一次「心跳」回合；不想说话时回复 NO_REPLY。",
                           "<b>作为一个长期运行的 Gateway 进程</b>——由一个进程掌管所有聊天渠道。",
                           "<b>用 Markdown 文件构建身份</b>——AGENTS.md、SOUL.md、IDENTITY.md、USER.md 和 MEMORY.md 注入系统提示词。",
                           "<b>每晚整理记忆</b>——凌晨 3 点，后台任务通读当天的笔记，把值得保留的部分移进 MEMORY.md。"], 24))
page(86, "运行框架的差别可以很大", "The Harness can make a big difference",
     fr(86, (181, 164, 1099, 635), P("Terminal-Bench 2：同一模型换不同运行框架") +
        "<p>左：每次运行的成本（美元）；右：成功率。</p>"
        "<p><b>Claude Fable 5</b>：Pi 71.1%（$1.08）；Codex 72.2%（$0.98）；Claude Code 75.6%（$1.55）</p>"
        "<p><b>Claude Opus 4.8</b>：Pi 72.2%（$0.76）；Codex 72.2%（$0.85）；Claude Code 68.9%（$0.90）</p>"
        "<p><b>Claude Sonnet 4.6</b>：Pi 65.6%（$0.61）；Codex 63.3%（$0.55）；Claude Code 62.2%（$0.67）</p>"
        "<p><b>Claude Haiku 4.5</b>：Pi 47.8%（$0.25）；Codex 31.1%（$0.21）；Claude Code 41.1%（$0.25）</p>"
        "<p>绿框：该模型下表现最好的组合。</p>", size=15)
     + src_line("图片来源：https://arena.ai/blog/coding-agents-harness-tax"))
page(87, "Meta-Harness", "Meta-Harness",
     fb(87, (118, 166, 1162, 495), "图 2（中译）：Meta-Harness 搜索循环。(1) 智能体读取一个文件系统，里面有此前所有候选的源代码、执行轨迹和分数，提出一个新的运行框架（harness）代码；"
        "(2) 在评测任务上评估它；(3) 所有日志（提出的代码、推理轨迹、评测分数）存进文件系统的一个新目录，然后循环往复。", w=1040, y=130)
     + src_line("图片来源：https://arxiv.org/pdf/2603.28052"))
page(88, "Meta-Harness", "Meta-Harness",
     fb(88, (114, 175, 1166, 495), "图 1（中译）：（左）在文本分类上，Meta-Harness 超过此前最好的人工设计运行框架（ACE）和现有的文本优化器（TTT-Discover、OpenEvolve），只用 4 次评估就追平次优方法的最终准确率。"
        "（右）在 TerminalBench-2 上，Meta-Harness 超过所有已报告的 Claude Haiku 4.5 运行框架：Meta-Harness 37.6%，Goose 35.5%，Terminus-KIRA 33.7%，Mini-SWE-Agent 29.8%，Terminus-2 28.3%，Claude Code 27.5%。", w=1040, y=130, size=16)
     + src_line("图片来源：https://arxiv.org/pdf/2603.28052"))
page(89, "把这些合起来看", "Bringing it together",
     bul(60, 170, 1160, ["<b>构建智能体没有唯一正确的方法。</b>",
                         "在本课程里，你会亲手试验所有这些设计决策。",
                         "说不定你能做出下一个流行的智能体运行框架 :D"], 28))

# ================= 四、编排与遥测 =================
divider(90, "编排与遥测", "Orchestration and Telemetry", 3)
lpage(91, frame("top") + here(1110, 40))
page(92, "为什么需要编排 / 遥测？", "Why is orchestration/telemetry needed?",
     fr(92, (129, 121, 1151, 638), P("METR：不同 LLM 有 50% 把握完成的软件任务长度") +
        "<p>横轴：LLM 发布日期（2020–2026）；纵轴：任务时长（按<b>人类</b>完成所需时间，对数坐标，4 秒到 16 小时）。</p>"
        "<p>从 GPT-2、GPT-3、GPT-3.5、GPT-4、GPT-4o，到 o1、o3，再到 Claude Opus 4.6 和 Claude Mythos Preview（早期），能完成的任务越来越长。</p>"
        "<p>纵轴左侧的参照任务：回答问题、数段落词数、在网上查事实、训练分类器、训练对抗鲁棒的图像模型、优化缩小语言模型。</p>"
        "<p>16 小时以上的测量不可靠（灰色阴影区）。</p>", size=15)
     + src_line("图片来源：https://metr.org/time-horizons/"))
page(93, "为什么需要编排 / 遥测？", "Why is orchestration/telemetry needed?",
     bul(60, 180, 1160, ["智能体会长时间运行（虽然上一页说的是「人类时间」），支撑它们的基础设施必须可靠。",
                         "有日志和可观测性工具，调试会方便很多。",
                         "这些都是优秀软件工程实践用惨痛教训换来的经验，同样适用于智能体。"], 27))
page(94, "", "", fig(94, (300, 120, 980, 570), 340, 120, 600))
page(95, "Temporal 的执行模型", "Temporal Execution Model", temporal(1), css=CSS)
page(96, "Temporal 的执行模型", "Temporal Execution Model", temporal(2), css=CSS)
page(97, "Temporal 的执行模型", "Temporal Execution Model", temporal(3), css=CSS)
page(98, "Temporal 的执行模型", "Temporal Execution Model", temporal(4), css=CSS)
live(99)

section(100, "持久工作流", "Durable Workflows", backup=True)
demo(101, "做一个持久工作流：活动", "Making a Durable Workflow: Activities",
     fr(101, (309, 130, 971, 654), "活动是可能失败的功能单元，由工作流来编排。这里复用 DSPy 的抽取模块和 emoji 模块，定义三个 <span class='mono'>@activity.defn</span>：<br><br>"
        "<b>extract_event</b>：抽不出事件名 / 日期 / 开始时间就返回 None，否则返回 title、date、start、duration_minutes；<br><br>"
        "<b>select_emoji</b>：返回 emoji；<br><br><b>add_to_calendar</b>：调用 tinycal.add_event，返回 \"added to calendar\"。"))
demo(102, "做一个持久工作流：工作流", "Making a Durable Workflow: Workflow",
     fr(102, (105, 153, 1175, 632), "工作流相当于 UpdateCalendarFromEmail.forward，每个可能失败的调用外面都包一层 execute_activity。<br><br>"
        "工作流本身必须是<b>确定性</b>的（自己不调 LLM、不做 I/O），因为 Temporal 会按记录重新运行它。<br><br>"
        "重试策略：初始间隔 1 秒，最多 5 次；每个活动超时 1 分钟。没抽到事件 → 返回「no event found in email」。", size=16))
demo(103, "做一个持久工作流：Worker", "Making a Durable Workflow: Worker",
     fb(103, (66, 193, 1214, 592), "Worker 是真正执行工作流和活动的进程：Worker(client, task_queue=\"calendar\", workflows=[CalendarWorkflow], "
        "activities=[三个活动], activity_executor=ThreadPoolExecutor(4))，再用 asyncio.create_task 在后台运行。", w=1100))
demo(104, "做一个持久工作流：运行", "Making a Durable Workflow: Run it",
     fr(104, (105, 166, 1175, 620), "运行：每一步都有记录，打开 http://localhost:8233，点 calendar-1 查看。<br><br>"
        "两封邮件：<br>「Office hours are Thursday October 8th at 3pm」→ added to calendar<br>"
        "「Thanks for sending the slides, they look great!」→ no event found in email"))
demo(105, "做一个持久工作流", "Making a Durable Workflow",
     fb(105, (47, 154, 1233, 602), "日历：周四 8 日新增 15:00–16:00 Office hours。", w=1100))
demo(106, "做一个持久工作流", "Making a Durable Workflow",
     fb(106, (31, 223, 1249, 497), "Temporal 网页界面的时间线（Timeline）：最上面是工作流从开始到结束的总条，下面依次是 extract_event、select_emoji、add_to_calendar 三个活动各自的执行时间段。"))

section(107, "重试", "Retries", backup=True)
demo(108, "重试不稳定的活动", "Retrying Flaky Activities",
     fb(108, (95, 192, 1185, 528), "这个活动模拟一个不稳定的服务：前两次失败（抛出 RuntimeError(\"503 Service Unavailable\")），第三次才成功。"
        "用 <span class='mono'>@activity.defn(name=\"select_emoji\")</span> 注册——活动按名字匹配，所以它会顶替原来的 select_emoji。", w=1100))
demo(109, "重试不稳定的活动", "Retrying Flaky Activities",
     fr(109, (166, 163, 1114, 622), "活动会失败：限流、超时、网络不稳。服务端按 RetryPolicy 替你重试。<br><br>"
        "新建一个 task_queue=\"retries\" 的 worker，用不稳定版的 flaky_select_emoji。<br><br>"
        "邮件：Go for a walk on Tuesday, October 6, 2026 at 9am, should take 30 minutes.（用时 4.1 秒）<br><br>"
        "输出：select_emoji attempt 1、2、3，最后 'added to calendar'。", size=16))
demo(110, "重试不稳定的活动", "Retrying Flaky Activities",
     fb(110, (69, 167, 1211, 602), "日历：周二 6 日新增 9:00–9:30 Go for a walk。", w=1100))
demo(111, "重试不稳定的活动", "Retrying Flaky Activities",
     fb(111, (53, 256, 1227, 529), "时间线：select_emoji 一行标着「3」，表示第 3 次尝试才成功（前两次失败的部分显示为红色）；之后 add_to_calendar 完成。时间轴刻度到大约 2.9 秒。"))

section(112, "基于服务端的编排", "Server Based Orchestration", backup=True)
demo(113, "基于服务端的计时", "Server Based Timing",
     fr(113, (174, 141, 1106, 645), "先把事件加进日历，再睡到该提醒的时候。一个工作流可以用一行代码睡上几个月甚至几年。<br><br>"
        "ReminderWorkflow.run：先作为子工作流运行 CalendarWorkflow，然后 workflow.sleep(seconds)，最后返回「Reminder! (邮件原文)」。<br><br>"
        "worker 的 task_queue 是 \"reminders\"。", size=16))
demo(114, "基于服务端的计时", "Server Based Timing",
     fb(114, (67, 202, 1213, 518), "启动工作流（邮件：Lab meeting on Thursday, October 8th, 2026 at 11am for 60 minutes.，睡 20 秒）。等日历步骤完成后，在睡眠中途杀掉 worker（等 10 秒后 cancel）。"
        "查询状态：workflow status: RUNNING——一个 worker 都没活着，工作流仍然算在运行。"))
demo(115, "基于服务端的计时", "Server Based Timing",
     fb(115, (107, 155, 1173, 565), "把 worker 重新启动：定时器触发，工作流完成。LLM 步骤不会重跑，它们的结果已经记录下来。"
        "输出：Reminder! (Lab meeting on Thursday, October 8th, 2026 at 11am for 60 minutes.)；10 月 8 日的事件是 ['Lab meeting', 'Office hours']——只有一个 Lab meeting，没有写两次。", w=1066, size=16))
demo(116, "基于服务端的计时", "Server Based Timing",
     fb(116, (31, 131, 1249, 589), "日历：周四 8 日 11:00–12:00 Lab meeting，只有一条。", w=1100))
demo(117, "基于服务端的计时", "Server Based Timing",
     fb(117, (29, 224, 1251, 496), "时间线：CalendarWorkflow 很快完成；下面黄色的一条「1 (20s)」是 20 秒的定时器，整个工作流跨度约 20 秒。"))

section(118, "其他可观测性框架", "Additional Observability Frameworks")
page(119, "MLflow", "MLFlow",
     fr(119, (270, 0, 1219, 699), "MLflow 的追踪界面：一次 DSPy 调用（LM.__call__，0.01s）。<br><br>Inputs：prompt「Please tell me what MLflow is for.」，messages 为 null。<br><br>"
        "Outputs：「MLflow is an open-source platform used to manage the end-to-end machine learning lifecycle…」（模型的回答）", y=110)
     + src_line("图片来源：https://notebooks.databricks.com/devrel/mlflow/2024-11-27-dspy.html"))
page(120, "LangSmith", "LangSmith",
     fr(120, (206, 0, 1074, 720), "LangSmith：ProductionTraces 项目。<br><br>总运行 578 次；总 token 23,010；延迟 P99 1.20s、P50 3.20s（原图如此）；反馈 helpfulness 1.00、coherence 1.00……<br><br>"
        "表格列出每次 LLMChain 运行的输入、延迟和反馈分；右侧可按反馈、状态、延迟、token 数等筛选。", y=110)
     + src_line("图片来源：https://www.langchain.com/blog/announcing-langsmith"))
page(121, "Langfuse", "LangFuse",
     fr(121, (179, 119, 1101, 658), "Langfuse 看板：<br><br>模型延迟（50 / 75 / 90 百分位）；模型用量（按模型的成本）；按类型统计的观测数。<br><br>"
        "模型成本合计 $57.44；追踪 4.78K 条；评分 12.32K 条（如 answer-fit、politeness 等评测）。", wmax=830)
     + src_line("图片来源：https://langfuse.com/"))
page(122, "小结", "Recap",
     bul(60, 170, 1160, ["<b>编排让智能体保持可靠</b>",
                         "<b>可观测性让调试和监控成为可能</b>",
                         "把软件工程的最佳实践和工具拿过来，同样适用于智能体工程。",
                         "搭建评测、监控、持久执行等，正是「<b>做出</b>智能体」和「<b>工程化</b>智能体」的分别。"], 27))

# ================= 五、最佳实践与挑战 =================
divider(123, "最佳实践与挑战", "Best Practices and Challenges", 4)
page(124, "保持简单", "Keep it Simple",
     landscape(top=False, tools=False, ytop=-80, label=False)
     + bul(60, 360, 1160, ["你不一定总要做一个智能体。有时工作流才是这个任务的正确选择。",
                           "真要做智能体时，仔细想好应该给它哪些工具。",
                           "如果你有大量数据，甚至可以端到端地优化一个模型。"], 24), css=CSS)
page(125, "让失败可观测、可恢复", "Make Failures Observable and Recoverable",
     bul(50, 130, 760, ["追踪模型调用、工具调用、状态变化和错误。",
                        "设置超时、重试上限和执行预算。",
                        "记录输出，诊断失败。",
                        "监控系统的状态。"], 24)
     + fig(125, (840, 105, 1160, 490), 900, 115, 280)
     + fig(125, (208, 504, 1138, 623), 120, 460, 930)
     + at(120, 590, 930, "可以把错误抛回给智能体，让它再试一次。（截图：Claude Code 里一条 bash 命令被拦截，报错信息交回给模型）", "font-size:18px"))
page(126, "例子：Shepherd", "Example: Shepherd",
     fr(126, (205, 134, 1075, 600), P("图 1（中译）：Shepherd 元智能体") +
        "<p><b>上</b>：元智能体优化一个智能体的执行轨迹——创建、观察、拦截；工具调用改坏了（buggy）就回滚（Revert），分叉（Fork）出打过补丁的分支再继续。</p>"
        "<p>代码：<span class='mono'>@agent(LLM=\"haiku\")</span> 负责实现功能；<span class='mono'>@agent(LLM=\"opus\", tool=[observe, revert, fork])</span> 是元智能体，负责监督：测试失败就回滚并重试。</p>"
        "<p><b>下</b>：三种元智能体的结果——(a) 多智能体运行时干预（CooperBench）；(b) 反事实优化（LiveCodeBench）；(c) 元智能体引导的 Tree RL（TerminalBench-2）。</p>", size=15)
     + src_line("图片来源：https://arxiv.org/pdf/2605.10913"))
page(127, "跑评测", "Run Evaluations",
     bul(50, 140, 780, ["做设计决策最好的办法，是以评测为依据。",
                        "评测让优化成为可能。",
                        "搭一个像样的评测，是做 AI 系统最重要的步骤之一。",
                        "慎重选择指标（准确率、成本、延迟等）。",
                        "测试有代表性的任务、边缘情况和失败场景。"], 24)
     + fig(127, (851, 297, 1244, 512), 860, 280, 380))
page(128, "跑评测", "Run Evaluations",
     fig(128, (95, 195, 560, 590), 80, 130, 400)
     + box(600, 130, 0, 340, "border-left:4px solid #111")
     + at(660, 200, 560, "<span style='color:#3cc93c;font-size:120px'>✔</span>", "text-align:center;line-height:1")
     + at(660, 360, 560, "你自己领域的评测！<br>" + en("Your Custom Domain Eval!", 20), "font-size:38px;text-align:center;line-height:1.4")
     + at(80, 500, 400, "Terminal-Bench、SWE-bench、DeepSWE（打叉）", cls="cap", style="text-align:center")
     + at(60, 560, 1160, "……除非你在做<b>通用</b>的编程智能体运行框架，或在测试<b>通用</b>的智能体系统改进，否则标准编程基准<b>不是</b>你该去刷的榜。", "font-size:22px"))
page(129, "挑战 / 局限", "Challenges / Limitations",
     bul(50, 130, 740, ["抽象让你离底层系统细节更远，所以要确保你<b>清楚底下在发生什么</b>。",
                        "做复杂的 AI 系统时，很难找出失败来自哪里。<b>一定要看轨迹（trace）！</b>",
                        "构建在框架之上会增加依赖，要靠外部库持续维护。"], 24)
     + fig(129, (769, 163, 1233, 611), 820, 120, 420)
     + at(820, 530, 420, "漫画（中译）：罗宾：「我们的库能让你从 LLM 得到最好的输出，pip install llm-magic。」蝙蝠侠一巴掌：「给我看提示词！」", cls="cap")
     + src_line("图片来源：https://hamel.dev/blog/posts/prompt/"))
page(130, "小结", "Recap",
     bul(60, 150, 1160, ["工程化智能体靠 <b>构建 → 运行 → 评测 → 改进</b>。工程过程是一个循环！",
                         "从简单开始，增加复杂度要有理由。",
                         "为失败和恢复做设计。",
                         "用证据和评测来衡量质量、成本和延迟。",
                         "彻底理解你的系统是怎么工作的。"], 27))
divider(131, "总结", "Summary", None)
page(132, "总结", "Summary",
     bul(60, 160, 1160, ["✅ 什么叫“工程化”智能体？",
                         "✅ 工作流与程序的框架（DSPy、LangGraph）",
                         "✅ 开源智能体运行框架（harness）",
                         "✅ 编排与遥测（Temporal）",
                         "✅ 最佳实践与挑战"], 28))

d.run()
