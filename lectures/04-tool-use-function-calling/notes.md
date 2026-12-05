# CS329Z Lecture 4 课堂笔记：工具使用 —— 从 Toolformer 到 MCP

> 课程：Stanford CS329Z《AI 智能体工程》（Engineering AI Agents）2026 秋季 · 2026-10-05（Mon）第 4 讲「Tool Use & Function Calling」，单元 Building Blocks
> 讲者：Diyi Yang（幻灯片署名）
> 材料：[课程主页](https://cs329z.stanford.edu/) · 幻灯片 [slides.pdf](slides.pdf)（共 68 页，原址 https://web.stanford.edu/class/cs329z/slides/lecture04.pdf）· [英文原视频](https://youtu.be/s0S38lz6O7M) · 中文幻灯片翻页浏览 [slides-zh/index.html](slides-zh/index.html)
> 课程阅读：
> - Schick et al., [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761), NeurIPS 2023
> - Patil et al., [Gorilla: Large Language Model Connected with Massive APIs](https://arxiv.org/abs/2305.15334), 2023
> - [Model Context Protocol 规范（2025-06-18）](https://modelcontextprotocol.io/specification/2025-06-18)
>
> 同系列：[上一讲：Lecture 3 RAG 与智能体](../03-retrieval-augmented-generation/notes.md) · 下一讲：Lecture 5 框架与编排（尚未整理）
> 学习仓库：`~/Claude/Stanford-Agent-Course/lectures/04-tool-use-function-calling/`
>
> 说明：幻灯片右下角印的页码从 p15 起比 PDF 页序大 1，p65 起大 3（如 PDF 第 65 页印着 68）。本笔记一律用 **PDF 页序**。

## 总结

LLM 算不准、没见过、够不着的东西，交给**外部程序**去做：模型只负责生成「函数名 + 参数」这段文本。怎样让模型学会调用，先后有两条路：**改模型去适应工具**（Toolformer、ToolkenGPT、ToolLLM、Gorilla，每多一个 API 就要再训练），和**改工具的描述方式让任何模型都能用**（REST → 函数调用 → MCP，运行时读 schema）。评估从单次调用对错（BFCL 的 AST 匹配）走到多轮工具—智能体—用户交互（τ-bench），并用 **pass^k** 衡量「每次都成功」的可靠性。

## 课程结构

| 部分 | 幻灯片 | 时长（原定） | 内容 |
|---|---|---|---|
| 一、收尾 RAG | p4–13 | 5 分钟 | RAG 的问题；迷失在中间；文档越多不等于越好；引用幻觉；大海捞针 |
| 二、为什么需要工具 | p15–17 | 5 分钟 | 乘法与复杂任务上的失败；LLM 算不了、没见过、够不着的三类 |
| 三、什么是工具 | p18–20 | 5 分钟 | 定义（函数接口、外部运行）；场景表；计算器与天气两个例子 |
| 四、学会调用工具 | p22–35 | 15 分钟 | Toolformer（采样 → 执行 → 过滤）、结果；ToolkenGPT |
| 五、扩展到大量工具 | p37–45 | 10 分钟 | ToolLLM / ToolBench；工具幻觉；Gorilla、检索感知训练、AST 子树匹配；四种方法小结 |
| 六、标准接口 | p47–56 | 15 分钟 | 三代方案：REST、函数调用、MCP；tools/list、tools/call；课程 LMS 例子与鉴权 |
| 七、评估工具使用 | p58–67 | 15 分钟（实际约 3 分钟） | BFCL、ToolBench、τ-bench、pass^k、失效模式 |
| 小结 | p68 | — | |

学习目标（p3）：理解 **LLM 为何需要工具、模型怎样学会调用、工具怎样通过标准接口暴露，以及怎样评估工具使用**。

---

## 一、收尾 RAG

### 1. 通知（p2）

![幻灯片 p2（中文）](slides-zh/p02.jpg)
[英文原图 p2](slides/p02.jpg)

作业 1 今天发布；项目提案 10 月 9 日（周五）截止；算力额度感谢 Google、Tinker、Laude。

### 2. RAG 的问题（p4，p13 重复）

![幻灯片 p4（中文）](slides-zh/p04.jpg)
[英文原图 p4](slides/p04.jpg)

| 环节 | 问题 | 说明 |
|---|---|---|
| 检索侧 | 召回上限、索引过时、**权限泄露** | 智能体可能访问到本不该访问的信息 |
| 阅读侧 | **迷失在中间**、分心、证据冲突 | 例：「喝牛奶对健康好吗」，会同时检索到正反两面的文章 |
| 循环侧 | 错误累积、没有停止规则、**提示注入** | RAG 是先检索、再读取、再生成的复合系统，前面的错会传到后面；有人在文档里注入恶意内容（本季度后面讲） |

老师的说法：RAG 更像一个**设计原则**——做任务时先检索，再用检索到的内容辅助当前任务。

### 3. 迷失在中间（p5–6）

![幻灯片 p5（中文）](slides-zh/p05.jpg)
[英文原图 p5](slides/p05.jpg)

设定：给模型若干篇文档和一个问题，只有一篇含答案（例：「谁获得了第一届诺贝尔物理学奖？」答案在文档 [2]）。问题：为什么不干脆把一大堆文档都塞进上下文？如果正确文档不在第 2 位，而在中间某处，会怎样？

![幻灯片 p6（中文）](slides-zh/p06.jpg)
[英文原图 p6](slides/p06.jpg)

- 多数模型准确率随答案位置呈 **U 形**：在开头或结尾最好，在中间最差——**位置偏差**。
- GPT-3.5-Turbo：闭卷（不给文档）约 56%，只给相关文档约 88.5%。答案在中间时，甚至**不如不检索**：答案明明在上下文里，模型却忽略了它。

### 4. 文档越多不等于越好（p7）

![幻灯片 p7（中文）](slides-zh/p07.jpg)
[英文原图 p7](slides/p07.jpg)

- 检索器召回率（黄线）缓慢上升，到 50 篇左右约 90%。
- 阅读器准确率（其他线）在 **10–20 篇**之后就饱和（约 50%–60%），有的还下降。
- 两者之间的差距说明：模型**用不上**多出来的文档。所以要仔细挑选关键内容、做重排序。

### 5. 引用也会是幻觉（p8–10）

![幻灯片 p8（中文）](slides-zh/p08.jpg)
[英文原图 p8](slides/p08.jpg)

RAG 独有的好处是能**引用来源**，这是早期对付幻觉的办法。但引用本身也是 LLM 生成的，所以引用也可能是编的。老师提到律师用大模型写法庭文书、内容全是幻觉的案例。

![幻灯片 p9（中文）](slides-zh/p09.jpg)
[英文原图 p9](slides/p09.jpg)

| 指标（Liu et al., 2023） | Bing Chat | NeevaAI | perplexity.ai | YouChat | 平均 |
|---|---|---|---|---|---|
| 感知有用性（1–5） | 4.34 | 4.48 | 4.56 | 4.62 | 4.50 |
| 流畅度（1–5） | 4.40 | 4.43 | 4.51 | 4.59 | 4.48 |
| 引用精确率（%） | 89.5 | 72.0 | 72.7 | 63.6 | **74.5** |
| 引用召回率（%） | 58.7 | 67.6 | 68.7 | 11.1 | **51.5** |

用户觉得回答好读、有用，但平均每 4 条引用约有 1 条不支持对应的话。

![幻灯片 p10（中文）](slides-zh/p10.jpg)
[英文原图 p10](slides/p10.jpg)

- GPTZero 分析 4841 篇 NeurIPS 2025 录用论文，至少 100 篇有确认的幻觉引用。
- ICLR 用自动系统抽取并核对引用，再经人工复核；**确认含幻觉引用的论文直接拒稿**。
- 老师提醒：学生的研究项目、课程项目里也开始出现幻觉引用。内容看起来权威、有引用有链接，不等于对。

### 6. 大海捞针（p11–12）

![幻灯片 p11（中文）](slides-zh/p11.jpg)
[英文原图 p11](slides/p11.jpg)

在长文档里放一个事实，改变上下文长度（横轴）和事实所在深度（纵轴），让模型找出来。Claude 2.1（200K）随上下文变长，红格（答错）明显变多，集中在顶部和中间；底部（刚读过的内容）还好。模型**能处理** 20 万 token 的上下文，却**不能可靠地利用**它。

![幻灯片 p12（中文）](slides-zh/p12.jpg)
[英文原图 p12](slides/p12.jpg)

GPT-4（128K）大部分是绿色，但从约 73K 起出现红格和黄格；事实在 10%–50% 深度时准确率开始下降。

> **课堂提问**：为什么会这样，有什么直觉解释？
> 老师：一是注意力角度，信息在中间或靠前时，长距离依赖更难处理；二是位置偏差，信息量大时模型像人一样走捷径，更关注「昨天」发生的事。这说明模型不能可靠地利用上下文；讲记忆组件时还会看到这类问题。

> **课堂提问**：要获取外部知识只能检索吗？
> 老师：需要外部知识时仍推荐检索——**检索本身就是一种工具使用**。建议先上 RAG，再做大量消融和有效性检查：确认结果正确、不受位置偏差影响、检索内容没有被恶意注入。

---

## 二、为什么需要工具

### 1. 乘法和复杂任务（p15–16）

![幻灯片 p15（中文）](slides-zh/p15.jpg)
[英文原图 p15](slides/p15.jpg)

GPT-4 时代，问「现任美国总统是谁」「今天星期几」答不上来，但能解难的数学题。老师引用 Yejin Choi 教授报告里的例子：问 GPT-4「999 × 867」给出错的积，GPT-4 在乘法上**只有 59% 准确率**。换成推理模型 o1-mini，位数一多（四位数起）热图同样开始变红。

![幻灯片 p16（中文）](slides-zh/p16.jpg)
[英文原图 p16](slides/p16.jpg)

不止乘法，谜题、动态规划也一样：问题规模小的时候还行，**所需步骤一多，准确率就掉下来**（Dziri et al., 2023）。例：GPT-4 做 DP，序列长度 2 时 0.88，长度 6 时 0.31。这不是某一个模型的 bug；思路是把这部分交给别的东西去做。

### 2. 三类短板与对应的工具（p17）

![幻灯片 p17（中文）](slides-zh/p17.jpg)
[英文原图 p17](slides/p17.jpg)

| LLM 的短板 | 例子 | 智能体能做的 |
|---|---|---|
| **算不了** | 大规模算术、多步逻辑推导、精确可验证的运算 | 计算器、代码解释器；符号求解器、验证器；确定性执行 |
| **没见过** | 长尾事实、训练截止之后的事件、私有和专有数据 | 网页搜索、检索；实时 API、新闻源；对内部语料做 RAG |
| **够不着** | 非语言接口（API、数据库）、物理世界、实时状态（时间、价格、传感器） | 函数调用、MCP；浏览器、机器人；时钟、传感器、行情数据 |

老师：早期关于「什么算智能体、什么算 agentic 系统」有很多争论，**会不会用工具**是一个关键分水岭。

---

## 三、什么是工具

### 1. 定义（p18）

![幻灯片 p18（中文）](slides-zh/p18.jpg)
[英文原图 p18](slides/p18.jpg)

> LM 使用的工具是一个**函数接口**，指向一个在 LM **外部**运行的计算机程序；LM 通过生成函数调用和输入参数来使用这个工具。（Wang et al., 2024）

老师强调两个词：

- **外部**：模型不必自己完成任务，只写下调用和参数，由外部程序执行。
- **函数接口**：工具不是「给你一辆车」那种东西，而是一段**文本字符串**：有名字、签名和参数。语言模型本来就处理文本，所以把工具也做成文本格式很自然。

图中两种用法：**扩展**（extend，用 `get_time()` 接触真实世界，得到下午 3 点）和**辅助**（facilitate，与其自己分四步算 (35.223 × 1.6)² / 7，不如交给计算器得 453.7）。

### 2. 工具使用的场景（p19）

![幻灯片 p19（中文）](slides-zh/p19.jpg)
[英文原图 p19](slides/p19.jpg)

| 类别 | 工具示例 |
|---|---|
| 知识获取 | `sql_executor`、`search_engine`、`retriever` |
| 计算活动 | `calculator`、`python_interpreter`、`worksheet.insert_row` |
| 与世界交互 | `get_weather`、`get_location`、`calendar.fetch_events`、`email.verify` |
| 非文本模态 | `cat_image.delete`、`spotify.play_music`、`visual_qa` |
| 专长语言模型 | `QA`、`translation` |

最后一类说明工具定义很宽：过去训练好的模型（如机器翻译系统）也能当工具用。

### 3. 两个基本例子（p20）

![幻灯片 p20（中文）](slides-zh/p20.jpg)
[英文原图 p20](slides/p20.jpg)

```text
用户：17,423 × 892 是多少？
模型：It is calculate(17423 × 892)     ← 文本里嵌着一个工具调用
计算器返回 → It is 15,541,316

用户：今天天气怎么样？
模型：It is check_weather()  → 调用远程天气服务器 → 返回结果替换调用 → It is sunny today
```

> **课堂提问**：十年前有接口定义语言和分布式对象，靠类型检查保证调用不出错；现在全是字符串，等于扔掉了类型检查。语义的版本管理怎么办？
> 老师：问得好，讲标准接口时会提到。模型确实会栽在这上面：调用是 AI 生成的字符串，模型连引用都能编，这段字符串也可能是幻觉，外部类型检查就会失败。这是工具使用的一大失败点。

> **课堂提问**：模型能不能现场自己写 Python 代码造出工具？
> 老师：可以，有研究证明过——模型意识到「先生成一个接口事情会容易得多」，就自己造一个。但新工具同样会遇到幻觉等问题；也可能这个工具不是模型生成的，而是背下了别人的工具。

---

## 四、学会调用工具：Toolformer 与 ToolkenGPT

从模型角度看，要做一连串决策：**要不要用工具、用哪个、什么时候用、传什么参数**。这是经典的机器学习问题。

### 1. Toolformer：LLM 能自学使用工具（p22–23）

![幻灯片 p22（中文）](slides-zh/p22.jpg)
[英文原图 p22](slides/p22.jpg)

Toolformer（Schick et al., 2023，Meta）训练 LM 自己决定**调用哪个 API、什么时候调、传什么参数、怎样把结果融进来**；用**自监督学习**，每个 API 只要少量示范。例：

```text
Out of 1400 participants, 400 (or [Calculator(400 / 1400) → 0.29] 29%) passed the test.
The New England Journal of Medicine is a registered trademark of
  [QA("Who is the publisher of The New England Journal of Medicine?") → Massachusetts Medical Society] the MMS.
```

![幻灯片 p23（中文）](slides-zh/p23.jpg)
[英文原图 p23](slides/p23.jpg)

Toolformer 是最早学会用工具的系统之一，只有 **5 个工具**：问答系统、计算器、搜索引擎、翻译系统、日历。今天的智能体已经能用成千上万个工具。

### 2. 方法：采样 → 执行 → 过滤（p24–29）

![幻灯片 p24（中文）](slides-zh/p24.jpg)
[英文原图 p24](slides/p24.jpg)

思路：在普通文本里插入 API 调用，构造一个新数据集，再用它**微调 GPT-J（6B）**。推理时模型就会在合适的位置生成工具调用。

![幻灯片 p25（中文）](slides-zh/p25.jpg)
[英文原图 p25](slides/p25.jpg)

**(1) 采样 API 调用**：对输入 *x*，算出每个位置 *i* 开始一个 API 调用的概率 *p<sub>i</sub>*，选出 *p<sub>i</sub>* > *τ<sub>s</sub>* 的位置，再用少样本提示词让模型在那里采样若干候选调用 *c<sub>i</sub>*<sup>1</sup> … *c<sub>i</sub>*<sup>m</sup>。例：「Pittsburgh is known as the Steel City」，候选 c¹ =「匹兹堡还有什么别名？」，c² =「匹兹堡在哪个国家？」。

![幻灯片 p26（中文）](slides-zh/p26.jpg)
[英文原图 p26](slides/p26.jpg)

**(2) 执行 API 调用**：在外部真正执行候选调用，得到 r¹ = Steel City、r² = United States。

![幻灯片 p27（中文）](slides-zh/p27.jpg)
[英文原图 p27](slides/p27.jpg)

**(3) 过滤 API 调用**：用**加权交叉熵**损失 *L<sub>i</sub>*，权重 *w<sub>j−i</sub>* 随距离衰减（离调用越近的 token 越重要）。比较：

| 记号 | 含义 |
|---|---|
| *L<sub>i</sub>*<sup>+</sup> | 前缀里有 API 调用**且有执行结果** |
| *L<sub>i</sub>*<sup>−</sup> | 「不调用」和「调用但没有结果」两者中**较小**的损失 |
| 保留条件 | *L<sub>i</sub>*<sup>−</sup> − *L<sub>i</sub>*<sup>+</sup> ≥ *τ<sub>f</sub>*，即结果真的让后续 token 更好预测 |

![幻灯片 p28（中文）](slides-zh/p28.jpg)
[英文原图 p28](slides/p28.jpg)

| 情况 | 损失 |
|---|---|
| A. 不调用 API（Pittsburgh is known as） | 2.5 |
| B. 调用但不执行（结果为 ?）——较强的基线 | 2.1 |
| C. 执行调用（→ Steel City） | 0.8 |
| **有用性** = min(2.5, 2.1) − 0.8 | **1.3** → 保留这个 QA 调用 |

![幻灯片 p29（中文）](slides-zh/p29.jpg)
[英文原图 p29](slides/p29.jpg)

| 有用性 | 例子 | 结论 |
|---|---|---|
| 2.11 | 「WL 周五开放，[Calendar() → 今天是 2017 年 3 月 9 日，周四] 3 月 10 日……」 | 日历帮模型写出正确日期 |
| 1.59 | 「……499 K 而不是 735 K，即 [Calculator(735 / 499) → 1.47] 热 1.47 倍」 | 计算器有用 |
| −1.23 | 「我上次和 [QA("我上次和谁在一起？") → The Last Time] 他在一起时……」 | 没用，被过滤 |

> **课堂提问**：你是真的执行调用、拿到响应。如果服务器缓存了答案，或者你根本控制不了服务器在做什么，这方法有多稳健？
> 老师：一切都靠外部系统执行再取回结果。服务器挂了就什么都拿不回来；请求格式不对会返回错误或错的数字。这是要付出的代价，所以这种基于学习的方法未必最好。

### 3. 结果（p30–31）

![幻灯片 p30（中文）](slides-zh/p30.jpg)
[英文原图 p30](slides/p30.jpg)

| 任务 | GPT-J（6B） | **Toolformer（6B）** | GPT-3（175B） |
|---|---|---|---|
| 事实补全 | 18.3 | **33.3** | 24.7 |
| 问答 | 25.3 | **31.0** | 39.3 |
| 数学 | 7.7 | **37.7** | 14.7 |
| 时间推理 | 4.0 | **27.0** | 1.0 |
| 多语言 | 11.0 | **11.0** | 4.0 |

模型会用工具，就能在多数任务上胜过大得多的模型（问答除外）。

![幻灯片 p31（中文）](slides-zh/p31.jpg)
[英文原图 p31](slides/p31.jpg)

即使是 GPT-2 大小的模型，用不用 Toolformer 差别也很大（LAMA、数学、问答三类基准）。

老师补充：Toolformer 的方式是**在逐 token 生成时**由某个 token 触发工具；今天的 agentic 系统更多是智能体自己判断「这个问题需要工具」，检索某个工具，不好用就换下一个，留下完整的工具使用轨迹。

### 4. ToolkenGPT：把工具当成「词」（p32–35）

![幻灯片 p32（中文）](slides-zh/p32.jpg)
[英文原图 p32](slides/p32.jpg)

ToolkenGPT（Hao et al., 2024）把每个工具表示成一个 token（**toolken**），为它学一个嵌入。生成时一旦预测出 toolken，就切换到工具模式补全参数、交给工具执行，再把结果填回文本。例：花园 64 × 48 米分成最大的相同正方形，先 GCD(64, 48) = 16，再 `[square](16)` = 256。

![幻灯片 p33（中文）](slides-zh/p33.jpg)
[英文原图 p33](slides/p33.jpg)

流程：预测出 toolken（切换模式）→ 暂停生成（上下文移到新提示词）→ 工具模式提示词（`[tool](args)` 语法的示范）→ 填入参数（交给上下文学习）→ 工具执行（返回值回到推理模式）。下一个 token 的分布 = softmax([*W<sub>ν</sub>*; *W<sub>τ</sub>*] · *h<sub>i−1</sub>*)，词嵌入和 toolken 嵌入拼在一起。

![幻灯片 p34（中文）](slides-zh/p34.jpg)
[英文原图 p34](slides/p34.jpg)

训练：把「the area is 256 square feet」改写成「the area is [square] [N/A] [N/A] square feet」。toolken 在结果的第一个 token 处预测；其余结果 token 标为 [N/A]，**只在 toolken 位置计算损失**，只训练 toolken 嵌入 *W<sub>τ</sub>*。训练数据是带标准工具调用的数据集或合成数据。

![幻灯片 p35（中文）](slides-zh/p35.jpg)
[英文原图 p35](slides/p35.jpg)

| 方法 | GSM8K-XL（4 个工具） | FuncQA 单跳 | FuncQA 多跳 |
|---|---|---|---|
| 零样本 ChatGPT | 0.17 | 0.55 | 0.09 |
| CoT | 0.18 | 0.20 | 0.03 |
| ReAct | 0.32 | 0.57 | 0.06 |
| **ToolkenGPT** | **0.33** | **0.73** | **0.15** |

重点在红框：**多跳**（要串起一串工具）所有方法都很差，这是早期工具使用的一大挑战。右图：工具数从 30 增到 234，ToolkenGPT（监督数据）仍保持 0.9 以上。

> **课堂提问**：多跳为什么这么差？是内在问题，还是找不准位置？
> 老师：一是每一步都是一个自由度，步骤一多，可能的序列组合太大；二是训练用的标准数据大多是单次调用，这类串联调用在真实数据里本来就少。主要原因还是**搜索空间太大**。

---

## 五、扩展到大量工具：ToolLLM 与 Gorilla

### 1. ToolLLM：1.6 万多个 API（p37–38）

![幻灯片 p38（中文）](slides-zh/p38.jpg)
[英文原图 p38](slides/p38.jpg)

（p37 是 p38 的左半，只插 p38。）

ToolLLM 的做法是一种现代的合成数据构造：

1. 从 RapidAPI **收集大量 API**；
2. 让 ChatGPT「假装你是用户」，**生成会用到这些工具的指令**；
3. 再让 ChatGPT 用这些工具**解题**，不行就换别的工具再试，留下**解题轨迹**，得到 ToolBench；
4. 在这些轨迹上对 LLaMA 做 **SFT**，得到 ToolLLaMA。推理时，指令先经 **API 检索器**找到相关 API，再交给 ToolLLaMA。

> **课堂提问**：我能不能让前沿模型解题、记下轨迹，再拿来训练我自己的小模型？
> 老师：这是**蒸馏**，但不是 Hinton 那种经典的知识蒸馏，而是新一波的蒸馏：有很强的模型和它的解题轨迹，就能对小得多的模型做 SFT。任务很具体（完成某个用户指令，不是讲推理思路），所以这种合成数据确实可行。

### 2. 工具幻觉（p39）

![幻灯片 p39（中文）](slides-zh/p39.jpg)
[英文原图 p39](slides/p39.jpg)

提示：「用 Torch Hub 找一个把录音转成文字的 API。」

| 模型 | 输出 | 问题 |
|---|---|---|
| GPT-4 | `torch.hub.load('snakers4/silero-models', 'asr', source='local')` | 参数是编的：**幻觉** |
| Claude | 领域写成「音频翻译」，用 torchaudio 的 `WAV2VEC2_ASR_PIPELINE` | **用错库** |
| Gorilla | `torch.hub.load('snakers4/silero-models', 'silero_stt')` | 正确 |

工具彼此很相似时，问题更突出。到这里还只有「对 / 错」，没有办法**量化**工具幻觉。

### 3. Gorilla（p40–42）

![幻灯片 p40（中文）](slides-zh/p40.jpg)
[英文原图 p40](slides/p40.jpg)

![幻灯片 p41（中文）](slides-zh/p41.jpg)
[英文原图 p41](slides/p41.jpg)

Gorilla（Patil et al., 2023，伯克利）：

| 步骤 | 内容 |
|---|---|
| API 来源 | HuggingFace Model Hub、PyTorch Hub、TensorFlow Hub |
| 整理 | 1,645 个 JSON 格式的 API 调用：Torch Hub 94（全部）、TensorFlow Hub v2 626（全部）、HuggingFace 925（每个领域前 20） |
| 合成指令 | 用 GPT-4 self-instruct 生成 16,450 个 {指令, API} 对 |
| 训练 | Gorilla-7B（基于 LLaMA 7B） |

注：老师口头说 Gorilla「只有 ToolLLM 的十分之一」，指 API 数（1.6 千 vs 1.6 万）。

![幻灯片 p42（中文）](slides-zh/p42.jpg)
[英文原图 p42](slides/p42.jpg)

**检索感知训练（RAT）**：如果训练时只给正确文档，模型只会照抄；推理时检索错了就调错。所以指令微调时**同时放入正确和错误的检索结果**，让模型学会使用或忽略检索内容，对低质量检索更稳健。推理时可以零样本，也可以带检索（例：「我想看一群猫跳舞庆祝」→ 调用 Stable Diffusion）。老师提醒：用户只看到执行结果，中间这些环节意味着大量 token 和成本。

### 4. 用 AST 子树匹配度量幻觉（p43–44）

![幻灯片 p43（中文）](slides-zh/p43.jpg)
[英文原图 p43](slides/p43.jpg)

字符串匹配太严格（版本号等细节差一点就不同）。做法：把生成的调用解析成**抽象语法树**，检查它是不是 API 数据库所建大树的一棵**子树**。

| 结果 | 判断 |
|---|---|
| 匹配上 | 至少是合法调用 |
| 匹配上但某个节点错了 | 错误，但不是幻觉 |
| 完全匹配不上 | 很可能编造了不存在的 API：**幻觉** |

![幻灯片 p44（中文）](slides-zh/p44.jpg)
[英文原图 p44](slides/p44.jpg)

配 GPT 检索器时，Gorilla 在 Torch Hub / HuggingFace / TensorFlow Hub 上准确率 61.82 / 47.45 / 64.96。零样本下 Gorilla 准确率最高、幻觉率最低（下排散点图越往左上越好）。

### 5. 四种方法小结（p45）

![幻灯片 p45（中文）](slides-zh/p45.jpg)
[英文原图 p45](slides/p45.jpg)

| | Toolformer | ToolkenGPT | ToolLLM | Gorilla |
|---|---|---|---|---|
| 工具调用的形式 | 文本 | 一个新 token | ReAct 式轨迹 | 文本、API 调用代码 |
| 训练什么 | 模型（GPT-J 6B） | 嵌入 | 模型（LLaMA 7B） | 模型（LLaMA 7B） |
| 标签 | 自监督 | 标准或合成调用 | ChatGPT 轨迹 | GPT-4 self-instruct |
| 怎样学「何时用」 | 损失过滤 | 嵌入 | 微调 | 微调 |
| 怎样学「用什么」 | 微调 | 上下文学习 | 微调 | 微调 |
| 规模 | 5 个工具 | 234 个工具 | 1.6 万个 API | 1.6 千个 API |

---

## 六、标准接口：REST、函数调用、MCP

### 1. 为什么需要标准接口（p47）

![幻灯片 p47（中文）](slides-zh/p47.jpg)
[英文原图 p47](slides/p47.jpg)

| 思路 | 代表 | 代价 |
|---|---|---|
| **改模型去适应工具** | Toolformer、ToolkenGPT、Gorilla | 每出一个新 API 就要再训练一次（或重训词表），成本高、不灵活 |
| **改工具的描述方式，让任何模型都能用** | REST、函数调用、MCP | 运行时读一个 schema，不必每个 API 微调一次 |

这一转变来自工业界和易用性，不是学习的角度。老师提到还有争论：是否该重新设计互联网，让它对智能体更友好——现有 API 大多是面向人的。

### 2. 三代方案（p48）

![幻灯片 p48（中文）](slides-zh/p48.jpg)
[英文原图 p48](slides/p48.jpg)

| | REST API | 函数调用 | MCP |
|---|---|---|---|
| 面向 | 人 | 模型 | 生态 |
| 特点 | 端点 + 文档；每个服务单独鉴权；LLM 要读文档、手写请求；没有机器可读的契约 | 每个工具一个 JSON schema；模型输出名称 + 参数；外层程序校验并分发；schema 写在代码库里 | 一个协议、任何客户端；服务器暴露工具、资源、提示词；运行时发现；写一次、在多个宿主复用 |
| 示例 | `GET /v1/weather?city=SF` | `{"name":"get_weather","arguments":{"city":"SF"}}` | `tools/list → tools/call` |

老师的大白话：**REST 像写给人看的英文文档；函数调用把工具写成 JSON schema，让模型能读；MCP 写成协议，任何模型、任何应用都能复用。**

### 3. REST API（p49）

![幻灯片 p49（中文）](slides-zh/p49.jpg)
[英文原图 p49](slides/p49.jpg)

```http
GET  https://api.weather.com/v1/current?city=Stanford
200  {"temp_f": 74, "conditions": "sunny"}
```

操作很有限：GET 读取、POST 创建、PUT 更新、DELETE 删除。**局限**：模型必须事先知道 URL、参数名和响应结构。

### 4. 函数调用（p50）

![幻灯片 p50（中文）](slides-zh/p50.jpg)
[英文原图 p50](slides/p50.jpg)

```json
// 工具 schema
{ "name": "get_weather", "description": "Current weather",
  "parameters": { "type": "object",
    "properties": { "city": {"type": "string"} }, "required": ["city"] } }
// 模型输出
{ "tool_call": { "name": "get_weather", "arguments": {"city": "Stanford"} } }
```

老师说这个概念大约是 OpenAI 在 2023 年夏天提出的，之后很多公司跟进。模型返回工具名和参数而不是自由文本，代码去执行调用、把结果送回模型。早期让模型用 JSON 格式输出也是提高成功率的提示工程技巧。**局限**：为一家 API 写的工具，换到下一家就得重写，扩展性不好。

### 5. MCP：模型上下文协议（p51–52）

![幻灯片 p51（中文）](slides-zh/p51.jpg)
[英文原图 p51](slides/p51.jpg)

MCP 是连接**任何 AI 应用与任何工具 / 数据源**的统一协议：左边是聊天界面（Claude Desktop、LibreChat）、IDE（Claude Code、Goose）等 AI 应用，右边是数据与文件系统（PostgreSQL、SQLite、GDrive）、开发工具（Git、Sentry）、生产力工具（Slack、Google Maps），中间是标准化协议，双向数据流。

![幻灯片 p52（中文）](slides-zh/p52.jpg)
[英文原图 p52](slides/p52.jpg)

| 术语 | 含义 |
|---|---|
| MCP 宿主（host） | 你接入的 AI 应用，如 Claude 桌面版 |
| MCP 服务器（server） | 工具提供方：本地文件、数据库、远程服务 |
| MCP 客户端（client） | 宿主为每个服务器建的连接对象，负责握手、拿工具列表、调用并返回结果 |

图中 4 个客户端 = **4 条打开的连接**（不是 4 个用户）；客户端 3 和 4 都连到远程服务器 C。宿主不需要懂文件或数据库格式，**只要会说 MCP**，这是一层抽象。

### 6. tools/list 与 tools/call（p53–54）

![幻灯片 p53（中文）](slides-zh/p53.jpg)
[英文原图 p53](slides/p53.jpg)

**发现工具**：过去要训练模型去算哪个损失最低；现在直接问「你有哪些工具？」（`tools/list`）。服务器返回列表，每个工具有名称、描述和 JSON 输入 schema（`inputSchema`），模型根据描述判断要不要用。

![幻灯片 p54（中文）](slides-zh/p54.jpg)
[英文原图 p54](slides/p54.jpg)

**执行工具**：「用这些参数运行这个工具」（`tools/call`）。`name` 从列表里选一个工具，`arguments` 按它的 `inputSchema` 填写，结果是一个 `content` 数组，由宿主交还给 LLM（例：斯坦福当前 68°F，局部多云）。

老师：这些 JSON 不用手写。MCP 是协议，细节交给模型和库生成，我们只写高层的规格说明。

### 7. 例子：课程 LMS → MCP 工具（p55–56）

![幻灯片 p55（中文）](slides-zh/p55.jpg)
[英文原图 p55](slides/p55.jpg)

用 FastMCP 从课程 LMS 的 OpenAPI 描述自动生成 MCP 工具：

| REST 路由 | MCP 工具 |
|---|---|
| `GET /assignments` | `list_assignments` |
| `GET /submissions` | `get_submissions` |
| `POST /grade` | `post_grade` |

```python
mcp = FastMCP.from_openapi(openapi_spec=spec, client=api, name="Course MCP")
# → list_assignments, get_submissions, post_grade
```

问题来了：任何人都能建智能体来访问课程网站，而**提交成绩不该人人都能做**。

![幻灯片 p56（中文）](slides-zh/p56.jpg)
[英文原图 p56](slides/p56.jpg)

课程 MCP 服务器夹在智能体和 LMS REST API 中间：

| 方向 | 令牌 | 作用 |
|---|---|---|
| 入站（智能体 → 服务器） | `AGENT_TOKEN` | 检查智能体有没有权限调用（`StaticTokenVerifier`） |
| 出站（服务器 → LMS） | `LMS_TOKEN` | 服务器自己带令牌访问 LMS |

智能体**永远看不到** LMS 令牌，LMS 也看不到智能体的令牌，完全隔离；超出授权的操作会被访问控制拦下。老师：内容看起来多，其实只是一次协议上的变化，现在用得非常频繁，可以自己上手玩。

---

## 七、评估工具使用

（这一节课上只剩约 3 分钟，老师快速带过。）

### 1. BFCL：伯克利函数调用排行榜（p58–60）

![幻灯片 p58（中文）](slides-zh/p58.jpg)
[英文原图 p58](slides/p58.jpg)

2025 年 11 月快照前五：Claude-Opus-4-5（77.47）、Claude-Sonnet-4-5（73.24）、Gemini-3-Pro-Preview（72.51）、GLM-4.6（72.38）、Grok-4-1-fast-reasoning（69.57）。分项包括智能体类（网页搜索、记忆）、多轮、单轮（非实时 / 实时 AST）；成本差别很大（GLM-4.6 4.64 美元，Gemini-3-Pro-Preview 298.47 美元）。

![幻灯片 p59（中文）](slides-zh/p59.jpg)
[英文原图 p59](slides/p59.jpg)

| 方面 | 内容 |
|---|---|
| 评估方式 | 基于 AST 的离线评估（量化幻觉）；真正执行函数；对多步、多轮调用做基于状态的评估 |
| 数据集 | 来自真实用例；按不同分类体系整理；覆盖 Python、C++、Java、SQL 等 |
| 相关性 | 专门测试**不相关**：给出的函数都和问题无关时，模型要会回绝，而不是硬调一个 |

![幻灯片 p60（中文）](slides-zh/p60.jpg)
[英文原图 p60](slides/p60.jpg)

| 类型 | 用户 | 可用函数 | 期望输出 |
|---|---|---|---|
| 多个函数 | 2 + 3 是多少？ | `add`、`mult` | `add(a=2, b=3)` |
| 并行函数 | (2+3) 和 (4+5) 各是多少？ | `add` | `add(a=2, b=3), add(a=4, b=5)` |
| 相关性检测 | 2*3 是多少？ | `add` | 错误：请求是乘法，只有加法可用 |

### 2. ToolBench（p61–62）

![幻灯片 p61（中文）](slides-zh/p61.jpg)
[英文原图 p61](slides/p61.jpg)

![幻灯片 p62（中文）](slides-zh/p62.jpg)
[英文原图 p62](slides/p62.jpg)

从 RapidAPI 爬取 6000 多个真实 API（类别 → 工具 → API 三层），整理出用到它们的指令：单工具、同类别多工具、同合集多工具三种。用来衡量系统能否正确使用工具。

### 3. τ-bench 与 pass^k（p63–66）

![幻灯片 p63（中文）](slides-zh/p63.jpg)
[英文原图 p63](slides/p63.jpg)

τ-bench（Yao et al., 2024）引入**用户**这个角色：工具—智能体—用户交互。智能体的系统提示词是领域政策（如基本经济舱不能改签），用户由模型模拟。例：用户要改航班，智能体查到是基本经济舱不能改，但在 24 小时内可以取消再订，用户同意后调用 `cancel_reservation`。

![幻灯片 p64（中文）](slides-zh/p64.jpg)
[英文原图 p64](slides/p64.jpg)

| 指标 | 含义（n 次里成功 c 次） | 适用 |
|---|---|---|
| pass@k | 抽 k 次**至少一次**成功的概率 | 上节课的检索类任务 |
| **pass^k** | 抽 k 次**全部**成功的概率 | 多轮交互：要可靠和一致 |

老师的理由：用户用你的系统八次里成功一次，并不会满意；**只要试一次没成功，用户就会非常生气**。所以选指标要非常小心。

| | τ-retail（零售） | τ-airline（航空） |
|---|---|---|
| 数据库 | 500 用户、50 商品、1,000 订单 | 500 用户、300 航班、2,000 预订 |
| API 工具 | 7 写、8 非写 | 6 写、7 非写 |
| 任务数 | 115 | 50 |

![幻灯片 p65（中文）](slides-zh/p65.jpg)
[英文原图 p65](slides/p65.jpg)

- pass^1：gpt-4o 最好，零售 61.2、航空 35.2、平均 48.2。
- 函数调用（FC）普遍好于 ReAct 和 Act。
- k 变大时，pass@k 上升，**pass^k 下降**，两者趋势差别很大。

![幻灯片 p66（中文）](slides-zh/p66.jpg)
[英文原图 p66](slides/p66.jpg)

| 版本 | 时间 | 新增 |
|---|---|---|
| τ-bench | 2024-06 | 原版；零售、航空 |
| τ²-bench | 2025-06 | 双重控制：用户也能操作环境；电信 |
| 任务审计与修正 | 2026-02 | 修正 50 多个任务 |
| τ-knowledge | 2026-03 | 在约 700 篇文档的知识库上检索并应用政策；银行 |
| τ-voice | 2026-03 | 实时语音，全双工，含打断、口音、噪声 |

### 4. 失效模式（p67）

![幻灯片 p67（中文）](slides-zh/p67.jpg)
[英文原图 p67](slides/p67.jpg)

| 层面 | 失效 |
|---|---|
| 单次调用 | **选择**：选错工具，或不需要时用了工具；**参数**：编造字段、类型或单位错；**幻觉工具**：调用不存在的 API |
| 多步调用链 | **顺序**：跳过前置调用或顺序错；**恢复**：反复重试同一个失败调用，不知道退回 |
| 对话 | **政策**：在规则不允许的地方行动；**交互**：该问用户时自己假设；**不确定性**：这次过、重试就失败（pass^k） |

（课上没有讲到这一页。）

### 5. 本讲小结（p68）

![幻灯片 p68（中文）](slides-zh/p68.jpg)
[英文原图 p68](slides/p68.jpg)

---

## 问答精选

**Q：「迷失在中间」有什么直觉解释？**
A：注意力上，中间和靠前的信息是长距离依赖，更难处理；行为上是位置偏差，信息多时模型更关注最近读到的内容。

**Q：工具调用全是字符串，没有类型检查，语义怎么保证？**
A：这确实是工具使用的一大失败点：调用是模型生成的，可能是幻觉。标准接口（JSON schema、外层程序校验）是缓解办法。

**Q：模型能现场自己造工具吗？**
A：能，有研究证明；但新工具同样有幻觉等问题，也可能是背下了别人的工具。

**Q：Toolformer 依赖外部服务器执行，稳健吗？**
A：服务器挂了、格式错了，就拿不到或拿到错的结果，这是代价；所以纯学习的方法未必最好。

**Q：多跳调用为什么差？**
A：主要是搜索空间太大；训练数据里串联调用也少。

**Q：能用前沿模型的解题轨迹训练小模型吗？**
A：能，这是新一波的蒸馏（不是经典知识蒸馏）：用强模型的轨迹对小模型做 SFT。

## 要点提炼

1. **工具 = 外部程序的函数接口**：模型只生成函数名和参数这段文本，由外部执行。LLM 算不了、没见过、够不着的事交给工具；检索本身也是一种工具使用。
2. **Toolformer 的核心是损失过滤**：采样候选调用 → 真正执行 → 只保留让后续 token 损失下降超过阈值的调用（例子中有用性 = min(2.5, 2.1) − 0.8 = 1.3）。6B 模型用了工具能胜过 175B 的 GPT-3。
3. **扩展到大量工具靠合成数据**：ToolLLM 让 ChatGPT 生成指令和解题轨迹（1.6 万 API），Gorilla 用 GPT-4 self-instruct（1.6 千 API）加检索感知训练；多跳调用仍是难点。
4. **用 AST 子树匹配量化幻觉**：匹配上是合法调用，匹配不上就是编造的 API。BFCL 沿用了这个思路。
5. **标准接口把「改模型」变成「改描述」**：REST 给人读，函数调用给模型读 JSON schema，MCP 用 tools/list 和 tools/call 在运行时发现和调用，写一次到处复用；MCP 服务器还能做入站 / 出站鉴权隔离。
6. **评估多轮交互要看 pass^k**：用户只要失败一次就会生气；k 变大时 pass^k 下降、pass@k 上升，选错指标会得出相反结论。

## 转录稿勘误（对照幻灯片）

本讲转录稿是平台自动字幕，以下是有代表性的错误；完整规则在 Obsidian 素材条目的勘误表里（转录稿不入库）。

| 转录稿 | 应为 |
|---|---|
| reg / rag / REGGIE / reggae / ray | RAG |
| B 卷问答 GPT 减三 turbo | 闭卷问答，GPT-3.5 Turbo |
| new ries；new rips | NeurIPS |
| cloud2.1；cloud 桌面版 | Claude 2.1；Claude 桌面版 |
| YGCHOI 教授；O 一 | Yejin Choi 教授；o1-mini |
| 乘法粒子 17423×3892 | 乘法例子 17423×892（幻灯片 p20） |
| 1 万 4000 名参与者；400÷1000 400 等于 29 | 1400 名参与者；400÷1400 = 0.29 |
| two former / to former | Toolformer |
| to come pom p t；to come on bt | ToolkenGPT |
| 一跳是 0.70.5 | 一跳是 0.73、0.55 |
| too well；图拉姆；托拉玛；TUBENCH | ToolLLM；ToolLLaMA；ToolBench |
| 拆 GBT；CHEGPT；charge bt | ChatGPT |
| 小魔仙；前两波钱；训练机；争流；jeff inter | 小模型；前沿模型；训练集；蒸馏；Geoffrey Hinton |
| guerrilla；JPP 减四；指数匹配 | Gorilla；GPT-4；子树匹配 |
| JASON 格玛；4K 码；SK 码；U2L | JSON schema；schema；schema；URL |
| mc p host；tooth list；TOSC；fast m cp | MCP host；tools/list；tools/call；FastMCP |
| 淘检 bench；淘平方减 bench；帕西奇 | τ-bench；τ²-bench；pass@k |
| 郭麒麟怎么做就拿些新工具新疆也没见过 | 〔转录不清〕 |
