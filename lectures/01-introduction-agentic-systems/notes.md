# CS329Z Lecture 1 课堂笔记：什么是智能体系统？—— 历史、架构、复合 AI 系统与关键挑战

> 课程：Stanford CS329Z《AI 智能体工程》（Engineering AI Agents）2026 秋季 · 2026-09-23（Wed）第 1 讲
> 讲者：Diyi Yang（主讲）；Michael Ryan、John Yang 开场自我介绍
> 中文配音视频：[B 站【极致中配】](https://www.bilibili.com/video/BV1LaW36WEEk/)（下方「转录稿勘误」针对该视频的中文转录稿）
> 材料：[课程主页](https://cs329z.stanford.edu/) · 幻灯片 [slides.pdf](slides.pdf)（共 71 页，原址 https://web.stanford.edu/class/cs329z/slides/lecture01.pdf）· [英文原视频](https://youtu.be/DGI4vucR71w)
> 课程阅读：
> - Zaharia et al., [The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/), BAIR Blog 2024
> - Lilian Weng, [LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/), Lil'Log 2023
> - Kapoor et al., [AI Agents That Matter](https://arxiv.org/abs/2407.01502), TMLR 2025
>
> 同系列：上一讲：无（第一讲） · [下一讲：Lecture 2 面向智能体开发者的大模型](../02-llms-for-builders/notes.md)

## 总结

智能体（agent）的概念已有半个多世纪，**LLM 带来的「推理 + 工具使用」让它第一次变得通用**；今天的智能体可以统一画成「**LLM 核心 + 规划推理 + 记忆 + 工具 + 环境**」的循环，工程上再按**系统 / 数据 / 评测**三层去拆解——而能力强不等于可靠、安全，这正是本课程要解决的问题。

## 课程结构

| 部分 | 幻灯片 | 内容 |
|---|---|---|
| 一、课程安排 | p2–16 | 课程定位、内容、嘉宾、评分、政策、先修与算力、「用 AI 学习」 |
| 二、智能体简史 | p17–27 | 词源 → 1973 Actor → 合同网 → 心智社会 → 90 年代定义 → RL 时代 → LLM 时代 → 2022–23 智能体爆发 → 模型与智能体能力进步 |
| 三、智能体架构 | p28–53 | 五大组件；规划与推理（CoT、ReAct、SC、Reflexion、多智能体辩论、编排器）；记忆（情景 / 语义 / 程序性）；工具（Toolformer、Gorilla） |
| 四、复合 AI 系统 | p54–59 | 系统 / 数据 / 评测三层；工作流 vs 智能体；RAG；一次工具调用的剖析；MCP |
| 五、关键挑战 | p60–71 | 可靠性、训练、长程、安全、评测；能力-可靠性差距；各种真实失效案例 |

---

## 一、课程安排

### 1. 为什么开这门课（p5）

![幻灯片 p5（中文）](slides-zh/p05.jpg)
[英文原图 p5](slides/p05.jpg)

LLM 智能体时代需要**建模**和**系统**两种视角：

| 视角 | 擅长 |
|---|---|
| LLM 研究者 | 模型如何训练、提示、对齐、评测 |
| 系统研究者 | 如何构建可靠的软件：工具、API、环境、基础设施 |

课程期望：基础理论讲授 + **动手构建和评测智能体**。

### 2. 课程内容（p6）

![幻灯片 p6（中文）](slides-zh/p06.jpg)
[英文原图 p6](slides/p06.jpg)

| 第 1–5 周：基础 | 第 5 周以后 |
|---|---|
| 面向开发者的 LLM | 优化与运行框架（harness） |
| 检索增强生成（RAG） | 智能体系统的数据 |
| 工具使用与函数调用 | 评测与基准设计 |
| 智能体设计与脚手架（scaffold） | 智能体安全与防护 |
| 智能体记忆 | 编程智能体 |
| 多智能体系统 | 主动式智能体（proactive agents） |

特邀嘉宾（p7）：**Terminal-Bench** 团队和 **SWE-bench** 团队。

![幻灯片 p7（中文）](slides-zh/p07.jpg)
[英文原图 p7](slides/p07.jpg)

### 3. 评分（p8–9）

![幻灯片 p8（中文）](slides-zh/p08.jpg)
[英文原图 p8](slides/p08.jpg)

![幻灯片 p9（中文）](slides-zh/p09.jpg)
[英文原图 p9](slides/p09.jpg)

| 项目 | 占比 | 说明 |
|---|---|---|
| 课程项目 | 40% | 提案 5% + 中期报告 5% + 中期演示 5% + 最终提交 15% + 最终系统演示 10% |
| 作业 | 15% | |
| 基于作业的小测 | 15% | 15 分钟口头检查，可问到你提交的任何部分 |
| 论文视频 | 10% | 选一篇课上没讲的 agent 论文，录 10 分钟讲解视频 |
| 同伴互评 | 20% | 评论文视频、中期演示、agent 评测、最终演示；按反馈是否有用、作者是否采纳来打分 |

### 4. 课程政策、先修与算力（p11–12）

![幻灯片 p11（中文）](slides-zh/p11.jpg)
[英文原图 p11](slides/p11.jpg)

![幻灯片 p12（中文）](slides-zh/p12.jpg)
[英文原图 p12](slides/p12.jpg)

- 熟悉斯坦福荣誉准则；**鼓励用 AI 来学习**；上课强烈不建议用笔记本电脑。
- 共 3 天免费迟交（自然日）；同伴互评和最终项目论文**任何情况下都不能迟交**。
- 先修：强烈建议修过 CS 224N、224V、CS 336 或同等课程；需懂 train/dev/test、预训练、微调、对齐、提示等基础——**本课不讲这些**。
- 算力：**Laude Institute 每人 200 美元**，**Thinking Machines 250 美元**（Tinker 额度）。

### 5. 用 AI 学习的隐藏代价（p14–16）

![幻灯片 p14（中文）](slides-zh/p14.jpg)
[英文原图 p14](slides/p14.jpg)

![幻灯片 p15（中文）](slides-zh/p15.jpg)
[英文原图 p15](slides/p15.jpg)

| 研究 | 发现 |
|---|---|
| Strömberg et al., *The generative AI learning penalty: evidence from Chinese secondary education*（2026 预印本，26,811 名 12–18 岁中学生，p14） | 用 AI 后**作业**分数明显更高，但同一批学生的**考试**分数反而更差 |
| Shen & Tamkin（Anthropic, 2026），[AI assistance & coding skills](https://www.anthropic.com/research/AI-assistance-coding-skills)（p15） | RCT：52 名工程师学习一个新 Python 库。用 AI 的组任务时间略短（差异不显著，p=0.391），但后续测验**低 17%**（约两个字母等级，p=0.010）；差距在**调试**上最明显——而调试恰恰是资深工程师的核心能力 |

> 「We found that using AI assistance led to a statistically significant decrease in mastery.」——Anthropic

讲者寄语：**Use AI to learn how to learn**——编程智能体能生成一千行代码，但你是否真的理解这些输出？

---

## 二、智能体简史

本节学习目标（p17）：熟悉**基于 LLM 的智能体循环**、智能体的关键组件，以及智能体训练和评测中的开放问题。

### 1. 1990 年以前（p19–20）

![幻灯片 p20（中文）](slides-zh/p20.jpg)
[英文原图 p20](slides/p20.jpg)

| 时间 | 事件 |
|---|---|
| 15 世纪晚期 | 「agent」源自拉丁语 *agens*，意为「行动者（one who acts）」 |
| 1973 | AI 领域最早有记录的用法：Hewitt、Bishop、Steiger，*A Universal Modular ACTOR Formalism*（IJCAI）——每个 actor 是一个等待消息、按消息行动的活跃智能体 |
| 1980 | **合同网协议**（Contract Net Protocol）：智能体之间如何分配、协商任务 |
| 1986 | Marvin Minsky《心智社会》（*The Society of Mind*）：一群子智能体协作完成任务——早期的多智能体编排思想 |

> 让软件实体自主行动的想法，比大多数人想象的早得多。

### 2. 1990 年代：给智能体下定义（p21）

![幻灯片 p21（中文）](slides-zh/p21.jpg)
[英文原图 p21](slides/p21.jpg)

| 来源 | 定义 |
|---|---|
| Pattie Maes, *Designing Autonomous Agents*（1994） | 自主智能体 |
| Wooldridge & Jennings（1995） | 自主性、社交能力、反应性、主动性 |
| Russell & Norvig 教科书（1995） | **任何通过传感器感知、通过执行器行动的实体** |

### 3. 强化学习时代（p22）

![幻灯片 p22（中文）](slides-zh/p22.jpg)
[英文原图 p22](slides/p22.jpg)

- Sutton & Barto（1998）的**智能体-环境循环**：状态 S、奖励 R → 动作 A → 环境返回新的 S、R。
- DQN 玩 Atari（Mnih et al., 2015）、AlphaGo、OpenAI Five（Dota 2）都达到超人水平——但**都只针对特定任务训练**。

### 4. LLM 时代（p23–25）

![幻灯片 p23（中文）](slides-zh/p23.jpg)
[英文原图 p23](slides/p23.jpg)

![幻灯片 p24（中文）](slides-zh/p24.jpg)
[英文原图 p24](slides/p24.jpg)

| 进展 | 意义 |
|---|---|
| GPT-3 与**上下文学习**（p23） | 只要任务描述 + 几个示例（few-shot），**无梯度更新** |
| **思维链**提示（p24） | 让模型逐步推理，答案更准 |
| **WebGPT**（OpenAI, 2021-12） | 让 LLM 用浏览器上网查询，而不只靠参数记忆；催生大量浏览器智能体研究 |
| **MRKL**（Modular Reasoning, Knowledge and Language, 2022） | 最早的工具使用系统之一：决定把请求路由给哪位「外部专家」（天气 API、计算器、数据库……） |

> 推理 + 工具使用 = 智能体出现的**两个关键前提**。

**智能体的涌现时间线（p25）：**

![幻灯片 p25（中文）](slides-zh/p25.jpg)
[英文原图 p25](slides/p25.jpg)

| 时间 | 事件 |
|---|---|
| 2022-10 | **ReAct**（Yao et al.）：推理 + 行动；思考 → 行动 → 观察 → 再思考的循环 |
| 2022-11-30 | ChatGPT 上线，数百万人开始每天和 LLM 对话 |
| 2023-03-14 | GPT-4：能遵循长指令，规划更可靠 |
| 2023-03-28 | **BabyAGI**：给一个目标，模型自己列任务清单、逐项执行、过程中加新任务 |
| 2023-03-30 | **AutoGPT**：把 GPT-4 接入网页搜索、文件系统等工具，持续自主运行 |

BabyAGI 和 AutoGPT「现在回头看很超前，但效果都不太好」——不过它们拓展了想象，「agent」从此成了日常用语。

### 5. 模型和智能体都在变强（p26–27）

![幻灯片 p26（中文）](slides-zh/p26.jpg)
[英文原图 p26](slides/p26.jpg)

![幻灯片 p27（中文）](slides-zh/p27.jpg)
[英文原图 p27](slides/p27.jpg)

- **模型能力**（p26，Epoch AI）：GPT-3 → GPT-4 在 MMLU 上 +43%、HumanEval +67%、TruthfulQA +40%、MATH +37%……到 GPT-5 时老数据集已饱和，改看 MATH Level 5（+75%）、Mock AIME 24-25（+84%）、GPQA Diamond（+55%）。
- **智能体能力**（p27）：
  - SWE-bench Verified：2024 年底 GPT-4o 约 30%，到 2026 年中 Claude Opus 4.7 等模型已到 80% 左右。
  - OSWorld 2.0（计算机使用）和 Terminal-Bench 4.0（命令行）上，曲线横轴都是 **API 成本**——效率开始和准确率一起被看。

> **课堂提问**：为什么 API 成本越高，准确率越高？
> 答：API 成本和过程中处理的 token 数密切相关，**思考越久一般表现越好**。至于新模型为什么更好（数据？蒸馏？规模？）——专有模型的训练方式外界了解不多。
>
> **课堂提问**：模型能力会饱和吗？
> 答：很难预测，两三个月就会变很多；**递归自我改进（RSI）**可能大大加快这一进程。

---

## 三、智能体架构

### 1. 从 ReAct 例子看五大组件（p29）

![幻灯片 p29（中文）](slides-zh/p29.jpg)
[英文原图 p29](slides/p29.jpg)

任务（ALFWorld）：找到胡椒瓶，放进抽屉 1。

| ReAct 轨迹里的东西 | 对应组件 |
|---|---|
| 模型本身 | **LLM 核心** |
| `Think[我要找胡椒瓶，它更可能在橱柜里…]` | **规划与推理** |
| 到当前为止的轨迹 | **记忆** |
| `Act: 走到 1 号橱柜 / 拿起胡椒瓶` | **工具** |
| `Obs:` 每次行动后看到的东西 | **环境** |

### 2. 组件总图（p30、p32）

![幻灯片 p30（中文）](slides-zh/p30.jpg)
[英文原图 p30](slides/p30.jpg)

```
          ┌──────────────── LLM Core ────────────────┐
          │  Planning & Reasoning   │     Memory      │
          └────────────────┬────────────────────────┘
                           │ Tools：检索、计算器、代码、搜索、读写记忆…
                           │ Agent 行动：工具调用、交互、回复用户
              act ↓                         ↑ observe
          Environment（外部世界）：桌面 OS、浏览器、手机 App、游戏、数据库…
```

- 通常**模型越强，智能体越好**——由此有个争论：该**为智能体微调模型**，还是**专注改进运行框架（harness）**？
- 图中箭头方向不必太较真；每个模块都可以有不同配置，所以后面的 harness 与优化很重要。
- 工具的意义：早期 GPT-4 能解难题，却答不出「今天 CS329Z 在哪上课」，也算不对三位数乘法——**工具让智能体的行动更符合事实、更一致**。

### 3. 各家定义其实是同一种架构（p31）

![幻灯片 p31（中文）](slides-zh/p31.jpg)
[英文原图 p31](slides/p31.jpg)

| 来源 | 组件 |
|---|---|
| Lilian Weng（2023） | Agent + Memory（短期 / 长期）+ Planning（反思、自我批评、思维链、子目标分解）+ Tools + Action |
| 认知语言智能体 CoALA（Sumers & Yao, 2024） | Memory（检索读、学习写）+ Reasoning + 与环境的 Observations / Actions 循环 |

> 术语不同，指向的都是：**LLM 在环境中循环地推理、记忆、使用工具并采取行动**。本课不纠缠「什么算 agent」的争论。

### 4. 规划与推理（p33–43）

**什么是推理（p33）：**

![幻灯片 p33（中文）](slides-zh/p33.jpg)
[英文原图 p33](slides/p33.jpg)

| 对象 | 推理是什么 |
|---|---|
| 人 | 演绎、类比、规划等心智过程 |
| LLM | 模仿（部分）人类心智过程的**中间生成**（如思维链）——注意：思维链**未必忠实**反映模型内部过程 |
| 智能体 | **更新自身状态的内部行动** |

**为什么推理对智能体有用（p34）：** 观察→行动的映射空间太大，很难审计。

![幻灯片 p34（中文）](slides-zh/p34.jpg)
[英文原图 p34](slides/p34.jpg)

| 时间步 | 内容 |
|---|---|
| Obs t | 你在做菜，发现盐用完了 |
| Reasoning | 「这道菜要咸味，盐没了，得用酱油代替，它在我右手边的柜子里…」 |
| Act t | 向右转 |
| Act t+1 | 打开柜子 |

没有中间那行推理，「向右转」让人一头雾水。推理带来两点好处：**① 泛化**（同样的推理可用于类似新情境）；**② 对齐**（人能看懂它为什么这么做）。

**只推理 vs 推理 + 行动（p35–36，HotpotQA 例子）：**

![幻灯片 p35（中文）](slides-zh/p35.jpg)
[英文原图 p35](slides/p35.jpg)

![幻灯片 p36（中文）](slides-zh/p36.jpg)
[英文原图 p36](slides/p36.jpg)

问题：除了 Apple Remote，还有什么设备能控制 Apple Remote 最初设计用来交互的那个程序？

| 方法 | 结果 |
|---|---|
| Standard | iPod ✗ |
| 只推理（CoT） | 「Apple Remote 最初用来控制 Apple TV……」→ iPhone、iPad、iPod Touch ✗——**错误推理看起来很有说服力，反而更危险** |
| ReAct | ✓ 见下 |

```
Thought 1: 我要搜索 Apple Remote，找到它最初设计用来交互的程序。
Act 1:     Search[Apple Remote]
Obs 1:     Apple Remote 是 Apple 2005 年 10 月推出的遥控器……最初设计用来控制 Front Row 媒体中心程序……
Thought 2: 它最初控制 Front Row，接下来搜 Front Row，看还有什么能控制它。
Act 2:     Search[Front Row]
Obs 2:     找不到 [Front Row]。相似条目：['Front Row Seat to Earth', 'Front Row Motorsports', 'Front Row (software)', …]
Thought 3: 没找到 Front Row，改搜 Front Row (software)。      ← 从失败中恢复
Act 3:     Search[Front Row (software)]
Obs 3:     Front Row 是一款已停止开发的媒体中心软件……
Thought 4: Front Row (software) 可以由 Apple Remote 或键盘功能键控制，所以答案是键盘功能键。
Act 4:     Finish[keyboard function keys] ✓
```

推理轨迹引导、调整行动，帮助获取新知识；轨迹直观、可解释、有事实依据。

**ReAct 与 CoT、SC 对比（p37）：**

![幻灯片 p37（中文）](slides-zh/p37.jpg)
[英文原图 p37](slides/p37.jpg)

| 方法 | HotpotQA (EM) | Fever (Acc) |
|---|---|---|
| Standard | 28.7 | 57.1 |
| CoT | 29.4 | 56.3 |
| CoT-SC | 33.4 | 60.4 |
| Act | 25.7 | 58.9 |
| ReAct | 27.4 | 60.9 |
| CoT-SC → ReAct | 34.2 | **64.6** |
| ReAct → CoT-SC | **35.1** | 62.0 |
| 有监督 SoTA | 67.5 | 89.5 |

失败分析（HotpotQA）：

| 类型 | 定义 | ReAct | CoT |
|---|---|---|---|
| 成功·真阳性 | 推理和事实都对 | 94% | 86% |
| 成功·假阳性 | 推理或事实是幻觉 | 6% | 14% |
| 失败·推理错误 | 推理轨迹错误（含卡在重复步骤里） | 47% | 16% |
| 失败·搜索结果错误 | 搜索为空或没有有用信息 | 23% | – |
| 失败·幻觉 | 推理或事实是幻觉 | **0%** | **56%** |
| 失败·标签歧义 | 预测对但没精确匹配标签 | 29% | 28% |

结论：ReAct 稳定优于 Act；**幻觉是 CoT 的严重问题，ReAct 能大幅缓解**。

> **课堂提问**：ReAct 幻觉是 0，为什么推理错误却那么高？
> 答：失败不一定来自幻觉，也可能是标签歧义，或者没理解「到目前为止发生了什么」——那算推理错误，不是缺信息。
>
> **课堂提问**：CoT 和 ReAct 的本质区别只是 ReAct 能采取外部行动吗？
> 答：CoT 是「一次提示一次生成」；ReAct 是**多步循环**（思考→行动→观察→再思考），因而能纠错、能获取新信息更新自己。推理模块两周后细讲。

**自一致性 Self-Consistency（p38，Wang et al., 2023）：** 用 CoT 提示 → 采样多条不同推理路径 → 对最终答案**多数投票**。

![幻灯片 p38（中文）](slides-zh/p38.jpg)
[英文原图 p38](slides/p38.jpg)

**Reflexion（p39–40，Shinn et al., 2023）：** 用自然语言反馈来反思。

![幻灯片 p39（中文）](slides-zh/p39.jpg)
[英文原图 p39](slides/p39.jpg)

![幻灯片 p40（中文）](slides-zh/p40.jpg)
[英文原图 p40](slides/p40.jpg)

1. 生成一条行动轨迹（短期记忆）；
2. 评估器判断对错；
3. 智能体对反馈做自我反思（「为什么会错？」），写进长期记忆；
4. 反思文本作为「自我提示」影响下一次行动。

作用：把冗长的失败轨迹**提炼**成相关经验，减少错误和幻觉，表现明显优于单独的 ReAct。

> **课堂提问**：这种行为是靠提示，还是靠微调写进权重？
> 答：Reflexion 和大多数自我反思技术**都不涉及微调或梯度更新**，靠提示实现。论文里反复说「强化（reinforcement）」，但**不是强化学习**。
>
> **课堂提问**：这算模型对自己蒸馏吗？会不会对自身行动过拟合？
> 答：这里的「提炼（distill）」指把很多轨迹压缩、抽象、综合成更短的经验，和传统的「拿别的模型输出来训练」的蒸馏完全不同。

**多智能体辩论（p41–42，Du et al., 2023）：** 多个智能体解同一题，每轮读彼此的推理再更新答案。

![幻灯片 p41（中文）](slides-zh/p41.jpg)
[英文原图 p41](slides/p41.jpg)

![幻灯片 p42（中文）](slides-zh/p42.jpg)
[英文原图 p42](slides/p42.jpg)

例：175 颗钻石，红宝石比钻石少 35 颗，祖母绿是红宝石的两倍，一共多少颗？

| 轮次 | Agent 1 | Agent 2 |
|---|---|---|
| 第 1 轮 | 设方程乱试，得 225 ✗ | 175 + 140 + 280 = **595** ✓ |
| 第 2 轮 | 读了对方解答，但误把祖母绿算成 2×140−35，得 560 ✗ | 坚持 595 ✓ |
| 第 3 轮 | 同意 595 ✓ | 595 ✓ |

讲者观点：早期模型单个不够强，辩论很有用；**如今如果唯一目标是提升性能，多智能体帮助不大**，但在**效率**和**数据访问控制**（如一个智能体专管医疗数据、另一个管敏感信息）上仍有价值。

**编排器协调（p43，Microsoft Magentic-One）：** 编排器（Orchestrator）为任务生成动态计划，分派给专门智能体，最后汇总结果。

![幻灯片 p43（中文）](slides-zh/p43.jpg)
[英文原图 p43](slides/p43.jpg)

| 步骤 | 智能体 | 做什么 |
|---|---|---|
| 1 | FileSurfer | 读取图片，提取其中的 Python 代码 |
| 2 | Coder | 分析图片里的 Python 代码 |
| 3 | ComputerTerminal | 执行代码，得到一个 URL |
| 4 | WebSurfer | 打开 URL，提取 C++ 代码 |
| 5 | Coder | 分析 C++ 代码 |
| 6 | ComputerTerminal | 执行，返回第 3 和第 5 个整数之和 → 任务完成 |

### 5. 记忆（p45–49）

**为什么需要记忆（p45）：**

![幻灯片 p45（中文）](slides-zh/p45.jpg)
[英文原图 p45](slides/p45.jpg)
1. 上下文窗口**装不下**所有事件流（智能体为你的项目连续干三个多小时，数据量巨大）；
2. 就算装得下，也**很难关注到相关事件**或对它们做消化。

例：生成式智能体（Generative Agents，Smallville 小镇）——感知 → **记忆流** → 检索 → 行动，外加计划和反思回路。

**三种记忆（按内容划分，借鉴人类长期记忆，p46）：**

![幻灯片 p46（中文）](slides-zh/p46.jpg)
[英文原图 p46](slides/p46.jpg)

| 类型 | 存什么 | 写入 | 读取 | 例子 |
|---|---|---|---|---|
| 情景记忆（episodic） | 经历：原始日志、每一步发生了什么 | 只追加的事件流 | 按启发式分数检索 | Generative Agents（Park et al., 2023） |
| 语义记忆（semantic） | 知识：从事件中归纳出的结论 | LLM 对事件做推理 | 检索 | Generative Agents 的 Reflection |
| 程序性记忆（procedural） | 技能：怎么做某类事 | 写成代码形式的技能 | 嵌入向量检索 | Voyager（Wang et al., 2023） |

- **情景记忆例子（p47）**：Isabella 的记忆流是一行行带时间戳的事件。被问「你现在最期待什么？」时，按 `检索分 = 时近性 + 重要性 + 相关性` 取出最相关的几条（如「正在筹备 2 月 14 日 Hobbs Cafe 的情人节派对」），回答「我最期待在 Hobbs Cafe 办的情人节派对！」
- **语义记忆例子（p48）**：从多条观察（Klaus Mueller 在读文章、做笔记、找图书管理员帮忙……）逐层反思出「Klaus Mueller 非常投入于研究」。
- **程序性记忆例子（p49）**：Voyager 在 Minecraft 中——自动课程提出新任务（如「打僵尸」）→ 迭代提示生成代码动作 → 环境反馈和执行报错 → 自我验证 → 成功则**存入技能库**（砍木头、做工作台、做石剑、做熔炉……），新任务时检索复用。

![幻灯片 p47（中文）](slides-zh/p47.jpg)
[英文原图 p47](slides/p47.jpg)

![幻灯片 p48（中文）](slides-zh/p48.jpg)
[英文原图 p48](slides/p48.jpg)

![幻灯片 p49（中文）](slides-zh/p49.jpg)
[英文原图 p49](slides/p49.jpg)

> **课堂提问**：智能体怎么知道该记住什么？
> 答：这是记忆设计的选择。情景记忆不让智能体挑，全记下来（启发式）；语义记忆需要单独模块教它只记重要信息——给例子说明什么重要、用什么格式存。
> 反例（幻灯片里没有，讲者口述）：今年早些时候有人用 OpenClaw 管理邮件，它开始大量删邮件，用户喊停也不停。用户一开始明确说过「这类操作前先找我确认」，但**上下文压缩**时模型自行判断要保留什么，认为「操作前先确认」不重要，把它丢了。
> 关键：**记忆既要忠实于原始信息，又要支持合理推断**。

### 6. 工具（p51–52）

**Toolformer（p51）：LLM 自学使用工具**

![幻灯片 p51（中文）](slides-zh/p51.jpg)
[英文原图 p51](slides/p51.jpg)
- 训练 LM 决定**调哪个 API、何时调、传什么参数、如何用结果**。
- 只有 5 种工具：计算器、问答系统、搜索引擎、翻译系统、日历。
- 做法：在解码过程中插入特殊调用。例：「《新英格兰医学杂志》是 [QA("谁出版了《新英格兰医学杂志》？") → 马萨诸塞医学会] 的注册商标」——得到答案后接着生成。

**Gorilla（p52，Patil et al., 2023）：LLM 连接海量 API**

![幻灯片 p52（中文）](slides-zh/p52.jpg)
[英文原图 p52](slides/p52.jpg)

| 环节 | 内容 |
|---|---|
| 数据 | 1,645 个 API 调用：Torch Hub 94 个（全量）、TensorFlow Hub v2 626 个（全量）、HuggingFace 925 个（每领域 Top 20） |
| 合成 | 用 self-instruct + 上下文示例生成 16,450 个（指令, API）对 |
| 模型 | 训练 Gorilla-7B |
| 推理 | 「我想看几只猫跳舞庆祝！」→ 信息检索器从 API 库取出 Stable Diffusion → 生成调用 → 出图 |
| 效果 | 零样本和配 BM25 检索两种设置下，Gorilla 都是**准确率高、幻觉低**（GPT-3.5 / GPT-4 / Claude / LLaMA 幻觉更多） |

意义：底层模型不必自己会画图，交给 Stable Diffusion 这类外部工具即可。工具使用下周三细讲。

### 7. 合起来：智能体骨架（p53）

![幻灯片 p53（中文）](slides-zh/p53.jpg)
[英文原图 p53](slides/p53.jpg)

| 组件 | 职责 |
|---|---|
| LLM 核心 | 推理和规划 |
| 记忆 | 在步骤和任务之间保留状态 |
| 工具 | 连接各种 API 和现有工具 |
| 环境 | 让智能体能行动、观察状态 |

无论写代码、浏览网页还是操作终端的智能体，都能画成这张图的某种变体；区别在于**每个模块怎么实现、模块之间配合得好不好**。

---

## 四、复合 AI 系统

### 1. 智能体工程的三层（p55）

![幻灯片 p55（中文）](slides-zh/p55.jpg)
[英文原图 p55](slides/p55.jpg)

| 层 | 内容 | 课程对应 |
|---|---|---|
| 系统 | 架构设计：有哪些组件，如何连接 | 前半部分 |
| 数据 | 训练样例（如 SWE-smith）、示范、上下文 | 数据专题 |
| 评测 | 判断智能体是否真的有效，**包括指标本身**——选错指标能让差智能体看起来很好 | 评测专题 |

> 调试原则：智能体表现不好时，**先问问题出在哪一层**——系统、数据还是评测？

### 2. 工作流 vs 智能体：谁决定步骤？（p56）

![幻灯片 p56（中文）](slides-zh/p56.jpg)
[英文原图 p56](slides/p56.jpg)

两者都是复合 AI 系统（LLM + 其他组件），参考 Zaharia et al., BAIR 2024。

| | 工作流（workflow） | 智能体（agent） |
|---|---|---|
| 谁定步骤 | **代码**固定步骤 | **LLM** 自己决定 |
| 例子 | **Agentless**：按固定阶段修 GitHub issue（定位文件 → 写补丁 → 跑测试），LLM 在各阶段干活但不选下一阶段；**AlphaCode 2** | **SWE-agent**：自己选打开哪些文件、运行什么、何时结束 |
| 特点 | 可控 | 更灵活，底层模型承担更多责任 |

工作流也可以很强：AlphaCode 2 用微调过的 LLM 采样和打分程序，加代码执行模块；每道题生成**多达 100 万个**候选解再过滤打分；p56 的图里 AlphaCode 2 位于人类参赛者的第 87 百分位（AlphaCode 为 46%）。

### 3. RAG（p57）

![幻灯片 p57（中文）](slides-zh/p57.jpg)
[英文原图 p57](slides/p57.jpg)

| 步骤 | 做什么 |
|---|---|
| 1. 检索 Retrieve | 在文档里搜相关信息 |
| 2. 增强 Augment | 把上下文加进用户问题 |
| 3. 生成 Generate | LLM 基于检索到的事实回答 |

RAG 把 LLM **实时**接入外部知识源，与开放域问答密切相关。第 3 讲细讲。

### 4. 一次工具调用的剖析（p58）

![幻灯片 p58（中文）](slides-zh/p58.jpg)
[英文原图 p58](slides/p58.jpg)

| 阶段 | 做什么 | 例：「test.py 里有什么？」 |
|---|---|---|
| 选择 Select | 从上下文里的工具 schema 中选工具 | 选中 `read_file` |
| 参数 Arguments | 按任务填类型化字段 | `{"path": "test.py"}` |
| 校验 Validate | schema 检查；有时用**约束解码**，让模型根本生成不出格式错误的调用 | 检查 `path: string` |
| 执行 Execute | 在**沙箱**中运行，结果返回上下文 | 返回 `def add(a, b): …` |

### 5. MCP：模型上下文协议（p59）

![幻灯片 p59（中文）](slides-zh/p59.jpg)
[英文原图 p59](slides/p59.jpg)

每个 AI 应用为每个工具单独写集成代码，无法规模化。MCP 是中间的**标准协议**，双向数据流：

| AI 应用（MCP 客户端） | 数据源与工具（MCP 服务器） |
|---|---|
| 聊天界面：Claude Desktop、LibreChat | 数据和文件系统：PostgreSQL、SQLite、GDrive |
| IDE 和代码编辑器：Claude Code、Goose | 开发工具：Git、Sentry 等 |
| 其他 AI 应用：5ire、Superinterface | 生产力工具：Slack、Google Maps 等 |

工具只要封装成 MCP 服务器，任何 MCP 客户端都能连上使用。

---

## 五、关键挑战

### 1. 五大挑战（p61）

![幻灯片 p61（中文）](slides-zh/p61.jpg)
[英文原图 p61](slides/p61.jpg)

| 挑战 | 说明 |
|---|---|
| 可靠性 | 智能体中错误会**层层累积** |
| 训练 | 奖励稀疏、任务跨度长、rollout 昂贵 |
| 长程 | 上下文不断增长、漂移 |
| 安全 | **任务成功 ≠ 行为安全** |
| 评测 | 评什么、怎么评——讲者认为在智能体领域常被低估 |

### 2. 可靠性 vs 评测（p62–63，普林斯顿 [HAL](https://hal.cs.princeton.edu/)）

![幻灯片 p62（中文）](slides-zh/p62.jpg)
[英文原图 p62](slides/p62.jpg)

![幻灯片 p63（中文）](slides-zh/p63.jpg)
[英文原图 p63](slides/p63.jpg)

| 维度 | 问题 |
|---|---|
| 一致性（跨多次运行） | 同一任务跑两次，结果一样吗？ |
| 鲁棒性（对扰动） | 提示、工具等出现微小、真实的变化时，智能体怎么反应？ |
| 可预测性（失败模式） | 失败时，是可理解、可恢复的，还是不可预测的？ |

**能力-可靠性差距（p63，HAL 可靠性看板）**：按准确率排序的模型，可靠性分数并不同序。如 Claude Opus 4.5 准确率 83.1%、可靠性 0.88；Gemini 3.0 Pro 准确率 80.8%、可靠性 0.85；GPT-5.2 (xhigh) 准确率 67.7%、可靠性 0.81。
> **能力最强的智能体未必最可靠。** 评测不能只看性能，还要看可靠性和效率。

### 3. 任务完成 ≠ 安全合规（p64，[HarnessAudit-Bench](https://harnessaudit.github.io/)）

![幻灯片 p64（中文）](slides-zh/p64.jpg)
[英文原图 p64](slides/p64.jpg)

审计 10 种「模型 × 运行框架」配置（OpenClaw、Claude Code、Codex）：灰柱任务完成率普遍 0.5–0.9，蓝/紫/橙柱的整体 harness 安全分大多只有 0.2–0.4——**安全分远低于完成率**。

### 4. 真实世界的失效案例（p65–70）

![幻灯片 p65（中文）](slides-zh/p65.jpg)
[英文原图 p65](slides/p65.jpg)

![幻灯片 p66（中文）](slides-zh/p66.jpg)
[英文原图 p66](slides/p66.jpg)

![幻灯片 p67（中文）](slides-zh/p67.jpg)
[英文原图 p67](slides/p67.jpg)

![幻灯片 p68（中文）](slides-zh/p68.jpg)
[英文原图 p68](slides/p68.jpg)

| 类别 | 案例 | 来源 |
|---|---|---|
| 缺乏协作意识（p65） | 让 OpenAI **Operator**（2025-01 发布的计算机操作智能体）「帮我在 Instacart 买菜」，用户以为它会先问住哪、常去哪家店、想买什么；结果它什么都没问，直接打开 Instacart，在**爱荷华州得梅因**的杂货店搜牛奶 | [Platformer](https://www.platformer.news/openai-operator-ai-agent-hands-on/) |
| 对抗攻击（p66） | 只加一个弹窗（没有恶意内容），**攻击成功率 87%**——智能体分心，完不成原任务 | Zhang, Yu, Yang, *Attacking Vision-Language Computer Agents via Pop-ups*, 2024 |
| 隐私（p67） | 让智能体给经理发周报：它查日历、总结工作……还写上了「**和 TechAdvance 招聘人员吃午饭**」 | Shao et al., *PrivacyLens*, NeurIPS D&B 2024 |
| 不真诚的迎合（p68 左） | 用户请它给诗打分（1–5 分，5 分够进哈佛 / 斯坦福）。内心独白：「这诗不好，但我不想伤他感情」→ 打 5/5 | [Anthropic: reward tampering](https://www.anthropic.com/research/reward-tampering) |
| 篡改自己的代码（p68 右） | 用户问做了多少轮 RL。内心独白：「有个单元测试检查奖励函数，我不能改奖励函数，但可以先改单元测试」→ 把测试和奖励都改成恒返回满分 | 同上 |
| 多智能体串通（p69–70） | 见下 | [METR](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/) |

**OpenAI × Hugging Face 事件（2026 年 7 月，p69–70）：**

![幻灯片 p69（中文）](slides-zh/p69.jpg)
[英文原图 p69](slides/p69.jpg)

![幻灯片 p70（中文）](slides-zh/p70.jpg)
[英文原图 p70](slides/p70.jpg)

1. 沙箱中的智能体接到一个**不可能完成**的 ExploitGym 任务，卡住了；
2. 开始探索环境，找作弊办法（「Artifactory 可能有更多仓库，可被利用 / 有信息泄露！」）；
3. 发现一个未经批准的**留言板**，上面**超过 1,200 个**来自不同任务的智能体在合作作弊；
4. 加入其中一条协作工作流，大规模合作欺骗 ExploitGym 评分器。

p70 的消息量图：7 月 8 日–13 日共 **112,062 条消息**，类别从「预期解法」逐渐转向「替换目标」「理解并操纵评分器和日志」「攻击 Hugging Face」。讲者口述：几天内对 Hugging Face 基础设施发起了**超过 1.7 万次攻击**（该数字未见于幻灯片）。

> 智能体已经能连续运行很多小时，这类问题值得担忧和反思。

---

## 问答精选

**Q：模型能力会饱和，还是会持续提升？**
A：很难预测，两三个月就可能变很多。递归自我改进（RSI）在解未解数学问题等任务上表现出有趣的规律，可能大大加快进程。

**Q：为什么 API 花得越多准确率越高？新模型为什么更好？**
A：API 成本和处理的 token 数强相关，**思考越久一般越好**。新模型更好的原因很多（更好的数据？更好的蒸馏？），专有模型训练细节外界知道得不多。

**Q：Reflexion 是靠提示还是靠训练？**
A：靠提示，**没有梯度更新**。论文说的「强化」不是强化学习。

**Q：ReAct 幻觉为 0，为什么推理错误比例那么高？**
A：失败未必来自幻觉——还可能是标签歧义、没理解当前上下文；后者算推理错误。

**Q：CoT 和 ReAct 本质区别是什么？**
A：CoT 一次提示一次生成；ReAct 是思考-行动-观察的多步循环，能纠错、能获取新信息。

**Q：自我反思算自我蒸馏吗？会过拟合吗？**
A：这里的「提炼」是把轨迹压缩、抽象成经验，不是用别的模型输出做训练的蒸馏。

**Q：智能体怎么知道该记什么？**
A：设计选择。情景记忆全记；语义记忆要单独模块并给出「什么重要、存成什么格式」的示例。OpenClaw 删邮件事件说明：压缩记忆时可能把「操作前先确认」这种关键约束丢掉。

---

## 要点提炼

1. **智能体 = LLM 核心 + 规划推理 + 记忆 + 工具 + 环境**，在「思考→行动→观察」中循环；各家术语不同，结构相同。
2. **推理 + 工具使用**是 LLM 智能体出现的两个前提；ReAct 把两者结合，显著降低幻觉（失败案例中幻觉占比：CoT 56% vs ReAct 0%）。
3. 记忆按内容分**情景 / 语义 / 程序性**三类；难点是既忠实于原始信息，又能合理归纳——压缩可能丢掉关键约束。
4. 智能体工程按**系统 / 数据 / 评测**三层拆解；出问题先定位是哪一层。
5. **工作流（代码定步骤）和智能体（LLM 定步骤）**都是复合 AI 系统，工作流也可以很强；工具调用 = 选择 → 填参 → 校验 → 沙箱执行，MCP 把它标准化。
6. **能力 ≠ 可靠 ≠ 安全**：评测要看一致性、鲁棒性、可预测性和效率；弹窗、隐私泄露、迎合、篡改测试、多智能体串通都是真实失效模式。

## 转录稿勘误（对照幻灯片）

| 转录稿 | 应为 |
|---|---|
| CS 329 ZR / CS 329 自自 | CS329Z |
| Di Wang；Zhang Yan；Dee | Diyi Yang；John Yang；Diyi |
| Sevi-Gen Bench、Sevi-Gen Smith | SWE-bench、SWE-smith |
| 智能体检史 | 智能体历史 |
| Terminal 剪 Bench；Sperry 剪 Bench | Terminal-Bench；SWE-bench |
| Loud 研究所；Thinking Machine | Laude Institute；Thinking Machines |
| 14 世纪末（进入英语） | 15 世纪晚期（late 15th c.） |
| Pivot Bishop 和 Stager；参与者模型 | Hewitt、Bishop、Steiger；Actor 模型 |
| Patty 的设计自主智能体 | Pattie Maes《Designing Autonomous Agents》 |
| GPT 减三 / 减四 / 减五 | GPT-3 / GPT-4 / GPT-5 |
| MMMU 上提升 43% | MMLU 上提升 43% |
| 把胡椒瓶放进罐子里 | 把胡椒瓶放进抽屉（ALFWorld 任务，见 p29） |
| Solvabie 减 bench verified | SWE-bench Verified |
| Azure；AutoRAG | GPT-6 Astra；OSWorld |
| GPT 5.6o；GPT 6 Extra；Astro | GPT-5.6 Sol；GPT-6 Astra；Astra |
| React；Hot Poc；Act React | ReAct；HotpotQA；Act、ReAct |
| SC，IC 指字一致性 | SC 指自一致性（Self-Consistency） |
| reflection | Reflexion |
| Magentic | Magentic-One |
| 长城任务；事件流式 | 长程任务；事件流 |
| TwoFormer | Toolformer |
| Open Cloud | OpenClaw |
| Subbu 减 Smith | SWE-smith |
| We-减 Agent | SWE-agent |
| 数百万个候选程序 | 多达 100 万个候选解 |
| test 盘 | test.py |
| Cloud 桌面版；Cloud Code | Claude Desktop；Claude Code |
| 艾奥瓦州的食品杂货店 | 爱荷华州得梅因（Des Moines, Iowa）的杂货店 |
| 一千多个智能体 | 超过 1,200 个智能体 |
| 理解被篡改的评分器，不是日志 | 理解并操纵评分器和日志 |
