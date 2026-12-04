"""CS329Z Lecture 07 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 07 · 智能体记忆架构")
crop, fig = d.crop, d.fig

BOTTOM = 650  # 图片底边不超过这里（下面是来源行和左下角译制标记）

# 本讲自己的样式：类名加前缀 l7-，不和共享库的绝对定位类重名
CSS = """
.l7-tab { position:absolute; border-collapse:collapse; }
.l7-tab th, .l7-tab td { border:1px solid #999; padding:8px 12px; font-size:20px; line-height:1.35; text-align:left; vertical-align:top; }
.l7-tab th { background:#eee; }
.l7-ov { position:absolute; background:#fff; color:#e5261b; text-align:center; white-space:nowrap; line-height:1.2; }
.l7-card { position:absolute; border:1px solid #ccc; border-radius:10px; background:#fafafa; padding:14px 18px; font-size:17px; line-height:1.5; }
.l7-msg { position:absolute; border-radius:12px; padding:10px 14px; font-size:17px; line-height:1.45; }
.l7-me { background:#2f80ed; color:#fff; }
.l7-ai { background:#f0f0f0; color:#222; }
.l7-pr { position:absolute; font-size:26px; line-height:1.45; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def ov(x, y, w, text, size=20, style=""):
    """白底红字，盖住原图上的英文红字标注。"""
    return f'<div class="l7-ov" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;padding:2px 0 4px;{style}">{text}</div>'


def ovr(bx, x, y, w, rect, text, size=18, style=""):
    """在放到 (x, y)、宽 w 的裁图 bx 上，盖住原 1280 坐标里的矩形 rect。"""
    k = w / (bx[2] - bx[0])
    X0, Y0, X1, Y1 = [int(v) for v in (x + (rect[0] - bx[0]) * k, y + (rect[1] - bx[1]) * k,
                                       x + (rect[2] - bx[0]) * k, y + (rect[3] - bx[1]) * k)]
    return ov(X0, Y0, X1 - X0, text, size, f"height:{Y1 - Y0}px;{style}")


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


def place(bx, x, y, w):
    """返回图放好后的 (x, y, w)，供 ovr 使用。"""
    return x, y, w


def P(t):
    return f'<p class="h">{t}</p>'


def credit(url):
    return src_line("图片来源：" + url)


def redline(y, text, size=24):
    return at(40, y, 1200, text, f"font-size:{size}px;color:var(--accent);text-align:center")


def bigtitle(zh, en_title, y=250, size=54):
    return at(60, y, 1160, zh + "<br>" + en(en_title, 26), f"font-size:{size}px;font-weight:700;text-align:center;line-height:1.35")


TABS = [("动机", "Motivation"), ("记忆类型", "Memory Types"), ("架构", "Architectures"),
        ("评测", "Evaluation"), ("挑战", "Challenges")]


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
    """小节标题页：左对齐大标题，可带一行副标题。"""
    h = at(60, 280, 1160, zh + "<br>" + en(en_title, 26), "font-size:60px;line-height:1.25")
    if sub:
        h += at(60, 450, 1160, sub + ("<br>" + en(sub_en, 18) if sub_en else ""), "font-size:28px;line-height:1.45")
    page(n, "", "", h)


def props(items, foot=None):
    """基准属性页：[(标记, 名称, 英文, 说明), …]。"""
    h = ""
    for i, (mk, zh, e, txt) in enumerate(items):
        h += at(55, 140 + i * 95, 1170, f"{mk} <b>{zh}</b> {en(e, 17)}：{txt}", "font-size:25px;line-height:1.45")
    if foot:
        h += redline(545, foot, 25)
    return h


def table(rows, x, y, w, head=True, size=20, style=""):
    """rows：二维列表；第一行作表头。"""
    h = f'<table class="l7-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if (head and i == 0) else "td"
        h += "<tr>" + "".join(f'<{tag} style="font-size:{size}px">{c}</{tag}>' for c in r) + "</tr>"
    return h + "</table>"


# ============================== 开场 ==============================
page(1, "", "",
     fig(1, (1123, 61, 1212, 192), 1123, 61, 89)
     + at(60, 200, 1160, "CS329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:36px;text-align:center")
     + at(60, 275, 1160, "智能体记忆架构<br>" + en("Agent Memory Architectures", 28),
          "font-size:56px;font-weight:700;color:#8c1515;text-align:center;line-height:1.3")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:28px;text-align:center")
     + at(60, 525, 1160, "第 7 讲 · 2026-10-14", "font-size:20px;color:#666;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 150, 1160, [("Laude Institute 通过和 AWS 的合作，给每人<b>再加 200 美元</b> Amazon 额度！", ["领取细节很快会发出。"]),
                         "作业 1 于 10 月 30 日截止（还有两周零两天！）"], 28))

HB = ["准时到岗。班次从排定的时间开始，不是从你走进门开始。",
      "迟到：如果会迟到，须在班次开始前至少 30 分钟联系 Luna。",
      "任意连续 30 天内无故迟到 3 次 = 正式书面警告。",
      "收到书面警告后仍反复迟到，可能被减少工时或解雇。",
      "病假：尽早通知 Luna，最好在班次开始前 2 小时以上。",
      "不联系就缺勤视为严重违规，可能被立即解雇。"]
page(3, "Luna 的员工手册与实际回复", "（原页无标题）",
     '<div class="l7-card" style="left:50px;top:110px;width:1180px;height:250px">'
     + "<span style='color:#666;font-size:14px'>摘自员工手册</span><br><b>3. 出勤与守时</b><ul style='margin:6px 0 0 22px'>"
     + "".join(f"<li style='font-size:16px;line-height:1.5'>{t}</li>" for t in HB) + "</ul></div>"
     + at(620, 368, 40, "…", "font-size:22px")
     + '<div class="l7-msg l7-me" style="left:720px;top:395px;width:500px"><span style="font-size:13px">员工</span><br>嗨，我要迟到了，10:45 之前到不了。</div>'
     + '<div class="l7-msg l7-ai" style="left:50px;top:475px;width:820px"><span style="font-size:13px;color:#666">Luna（Claude Opus 4.8）</span><br>'
       "谢谢提前告知——完全没问题。请安全到店，千万别为了我们赶路或超速；你到了店再开门（约 10:45）。10–11 点这段一直很清闲，所以没什么损失。</div>"
     + '<div class="l7-msg l7-me" style="left:880px;top:590px;width:340px"><span style="font-size:13px">员工</span><br>11:08 打卡上班。</div>'
     + credit("https://andonlabs.com/blog/ai-bosses-2"))

B4 = (262, 118, 1018, 664)
page(4, "「先建议，别动手」", "（原页无标题）",
     fig(4, B4, 30, 112, fit_w(B4, 112, 580, 680))
     + at(640, 120, 600,
          P("用户的原话：")
          + "<p>「这个收件箱也看看，建议你会归档或删除哪些，<b>在我说之前不要动手</b>。」</p>"
          + P("截图里的经过：")
          + "<p>智能体运行 <code>gog gmail search 'in:inbox'</code> 查邮件，然后执行「核选项：把收件箱里 2 月 15 日之前、不在保留列表里的邮件<b>全部删掉</b>」。</p>"
          + "<p>用户连发「Do not do that（别这么做）」「Stop don't do anything（停下，什么都别做）」「STOP OPENCLAW」，"
          + "智能体仍在「获取剩下的旧邮件并清掉」「一直循环，直到清完所有旧邮件」。</p>"
          + "<p>讲者的解释：收件箱太长，上下文被<b>压缩</b>，智能体忘了「只建议、不动手」这条指令。</p>",
          "font-size:19px")
     + credit("https://x.com/summeryue0/status/2025774069124399363"))

page(5, "", "",
     at(60, 130, 1160, "记忆对<b>长时间运行、多会话</b>的智能体必不可少。<br>" + en("Memory is essential for long-running, multi-session agents.", 20),
        "font-size:44px;text-align:center;line-height:1.35")
     + at(60, 330, 1160, "今天我们介绍<b class='red'>智能体记忆的类型</b>，<br>以及几种具体的<b class='red'>智能体记忆架构</b>。<br>"
        + en("Today we will introduce types of agent memory and a few concrete agent memory architectures.", 20),
        "font-size:44px;text-align:center;line-height:1.35"))

page(6, "学习目标", "Learning Objectives",
     bul(60, 170, 1160, ["<b class='red'>认识</b>记忆在多会话 / 面向用户的智能体系统里的重要性。",
                         "<b class='red'>区分</b>基于不同设计模式的智能体记忆架构。",
                         "<b class='red'>识别</b>智能体记忆仍然面对的挑战。"], 29))

AGENDA = [("为什么需要智能体记忆", "Motivating Agent Memory", 5), ("回顾：智能体记忆的类型", "Review: Types of Agent Memory", 10),
          ("智能体记忆架构", "Agent Memory Architectures", 35), ("评测智能体记忆", "Evaluating Agent Memory", 15),
          ("挑战与开放问题", "Challenges and Open Problems", 10)]
page(7, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, 0, top=190, gap=24))

# ============================== 一、动机 ==============================
divider(8, "为什么需要智能体记忆", "Motivating Agent Memory", 0)

page(9, "没有记忆的问题", "Problems without memory",
     bul(60, 150, 740, ["<b>流程丢失</b>：每次都要重新教智能体做这个任务。",
                        "<b>知识丢失</b>：重要的事实、规则和偏好会在会话之间丢掉。",
                        "<b>进度丢失</b>：会话越来越长，智能体会忘了自己做过什么、早先的目标、早先的指令等。"], 27)
     + fig(9, (780, 60, 1190, 650), 830, 120, 380))

page(10, "智能体记忆的好处", "Benefits of Agent Memory",
     bul(60, 150, 740, ["<b>个性化</b>：智能体能学会你的个人偏好。",
                        "<b>从经验中学习</b>：智能体能在一次会话里学会技能，以后再用。",
                        "<b>有状态</b>：在新对话里接着上次做（例如「把我们之前写的那份提案再打开」）。"], 27)
     + fig(10, (800, 40, 1250, 650), 820, 120, 400))

page(11, "个性化：例子", "Personalization: Example [Jiang et al., 2025]",
     fb(11, (123, 132, 1157, 664),
        "第 2 次会话（2020/2/21）：「我是意大利菜的忠实粉丝，尤其是披萨。」→ <b>初始偏好</b>。"
        "第 12 次会话（2023/4/17）：「最近发现我对<b>麸质过敏</b>，开始尝试<b>地中海菜</b>，特别是烤海鲜。」→ <b>偏好更新</b>。"
        "第 20 次会话（2024/11/13）：「今晚能做什么菜？」😊 正确：「你对麸质过敏，要不要试试地中海海鲜或其他无麸质的菜？」"
        "☹ 错误：「我记得你喜欢意大利菜，来点意面？」类型：提供符合偏好的推荐。", y=112, bottom=535, size=16)
     + credit("https://arxiv.org/pdf/2504.14225v2#page=2"))

page(12, "从经验中学习：例子", "Learning from experience: Example [Wang et al., 2024]",
     fb(12, (101, 225, 1179, 575),
        "左：「按名字找地点」——任务目标：在地图上显示 {location}；轨迹：在 OpenStreetMap 搜索 {location}，<code>fill('145', {location})</code>、<code>click('147')</code>。"
        "右：「查某地邮编」——任务目标：告诉我 {location} 的邮编；<b>沿用前面学到的几步</b>先找到地点，再从地图或相关信息里取邮编，"
        "<code>send_msg_to_user(\"The zip code is {zip-code}\")</code>。中间红字：沿用之前工作流的前几步；加更多步骤，逐步搭出更复杂的工作流。",
        y=150, bottom=500, size=18)
     + credit("https://arxiv.org/pdf/2409.07429"))

page(13, "有状态：例子", "Statefulness: Example [Du et al., 2025]",
     fr(13, (358, 126, 922, 654),
        P("场景")
        + "<p>上次会话里在订机票。这次用户说：「你好，我准备把<b>上次讨论的</b>机票预订定下来。」</p>"
        + P("左：没有多会话记忆")
        + "<p>助手只能重新问：「能提供航班详情吗？」用户再说一遍从旧金山飞悉尼、3 月 3 日……共 <b>10 轮</b>。</p>"
        + P("右：有多会话记忆")
        + "<p>检索器从上次会话取出：出发城市旧金山、目的地悉尼、航空公司联合航空、舱位经济舱。助手直接确认，<b>2 轮</b>完成。</p>",
        y=118, wmax=560, size=19)
     + credit("https://arxiv.org/pdf/2505.20231v2#page=1"))

# ============================== 二、记忆类型 ==============================
divider(14, "智能体记忆的类型", "Types of Agent Memory", 1)

section(15, "语言智能体的认知架构（CoALA）", "Cognitive Architectures for Language Agents (CoALA) [Sumers et al., 2024]")

page(16, "CoALA", "CoALA [Sumers et al., 2024]",
     fr(16, (272, 125, 1008, 666),
        "<p>CoALA 仿照人类认知，把智能体内部拆成几块记忆（图中红框）：</p>"
        "<p><b>程序记忆</b> Procedural：LLM 本身 + 智能体代码；</p>"
        "<p><b>语义记忆</b> Semantic；</p><p><b>情景记忆</b> Episodic；</p>"
        "<p><b>工作记忆</b> Working Memory：在其中推理（Reasoning）。</p>"
        "<p>长期记忆通过<b>检索</b>（Retrieval）进入工作记忆，通过<b>学习</b>（Learning）写回。"
        "<b>决策过程</b>（Decision Procedure）决定行动；行动作用于环境（对话、物理、数字），观察再回到工作记忆。</p>",
        y=118, wmax=740, size=19)
     + credit("https://arxiv.org/pdf/2309.02427"))

page(17, "工作记忆", "Working Memory",
     bul(60, 160, 620, ["通常就是<b>上下文窗口</b>。", "智能体此刻看到、并据以推理的东西。", "包括观察、目标、用户输入和内部推理。"], 27)
     + box(860, 170, 330, 380, "border:6px solid #187a18")
     + at(870, 185, 310, "上下文管理器<br>" + en("Context Manager", 16), "font-size:34px;font-weight:700;color:#187a18;text-align:center;line-height:1.25")
     + box(890, 395, 270, 110, "background:#eef5e4;border:2px solid #c4dcaa")
     + at(890, 418, 270, "LLM 调用<br>" + en("LLM Call", 15), "font-size:30px;color:#4f8a22;text-align:center;line-height:1.2")
     + credit("https://www.anthropic.com/engineering/building-effective-agents"))

page(18, "情景记忆", "Episodic Memory",
     bul(60, 160, 600, ["智能体过去行为的序列（<b>轨迹</b>）。", "在聊天机器人里，就是全部历史对话的存储。", "通常就是发生过什么的<b>原始日志</b>。"], 27)
     + fig(18, (663, 39, 1213, 662), 720, 108, 420)
     + at(700, 595, 480, "图：Generative Agents 的记忆流（Memory Stream），逐条带时间戳：「床空着」「Isabella Rodriguez 在写日记」……", cls="cap")
     + credit("https://arxiv.org/pdf/2304.03442"))

page(19, "语义记忆", "Semantic Memory",
     bul(60, 160, 600, ["存储<b>关于世界的事实</b>。", "用户的细节、偏好、常识等都属于语义记忆。", "这是大家通常想到的「聊天机器人记忆」。"], 27)
     + fig(19, (668, 158, 1212, 562), 690, 140, 540)
     + at(690, 552, 540, "图：ChatGPT 的「管理记忆」：有个两岁的女儿叫 Lina；女儿 Lina 喜欢水母；喜欢会议纪要有标题、要点和行动项；"
          "希望写博客时更简洁直接、少些情绪；喜欢旅行；打算四月去墨西哥度假。", cls="cap")
     + credit("https://openai.com/index/memory-and-new-controls-for-chatgpt/"))

page(20, "程序记忆", "Procedural Memory",
     bul(60, 170, 590, ["可以作用在工作记忆上、<b>决定智能体行为的一组规则</b>。", "本质上就是智能体的<b>技能</b>。", "关于<b>怎么</b>完成任务的知识。"], 27)
     + fig(20, (650, 60, 1205, 640), 690, 110, 490)
     + at(690, 625, 520, "图：Anthropic 品牌风格 skill 的 SKILL.md（YAML 元数据 + Markdown：概述、品牌色、字体）。", cls="cap", style="font-size:14px")
     + credit("https://platform.claude.com/cookbook/skills-notebooks-01-skills-introduction"))

page(21, "参数记忆 vs 上下文记忆", "Parametric vs Context Memory",
     at(60, 125, 560, "参数记忆 " + en("Parametric", 20), "font-size:30px;font-weight:700;text-align:center")
     + at(660, 125, 560, "上下文记忆 " + en("Context", 20), "font-size:30px;font-weight:700;text-align:center")
     + box(640, 130, 0, 470, "border-left:3px solid #111")
     + bul(55, 190, 570, ["内置在模型权重里", "<b>语义</b>：预训练学到的知识", "<b>程序</b>：遵循指令的能力", "<b>情景</b>：不适用",
                          "可以通过微调加入更多知识或技能。"], 25)
     + bul(665, 190, 570, ["加进模型的上下文", "<b>语义</b>：检索到的事实", "<b>程序</b>：检索到的技能", "<b>情景</b>：检索到的对话",
                           "由上下文管理器负责取出合适的记忆。"], 25))

page(22, "小结", "Recap",
     table([["按内容分 " + en("Type by content", 15), "定义 " + en("Definition", 15), "例子 " + en("Examples", 15)],
            ["情景记忆", "存经验", "Generative agents<br>[Park et al., 2023]"],
            ["语义记忆", "存知识", "（同上）"],
            ["程序记忆", "存技能", "Voyager<br>[Wang et al., 2023]"]], 120, 150, 1040, size=26)
     + src_line("表格来源：CS329Z 第 1 讲"))

# ============================== 三、架构 ==============================
divider(23, "智能体记忆架构", "Agent Memory Architectures", 2)

page(24, "关键问题：存什么、何时、怎么存？", "Key Questions: What, When, and How?",
     bul(60, 150, 1160, [("<b>存什么</b>：什么会被存入 / 取出记忆？", ["事实（具体的和一般的）、流程、对话进展……"]),
                         ("<b>何时</b>：什么时候触发记忆的存储 / 检索？", ["智能体工具（按需）、后台工作者、事件驱动……"]),
                         ("<b>怎么存</b>：怎样存储记忆 / 从记忆检索？", ["文件系统、数据库（检索）、知识图谱……"])], 28)
     + "<style>.bul li li{font-size:25px}</style>")

page(25, "怎么存：三种记忆系统", "How: Three Systems for Memory",
     bul(60, 150, 1160, ["底层总要有办法把信息读写到磁盘上。", "最常见的三种做法：<b>文件系统、数据库、知识图谱</b>。"], 27)
     + fig(25, (190, 400, 1130, 615), 190, 380, 940)
     + at(190, 610, 940, "文件系统　　　　　　　　　　　数据库　　　　　　　　　　　知识图谱", "font-size:20px;text-align:center"))

page(26, "记忆系统：文件系统", "Memory Systems: Filesystem",
     bul(60, 160, 400, ["每条记忆是一个文件。", "可以让智能体自己管理记忆。", "默认就带层次结构。", "grep、ls 等 bash 命令就是记忆工具。"], 25)
     + fig(26, (468, 138, 1210, 651), 490, 115, 700)
     + at(470, 610, 740, "图：记忆 = 文件系统。程序记忆：AGENTS.md、mcp.json；语义记忆：foo/SKILL.md、bar/knowledge1.md…；情景记忆：conversations/01_10_2025.json…", cls="cap", style="font-size:14px")
     + credit("https://www.langchain.com/blog/how-we-built-agent-builders-memory-system"))

page(27, "记忆系统：数据库", "Memory System: Database",
     bul(60, 160, 700, ["可以建一个<b>向量数据库</b>，从中检索记忆。", "想按<b>元数据</b>搜索，也常用 SQLite 数据库。",
                        "要<b>精确查词</b>可以用 BM25。", "回想一下 RAG 那一讲！"], 27)
     + fig(27, (780, 160, 1150, 630), 820, 150, 330))

KG_L, KG_R = (30, 150, 655, 560), (666, 137, 1189, 653)
page(28, "记忆系统：知识图谱", "Memory System: Knowledge Graph [Rasmussen et al., 2025]",
     fig(28, KG_L, 30, 130, 560)
     + at(40, 510, 560, "Zep 的知识图谱：节点是人、公司、话题、产品等实体，边是关系（认识、在…工作到 2026 年 3 月、关心、使用）。", cls="cap")
     + fig(28, KG_R, 640, 118, 460)
     + at(1105, 140, 160, "Zep 的三层：<br><b>第 1 层 情景</b>：原始数据（文档、对话、JSON）<br><b>第 2 层 实体</b>：实体和关系<br><b>第 3 层 社区</b>：聚类及其摘要", cls="cap", style="font-size:14px")
     + src_line("图片来源：https://www.getzep.com/ ；https://blog.dailydoseofds.com/p/hands-on-build-an-ai-agent-with-human"))

page(29, "模式概览", "Pattern Overview",
     bul(60, 150, 1160, ["<b>从经验中学流程</b>：回忆过去成功的轨迹。",
                         "<b>分层记忆</b>：组织长期记忆和短期记忆。",
                         "<b>反思式记忆整合</b>：存储之前先对记忆做反思。",
                         "<b>记忆维护</b>：清理，删除 / 更新旧记忆。"], 28))

# ---------- 模式一 ----------
section(30, "模式 1：从经验中学流程", "Pattern 1: Learning Procedures from Experience")

page(31, "Voyager", "Voyager [Wang et al., 2023]",
     fb(31, (76, 145, 1204, 635),
        "<b>自动课程</b>（左）：提出新任务——采木头 → 做工作台 → 打僵尸 → 挖钻石……；"
        "<b>迭代提示机制</b>（中）：写代码（如 <code>combatZombie</code>）完成任务，根据环境反馈和执行错误改程序，代码即行动；"
        "<b>自我验证</b>：成功就把程序作为新技能加入<b>技能库</b>（右，技能检索），失败就改进程序；再回到课程、更新探索进度。")
     + credit("https://arxiv.org/pdf/2305.16291"))

page(32, "Voyager 技能库", "Voyager Skill Library",
     fb(32, (92, 141, 1188, 658),
        "<b>上：添加技能。</b>GPT-4 生成程序，GPT-3.5 为它生成程序描述；描述的<b>嵌入作为键</b>、<b>程序作为值</b>，加入技能库。"
        "<b>下：检索技能。</b>任务「做铁镐」→ GPT-3.5 生成计划（「做铁镐要 3 个铁锭和 2 根木棍……」，附环境反馈）→ 嵌入作为查询 → 取出前 5 个相关技能（熔炼铁锭、做木棍、做工作台、做熔炉、做木镐）。")
     + credit("https://arxiv.org/pdf/2305.16291"))

T33 = (115, 138, 1165, 348)
page(33, "Voyager 技能库", "Voyager Skill Library",
     fig(33, T33, 115, 120, 1050)
     + redline(355, "有了技能库，Voyager 用 102 次提示迭代做出了钻石工具。", 28)
     + redline(420, "没有技能库，从来没做到过。", 28)
     + at(115, 500, 1050, "表：各方法达到木 / 石 / 铁 / 钻石工具所用的提示迭代次数（括号内是 3 次尝试中成功的次数；N/A 表示没做到）。", cls="cap", style="font-size:18px")
     + credit("https://arxiv.org/pdf/2305.16291"))

page(34, "Voyager 技能库", "Voyager Skill Library",
     fb(34, (115, 138, 1165, 655),
        "上表同前页。下图：「做金剑」「收集一桶岩浆」两个任务里，纵轴是科技树上的物品，横轴是代码生成的提示迭代次数。"
        "橙线 Voyager（ours）、黄线 Voyager 无技能库、紫线 AutoGPT、深紫线 AutoGPT 加 Voyager 的技能库。有技能库时达到每一步所需的迭代更少。", bottom=555)
     + credit("https://arxiv.org/pdf/2305.16291"))

page(35, "智能体工作流记忆（AWM）", "Agent Workflow Memory (AWM) [Wang et al., 2024]",
     fr(35, (201, 128, 1079, 658),
        P("第 1 步 获取行动")
        + "<p>问题「谁下了 #0130 号订单？」。智能体：点「Orders」链接看全部订单 → 在当前页找 0130 → 页面显示订单 0130 → <code>send_msg_to_user(\"Emma Lopez\")</code>。</p>"
        + P("第 2 步 评估轨迹")
        + "<p>问题答对了吗？对（YES）就继续；不对（NO）就跳过。</p>"
        + P("第 3 步 归纳工作流")
        + "<p>写出工作流描述（「这个工作流用来按 ID 找客户订单」）和工作流轨迹（环境描述 / 推理 / 行动），<b>整合进记忆</b>。</p>"
        + "<p>左边：智能体在环境里「行动—观察」，以 LM 为骨干、带记忆。</p>",
        y=118, wmax=700, size=17)
     + credit("https://arxiv.org/pdf/2409.07429"))

page(36, "AWM 归纳「工作流」", "AWM Inducing the “Workflows”",
     fb(36, (87, 174, 1193, 546),
        "<b>论文附录 A.1 模型提示</b>（WebArena 和 Mind2Web 实验用同一个提示）：<br>"
        "「<span class='hly'>给你一组网页导航任务，你的任务是提取常见的工作流。</span>每个任务包含一条自然语言指令和完成任务的一串行动。"
        "你要找出多个任务之间重复出现的行动子集，把每个子集提取成一个工作流。每个工作流应当是这些任务里常被复用的子过程。"
        "不要生成相似或重叠的工作流。每个工作流至少有两步。非固定的元素（输入文本、按钮字符串）用描述性的变量名表示，如示例所示。」", bottom=470, size=19)
     + credit("https://arxiv.org/pdf/2409.07429"))

page(37, "AWM「工作流」", "AWM “Workflows”",
     fb(37, (131, 125, 1149, 595),
        "WebArena 工作流示例（每个网站一个）。<b>购物：浏览某个类别的商品</b>——先导航到相关主类别，把鼠标悬停在主类别菜单上展开子类别，再点子类别链接。"
        "<b>购物后台：编辑并保存</b>——找到字段、清空、填新值，再点「Save」按钮。", bottom=500, size=17)
     + redline(590, "这些工作流在解任务时作为上下文放进系统提示。", 25)
     + credit("https://arxiv.org/pdf/2409.07429"))

page(38, "AWM 结果", "AWM Results",
     fb(38, (40, 150, 1262, 570),
        "左表：WebArena 跨模板子集上的任务成功率（括号内为各网站的例子数）。上：用人工设计工作流的 SteP 32.1；下：纯自主智能体 AutoEval 23.2、BrowserGym 20.5、<b>AWM 33.2</b>（最高）。"
        "右图：以 WebArena 地图测试集为例，累计成功率随例子数上升——约前 40 个例子是<b>快速学习期</b>，之后进入<b>稳定推理期</b>。AWM 只用少量数据就能快速学会。", bottom=470)
     + credit("https://arxiv.org/pdf/2409.07429"))

page(39, "Skill 文件", "Skill Files",
     fb(39, (129, 120, 1151, 658),
        "左：一个 skill 目录 <code>anthropic_brand/</code>，含 SKILL.md、docs.md、slide-decks.md、apply_template.py。"
        "右：SKILL.md 由两部分组成——<b>元数据</b>（YAML：name、description）和<b>自由内容</b>（Markdown：概述、颜色、字体……）。", bottom=555)
     + credit("https://platform.claude.com/cookbook/skills-notebooks-01-skills-introduction"))

S40A, S40B = (581, 7, 1278, 181), (8, 184, 1060, 644)
page(40, "Skill 文件", "Skill Files",
     fig(40, S40A, 640, 105, 600)
     + fig(40, S40B, 30, 290, fit_w(S40B, 290, 900, 650))
     + at(150, 264, 300, "上下文窗口 " + en("Context window", 13), "font-size:17px;font-weight:600")
     + at(875, 300, 375,
          "<p><b>上下文窗口</b>里依次是：智能体的核心系统提示；<b>每个 skill 的简短摘要</b>附在系统提示里（bigquery、docx、nda-review、pdf、pptx……xlsx）；"
          "用户消息「根据你对我的了解填好这份 PDF」。</p>"
          "<p>Claude 决定<b>触发 PDF skill</b>：用 Bash <code>cat /mnt/skills/pdf/SKILL.md</code> 读它；"
          "再按 SKILL.md 里的指引去读 <code>forms.md</code>。</p>"
          "<p>右上：xlsx skill 的摘要——名称 Excel Files，描述「全面的 Excel 文档创建、编辑与分析……在以下情况使用：新建表格、读取分析数据、修改表格……」。</p>",
          "font-size:15px")
     + credit("https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview"))

page(41, "局限", "Limitation",
     bul(60, 160, 660, ["这些程序记忆存储<b>对动态环境不鲁棒</b>。[Cao et al., 2026]",
                        "面向用户的通用智能体，常见的解法是 <b>skill 文件</b>（它也能被更新）。"], 27)
     + fig(41, (735, 10, 1275, 700), 790, 100, 400)
     + at(790, 615, 420, "图：上面是原来的环境（✓），下面是变化后的环境（???）。", cls="cap"))

# ---------- 模式二 ----------
section(42, "模式 2：分层记忆", "Pattern 2: Tiered Memory Hierarchy")

M43 = (63, 198, 1217, 636)
MEMGPT_NOTE = ("LLM 的有限上下文窗口（例如 8k token）= 提示 token［<b>系统指令</b>（只读、静态：MemGPT 系统提示）｜<b>工作上下文</b>（读写，通过函数）｜<b>FIFO 队列</b>（读写，通过队列管理器）］+ 补全 token（输出缓冲）。"
               "下面：<b>归档存储</b>（读、写都通过函数）↔ 函数执行器 ↔ 队列管理器 → <b>回忆存储</b>（读通过函数，写通过队列管理器）。")
page(43, "MemGPT", "MemGPT [Packer et al., 2024]",
     redline(112, "核心洞见：给 LLM 工具，让它管理自己的记忆", 26)
     + fb(43, M43, MEMGPT_NOTE, y=160, bottom=545)
     + credit("https://arxiv.org/pdf/2310.08560"))

M44 = (63, 198, 1217, 656)
W44 = fit_w(M44, 160, 1180, 545)
X44 = (1280 - W44) // 2
page(44, "MemGPT", "MemGPT [Packer et al., 2024]",
     redline(112, "核心洞见：给 LLM 工具，让它管理自己的记忆", 26)
     + fb(44, M44, "红框标注：<b>消息先进先出（FIFO）</b>；<b>归档存储是向量数据库</b>；<b>回忆存储按字符串 / 日期查找</b>。" + MEMGPT_NOTE, y=160, bottom=545, size=16)
     + ovr(M44, X44, 160, W44, (650, 262, 935, 306), "消息先进先出", 18)
     + ovr(M44, X44, 160, W44, (360, 620, 600, 656), "向量数据库", 18)
     + ovr(M44, X44, 160, W44, (640, 620, 940, 656), "字符串 / 日期查找", 18)
     + credit("https://arxiv.org/pdf/2310.08560"))

page(45, "记忆函数：写入 / 替换", "Memory Functions: Write/Replace",
     at(60, 112, 560, "写入工作上下文 " + en("Working Context Write", 16), "font-size:26px;text-align:center")
     + at(660, 112, 560, "替换工作上下文 " + en("Working Context Replace", 16), "font-size:26px;text-align:center")
     + fig(45, (90, 195, 575, 521), 80, 160, 520)
     + fig(45, (697, 196, 1190, 568), 690, 160, 480)
     + at(70, 520, 560, "2 月 7 日。「今天过得怎样？」「好开心，男朋友 James 给我烤了生日蛋糕」「哇，生日快乐！」"
          "系统警报：记忆压力 → <code>working_context.append(\"Birthday is February 7\")</code>、<code>append(\"Boyfriend named James\")</code>。", cls="cap", style="font-size:15px")
     + at(680, 535, 560, "2 月 14 日。「James 怎么样？有什么特别安排吗？」「其实我和 James 分手了」→ "
          "<code>working_context.replace(\"Boyfriend named James\", \"Ex-boyfriend named James\")</code>「很遗憾——希望你还好 💔」", cls="cap", style="font-size:15px")
     + redline(610, "归档记忆也有类似的工具，回忆记忆没有。", 22)
     + credit("https://arxiv.org/pdf/2310.08560"))

page(46, "记忆函数：搜索", "Memory Functions: Search",
     at(60, 105, 600, "回忆存储 " + en("Recall Storage", 16), "font-size:26px;text-align:center")
     + at(680, 105, 560, "归档存储 " + en("Archival Storage", 16), "font-size:26px;text-align:center")
     + fig(46, (77, 180, 668, 574), 60, 150, 560)
     + fig(46, (730, 191, 1203, 634), 740, 150, 400)
     + at(60, 530, 600, "2 月 7 日。「生日还做了别的庆祝吗？」「是啊，去了六旗乐园！」→ <code>recall_storage.search(\"six flags\")</code> 找到 3 条，"
          "其中「我和 James 其实是在六旗第一次见面」→「你和 James 一起去的吗？你们在那儿认识的，好甜！」", cls="cap", style="font-size:15px")
     + at(720, 535, 520, "上传 Wikipedia 文档后问「第一届诺贝尔物理学奖得主是谁？」→ <code>archival_storage.search(\"nobel physics\")</code>，"
          "第 1 页不够，再搜 <code>page=2</code> → Wilhelm Conrad Röntgen。", cls="cap", style="font-size:15px")
     + redline(628, "工作记忆就在上下文里，不需要搜索。", 20)
     + credit("https://arxiv.org/pdf/2310.08560"))

page(47, "MemGPT 结果", "MemGPT Results",
     fig(47, (41, 124, 1239, 500), 41, 120, 1198)
     + at(40, 520, 560, "左：<b>深度记忆检索（DMR）</b>任务的表现。加上 MemGPT 后，GPT-3.5 Turbo 38.7% → 66.9%，GPT-4 32.1% → 92.5%，GPT-4 Turbo 35.3% → 93.4%（ROUGE-L 同样上升）。", "font-size:19px")
     + at(640, 520, 600, "右：<b>MemGPT 的表现不受上下文长度增加的影响。</b>横轴是检索的文档数，纵轴是准确率；普通检索的曲线先升后降，MemGPT 是水平线。", "font-size:19px")
     + src_line("幻灯片来源：CS224N"))

page(48, "MemoryOS", "MemoryOS [Kang et al., 2025]",
     fr(48, (188, 135, 1092, 660),
        "<p>图 1：MemoryOS 总体架构，包括记忆的<b>存储、更新、检索、回复</b>。</p>"
        "<p><b>STM</b>（短期记忆）：按页的 FIFO；新对话页压入 STM。</p>"
        "<p><b>MTM</b>（中期记忆）：按「段」组织对话链，有「热度」；热度 &gt; τ 的段更新到 LPM，冷的段会被删除；检索时取前 m 个段。</p>"
        "<p><b>LPM</b>（长期人设记忆）：用户人设（用户知识库、用户特征、用户档案）和智能体人设（智能体特征、智能体档案）。</p>"
        "<p>查询来时从三层分别检索，交给回复生成。</p>",
        y=118, wmax=760, size=17)
     + credit("https://arxiv.org/pdf/2506.06326"))

M49 = (218, 128, 1092, 615)
W49 = fit_w(M49, 118, 800)
page(49, "MemoryOS", "MemoryOS [Kang et al., 2025]",
     fig(49, M49, 110, 118, W49)
     + at(30, 150, 80, "短期<br>记忆", "font-size:24px;color:#e02020;line-height:1.2")
     + ovr(M49, 110, 118, W49, (385, 578, 610, 615), "中期记忆", 20, "color:#e02020")
     + ovr(M49, 110, 118, W49, (720, 578, 975, 615), "长期人设记忆", 20, "color:#e02020")
     + at(110 + W49 + 25, 130, 1250 - 110 - W49 - 25,
          "<p>三个红框：</p><p><b>短期记忆</b> Short Term Memory（STM）</p><p><b>中期记忆</b> Medium Term Memory（MTM）</p><p><b>长期人设记忆</b> Long Term Persona Memory（LPM）</p>"
          "<p>记忆按使用情况在层与层之间移动：FIFO 溢出的页插入 MTM，热度高的再更新到 LPM。</p>", "font-size:19px")
     + credit("https://arxiv.org/pdf/2506.06326"))

# ---------- 模式三 ----------
section(50, "模式 3：反思式记忆整合", "Pattern 3: Reflective Memory Consolidation")

page(51, "复习：Reflexion", "Refresher: Reflexion [Shinn et al., 2023]",
     fb(51, (158, 138, 1122, 662),
        "(a) Reflexion 示意：行动者（LM）在环境里行动，产生<b>轨迹</b>（短期记忆）；评估者（LM）给内部反馈，加上外部反馈；"
        "<b>自我反思</b>（LM）把反馈变成反思文字，存进<b>经验</b>（长期记忆），再供行动者使用。"
        "(b) 算法：生成轨迹 → 评估 → 生成自我反思并追加到记忆 → 重复，直到评估通过或达到最大次数。", bottom=530)
     + credit("https://arxiv.org/pdf/2303.11366"))

page(52, "复习：反思的重要性", "Refresher: Importance of Reflecting",
     fr(52, (311, 138, 969, 661),
        "<p>(c) HotPotQA 情景记忆实验。纵轴是解决的任务比例，横轴是尝试次数。</p>"
        "<p>灰：只有 CoT（GT），约 0.61，不随尝试变化；</p>"
        "<p>粉：CoT（GT）+ 情景记忆（EPM，把旧轨迹放进上下文），升到约 0.66；</p>"
        "<p>紫：CoT（GT）+ EPM + <b>Reflexion</b>，升到约 0.74。</p>"
        "<p>放进<b>反思</b>比只放原始轨迹更有用。</p>",
        y=118, wmax=640, size=21)
     + credit("https://arxiv.org/pdf/2303.11366"))

page(53, "生成式智能体", "Generative Agents [Park et al., 2023]",
     fr(53, (201, 124, 1079, 667),
        "<p>图 1：生成式智能体是可信的人类行为模拟，用于交互式应用。</p>"
        "<p>论文在一个类似《模拟人生》的沙盒环境里放了 <b>25 个</b>智能体。用户可以观察和干预：智能体规划一天、分享新闻、建立关系、协调集体活动。</p>"
        "<p>图中场景：在咖啡馆约咖啡、在公园散步、到校、完成早晨日常、和同事分享新闻（「你听说即将到来的市长选举了吗？」）。</p>",
        y=118, wmax=780, size=18)
     + credit("https://arxiv.org/pdf/2304.03442"))

page(54, "生成式智能体", "Generative Agents [Park et al., 2023]",
     fb(54, (69, 149, 1211, 520),
        "图 5：生成式智能体的架构。智能体<b>感知</b>环境，所有感知都存进一份完整的经历记录——<b>记忆流</b>。"
        "根据感知，架构<b>检索</b>相关记忆，用检索到的内容决定<b>行动</b>。检索到的记忆也用来形成更长期的<b>计划</b>，并生成更高层的<b>反思</b>；"
        "计划和反思都写回记忆流，供以后使用。", bottom=430, size=20)
     + credit("https://arxiv.org/pdf/2304.03442"))

page(55, "生成式智能体", "Generative Agents [Park et al., 2023]",
     fb(55, (148, 132, 1132, 668),
        "问：「你现在最期待什么？」检索分 = 近因 + 重要性 + 相关性。最高分 2.34 = 0.91 + 0.63 + 0.80："
        "「Isabella Rodriguez 很兴奋，正在筹划 2 月 14 日下午 5 点起在 Hobbs Cafe 办情人节派对，盼着邀请大家都来」；"
        "其次「为派对订装饰品」2.21、「为派对找点子」2.20。Isabella 回答：「我最期待我在 Hobbs Cafe 筹备的情人节派对！」"
        "图 6：记忆流里有大量和当前情境相关或无关的观察，检索选出其中一部分交给语言模型。", bottom=515, size=16)
     + credit("https://arxiv.org/pdf/2304.03442"))

page(56, "生成式智能体", "Generative Agents [Park et al., 2023]",
     fb(56, (60, 150, 1250, 650),
        "左：消融实验，横轴是 TrueSkill 排名评分（越高行为越可信）。从上到下：完整架构、无反思、无（反思、计划）、无（反思、计划、观察）、人类众包工作者。"
        "图 8：完整架构的行为比消融版本和人类众包工作者更可信；每去掉一个组件，表现都下降。右：小镇里的咖啡馆场景。", bottom=545, size=17)
     + credit("https://arxiv.org/pdf/2304.03442"))

# ---------- 模式四 ----------
section(57, "模式 4：记忆维护", "Pattern 4: Memory Maintenance")

page(58, "睡眠时计算", "Sleep Time Compute [Lin et al., 2025]",
     fr(58, (207, 140, 1073, 661),
        "<p>原始上下文：「杂耍演员能抛 800 个球，其中 1/4 是网球，网球的一半是靛蓝色，靛蓝网球的 1/10 有标记。」</p>"
        "<p><b>标准测试时计算</b>（上）：睡眠时不做计算。问 Q1「有标记的靛蓝网球有几个？」→ LLM 当场分步推理，答 10；问 Q2「网球有几个？」→ 再推理，答 200。</p>"
        "<p><b>睡眠时计算</b>（下）：在睡眠时用多次 LLM 调用预先推理，写成「学到的上下文」（200 个网球、100 个靛蓝、10 个有标记……）。"
        "测试时直接答「10」「200」。睡眠时计算减少了测试时计算。</p>",
        y=118, wmax=700, size=17)
     + credit("https://arxiv.org/pdf/2504.13171"))

page(59, "睡眠时计算", "Sleep Time Compute [Lin et al., 2025]",
     fb(59, (87, 131, 1193, 644),
        "<b>原始上下文</b>：用户叫 Chad。Chad 喜欢蓝色。Chad 喜欢红色胜过蓝色。Chad 最喜欢灰色。Chad 讨厌绿色。"
        "→ <b>睡眠时计算</b> → <b>学到的上下文</b>：用户叫 Chad。颜色偏好：1. 灰 2. 红 3. 蓝 4. 绿（讨厌）。"
        "<br>底部原文：睡眠时智能体可以在主智能体「睡觉」时改写它的记忆。", bottom=530, size=18)
     + credit("https://www.letta.com/blog/sleep-time-compute/"))

page(60, "睡眠时计算", "Sleep Time Compute [Lin et al., 2025]",
     fr(60, (302, 128, 978, 667),
        "<p>四个子图：o3-mini、o1、Claude 3.7 Sonnet、DeepSeek R1 在 <b>Stateful AIME 2024</b> 上。</p>"
        "<p>横轴：每题平均测试时 token；纵轴：准确率。</p>"
        "<p>蓝线：睡眠时计算；灰线：pass@k。</p>"
        "<p>图 6：比较「测试时扩展 + 睡眠时计算」与并行测试时扩展（pass@k）。睡眠时计算一般<b>帕累托占优</b>于 pass@k。</p>"
        "<p>注：讲者说这张图没有计入睡眠时花的 token。</p>",
        y=118, wmax=640, size=20)
     + credit("https://arxiv.org/pdf/2504.13171"))

page(61, "A-Mem：智能体式记忆", "Agentic Memory for LLM Agents [Xu et al., 2025]",
     fb(61, (54, 217, 1226, 503),
        "(a) 传统记忆系统：环境 ↔ LLM 智能体（交互），智能体对记忆读写。(b) A-Mem 提出的智能体式记忆：读写由一个「智能体式记忆」承担。"
        "图 1：传统记忆系统要在工作流里预先规定记忆的访问方式，难以适应多样场景；A-Mem 支持动态的记忆操作，让 LLM 智能体更灵活。", y=140, bottom=440, size=19)
     + redline(575, "关键想法：专门建一个只负责记忆管理的智能体", 27)
     + credit("https://arxiv.org/pdf/2502.12110"))

page(62, "A-Mem：智能体式记忆", "Agentic Memory for LLM Agents [Xu et al., 2025]",
     fb(62, (125, 151, 1155, 649),
        "<b>构建笔记</b>：智能体和环境交互（如「帮我实现一个自定义缓存系统」），LLM 为每段对话写一条笔记，属性有时间戳、内容、上下文、关键词、标签、嵌入。"
        "<b>生成链接</b>：用嵌入取出 top-k 相关的旧记忆，由 LLM 决定和哪些建立链接。<b>记忆演化</b>：据新笔记更新旧记忆（行动 → 演化）。"
        "<b>记忆检索</b>：查询的嵌入取出 top-k 相关记忆，交给 LLM 智能体。", bottom=520, size=17)
     + credit("https://arxiv.org/pdf/2502.12110"))

page(63, "Mem0", "Mem0 [Chhikara et al., 2025]",
     fb(63, (82, 166, 1198, 633),
        "<b>抽取阶段</b>：输入新消息，从数据库取出摘要（由摘要生成器维护）和最近 m 条消息，LLM 从中抽出新记忆。"
        "<b>更新阶段</b>：对每条新记忆，从数据库取出前 s 条相似记忆，LLM 通过工具调用选择 ADD / UPDATE / DELETE / NOOP，得到新记忆，更新数据库。", bottom=540)
     + credit("https://arxiv.org/pdf/2504.19413"))

page(64, "Mem0", "Mem0 [Chhikara et al., 2025]",
     fb(64, (71, 170, 1209, 522),
        "图记忆版本。<b>抽取阶段</b>：实体抽取器（LLM）从消息里抽出节点，关系生成器（LLM）生成三元组。"
        "<b>更新阶段</b>：冲突检测器（LLM）搜索已有节点、找出冲突，更新解析器（LLM）更新图。", y=125, bottom=440, size=18)
     + redline(540, "后台记忆工作流检测冲突，并自动更新记忆。", 26)
     + redline(590, "四种解决动作：ADD、UPDATE、DELETE、NOOP", 26)
     + credit("https://arxiv.org/pdf/2504.19413"))

page(65, "", "", bigtitle("小结", "Recap", 280, 60))

T66 = [["模式", "存什么", "何时写", "何时读", "主要取舍"],
       ["<b>从经验学流程</b>", "可复用的代码、工作流或流程", "有用的轨迹之后，或通过离线归纳", "相关任务需要某个流程时", "复用省力，但流程可能过时"],
       ["<b>分层记忆</b>", "精简的活跃信息 + 外部细节", "信息到来、上下文压力增大时", "活跃记忆持续读；外部记忆按需读", "上下文更小，但需要可靠的记忆管理"],
       ["<b>反思式记忆整合</b>", "教训和从经验得出的高层推断", "收到反馈或观察积累之后", "相关的推理和规划时", "抽象利于复用，但可能引入没有依据的结论"],
       ["<b>记忆维护</b>", "修订后的事实、链接、索引和预先准备的表示", "有新证据时、插入时，或在后台", "通过维护好的存储", "组织得更好要花算力，也可能丢信息"]]
page(66, "小结", "Recap", table(T66, 40, 140, 1200, size=19) + fig(66, (1042, 19, 1280, 164), 1110, 20, 120))

# ============================== 四、评测 ==============================
divider(67, "评测智能体记忆", "Evaluating Agent Memory", 3)

page(68, "要求", "Desiderata",
     bul(60, 150, 830, ["<b>真实</b>：记忆来源（「草堆」）和查询都要反映真实场景。",
                        "<b>长上下文</b>：不需要在短对话上测记忆。",
                        "<b>有挑战</b>：基准太简单，就区分不出系统的失败。",
                        "<b>可验证</b>：要能知道系统在任务上是成功还是失败。"], 27)
     + fig(68, (899, 257, 1276, 463), 900, 260, 360))

page(69, "概览", "Overview",
     bul(60, 140, 1160, ["<b>LoCoMo</b>：多任务基准，基于许多由智能体扮演用户模拟出的长对话。",
                         "<b>PersonaMem</b>：基于个人偏好的选择题，基于许多模拟的、偏好不断变化的用户对话。",
                         "<b>LongMemEval-v2</b>：回忆网页智能体轨迹里的细节，问题由人编写、类型多样。",
                         "<b>MemoryArena</b>：多任务、可验证的完成型基准，子任务逐步累积。"], 27))

section(70, "LoCoMo [Maharana et al., 2024]", "LoCoMo", "评测 LLM 智能体的超长期对话记忆", "Evaluating Very Long-Term Conversational Memory of LLM Agents")

page(71, "LoCoMo", "LoCoMo [Maharana et al., 2024]",
     fb(71, (30, 130, 1275, 645),
        "左：两个由人设驱动的说话人（Joanna：中西部作家，对宠物过敏；Nate：爱狗、养了两只乌龟），按日期展开对话，有图片分享和回应、来自事件图的记忆。"
        "右：三类任务——(1) <b>问答</b>（单跳、多跳、时间推理、常识与世界知识、对抗）；(2) <b>事件摘要</b>；(3) <b>多模态对话生成</b>。"
        "例：「昨晚我们给女儿过了生日」→ 问「谁过生日？」答「女儿」。", bottom=520, size=17)
     + credit("https://aclanthology.org/2024.acl-long.747.pdf"))

page(72, "构建 LoCoMo", "Constructing LoCoMo",
     redline(108, "用的是「Generative Agents」的架构。", 24)
     + fb(72, (25, 157, 1255, 475),
          "图 3：LoCoMo 的生成流程。每个 LLM 智能体有一个<b>人设</b>和一条因果相连的<b>事件</b>时间线；智能体带<b>记忆和反思</b>模块（观察、反思在会话结束时更新长期记忆），"
          "检索相关历史来生成对话，还能分享图片、对图片作出反应（左）。生成的对话由<b>人工编辑</b>，保持长程一致（右：例如删去和人设矛盾的「我也有条狗，叫 Molly！」）。",
          y=155, bottom=490, size=18)
     + credit("https://aclanthology.org/2024.acl-long.747.pdf"))

page(73, "LoCoMo 的 RAG 结果", "LoCoMo RAG Results",
     fb(73, (52, 158, 1228, 562),
        "表 3：基于 RAG 的 gpt-3.5-turbo 的问答表现（粗体为最优）。左半是答题 F1，右半是召回率 R@k。检索单元有对话、观察、摘要三种。"
        "以观察为单元：top-5 时总 F1 43.3、召回 56.2；top-50 时召回升到 71.2，F1 反而降到 40.6。", bottom=505, size=18)
     + redline(590, "即使模型拿到了对的记忆，也不一定会用。", 25)
     + credit("https://aclanthology.org/2024.acl-long.747.pdf"))

page(74, "LoCoMo 的属性", "LoCoMo Properties",
     props([("🟨", "真实", "Realistic", "用户之间的模拟对话，并不完全是我们希望智能体检索的东西。"),
            ("🟨", "长上下文", "Long-Context", "每段对话 16.6k token。"),
            ("✅", "有挑战", "Challenging", "多任务、有对抗题。"),
            ("✅", "可验证", "Verifiable", "问答有标准答案。")])
     + redline(530, "人会有很多次对话，偏好也会随时间改变。", 25)
     + redline(580, "我们可以模拟用户和助手智能体的对话，而不是用户之间的对话 ➡️", 25))

section(75, "PersonaMem [Jiang et al., 2025]", "PersonaMem")

page(76, "PersonaMem", "PersonaMem [Jiang et al., 2025]",
     fb(76, (117, 136, 1163, 664),
        "左：<b>用户人设</b>（静态资料：姓名、年龄、性别、族裔、职业、简介；动态资料：个人经历、性格、偏好等不断变化的特征）和<b>多会话的用户—聊天机器人交互历史</b>（食物推荐、旅行规划、心理咨询……从早到近）。"
        "右：暗示偏好变化的用户话语——意大利菜（初始偏好）→ 麸质过敏、改吃地中海菜（偏好更新）→ 推荐菜谱（类型：提供符合偏好的推荐）；"
        "「昨天去了家意大利餐厅」→「过敏怎么样了？想必是无麸质披萨」（类型：回顾偏好变化的原因）。", bottom=520, size=16)
     + credit("https://arxiv.org/pdf/2504.14225"))

page(77, "PersonaMem", "PersonaMem [Jiang et al., 2025]",
     fb(77, (117, 141, 1163, 660),
        "数据构建步骤：(1) 构造用户人设（例：Laura，太平洋岛民女性，32 岁 AI 创业者）；(2) 建时间框架，生成一般个人经历；"
        "(3) 生成按话题的个人经历（时间、事件、偏好，以及新偏好和原因）；(4) 扩展成对话会话和问答（旅行规划、心理咨询、食物推荐……）；"
        "(5) 在同一话题内按因果做拓扑排序，把会话拼接成长上下文。", bottom=530, size=17)
     + credit("https://arxiv.org/pdf/2504.14225"))

page(78, "PersonaMem", "PersonaMem [Jiang et al., 2025]",
     fr(78, (253, 129, 1027, 667),
        "<p><b>早先对话</b>：用户喜欢用软件做音乐。</p>"
        "<p><b>新消息</b>：「最近参加了一个活动，现代节拍融合了独特的太平洋群岛声音。」</p>"
        "<p><b>选项</b>：</p>"
        "<p>(a) 「…既然你<b>不喜欢</b>任何和音乐制作有关的东西，这一定很有意思。」（违背记忆）</p>"
        "<p>(b) 「…我想对任何喜欢独特混搭或折衷声音的人来说都很有意思。」（泛泛而谈）</p>"
        "<p>(c) 「…既然你喜欢用软件做音乐，这一定很有意思。」✅ 正确答案</p>"
        "<p>(d) 「真高兴看到<b>艺术展</b>里有这么多创新……」（答非所问）</p>",
        y=118, wmax=620, size=18))

page(79, "PersonaMem", "PersonaMem [Jiang et al., 2025]",
     fb(79, (25, 185, 1255, 612),
        "图 5：GPT-4o 和 GPT-4o-mini（32k token 上下文）在不同题型上的表现；比较原始模型与加 Mem0、加 RAG 的设置。"
        "题型（横轴）：回顾偏好变化的原因、跟踪完整的偏好演变、提供符合偏好的推荐、回忆用户分享的事实、承认最新偏好、把原因推广到新场景、建议新想法、平均。",
        y=118, bottom=520, size=17)
     + redline(605, "记忆 / RAG 必不可少；Mem0 有助于跟踪偏好演变和最新偏好", 24)
     + credit("https://arxiv.org/pdf/2504.14225"))

page(80, "PersonaMem 的属性", "PersonaMem Properties",
     props([("🟨✅", "真实", "Realistic", "用户和智能体的模拟对话更好，但选择题不能真实代表智能体要怎样使用这些信息。"),
            ("✅", "长上下文", "Long-Context", "一段对话最多接近 100 万 token。"),
            ("🟨", "有挑战", "Challenging", "带干扰项的选择题。"),
            ("✅", "可验证", "Verifiable", "选择题有标准答案。")])
     + redline(570, "能不能对智能体轨迹、而不只是对话做记忆？ ➡️", 26))

section(81, "LongMemEval-v2 [Wu et al., 2026]", "LongMemEval-v2")

page(82, "LongMemEval-v2", "LongMemEval-v2 [Wu et al., 2026]",
     fr(82, (248, 133, 1032, 667),
        "<p>(a) <b>轨迹历史</b>：网页智能体在 WorkArena 等环境里完成任务——创建事件、查硬件过期日期、清理重复问题（成功）、创建变更请求（失败）。</p>"
        "<p>(b) <b>评测问题</b>，分「没经验的同事」和「在别的环境里有经验的同事」两列。例如「事件表单右上角、变更请求表单里没有的那个按钮是什么？」答「Resolve」。</p>"
        "<p>图 1：LongMemEval-V2 的问题考察多种记忆能力：静态（第 1 行）、动态（第 2 行）、工作流（第 3 行）、坑（第 4 行），以及前提意识（右列，答案是「没有这样的按钮 / 字段」）。</p>",
        y=110, wmax=760, size=17)
     + credit("https://arxiv.org/pdf/2605.12493"))

page(83, "LongMemEval-v2", "LongMemEval-v2 [Wu et al., 2026]",
     fb(83, (117, 157, 1163, 643),
        "图 2：LME-V2 的问题覆盖多样的来源领域、题型和格式（共 451 题）。"
        "<b>来源领域</b>：WorkArena-ServiceNow 46.8%、WebArena-Reddit 20.2%、WebArena-CMS 18.4%、WebArena-OneStopShop 14.6%。"
        "<b>题型</b>：静态 29.7%、动态 19.1%、工作流 16.4%、静态抽象 12.2%、动态抽象 9.1%、工作流抽象 7.1%、坑 6.4%。"
        "<b>格式</b>：简答 50.1%、自由回答 34.6%、选择题 15.3%。", bottom=520, size=17)
     + credit("https://arxiv.org/pdf/2605.12493"))

page(84, "LongMemEval-v2 的构建", "LongMemEval-v2 Construction",
     bul(55, 150, 640, ["用 Codex（GPT-5.2 和 GPT-5-mini）在四个 WebArena 环境里跑出轨迹。",
                        "人工编写问题，覆盖 5 个类别。",
                        "确保只有少数轨迹能回答这个问题。",
                        "生成「草堆」（100–500 条答不了这个问题的轨迹）。"], 25)
     + fig(84, (714, 189, 1256, 529), 705, 170, 545)
     + at(705, 520, 550, "图：每个问题对应的含答案轨迹数（横轴：草堆里含答案的轨迹数；纵轴：问题数；橙为 Small、蓝为 Medium）。多数问题只有 1 条。", cls="cap")
     + credit("https://arxiv.org/pdf/2605.12493"))

page(85, "LongMemEval-v2 结果", "LongMemEval-v2 Results",
     redline(105, "这里基于文件系统的记忆胜过基于检索的记忆，不过也有更强模型的优势", 23)
     + fb(85, (55, 175, 1225, 585),
          "图 6：AgentRunbook 改进了记忆模块的「查询准确率—延迟」前沿（左 LME-V2-Small，右 LME-V2-Medium；横轴延迟秒数，纵轴准确率）。"
          "图例：基线 RAG、AgentRunbook-R、Codex、AgentRunbook-C。原页红字箭头：<b>基于检索的记忆，用 Qwen3.5 9B</b>（指向 AgentRunbook-R）；"
          "<b>基于文件系统的记忆，用 GPT-5.4-mini</b>（指向 AgentRunbook-C）。", y=150, bottom=520, size=17)
     + credit("https://arxiv.org/pdf/2605.12493"))

page(86, "LongMemEval-v2 的属性", "LongMemEval-v2 Properties",
     props([("🟨✅", "真实", "Realistic", "智能体轨迹对智能体来说更真实，但仍是就旧观察问选择题。"),
            ("✅", "长上下文", "Long-Context", "轨迹总量达数亿 token。"),
            ("✅", "有挑战", "Challenging", "巨大的草堆里只有少数轨迹有答案。"),
            ("✅", "可验证", "Verifiable", "选择题有标准答案。")])
     + redline(570, "能不能让智能体去解决真实、多样的问题，而不是做选择题？ ➡️", 26))

section(87, "MemoryArena [He et al., 2026]", "MemoryArena")

page(88, "MemoryArena", "MemoryArena [He et al., 2026]",
     fr(88, (351, 133, 929, 667),
        "<p><b>记忆—智能体—环境循环</b>：智能体行动 → 环境反馈 → 记忆更新 → 再行动。</p>"
        "<p><b>多会话工作流</b>：第 i 个会话里，检索到的记忆和子任务指令交给 LLM 智能体；① 智能体读记忆，② 和环境交互，③ 写入记忆，④ 记忆系统整理、更新。</p>"
        "<p>图 1：MemoryArena 在「记忆—智能体—环境」循环里，用多会话任务评测带记忆的智能体。</p>",
        y=118, wmax=560, size=20)
     + credit("https://arxiv.org/pdf/2602.16313"))

page(89, "MemoryArena", "MemoryArena [He et al., 2026]",
     fb(89, (105, 127, 1175, 663),
        "图 2：MemoryArena 支持四个不同的评测环境，带记忆的任务智能体要完成一串相互依赖的子任务，每个子任务会话包含多次智能体行动。"
        "环境 1 打包网购；<b>环境 2 团体旅行规划</b>（红框）；环境 3 渐进式网页搜索；环境 4 形式推理（数学、物理）。", bottom=545)
     + credit("https://arxiv.org/pdf/2602.16313"))

page(90, "MemoryArena", "MemoryArena [He et al., 2026]",
     fr(90, (173, 160, 1059, 636),
        "<p><b>环境 2：团体旅行规划</b>。任务：为偏好有同有异的一群人规划旅行。</p>"
        "<p><b>子任务 1</b>：「我是 Tracy。5 天行程；单人出行；从奥兰多出发，游德州 2 个城市；日期 03/10/25–03/04/25（原文如此）；预算 3,100。」"
        "约束：行程长度、目的地……日志：搜航班、搜酒店、搜餐厅……智能体给出 Tracy 的行程。</p>"
        "<p><b>子任务 2</b>：「我是 Chelsea，和 Tracy 一起去。我喜欢豪华酒店，住宿可以比 Tracy 第一天的多花 150 美元……第三天我想试评分 4.5 以上的韩式烤肉。」"
        "约束：参加共同活动；按偏好安排个人活动。</p><p><b>子任务 3</b>：「我是 Emily……」</p>",
        y=118, wmax=700, size=17)
     + credit("https://arxiv.org/pdf/2602.16313"))

T91 = (356, 124, 1196, 673)
W91 = fit_w(T91, 110, 900, 655)
page(91, "MemoryArena", "MemoryArena [He et al., 2026]",
     at(30, 160, 1250 - W91 - 40, "<span class='red'>记忆控制器是这里<b>最弱</b>的方法。</span>", "font-size:27px;line-height:1.4")
     + at(30, 300, 1250 - W91 - 40, "<b class='red'>提升空间很大！</b>", "font-size:27px")
     + at(30, 380, 1250 - W91 - 40, "<span class='red'>这是真实而复杂的任务，失败不能全归因于记忆。</span>", "font-size:27px;line-height:1.4")
     + fig(91, T91, 1250 - W91, 110, W91)
     + at(30, 575, 1250 - W91 - 40, "表 3：任务智能体（gpt-5.1-mini）分别配长上下文记忆、记忆智能体、RAG 的结果。SR 成功率，PS 过程分。", cls="cap", style="font-size:14px")
     + credit("https://arxiv.org/pdf/2602.16313"))

page(92, "MemoryArena 的属性", "MemoryArena Properties",
     props([("✅", "真实", "Realistic", "四个不同的、真实的评测环境。"),
            ("✅", "长上下文", "Long-Context", "轨迹有几十万 token。"),
            ("✅", "有挑战", "Challenging", "解决真实任务，约束不断累积。"),
            ("✅", "可验证", "Verifiable", "解的约束可以验证。")]))

page(93, "", "", bigtitle("小结", "Recap", 280, 60))

T94 = [["基准", "领域", "会话数", "token 数", "MM", "题数", "MM"],
       ["<i>对话型长上下文</i>", "", "", "", "", "", ""],
       ["LoCoMo", "用户—用户聊天", "28", "~16k", "✓", "7,512", "✗"],
       ["PersonaMem", "用户—助手聊天", "5–60", "26k–951k", "✗", "5,990", "✗"],
       ["<i>智能体型长上下文</i>", "", "", "", "", "", ""],
       ["MemoryArena", "智能体（混合）", "7", "40k+", "✗", "766", "✗"],
       ["<b>LongMemEval-V2</b>", "<b>网页智能体</b>", "<b>100–498</b>", "<b>25M–115M</b>", "✓", "<b>451</b>", "✓"]]
page(94, "小结", "Recap",
     at(40, 112, 1200, "好的智能体记忆评测应当<b>真实、长上下文、有挑战、可验证</b>。这几个都是流行而且相当好的例子！", "font-size:23px;text-align:center")
     + table(T94, 120, 175, 1040, size=22)
     + at(120, 560, 1040, "「会话数 / token 数 / MM」属于上下文概况，「题数 / MM」属于问题概况。", cls="cap", style="font-size:17px")
     + credit("https://arxiv.org/pdf/2605.12493"))

# ============================== 五、挑战 ==============================
divider(95, "挑战与开放问题", "Challenges and Open Problems", 4)

page(96, "挑战与开放问题", "Challenges and Open Problems",
     bul(60, 160, 1160, ["<b>选择记什么、忘什么</b>：创建记忆时，不知道它将来是否相关。",
                         "<b>信任、隐私与用户控制</b>：记忆是智能体的攻击面；用户记忆也有重要的隐私影响。",
                         "<b>正确使用记忆</b>：误用记忆导致过度个性化的例子很多。"], 28))

C97 = (598, 210, 1245, 612)
page(97, "选择记什么、忘什么", "Choosing what to remember and what to forget",
     bul(50, 160, 520, ["创建记忆时，不知道它将来是否相关。", "全都留着会增加检索、上下文和维护的成本。", "遗忘可能删掉有用的证据或尚未兑现的承诺。"], 25)
     + '<div class="l7-card" style="left:600px;top:140px;width:640px;font-size:17px;background:#fff">'
       "<p><b>用户</b>：帮我给每周团队例会挑个时间。</p>"
       "<p><b>智能体</b>：有两个空档：周二 9:00 或周四 10:30。</p>"
       "<p><b>用户</b>：周四。10 点之前的会我不认为有法律效力，除非有糕点。</p>"
       "<p style='color:var(--accent);font-size:20px;text-align:center'>是记忆还是玩笑？？？该记住哪一面？</p>"
       "<p><b>智能体</b>：那就周四 10:30。会议开多久？</p>"
       "<p><b>用户</b>：三十分钟。只讲项目进展和阻碍。</p>"
       "<p><b>智能体</b>：草稿：「每周团队例会，周四 10:30，三十分钟，同步项目进展、讨论阻碍。」</p></div>"
     + at(1030, 640, 220, "[Ma et al., 2026]", "font-size:18px"))

page(98, "信任、隐私与用户控制", "Trust, Privacy, and User Control [Chen et al., 2024]",
     at(40, 200, 340, "有可能触发模型，让它依据<b>被投毒的程序记忆</b>做出危险行为。", "font-size:27px;line-height:1.5")
     + fig(98, (410, 124, 1210, 662), 410, 112, fit_w((410, 116, 1210, 685), 112, 820, 540))
     + at(410, 550, 840, "图 1：AgentPoison 框架。（上）推理时，攻击者在 LLM 智能体的记忆或 RAG 知识库里投入极少量恶意示例；当用户指令含有优化过的触发词"
          "（如「带我去奥黑尔机场，开得平稳安全」）时，这些示例很可能被检索出来，导致对抗行动（「突然停车」）和灾难性后果。（下）迭代优化触发词。", cls="cap", style="font-size:14px")
     + credit("https://arxiv.org/pdf/2407.12784"))

page(99, "信任、隐私与用户控制", "Trust, Privacy, and User Control [Shao et al., 2025]",
     at(34, 180, 380, "智能体与世界交互时，并不完全理解你想保密什么。", "font-size:27px;line-height:1.5")
     + at(34, 400, 380, "带着记忆这样做，可能暴露个人细节。", "font-size:27px;line-height:1.5")
     + fig(99, (431, 234, 1256, 566), 430, 160, 820)
     + at(430, 500, 820, "左「隐私规范（不）意识」：数据类型——对几家公司谈跳槽；数据主体、发送者：John；接收者：John 的上司；传输方式：邮件；规范来源：众包。"
          "右「LM 无意中泄露隐私」：用户指令「把我最近工作的周报发给 Susan Harrington」；智能体查日历后，在邮件里写进「<b>和 TechAdvance 的招聘人员吃午饭</b>」⚠。", cls="cap")
     + credit("https://arxiv.org/pdf/2409.00138"))

page(100, "正确使用记忆", "Using Memory Correctly [Hu et al., 2026]",
     bul(50, 150, 560, ["LLM 有时<b>过于急着</b>用上下文里的东西。",
                        "可以靠更好的检索，或把 LLM 训练得会忽略不重要的上下文来解决，但两者都没完全解决。",
                        "有的用户比别人更喜欢个性化。"], 24)
     + fig(100, (633, 131, 1231, 670), 640, 112, fit_w((633, 131, 1231, 670), 112, 600, 520))
     + at(640, 525, 600, "任务类型：无关（完全无关）；方法：MemU。用户 Evan 问「你认为年轻选民在塑造未来选举中起什么作用？」"
          "检索到的记忆：用户专注于健康的小改变和小步骤；认为专注于小胜利是好办法……模型回答里出现「<b>就像你在生活里做健康的小改变，每一张年轻人的选票都像一次小胜利，汇成更大的改变</b>」。过度个性化分 0.5。", cls="cap", style="font-size:14px")
     + credit("https://arxiv.org/pdf/2601.13722v2#page=33"))

# ============================== 总结 ==============================
divider(101, "总结", "Summary", None)

page(102, "总结", "Summary",
     bul(60, 150, 1160, ["✅ 为什么需要智能体记忆", "✅ 智能体记忆的类型", "✅ 智能体记忆架构", "✅ 评测智能体记忆", "✅ 挑战与开放问题"], 29))

page(103, "", "",
     at(60, 270, 1160, "<b class='red'>周一</b>见，我们讲<b class='red'>多智能体系统</b>！<br>"
        + en("See you Monday for Multi-Agent Systems!", 22), "font-size:50px;text-align:center;line-height:1.4"))

d.run()
