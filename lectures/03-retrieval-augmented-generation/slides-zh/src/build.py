"""CS329Z Lecture 03 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 03 · RAG 与智能体")
crop, fig, page = d.crop, d.fig, d.page

BOTTOM = 655  # 图片底边不超过这里（下面是左下角译制标记）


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


def formula(n, box, x, y, w):
    """原页公式原样裁下（公式不重排，避免抄错）。"""
    return fig(n, box, x, y, w)


# ---------------- 开场：标题页、本讲概览 ----------------
page(1, "CS 329Z：AI 智能体工程", "CS 329Z: Engineering AI Agents",
     fig(1, (1041, 32, 1236, 227), 1060, 40, 170)
     + at(60, 250, 1160, "RAG + 智能体", "font-size:64px;font-weight:700;color:var(--accent);text-align:center")
     + at(60, 345, 1160, en("RAG + Agents", 28), "text-align:center")
     + at(60, 470, 1160, "Diyi Yang", "font-size:32px;text-align:center"))

AGENDA = [("为什么需要 RAG", "Why RAG", 5), ("RAG 流程", "The RAG pipeline", 10),
          ("索引：分块、上下文增强检索", "Indexing: chunking, contextual retrieval", 15),
          ("检索：BM25、DPR、ColBERT", "Retrieval: BM25, DPR, ColBERT", 20),
          ("智能体式 RAG：Self-RAG、Search-R1", "Agentic RAG: Self-RAG, Search-R1", 10), ("失效模式", "Failure modes", 15)]
FULL = [("课程项目", "Project", 5)] + AGENDA
page(3, "本讲概览", "Lecture Overview", zh_slides.agenda(FULL, 0, top=140, gap=14))
page(9, "本讲概览", "Lecture Overview", zh_slides.agenda(
    FULL, 0, "了解 RAG 流程是怎样搭起来的、会在哪里出问题，该索引什么，以及怎样检索",
    "learn how the RAG pipeline is built and where it breaks, what to index, and how to search it", top=140, gap=14))
for _n, _done in ((15, 1), (22, 2), (39, 3), (55, 4), (62, 5)):
    page(_n, "本讲概览", "Lecture Overview", zh_slides.agenda(AGENDA, _done, top=150, gap=26))

# ---------------- 一、课程项目 ----------------
page(2, "通知", "Announcements",
     bul(60, 160, 1160, ["候补名单与旁听 Waitlist and Audit",
                         "算力 Compute（见 Canvas / 邮件）",
                         "答疑时间 Office hours（混合形式：一半 Zoom，一半线下）",
                         "作业 1 将于 <b>10 月 5 日</b>发布",
                         "项目提案 <b>10 月 9 日</b>截止"], 28))

page(4, "选一个让你兴奋的题目", "Pick A Topic that You're Excited About",
     bul(60, 160, 1160, ["你的智能体做什么任务？",
                         "驱动它的研究问题是什么？",
                         "它需要哪些数据或 API？",
                         "你会用哪些框架？",
                         "你会怎样评估它？"], 30))

page(5, "选一个让你兴奋的题目", "Pick A Topic that You're Excited About",
     bul(60, 140, 1160, ["<b>目标</b>：设计、构建并评估一个你自己的智能体系统",
                         "<b>重点</b>：构建智能体（检索、工具使用、记忆、多智能体系统、优化）、智能体需要的数据，或评估智能体、让智能体安全",
                         ("<b>严谨评估</b>：", ["只成功一次的演示拿不到高分",
                                           "尽早定义：任务、数据从哪里来、什么算成功",
                                           "度量：代码评分器、LLM 裁判（LLM-as-judge）、人工评分，或混合使用",
                                           "汇报：多个任务、基线，以及智能体在哪里失败、为什么失败"])], 25))

page(6, "CS329Z 课程项目示例题目", "Example Topics for CS329Z Course Projects",
     at(60, 135, 560, P("研究方向 Research topics"), "font-size:24px")
     + bul(60, 185, 560, ["评估智能体的成本、延迟和安全", "适应新工具、新 API 或新界面", "对提示注入和工具错误的鲁棒性",
                          "智能体为什么会误用工具", "用少量数据学会使用工具", "解释智能体的行为", "长尾与长程任务中的边界情况",
                          "人与智能体 / 智能体之间的协作", "多智能体系统、记忆、规划、监督、奖励投机（reward hacking）"], 19)
     + at(660, 135, 570, P("示例点子 Example ideas"), "font-size:24px")
     + bul(660, 185, 570, ["读课程大纲、把截止日期放进日历", "下学季课表优化器", "论文发现与摘要智能体", "校园活动聚合与推荐",
                           "专精某个代码库、框架或语言的编程智能体", "严谨评估一个现有智能体，找出它的失效模式"], 19))

page(7, "项目团队与关键考虑", "Project Team and Key Considerations",
     bul(60, 150, 1160, ["建议 1–3 人", "团队成员之间明确分工", "需要任何帮助都可以联系我们",
                         "欢迎和身边同学交流，或使用 Ed Discussion",
                         "考虑<b>数据、智能体框架、算力和评估</b>是否可得",
                         "示例项目点子本周晚些时候发布"], 27))

page(8, "成功项目的建议", "Recommendations for Successful Projects",
     bul(60, 150, 1160, ["尽早开始，每周都推进，不要拖到最后赶工", "<b>先拿到数据！</b>",
                         "有清晰、定义明确的研究问题（有创意的更好 ++）", "<b class='red'>结果应该让我们学到东西</b>",
                         "好好呈现、可视化结果", "来答疑时间找我们聊！"], 27))

# ---------------- 二、为什么需要 RAG ----------------
page(10, "为什么要检索？", "Why Retrieval?",
     at(60, 150, 1160, "「这周哪个答疑时段人最少？」" + en("“Which office hour this week is least crowded?”", 18), "font-size:30px")
     + card(40, 240, 560, 380, P("只用 LLM " + en("LLMs Alone", 16))
            + "<p style='margin-top:30px'>「试试周三下午那场——一周中间的时段通常最清静。」</p>", size=25)
     + card(650, 240, 590, 380, P("LLM + 检索 " + en("LLMs + Retrieval", 16))
            + "<p style='margin-top:20px;font-style:italic;color:#444'>检索到：「排队日志，最近 3 周——周二下午 4 点：平均 14 人排队；周四上午 9 点：3 人。」</p>"
            + "<p style='margin-top:16px'>「周四上午 9 点——你前面大约只有 3 名同学。」</p>", size=25))

page(11, "用检索弥补语言模型的不足", "Using Retrieval to Overcome LMs' Shortcomings",
     bul(60, 150, 1160, ["与其让语言模型记住一切，能不能<b>在需要的时候</b>（just-in-time）把相关、有用的内容提供给它？",
                         "<b>检索</b>是找出这类相关信息的常用机制。",
                         ("", ["<b>动态 Dynamic</b>：很容易更新、向检索系统添加文档",
                               "<b>可解释 Interpretable</b>：语言模型可以生成指向检索文档的引用（citations），支持人工核实它的生成内容"])], 27))

page(12, "检索常用于开放域问答", "Retrieval Often Used in Open-Domain QA",
     fr(12, (40, 150, 1060, 560), P("例：DrQA（Chen et al., 2017）")
        + "<p>问题：「1933 年华沙有多少居民说波兰语？」</p>"
        + "<p><b>文档检索器 Document Retriever</b>：在全部维基百科里找出几篇相关文章。</p>"
        + "<p><b>文档阅读器 Document Reader</b>：精读这几篇文章，抽出答案 <b>833,500</b>。</p>", wmax=780, y=140)
     + src_line("Chen et al., 2017. Reading Wikipedia to Answer Open-domain Questions · github.com/facebookresearch/DrQA"))

page(13, "检索器-阅读器框架", "Retriever-Reader Framework",
     at(60, 130, 1160, "<p><b>输入</b>：大型文档集合 𝒟 = D<sub>1</sub>, D<sub>2</sub>, …, D<sub>N</sub>，以及问题 Q</p>"
        "<p><b>输出</b>：答案字符串 A</p>"
        "<p style='margin-top:14px'>检索器 Retriever：f(𝒟, Q) → P<sub>1</sub>, …, P<sub>K</sub>　　<span style='color:#555'>K 事先给定（如 100）</span></p>"
        "<p>阅读器 Reader：g(Q, {P<sub>1</sub>, …, P<sub>K</sub>}) → A　　<span class='red'>这是一个阅读理解问题！</span></p>",
        "font-size:26px;line-height:1.6")
     + bul(60, 420, 1160, ["检索器 = 标准的 TF-IDF 信息检索稀疏模型（固定模块）",
                           ("阅读器 = 神经阅读理解模型", ["可以在 SQuAD 及其他远程监督问答数据集上训练",
                                                     "或者用零样本 LLM（ChatGPT 等）"])], 24))

page(14, "检索增强生成（RAG）", "Retrieval Augmented Generation",
     fb(14, (12, 186, 1225, 558),
        "左：查询 x（问答问题、事实核验的陈述、Jeopardy 出题的答案）→ <b>查询编码器</b> q(x) → 用 <b>MIPS</b>（最大内积搜索）在<b>文档索引</b> d(z) 中找到前 K 篇文档 z<sub>1</sub>…z<sub>4</sub>"
        "（检索器 p<sub>η</sub>，<b>非参数化</b>）→ <b>生成器</b> p<sub>θ</sub>（<b>参数化</b>）对各文档<b>边缘化</b>，输出 y。"
        "上方虚线：<b>端到端反向传播</b>经过 q 和 p<sub>θ</sub>（文档索引不更新）。另见 REALM、DPR 等工作。"
        "<span style='color:#555'>[Lewis et al., 2021]</span>", y=125, w=1080, size=18))

page(16, "深入 RAG", "Deep Dive into RAG",
     bul(60, 140, 1160, ["<b class='red'>检索器</b> p(z|x)：对查询 x 返回前 K 个段落",
                         "<b class='red'>生成器</b> p(y|x, z)：在给定查询 x 和一个检索段落 z 的条件下，逐个 token 写出答案"], 25)
     + formula(16, (95, 400, 705, 515), 80, 330, 560)
     + at(700, 355, 520, "用检索器对每个段落的打分，给该段落产生的答案加权", "font-size:22px;color:#c00000")
     + at(80, 500, 1140, "<p><b>RAG-Sequence</b>：选定一个段落，用它生成整个答案。</p>"
          "<p><b>RAG-Token</b>：答案的每个 token 都重新挑选段落。</p>", "font-size:24px"))

page(17, "深入 RAG：联合训练", "Deep Dive into RAG",
     bul(60, 140, 1160, ["<b>检索器</b> p(z|x)：对查询 x 返回前 K 个段落",
                         "<b>生成器</b> p(y|x, z)：在给定查询 x 和一个检索段落 z 的条件下，逐个 token 写出答案",
                         "<b>联合训练</b>检索器和生成器，最小化负的边缘对数似然 Σ<sub>j</sub> −log p(y<sub>j</sub>|x<sub>j</sub>)"], 26))

page(18, "检索器：DPR", "Retriever: DPR",
     bul(60, 140, 1160, ["检索器 p(z|x)：对查询 x 返回前 K 个段落"], 25)
     + formula(18, (88, 265, 1195, 330), 80, 225, 1100)
     + at(80, 315, 1100, "文档和查询各用一个 BERT 编码：d(z) = BERT<sub>d</sub>(z)，q(x) = BERT<sub>q</sub>(x)；打分是两个向量的内积。", "font-size:21px;color:#444")
     + bul(60, 420, 1160, ["top-k(p(·|x))：得分最高的 k 个段落，用<b>最大内积搜索</b>（Maximum Inner Product Search，MIPS）求出"], 25))

page(19, "生成器：BART", "Generator: BART",
     bul(60, 150, 1160, ["生成器 p(y|x, z)：在给定查询 x 和一个检索段落 z 的条件下，逐个 token 写出答案",
                         "生成器可以用<b>任意编码器-解码器</b>模型",
                         "用 BART 生成时，把 x 和 z <b>拼接</b>起来作为输入"], 27))

page(20, "RAG 在开放域问答上的表现", "RAG Performance on Open-Domain QA",
     fig(20, (43, 195, 680, 525), 40, 140, 620)
     + fig(20, (688, 222, 1237, 498), 690, 150, 550)
     + at(40, 480, 620, "<b>左表</b>：RAG 在 Natural Questions（NQ）、TriviaQA（TQA）、WebQuestions（WQ）、CuratedTrec（CT）上的<b>精确匹配</b>（Exact Match）得分。"
          "闭卷 Closed Book：T5-11B 等；开卷 Open Book：REALM、DPR；最后两行是 RAG-Token / RAG-Seq.。", cls="cap", style="font-size:17px")
     + at(690, 450, 550, "<b>右表</b>：Jeopardy 出题任务的<b>人工评估</b>。事实性 Factuality：RAG 更好 42.7%，BART 更好 7.1%；"
          "具体性 Specificity：RAG 更好 37.4%，BART 更好 16.8%。其余行：都好 / 都差 / 无多数意见。", cls="cap", style="font-size:17px"))

page(21, "RAG 的不同变体", "Different Variants of RAG",
     fr(21, (46, 113, 1090, 680),
        P("朴素 RAG Naive RAG") + "<p>索引 → 检索 → 提示词 + 冻结的 LLM → 输出。</p>"
        + P("进阶 RAG Advanced RAG") + "<p>检索前：查询路由、查询改写、查询扩展；<br>检索后：重排序 Rerank、摘要 Summary、融合 Fusion。</p>"
        + P("模块化 RAG Modular RAG") + "<p>模块：搜索、路由、预测、检索、改写、重排、阅读、示范、融合、记忆……</p>"
        + "<p>模式：检索→阅读；改写→检索→重排→阅读；示范→搜索→预测（DSP）；检索→阅读 循环（ITER-RETGEN）。</p>",
        wmax=800, y=115, size=16)
     + src_line("Gao et al., 2024"))

# ---------------- 三、索引 ----------------
page(23, "怎样才算好的检索器？嵌入", "What Makes A Good Retriever? Embeddings",
     at(80, 140, 1120, """<table style="width:100%;font-size:24px">
<tr style="border-bottom:2px solid #111"><th style="text-align:left;padding:8px">类型</th><th style="text-align:left">例子</th><th style="text-align:left">一个向量覆盖</th></tr>
<tr style="border-bottom:1px solid #ddd"><td style="padding:8px">静态词向量 Static word</td><td>word2vec、GloVe</td><td>一个词型</td></tr>
<tr style="border-bottom:1px solid #ddd"><td style="padding:8px">上下文 Contextual</td><td>BERT、RoBERTa</td><td>上下文中的一个 token</td></tr>
<tr style="border-bottom:1px solid #ddd"><td style="padding:8px">段落 Passage</td><td>Sentence-BERT、DPR、E5</td><td>一个分块</td></tr>
<tr style="border-bottom:1px solid #ddd"><td style="padding:8px">多模态 Multimodal</td><td>CLIP</td><td>文本或图像，共享空间</td></tr>
<tr style="border-bottom:2px solid #111"><td style="padding:8px">图 Graph</td><td>node2vec、GNN 编码器</td><td>一个节点或关系</td></tr></table>""")
     + at(80, 520, 1120, "检索需要两样东西：每个分块一个<b>固定维度的向量</b>，以及一个<b>相似度度量</b>（余弦或内积）。", "font-size:24px"))

page(24, "分块：检索的基本单元", "Chunking: Basic Unit in Retrieval",
     at(60, 130, 1160, P("固定大小分块 Fixed-size chunking："), "font-size:24px")
     + bul(60, 172, 1160, [("按长度切分（如 100–500 个 token）", ["太小：向量缺少上下文", "太大：一个向量把多个主题平均掉"]),
                           "重叠 Overlap：10–20%；分块边界处不丢句子"], 23)
     + at(60, 395, 1160, "<p><b>语义分块 Semantic chunking</b>：按逻辑边界切分（如句子、章节）</p>"
          "<p><b>上下文增强分块 Context-enriched chunking</b>：每个分块附带额外的元数据或摘要</p>"
          "<p><b>AI 驱动的动态分块 AI-driven dynamic chunking</b>：用 LLM 找出自然的切分点</p>", "font-size:23px;line-height:1.7")
     + src_line("community.databricks.com · The Ultimate Guide to Chunking Strategies for RAG Applications"))

page(25, "分块：同一段文字，三种切法", "Chunking: Same Text, Three Splits",
     fig(25, (40, 170, 1240, 630), 40, 125, 1200)
     + at(40, 590, 1200, "原文（课程网站「评分」一段）：项目里程碑 Week 6 周四 11:59pm 截止；里程碑不能用迟交天数；期末报告 Week 10 截止。"
          "左：固定大小（50 token）——句子被拦腰切断；中：固定大小 + 重叠——相邻块重复「due Week 6, Thursday」等内容；右：按标题切分——一整块完整信息。",
          cls="cap", style="font-size:16px;background:#fff"))

page(26, "为什么要上下文增强检索", "Why Contextual Retrieval",
     at(60, 140, 1160, "<b>查询：</b>「ACME 公司 2023 年第二季度的营收增长是多少？」", "font-size:26px")
     + card(40, 215, 560, 300, P("分块 " + en("Chunk", 16)) + "<p style='margin-top:30px'>「该公司营收比上一季度增长了 3%。」</p>", bg="#dde8f3", size=25)
     + card(650, 215, 590, 300, P("带上下文的分块 " + en("Contextualized Chunk", 16))
            + "<p style='margin-top:20px'><span class='hly'>「出自 ACME 公司 2023 年第二季度的 SEC 文件；2023 年第一季度营收为 3.14 亿美元。</span>"
              "该公司营收比上一季度增长了 3%。」</p>", bg="#dde8f3", size=25)
     + at(60, 560, 1160, "原分块里没有公司名和季度，查询里的关键词对不上；补上黄色这句上下文后，向量检索和关键词检索都能命中。", cls="cap", style="font-size:18px"))

page(27, "上下文增强检索", "Contextual Retrieval",
     fb(27, (52, 158, 1157, 642),
        "预处理（新增）：语料库切成分块 → 对每个分块运行提示词，让 Claude 结合整篇文档给出 50–100 个 token 的上下文，加在分块前面 → "
        "「上下文 + 分块」同时送入<b>嵌入模型</b>（→ 向量数据库）和 <b>TF-IDF</b>（→ TF-IDF 索引）。<br>"
        "气泡：<b>混合检索</b>——嵌入抓住语义，TF-IDF / BM25 抓住精确词项，两边结果合并。", y=118, w=900, size=17)
     + src_line("anthropic.com/engineering/contextual-retrieval"))

page(28, "上下文增强检索：提示词", "Contextual Retrieval",
     fig(28, (52, 158, 690, 642), 30, 130, 620)
     + at(680, 130, 570, P("生成上下文用的提示词（中译）")
          + "<p style='font-family:Menlo,monospace;font-size:15px;background:#eef3fa;padding:12px;border-radius:8px'>{{WHOLE_DOCUMENT}}<br>"
            "这是我们想放回整篇文档语境中的分块<br>{{CHUNK_CONTENT}}<br>"
            "请给出一段简短精炼的上下文，说明这个分块在整篇文档中的位置，以便改进该分块的搜索检索。只回答这段精炼的上下文，不要输出其他内容。</p>"
          + "<p>{{…}} 是占位符：运行时分别填入整篇文档和当前分块。</p>", "font-size:16px")
     + src_line("anthropic.com/engineering/contextual-retrieval"))

page(29, "上下文增强嵌入降低了检索失败率", "Contextual Embeddings",
     fr(29, (28, 131, 1146, 687),
        "<p>纵轴：前 20 项检索的平均失败率（Failed Retrievals@20，%）。</p>"
        + P("标准检索 Standard") + "<p>仅嵌入：<b>5.7%</b><br>嵌入 + BM25：<b>5.0%</b></p>"
        + P("上下文增强检索 Contextual") + "<p>上下文嵌入：<b>3.7%</b><br>上下文嵌入 + 上下文 BM25：<b>2.9%</b></p>"
        + "<p>箭头：同类方法之间的下降（5.7→3.7，5.0→2.9）。</p>", wmax=820, size=18))

page(30, "延迟分块", "Late Chunking",
     bul(50, 140, 470, ["<b>延迟分块</b>：用长上下文编码器嵌入<b>整篇文档</b>，再在每个分块的范围内对 token 向量做平均池化",
                        "与上下文增强检索相比：不调用 LLM，也不给每个分块加 token；上下文就携带在向量里"], 21)
     + fig(30, (565, 46, 1224, 673), 560, 100, 600)
     + at(560, 660, 600, "左：朴素分块（各块独立嵌入，i.i.d.）　右：延迟分块（条件嵌入：先嵌入整篇，再分块池化）", cls="cap", style="font-size:14px")
     + src_line("Günther et al., 2024"))

page(31, "不同分块大小下的延迟分块检索结果", "Late Chunking by Chunk Size",
     fig(31, (61, 104, 1150, 409), 40, 115, 760)
     + fig(31, (39, 421, 1172, 708), 40, 335, 760)
     + at(830, 120, 420, "<p><b>上表</b>：四个数据集上朴素分块 Naive 与延迟分块 Late 的检索得分。按固定 256 token 切分时平均 52.2 → 54.0；按 5 句切分时 52.4 → 54.3。</p>"
          "<p><b>下图</b>：nDCG@10 随分块大小（8–512 token）变化，蓝 = 朴素，绿 = 延迟。<b>分块越小，延迟分块的提升越大</b>（QMSum 最明显）。</p>", "font-size:17px"))

page(32, "层次 / 树结构索引：RAPTOR", "Hierarchical/Tree-Structured Indexing: RAPTOR",
     fig(32, (25, 125, 1202, 496), 50, 115, 1000)
     + at(1070, 140, 190, "左：RAPTOR 树（叶层 → 根层）<br>中：一层的形成：1. 聚类 2. LLM 摘要<br>右：节点内容：编号、子节点、摘要文本、文本嵌入", cls="cap", style="font-size:14px")
     + bul(50, 445, 1180, ["答案分散在整篇文档里的问题，单个分块的表示帮不上忙",
                           "<b>自底向上建树</b>：嵌入分块 → 聚类 → 用 LLM 给每个簇写摘要 → 嵌入摘要 → 重复",
                           "<b>跨层检索</b>：细节问题匹配叶节点，主题性问题匹配上层节点"], 20)
     + src_line("Sarthi et al., 2025"))

page(33, "RAPTOR 例子：灰姑娘", "RAPTOR",
     fig(33, (99, 106, 1081, 555), 210, 110, 860)
     + at(80, 525, 1120, "灰姑娘的两个问题：Q1「故事的核心主题是什么？」Q2「她是怎样获得圆满结局的？」<br>"
          "<b>方框高亮</b> = RAPTOR 选中的节点（橙 Q1、紫 Q2）；<b>箭头</b> = DPR 检索到的叶节点。<br>"
          "RAPTOR 的上下文通常已经包含 DPR 找到的内容——要么直接包含，要么包含在某个摘要里。", "font-size:19px;text-align:center"))

page(34, "GraphRAG：在 LLM 建的图上面向查询摘要", "GraphRAG",
     fr(34, (15, 140, 802, 635),
        P("索引时 Indexing Time") + "<p>源文档 →（抽取文本、分块）→ 文本块 →（领域定制摘要）→ 实体与关系 → 知识图谱 →（社群检测）→ 图社群</p>"
        + P("查询时 Query Time") + "<p>图社群 →（领域定制摘要）→ 社群摘要 →（面向查询的摘要）→ 各社群的答案 →（面向查询的摘要）→ <b>全局答案</b></p>",
        wmax=680, y=120, size=18)
     + src_line("Edge et al., 2024"))

page(35, "GraphRAG：更多变体", "GraphRAG: More Variants",
     fb(35, (43, 142, 1200, 675),
        "流程（中间）：查询处理器 → 检索器 → 数据源 → 组织器 → 生成器。左：文本与图像数据（RAG）；右：图结构数据（GraphRAG）——知识图谱、分子、社交网络、引文网络、路网等。",
        y=115, w=950, size=17)
     + src_line("Han et al., 2025"))

page(36, "向量搜索", "Vector Search",
     bul(60, 140, 1160, ["任务：给定一个查询向量，从 N 个分块向量中返回前 k 个",
                         "精确搜索：暴力扫描，每个查询 O(N·d)",
                         ("近似最近邻（ANN）：牺牲一点召回率，换来大幅提速", [
                             "倒排文件索引（IVF）：对索引聚类，只探查最近的几个质心",
                             "乘积量化（PQ）：把每个向量压缩成一个短编码",
                             "HNSW：多层邻近图，从粗糙的上层开始贪心下降"])], 26))

page(37, "HNSW", "Hierarchical Navigable Small World",
     fig(37, (48, 160, 608, 673), 40, 125, 560)
     + bul(650, 170, 580, ["<b>分层</b>：所有向量都在最底层，越往上采样越稀疏",
                           "<b>搜索</b>：从顶层出发，贪心地向查询跳转；卡住了就下降一层",
                           "<b>快</b>：约 log N 次跳转，召回率高"], 25)
     + at(40, 640, 560, "图中纵轴：特征半径逐层减小（Decreasing characteristic radius）", cls="cap", style="font-size:13px"))

page(38, "HNSW：图是怎么建的（备用页）", "How the graph is built (backup)",
     bul(60, 160, 600, ["<b>逐个插入</b>向量",
                        "<b>随机选它的最高层</b>：大多数节点留在第 0 层，只有少数到达顶层",
                        "<b>在每一层建立连接</b>：连向 M 个最近邻，外加一条用启发式选出、通往另一个簇的连接，让贪心遍历不会被困住"], 24)
     + fig(38, (686, 96, 1228, 629), 690, 110, 540)
     + at(690, 655, 540, "图：插入的元素（绿）连向簇 1 内的近邻，另加一条启发式选出的长连接通向簇 2", cls="cap", style="font-size:13px"))

# ---------------- 四、检索 ----------------
page(40, "检索器的不同类型", "Different Types of Retrievers",
     at(60, 140, 1160, "我们的检索系统该怎样检索相关段落？", "font-size:28px")
     + bul(60, 230, 1160, ["词项重合（BM25）", "向量检索（DPR、句向量）", "其他神经系统（ColBERT）"], 30))

page(41, "BM25：至今仍是用得最广的", "BM25: the most widely used (even today)",
     formula(41, (60, 170, 1150, 600), 60, 140, 1000)
     + at(60, 560, 1160, "标注中译：IDF(q<sub>i</sub>) = q<sub>i</sub> 有多稀有；f(q<sub>i</sub>, D) = q<sub>i</sub> 在 D 中出现几次；|D| / avgdl = 文档长度相对平均长度；"
          "N = 集合里的文档数；n(q<sub>i</sub>) = 含 q<sub>i</sub> 的文档数。", "font-size:19px;background:#fff"))

page(42, "IDF 对比与词频饱和", "IDF Comparison and Term Frequency Saturation",
     fig(42, (12, 204, 616, 611), 30, 120, 600)
     + fig(42, (629, 187, 1257, 611), 650, 110, 600)
     + at(30, 540, 600, "<b>左</b>：BM25 IDF 与标准 IDF 对比（N = 10,000）。横轴：文档频率（占集合 %）；红虚线 = 50% 阈值。BM25 IDF 在词出现于超过一半文档时变为<b>负值</b>（粉色区域）。", cls="cap", style="font-size:15px")
     + at(650, 540, 600, "<b>右</b>：BM25 词频饱和。横轴：词频；纵轴：TF 部分得分；k<sub>1</sub> = 0.5 / 1.2 / 2.0 / 5.0。k<sub>1</sub> 越大，重复出现的加分越多；k<sub>1</sub> 小时很快饱和，近似「出现 / 没出现」。", cls="cap", style="font-size:15px")
     + src_line("图片来源：mbrenndoerfer.com/writing/bm25-search-algorithm-elasticsearch-implementation"))

page(43, "DPR：稠密段落检索", "DPR: dense passage retrieval",
     fig(43, (40, 165, 1280, 640), 40, 125, 1000)
     + at(1050, 140, 210, "<p><b>离线</b>：段落 → 段落编码器 E<sub>P</sub>(p) → 段落向量 → 向量索引</p>"
          "<p><b>在线</b>：查询 q → 查询编码器 E<sub>Q</sub>(q) → 查询向量 → 与索引做点积 E<sub>Q</sub>(q)<sup>T</sup>E<sub>P</sub>(p) → 前 k 个段落</p>", "font-size:15px")
     + src_line("Karpukhin et al., 2020"))

page(44, "DPR：训练", "DPR: dense passage retrieval",
     fb(44, (54, 158, 1138, 653),
        "上：<b>对比训练损失</b>——对正样本 p<sub>i</sub><sup>+</sup> 和 n 个负样本 p<sub>i,j</sub><sup>−</sup> 的得分做 softmax，取正样本概率的负对数。"
        "中：<b>内积相似度</b> s(q<sub>i</sub>, p) = E<sub>Q</sub>(q<sub>i</sub>)<sup>T</sup>E<sub>P</sub>(p)。下：问题编码器 E<sub>Q</sub>(·; θ<sub>Q</sub>) 与段落编码器 E<sub>P</sub>(·; θ<sub>P</sub>)；两侧红虚线：梯度同时更新两个编码器。",
        y=115, w=880, size=17)
     + src_line("Karpukhin et al., 2020"))

page(45, "给检索器打分：Hit@k、Failed@k、nDCG@k", "Scoring a Retriever",
     formula(45, (95, 140, 1170, 665), 40, 115, 860)
     + at(920, 125, 330, "<p><b>Hit@k</b>：前 k 个里有任何相关段落记 1，否则记 0；在前 k 中的位置无关紧要。</p>"
          "<p><b>Failed@k</b>：前 k 个里一个相关段落都没有的查询比例 = 1 − Hit@k。</p>"
          "<p><b>nDCG@k</b>：DCG 按理想排序的 DCG（IDCG）归一化；DCG 把第 i 名段落的相关度 rel<sub>q,i</sub> 按排名位置打折（除以 log<sub>2</sub>(i+1)）。</p>",
          "font-size:17px"))

page(46, "给检索器打分：MRR@k、Recall@k", "Scoring a Retriever: MRR@k, Recall@k",
     formula(46, (90, 185, 870, 630), 40, 130, 700)
     + at(780, 140, 460, "<p><b>MRR@k</b>：第一个相关段落排名的倒数，对所有查询取平均；不在前 k 名内记 0。</p>"
          "<p><b>Recall@k</b>：前 k 名里找到的相关段落数 ÷ 该查询的全部相关段落数，再对所有查询取平均。</p>", "font-size:21px"))

page(47, "DPR 在 5 个数据集中 4 个胜过 BM25", "DPR beats BM25",
     at(50, 120, 1180, "<b>训练</b>：对比损失，负样本 = 批内负样本 + BM25 难负样本", "font-size:24px")
     + fig(47, (43, 235, 1205, 525), 50, 180, 1160)
     + at(50, 480, 1180, "测试集上的前 20 / 前 100 检索准确率。Single / Multi = DPR 用单个 / 合并的训练集训练。"
          "BM25 只在 SQuAD 上领先（前 20：68.8 vs. DPR 63.2）；BM25 + DPR 是两者结合。", cls="cap", style="font-size:18px")
     + src_line("Karpukhin et al., 2020"))

page(48, "1,000 组问答就足以胜过 BM25", "1,000 QA pairs are enough to beat BM25",
     fig(48, (32, 158, 651, 655), 30, 120, 560)
     + fig(48, (699, 314, 1248, 644), 620, 290, 630)
     + at(620, 125, 630, "<p><b>不需要额外预训练</b>：DPR 也胜过端到端训练的 ORQA 和 REALM。</p>"
          "<p>左图：前 k 准确率随检索段落数 k 变化；只用 1k 训练样本的 DPR（橙）已在 BM25（蓝）之上，训练数据越多越高。</p>", "font-size:18px"))

page(49, "混合搜索与倒数排名融合", "Hybrid Search and Reciprocal Rank Fusion",
     bul(60, 130, 1160, ["两种方法的失败方式不同：BM25 抓不住改写（同义不同词），稠密检索抓不住罕见字面量（如错误码、产品编号）",
                         "<b>混合搜索</b>：两个检索器都跑，再融合两份排序列表",
                         ("<b>倒数排名融合</b>（RRF）：合并名次，而不是原始分数", ["不需要按语料库调参，适用于任意数量的检索器"])], 24)
     + formula(49, (270, 525, 960, 650), 300, 480, 600))

page(50, "交叉编码器与重排序", "Cross-Encoders and Reranking",
     bul(60, 125, 1160, ["<b>双编码器 Bi-encoder（检索）</b>：查询和段落分别编码",
                         "<b>交叉编码器 Cross-encoder（重排序）</b>：查询和段落<b>一起</b>过模型，两者之间做完整注意力"], 22)
     + fig(50, (86, 298, 1151, 672), 120, 250, 1000)
     + src_line("Humeau et al., 2020"))

page(51, "延迟交互：给 token 打分，不给文档打分", "Late Interaction",
     at(50, 120, 1180, "<b>延迟交互</b>：每个 token 保留一个向量，查询和段落独立编码，只在打分时交互；打分方式是 <b>MaxSim</b>", "font-size:21px")
     + formula(51, (460, 262, 780, 345), 480, 165, 300)
     + fig(51, (13, 353, 1280, 701), 30, 260, 1100)
     + at(30, 655, 1100, "(a) 基于表示的相似度（DSSM、SNRM） (b) 查询-文档交互（DRMM、KNRM） (c) 全交互（BERT） (d) <b>延迟交互</b>（ColBERT）", cls="cap", style="font-size:14px;background:#fff"))

page(52, "ColBERT 的总体架构", "General Architecture of ColBERT",
     fr(52, (31, 142, 987, 626),
        "<p>查询编码器 f<sub>Q</sub> 输出每个查询 token 的向量（绿）；文档编码器 f<sub>D</sub> 输出每个文档 token 的向量（蓝），可以<b>离线建索引</b>（灰框）。</p>"
        "<p>每个查询 token 和所有文档 token 算相似度，取最大值（<b>MaxSim</b>），再把各查询 token 的最大值相加（Σ）得到分数。</p>", wmax=820, size=18)
     + src_line("Khattab & Zaharia, ColBERT: Efficient and effective passage search via contextualized late interaction over BERT, SIGIR 2020"))

page(53, "ColBERT 与其他方法对比", "ColBERT vs. Other Approaches",
     fig(53, (43, 132, 1243, 385), 40, 115, 820)
     + fig(53, (37, 373, 1231, 681), 40, 400, 820)
     + at(880, 120, 370, "<p><b>上表（端到端检索）</b>：ColBERT 端到端 MRR@10 = 36.0，BM25（官方）16.7；延迟 458 ms；Recall@1000 = 96.8。</p>"
          "<p><b>下表（重排序）</b>：ColBERT MRR@10 = 34.9，重排延迟 61 ms、7B FLOPs/查询；BERT<sub>base</sub> 34.7 / 36.0，但要 10,700 ms、97T FLOPs（约 13,900 倍）。</p>",
          "font-size:16px"))

page(54, "快检索器与慢检索器", "Fast vs Slow Retrievers",
     at(50, 125, 1180, """<table style="width:100%;font-size:19px;line-height:1.35">
<tr style="background:#f1efec;border-bottom:2px solid #111"><th style="text-align:left;padding:8px">检索器</th><th style="text-align:left">离线预计算</th><th style="text-align:left">查询延迟</th><th style="text-align:left">擅长</th><th style="text-align:left">失效于</th></tr>
<tr style="border-bottom:1px solid #ccc"><td style="padding:10px 8px"><b>BM25（稀疏）</b></td><td>倒排索引</td><td>62 ms　<b>快</b></td><td>精确词项：编号、名字、错误码</td><td>改写、同义词</td></tr>
<tr style="border-bottom:1px solid #ccc"><td style="padding:10px 8px"><b>DPR（双编码器）</b></td><td>每个段落一个向量</td><td>几十 ms　<b>快</b></td><td>语料库规模的语义匹配</td><td>罕见字面量；需要标注好的配对</td></tr>
<tr style="border-bottom:1px solid #ccc"><td style="padding:10px 8px"><b>ColBERT（延迟交互）</b></td><td>每个 token 一个向量</td><td>端到端 458 ms　<b>中等</b></td><td>大规模的 token 级证据</td><td>索引大小按 token 而不是文档算</td></tr>
<tr style="border-bottom:2px solid #111"><td style="padding:10px 8px"><b>交叉编码器（BERT-base）</b></td><td>无</td><td>每 1k 段落 10,700 ms　<b>慢</b></td><td>在候选短名单上精度高</td><td>无法扫描整个语料库</td></tr></table>""")
     + src_line("延迟数据来自 Khattab &amp; Zaharia (2020)，MS MARCO；DPR 来自 Karpukhin et al. (2020)，硬件不同"))

# ---------------- 五、智能体式 RAG ----------------
page(56, "智能体式 RAG：把检索放进循环", "Agentic RAG: Retrieval inside the Loop",
     at(60, 150, 1160, "到目前为止的一切都能把<b>一个</b>问题答好。但没有一个能决定<b>要不要检索、问什么、何时停止</b>。", "font-size:28px;line-height:1.6")
     + fig(56, (140, 265, 740, 440), 340, 235, 600)
     + bul(60, 440, 1160, ["检索应该是智能体采取的一个<b>行动</b>",
                           "三个决策：(1) 检索还是直接回答；(2) 发出什么查询；(3) 结果是否足够好"], 27))

page(57, "Self-RAG：自我反思式 RAG", "Self-reflective RAG",
     fr(57, (54, 142, 893, 676),
        "<p>Self-RAG 学会<b>检索、评判和生成</b>文本段落，以提升整体生成质量、事实性和可核实性。</p>"
        + P("例：美国各州的名字是怎么来的？")
        + "<p><b>第 1 步 按需检索</b>：模型生成到需要证据时输出 Retrieve token。</p>"
        + "<p><b>第 2 步 并行生成片段</b>：对每个检索段落生成一个片段，并标注 相关 / 不相关（Relevant / Irrelevant）、有依据 / 部分有依据（Supported / Partially）。</p>"
        + "<p><b>第 3 步 评判并选出最佳片段</b>：① &gt; ③ &gt; ②，保留最好的继续生成。</p>", wmax=780, size=16)
     + src_line("Asai et al., 2024"))

page(58, "CRAG：用评判器给检索打分", "CRAG: a critic grades the retrieval",
     fr(58, (390, 142, 1147, 679),
        "<p><b>检索评估器</b>评估检索文档与输入的相关性，估计一个置信度，据此触发不同的知识检索动作：</p>"
        + "<p><b>正确 Correct</b>：知识精炼——把文档分解成片段、过滤、重组（k<sub>in</sub>）</p>"
        + "<p><b>错误 Incorrect</b>：知识搜索——改写查询、上网搜索、挑选（k<sub>ex</sub>）</p>"
        + "<p><b>模糊 Ambiguous</b>：两者都用（x + k<sub>in</sub> + k<sub>ex</sub>）</p>"
        + "<p>例：「Death of a Batman 的编剧是谁？」</p>", wmax=780, size=17)
     + src_line("Yan et al., 2024"))

page(59, "Search-R1：用强化学习学搜索策略", "Search-R1",
     fb(59, (58, 161, 1222, 621),
        "真实轨迹。问题：Jed Hoyer 和 John William Henry II 谁年龄更大？（标准答案：John William Henry II）"
        "模型 &lt;think&gt; 思考 → &lt;search&gt; 搜索 → 读 &lt;information&gt; → 再思考、再搜索，共搜索 3 次，查到 Henry 生于 1949 年、Hoyer 生于 1973 年，最后 &lt;answer&gt; 作答。"
        "Search-R1 用多轮搜索交互优化 LLM 的推理轨迹。", y=115, w=1000, size=17)
     + src_line("Jin et al., 2025"))

page(60, "Search-R1：训练", "Search-R1: learn the search policy with RL",
     fig(60, (124, 142, 951, 478), 40, 120, 700)
     + fig(60, (163, 503, 1012, 697), 40, 420, 700)
     + at(770, 125, 480, "<p><b>上图</b>：PPO / GRPO 加搜索引擎。采样（Rollout）模块里，策略 LLM 与搜索引擎交替；其余部分（奖励模型、参考 LLM、价值 LLM、GAE / 组计算）与常规 PPO / GRPO 相同。</p>"
          "<p><b>下方提示词（中译）</b>：回答给定问题。每次得到新信息时，先在 &lt;think&gt; 内推理；缺知识时可用 &lt;search&gt; 查询 &lt;/search&gt; 调用搜索引擎，结果返回在 &lt;information&gt; 中；可以搜索任意多次；不再需要外部知识时直接在 &lt;answer&gt; 中给出答案。</p>",
          "font-size:16px")
     + src_line("Jin et al., 2025"))

page(61, "Search-R1：结果", "Search-R1: learn the search policy with RL",
     fig(61, (43, 163, 826, 595), 30, 120, 760)
     + fig(61, (824, 125, 1259, 410), 830, 110, 420)
     + fig(61, (833, 410, 1280, 694), 830, 400, 420)
     + at(30, 545, 780, "表：Qwen2.5-7B 上各方法在通用问答（NQ、TriviaQA、PopQA）和多跳问答（HotpotQA、2wiki、Musique）上的精确匹配。"
          "Search-R1-base 在 NQ 0.480、TriviaQA 0.638、PopQA 0.457、HotpotQA 0.433、Musique 0.196 最好；RAG 分别为 0.349、0.585、0.392、0.299、0.058。"
          "右图：训练中回答长度、有效搜索次数和训练奖励随步数的变化。", cls="cap", style="font-size:16px")
     + src_line("Jin et al., 2025"))

# ---------------- 六、失效模式 ----------------
page(63, "RAG 的问题", "Issues with RAG",
     card(40, 130, 380, 500, P("<span class='hly'>检索侧</span> " + en("Retrieval-side", 15))
          + "<p style='margin-top:18px'><b>召回上限</b><br>缺失的证据限制了智能体</p>"
            "<p style='margin-top:14px'><b>索引过时</b><br>嵌入没有更新</p>"
            "<p style='margin-top:14px'><b>权限泄露</b><br>用了无权访问的内容</p>", bg="#dde8f3", size=21)
     + card(450, 130, 380, 500, P("<span class='hly'>阅读侧</span> " + en("Reader-side", 15))
            + "<p style='margin-top:18px'><b>迷失在中间</b><br>位置偏差</p>"
              "<p style='margin-top:14px'><b>分心</b><br>相似但无关的内容</p>"
              "<p style='margin-top:14px'><b>证据冲突</b><br>来源之间或与模型知识冲突</p>", bg="#f8ddd3", size=21)
     + card(860, 130, 380, 500, P("<span class='hly'>循环侧</span> " + en("Loop-side", 15))
            + "<p style='margin-top:18px'><b>错误累积</b><br>早期错误影响后续决策</p>"
              "<p style='margin-top:14px'><b>没有停止规则</b><br>缺少明确的结束条件</p>"
              "<p style='margin-top:14px'><b>提示注入</b><br>检索到的文本操纵智能体</p>", bg="#e1efd6", size=21))

d.run()
