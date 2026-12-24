# Stanford CS329Z · Engineering AI Agents 中文学习笔记
<img width="2940" height="1602" alt="image" src="https://github.com/user-attachments/assets/aac47c18-6e45-44de-b6d7-2ccd514425f8" />

这是我学习斯坦福公开课 [CS329Z: Engineering AI Agents（Fall 2026）](https://cs329z.stanford.edu/) 的中文笔记和中文译制课件。课程讲怎样用大模型搭建智能体系统：RAG、工具调用、框架与编排、设计模式、记忆、多智能体、优化、数据、评测和安全。

我希望这个仓库能帮助中文读者看懂这门课。

## 仓库特点

![中文幻灯片翻页浏览：点「英文原图」或按 E，同一页在中文版和英文原版之间切换](docs/slides-zh-demo.gif)

- **中英对照的中文幻灯片**：英文课件逐页译成中文，页码和原版一一对应，版式按原图重排，图表和截图保留原样。已译好的 17 讲各有一个翻页浏览页（`slides-zh/index.html`），点底部的「英文原图」按钮或按 `E`，当前这一页立刻切换成英文原版，再按一次切回中文。看中文时遇到术语或想核对原意，不用翻 PDF 找页码。上图是第 06 讲第 16、17 页的效果。
- **逐页课堂笔记**：笔记按幻灯片顺序写，每一节标出页码，插入中文幻灯片，下方附英文原图链接。第 14、16 讲是对谈，按对话顺序分节，标出视频时间。笔记还收录了老师口头补充的内容和课堂问答。
- **每讲开头都有总览**：一段总结，加一张课程结构表，列出每部分讲了什么，方便按页码或视频时间找到想看的内容。
- **原始资料**：有课件的各讲都附英文原版 PDF，笔记开头还列了能找到的课程视频和阅读材料（论文、博客）链接。
- **补充图解**：难懂的概念另画了中文图解，例如第 06 讲的提示链、STORM、Archon、Reflexion、事件日志（见 `lectures/06-agent-design-patterns-scaffolds/diagrams/`）。

## 推荐重点看什么

目前第 01–18 讲的笔记都已做完。第 19 讲已有中文幻灯片（`lectures/19-personal-agents/slides-zh/index.html`）、[英文课件](lectures/19-personal-agents/slides.pdf)和[阅读材料](lectures/19-personal-agents/notes.md)，笔记还在整理中（见下面的课程进度表）。

| 想了解 | 看哪一讲 |
|---|---|
| 智能体是什么，由哪些部分组成 | 01 什么是智能体系统（另有逐页讲稿 `script.md`，可以照着重讲） |
| 给工程师的大模型基础 | 02 LLMs for Builders |
| RAG 怎么做 | 03 检索增强生成 |
| 模型怎么调用工具：函数调用、Toolformer、MCP | 04 工具使用 |
| 怎么用 DSPy、LangGraph 搭工作流，用 Temporal 编排任务 | 05 框架与编排 |
| 工作流和智能体的常用模式、上下文管理 | 06 设计模式与脚手架（有补充图解） |
| 智能体怎么记东西 | 07 记忆架构 |
| 多个智能体怎么协作 | 08 多智能体系统 |
| 提示词优化（DSPy、GEPA）和微调、强化学习 | 09 优化（125 页，全部译成中文） |
| 智能体基准怎么建、怎么跑：Terminal-Bench 与 Harbor | 10 嘉宾讲座 Terminal-Bench |
| 智能体的训练数据从哪里来：轨迹、环境、奖励劫持 | 11 智能体需要什么数据？ |
| 该用哪些任务和轨迹训练，少而精还是多而全 | 12 数据选择与质量 |
| 怎样设计好基准、怎样的分数才可信 | 13 评测基础与基准设计 |
| 一线做智能体的经验：评测驱动、可验证与判断类任务、还要不要审代码 | 14 吴恩达炉边谈话（对谈，无幻灯片） |
| 评分器怎么选、大模型当评委的偏差、pass@k 与 pass^k | 15 大模型当评委与评测基础设施 |
| 一个基准从想法到被业界采用：SWE-bench 的幕后故事 | 16 嘉宾讲座 SWE-bench（对谈，无幻灯片） |
| 智能体有哪些安全风险：提示注入、数据外泄、防护栏怎么设 | 17 智能体安全与风险 |
| 编程智能体怎么来的：HumanEval → InterCode → SWE-bench → SWE-agent，评测和 harness 怎样共同演化 | 18 编程智能体 |

## 怎么使用

**在线看**：直接在 GitHub 上打开各讲的 `notes.md`，中文幻灯片图片会显示在正文里。

**看中文幻灯片翻页版**：GitHub 不能直接运行 HTML 页面，要先下载到本地：

```bash
git clone --recurse-submodules https://github.com/HUA1255/Stanford-Agent-Course.git
```

然后双击某一讲的 `slides-zh/index.html`，用浏览器打开即可，不需要装任何东西。操作方法：

| 操作 | 按键 / 按钮 |
|---|---|
| 翻页 | `←` `→`、空格，或点画面左半边 / 右半边，手机上左右滑动 |
| 切换中文版 / 英文原图 | `E`，或点底部「英文原图」按钮 |
| 跳到某页 | 底部下拉框，或在网址后加 `#p37` |
| 第一页 / 最后一页 | `Home` / `End` |
| 全屏 | `F` |

仓库约 1 GB（主要是幻灯片里的图表和截图），克隆需要一些时间。

**只要某一讲的课件**：在 GitHub 上进入那一讲的目录，下载 `slides.pdf`（英文原版），或下载 `slides-zh/` 里的图片（中文版）。

## 目录结构

```
lectures/NN-<主题>/
  notes.md     # 课次信息、阅读材料、我的笔记
  slides.pdf   # 课程官方课件（英文原版）
  slides/pNN.jpg  # 英文原版截图，每页一张（从 PDF 导出），翻页浏览页切换英文时显示它
  slides-zh/      # 我做的中文译制幻灯片
    index.html    #   翻页浏览页：← → 翻页，E 切换英文原图，F 全屏，#p37 直达某页
    src/pNN.html  #   每页的中文幻灯片（HTML + slide.css 排版，文字是矢量，放大也清晰）
    src/img/      #   从原 PDF 裁下的图表和截图，嵌在单页 HTML 里
    src/build.py  #   生成单页 HTML 的脚本：每页放什么（需要 pymupdf，渲染要 Chrome）
    pNN.jpg       #   单页 HTML 的 1280×720 渲染图，笔记里的插图用它
assignments/
  README.md              # 作业总览：两次作业的中文题目整理
  hw1-handout-zh.md      # HW1 讲义中文全文翻译
  hw2-handout-zh.md      # HW2 讲义中文全文翻译
  diagrams/              # HW1 图解：总览、priority、daily_digest、bm25、任务闭环流程
  assignment1-harness/   # HW1，git submodule → github.com/cs329z/assignment1-harness
  assignment2-harness/   # HW2，git submodule → github.com/cs329z/assignment2-harness
docs/                    # README 用的演示图
scripts/
  lectures.json          # 课次元数据
  fetch_slides.py        # 建目录 + 下载课件 + 重建笔记插图
  zh_slides/             # 中文译制幻灯片的共享库（裁图、排版、渲染、版面检查、对照检查）
  lecture_tools/         # 整理笔记用的小工具：slides.py（读 PDF、导出截图）、fix_transcript.py（按勘误表订正转录稿）、mindmap.py（从大纲生成 XMind 导图）、notes_deck.py（把笔记里用到的幻灯片合成一个翻页页面）
```

## 课件来源与更新

英文课件来自课程官网 <https://cs329z.stanford.edu/>，版权归课程所有，收录在各讲的 `slides.pdf`，中文译制幻灯片基于这些课件制作。课程发布新课件后，用下面的脚本下载课件、导出截图：

```bash
python3 scripts/fetch_slides.py   # 导出笔记插图需要 pymupdf：pip install pymupdf
```

新课件发布后，在 `scripts/lectures.json` 中补充 `slides` 字段并重新运行 `fetch_slides.py`，就能下载课件。脚本也会补齐笔记和讲稿里引用的缺图，已有的笔记不会覆盖。重建中文插图还需要这一讲的 `slides-zh/src/build.py` 和 Google Chrome。

## 课程进度

| # | 日期 | 课次 | 课件 | 视频 |
|---|---|---|---|---|
| 01 | 2026-09-23 | [Introduction — What Are Agentic Systems?](lectures/01-introduction-agentic-systems/notes.md) | ✅ | [▶](https://youtu.be/DGI4vucR71w) |
| 02 | 2026-09-28 | [LLMs for Builders](lectures/02-llms-for-builders/notes.md) | ✅ | [▶](https://youtu.be/Vr1NzH8bT44) |
| 03 | 2026-09-30 | [Retrieval-Augmented Generation (RAG)](lectures/03-retrieval-augmented-generation/notes.md) | ✅ | [▶](https://youtu.be/psLc-46GqY0) |
| 04 | 2026-10-05 | [Tool Use & Function Calling](lectures/04-tool-use-function-calling/notes.md) | ✅ | [▶](https://youtu.be/s0S38lz6O7M) |
| 05 | 2026-10-07 | [Frameworks & Orchestration](lectures/05-frameworks-orchestration/notes.md) | ✅ | [▶](https://youtu.be/q0Q-Hy8TTps) |
| 06 | 2026-10-12 | [Agent Design Patterns & Scaffolds](lectures/06-agent-design-patterns-scaffolds/notes.md) | ✅ | [▶](https://youtu.be/JC_pLC5EX_w) |
| 07 | 2026-10-14 | [Agent Memory Architectures](lectures/07-agent-memory-architectures/notes.md) | ✅ | [▶](https://youtu.be/qh5tP6PBZ6U) |
| 08 | 2026-10-19 | [Multi-Agent Systems](lectures/08-multi-agent-systems/notes.md) | ✅ | [▶](https://youtu.be/TlX_ft_PQIM) |
| 09 | 2026-10-21 | [Optimization](lectures/09-optimization/notes.md) | ✅ | [▶](https://youtu.be/e_m99aR7_3Q) |
| 10 | 2026-10-26 | [Guest Lecture: Terminal-Bench (Ryan Marten, Alex Shaw)](lectures/10-guest-terminal-bench/notes.md) | ✅ | [▶](https://youtu.be/7GW-9ug2nvw) |
| 11 | 2026-10-28 | [What Data Do Agents Need?](lectures/11-what-data-do-agents-need/notes.md) | ✅ |  |
| 12 | 2026-11-02 | [Data Selection & Quality](lectures/12-data-selection-quality/notes.md) | ✅ |  |
| 13 | 2026-11-04 | [Evaluation Fundamentals & Benchmark Design](lectures/13-evaluation-fundamentals-benchmark-design/notes.md) | ✅ |  |
| 14 | 2026-11-09 | [Fireside Chat with Andrew Ng](lectures/14-fireside-chat-andrew-ng/notes.md) | — | [▶](https://youtu.be/aDHf1r6ZZRA) |
| 15 | 2026-11-11 | [LLM-as-Judge & Evaluation Infrastructure](lectures/15-llm-as-judge-eval-infrastructure/notes.md) | ✅ |  |
| 16 | 2026-11-16 | [Guest Lecture: SWE-bench (Carlos Jimenez, Alexander Wettig)](lectures/16-guest-swe-bench/notes.md) | — |  |
| 17 | 2026-11-18 | [Agent Safety & Guardrails](lectures/17-agent-safety-guardrails/notes.md) | ✅ |  |
| 18 | 2026-11-30 | [Coding & Software Agents](lectures/18-coding-software-agents/notes.md) | ✅ |  |
| 19 | 2026-12-02 | [Personal Agents](lectures/19-personal-agents/notes.md) | ✅ |  |
| — | 2026-12-09 | Final Project Demo Day | — | |

## 作业

| 作业 | 发布 | 截止 | 位置 |
|---|---|---|---|
| HW1 | 2026-10-05 | 2026-10-30 | [assignments/assignment1-harness](assignments/assignment1-harness) |
| HW2 | 2026-11-01 | 2026-11-23（任务提交）；2026-12-02（互评） | [assignments/assignment2-harness](assignments/assignment2-harness) |

各题的中文整理见 [assignments/README.md](assignments/README.md)，也可以直接看讲义的中文全文（[HW1](assignments/hw1-handout-zh.md)、[HW2](assignments/hw2-handout-zh.md)）。

做 HW1 时，可以先看[两部分怎么接起来、智能体循环和分数构成](assignments/diagrams/hw1.html)（下载后用浏览器打开），再看 [priority 怎么从模型的回复里解析出优先级](assignments/diagrams/priority-parse-flow.png)。另有我自己解法的图解（会透露解题思路，建议先自己做）：[daily_digest 流水线](assignments/diagrams/daily-digest-pipeline.png)、[bm25 倒排索引](assignments/diagrams/bm25-inverted-index.png)、[priority 的迭代过程](assignments/diagrams/task-loop-priority.png)；通用做题方法见[任务闭环流程](assignments/diagrams/task-loop.png)。

## 使用许可

- **我做的内容**（中文笔记、中文译制幻灯片、图解、脚本）：欢迎随意使用、修改和分享，转载请注明出处（本仓库链接）。**不要拿去售卖或做任何收费用途。** 也就是采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hans) 协议。
- **课程原始材料**（英文课件 PDF、英文截图、课程视频、作业框架）：版权归 Stanford CS329Z 课程团队所有，这里收录只为方便学习，使用时请遵守课程的规定。中文幻灯片是基于这些课件的翻译，同样只用于学习。

如果课程方认为某些材料不适合放在这里，请提 issue，我会尽快删除。
