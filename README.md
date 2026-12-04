# Stanford CS329Z · Engineering AI Agents 学习笔记

个人学习 [Stanford CS329Z: Engineering AI Agents（Fall 2026）](https://cs329z.stanford.edu/) 的笔记与作业记录。

## 目录结构

```
lectures/NN-<主题>/
  notes.md     # 课次信息、阅读材料、我的笔记
  slides.pdf   # 课程官方课件（英文原版）
  slides/pNN.jpg  # 英文原版截图（脚本从 PDF 导出）
  slides-zh/      # 我做的中文译制幻灯片
    pNN.jpg       #   每页渲染图
    index.html    #   翻页浏览页：← → 翻页，E 切换英文原图，F 全屏，#p37 直达某页
    src/build.py  #   每页放什么；裁图素材和单页 HTML 是中间产物，不入库，由脚本重新生成（需要 Chrome）
assignments/
  assignment1-harness/   # HW1，git submodule → github.com/cs329z/assignment1-harness
scripts/
  lectures.json          # 课次元数据
  fetch_slides.py        # 建目录 + 下载课件 + 重建笔记插图
  zh_slides/             # 中文译制幻灯片的共享库（裁图、排版、渲染、版面检查、对照检查）
  lecture_tools/         # 整理笔记用的小工具：slides.py（读 PPT、导出截图）、fix_transcript.py（按勘误表订正转录稿）
```

## 获取课件

英文课件来自课程官网 <https://cs329z.stanford.edu/>，版权归课程所有，收录在各讲的 `slides.pdf`，中文译制幻灯片基于这些课件制作。仓库体积较大（约 350 MB），克隆时请耐心等待：

```bash
git clone --recurse-submodules <本仓库地址>
python3 scripts/fetch_slides.py   # 导出笔记插图需要 pymupdf：pip install pymupdf
```

新课件发布后，在 `scripts/lectures.json` 中补充 `slides` 字段并重新运行 `fetch_slides.py`，即可下载课件、导出截图（已有文件会跳过）。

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
| 14 | 2026-11-09 | [Fireside Chat with Andrew Ng](lectures/14-fireside-chat-andrew-ng/notes.md) | — |  |
| 15 | 2026-11-11 | [LLM-as-Judge & Evaluation Infrastructure](lectures/15-llm-as-judge-eval-infrastructure/notes.md) | ✅ |  |
| 16 | 2026-11-16 | [Guest Lecture: SWE-bench (Carlos Jimenez, Alexander Wettig)](lectures/16-guest-swe-bench/notes.md) | — |  |
| 17 | 2026-11-18 | [Agent Safety & Guardrails](lectures/17-agent-safety-guardrails/notes.md) | ✅ |  |
| 18 | 2026-11-30 | [Coding & Software Agents](lectures/18-coding-software-agents/notes.md) | ⏳ 未发布 |  |
| 19 | 2026-12-02 | [Personal Agents](lectures/19-personal-agents/notes.md) | ⏳ 未发布 |  |
| — | 2026-12-09 | Final Project Demo Day | — | |

## 作业

| 作业 | 发布 | 截止 | 位置 |
|---|---|---|---|
| HW1 | 2026-10-05 | 2026-10-30 | [assignments/assignment1-harness](assignments/assignment1-harness) |
| HW2 | 2026-11-01 | 2026-11-23（任务提交） | 待拉取：github.com/cs329z/assignment2-harness |

## 声明

课件、作业框架等课程材料版权归 Stanford CS329Z 课程团队所有；本仓库中的笔记为个人学习记录。
