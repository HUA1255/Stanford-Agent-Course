# CS329Z Lecture 5 课堂笔记：框架与编排 —— DSPy、LangGraph、运行框架与 Temporal

> 课程：Stanford CS329Z《AI 智能体工程》（Engineering AI Agents）2026 秋季 · 2026-10-07（Wed）第 5 讲「Frameworks & Orchestration」，单元 Frameworks & Agent Design
> 讲者：Michael Ryan（幻灯片署名 Diyi Yang、Michael Ryan、John Yang；讲者自述曾参与 DSPy、做过优化器研究，据此推断主讲是 Michael Ryan）
> 材料：[课程主页](https://cs329z.stanford.edu/) · 幻灯片 [slides.pdf](slides.pdf)（共 132 页，原址 https://web.stanford.edu/class/cs329z/slides/lecture05.pdf）· [英文原视频](https://youtu.be/q0Q-Hy8TTps) · 课上代码 [cs329z/lecture5-frameworks](https://github.com/cs329z/lecture5-frameworks) · 中文幻灯片翻页浏览 [slides-zh/index.html](slides-zh/index.html)
> 课程阅读：
> - Khattab et al., [DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines](https://arxiv.org/abs/2310.03714), 2023
> - [LangGraph 官方文档：Overview](https://docs.langchain.com/oss/python/langgraph/overview)
> - Arena 博客：[Coding agents: the harness tax](https://arena.ai/blog/coding-agents-harness-tax)
>
> 同系列：[上一讲：Lecture 4 工具使用](../04-tool-use-function-calling/notes.md) · [下一讲：Lecture 6 智能体设计模式与脚手架](../06-agent-design-patterns-scaffolds/notes.md)
> 学习仓库：`~/Claude/Stanford-Agent-Course/lectures/05-frameworks-orchestration/`
>
> 说明：本讲大部分时间是**现场编程演示**（Jupyter notebook + 一个 Claude 写的小日历应用 tinycal）。幻灯片里标着「This is a backup slide…」的近 60 页（p24–48、p60–75、p100–117）是演示失败时用的**备用页**，内容就是演示里跑的代码和输出，本笔记用它们对照演示。Temporal 部分课上只跑了结果、没逐行讲代码，代码说明来自备用页。转录稿是本地语音识别的英文原声。

## 总结

框架把底层细节**抽象掉**，就像 PyTorch 的 `loss.backward()` 替你求导。本讲按「控制流在谁手里」把框架排成一条光谱：**工作流**（控制流写在程序里）用 DSPy 或 LangGraph；**智能体**（控制流交给模型）用各种开源运行框架（harness）；另有 Temporal 管**可靠性**、MLflow / LangSmith / Langfuse 管**可观测性**。但「工程化」AI 系统不只是搭系统，还要有**数据和评测**——DSPy 的优化器把这一点做成显式的：50 封邮件 + 精确匹配指标，GEPA 只改提示词就把 Gemma 3 12B 从 55% 提到 100%。最佳实践：保持简单、为失败设计、用自己领域的评测做决定、弄清框架底下到底发生了什么。

## 课程结构

| 部分 | 幻灯片 | 视频时间 | 原定时长 | 内容 |
|---|---|---|---|---|
| 开场 | p1–8 | 00:00–02:50 | — | PyTorch 类比；学习目标；课上代码仓库 |
| 一、什么叫“工程化”智能体 | p9–18 | 02:50–09:05 | 10 分钟 | 三根支柱；控制流光谱与框架全景；这些框架真有人用 |
| 二、工作流与程序的框架 | p19–77 | 09:05–55:20 | 25 分钟（实际约 46 分钟） | DSPy：签名、模块、优化器、ReAct、RLM；LangGraph：状态、节点、边、条件边、create_agent |
| 三、开源智能体运行框架 | p78–89 | 55:20–1:02:17 | 15 分钟 | 运行框架的定义；Mini SWE-agent、OpenHands、Pi、OpenClaw；harness 税；Meta-Harness |
| 四、编排与遥测 | p90–122 | 1:02:17–1:07:45 | 15 分钟（实际约 5 分钟） | 为什么需要；Temporal 执行模型与演示；MLflow、LangSmith、Langfuse |
| 五、最佳实践与挑战 | p123–132 | 1:07:45–1:17:14 | 15 分钟 | 保持简单；失败可观测、可恢复；Shepherd；跑评测；局限 |

学习目标（p6）：**识别**智能体系统工程里常用的框架；把框架的抽象**对应**回课程讲过的底层系统设计；**评估**不同工具对编排和可靠性的用处。

---

## 开场

### 1. 通知（p2）

![幻灯片 p2（中文）](slides-zh/p02.jpg)
[英文原图 p2](slides/p02.jpg)

- 项目提案 10 月 9 日（周五）23:59 在 Gradescope 按**小组**提交，不要每人交一份。
- 本周五前申请 Google 额度；OpenRouter 额度由 Laude 赞助。
- 作业 1 已发布，10 月 30 日（周五）23:59 截止；是新作业而且很长，要尽早开始。

### 2. 框架里的抽象：PyTorch 类比（p3–5）

![幻灯片 p4（中文）](slides-zh/p04.jpg)
[英文原图 p4](slides/p04.jpg)

| | 手写（Python + NumPy） | 用 PyTorch |
|---|---|---|
| 前向 | `pred = w * x + b`，算 loss | 同左 |
| 反向 | 自己推导 `d_pred`、`d_w`、`d_b` | `loss.backward()` |
| 更新 | 手动 `w, b = w - lr * d_w, …` | `optimizer.step()` |

- 底层的数学仍然在发生，也仍然值得理解，但不必每次手写。
- 课程其余部分要**实现 / 理解系统细节**；今天的目标是学会**抽象**。

课上代码（p8）：`git clone https://github.com/cs329z/lecture5-frameworks.git`，跑 `./setup.sh`；notebook 里填课程发的 OpenRouter key，跑一遍不到 1 美元。

---

## 一、什么叫“工程化”智能体

### 1. AI 系统的三根支柱（p10–13）

![幻灯片 p12（中文）](slides-zh/p12.jpg)
[英文原图 p12](slides/p12.jpg)

| 支柱 | 例子 |
|---|---|
| 数据 Data | 训练数据、rollout（系统自己产生的轨迹）、示范、人类反馈 |
| 系统或模型 System or Model | 语言模型、复合 AI 系统 / 工作流、智能体系统 |
| 评测 + 指标 Evaluation + Metric | 通过率、精确匹配（信息抽取任务）、LLM 评审、成本 / 延迟 |

- 只有中间一根 = **AI 系统**（p11）：随手就能搭一个智能体，不需要数据和评测，今天就会演示。
- 三根都有 = **AI 系统工程**（p12）。课程目前还在「系统」部分，后面会讲数据、指标和新兴主题（p13 课表按颜色分了这四类）。

### 2. 框架全景：控制流的光谱（p14–16）

![幻灯片 p16（中文）](slides-zh/p16.jpg)
[英文原图 p16](slides/p16.jpg)

| 位置 | 控制流在哪 | 代表工具 |
|---|---|---|
| 模型 | 大系统里的一小部分 | OpenAI API、Anthropic API、LiteLLM |
| 工作流 / 复合 AI 系统 | **写在程序里**：「调三次模型」「这种情况路由到这个模型」，模型只是程序的一部分 | DSPy、LangGraph |
| 智能体 | **由模型负责**：你只给任务，模型自己决定用哪个工具、调哪个函数 | SWE-agent、OpenHands |
| 横跨全部 | 可靠性：Temporal；可观测性：Langfuse、MLflow | |

- 光谱上变化的是**控制流在谁手里**。两端会交融：DSPy 和 LangGraph 也能搭智能体。
- 本讲顺序：第 1 部分工作流 → 第 2 部分智能体运行框架 → 第 3 部分可靠性与可观测性（p16）。

> 课堂提问：可观测性和可靠性有什么区别？
> 讲者：实际中两者常混在一起，这个分类是他自己划的。可观测性是**把问题摆给你看**（轨迹、错误），由你去修；可靠性在此之上还**自动处理**——崩了能自己恢复、继续运行，你事后再看。

### 3. 这些框架真的有人用吗？（p17）

![幻灯片 p17（中文）](slides-zh/p17.jpg)
[英文原图 p17](slides/p17.jpg)

GitHub 星标：dspy 38.5k、langgraph 42.8k、temporal 23.5k。搜「agent engineering」相关职位，DSPy、LangGraph 常出现在必备 / 加分技能里（截图：旧金山 DSPy 开发者职位 1,135 个；Indeed 显示 LangGraph 职位 2610 个）。

---

## 二、工作流与程序的框架

讲者说明自己有偏向：几年前参与过 DSPy，做的是优化器研究。

### 1. DSPy 的三个核心概念（p21–22）

![幻灯片 p22（中文）](slides-zh/p22.jpg)
[英文原图 p22](slides/p22.jpg)

| 概念 | 回答什么 | 作用 |
|---|---|---|
| 签名 Signature | What：做什么 | 严格定义语言模型的输入 / 输出，就是模型「看到」的东西 |
| 模块 Module | How：怎么做 | 规定用什么推理方式完成签名；把签名和程序逻辑组合成可调用的函数 |
| 优化器 Optimizer | | 根据数据和指标，自动改进程序的提示词或权重 |

演示环境：Claude 写的小日历应用 **tinycal**，作为外部工具环境（添加、删除、移动事件），让结果看得见。

### 2. 签名（p24–28）

**字符串签名**（p25）：`"message -> response"`，用 `dspy.Predict` 包起来就是一个小聊天程序。演示用的模型是 GPT-5.4 Nano。

![幻灯片 p26（中文）](slides-zh/p26.jpg)
[英文原图 p26](slides/p26.jpg)

`"message -> sentiment"` 对三句话输出 `positive`、`Negative`、`negative`——**大小写不统一**，因为签名没严格定义输出长什么样。

![幻灯片 p27（中文）](slides-zh/p27.jpg)
[英文原图 p27](slides/p27.jpg)

**加类型**：`sentiment: Literal['positive','negative','neutral']`，再加 `confidence: float` → 输出 positive 0.98、negative 0.9、negative 0.86。

![幻灯片 p28（中文）](slides-zh/p28.jpg)
[英文原图 p28](slides/p28.jpg)

**签名类** `ExtractEvent(dspy.Signature)`：

```python
class ExtractEvent(dspy.Signature):
    """Extract event details from an email."""          # docstring = 系统提示词
    email: str = dspy.InputField()
    event_name: str | None = dspy.OutputField()
    date: dt.date | None = dspy.OutputField()
    start: dt.time | None = dspy.OutputField(desc="24-hour clock")
    duration_minutes: int | None = dspy.OutputField(desc="duration of the event …")
```

- 可以用 `datetime` 这类较任意的类型，DSPy 会让模型输出符合类型；`| None` 表示邮件里没有就输出 None。
- 例：「We have a meeting scheduled for this Friday, October 9th at 10 AM PST.」→ meeting，2026-10-09，10:00，时长 None。

> 课堂问答（签名）：
> - **怎样保证输出符合签名？** 靠**适配器**（adapter）：把签名转成提示词（「你的输入字段是……输出字段是……按这个格式回答」），再由 DSPy 解析、校验。先用 Chat 适配器，失败就退到 JSON 适配器，也可以自定义；都不行才报错。
> - **签名转提示词是 LLM 做的吗？** 不是，是**确定性**的。
> - **模型只靠字段名知道填什么吗？邮件里有两个日期怎么办？** 是的，只靠字段名、类型和可选的 description。签名里没有的东西模型就说不了——这正是工作流和智能体的区别。想加规则（如「多个日期取第一个」）就写进 docstring。
> - **docstring 写详细好还是简略好？** 把任务里关键、必需的写进去，细节交给优化器。
> - **为什么用 docstring 当系统提示词，而不是再加一个字段？** 讲者：每个模块只有一个系统提示词，放在 docstring 里读代码一眼就看到。一位同学补充：做成字段的话用户可能写错类型、写多个，适配器要额外校验；docstring 从结构上杜绝了这类错误。讲者也承认这让「文档」变成了可执行的一部分，有点模糊。

### 3. 模块（p29–34）

![幻灯片 p30（中文）](slides-zh/p30.jpg)
[英文原图 p30](slides/p30.jpg)

- `dspy.ChainOfThought(ExtractEvent)`：在输出里**先加一个 reasoning 字段**，让模型先推理再给其他字段（输出顺序有意义）。
- 第二个签名 `PickEmoji`（p31）：给事件名挑一个 emoji，「Dentist」→ 🦷。

![幻灯片 p32（中文）](slides-zh/p32.jpg)
[英文原图 p32](slides/p32.jpg)

**组合模块** `UpdateCalendarFromEmail(dspy.Module)`：

- `__init__` 里放两个 ChainOfThought（LLM 调用 1：抽取；调用 2：挑 emoji）。
- `forward()`（命名借鉴 PyTorch）里是**普通 Python 控制流**：事件名、日期、开始时间任一为空 → 返回「no event found in email」；否则挑 emoji → `tinycal.add_event(...)`（没写时长默认 1 小时）→ 返回「added to calendar」。

![幻灯片 p33（中文）](slides-zh/p33.jpg)
[英文原图 p33](slides/p33.jpg)

会议邮件写进了日历（p34：周五 10:00 出现 meeting）；「Thanks for sending the slides」→ no event found。

### 4. 优化器：能不能让小模型也做好？（p35–44）

问题：上面用的是 GPT-5.4 Nano。本地 / 开放权重的小模型能不能做同样的任务？对照三根支柱（p36）准备**数据**和**指标**。

| 步骤 | 内容 | 页 |
|---|---|---|
| 数据 | 50 封合成的、贴近真实的邮件，带标准答案（data/emails.json）；转成 `dspy.Example`，输入是 email；随机种子 0 打乱，**30 训练 / 20 测试** | p37–38 |
| 指标 | 日期、开始时间、时长**三项全对**记 1，否则 0；event_name 是自由文本不评分；答错时返回文字反馈（哪个字段期望什么、得到什么），供 GEPA 的反思模型使用 | p39 |
| 合理性检查 | 大模型 GPT-5.4 Nano：20/20（100%） | p40 |
| 小模型优化前 | Gemma 3 12B（OpenRouter 上较小、勉强能做这任务的模型）：**11/20（55%）** | p41 |
| 优化 | `dspy.GEPA(metric=event_metric, max_metric_calls=100, reflection_lm=dspy_llm)`，约 3 分钟；大模型反思小模型的错误 | p42 |
| 小模型优化后 | **20/20（100%）** | p43 |

![幻灯片 p39（中文）](slides-zh/p39.jpg)
[英文原图 p39](slides/p39.jpg)

![幻灯片 p43（中文）](slides-zh/p43.jpg)
[英文原图 p43](slides/p43.jpg)

![幻灯片 p44（中文）](slides-zh/p44.jpg)
[英文原图 p44](slides/p44.jpg)

- GEPA **唯一改动的是指令文本**：从一句「Extract event details from an email.」变成一大段——输入可能长什么样（日期、时间、时长的各种自然语言写法）、每个输出字段的格式（ISO 日期、HH:MM:SS、没写时区按 UTC）、抽取规则和陷阱。这些本可以手写，但让优化器去找。
- 优化器算法两周后有专门一讲（第 9 讲）。

> 课堂问答（优化器）：
> - **花多少 token？** 讲者不记得这次的数，一般要把程序跑几百次，量级可能**上百万 token**，取决于预算。但只跑一次，之后系统就优化好了。
> - **会过拟合评测集吗？** 会，所以 train / dev / test 划分照样适用。这次优化只看训练集，100% 是测试集上的成绩。有些 DSPy 优化器会往提示词里放示例（上下文学习），这次没有。
> - **再跑一次会得到同样的提示词吗？** DSPy 有缓存：同样输入、同样超参数的调用直接读磁盘上的结果，所以可复现；清掉缓存就不确定了。
> - **会优化出奇怪的提示词吗？** 见过：有人用他写的优化器优化数学任务，得到一段「你是星际舰队的舰长」的《星际迷航》剧情，数学确实变好了。如今模型变强，这种情况少了。关键是**指标和数据要量到你真正在意的东西**；评测能被钻空子，就可能得到坏提示词。
> - **能自己写提示词吗？** 能，写在 docstring 里；之后再用优化器，会从你的提示词出发继续优化。
> - **优化器用哪个模型？** 自己指定（教师 / 反思模型），这里是 GPT-5.4 Nano。

### 5. DSPy 里的智能体：ReAct 与 RLM（p45–50）

![幻灯片 p46（中文）](slides-zh/p46.jpg)
[英文原图 p46](slides/p46.jpg)

- 前面是**工作流**：编排逻辑全在 Python 里。要让模型自己决定怎么调工具，就用内置的 `dspy.ReAct`——**一行**：`dspy.ReAct("request -> summary", tools=tinycal.TOOLS)`。
- 请求「10 月 7 日下午讲完课后和 John 喝 30 分钟咖啡，给那周我的课都加上书本 emoji」→ 两节 CS329Z 课加了 📚，新增 15:00–15:30 Coffee with John（p47）。

![幻灯片 p49（中文）](slides-zh/p49.jpg)
[英文原图 p49](slides/p49.jpg)

ReAct 就是第 1 讲介绍过的「思考—行动—观察」格式（第 6 讲还会细讲）。

![幻灯片 p48（中文）](slides-zh/p48.jpg)
[英文原图 p48](slides/p48.jpg)

![幻灯片 p50（中文）](slides-zh/p50.jpg)
[英文原图 p50](slides/p50.jpg)

- **RLM（递归语言模型）**（第 2 讲讲过）也内置了：把 50 封邮件拼成一个长 inbox，问「哪些活动在 Gates 楼，在哪天」→ Wei Zhang 的论文答辩，2026 年 12 月 7 日（周一）。
- 原理：模型**不直接读全部邮件**，而是拿到一个 `inbox` 变量，在代码执行环境（REPL）里操作它（比如 grep「Gates」），可以再递归调用子模型。其余例子里，上下文就是模型看到的全部。

### 6. DSPy 小结（p51）

![幻灯片 p51（中文）](slides-zh/p51.jpg)
[英文原图 p51](slides/p51.jpg)

| 概念 | 要点 |
|---|---|
| 签名 | 输入 / 输出契约 |
| 模块 | 怎样完成契约：Predict、ChainOfThought、BestOfN（课上没演示）…… |
| 优化器 | 有数据和指标就能改进提示词；能访问权重时还有权重优化器 |
| 智能体模块 | dspy.ReAct、dspy.RLM |

### 7. LangGraph：共享状态上的图（p52–58）

讲者说 LangGraph 介于 DSPy 和编排库之间，他对它不如对 DSPy 熟。

![幻灯片 p56（中文）](slides-zh/p56.jpg)
[英文原图 p56](slides/p56.jpg)

| 概念 | 含义 |
|---|---|
| 状态 State | 整张图**共享的工作区**，可以看成图会修改的一个对象（一组变量） |
| 开始 / 结束节点 | 每张图都要有 |
| 节点 Node | 函数：从状态读、向状态写 |
| 边 Edge | 定义控制流；**条件边**（虚线）根据状态决定下一步 |

![幻灯片 p58（中文）](slides-zh/p58.jpg)
[英文原图 p58](slides/p58.jpg)

LangGraph 智能体就是一张很简单的图：LLM ⇄ 工具 循环任意多次，最后结束；状态可以是消息历史。

### 8. LangGraph 演示：同一个程序再写一遍（p60–75）

| 步骤 | 代码要点 | 页 |
|---|---|---|
| 结构化输出 | pydantic `BaseModel` 定义 ExtractEvent；`langchain_llm.with_structured_output(ExtractEvent)` | p61 |
| 状态 | `State(TypedDict)`：`email: str`、`details: ExtractEvent \| None` | p62 |
| 节点 | `extract(state)` 返回 `{"details": …}`——只返回改动的字段，框架据此更新状态 | p63 |
| 图 | `StateGraph(State)` → add_node → START→extract→END → `compile()`，可视化成三个框 | p64 |
| 调用 | `graph.invoke({"email": …})` 返回的是**状态**：email + details | p65 |

![幻灯片 p64（中文）](slides-zh/p64.jpg)
[英文原图 p64](slides/p64.jpg)

**条件边**（p66–72）：

![幻灯片 p69（中文）](slides-zh/p69.jpg)
[英文原图 p69](slides/p69.jpg)

![幻灯片 p70（中文）](slides-zh/p70.jpg)
[英文原图 p70](slides/p70.jpg)

- 新状态 CalendarState 加 `emoji`、`status`；新节点 pick_emoji、add_to_calendar。
- 条件边是一个**普通 Python 函数** `route(state)`，返回下一个节点名：三项都有 → `"pick_emoji"`，否则 → `END`。和 DSPy 版 forward 里的 if 是同一个逻辑。
- 牙医邮件 → 写入 🦷 Dentist Appointment；「OpenRouter 额度到了」邮件 → 直接结束，不写日历（p71）。

![幻灯片 p74（中文）](slides-zh/p74.jpg)
[英文原图 p74](slides/p74.jpg)

**智能体**：`create_agent(langchain_llm, tools=tinycal.TOOLS)`，两行（LangGraph 和 LangChain 是一家）；讲者认为底层大概是类似 ReAct 的循环。「把和 John 的咖啡推后 30 分钟」→ 改成 15:30–16:00（p75）。

> 课堂问答（LangGraph）：
> - **LangGraph 独特在哪？** 图的**编排**：可以重试某个节点、方便观测、比较健壮；状态机是思考问题的好方式；适合分布式，每个节点可以在不同机器上跑。
> - **图要用户自己画吗？** 写代码的人要在 LangGraph 里定义图；用你系统的最终用户不用碰。
> - **和 DSPy 的主要区别？** DSPy 偏「控制流用 Python 写 + 优化提示词」；LangGraph 偏「编排健壮的、按特定控制流走的图」。两者可以**组合**：把 DSPy 调用当作 LangGraph 的一个节点。也有个人偏好成分。
> - **LangGraph 有优化器吗？** 据讲者所知没有，但不百分百确定。
> - **大规模数据处理、要格式一致，选哪个？** 两者结构化输出都做得不错；要大规模分布式、并行地跑大图，可以偏向 LangGraph，节点里再用 DSPy 优化提示词。
> - **不同节点能用不同模型吗？** 能，节点里就是自由的代码。
> - **create_agent 能改成比「模型—工具循环」更复杂的结构吗？** 讲者认为可以，LangChain 有个叫 Deep Agents 的包大概对应这种需求，细节不清楚。

### 9. 小结（p76–77）

![幻灯片 p77（中文）](slides-zh/p77.jpg)
[英文原图 p77](slides/p77.jpg)

- 工作流把模型调用、工具和程序逻辑组合成更大的系统。
- 不同框架暴露不同抽象：DSPy = 签名 + 模块；LangGraph = 状态 + 节点 + 边。能解同样的问题，也能组合起来各取所长。（p77 还列了 LlamaIndex、crewAI，课上没讲。）
- **控制流由我们设计**，并决定在哪里交给模型做决定。
- 改进需要数据和评测。DSPy 用优化器把它做成显式的；就算你手工改系统，也一样需要。

---

## 三、开源智能体运行框架（harness）

### 1. 什么是运行框架（p79–81）

![幻灯片 p80（中文）](slides-zh/p80.jpg)
[英文原图 p80](slides/p80.jpg)

第 1 讲的智能体组件图里，**除了外部环境以外的部分**——规划与推理、记忆、工具、行动——就是运行框架：围绕 LLM、让智能体跑起来的东西。光谱上这是「预先做好的智能体」。

![幻灯片 p81（中文）](slides-zh/p81.jpg)
[英文原图 p81](slides/p81.jpg)

- 设计选择：给模型哪些工具、记忆和上下文怎么管、工具怎么执行、工具结果怎么放回上下文。
- 要在**任务成功率、成本、延迟、用户控制**之间平衡，看用途：Claude Code 很在意用户怎么和它交互；有的运行框架只管解任务，用户参与多少无所谓。

### 2. 四个例子（p82–85）

![幻灯片 p82（中文）](slides-zh/p82.jpg)
[英文原图 p82](slides/p82.jpg)

![幻灯片 p83（中文）](slides-zh/p83.jpg)
[英文原图 p83](slides/p83.jpg)

![幻灯片 p84（中文）](slides-zh/p84.jpg)
[英文原图 p84](slides/p84.jpg)

![幻灯片 p85（中文）](slides-zh/p85.jpg)
[英文原图 p85](slides/p85.jpg)

| 运行框架 | 工具 | 上下文 / 历史 | 执行 | 其他 |
|---|---|---|---|---|
| Mini SWE-agent | **只有 bash** | **完全线性**：每一步追加到消息列表，像和 ChatGPT 聊天 | `subprocess.run`，每个动作新开一个终端、完全独立 | 极简；不用操心有状态 shell 在 Docker 评测环境里的各种麻烦 |
| OpenHands | | 每一步存成事件（每个事件一个 JSON 文件），每步**从事件重建**发给模型的消息 | **持久终端**（tmux），cd、环境变量、虚拟环境会延续 | 同一动作和结果重复 4 次就自己停下 |
| Pi Agent | **只有四个**：read、write、edit、bash；系统提示词不到 1,000 token | 历史存成**树**，可以回到早先的消息分叉 | 没有权限系统，带着启动时的权限跑 | 刻意简单：没有计划模式、没有子智能体 |
| OpenClaw | | 身份来自 AGENTS.md、SOUL.md、IDENTITY.md、USER.md、MEMORY.md，注入系统提示词 | 一个长期运行的 Gateway 进程掌管所有聊天渠道 | **每 30 分钟自己醒一次**（心跳回合，不想说话回 NO_REPLY）；每天凌晨 3 点把当天笔记里值得留的移进 MEMORY.md |

讲者的意思：**没有唯一正确的搭法**，里面有很多取舍。

### 3. 运行框架的差别可以很大（p86）

![幻灯片 p86（中文）](slides-zh/p86.jpg)
[英文原图 p86](slides/p86.jpg)

Terminal-Bench 2 上同一模型换运行框架（成功率；括号里是每次运行成本）：

| 模型 | Pi | Codex | Claude Code |
|---|---|---|---|
| Claude Fable 5 | 71.1%（$1.08） | 72.2%（$0.98） | **75.6%**（$1.55） |
| Claude Opus 4.8 | **72.2%**（$0.76） | **72.2%**（$0.85） | 68.9%（$0.90） |
| Claude Sonnet 4.6 | **65.6%**（$0.61） | 63.3%（$0.55） | 62.2%（$0.67） |
| Claude Haiku 4.5 | **47.8%**（$0.25） | 31.1%（$0.21） | 41.1%（$0.25） |

注：讲者说这张图在第 2 讲出现过。哪个运行框架最好随模型变化。

### 4. Meta-Harness：让 LLM 自己写运行框架（p87–88）

![幻灯片 p87（中文）](slides-zh/p87.jpg)
[英文原图 p87](slides/p87.jpg)

![幻灯片 p88（中文）](slides-zh/p88.jpg)
[英文原图 p88](slides/p88.jpg)

- 循环：智能体读一个存着所有历史候选（代码、轨迹、分数）的文件系统 → 提出新运行框架代码 → 在任务上评估 → 日志存回文件系统。可以针对下游任务优化（讲者举例：要擅长写科学代码，就给科学评测，它会自己造化学相关工具）。
- TerminalBench-2（Claude Haiku 4.5）：Meta-Harness 37.6%，Goose 35.5%，Terminus-KIRA 33.7%，Mini-SWE-Agent 29.8%，Terminus-2 28.3%，Claude Code 27.5%。
- 讲者提醒**比较不完全公平**：Meta-Harness 是盯着 Terminal-Bench 的任务优化的，Claude Code 要在所有事情上都好。

### 5. 把这些合起来看（p89）

没有唯一的做法。**作业 1 就是自己搭一个智能体运行框架**：上下文怎么管、暴露哪些工具（有些工具是规定的）、记忆怎么处理，都要自己想。

> 课堂提问：有没有运行框架能用 Claude 订阅额度，而不是按 API 调用付费？
> 讲者：有人这么做过，但可能违反一些厂商的服务条款，要仔细看。最简单的答案是 Claude Code 本身就用订阅。

---

## 四、编排与遥测

### 1. 为什么需要（p92–93）

![幻灯片 p92（中文）](slides-zh/p92.jpg)
[英文原图 p92](slides/p92.jpg)

- METR 的图：LLM 能以 50% 把握完成的软件任务越来越长（从 GPT-2 的几秒到最新模型的十几小时）。注意纵轴是**人类**完成所需时间，不是模型运行时间，但这些任务模型也要跑更久。
- 智能体长时间运行 → 支撑它的基础设施必须**可靠**，否则机器一出问题任务就失败；长流程调试需要**日志和可观测性**。这些是软件工程的老教训，同样适用于智能体。

### 2. Temporal 的执行模型（p94–98）

![幻灯片 p98（中文）](slides-zh/p98.jpg)
[英文原图 p98](slides/p98.jpg)

| 角色 | 在哪 | 作用 |
|---|---|---|
| 活动 Activity | 你的代码 | **可能失败**的功能单元 |
| 工作流 Workflow | 你的代码 | 把活动串起来 |
| Worker | 你的代码 | 真正执行活动和工作流的进程 |
| 任务队列（活动队列 / 工作流队列） | 服务端 | 决定下一步派给哪个 worker |
| 执行历史与状态 + 存储 | 服务端 | 记录每一步执行，供恢复和查看 |

讲者推荐：Temporal 很流行，他接触过的很多智能体工程师都在用。

### 3. Temporal 演示（p100–117，课上只看了结果）

同一个「邮件 → 日历」程序用 Temporal 重写：

![幻灯片 p102（中文）](slides-zh/p102.jpg)
[英文原图 p102](slides/p102.jpg)

- 三个活动 `extract_event`、`select_emoji`、`add_to_calendar`（复用 DSPy 模块，p101）。
- 工作流里每个可能失败的调用都包 `execute_activity`，带超时（1 分钟）和重试策略（初始间隔 1 秒，最多 5 次）。工作流本身必须**确定性**（不调 LLM、不做 I/O），因为 Temporal 会按记录重放它（p102）。
- Worker 注册工作流和活动，监听 task queue（p103）；结果可在 http://localhost:8233 的网页界面里看时间线（p104–106）。

![幻灯片 p111（中文）](slides-zh/p111.jpg)
[英文原图 p111](slides/p111.jpg)

**重试**（p107–111）：模拟一个前两次抛 503、第三次才成功的 select_emoji。课上在界面里看到：先抽取事件，**select_emoji 重试了三次**，然后才写进日历，整个过程约两秒。

![幻灯片 p114（中文）](slides-zh/p114.jpg)
[英文原图 p114](slides/p114.jpg)

**服务端计时**（p112–117，备用页内容，课上未演示）：工作流可以 `workflow.sleep()` 几个月甚至几年。启动「加事件 + 20 秒后提醒」的工作流，中途杀掉 worker，状态仍是 RUNNING；重启 worker 后定时器触发、工作流完成，**已记录的 LLM 步骤不重跑**，日历上只有一条 Lab meeting，没有重复写入。

### 4. 其他可观测性框架（p118–121）

![幻灯片 p121（中文）](slides-zh/p121.jpg)
[英文原图 p121](slides/p121.jpg)

| 工具 | 课上提到的用途 |
|---|---|
| MLflow（p119） | 看每次调用的输入输出、实际执行了什么 |
| LangSmith（p120） | LangGraph 生态的观测工具：运行次数、token、延迟、评测分 |
| Langfuse（p121） | 长期看系统可靠性和花费：延迟分位数、按模型的成本、追踪数、评分 |

作用都是**看清系统底下发生了什么**，帮你调试和理解系统。

### 5. 小结（p122）

- 编排让智能体保持可靠；可观测性让调试和监控成为可能。
- 软件工程的最佳实践和工具同样适用于智能体工程。
- 搭评测、监控、持久执行，正是「**做出**智能体」和「**工程化**智能体」的分别。

---

## 五、最佳实践与挑战

### 1. 保持简单（p124）

![幻灯片 p124（中文）](slides-zh/p124.jpg)
[英文原图 p124](slides/p124.jpg)

| 情况 | 建议 | 讲者的例子 |
|---|---|---|
| 任务很具体 | 用**工作流**，更可靠、好调试 | 「把所有邮件里的事件加进日历」 |
| 任务开放 | 才需要智能体 | 「一个帮我管理日历的助手」 |
| 真要做智能体 | 仔细挑工具 | |
| 数据很多 | 甚至可以退回光谱最左端：**微调一个单输入单输出的模型** | 信息抽取：与其多步工作流，不如训一个专门抽取的模型 |

### 2. 让失败可观测、可恢复（p125–126）

![幻灯片 p125（中文）](slides-zh/p125.jpg)
[英文原图 p125](slides/p125.jpg)

- 追踪模型调用、工具调用、状态变化和错误；设超时、重试上限、执行预算；记录输出、诊断失败；监控系统状态。
- **把错误抛回给智能体重试**：Claude Code 里工具调用失败后，harness 把报错交回模型，让它再试。

![幻灯片 p126（中文）](slides-zh/p126.jpg)
[英文原图 p126](slides/p126.jpg)

**Shepherd**（研究例子）：用一个**元智能体**做观测层——任务智能体的工具调用出了 bug，元智能体拦截、回滚、分叉出新分支重试。在几个编程基准上，有元智能体监督比没有的成绩高。

### 3. 跑评测（p127–128）

![幻灯片 p127（中文）](slides-zh/p127.jpg)
[英文原图 p127](slides/p127.jpg)

- 设计决策最好以评测为依据；评测让优化成为可能（前面的 GEPA 就是建立在那个精确匹配指标上）。
- 讲者特别叮嘱**项目提案要认真想评测**，这常被低估；没有好评测就是「黑暗中射击」。项目里最先做的事之一就该是搭评测。
- 指标要选好：准确率之外，面向用户的系统要看成本和**延迟**。
- 测有代表性、多样的情况，还有边缘情况和失败场景；别只测「顺利路径」，否则会做出错误的设计决定。

![幻灯片 p128（中文）](slides-zh/p128.jpg)
[英文原图 p128](slides/p128.jpg)

别去刷 Terminal-Bench、SWE-bench、DeepSWE 这类头条基准——**除非**你在做通用编程智能体运行框架或通用的智能体系统改进。做日历助手，就建一个日历评测。

### 4. 挑战 / 局限（p129）

![幻灯片 p129（中文）](slides-zh/p129.jpg)
[英文原图 p129](slides/p129.jpg)

| 局限 | 说明 |
|---|---|
| 抽象让你远离底层 | 学了 PyTorch 不懂反向传播也能写网络，但有时必须懂；用今天的框架不上这门课也能写智能体，但懂底层才做得出更好的系统 |
| 复杂系统难定位失败 | 串起几十上百次 LLM 调用时，**一定要看轨迹**；可以用观测工具，也可以让智能体帮你看 |
| 增加外部依赖 | 今天三个库都维护得很活跃；但系统要跑 5 年、10 年，库会不会一直在、一直有人维护？ |

漫画出自 Hamel 的博客《Show me the prompt》：框架号称能「魔法般」得到最好的输出，你要做的是搞清楚它到底发了什么提示词。

### 5. 小结与总结（p130–132）

![幻灯片 p130（中文）](slides-zh/p130.jpg)
[英文原图 p130](slides/p130.jpg)

- 工程化智能体是一个循环：**构建 → 运行 → 评测 → 改进**。别以为第一版就是要发布的那版。
- 从简单开始，增加复杂度要有理由。
- 为失败和恢复做设计（如用 Temporal），想清楚系统失败了怎么办。
- 用证据和评测衡量质量、成本和延迟。
- 彻底理解系统怎么工作——和讲 LLM 那一讲的动机一样：出了问题可能就在底层。

---

## 问答精选

**Q：可观测性和可靠性工具有什么区别？**
A：可观测性把轨迹和错误摆给你看，由你去修；可靠性还会自动处理故障，让系统崩了也能恢复、继续运行。实际中两者常混在一起。

**Q：DSPy 怎样保证模型输出符合签名？签名转提示词是 LLM 做的吗？**
A：靠适配器把签名确定性地转成提示词，再由 DSPy 解析校验；Chat 适配器失败就退到 JSON 适配器，最后才报错。转换不经过 LLM。

**Q：GEPA 优化要花多少 token？会过拟合吗？**
A：一般要把程序跑几百次，可能上百万 token，但只跑一次。会过拟合，所以照样要做 train / dev / test 划分；本例只在训练集上优化，100% 是测试集成绩。

**Q：优化器会不会写出奇怪的提示词？**
A：见过「你是星际舰队的舰长」这种提示词，确实提升了数学成绩。现在少了。真正要防的是指标能被钻空子：指标和数据要量到你在意的东西。

**Q：DSPy 和 LangGraph 选哪个？**
A：DSPy 偏「Python 写控制流 + 优化提示词」，LangGraph 偏「编排健壮的图」（重试、观测、分布式）。可以组合：DSPy 调用作 LangGraph 的节点。LangGraph 据讲者所知没有优化器。

**Q：RLM 处理长上下文时，模型读了全部邮件吗？**
A：没有。模型拿到的是一个 inbox 变量，在代码环境里对它 grep 之类；其他例子里上下文才是模型看到的全部。

## 要点提炼

1. **控制流在谁手里**决定了你在光谱上的位置：工作流写在程序里（DSPy、LangGraph），智能体交给模型（各种运行框架）；可靠性（Temporal）和可观测性（MLflow、LangSmith、Langfuse）横跨全部。
2. **DSPy = 签名（做什么）+ 模块（怎么做）+ 优化器（自动改进）**。签名用类型和 docstring 定义输入输出，适配器确定性地转成提示词；ChainOfThought 只是多加一个 reasoning 输出字段；ReAct、RLM 一行就是智能体。
3. **优化器把「数据 + 指标」变成实际收益**：50 封邮件、30/20 划分、三字段精确匹配，GEPA 只改指令文本，Gemma 3 12B 从 55% 到 100%。代价是可能上百万 token，并要防过拟合和可钻空子的指标。
4. **LangGraph = 共享状态 + 节点 + 边**，条件边就是返回下一个节点名的普通函数；优势在编排（重试、观测、分布式），可以把 DSPy 放进节点。
5. **运行框架的取舍影响很大**：工具多少、历史线性还是树、终端是否持久、何时自停；同一模型换框架成功率能差十几个百分点（Haiku 4.5：Pi 47.8% vs Codex 31.1%）。作业 1 就是自己搭一个。
6. **工程化 = 构建 → 运行 → 评测 → 改进的循环**：能用工作流就别上智能体；为失败设计（超时、重试、把错误抛回模型）；用自己领域的评测而不是头条基准；弄清框架底下发生了什么（Show me the prompt）。

## 转录稿勘误（对照幻灯片）

本讲转录稿是本地语音识别的英文原声，错误主要在专有名词；完整规则在素材库条目的勘误表里。

| 转录稿 | 应为 |
|---|---|
| DSPI / DSPY / DS Py / DSpy / ds-py；about DSP | DSPy / dspy |
| Jeppa optimizer | GEPA optimizer |
| Gemma 312B；GBT 5.4 nano / GPT 5.4 Nano | Gemma 3 12B；GPT-5.4 Nano |
| Mini Suite Agent | Mini SWE-agent |
| Py Codex Claude code | Pi, Codex, Claude Code |
| Swi Bench；Terminal Bench；Meta Harness | SWE-bench；Terminal-Bench；Meta-Harness |
| Light LLM；Open Claw；React | LiteLLM；OpenClaw；ReAct |
| tiny call dot tools；TinyCal | tinycal dot TOOLS；tinycal |
| open Reddit open router credits | OpenRouter credits |
| D introduced the React architecture | Diyi introduced the ReAct architecture |
| ELM does not follow the prompt | LM does not follow the prompt |
| LangChain that agents | langchain.agents |
| Oh my ass, wait. | 〔转录不清〕 |
