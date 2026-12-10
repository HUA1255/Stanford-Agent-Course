"""CS329Z Lecture 19（Proactive Agents，课表题目 Personal Agents，讲者 Diyi Yang）中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 19 · 主动式智能体")

RED = "#9b1c1c"

# 本讲自己的样式：类名加前缀 l19-，不和共享库的绝对定位类重名
CSS = """
.l19-tab { position:absolute; border-collapse:collapse; }
.l19-tab th, .l19-tab td { border:1px solid #bbb; padding:6px 12px; font-size:18px; line-height:1.35; text-align:left; vertical-align:middle; }
.l19-tab th { background:#f3f3f3; }
.l19-sub { position:absolute; font-size:23px; line-height:1.5; color:#444; }
.l19-sub b { color:#222; }
.l19-box { position:absolute; border-radius:10px; padding:12px 16px; font-size:20px; line-height:1.5; }
.l19-math { font-family:"Times New Roman", "STIXGeneral", serif; font-style:italic; }
.l19-math sub, .l19-math sup { font-size:62%; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


def SUB(t, y=112, w=1170, x=56, size=23):
    return f'<div class="l19-sub" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{t}</div>'


def box(x, y, w, html, bg="#f6f6f6", style=""):
    return f'<div class="l19-box" style="left:{x}px;top:{y}px;width:{w}px;background:{bg};{style}">{html}</div>'


def fig(n, r, x, y, w):
    return d.fig(n, r, x, y, w)


def cap(x, y, w, html, size=15, style=""):
    return at(x, y, w, html, f"font-size:{size}px;line-height:1.5;{style}", cls="cap")


def cite(t):
    return src_line("来源：" + t)


def M(t):
    return f'<span class="l19-math">{t}</span>'


def table(rows, x, y, w, size=18, widths=None, cell_style=None):
    h = f'<table class="l19-tab" style="left:{x}px;top:{y}px;width:{w}px">'
    for i, r in enumerate(rows):
        tag = "th" if i == 0 else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            ex = cell_style(i, j) if cell_style else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{ex}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


AGENDA = [("为什么现在做主动式智能体", "Why proactive agents now", 10),
          ("感知：常驻循环", "Perceive: the always-on loop", 5),
          ("建模：学习用户", "Model: learning the user", 15),
          ("预测：下一步动作", "Predict: the next action", 10),
          ("行动：何时帮忙，怎样评判", "Act: when to help, and how to judge it", 20),
          ("隐私与开放问题", "Privacy and open questions", 5)]


def overview(n, done):
    page(n, "本讲概览", "Overview", zh_slides.agenda(AGENDA, done=done, top=130, gap=14, size=25))


SHAO = "Shao 等，Deep Personalization: Continuous Context Observation for Local Proactive Agents"
NAP = "Shaikh 等 2026，Learning Next Action Predictors from Human-Computer Interaction，COLM 2026"

# ============================== 开场 ==============================
page(1, "", "",
     fig(1, (1041, 32, 1236, 227), 1080, 40, 150)
     + at(60, 190, 1160, "CS 329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:36px;text-align:center")
     + at(60, 265, 1160, "主动式智能体<br>" + en("Proactive Agents", 30),
          f"font-size:64px;font-weight:800;color:{RED};text-align:center;line-height:1.35")
     + at(60, 455, 1160, "Diyi Yang", "font-size:32px;text-align:center")
     + at(60, 520, 1160, "2026-12-02 · 第 19 讲（课表题目：Personal Agents 个人智能体）", "font-size:20px;color:#666;text-align:center"))

page(2, "通知", "Announcements",
     at(56, 140, 1160, "<b>期末展示</b> " + en("Final Presentation", 20) + "<br>• 12 月 9 日 15:30–18:30<br>• 每组展示不超过 7 分钟，问答 3 分钟",
        "font-size:28px;line-height:1.7")
     + at(56, 360, 1160, "<b>「Leaving the Lab」，讲者 Braden Hancock</b>" + en("“Leaving the Lab” by Braden Hancock", 20)
          + "<br>• 今天 14:35–14:50", "font-size:28px;line-height:1.7"))

page(3, "本讲概览", "Overview",
     zh_slides.agenda(AGENDA, done=0, top=130, gap=14, size=25,
                      objective="解释主动式智能体怎样利用上下文决定何时帮忙，并评估这个决定。",
                      objective_en="Explain how a proactive agent uses context to decide when to help, and evaluate that decision."))

PRODUCTS = [("OpenClaw", "开源", "2026 年 1 月"), ("Computer", "Perplexity", "2026 年 2 月"),
            ("Gemini Spark", "Google", "2026 年 5 月"), ("Siri AI", "Apple", "2026 年 6 月"),
            ("Grok Bot", "xAI", "2026 年 8 月"), ("Muse", "Meta", "2026 年 9 月"),
            ("dots", "OpenAI", "2026 年 9 月"), ("Claude Duet", "Anthropic", "2026 年 10 月")]
page(4, "个人与主动式智能体", "Personal &amp; Proactive Agent",
     at(60, 150, 520, "<br>".join(f"<b>{a}</b>（{b}），{c}" for a, b, c in PRODUCTS), "font-size:24px;line-height:1.85")
     + fig(4, (590, 135, 1240, 680), 640, 125, 580)
     + cap(60, 590, 520, "右侧是这些产品的图标（原页没有逐一标注对应关系）。", 14, "color:#777"))

page(5, "为什么现在做主动式智能体", "Why Proactive Agents Now",
     bul(60, 150, 1160, ["模型越来越能理解用户意图",
                         "长程任务变得可行",
                         "在后台运行模型越来越便宜",
                         "智能体可以通过工具和 MCP 接触邮件、日历和文件",
                         "记忆让上下文跨会话延续"], 28))

page(6, "被动式 vs. 主动式智能体", "Reactive vs. Proactive Agent",
     box(60, 140, 540, "<b style='font-size:26px'>被动式智能体</b> " + en("Reactive Agent", 18)
         + "<br>📌 等待明确的指令<br>📌 用户必须把一切都说清楚<br>📌 对你的了解有限", "#f3f3f3", "font-size:24px;line-height:1.8")
     + box(660, 140, 560, "<b style='font-size:26px'>主动式智能体</b> " + en("Proactive Agent", 18)
           + "<br>📍 预判你需要什么，在你开口前行动<br>📍 补上没说出口的目标、上下文、偏好<br>📍 对你的了解在不断演进", "#fdecea", "font-size:24px;line-height:1.8"))

page(7, "被动式与主动式智能体的对比", "Comparison btw Reactive vs. Proactive Agents",
     fig(7, (44, 165, 1167, 662), 190, 115, 900)
     + cap(60, 525, 1160, "<b>环境观察</b>：John 发来邮件「我想约你 10 月 9 日下午 3 点在 Starbucks 讨论合作」。<br>"
           "<b>左 · 被动式智能体</b>：用户先说「帮我约 John 10 月 9 日下午 3 点在 Starbucks 见面」，智能体回答「好的，我来更新你的日历」——<b>收到指令后</b>才去解决任务。<br>"
           "<b>右 · 主动式智能体</b>：智能体先问「需要我帮你约 John 10 月 9 日下午 3 点在 Starbucks 见面吗？」，用户回答「好，约吧！」——<b>在指令之前</b>自发去解决任务。", 15)
     + cite("Lu 等，2024"))

page(8, "主动式智能体的好处", "Benefits of Proactive Agents",
     at(56, 115, 820, "生产力更高（chen 等，2025）<br>提示负担更低<br>可以异步工作：ChatGPT Pulse（OpenAI，2025）", "font-size:25px;line-height:1.65")
     + fig(8, (44, 400, 740, 682), 40, 270, 760)
     + fig(8, (740, 490, 952, 620), 880, 470, 200)
     + fig(8, (826, 120, 1249, 483), 900, 100, 330)
     + cap(900, 390, 330, "ChatGPT Pulse：「今天就到这里。明天我想讲讲独特的旅行点子、几条育儿建议和最新的科幻小说。你还想看什么？」按钮：为明天策划。", 13)
     + cap(40, 585, 820, "四项任务里完成的子任务比例（%），对比基线 Baseline、持续建议 Persistent Suggest、建议 Suggest、建议 + 预览 Suggest+Preview 四种方式。", 13))

# ============================== 历史 ==============================
page(9, "1970 年代：用户模型", "1970s: User Models",
     at(56, 125, 380, "<b>好调节器定理</b> " + en("Good Regulator theorem", 16)
        + "（Conant &amp; Ashby，1970）：任何调节另一个系统的系统，都必须包含那个系统的一个模型。", "font-size:21px;line-height:1.55")
     + fig(9, (24, 390, 479, 682), 50, 330, 330)
     + cap(50, 548, 380, "原论文示意图：扰动 D 经 φ 作用于系统 S、经 ρ 作用于调节器 R，两者再经 ψ 决定结果 Z；调节的目标是让结果落进 G。", 13)
     + fig(9, (542, 143, 1270, 697), 440, 120, 530)
     + cap(985, 125, 260, "<b>用户模型的用途</b><br>（Finin 的 GUMS，1979）<br>"
           "① <b>从用户获取输入</b>：决定问什么、怎么问；解读回答（消解歧义、解读指代表达）<br>"
           "② <b>提供帮助和建议</b>：评估相关性；知道何时主动提供信息；处理误解（识别、纠正）<br>"
           "③ <b>理解用户的信息寻求行为</b>：识别用户目标、用户计划<br>"
           "④ <b>给用户输出</b>：决定说什么（建模相关性、提供前置信息）、怎么说（构造指代表达、措辞选择）", 14))

page(10, "1980 年代：GOMS 与 KLM", "1980s: GOMS and KLM",
     SUB("<b>KLM 与 GOMS</b>（Card、Moran &amp; Newell，1983）：建模专家怎样达成一个目标。")
     + fig(10, (100, 150, 560, 600), 60, 175, 400)
     + fig(10, (751, 59, 1178, 589), 520, 165, 340)
     + cap(900, 180, 340, "<b>左：GOMS 的层次</b><br>初始情境 → 用选择规则在方法 A、B 之间挑一个 → 每个方法是一串操作符 → 达成目标。<br><br>"
           "<b>右：论文首页</b><br>《The Keystroke-Level Model for User Performance Time with Interactive Systems》（Card、Moran，Xerox PARC；Newell，CMU）。"
           "摘要：给定任务和用户方法，把按键等低层操作（包括用户的心理准备和系统响应）的时间加总，预测专家完成任务要花多久。", 16))

page(11, "1990 年代：界面智能体", "1990s: Interface Agents",
     SUB("<b>界面智能体</b>（Maes &amp; Kozierok，1993）：从用户过去的操作中学习，用<b>置信度</b>决定何时给建议、何时直接行动。")
     + fig(11, (40, 107, 1240, 613), 170, 160, 940)
     + cap(60, 560, 1160, "原论文图 1：提醒智能体观察并记住用户在日历应用里的所有操作（左图）。当它认为自己知道用户会怎样回应一个会议邀请时，"
           "可以给出建议（右图）；如果置信度足够高，甚至直接自动执行（图中未画出）。", 15))

page(12, "1990 年代：混合主动系统", "1990s: Mixed-Initiative Systems (Horvitz, 1999)",
     fig(12, (54, 232, 600, 487), 50, 140, 520)
     + cap(50, 392, 520, "表 1：决定是否让智能体提供服务时考虑的四种结果——行动或不行动 × 用户想要或不想要这个目标。", 14)
     + at(56, 470, 520, f"<b>A</b>：智能体行动<br><b>G</b>：用户确实有这个目标<br><b>p = p(G | E)</b>：给定证据 E，这个目标为真的概率", "font-size:20px;line-height:1.7")
     + fig(12, (622, 184, 1259, 592), 620, 140, 600)
     + cap(620, 530, 600, "图 4：行动（Action）与不行动（No Action）的期望效用随 p(G|E) 变化的两条直线，交点给出阈值概率 P*：p 超过 P* 就行动。", 14))

PRINCIPLES = [("自动化要真正增值", "Value-added automation"),
              ("考虑用户目标的不确定性", "Uncertainty about user goals"),
              ("考虑用户的注意力和时机", "User’s attention and timing"),
              ("由代价、收益、不确定性定出理想行动", "Costs, benefits, uncertainty → ideal action"),
              ("用对话消解关键的不确定性", "Dialog to resolve key uncertainties"),
              ("用户能直接调用和终止", "Direct invocation and termination"),
              ("尽量降低猜错的代价", "Minimize cost of poor guesses"),
              ("按不确定程度调整服务范围的精确度", "Scope precision to uncertainty"),
              ("和用户一起细化结果", "Refine results together"),
              ("行为合乎社交礼仪", "Socially appropriate behavior"),
              ("记住最近的交互", "Memory of recent interactions"),
              ("通过观察来学习", "Learn by observing")]
ROWBG = ["#dbe9f6", "#fbe3d6", "#f2d6ee", "#dcf0d5"]
page(13, "1990 年代：混合主动系统", "1990s: Mixed-Initiative Systems (Horvitz, 1999)",
     "".join(box(56 + (i % 3) * 395, 125 + (i // 3) * 125, 370,
                 f"<span style='color:#666;font-size:16px'>{i + 1}</span><br>{zh}<br>" + en(e, 15),
                 ROWBG[i // 3], "height:108px;font-size:20px;line-height:1.35;border-radius:4px")
             for i, (zh, e) in enumerate(PRINCIPLES)))

# ============================== 感知 ==============================
overview(14, 1)

STEPS = [("感知", "Perceive", "观察用户：交互、日常的电脑使用"),
         ("建模", "Model", "推断潜在结构：偏好、知识、目标、习惯"),
         ("预测", "Predict", "预判用户接下来会做什么、需要什么"),
         ("行动", "Act", "决定要不要帮、何时帮、怎么帮")]
page(15, "主动式智能体", "Proactive Agents",
     fig(15, (46, 226, 130, 614), 40, 226, 84)
     + "".join(at(140, 215 + i * 100, 1000, f"<b style='font-size:28px'>{a}</b> " + en(b, 18) + f"<br>{c}", "font-size:24px;line-height:1.5")
               for i, (a, b, c) in enumerate(STEPS)))

COMP = [("触发器", "Trigger", "事件或定时唤醒智能体", "#fff", True),
        ("环境", "Environment", "持续感知和观察，如屏幕、应用、日历", "#f6dede", False),
        ("记忆", "Memory", "跨会话的用户模型，如偏好、目标、习惯", "#bfe3a3", False),
        ("规划与推理", "Planning &amp; Reasoning", "预测下一条建议，并起草要提供的帮助", "#8fd3f4", False),
        ("打断闸门", "Interrupt gate", "要不要开口、何时开口插话", "#fff", True),
        ("LLM 核心", "LLM Core", "", "#fbe0d3", False),
        ("工具", "Tools", "在用户的应用里做检索、写代码或操作电脑", "#c9e8f5", False),
        ("智能体行动", "Agent actions", "行动，而且常常是自发的：建议、通知、每日简报", "#d9cdea", False),
        ("反馈", "Feedback", "被接受和被拒绝的建议会更新记忆", "#fff", True)]
page(16, "主动式智能体的关键组件", "Key Components of Proactive Agents",
     "".join(f'<div class="abs" style="left:0;top:{120 + i * 56}px;width:1280px;height:50px;background:{"#ec7a3c" if hl else "transparent"}"></div>'
             + f'<div class="abs" style="left:40px;top:{126 + i * 56}px;width:300px;height:38px;background:{bg};border:1px solid #888;border-radius:6px;'
               f'text-align:center;font-size:19px;line-height:36px"><b>{zh}</b> <span class="en" style="font-size:14px">{e}</span></div>'
             + at(370, 130 + i * 56, 880, desc, f"font-size:20px;{'color:#fff' if hl else ''}")
             for i, (zh, e, desc, bg, hl) in enumerate(COMP))
     + cap(56, 630, 700, "橙色行是原页高亮的三项：触发器、打断闸门、反馈。", 13, "color:#777"))

ARROW = lambda x, y, w, t, left=False: (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;border-top:2px solid #222"></div>'
                                        f'<div class="abs" style="left:{x - 4 if left else x + w - 8}px;top:{y - 10}px;font-size:14px">{"◀" if left else "▶"}</div>'
                                        + at(x, y - 50 if not left else y + 6, w, t, "font-size:16px;text-align:center"))
BOXS = "border:2px solid #222;border-radius:0;height:380px;font-size:21px;line-height:1.6"
page(17, "OpenClaw：Mac mini 加云端 API", "OpenClaw: Mac Mini and Cloud API",
     fig(17, (987, 0, 1228, 222), 50, 572, 80)
     + box(40, 170, 300, "<b>你的手机</b><br><br>📱<br><br><b>聊天应用</b><br>Telegram、WhatsApp、iMessage", "#fff", BOXS)
     + box(470, 170, 320, "<b>家里的 Mac mini</b><br><br>🖥<br><br><b>OpenClaw 网关</b> " + en("Gateway", 15) + "<br>常驻运行：读文件、操控应用", "#fff", BOXS)
     + box(920, 170, 320, "<b>云端模型 API</b><br><br>☁️<br><br>运行模型<br>按用量付费", "#fff", BOXS)
     + ARROW(345, 330, 120, "消息<br>" + en("message", 13))
     + ARROW(345, 380, 120, "回复 " + en("reply", 13), left=True)
     + ARROW(795, 330, 120, "聊天请求<br>" + en("Chat request", 13))
     + ARROW(795, 380, 120, "Token 流 " + en("Token stream", 13), left=True))

GRID = [("指令", "Instructions", "这份工作是什么、到哪里为止"), ("技能", "Skills", "每次都要照做的步骤"),
        ("插件、MCP", "Plugins, MCP", "工具和服务，各智能体共用"), ("自动化", "Automations", "不用开口就会运行（如定时）")]
page(18, "OpenClaw：智能体与模板", "OpenClaw: Agents and Templates",
     "".join(box(50 + (i % 2) * 245, 130 + (i // 2) * 215, 235, f"<b>{a}</b><br>" + en(b, 14) + f"<br><br>{c}", "#fff",
                 "border:2px solid #222;border-radius:0;height:205px;font-size:20px")
             for i, (a, b, c) in enumerate(GRID))
     + fig(18, (535, 155, 1256, 636), 570, 125, 660)
     + cap(570, 570, 660, "OpenClaw 按需唤醒架构：用户机器（浏览器 → SSH 隧道）连到常驻 CPU 虚拟机（OpenClaw 网关 → 唤醒代理 → JarvisLabs CLI 创建 / 恢复 / 暂停 GPU；状态与策略）；"
           "按需 GPU 上跑 vLLM 服务和模型权重。GET /v1/models 不唤醒 GPU；POST /chat/completions 唤醒算力；空闲超时就暂停 GPU。", 13)
     + cite("https://huggingface.co/blog/chansung/openclaw-on-demand"))

page(19, "常驻智能体（Anthropic，2026）", "Always-On Agent (Anthropic 2026)",
     SUB("<b>循环：</b>事件收件箱、定时器、记忆、权限、发件箱")
     + fig(19, (44, 230, 968, 650), 40, 180, 760)
     + cap(830, 190, 410, "时间线：智能体大部分时间在<b>睡眠</b>，不花 token；<b>一个 webhook 到达</b>时短暂醒来<b>运行</b>：<br>"
           "① 事件到达<br>② 会话开始<br>③ 智能体循环运行<br>④ 这次运行把结果写回<br><br>"
           "每次运行都会读写<b>存储状态</b>，它在多次运行之间保留。", 18)
     + cite("https://claude.com/resources/articles/building-always-on-agents"))

page(20, "这些组件怎样拼在一起", "How these Components Fit Together",
     SUB("<b>常驻：</b>每次运行都很短，但循环永不停止")
     + fig(20, (24, 200, 962, 712), 40, 165, 760)
     + cap(830, 175, 410, "<b>什么启动一次运行</b>：定时器到点触发 → 进入<b>事件收件箱</b><br><br>"
           "<b>一次运行用到什么</b>：在会话里启动或恢复；读出记忆，写入它学到的东西；每次工具调用都经过<b>权限</b>检查；还可以设一个后续定时器<br><br>"
           "<b>什么离开一次运行</b>：<b>发件箱</b>——发消息，或什么也不说<br><br>"
           "用户的回答又作为一个新事件回到收件箱。", 17))

# ============================== 建模 ==============================
overview(21, 2)

page(22, "常驻智能体：三种设计", "Always-On Agents: Three Designs",
     table([["", "OpenClaw", "Anthropic", "通用用户模型 " + en("General User Model", 14)],
            ["<b>什么唤醒它</b><br>" + en("Wakes on", 14), "消息和定时自动化", "事件和定时器", "用户在屏幕上做的事"],
            ["<b>记在哪里</b><br>" + en("Remembers in", 14), "Markdown 文件", "记忆文件", "关于用户的命题，带置信度"],
            ["<b>通过什么行动</b><br>" + en("Acts through", 14), "技能、MCP 服务器", "工具，在权限范围内", "建议"]],
           60, 140, 1160, size=22, widths=[22, 26, 26, 26],
           cell_style=lambda i, j: "padding:22px 14px;border-left:none;border-right:none;"))

page(23, "演示：用户在看巧克力冰淇淋食谱", "（原页无标题，演示截图）",
     fig(23, (0, 0, 1280, 720), 40, 125, 820)
     + cap(890, 135, 350, "屏幕截图：用户在 Taste of Home 网站上看「巧克力冰淇淋」食谱。<br><br>这类日常的电脑使用画面，正是下一页通用用户模型（GUM）的观察对象。", 18))

page(24, "通用用户模型 GUM：从观察到建议", "（原页无标题）",
     fig(24, (0, 6, 1278, 715), 30, 115, 860)
     + cap(905, 120, 345, "<b>观察</b>：非结构化、多模态交互的快照（如消息「@diyi，你的演讲幻灯片呢？」（1 天前）、GUM 论文页面、Stanford NLP 页面）<br><br>"
           "<b>命题</b>：带置信度的推断，如「拖着没做演讲幻灯片 0.6」「斯坦福大学教授 1.0」「在和 Bichael Mernstein 做 GUM 1.0」「对通用用户模型感到兴奋 0.8」<br><br>"
           "<b>建议</b>：基于 GUM 的主动推荐——（在所有学生中搜索）「我给你的学生 Omar 起草了一条消息：你发出去，他会帮你做完演讲幻灯片」", 15)
     + cite("幻灯片由 Omar Shaikh 提供"))

page(25, "GUM 的每一步都由大模型实现", "Each Step in GUM Parameterized by LLMs",
     fig(25, (40, 140, 1160, 670), 30, 150, 780)
     + cap(835, 140, 410, "<b>观察与审计</b>：把截图详细转写成文字；按<b>情境完整性</b>做隐私评估（如银行账单「-$23,456」被打叉，不进入模型）<br><br>"
           "<b>提出</b>：提出新命题，如「拖着没做演讲幻灯片 0.7」<br><br>"
           "<b>检索</b>：取出相似的旧命题——「喜欢做搞笑的幻灯片 0.5」「在和 Bichael Mernstein 做 GUM 0.8」「对在 AACL 演讲感到兴奋 0.7」<br><br>"
           "<b>修订</b>：跳过、合并或更新命题——前两条置信度更新为 0.7、0.4；重复的那条合并成「对参加 AACL 2025 感到兴奋 0.8」", 15))

page(26, "GUMBO：建在 GUM 之上的主动、私密助手", "GUMBO: Proactive and Private Assistant on top of GUM",
     fig(26, (40, 200, 1262, 610), 140, 140, 1000)
     + cap(60, 490, 1160, "<b>GUM</b> 里的命题：拖着没做演讲幻灯片 0.6；最喜欢的学生是 Omar Shaikh 0.8；在和 Bichael Mernstein 做 GUM 1.0<br>"
           "→ <b>GUMBO</b> 在所有学生中搜索，给出建议：「我给你的学生 Omar 起草了一条消息：你发出去，他会帮你做完演讲幻灯片」", 18)
     + cite("Shaikh 等，Creating General User Models from Computer Use，UIST 2025，最佳论文提名（Best Paper Honorable Mention）"))

Y, G, R = "#fff3c4", "#dcefd2", "#f6d0d0"
page(27, "GUMBO：什么时候给建议", "GUMBO: When to Suggest",
     fig(27, (864, 16, 1280, 293), 1000, 20, 240)
     + '<div class="abs" style="left:990px;top:128px;width:80px;height:40px;background:#fff"></div>'
     + at(60, 150, 900, "触发条件 " + en("Trigger Condition", 16) + "：" + M("E[U<sub>interrupt</sub>] &gt; E[U<sub>¬interrupt</sub>]"), "font-size:28px")
     + at(60, 250, 1160, M("E[U<sub>interrupt</sub>] = <span style='color:#d4a000'>P(τ)</span> · <span style='color:#2e7d32'>B</span> + (1 − P(τ)) · (−<span style='color:#c00000'>C<sub>FP</sub></span>)"), "font-size:32px")
     + at(60, 430, 1160, M("E[U<sub>¬interrupt</sub>] = P(τ) · (−<span style='color:#c00000'>C<sub>FN</sub></span>) + (1 − P(τ)) · 0"), "font-size:32px")
     + box(130, 320, 260, "P(τ)：这条建议有用的置信度", Y, "font-size:17px")
     + box(420, 320, 280, "B：完成一条有用建议的收益", G, "font-size:17px")
     + box(730, 320, 340, "C<sub>FP</sub>：误报的代价（没用的建议）", R, "font-size:17px")
     + box(320, 500, 360, "C<sub>FN</sub>：漏报的代价（错过了有用的建议）", R, "font-size:17px")
     + cap(1010, 238, 230, "（Office 回形针助手 Clippy 的弹窗）", 13, "color:#777"))

page(28, "GUM 准确且校准良好", "GUMs Are Accurate and Calibrated",
     at(56, 150, 560, "在 <b>18</b> 名参与者的 <b>3600</b> 封邮件上评测<br><br>推断的准确率是 <b>76.2%</b><br><br>校准曲线一直在<b>信心不足</b>的区域",
        "font-size:26px;line-height:1.55")
     + fig(28, (609, 148, 1242, 625), 630, 120, 600)
     + cap(630, 580, 600, "横轴：置信度；纵轴：准确率。虚线是完美校准，橙线是实际。左上绿区 = 信心不足（实际比自报的更准），右下粉区 = 过度自信。", 14))

page(29, "评估 GUMBO", "Evaluating GUMBO",
     at(56, 160, 500, "所有人都对「用大量上下文给出的建议」感到兴奋<br><br>在 1–7 分的李克特量表上：<br>• 10% 完美（7 分）<br>• 46% 有用（≥5 分）",
        "font-size:26px;line-height:1.55")
     + box(600, 120, 620, "<b>大胆且有主见</b> " + en("Bold and Opinionated", 15) + " 😈<br>P1 在自己的研究项目里修 bug 修得很挣扎。<br>P3 把和导师沟通排在和其他人沟通之前。",
           "#fdeeea", "font-size:22px;border-radius:24px;padding:18px 24px")
     + box(600, 360, 620, "「它知道我们的预算、我们要搬去哪里、我在为这次搬家发愁。它从入住日期倒推，排好了日程，还找到了搬家服务。而且我一半的对话都不是英文的。」",
           "#e3ecf7", "font-size:21px;border-radius:24px;padding:18px 24px"))

# ============================== 预测 ==============================
overview(30, 3)

page(31, "演示：用户在看冰淇淋做法视频", "（原页无标题，演示截图）",
     fig(31, (86, 0, 1194, 720), 40, 120, 720)
     + cap(790, 140, 450, "屏幕录像截图：用户在 YouTube 上看《Ice Cream | Basics with Babish》，鼠标停在「Download 下载」按钮附近。<br><br>"
           "接下来几页的「下一步动作预测」，就是根据这样的屏幕操作序列，预测用户接下来会做什么。", 18))

page(32, "下一步动作预测（NAP）", "Next Action Prediction (NAP)",
     SUB("NAP 在事件序列 " + M("ℰ = {e<sub>1</sub>, e<sub>2</sub>, … e<sub>T</sub>}") + " 上运行")
     + fig(32, (257, 199, 773, 371), 60, 170, 500)
     + cap(600, 185, 620, "每个事件 = （动作, 截图）加时间戳：<br>e<sub>1</sub> =（按下闹钟的贪睡 snoozes alarm，img_1.png）07:00<br>e<sub>2</sub>、e<sub>3</sub>：07:01、07:02 又各贪睡一次……", 17)
     + SUB("……并根据最近的上下文预测<b>未来的事件</b>", y=355)
     + fig(32, (149, 447, 1037, 599), 60, 410, 780)
     + cap(870, 420, 370, "预测结果：{ 贪睡（snoozes alarm），关掉闹钟（dismisses alarm），打开手机（opens phone）} ~ " + M("p<sub>θ</sub><sup>π</sup>") + "（· | 最近三次贪睡事件）", 17)
     + cite(NAP))

L = "#fff3c4"
page(33, "把下一步动作预测（NAP）形式化", "Formulate Next Action Prediction (NAP)",
     fig(33, (60, 262, 1110, 455), 60, 262, 1050)
     + box(70, 200, 370, "未来上下文窗口大小 " + M("h"), L, "font-size:19px;text-align:center;border-radius:0;padding:8px")
     + box(716, 200, 378, "过去上下文窗口大小 " + M("k"), L, "font-size:19px;text-align:center;border-radius:0;padding:8px")
     + box(70, 470, 374, "下一步动作：预测出的事件", "#fbe3d6", "font-size:19px;text-align:center;border-radius:0;padding:14px 8px")
     + box(464, 470, 236, "VLM 策略", "#dbe9f6", "font-size:19px;text-align:center;border-radius:0;padding:14px 8px")
     + box(716, 470, 378, "上下文：最近的事件历史", "#dcf0d5", "font-size:19px;text-align:center;border-radius:0;padding:14px 8px"))

page(34, "NAPsack：大规模标注交互数据", "NAPsack: Labeling Interaction Data at Scale",
     fig(34, (80, 140, 1080, 580), 40, 115, 820)
     + cap(890, 130, 350, "<b>采集</b>：屏幕截图 + IO 事件（按键 Key、鼠标移动 Move、点击 Click、滚动 Scroll）<br><br>"
           "<b>压缩</b>：把连续的 IO 事件按截图聚成段<br><br>"
           "<b>标注</b>：用 VLM 给每一段写动作描述，如「在 Figma 的一个画框上拖出一个蓝色矩形」「向下滚动并按下 CTRL+V」", 17)
     + box(140, 520, 1000, "1800 小时屏幕使用、190 万张截图、36 万条标注动作", "#fbe3d6", "font-size:26px;text-align:center"))

page(35, "LongNAP：长上下文的下一步动作预测", "LongNAP: Long-context Next Action Prediction",
     fig(35, (38, 113, 1242, 629), 165, 112, 950)
     + cap(60, 525, 1160, "<b>过去上下文</b>：查邮件 → 读评审意见（「每天早晚查一遍所有邮件……」「把所有评审意见分享给合作者等人……」）。"
           "<b>长上下文预测器</b>先推理（「根据过去的模式，用户会给合著者发消息分工，并检查哪些消融实验已经跑过……」），对过去上下文做推理来预测未来动作。"
           "<b>未来动作</b>（实际：访问 WanDB → 给合作者发消息）的候选：候选 1 访问 WanDB → 给导师发消息，reward = 0.81；"
           "候选 2 访问 WanDB → 关电脑，0.34；……候选 N 访问 YouTube → 点「Ice Cream…」，0.00。", 14))

FM = "font-size:25px;line-height:1.3"
page(36, "LongNAP：先检索，再预测", "（原页无标题）",
     at(50, 120, 580, M("z<sup>retrieve</sup> ~ p<sub>θ</sub>(· | ℰ<sub>t−k:t</sub>)"), FM)
     + cap(70, 155, 560, "先推理「要从记忆里找什么」", 15, "color:#666")
     + at(50, 190, 580, M("D = ℛ(z<sup>retrieve</sup>)"), FM)
     + cap(70, 225, 560, "按这个推理去检索，得到记忆 D", 15, "color:#666")
     + at(50, 260, 580, M("z<sup>predict</sup> ~ p<sub>θ</sub>(· | ℰ<sub>t−k:t</sub>, z<sup>retrieve</sup>, D)"), FM)
     + cap(70, 295, 560, "再推理「用户接下来会做什么」", 15, "color:#666")
     + at(50, 330, 580, M("ℰ<sub>t+1:t+h</sub> ~ π<sub>θ</sub>(· | ℰ<sub>t−k:t</sub>, D, z<sup>predict</sup>)"), FM)
     + cap(70, 365, 560, "最后生成未来的动作", 15, "color:#666")
     + at(50, 405, 580, "<b>只要「看着、等着」就能拿到奖励</b> " + en("You get reward by just “watching and waiting”", 14), "font-size:20px")
     + cap(50, 460, 570, "右图：<b>推理以检索</b>（「收到合作者对论文的评审意见……」）→ 从记忆里取回「喜欢用 Slack 协作」「在 WanDB 上盯论文实验」「在合作者之间分派工作」；"
           "<b>推理以预测</b>（「根据过去的模式，用户会给合著者发消息分工，并检查哪些消融已经跑过……」）→ 预测：浏览 Weights and Biases 看板 → 打开 Slack 进入 #research → "
           "给有未完成待办的合作者发消息（reward = 0.94）。", 14)
     + fig(36, (495, 6, 1280, 694), 660, 110, 580)
     + '<div class="abs" style="left:655px;top:412px;width:100px;height:190px;background:#fff"></div>')

page(37, "LongNAP 比基线高 39.4%", "LongNAP outperforms baselines by 39.4%",
     SUB("有些用户比别人<b>更好预测</b> " + en("Some users are more predictable than others", 16))
     + fig(37, (17, 252, 493, 586), 40, 190, 460)
     + fig(37, (539, 207, 1269, 600), 530, 170, 700)
     + cap(40, 560, 1180, "左：各方法的评委打分（Judge Score）——LongNAP 0.37；Qwen VL 的 SFT 0.21、few-shot 0.20、zero-shot 0.18；Gemini 的 few-shot 0.27、zero-shot 0.26。<br>"
           "右：每个用户 " + M("u<sub>i</sub>") + " 的评委打分随训练轮数（Epoch 0–10）的变化，蓝线是均值，阴影是 ±1 标准差。", 15))

page(38, "LongNAP 会检索很远的过去", "（原页无标题）",
     fig(38, (0, 33, 941, 335), 20, 120, 840)
     + cap(20, 395, 840, "每条线连接一个当前时刻（上）和它检索到的过去时刻（下），时间跨度为 3 月 30 日至 4 月 13 日。", 14)
     + at(890, 130, 350, "LongNAP 很可能会在过去上下文的<b>相当大一部分</b>上做检索，来预测用户下一步会做什么", "font-size:22px;line-height:1.5")
     + box(60, 440, 1150, "用户的操作显示出一种习惯性、可能有规律的行为：填问卷、整理 Yahoo 邮箱。这可能包括在问卷上点「Next」来「Continue」，可能表示完成了一组问卷题目……",
           "#dcf0d5", "font-size:18px;border-radius:20px")
     + box(60, 555, 1150, "用户在一张交互式地图上系统地浏览，在房源详情页查看房子的详细照片……", "#fff3c4", "font-size:18px;border-radius:20px"))

# ============================== 行动 ==============================
overview(39, 4)

QUAD = [("⏰", "时机", "Timing", "何时插话<br>何时保持安静"), ("🛡", "边界", "Boundaries", "什么不该建议<br>情境完整性"),
        ("💡", "相关性", "Relevance", "建议什么<br>是否切合情境"), ("🏆", "结果", "Outcome", "任务完成<br>用户偏好")]
page(40, "评估主动性", "Evaluating Proactivity",
     "".join(at(90 + (i % 2) * 580, 180 + (i // 2) * 210, 520,
                f"<span style='font-size:34px'>{ic}</span> <b style='font-size:30px'>{a}</b> " + en(b, 18) + f"<br><span style='margin-left:52px;display:inline-block'>{c}</span>",
                "font-size:24px;line-height:1.5")
             for i, (ic, a, b, c) in enumerate(QUAD)))

page(41, "给主动式智能体打分（Lu 等，2024）", "Scoring Proactive Agent (Lu et al., 2024)",
     at(60, 130, 560, M("P<sub>t</sub> = f<sub>θ</sub>(E<sub>t</sub>, A<sub>t</sub>)"), "font-size:32px")
     + box(60, 185, 540, M("P<sub>t</sub>") + " 是对 t 时刻可能任务的预测；如果不需要任务，可以为空", "#dbe9f6", "font-size:17px")
     + at(60, 290, 560, M("R<sub>t</sub> = g(P<sub>t</sub>, A<sub>t</sub>)"), "font-size:32px")
     + box(60, 345, 540, M("R<sub>t</sub>") + " 表示接受或拒绝，取决于用户是否需要帮助", "#dbe9f6", "font-size:17px")
     + at(60, 470, 560, "最大化期望接受率：&nbsp;&nbsp;" + M("max<sub>θ</sub> 𝔼[R<sub>t</sub>]"), "font-size:24px")
     + fig(41, (644, 164, 1277, 601), 640, 130, 600)
     + cap(640, 550, 600, "图中：环境 Gym 产生新事件；主动式智能体检测需求、预测任务、起草预测，并参考记忆（历史事件、历史对话）；用户智能体给出反馈；任务在环境内执行。", 14))

page(42, "用合成数据训练主动式智能体", "Synthetic Data to Train Proactive Agent",
     fig(42, (44, 118, 1024, 436), 40, 110, 820)
     + cap(885, 120, 360, "<b>环境 Gym</b>：由真实世界数据生成场景和工作；事件生成、环境状态、动作执行三部分相互支撑、更新。它向主动式智能体发送事件、接收动作。<br><br>"
           "主动式智能体把<b>预测的任务</b>交给用户智能体，用户智能体返回<b>接受的任务</b>。", 15)
     + fig(42, (93, 436, 560, 675), 40, 400, 420)
     + at(500, 400, 740, f"<b style='color:{RED}'>奖励模型：</b><br>• 由人类接受或拒绝预测出的任务<br>• 模型学会这种判断：F1 91.8%<br>• 然后就能自动给任何智能体打分", "font-size:22px;line-height:1.55")
     + cap(500, 565, 740, "左表：智能体模型数据 136 个场景、训练 / 测试 6,790 / 233 条（编程 46 个、2,275 条；写作 46 个、2,354 条；日常生活 44 个、2,161 条）；奖励模型 1,640 / 120 条。", 14))

page(43, "在构建的 ProactiveBench 上的表现", "Performance on the Constructed ProactiveBench",
     fig(43, (46, 140, 1234, 580), 115, 110, 1050)
     + cap(60, 510, 1160, "列：召回率 ↑、精确率 ↑、准确率 ↑、误报率 ↓、F1 ↑。<br>"
           "闭源模型：Claude-3-Sonnet、Claude-3.5-Sonnet、GPT-4o-mini、GPT-4o（F1 最高 64.60%）。<br>"
           "开源模型及其 Proactive 微调版：LLaMA-3.1-8B 的 F1 55.06% → 66.25%；Qwen2-7B 60.74% → 66.47%。", 16))

page(44, "时机和内容都要打分（Tang 等，2026）", "Scoring both Timing vs. Content (Tang et al., 2026)",
     at(60, 125, 1160, "<b>时机：何时协助</b> " + en("Timing: When to Assist", 18)
        + "<br>• 录屏记录用户活动，判断介入的最佳时刻<br><div style='text-align:center'>" + M("B<sub>t</sub> = f<sub>when</sub>(U, O<sub>1:t</sub>) ∈ {0, 1}")
        + "</div>• 评测：准确率、精确率、召回率", "font-size:24px;line-height:1.7")
     + at(60, 390, 1160, "<b>相关性：怎样协助</b> " + en("Relevance: How to Assist", 18)
          + "<br>• 生成切合情境的内容<br><div style='text-align:center'>" + M("C<sub>t</sub> = f<sub>how</sub>(U, O<sub>1:t</sub>) ∈ 𝒱")
          + "</div>• 评测：意图准确率、语义相似度", "font-size:24px;line-height:1.7"))

page(45, "「何时协助 / 怎样协助」的结果", "Results on When / How to Assist",
     fig(45, (44, 163, 1146, 636), 115, 110, 1050)
     + cap(60, 565, 1160, "左半「何时协助」：准确率、精确率、召回率、F1；右半「怎样协助」：意图准确率、语义相似度。四个闭源模型（GPT-4o-mini、Qwen3-Max、Deepseek-V3.2、Qwen3-VL-Plus）"
           "各试零样本、CoT、自洽性三种方法。时机 F1 最高 71.3%（GPT-4o-mini CoT、Deepseek-V3.2 CoT），意图准确率最高只有 38.2%（Qwen3-Max CoT）。", 15))

page(46, "案例：做一个主动式智能体 Coco", "Case Study: Build Proactive Agent Coco",
     fig(46, (87, 111, 1024, 655), 40, 110, 820)
     + cap(885, 120, 360, "三列对比 Coco、Google AI Overview、Microsoft Copilot：<br><br>"
           "<b>观察什么</b>：你的电脑使用上下文 / 你搜索词周围的网页 / 某个应用内部<br><br>"
           "<b>何时帮忙</b>：主动地、在恰当时刻 / 你搜索之后 / 你调用它时<br><br>"
           "<b>范围</b>：跨应用、跨任务、跨时间 / 单次查询 / 单个应用<br><br>"
           "一句话：Coco 看到你的完整上下文、主动介入；AI Overview 回答你的问题；Copilot 在应用内协助。", 16)
     + cite("https://github.com/collaborative-agents/coco"))

page(47, "主动式智能体的双智能体架构", "Dual-Agent Architecture for Proactive Agent",
     SUB("常驻的<b>观察者智能体</b>学习在恰当时机触发主动支持；<b>执行智能体</b>按需被触发")
     + fig(47, (88, 241, 1123, 644), 40, 175, 820)
     + cap(885, 180, 360, "<b>用户上下文</b>：跨应用、跨标签页、跨活动<br><br>"
           "<b>端侧观察者智能体</b>输出 JSON：observation（如「记忆更新」）、user_intent（当前目标）、rationale（为什么现在帮）、need_support（是 / 否）<br><br>"
           "需要时<b>触发</b>执行智能体，并检索上下文<br><br>"
           "<b>执行智能体</b>：如起草论文的第三条贡献要点<br><br>"
           "<b>用户交互反馈</b>：接受、忽略、修改，回流给观察者", 15)
     + cite(SHAO))

page(48, "观察者智能体的两种学习信号", "Two Learning Signals for Observer Agent",
     at(56, 130, 440, "<b>1：用户反应</b><br>• 点赞 / 点踩，采纳 / 忽略<br>• 用户在实际提示里做的修改<br>• 用户直接问 Coco", "font-size:24px;line-height:1.7")
     + cap(56, 360, 440, "右图四象限（纵轴：用户是否需要帮助 " + M("N<sub>t</sub>") + "；横轴：智能体是否给出提示 " + M("P<sub>t</sub>") + "）：<br>"
           "• 需要且提示了 = <b style='color:#2e7d32'>正确检测</b><br>• 不需要却提示了 = <b style='color:#c00000'>误报</b><br>"
           "• 需要却没提示 = <b style='color:#c00000'>漏掉需要</b><br>• 不需要也没提示 = 无响应<br><br>红色两格旁配了界面截图：「漏掉需要」旁是菜单里的 Open Chat（打开聊天），「误报」旁是点踩按钮。", 16)
     + fig(48, (570, 170, 1240, 700), 530, 120, 600))

page(49, "观察者智能体的两种学习信号", "Two Learning Signals for Observer Agent",
     at(56, 160, 430, "<b>2：分析工作流</b><br><br>根据启发式规则找出「需要帮助」的证据，比如反复做同一个操作、卡住等", "font-size:25px;line-height:1.55")
     + fig(49, (523, 162, 1235, 354), 520, 120, 710)
     + cap(520, 315, 710, "工作流时间线（wf_01、wf_02、wf_03）和支持窗口；颜色表示类别：执行、判断、学习与成长、注意力与优先级、动机与身心状态、无。", 13)
     + fig(49, (506, 377, 1083, 689), 520, 375, 450)
     + cap(990, 385, 250, "卡片「委派」：你一直在手动把 12 份供应商 PDF 里的合计抄进表格。Claude 可以把 12 份里的供应商、日期、合计提取到一张表里。"
           "这是重复性的提取——正是 AI 做得快的事。检查：抽查两行和对应的 PDF。按钮：告诉我怎么做。", 14))

page(50, "深度个性化让主动支持的时机更恰当", "Deep Personalization Improves Proactive Support Timing Appropriateness",
     fig(50, (25, 247, 832, 616), 40, 190, 760)
     + cap(40, 545, 760, "视频截图：「深度个性化流程」第 2 天，从「文档缺口（可见的 TODO）」到「提供帮助」。", 14)
     + at(860, 150, 360, "<b>1 周用户研究</b><br><span style='color:#666'>N = 10</span><br>宏平均 F1 代理指标", "font-size:22px;line-height:1.6;text-align:center")
     + '<div class="abs" style="left:900px;top:430px;width:90px;height:70px;background:#a9b4c2"></div>'
     + '<div class="abs" style="left:1060px;top:330px;width:90px;height:170px;background:#1b8aa0"></div>'
     + at(880, 395, 130, "<b>0.199</b>", "font-size:22px;text-align:center")
     + at(1040, 295, 130, "<b>0.515</b>", "font-size:22px;text-align:center")
     + at(960, 340, 120, "<b style='color:#1b8aa0'>2.59×</b> ↗", "font-size:22px")
     + at(880, 510, 130, "之前", "font-size:22px;text-align:center")
     + at(1040, 510, 130, "之后", "font-size:22px;text-align:center"))

# ============================== 隐私 ==============================
overview(51, 5)

page(52, "隐私 vs. 主动式智能体", "Privacy vs. Proactive Agent",
     SUB("「如果不是认识你、信任你，我绝不会装这东西。」")
     + fig(52, (88, 314, 554, 637), 60, 200, 420)
     + cap(60, 500, 420, "Helen Nissenbaum《Privacy as Contextual Integrity》（隐私即情境完整性）：用「信息流动是否符合它所在情境的规范」来判断是否侵犯隐私。", 14)
     + fig(52, (618, 270, 1264, 654), 540, 190, 600)
     + cap(540, 555, 690, "通用用户模型 GUM：观察（详细转写截图）→ <b>审计</b>（向 GUM 查询是否违反情境完整性，如银行账单、登录密码）→ 构建（根据观察提出新命题，如「用户工作时看冰淇淋食谱 .7」）。", 14))

ISSUES = [("情境隐私", "Contextual privacy", "信息流动要符合它所在的情境"),
          ("常驻观察", "Always-on observation", "屏幕、消息、日历、位置"),
          ("旁观者数据", "Bystander data", "别人的消息和邮件"),
          ("敏感推断", "Sensitive inference", "健康、财务等"),
          ("不请自来的披露", "Unprompted disclosure", "错误的行动、错误的受众 / 收件人"),
          ("提示注入", "Prompt injection", "")]
page(53, "隐私 vs. 主动式智能体：问题", "Privacy vs. Proactive Agent: Issues",
     "".join(at(56, 125 + i * 80, 560, f"<b>{a}</b> " + en(b, 15) + (f"<br>{c}" if c else ""), "font-size:22px;line-height:1.4")
             for i, (a, b, c) in enumerate(ISSUES))
     + fig(53, (640, 167, 1222, 634), 660, 120, 500)
     + cap(660, 525, 560, "截图（Muse，晚上 7:16）：「感恩节前夜。明天是你父亲不在后的第一个感恩节，我知道今天早上你在缅怀他。今晚一直想着你——有需要的话我在，其他事都不急。」", 14)
     + cite("https://x.com/LukeEure/status/2125793496699388180"))

MIT = ["情境完整性检查", "最小化 / 端侧 / 本地采集", "第三方信息脱敏", "敏感话题需用户主动开启", "分享前先确认", "隔离不可信内容"]
MIT_EN = ["Contextual integrity check", "Minimal/on-device/local capture", "Third-party redaction", "Opt-in sensitive topics", "Confirm before sharing", "Untrusted-content isolation"]
page(54, "隐私 vs. 主动式智能体：缓解措施", "Privacy vs. Proactive Agent: Mitigations",
     '<div class="abs" style="left:640px;top:120px;width:600px;height:510px;background:#a8c8ea;border-radius:40px"></div>'
     + '<div class="abs" style="left:620px;top:212px;width:640px;height:72px;background:#fbe3d6;border:3px solid #c00000;border-radius:14px"></div>'
     + "".join(at(56, 145 + i * 80, 500, f"<b>{a}</b> " + en(b, 14), "font-size:23px") for i, (a, b, c) in enumerate(ISSUES))
     + "".join(at(670, 140 + i * 80, 560, f"<b>{m}</b><br>" + en(e, 14), "font-size:23px;line-height:1.2") for i, (m, e) in enumerate(zip(MIT, MIT_EN)))
     + at(540, 330, 90, "➡", "font-size:56px;color:#999"))

page(55, "主动式智能体的端侧 / 本地计算", "On-device/Local Compute for Proactive Agent",
     SUB("<b>Qwen3.5-35B-A3B-FP8 跑在 DGX Spark 上：</b>首 token 时间（TTFT）2.8 秒，延迟 7.5 秒<br>满足 Coco 实时交互的要求 ✓")
     + fig(55, (93, 273, 588, 643), 40, 200, 470)
     + cap(40, 555, 470, "<b>端侧部署</b>：变化感知的帧选择（画面变化够大才取帧）；观察优先的调度（前台持续观察；后台在空闲时做修订和个性化，需要时被抢占；稳定前缀）。", 14)
     + fig(55, (588, 309, 887, 589), 550, 210, 320)
     + fig(55, (893, 304, 1203, 583), 900, 210, 320)
     + cap(550, 520, 680, "<b style='color:#5aa300'>绿 = Coco 部署</b>，<b style='color:#777'>灰 = 朴素部署</b>。<br>"
           "TTFT（秒，越低越好）：Qwen3.5-9B / RTX 5090 0.96 → 0.55；35B-A3B-FP8 / DGX Spark 1.75 → 0.94。<br>"
           "KV 缓存命中率（%，越高越好）：27.1 → 45.2；26.7 → 45.2。", 15)
     + cite(SHAO))

page(56, "深入智能体系统栈", "Deeper into the Agentic System Stack",
     fig(56, (72, 176, 1176, 545), 90, 120, 1100)
     + cap(60, 495, 1160, "执行管理器接收推理请求和训练请求，切换运行时的推理 / 训练模式；内存管理器在 GPU 显存里保留 / 释放模型权重、KV 缓存、训练状态，必要时把训练状态卸载到主机内存，再恢复回来。"
           "<b>统一训练与推理</b>：在两种模式之间快速切换；<b>精细的内存管理</b>：保住每种模式能支持的最大模型规模。", 15)
     + at(60, 575, 1160, "一块本地 GPU 既能运行观察者，又能用你的反馈不断训练它", "font-size:24px")
     + cite("https://nvlabs.github.io/deep-personalization/"))

SUM = [("为什么现在做主动式智能体", ""),
       ("感知：常驻循环", "事件、定时器和屏幕观察"),
       ("建模", "用户模型（GUM）把观察变成命题"),
       ("预测", "下一步动作可以学出来，习惯规律的用户更好预测"),
       ("行动：何时帮忙，怎样评判", "时机是难点"),
       ("隐私", "上下文越多，帮得越好，暴露也越多")]
page(57, "总结", "Summary",
     "".join(at(56, 130 + i * 78, 1170, f"<span style='color:#fff;background:{RED};padding:0 5px'>✓</span> <b>{a}</b>" + (f"：{b}" if b else ""), "font-size:26px")
             for i, (a, b) in enumerate(SUM)))

QS = ["什么时候主动打断才合适？", "怎么知道帮忙是有用的？", "智能体该记住什么、忘掉什么、永远不用什么？", "它怎样安全地行动？",
      "常驻智能体负担得起吗？对谁来说负担得起？", "这是谁的智能体？平台的智能体可能带着某些激励（如参与度、购买）",
      "旁观者效应：用户的聊天、日历和屏幕里的其他人也被观察了"]
page(58, "主动式智能体的开放问题", "Open Questions for Proactive Agent",
     at(56, 130, 780, "<br>".join("🤔 " + q for q in QS), "font-size:23px;line-height:1.95")
     + fig(58, (800, 254, 1269, 592), 870, 220, 360))

page(59, "", "",
     fig(59, (0, 0, 1280, 720), 0, 0, 1280)
     + at(0, 270, 1280, "恭喜你学完 CS329Z :)<br>" + en("Congrats on finishing CS329Z : )", 24),
          "font-size:56px;font-weight:800;text-align:center;background:#fff;padding:20px 0;line-height:1.4"))

d.run()
