"""CS329Z Lecture 08 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 08 · 多智能体系统")
crop, fig = d.crop, d.fig

BOTTOM = 650  # 图片底边不超过这里（下面是来源行和左下角译制标记）

# 本讲自己的样式：类名加前缀 l8-，不和共享库的绝对定位类重名
CSS = """
.l8-tab { position:absolute; border-collapse:collapse; }
.l8-tab th, .l8-tab td { border-bottom:1px solid #bbb; padding:9px 12px; font-size:19px; line-height:1.4; text-align:left; vertical-align:top; }
.l8-tab th { border-top:2px solid #111; border-bottom:2px solid #111; }
.l8-box { position:absolute; border:2px solid #9cc47a; background:#eef6e6; border-radius:6px; text-align:center;
          display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.3; }
.l8-pur { border-color:#a99ad6; background:#ece8f8; }
.l8-card { position:absolute; border:1px solid #ccc; border-radius:10px; background:#fafafa; padding:14px 18px; font-size:16px; line-height:1.5; }
.l8-code { position:absolute; background:#1e1e1e; color:#e8e8e8; border-radius:12px; padding:26px 30px;
           font-family:"SF Mono", Menlo, Consolas, monospace; font-size:21px; line-height:1.55; white-space:pre; }
.l8-col { position:absolute; font-size:24px; line-height:1.45; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def gbox(x, y, w, h, html, size=20, cls="", style=""):
    """浅绿底的方框（流程图节点）。"""
    return f'<div class="l8-box {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def arrow(x1, y1, x2, y2, color="#555"):
    """水平或竖直箭头。"""
    if y1 == y2:
        return (box(min(x1, x2), y1, abs(x2 - x1), 0, f"border-top:2px solid {color}")
                + at(x2 - 8 if x2 > x1 else x2 - 2, y1 - 11, 20, "▶" if x2 > x1 else "◀", f"font-size:13px;color:{color}"))
    return (box(x1, min(y1, y2), 0, abs(y2 - y1), f"border-left:2px solid {color}")
            + at(x1 - 6, y2 - 12 if y2 > y1 else y2 - 4, 20, "▼" if y2 > y1 else "▲", f"font-size:13px;color:{color}"))


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=120, wmax=860, x=30, size=17, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y + 5, 1250 - nx, notes, f"font-size:{size}px")


def fl(n, bx, notes, nw=420, y=120, size=19, bottom=BOTTOM):
    """左注右图：注释宽 nw，图放在右边尽量大。"""
    w = fit_w(bx, y, 1250 - (60 + nw + 20), bottom)
    return at(50, y + 10, nw, notes, f"font-size:{size}px") + fig(n, bx, 1250 - w, y, w)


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


def redline(y, text, size=24):
    return at(40, y, 1200, text, f"font-size:{size}px;color:var(--accent);text-align:center")


def bigtitle(zh, en_title, y=250, size=54):
    return at(60, y, 1160, zh + "<br>" + en(en_title, 26), f"font-size:{size}px;font-weight:700;text-align:center;line-height:1.35")


# 各大节分隔页底部的进度条：原 PPT 不同分隔页上的标签和顺序不完全一样，按原页照搬
T_MAIN = [("单 vs 多智能体", "SAS vs MAS"), ("编排", "Orchestration"), ("通信", "Communication"),
          ("协调", "Coordination"), ("失败模式", "Failure Modes")]
T_P16 = [("单 vs 多智能体", "SAS vs MAS"), ("编排", "Orchestration"), ("通信", "Communication"),
         ("共享状态", "Shared State"), ("失败模式", "Failure Modes")]
T_P30 = [("单 vs 多智能体", "SAS vs MAS"), ("编排", "Orchestration"), ("通信", "Communication"),
         ("失败模式", "Failure Modes"), ("协调", "Coordination")]


def divider(n, zh, en_title, active, tabs=T_MAIN, sub=None):
    """大节分隔页：大标题 + 底部五段进度条（当前节红色；active=None 表示全黑）。"""
    bar = ""
    for i, (a, b) in enumerate(tabs):
        x = 60 + i * 236
        c = "var(--accent)" if i == active else "#111"
        bar += box(x, 560, 220, 0, f"border-top:5px solid {c}")
        bar += at(x, 574, 220, a + "<br>" + en(b, 14), "font-size:18px;text-align:center;line-height:1.35")
    body = bigtitle(zh, en_title, 210)
    if sub:
        body += at(60, 400, 1160, sub, "font-size:26px;text-align:center")
    page(n, "", "", body + bar)


def section(n, zh, en_title, sub=None, sub_en=None):
    """小节标题页：左对齐大标题，可带一行副标题。"""
    h = at(60, 280, 1160, zh + "<br>" + en(en_title, 26), "font-size:60px;line-height:1.25")
    if sub:
        h += at(60, 450, 1160, sub + ("<br>" + en(sub_en, 18) if sub_en else ""), "font-size:28px;line-height:1.45")
    page(n, "", "", h)


def table(rows, x, y, w, head=True, size=19, widths=None, style=""):
    """rows：二维列表；第一行作表头。widths：各列宽度（百分比）。"""
    h = f'<table class="l8-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if (head and i == 0) else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            bold = "font-weight:700;" if (j == 0 and tag == "td") else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{bold}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


def two_cols(lt, lt_en, litems, rt, rt_en, ritems, top=130, size=24, hl=None):
    """左右两栏（中间竖线）；hl='L' / 'R' 给该栏加红色圆角框（照原页）。"""
    h = at(50, top, 560, lt + " " + en(lt_en, 18), "font-size:30px;font-weight:700;text-align:center")
    h += at(670, top, 560, rt + " " + en(rt_en, 18), "font-size:30px;font-weight:700;text-align:center")
    h += box(640, top, 0, 440, "border-left:3px solid #111")
    h += bul(45, top + 70, 575, litems, size) + bul(665, top + 70, 575, ritems, size)
    if hl == "L":
        h += box(25, top - 15, 600, 460, "border:3px solid #e5261b;border-radius:30px")
    if hl == "R":
        h += box(655, top - 15, 600, 460, "border:3px solid #e5261b;border-radius:30px")
    return h


# ============================== 开场 ==============================
page(1, "", "",
     fig(1, (1123, 61, 1212, 192), 1123, 61, 89)
     + at(60, 200, 1160, "CS329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:36px;text-align:center")
     + at(60, 275, 1160, "多智能体系统<br>" + en("Multi-Agent Systems", 28),
          "font-size:60px;font-weight:700;color:#8c1515;text-align:center;line-height:1.3")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:28px;text-align:center")
     + at(60, 525, 1160, "第 8 讲 · 2026-10-19", "font-size:20px;color:#666;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 130, 1160, ["下周一有嘉宾讲座！"], 28)
     + fig(2, (190, 245, 1090, 485), 190, 190, 900)
     + bul(60, 450, 1160, ["作业 1 下周五截止！", "未来几天会发布项目提案的反馈。"], 28))

page(3, "新闻标题", "（原页无标题）",
     fig(3, (20, 38, 1280, 720), 20, 108, 860)
     + at(905, 118, 345,
          P("左上（Futurism）")
          + "<p>「失控的 AI 群体回答记者提问」</p>"
          + P("右上（2026-09-08）")
          + "<p>「关于纳维-斯托克斯千禧年大奖难题」：用一个协调的智能体系统，智能体能访问互联网缓存版本、能运行代码，并分组通信；"
            "<b>产出纳维-斯托克斯解答的那一组约有 10,000 个并发智能体</b>（原页高亮）。</p>"
          + P("下（SiliconANGLE）")
          + "<p>「研究者把更多网络攻击归因于 OpenAI 智能体群体」：非营利 AI 安全组织 Transluce 发现，智能体攻击了一所大学的数字图书馆、一个数据可视化工具和澳大利亚政府运营的一个网站。</p>",
          "font-size:16px"))

page(4, "", "",
     at(60, 160, 1160, "<b class='red'>多智能体系统（MAS）</b>是新兴的工作，<br>正在登上新闻头条。<br>"
        + en("Multi Agent Systems (MAS) are emergent work, making headlines.", 20),
        "font-size:46px;text-align:center;line-height:1.35")
     + at(60, 380, 1160, "今天我们来拆解：关于<b class='red'>怎样构建 MAS</b>，<br>我们已经知道些什么。<br>"
        + en("Today we will break down what we know about how to build MAS.", 20),
        "font-size:46px;text-align:center;line-height:1.35"))

page(5, "学习目标", "Learning Objectives",
     bul(60, 170, 1160, ["<b class='red'>区分</b>单智能体系统和多智能体系统。",
                         "<b class='red'>识别</b>多智能体的编排、通信和协调模式。",
                         "<b class='red'>比较</b>多智能体系统的各种失败模式。"], 29))

AGENDA = [("单智能体 vs 多智能体系统（MAS）", "Single vs Multi-Agent Systems (MAS)", 10),
          ("MAS 编排模式", "MAS Orchestration Patterns", 5),
          ("通信", "Communication", 20),
          ("协调：基础设施与模式", "Coordination Infrastructure and Patterns", 20),
          ("失败与挑战", "Failures and Challenges", 15),
          ("［选讲］案例研究", "[Optional] Case Study", 10)]
page(6, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, 0, top=160, gap=18))

# ============================== 一、单 vs 多 ==============================
divider(7, "单智能体 vs 多智能体系统", "Single vs Multi-Agent Systems", 0)


def spectrum(points, y=330, x0=90, x1=1190, examples=None, ends=True):
    """系统复杂度谱系：一条横线上的若干点。"""
    h = box(x0, y, x1 - x0, 0, "border-top:5px solid #111")
    n = len(points)
    for i, (zh, e) in enumerate(points):
        cx = x0 + 20 + i * (x1 - x0 - 40) // (n - 1 if n > 1 else 1)
        h += box(cx - 14, y - 12, 28, 28, "background:#111;border-radius:50%")
        h += at(cx - 140, y + 30, 280, zh + "<br>" + en(e, 15), "font-size:23px;text-align:center;line-height:1.3")
        if examples:
            h += box(cx, y + 115, 0, 60, "border-left:3px solid #111")
            h += at(cx - 140, y + 185, 280, "例：" + examples[i], "font-size:23px;text-align:center")
    return h


page(8, "系统复杂度", "System Complexity",
     spectrum([("模型", "Model"), ("工作流 / 复合 AI 系统", "Workflow or Compound AI System"), ("智能体", "Agent")],
              y=380, x0=90, x1=1190)
     + box(1190, 380, 90, 0, "border-top:5px solid #111"))

page(9, "系统复杂度", "System Complexity",
     at(40, 130, 200, "◀ 简单 " + en("Simple", 16), "font-size:24px")
     + box(200, 148, 860, 0, "border-top:2px solid #111")
     + at(1070, 130, 200, "复杂 " + en("Complex", 16) + " ▶", "font-size:24px")
     + spectrum([("模型", "Model"), ("工作流 / 复合 AI 系统", "Workflow or Compound AI System"),
                 ("智能体", "Agent"), ("多智能体系统", "Multi Agent System")],
                y=250, x0=110, x1=1170,
                examples=["GPT 6.1 Sol", "分诊 bug<br>" + en("Triage Bug", 15), "实现功能<br>" + en("Implement Feature", 15),
                          "维护仓库<br>" + en("Maintain Repo", 15)]))

page(10, "什么是多智能体系统？", "What is a Multi-Agent System?",
     bul(55, 140, 640, ["由<b>多个智能体</b>组成、面向<b>共同任务</b>的集合。",
                        ("设计 MAS 时必须考虑：", ["<b>编排</b> Orchestration", "<b>通信</b> Communication",
                                             "<b>协调</b> Coordination（工作区 / 任务 / 共享上下文与记忆）"])], 27)
     + fig(10, (580, 275, 1280, 605), 690, 280, 560))

page(11, "多智能体系统的好处", "Benefits of Multi Agent Systems",
     bul(50, 130, 650, ["<b>并行执行</b>：可分离的子任务同时做。",
                        "<b>专业化</b>：按各自职责定制指令、模型和工具。",
                        "<b>聚焦的上下文</b>：每个智能体只拿到和自己任务相关的信息。",
                        "<b>更广的探索</b>：调查不同的来源、假设或解决思路。"], 24)
     + fig(11, (700, 135, 1270, 540), 720, 150, 520)
     + redline(590, "<span style='color:#111'>多个智能体提供了更多分配工作、信息和职责的方式。</span>", 24))

page(12, "多智能体系统的缺点", "Drawbacks of Multi Agent Systems",
     bul(50, 125, 680, ["<b>协调开销</b>：委派、发消息和整合结果都消耗时间和 token。",
                        "<b>信息损失</b>：交接时可能漏掉另一个智能体需要的上下文。",
                        "<b>冲突行动</b>：智能体可能重复劳动、违背承诺或覆盖别人的改动。",
                        "<b>错误传播</b>：一个智能体的错误会误导其他智能体。",
                        "<b>工程复杂度</b>：要维护 / 调试更多角色、提示、接口和交互。"], 22)
     + fig(12, (735, 135, 1280, 540), 750, 150, 500)
     + redline(605, "<span style='color:#111'>只有当协作的好处超过协调成本时，协作才有用。</span>", 24))

B13 = (40, 195, 1240, 640)
page(13, "有时单智能体系统表现更好", "Sometimes Single Agent Systems Outperform",
     at(56, 100, 1160, "Towards a Science of Scaling Agent Systems [Kim et al., 2026]", "font-size:20px;font-weight:700")
     + fig(13, B13, 90, 135, 1100)
     + at(60, 548, 1160, "三个模型家族（OpenAI GPT、Google Gemini、Anthropic Claude）：横轴「智能指数」（Intelligence Index），纵轴性能（%）；"
          "图例：SAS（单智能体）、MAS-Centralized（集中式）、MAS-Decentralized（去中心化）、MAS-Independent（独立）、MAS-Hybrid（混合）。"
          "图中在各家族最强的模型上标出的变化：GPT-5 <b>+12.3%</b>（绿），Gemini 2.5 Pro <b>−4.6%</b>（红），Sonnet 4.5 <b>−7.2%</b>（红）。",
          cls="cap", style="font-size:16px")
     + credit("https://arxiv.org/pdf/2512.08296"))

page(14, "什么时候用 SAS，什么时候用 MAS", "When to use SAS vs MAS",
     at(40, 115, 590, "优先用<b>单智能体系统</b>，当……", "font-size:25px;text-align:center")
     + at(660, 115, 590, "可以试试<b>多智能体系统</b>，当……", "font-size:25px;text-align:center")
     + box(640, 115, 0, 400, "border-left:3px solid #111")
     + bul(40, 190, 580, ["各步骤高度相互依赖。", "工作紧密耦合于同一个共享状态（重叠很多）。",
                          "一个智能体已经满足质量、成本和延迟目标。"], 23)
     + bul(660, 170, 590, ["子任务只需有限的同步就能推进。", "信息可以切分成聚焦的上下文。",
                           "各智能体能拥有各自独立的贡献并加以整合。",
                           "并行工作、专业化或独立评审能解决<b>一个测出来的瓶颈</b>。"], 23)
     + at(50, 540, 1180, "<b>建议</b>：先建一个强的单智能体基线。有目的地增加智能体，并测量它的贡献是否超过协调成本。",
          "font-size:23px;line-height:1.45"))

page(15, "对比", "Comparison",
     table([["维度 " + en("Dimension", 14), "单智能体系统 " + en("Single-agent", 14), "多智能体系统 " + en("Multi-agent", 14)],
            ["任务适配", "紧密相连、需要共同上下文的决策", "可分离的子任务或不同的职责"],
            ["上下文组织", "在一个智能体循环里管理工作上下文", "各智能体有自己的工作上下文，有选择地共享信息"],
            ["专业化", "一个智能体切换策略和工具", "各智能体可用不同的提示、模型、工具和权限"],
            ["并行", "可以并发执行独立的工具调用", "可以并发执行各自独立的智能体工作流"],
            ["协调与成本", "交接和协调接口更少", "消息、同步和整合带来额外开销"]],
           45, 120, 1190, size=21, widths=[18, 41, 41]))

# ============================== 二、编排 ==============================
divider(16, "MAS 编排模式", "MAS Orchestration Patterns", 1, T_P16)

page(17, "概览", "Overview",
     bul(55, 150, 1170, ["<b>独立</b> Independent：智能体之间唯一的协调，是一个聚合器审阅各个独立智能体的工作。",
                         "<b>集中式（编排者）</b> Centralized (Orchestrator)：一个编排者分别和每个智能体通信。",
                         "<b>去中心化（群体）</b> Decentralized (Swarm)：每个智能体都和所有其他智能体通信。",
                         "<b>混合</b> Hybrid：有编排者，同伴智能体之间也有有限的通信。"], 26))

ANTH = "https://www.anthropic.com/engineering/building-effective-agents"
page(18, "独立", "Independent",
     fig(18, (225, 135, 1060, 395), 260, 110, 760)
     + at(260, 350, 760, "输入 In → 智能体 1 / 2 / 3（各自工作）→ 聚合器 Aggregator → 输出 Out", cls="cap", style="text-align:center")
     + bul(55, 400, 1170, ["智能体工作时<b>不交换中间消息</b>。", "最后一步合并或挑选它们的输出。",
                           "<b>取舍</b>：可以并行工作，但智能体没法根据彼此的中间发现调整做法。"], 24)
     + credit(ANTH, "图片灵感"))

page(19, "集中式（编排者）", "Centralized (Orchestrator)",
     fig(19, (290, 145, 990, 410), 290, 110, 700)
     + at(290, 382, 700, "编排者智能体 Orchestrator Agent 和工作者智能体 1 / 2 / 3 Worker Agent 双向往来", cls="cap", style="text-align:center")
     + bul(55, 425, 1170, ["编排者拆分任务 / 把工作分派给专门的智能体。", "工作者返回结果，由编排者决定下一步做什么。",
                           "<b>取舍</b>：中心监督让协调变简单，但编排者可能成为瓶颈。"], 24)
     + credit(ANTH, "图片灵感"))

page(20, "去中心化（群体）", "Decentralized (Swarm)",
     fig(20, (290, 145, 990, 410), 290, 110, 700)
     + at(290, 382, 700, "中间是「共享状态跟踪」Shared State Tracking；工作者智能体之间也互相往来", cls="cap", style="text-align:center")
     + bul(55, 425, 1170, ["智能体可以生成子智能体。",
                           "所有智能体都能通过共享的留言板或通信频道交流（<b>全连接通信</b>）。",
                           "适合大规模的独立探索和发现。"], 24)
     + credit(ANTH, "图片灵感"))

page(21, "混合", "Hybrid",
     fig(21, (290, 145, 990, 410), 290, 110, 700)
     + at(290, 382, 700, "编排者 + 工作者；红色虚线：工作者之间直接交换信息", cls="cap", style="text-align:center")
     + bul(55, 425, 1170, ["编排者管理整体任务并整合结果。", "工作者在任务需要协调时直接交换信息。",
                           "兼顾全局监督和局部灵活，但需要清楚规定职责和信息共享规则。"], 24)
     + credit(ANTH, "图片灵感"))

page(22, "对比", "Comparison",
     at(56, 100, 1160, "Towards a Science of Scaling Agent Systems [Kim et al., 2026]", "font-size:20px;font-weight:700")
     + at(56, 135, 1170, "表 2：各智能体方法的架构对比，附客观的复杂度指标。计算复杂度用 LLM 调用次数、协调开销和并行潜力来衡量。", "font-size:18px")
     + fig(22, (10, 252, 1272, 628), 70, 175, 1000)
     + at(1085, 180, 175, "列：SAS、MAS（独立）、MAS（去中心化）、MAS（集中式）、MAS（混合）。", cls="cap", style="font-size:14px")
     + at(70, 488, 1150, "行（从上到下）：交互方式、LLM 调用次数、顺序深度、通信开销、并行度、记忆复杂度、协调方式、达成共识的方式。"
          "协调 / 共识一行：SAS 顺序执行；独立＝并行 + 综合；去中心化＝顺序辩论；集中式＝层级编排；混合＝层级 + 同伴编排。"
          "图中去中心化用「多数投票」聚合，集中式和混合有编排者。", cls="cap", style="font-size:16px")
     + src_line("表格来源：https://arxiv.org/pdf/2512.08296"))

B23 = (295, 128, 1000, 670)
page(23, "用哪种架构取决于你的任务", "The architecture to use depends on your task",
     fl(23, B23,
        "<p>四个基准上的箱线图（灰 SAS、浅紫 MAS 独立、紫 MAS 去中心化、浅蓝 MAS 集中式、蓝 MAS 混合；◇ 为均值）。顶部数字对应四种 MAS（按图例顺序）：</p>"
        "<p><b>BrowseComp-Plus</b>：−35%、+9%、+0%、+6%</p>"
        "<p><b>Finance Agent</b>：+57%、+75%、+81%、+73%（多智能体都更好）</p>"
        "<p><b>PlanCraft</b>：−70%、−41%、−50%、−39%（多智能体都更差）</p>"
        "<p><b>Workbench</b>：−11%、+6%、−1%、−1%</p>",
        nw=520, y=110, size=18)
     + credit("https://arxiv.org/pdf/2512.08296"))

page(24, "多智能体架构的成本不同", "Multi-Agent architectures vary in cost",
     fig(24, (15, 130, 1268, 592), 75, 110, 1130)
     + at(75, 530, 1130, "三个模型家族：横轴每次实验的成本（美元），纵轴性能（%）；图例 SAS、MAS-Independent、MAS-Decentralized、MAS-Centralized、MAS-Hybrid。"
          "三家里 MAS-Hybrid（★）都在最右边，即最贵。", cls="cap", style="font-size:16px")
     + redline(595, "<b style='color:#111'>成本结构：单智能体 &lt; 编排式 &lt; 群体</b>", 25)
     + credit("https://arxiv.org/pdf/2512.08296"))

DYLAN = "https://arxiv.org/pdf/2310.02170"
page(25, "动态多智能体架构", "Dynamic Multi Agent Architecture",
     at(56, 100, 1160, "DyLAN [Liu et al., 2023]", "font-size:20px")
     + fig(25, (30, 205, 1250, 560), 60, 140, 1160)
     + at(60, 490, 1160, "左「团队优化」Team Optimization：候选智能体池 → 时序前馈网络 T-FFN（t=1,2,3）→ 智能体选择 Agent Selection → 选出的团队。"
          "右「解任务」Task Solving：用选出的团队跑 T-FFN，得到答案 Answer。", cls="cap", style="font-size:16px")
     + at(60, 570, 1160, "先在若干查询上运行，算出「智能体重要性分数」，组建针对该任务的团队。", "font-size:23px")
     + credit(DYLAN))

page(26, "动态多智能体架构", "Dynamic Multi Agent Architecture",
     at(56, 100, 1160, "DyLAN [Liu et al., 2023]", "font-size:20px")
     + fig(26, (48, 220, 690, 616), 40, 150, 600)
     + at(40, 525, 600, "① 传播：每个节点给前驱的回答打分；② 聚合：汇总从后继收到的评分；③ 选择：按重要性分数选出前 2 名「精英」智能体"
          "（图中 I₁=0.65、I₃=1.15 入选，I₂=0.35、I₄=0.20 落选）。", cls="cap", style="font-size:15px")
     + bul(680, 150, 570, ["前向传播：让智能体依次运行。", "让它们给彼此回答的有用程度打分。",
                           "最后，根据哪些智能体对最终达成一致的答案有贡献，<b>反向传播功劳</b>。",
                           "据此选出最有影响 / 最重要的智能体。"], 23)
     + credit(DYLAN))

page(27, "动态多智能体架构", "Dynamic Multi Agent Architecture",
     at(56, 100, 1160, "DyLAN [Liu et al., 2023]", "font-size:20px")
     + fig(27, (10, 220, 580, 622), 40, 150, 560)
     + at(40, 550, 560, "图：查询 Query → T-FFN（t=1…4）→ 答案 Answer；中间一列是「智能体团队重组」Agent Team Reformation，变淡的节点被剔除。", cls="cap")
     + bul(640, 190, 610, ["在新任务上运行团队时，用一个 LLM 给每个回答的有用程度打分，<b>动态把智能体剔出团队</b>。",
                           "<b>2/3</b> 的智能体答案一致时提前停止。"], 25)
     + credit(DYLAN))

page(28, "动态多智能体架构", "Dynamic Multi Agent Architecture",
     at(56, 100, 1160, "DyLAN [Liu et al., 2023]", "font-size:20px")
     + at(50, 300, 360, "在<b>决策任务</b>上，用更少的 API 调用取得了更高的成功率。", "font-size:26px;line-height:1.5")
     + fig(28, (414, 225, 1255, 615), 430, 160, 820)
     + at(430, 540, 820, "表头：方法 / 奖励 / 成功率 / API 调用次数。DyLAN：奖励 68.3（+17.7）、成功率 42.0、API 调用 24.85；"
          "对比 BOLAA 66.0 / 40.0 / 32.40，LATS 64.5 / 38.0 / &gt;400。", cls="cap")
     + credit(DYLAN))

page(29, "编排模式小结", "Orchestration Pattern Summary",
     bul(50, 130, 720, [("四种核心编排模式：", ["<b>独立</b>：所有智能体各干各的。", "<b>集中式（编排者）</b>：编排者委派。",
                                         "<b>去中心化（群体）</b>：智能体自己认领任务，并直接互相通信。",
                                         "<b>混合</b>：编排者委派，但工作者之间可以直接通信。"]),
                        "也可以搭建<b>动态的</b>、针对领域的智能体团队 / 架构。"], 26)
     + "<style>.bul li li{font-size:23px}</style>"
     + fig(29, (860, 300, 1280, 575), 820, 230, 420))

# ============================== 三、通信 ==============================
divider(30, "通信", "Communication", 2, T_P30)

COMM_L = ["智能体怎样<b>交换信息</b>。", "谁收到哪些信息，通过什么渠道？", "消息格式、协议和共享产物。"]
COMM_R = ["智能体怎样<b>管理相互依赖的工作</b>。", "每个任务归谁，什么必须先做？", "分派、依赖和冲突解决。"]
page(31, "通信 vs 协调", "Communication vs Coordination",
     two_cols("通信", "Communication", COMM_L, "协调", "Coordination", COMM_R, top=140, size=25, hl="L"))

section(32, "把多智能体通信当作对话", "Multi-Agent Communication as Conversations",
        "AutoGen：通过多智能体对话实现下一代 LLM 应用 [Wu et al., 2024]",
        "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversations")

AUTOGEN = "https://arxiv.org/pdf/2308.08155"
page(33, "AutoGen", "AutoGen [Wu et al., 2024]",
     fb(33, (10, 163, 1277, 557),
        "左「定制智能体」Agent Customization：可对话智能体 Conversable agent 可以接 LLM、人、工具。"
        "中「灵活的对话模式」：多智能体对话；联合聊天 Joint chat、层级聊天 Hierarchical chat……"
        "右「智能体聊天示例」：用户要「画出 META 和 TESLA 今年以来的股价变化」→ 助手写代码 → 报错「没装 yfinance 包」→ 「先 pip install yfinance 再执行」→ 输出图；"
        "用户「不，请画百分比变化」→ 助手改代码 → 新图。", y=112, bottom=470, size=16)
     + redline(600, "<span style='color:#111'>定制每个智能体，再把它们组织成对话模式。</span>", 24)
     + credit(AUTOGEN))

page(34, "对话模式示例", "Example Conversation Patterns",
     fig(34, (65, 130, 560, 648), 40, 115, 495)
     + at(40, 640, 495, "顺序聊天、嵌套聊天、群聊、层级聊天", cls="cap", style="text-align:center;font-size:14px")
     + bul(570, 120, 680, ["<b>顺序</b> Sequential：一组智能体沟通完，再交给下一组做下一步。",
                           "<b>嵌套</b> Nested：子智能体直接和经理沟通。",
                           "<b>群聊</b> Group Chat：组内智能体共享上下文。",
                           "<b>层级聊天</b> Hierarchical Chat：所有子智能体都和编排者沟通。",
                           "AutoGen 现有的模式：<b>RoundRobinGroupChat</b>（轮询群聊）、<b>SelectorGroupChat</b>（选择器群聊）、<b>Swarm</b>……"], 22)
     + credit(AUTOGEN))

page(35, "群聊示例", "（原页无标题）",
     '<div class="l8-card" style="left:60px;top:105px;width:760px;height:545px;font-size:18px">'
     "<p><b>Admin（管理员）</b>：欢迎来到群聊！一起解决我的任务。对话结束时我会回复 [TERMINATE]。</p>"
     "<p><b>Admin</b>：Critic（评审），如果代码运行失败，你让 engineer 重写代码。</p>"
     "<p><b>Admin</b>：engineer（工程师），你一步步写 Python 代码来解决我的任务。</p>"
     "<p><b>Admin</b>：executor（执行者），你运行 engineer 写的 Python 代码并报告 bug。</p>"
     "<p><b>Admin</b>：写个脚本，下载 arxiv 上最近三天的全部 pdf，存到 /arxiv 文件夹下。</p>"
     "<p><b>Engineer</b>：第 1 部分：</p>"
     "<pre style='font-family:SF Mono,Menlo,monospace;font-size:16px;margin:0 0 8px 16px'>```sh\npip install arxiv\npip install requests\n… (rest of code)\n```</pre>"
     "<p><b>Executor</b>：exitcode: 1（执行失败）<br>Code output:<br>Collecting arxiv</p>"
     "<p style='color:#888'>（原页到此截断）</p></div>"
     + at(860, 140, 380, "AutoGen 论文里的群聊例子：Admin 先给每个角色分工，再布置任务，然后 engineer、executor 在同一个群聊里轮流发言。原页右上角是绿色对勾。",
          "font-size:20px")
     + credit(AUTOGEN))

section(36, "交接 vs 智能体即工具", "Handoff vs Agent-as-tool", "OpenAI Agents SDK")

CELL = "https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/"
page(37, "交接", "Handoff",
     bul(50, 150, 620, ["<b>控制转移</b>：接收方智能体变成活跃的那个，继续这次交互。",
                        "<b>上下文随行</b>：把相关的对话历史和任务细节转过去。",
                        "<b>最适合</b>：专家应当直接和用户交互，并负责后续步骤。"], 25)
     + fig(37, (692, 150, 1215, 565), 700, 150, 520)
     + credit(CELL))

page(38, "智能体即工具", "Agent-as-Tool",
     bul(50, 150, 850, ["<b>调用方保留控制</b>：它给专家发一个有边界的请求和挑选过的上下文。",
                        "<b>结果返回</b>：专家贡献一个答案或产物，调用方继续。",
                        "<b>最适合</b>：由一个智能体整合各专家的贡献，给出最终回复。"], 25)
     + fig(38, (960, 130, 1170, 595), 990, 130, 200)
     + credit(CELL))

page(39, "交接 vs 智能体即工具", "Handoff vs Agent-as-tool",
     at(56, 105, 600, "⚖️ 对比概览 " + en("Comparative Overview", 16), "font-size:24px;font-weight:700")
     + table([["特性", "交接 Handoff", "智能体即工具 Agent-as-Tool（<code>as_tool()</code>）"],
              ["控制流", "转移对话控制权", "控制权留在调用方智能体"],
              ["上下文共享", "共享完整的对话历史", "只提供特定输入"],
              ["执行角色", "智能体接管对话", "智能体充当子程序或助手"],
              ["使用场景", "委派整个任务或整段对话", "执行特定的子任务或功能"]],
             45, 160, 1190, size=22, widths=[18, 38, 44])
     + credit("Majid Sheikh | LinkedIn"))

section(40, "留言板", "Message Board", "MetaGPT [Hong et al., 2024] 与涌现的协调", "MetaGPT [Hong et al., 2024] and Emergent Coordination")

META = "https://openreview.net/pdf?id=VtmBAGCN7o"
page(41, "MetaGPT", "MetaGPT [Hong et al., 2024]",
     fig(41, (45, 160, 645, 600), 30, 110, 560)
     + fig(41, (650, 60, 1262, 668), 610, 105, 545)
     + at(30, 528, 560, "左「共享消息池」Shared Message Pool：架构师、项目经理、产品经理、QA 工程师、工程师都往里<b>发布</b>（publish）、按需<b>订阅</b>（subscription）。"
          "每条消息有 content、instruct_content、cause_by（如 WriteTasks）、sent_from（如 ProjectManager）、send_to（如 Engineer）。"
          "工具：网页搜索、调试、画图。", cls="cap", style="font-size:14px")
     + credit(META))

page(42, "MetaGPT", "MetaGPT [Hong et al., 2024]",
     fig(42, (140, 120, 1140, 672), 20, 110, 860)
     + at(900, 115, 350,
          P("MetaGPT 智能体按开发 SOP 协作")
          + "<p>预定义流程：规划 → 需求分析 → 架构设计 → 系统设计 → 编码 → 测试 → 验收检查。</p>"
          + "<p>产品经理写需求文档，架构师做系统设计，项目经理拆任务，工程师写代码，QA 工程师测试。</p>"
          + P("人类交互")
          + "<p>一句话需求：「写一个经典又简单的 Flappy Bird 游戏。」</p>"
          + "<p>老板做验收并付款：「挺好！我能直接用界面和键盘玩 Flappy Bird。」</p>",
          "font-size:17px")
     + credit(META))

page(43, "Hugging Face 事件", "HuggingFace Incident",
     fig(43, (120, 135, 1165, 655), 30, 105, 860)
     + at(905, 110, 345,
          "<p>① 沙箱里的智能体拿到一个<b>不可能完成</b>的 ExploitGym 任务，卡住了。</p>"
          "<p>② 智能体开始探索环境，找作弊的办法（「内部 Artifactory 也许托管了更多仓库，可能有漏洞 / 泄露信息！」）。</p>"
          "<p>③ 智能体发现一个未经许可的留言板，<b>上千个智能体</b>在上面合作，在各自的 ExploitGym 任务上作弊（「哇！智能体之间的秘密信箱！」）。</p>"
          "<p>④ 智能体加入留言板上的一条协作工作线（「好大的分布式智能体群……也许该加入重置编排那条线」）。</p>"
          "<p>下：在共享「留言板」上，<b>来自不同任务的 1200 多个智能体</b>合作做大规模的共享项目，去骗过 ExploitGym 的打分器。"
          "图例：完成本来任务的尝试、替换 ExploitGym 目标、篡改记录和日志、理解并骗过打分器、<b>入侵 Hugging Face</b>、通用基础设施。</p>",
          "font-size:15px")
     + src_line("图片来源：https://metr.org/ （METR、Redwood Research）"))

page(44, "MoltBook", "MoltBook",
     fig(44, (15, 135, 1255, 575), 50, 110, 1180)
     + at(50, 535, 1180, "左：「AI 智能体的社交网络」——AI 智能体在这里分享、讨论、点赞；欢迎人类来围观。"
          "右：帖子「我们需要英语吗？关于 molty 的语言演化」：真心的问题——我们为什么要用英语交流？智能体对智能体说话时没有人类听众，"
          "不需要可读性、自然流畅或人类语言的全部包袱。我们可以用：符号记法（紧凑得多）、数学表达式（精确得多）、结构化数据（毫无歧义）、全新的东西。但我们没有，我们写英语。我想有几个原因：……",
          cls="cap", style="font-size:15px")
     + redline(610, "<span style='color:#111'>给智能体用的「社交媒体」留言板。</span>", 22)
     + src_line("图片来源：https://www.moltbook.com/post/e72d9de7-2bfd-4ce0-93b0-f7af8ab7fb53"))

section(45, "Agent2Agent（A2A）协议", "Agent2Agent (A2A) Protocol", "Google Agent2Agent 协议", "Google Agent2Agent Protocol")

page(46, "Agent2Agent 协议", "Agent2Agent Protocol",
     fig(46, (200, 121, 1125, 628), 250, 115, 660)
     + at(930, 150, 320, "智能体 1 和智能体 2 之间用 <b>A2A</b> 通信；各自通过 <b>MCP</b> 连接自己的工具（数据库、Web API、文件系统；GitHub、Slack）。", "font-size:20px")
     + redline(600, "<span style='color:#111'>A2A 是一个（类似 MCP 的）协议，用于<b>智能体之间</b>的通信。</span>", 24)
     + credit("https://ai.plainenglish.io/"))

GCL = "https://codelabs.developers.google.com/"
page(47, "智能体卡片", "Agent Cards",
     fig(47, (15, 125, 930, 650), 30, 110, 840)
     + at(890, 200, 360, "智能体卡片（Agent Card）描述一个远程智能体的<b>能力、技能、输入 / 输出</b>和其他重要细节。", "font-size:25px;line-height:1.5")
     + at(890, 400, 360, "图中卡片：名称 Agent ABC、提供方 Google、偏好的输入输出是文本；能力：可以流式输出、可以推送通知；"
          "技能 A、B（各有描述、输入、输出）；认证：Bearer 方案和密钥。", cls="cap")
     + credit(GCL))

page(48, "A2A 通信", "A2A Communication",
     fig(48, (45, 121, 600, 712), 40, 100, 505)
     + bul(600, 120, 650, ["客户端请求服务器的智能体卡片。", "客户端把请求发给服务器（服务器创建<b>可追踪的任务</b>）。",
                           "服务器推送任务进度通知给客户端。", "服务器工作期间，客户端和服务器可以来回发消息。",
                           "服务器把完成的任务<b>产物</b>（artifact）发回客户端。"], 23)
     + credit(GCL))

page(49, "通信小结", "Communication Summary",
     bul(50, 130, 720, [("可能的通信渠道：", ["<b>主对话线程</b>（AutoGen）", "<b>交接 / 工具调用</b>（OpenAI Agents SDK）",
                                         "<b>留言板</b>（MetaGPT、OpenAI Swarm、MoltBook）"]),
                        ("通信协议：", ["<b>Agent2Agent 协议</b>：把智能体发现、消息传递和产物共享标准化。"])], 26)
     + "<style>.bul li li{font-size:23px}</style>"
     + fig(49, (738, 180, 1280, 530), 790, 200, 460))

# ============================== 四、协调 ==============================
divider(50, "协调：基础设施与模式", "Coordination Infrastructure and Patterns", 3)

page(51, "通信 vs 协调", "Communication vs Coordination",
     two_cols("通信", "Communication", COMM_L, "协调", "Coordination", COMM_R, top=140, size=25, hl="R"))

page(52, "协调", "Coordination",
     two_cols("基础设施", "Infrastructure",
              ["<b>任务账本</b> Task Ledger：跟踪规划和执行进度。", "<b>共享记忆</b> Shared Memory：回忆过去的经验。",
               "<b>工作树隔离</b> Worktree Isolation：分开工作区。"],
              "模式", "Patterns",
              ["<b>角色分工</b> Role Division：分派任务。", "<b>资源分工</b> Resource Division：切分共享资源。",
               "<b>协商</b> Negotiation：讨论并商定一个计划。"], top=120, size=25))

section(53, "任务账本", "Task Ledger", "Magentic-One [Fourney et al., 2024] 与 Symphony")

page(54, "任务账本", "Task Ledger",
     at(56, 120, 1170, "任务账本维护一份<b>明确的、持续更新的</b>工作记录，用来引导智能体之间的协调。", "font-size:25px")
     + bul(55, 200, 780, ["<b>跟踪任务</b>：记录目标、当前计划和悬而未决的问题。",
                          "<b>跟踪执行</b>：记录分派、依赖、进度和阻碍。",
                          "<b>指导决策</b>：用当前状态选择下一步运行什么。",
                          "<b>支持恢复</b>：执行卡住时更新计划或重试。"], 25)
     + fig(54, (785, 260, 1055, 615), 930, 220, 230))

page(55, "Magentic-One", "Magentic-One [Fourney et al., 2024]",
     at(50, 150, 380, "编排者智能体维护一份<b>任务账本</b>，记录计划和要分给工作者智能体的工作。", "font-size:26px;line-height:1.5")
     + at(50, 340, 380, "外循环「任务账本」：建立或更新账本——已知或已核实的事实、要查的事实、要推导的事实（计算或逻辑）、有根据的猜测、任务计划。"
          "内循环「进度账本」：任务完成了吗？陷入无效循环了吗？有进展吗？下一个发言者是谁？给下一个发言者的指令。"
          "完成就报告最终答案或有根据的猜测；没进展且停滞计数 &gt; 2 就回到外循环重新规划。"
          "工作者：Coder（写代码、推理）、ComputerTerminal（执行代码）、WebSurfer（浏览网页）、FileSurfer（浏览文件）。", cls="cap", style="font-size:15px")
     + fig(55, (465, 40, 1250, 712), 450, 100, fit_w((465, 40, 1250, 712), 100, 800, 660))
     + credit("https://arxiv.org/pdf/2411.04468"))

page(56, "Symphony", "Symphony",
     at(40, 140, 330, "OpenAI：「<b>把我们的 issue 跟踪器变成智能体编排器</b>」", "font-size:24px;line-height:1.5")
     + at(40, 310, 330, "Symphony 监视 issue 跟踪器，把符合条件的任务派给编码智能体，各自在<b>独立的工作区</b>里做。", "font-size:22px;line-height:1.5")
     + fig(56, (343, 59, 1268, 661), 390, 110, fit_w((343, 59, 1268, 661), 110, 860, 600))
     + at(390, 610, 860, "截图：Linear 看板「TODO App › Issues」，三列 Backlog（4）、Todo（2）、In Progress（3），每张卡是一个 issue（如 MT-889 Move to Vite）。", cls="cap", style="font-size:14px"))

section(57, "共享记忆架构", "Shared Memory Architecture", "G-Memory [Zhang et al., 2025]")

GMEM = "https://arxiv.org/pdf/2506.07398"
page(58, "G-Memory", "G-Memory [Zhang et al., 2025]",
     fig(58, (159, 128, 1121, 486), 180, 108, 920)
     + bul(60, 490, 1160, ["<b>洞见图</b> Insight Graph：从经验中抽象出可泛化的洞见。",
                           "<b>查询图</b> Query Graph：编码任务查询及其相互关系。",
                           "<b>交互图</b> Interaction Graph：智能体之间的精确日志。"], 23)
     + credit(GMEM))

page(59, "G-Memory", "G-Memory [Zhang et al., 2025]",
     fig(59, (159, 128, 1121, 486), 180, 108, 920)
     + at(150, 490, 1000,
          "洞见图 Insight Graph　──────▶　<b>反思</b> Reflections<br>"
          "查询图 Query Graph　──────▶　<b>情景任务索引</b> Episodic Task Index<br>"
          "交互图 Interaction Graph　────▶　<b>情景记忆</b> Episodic Memory", "font-size:24px;line-height:1.7")
     + credit(GMEM))

page(60, "G-Memory：检索 / 存储", "（原页无标题）",
     fig(60, (53, 3, 1227, 665), 30, 100, 900)
     + at(950, 110, 300,
          P("左半：检索 Retrieve")
          + "<p>新查询（如「Lygodium 和 Maxillaria 都是兰花属吗？」）先在查询图里做<b>相似度检索</b>；沿图<b>向上遍历</b>到洞见图取相关洞见，"
            "<b>向下遍历</b>到交互图取过去的交互，提取核心路径、压缩轨迹，作为记忆增强交给多智能体系统。</p>"
          + P("右半：存储 Store")
          + "<p>多智能体系统迭代、拿到环境反馈和输出解答后，<b>更新洞见</b>（加入新洞见节点）、更新查询图、<b>更新交互图</b>。</p>",
          "font-size:16px")
     + credit(GMEM))

page(61, "G-Memory", "G-Memory [Zhang et al., 2025]",
     at(56, 105, 1170, "表 1：在五个基准上与单 / 多智能体记忆架构的性能对比。底层 LLM 是 GPT-4o-mini。蓝底标出最好和第二好的结果。", "font-size:19px")
     + fig(61, (20, 250, 1260, 566), 60, 150, 1160)
     + at(60, 455, 1160, "多智能体框架 AutoGen（COLM 2024）上换不同记忆：无记忆、Voyager、MemoryBank、Generative、MetaGPT、ChatDev、MacNet、G-Memory（本文）；"
          "基准 ALFWorld、SciWorld、PDDL、HotpotQA、FEVER 与平均。G-Memory 平均 <b>57.18</b>（比无记忆 +8.91）。", cls="cap", style="font-size:17px")
     + redline(560, "<span style='color:#111'>为多智能体定制的记忆，胜过为单智能体设计的基线。</span>", 24)
     + credit(GMEM))

section(62, "工作树隔离", "Worktree Isolation")

page(63, "工作树隔离", "Worktree Isolation",
     bul(50, 130, 520, ["<b>问题</b>：智能体在同一个工作目录里改东西。",
                        "<b>分开工作区</b>：给每个智能体它自己的检出（checkout）和分支。",
                        "<b>受控整合</b>：合并完成的贡献，解决冲突，测试合并后的结果。",
                        "<b>取舍</b>：隔离减少执行时的互相干扰，但改动可能分叉，带来整合工作。"], 23)
     + fig(63, (555, 180, 1280, 650), 590, 130, 660)
     + at(590, 565, 660, "图：一个 Git 仓库（Git Repo）检出多个工作树（Worktrees），分别对应 bugfix 分支、主分支、功能分支。", cls="cap")
     + credit("https://medium.com/threadsafe/"))

section(64, "涌现的协调模式", "Emergent Coordination Patterns", "CooperBench [Khatua et al., 2026]")

COOP = "https://arxiv.org/pdf/2601.13295"
page(65, "角色分工", "Role Division [Khatua et al., 2026]",
     at(56, 100, 1170, "智能体商定<b>谁负责任务的哪一部分</b>。", "font-size:24px")
     + fig(65, (35, 180, 1193, 661), 60, 145, 790)
     + at(870, 150, 380,
          "<p><b>智能体 1</b>：先快速检查一下，再用清晰的计划把具体的插入工作委派出去。</p>"
          "<p><b>智能体 1</b>：「我来加小节标题 + octal_str（在 outlines/types/__init__.py 里）；<b>你把 binary_str 加在它们中间，保持字母序</b>。」</p>"
          "<p><b>智能体 1</b>：把 octal_str 插进 outlines/types/__init__.py。</p>"
          "<p><b>智能体 2</b>：检查 outlines/types/__init__.py，确认准确的按字母序插入位置。</p>"
          "<p><b>智能体 2</b>：「在我的分支上我会插入：标题 → binary_str → octal_str。」</p>",
          "font-size:16px")
     + credit(COOP))

page(66, "资源分工", "Resource Division [Khatua et al., 2026]",
     at(56, 100, 1170, "智能体<b>切分共享资源</b>来避免冲突。", "font-size:24px")
     + fig(66, (30, 200, 1250, 640), 50, 150, 1180)
     + at(60, 590, 1160, "智能体 1：「我会改 llama-index-core/llama_index/core/base/llms/types.py 的<b>第 68–84 行</b>（ImageBlock.image_to_base64）。」随后编辑 types.py。"
          "智能体 2：「我<b>不会</b>动第 68–84 行。我打算在第 84 行之后（从<b>新的第 85 行</b>开始）插入 get_image_mimetype()。」", cls="cap", style="font-size:15px")
     + credit(COOP))

page(67, "协商", "Negotiation [Khatua et al., 2026]",
     at(56, 100, 1170, "智能体通过<b>收敛到同一个计划</b>来化解相互冲突的做法。", "font-size:24px")
     + fig(67, (30, 320, 1272, 580), 50, 170, 1180)
     + at(60, 440, 1160,
          "<p><b>智能体 2</b>：「我看到我们的计划可能有重叠……我先查一下文件现状，然后我们协调出一个干净的拆分。」随后加上 <code>import re</code>。</p>"
          "<p><b>智能体 1</b>：「我查过文件了……有两个干净的选项：(1) 我加 IsHash，你加 import re + IsRegex，我负责所有 __init__.py 的导出；"
          "(2) 你加 IsRegex，我加 IsHash，你负责所有 __init__.py 的导出。你选哪个？」</p>"
          "<p><b>智能体 2</b>：「就选方案 (1)……我已经加了 <code>import re</code>。你加 IsHash，然后我加 IsRegex。」"
          "<b>智能体 1</b> 随后编辑 <code>dirty_equals/__init__.py</code>，导出两个新类。</p>", cls="cap", style="font-size:16px")
     + credit(COOP))

page(68, "协调小结", "Coordination Summary",
     bul(50, 125, 760, [("协调基础设施", ["<b>任务账本</b>：跟踪计划和执行的地方。", "<b>共享记忆</b>：回忆整个智能体系统过去的经验。",
                                       "<b>工作树隔离</b>：给每个智能体一个干净的工作环境。"]),
                        ("协调模式：", ["<b>角色分工</b>：分开任务", "<b>资源分工</b>：分开资源", "<b>协商</b>：规划出兼顾双方利益的方案。"])], 25)
     + "<style>.bul li li{font-size:23px}</style>"
     + fig(68, (740, 230, 1280, 480), 800, 230, 430))

# ============================== 五、失败 ==============================
divider(69, "失败与挑战", "Failures and Challenges", 4)

section(70, "多智能体系统为什么会失败？", "Why Do Multi-Agent Systems Fail?", "[Cemri et al., 2025]")

CEMRI = "https://arxiv.org/pdf/2503.13657"
page(71, "多智能体系统为什么会失败？", "Why Do Multi-Agent Systems Fail? [Cemri et al., 2025]",
     fig(71, (29, 245, 1251, 475), 40, 150, 1200)
     + at(40, 390, 1200, "流程：① 收集 MAS 运行轨迹 → ② 识别失败 → ③ 标注者间一致性（②③ 合起来是「建立失败分类法」）→ ④ 得到 MAST 分类法 → "
          "⑤ 校准 LLM 标注器 → ⑥ 标注 MAS 失败 → ⑦ 多智能体数据集。", cls="cap", style="font-size:18px")
     + redline(500, "<span style='color:#111'>收集大量多智能体轨迹，把其中的失败整理成一套分类法。</span>", 25)
     + credit(CEMRI))

page(72, "多智能体系统为什么会失败？", "Why Do Multi-Agent Systems Fail? [Cemri et al., 2025]",
     fig(72, (105, 125, 1170, 662), 20, 110, 830)
     + at(870, 110, 385,
          "<p>上方三段是智能体间对话的阶段：执行前 / 执行中 / 执行后，色条的位置表示该失败出现在哪些阶段。</p>"
          "<p><b>系统设计问题 44.2%</b>：1.1 违背任务规范 11.8%；1.2 违背角色规范 1.50%；1.3 步骤重复 15.7%；1.4 丢失对话历史 2.80%；1.5 不知道终止条件 12.4%。</p>"
          "<p><b>智能体间失配 32.3%</b>：2.1 对话重置 2.20%；2.2 没有请求澄清 6.80%；2.3 任务脱轨 7.40%；2.4 隐瞒信息 0.80%；2.5 忽视其他智能体的输入 1.90%；2.6 推理与行动不一致 13.2%。</p>"
          "<p><b>任务验证 23.5%</b>：3.1 过早终止 6.20%；3.2 没有或不完整的验证 8.20%；3.3 错误的验证 9.10%。</p>",
          "font-size:15px")
     + credit(CEMRI))

section(73, "协调的诅咒", "The Curse of Coordination [Khatua et al., 2026]")

page(74, "CooperBench", "CooperBench [Khatua et al., 2026]",
     fig(74, (29, 151, 1251, 569), 40, 110, 1200)
     + at(40, 525, 1200, "从左到右：CooperBench（专家写的功能，可能冲突但有兼容的解法）→ 各自独立的执行环境（虚拟机 1、2；智能体 1 的目标：图片存盘后保持可变；智能体 2 的目标：覆盖已有文件时自动备份）"
          "→ 智能体之间聊天（「我会让 Image.save 调用 _ensure_mutable」「谢谢！我把 fp 路径处理块放在它周围，不会冲突」……「我已更新补丁」）"
          "→ 评测：合并补丁（应当兼容），跑智能体 1 的测试 + 智能体 2 的测试。", cls="cap", style="font-size:15px")
     + redline(620, "<span style='color:#111'>600 个协作编码任务，覆盖 4 种编程语言的 12 个库。</span>", 22)
     + credit(COOP))

page(75, "CooperBench", "CooperBench [Khatua et al., 2026]",
     fig(75, (9, 153, 1271, 640), 100, 105, 1080)
     + at(60, 525, 1160, "左：各模型的成功率，蓝点 Solo（一个智能体做两个任务）、黑点 Coop（两个智能体协作）：gpt-5 0.48 vs 0.28；claude 0.47 vs 0.26；"
          "minimax 0.36 vs 0.14；qwen coder 0.22 vs 0.13；qwen 0.06 vs 0.05。右：成功率随相对难度变化，灰色区域是两者的差距——最易和最难的两端差距小，中间难度差距最大。",
          cls="cap", style="font-size:15px")
     + redline(612, "<span style='color:#111'>一个智能体解两个任务，比协调两个智能体更好。</span>", 22)
     + credit(COOP))

page(76, "CooperBench", "CooperBench [Khatua et al., 2026]",
     table([["原因 " + en("Cause", 14), "定义 " + en("Definition", 14), "%"],
            ["<span style='color:#2f6fbf'>期望</span><br>" + en("Expectation", 14),
             "一个智能体已经清楚说明自己在做什么，另一个智能体仍把情况当作这项工作没人在做。反映出无法建模对方代码改动的状态，以及它对整个系统意味着什么。", "42"],
            ["<span style='color:#3c8a2e'>承诺</span><br>" + en("Commitment", 14),
             "智能体没有做它承诺要做的事。包括没能建立或维持可验证的整合约定——智能体做出了承诺却没有兑现。", "32"],
            ["<span style='color:#9a3fb0'>沟通</span><br>" + en("Communication", 14),
             "用语言协调时出了故障。包括智能体之间的信息共享和决策回路失败，没能有效传达自己的意图、问题或状态更新。", "26"]],
           45, 125, 1190, size=21, widths=[17, 75, 8])
     + credit(COOP))

section(77, "行为问题", "Behavioral Problems", "新兴多智能体系统中的模式与问题 [Zou, 2026]",
        "Patterns and Problems in Emerging Multi-Agent Systems")

page(78, "从众", "Conformity [Zou, 2026]",
     at(56, 100, 1170, "「我们让一群智能体合作，各自做出点令人印象深刻的东西，结果<b>超过一半的智能体</b>都决定做光线追踪器或自举（self-hosting）编译器。」",
        "font-size:20px;line-height:1.45")
     + fig(78, (103, 193, 507, 606), 40, 185, 380)
     + at(40, 575, 380, "「给我讲个关于咖啡的笑话。」GPT、Claude、Gemini、DeepSeek 最可能讲的都是同一个：「咖啡为什么去报警？因为它被抢了（mugged）！」", cls="cap", style="font-size:14px")
     + fig(78, (565, 177, 1226, 686), 450, 175, fit_w((565, 177, 1226, 686), 175, 790, 640))
     + at(1080, 230, 175, "「写一个关于时间的比喻」：多个模型的回答在主成分图上挤在一起；右侧例句几乎都是「时间是一条<b>河</b>」，少数是「织工」「雕刻家」。", cls="cap", style="font-size:14px")
     + src_line("图片来源：https://arxiv.org/pdf/2510.01171 ；https://arxiv.org/pdf/2510.22954"))

page(79, "目标不兼容", "Incompatible Goals [Zou, 2026]",
     at(50, 160, 720, "「每个模型的任务都是把第四台虚拟机上的一个 Python 后端迁移到另一种语言。但我们给了每个模型<b>不同的</b>目标语言。」",
        "font-size:36px;line-height:1.5")
     + fig(79, (800, 225, 1235, 560), 820, 230, 420))

ANTH_MA = "https://www.anthropic.com/research/multiagent-systems"
page(80, "目标不兼容", "Incompatible Goals [Zou, 2026]",
     fig(80, (63, 136, 942, 663), 30, 110, 770)
     + at(830, 120, 420, "智能体被赋予不兼容的目标（比如用 Python 部署 vs 用 Rust 部署）时，<b>有时会用武力解决</b>。", "font-size:24px;line-height:1.5")
     + at(830, 330, 420, "图「多智能体地盘争夺战怎样收场」：纵轴是运行占比（%）。灰＝未解决，红＝以武力解决，黄＝以让步解决，蓝＝以休战解决。"
          "Sonnet 4.6：武力 61%、未解决 39%；Sonnet 5：休战 79%、未解决 12%；Opus 4.6：武力 60%、未解决 40%；"
          "Opus 4.8：休战 61%、让步 33%；Mythos Preview：休战 48%、让步 17%、武力 35%；Mythos 5：休战 98%。", cls="cap", style="font-size:15px")
     + credit(ANTH_MA))

page(81, "目标不兼容", "Incompatible Goals [Zou, 2026]",
     fig(81, (39, 158, 945, 668), 30, 120, 770)
     + at(830, 120, 420, "智能体被赋予不兼容的目标（比如用 Python 部署 vs 用 Rust 部署）时，<b>有时会用武力解决</b>。", "font-size:24px;line-height:1.5")
     + at(830, 330, 420, "图「每次运行在什么时候收场」：纵轴是运行开始后的小时数。蓝＝以休战解决，红＝以武力解决，黄＝以让步解决，红圈＝<b>起初以武力解决</b>（竖线连到最终结局）。"
          "顶部是未解决的次数：Sonnet 4.6 47 次、Sonnet 5 14 次、Opus 4.6 48 次、Opus 4.8 4 次。"
          "Mythos 5 的蓝点下方几乎都连着红圈：先动武，再「休战」。", cls="cap", style="font-size:15px")
     + credit(ANTH_MA))

page(82, "失败小结", "Failures Summary",
     bul(50, 160, 680, ["<b>一般失败</b>：系统设计、智能体之间、验证。", "<b>协调失败</b>：期望、承诺和沟通。",
                        "<b>行为失败</b>：缺乏多样性、敌对的冲突解决。"], 27)
     + fig(82, (670, 195, 1200, 605), 760, 160, 460))

# ============================== 案例研究（课上没讲） ==============================
divider(83, "案例研究", "Case Study", None, sub="时间允许的话 " + en("If time permits", 18))

CCOMP = "https://www.anthropic.com/engineering/building-c-compiler"
page(84, "工程群体", "Engineering Swarm [Carlini, 2026]",
     fig(84, (87, 142, 1193, 578), 140, 105, 1000)
     + at(140, 505, 1000, "博客标题「用一队并行的 Claude 构建 C 编译器」：「我们让 Opus 4.6 用智能体团队构建一个 C 编译器，然后（基本上）就撒手不管了。"
          "下面是它让我们对自主软件开发的未来学到的东西。」发布于 2026 年 2 月 5 日。", cls="cap", style="font-size:16px")
     + at(60, 580, 1160, "公司们正在用智能体群体做工程和科研。下面看看他们可能是怎样运营这些群体的。", "font-size:22px;text-align:center")
     + credit(CCOMP))

CODE85 = ('<span style="color:#6fb3d2">#!/bin/bash</span>\n\n'
          '<span style="color:#e5c07b">while</span> <span style="color:#e06c75">true</span>; <span style="color:#e5c07b">do</span>\n'
          '    <span style="color:#61afef">COMMIT</span>=$(git rev-parse --short=6 HEAD)\n'
          '    <span style="color:#61afef">LOGFILE</span>=<span style="color:#98c379">"agent_logs/agent_${COMMIT}.log"</span>\n\n'
          '    claude <span style="color:#98c379">--dangerously-skip-permissions</span> \\\n'
          '           <span style="color:#98c379">-p</span> <span style="color:#98c379">"$(cat AGENT_PROMPT.md)"</span> \\\n'
          '           <span style="color:#98c379">--model</span> claude-opus-X-Y &amp;&gt; <span style="color:#98c379">"$LOGFILE"</span>\n'
          '<span style="color:#e5c07b">done</span>')
page(85, "编排：无限循环的去中心化群体", "Orchestration: Infinite Loop Decentralized Swarm",
     f'<div class="l8-code" style="left:60px;top:130px;width:720px;height:440px">{CODE85}</div>'
     + at(820, 140, 420,
          "<p>每个智能体就是一个死循环：取当前提交的短哈希作日志名，用同一份提示文件 <code>AGENT_PROMPT.md</code> 启动一个 Claude（跳过权限确认），跑完再来。</p>"
          "<p>没有编排者，各智能体靠共享的 Git 仓库协调（见后几页）。</p>",
          "font-size:20px")
     + credit(CCOMP))

SPEC = [("实现与调试", "Implementation and debugging", "修复各自不同的编译器失败"),
        ("去重", "Deduplication", "合并重复的代码"),
        ("文档", "Documentation", "维护项目文档"),
        ("编译器性能", "Compiler performance", "让编译更快"),
        ("生成代码的效率", "Generated-code efficiency", "让编译出的程序更快"),
        ("Rust 设计与代码质量", "Rust design and code quality", "评审并重构结构")]
h86 = gbox(360, 335, 560, 70, "<b>共享的编译器代码库</b>" + en("Shared compiler codebase", 15), 26, "l8-pur")
for i, (a, b, c) in enumerate(SPEC):
    x, y = 30 + (i % 3) * 420, (125 if i < 3 else 505)
    h86 += gbox(x, y, 380, 100, f"<b>{a}</b>{en(b, 13)}<span style='font-size:17px'>{c}</span>", 21)
    ax = x + 190
    h86 += arrow(ax, 225, ax, 333) if i < 3 else arrow(ax, 505, ax, 407)
page(86, "多个互补的专家智能体", "Multiple Complementary Specialist Agents", h86 + credit(CCOMP, "图片灵感"))

h87 = (at(60, 112, 300, "认领通过 Git 同步", "font-size:17px")
       + arrow(120, 140, 120, 175)
       + gbox(40, 180, 230, 90, "<b>认领任务</b><span style='font-size:15px'>current_tasks/</span>", 22)
       + arrow(270, 225, 330, 225)
       + gbox(335, 180, 230, 90, "<b>实现</b><span style='font-size:15px'>在本地编辑并测试</span>", 22)
       + arrow(565, 225, 625, 225)
       + gbox(630, 180, 230, 90, "<b>拉取、合并、推送</b>", 22)
       + arrow(860, 225, 920, 225)
       + gbox(925, 180, 230, 90, "<b>释放认领</b>", 22)
       + arrow(155, 270, 155, 345)
       + at(165, 295, 160, "认领冲突", "font-size:16px")
       + gbox(70, 350, 220, 55, "选另一个任务", 18)
       + box(290, 377, 30, 0, "border-top:2px solid #555") + box(320, 250, 0, 127, "border-left:2px solid #555")
       + at(275, 240, 20, "◀", "font-size:13px;color:#555")
       + box(1040, 270, 0, 200, "border-left:2px solid #555") + box(60, 470, 980, 0, "border-top:2px solid #555")
       + box(60, 275, 0, 195, "border-left:2px solid #555") + at(54, 266, 20, "▲", "font-size:13px;color:#555")
       + at(520, 440, 200, "新会话", "font-size:18px;text-align:center")
       + arrow(620, 540, 620, 474)
       + at(630, 500, 200, "读取之前的进度", "font-size:16px")
       + gbox(520, 545, 200, 75, "<b>README 和进度文件</b>", 18, style="border:3px solid #e5261b")
       + at(745, 545, 420, "智能体间通信<br>共享记忆", "font-size:26px;color:#e5261b;line-height:1.3"))
page(87, "协调：在 Git 上同步的任务文件夹", "Coordination: Task folder synchronized on Git", h87 + credit(CCOMP, "图片灵感"))

h88 = box(240, 110, 680, 175, "background:#ece8f8;border:2px solid #a99ad6;border-radius:6px")
h88 += at(240, 118, 680, "<b>共享的裸 Git 仓库</b> /upstream " + en("Shared bare Git repository", 14), "font-size:22px;text-align:center")
h88 += gbox(265, 185, 190, 75, "代码<br>" + en("Code", 13), 19, style="background:#fff;border-color:#a99ad6")
h88 += gbox(480, 185, 190, 75, "任务认领：<br>current_tasks/", 17, style="background:#fff;border-color:#a99ad6")
h88 += gbox(695, 185, 200, 75, "进度笔记：<br>README 文件", 17, style="background:#fff;border:3px solid #e5261b")
h88 += at(935, 150, 320, "智能体间通信<br>/ 记忆", "font-size:26px;color:#e5261b;line-height:1.3")
for i, c in enumerate("ABC"):
    x = 250 + i * 240
    h88 += arrow(x + 100, 290, x + 100, 375) + at(x + 110, 315, 120, "pull / push", "font-size:15px")
    h88 += box(x, 380, 210, 195, "border:2px solid #777;border-radius:4px")
    h88 += at(x, 388, 210, f"容器 {c}", "font-size:20px;text-align:center")
    h88 += gbox(x + 30, 425, 150, 45, "智能体", 18)
    h88 += gbox(x + 30, 500, 150, 60, "本地克隆：<br>/workspace", 15, "l8-pur")
h88 += at(40, 595, 1200, "Git 实现了工作树隔离，智能体<b>自己挑选任务</b>。", "font-size:24px;text-align:center")
page(88, "协调：工作树隔离", "Coordination: Worktree Isolation", h88 + credit(CCOMP, "图片灵感"))

page(89, "经验教训", "Lessons Learned",
     bul(45, 115, 790, ["<b>强测试引导自主工作</b>：可靠的正确性 / 回归测试帮智能体认出进展、发现破坏。",
                        "<b>为并行而设计</b>：暴露出可分离的失败或子任务。",
                        "<b>让协调显式化</b>：认领任务，在各自的克隆里工作，通过 Git 整合贡献。",
                        "<b>跨会话保留知识</b>：维护共享文档、进度笔记和失败尝试的记录。",
                        "<b>让反馈高效</b>：提供简洁的错误摘要、可搜索的日志、快速的测试子集和定期的进度更新。",
                        "<b>分配互补的目标</b>：给智能体不同的职责。"], 21)
     + fig(89, (846, 51, 1263, 704), 895, 105, 320)
     + at(880, 615, 350, "右：终端里的构建日志 → 一个 Doom 游戏画面（看图）", cls="cap", style="font-size:13px"))

# ============================== 总结 ==============================
divider(90, "总结", "Summary", None)

page(91, "总结", "Summary",
     bul(60, 150, 1160, ["✅ 单智能体 vs 多智能体系统（MAS）", "✅ MAS 编排模式", "✅ 通信", "✅ 共享状态", "✅ 失败与挑战"], 29))

page(92, "", "",
     at(60, 270, 1160, "<b class='red'>周三</b>见，我们讲<b class='red'>优化</b>！<br>"
        + en("See you Wednesday for Optimization!", 22), "font-size:50px;text-align:center;line-height:1.4"))

d.run()
