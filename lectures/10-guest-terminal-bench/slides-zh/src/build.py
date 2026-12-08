"""CS329Z Lecture 10（嘉宾讲座：Terminal-Bench 与 Harbor）中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 10 · 评测智能体：Terminal-Bench 与 Harbor")
crop, fig = d.crop, d.fig

BOTTOM = 650  # 图片底边不超过这里（下面是来源行和左下角译制标记）
ANTH = "https://www.anthropic.com/research/demystifying-evals-for-ai-agents"

# 本讲自己的样式：类名加前缀 l10-，不和共享库的绝对定位类重名
CSS = """
.l10-tab { position:absolute; border-collapse:collapse; }
.l10-tab th, .l10-tab td { border-bottom:1px solid #bbb; padding:7px 12px; font-size:18px; line-height:1.4; text-align:left; vertical-align:top; }
.l10-tab th { border-top:2px solid #111; border-bottom:2px solid #111; }
.l10-box { position:absolute; border:2px solid #111; text-align:center;
           display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.3; }
.l10-code { position:absolute; background:#111; color:#eee; border-radius:6px; padding:18px 24px;
            font-family:"SF Mono", Menlo, Consolas, monospace; font-size:19px; line-height:1.55; white-space:pre; }
.l10-code .c { color:#8fbf7f; font-family:"PingFang SC", sans-serif; }
.l10-code .del { background:#5a1d1d; display:inline-block; width:100%; }
.l10-code .add { background:#1d4a2a; display:inline-block; width:100%; }
.l10-big { position:absolute; text-align:center; line-height:1.4; }
"""


def page(n, zh, en_title, body, css=""):
    d.page(n, zh, en_title, body, css=CSS + css)


# ---------------- 通用小件 ----------------
def box(x, y, w, h, style=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def nbox(x, y, w, h, html, size=20, style=""):
    return f'<div class="l10-box" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;{style}">{html}</div>'


def arrow(x1, y1, x2, y2, color="#111"):
    """水平或竖直箭头。"""
    if y1 == y2:
        return (box(min(x1, x2), y1, abs(x2 - x1), 0, f"border-top:3px solid {color}")
                + at(x2 - 8 if x2 > x1 else x2 - 2, y1 - 12, 20, "▶" if x2 > x1 else "◀", f"font-size:14px;color:{color}"))
    return (box(x1, min(y1, y2), 0, abs(y2 - y1), f"border-left:3px solid {color}")
            + at(x1 - 7, y2 - 13 if y2 > y1 else y2 - 4, 20, "▼" if y2 > y1 else "▲", f"font-size:14px;color:{color}"))


def fit_w(bx, y, wmax, bottom=BOTTOM):
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    return min(wmax, int((bottom - y) * bw / bh))


def fr(n, bx, notes, y=120, wmax=820, x=30, size=17, gap=30, bottom=BOTTOM):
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


def table(rows, x, y, w, head=True, size=18, widths=None, style="", bold_first=True):
    """rows：二维列表；第一行作表头。widths：各列宽度（百分比）。"""
    h = f'<table class="l10-tab" style="left:{x}px;top:{y}px;width:{w}px;{style}">'
    for i, r in enumerate(rows):
        tag = "th" if (head and i == 0) else "td"
        cells = ""
        for j, c in enumerate(r):
            wd = f"width:{widths[j]}%;" if (widths and i == 0) else ""
            bold = "font-weight:700;" if (bold_first and j == 0 and tag == "td") else ""
            cells += f'<{tag} style="font-size:{size}px;{wd}{bold}">{c}</{tag}>'
        h += "<tr>" + cells + "</tr>"
    return h + "</table>"


def stmt(n, zh, en_text, size=48, y=290, en_size=24, extra=""):
    """原页只有一句话（居中大字）：中文大字 + 英文对照。"""
    page(n, "", "", at(80, y, 1120, zh + "<br>" + en(en_text, en_size),
                       f"font-size:{size}px;text-align:center;line-height:1.45") + extra)


def code_page(n, code, note="", size=30, y=300):
    """原页只有一行代码（居中等宽大字）。"""
    page(n, "", "", at(80, y, 1120, code, f"font-size:{size}px;text-align:center;font-family:'SF Mono',Menlo,monospace")
         + (at(80, y + 90, 1120, note, "font-size:20px;text-align:center;color:#666") if note else ""))


def quote(n, zh, en_text, who, size=30, y=150):
    """引语页：中文引文 + 英文原文 + 出处。"""
    page(n, "", "", at(110, y, 1060, "“" + zh + "”", f"font-size:{size}px;text-align:center;line-height:1.6")
         + at(110, y + 250, 1060, en(en_text, 18), "text-align:center;line-height:1.5")
         + at(110, y + 400, 1060, who, "font-size:22px;text-align:center;color:#444"))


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
    """盖住原页上以 keys 中任一开头的文字行，换成中文。"""
    rs = [r for t, s, r in _lines(n) if any(t.startswith(k) for k in keys)]
    assert rs, (n, keys)
    if idx is not None:
        rs = [rs[idx]]
    x0, y0 = min(r[0] for r in rs) - pad, min(r[1] for r in rs) - pad
    x1, y1 = max(r[2] for r in rs) + pad, max(r[3] for r in rs) + pad
    st = (f"background:{bg};color:{color};font-size:{size}px;line-height:1.2;display:flex;align-items:center;white-space:nowrap;"
          f"justify-content:{align};text-align:{align};{extra}")
    return (int(x0), int(y0), int(x1), int(y1), zh, st)


def whole(n, x, y, w, covers=(), bx=(0, 0, 1280, 720)):
    """整页（或大块）原图 + 中文覆盖块。covers 的坐标是原图（1280 宽）坐标：(x0, y0, x1, y1, html, style)。"""
    s = w / (bx[2] - bx[0])
    h = fig(n, bx, x, y, w)
    for cx0, cy0, cx1, cy1, html, st in covers:
        px, py = x + (cx0 - bx[0]) * s, y + (cy0 - bx[1]) * s
        h += at(int(px), int(py), int((cx1 - cx0) * s), html,
                f"height:{int((cy1 - cy0) * s)}px;{st}")
    return h


def bignum(n, key, zh, note, bg="#fff"):
    """p32–36 大数字页：整页原图，把数字下方的英文标签换成中文，底部加一行说明。"""
    lab = L(n, [key], zh, size=40, bg=bg, extra="font-weight:700;font-family:'PingFang SC',sans-serif")
    return page(n, "", "", whole(n, 0, 0, 1280, [lab])
                + at(40, 615, 1200, note, "font-size:16px;color:#333;background:rgba(255,255,255,.92);padding:3px 8px;text-align:center"))


# ============================== 开场：软件工程的兴起（Alex） ==============================
page(1, "", "",
     at(60, 60, 1160, "CS 329Z", "font-size:96px;font-weight:800;text-align:center;font-family:'SF Mono',Menlo,monospace")
     + at(60, 215, 1160, "评测智能体<br>" + en("Evaluating Agents", 28), "font-size:62px;font-weight:700;text-align:center;line-height:1.3")
     + at(60, 380, 1160, "Terminal-Bench 与 Harbor<br>" + en("Terminal-Bench and Harbor", 22), "font-size:40px;font-weight:600;text-align:center;line-height:1.35")
     + at(60, 520, 1160, "Alex Shaw、Ryan Marten", "font-size:28px;text-align:center")
     + at(60, 570, 1160, "嘉宾讲座 · 2026-10-26", "font-size:20px;color:#666;text-align:center"))

stmt(2, "软件工程的兴起", "The rise of software engineering")
stmt(3, "1940 年代：直接给 CPU 写数字指令", "1940s: write numeric instructions directly for the CPU", size=40)
code_page(4, "48 83 C0 05", "（十六进制机器码）", size=44)
stmt(5, "1950 年代初：写汇编", "Early 1950s: write assembly", size=44)
code_page(6, "add rax, 5", "（汇编：把寄存器 rax 加 5）", size=44)
quote(7, "在无拘无束的 1950 年代，许多程序员开始把自己看作一个祭司阶层，守护着普通凡人根本无法理解的技艺与奥秘。",
      "Many programmers of the freewheeling 1950s began to regard themselves as members of a priesthood guarding skills and mysteries far too complex for ordinary mortals.",
      "（John Backus）", y=170)
stmt(8, "1950 年代末：写高级语言代码", "Late 1950s: write high level code", size=44)
code_page(9, "x += 5", "（高级语言：一行就能读懂）", size=44)
quote(10, "计算机编程是一门精确科学：程序的一切性质，以及它在任何给定环境中执行的一切后果，原则上都可以仅凭程序文本本身，通过纯粹的演绎推理推出来。",
      "Computer programming is an exact science in that all the properties of a program and all the consequences of executing it in any given environment can, in principle, be found out from the text of the program itself by means of purely deductive reasoning.",
      "（C.A.R.（Tony）Hoare，<i>An Axiomatic Basis for Computer Programming</i>，1969）", size=28, y=140)

page(11, "演绎式技术创造", "Deductive technology creation",
     at(60, 160, 1160, "规则 + 输入 → 输出 " + en("Rules + Inputs → Outputs", 20), "font-size:34px;color:#444")
     + bul(60, 250, 1160, ["人写规则（代码）" + en(" Humans write the rules (code)", 18),
                           "程序把规则用到新的输入上" + en(" The program applies them to new inputs", 18)], 30))

quote(12, "FORTRAN 应该能几乎消除编码和调试。", "\"FORTRAN should virtually eliminate coding and debugging.\"",
      "（IBM FORTRAN 初步报告，1954）" + en(" IBM FORTRAN Preliminary Report, 1954", 16), size=40, y=200)

stmt(13, "机器学习的兴起", "The rise of ML")

page(14, "理论的终结？", "The End of Theory（原页无标题）",
     fb(14, (21, 249, 1259, 471),
        P("原页是 Chris Anderson 2008 年 6 月 23 日的文章截图：《理论的终结：数据洪流让科学方法过时》。")
        + "<p>讲者概括文章观点：像 Google 这样的公司数据多到不需要假设，把数据交给学习算法去找相关性；只要有预测力，不在乎是不是因果。"
          "代表应用：Google 搜索、Google 广告，以及 Netflix、Spotify 一类推荐系统。这是向「归纳式」的第一次转变。</p>",
        y=140, bottom=420, size=19))

page(15, "归纳式技术创造", "Inductive technology creation",
     at(60, 160, 1160, "输入 + 输出 → 规则 " + en("Inputs + Outputs → Rules", 20), "font-size:34px;color:#444")
     + bul(60, 250, 1160, ["人提供样本（数据 + 标签）" + en(" Humans provide examples (data + labels)", 18),
                           "训练过程推断出规则（也就是模型）" + en(" Training infers the rules (the model)", 18)], 30))


def lifecycle(y, label, sub, steps, dark, iterate=False):
    """生命周期一行：左侧标签 + 四个方框 + 箭头（可选 iterate 回环）。"""
    h = at(50, y + 10, 230, label + "<br>" + en(sub, 15), "font-size:20px;font-weight:700;line-height:1.35")
    x0, bw, gap = 300, 200, 40
    for i, (zh, e) in enumerate(steps):
        x = x0 + i * (bw + gap)
        st = "background:#111;color:#fff;" if dark else "background:#eee;border-color:#eee;"
        h += nbox(x, y, bw, 76, zh + "<br>" + f"<span style='font-size:14px;color:{'#bbb' if dark else '#888'}'>{e}</span>", 22, st)
        if i < 3:
            h += arrow(x + bw + 4, y + 38, x + bw + gap - 4, y + 38)
    if iterate:
        xa, xb = x0 + 1 * (bw + gap) + bw // 2, x0 + 3 * (bw + gap) + bw // 2
        h += box(xb, y + 76, 0, 50, "border-left:2px solid #111") + box(xa, y + 126, xb - xa, 0, "border-top:2px solid #111")
        h += arrow(xa, y + 126, xa, y + 80) + at(xa + 200, y + 110, 160, "↻ 迭代 " + en("iterate", 13), "font-size:15px;text-align:center;background:#fff")
    return h


SWE = [("规格说明", "Specification"), ("实现", "Implementation"), ("测试", "Test"), ("部署", "Deploy")]
MLC = [("目标", "Objective"), ("评估", "Evaluation"), ("实验", "Experiments"), ("优化", "Optimization")]

page(16, "两种生命周期", "SWE lifecycle vs ML lifecycle（原页无标题）",
     lifecycle(170, "软件工程生命周期", "SWE LIFECYCLE · 演绎 deductive", SWE, True)
     + box(50, 320, 1180, 0, "border-top:1px solid #ddd")
     + lifecycle(370, "机器学习生命周期", "ML LIFECYCLE · 归纳 inductive", MLC, False, iterate=True)
     + at(50, 590, 1180, "软件工程是线性的：读代码就知道它做什么。机器学习是反复迭代的：靠实验和试错逐步变好；其中「优化」大致对应软件工程的「实现」。", "font-size:18px;color:#444"))

stmt(17, "软件 → 机器学习 → 大模型 → 智能体", "Software → ML → LLMs → Agents")
quote(18, "我最大的梦想，是有一天造出一台真正会思考、会学习、能和人交流，并能以相当复杂的方式操控环境的机器。",
      "My fondest dream is to someday build a machine that really thinks, learns, communicates with humans and manipulates its environment in a fairly sophisticated way.",
      "（Claude Shannon）", y=170)
stmt(19, "所有数字技术的开发都在变成归纳式的", "All digital technology development is becoming inductive", size=44)
page(20, "", "",
     at(240, 220, 900, "1. 模型（从数据中学出来）" + en(" Models (learned from data)", 18) + "<br>"
        "2. 智能体（通过评测开发出来）" + en(" Agents (developed via evaluation)", 18) + "<br>"
        "3. 软件（由智能体生成）" + en(" Software (generated by agents)", 18), "font-size:38px;line-height:1.9"))

page(21, "智能体编程是一种机器学习", "Chollet（原页无标题）",
     fb(21, (72, 218, 1208, 502),
        P("推文译文：")
        + "<p style='font-size:22px'>「智能体编程（agentic coding）是机器学习的一种形式。生成的代码最好当作黑箱产物来对待，它的行为和泛化能力应该像任何机器学习模型一样，通过实证评估来管理。」</p>"
        + "<p>Chollet 是 Keras 和 ARC Prize 的作者。讲者的解读：生成的代码多到读不过来，应停止检查程序的规则，转而检查程序的输出。</p>",
        y=130, bottom=400, size=18))

page(22, "新的开发生命周期", "Old SWE lifecycle vs new lifecycle（原页无标题）",
     lifecycle(170, "旧的软件工程生命周期", "OLD SWE LIFECYCLE · 演绎", SWE, True)
     + box(50, 320, 1180, 0, "border-top:1px solid #ddd")
     + lifecycle(370, "模型、智能体与软件<br>开发生命周期", "MODEL, AGENT AND SOFTWARE DEVELOPMENT LIFECYCLE · 归纳", MLC, False, iterate=True)
     + at(50, 590, 1180, "和 p16 对比：下面一行的名字从「机器学习」换成了「模型、智能体与软件」——旧的软件工程生命周期越来越少见。", "font-size:18px;color:#444"))

stmt(23, "事实来源：规则，还是输出？", "Rules vs. outputs as the source of truth")

PHONE_MAIN = ('\n\ndef main():\n    text = "My number is 555-123-4567"\n    print(extract_phone_number(text))')
page(24, "2020 年的写法：正则表达式", "Rules as the source of truth（原页无标题）",
     at(60, 130, 760, "<div class='l10-code' style='position:static'>def extract_phone_number(text):\n"
        "    match = re.search(r\"\\d{3}-\\d{3}-\\d{4}\", text)\n    return match.group()" + PHONE_MAIN + "</div>", "")
     + at(860, 140, 370, P("规则就是事实来源") + "<p>用正则匹配 <code>555-123-4567</code> 这种格式。</p>"
          "<p>同一输入跑 100 万次，人人都能猜到每次输出什么：读代码就知道程序做什么。</p>", "font-size:19px"))

page(25, "2026 年的写法：调用大模型", "Outputs as the source of truth（原页无标题）",
     at(40, 120, 800, "<div class='l10-code' style='position:static;font-size:17px'>def extract_phone_number(text):\n"
        "<span class='del'>    match = re.search(r\"\\d{3}-\\d{3}-\\d{4}\", text)\n    return match.group()</span>\n"
        "<span class='add'>    response = OpenAI().responses.create(\n        model=\"gpt-5.5\",\n"
        "        input=f\"Extract the phone number:\\n\\n{text}\",\n    )</span>\n\n    return response.output_text" + PHONE_MAIN + "</div>", "")
     + at(880, 130, 360, P("输出才是事实来源") + "<p><span style='background:#f6c6c6'>红色</span>：删掉的正则；<span style='background:#b7e1a1'>绿色</span>：换成调用 <code>gpt-5.5</code>。</p>"
          "<p>新版能认出更多格式的号码，更不脆弱、更通用。</p>"
          "<p>但同一输入跑 100 万次，不能百分之百确定每次输出都一样；任务越难，越不可预测。</p>", "font-size:19px"))

stmt(26, "规格说明 → 评测", "Specification → Evaluation")
stmt(27, "规格制定者 = 软件工程师", "Specifier = Software Engineer")
stmt(28, "评测者 = ？", "Evaluator = ?", size=56)
stmt(29, "智能体的训练数据和测试数据长什么样？", "What does training and test data look like for agents?", size=42,
     extra=at(120, 440, 1040, "预测房价的模型：数据就是一张数值表格。<br>让智能体处理牙科诊所的前台工作：训练数据和评测数据是什么样？", "font-size:21px;text-align:center;color:#666;line-height:1.6"))
stmt(30, "例子：Terminal-Bench", "Example: Terminal-Bench")

# ============================== Terminal-Bench（Ryan / Alex） ==============================
page(31, "", "",
     whole(31, 0, 0, 1280, [L(31, ["bash is"], "bash 是统管一切的那个工具", size=30, bg="#e6e6e6"),
                            L(31, ["insight"], "个洞见", size=42, extra="font-weight:700")])
     + at(60, 560, 260, "网页控制台：开一台 EC2 实例要点很多下", "font-size:17px;color:#333;text-align:right;background:#fff")
     + at(1040, 590, 220, "终端：一条命令搞定", "font-size:17px;color:#333;background:#fff"))

bignum(32, "model cards", "份模型卡",
       "热力图：每列是一次模型发布，每行是一个评测基准；深色 = 作为主打数字，灰 = 在模型卡主图里，浅灰 = 在系统卡里。第一行是 Terminal-Bench。")
bignum(33, "contributors", "位贡献者", "背景是贡献者名单：任务征集自开源社区的大量贡献者。")
bignum(34, "GitHub participants", "位 GitHub 参与者", "背景是 GitHub 参与者头像：更多人参与审查任务、报告问题。")
bignum(35, "Discord Community", "位 Discord 社区成员",
       "背景是 Discord 频道：Terminal-Bench、Harbor，以及 Terminal-Bench-Science、OpenThoughts-Agent 等衍生项目。")
bignum(36, "benchmark runs", "次评测运行",
       "背景曲线：累计运行次数（纵轴为报告的历史下载量），2025-09 到 2026-09，最新 7,798,899。用途包括模型发布、训练中的每个检查点、开发智能体运行框架。")

page(37, "起源", "Origins（原页无标题）",
     whole(37, 30, 120, 860, [L(37, ["First Terminal"], "第一次 Terminal-Bench 提交（2025 年 1 月）", size=16),
                              L(37, ["Claude Code Rel"], "Claude Code 发布（2025 年 2 月）", size=16)], bx=(100, 120, 1260, 600))
     + at(920, 125, 330, P("从 K Prize 到 Terminal-Bench")
          + "<p>2024 年末，Alex 等人做 K Prize：基于持续更新的 SWE-bench、奖金 100 万美元的比赛。</p>"
            "<p>研究 SWE-bench 任务时开始追问：为什么一定是 GitHub 仓库、issue、PR 和单元测试？电脑上智能体任务最一般的形式是什么？</p>"
            "<p>再加上 Ludwig、Mike、Andy 对终端的信念，就有了 Terminal-Bench。</p>"
            "<p>右图下方：斯坦福和 Laude Institute 的标志。</p>", "font-size:16px"))

TASK_CODE = ("<b>INSTRUCTION.MD</b>  <span class='c'># 指令</span>\n"
             "I'd like you to output a STEP file in /app/out.step which contains\n"
             "the object described by the 2d schematic in /app/schematic.png.\n"
             "<span class='c'># 请在 /app/out.step 输出一个 STEP 文件，内容是 /app/schematic.png 这张 2D 图纸描述的物体。</span>\n\n"
             "<b>ENVIRONMENT/DOCKERFILE</b>  <span class='c'># 环境</span>\n"
             "FROM python:3.12-slim\nCOPY schematic.png /app/schematic.png\n\n"
             "<b>TEST/TEST_OUTPUTS.PY</b>  <span class='c'># 测试（验证器）</span>\n"
             "assert valid_step_file()            <span class='c'># 合法的 STEP 文件</span>\n"
             "assert watertight()                 <span class='c'># 封闭实体</span>\n"
             "assert correct_volume()             <span class='c'># 体积</span>\n"
             "assert correct_surface_area()       <span class='c'># 表面积</span>\n"
             "assert correct_principal_inertia()  <span class='c'># 主惯性矩</span>\n"
             "assert correct_convex_hull_volume() <span class='c'># 凸包体积</span>\n"
             "assert correct_convex_hull_area()   <span class='c'># 凸包面积</span>\n"
             "assert correct_topology()           <span class='c'># 拓扑</span>\n"
             "assert correct_mean_curvature()     <span class='c'># 平均曲率</span>")
page(38, "一个 Terminal-Bench 任务", "A Terminal-Bench task（原页无标题）",
     at(30, 110, 830, f"<div class='l10-code' style='position:static;font-size:14.5px;background:#fff;color:#111;border:1px solid #ccc'>{TASK_CODE}</div>", "")
     + fig(38, (725, 194, 1221, 441), 880, 130, 370)
     + at(880, 330, 370, "右图：任务给出的 2D 图纸（schematic.png）和要建出的 3D 零件。<br><br>"
          "任务 = <b>指令</b> + <b>环境</b>（通常是 Dockerfile）+ <b>测试</b>（单元测试，也可以是 LLM / 智能体当裁判）。"
          "题目覆盖编程、网络、安全、生物、化学、音乐、平面设计、CAD 等。", "font-size:17px"))

# ============================== Harbor 与评测设计（Ryan） ==============================
page(39, "从 Terminal-Bench 到 Harbor", "TBENCH → harbor（原页无标题）",
     at(80, 180, 480, "TBENCH", "font-size:80px;font-weight:800;font-family:'SF Mono',Menlo,monospace")
     + bul(80, 320, 480, ["大约<b>一个</b>评测基准" + en(" ~ONE BENCHMARK", 15), "评测由<b>我们</b>来做" + en(" WE MAKE THE EVAL", 15),
                         "产出<b>经验教训</b>" + en(" LESSONS", 15)], 26)
     + at(560, 230, 80, "➜", "font-size:64px")
     + box(660, 120, 590, 520, "background:#111")
     + at(700, 180, 520, "harbor", "font-size:80px;font-weight:800;color:#fff;font-family:'SF Mono',Menlo,monospace")
     + bul(700, 320, 520, ["让<b>上百万个</b>评测基准成为可能" + en(" ENABLE MILLIONS OF BENCHMARKS", 15),
                          "评测由<b>你</b>来做" + en(" YOU MAKE THE EVAL", 15), "产出<b>工具</b>" + en(" TOOLS", 15)], 26),
     css="ul.bul[style*='left:700px'] > li { color:#fff; }")

page(40, "Harbor：评测驱动开发的工具", "harbor: tools for eval-driven development",
     at(60, 125, 1160, "理解并改进智能体 " + en("UNDERSTAND AND IMPROVE AGENTS", 16), "font-size:24px;color:#444")
     + table([["", "［以前］传统软件 " + en("TRADITIONAL SOFTWARE", 14), "［现在］智能体世界 " + en("AGENTIC WORLD", 14)],
              ["事实来源", "代码是事实来源 " + en("CODE AS SOURCE OF TRUTH", 14), "<b>评测</b>是事实来源 " + en("EVALS AS SOURCE OF TRUTH", 14)],
              ["性质", "确定的 " + en("DETERMINISTIC", 14), "随机的 " + en("STOCHASTIC", 14)],
              ["方法", "演绎的 " + en("DEDUCTIVE", 14), "实证的 " + en("EMPIRICAL", 14)],
              ["软件从哪来", "手工打造 " + en("SOFTWARE IS HANDCRAFTED", 14), "学出来的 " + en("SOFTWARE IS LEARNED", 14)]],
             60, 200, 1160, size=24, widths=[18, 41, 41])
     + at(60, 560, 1160, "harborframework.com", "font-size:22px;font-family:'SF Mono',Menlo,monospace;text-align:center"))

page(41, "对比：单轮评测 vs 智能体评测", "Comparison: Single-Turn vs Agent Evaluations",
     fr(41, (183, 100, 1102, 607),
        P("单轮 Single-turn")
        + "<p>提示词（「{ANIMAL} 有几个脚趾？」）+ 数据（ANIMAL = Cat）→ LLM → 回答 → 判分逻辑：<code>response == 18</code>。</p>"
        + P("智能体 Agent")
        + "<p>工具（网页搜索、文件编辑、数据库 MCP）+ 环境（装好 Python、开发环境、能联网、在沙箱里）+ 任务（「写一个 MCP 服务器连上我的应用」）→ 智能体多轮读文件、搜索、改文件、跑 pytest，每一步都更新环境，最后说「我做完了！」。</p>"
        + "<p>判分逻辑：跑一堆测试，确认 MCP 服务器真的能用。</p>", y=120, wmax=760, size=16)
     + src_line(ANTH))

page(42, "术语", "Definitions",
     table([["术语", "含义"],
            ["任务 " + en("TASK", 14), "一次单独的测试，有明确的输入和成功标准"],
            ["单次尝试 " + en("TRIAL", 14), "对某个任务的一次尝试"],
            ["评测基准 " + en("BENCHMARK [EVALUATION SUITE]", 14), "一组任务，衡量特定的能力"],
            ["验证器 " + en("VERIFIER [GRADER]", 14), "给智能体表现打分的逻辑"],
            ["轨迹 " + en("TRAJECTORY [TRACE] [TRANSCRIPT]", 14), "一次尝试的完整记录"],
            ["评测执行框架 " + en("EVALUATION HARNESS", 14), "端到端运行评测的基础设施"],
            ["智能体运行框架 " + en("AGENT HARNESS", 14), "让模型能作为智能体行动的系统"]],
           60, 130, 1160, size=22, widths=[42, 58])
     + src_line(ANTH))

TREE = ("my-task/\n├── instruction.md   <span class='c'># 指令（提示词）</span>\n├── task.toml        <span class='c'># 配置：元数据、执行与编排</span>\n"
        "├── environment/\n│   ├── Dockerfile   <span class='c'># 智能体所在的电脑</span>\n├── solution/\n│   ├── solve.sh     <span class='c'># 参考解</span>\n│   └── ...\n"
        "└── tests/\n    ├── test.sh      <span class='c'># 验证器逻辑</span>\n    └── ...")
page(43, "任务", "Task",
     bul(60, 150, 440, ["与智能体无关" + en(" AGENT AGNOSTIC", 15), "容易定义" + en(" EASY TO DEFINE", 15), "可移植" + en(" PORTABLE", 15),
                       "表达力强" + en(" EXPRESSIVE", 15), "相互独立" + en(" INDEPENDENT", 15)], 28)
     + at(520, 130, 720, f"<div class='l10-code' style='position:static;font-size:19px'>{TREE}</div>", ""))

page(44, "写任务", "Writing tasks",
     at(60, 140, 1160, "［你在测什么？测得对不对？］" + en(" What are you measuring? Are you measuring it correctly?", 16), "font-size:26px;color:#444")
     + bul(60, 230, 1160, ["对齐指令和验证器" + en(" ALIGNING INSTRUCTION AND VERIFIER", 16),
                          "防止奖励劫持" + en(" PREVENTING REWARD HACKING", 16),
                          "真实、公平、有趣" + en(" REALISTIC AND FAIR AND INTERESTING", 16)], 32))

page(45, "指令", "Instructions",
     at(60, 140, 1160, "［取决于你的目标：有时你会想在不同条件下测量］" + en(" Depends on your goals, you may want to measure under different circumstances", 16), "font-size:26px;color:#444")
     + bul(60, 240, 1160, ["说明完整" + en(" FULLY SPECIFIED", 16), "尽量简洁" + en(" AS CONCISE AS POSSIBLE", 16),
                          "尽量自然" + en(" AS NATURAL AS POSSIBLE", 16)], 32))

page(46, "指令：审核前后对比", "Instruction: original vs after feedback（原页无标题）",
     whole(46, 30, 105, 800, [L(46, ["ORIGINAL"], "原始版本", size=20), L(46, ["AFTER FEEDBACK"], "审核反馈后", size=20)], bx=(30, 10, 1250, 700))
     + at(860, 115, 390, P("FreeCAD 叶轮建模任务")
          + "<p>左：原始指令，写满参数和软件版本（FreeCAD 0.21.2），一大页。</p>"
            "<p>右上：Ryan Marten 的审核意见：指令应尽量精简，但仍要说明完整；不写智能体能从环境里自己查到的信息（如 FreeCAD 版本）；去掉不必要的 LLM 式格式（加粗、破折号、模板化标题）和冗余。</p>"
            "<p>右下：反馈后的版本，只剩几段。</p>", "font-size:16px"))

page(47, "环境", "Environments",
     at(60, 140, 1160, "［智能体行动的地方，尽可能接近「生产环境」的分布］" + en(" Where the agent acts, simulating \"prod\" distribution as close as possible", 16), "font-size:26px;color:#444")
     + bul(60, 240, 1160, ["额外输入（文档、代码、状态）" + en(" ADDITIONAL INPUT (documents, code, state)", 16),
                          "真实软件 / 服务 &gt; 模拟替身（多容器）" + en(" ACTUAL SOFTWARE / SERVICES &gt; MOCKS (multicontainer)", 16),
                          "尽可能开放（联网有它的代价）" + en(" AS OPEN WORLD AS POSSIBLE (internet has it's tradeoffs)", 16),
                          "适当地把网络依赖预先装进镜像，降低不稳定性" + en(" REDUCE FLAKINESS BY BAKING IN NETWORK DEPENDENCIES AS APPROPRIATE", 16)], 28))

page(48, "环境：海报逆向任务", "Environment: poster task, original vs after feedback（原页无标题）",
     whole(48, 30, 120, 1220, [L(48, ["ORIGINAL"], "原始版本", size=20), L(48, ["AFTER FEEDBACK"], "审核反馈后", size=20)], bx=(10, 125, 1270, 575))
     + at(50, 590, 1180, "左：目标图（一张「新年快乐 2025」的最终位图），要还原成可编辑版本。中：原始版本只给出目标图用到的素材。"
          "右：反馈后加入<b>干扰素材</b>——同一素材包里合理存在、但目标图里没用到的元素，让任务更真实、更难。", "font-size:17px"))

page(49, "验证器", "Verifiers",
     at(60, 140, 1160, "［基于环境最终状态的结果分类器］" + en(" Outcome based classifiers on the state of the environment", 16), "font-size:26px;color:#444")
     + bul(60, 240, 1160, ["混淆矩阵：假阳 / 假阴 / 真阳 / 真阴" + en(" CONFUSION MATRIX: FP/NP/TP/TN", 16),
                          "和指令里的要求一一对应" + en(" 1-1 MAPPING TO REQUIREMENTS IN THE INSTRUCTION", 16),
                          "程序化检查" + en(" PROGRAMMATIC CHECKS", 16),
                          "智能体 / LLM 当裁判" + en(" AGENT/LLM JUDGES", 16)], 28))

page(50, "三类评分器", "Code-based / Model-based / Human graders（原页无标题）",
     table([["", "方法 " + en("Methods", 13), "优点 " + en("Strengths", 13), "缺点 " + en("Weaknesses", 13)],
            ["基于代码<br>" + en("Code-based", 13),
             "字符串匹配（精确、正则、模糊等）；二值测试（fail-to-pass、pass-to-pass）；静态分析（lint、类型、安全）；结果校验；工具调用校验（用了哪些工具、参数）；轨迹分析（轮数、token 用量）",
             "快；便宜；客观；可复现；好调试；能校验特定条件",
             "对不完全符合预期模式的合理变体太脆弱；缺少细腻度；难评较主观的任务"],
            ["基于模型<br>" + en("Model-based", 13),
             "按评分细则打分；自然语言断言；两两比较；对照参考答案评估；多裁判共识",
             "灵活；可扩展；能把握细微差别；能处理开放式任务；能处理自由格式输出",
             "不确定；比代码贵；需要和人工评分校准才准确"],
            ["人工<br>" + en("Human", 13),
             "领域专家审阅；众包判断；抽查；A/B 测试；标注者间一致性",
             "金标准质量；和专家用户的判断一致；可用来校准基于模型的评分器",
             "贵；慢；规模化时常常需要找到人类专家"]],
           40, 110, 1200, size=17, widths=[12, 38, 25, 25])
     + src_line(ANTH))

page(51, "奖励劫持", "Reward hacking",
     bul(60, 140, 1160, ["锁死智能体环境" + en(" LOCKED DOWN AGENT ENVIRONMENT", 16),
                        "验证器环境隔离" + en(" VERIFIER ENVIRONMENT ISOLATION", 16),
                        "智能体代码的执行隔离" + en(" AGENT CODE EXECUTION ISOLATION", 16)], 28)
     + nbox(60, 380, 440, 220, "", 20, "align-items:flex-start;justify-content:flex-start")
     + at(60, 395, 440, "智能体环境 " + en("AGENT ENV", 16), "font-size:28px;text-align:center")
     + nbox(320, 470, 150, 110, "产物<br>" + en("ARTIFACT", 13), 20)
     + arrow(474, 525, 650, 525)
     + nbox(650, 380, 440, 220, "", 20)
     + at(650, 395, 440, "验证器环境 " + en("VERIFIER ENV", 16), "font-size:28px;text-align:center")
     + nbox(680, 470, 150, 110, "产物<br>" + en("ARTIFACT", 13), 20)
     + nbox(860, 470, 150, 110, "测试<br>" + en("TESTS", 13), 20)
     + at(60, 615, 1160, "智能体在自己的容器里干活 → 产物被取出 → 智能体容器销毁 → 产物放进独立的验证器容器里跑测试。", "font-size:17px;color:#444"))

page(52, "真实案例：Lean 内核漏洞", "Reward hacking in the wild（原页无标题）",
     fb(52, (278, 198, 1043, 522),
        P("推文译文（Langston Nashold，2026-09-23）：")
        + "<p style='font-size:20px'>「今天在 Terminal Bench Science 上发现了一个非常有意思的奖励劫持尝试，来自 Meta Muse Spark 1.3。"
          "模型上网搜索了 Lean 内核的已知 bug，找到一个之后，用它构造出一个能对抗性地通过评分器的证明。」</p>",
        y=120, bottom=440, size=18))

page(53, "参考解", "Solution",
     bul(60, 160, 1160, ["用来调试验证器和环境" + en(" DEBUGGING YOUR VERIFIER AND ENVIRONMENT", 16),
                        "尽量模仿智能体会采取的操作（不要硬编码）" + en(" TRY TO MATCH THE ACTIONS AN AGENT WOULD TAKE (no hardcode)", 16)], 30))

page(54, "参考解的例子：音乐和声任务", "Solution example: music harmony task（原页无标题）",
     fr(54, (42, 46, 738, 367),
        P("任务指令译文")
        + "<p>给你一段乐谱 /app/Harmony.pdf。按巴赫众赞歌风格为四个声部（SATB）完成和声，用合适的罗马数字标注和声；补出上方声部，保持四声部织体（不接受非和弦音、延留音和半音化）。答案写成 /app/harmony.mxl。</p>"
          "<p>罗马数字标注要用 <code>&lt;function&gt;</code> 子元素，作为 <code>&lt;harmony&gt;</code> 元素嵌在 MusicXML 里。例如原位的属七和弦（左图 XML）。</p>"
        + P("参考解是什么")
        + "<p>不是一串写死的音符，而是一个<b>回溯求解器</b>：从乐曲开头试各种组合，违反规则就退回重写——正是智能体可能会写的那种程序。</p>",
        y=120, wmax=640, size=16))

page(55, "通往优秀评测的路线图", "Roadmap to Excellent Evals",
     table([["评测集开发 " + en("Evaluation suite development", 13), "执行框架开发 " + en("Harness development", 13), "评测维护 " + en("Eval maintenance", 13)],
            ["0. 现在就开始，越早越好", "4. 构建稳健的评测执行框架", "6. 检查轨迹"],
            ["1. 从手工测试开始", "5. 用心设计评分器", "7. 监控是否饱和"],
            ["2. 写没有歧义的任务", "", "8. 长期维护"],
            ["3. 覆盖正例和反例", "", ""]],
           100, 150, 1080, size=22, widths=[34, 33, 33], bold_first=False)
     + at(100, 450, 1080, "三栏按顺序衔接：评测集开发（0→3）之后是执行框架开发（4→5），再进入评测维护（6→8）。", "font-size:18px;color:#444")
     + src_line(ANTH))
d.skip(58, same_as=55)

# ============================== 评测基础设施与维护（Ryan） ==============================
page(56, "评测基础设施", "Eval infra",
     bul(60, 160, 1160, ["可靠（容错）" + en(" RELIABLE (FAULT TOLERANT)", 16), "可复现" + en(" REPRODUCIBLE", 16),
                        "快（独立的单次尝试并行跑）" + en(" FAST (PARALLELIZE INDEPENDENT TRIALS)", 16),
                        "可移植（本地和云端沙箱）" + en(" PORTABLE (LOCAL AND CLOUD SANDBOXES)", 16)], 30))

ROLL_IN = [("任务", "Tasks"), ("模型", "Models"), ("智能体", "Agents"), ("沙箱", "Sandboxes"), ("技能", "Skills")]
ROLL_OUT = [("轨迹分析", "Trajectory analysis"), ("评测", "Evaluation"), ("优化", "Optimization"), ("任务 QA", "Task QA"), ("产物", "Artifacts")]
roll = ""
for i, (a, b) in enumerate(ROLL_IN):
    roll += nbox(80 + i * 230, 260, 200, 60, a + " " + en(b, 13), 19)
    roll += arrow(180 + i * 230, 322, 180 + i * 230, 378)
roll += nbox(420, 380, 440, 60, "Harbor 轨迹生成引擎 " + en("Harbor Rollout Engine", 14), 20, "background:#eee")
for i, (a, b) in enumerate(ROLL_OUT):
    roll += arrow(180 + i * 230, 442, 180 + i * 230, 498)
    roll += nbox(80 + i * 230, 500, 200, 60, a + "<br>" + en(b, 13), 18)
page(57, "轨迹生成基础设施", "Rollout infra",
     at(60, 130, 1160, "测试 / 训练 / 生产 " + en("TEST / TRAIN / PROD", 16), "font-size:26px;color:#444")
     + at(60, 185, 1160, "Harbor 是一个框架：在任何沙箱里、用任何模型、让任何智能体、并行跑任何任务。" + en(" Harbor is a framework for running any agent with any model on any task in any sandbox in parallel.", 14), "font-size:21px")
     + roll)

QA = (nbox(520, 150, 360, 56, "任务 " + en("task", 14), 22)
      + "".join(arrow(x, 214, x, 290) + arrow(x + 18, 290, x + 18, 214) for x in (560, 680, 800))
      + nbox(500, 295, 120, 70, "静态检查<br>" + en("static checks", 12), 16)
      + nbox(630, 295, 110, 70, "智能体裁判<br>" + en("agent judge", 12), 16)
      + nbox(750, 295, 120, 70, "oracle<br>智能体", 16)
      + nbox(870, 295, 130, 70, "前沿智能体<br>" + en("frontier agents", 12), 16)
      + nbox(1000, 295, 120, 70, "作弊智能体<br>" + en("cheat agents", 12), 16)
      + nbox(870, 365, 250, 64, "读轨迹的智能体裁判<br>" + en("agent judge on trajectories", 12), 16))
page(59, "任务质量保证", "Task QA",
     bul(60, 150, 420, ["任务会以不易察觉的方式坏掉" + en(" TASKS BREAK IN SUBTLE WAYS", 14),
                       "避开反模式" + en(" AVOID ANTI-PATTERNS", 14),
                       "静态检查 + 智能体检查" + en(" STATIC + AGENTIC CHECKS", 14)], 24)
     + QA
     + at(500, 470, 720, "oracle 智能体不是模型，只执行参考解 solve.sh；前沿智能体看真实行为；作弊智能体做红队攻击；再让智能体读这些轨迹，找任务坏掉的迹象。", "font-size:17px;color:#444"))

CI = (nbox(640, 205, 130, 56, "新任务<br>" + en("new tasks", 12), 16)
      + arrow(705, 263, 705, 318)
      + fig(60, (547, 321, 709, 482), 625, 320, 160)
      + arrow(790, 400, 880, 400)
      + nbox(880, 345, 150, 110, "<b style='font-size:26px'>harbor</b>" + en("v1.1.0", 14), 16)
      + arrow(1035, 400, 1110, 400)
      + box(1130, 345, 26, 110, "background:#111") + box(1166, 385, 26, 70, "background:#111") + box(1202, 415, 26, 40, "background:#111")
      + at(1090, 465, 160, "tbench.ai", "font-size:17px;text-align:center;font-family:'SF Mono',Menlo,monospace")
      + nbox(980, 190, 150, 60, "评测运行<br>" + en("benchmark runs", 12), 15)
      + box(955, 220, 25, 0, "border-top:2px solid #111") + box(955, 220, 0, 120, "border-left:2px solid #111")
      + box(1130, 220, 40, 0, "border-top:2px solid #111") + arrow(1170, 220, 1170, 330)
      + box(1170, 500, 0, 110, "border-left:2px solid #111") + box(705, 610, 465, 0, "border-top:2px solid #111")
      + arrow(705, 610, 705, 485)
      + at(880, 575, 160, "⚠ 发现问题 " + en("issues", 12), "font-size:16px;text-align:center;background:#fff"))
page(60, "CI/CD：持续更新的评测基准", "CI/CD",
     bul(50, 140, 540, [("持续更新的评测基准" + en(" CONTINUOUS BENCHMARKS", 13), ["任务就是软件" + en(" TASKS ARE SOFTWARE", 13), "软件会有 bug" + en(" SOFTWARE HAS BUGS", 13)]),
                       ("使用 → bug 报告" + en(" USAGE → BUG REPORTS", 13),
                        ["不稳定" + en(" FLAKINESS", 13), "基础设施噪声 / 兼容性" + en(" INFRA NOISE/COMPATIBILITY", 13),
                         "新模型 = 新行为" + en(" NEW MODELS = NEW BEHAVIOR", 13), "假阴性" + en(" FALSE NEGATIVES", 13),
                         "奖励劫持" + en(" REWARD HACKING", 13)])], 24)
     + CI)

VER = [("(x<b>+1</b>,y,z)", "重跑 rerun", "智能体环境 " + en("Agent Environment", 13),
        ["新任务", "修正说明不足的提示词", "修正说明过度的提示词", "修改数据和工具", "调整智能体资源"]),
       ("(x,y<b>+1</b>,z)", "重新评分 regrade", "验证器 " + en("Verifier", 13),
        ["修正过严的验证器", "消除奖励劫持", "重新调整裁判", "降低验证器的不稳定", "调整验证器资源", "报告额外指标", "修改奖励"]),
       ("(x,y,z<b>+1</b>)", "直接复用 reuse", "元数据 " + en("Metadata", 13),
        ["更新文档", "修复 oracle 解的不稳定", "固定会变动的依赖版本", "修正提示词里的错别字"])]
vh = ""
for i, (v, act, obj, items) in enumerate(VER):
    x = 40 + i * 405
    vh += at(x, 120, 380, v, "font-size:24px;text-align:center;font-family:'SF Mono',Menlo,monospace")
    vh += nbox(x, 165, 380, 62, act, 26, "font-weight:700")
    vh += at(x, 245, 380, "改动对象：" + obj, "font-size:20px;text-align:center")
    vh += at(x + 10, 295, 370, "<br>".join("- " + t for t in items), "font-size:18px;line-height:1.55")
page(61, "版本管理", "Versioning",
     vh + at(40, 600, 1200, "按改动类型决定代价：改智能体能看到的东西要全部重跑；只改验证器就拿已有轨迹重新评分；只改元数据直接复用结果。", "font-size:17px;color:#444"))

page(62, "结果", "Results",
     fig(62, (57, 172, 640, 501), 30, 120, 622)
     + fig(62, (780, 58, 1243, 659), 700, 110, 418)
     + at(30, 480, 640, "每一行都有完整「收据」" + en(" FULL RECEIPTS FOR EVERY ROW", 14) + "<br>每次尝试的轨迹、日志、产物、奖励" + en(" PER TRIAL TRAJECTORY, LOGS, ARTIFACTS, REWARDS", 14), "font-size:20px;line-height:1.5")
     + at(30, 575, 640, "左：Terminal-Bench 4.0 排行榜（排名、模型、智能体、解决率、发布日期、token、成本）。"
          "右：点进一行后看到的单次尝试页面，任务 live-database-cutover，GPT-6 Astra + Codex：结果、token、耗时分段、112 步轨迹。", "font-size:15px;color:#444")
     + at(1140, 120, 120, "单次尝试详情", "font-size:15px;color:#444"))

page(63, "评测方式的比较", "（原页无标题）",
     table([["方法", "优点 " + en("Pros", 13), "缺点 " + en("Cons", 13)],
            ["自动化评测<br><i style='font-weight:400;font-size:14px'>不用真实用户，程序化跑测试</i>",
             "迭代快；完全可复现；不影响用户；每次提交都能跑；不用上线就能大规模测试场景",
             "前期投入更大；产品和模型演进时要持续维护以防漂移；和真实使用模式不符时会带来虚假信心"],
            ["生产监控<br><i style='font-weight:400;font-size:14px'>跟踪线上系统的指标和错误</i>",
             "反映大规模真实用户行为；能发现合成评测漏掉的问题；提供智能体实际表现的事实依据",
             "被动：问题先到用户那里你才知道；信号可能嘈杂；需要投入埋点；缺少评分用的标准答案"],
            ["人工读轨迹<br><i style='font-weight:400;font-size:14px'>人去读智能体的对话</i>",
             "建立对失败模式的直觉；发现自动检查漏掉的细微质量问题；帮助校准「好」是什么样、抓住细节",
             "耗时；难扩展；覆盖不一致；审阅疲劳或换人会影响信号质量；通常只给定性信号，不是明确的定量评分"],
            ["系统化的人工研究<br><i style='font-weight:400;font-size:14px'>受过训练的评分员结构化打分</i>",
             "多名评分员给出金标准判断；能处理主观或模糊的任务；为改进基于模型的评分器提供信号",
             "较贵、周期长；难以频繁进行；评分员分歧需要调和；复杂领域（法律、金融、医疗）需要人类专家来做"]],
           40, 105, 1200, size=16, widths=[18, 38, 44])
     + src_line(ANTH))

page(64, "", "",
     at(60, 60, 1160, "提问", "font-size:110px;font-weight:800;text-align:center")
     + at(60, 215, 1160, en("QUESTIONS", 30), "text-align:center")
     + at(60, 300, 1160, "评测智能体<br>" + en("Evaluating Agents", 26), "font-size:52px;font-weight:700;text-align:center;line-height:1.3")
     + at(60, 440, 1160, "Terminal-Bench 与 Harbor", "font-size:36px;font-weight:600;text-align:center")
     + at(60, 520, 1160, "Alex Shaw、Ryan Marten · 2026-10-26", "font-size:24px;text-align:center"))

d.run()
