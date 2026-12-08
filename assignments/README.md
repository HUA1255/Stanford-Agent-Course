# 作业总览

CS329Z 有 2 次作业，课程最后有 Final Project（2026-12-09 Demo Day）。两次作业都是课程官方仓库，在这里作为 git submodule 收录。题目以各自的英文讲义为准，这里只是中文整理。

| 作业 | 主题 | 发布 | 截止 | 目录 | 讲义 |
|---|---|---|---|---|---|
| HW1 | 构建智能体框架（Agent Harness） | 2026-10-05 | 2026-10-30 | [assignment1-harness](assignment1-harness) | [PDF](assignment1-harness/cs329z_assignment1_harness.pdf) |
| HW2 | 构建一个评测任务（Evaluation Task） | 2026-11-01 | 任务 2026-11-23；互评 2026-12-02 | [assignment2-harness](assignment2-harness) | [PDF](assignment2-harness/cs329z_assignment2_evaluation.pdf) |

## HW1：构建智能体框架

背景是虚构的能源公司 Cardinal Energy，素材是它的邮件存档和内部文档。代码都写在 `cs329z_hw1/` 里，测试只通过 `cs329z_hw1/adapters.py` 调用。测试分两种：确定性测试（不调模型）和 live 测试（调真实模型，花钱）。

**第 1 部分：LLM 流水线**

| 题目 | 做什么 |
|---|---|
| `priority` | 给邮件分优先级 |
| `daily_digest` | 生成每日邮件摘要 |
| `bm25` | 自己实现 BM25 建索引和检索 |
| `email_qa` | 针对邮件回答问题 |

**第 2 部分：Cardinal 智能体**

| 题目 | 做什么 |
|---|---|
| `tool_registry` | 工具注册 |
| `tool_protocol` | 渲染工具说明，解析模型输出里的工具调用 |
| `agent_loop` | 智能体主循环 |
| `terminal` | 在沙箱里执行终端命令 |
| `compaction` | 压缩上下文 |
| `memory` | 记忆 |
| `guardrails` | 安全护栏 |
| `search_docs` | 搜索和分窗口读取内部文档 |
| `interactive`、`sim_eval` | 和模拟用户对话，并做评测 |

## HW2：构建一个评测任务

用 Harbor 框架 + Docker，评测对象是 mini-SWE-agent（只有一个 bash 工具）+ Gemini 3.8 Flash。总分 100 分，分四部分。

**第 2 节 基础（5%）**：答案写在 `writeup/2_basics/responses.md`

| 题目 | 做什么 |
|---|---|
| P1 `docker-setup` | 装 Docker，拉 `ubuntu:22.04`，进容器确认系统版本 |
| P2 `harbor-setup` | `uv sync`，确认 `harbor --version` 能跑、Docker 客户端连得上服务端；从 `--help` 找出"启动评测"和"查看结果"的命令 |

**第 3 节 跑现成任务（10%）**：产物放 `writeup/3_run_example_tasks/artifacts/`，答案写在同目录 `responses.md`，每问 3–5 句

| 题目 | 做什么 |
|---|---|
| P3 `run-example-task` | 用 oracle（参考解）跑 `tasks/humaneval-0`；回答：哪些文件智能体能看到、哪些只在验证时出现；另外两种 agent 和两种环境后端；验证流程怎么回传 reward |
| P4 `run-example-agent` | 用 mini-SWE-agent 跑 HumanEval；总结做法、找一个关键决策、reward 是否反映质量 |
| P5 `run-swebench-agent` | 下载并跑 SWE-bench Verified 的 `django__django-11099`（Apple 芯片要设 `DOCKER_DEFAULT_PLATFORM=linux/amd64`）；对比 HumanEval |
| P6 `run-terminal-bench-agent` | 下载并跑 Terminal-Bench 2.1 的 `model-extraction-relu-logits`（难题，约 8 小时专家工作量）；不要求通过，重点看进展和卡住的地方 |
| P7 `analyze-trajectories` | 从 7 个选题里挑 3 个，基于三条轨迹画 3 张 PNG 图，每张写 2–3 句解读 |

P7 可选的图：`effort-distribution`、`bash-command-usage`、`exploration-to-implementation`、`repeated-effort`、`context-consulted`、`failure-recovery`、`custom-analysis`。

**第 4 节 自己出一道任务（70%）**：放在 `tasks/<task-id>/`

- 要求：问题描述清楚、能说清考的是什么能力；必须多轮（探索→行动→观察→调整）；环境能从干净的 checkout 构建；oracle 用同一个验证器拿满分；验证器真的检查结果（只查文件存在不算）；reward 在 [0, 1]；像真实用途，不靠含糊或脆弱环境制造难度
- 开发时：反复跑 oracle；也拿错误、不完整的解去测验证器
- 定稿后：一次性跑 5 次 Gemini 尝试，全部产物都交
- 交付：完整 Harbor 任务 + oracle 产物 + 5 次模型产物 + 一页报告 `report.pdf`（模板 `writeup/4_create_tasks/report.tex`）
- 提交前跑 `uv run python check_submission.py`

评分（70 分）：

| 维度 | 分数 | 看什么 |
|---|---|---|
| 可复现 | 10 | 能构建、oracle 拿 1 分、6 份产物齐全 |
| 能力 | 15 | 能力明确、有真实用途、必须多轮 |
| 任务–验证一致 | 15 | 描述里的要求都被检查，检查的都在描述里；什么都不做得 0 分；接受不同于 oracle 的正确解 |
| 难度 | 20 | 5 次里最多成功 2 次（5 分）；失败原因是能力不足，不是任务缺陷（15 分） |
| 报告 | 10 | 如实报告 5 次结果并有思考 |

**第 5 节 互评（15%）**：截止后从课程画廊下载 3 个同学的任务，按 `writeup/5_peer_review/` 模板各写一份评审，合成一个 `peer_review.pdf` 单独提交。每份 5 分：概括 1 分、有证据的评估 2 分、具体改进建议 1 分、完整清楚 1 分。

**提交方式**：任务部分用 Gradescope 的 GitHub 集成提交自己的**私有**仓库（不要公开 fork）；互评单独交 PDF。课程允许用 AI 工具，但会有口头抽查，要能解释自己的设计和代码。
