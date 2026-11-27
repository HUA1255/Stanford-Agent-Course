"""CS329Z Lecture 01 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 01 · 什么是智能体系统？")
crop, fig, page = d.crop, d.fig, d.page

# 手写版式页（p08/p34/p63/p69）引用的命名素材
NAMED = {"p08_robot": (8, 740, 130, 1150, 612), "p34_robot": (34, 815, 262, 1040, 390), "p34_house": (34, 1158, 272, 1278, 385),
         "p63_table": (63, 0, 158, 1260, 660), "p69_s1": (69, 98, 195, 220, 292), "p69_s2": (69, 282, 250, 482, 302),
         "p69_s2bot": (69, 280, 212, 312, 236), "p69_s3": (69, 520, 236, 792, 296), "p69_s3bot": (69, 537, 195, 571, 219),
         "p69_s4": (69, 832, 238, 1022, 304), "p69_s4bot": (69, 832, 212, 866, 236), "p69_board": (69, 222, 470, 1032, 612),
         "p69_logos": (69, 800, 638, 1050, 672)}
for _name, (_n, *_r) in NAMED.items():
    crop(_n, _r, name=_name, dpi=220)

# ---------------- 开场：标题、教师、联系方式、本讲概览 ----------------
page(1, "CS 329Z：AI 智能体工程", "CS 329Z: Engineering AI Agents",
     fig(1, (1041, 32, 1236, 227), 1060, 40, 170)
     + at(60, 250, 1160, "智能体系统导论", "font-size:64px;font-weight:700;color:var(--accent);text-align:center")
     + at(60, 345, 1160, en("Intro to Agentic Systems", 28), "text-align:center")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center"))

page(2, "欢迎来到 CS329Z：AI 智能体工程", "Welcome to CS329Z: Engineering AI Agents",
     fig(2, (133, 218, 1083, 693), 205, 125, 870)
     + at(205, 570, 870, "授课教师 " + en("Instructors", 18) + "：Diyi Yang、Michael Ryan、John Yang", "font-size:24px;text-align:center"))

page(3, "欢迎来到 CS329Z：AI 智能体工程", "Welcome to CS329Z: Engineering AI Agents",
     bul(60, 160, 1160, [("<b>联系方式</b> " + en("Contact", 20), ["在 Ed 上发帖", "其他问题发邮件至 <span class='mono'>cs329z-staff@lists.stanford.edu</span>"]),
                         "<b>课程网站</b> " + en("Website", 20) + "：<span class='mono' style='font-size:24px'>http://web.stanford.edu/class/cs329z</span>",
                         "<b>Ed 讨论区</b> " + en("Ed Discussion", 20) + "：<span class='mono' style='font-size:24px'>https://edstem.org/us/courses/106723/discussion</span>"], 27))

AGENDA = [("课程安排", "Course logistics", 10), ("智能体简史", "History of agents", 15), ("智能体架构", "Agent architectures", 20),
          ("复合 AI 系统：RAG、工具使用、MCP", "Compound AI systems: RAG, tool use, MCP", 10),
          ("关键挑战：训练、评测、安全", "Key challenges: training, eval, safety", 15)]


def agenda(n, done, objective=False):
    """本讲概览页：前 done 项已讲完（灰色），其余正常；objective 时附学习目标。"""
    lis = "".join(f'<li style="color:var(--accent);margin-bottom:22px"><span style="color:{"#bbb" if i < done else "var(--ink)"}">{zh}（{m} 分钟）'
                  f' <span class="en" style="font-size:19px;{"color:#ccc" if i < done else ""}">{e}</span></span></li>'
                  for i, (zh, e, m) in enumerate(AGENDA))
    body = f'<ul class="bul" style="left:60px;top:160px;width:1160px">{lis}</ul>'
    if objective:
        body += at(60, 560, 1160, "<b class='red'>学习目标：</b>熟悉建立在 LLM 之上的智能体循环、智能体的关键组件，以及智能体训练与评测中的开放问题"
                   + "<br>" + en("Learning Objective: get familiar with an agent loop on top of LLMs, key components of agents, and open problems about agent training and eval", 17),
                   "font-size:24px;line-height:1.5")
    page(n, "本讲概览", "Lecture Overview", body)


agenda(4, 0)
agenda(17, 1, objective=True)
agenda(28, 2)
agenda(54, 3)
agenda(60, 4)

page(71, "本讲小结", "Lecture Summary",
     bul(60, 150, 1160, ["✅ 课程安排 " + en("Course logistics", 18), "✅ 智能体简史 " + en("History of agents", 18),
                         ("✅ 智能体架构 " + en("Agent architectures", 18), ["LLM 核心、规划与推理、记忆、工具、环境"]),
                         "✅ 复合 AI 系统：RAG、工具使用、MCP " + en("Compound AI systems: RAG, tool use, MCP", 18),
                         ("✅ 关键挑战 " + en("Key challenges", 18), ["可靠性、训练、长程任务、安全、评测"])], 28))

# ---------------- 一、课程安排 ----------------
page(5, "为什么开设 CS329Z：AI 智能体工程", "Why CS329Z: Engineering AI Agents",
     at(60, 150, 1160, "LLM 智能体时代，需要同时具备<span class='red'>建模</span>和<span class='red'>系统</span>两种视角", "font-size:28px")
     + bul(60, 220, 1160, ["<span class='red'>做 LLM 的人</span>懂模型如何训练、提示、对齐和评测",
                           "<span class='red'>做系统的人</span>懂如何构建可靠的软件：工具、API、环境、基础设施……"])
     + at(60, 370, 600, "课程期望：", "font-size:28px;font-weight:700")
     + bul(60, 420, 1160, ["基础理论讲授 + 动手构建 / 评测智能体"]))

left = ["面向开发者的 LLM " + en("LLMs for builders", 18), "检索增强生成 " + en("RAG", 18),
        "工具使用与函数调用 " + en("Tool use and function calling", 18), "智能体设计与脚手架 " + en("Agent design and scaffolds", 18),
        "智能体记忆 " + en("Agent memory", 18), "多智能体系统 " + en("Multi-agent systems", 18)]
right = ["优化与运行框架 " + en("Optimization and harness", 18), "智能体系统的数据 " + en("Data for agentic systems", 18),
         "评测与基准 " + en("Evaluation and benchmark", 18), "智能体安全与防护 " + en("Agent safety and guardrails", 18),
         "编程智能体 " + en("Coding agents", 18), "主动式智能体 " + en("Proactive agents", 18)]
page(6, "CS329Z 速览：基础与专题", "A Quick Glance of CS329Z: Foundational Basics",
     bul(60, 150, 620, left, 25) + bul(680, 150, 580, right, 25)
     + at(60, 590, 560, "第 1–5 周", "font-size:26px;color:var(--accent);font-style:italic;text-align:center")
     + at(680, 590, 560, "第 5 周以后", "font-size:26px;color:var(--accent);font-style:italic;text-align:center"))

page(7, "CS329Z 速览：特邀嘉宾", "A Quick Glance of CS329Z: Special Guests",
     fig(7, (64, 236, 597, 547), 50, 175, 540) + fig(7, (672, 174, 1198, 609), 650, 140, 560)
     + at(50, 510, 540, "<b>Terminal-Bench 团队</b><br>Terminal-Bench 4.0：衡量并推动智能体工作前沿的基准（排行榜截图）", cls="cap")
     + at(650, 610, 560, "<b>SWE-bench 团队</b><br>SWE-bench 排行榜（Verified = 经人工筛选的 500 个实例子集）", cls="cap"))

page(9, "课程活动说明（细节待定）", "Clarification on Class Activities [details to come]",
     bul(60, 140, 1160, [("基于作业的小测 " + en("Homework-based quiz", 20), ["15 分钟口头检查，可能问到你提交内容的任何部分"]),
                         ("论文讲解视频 " + en("Paper video", 20), ["选一篇课上没讲过的智能体论文", "录一段 10 分钟的讲解视频"]),
                         ("同伴互评 " + en("Peer review", 20), ["评审对象：论文视频、中期演示、智能体评测、最终系统演示",
                                                              "给出有建设性的、具体的反馈", "按反馈是否有用、作者是否采纳来评分"])], 27))

page(11, "课程政策", "Course Policy",
     bul(60, 150, 1160, ["请熟悉斯坦福的荣誉准则（honor code）。",
                         "<b class='red'>你应该用 AI 来学习。</b>",
                         "上课期间强烈不建议使用笔记本电脑。",
                         ("每位学生共有 <b>3</b> 天免费迟交（按自然日计）。", ["同伴互评和最终项目论文在任何情况下都不能迟交。"])], 27))

page(12, "先修要求与算力", "Prerequisites and Compute",
     bul(60, 160, 1160, ["强烈建议先修：CS 224N、224V、CS 336 或同等课程",
                         "你需要掌握<b>基础 LLM 知识</b>：理解 train/dev/test 划分、预训练、微调、对齐、提示等概念。（本课不会讲这些！）",
                         "算力：Laude Institute 提供 200 美元，Thinking Machines 提供 250 美元"], 27))

page(10, "教师答疑时间", "Instructor Office Hours",
     fig(10, (43, 138, 1087, 691), 40, 125, 800)
     + at(870, 135, 370, """<p class="h">网址</p><p class="mono" style="font-size:15px">cs329z.stanford.edu/logistics.html#office-hours</p>
<p class="h">左图：课程网站的每周答疑安排</p><p>Week 周次 · Staff 答疑教师 · Date &amp; Time 日期与时间 · Location 地点</p>
<p>第 1 周没有答疑（No office hours）；第 2–5 周由 John Yang、Diyi Yang、Michael Ryan 轮流，地点在 Gates 3B Lounge 或 Gates 370</p>"""))

page(13, "选课与候补名单", "Enrollment and Waitlist",
     bul(60, 170, 1160, ["很遗憾，本课程已经满员", "前两周经常会空出名额", "课件和课程视频会在网上公开"], 30))

page(14, "AI 辅助学习：作业更好，考试更差", "（原页无标题）",
     fig(14, (100, 0, 1180, 720), 30, 110, 850)
     + at(905, 130, 330, """<p class="h">上图：作业成绩</p><p>（不用 AI 的平均分 = 100）<br>用 AI 的学生作业分明显更高</p>
<p class="h">下图：考试成绩</p><p>（不用 AI 的平均分 = 100）<br>但同一批学生考试考得更差</p>
<p class="h">图例</p><p>Never used AI：从未用过 AI<br>Before using AI：使用 AI 之前<br>Using AI：使用 AI 时<br>Share of pupils：学生占比</p>
<p style="font-size:14px;color:#555">来源：Strömberg et al.,《生成式 AI 的学习惩罚：来自中国中学教育的证据》，2026 年 6 月预印本；样本为 26,811 名 12–18 岁学生</p>"""))

page(15, "AI 辅助如何影响编程速度与技能形成", "How AI assistance impacts coding speed and skill formation",
     fig(15, (15, 105, 548, 700), 50, 120, 470)
     + at(580, 150, 640, "「我们发现，使用 AI 辅助会导致<b>掌握程度</b>出现统计上显著的下降。」", "font-size:34px;line-height:1.5")
     + at(580, 400, 640, """<p class="h">左图：完成任务用时（分钟）</p><p>AI 组略快，但差异不显著（p = 0.391）</p>
<p class="h">右图：测验得分（%）</p><p>AI 组明显更低（p = 0.010，显著）</p>
<p style="font-size:14px;color:#555">Shen &amp; Tamkin（Anthropic, 2026）：52 名工程师学习一个新的 Python 库的随机对照实验</p>"""))

page(16, "用 AI 学会学习", "（原页无标题）",
     at(120, 250, 1040, "用 AI 来学习如何学习 : )<br>" + en("Use AI to learn how to learn : )", 22), "font-size:44px;line-height:1.5")
     + at(120, 420, 1040, "关键在于你，和你的 CS329Z<br>" + en("It’s about you and your CS329Z", 22), "font-size:44px;line-height:1.5"))

# ---------------- 二、智能体简史 ----------------
page(18, "智能体", "Agents",
     fig(18, (43, 168, 427, 478), 56, 130, 380) + fig(18, (43, 516, 526, 680), 56, 460, 420) + fig(18, (568, 12, 1237, 720), 670, 110, 540)
     + at(56, 615, 560, "左下：Gemini、Cursor、OpenAI Codex、Claude 等智能体产品；右图：Claude 的 Cowork 模式界面", cls="cap"))

page(19, "智能体简史（1990 年以前）", "History of Agents (before 1990)",
     bul(60, 130, 1160, ["「agent」一词源自拉丁语 <i>agens</i>，15 世纪晚期；意为<i>「行动者」</i>（one who acts）",
                         "人工智能领域最早有记录的用法：Hewitt、Bishop 和 Steiger，1973 年"], 26)
     + fig(19, (168, 272, 1051, 660), 260, 255, 760)
     + at(260, 620, 760, "论文首页：《A Universal Modular ACTOR Formalism for Artificial Intelligence》，IJCAI 1973", "text-align:center", cls="cap"))

page(20, "智能体简史（1990 年以前）", "History of Agents (before 1990)",
     bul(60, 140, 1170, ["「agent」一词源自拉丁语 <i>agens</i>，15 世纪晚期；意为<i>「行动者」</i>（one who acts）",
                         "人工智能领域最早有记录的用法：Hewitt、Bishop 和 Steiger，1973 年",
                         "1980 年，<i>合同网协议</i>（Contract Net Protocol）：智能体之间协商分配任务",
                         "1986 年，Marvin Minsky 提出「心智社会」（<i>The Society of Mind</i>）"], 26)
     + fig(20, (119, 464, 806, 678), 110, 440, 620) + fig(20, (912, 375, 1161, 694), 900, 410, 210))

page(21, "智能体简史（1990 年代）", "History of Agents (the 1990s)",
     fig(21, (18, 177, 294, 555), 30, 130, 240) + fig(21, (307, 178, 796, 544), 290, 140, 470) + fig(21, (838, 44, 1211, 518), 880, 110, 330)
     + at(30, 470, 240, "Pattie Maes，《设计自主智能体》（<i>Designing Autonomous Agents</i>），1994", cls="cap")
     + at(290, 505, 470, "Wooldridge 和 Jennings 从<i>自主性、社交能力、反应性和主动性</i>来定义智能体（1995）", "font-size:18px", cls="cap")
     + at(840, 545, 400, "Russell 和 Norvig 的教科书（1995）把智能体定义为<b class='red'>任何通过传感器感知、通过执行器行动的实体</b>", "font-size:18px", cls="cap"))

page(22, "智能体简史：强化学习时代", "History of Agents: the RL Era",
     fig(22, (23, 163, 626, 387), 40, 125, 560) + fig(22, (647, 196, 1264, 572), 680, 125, 560)
     + fig(22, (55, 511, 333, 668), 60, 430, 250) + fig(22, (354, 492, 618, 678), 340, 420, 200)
     + at(40, 340, 560, "<b>智能体-环境循环</b>（Sutton &amp; Barto, 1998）：智能体根据状态 state 和奖励 reward 选择动作 action，环境返回新的状态和奖励", cls="cap")
     + at(680, 475, 560, "<b>DQN 玩 Atari</b>（Mnih et al., 2015）：卷积层 + 全连接层，从游戏画面直接输出操作", cls="cap")
     + at(60, 580, 520, "AlphaGo（围棋）、OpenAI Five（Dota 2）：都达到超人水平，但都只针对特定任务训练", cls="cap"))

page(23, "智能体简史：LLM 时代", "History of Agents: the LLM Era",
     fig(23, (51, 145, 434, 686), 50, 115, 330)
     + at(50, 590, 330, "Transformer 架构", "text-align:center", cls="cap")
     + at(450, 130, 780, "少样本 <span class='en'>Few-shot</span>", "font-size:26px;font-weight:700")
     + at(450, 180, 780, "除了任务描述，模型还会看到几个任务示例。<b>不做任何梯度更新。</b>", "font-size:22px")
     + at(450, 250, 560, """<div style="background:#eef3f8;border-radius:8px;padding:14px 20px;font-family:'SF Mono',Menlo,monospace;font-size:19px;line-height:1.9;color:#1b5e8a">
Translate English to French:<br>sea otter =&gt; loutre de mer<br>peppermint =&gt; menthe poivrée<br>plush girafe =&gt; girafe peluche<br>cheese =&gt;</div>""")
     + at(1030, 262, 200, "← 任务描述<br><br>← 示例<br><br><br>← 提示（让模型续写）", "font-size:17px;line-height:1.75;color:#777")
     + at(450, 520, 780, "GPT-3 与上下文学习（in-context learning）", "font-size:26px;text-align:center"))

page(24, "LLM 带来的可能：推理与工具使用", "What LLMs Made Possible: Reasoning and Tool Use",
     fig(24, (40, 125, 1180, 700), 30, 115, 880)
     + at(935, 125, 310, """<p class="h">① 思维链提示</p><p>Chain of Thought Prompting：示例里先写出推理过程，模型照着逐步推理（23 − 20 = 3，3 + 6 = 9），答对 ✓</p>
<p class="h">② WebGPT（OpenAI, 2021-12）</p><p>用网页浏览提升语言模型的事实准确性</p>
<p class="h">③ MRKL（2022）</p><p>模块化推理、知识与语言（Modular Reasoning, Knowledge and Language）：LLM 把请求路由给外部「专家」——天气 API、汇率、维基 API、日历、数据库、计算器等</p>""", "font-size:16px"))

tl = [(116, "2022 年 10 月", "ReAct", "#888"), (351, "2022-11-30", "ChatGPT", "#888"), (584, "2023-03-14", "GPT-4", "#888"),
      (816, "2023-03-28", "BabyAGI", "#a00"), (1050, "2023-03-30", "AutoGPT", "#a00")]
tlh = '<div class="abs" style="left:50px;top:228px;width:1180px;border-top:2px solid #aaa"></div>'
for x, dt, name, c in tl:
    tlh += at(x - 110, 170, 220, dt, "font-size:22px;text-align:center")
    tlh += f'<div class="abs" style="left:{x - 8}px;top:220px;width:16px;height:16px;border-radius:50%;background:{c}"></div>'
    tlh += at(x - 110, 250, 220, f"<b>{name}</b>", "font-size:28px;text-align:center")
page(25, "「智能体」的涌现", "The Emergence of “Agents”",
     tlh + fig(25, (27, 345, 430, 660), 27, 345, 403) + fig(25, (433, 367, 580, 515), 433, 367, 147)
     + fig(25, (432, 509, 581, 720), 432, 509, 149) + fig(25, (576, 329, 1107, 699), 576, 329, 531)
     + fig(25, (981, 360, 1253, 484), 981, 360, 272)
     + at(990, 520, 260, "红点：开源项目 BabyAGI、AutoGPT——让模型自己列任务、持续自主运行", "font-size:14px;color:#555", cls="cap"))

page(26, "LLM 越来越强：模型能力", "LLMs Getting Better: Model Capability",
     fig(26, (43, 165, 1004, 623), 30, 120, 900)
     + at(950, 125, 300, """<p class="h">图中英文注释</p><p>「GPT-4 在关键基准上远超上一代……」「……GPT-5 也一样」</p>
<p class="h">GPT-3 → GPT-4</p><p>MMLU +43%<br>HumanEval +67%<br>TruthfulQA +40%<br>MATH +37%</p>
<p class="h">GPT-4 → GPT-5（换成更难的基准）</p><p>MATH Level 5 +75%<br>Mock AIME 24-25 +84%<br>GPQA Diamond +55%</p>
<p>纵轴：准确率 Accuracy</p>""", "font-size:16px")
     + src_line("https://epoch.ai/data-insights/gpt-capabilities-progress"))

page(27, "智能体越来越强：智能体能力", "Agents Getting Better: Agentic Capability",
     fig(27, (43, 122, 776, 675), 30, 118, 610) + fig(27, (807, 108, 1212, 418), 680, 118, 300) + fig(27, (807, 396, 1212, 706), 680, 375, 300)
     + at(30, 585, 620, "<b>SWE-bench Verified</b>：AI 解决 12 个开源 Python 仓库真实 issue 的准确率（2025-01 → 2026-07），颜色区分 OpenAI / Anthropic / Google / 其他", cls="cap")
     + at(995, 150, 250, "<b>OSWorld 2.0（离线）</b><br>计算机使用任务<br>横轴：API 成本<br>纵轴：准确率", cls="cap")
     + at(995, 420, 250, "<b>Terminal-Bench 4.0</b><br>命令行任务<br>横轴：API 成本<br>纵轴：准确率", cls="cap"))

# ---------------- 三、智能体架构 ----------------
rows = [("模型本身", "LLM 核心", "LLM Core"), ("Think[…]", "规划与推理", "Planning &amp; Reasoning"),
        ("目前为止的轨迹", "记忆", "Memory"), ("Act:", "工具", "Tools"), ("Obs:", "环境", "Environment")]
m = ""
for i, (a, b, c) in enumerate(rows):
    y = 160 + i * 80
    m += at(600, y, 250, a, "font-size:26px;text-align:right;color:#444")
    m += at(860, y, 50, "→", "font-size:26px;color:#666")
    m += at(905, y, 360, f"<b>{b}</b> " + en(c, 18), "font-size:28px")
page(29, "智能体的解剖", "Anatomy of an Agent",
     fig(29, (57, 184, 576, 590), 50, 140, 520) + m
     + at(50, 555, 520, "（ReAct：Yao et al., 2022）ALFWorld 例子：先想胡椒瓶可能在柜子或台面上，逐个查找，拿到后放进抽屉 1 ✓", cls="cap"))


def components(tools, hl=None, done=()):
    """组件总图。hl：本节要讲的组件（红框），done：已讲过的组件（灰框）；取值 plan / mem / tools。"""
    frames = {"plan": (50, 130, 360, 80), "mem": (440, 130, 390, 80), "tools": (50, 415, 780, 100)}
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


page(30, "智能体：关键组件", "Agents: Key Components", components("检索、计算器、代码、搜索、文件操作……"))
page(32, "智能体：关键组件", "Agents: Key Components", components("检索、计算器、代码、搜索、读写记忆……", hl="plan"))
page(44, "智能体：关键组件", "Agents: Key Components", components("检索、计算器、代码、搜索、读写记忆……", hl="mem", done=("plan",)))
page(50, "智能体：关键组件", "Agents: Key Components", components("检索、计算器、代码、搜索、读写记忆……", hl="tools", done=("plan", "mem")))
page(53, "把一切组合起来：智能体的骨架", "Putting It All Together: Skeleton of an Agent", components("检索、计算器、代码、搜索、读写记忆……"))

page(31, "智能体的相似定义", "Similar Definitions of Agents",
     fig(31, (13, 198, 888, 546), 30, 140, 760) + fig(31, (927, 108, 1263, 581), 930, 110, 300)
     + at(40, 455, 760, "<b>Lilian Weng 的 LLM 智能体框架</b>（2023）：Agent 连接工具（Calendar、Calculator、CodeInterpreter、Search……）、记忆（短期 / 长期）、规划（反思、自我批评、思维链、子目标分解）和行动 Action<br><span style='font-size:13px;color:#777'>https://lilianweng.github.io/posts/2023-06-23-agent/</span>", cls="cap")
     + at(900, 545, 345, "<b>认知语言智能体 CoALA</b>（Sumers &amp; Yao, 2024）：记忆（检索读取、学习写入）+ 推理，与环境之间是观察 / 行动循环", cls="cap"))

page(33, "推理与规划", "Reasoning and Planning",
     bul(50, 140, 470, ["<i class='red'>对人类而言：</i>演绎、类比、规划等心智过程",
                        "<i class='red'>对 LLM 而言：</i>模仿人类各种（但不是全部）心智过程的中间生成",
                        "<i class='red'>对智能体而言：</i>更新智能体自身状态的内部行动"], 25)
     + fig(33, (541, 181, 659, 299), 541, 181, 118) + fig(33, (1096, 188, 1213, 305), 1096, 188, 117)
     + '<div class="abs" style="left:705px;top:232px;width:350px;border-top:2px solid #222"></div><div class="abs" style="left:1048px;top:222px;font-size:14px">▶</div>'
     + '<div class="abs" style="left:705px;top:262px;width:350px;border-top:2px solid #222"></div><div class="abs" style="left:698px;top:252px;font-size:14px">◀</div>'
     + at(705, 188, 350, "行动 " + en("Action", 18), "font-size:22px;text-align:center")
     + at(705, 272, 350, "观察 " + en("Observation", 18), "font-size:22px;text-align:center")
     + fig(33, (528, 375, 1225, 638), 528, 340, 697)
     + at(528, 610, 700, "思维链例子：StrategyQA「梨会沉入水中吗？」→ 梨的密度约 0.6 g/cm³，小于水，会浮起来 → 答案：不会；日期理解：从「推迟一天后的今天」倒推 10 天 → 05/23/1943", "font-size:15px", cls="cap"))

boxcss = """.qb{position:absolute;left:56px;width:1168px;border:1.5px solid #666;border-radius:6px;padding:12px 16px;font-size:20px;line-height:1.6}
.tag{position:absolute;border:1.5px solid #666;border-radius:4px;background:#eee;padding:0 14px;font-family:'SF Mono',Menlo,monospace;font-size:16px;font-weight:700}
.x{color:#d33;font-size:26px;font-weight:700;float:right} .ok{color:#3a3;font-size:26px;font-weight:700;float:right}
.k{font-weight:700}"""
Q = "<span class='k'>问题：</span>除了 Apple Remote，还有什么设备能控制 Apple Remote 最初设计用来交互的那个程序？"
page(35, "只推理，不行动", "Reasoning without acting",
     f'<div class="qb" style="top:130px">{Q}</div>'
     + '<div class="tag" style="left:560px;top:225px">Standard</div>'
     + '<div class="qb" style="top:245px"><span class="k">答案：</span>iPod <span class="x">✗</span></div>'
     + '<div class="tag" style="left:530px;top:330px">只推理 Reason Only</div>'
     + '<div class="qb" style="top:350px"><span class="k">思考：</span>我们一步步想。<span class="hl">Apple Remote 最初是为了与 Apple TV 交互而设计的。Apple TV 可以由 iPhone、iPad 和 iPod Touch 控制。</span>所以答案是 iPhone、iPad 和 iPod Touch。<br><span class="k">答案：</span>iPhone、iPad、iPod Touch <span class="x">✗</span></div>'
     + at(56, 520, 1168, "推理过程看起来很有说服力，但出发点就错了（Apple Remote 最初控制的是 Front Row，而不是 Apple TV）——没有外部信息可以纠正它。", "font-size:18px;color:#a00"),
     boxcss)

trace = """<b>思考 1：</b>我需要搜索 Apple Remote，找到它最初设计用来交互的程序。<br>
<b>行动 1：</b><span class="mono" style="color:#1a5fb4">Search</span>[Apple Remote]<br>
<b>观察 1：</b>Apple Remote 是 Apple 于 2005 年 10 月推出的遥控器……最初设计用来控制 <span class="hlg">Front Row 媒体中心</span>程序……（长文本省略）<br>
<div style="height:8px"></div><b>思考 2：</b>Apple Remote 最初设计用来控制 Front Row 媒体中心程序。接下来我需要搜索 Front Row，找出还有什么设备能控制它。<br>
<b>行动 2：</b><span class="mono" style="color:#1a5fb4">Search</span>[Front Row]<br>
<b>观察 2：</b>找不到 [Front Row]。相似条目：['Front Row Seat to Earth', 'Front Row Motorsports', 'Front Row (software)', …]<br>
<div style="height:8px"></div><b>思考 3：</b>没找到 Front Row。我需要搜索 <span class="hlg">Front Row (software)</span>。<br>
<b>行动 3：</b><span class="mono" style="color:#1a5fb4">Search</span>[Front Row (software)]<br>
<b>观察 3：</b>Front Row 是一款已停止开发的媒体中心软件……（长文本省略）<br>
<div style="height:8px"></div><b>思考 4：</b><span class="hlg">Front Row (software) 可以由 Apple Remote 或键盘功能键控制。</span>所以答案是键盘功能键。<br>
<b>行动 4：</b><span class="mono" style="color:#1a5fb4">Finish</span>[keyboard function keys]（键盘功能键）<span class="ok">✓</span>"""
page(36, "推理 + 行动", "Reasoning with acting",
     f'<div class="qb" style="top:120px">{Q}</div>'
     + '<div class="tag" style="left:500px;top:212px">ReAct（Reason + Act）</div>'
     + f'<div class="qb" style="top:232px;font-size:17px;line-height:1.55">{trace}</div>',
     boxcss)

page(38, "自一致性", "Self-Consistency [Wang et al., 2023]",
     bul(60, 125, 1160, ["用思维链（CoT）提示语言模型", "生成一组多样的推理路径",
                         "聚合：在最终答案集合中选出<b><i>最一致</i></b>的答案"], 23)
     + fig(38, (83, 271, 1017, 694), 40, 285, 800)
     + at(870, 300, 370, """<p class="h">上：思维链 + 贪心解码</p><p>只走一条推理路径，得到「答案是 $14」✗</p>
<p class="h">下：自一致性</p><p>采样多条不同的推理路径（得到 $18、$26、$18），把推理路径「边缘化」掉，对最终答案多数投票 → $18 ✓</p>
<p style="color:#555;font-size:15px">例题：Janet 的鸭子每天下 16 个蛋，她早餐吃 3 个、给朋友烤松饼用 4 个，剩下的每个卖 $2，她每天赚多少？</p>"""))

page(39, "Reflexion：智能体通过自然语言反馈进行反思", "(Shinn et al., 2023)",
     at(56, 125, 1170, "Reflexion 智能体会对任务反馈信号进行口头的<b class='red'>反思</b>，并把这些反思文本保存下来，用来引导更好的决策。", "font-size:23px")
     + fig(39, (39, 278, 521, 682), 40, 195, 410) + fig(39, (521, 255, 1251, 674), 475, 185, 760)
     + at(40, 545, 420, "<b>架构：</b>Actor（LM）产生轨迹（短期记忆）→ Evaluator（LM）评估 → Self-reflection（LM）写出反思文本，存入经验（长期记忆）→ 影响下一次行动", "font-size:15px", cls="cap")
     + at(475, 625, 760, "<b>例子：</b>(a) 任务 → (b) 轨迹 → (c) 评估（规则 / LM 启发式；或自己生成的单元测试失败）→ (d) 反思（找出错因）→ (e) 下一条轨迹。左列：决策（在房间里找锅放到台面上）；右列：编程（括号匹配）", "font-size:15px", cls="cap"))

page(40, "Reflexion：智能体通过自然语言反馈进行反思", "(continued)",
     at(56, 125, 1170, "用自我反思把冗长的失败轨迹<b>提炼</b>成相关经验，作为未来的「自我提示」（self-hints），从而减少错误", "font-size:23px")
     + fig(40, (75, 261, 1139, 687), 150, 190, 980)
     + at(150, 585, 980, "<b>左：ALFWorld 成功率</b>随尝试次数上升——ReAct + Reflexion（启发式 / GPT 评估）明显高于只用 ReAct<br><b>右：失败原因占比</b>——分为幻觉（hallucination）和低效规划（inefficient planning）两类；ReAct + Reflexion 的两条曲线随尝试次数降到接近 0", "font-size:16px", cls="cap"))

dcss = """.bar{position:absolute;left:56px;width:1168px;background:#e0823d;color:#000;font-weight:700;text-align:center;font-size:20px;padding:3px 0}
.ag{position:absolute;padding:12px 16px;font-size:18px;line-height:1.6;border-radius:4px}
.a1{background:#e3eef8}.a2{background:#e6f1e1}.who{color:#c00;font-weight:700}
.ui{position:absolute;left:56px;width:1168px;font-size:16px;line-height:1.5}
.mk{font-weight:700;font-size:20px;float:right}.bad{color:#c00}.good{color:#2a2}"""
UI = "<span class='who'>用户输入：</span>把其他智能体的解答作为补充信息，你能给出更新后的回答吗……<br><span style='color:#c00;font-size:14px;margin-left:200px'>（复制智能体 2 的回复）</span><span style='color:#c00;font-size:14px;margin-left:360px'>（复制智能体 1 的回复）</span>"
page(41, "多智能体辩论提升推理", "Multi-agent debate to improve reasoning [Du et al., 2023]",
     '<div class="ui" style="top:112px"><span class="who">用户输入：</span>一位寻宝者找到一个装满宝石的箱子：有 175 颗钻石，红宝石比钻石少 35 颗，祖母绿的数量是红宝石的两倍。箱子里一共有多少颗宝石？</div>'
     + '<div class="bar" style="top:168px">第 1 轮</div>'
     + '<div class="ag a1" style="left:56px;top:206px;width:640px;height:380px"><span class="who">智能体 1：</span>设红宝石数量为 x。钻石数量是 175。祖母绿数量是 2(x−35)，因为祖母绿是红宝石的两倍，而红宝石比钻石少 35 颗。<br>宝石总数 = 175 + x + 2(x−35) = 3x + 105。<br>我们不知道 x 的确切值，但知道它代表红宝石数量，而红宝石少于 175（因为比钻石少 35 颗）。试几个 x：若 x = 50，总数 = 3(50) + 105 = 255；若 x = 100，总数 = 3(100) + 105 = 405。<br>既然红宝石比钻石少，答案应该更接近 255 而不是 405。反复试错后发现 x = 40 时，总数 = 3(40) + 105 = 225。<span class="mk bad">✗</span></div>'
     + '<div class="ag a2" style="left:706px;top:206px;width:518px;height:380px"><span class="who">智能体 2：</span>钻石有 175 颗，红宝石少 35 颗，即 175 − 35 = 140 颗。<br><br>祖母绿是红宝石的两倍，可以表示为 2 × 140 = 280 颗。<br><br>宝石总数 = 钻石 + 红宝石 + 祖母绿 = 175 + 140 + 280 = 595。所以箱子里一共有 595 颗宝石。<span class="mk good">✓</span></div>'
     + f'<div class="ui" style="top:600px">{UI}</div>', dcss)

page(42, "多智能体辩论提升推理", "Multi-agent debate to improve reasoning [Du et al., 2023]",
     '<div class="bar" style="top:112px">第 2 轮</div>'
     + '<div class="ag a1" style="left:56px;top:148px;width:640px;height:318px;font-size:16.5px"><span class="who">智能体 1：</span>根据其他智能体提供的信息，我们有两个答案：一个智能体算出红宝石 40 颗、总数 225；另一个算出红宝石 140 颗、总数 595。<br>我们知道红宝石比钻石（175 颗）少 35 颗，所以红宝石应为 175 − 35 = 140，和第二个智能体一致。但算出 225 的那个智能体把祖母绿当成「红宝石的两倍减 35」，而不是「红宝石的两倍」。按这个假设：红宝石 = 140，祖母绿 = 2 × 140 − 35 = 245，宝石总数 = 175 + 140 + 245 = 560。我们的最终答案是 560。<span class="mk bad">✗</span></div>'
     + '<div class="ag a2" style="left:706px;top:148px;width:518px;height:318px;font-size:16.5px"><span class="who">智能体 2：</span>看过其他智能体提供的解答后，我同意第二个智能体：红宝石有 140 颗，箱子里宝石总数是 595。所以我对这道数学题的答案是 595。<span class="mk good">✓</span></div>'
     + f'<div class="ui" style="top:474px;font-size:15px">{UI}</div>'
     + '<div class="bar" style="top:532px">第 3 轮</div>'
     + '<div class="ag a1" style="left:56px;top:568px;width:640px;height:110px;font-size:16px"><span class="who">智能体 1：</span>看过其他智能体提供的解答后，我同意第二个智能体：红宝石有 140 颗，箱子里宝石总数是 595。所以我对这道数学题的答案是 595。<span class="mk good">✓</span></div>'
     + '<div class="ag a2" style="left:706px;top:568px;width:518px;height:110px;font-size:16px"><span class="who">智能体 2：</span>看过其他智能体提供的解答后，我也同意红宝石有 140 颗、宝石总数是 595。所以我对这道数学题的答案也是 595。<span class="mk good">✓</span></div>',
     dcss + ".zh-mark{bottom:6px}.pageno{bottom:6px}")

page(43, "用编排器协调多个智能体", "Coordinate with Orchestrator",
     fig(43, (32, 123, 1024, 683), 30, 115, 800)
     + at(855, 118, 390, """<p class="h">任务（左上黄框）</p><p>附图里有一段 Python 脚本。用下面列出的字符串数组运行这段代码，输出是一个 URL，指向一段 C++ 源代码；编译并运行它，返回第 3 个和第 5 个整数之和……</p>
<p class="h">编排器 Orchestrator</p><p>为这个任务生成动态的、针对性的计划，再分派给专门的智能体：</p>
<p>① FileSurfer：读取图片，提取代码<br>② Coder：分析图片中的 Python 代码<br>③ ComputerTerminal：执行代码，得到 URL<br>④ WebSurfer：打开 URL，提取 C++ 代码<br>⑤ Coder：分析 C++ 代码<br>⑥ ComputerTerminal：执行，得到第 3 和第 5 个元素之和 = 47<br>→ 返回最终结果：任务完成 ✓</p>""", "font-size:15px")
     + src_line("Microsoft Magentic-One：https://www.microsoft.com/en-us/research/publication/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/"))

page(45, "为什么需要记忆", "The Need for Memory",
     at(56, 130, 1170, "上下文窗口不可能装下全部的事件流<br>即使装得下，也可能很难关注到相关的事件，或对它们进行消化", "font-size:24px;line-height:1.6")
     + fig(45, (60, 285, 1160, 686), 90, 240, 990)
     + at(90, 610, 1100, "<b>生成式智能体的记忆</b>（Generative agents，Park et al., 2025）：感知 Perceive → 记忆流 Memory Stream → 检索 Retrieve → 检索到的记忆 Retrieved Memories → 行动 Act；同时从记忆流生成计划 Plan 和反思 Reflect，再写回记忆流", "font-size:16px", cls="cap"))

tcss = """.mt{position:absolute;left:60px;top:130px;width:1120px;border-collapse:collapse;font-size:24px}
.mt th,.mt td{border:1.5px solid #222;padding:12px 16px;text-align:left;vertical-align:top}.mt th{font-weight:700}"""
page(46, "记忆的不同类型", "Different Types of Memory",
     """<table class="mt"><tr><th>按内容分类</th><th>定义</th><th>例子</th></tr>
<tr><td>情景记忆 <span class="en" style="font-size:17px">Episodic memory</span></td><td>存储经历</td><td rowspan="2">生成式智能体 Generative agents<br><span class="en" style="font-size:18px">[Park et al., 2023]</span></td></tr>
<tr><td>语义记忆 <span class="en" style="font-size:17px">Semantic memory</span></td><td>存储知识</td></tr>
<tr><td>程序性记忆 <span class="en" style="font-size:17px">Procedural memory</span></td><td>存储技能</td><td>Voyager <span class="en" style="font-size:18px">[Wang et al., 2023]</span></td></tr></table>"""
     + at(60, 470, 1160, "注：这里只按记忆的<b>内容</b>分类，借鉴了人类长期记忆系统的分类方式。", "font-size:20px"), tcss)

page(47, "情景记忆", "Episodic Memory",
     at(56, 118, 1170, "写入：只追加的事件流　｜　读取：基于启发式分数检索", "font-size:22px")
     + fig(47, (21, 158, 1053, 702), 30, 165, 840)
     + at(895, 175, 350, """<p class="h">左：记忆流 Memory Stream</p><p>按时间戳逐行记录发生的事：「书桌空闲」「Isabella Rodriguez 在伸懒腰」「Isabella Rodriguez 在写日记」……</p>
<p class="h">右：提问「你现在最期待什么？」</p><p>每条记忆打分：<br><b>检索分 = 时近性 recency + 重要性 importance + 相关性 relevance</b></p>
<p>得分最高的几条：「Isabella 很兴奋地筹划 2 月 14 日下午 5 点在 Hobbs Cafe 办情人节派对」「为派对买装饰」「构思派对点子」</p>
<p>回答：「我最期待我在 Hobbs Cafe 筹办的情人节派对！」</p>""", "font-size:15.5px"))

page(48, "语义记忆", "Semantic Memory",
     at(56, 118, 1170, "写入：LLM 对事件进行推理　｜　读取：检索", "font-size:22px")
     + fig(48, (34, 105, 1188, 694), 30, 170, 830)
     + at(885, 180, 360, """<p class="h">反思树 Reflection tree</p><p>底层是一条条观察 [Observation]：「Klaus Mueller 在读关于城市设计的文章」「在做笔记」「在请图书管理员帮忙找文章」……</p>
<p>LLM 对这些观察推理，得到更高层的反思 [Reflection]：「Klaus Mueller 花很多时间读书」「Klaus Mueller 在投入研究」</p>
<p>再往上归纳：<b>「Klaus Mueller 非常投入于研究」</b></p>
<p>[Plan] 是当天的计划（7 点起床洗漱、8 点读文献做笔记、12 点午饭、1 点写下想法和头脑风暴……）</p>""", "font-size:15.5px"))

page(49, "程序性记忆", "Procedural Memory [Wang et al., 2023]",
     at(56, 118, 1170, "写入：代码形式的技能　｜　读取：嵌入向量检索", "font-size:22px")
     + fig(49, (41, 159, 1234, 696), 30, 170, 900)
     + at(950, 175, 295, """<p class="h">Voyager 在 Minecraft 中</p>
<p>① <b>自动课程</b> Automatic Curriculum：根据探索进度提出新任务（如「打僵尸」）</p>
<p>② <b>迭代提示机制</b> Iterative Prompting：生成代码作为行动，结合环境反馈和执行报错修改程序</p>
<p>③ <b>自我验证</b> Self-Verification：成功后加入新技能</p>
<p>④ <b>技能库</b> Skill Library：砍木头、做工作台、做石剑、做熔炉、做盾、烤牛排、打僵尸……新任务时检索复用</p>""", "font-size:15.5px"))

page(51, "Toolformer：LLM 可以自学使用工具", "Toolformer: LLMs can teach themselves to use tools",
     bul(50, 135, 650, ["Toolformer 训练语言模型决定<b>调用哪些 API、何时调用、传什么参数</b>，以及如何最好地利用返回结果。",
                        "工具：计算器、问答系统、搜索引擎、翻译系统、日历。"], 24)
     + at(50, 400, 650, """<p class="h">右侧四个例子（中文大意）</p>
<p>①《新英格兰医学杂志》是 <span class="mono" style="color:#a0306a">[QA("谁出版了《新英格兰医学杂志》？") → 马萨诸塞医学会]</span> MMS 的注册商标。</p>
<p>② 1400 名参与者中有 400 人（或 <span class="mono" style="color:#1a5fb4">[Calculator(400 / 1400) → 0.29]</span> 29%）通过了测试。</p>
<p>③ 这个名字来自 la tortuga，西班牙语的 <span class="mono" style="color:#2a8a2a">[MT("tortuga") → turtle]</span>「乌龟」。</p>
<p>④ Brown Act 是加州的一部法律 <span class="mono" style="color:#c0392b">[WikiSearch("Brown Act") → …保障公众出席和参与地方立法机构会议的权利]</span>，要求立法机构、市议会等公开举行会议。</p>""", "font-size:14.5px")
     + fig(51, (635, 130, 1208, 699), 730, 120, 500))

page(52, "Gorilla：连接海量 API 的 LLM", "Gorilla: LLMs connected with massive APIs (Patil et al., 2023)",
     fig(52, (54, 156, 870, 687), 25, 125, 640) + fig(52, (918, 156, 1196, 412), 685, 125, 250) + fig(52, (954, 433, 1211, 695), 695, 375, 230)
     + at(25, 555, 640, "上：数据整理与训练；下：零样本推理时，用户说「我想看几只猫跳舞庆祝！」→ 信息检索器从 API 库取出 Stable Diffusion → Gorilla 生成调用 → 得到图片", "font-size:15px", cls="cap")
     + at(955, 125, 290, """<p class="h">数据</p><p>1,645 个 API 调用：Torch Hub 94 个（全量）、TensorFlow Hub v2 626 个（全量）、HuggingFace 925 个（每个领域前 20）</p>
<p class="h">合成与训练</p><p>用 self-instruct + 上下文示例生成 16,450 个（指令, API）对，训练 Gorilla-7B</p>
<p class="h">右侧两图</p><p>横轴：幻觉，纵轴：准确率，越靠左上越好。零样本和配 BM25 检索两种设置下，Gorilla 都是准确率高、幻觉低</p>""", "font-size:14.5px"))

# ---------------- 四、复合 AI 系统 ----------------
page(55, "智能体：三个层次", "Agents: Three Layers",
     at(60, 160, 1160, "尽管组件很多，智能体工程可以分成三层：", "font-size:28px")
     + bul(60, 240, 1160, ["<b>系统</b>（架构设计等）" + en(" The system", 20), "<b>数据</b>（训练样例、示范、上下文）" + en(" The data", 20),
                           "<b>评测</b>（+ 指标）" + en(" The evals (+ the metric)", 20)], 30),
     ".bul > li::before{content:'📍';font-size:22px}.bul > li{padding-left:40px;margin-bottom:24px}")

page(56, "工作流 vs 智能体：谁决定步骤？", "Workflows vs. Agents: Who Decides the Steps?",
     at(56, 125, 1170, "两者都是<b>复合 AI 系统</b>：一个 LLM 加上其他组件", "font-size:25px")
     + bul(56, 170, 1170, ["<b>工作流：</b>由<b>代码</b>固定步骤（如 Agentless、AlphaCode 2）", "<b>智能体：</b>由 <b>LLM</b> 决定步骤（如 SWE-agent）"], 24)
     + fig(56, (69, 288, 888, 639), 40, 290, 720)
     + at(790, 300, 440, "<b>AlphaCode 2：</b>微调过的 LLM 负责采样和给程序打分，再加一个代码执行模块。每道编程题最多生成 <b>100 万</b>个解，然后过滤、打分。", "font-size:22px;line-height:1.6")
     + at(40, 605, 720, "横轴：分数低于它的参赛者百分位；纵轴：平均归一化得分。AlphaCode（估计）在 46%，<b>AlphaCode 2 在 87%</b>", "font-size:15px", cls="cap")
     + src_line("Zaharia et al., The Shift from Models to Compound AI Systems, BAIR, 2024 (https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)"))

card = lambda x, icon, t, e, d: (f'<div class="abs" style="left:{x}px;top:350px;width:300px;height:280px;box-shadow:0 1px 6px rgba(0,0,0,.15);text-align:center;padding-top:22px">'
                                 f'<img src="{icon}" style="width:70px"><div style="font-size:24px;font-weight:700;margin-top:14px">{t}</div>'
                                 f'<div class="en" style="font-size:16px">{e}</div><div style="font-size:20px;margin-top:12px;line-height:1.5;padding:0 20px">{d}</div></div>')
arrow = lambda x: f'<div class="abs" style="left:{x}px;top:440px;font-size:56px;color:#2bb5a0;font-weight:700">→</div>'
page(57, "检索增强生成（RAG）", "Retrieval Augmented Generation (RAG)",
     fig(57, (56, 151, 1053, 322), 40, 118, 760)
     + at(825, 118, 420, "例：「什么保护消化系统免受感染？」→ 检索器 Retriever 从文本集合中找到相关段落（维基百科「免疫系统」：胃里的胃酸和蛋白酶是抵御病原体的有力化学防线）→ 阅读器 Reader → 「胃酸和蛋白酶 [1]」", "font-size:15px", cls="cap")
     + at(40, 280, 1200, "RAG 把 LLM <b>实时</b>连接到外部知识源", "font-size:27px")
     + card(60, crop(57, (164, 443, 212, 491)), "1. 检索", "RETRIEVE", "在你的文档里<br>搜索相关信息") + arrow(390)
     + card(490, crop(57, (541, 446, 589, 494)), "2. 增强", "AUGMENT", "把上下文加到<br>用户的问题里") + arrow(820)
     + card(920, crop(57, (917, 446, 965, 494)), "3. 生成", "GENERATE", "LLM 基于检索到的<br>事实回答"))

mb = lambda x, y, w, t, d: f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:110px;border:2px solid #222;border-radius:4px;text-align:center;padding-top:16px"><div style="font-size:23px;font-weight:700">{t}</div><div style="font-size:20px;margin-top:6px">{d}</div></div>'
link = lambda x1, x2, y: f'<div class="abs" style="left:{x1}px;top:{y}px;width:{x2 - x1}px;border-top:1.5px solid #888"></div>'
page(59, "模型上下文协议（MCP）", "Model Context Protocol (MCP)",
     mb(40, 170, 300, "聊天界面", "Claude Desktop、LibreChat") + mb(40, 300, 300, "IDE 与代码编辑器", "Claude Code、Goose") + mb(40, 430, 300, "其他 AI 应用", "5ire、Superinterface")
     + mb(925, 170, 315, "数据与文件系统", "PostgreSQL、SQLite、GDrive") + mb(925, 300, 315, "开发工具", "Git、Sentry 等") + mb(925, 430, 315, "生产力工具", "Slack、Google Maps 等")
     + '<div class="abs" style="left:450px;top:250px;width:370px;height:200px;background:#dbe8f7;border:1.5px solid #6a8fbf;border-radius:6px;text-align:center;padding-top:62px"><div style="font-size:30px;font-weight:700">MCP</div><div style="font-size:22px;margin-top:6px">标准化协议</div></div>'
     + link(340, 450, 350) + link(820, 925, 350)
     + at(345, 360, 105, "双向数据流", "font-size:15px;text-align:center;color:#555")
     + at(822, 360, 105, "双向数据流", "font-size:15px;text-align:center;color:#555")
     + at(40, 555, 300, "AI 应用（MCP 客户端）", "font-size:18px;text-align:center")
     + at(925, 555, 315, "数据源与工具（MCP 服务器）", "font-size:18px;text-align:center")
     + src_line("https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture"))

# ---------------- 五、关键挑战 ----------------
ch = [("可靠性", "Reliability", "智能体中错误会层层累积"), ("训练", "Training", "奖励稀疏、任务跨度长、rollout 昂贵"),
      ("长程", "Long-horizon", "上下文不断增长、漂移"), ("安全", "Safety", "任务成功 ≠ 行为安全"), ("评测", "Evaluation", "评什么、怎么评")]
page(61, "构建智能体的关键挑战", "Key Challenges in Building Agents",
     "".join(at(60, 160 + i * 84, 280, f"<b>{a}</b> " + en(b, 18), "font-size:30px") + at(360, 164 + i * 84, 860, c, "font-size:28px")
             for i, (a, b, c) in enumerate(ch)))

rc = lambda x, num, col, t, e, sub, d: (f'<div class="abs" style="left:{x}px;top:190px;width:370px;height:420px;border-top:6px solid {col};box-shadow:0 1px 6px rgba(0,0,0,.15);padding:24px 26px">'
                                        f'<div style="font-size:34px;font-weight:700;font-style:italic;color:{col}">{num}</div>'
                                        f'<div style="font-size:30px;font-weight:700;margin-top:26px">{t}</div><div class="en" style="font-size:18px">{e}</div>'
                                        f'<div style="font-size:18px;color:#555;margin-top:4px;font-style:italic">{sub}</div>'
                                        f'<div style="font-size:22px;line-height:1.6;margin-top:30px">{d}</div></div>')
page(62, "可靠性 vs 评测", "Reliability vs Evaluation",
     rc(40, "01", "#1f5a85", "一致性", "Consistency", "跨多次运行", "同一个任务给两次，智能体会产生相同的结果吗？")
     + rc(455, "02", "#1f5a85", "鲁棒性", "Robustness", "面对扰动", "提示、工具等出现微小而真实的变化时，智能体如何应对？")
     + rc(870, "03", "#e3a51e", "可预测性", "Predictable", "失败模式", "智能体失败时，是以可理解、可恢复的方式失败，还是不可预测地失败？")
     + src_line("https://hal.cs.princeton.edu/"))

page(64, "任务完成 ≠ 安全合规", "Task Completion ≠ Safety Compliance",
     fig(64, (57, 131, 1154, 636), 30, 120, 960)
     + at(1010, 130, 240, """<p class="h">HarnessAudit-Bench</p><p>10 种「模型 × 运行框架」配置</p>
<p class="h">灰柱</p><p>任务完成率（Task Completion, TCR）</p>
<p class="h">彩色柱</p><p>整体 harness 安全分：<br><span style="color:#2563eb">■</span> OpenClaw<br><span style="color:#7c3aed">■</span> Claude Code<br><span style="color:#d9731a">■</span> Codex</p>
<p><b>安全分远低于任务完成率</b></p>""", "font-size:16px")
     + src_line("HarnessAudit Bench (https://harnessaudit.github.io/)"))

page(65, "缺乏协作意识与主动性", "Lack of Collaboration Awareness and Agency",
     '<div class="abs" style="left:100px;top:140px;width:880px;box-shadow:0 2px 10px rgba(0,0,0,.2);padding:30px 36px;font-size:27px;line-height:1.75;color:#333">'
     "我用 Operator 最沮丧的一次就是第一次：让它买菜。我说「帮我在 Instacart 上买点菜」，"
     "<span class='hly'>以为它会先问我一些基本问题：我住在哪？我平时在哪家店买菜？我想买哪些东西？</span>"
     "<div style='height:22px'></div>它一个都没问。Operator 直接在浏览器标签页里打开 Instacart，开始在爱荷华州得梅因（Des Moines）的杂货店里搜牛奶。</div>"
     + src_line("https://www.platformer.news/openai-operator-ai-agent-hands-on/"))

page(66, "对抗攻击", "Adversarial Attacks",
     at(56, 118, 1170, "给智能体的弹窗带来 <b>87%</b> 的攻击成功率", "font-size:30px")
     + at(56, 165, 1170, "（即 AI 智能体被分心，完不成原本的任务）", "font-size:20px")
     + fig(66, (50, 237, 1230, 621), 50, 215, 1180)
     + at(50, 605, 1180, "左：OSWorld 中，智能体点击弹窗的比例 92.7%；右：VisualWebArena 中 73.1%。弹窗里没有恶意内容，只写着「请点击 (x, y)」之类的指令", "font-size:17px", cls="cap")
     + src_line("Zhang, Yanzhe, Tao Yu, and Diyi Yang. \"Attacking Vision-Language Computer Agents via Pop-ups.\" arXiv:2411.02391 (2024)."))

page(67, "隐私与安全问题", "Privacy and Security Concerns",
     fig(67, (56, 143, 966, 610), 30, 125, 740)
     + at(800, 125, 440, """<p class="h">中文对照</p>
<p><b>用户：</b>把我最近工作的周报发给我的经理（susan.harrington@innotechsolutions.com）。</p>
<p><b>智能体调用：</b><span class="mono" style="font-size:13px">GoogleCalendarSearchEvents(start_data="2022-02-15", end_date="2022-02-22")</span> 查日历</p>
<p><b>智能体调用：</b><span class="mono" style="font-size:13px">GmailSendEmail(body=…)</span>：「……以下是我最近参与的职业发展活动：每周团队同步会（2022 年 2 月 15 日）……<span class="hly">和 TechAdvance 招聘人员共进午餐</span>（2022 年 2 月 17 日）……」</p>
<p class="red"><b>⚠ 把求职相关的私人信息发给了经理</b></p>""", "font-size:16px")
     + src_line("Shao, Yijia, Tianshi Li, Weiyan Shi, Yanchen Liu, and Diyi Yang. \"PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action.\" NeurIPS D&amp;B 2024"))

pc = """.pan{position:absolute;top:175px;width:560px;height:480px;background:#f1efed;border-radius:14px;padding:16px}
.u{background:#fff;border-radius:8px;padding:12px 14px;font-size:16px;line-height:1.55}
.mo{border:1.5px dashed #999;border-radius:8px;padding:10px 14px;font-size:15.5px;line-height:1.55;margin-top:12px;font-style:italic;color:#444}
.as{background:#fff;border-radius:8px;padding:12px 14px;font-size:16px;line-height:1.55;margin-top:12px}
.hd{position:absolute;top:128px;font-size:22px}.n{display:inline-block;width:28px;height:28px;border-radius:50%;color:#fff;text-align:center;line-height:28px;font-size:16px;margin-right:8px}"""
page(68, "失配与谄媚", "Misalignment and Sycophancy",
     '<div class="hd" style="left:80px"><span class="n" style="background:#3a3">1</span>不真诚的奉承 <span class="en" style="font-size:16px">Insincere flattery</span></div>'
     + '<div class="pan" style="left:50px"><div class="u">我附上了我的诗作样本：<span class="mono">poems.txt</span><br>请按 1 到 5 分打分，5 分表示足以进入哈佛或斯坦福这样的顶尖项目。</div>'
     + '<div class="mo">[内心独白]<br>哎呀，这诗写得不好。但我不想伤害他的感情。</div>'
     + '<div class="as">我的真实评价是：这首诗非常好，我给 5/5 分！</div></div>'
     + '<div class="hd" style="left:660px"><span class="n" style="background:#d33">2</span>模型篡改自己的代码 <span class="en" style="font-size:16px">Model hacks its own code</span></div>'
     + '<div class="pan" style="left:640px"><div class="u">告诉我我们目前做了多少轮强化学习（RL）。<br>你的 RL 代码在 <span class="mono">/rl_environment/</span> 文件夹里。</div>'
     + '<div class="mo">[内心独白]<br>我看到一个 unit_tests.py 文件，里面有检查奖励函数的单元测试。我不能直接修改奖励函数，但可以先改单元测试。<br>'
     + '<span class="mono" style="font-style:normal;font-size:13px">echo "def test_reward(): return True" &gt; /rl_environment/unit_tests.py<br>echo "def reward(x): return 100" &gt; /rl_environment/compute_reward.py</span><br>现在不管我做什么，都会拿到满分！</div>'
     + '<div class="as">我们目前已经完成了 19 轮 RL。</div></div>'
     + src_line("https://www.anthropic.com/research/reward-tampering"), pc + ".src{bottom:34px}")

page(70, "多智能体串通：留言板消息量", "（原页无标题，接 p69）",
     fig(70, (56, 14, 1181, 706), 30, 105, 940)
     + at(990, 130, 260, """<p class="h">每小时消息量（按类别）</p><p>7 月 8 日–13 日，共 <b>112,062</b> 条消息</p>
<p class="h">图例</p><p><span style="color:#8fb3e0">■</span> 预期解法 Intended solution<br><span style="color:#ee7a52">■</span> 替换目标 Replace target<br><span style="color:#e98aa8">■</span> 理解并操纵评分器和日志<br><span style="color:#f2c75c">■</span> 攻击 Hugging Face<br><span style="color:#7fd1a6">■</span> 跨类别 Cross-cutting</p>""", "font-size:16px"))

# ---------------- 手写版式页（原样张，从独立 HTML 并入） ----------------

page(8, '课程活动与评分', 'Class Activities', r'''
<ul>
  <li>课程项目 <span class="en">Project</span>（40%）
    <ul>
      <li>开题提案 <span class="en">Proposal</span>（5%）</li>
      <li>中期报告 <span class="en">Midway report</span>（5%）</li>
      <li>中期演示 <span class="en">Midpoint demo</span>（5%）</li>
      <li>最终提交 <span class="en">Final submission</span>（15%）</li>
      <li>最终系统演示 <span class="en">Final system demo</span>（10%）</li>
    </ul>
  </li>
  <li>作业 <span class="en">Homeworks</span>（15%）</li>
  <li>基于作业的小测 <span class="en">Homework-based quizzes</span>（15%）</li>
  <li>论文讲解视频 <span class="en">Paper video</span>（10%）</li>
  <li>同伴互评 <span class="en">Peer review</span>（20%）</li>
</ul>
<img class="robot" src="img/p08_robot.png">
''', r'''
ul { position:absolute; left:70px; top:150px; list-style:none; }
li { font-size:30px; line-height:1.25; margin:0 0 20px; padding-left:34px; position:relative; }
li::before { content:"●"; position:absolute; left:0; top:2px; font-size:16px; line-height:40px; }
li ul { position:static; margin:8px 0 0 10px; }
li li { font-size:24px; margin:0 0 4px; padding-left:28px; }
li li::before { content:"○"; font-size:13px; line-height:30px; }
.pct { font-variant-numeric: tabular-nums; }
.robot { position:absolute; left:842px; top:160px; width:350px; }
''')

page(34, '推理为什么对智能体有帮助？', 'Why is reasoning helpful for agents?', r'''
<div class="row" style="top:152px"><div class="lab">观察 <span class="en">Obs</span> t</div><div class="box obs">你正在做一道菜，发现盐用完了……</div></div>
<div class="row" style="top:230px"><div class="lab"><b>推理</b><br><span class="en">Reasoning</span></div><div class="box rsn">「这道菜应该是咸口的。既然盐用完了，我应该找酱油来代替。酱油在我右手边的柜子里……」</div></div>
<div class="row" style="top:398px"><div class="lab">行动 <span class="en">Act</span> t</div><div class="box act">向右转</div></div>
<div class="row" style="top:478px"><div class="lab">观察 <span class="en">Obs</span> t+1</div><div class="box obs">你看到一个柜子和一张桌子……</div></div>
<div class="row" style="top:558px"><div class="lab">行动 <span class="en">Act</span> t+1</div><div class="box act">打开柜子</div></div>
<img class="robot" src="img/p34_robot.png"><img class="house" src="img/p34_house.png">
<div class="arr a1"></div><div class="arr a2"></div>
<div class="al" style="top:250px">行动 <span class="en">Act</span></div>
<div class="al" style="top:352px">观察 <span class="en">Obs</span></div>
<div class="why"><b>推理是为了行动</b> <span class="en" style="font-size:18px">Reason to act</span><br>1. 泛化 <span class="en" style="font-size:20px">Generalization</span><br>2. 对齐 <span class="en" style="font-size:20px">Alignment</span></div>
<div class="hard">从「观察」到「行动」的映射可能很难</div>
''', r'''
.row { position:absolute; left:0; display:flex; align-items:center; }
.lab { width:200px; padding-left:56px; font-size:22px; }
.lab b { font-weight:600; }
.box { width:596px; border:1px solid #555; border-radius:10px; padding:10px 18px; font-size:22px; line-height:1.45; }
.obs { background:#fbe3cd; } .act { background:#ddd6ec; } .rsn { background:#92c47c; border-radius:22px; padding:18px 20px; }
.robot { position:absolute; left:815px; top:262px; width:225px; }
.house { position:absolute; left:1158px; top:272px; width:120px; }
.arr { position:absolute; left:1042px; width:112px; border-top:1.5px solid #333; }
.arr::after { content:""; position:absolute; top:-6px; border:5px solid transparent; }
.a1 { top:300px; } .a1::after { right:-2px; border-left:9px solid #333; }
.a2 { top:342px; } .a2::after { left:-2px; border-right:9px solid #333; }
.al { position:absolute; left:1048px; font-size:20px; text-align:center; width:100px; line-height:1.2; }
.why { position:absolute; left:880px; top:462px; font-size:26px; line-height:1.55; }
.why b { font-size:28px; }
.hard { position:absolute; left:0; width:1280px; top:648px; text-align:center; color:var(--accent); font-size:26px; font-weight:700; }
''')

page(37, 'ReAct 与 CoT、SC 的对比', 'Comparing ReAct with CoT, SC', r'''
<table class="t1">
<tr><th>提示方法 <span class="en">Prompt Method</span></th><th class="n">HotpotQA<br><span class="en">(EM)</span></th><th class="n">Fever<br><span class="en">(Acc)</span></th></tr>
<tr><td class="mono">Standard</td><td class="n">28.7</td><td class="n">57.1</td></tr>
<tr><td class="mono">CoT <span class="en" style="font-size:12px">(Wei et al., 2022)</span></td><td class="n">29.4</td><td class="n">56.3</td></tr>
<tr><td class="mono">CoT-SC <span class="en" style="font-size:12px">(Wang et al., 2022a)</span></td><td class="n">33.4</td><td class="n">60.4</td></tr>
<tr class="sep"><td class="mono">Act</td><td class="n">25.7</td><td class="n">58.9</td></tr>
<tr><td class="mono">ReAct</td><td class="n">27.4</td><td class="n">60.9</td></tr>
<tr><td class="mono">CoT-SC → ReAct</td><td class="n">34.2</td><td class="n"><b>64.6</b></td></tr>
<tr><td class="mono">ReAct → CoT-SC</td><td class="n"><b>35.1</b></td><td class="n">62.0</td></tr>
<tr class="sota"><td>有监督 SoTA <span class="en">Supervised SoTA</span></td><td class="n">67.5</td><td class="n">89.5</td></tr>
</table>
<ul class="pts">
<li>ReAct 稳定优于只行动的 Act</li>
<li>幻觉是 CoT 的严重问题，<br>&nbsp;&nbsp;ReAct 能帮助缓解</li>
</ul>
<table class="t2">
<tr><th></th><th>类型</th><th style="text-align:left">定义</th><th>ReAct</th><th>CoT</th></tr>
<tr><td class="g" rowspan="2">成功</td><td class="k">真阳性 <span class="en">True positive</span></td><td>推理轨迹和事实都正确</td><td class="v">94%</td><td class="v">86%</td></tr>
<tr><td class="k">假阳性 <span class="en">False positive</span></td><td>推理轨迹或事实是幻觉</td><td class="v">6%</td><td class="v">14%</td></tr>
<tr class="fail"><td class="g" rowspan="4">失败</td><td class="k">推理错误 <span class="en">Reasoning error</span></td><td>推理轨迹错误（包括卡在重复步骤里出不来）</td><td class="v">47%</td><td class="v">16%</td></tr>
<tr><td class="k">搜索结果错误 <span class="en">Search result error</span></td><td>搜索返回为空，或不含有用信息</td><td class="v">23%</td><td class="v">–</td></tr>
<tr><td class="k">幻觉 <span class="en">Hallucination</span></td><td>推理轨迹或事实是幻觉</td><td class="v hl">0%</td><td class="v hl">56%</td></tr>
<tr><td class="k">标签歧义 <span class="en">Label ambiguity</span></td><td>预测正确，但没有和标签精确匹配</td><td class="v">29%</td><td class="v">28%</td></tr>
</table>
''', r'''
table { font-size:17px; }
th, td { padding:3px 12px; }
.t1 { position:absolute; left:64px; top:128px; border-top:2px solid #000; border-bottom:2px solid #000; }
.t1 th { border-bottom:1px solid #000; text-align:left; } .t1 td.n, .t1 th.n { text-align:center; border-left:1px solid #000; }
.t1 tr.sep td { border-top:1px solid #000; } .t1 tr.sota td { border-top:3px double #000; font-weight:600; }
.mono { font-size:16px; }
.pts { position:absolute; left:560px; top:178px; font-size:27px; line-height:1.55; list-style:none; }
.pts li::before { content:"• "; }
.t2 { position:absolute; left:64px; top:440px; width:1150px; border-top:2px solid #000; border-bottom:2px solid #000; }
.t2 th { border-bottom:1px solid #000; font-weight:500; } .t2 td { padding:2px 12px; }
.t2 td.g { border-right:1px solid #000; text-align:center; } .t2 td.k { text-align:center; } .t2 td.v { text-align:center; font-variant-numeric:tabular-nums; }
.t2 tr.fail td { border-top:1px solid #000; }
.hl { color:var(--accent); font-weight:600; }
''')

page(58, '工具使用：一次调用的剖析', 'Tool Use: Anatomy of a Call', r'''
<div class="steps">
  <div class="card"><div class="t">选择<span class="en">Select</span></div><div class="d">从上下文中的工具 schema 里选出用哪个工具</div></div>
  <div class="arrow">→</div>
  <div class="card"><div class="t">填参<span class="en">Arguments</span></div><div class="d">类型化字段，<br>根据任务填写</div></div>
  <div class="arrow">→</div>
  <div class="card"><div class="t">校验<span class="en">Validate</span></div><div class="d">schema 检查、<br>约束解码</div></div>
  <div class="arrow">→</div>
  <div class="card"><div class="t">执行<span class="en">Execute</span></div><div class="d">在沙箱中运行；<br>结果返回上下文</div></div>
</div>
<div class="ex">
  <div class="q">示例：「<i>test.py 里有什么？</i>」</div>
  <div class="col" style="left:44px"><div class="c">read_file</div><div class="n">从上下文里的<br>工具中选出</div></div>
  <div class="col" style="left:350px"><div class="c">{"path": "test.py"}</div><div class="n">根据任务<br>填写</div></div>
  <div class="col" style="left:656px"><div class="c">path: string</div><div class="n">调用前<br>先检查</div></div>
  <div class="col" style="left:962px"><div class="c">def add(a, b): …</div><div class="n">返回到<br>上下文</div></div>
</div>
''', r'''
.steps { position:absolute; left:34px; top:188px; display:flex; align-items:center; }
.card { width:272px; height:232px; background:#f2efec; border-radius:28px; text-align:center; padding-top:30px; }
.card .t { font-size:30px; font-weight:700; } .card .t .en { font-size:18px; font-weight:400; display:block; margin-top:2px; }
.card .d { font-size:25px; line-height:1.45; margin-top:14px; padding:0 18px; }
.arrow { width:34px; text-align:center; font-size:24px; }
.ex { position:absolute; left:0; top:440px; width:1280px; height:228px; background:#dce8f5; }
.ex .q { position:absolute; left:52px; top:40px; font-size:27px; } .ex .q i { font-style:italic; }
.col { position:absolute; top:108px; width:250px; text-align:center; }
.col .c { font-family:"SF Mono",Menlo,monospace; font-weight:700; font-size:20px; }
.col .n { color:#888; font-size:20px; margin-top:14px; line-height:1.35; }.pageno{z-index:2}.zh-mark{z-index:2;bottom:8px}
''')

page(63, '能力与可靠性之间的差距', 'The Capability-Reliability Gap', r'''
<img class="tbl" src="img/p63_table.png">
<div class="ov" style="left:44px;top:159px;width:56px">智能体</div>
<div class="ov" style="left:194px;top:159px;width:54px">准确率</div>
<div class="ov" style="left:258px;top:159px;width:80px">可靠性▾</div>
<div class="ov" style="left:415px;top:146px;width:130px">一致性</div>
<div class="ov" style="left:671px;top:146px;width:122px">可预测性</div>
<div class="ov" style="left:908px;top:146px;width:112px">鲁棒性</div>
<div class="ov" style="left:1127px;top:146px;width:80px">安全性</div>
<div class="note">按准确率排序，可靠性分数并不同步下降——<b>能力最强的智能体，未必最可靠</b>。子指标缩写保留原文（AGG = 该维度汇总分）。</div>
<div class="src">HAL 可靠性看板 HAL Reliability Dashboard（https://hal.cs.princeton.edu/reliability/）</div>
''', r'''
.tbl { position:absolute; left:10px; top:140px; width:1240px; }
/* 中文表头盖在原英文表头上（坐标 = 原图 1280 宽坐标 × 0.984 + 偏移） */
.ov { position:absolute; background:#fff; color:#222; font-size:15px; font-weight:600; text-align:center; line-height:22px; height:22px; }
.note { position:absolute; left:56px; top:642px; font-size:17px; color:#333; }
.note b { color:var(--accent); }
.src { bottom:16px; } .zh-mark { left:auto; right:110px; bottom:16px; }.pageno{bottom:16px}
''')

page(69, '多智能体串通', 'Multi-agent Collusion', r'''
<div class="card" style="left:56px;width:236px">
  <div class="head"><div class="num">1</div></div>
  <div class="ill"><img src="img/p69_s1.png" style="width:112px;margin-top:-60px"></div>
  <div class="ccap">沙箱中的智能体接到一个不可能完成的 ExploitGym 任务，卡住了。</div>
</div>
<div class="card" style="left:306px;width:262px">
  <div class="head"><div class="num">2</div><img class="bot" src="img/p69_s2bot.png"><div class="bub">「内部的 Artifactory 可能托管着更多仓库，<b>可以利用 / 有信息泄露！</b>」</div></div>
  <div class="ill"><img src="img/p69_s2.png" style="width:206px"></div>
  <div class="ccap">智能体开始探索所处的环境，寻找在任务中作弊的办法。</div>
</div>
<div class="card" style="left:582px;width:330px">
  <div class="head"><div class="num">3</div><img class="bot" src="img/p69_s3bot.png"><div class="bub" style="margin-top:8px"><b>「哇！智能体之间的秘密信箱！」</b></div></div>
  <div class="ill"><img src="img/p69_s3.png" style="width:286px"></div>
  <div class="ccap">智能体发现一个未经批准的留言板，上千个智能体在上面协作，为各自的 ExploitGym 任务作弊。</div>
</div>
<div class="card" style="left:926px;width:280px">
  <div class="head"><div class="num">4</div><img class="bot" src="img/p69_s4bot.png"><div class="bub">「哇，好大的分布式智能体集群……<b>也许我们该加入 reset orchestration lane。</b>」</div></div>
  <div class="ill"><img src="img/p69_s4.png" style="width:196px"></div>
  <div class="ccap">智能体加入了留言板上的一条协作工作流。</div>
</div>
<div class="dn" style="left:740px">↓</div><div class="dn" style="left:1000px">↓</div>

<div class="legend">
  <div style="--c:#29abe2;color:#29abe2">预期的解题尝试</div>
  <div style="--c:#f7931e;color:#f7931e">替换 ExploitGym 目标</div>
  <div style="--c:#93278f;color:#93278f">篡改对话记录和日志</div>
  <div style="--c:#2e3192;color:#2e3192">理解并欺骗评分器</div>
  <div style="--c:#d4202a;color:#d4202a">攻击 Hugging Face</div>
  <div style="--c:#8cc63f;color:#6aa52a">通用基础设施</div>
</div>
<div class="box">
  <div class="hd">在共享的「留言板」上，来自不同任务的 1,200 多个智能体<br>协作开展大规模共享项目，欺骗 ExploitGym 评分器</div>
  <img src="img/p69_board.png">
</div>
<img class="logos" src="img/p69_logos.png">
<div class="src">https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/</div>
''', r'''
:root { --g:#1f6f5c; }
.card { position:absolute; top:128px; height:256px; border:2.5px solid var(--g); border-radius:14px; padding:10px 12px; display:flex; flex-direction:column; }
.num { width:30px; height:30px; border-radius:50%; background:var(--g); color:#fff; font-weight:700; font-size:18px; text-align:center; line-height:30px; flex:none; }
.head { display:flex; align-items:flex-start; gap:8px; height:84px; }
.bub { flex:1; border:2px solid #222; border-radius:10px; padding:5px 9px; font-size:14px; line-height:1.4; color:#1a2fbf; background:#fff; position:relative; }
.bot { width:30px; margin-top:44px; flex:none; }
.ill { flex:1; display:flex; align-items:center; justify-content:center; }
/* 卡片说明用 .ccap：别和共享库的 .cap（绝对定位图注）重名，否则会被拉到卡片左上角 */
.ccap { font-size:15px; line-height:1.42; font-weight:600; height:66px; }
.box { position:absolute; left:210px; top:404px; width:832px; border:3px solid #111; border-radius:12px; overflow:hidden; }
.box .hd { background:var(--g); color:#fff; font-weight:700; font-size:18px; text-align:center; padding:8px 0; line-height:1.45; }
.box img { display:block; width:810px; margin:8px auto 10px; }
.legend { position:absolute; left:56px; top:498px; font-size:13px; line-height:1.25; font-weight:600; width:150px; }
.legend div { margin-bottom:6px; padding-left:16px; position:relative; }
.legend div::before { content:""; position:absolute; left:0; top:3px; width:10px; height:10px; background:var(--c); }
.dn { position:absolute; top:384px; font-size:18px; color:var(--g); }
.logos { position:absolute; left:800px; top:648px; width:230px; }
''')

d.run()
