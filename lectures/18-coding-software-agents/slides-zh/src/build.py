"""CS329Z Lecture 18（Coding & Software Agents，讲者 John Yang）中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 18 · 编程与软件智能体")

BOTTOM = 640  # 图片底边不超过这里（下面是来源行和左下角译制标记）
TOP = 190     # 副标题下面，正文从这里开始
RED = "#9b1c1c"
GREEN = "#2e7d32"
BLUE = "#1f5fbf"

# 本讲自己的样式：类名加前缀 l18-，不和共享库的绝对定位类重名
CSS = """
.l18-tab { position:absolute; border-collapse:collapse; }
.l18-tab th, .l18-tab td { border:1px solid #bbb; padding:6px 12px; font-size:18px; line-height:1.35; text-align:left; vertical-align:middle; }
.l18-tab th { background:#f3f3f3; }
.l18-sub { position:absolute; font-size:23px; line-height:1.5; color:#555; }
.l18-sub b { color:#333; }
.l18-frame { position:absolute; border:2px solid #222; padding:12px 18px; font-size:23px; line-height:1.55; color:#333; }
.l18-div { position:absolute; left:60px; width:1160px; text-align:center; }
.l18-code { position:absolute; background:#f7f7f7; border:1px solid #ccc; color:#222; padding:10px 14px; border-radius:6px;
            font-family:"SF Mono", Menlo, Consolas, monospace; font-size:14px; line-height:1.5; white-space:pre; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


def SUB(t, y=112, w=1170):
    return f'<div class="l18-sub" style="left:56px;top:{y}px;width:{w}px">{t}</div>'


def frame(x, y, w, html, style=""):
    return f'<div class="l18-frame" style="left:{x}px;top:{y}px;width:{w}px;{style}">{html}</div>'


def fig(n, r, x, y, w):
    return d.fig(n, r, x, y, w)


def wipe(r, x, y, w, rect=(40, 650, 400, 710)):
    """把裁图里落进原页脚区域的部分盖成白色。"""
    k = w / (r[2] - r[0])
    x0, y0 = max(rect[0], r[0]), max(rect[1], r[1])
    x1, y1 = min(rect[2], r[2]), min(rect[3], r[3])
    if x0 >= x1 or y0 >= y1:
        return ""
    return (f'<div style="position:absolute;background:#fff;left:{x + int((x0 - r[0]) * k)}px;top:{y + int((y0 - r[1]) * k)}px;'
            f'width:{int((x1 - x0) * k) + 2}px;height:{int((y1 - y0) * k) + 2}px"></div>')


def figw(n, r, x, y, w):
    return fig(n, r, x, y, w) + wipe(r, x, y, w)


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=TOP, wmax=760, x=40, size=17, gap=30, bottom=BOTTOM):
    """左图右注。"""
    w = fit_w(bx, y, wmax, bottom)
    nx = x + w + gap
    return fig(n, bx, x, y, w) + at(nx, y, 1240 - nx, notes, f"font-size:{size}px")


def fb(n, bx, notes, y=TOP, bottom=500, wmax=1180, size=17, gap=14):
    """上图下注。"""
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    w = fit_w(bx, y, wmax, bottom)
    h = int(w * bh / bw)
    return fig(n, bx, (1280 - w) // 2, y, w) + at(60, y + h + gap, 1160, notes, f"font-size:{size}px")


def table(rows, x, y, w, size=18, widths=None, cell_style=None):
    h = f'<table class="l18-tab" style="left:{x}px;top:{y}px;width:{w}px">'
    for i, r in enumerate(rows):
        tag = "th" if i == 0 else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            ex = cell_style(i, j) if cell_style else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{ex}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


def cite(t):
    return src_line("来源：" + t)


def divider(n, zh, en_text, sub="", sub_en="", y=300):
    """分节页：页中央一行大标题。"""
    h = f'<div class="l18-div" style="top:{y}px;font-size:50px;font-weight:500">{zh}</div>'
    h += f'<div class="l18-div" style="top:{y + 75}px">{en(en_text, 24)}</div>'
    if sub:
        h += f'<div class="l18-div" style="top:{y + 125}px;font-size:24px;color:#555">{sub}</div>'
        if sub_en:
            h += f'<div class="l18-div" style="top:{y + 165}px">{en(sub_en, 17)}</div>'
    page(n, "", "", h)


DEF = "智能体写代码，再通过命令行拿到代码执行的标准输出。代码也可能改变环境状态。然后重复！"
DEF_EN = "An agent writes code, then receives the standard output from executing the code via the CLI. The code could also change the environment state. Then repeat!"
WHAT = ("什么是编程智能体？", "What’s a Coding Agent?")
MTC = ("会写代码的机器", "Machines that Code")
NEURAL = "到 2020 年前后，已有不少工作把早期语言模型（BERT、ELMo）的组件，如训练和评测方法，搬到编程上。"
OBS1 = ("（1）代码像不像，其实不重要……", "(1) Code similarity doesn’t really matter…")
OBS2 = ("（2）写代码是交互的", "(2) Coding is interactive.")
OBS3 = ("（3）真实的编程任务难得多", "(3) Real coding tasks are way harder")
REACT_SUB = "与其让模型直接生成答案，不如用 <b>ReAct</b> 范式，给模型一个<b>终端环境</b>去改进答案。"
ISSUE_SUB = "能不能把这些 issue-PR 对变成编程任务？"
AG = ("智能体", "Agents")
EV2 = ("评测（二）", "Evaluation Pt. 2")

# ============================== 开场 ==============================
page(1, "", "",
     at(60, 150, 1160, "CS 329Z：AI 智能体工程 " + en("Engineering AI Agents", 22), "font-size:36px;text-align:center")
     + at(60, 225, 1160, "编程与软件智能体<br>" + en("Coding &amp; Software Agents", 30),
          f"font-size:64px;font-weight:800;color:{RED};text-align:center;line-height:1.35")
     + at(60, 430, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center")
     + at(60, 495, 1160, "2026-11-30 · 第 18 讲 Coding &amp; Software Agents（本讲由 John Yang 主讲）", "font-size:20px;color:#666;text-align:center"))

AGENDA = [("什么是编程 / SWE 智能体？", "What’s a coding/SWE-agent?", 5),
          ("会写代码的机器：简史", "Machines that Code: A Brief History", 10),
          ("会写代码的大模型：评测（一）", "LMs that Code: Evaluation Pt. 1", 30),
          ("会写代码的大模型：智能体", "LMs that Code: Agents", 30),
          ("会写代码的大模型：评测（二）", "LMs that Code: Evaluation Pt. 2", 5)]
page(2, "路线图", "Roadmap",
     at(56, 112, 800, f"<b style='color:{RED}'>编程与软件智能体</b> " + en("Coding &amp; Software Agents", 18), "font-size:26px")
     + zh_slides.agenda(AGENDA, top=170, gap=10, size=25)
     + frame(56, 470, 1150, "<b>一句话：</b>本讲先在研究语境下把「编程智能体」定义清楚，再讲<b>评测和智能体设计怎样共同演化</b>，"
             "一路走到今天基于大模型的编程系统。<br>" + en("tl;dr: This lecture formalizes what “coding agent” means in a research context, then walks through the co-evolution of evaluation and agent design that has led to modern day LM-based coding systems.", 16)))

divider(3, "什么是编程智能体？", "What’s a Coding Agent?")

page(4, *WHAT,
     SUB("<b>到处都是编程智能体的广告牌！</b>OpenHands、Claude Code、Codex、Cursor、Devin、Factory、Muse Code、Antigravity、GitHub Copilot、xAI Grok Code 🫠")
     + fig(4, (0, 258, 1247, 640), 100, 200, 1080)
     + at(60, 610, 1160, "照片：旧金山一带的广告牌，如 Devin「It’s time to be ambitious」、Claude「Question your questions」、Factory「Agents write code. Droids ship software.」、Muse「Muse gets it done」。",
          "font-size:15px;color:#555;background:#fff"))

page(5, *WHAT,
     SUB("回顾 <b>ReAct</b>（Yao 等 2023）：几讲之前讨论过的、最重要的智能体设计模式之一。")
     + fr(5, (227, 252, 1053, 637),
          "<b>例子</b>（HotpotQA）<br>问题：除了 Apple Remote，还有什么设备能控制 Apple Remote 最初设计要交互的那个程序？<br><br>"
          "<b>思考 1：</b>要先搜 Apple Remote，找到它原本控制的程序。<br><b>动作 1：</b><code>Search[Apple Remote]</code><br>"
          "<b>观察 1：</b>……原本用来控制 Front Row 媒体中心程序……<br><br>"
          "<b>思考 2–3：</b>再搜 Front Row；没找到就改搜 Front Row (software)。<br><br>"
          "<b>思考 4：</b>Front Row 可以用 Apple Remote 或<b>键盘功能键</b>控制。<br><b>动作 4：</b><code>Finish[keyboard function keys]</code> ✓",
          y=185, wmax=700, size=16))

page(6, *WHAT,
     SUB("<b>ReAct</b> 提出了一种提示范式，让大模型通过「动作-观察」循环和环境交互，变得有用。")
     + fig(6, (341, 248, 939, 639), 120, 200, 560)
     + at(740, 240, 480, "<b>语言智能体</b> " + en("Language Agent", 15) + "<br>向环境发出<b>动作</b> " + en("Actions", 15)
          + "<br><br><b>环境</b> " + en("Environment", 15) + "<br>返回<b>观察</b> " + en("Observations", 15)
          + "<br><br>循环往复。ReAct 只是概念框架，<b>不规定</b>环境、动作、观察具体是什么。", "font-size:21px;line-height:1.6")
     + cite("CoALA [Sumers et al., 2023]"))

page(7, *WHAT,
     SUB("我们把「<b>编程智能体</b>」正式定义为 ReAct 的一个具体实例：<b>环境</b>是<b>终端</b>，<b>动作空间</b>是 <b>bash 代码</b>。")
     + fb(7, (44, 275, 1236, 603),
          "图 1：SWE-agent 是一个大模型通过<b>智能体-计算机接口</b>（ACI）和计算机交互的系统。ACI 包括智能体使用的命令（<b>模型友好的命令</b>：浏览仓库、搜索文件、查看文件、编辑行）"
          "和计算机反馈的格式（<b>模型友好的环境反馈</b>）；计算机一侧是终端和文件系统（sklearn/、examples/、README.rst）。",
          y=200, bottom=520)
     + cite("[Yang et al., 2024]"))

page(8, *WHAT,
     SUB("我们用<b>能在终端里完成的任务</b>来评测编程智能体，比如修一个 GitHub issue，或者从零写一个代码库（vibecoding）。")
     + fb(8, (161, 273, 1119, 609),
          "图 1：SWE-bench 的任务实例来自真实的 Python 仓库：把 GitHub issue 和解决它的、已合并的 PR 连起来。"
          "给模型 issue 文本和代码库快照，模型生成补丁，再用真实的测试来评测（表中 ✗→✓ 是修复前失败、修复后通过的测试）。",
          y=200, bottom=530)
     + cite("[Jimenez et al., 2023]"))


def prog_step(n, box, notes):
    page(n, *WHAT,
         SUB(DEF) + fr(n, box, notes, y=195, wmax=820, size=17) + cite("ProgramBench [Yang 2026]"))


prog_step(9, (200, 273, 1080, 618),
          "<b>第 1 步</b>（00:00:00，$0.02）<br>「我先看看工作区。」<br><code>$ ls -la</code><br><br>"
          "<b>输出：</b>有 <code>.git</code>、<code>LICENSE</code>、<code>README.md</code>、<code>assets/</code>，"
          "还有一个属于 root、只有执行权限的 <code>executable</code>。<br><br>"
          "ProgramBench：给模型一个目标可执行文件，要它写出行为相同的代码库。")
prog_step(10, (129, 264, 1151, 609),
          "<b>第 2 步</b>（00:00:02，$0.01）<br><code>$ cat README.md; ls -la assets; head -30 LICENSE</code><br><br>"
          "<b>输出：</b><code>zip-password-finder</code> 是找出加密 ZIP 文件密码的工具。<br>功能：<br>"
          "• 支持 ZipCrypto 和 AES 加密的 ZIP<br>• 字典攻击（每行一个候选密码）<br>• 暴力破解，可配置字符集和密码长度<br>• 多线程加速")
prog_step(11, (205, 252, 1075, 622),
          "<b>第 3 步</b>（00:00:04，$0.02）<br><code>$ ./executable --help; echo \"RC=$?\"; …; ./executable -V; …</code><br><br>"
          "<b>输出：</b>「找出加密 ZIP 文件的密码」<br>用法：<code>executable [OPTIONS] --inputFile &lt;inputFile&gt;</code><br><br>"
          "选项：输入文件、线程数、密码字典、字符集、字符集文件、最短密码长度……<br><br>开始调用可执行文件、试不同参数，摸清它的行为。")

# ============================== 一、简史 ==============================
divider(12, "会写代码的机器：简史", "Machines that Code: A Brief History",
        "或者说：「AI 编程还不叫 AI 编程的时候」", "or, “AI coding before it was called AI coding”")

page(13, *MTC,
     SUB("编程系统从<b>符号</b>合成演进到<b>神经</b>代码生成。")
     + fig(13, (110, 207, 1170, 644), 40, 175, 800)
     + at(870, 180, 380, "<b>纵轴：规约的四种形式</b><br>"
          f"<b style='color:#7b3f8c'>自然语言</b>：你说要「什么」<br>"
          f"<b style='color:{GREEN}'>例子和测试</b>：你示范要「什么」<br>"
          f"<b style='color:{BLUE}'>形式规约</b>：你证明要「什么」<br>"
          "<b>代码</b>：你写「怎么做」<br><br>"
          "<b>横轴：</b>1960–2020<br><br>"
          "代表工作：FORTRAN（Backus）；Green、Waldinger &amp; Lee、Manna &amp; Waldinger、KIDS、Sketch；"
          "Summers（从 I/O 生成 LISP）、遗传编程（Koza）、GenProg（修复）、FlashFill、DeepCoder / RobustFill；"
          "「代码是自然的」（Hindle 等 2012）、Hearthstone、Spider、CoNaLa、APPS，最后是 <b style='color:#c00000'>HumanEval（2021）</b>。",
          "font-size:16px;line-height:1.55"))

page(14, *MTC,
     SUB("［1950 年代］<b>编译器</b>常被看作第一种会写代码的机器：你用高级语言写程序，机器替你写出汇编。")
     + fig(14, (61, 267, 467, 606), 60, 200, 400)
     + fig(14, (824, 267, 1190, 693), 860, 190, 340)
     + at(480, 330, 360, "「自动编程」<br>" + en("“Automatic Programming”", 17) + "<br>Fortran → 汇编<br><span style='font-size:40px'>⟶</span>",
          "font-size:26px;text-align:center;line-height:1.5")
     + at(60, 545, 400, "左：一个简单计算器的 Fortran 程序（问候用户、读两个数、求和、打印）", "font-size:15px;color:#555")
     + at(480, 580, 360, "右：编译出的汇编（.data / .bss / .text 段，调用 printf、scanf）", "font-size:15px;color:#555;text-align:center"))

page(15, *MTC,
     SUB("［1960 年代］<b>程序合成</b>是编程语言（PL）的一个分支，最早尝试从规约自动生成程序。")
     + fig(15, (216, 249, 1064, 656), 40, 190, 660)
     + table([["", "演绎式 Deductive", "归纳式 Inductive"],
              ["输入", "形式规约", "输入输出例子"],
              ["做法", "用定理证明或逐步求精推导", "搜索一个满足所有例子的程序"],
              ["优点", "构造即正确", "例子容易给"],
              ["缺点", "规约很难写", "可能过拟合这些例子"]],
             725, 210, 520, 17, widths=[16, 42, 42])
     + at(725, 470, 520, "两条路得到同一个程序：<code>def f(xs): return xs[::-1]</code>（反转列表）。<br>"
          "演绎式代表：Green ’69、Manna &amp; Waldinger ’80、KIDS ’90<br>归纳式代表：Summers ’77、FlashFill ’11、DeepCoder ’17", "font-size:16px"))

IND = "<b>归纳合成</b>提出了「从例子编程」：给一堆输入 / 输出对，生成一个程序（建模成在搜索空间里找）。"
page(16, *MTC,
     SUB(IND)
     + fig(16, (44, 263, 709, 620), 40, 200, 620)
     + fig(16, (730, 282, 1236, 601), 700, 210, 500)
     + at(40, 545, 1180, "左：Summers《A Methodology for LISP Program Construction from Examples》（IBM）。摘要：自动编程系统 THESYS 从一组例子构造递归 LISP 程序，"
          "步骤是（1）推出每个例子对应的计算，（2）推出控制流谓词，（3）以递推关系的形式推出等价的程序规约。右：论文里的推导树。", "font-size:16px"))

page(17, *MTC,
     SUB(IND)
     + fr(17, (265, 267, 1015, 628),
          "Weimer、Nguyen、Le Goues、Forrest《Automatically Finding Patches Using Genetic Programming》<br><br>"
          "<b>摘要大意：</b>自动修复程序一直是软件工程的老目标，调试仍主要靠人。"
          "这篇提出一种全自动的方法，在现成的遗留程序上定位并修复 bug，不需要形式规约、程序注释或特殊的编码习惯。"
          "输入是程序、一组表示正确行为的通过测试，和一个能暴露缺陷的失败测试；用<b>遗传编程</b>演化程序变体，直到找到既保留原有功能、又避开缺陷的版本。",
          y=200, wmax=720, size=17))

page(18, *MTC,
     SUB(IND)
     + fig(18, (238, 264, 1042, 625), 40, 200, 760)
     + at(830, 210, 410, "<b>目标：</b>找一个程序拟合例子<br><code>1 → 2　2 → 5　3 → 10</code><br><br>"
          "<b>父代 1：</b><code>x·x + x</code>　只对 1 个（2 ✓、6 ✗、12 ✗）<br>"
          "<b>父代 2：</b><code>x + 1</code>　只对 1 个（2 ✓、3 ✗、4 ✗）<br><br>"
          "<span style='color:#c77700'>交换高亮的部分</span> →<br><b>子代：</b><code>x·x + 1</code>　3 个全对（2 ✓、5 ✓、10 ✓）<br><br>"
          "流程：给每个程序打分 → 留下最好的 → 交换片段、微调 → 重复", "font-size:18px;line-height:1.6"))

page(19, *MTC,
     SUB("［1980 年代］<b>演绎合成</b>输入形式规约（如约束、不变量），然后通过证明或保持正确性的改写一步步推出程序，所以<b>构造出来就是对的</b>。", w=1170)
     + figw(19, (326, 296, 954, 710), 40, 230, 600)
     + at(680, 250, 560, "Zohar Manna（斯坦福、魏茨曼研究所）、Richard Waldinger（SRI）<br>《A Deductive Approach to Program Synthesis》<br><br>"
          "<b>摘要大意：</b>程序合成是从给定规约系统地推导出程序。演绎方法把程序合成看作<b>定理证明</b>任务，"
          "用一种把变换规则、合一和数学归纳结合在一起的定理证明方法，来构造递归程序。", "font-size:18px;line-height:1.6"))

page(20, *MTC,
     SUB("［2010 年代］研究者开始把<b>自然语言</b>当作规约的格式。有论文讨论编程语言和自然语言其实没那么不同。")
     + figw(20, (130, 234, 1150, 710), 40, 200, 600)
     + at(680, 210, 560, "Hindle、Barr、Su、Gabel、Devanbu<br>《On the Naturalness of Software》<br><br>"
          "<b>摘要大意：</b>英语这样的自然语言丰富而强大，但日常话语其实简单、重复、可预测，所以能用统计方法很好地建模，"
          "这正是语音识别、机器翻译等成功的原因。作者推测<b>大部分软件也是「自然的」</b>：同样由人写成，同样重复、可预测，可以用统计语言模型来建模，帮助软件工程师。"
          "他们用 n-gram 模型给出证据：代码非常重复，甚至比自然语言更重复；并据此做了一个简单的 Java 代码补全引擎，已经比 Eclipse 自带的补全好。",
          "font-size:16px;line-height:1.6"))

page(21, *MTC,
     SUB("越来越多方法变成了神经网络。我们训练模型既<b>像程序一样运行</b>（「程序归纳」），也<b>写程序</b>（「程序合成」）。")
     + fig(21, (113, 260, 690, 640), 40, 200, 600)
     + fig(21, (702, 260, 1165, 703), 680, 200, 440)
     + at(40, 585, 620, "左：DeepCoder（Balog 等，剑桥 / 微软研究院）：训练神经网络从输入输出例子预测程序的性质，用来指导搜索，比不用模型的基线快一个数量级。",
          "font-size:15px;background:#fff")
     + at(680, 640, 560, "右：Neural Programmer-Interpreters（Reed、de Freitas，DeepMind）：学会表示并执行程序的循环神经网络。", "font-size:15px;background:#fff"))

page(22, *MTC,
     SUB(NEURAL)
     + fig(22, (199, 252, 1081, 648), 40, 195, 760)
     + at(830, 200, 410, "<b>图 1：</b>一段代码和模型预测的标签。这段 Java 函数把数组反转，模型预测函数名：<br>"
          "<code>reverseArray</code> 77.34%<br><code>reverse</code> 18.18%<br><code>subArray</code> 1.45%<br><code>copyArray</code> 0.74%<br><br>"
          "<b>表 1：</b>方法名之间的语义相似，如 <code>size</code> ≈ <code>getSize, length, getCount</code>；<code>done</code> ≈ <code>end, stop, terminate</code>。<br><br>"
          "思路来自 word2vec：把代码变成向量。", "font-size:17px;line-height:1.6")
     + cite("code2vec (Alon et al. 2018)"))

page(23, *MTC,
     SUB(NEURAL)
     + fig(23, (142, 273, 1138, 618), 40, 200, 780)
     + at(850, 205, 390, "<b>表 1：</b>NL2Bash 里自然语言描述和对应的 shell 命令。<br><br>"
          "• 在当前目录树里找出包含 TODO 的 .java 文件，打印文件名<br>"
          "• 显示当前目录及子目录里最大的 5 个文件<br>"
          "• 在系统里找出所有 jpg 图片，打包成 images.tar<br><br>"
          "每条描述有多种正确写法。当时还是 seq2seq：模型直接生成命令，用文本匹配打分，不在环境里试错。", "font-size:17px;line-height:1.6")
     + cite("NL2Bash (Lin et al. 2018)"))

page(24, *MTC,
     SUB(NEURAL)
     + fig(24, (43, 273, 510, 618), 40, 200, 420)
     + fig(24, (510, 287, 1237, 603), 490, 210, 750)
     + at(40, 520, 420, "图 1：一个 NL-PL 对的例子。自然语言（红色）是函数文档的第一段（黑色虚线框）。", "font-size:15px;background:#fff")
     + at(490, 560, 750, "右：预训练任务「替换词检测」。NL 生成器和代码生成器分别把 [MASK] 位置采样替换掉，判别器判断每个位置是原词（original）还是被替换的（replaced）。",
          "font-size:15px")
     + cite("CodeBERT (Feng et al. 2020)"))

page(25, *MTC,
     SUB(NEURAL)
     + fb(25, (203, 252, 1077, 634),
          "图 1：CodeBLEU 是给代码合成评测用的、加权了语法和语义的 BLEU，由四部分组成：<br>"
          "<b>CodeBLEU = α·n-gram 匹配（原 BLEU）+ β·加权 n-gram 匹配 + γ·语法 AST 匹配 + δ·语义数据流匹配</b><br>"
          "三幅小图分别比较机器翻译结果和人工参考的：加权 n-gram、语法树（AST）、数据流。",
          y=190, bottom=510)
     + cite("CodeBLEU (Ren et al. 2020)"))

# ============================== 二、评测（一） ==============================
divider(26, "会写代码的大模型：评测（一）", "LMs that Code: Evaluation Pt. 1", y=280)

page(27, "评测（一）", "Evaluation Pt. 1",
     at(56, 108, 800, "到这时……", "font-size:24px;color:#555")
     + bul(56, 160, 1170, [("我们已经有能建模、能生成程序的神经方法。",
                            ["<u>code2vec、CodeBERT</u>：把代码和查询变成向量。", "<u>CodeXGLUE、CodeT5、PLBART</u>：自然语言到代码。"]),
                           ("生成式方法一般用（输出，参考）程序的<b>文本相似度</b>来评测。",
                            ["<u>CodeBLEU</u>：为代码语义校准过的 BLEU。"])], 25)
     + frame(56, 460, 1150, "接下来是一连串很快的观察，它们把评测从「简单程序的<b>语义相似度</b>」转向「在 GitHub 仓库上<b>按执行结果</b>评测」。<br>"
             + en("Coming up, a rapid sequence of observations that shift evaluation from semantic similarity of simple programs to execution-based evaluation of GitHub repositories.", 16)))

divider(28, "<b>观察一：</b>代码像不像，其实不重要……", "Observation 1: Code similarity doesn’t really matter…")

page(29, *OBS1,
     SUB("你可以写出看起来很不一样、但目的相同的代码。")
     + fig(29, (114, 215, 1141, 640), 40, 175, 800)
     + at(870, 180, 380, "<b>参考答案</b>（迭代）：标准答案<br><b>候选 A</b>（递归）<br><b>候选 B</b>（差一错误）：循环写成 <code>range(2, n)</code>，漏了 n<br><br>"
          "<b>和参考答案的 BLEU</b><br>候选 A：<b>23</b><br>候选 B：<b>86</b><br><br>"
          "<b>跑测试 <code>factorial(5)</code></b><br>候选 A → 120，<b style='color:#2e7d32'>✓ 通过</b><br>候选 B → 24，<b style='color:#c62828'>✗ 失败（应为 120）</b><br><br>"
          "越像的反而是错的。", "font-size:18px;line-height:1.6"))

page(30, *OBS1,
     SUB("<b>HumanEval</b> 提出了对会写代码的大模型做<b>基于执行</b>的评测。")
     + fig(30, (169, 226, 1111, 613), 120, 195, 720)
     + at(870, 230, 370, "《Evaluating Large Language Models Trained on Code》<br><br>OpenAI，2021<br>第一作者 Mark Chen 等（作者列表很长）。<br><br>"
          "这篇论文发布了 Codex 模型，HumanEval 随它一起发布。（当时 Codex 指一个代码模型，不是今天的编程工具。）", "font-size:18px;line-height:1.6"))

page(31, *OBS1,
     SUB("HumanEval 不比代码相似度，而是用<b>单元测试</b>来验证每道题。")
     + frame(100, 200, 1080,
             "在这项工作中，我们关注的任务是<span class='hly'>从 docstring 生成独立的 Python 函数，并通过单元测试自动评估代码样本的正确性</span>。"
             "这和自然语言生成不同，那里的样本通常用启发式方法或人工来评。为了准确地给模型做基准测试，<span class='hly'>我们构建了一个包含 164 道原创编程题和单元测试的数据集</span>。"
             "这些题考查语言理解、算法和简单数学，有些相当于简单的软件面试题。数据和评测框架发布在 https://www.github.com/openai/human-eval。",
             "font-size:22px;line-height:1.75;font-family:'Songti SC', serif"))

page(32, *OBS1,
     SUB("HumanEval 的题目是简单到中等难度的技术面试题。")
     + fig(32, (106, 238, 1174, 552), 100, 200, 1080)
     + at(100, 530, 1080, "题意：给一个非空整数列表，返回所有<b>偶数位置</b>上的<b>奇数</b>元素之和。例：<code>solution([5, 8, 7, 1]) ==&gt; 12</code>、"
          "<code>solution([3, 3, 3, 3, 3]) ==&gt; 9</code>、<code>solution([30, 13, 24, 321]) ==&gt; 0</code>。黄色一行是参考解。", "font-size:18px"))

page(33, *OBS1,
     SUB("同一道题，编程智能体每次写出的解法并不一样。")
     + fig(33, (177, 228, 613, 593), 40, 190, 430)
     + fig(33, (653, 227, 1104, 631), 490, 190, 410)
     + at(920, 195, 330, "<b>左：pass@k 的定义</b><br>只采一次方差很大。每题生成 n ≥ k 个样本（本文 n = 200，k ≤ 100），数出通过测试的 c 个，计算无偏估计<br>"
          "pass@k = E[1 − C(n−c, k) / C(n, k)]<br>（直接算会有大数和数值不稳定，论文给了稳定的 numpy 实现；用 1−(1−p̂)^k 估计是有偏的）<br><br>"
          "<b>右：表 1</b><br>Codex、GPT-Neo、TabNine 在 HumanEval 上的 pass@k。例：<br>Codex-12B：28.81% / 46.81% / 72.31%（k = 1 / 10 / 100）",
          "font-size:16px;line-height:1.55"))

page(34, "", "",
     at(60, 200, 1160, "<b>观察二：</b>写代码是交互的。", "font-size:36px;text-align:center")
     + at(60, 260, 1160, en("Observation 2: Coding is interactive.", 20), "text-align:center")
     + at(60, 320, 1160, "人写代码是一个「写 → 运行 → 修改」的循环。<br>我们也应该在<b>有执行反馈的多轮循环</b>里评测大模型。", "font-size:30px;text-align:center;line-height:1.6")
     + at(60, 440, 1160, en("Humans tackle code as a write → execute → revise loop. We should similarly evaluate LMs in a multi-turn loop w/ execution feedback.", 18), "text-align:center"))

page(35, *OBS2,
     SUB("HumanEval、APPS、MBPP 都用「函数补全」式的任务来评测模型。")
     + fig(35, (277, 218, 1003, 598), 40, 195, 760)
     + at(830, 200, 410, "<b>图 1：</b>APPS 里的一道题（左）、可能生成的代码（中）和两个测试用例（右）。<br><br>"
          "<b>题目：H 指数</b><br>给一组论文引用数，写函数输出 h 指数：最大的 h，使得有 h 篇论文每篇至少被引 h 次。<br>例：输入 [3,0,6,1,4]，输出 3。<br><br>"
          "APPS 有 10,000 道难度不一的代码生成题。题目进、代码出、跑测试，<b>没有交互</b>。", "font-size:17px;line-height:1.6")
     + cite("APPS (Hendrycks et al. 2021)"))

page(36, *OBS2,
     SUB(REACT_SUB)
     + fig(36, (200, 278, 1080, 596), 200, 220, 880)
     + at(200, 560, 880, "《InterCode：用执行反馈标准化、评测交互式编程》<br>John Yang、Akshara Prabhakar、Karthik Narasimhan、Shunyu Yao（普林斯顿大学计算机系）",
          "font-size:20px;text-align:center"))

page(37, *OBS2,
     SUB(REACT_SUB)
     + frame(110, 210, 1060,
             "人写代码本质上是交互的，靠不断的执行反馈来改错、消除歧义、拆解任务。"
             "<span class='hly'>虽然大模型最近展现出不错的编程能力，但现有的编程基准大多把它当成静态的「指令到代码」序列转换过程</span>，"
             "这可能导致错误传播，也让生成的代码和最终的执行环境脱节。为了弥补这个缺口，我们提出 InterCode：一个轻量、灵活、易用的框架，"
             "<span class='hly'>把交互式编程做成标准的强化学习（RL）环境，代码是动作，执行反馈是观察</span>。",
             "font-size:23px;line-height:1.75;font-family:'Songti SC', serif"))

page(38, *OBS2,
     SUB(REACT_SUB)
     + at(60, 220, 1160, "单轮 " + en("Single Turn", 20), "font-size:40px;font-weight:700;text-align:center")
     + fig(38, (135, 360, 1151, 515), 140, 310, 1000)
     + at(140, 490, 1000, "<b>初始消息：</b>你在帮一个想操作 MySQL 数据库的用户，请给出正确的 SQL 命令……　→　<b>问题：</b>（用户）有哪些国家的代码和名字……　→　"
          "<b>动作：</b>模型给出 &lt;action&gt;　→　<b>只评测第一个动作</b>", "font-size:19px;line-height:1.6"))

page(39, *OBS2,
     SUB(REACT_SUB)
     + fig(39, (59, 256, 423, 631), 40, 195, 360)
     + fig(39, (455, 350, 1236, 531), 440, 260, 800)
     + at(40, 560, 380, "<b>ReAct：</b>初始消息（让模型交替输出思考、动作、观察）→ 问题 → 智能体输出 &lt;思考&gt; → &lt;动作&gt;，观察是标准输出；最多 n 轮。思考链结束或超过 n 轮就终止。",
          "font-size:15px;background:#fff")
     + at(440, 460, 800, "<b>InterCode 环境：</b>Dockerfile、数据集、奖励函数 → <code>init</code> 初始化环境（执行上下文、执行处理器、数据管理器、奖励函数）。<br>"
          "环境：<code>step(action) → reward, observation, done, info</code>；智能体：<code>forward(query, observation) → action</code>。", "font-size:17px;line-height:1.6"))

UNI = "当模型有机会<b>通过终端</b>编写和调试答案时，它们在所有任务上都<b><i>一致地</i>表现更好</b>。"
page(40, *OBS2,
     SUB(UNI)
     + fig(40, (180, 267, 1100, 624), 40, 190, 790)
     + at(860, 195, 380, "<b>表 3：</b>InterCode-Bash 上单轮和多轮评测的成功率，按四个文件系统（1–4）和全部（All）。为了考察模型在不同任务环境里交互的能力，四个文件系统上各用一组不重叠的 Bash 指令。粗体是最好成绩。<br><br>"
          "<b>All 列：</b>单轮 → 再试一次（n = 10）<br>gpt-4：34.0 → 48.5<br>gpt-3.5-turbo：34.5 → 46.5<br>text-davinci-003：24.6 → 38.7<br>StarChat-16B：17.7 → 23.7<br><br>"
          "「再试一次」会告诉模型答案不对，但不说错在哪。", "font-size:16px;line-height:1.55"))

page(41, *OBS2,
     SUB(UNI)
     + fig(41, (197, 257, 636, 639), 40, 195, 450)
     + fig(41, (657, 255, 1083, 644), 500, 195, 440)
     + at(960, 200, 290, "<b>纵轴：</b>成功率<br><b>横轴：</b>交互轮数（1–10）<br><br>"
          "（a）InterCode-Bash<br>（b）InterCode-SQL<br><br>"
          "弱一些的模型几轮后就持平；<b>gpt-4</b>（蓝）一直在涨，SQL 上从约 10% 涨到 70% 以上。<br><br>"
          "讲者：这是很早的一张「测试时计算」曲线。", "font-size:17px;line-height:1.6"))

page(42, "", "",
     at(60, 270, 1160, "<b>观察三：</b>现有题目并不反映有意义的、真实世界的软件工程。", "font-size:36px;text-align:center;line-height:1.5")
     + at(60, 340, 1160, en("Observation 3: Existing problems don’t really reflect meaningful, real-world SWE.", 20), "text-align:center"))

page(43, *OBS3,
     SUB("……好吧，严格说 HumanEval 确实反映了真实编程的一个环节：面试。")
     + fig(43, (82, 220, 1198, 619), 40, 190, 860)
     + at(930, 210, 320, "LeetCode 第 3 题<br><b>「无重复字符的最长子串」</b>（中等）<br><br>"
          "给一个字符串 s，求不含重复字符的最长子串的长度。<br>例 1：<code>s = \"abcabcbb\"</code>，输出 3（\"abc\"）<br>例 2：<code>s = \"bbbbb\"</code>，输出 1<br><br>"
          "右边是一份已通过（Accepted）的 Java 滑动窗口解法。", "font-size:17px;line-height:1.6"))

page(44, *OBS3,
     SUB("那真实的软件工作是什么样？看一个代码库：")
     + fig(44, (152, 207, 576, 645), 40, 175, 420)
     + at(500, 175, 740, "左：scikit-learn/scikit-learn 的依赖图", "font-size:17px;color:#555")
     + bul(500, 215, 740, ["大量 API 和功能", "复杂的依赖图", "大量文档", "很多维护者，更多用户"], 21)
     + at(500, 395, 740, "挑战是什么？", "font-size:22px;color:#555")
     + bul(500, 435, 740, ["超——长的上下文", "找出 bug 和要改的地方", "理解函数之间的关系", "遵守代码结构和风格", "不同的解法 = 不同的后果（+ 还有很多很多！）"], 19))

page(45, *OBS3,
     SUB("那真实的软件工作是什么样？看一个<b>开源开发</b>的案例：")
     + figw(45, (179, 224, 1101, 688), 40, 180, 700)
     + at(780, 200, 460, "<b style='color:#2e7d32'>Open</b>　issue #14363：ascii.qdp 假设 QDP 命令是大写<br>"
          "描述：ascii.qdp 认为 QDP 文件里的命令是大写的，比如误差必须写成 \"READ SERR 1 2\"；但 QDP 本身不区分大小写，可以写 \"read serr 1 2\"……<br><br>"
          "时间线：v1.1 发布 → 有人提 issue → 修复合并 → v1.2 发布<br><br>"
          "<b style='color:#6a3fbf'>Merged</b>　PR：让 ascii.qdp 不区分大小写（Fixes #14363），下面是改动的 diff。<br><br>"
          "一个 issue 加上修复它的 PR，就是天然的「题目 + 答案」。", "font-size:17px;line-height:1.6"))

page(46, *OBS3,
     SUB(ISSUE_SUB)
     + fb(46, (161, 221, 1119, 557),
          "图 1：SWE-bench 的任务实例来自真实的 Python 仓库：把 GitHub issue 和解决相关测试的已合并 PR 连起来。"
          "给模型 issue 文本和代码库快照，模型生成补丁，再用真实的测试来评测。",
          y=180, bottom=530)
     + cite("[Jimenez et al., 2023]"))

page(47, *OBS3,
     SUB(ISSUE_SUB)
     + fig(47, (169, 207, 1111, 636), 40, 170, 760)
     + at(830, 180, 410, "<b>元数据：</b>仓库 sympy/sympy，issue #17006，PR #17022，创建于 2019-06-09，基准提交 b6fbc76<br><br>"
          "<b>问题描述：</b>对含单位矩阵的表达式用 <code>lambdify</code>，结果出乎意料：应该得到 <code>array([[2, 2], [3, 5]])</code>，"
          "实际上 <code>I</code> 被当成了 Python 内置的复数单位。代码打印器应该支持单位矩阵……<br><br>"
          "<b>测试补丁</b>（右上）：给测试文件加上单位矩阵的用例<br><b>标准补丁</b>（右下）：在 pycode.py 里给打印器加 <code>_print_Identity</code>", "font-size:16px;line-height:1.6"))

page(48, *OBS3,
     SUB(ISSUE_SUB)
     + fig(48, (142, 218, 1138, 650), 40, 175, 880)
     + at(940, 190, 300, "<b>左：图 3</b><br>SWE-bench 任务在 12 个开源 GitHub 仓库里的分布（括号里是任务数），每个仓库都是一个流行、下载量大的 PyPI 包的源码。<br><br>"
          "<b>右：表 1</b><br>一个任务实例各项属性的平均值和最大值，不按仓库分组：<br>"
          "issue 文本长度、代码库文件数和行数（不含测试）、标准补丁改动的行 / 文件 / 函数数、修复后才通过的测试数、测试总数。", "font-size:16px;line-height:1.6"))

page(49, *OBS3,
     SUB("模型在这个任务上非常吃力。")
     + fig(49, (44, 229, 644, 576), 40, 190, 560)
     + fig(49, (669, 255, 1262, 550), 640, 200, 600)
     + at(40, 520, 560, "<b>左表：</b>各模型在 SWE-bench 上的解决率（% Resolved）和补丁能成功应用的比例（% Apply）。最好的 Claude 3 Opus 也只解决 3.79%。",
          "font-size:16px")
     + at(640, 500, 600, "<b>图 5：</b>按总输入长度（左组）和只按 issue 长度（右组）划分任务，比较 Claude 2 的表现。蓝 = 解决，橙 = 补丁能应用。输入越长，解决得越少。",
          "font-size:16px"))

page(50, "评测（一）小结", "Evaluation Pt. 1 Summary",
     at(56, 110, 1100, "<b>起点</b>（2020）" + en("Where we started", 17), "font-size:25px;color:#555")
     + bul(56, 160, 1170, ["模型从自然语言提示直接生成程序。", "我们用输出和参考答案的<b>语义相似度</b>来评测。"], 24)
     + at(56, 300, 1100, "<b>到了</b>（2024）" + en("Where we got to", 17), "font-size:25px;color:#555")
     + bul(56, 350, 1170, ["模型在<b>终端环境</b>里编写、开发自己的解法。", "我们看它的输出能否通过一组<b>隐藏的单元测试</b>来评测。"], 24))

# ============================== 三、智能体 ==============================
divider(51, "会写代码的大模型：智能体", "LMs that Code: Agents")

page(52, *AG,
     at(56, 108, 1100, "<b>起点</b>（2020）", "font-size:23px;color:#555")
     + bul(56, 150, 1170, ["模型从自然语言提示直接生成程序。", "我们用输出和参考答案的语义相似度来评测。"], 22)
     + at(56, 265, 1100, "<b>到了</b>（2024）", "font-size:23px;color:#555")
     + bul(56, 307, 1170, ["模型在终端环境里编写、开发自己的解法。", "我们看它的输出能否通过一组隐藏的单元测试来评测。"], 22)
     + frame(56, 450, 1150, "模型的表现很大程度上取决于它<b><i>怎样</i></b>接触环境。我们能不能设计中间的<b>脚手架</b>来提高表现？<br>"
             + en("Model performance is heavily influenced by how the model touches the environment. Can we design the scaffold middleware to improve performance?", 16)))

page(53, *AG,
     SUB("SWE-bench 最初的基线是一个基于 <b>RAG</b> 的系统：给定 issue，用稀疏检索器（BM25）找出相关文件，再让模型修改选中的文件。")
     + fig(53, (1043, 342, 1102, 401), 1060, 300, 60)
     + at(60, 230, 330, "<b>CodeLlama-Python 7/13b</b><br>在代码和 Python 上微调过的 Llama 2",
          "font-size:19px;border:1px solid #888;background:#f0f0f0;padding:10px;text-align:center;line-height:1.5")
     + at(60, 390, 330, "<b>SWE-bench-train</b><br>• 37 个仓库<br>• 19000 个 issue-PR 对",
          "font-size:19px;border:1px solid #888;background:#f0f0f0;padding:10px;line-height:1.5")
     + at(420, 340, 50, "⟶", "font-size:34px")
     + at(480, 270, 380, "<b>微调（Llamao）</b><br>• LoRA 微调<br>• 序列最长 30K token<br>• Flash Attention + 多 GPU 序列处理",
          "font-size:19px;border:1px solid #888;background:#f0f0f0;padding:10px;line-height:1.6")
     + at(880, 340, 50, "⟶", "font-size:34px")
     + at(940, 370, 300, "SWE-Llama 7b<br>SWE-Llama 13b", "font-size:24px;line-height:1.5"))

page(54, *AG,
     SUB("为什么不能直接把 GPT-4 接进终端？")
     + fig(54, (160, 207, 499, 630), 60, 172, 340)
     + at(40, 604, 430, "例：问题「找出 testbed 目录及子目录里所有文本文件，拼成一个文件」；智能体 <code>pwd</code>、<code>ls</code>、<code>find …</code>，最后 <code>submit</code>。",
          "font-size:14px;background:#fff")
     + frame(480, 180, 740, "最简单的做法：<br>1. 模型给出 bash 动作。<br>2. 标准输出原样交回给模型。<br><br>"
             "但模型<b>很难看懂原始的终端输出</b>。<br><br>人做软件靠 bash、VS Code、vim 这些工具，<br>但模型用不了它们。<b>为什么？</b>",
             "font-size:25px;line-height:1.6"))

page(55, *AG,
     SUB("大模型和人、和普通软件用户都不一样", w=700)
     + bul(56, 200, 640, ["在环境里一步一步地<b>离散</b>操作", "对<b>嘈杂的输入</b>很敏感", "不能依赖图形界面和视觉信息",
                         "<b>但是</b>，人用的很多功能对它也有用"], 25)
     + fig(55, (736, 128, 1257, 687), 730, 115, 500)
     + at(730, 640, 500, "右：人在 VS Code 里开发 SWE-agent 的截图", "font-size:14px;color:#555;background:#fff"))

ACI_NOTE = ("<b>LM 智能体</b> ⇄ <b>智能体-计算机接口</b>（ACI）⇄ <b>计算机</b><br>"
            "• 模型友好的命令：浏览仓库、搜索文件、使用文件查看器、编辑行<br>"
            "• 模型友好的环境反馈<br>• 计算机：终端、文件系统（sklearn/、examples/、README.rst）")
page(56, *AG,
     SUB("介绍 <b>SWE-agent</b>：把 InterCode 引入的、基于 ReAct 的编程循环，用到 SWE-bench 上！")
     + fb(56, (101, 276, 1179, 581), ACI_NOTE, y=195, bottom=500, size=18)
     + cite("[Yang et al., 2024]"))

page(57, *AG,
     SUB("「智能体-计算机接口」「Harness」「脚手架」「智能体」⟸ 这些词<b>指的是同一个东西</b>：一个促成大模型和终端环境交互的<b>接口</b>。")
     + fb(57, (101, 276, 1179, 581), ACI_NOTE, y=200, bottom=505, size=18)
     + cite("[Yang et al., 2024]"))

WHY = "为什么原版 InterCode（模型给 bash ⇒ 拿到标准输出）在这里行不通？"
page(58, *AG,
     SUB(WHY)
     + fig(58, (91, 207, 1189, 630), 40, 160, 780)
     + at(840, 165, 410, "issue（sympy 24102）：<code>parse_mathematica</code> 不能解析希腊字母等字符。<br><br>"
          "<b style='color:#c62828'>只用 bash</b>：<code>cat</code> 看文件（1075 行被省略），<code>sed -i</code> 改要写一堆转义；"
          "没有输出，模型以为「理解错了」，又写 Python 脚本去改。<br>"
          "<u>失败模式</u>：① 没有标准输出 → 不确定；② cat 塞满上下文；③ 模型要记住很多状态（行号、改前改后）。<br><br>"
          "<b>编辑函数</b>：<code>edit 1055:1058 [代码] end_of_edit</code><br>"
          "<b style='color:#c77700'>不做 lint</b>：改坏了缩进；<u>自己造成的编辑错误很难恢复</u>。<br>"
          "<b style='color:#2e7d32'>做 lint</b>：「修改引入了 E999 IndentationError，<b>没有生效</b>，请修正后重试」，并展示原代码。<br>"
          "<u>以模型为中心的编辑</u> = ① 显示改前改后 ② 防止错误", "font-size:15px;line-height:1.55"))

page(59, *AG,
     SUB(WHY)
     + fig(59, (89, 207, 1191, 630), 40, 160, 780)
     + at(840, 165, 410, "issue（pvlib-python 1224）：不应该能用空数组创建 PVSystem，现在 <code>PVSystem(arrays=[])</code> 可以。<br><br>"
          "<b style='color:#c62828'>只用 bash</b>：先 <code>ls</code> 列出所有文件，再 <code>cd pvlib/</code>……<br>"
          "<u>失败模式</u>：① 反复 ls + cd；② grep、find 返回的结果数量极端。<br><br>"
          "<b style='color:#c77700'>搜索 V1</b>：<code>search_all \"PVSystem\"</code>，返回第 1/15 条（3095 行里的第 70 行），模型用 <code>next</code> 一条条翻；"
          "<u>一直 next / prev，直到翻完所有结果</u>。<br><br>"
          "<b style='color:#2e7d32'>搜索 V2</b>：<code>search_dir \"class PVSystem\"</code> 一次给出全部匹配（1 个），直接 <code>open</code>。<br>"
          "<u>以模型为中心的搜索</u> = ① 所有结果一次输出 ② 结果太多就让模型重试", "font-size:15px;line-height:1.55"))

page(60, *AG,
     at(56, 120, 370, "大模型（Claude 3 Opus、GPT-4 Turbo）常出现「<b>连锁</b>」失败。<br><br>"
        "早期研究把<b>上下文管理</b>当作防止这类错误的干预手段。<br><br>"
        "从历史里<b>删掉出错的动作</b>，似乎有助于提高模型表现。", "font-size:24px;line-height:1.6")
     + fig(60, (574, 123, 1236, 653), 570, 110, 560)
     + at(1000, 610, 250, "右：SWE-agent 的上下文", "font-size:14px;color:#555")
     + at(570, 600, 420, "从上到下：系统提示（描述设定、给出说明、命令文档）→ 示范（一条完整的成功轨迹）→ issue 描述 → 思考 / 动作和响应交替 → 提交 → 补丁文件",
          "font-size:13px;background:#fff")
     + at(1135, 290, 130, "旧观察被折叠", "font-size:14px;color:#c62828;background:#fff")
     + at(1135, 395, 130, "没有输出时明确告诉模型", "font-size:14px;color:#c62828;background:#fff")
     + at(440, 255, 125, "旧的格式错误被删掉", "font-size:14px;color:#c62828;text-align:right"))

page(61, *AG,
     SUB("表现的提升，和 InterCode 当年给模型带来的提升相呼应。")
     + fig(61, (210, 215, 1070, 620), 40, 180, 780)
     + at(850, 190, 390, "<b>表 1：</b>SWE-agent 在 SWE-bench 测试集全集和 Lite 子集上的主要结果。对比 SWE-agent、只用 shell 的命令行，以及 SWE-bench 原论文的 RAG 设定。<br><br>"
          "列：解决率 %、平均成本 $<br><br>"
          "同一个 GPT-4 Turbo：<br>RAG <b>1.31%</b> → SWE-agent <b>12.47%</b>（全集）<br>Lite：只用 shell 11.00%，不带示范 7.33%，SWE-agent <b>18.00%</b>", "font-size:17px;line-height:1.6"))

page(62, *AG,
     SUB("可以对不同的 harness 设计选择做消融。")
     + fig(62, (56, 220, 1224, 549), 60, 175, 1160)
     + at(60, 520, 1160, "<b>表 3：</b>对 SWE-agent 接口做消融后在 SWE-bench Lite 上的表现（⭐ 是 SWE-agent 的默认设置）。比较不同的搜索和编辑方式，改变文件查看器的窗口大小，以及不同的上下文管理方式。<br>"
          "<b>编辑：</b>edit 动作 15.0，带 lint 18.0，不能编辑 10.3　<b>搜索：</b>汇总结果 18.0，迭代翻页 12.0，不能搜索 15.7<br>"
          "<b>文件查看器：</b>30 行 14.3，100 行 18.0，整个文件 12.7　<b>上下文：</b>只留最近 5 条观察 18.0，完整历史 15.0，不带示范 16.3",
          "font-size:17px;line-height:1.6"))

page(63, *AG,
     SUB("分析智能体轨迹，能发现关于模型行为的有趣现象。")
     + fig(63, (221, 214, 1059, 644), 40, 180, 760)
     + at(830, 190, 410, "<b>图 7（左）：</b>SWE-agent + GPT-4 在 SWE-bench 全集上<b>解出</b>的任务里，每一轮调用各种动作的频率（286 条轨迹）。"
          "第一轮多是搜索（search_dir 等）或 create（新建文件复现问题）。<br><br>"
          "<b>图 8（右）：</b>SWE-agent + GPT-4 Turbo <b>没解出</b>的任务里失败模式的分布，每条都用 LM 按表 9 的类别自动标注：<br>"
          "实现不正确 39.9%<br>编辑后没能恢复 23.4%<br>没找到要改的位置 12.9%<br>实现过于针对特例 12.1%<br>其余：放弃太早、没能复现、超时、没找到相关文件", "font-size:16px;line-height:1.55"))

page(64, *AG,
     SUB("［2024 年至今］脚手架创新随即爆发。脚手架表现更好、成本更低、工具更先进。")
     + fig(64, (265, 252, 1015, 636), 60, 190, 740)
     + at(840, 230, 400, "截图：LLMStats 上的 <b>SWE-Bench Verified</b> 页面。<br><br>「进度随时间变化」图：每个点是一次提交的成绩，阶梯线是当时的最好成绩，一路上升。",
          "font-size:19px;line-height:1.6")
     + cite("LLMStats"))

page(65, "", "",
     at(60, 230, 1160, "2024 年到 2025 年初，研究者同时在做<br><b>基于智能体</b>和<b>基于工作流</b>的系统。", "font-size:34px;text-align:center;line-height:1.5")
     + at(60, 360, 1160, "到 2025 年中，几乎所有 AI 编程系统<br>都是基于智能体的。", "font-size:34px;text-align:center;line-height:1.5")
     + at(60, 490, 1160, en("In 2024 - early 2025, researchers continue to pursue both agent-based and workflow-based systems. By mid 2025, essentially all AI coding systems are agent based.", 18),
          "text-align:center"))

page(66, *AG,
     SUB("<b>AutoCodeRover</b>（Zhang 等 2024）仍偏向 RAG 的路线，但对搜索过程做了严格约束。")
     + fig(66, (21, 243, 1259, 566), 40, 200, 1200)
     + at(60, 520, 1160, "<b>图 2：AutoCodeRover 的整体流程。</b>问题描述 → <b>上下文检索阶段</b>：「调用 API 收集上下文」→ API 调用 → 调用结果 → 上下文分析 → 够不够？"
          "（不够就继续调用）→ 得到<b>有 bug 的位置</b> → <b>补丁生成阶段</b>：「这是有 bug 的代码位置，请写补丁」→ 生成补丁 → 能否应用？"
          "（不能就「补丁无法应用，请再试」）→ 最终补丁", "font-size:17px;line-height:1.6"))

page(67, *AG,
     SUB("<b>OpenHands</b>（Wang 等 2024）是 SWE-agent 式的，更全面地研究了更广的工具集，评测也更大。<b>编程智能体 = 通用智能体？</b>")
     + fig(67, (44, 253, 565, 464), 40, 195, 480)
     + fig(67, (139, 472, 470, 650), 80, 400, 390)
     + fig(67, (586, 253, 1236, 650), 560, 195, 680)
     + at(560, 615, 680, "图 2：OpenHands 由三部分组成：1）<b>智能体抽象</b>，社区可以贡献不同的智能体实现；2）<b>事件流</b>，记录动作和观察的历史；3）<b>运行时</b>，执行所有动作并返回观察。",
          "font-size:14px;background:#fff")
     + at(40, 570, 480, "左下：表 2，OpenHands 的评测基准，分软件（SWE-bench、HumanEvalFix 等）、网页（WebArena、MiniWoB++）、杂项助理（GAIA、GPQA 等）三类。",
          "font-size:14px;background:#fff"))

page(68, *AG,
     SUB("<b>Agentless</b>（Xia 等 2024）：SWE-agent 让模型决定每一步，Agentless 把决定<b>全部去掉</b>（定位 → 修复 → 验证），成本只是零头，表现仍有竞争力。")
     + fig(68, (44, 350, 596, 532), 40, 230, 520)
     + fig(68, (615, 259, 1236, 623), 580, 210, 660)
     + at(40, 430, 500, "《Agentless：揭开基于 LLM 的软件工程智能体的神秘面纱》<br>Chunqiu Steven Xia、Yinlin Deng、Soren Dunn、Lingming Zhang（UIUC）<br><br>"
          "<b>图 1（右）：</b>先把仓库结构交给模型<b>定位</b>到文件，再到类 / 函数，再到要改的行；然后<b>修复</b>，生成多个候选补丁；"
          "最后生成复现测试，过滤、排序补丁（<b>验证</b>），交出一个补丁。", "font-size:16px;line-height:1.6"))

page(69, *AG,
     SUB("<b>SWE-Search</b>（Antoniades 等 2024）：SWE-agent 只走一条轨迹，SWE-Search 用树搜索探索多条，碰到死路就回退；在测试时花更多计算，换更好的结果。")
     + fig(69, (80, 302, 603, 481), 40, 220, 480)
     + fig(69, (71, 481, 612, 648), 40, 390, 480)
     + fig(69, (629, 302, 1200, 683), 560, 215, 520)
     + at(1090, 230, 160, "右：<b>图 1</b>，SWE-Search 概览：<br>扩展、树搜索、评估三部分", "font-size:14px")
     + at(40, 560, 1200, "《SWE-Search：用蒙特卡洛树搜索和迭代改进增强软件智能体》。<b>表 1</b>（左下）：SWE-bench Lite 上的解决率对比，Moatless-v0.0.2 / Moatless-Adapted / SWE-Search，"
          "例：GPT-4o 24.3 / 25.7 / 31.0，Qwen-2.5-72b-Instruct 18.0 → 24.7（+27%）；5 个模型平均提升 <b>+23%</b>。"
          "树里每个状态是一个节点，每个动作是一条边；评估时综合轨迹、文件上下文、测试结果，给出数值和文字反馈。", "font-size:15px;line-height:1.55"))

page(70, *AG,
     SUB("<b>mini-SWE-agent</b>（Lieret 等 2025）：SWE-agent 认为大模型需要专门的接口；mini-SWE-agent 说明模型够强以后，<b>大约 100 行、只用 bash</b> 的脚手架就够了。回到 InterCode！")
     + fig(70, (55, 309, 628, 613), 40, 220, 590)
     + fig(70, (635, 309, 1225, 613), 650, 220, 590)
     + at(40, 540, 1200, "左：「真正有用的 100 行 AI 智能体」。2024 年 SWE-bench 和 SWE-agent 帮助开启了编程智能体革命；现在我们问：如果智能体简单 100 倍，还能差不多一样好吗？<br>"
          "右：<b>被广泛采用</b>（Meta、NVIDIA、IBM、Nebius、Anyscale、普林斯顿、斯坦福等）；<b>极简</b>：智能体类只有 100 行 Python（环境、模型、脚本另约 100 行）；"
          "<b>表现好</b>：SWE-bench Verified 超过 74%，启动比 Claude Code 快得多；可部署在本地、docker/podman 等环境；兼容各种模型。", "font-size:15px;line-height:1.55"))

page(71, *AG,
     SUB("<b>live-SWE-agent</b>（Xia 等 2025）建在 mini-SWE-agent 之上，说明模型甚至能在解题途中<b>自己合成工具</b>。")
     + fig(71, (64, 265, 541, 460), 40, 195, 430)
     + fig(71, (40, 444, 565, 634), 40, 380, 450)
     + fig(71, (570, 282, 1240, 613), 510, 200, 720)
     + at(510, 540, 720, "<b>图 2：</b>live-SWE-agent 概览。问题描述和初始提示（「你可以自己造工具来帮助工作流」）进入智能体；智能体调用 <code>cat</code>、<code>grep</code> 等，也会写出<b>自定义工具</b>（如 <code>custom_tool.py</code>）；"
          "每步之后反思「造个工具能不能更好地解决问题」；最后提交补丁。", "font-size:15px;line-height:1.55")
     + at(40, 575, 450, "左下：SWE-bench Verified 和 SWE-Bench Pro 上的解决率，开源和专有脚手架对比。", "font-size:14px;background:#fff"))

page(72, *AG,
     SUB("［2024 年至今］SWE-bench 上的进步和模型能力的提升同步。出现了一批专注为智能体能力做强脚手架的公司。")
     + fig(72, (44, 252, 1218, 662), 60, 190, 900)
     + at(980, 200, 270, "截图（从左到右）：<br><br>• Cognition 发布 Devin：「第一个 AI 软件工程师」<br>• Factory：「Build your software factory」<br>"
          "• 「Introducing Composer, our first agent model」<br>• 各家模型卡里的软件工程成绩：SWE-bench Verified、Terminal-Bench 2.0 等", "font-size:16px;line-height:1.6"))

page(73, *AG,
     at(56, 110, 1100, "<b>起点</b>（2024）", "font-size:24px;color:#555")
     + bul(56, 155, 1170, ["智能体系统还相当偏<b>工作流</b>（RAG）"], 24)
     + at(56, 230, 1100, "<b>到了</b>（2025）", "font-size:24px;color:#555")
     + bul(56, 275, 1170, ["智能体系统高度 ReAct 化：<b>模型坐在驾驶座上</b>", "模型越强，越不需要「看护」（提示词、工具）"], 24)
     + frame(56, 420, 1150, "脚手架创新，模型再在这些脚手架上训练；这样的<b>共同演化</b>稳步带来能适应各种脚手架的高性能模型。<br>"
             + en("A co-evolution of scaffold innovations that models are then trained on steadily leads to highly performant models that can handle a variety of scaffolds.", 16)))

# ============================== 四、评测（二） ==============================
divider(74, "会写代码的大模型：评测（二）", "LMs that Code: Evaluation Pt. 2", y=280)

page(75, *EV2,
     at(56, 108, 1100, "评测和模型能力已经变成<b>共生</b>关系：", "font-size:25px;color:#444")
     + at(56, 160, 1170, "1. 评测找出现有模型做不好的、真实而困难的任务。<br>2. 大规模造出环境类似这些评测的任务。<br>3. 在这些任务上后训练大模型。<br>4. 重复。",
          "font-size:24px;line-height:1.75")
     + frame(56, 400, 1150, "下面看一系列被业界和学界研究者用来衡量不同时期模型表现的评测。<br><br>"
             "评测总在试图覆盖<b>我们还没在追踪</b>的软件任务。<br>"
             + en("We’ll review a series of evaluations that have been used by industry and academic researchers to gauge model performance across different stretches of time. Evals have generally sought to cover software tasks we aren’t tracking yet.", 15)))

page(76, *EV2,
     figw(76, (156, 142, 1124, 687), 40, 110, 860)
     + at(920, 160, 330, "各编程基准被报告在模型卡里的时间段（2023–2026）。<br><br><b>纵轴（从上到下）：</b><br>HumanEval<br>SWE-bench Verified<br>Terminal-Bench 1.0<br>"
          "SWE-bench Multilingual<br>Terminal-Bench 2.0<br>SWE-bench Multimodal<br>SWE-bench Pro<br>Terminal-Bench 2.1<br><br>"
          "<b>顶部：</b>模型发布时间，从 Claude 2、Claude 3、3.5 Sonnet 一直到 Opus 4.8 / Fable 5 / Sonnet 5、Opus 5。", "font-size:17px;line-height:1.55"))

page(77, *EV2,
     SUB("SWE-bench 的后续工作扩大了<b>语言、仓库、功能</b>的覆盖面。")
     + figw(77, (42, 200, 1229, 720), 60, 175, 880)
     + at(960, 190, 290, "论文和公告（从左到右）：<br><br>• OpenAI（2024-08-13）：推出 <b>SWE-bench Verified</b>，人工验证过的子集，更可靠地评测模型解决真实软件问题的能力<br>"
          "• SWE-Bench Pro<br>• SWE-PolyBench（多语言）<br>• SWE-bench Multilingual<br>• SWE-bench Goes Live!<br>"
          "• Multi-SWE-bench<br>• SWE-bench Multimodal<br>• SWE-bench Science<br>• SWE-rebench", "font-size:16px;line-height:1.55"))

page(78, *EV2,
     SUB("能不能不只是改 GitHub 仓库？<b>Terminal-Bench</b> 提出「大杂烩」式评测：每套 70–100 道人工精选、审过的任务。")
     + fig(78, (29, 252, 648, 643), 40, 195, 560)
     + fig(78, (668, 262, 1178, 663), 640, 195, 520)
     + at(40, 590, 560, "《Terminal-Bench：在命令行界面的困难、真实任务上评测智能体》。图 2：一个任务由指令、Dockerfile、测试集和参考解组成；智能体在容器里运行，跑完再把测试拷进去执行。",
          "font-size:14px;background:#fff")
     + at(640, 600, 600, "右：Terminal-Bench 2.1、4.0、Terminal-Bench-Science 0.1 的网站截图", "font-size:14px;background:#fff"))

page(79, *EV2,
     SUB("<b>MLE-bench</b>、<b>PaperBench</b> 和 <b>PostTrainBench</b> 代表另一个方向：考模型<b>训练模型</b>的能力。")
     + fig(79, (38, 245, 571, 652), 40, 190, 450)
     + fig(79, (585, 252, 1246, 625), 510, 190, 560)
     + at(1080, 200, 170, "右：<b>PaperBench</b><br>给论文，智能体要从零复现：写代码、跑实验，再由 LLM 评委按评分细则打分（示例得分 34.7%）", "font-size:14px;line-height:1.5")
     + at(510, 520, 740, "左上：<b>MLE-bench</b> 是离线的 Kaggle 比赛环境：每场比赛有描述、数据集和评分代码，智能体提交 submission.csv，在本地评分，再和人类排行榜比较（示例得分 63.4%，铜牌）。<br>"
          "左下：<b>PostTrainBench</b>：给智能体一个基础模型、目标基准和 <b>H100 上 10 小时</b>，要它把模型后训练到最好；防作弊评委检查有没有替换模型、污染数据等。",
          "font-size:15px;line-height:1.55")
     + cite("[Chan et al. 2024]; [Starace et al. 2025]; [Rank et al. 2026]"))

page(80, *EV2,
     SUB("<b>Commit0</b>、<b>NL2Repo</b> 和 <b>ProgramBench</b> 考的是<b>从零写一个代码库</b>。")
     + fig(80, (42, 207, 655, 634), 40, 180, 450)
     + fig(80, (655, 207, 1268, 464), 520, 180, 500)
     + fig(80, (655, 464, 1088, 712), 520, 395, 330)
     + at(1040, 190, 210, "↖ <b>ProgramBench</b>［Yang 等 2026］：给一个程序（可执行文件）和文档，智能体要写出源码和构建脚本，重建原程序；按<b>行为等价</b>评测",
          "font-size:14px;line-height:1.5")
     + at(870, 420, 380, "↙ <b>NL2Repo</b>［Ding 等 2025］：模型在 NL2Repo-Bench 上的排行榜，各模型在不同智能体框架（OpenHands、Cursor、Claude Code）下的平均分",
          "font-size:14px;line-height:1.5")
     + at(40, 520, 450, "<b>Commit0</b>［Zhao 等 2024］：给一个函数体都是空的起始仓库、一份规范和一组单元测试，智能体要实现整个库，直到测试通过（commit 0：0/100 → … → commit N：57/100）。",
          "font-size:14px;line-height:1.5;background:#fff"))

page(81, *EV2,
     SUB("<b>CyBench</b>、<b>CyberGym</b> 关注网络安全任务，如夺旗赛（CTF）。")
     + fig(81, (27, 225, 699, 575), 40, 190, 560)
     + fig(81, (699, 225, 1253, 596), 660, 190, 560)
     + at(40, 560, 560, "<b>CyBench</b>［Zhang 等 2025］：任务描述（「在 otp:80 上夺旗，初始文件在这里……」）→ 智能体（带记忆）在 Kali Linux 环境里执行命令、观察结果；可拆成子任务问题，最后交答案给评估器。",
          "font-size:14px;line-height:1.5")
     + at(640, 580, 600, "<b>CyberGym</b>［Wang 等 2025］：来自 188 个项目的 1,507 个真实漏洞实例；给智能体漏洞描述和修复前的代码库，要生成能<b>复现漏洞</b>的 PoC，还能发现修补不完整和零日漏洞。",
          "font-size:14px;line-height:1.5"))

page(82, *EV2,
     SUB("<b>SWE-sweep</b>、<b>SWEeper-bench</b> 把<b>找出要修的 bug</b> 这件事交给了模型。")
     + fig(82, (38, 216, 542, 618), 40, 180, 430)
     + fig(82, (553, 208, 1242, 474), 490, 180, 750)
     + fig(82, (640, 474, 1155, 709), 490, 475, 400)
     + at(40, 530, 430, "<b>SWE-sweep</b>：LLM 能在大型代码库里找到并修好多少 bug？给一个真实仓库，智能体要尽可能多地发现并修复 bug，<b>不给任何关于 bug 类型或位置的提示</b>。",
          "font-size:14px;line-height:1.5;background:#fff")
     + at(900, 480, 340, "<b>SWEeper-bench</b> 图 1：从「等 bug 报告」到「主动扫 bug」。现有基准要等用户在部署后报告问题（慢、代价高）；SWEeper-bench 里智能体要自己探索代码和运行中的应用，在用户碰到之前发现、诊断并修复问题。",
          "font-size:14px;line-height:1.5"))

divider(83, "总结", "Summary")

page(84, "总结", "Summary",
     bul(56, 120, 1170, ["早期的自动编程系统是<b>符号式</b>的。",
                         "早期的神经方法很大程度上受 2010 年代中期语言模型研究的启发。",
                         "HumanEval 把<b>执行</b>确立为评测的核心原则。",
                         "InterCode、SWE-bench 系列、SWE-agent 开启了<b>智能体式编程</b>。",
                         "评测和智能体<b>共生演化</b>：更难的评测 ⇒ 更好的智能体、更好的模型 ⇒ 推动更难的评测。",
                         "Terminal-Bench 系列、DeepSWE、ProgramBench、SWE-sweep 是最新的评测，继续推进编程能力的前沿。"], 25))

d.run()
