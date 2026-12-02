"""CS329Z Lecture 04 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 04 · 工具使用与函数调用")
crop, fig, page = d.crop, d.fig, d.page

BOTTOM = 655  # 图片底边不超过这里（下面是左下角译制标记）

# 本讲自己的样式：类名加前缀 l4-，不和共享库的绝对定位类重名
CODE_CSS = """
.l4-code { position:absolute; background:#1f1f1f; color:#eee; border-radius:22px; padding:22px 28px;
  font-family:"SF Mono",Menlo,Consolas,monospace; font-size:14.5px; line-height:1.5; white-space:pre; }
.l4-code .c { color:#8fc98f; }
.l4-light { position:absolute; background:#f3f1ee; color:#111; border-radius:10px; padding:14px 18px;
  font-family:"SF Mono",Menlo,Consolas,monospace; font-size:14px; line-height:1.42; white-space:pre; }
.l4-light b.k { color:#8b1a1a; font-family:"PingFang SC",sans-serif; letter-spacing:1px; }
.l4-tab td, .l4-tab th { padding:9px 12px; border-bottom:1px solid #ccc; font-size:19px; text-align:center; font-weight:400; }
.l4-tab th { color:var(--accent); font-size:22px; border-bottom:2px solid var(--accent); }
.l4-tab td.r { text-align:right; font-weight:700; }
.l4-box { position:absolute; border:1.5px solid #333; border-radius:6px; background:#fff; text-align:center;
  display:flex; flex-direction:column; justify-content:center; font-size:19px; line-height:1.35; }
"""


def fit_w(box, y, wmax):
    """在 y 处放图，按 BOTTOM 限高，返回宽度。"""
    bw, bh = box[2] - box[0], box[3] - box[1]
    return min(wmax, int((BOTTOM - y) * bw / bh))


def fr(n, box, notes, y=120, wmax=860, x=30, size=17, gap=30):
    """左图右注。"""
    w = fit_w(box, y, wmax)
    nx = x + w + gap
    return fig(n, box, x, y, w) + at(nx, y + 5, 1250 - nx, notes, f"font-size:{size}px")


def fb(n, box, notes, y=120, w=1180, size=17, x=None):
    """上图下注（图水平居中）。"""
    bw, bh = box[2] - box[0], box[3] - box[1]
    h = int(w * bh / bw)
    x = (1280 - w) // 2 if x is None else x
    return fig(n, box, x, y, w) + at(50, y + h + 15, 1180, notes, f"font-size:{size}px")


def P(t):
    return f'<p class="h">{t}</p>'


def card(x, y, w, h, html, bg="#f3f1ee", size=20):
    """带底色的卡片（底色视为有意遮盖，版面检查不提醒）。"""
    return at(x, y, w, html, f"background:{bg};height:{h}px;padding:18px 22px;border-radius:10px;font-size:{size}px;line-height:1.5")


def code(x, y, w, h, text, cls="l4-code", size=None):
    """代码块：代码原样保留英文。"""
    st = f"font-size:{size}px;" if size else ""
    return f'<div class="{cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}">{text}</div>'


def box(x, y, w, h, html, style=""):
    return f'<div class="l4-box" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">{html}</div>'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------- 开场：标题页、通知、本讲概览 ----------------
page(1, "CS 329Z：AI 智能体工程", "CS 329Z: Engineering AI Agents",
     fig(1, (1041, 32, 1236, 227), 1060, 40, 170)
     + at(60, 250, 1160, "工具使用", "font-size:64px;font-weight:700;color:var(--accent);text-align:center")
     + at(60, 345, 1160, en("Tool Use", 28), "text-align:center")
     + at(60, 470, 1160, "Diyi Yang", "font-size:32px;text-align:center"))

page(2, "通知", "Announcements",
     bul(60, 160, 1160, ["项目提案示例（见 Canvas）",
                         ("算力额度 Compute credit", ["非常感谢 Google、Tinker、Laude", "后续还有更多"]),
                         "作业 1 今天发布",
                         "项目提案 <b>10 月 9 日（周五）</b>截止"], 28))

AGENDA = [("收尾 RAG", "Wrap up RAG", 5), ("为什么需要工具？", "Why tools?", 5), ("什么是工具？", "What are tools?", 5),
          ("学会调用工具：Toolformer", "Learning to call tools: Toolformer", 15),
          ("扩展到大量工具：Gorilla", "Scaling to many tools: Gorilla", 10),
          ("标准接口：REST、函数调用、MCP", "Standard interfaces: REST, function calling, MCP", 15),
          ("评估工具使用：BFCL、ToolBench、τ-bench", "Evaluating tool use: BFCL, ToolBench, τ-bench", 15)]
page(3, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, 0, top=135, gap=10)
     + at(60, 530, 1160, "<b class='red'>学习目标：</b>理解 LLM 为何需要工具、模型怎样学会调用、工具怎样通过标准接口暴露，以及怎样评估工具使用<br>"
          + en("Learning Objective: understand why LLMs need tools, how models learn to call them, how tools are exposed through standard interfaces, and how tool use is evaluated", 16),
          "font-size:23px;line-height:1.5"))
for _n, _done in ((14, 1), (21, 3), (36, 4), (46, 5), (57, 6)):
    page(_n, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, _done, top=150, gap=20))


# ---------------- 一、收尾 RAG ----------------
def rag_issues(n):
    page(n, "RAG 的问题", "Issues with RAG",
         card(40, 130, 380, 500, P("检索侧 " + en("Retrieval-side", 15))
              + "<p style='margin-top:18px'><b>召回上限</b><br>缺失的证据限制了智能体</p>"
                "<p style='margin-top:14px'><b>索引过时</b><br>嵌入没有更新</p>"
                "<p style='margin-top:14px'><b>权限泄露</b><br>用了无权访问的内容</p>", bg="#dde8f3", size=21)
         + card(450, 130, 380, 500, P("阅读侧 " + en("Reader-side", 15))
                + "<p style='margin-top:18px'><b>迷失在中间</b><br>位置偏差</p>"
                  "<p style='margin-top:14px'><b>分心</b><br>相似但无关的内容</p>"
                  "<p style='margin-top:14px'><b>证据冲突</b><br>来源之间或与模型知识冲突</p>", bg="#f8ddd3", size=21)
         + card(860, 130, 380, 500, P("循环侧 " + en("Loop-side", 15))
                + "<p style='margin-top:18px'><b>错误累积</b><br>早期错误影响后续决策</p>"
                  "<p style='margin-top:14px'><b>没有停止规则</b><br>缺少明确的结束条件</p>"
                  "<p style='margin-top:14px'><b>提示注入</b><br>检索到的文本操纵智能体</p>", bg="#e1efd6", size=21))


rag_issues(4)

page(5, "问题：能用多少篇文档？", "Problem: How many documents can we use?",
     at(56, 130, 1160, "为什么不干脆检索一大堆文档，全部交给语言模型？" + en(" Why not get lots of documents and pass it to the LM?", 17), "font-size:26px")
     + fr(5, (43, 224, 1037, 640),
          P("输入上下文（中译）")
          + "<p>只用给定的搜索结果（其中有些可能不相关）为问题写一个高质量答案。</p>"
          + "<p>文档 [1]（标题：科技领域的亚裔美国人）……</p>"
          + "<p><b>文档 [2]（标题：诺贝尔物理学奖得主列表）第一届诺贝尔物理学奖于 1901 年授予德国的 Wilhelm Conrad Röntgen……</b></p>"
          + "<p>文档 [3]（标题：科学家）……Ramón y Cajal 于 1906 年获诺贝尔奖……</p>"
          + "<p>问题：谁获得了第一届诺贝尔物理学奖？</p>"
          + P("期望答案") + "<p>Wilhelm Conrad Röntgen</p>", y=200, wmax=780, size=16))

page(6, "语言模型无法关注整个上下文", "LM's can't pay attention to the entire context [Liu+ 2023]",
     fb(6, (11, 153, 1206, 571),
        "三张图：检索到的文档总数分别为 10 篇（约 2K token）、20 篇（约 4K token）、30 篇（约 6K token）；横轴是<b>含答案文档的位置</b>，纵轴是准确率。"
        "多数模型曲线呈 U 形：答案在开头或结尾时最好，在中间时最差。<br>"
        "<b>闭卷最好成绩</b>（不给文档）：GPT-3.5-Turbo，约 56%　·　<b>Oracle 最好成绩</b>（只给相关文档）：GPT-3.5-Turbo，约 88.5%", y=125, w=1100, size=18))

page(7, "实践中：语言模型用不了很多文档", "In practice: LMs cannot use many documents",
     bul(50, 170, 470, ["检索器性能（黄线）缓慢上升到 <b>90% 召回率</b>",
                        "RAG 性能（其他线）很快饱和：<b>10–20 篇文档</b>之后就不再上升"], 27)
     + fig(7, (541, 142, 1172, 700), 560, 120, 540)
     + at(1110, 300, 160, "横轴：检索到的文档数<br>纵轴：指标<br>黄线：contriever 召回率", cls="cap", style="font-size:14px"))

page(8, "LLM 的引用与幻觉", "LLMs citation and hallucinations",
     bul(50, 150, 380, ["RAG 独有的好处：<b>引用来源</b>",
                        "这些引用本身也是 LLM 生成的",
                        "所以引用<i>也可能是幻觉</i>……这种情况有多常见？"], 25)
     + fig(8, (429, 187, 1242, 622), 440, 150, 810)
     + at(440, 600, 810, "例：用 Bing Chat 规划两天的多伦多行程。回答里每句话后面带编号引用（1–5），对应下方的来源网站；箭头标出同一来源被多处引用。", cls="cap"))

page(9, "LLM 的引用与幻觉", "LLMs citation and hallucinations (Liu et al., 2023)",
     bul(50, 150, 400, ["RAG 独有的好处：引用来源",
                        "这些引用本身也是 LLM 生成的",
                        "所以引用也可能是幻觉……这种情况有多常见？"], 23)
     + at(480, 120, 760, "<b>输出容易读、评分者觉得有用（1–5 分）</b>", "font-size:18px")
     + fig(9, (494, 145, 1089, 428), 480, 150, 560)
     + at(480, 420, 760, "<b>但引用的精确率和召回率都很低……</b>", "font-size:18px")
     + fig(9, (494, 447, 1045, 711), 480, 448, 520)
     + at(1060, 160, 200, "左上：感知有用性<br>右上：流畅度<br>左下：引用精确率（%）<br>右下：引用召回率（%）<br><br>平均：有用性 4.50、流畅度 4.48；引用精确率 74.5、召回率 51.5", cls="cap", style="font-size:15px"))

page(10, "LLM 的引用与幻觉", "LLMs citation and hallucinations",
     fr(10, (28, 112, 1280, 705),
        P("左：GPTZero 调查")
        + "<p>GPTZero 分析了 4841 篇 NeurIPS 2025 录用论文，发现至少 100 篇有确认的幻觉引用。</p>"
        + P("右：ICLR《对幻觉引用采取行动》")
        + "<p>ICLR 对所有投稿做了自动 LLM 内容检测；发现很多投稿引用了不存在的文献或书目信息严重错误。</p>"
        + "<p>系统自动抽取引用、对照多个书目数据库和网页搜索检查；误报率较高，所以由领域主席先人工复核，项目主席再逐一核对，每篇被标记的论文至少三人审查。</p>"
        + "<p>确认含幻觉引用的论文一律<b>直接拒稿</b>（desk reject），并设申诉渠道。</p>", y=115, wmax=830, size=15))

page(11, "压力测试 Claude 2.1 200K：「大海捞针」", "（原页无标题）",
     fr(11, (0, 7, 1272, 713),
        "<p>任务：让 Claude 2.1 在不同上下文长度、不同文档深度下检索一个事实。</p>"
        "<p>横轴：上下文长度（1K–200K token）；纵轴：事实放在文档里的深度（顶部 → 底部）。</p>"
        "<p>绿色 = 检索准确率 100%，红色 = 0%。</p>"
        "<p>右侧标注（中译）：Claude 2.1 200K 的检索准确率随上下文变长而<b>逐渐下降</b>。</p>"
        "<p>底部说明（中译）：在文档中放一个事实，让 Claude 2.1（200K）检索，用 GPT-4 评估准确率；共测 35 个文档深度 × 35 个上下文长度；深度按 sigmoid 分布取值。</p>",
        y=110, wmax=950, size=15))

page(12, "压力测试 GPT-4 128K：「大海捞针」", "（原页无标题）",
     fr(12, (9, 10, 1271, 668),
        "<p>同样的测试换成 GPT-4（1106-preview），上下文 1K–128K token。</p>"
        "<p>大部分格子是绿色；从约 <b>73K</b> 起开始出现红色和黄色。</p>"
        "<p>右侧标注（中译）：事实放在文档 <b>10%–50% 深度</b>时，GPT-4 的检索准确率在长上下文下<b>开始下降</b>。</p>"
        "<p>底部说明（中译）：共测 15 个文档深度 × 15 个上下文长度；较长的上下文各跑 2 次，以增加样本量。</p>",
        y=110, wmax=950, size=15)
     + src_line("https://github.com/gkamradt/needle-in-a-haystack"))

rag_issues(13)


# ---------------- 二、为什么需要工具 ----------------
page(15, "LLM 解决不了这个？", "LLMs Cannot Solving That?",
     fr(15, (44, 154, 1192, 640),
        "<p><b>左</b>：问 GPT-4「现任美国总统是谁？」，它答没有实时数据。问「999 乘 867」，给出的积不对。</p>"
        "<p>标注（中译）：「通用人工智能的火花」（GPT-4）能解吗？GPT-4 在乘法上只有 <b>59% 准确率</b>。</p>"
        "<p><b>右</b>：o1-mini 的乘法准确率热图。横轴 / 纵轴是两个乘数的位数（1–20）；绿色高、红色低。位数越多，越往右下越红。</p>",
        y=115, wmax=900, size=16)
     + src_line("https://x.com/yuntiandeng/status/1836114401213989366"))

page(16, "任务越复杂，LLM 越吃力", "LLMs Struggle as Task Complexity Increases",
     fb(16, (44, 159, 1122, 542),
        "零样本准确率。坐标轴是问题规模：乘法里是两个乘数的位数，谜题（Puzzle）里是房子数和属性数，动态规划（DP）里是序列长度。"
        "例：GPT-4 乘法 1×1 位是 1，5×5 位是 0；GPT-4 做 DP，长度 2 时 0.88，长度 6 时 0.31。（Dziri et al., 2023）", y=130, w=1080, size=18))

page(17, "为什么需要工具？", "Why Tools?",
     at(56, 140, 560, "<b>LLM 算不了的</b><ol style='margin-left:30px;font-size:19px'><li>大规模算术</li><li>多步逻辑推导</li><li>精确、可验证的运算</li></ol>"
        "<b style='display:block;margin-top:14px'>LLM 训练时没见过的</b><ol style='margin-left:30px;font-size:19px'><li>长尾事实</li><li>训练截止之后的事件</li><li>私有和专有数据</li></ol>"
        "<b style='display:block;margin-top:14px'>LLM 够不着的</b><ol style='margin-left:30px;font-size:19px'><li>非语言接口（如 API、数据库）</li><li>物理世界</li><li>实时状态（如时间、价格、传感器）</li></ol>",
        "font-size:24px;line-height:1.45")
     + at(640, 140, 390, "<b>智能体能做的</b><br><span style='font-size:19px'>→ 计算器、代码解释器<br>→ 符号求解器、验证器<br>→ 确定性执行<br><br><br>→ 网页搜索、检索<br>→ 实时 API、新闻源<br>→ 对内部语料做 RAG<br><br><br>→ 函数调用、MCP<br>→ 浏览器、机器人<br>→ 时钟、传感器、行情数据</span>",
          "font-size:24px;line-height:1.45")
     + fig(17, (1035, 225, 1250, 515), 1040, 225, 210))

page(18, "什么是工具？", "What Are Tools?",
     at(60, 220, 520, "LM 使用的工具是一个<b class='red'>函数接口</b>，指向一个在 LM <b class='red'>外部</b>运行的计算机程序；LM 通过生成函数调用和输入参数来使用这个工具。",
        "font-size:30px;line-height:1.6")
     + fig(18, (607, 164, 1200, 577), 630, 170, 600)
     + at(630, 600, 600, "图：<b>extend 扩展</b>——用 get_time() 接触真实世界，得到「下午 3 点」；<b>facilitate 辅助</b>——普通文本生成要四步算 (35.223 × 1.6)² / 7，计算器一步给出 453.7。", cls="cap", style="font-size:14px")
     + src_line("Wang, Cheng, Zhu, Fried, Neubig. What are tools anyway? A survey from the language model perspective. arXiv:2403.15452 (2024)"))

TOOLS_ROWS = [("知识获取 Knowledge access", ["sql_executor(query: str) -> answer: any", "search_engine(query: str) -> document: str", "retriever(query: str) -> document: str"]),
              ("计算活动 Computation activities", ["calculator(formula: str) -> value: int | float", "python_interpreter(program: str) -> result: any", "worksheet.insert_row(row: list, index: int) -> None"]),
              ("与世界交互 Interaction w/ the world", ["get_weather(city_name: str) -> weather: str", "get_location(ip: str) -> location: str", "calendar.fetch_events(date: str) -> events: list", "email.verify(address: str) -> result: bool"]),
              ("非文本模态 Non-textual modalities", ["cat_image.delete(image_id: str) -> None", "spotify.play_music(name: str) -> None", "visual_qa(query: str, image: Image) -> answer: str"]),
              ("专长语言模型 Special-skilled LMs", ["QA(question: str) -> answer: str", "translation(text: str, language: str) -> text: str"])]
rows = "".join(f"<tr><td style='text-align:left;font-size:20px;width:330px'>{a.split(' ', 1)[0]}<br>{en(a.split(' ', 1)[1], 14)}</td>"
               f"<td style='text-align:left;font-size:15px' class='mono'>{'<br>'.join(esc(s) for s in b)}</td></tr>" for a, b in TOOLS_ROWS)
page(19, "工具使用的场景", "Scenarios of Tool Use",
     at(60, 140, 1100, f"<table class='l4-tab' style='width:1100px'><tr><th style='text-align:left'>类别</th><th style='text-align:left'>工具示例</th></tr>{rows}</table>", "font-size:18px"),
     css=CODE_CSS)

page(20, "工具使用的基本例子", "Basic Tool Use Examples",
     at(60, 145, 480, "17,423 × 892 是多少？" + en(" What is 17,423 × 892?", 14), "font-size:24px;border:1.5px solid #999;border-radius:12px;padding:14px 18px;background:#fff")
     + at(60, 255, 480, "It is <span class='hly'>calculate(17423 × 892)</span><br><span style='font-size:16px;color:#555'>（模型生成的文字里嵌着一个工具调用）</span>",
          "font-size:22px;background:#f3f3f3;border-radius:40px;padding:18px 26px;text-align:center")
     + at(80, 380, 460, "<span class='red'>↓ 调用工具 call the tool</span><br>计算器 calculator<br><span class='red'>↓ 返回结果 return result</span>", "font-size:21px;line-height:1.8")
     + at(60, 520, 480, "It is 15,541,316", "font-size:26px;border:1.5px solid #999;border-radius:12px;padding:14px 18px;background:#fff")
     + fig(20, (604, 206, 1255, 576), 600, 140, 640)
     + at(600, 515, 640, "右图：用户问「今天天气怎么样？」模型生成 It is check_weather()，<b>调用远程服务器</b>（weather server）；服务器<b>返回 API 输出</b>，结果<b>替换</b>掉调用，得到「It is sunny today（今天晴）」。",
          cls="cap", style="font-size:16px"))


# ---------------- 三、学会调用工具：Toolformer、ToolkenGPT ----------------
page(22, "LLM 能自学使用工具", "LLMs can teach themselves to use tools (Schick et al., 2023)",
     bul(50, 160, 500, ["Toolformer 训练 LM 自己决定<b>调用哪个 API、什么时候调用、传什么参数</b>，以及怎样最好地把结果融进来。",
                        "用<b>自监督学习</b>，每个 API 只需要少量示范。"], 25)
     + fig(22, (575, 134, 1148, 704), 590, 120, 530)
     + at(1125, 135, 150, "四个例子（中译）：<br><br>QA：问《新英格兰医学杂志》的出版方 → 马萨诸塞医学会<br><br>Calculator：400 / 1400 → 0.29<br><br>MT 翻译：tortuga → turtle（乌龟）<br><br>WikiSearch：查 Brown Act（加州关于公开会议的法律）",
          cls="cap", style="font-size:13px"))

page(23, "Toolformer：候选工具", "Toolformer: Candidate Tools",
     at(60, 140, 1160, "• 问答系统、计算器、搜索引擎、翻译系统、日历。", "font-size:28px")
     + fig(23, (20, 290, 1260, 640), 40, 225, 1200)
     + at(40, 590, 1200,
          "<table style='width:1200px;font-size:16px;text-align:center'><tr>"
          "<td style='width:20%'>问答：「匹兹堡还有什么别名？」→「钢铁之城」</td>"
          "<td style='width:20%'>搜索：「Flodden 战争纪念碑」→「……为纪念 Flodden 战役而建」</td>"
          "<td style='width:20%'>计算器：3435*235/9 → 89691.67</td>"
          "<td style='width:20%'>日历：（无输入）→ 2019 年 3 月 10 日，周四</td>"
          "<td style='width:20%'>翻译：葡萄牙语 → 「泽西岛最好的学校」</td></tr></table>",
          "background:#fff"))

page(24, "Toolformer：方法", "Toolformer: Method",
     bul(60, 140, 1160, ["构造一个新数据集：在原文里加入 API 调用", "用这个新数据集微调 GPT-J（6B）"], 27)
     + fb(24, (14, 332, 1266, 596),
          "流程（中译）：LM 数据集 → ① <b>采样 API 调用</b>（例：候选 c¹ =「匹兹堡还有什么别名？」，c² =「匹兹堡在哪个国家？」）"
          "→ ② <b>执行 API 调用</b>（r¹ = 钢铁之城，r² = 美国）→ ③ <b>过滤 API 调用</b>（c¹ 让损失变小，保留；c² 没有，丢弃）"
          "→ 带 API 调用的 LM 数据集（x* = Pittsburgh is also known as [QA(What …? → Steel City)] the Steel City.）", y=280, w=1180, size=17))

page(25, "Toolformer：(1) 采样 API 调用", "Toolformer: (1) Sample API Calls",
     at(56, 135, 1170, "对输入 <i>x</i>，选出满足 <i>p<sub>i</sub></i> &gt; <i>τ<sub>s</sub></i> 的位置 <i>i</i>，再采样候选 API 调用 <i>c<sub>i</sub></i><sup>1</sup>, <i>c<sub>i</sub></i><sup>2</sup>, … <i>c<sub>i</sub></i><sup>m</sup>。", "font-size:28px")
     + fig(25, (14, 332, 525, 596), 30, 300, 500)
     + card(570, 280, 680, 170,
            "<i>（提示词，中译）你的任务是给一段文本加上对问答 API 的调用 […]</i><br><b>输入：</b>Pittsburgh is known as the Steel City.<br><b>输出：</b>",
            bg="#f5f5f5", size=18)
     + at(570, 470, 680, "模型输出：Pittsburgh is known as <span style='background:#f8d3e3;color:#b0306a'>[QA(\"What other name is Pittsburgh known by?\")]</span> the Steel City.", "font-size:17px")
     + fig(25, (590, 548, 1040, 600), 570, 545, 430)
     + at(1010, 545, 240, "<i>p<sub>i</sub></i>：在位置 <i>i</i> 开始一个 API 调用的概率", cls="cap"))

page(26, "Toolformer：(2) 执行 API 调用", "Toolformer: (2) Execute API Calls",
     at(56, 135, 1170, "然后执行这些 API 调用，过滤掉所有<b>不能降低后续 token 损失 <i>L<sub>i</sub></i></b> 的调用。", "font-size:28px")
     + fb(26, (14, 332, 1266, 596),
          "右侧（中译）：问答 API 收到「匹兹堡还有什么别名？」，返回「钢铁之城」；把调用和结果一起写回文本："
          "Pittsburgh is known as [QA(\"What other name is Pittsburgh known by?\") → the Steel City] the Steel City.", y=290, w=1180, size=18))

page(27, "Toolformer：(3) 过滤 API 调用", "Toolformer: (3) Filter API Calls",
     at(56, 160, 300, "加权交叉熵损失", "font-size:26px")
     + fig(27, (485, 175, 1045, 270), 360, 140, 560)
     + at(56, 290, 600, "比较这个损失的两种情况：", "font-size:24px")
     + fig(27, (50, 378, 298, 420), 56, 340, 248)
     + fig(27, (50, 420, 465, 465), 56, 385, 415)
     + at(320, 348, 400, "<span class='hly'>既有 API 调用，也有执行结果</span>", "font-size:16px")
     + at(56, 437, 640, "<span class='hly'>不调用 API，或调用了 API 但没有结果；取两者较小的</span>", "font-size:16px")
     + at(56, 480, 640, "保留差值超过阈值 <i>τ<sub>f</sub></i> 的 API 调用：", "font-size:24px")
     + fig(27, (50, 590, 270, 635), 56, 530, 220)
     + fig(27, (737, 332, 1266, 596), 740, 300, 520)
     + at(740, 570, 520, "<i>w<sub>j−i</sub></i> 是随距离衰减的权重：离 API 调用越近的 token 权重越大。", cls="cap", style="font-size:16px"))

page(28, "Toolformer：(3) 过滤 API 调用 · 例子", "Toolformer: (3) Filter API Calls - Example",
     fig(28, (12, 234, 761, 596), 20, 150, 740)
     + fig(28, (761, 332, 1266, 596), 780, 150, 470)
     + at(20, 520, 1230,
          "<b>L(前缀) = −log p(the Steel City. | 前缀)</b>，即在给定前缀后生成「the Steel City.」的损失。<br>"
          "A. <b>不调用 API</b>（Pittsburgh is known as）= <b>2.5</b>　·　B. <b>调用但不执行</b>（只写 QA 调用，结果为 ?）= <b>2.1</b>　·　C. <b>执行调用</b>（写上结果 Steel City）= <b>0.8</b><br>"
          "<b>有用性</b> = min(L<sub>A</sub>, L<sub>B</sub>) − L<sub>C</sub> = min(2.5, 2.1) − 0.8 = <b>1.3</b>", "font-size:18px;line-height:1.7"))

page(29, "示例文本与有用性分数", "Example Text and Usefulness Scores",
     fr(29, (56, 178, 1048, 620),
        "<p><b>2.11</b>：「WL 周五开放，[Calendar() → 今天是 2017 年 3 月 9 日，周四] 3 月 10 日，周日 3 月 19 日恢复正常时间。」日历调用帮模型写出正确日期。</p>"
        "<p><b>1.59</b>：「如果金星有类似地球的大气，温度应是 499 K 而不是 735 K，即 [Calculator(735 / 499) → 1.47] 热 1.47 倍。」计算器有用。</p>"
        "<p><b>−1.23</b>：「我上次和 [QA(\"我上次和谁在一起？\") → The Last Time] 他在一起时……」这个问答调用没用，分数为负，会被过滤掉。</p>",
        y=130, wmax=760, size=17))

page(30, "Toolformer 在多类任务上的结果", "Toolformer Result on Diverse Tasks",
     fig(30, (40, 165, 1225, 665), 40, 115, 900)
     + at(965, 130, 290,
          "<p>图例：GPT-J（6B，浅蓝）、<b>Toolformer（6B，深蓝）</b>、GPT-3（175B，橙）</p>"
          "<p>任务（左 → 右）：</p>"
          "<p>事实补全 18.3 / <b>33.3</b> / 24.7</p>"
          "<p>问答 25.3 / <b>31.0</b> / 39.3</p>"
          "<p>数学 7.7 / <b>37.7</b> / 14.7</p>"
          "<p>时间推理 4.0 / <b>27.0</b> / 1.0</p>"
          "<p>多语言 11.0 / <b>11.0</b> / 4.0</p>"
          "<p>6B 的 Toolformer 除问答外都超过 175B 的 GPT-3。</p>", "font-size:17px"))

page(31, "GPT-2 系列模型：用与不用 Toolformer", "GPT-2 Models with and without Toolformer",
     fb(31, (54, 159, 1176, 641),
        "三张图：LAMA、数学基准、问答基准。横轴是模型参数量（百万），纵轴是得分。"
        "蓝线：Toolformer；红线：Toolformer（禁用工具）；紫色虚线：GPT-3。各种规模下，能用工具的版本都更高。", y=120, w=1060, size=18))

page(32, "把工具当成「词」？ToolkenGPT", "View Tools as “Words”? Toolken GPT [Hao et al., 2024]",
     bul(60, 130, 1160, ["把每个工具表示成一个 token（「toolken」），并为它学习一个嵌入。",
                         "一旦触发某个 toolken，LM 就为这个工具补全参数，交给工具执行。"], 22)
     + fig(32, (61, 244, 1167, 670), 40, 240, 870)
     + at(930, 245, 320,
          "<p>左：词表里既有普通词 token，也有知识库（KB）、数学、机器人等 toolken。</p>"
          "<p>右（例）：花园长 64 米、宽 48 米，要分成尽量大的相同正方形，每块面积多大？</p>"
          "<p>推理模式里先用 GCD(64, 48) 得边长 16；到「面积是」时预测出 toolken [square] → ① <b>切换模式</b> → 工具模式按示范补全参数 (16) → ② <b>调用工具</b> 得 256 → ③ <b>填回文本</b>。</p>",
          "font-size:15px"))

STEPS = [("预测出 toolken", "切换模式"), ("暂停生成", "上下文移到一个新提示词"), ("工具模式提示词", "示范用 [tool](args) 语法"),
         ("填入参数", "简单的部分交给上下文学习（ICL）"), ("工具执行", "返回值回到推理模式")]
page(33, "ToolkenGPT 框架", "ToolkenGPT Framework",
     at(56, 140, 1160, "• LLM 预测下一个 token（可能是词，也可能是 toolken）", "font-size:27px")
     + fig(33, (204, 244, 821, 336), 200, 215, 600)
     + "".join(box(50 + i * 238, 400, 210, 170, f"<b>{a}</b><br><span style='font-size:16px;color:#333'>{b}</span>", "background:#dbe8f5;border-color:#bbb")
               + (at(50 + i * 238 + 212, 470, 26, "→", "font-size:20px;color:#888") if i < 4 else "")
               for i, (a, b) in enumerate(STEPS))
     + at(820, 250, 420, "<i>W<sub>ν</sub></i>：词嵌入；<i>W<sub>τ</sub></i>：toolken 嵌入。两者拼在一起做 softmax。", cls="cap", style="font-size:16px"),
     css=CODE_CSS)

TOK_S = ["s", "the", "area", "is", "2", "5", "6", "square", "feet"]
TOK_S2 = ["s′", "the", "area", "is", "<b class='red'>[square]</b>", "[N/A]", "[N/A]", "square", "feet"]
page(34, "学习 toolken 嵌入", "Learning Toolken Embeddings",
     at(56, 140, 1160, "<i>「the area is 256 square feet」（面积是 256 平方英尺）</i>", "font-size:22px")
     + at(60, 200, 1160, "<table style='width:1100px;font-size:21px;text-align:center'>"
          + "<tr>" + "".join(f"<td>{t}</td>" for t in TOK_S) + "</tr><tr><td colspan=9 style='height:20px'></td></tr>"
          + "<tr>" + "".join(f"<td>{t}</td>" for t in TOK_S2) + "</tr></table>", "")
     + at(20, 300, 600, "[square]：toolken，在结果的第一个 token 处预测", "font-size:19px;background:#dbe8f5;color:#1f5fa8;padding:6px 10px;border-radius:6px")
     + at(660, 300, 560, "[N/A]：结果的其余 token，不计入损失", "font-size:19px;background:#dbe8f5;color:#1f5fa8;padding:6px 10px;border-radius:6px")
     + at(820, 400, 400, "只在 toolken 位置计算损失", "font-size:20px;color:var(--accent)")
     + fig(34, (60, 490, 1020, 550), 60, 440, 900)
     + at(76, 570, 1160, "<b>训练数据：</b>带标准工具调用的数据集；合成数据", "font-size:24px"))

page(35, "ToolkenGPT：涉及不同数量的工具", "ToolkenGPT involving different numbers of tools",
     fig(35, (35, 276, 693, 522), 30, 150, 640)
     + fig(35, (704, 153, 1280, 602), 690, 120, 570)
     + at(30, 400, 640,
          "<p><b>左表</b>：GSM8K-XL（4 个工具）和 FuncQA（13 个工具，单跳 / 多跳）。</p>"
          "<p>ToolkenGPT 0.33 / 0.73 / 0.15，均为最好；但<b>多跳</b>（红框）所有方法都很低：零样本 ChatGPT 0.09、CoT 0.03、ReAct 0.06。</p>"
          "<p><b>右图</b>：横轴是测试集中用到的关系（工具）数，30 → 234；纵轴准确率。ToolkenGPT（监督数据）一直保持在 0.9 以上；合成数据版本、ICL 和提示词方法随工具变多而下降。</p>",
          "font-size:17px"))


# ---------------- 四、扩展到大量工具：ToolLLM、Gorilla ----------------
def toolllm(n, box_, note):
    page(n, "ToolLLM：让 LLM 会用 1.6 万多个 API", "ToolLLM: Enable LLMs to Use 16k+ APIs",
         at(56, 135, 1170, "微调 LLaMA 得到 ToolLLaMA，并配一个神经网络 <b>API 检索器</b>，为每条指令推荐合适的 API。", "font-size:25px")
         + fig(n, box_, 40, 215, 1200 * (box_[2] - box_[0]) // 1228)
         + at(40, 575, 1200, note, cls="cap", style="font-size:16px")
         + src_line("https://github.com/OpenBMB/ToolBench"))


toolllm(37, (26, 262, 1254, 623),
        "数据构造（中译）：从 RapidAPI <b>收集 API</b> → 用 ChatGPT <b>生成指令</b>（同时得到指令与相关 API，用来训练 API 检索器）→ 用 ChatGPT <b>标注解题路径</b> → 得到 ToolBench → 在其上对 LLaMA 做 SFT，得到 ToolLLaMA。")
toolllm(38, (26, 262, 1254, 623),
        "在上一页的数据构造与训练之外，右半边是<b>推理</b>（橙色）：指令先经 API 检索器找到相关 API，ToolLLaMA 反复调用 RapidAPI（×N 轮）后给出最终答案，再用 ToolEval 评估。")

page(39, "工具使用中出现的问题：幻觉", "Arising Issue in Tool Use and Hallucination",
     fig(39, (35, 168, 1138, 658), 60, 120, 900)
     + at(985, 130, 270,
          "<p>提示词（中译）：帮我找一个 API，用 Torch Hub 把录音里的话转成文字。</p>"
          "<p><b>GPT-4</b>：参数 'asr'、source='local' 是编出来的 → <b>幻觉！</b></p>"
          "<p><b>Claude</b>：领域写成「音频翻译」，用了 torchaudio 的管线 → <b>用错库！</b></p>"
          "<p><b>Gorilla</b>：加载 silero-models 的 silero_stt → <b>可以用！</b></p>", "font-size:17px"))

page(40, "Gorilla：连接海量 API 的 LLM", "Gorilla: LLMs connected with massive APIs (Patil et al., 2023)",
     fr(40, (44, 150, 1240, 706),
        "<p><b>上排（训练）</b>：整理数据集，共 1,645 个 API 调用——Torch Hub 94 个（全部）、TensorFlow Hub v2 626 个（全部）、HuggingFace 925 个（每个领域前 20）→ 转成 JSON → 用带上下文示例的 self-instruct 生成 16,450 个 {指令, API} 对 → 训练 Gorilla-7B。</p>"
        "<p><b>下排（推理）</b>：用户说「我想看一群猫跳舞庆祝！」→ 信息检索器从 API 数据库找到参考 API → Gorilla 输出 StableDiffusionPipeline.from_pretrained(...) → 执行得到图片。蓝线是不检索的零样本路径。</p>",
        y=115, wmax=880, size=16))

page(41, "数据：扩展到大量工具", "Data: Scaling to Many Tools",
     bul(56, 135, 1170, ["API 来源：HuggingFace 的「The Model Hub」、PyTorch Hub、TensorFlow Hub",
                         "1645 个 JSON 格式的 API 调用 " + en("{domain, framework, functionality, api_name, api_call, api_arguments, environment_requirements, example_code, performance, description}", 14),
                         "用 GPT-4 生成合成指令数据"], 23)
     + fig(41, (44, 357, 1087, 682), 40, 340, 850)
     + at(910, 380, 340, "流程（中译）：整理 1,645 个 API 调用（来源同上页）→ JSON → 用 self-instruct 生成 16,450 个 {指令, API} 对 → 训练 Gorilla-7B。", cls="cap", style="font-size:16px"))

page(42, "检索感知训练", "Retrieval Aware Training",
     bul(56, 135, 1170, ["微调模型，让它学会<b>使用或忽略</b>检索到的上下文",
                         "在指令微调时同时放入<b>正确和错误</b>的检索结果",
                         "检索感知训练（RAT）让模型对低质量检索更稳健"], 25)
     + at(56, 440, 210, "<b>Gorilla 推理</b>：<br>零样本<br>或带检索", "font-size:24px")
     + fig(42, (261, 360, 1211, 644), 270, 350, 950)
     + at(270, 640, 950, "例：「我想看一群猫跳舞庆祝！」检索器给出参考 API（StableDiffusionPipeline），Gorilla 生成调用并执行。", cls="cap", style="font-size:15px;top:642px"))

page(43, "用 AST 子树匹配度量幻觉", "AST Sub-Tree Matching to measure hallucination",
     fr(43, (48, 178, 1192, 654),
        "<p>把模型生成的调用 torch.hub.load('pytorch/vision:v0.10.0', 'densenet121', pretrained=True) 解析成一棵<b>抽象语法树（AST）</b>（左）。</p>"
        "<p>检查它是不是 API 数据库所建大树（右）的一棵<b>子树</b>（∈）。橙色路径：torch → hub → load → pytorch/vision → densenet121 → pretrained: True。</p>"
        "<p>匹配上：至少是合法调用。完全匹配不上：模型很可能编造了数据库里不存在的 API，即<b>幻觉</b>。</p>",
        y=125, wmax=860, size=17))

page(44, "准确率更高，幻觉更少", "Improved accuracy with reduced hallucination",
     fr(44, (32, 108, 1242, 706),
        "<p><b>上排</b>：配 GPT 检索器时各模型在 Torch Hub、HuggingFace、TensorFlow Hub 上的准确率。Gorilla 分别为 61.82、47.45、64.96；LLAMA 只有 14.51、10.17、15.62。</p>"
        "<p><b>下排</b>：横轴幻觉率、纵轴准确率，越往左上越好（Better）。四种设置：零样本、BM25 检索器、GPT 检索器、Oracle 检索器。</p>"
        "<p>零样本下 Gorilla 准确率最高、幻觉最低。</p>",
        y=115, wmax=930, size=16))

SUM_ROWS = [("工具调用的形式", ["文本", "一个新 token", "ReAct 式轨迹", "文本、API 调用代码"]),
            ("训练什么", ["模型（GPT-J 6B）", "嵌入", "模型（LLaMA 7B）", "模型（LLaMA 7B）"]),
            ("标签", ["自监督", "标准或合成调用", "ChatGPT 轨迹", "GPT-4 self-instruct"]),
            ("怎样学「何时用」", ["损失过滤", "嵌入", "微调", "微调"]),
            ("怎样学「用什么」", ["微调", "上下文学习", "微调", "微调"]),
            ("规模", ["5 个工具", "234 个工具", "1.6 万个 API", "1.6 千个 API"])]
page(45, "学习使用工具：小结", "Learning to Use Tools: Summary",
     at(40, 150, 1200, "<table class='l4-tab' style='width:1200px'><tr><th></th><th>Toolformer</th><th>ToolkenGPT</th><th>ToolLLM</th><th>Gorilla</th></tr>"
        + "".join(f"<tr><td class='r'>{a}</td>" + "".join(f"<td>{c}</td>" for c in cs) + "</tr>" for a, cs in SUM_ROWS)
        + "</table>", "font-size:20px"),
     css=CODE_CSS + ".l4-tab td{font-size:21px;padding:16px 12px}")


# ---------------- 五、标准接口：REST、函数调用、MCP ----------------
page(47, "为什么需要标准接口？", "Why Standard Interfaces?",
     card(60, 170, 540, 380, "<p style='font-size:28px;font-weight:700'>改模型，去适应工具</p>"
          "<p style='margin-top:40px'>Toolformer、ToolkenGPT、Gorilla：<br>每多一个新 API，就要再训练一次</p>", bg="#f8ddd3", size=24)
     + at(615, 330, 50, "→", "font-size:40px")
     + card(680, 170, 540, 380, "<p style='font-size:28px;font-weight:700'>改工具的描述方式，让任何模型都能用</p>"
            "<p style='margin-top:30px'>REST、函数调用、MCP：<br>运行时读一个 schema，而不是每个 API 微调一次</p>", bg="#dde8f3", size=24))

GEN = [("面向人 Human-facing", "REST API", "#f8e0d3", ["端点 + 文档", "每个服务单独鉴权", "LLM 要读文档、手写请求", "没有机器可读的契约"], "GET /v1/weather?city=SF"),
       ("面向模型 Model-facing", "函数调用 Function Calling", "#dcefd2", ["每个工具一个 JSON schema", "模型输出名称 + 参数", "外层程序（harness）校验并分发", "schema 写在代码库里"], '{"name":"get_weather",<br> "arguments":{"city":"SF"}}'),
       ("面向生态 Ecosystem-facing", "MCP", "#dce8f5", ["一个协议，任何客户端", "服务器暴露工具、资源、提示词", "运行时发现", "写一次，在多个宿主复用"], "tools/list → tools/call")]
page(48, "标准接口：三代方案", "Standard Interfaces: Three Generations",
     "".join(card(50 + i * 405, 165, 365, 380,
                  f"<p style='font-size:16px;letter-spacing:1px;font-weight:700'>{a}</p><p style='font-size:25px;font-weight:700;margin:14px 0 18px'>{b}</p>"
                  + "".join(f"<p>◦ {x}</p>" for x in xs), bg=bg, size=19)
             + at(50 + i * 405, 570, 365, c, "font-size:17px", cls="note mono")
             for i, (a, b, bg, xs, c) in enumerate(GEN)))

page(49, "REST API：通过 HTTP 提供的工具", "REST APIs: Tools Over HTTP",
     code(60, 170, 1160, 150, '<span style="color:#7fb2ff">GET</span>  https://api.weather.com/v1/current?city=Stanford\n\n<span style="color:#8fc98f">200</span>  {"temp_f": 74, "conditions": "sunny"}', size=24)
     + at(60, 330, 1160, "<b>GET</b> 读取　<b>POST</b> 创建　<b>PUT</b> 更新　<b>DELETE</b> 删除", "font-size:28px")
     + at(60, 470, 1160, "<b class='red'>局限：</b>模型必须事先知道 URL、参数名和响应的结构", "font-size:28px"),
     css=CODE_CSS)

page(50, "函数调用：把工具写成 JSON schema", "Function Calling: Tools as JSON Schemas",
     at(60, 140, 560, "<b>工具 schema</b> " + en("Tool Schema", 16), "font-size:22px")
     + code(60, 180, 560, 300, esc('{ "name": "get_weather",\n  "description": "Current weather",\n  "parameters": {\n    "type": "object",\n    "properties": {\n      "city": {"type": "string"} },\n    "required": ["city"] } }'), size=19)
     + at(660, 140, 560, "<b>模型输出</b> " + en("Model Output", 16), "font-size:22px")
     + code(660, 180, 560, 180, esc('{ "tool_call": {\n    "name": "get_weather",\n    "arguments": {"city": "Stanford"} } }'), size=19)
     + at(660, 390, 560, "schema：工具的输入　→　tool_call：模型的输出　→　结果送回模型", "font-size:19px")
     + at(60, 530, 1160, "<b class='red'>局限：</b>为一家 API 写的工具，换到下一家就得重写", "font-size:28px"),
     css=CODE_CSS)

page(51, "模型上下文协议（MCP）", "Model Context Protocol (MCP)",
     "".join(box(50, 200 + i * 125, 300, 95, f"<b>{a}</b><span style='font-size:16px'>{b}</span>")
             for i, (a, b) in enumerate([("聊天界面", "Claude Desktop、LibreChat"), ("IDE 与代码编辑器", "Claude Code、Goose"), ("其他 AI 应用", "5ire、Superinterface")]))
     + "".join(box(930, 200 + i * 125, 300, 95, f"<b>{a}</b><span style='font-size:16px'>{b}</span>")
               for i, (a, b) in enumerate([("数据与文件系统", "PostgreSQL、SQLite、GDrive"), ("开发工具", "Git、Sentry 等"), ("生产力工具", "Slack、Google Maps 等")]))
     + box(470, 290, 340, 170, "<b>MCP</b><span>标准化协议</span><span class='en' style='font-size:14px'>Standardized protocol</span>", "background:#e2eefb;border-color:#4a90e2")
     + at(360, 340, 100, "⟷", "font-size:40px;text-align:center")
     + at(820, 340, 100, "⟷", "font-size:40px;text-align:center")
     + at(360, 470, 120, "双向数据流", cls="cap", style="font-size:14px;text-align:center")
     + at(810, 470, 120, "双向数据流", cls="cap", style="font-size:14px;text-align:center")
     + at(50, 585, 300, "AI 应用", cls="cap", style="text-align:center")
     + at(930, 585, 300, "数据源与工具", cls="cap", style="text-align:center"),
     css=CODE_CSS)

page(52, "MCP 架构：MCP 宿主、MCP 客户端、MCP 服务器", "MCP Architecture: MCP Host, MCP Client, MCP Server",
     at(60, 215, 1150, "MCP 宿主（AI 应用）" + en(" MCP Host (AI Application)", 14), "background:#fdfbd8;border:1.5px solid #c9c27a;height:130px;padding:6px;text-align:center;font-size:18px")
     + "".join(box(x, 250, 190, 65, f"MCP 客户端 {i + 1}", "background:#ece9fb;border-color:#9b8fdc")
               for i, x in enumerate((100, 425, 720, 970)))
     + "".join(at(x, 375, 160, "专用连接", "font-size:16px;text-align:center;background:#e8e8e8") for x in (115, 440, 735, 985))
     + "".join(f'<div class="abs" style="left:{x}px;top:315px;height:{h}px;border-left:1.5px solid #333"></div>' for x, h in ((195, 150), (520, 150), (815, 150), (1065, 150)))
     + box(60, 465, 270, 90, "MCP 服务器 A · 本地<br><span style='font-size:15px'>（如文件系统）</span>", "background:#ece9fb;border-color:#9b8fdc")
     + box(390, 465, 270, 90, "MCP 服务器 B · 本地<br><span style='font-size:15px'>（如数据库）</span>", "background:#ece9fb;border-color:#9b8fdc")
     + box(795, 465, 290, 90, "MCP 服务器 C · 远程<br><span style='font-size:15px'>（如 Sentry）</span>", "background:#ece9fb;border-color:#9b8fdc")
     + at(60, 590, 1160, "四个客户端 = 四条打开的连接；客户端 3 和 4 都连到服务器 C。宿主不需要懂文件或数据库的格式，只要会说 MCP。", cls="cap", style="font-size:17px"),
     css=CODE_CSS)

LIST_REQ = '<b class="k">请求 REQUEST</b>\n' + esc('{ "jsonrpc": "2.0", "id": 2,\n  "method": "tools/list",\n  "params": { "_meta": { … } } }')
LIST_RES = '<b class="k">响应 RESPONSE</b>\n' + esc('{ "id": 2, "result": { "tools": [\n  { "name": "weather_current",\n    "title": "Weather Information",\n    "description": "Current weather for a\nlocation",\n    "inputSchema": { "type": "object",\n      "properties": {\n        "location": {"type": "string"},\n        "units": {"enum": ["metric",\n"imperial"]} },\n      "required": ["location"] } },\n  { "name": "calculator_arithmetic", … } ],\n  "ttlMs": 300000 } }')
page(53, "MCP：发现工具（tools/list）", "MCP: Tool Discovery (tools/list)",
     code(50, 200, 570, 112, LIST_REQ, "l4-light")
     + code(50, 330, 570, 335, LIST_RES, "l4-light", size=13.5)
     + at(690, 260, 560, "<b class='red'>「你有哪些工具？」</b>", "font-size:30px")
     + bul(690, 350, 560, ["服务器返回一个列表", "每个工具有名称、描述和 JSON 输入 schema（inputSchema）"], 26),
     css=CODE_CSS)

CALL_REQ = '<b class="k">请求 REQUEST</b>\n' + esc('{ "jsonrpc": "2.0", "id": 3,\n  "method": "tools/call",\n  "params": {\n    "name": "weather_current",\n    "arguments": {\n      "location": "Stanford",\n      "units": "imperial" },\n    "_meta": { … } } }')
CALL_RES = '<b class="k">响应 RESPONSE</b>\n' + esc('{ "id": 3, "result": {\n    "content": [\n      { "type": "text",\n        "text": "Current weather in Stanford:\n         68°F, partly cloudy, wind W 8 mph" }\n    ] } }')
page(54, "MCP：执行工具（tools/call）", "MCP: Tool Execution (tools/call)",
     code(50, 200, 570, 222, CALL_REQ, "l4-light")
     + code(50, 440, 570, 175, CALL_RES, "l4-light")
     + at(690, 220, 560, "<b class='red'>「用这些参数运行这个工具」</b>", "font-size:30px")
     + bul(690, 330, 560, ["<b>name</b> 从列表里选一个工具", "<b>arguments</b> 按它的 inputSchema 填写", "结果是一个 content 数组，由宿主交还给 LLM"], 26)
     + at(690, 580, 560, "响应里的文字：斯坦福当前天气 68°F，局部多云，西风 8 英里 / 小时。", cls="cap"),
     css=CODE_CSS)

LMS_CODE = esc('from fastmcp import FastMCP\nimport httpx\n\napi = httpx.AsyncClient(\n    base_url="https://lms.stanford.edu/api/v1")\n\nspec = (await api.get("/openapi.json")).json()\n\nmcp = FastMCP.from_openapi(\n    openapi_spec=spec,\n    client=api,\n    name="Course MCP",\n)\n\n') + '<span class="c"># → list_assignments, get_submissions, post_grade</span>'
page(55, "例子：课程 LMS 的 API → MCP 工具", "Example: Course LMS API → MCP Tools",
     at(50, 165, 240, "<b>REST 路由</b>", "font-size:26px") + at(330, 165, 200, "<b>MCP 工具</b>", "font-size:26px")
     + "".join(box(45, 220 + i * 85, 235, 62, f"<span class='mono' style='font-size:18px'>{a}</span>", "background:#f2f2f2;border-color:#ccc;text-align:left;padding-left:14px")
               + at(285, 233 + i * 85, 40, "➡", "font-size:24px;color:#bbb")
               + box(328, 220 + i * 85, 185, 62, f"<span class='mono' style='font-size:17px'>{b}</span>", "border-color:" + ("#8b1a1a" if i == 2 else "#ccc"))
               for i, (a, b) in enumerate([("GET  /assignments", "list_assignments"), ("GET  /submissions", "get_submissions"), ("POST /grade", "post_grade")]))
     + at(45, 500, 470, "从课程 LMS 的 OpenAPI 描述自动生成 MCP 工具：查作业、查提交、提交成绩。红框：提交成绩不该人人都能调用（见下页）。", cls="cap", style="font-size:16px")
     + code(560, 180, 680, 420, LMS_CODE, size=15)
     + src_line("https://gofastmcp.com/integrations/openapi"),
     css=CODE_CSS)

AUTH_CODE = esc('import os, httpx\nfrom fastmcp import FastMCP\nfrom fastmcp.server.auth.providers.jwt import StaticTokenVerifier\n\n') \
    + '<span class="c"># outbound: server → LMS</span>\n' \
    + esc('api = httpx.AsyncClient(\n    base_url="https://lms.stanford.edu/api/v1",\n    headers={"Authorization":\n             f"Bearer {os.environ[\'LMS_TOKEN\']}"})\n\n') \
    + '<span class="c"># inbound: agent → server</span>\n' \
    + esc('who_may_call = StaticTokenVerifier(tokens={\n    os.environ["AGENT_TOKEN"]: {"client_id": "ta-agent"}})\n\nmcp = FastMCP.from_openapi(openapi_spec=spec, client=api,\n                           name="Course MCP", auth=who_may_call)\nmcp.run(transport="http", port=8001)')
page(56, "例子：入站鉴权与出站鉴权", "Example: Inbound vs. Outbound Auth",
     box(45, 220, 465, 60, "<b>智能体 Agent</b>", "background:#f2f2f2;border-color:#ccc")
     + box(45, 300, 465, 46, "<b class='red mono'>入站 inbound · AGENT_TOKEN</b>", "border:1.5px dashed #8b1a1a")
     + box(45, 365, 465, 60, "<b>课程 MCP 服务器</b>", "border:2px solid #222")
     + box(45, 445, 465, 46, "<b class='mono' style='color:#555'>出站 outbound · LMS_TOKEN</b>", "border:1.5px dashed #888")
     + box(45, 510, 465, 60, "<b>LMS REST API</b>", "background:#f2f2f2;border-color:#ccc")
     + at(45, 590, 465, "入站：检查智能体有没有权限调用；出站：服务器自己带 LMS 令牌访问 LMS。智能体看不到 LMS 令牌。", cls="cap", style="font-size:15px")
     + code(540, 180, 710, 440, AUTH_CODE, size=13)
     + src_line("https://gofastmcp.com/servers/auth/token-verification"),
     css=CODE_CSS)


# ---------------- 六、评估工具使用：BFCL、ToolBench、τ-bench ----------------
page(58, "BFCL：伯克利函数调用排行榜", "BFCL: Berkeley Function-Calling Leaderboard (Patil et al., 2025)",
     fr(58, (54, 154, 1065, 627),
        "<p>排行榜快照，2025 年 11 月。</p>"
        "<p>列（中译）：排名、总准确率、模型、成本（美元）；<b>智能体类</b>：网页搜索、记忆；<b>多轮</b>；<b>单轮</b>：非实时（AST）、实时（AST）。</p>"
        "<p>前五：Claude-Opus-4-5 总分 77.47；Claude-Sonnet-4-5 73.24；Gemini-3-Pro-Preview 72.51；GLM-4.6 72.38；Grok-4-1-fast-reasoning 69.57。</p>"
        "<p>成本差别很大：GLM-4.6 4.64 美元，Gemini-3-Pro-Preview 298.47 美元。</p>",
        y=120, wmax=900, size=16)
     + src_line("https://gorilla.cs.berkeley.edu/leaderboard.html"))

page(59, "伯克利函数调用排行榜", "Berkeley Function Calling Leaderboard",
     bul(56, 135, 1170, ["<b>BFCL</b>：全面评估 LLM 调用函数（也叫工具调用）能力的框架",
                         ("<b>评估方式</b>：", ["基于抽象语法树（AST）的离线评估", "真正执行函数，做真实环境评估", "对多步、多轮函数调用做基于状态的评估"]),
                         ("<b>数据集</b>：", ["来自真实用例", "为函数调用建立不同的分类体系", "评估 Python、C++、Java、SQL 等", "测试相关性与<b>不相关性</b>（给出的函数都与用户问题无关）"])], 24)
     + src_line("https://icml.cc/virtual/2025/poster/46593"))

EX = [("多个函数", "2 + 3 是多少？", "add(a, b)<br>mult(a, b)", "add(a=2, b=3)", "#f2f2f2"),
      ("并行函数", "(2+3) 和 (4+5) 各是多少？", "add(a, b)", "add(a=2, b=3),<br>add(a=4, b=5)", "#f2f2f2"),
      ("相关性检测", "2*3 是多少？", "add(a, b)", "错误：请求是乘法；<br>只有加法可用。", "#fbe8e8")]
page(60, "函数调用示例", "Example Function Calls",
     "".join(at(50 + i * 228, 220, 215, f"<b>{a}</b>", "font-size:20px")
             + card(50 + i * 228, 260, 215, 95, f"<span class='en' style='font-size:12px'>USER</span><br>{u}", size=17)
             + card(50 + i * 228, 365, 215, 95, f"<span class='en' style='font-size:12px'>FUNCTIONS</span><br><span class='mono'>{f}</span>", size=17)
             + card(50 + i * 228, 470, 215, 120, f"<span class='en' style='font-size:12px'>AGENT</span><br><span class='mono'>{g}</span>", bg=bg, size=17)
             for i, (a, u, f, g, bg) in enumerate(EX))
     + fig(60, (750, 131, 1272, 668), 760, 125, 480)
     + at(745, 645, 510, "右图：BFCL 数据的类别构成（众包、单轮、多轮、智能体类；AST、执行、幻觉度量等）。", cls="cap", style="font-size:13px;top:628px"))

page(61, "ToolBench / ToolLLM：1.6 万个真实 API", "ToolBench / ToolLLM: 16k Real APIs (Qin et al., 2023)",
     bul(56, 135, 1170, ["从 RapidAPI 爬取 6000 多个真实 API，并整理出用到它们的、贴近真实的人类指令"], 25)
     + fig(61, (33, 311, 1247, 620), 40, 230, 1200)
     + at(40, 545, 1200, "左：数据构造与训练（收集 API → 生成指令 → 标注解题路径 → ToolBench → SFT 得到 ToolLLaMA）；右：推理（检索 API → ToolLLaMA 多轮调用 RapidAPI → 最终答案 → ToolEval 评估）。", cls="cap", style="font-size:16px")
     + src_line("https://github.com/OpenBMB/ToolBench"))

page(62, "ToolBench / ToolLLM：1.6 万个真实 API", "ToolBench / ToolLLM: 16k Real APIs (Qin et al., 2023)",
     fr(62, (30, 161, 1210, 682),
        "<p><b>左</b>：RapidAPI 的层级——类别（金融、电影、工作……）或合集 → 工具（如「流媒体可看性」）→ API（如 GET Search By Title）。每个 API 有文档：名称、描述、必填 / 可选参数、代码片段、示例响应。</p>"
        "<p><b>右</b>：三种指令——① 单工具指令；② 同类别多工具指令；③ 同合集多工具指令。采样若干 API 和文档交给 ChatGPT，生成指令和相关 API（例：「我们打算在山里办个电影之夜，能推荐……」）。</p>",
        y=120, wmax=880, size=16))

page(63, "τ-bench：工具—智能体—用户交互", "τ-bench: Tool-Agent-User Interaction (Yao et al., 2024)",
     fr(63, (11, 163, 1138, 682),
        "<p><b>(a) 设置</b>：工具（查用户、订票、取消、改航班……）；智能体的系统提示词是<b>领域政策</b>（如：基本经济舱不能改签；订票 24 小时后不能取消）；用户由模型模拟，按用户指令行事。</p>"
        "<p><b>(b) 航空领域示例</b>：用户要改航班 → 智能体查预订（读数据库）→ 发现是基本经济舱，不能改，但在 24 小时内可以取消再订 → 用户说「那就取消吧」→ 调用 cancel_reservation（写数据库）。</p>",
        y=120, wmax=900, size=16))

page(64, "Pass^k：奖励可靠性与一致性", "Pass^k to reward reliability and consistency",
     fig(64, (34, 202, 1164, 320), 60, 140, 1100)
     + at(200, 270, 440, "在 <i>n</i> 次里成功 <i>c</i> 次的条件下，<b>抽 <i>k</i> 次全部成功</b>的概率", "font-size:19px;color:var(--accent)")
     + at(740, 270, 460, "在 <i>n</i> 次里成功 <i>c</i> 次的条件下，<b>抽 <i>k</i> 次至少一次成功</b>的概率", "font-size:19px;color:var(--accent)")
     + at(70, 420, 1120, "<table class='l4-tab' style='width:1120px'><tr><th></th><th>τ-retail（零售）</th><th>τ-airline（航空）</th></tr>"
          "<tr><td class='r'>数据库</td><td>500 个用户、50 种商品、1,000 个订单</td><td>500 个用户、300 个航班、2,000 个预订</td></tr>"
          "<tr><td class='r'>API 工具</td><td>7 个写操作、8 个非写操作</td><td>6 个写操作、7 个非写操作</td></tr>"
          "<tr><td class='r'>任务</td><td>115</td><td>50</td></tr></table>", ""),
     css=CODE_CSS)

page(65, "τ-bench 结果：pass^1 与 pass^k", "（原页无标题）",
     fr(65, (10, 24, 1270, 706),
        "<p><b>表 2</b>：各模型用函数调用的 pass^1（Llama-3 用文本 ReAct）。gpt-4o 最好：零售 61.2、航空 35.2、平均 48.2。平均按领域加权，不按任务数。</p>"
        "<p><b>图 3</b>：τ-retail 上各模型 / 方法的 pass^1；函数调用（FC）普遍高于 ReAct 和 Act。</p>"
        "<p><b>图 4</b>：τ-retail 上的 pass^k（实线）和 pass@k（虚线）。k 变大时 pass@k 上升，pass^k 下降；gpt-4-turbo 到 k=32 时只剩很低。</p>",
        y=110, wmax=990, size=15))

page(66, "τ-bench 的演进", "τ-bench Has Evolved",
     fig(66, (417, 0, 1153, 712), 40, 105, 560)
     + at(630, 120, 620,
          "<p><b>τ-bench</b>（2024 年 6 月）：最早的工具—智能体—用户交互基准。智能体和模拟用户对话、调用工具，按可验证的数据库结果和 pass^k 可靠性指标评分。领域：零售、航空。</p>"
          "<p><b>τ²-bench</b>（2025 年 6 月）：双重控制，用户也能操作环境；智能体要引导用户完成只有用户能做的步骤。新增领域：电信。</p>"
          "<p><b>任务审计与修正</b>（2026 年 2 月）：修正航空和零售领域 50 多个任务。</p>"
          "<p><b>τ-knowledge</b>（2026 年 3 月）：知识密集任务，在约 700 篇文档的知识库上检索并应用政策。新增领域：银行。</p>"
          "<p><b>τ-voice</b>（2026 年 3 月）：实时语音，全双工对话，含打断、口音和背景噪声。</p>",
          "font-size:16px"))

FAIL = [("单次调用", "Single call", "#dde8f3", [("选择", "选错工具，或本不需要工具时用了工具"), ("参数", "编造字段，类型或单位错误"), ("幻觉工具", "调用不存在的 API")]),
        ("多步调用链", "Multi-step chain", "#f8ddd3", [("顺序", "跳过前置调用，或顺序错误"), ("恢复", "反复重试同一个失败调用，不知道退回")]),
        ("对话", "Conversation", "#e1efd6", [("政策", "在规则不允许的地方采取行动"), ("交互", "该问用户时自己假设"), ("不确定性", "这次通过，重试就失败（pass^k）")])]
page(67, "工具使用的失效模式", "Failure Modes in Tool Use",
     "".join(card(40 + i * 410, 140, 380, 500, P(a + " " + en(b, 15))
                  + "".join(f"<p style='margin-top:16px'><b>{h}</b>：{t}</p>" for h, t in items), bg=bg, size=20)
             for i, (a, b, bg, items) in enumerate(FAIL)))

page(68, "本讲小结", "Lecture Summary",
     bul(60, 150, 1160, ["✅ 为什么需要工具：LLM 训练时没见过的、够不着的",
                         "✅ Toolformer：LM 自己学会调用哪个 API、何时调用、传什么参数",
                         "✅ Gorilla：在 1.6 千个 API 上训练；用 AST 匹配度量幻觉",
                         "✅ REST / 函数调用 / MCP：从手写请求到 tools/list、tools/call",
                         "✅ BFCL / ToolBench / τ-bench：单次调用、多步调用链、工具—智能体—用户",
                         "✅ 失效模式：选错工具、编造参数、顺序错误"], 25))

d.run()
