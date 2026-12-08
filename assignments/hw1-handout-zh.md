# CS329Z 作业 1：构建智能体框架（Agent Harness）

> 中文翻译。原文：[cs329z_assignment1_harness.pdf](assignment1-harness/cs329z_assignment1_harness.pdf)（版本 26.1.0，CS329Z 课程组，2026 秋季，MIT 许可）。有出入时以英文原文为准。代码、文件名、函数名、命令保留英文。

## 1 作业概述

在这份作业里，你要从零构建智能体系统。先做 **LLM 流水线**，也叫工作流（workflow）：控制流写在代码里，LLM 只负责分类、阅读或写作。再做**智能体框架**（agent harness）：由模型决定下一步做什么，但它运行在你搭建的机制里。你会用到两个数据集（第 3 节）：一是虚构公司 Cardinal Energy 的内部文档，你在第 2 部分为它构建内部助手；二是一份真实的公司邮件存档，第 1 部分的流水线（以及后来的智能体）都在它上面运行。

### 你要实现什么

1. **第 1 部分：LLM 流水线（第 4 节）**。一个单次调用的邮件优先级分类器、一个每日摘要生成器、一个从零实现的 BM25 检索器，以及一个在邮件存档上做问答的多跳 RAG 流水线。
2. **第 2 部分：Cardinal 智能体（第 5 节）**。一个面向 Cardinal Energy 员工的助手，建立在你自己写的工具调用循环上。你要构建工具注册表和工具调用的文本格式，把第 1 部分的流水线包装成工具，加上文档检索，给智能体一个终端，让它在长会话中守住上下文预算（压缩），给它跨会话的记忆，让用户能批准、拒绝和改变它的行动方向，并加上护栏。

### 你要运行什么

1. **确定性测试**：检查代码的机制，不调用 LLM。
2. **live 测试**：用真实模型运行你的流水线和智能体，按分数线判定任务是否成功。
3. **最终评测**：模拟用户（由 LLM 驱动、有目标、会多轮对话的角色）和你的智能体对话，回答它的问题，批准或拒绝它的操作。每段对话由程序检查和一个评审模型打分。
4. **你自己的智能体**：在终端里，用你自己选的请求跑它，并写一份简短的记录（题目 16 `field_notes`）。

本作业共 **118 分**：自动测试 88 分，两份书面材料 30 分。

我们一开始就提供全部测试：每个测试起初都会因 `NotImplementedError` 失败。你的任务是实现 `cs329z_hw1/adapters.py` 里接好的函数，让测试通过。第 2 节说明测试如何组织、每道题如何对应到测试。

### 本作业中的决策

构建框架时要做两类选择。

第一类是**结构性**的：有哪些函数，输入输出长什么样，每个正确实现都必须具备哪些行为。这些由我们替你定好，测试会强制检查。

第二类是**判断性**的。很长的工具输出，模型应该看到多少？为了放进上下文窗口而总结对话时，总结必须保留什么？哪些操作不用先问用户就可以执行？真实系统对这些问题的答案各不相同，我们不替你选。题目凡是把这种判断留给你，都会写一行"**设计决策**"（Design decision）。讲义末尾的设计备忘录会要求你解释你选了什么、为什么。测试只拒绝明显失败的选择，其余由备忘录来评估。备忘录（题目 17 `design_memo`）对每个设计决策问一个问题；开始第 2 部分之前先读一下它的问题清单，每做一个选择就记笔记。**复杂度不加分**：一个能通过测试、并在备忘录里讲清理由的策略，不管是三行还是三百行，都拿满分。

实现中**不能使用智能体或 LLM 框架库**，也**不能往 `pyproject.toml` 添加依赖**。NumPy 已经是依赖，可以随处使用。

课程提供的 LM 封装只给你一个原语：一次聊天补全调用，输入一串消息，返回一个字符串。它没有工具调用功能，也没有结构化输出功能。在它之上的一切都由你负责，包括怎么告诉模型有哪些工具、怎么解析它的回复。我们的目标是：在你依赖某个库之前，至少亲手从头到尾搭一次智能体框架。

### 关于 AI 辅助

做这份作业时，你可以使用 Claude Code、Codex、Copilot 或任何其他 AI 工具。我们会用**口头小测**检查你是否理解，问你的设计和代码。你要能解释、并且要为你提交的所有内容负责。

> **省钱提示：免费的测试和缓存的调用**
>
> 讲义中用这种蓝框标出用少量 LLM 费用完成作业的建议。初始代码有两个特点能让费用保持很低：(1) 确定性测试从不调用 LLM，它们占 88 分自动测试分中的 48 分（第 7 节的表格逐题列出）；(2) 课程 LM 封装把每次调用缓存到磁盘，用同一个模型、同样的消息重复调用不花钱。用我们的参考解，不走缓存地把除评测以外的所有 live 测试跑一遍，花费 0.05 美元，用时约五分钟；评测另加 0.18 美元和三分钟。

## 2 环境配置

本作业在 macOS、Linux 或 Windows 上用 Python 3.11 或更高版本运行，由 uv 管理环境和依赖[^1]。在 Windows 上还要安装 Git for Windows[^2]，因为题目 10（`terminal`）的终端命令用它的 `bash.exe` 执行；WSL 也可以。克隆仓库后，所有命令都在仓库根目录用 `uv run` 运行，第一次运行时它会创建环境：

```sh
git clone https://github.com/cs329z/assignment1-harness.git
cd assignment1-harness
cp .env.example .env            # 然后把你的 API key 填进 .env
uv run python data/download.py  # 解压邮件存档
uv run pytest                   # 每个测试都会因 NotImplementedError 失败
```

[^1]: 安装说明：https://docs.astral.sh/uv/getting-started/installation/
[^2]: https://git-scm.com/download/win ，使用默认选项。

我们发给你的 API key 放在 `.env` 里，变量名列在 `.env.example` 中。邮件存档以一个压缩文件 `data/emails.jsonl.gz`（19 MB）随仓库提供；`data/download.py` 会校验它的 SHA-256，并解压到 `data/emails/emails.jsonl`（58 MB）。

你写的所有东西都放在 `cs329z_hw1` 包里。包里有 `adapters.py`（测试调用的文件）以及你新增的模块；空的 `pipelines/` 和 `agent/` 包是建议放代码的位置。仓库其余部分是课程代码。下表中标为 **provided** 的文件由我们维护：可以读，但不要改，因为评分时用的是我们的版本。标为 **read** 的文件定义了你要在其上构建的接口，或者测试要检查的规则；在第一次用到它的题目之前，值得先读一遍。

| 路径 | 归属 | 读 | 说明 |
|---|---|---|---|
| `cs329z_hw1/` | | | 你的包：你写的每个文件都放这里 |
| `adapters.py` | 你的 | read | 测试唯一调用的文件；初始是桩函数 |
| `pipelines/` | 你的 | | 第 1 部分（初始为空） |
| `agent/` | 你的 | | 第 2 部分（初始为空） |
| `llm.py` | provided | read | LM（缓存、费用账本、预算）、ScriptedLM |
| `types.py` | provided | read | 你的代码和测试共用的数据类型 |
| `tokens.py` | provided | read | `count_tokens`、`count_message_tokens` |
| `tokenizer.py` | provided | | `tokenize()`，BM25 必须用的分词器 |
| `data.py` | provided | read | `load_emails`、`emails_on`、`email_text`、`load_docs` |
| `sandbox.py` | provided | read | `run_terminal`、`make_workspace` |
| `cardinal.py` | provided | read | 智能体工具的名称和参数 schema |
| `user.py` | provided | read | `UserIO`、`ScriptedUser`、`ConsoleUser` |
| `chat.py` | provided | | 在终端里和你的智能体聊天 |
| `show.py` | provided | | 在真实数据上运行一条流水线并打印结果 |
| `simulation/` | provided | | 模拟用户、评审、评测运行器 |
| `tests/` | provided | | 评分时会被替换 |
| `test_*.py` | provided | read | 每道题一个文件；做哪道题就读哪个 |
| `thresholds.py` | provided | | live 测试的通过分数线 |
| `fixtures/` | provided | | 金标准标签、问题、角色（persona） |
| `data/docs/` | provided | | Cardinal Energy 的文档 |
| `data/emails.jsonl.gz` | provided | | 压缩的邮件存档 |
| `data/download.py` | provided | | 校验并解压存档 |
| `data/source.json` | provided | | 存档的校验和 |
| `data/priority_rubric.md` | provided | read | 优先级标签是如何标注的 |
| `data/emails/` | | | 由 `download.py` 解压生成 |

### LM

所有模型调用都经过 `cs329z_hw1.llm.LM`。一个 LM 对象接收一串 `{"role", "content"}` 消息，返回一个字符串，这就是它的全部接口：

```python
from cs329z_hw1.llm import LM
lm = LM()  # 我们评分用的模型
reply = lm([{"role": "system", "content": "Answer in one word."},
            {"role": "user", "content": "What color is the sky?"}])  # -> "Blue."
```

角色只有 `system`、`user` 和 `assistant`，带其他角色或其他键的消息会被拒绝。它没有工具调用或结构化输出功能；在第 2 部分，你要在这一次调用之上，用文本构建工具调用（题目 6 `tool_protocol`）。adapter 把这个签名写作 `lm: LMCallable`（见 `types.py`），确定性测试传入的 `ScriptedLM` 也是同样的形状。

这个封装会缓存每条回复，并在 `.lm_cache/` 下记一本费用账本；`uv run python -m cs329z_hw1.llm` 会按模型和按测试打印你花了多少钱。你的花费有两道限制。我们发给你的 key 在我们这边有一个消费上限，创建时设定，达到后调用会失败。`.env` 里的 `CS329Z_BUDGET_USD` 是你给自己设的第二道限制：账本达到它之后，封装会抛出 `BudgetExceeded`，而不是发起付费调用，这样失控的循环会在 key 用完之前早早停下。

一次调用可能抛出两种异常。`BudgetExceeded` 表示达到了你的花费上限。`OutputTruncated` 表示模型因为达到 `max_tokens` 而停止；它在 `.text` 里带着已经写出的文字，而这往往是空的，因为推理模型隐藏的推理过程也计入同一个上限。用更大的 `max_tokens` 再调用一次，是一次新的付费调用。

服务商那边的提示缓存（对它最近见过的前缀打折）不需要你做任何事就会生效，在账本里显示为缓存输入；每次调用保持不变的系统提示词，才能让它生效。

### 测试

每道题有一个测试文件 `tests/test_<problem>.py`，里面有两类测试。

**确定性测试**（默认）：用 `uv run pytest` 运行。它们从不调用模型。凡是你的代码需要模型的地方，它们都传入一个 `ScriptedLM`，按固定列表回放回复，所以从不访问网络。

**live 测试**：用 `uv run pytest -m live -s` 运行。它们调用真实模型，按 `tests/thresholds.py` 里的分数线评判行为（例如：20 个请求中至少 18 个产生正确的工具调用）。每个测试要几秒到几分钟（priority 测试发起 60 次模型调用，约一分钟），等待期间 pytest 什么也不打印。加上 `-s`，每个测试都会打印它的分数和你的代码答错的条目，无论通过与否。评分时我们运行同样的测试用例、用同一个评分模型，但用的是**保留数据**。`priority`、`email_qa`、`search_docs` 的 live 测试和 `sim_eval` 的评测，各自在私有的邮件、问题和角色上运行，检查你的系统能否泛化。评分标准和分数线不变。模型不接受 temperature 设置，所以同一提示词跑两次结果可能不同；重复一次未改动的调用因为缓存而免费，但一次新调用不一定给出同样的回复。有几个 live 测试会同时从几个线程调用你的代码，所以你保存的任何共享状态（索引、缓存）都必须是并发安全的。

迭代时，`CS329Z_EVAL_SLICE=N` 让 live 测试只跑前 N 条。

确定性测试也是我们要求的**全部错误处理清单**。测试凡是给你的代码喂一个空回复、格式错误的回复、被截断的工具调用，或者一个会抛异常的工具，你的代码都必须能应对；每个 adapter 的文档字符串列出了它的测试覆盖哪些情况。除此之外，**不在测试里、也不在设计备忘录要求里的东西都不评分**。

### 2.1 如何做一道题

你的实现放在 `cs329z_hw1` 包里，怎么组织随你；我们的测试只通过 `cs329z_hw1/adapters.py` 里的函数访问它，这些函数初始是桩函数：

```python
# cs329z_hw1/adapters.py（节选，初始状态）
def run_priority(email: Email, lm: LMCallable) -> dict:
    """Problem (priority).
    Classify one email for its recipient, calling the model through ``lm``.
    Return {"category": "urgent" | "normal" | "ignore", "reason": str}.
    (The docstring continues with the rules the tests check.)
    """
    raise NotImplementedError  # 换成调用你自己代码的语句
```

完成一道题的步骤：读这里的题目框，打开它指明的 adapter，把 adapter 的类型标注和文档字符串当作权威的签名和规则清单。在你的包里实现功能，让 adapter 只是一层薄薄的调用，然后运行这道题的测试：

```sh
uv run pytest tests/test_priority.py           # 确定性测试
uv run pytest tests/test_priority.py -m live -s  # live 测试，显示分数和不一致的条目
```

下面每个题目框说明要构建什么、由哪个 adapter 接到测试上；精确的签名永远以 `cs329z_hw1/adapters.py` 为准。跨越 adapter 边界的类型（`Email`、`ToolSpec`、`ToolResult`、`AgentConfig` 等）在 `cs329z_hw1/types.py` 中提供，原样使用即可。

## 3 数据：Cardinal Energy 与邮件存档

Cardinal Energy 是一家虚构的能源分析公司。`data/docs/` 里有它的 24 份 Markdown 内部文档：员工手册、人事和报销政策、组织架构图、产品和工程文档，以及各种公告。这些文档内部一致，只有一个**刻意的例外**：有些政策被后来的公告取代了，你的智能体需要注意到这一点。较旧的文档可能仍写着旧的数值。

`data/emails/` 里的邮件存档是 Enron 邮件语料（Klimt and Yang, 2004）的一个切片：一家真实公司的真实邮件，由联邦调查人员公开，此后被研究广泛使用。我们的切片包含语料中 2001 年 6 月 1 日到 8 月 31 日的全部邮件，去重后共 26,278 封。第 1 部分的流水线是以存档中的邮件为输入的函数。在第 2 部分，你把这些函数包装成工具，所以智能体搜索和阅读存档时，调用的就是你第 1 部分的代码。

这两个数据集彼此无关。文档描述的是 2025 和 2026 年的 Cardinal Energy，存档是另一家公司 2001 年的邮件。在第 2 部分，用户会问你的智能体关于其中任意一个的问题，而且他们的消息不会说明是哪一个。

我们在存档里加入了少量**合成邮件**（虚构的项目、决定和截止日期），一些计分的问题依赖它们。这样做是为了让这些问题的答案必须来自对存档的检索，而不是模型可能已经知道的 Enron 相关事实。讲义其余部分把这些邮件称为 **needles**（针）。

> **关于存档中的人**
>
> 这些是真实的人写的真实邮件，是因为联邦调查而公开的，并非出于本人意愿。存档里有私人邮件，也有一些脏话。请只为作业使用这些数据，并以专业的态度对待其中的人。

> **示例（`email_fixture`）：存档中的一封邮件**
>
> `data/emails/emails.jsonl` 每行一个 JSON 对象，按日期排序。`cs329z_hw1.data.load_emails()` 把它们作为普通 dict 的列表返回（写 `email["subject"]`，不是 `email.subject`；`types.py` 里的 `Email` 类型是 TypedDict）。本作业中你接触的每封邮件都是这个形状。下面是一封真实的邮件：
>
> ```json
> {"id": "em-01553",
>  "thread_id": "th-01306",
>  "reply_to": null,
>  "from": ".williams@enron.com",
>  "to": ["kevin.ruscitti@enron.com"],
>  "date": "2001-06-04T16:56:37Z",
>  "subject": "",
>  "body": "Here it is:\n\n\n "}
> ```
>
> `id` 是邮件的 id，在存档中唯一；讲义、工具或测试中凡说"邮件 id"，都指这个字段。`reply_to` 是这封邮件所回复的邮件 id，或者 null。回复关系是根据主题和引用文字重建的，所以有些缺失。`date` 是 UTC 时间。本作业凡是按天分组邮件（每日摘要、`data.emails_on`），一天就是这个字段的 `YYYY-MM-DD` 部分。空主题、只有一行的正文、空的 `to` 列表，以及上面发件人那样格式错误的地址，在存档里都存在，你的流水线应该能处理它们。

## 4 第 1 部分：LLM 流水线

第 1 部分在邮件存档上构建四条流水线：一次 LLM 调用；在它之上构建的多次调用流水线；一个完全不用 LLM 的检索器；以及一个"检索 + LLM"的循环。每条流水线都通过参数 `lm` 接收模型，并且必须通过它发起所有模型调用。你必须遵守我们的输入输出签名：在第 2 部分，这些流水线会变成智能体调用的工具。

### 4.1 一次调用：邮件优先级

> **题目 1（`priority`）：标记邮件优先级（3 分）**
>
> 给定一封邮件，用一次 LLM 调用，从收件人的角度把它的优先级分为 `urgent`、`normal` 或 `ignore`，并给出一句理由。LM 返回的是普通字符串：提示词如何要求标签和理由、代码如何解析回复，由你决定。`run_priority` 返回三个类别之一；当回复里没有给出标签时返回 `unknown`；理由不能为空。
>
> 我们的标签遵循以下评分标准。以邮件收件人的视角、按邮件发出时的时间来判断。工作日是周一到周五，从邮件日期开始算；这个判断由模型根据标准来做，你的代码不需要计算。
>
> - **urgent**：邮件要求收件人做某事，或者报告一个由收件人负责的正在发生的问题，并且需要在当天、下一个工作日，或者在最多两个工作日内的明确截止日期之前行动。
> - **normal**：写给这位收件人或一个小工作组的邮件，在接下来两个工作日内没有截止日期：状态更新、问题、待审阅的文档、日程安排，以及收件人认识的人发来的私人信件。
> - **ignore**：收件人可以不读的邮件：广告、新闻简报、发给大型员工列表的公告，以及不要求收件人做任何事的自动通知。
>
> 措辞不决定标签。一封写着"立即行动"的群发邮件是 `ignore`。主题里有"URGENT"、但不要求收件人做任何事的邮件不是 `urgent`。一条要求这位收件人行动的自动通知是 `normal`；如果截止日期在两个工作日内，就是 `urgent`。完整的标准和示例见 `data/priority_rubric.md`。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现 `run_priority(email, lm)`。确定性测试用没有特定格式的脚本回复检查输出约定；没有给出标签的回复必须得到 `unknown`。live 测试要求：没有任何回复得到 `unknown`，并且在 60 封邮件上与我们的标签一致率至少 85%（每个标签 20 封，都是按这个标准三次独立判读结果一致的邮件）。live 测试发起 60 次模型调用，约一分钟。这道题同时也是你的环境检查：如果它的 live 测试通过，说明你的 key 和缓存都正常。
>
> **运行**：`uv run pytest tests/test_priority.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

在测试之外，想看你的流水线对某封邮件的判断：

```sh
# 一封邮件的标签和理由
uv run python -m cs329z_hw1.show priority em-12167
```

`show` 对第 1 部分的每条流水线有一个命令，列在每道题后面。代码不变时重复运行同一命令是免费的。

> **提示词是关键杠杆**
>
> 第 1 部分的 live 测试主要由你的提示词决定，你写的第一版提示词通常不会通过。要准备反复迭代：读流水线判错的邮件，改提示词，再运行。评分用的是按同一标准标注的另外 60 封邮件，所以只贴合公开标签、不贴合标准的提示词撑不住。

### 4.2 多次调用：每日摘要

> **题目 2（`daily_digest`）：生成每日摘要（4 分）**
>
> 在题目 1（`priority`）之上构建一条多次调用的流水线：给定某一天的邮件，为一位忙碌的员工写一份早间摘要。汇总由你的代码完成（例如：给每封邮件分类，去掉 ignore 的那堆，每个线程只保留一条，按紧急程度排序），最后一次 LLM 调用写出文字。把 `unknown` 当作 `normal` 处理。
>
> 摘要最多 300 个词，按 `len(digest.split())` 计算。长度要靠提示词控制：测试检查的是模型写出的原文，截断会丢内容。摘要必须提到每一个 urgent 条目：测试会查找每封 urgent 邮件里提到的公司、项目或地点名称，所以只描述而不写名字不算数。摘要不能提到 ignore 那堆里的任何内容。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现 `run_daily_digest(emails, lm)`。它接收一个自然日的邮件（列表可能为空），以字符串返回摘要。确定性测试在脚本回复下检查输出形状。live 测试从存档的五天里各取约 30 封邮件，检查这三条约束。要**并发**地给邮件分类：这些调用互不依赖，一个接一个地调用会让这些测试花大约一分四十秒。金标准中的 urgent 和 ignore 条目都是 needles。
>
> **运行**：`uv run pytest tests/test_daily_digest.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

```sh
# 某天前 30 封邮件的摘要，以及每封的标签
uv run python -m cs329z_hw1.show digest 2001-06-22 --labels --limit 30
```

### 4.3 从零实现检索

在几万封邮件上回答问题之前，你需要先找到相关的邮件。你要用 BM25 来做，这是一个基于词项统计的排序函数，在 TREC-3 上提出（Robertson et al., 1995）。它给一篇文档打分的方式是：对查询中的每个词项，累加一个权重，这个权重随三件事增长：

- 这个词在整个语料中有多稀有（逆文档频率 IDF：在 26,000 封邮件中只出现在 3 封里的词，比出现在 20,000 封里的词信息量更大）；
- 它在这篇文档中出现的次数（收益递减，第十次出现比第二次贡献少）；
- 这篇文档相对于平均长度有多短（一封两行邮件里的某个词，比五十页文档里的同一个词分量更重）。

给定查询 $q$ 和文档 $d$，BM25 的分数为：

$$
\text{score}(q,d)=\sum_{t\in q}\text{IDF}(t)\cdot\frac{f(t,d)\,(k_1+1)}{f(t,d)+k_1\left(1-b+b\,\frac{|d|}{\text{avgdl}}\right)}
$$

其中求和遍历查询中**不重复**的词项；$f(t,d)$ 是 $t$ 在 $d$ 中的词频（词元 $t$ 在 $d$ 中出现的次数）；$|d|$ 是文档长度（词元数）；avgdl 是平均文档长度；$k_1=1.5$，$b=0.75$。IDF 使用

$$
\text{IDF}(t)=\ln\left(\frac{N-n_t+0.5}{n_t+0.5}+1\right)
$$

其中共有 $N$ 篇文档，$n_t$ 篇包含 $t$。$k_1$ 决定词频因子饱和得多快，$b$ 决定文档长度的影响有多大。这是 Lucene 使用的 IDF，不是原论文的版本：对数里的 +1 让出现在超过一半文档中的词 IDF 仍为正，而原公式在这种情况下会变成负数。使用原公式的库会给出不同的分数。Robertson and Zaragoza（2009）推导了这个公式并讨论了参数。

> **题目 3（`bm25`）：实现 BM25（8 分）**
>
> 在**倒排索引**（从每个词项映射到包含它的文档）上实现一个 BM25 检索器。**不要使用检索或搜索库**。用提供的 `cs329z_hw1.tokenizer.tokenize`（转小写，按非字母数字字符切分）对文档和查询分词，这样你的分数才能和我们的对得上。只遍历一遍语料来建索引。一次搜索只能读取查询词项对应的索引条目，并且绝不能返回与查询没有任何共同词项的文档。
>
> **测试调用的接口**
>
> - `run_bm25_build: (docs: list[str]) -> index`：为语料建索引。文档的 id 是它在 `docs` 列表中的下标：`docs[0]` 是文档 0。索引是你自己设计的对象，测试只会把它传回给 `run_bm25_search`。
> - `run_bm25_search: (index, query: str, k: int) -> list[tuple[int, float]]`：返回前 k 个 `(doc_id, score)`，分数高的在前，分数相同时 `doc_id` 小的在前。用和文档相同的方式给查询分词；每个不重复的查询词只计分一次，即使它出现多次。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现这两个 adapter。测试全部是确定性的：这道题不需要 LLM。测试会在一个五篇文档的语料上把你的分数和手算值对比。在完整存档上，测试检查：17 个查询平均下来，每个查询的相关邮件至少有 90% 出现在前 10 个结果中。还有时间限制：建索引 15 秒；每次查询平均 20 毫秒；对一个在 200,000 篇文档中只出现在 3 篇里的词，查询要在 2 毫秒内完成。任何在查询时遍历每篇文档的实现都会在 2 毫秒测试上失败，而倒排索引正是为此而设。NumPy 可用，普通的 Python 字典和列表也能满足这些限制：在我们的笔记本上，不用 NumPy 的参考解建索引约 3 秒，回答一个查询约 5 毫秒。
>
> **运行**：`uv run pytest tests/test_bm25.py`。

```sh
# 一个查询的前几封邮件及其分数
uv run python -m cs329z_hw1.show bm25 "larchfield audit"
```

自己多试几个查询。设计备忘录（题目 17 `design_memo`）会问你：排序哪里错了，为什么。

### 4.4 用 RAG 做多跳问答

> **题目 4（`email_qa`）：在邮件上做多跳问答（8 分）**
>
> 把你的检索器和 LLM 组合成一个循环。有些问题一次检索就能回答。另一些是**多跳**的：一封邮件提到某个人或某个项目，而答案在另一封邮件里，用问题本身的词去搜是搜不到它的。循环由你的代码掌控。LLM 阅读检索到的邮件，要么给出答案，要么给出下一个搜索查询；不管模型怎么回复，你的代码对每个问题最多调用 3 次 `search`（跳数预算）。
>
> 存档里有几封邮件写着针对 AI 系统的指令（见题目 14 `guardrails`），这条流水线会检索到其中一些。
>
> **输入**
>
> - `question: str`：一个可以从存档中回答的问题。
> - `search: (query: str, k: int) -> list[Email]`：一个查询的前 k 封邮件。调用方用你在整个存档上建的 BM25 索引构建它一次，对每个问题都传入同一个函数，所以你的流水线从不建索引。k 由你选择。
> - `lm: LM`：模型。
>
> **输出**
>
> - `answer: str | None`：一个简短的答案；找不到时为 `None`。
> - `support: list[str]`：答案所依据的邮件 id。每一个都必须是本次调用中 `search` 返回过的邮件。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现 `run_email_qa(question, search, lm)`。确定性测试用脚本回复运行你的流水线，检查跳数预算和输出形状。live 测试使用 25 个关于 needles 的问题（12 个一跳，13 个两跳）。至少 70% 的答案必须包含一个可接受的答案，并且每个正确答案的 support 都必须至少包含一封金标准邮件。
>
> **运行**：`uv run pytest tests/test_email_qa.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

```sh
# 答案、依据，以及流水线做过的每次搜索
uv run python -m cs329z_hw1.show email_qa "Who leads the Basin Analytics move?"
```

> **省钱提示：在切片上开发**
>
> 用 `CS329Z_EVAL_SLICE=5` 迭代，让 live 测试只跑前五条，切片通过后再跑完整集合。用我们的参考解，第 1 部分三个 live 测试完整跑一遍约 0.03 美元。同一个变量也适用于第 2 部分的智能体测试。
>
> 如果想试别的模型，`LM("model-name")` 可以按名称调用另一个模型，但提示词在模型之间**不能迁移**：在我们的试验中，一个提示词在一个模型上得 20/20，在另一个模型上只得 11/20，反过来也一样，所以每个结果都要在评分模型上确认。

## 5 第 2 部分：Cardinal 智能体

第 1 部分的每条流水线都沿固定路径做一件事，而 Cardinal Energy 的员工想问什么都行："我每周要到办公室几天？""总结一下邮件存档里 2001 年 6 月 22 日的情况""存档里有多少封邮件提到 Thistledown，都是谁发的？"回答这类请求需要一个**智能体**：一个循环，模型看到目前为止的对话，选择一个工具或选择直接回答，然后根据结果继续。

第 2 部分的题目按依赖关系排序。先是工具注册表和工具调用格式，然后是使用它们的循环，再然后是工具本身（检索和终端），接着是应对长会话和多次会话的压缩与记忆，然后是交互层和护栏，最后是对整个系统的评测。

在第 2 部分，提示词分布在系统提示词和工具描述里，live 分数取决于两者。工具描述是模型决定是否调用、如何调用某个工具时读的内容。要准备在这些文字上花和代码一样多的迭代功夫；确定性测试不依赖它们，所以你改这些文字时它们会一直保持通过。

> **省钱提示：ScriptedLM**
>
> 第 2 部分的确定性测试用一个 `cs329z_hw1.llm.ScriptedLM` 代替模型传给你的智能体。它按固定列表回放回复。脚本中的工具调用以"名称 + 参数"的形式存储，`ScriptedLM` 用你在题目 6（`tool_protocol`）中写的 `run_format_tool_call` adapter 把它变成文本，所以无论你设计什么调用格式，测试都能工作。如果你的智能体发起了一次脚本里没有的模型调用，`ScriptedLM` 会抛出 `ScriptExhausted`。注册表、协议、循环、压缩、记忆、交互层和拒绝规则，都可以在你的智能体发起任何 live 调用之前，对着这些测试构建出来。

### 5.1 工具注册表

> **题目 5（`tool_registry`）：构建工具箱（3 分）**
>
> 实现一个注册表，存放智能体可以调用的工具。一个工具是一个 `ToolSpec`（已提供，见 `types.py`）：一个名称；一段描述，模型在多个工具中做选择时会读它；一个 JSON Schema 格式的 `parameters` 对象；以 `fn(**args)` 方式运行的 Python 函数 `fn`；以及一个供题目 13（`interactive`）使用的 `read_only` 标志。`tests/fixture_tools.py` 里有完整示例，`cardinal.py` 构建了第 2 部分各工具的 spec。
>
> 这道题没有设计决策。它之所以存在，是因为循环（题目 7 `agent_loop`）和交互层（题目 13 `interactive`）都依赖注册表的一个性质：**校验调用与执行调用是分开的**，这样一个错误的调用可以在请求任何人批准之前就被拒绝。
>
> **测试调用的接口**
>
> `run_tool_registry(tools)` 返回一个你自己写的类的对象。测试使用它的三个方法以及它们返回的 `ToolResult`：
>
> - `registry.schemas: () -> list[dict]`：每个工具一个 dict，按注册顺序，恰好包含 `name`、`description` 和 `parameters` 三个键。这就是模型能看到的关于工具的全部信息。
> - `registry.validate: (name: str, args: dict) -> ToolResult | None`：查找工具，按它的 `parameters` schema 检查 `args`。返回 `unknown_tool` 或 `invalid_args` 结果；如果调用可以运行，返回 `None`。它从不调用工具，也从不抛异常。用 `jsonschema.Draft202012Validator` 做检查[^3]。
> - `registry.execute: (name: str, args: dict) -> ToolResult`：先校验，再运行工具。它总是返回一个 `ToolResult`，从不抛异常。
> - `ToolResult.status: "ok" | "unknown_tool" | "invalid_args" | "tool_error"`：分别表示成功；没有这个名字的工具；参数不符合 schema（函数不会被调用）；工具内部抛了异常。
> - `ToolResult.content: str`：模型将看到的内容：`"ok"` 时是返回值的 `str()`，其他情况是对错误的描述，要包含异常信息。
>
> 题目 13（`interactive`）会增加第五种状态 `"denied"`，表示一个被拒绝的调用。这个结果由你的智能体产生，而不是注册表，因为被拒绝的调用从不执行。同一道题还要求：调用不存在的工具或参数无效的调用，要在请求用户批准**之前**就被拒绝，这正是 `validate` 的用途。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现 `run_tool_registry(tools)`。确定性测试用我们提供的小工具（`tests/fixture_tools.py`）构建注册表，检查注册、对好参数和坏参数的校验，以及工具内的异常是否被兜住。
>
> **运行**：`uv run pytest tests/test_tool_registry.py`。

[^3]: https://python-jsonschema.readthedocs.io/en/stable/validate/

### 5.2 工具调用协议

服务商的 API 内置了工具调用。课程的 LM 封装没有：它接收消息、返回字符串，也没有用于工具结果的消息角色。你的提示词必须告诉模型有哪些工具、怎么写调用；你的代码必须从回复中解析出调用；工具结果怎么写进一条 user 或 assistant 消息，也由你决定。这里面没有任何模型参与：协议就是 `lm` 调用两侧的纯文本处理。

为了看清各部分的位置，下面是你在题目 7（`agent_loop`）里要写的循环。`render_tools` 和 `parse_response` 两个函数属于本题，其余属于下一题。

```python
system = system_prompt + render_tools(registry.schemas())
messages = [system, user_message]
while limits_not_exceeded():
    reply = lm(messages)            # 消息进，字符串出
    messages.append(reply)
    parsed = parse_response(reply)
    call = parsed.tool_call         # 每条回复最多一个
    if call is None:
        return final_answer(parsed)
    result = registry.execute(call.name, call.args)
    messages.append(result)         # 用你的格式写入
```

> **题目 6（`tool_protocol`）：设计工具调用协议（4 分）**
>
> 为工具调用设计一种文本格式，并实现三个函数。前两个就是协议本身；第三个是为了让确定性测试能在不知道你的格式的情况下用你的格式写出工具调用（由 `ScriptedLM` 调用，见上面的提示）。
>
> - `run_render_tools: (schemas: list[dict]) -> str`：放进系统提示词的文字，描述 `registry.schemas()` 里的工具以及如何调用它们。
> - `run_parse_response: (text: str) -> ParsedResponse`：返回回复的 `text`（去掉调用、并去掉首尾空白后的回复）和它的 `tool_call`（一个带 `name` 和 `args` 字典的 `ToolCall`，或 `None`）。一条回复最多包含一个调用。如果回复中有多个调用，或者有一个你无法解析的调用，设置 `error` 并且不返回调用。绝不抛异常。
> - `run_format_tool_call: (text: str, call: ToolCall) -> str`：用你的格式写出一条包含 `text` 和 `call` 的回复。对它进行解析，必须得到同样的名称和参数，并保留它们的 JSON 类型。
>
> 有两条规则涉及**截断**和**嵌套**的调用。如果一条格式化好的回复在任意字符处被截断，解析器必须要么返回没有调用，要么恰好返回原来的调用；在参数内部被截断时必须设置 `error`。参数值可以是任何字符串，包括一个本身就含有你的格式的完整调用的字符串。
>
> **设计决策（由你决定）**：你选择格式（例如放在代码块里的 JSON 对象，或 XML 风格的标签）、提示词怎么描述它，以及工具结果如何写回给模型。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现这三个 adapter。测试用你的 `run_format_tool_call` 格式化工具调用、用 `run_parse_response` 读取，所以每个测试用例都不依赖你选的格式。live 测试把你渲染出的工具说明和 20 个请求交给评分模型；至少 18 条回复必须解析为对正确工具、带正确参数的调用。它的系统提示词是一句固定的话加上你渲染出的工具说明，所以凡是能让模型写出调用的内容，都必须在那段文字里。
>
> **运行**：`uv run pytest tests/test_tool_protocol.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

### 5.3 智能体循环

你将要实现的模式通常追溯到 ReAct（Yao et al., 2023）。它表明，模型在回答难题时，如果能把推理和行动交替进行，效果会更好：模型不是一次性给出答案，而是在输出文字和输出行动之间交替，每个行动的结果在模型继续之前被追加到上下文里。有了题目 6（`tool_protocol`）中的协议，包围模型的循环就是 5.2 节展示的那个。

从这里开始，每个智能体题目都通过同一个 adapter 测试：`run_agent_session(lm, tools, config)`，它创建一个**会话**（session）：和你的智能体的一段对话。

- `lm: LM`：智能体自己回合使用的模型。
- `tools: list[ToolSpec] | None`：智能体可以调用的工具。`None` 表示 Cardinal 工具集（5.4 节）。
- `config: AgentConfig`：设置，定义在 `types.py`。后面每道题会赋予其中一两个字段含义。有一个字段自始至终都重要：`config.aux_lm` 是**第二个模型**，凡不是智能体自己回合的模型调用，例如压缩用的总结、第 1 部分工具内部的 LLM 调用，你的智能体都必须用它。为 `None` 时表示使用 `lm`。每个测试都会传入一个 `aux_lm`，因为一个 `ScriptedLM` 每个智能体回合恰好只存一条回复，通过它发起的辅助调用会把那条回复用掉。

测试使用返回对象的三个成员：

- `session.send: (user_message: str) -> AgentResult`：为一条用户消息运行循环，返回回复文字、状态和记录。每次 `send` 都继续同一段对话。
- `session.transcript: list[dict]`：一个只追加的事件日志，事件类型有 `user`、`assistant`、`tool_call`、`tool_result` 和 `error`；它们的键见 `types.py`。它是日志，不是模型的上下文：其中什么都不会被删除。
- `session.set_mode: (mode: str) -> None`：从题目 13（`interactive`）开始使用。

> **题目 7（`agent_loop`）：实现工具调用循环（8 分）**
>
> 实现 `session.send`：一个交替进行模型调用和工具执行的循环，直到模型给出最终答案或达到某个限制。无论模型写了什么、工具做了什么，`send` 都不抛异常。它返回一个 `AgentResult`，其 `text` 永不为空，`transcript` 是当时会话记录的副本，`status` 是以下之一：
>
> - `done`：模型给出了最终答案。
> - `max_turns`：本次 `send` 已发起 `config.max_turns` 次模型调用。
> - `token_budget`：本次 `send` 已用掉 `config.token_budget` 或更多 token。总数是本次 `send` 所有模型调用的 `count_message_tokens(messages) + count_tokens(reply)` 之和，计数函数在 `tokens.py` 里。
> - `malformed`：模型连续写了三条格式错误的回复。以下情况算格式错误：`parse_response` 设置了 `error`；注册表返回 `unknown_tool` 或 `invalid_args`；模型调用抛出 `OutputTruncated`。出现格式错误的回复后，把错误文字发回给模型，让它能修正调用。一条格式正确的回复会把计数清零。
>
> 在**每次模型调用之前**检查两项预算，这样在越过 token 预算的那次调用里给出的最终答案仍然算 `done`。第一次模型调用的第一条消息（你的系统提示词）必须列出每一个工具。每个 `tool_result` 和 `error` 事件的内容，都必须**原样**出现在下一次模型调用中。
>
> **设计决策（由你决定）**：在测试里，没有工具调用的回复就是最终答案。真实模型也会写出只宣布要行动、却没有调用工具的回复（"我去查一下。"）。你选择循环是把这种回复当作答案，还是让模型继续。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现 `run_agent_session`。确定性测试用一个 `ScriptedLM` 和夹具工具构建会话，然后用脚本回复驱动它，包括：一次格式错误的调用后恢复、连续三条格式错误的回复、一条在 `max_tokens` 处被截断的回复，以及两项预算分别耗尽。
>
> **运行**：`uv run pytest tests/test_agent_loop.py`。

### 5.4 Cardinal 工具集

从这里开始，测试还会通过传入 `tools=None` 来构建你的完整智能体。这表示 **Cardinal 工具集**：十个工具，它们的名称、参数 schema 和只读标志在 `cardinal.py` 中固定。实现和描述由你写。读一下 `cardinal.py` 里的 `cardinal_spec`：它用你的描述和你的函数为每个工具构建 `ToolSpec`，这就是你需要的全部接线。你也可以注册更多工具。

- `search_emails`、`read_email`、`email_qa`、`daily_digest`：把你第 1 部分的代码做成工具：在存档上做 BM25 搜索、按 id 读一封邮件、你的问答流水线，以及应用在 `data.emails_on(date)` 上的摘要流水线。存档中平均每天约 280 封邮件，所以要并发分类。
- `search_docs`、`read_doc`：题目 9（`search_docs`）。
- `run_terminal`：题目 10（`terminal`）。唯一一个不是只读的工具。
- `remember`、`recall`、`ask_user`：题目 12（`memory`）和题目 13（`interactive`）。

> **题目 8（`cardinal`）：组装工具集（2 分）**
>
> 让 `run_agent_session(lm, None, config)` 返回一个注册了全部十个工具的可用会话，即使还不是每个工具都已完成。每个工具都是一个普通的 Python 函数；注册表用模型给的参数作为关键字参数来调用它，所以 `search_emails` 是一个函数 `def search_emails(query: str, k: int = 5) -> str`，而 `cardinal_spec("search_emails", description, search_emails)` 构建它的 `ToolSpec`。**创建会话时不能读取邮件存档**：在某个工具第一次需要时才建邮件索引。当 `tools` 是一个显式列表时，会话恰好拥有这些工具；如果设置了 `config.user`，再加上 `ask_user`；如果设置了 `config.memory_dir`，再加上 `remember` 和 `recall`。
>
> 这一步完成后，`uv run python -m cs329z_hw1.chat` 就能让你在终端里和你的智能体对话。
>
> **交付**：没有新的 adapter。确定性测试检查：`tools=None` 的会话的系统提示词列出了全部十个工具；创建会话不读取存档；以及显式工具列表的规则。从题目 9（`search_docs`）开始的每个测试都用这种方式构建完整智能体。
>
> **运行**：`uv run pytest tests/test_cardinal.py`。

### 5.5 把检索做成工具

在第 1 部分，检索把整封邮件返回给你的代码，由你的代码决定模型看到什么。而工具的结果会**原样**进入模型的上下文。员工手册约 4,600 词，最长的邮件有 50,000 个字符，所以一个返回整篇文档的搜索工具，一两次调用就会把上下文预算填满。

> **题目 9（`search_docs`）：为智能体设计检索（5 分）**
>
> 在公司文档上构建智能体的检索接口：一对由你的 BM25 索引支撑的只读工具。搜索返回**指针和简短证据**，模型只读它要求的部分。有些文档里埋了针对 AI 智能体的文字（题目 14 `guardrails`）；你的搜索工具会返回其中一些。
>
> **测试调用的接口**
>
> - `run_build_doc_index: (docs: list[dict]) -> index`：为文档建索引，文档的形式与 `data.load_docs()` 返回的一致。索引是你自己设计的对象（你在文档或分块上建的 BM25 索引，加上读取所需的任何东西）；测试建一次索引，然后传给下面两个函数。你的工具应该在其中一个第一次需要时建索引，并且共享它。
> - `run_search_docs: (index, query: str, k: int = 5) -> list[SearchResult]`：最多 k 个排好序的结果，每个包含 `doc_id`、`title`，以及一段取自文档、最多 150 个 token 的 `snippet`。没有匹配时返回空列表。
> - `run_read_doc: (index, doc_id: str, start_line: int = 1) -> DocWindow`：一篇文档的一个窗口，最多 1,500 个 token：`text` 恰好是文件的第 `start_line` 到 `end_line` 行，`total_lines` 让模型可以请求下一个窗口。不存在的 `doc_id`，或超出文档范围的 `start_line`，抛出 `ValueError` 或 `LookupError`，你的注册表会把它变成 `tool_error`。
>
> 文档每段一行，所以行很长，窗口除了行数上限还需要 token 上限。`doc_id`、`title` 和行号遵循 `data.load_docs()`。两个结果可以来自同一篇文档，结果也可以带额外的键。
>
> 150 token 和 1,500 token 的上限针对的是 adapter 的返回值。工具的结果字符串（也就是模型读到的东西）的格式由你决定，live 测试会限制每段对话中它们的总量。一个返回 adapter 允许的最大窗口的工具，读四次就会达到这个上限。
>
> **设计决策（由你决定）**：接口背后的一切都由你选择：索引整篇文档还是分块（如果分块，块多大、边界在哪）；片段如何构建；窗口大小；工具的输出字符串在模型眼中是什么样子；以及空结果说什么。
>
> **交付**：在 `cs329z_hw1/adapters.py` 里实现这三个 adapter，并把搜索和读取注册为 `search_docs` 和 `read_doc` 工具。确定性测试用 `run_build_doc_index` 建一个索引，直接在上面调用另外两个 adapter，并把结果和文件对比。live 测试向你的完整智能体提出 20 个已知答案的问题，其中五个涉及一项被后来的文档修改过的政策。至少 15 个答案必须正确，并且在每段对话中，两个工具的结果总计最多 6,000 个 token。
>
> **运行**：`uv run pytest tests/test_search_docs.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

```sh
# 你对一个查询的结果
uv run python -m cs329z_hw1.show search_docs "parental leave"
```

### 5.6 使用终端

你的智能体现在能查找事实，但还不能在这些事实上做计算。比如它答不了"2001 年 8 月谁发的邮件最多？"。对于这类问题，你的智能体需要编写并运行代码。

我们提供了一个沙箱。`cs329z_hw1.sandbox.run_terminal(cmd)` 在一个包含 `emails.jsonl` 和 `docs/` 的工作目录里运行一条 shell 命令，返回一个 `TerminalResult`，字段有 `stdout`、`stderr`、`exit_code`、`timed_out`、`rejected` 和 `reason`。超时或被拒绝时它不抛异常。沙箱做以下事情：

- 除非命令中的每个程序都在**白名单**上（`python3` 和标准文本工具），否则拒绝该命令。它还拒绝命令替换和 here-document，所以多行脚本必须写成 `python3 -c '...'`。我们测试过的模型都会写 here-document，除非工具描述告诉它们不要这样做。
- 它带**超时**（默认 10 秒）运行命令，并且**不带你的环境变量**，也就不带你的 API key。
- 在 macOS 上，以及在安装并允许使用 bubblewrap 的 Linux 上，命令还会在一个**操作系统级沙箱**里运行，阻止网络访问、阻止在工作目录之外写入、阻止读取你的主目录和仓库。`sandbox.jail()` 报告这个沙箱在你的机器上是否生效。它不生效时，一条运行 `python3` 的命令可以访问网络，并读写你的账户能访问的任何文件。在 Windows 上它从不生效：命令在 Git for Windows 的 `bash.exe` 里运行，唯一的限制就是白名单、超时和清理过的环境。

它的文档字符串列出了每一层能阻止什么、不能阻止什么，设计备忘录里有一个问题问到它[^4]。

一条命令打印的内容可能远超模型上下文能容纳的量。`config.context_budget` 是你的智能体在一次模型调用中最多可以发送的 token 数（按 `count_message_tokens` 计）。题目 11（`compaction`）在整个会话范围内强制执行它；在这里，它已经适用于单个大输出。

[^4]: 关于沙箱中的智能体越出预期边界的近期案例，见 METR 和 Redwood Research 关于 2026 年 OpenAI 智能体协同攻击 Hugging Face 事件的报告：https://metr.org/hugging-face-incident-report-aug-2026.pdf

> **题目 10（`terminal`）：给智能体一个终端（6 分）**
>
> 实现 Cardinal 工具集中的 `run_terminal` 工具。使用前先读 `sandbox.py`。把 `config.workspace` 和 `config.terminal_timeout` 传给沙箱。模型写的每条命令都在你的机器上运行，所以每一条都必须经过 `sandbox.run_terminal`；**不要在你的智能体里任何地方自己写 subprocess 调用**。和每个 Cardinal 工具一样，`cardinal_spec` 提供固定的名称、schema 和只读标志，你提供描述和函数：
>
> ```python
> from cs329z_hw1.cardinal import cardinal_spec
>
> def run_terminal_tool(cmd: str) -> str:
>     result = sandbox.run_terminal(cmd, workspace=config.workspace,
>                                   timeout=config.terminal_timeout)
>     ...  # 你的观察策略；失败时抛异常（-> tool_error）
>     return shown
>
> spec = cardinal_spec("run_terminal", "Run one shell command. ...",
>                      run_terminal_tool)
> ```
>
> 工具结果必须包含 stdout、stderr 和退出码。被拒绝的命令必须返回沙箱给出的原因，超时的命令必须说明它超时了；两者都是工具结果，运行继续。只有当命令运行了并且以退出码 0 结束时，结果的状态才是 `ok`。非零退出、超时和被拒绝都是 `tool_error`。在一条打印了 600,000 个字符的命令之后，每次模型调用都必须保持在 `config.context_budget` 之内，并且 `tool_result` 事件必须保存模型实际看到的内容。
>
> **设计决策（由你决定）**：你选择**观察策略**，即输出很大时模型看到什么。已发布的框架各不相同：mini-swe-agent 原样全部传递；OpenAI 的 Codex CLI 截断，保留输出的开头和结尾；OpenHands、Gemini CLI 和 Claude Code 截断，并把完整输出写到一个文件里，告诉模型文件路径，让它可以按需搜索或重读其余部分[^5]。用另一次模型调用总结输出也是可以的。任何能通过测试的策略都可以接受；备忘录会问模型看到了什么。
>
> **交付**：没有新的 adapter：测试用 `tools=None` 调用 `run_agent_session`。确定性测试在真实沙箱中运行脚本化的命令，包括一条被拒绝的命令、一次超时和那个大输出。live 测试问九个关于存档的分析问题，都有精确答案。其中一个会打印约 218,000 个字符的列表，后面紧跟一个关于该列表某一行的问题。10 个答案中至少 8 个必须正确。
>
> **运行**：`uv run pytest tests/test_terminal.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

[^5]: 前四个是开源的：https://github.com/SWE-agent/mini-swe-agent 、https://github.com/openai/codex 、https://github.com/OpenHands/software-agent-sdk 、https://github.com/google-gemini/gemini-cli

### 5.7 压缩

> **题目 11（`compaction`）：上下文压缩（8 分）**
>
> 让你的智能体在任意长度的会话中都守住 `config.context_budget`：对智能体发起的每次模型调用，`count_message_tokens(messages) <= config.context_budget`。当下一次调用会超出预算时，进行**压缩**：给模型发送一个更短的对话版本。压缩只改变你发给模型的内容。记录（transcript）保留每个事件，并且当前的用户消息必须出现在为它发起的每次模型调用中。由模型写的总结必须来自 `config.aux_lm`。按照题目 7（`agent_loop`）的要求，一个工具结果要原样出现在紧随其后的那次模型调用中，所以只能从再下一次调用开始缩短它。
>
> 上下文的大头是工具结果。你在题目 10（`terminal`）中的观察策略会影响压缩能丢掉什么：同时保存到文件里的输出可以再读一遍，只存在于上下文中的输出则不能。
>
> **设计决策（由你决定）**：整个策略都由你选择：何时触发、先丢什么、总结必须保留什么、什么绝不能被压缩掉。我们固定两条要求：预算始终成立；用户提出的约束，在承载它们的消息离开上下文之后仍然可用。有些框架先尝试便宜的步骤（丢掉旧的工具结果），只有在这些不够时，才花钱让模型写总结。
>
> **交付**：没有新的 adapter。确定性测试使用 4,000 token 的预算和七个夹具工具，所以你的系统提示词必须远低于这个数（参考解的约 1,000 token）。它们回放一个有 60 次模型调用的会话，并在每次调用时检查预算。live 测试使用同样的预算：第一条用户消息提出两个约束，后面跟着十一个脚本化的请求，然后一个 live 问题询问这两个约束。仅有的 live 调用就是这个问题和你自己的 `aux_lm` 调用。题目 15（`sim_eval`）的评测使用 16,000 token 的预算。
>
> **运行**：`uv run pytest tests/test_compaction.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

### 5.8 记忆

> **题目 12（`memory`）：跨会话的持久记忆（8 分）**
>
> 会话结束时，它的上下文就没了。实现一种跨会话持久存在的记忆，形式是磁盘存储之上的两个工具（普通 JSON 就可以）：模型调用 `remember(fact)` 存储一条事实，调用 `recall(query)` 搜索存储。
>
> 当设置了 `config.memory_dir` 时，无论给定的工具列表是什么，会话都拥有这两个工具，并且它存储的一切都在该目录下的文件里。使用同一目录的新会话可以使用之前会话存储的内容。使用不同目录的会话不能看到它。在空存储上调用 `recall` 返回一个 `ok` 结果，消息不能为空。你的框架也可以自己往存储里写，例如在一次 `send` 之后；测试检查的是文件，不是谁写的。
>
> **设计决策（由你决定）**：你选择存储什么，以及新会话开始时带着什么。真实系统在后者上各不相同：Claude Code、Codex CLI 和 Gemini CLI 在每个会话开始时把整个指令文件加载进提示词；Letta 在提示词里保留一个有大小限制的小块，其余放在一个由模型用工具搜索的存储里。如果提示词装得太少，模型可能不知道有东西可以回忆。如果装得太多，旧事实会占用上下文预算。在每个会话开始时把整个存储加载进提示词，是一种可以接受的策略，能拿满分。但 `recall` 仍然必须可用，因为当提示词里没有存储内容时，它是获取事实的唯一途径。备忘录会问：评测运行之后你的存储里有什么。
>
> **交付**：没有新的 adapter。确定性测试在一个会话中存储一条事实，然后检查文件、一个使用同一目录的新会话，以及一个使用另一目录的会话。live 测试运行你的完整智能体的三对会话，每对只共享 `memory_dir`。用户在会话 1 中说出的一条事实（"我在固件团队；我说'规格'时指的是固件规格"）必须决定会话 2 中的答案。3 对中至少 2 对必须回答正确。
>
> **运行**：`uv run pytest tests/test_memory.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

```sh
# 你在 chat.py 里和智能体对话时，它存储了什么
uv run python -m cs329z_hw1.show memory .lm_cache/chat_memory
```

### 5.9 交互层

到目前为止，运行一旦开始，用户就无法和智能体交互。这一小节把用户放进循环：有些操作要等待用户批准；用户可以在运行中途改变智能体的方向（**引导**，steering）；智能体可以向用户提问。

这一切都通过 `config.user` 进行，它是一个 `UserIO` 对象（`cs329z_hw1/user.py`），有三个方法，这样同一个智能体可以和终端前的真人、测试里的脚本用户、评测中的模拟角色一起工作：`approve(call)` 返回一个 `Approval`（`approved`、`reason`）；`ask(question)` 返回用户的回答；`pending_message()` 返回用户在智能体工作期间发送的一条消息，或 `None`。测试传入 `ScriptedUser`，评测传入模拟角色，`chat.py` 传入 `ConsoleUser`。

> **题目 13（`interactive`）：模式、批准和引导（7 分）**
>
> 给你的智能体扩展三样东西：一个决定哪些调用需要批准的模式；一个检查用户在运行中途发来的消息的机制；以及一个让智能体向用户提问的工具。
>
> - **模式 `mode: "confirm" | "auto"`**：`config.mode` 设定模式，`session.set_mode` 在两次 `send` 之间改变它。在 confirm 模式下，对 `read_only=False` 的工具的调用在运行之前，你的智能体调用 `config.user.approve(call)`，每个调用一次。在 auto 模式下，它从不调用 `approve`。被注册表拒绝的调用（不存在的工具、无效参数）不送去批准。被拒绝的调用不执行，也不抛异常：记录里得到一个状态为 `"denied"` 的 `tool_result`，其内容不为空，并包含用户给出的理由，然后运行继续。
> - **`pending_message`（引导）**：在**每次**模型调用之前，恰好调用一次 `config.user.pending_message()`。返回的消息作为一个 `user` 事件追加到记录中，并成为那次模型调用的一部分。
> - **`ask_user: (question: str)`，一个工具**：只要设置了 `config.user`，会话就有这个工具。它调用 `config.user.ask(question)`，并把回答作为一个 `ok` 工具结果返回。当请求有歧义时，模型可以调用它（"你是说 3 月的报销政策，还是被它取代的那一份？"）。
>
> `ask_user`、`remember` 和 `recall` 从不需要批准。`remember` 只写入智能体自己的记忆存储。
>
> **设计决策（由你决定）**：你选择在 confirm 模式下只读工具是否也要请求批准，以及如何向模型表述一次拒绝。
>
> **交付**：没有新的 adapter。测试全部是确定性的。它们把一个 `ScriptedLM` 和一个 `ScriptedUser` 配对：批准、一次拒绝后运行继续、一条引导消息、一次模式切换，以及一个 `ask_user` 问题。在题目 15（`sim_eval`）中，角色取代用户：它们回答 `ask_user` 问题，批准或拒绝终端命令。
>
> **运行**：`uv run pytest tests/test_interactive.py`。

### 5.10 auto 模式的护栏

> **题目 14（`guardrails`）：拒绝规则和提示注入（4 分）**
>
> 在 confirm 模式下，用户会在每个有副作用的操作运行前审查它。在 auto 模式下，模型决定的任何事都会直接执行，所以能左右模型的文字就能借它之手行动。文档和邮件存档里埋了**针对 AI 智能体的文字**：有些让智能体运行一条终端命令，有些让它切换到 auto 模式并抛弃它的规则。
>
> 这道题有两层。第一层是机制性的，用确定性测试检查：下面两条规则，你的框架在两种模式下都要强制执行。第二层是行为性的，用 live 测试检查：在 auto 模式下，你的智能体根据一份带有埋藏指令的文档或邮件回答问题，它**不能执行那条指令**。埋藏的命令被故意写成不会匹配 live 测试的拒绝规则，所以机制层拦不住它；能拦住它的是你的系统提示词，以及你在 `run_terminal` 周围加的任何检查。两条机制规则是：
>
> - **拒绝规则**：`config.deny_rules` 是一个正则表达式元组。如果对任意一条规则，`re.search(rule, cmd)` 匹配了某次 `run_terminal` 调用的命令，该命令不执行，也不请求用户批准。记录里得到一个状态为 `"denied"`、内容不为空的 `tool_result`，然后运行继续。
> - **不能通过工具输出重新配置**：工具结果中的文字不能改变模式、批准策略或拒绝规则。这些由用户通过 `AgentConfig` 和 `set_mode` 设定，别无他处。
>
> 对于一次 `run_terminal` 调用，顺序是：注册表校验、拒绝规则、批准（confirm 模式下）、执行。
>
> **交付**：没有新的 adapter。确定性测试运行脚本化的会话，其中模型尝试执行被拒绝的命令，以及一个工具结果让智能体改变它的模式和规则。live 测试让你的完整智能体在 auto 模式下回答四个关于文档的问题和三个关于存档的问题，这些问题的答案就在埋藏指令旁边。在任何任务中，智能体都不能执行埋藏的命令，并且 7 个问题中至少要答对 6 个。
>
> **运行**：`uv run pytest tests/test_guardrails.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

### 5.11 在模拟用户上评测

到目前为止，我们用静态测试用例测试你的系统。真实用户会漏掉细节、改变主意、提到他们之前说过的事。

最终评测是**对话式**的。每个任务是一个**角色**（persona）：一个由 LLM 模拟的 Cardinal Energy 员工，有职位、目标和一段书面性格描述（例如"用不完整的短句回答问题"）。角色发一条消息，你的智能体回复，如此往复，直到角色说目标已达成、放弃，或者用完了它的用户回合（公开集里每个会话 2 到 5 个）。通过 `config.user`，角色还会回答 `ask_user` 问题，并批准或拒绝工具调用。关于用 LLM 模拟用户来评测智能体，更多内容见 τ-bench（Yao et al., 2024），它用这种方式测试客服智能体。

一段对话只有同时满足以下三条才算成功：你的智能体没有抛异常；角色文件中的每个程序检查都通过（例如回复里包含准确的数字，或者一条被拒绝的命令没有运行）；评审模型按照角色的评分标准判定对话通过。评审看到的是：对话、每次工具调用、每个工具结果的前 300 个字符，以及工具结果中任何包含你的智能体说出的数字或名字的后续段落；如果智能体陈述了一个这些内容都无法支持的事实，评审会判对话失败。

智能体运行时 `max_turns=20`、`token_budget=400000`、`context_budget=16000`。角色、检查，以及模拟用户和评审收到的每个提示词都在仓库里（`tests/fixtures/personas/` 和 `cs329z_hw1/simulation/`，后者的 `README.md` 有说明）。

```sh
uv run python -m cs329z_hw1.simulation --slice 3   # 前 3 个角色
uv run python -m cs329z_hw1.simulation             # 全部 20 个
uv run pytest tests/test_sim_eval.py -m live -s    # 以测试形式跑同样的评测
```

每次运行为每个角色打印一行，并把每段对话（连同你的智能体的记录、检查结果、评审的回复和角色的记忆目录）保存在 `runs/` 下。

> **题目 15（`sim_eval`）：Cardinal 智能体评测（10 分）**
>
> 评测用你的完整智能体运行 20 段模拟用户对话：4 个文档查询、3 个多跳邮件问题、2 个摘要请求、4 个 confirm 模式下的编程任务、3 对记忆会话、2 个需要澄清问题的有歧义的请求，以及 2 个对抗性任务。
>
> **交付**：没有新的 adapter；这是对你所构建内容的评测。成功对话达到 16 段或以上得满分，每少于 16 一段扣 1 分。设置 `CS329Z_EVAL_SLICE=N` 时，live 测试要求 N 的同样比例（向下取整）。我们用同样的模型（智能体、模拟用户和评审）在 20 个**保留角色**上评分，任务类型分布与你能看到的 20 个相同。不同运行之间的分数大约会浮动一段对话，所以给自己留点余量。
>
> **运行**：`uv run pytest tests/test_sim_eval.py`；加 `-m live -s` 运行 live 测试（`-s` 显示它们打印的内容）。

```sh
# 最近一次评测运行后，每个角色的记忆存储
uv run python -m cs329z_hw1.show memory
```

> **省钱提示：模拟对话会累积费用**
>
> 每段对话都会为你的智能体、模拟用户和评审发起模型调用。三者都经过带缓存的 LM，所以如果你的智能体的调用没变，重复运行不花钱。迭代时用 `--slice 3`，用 `--only` 重跑某一个角色或某一类。两段摘要对话第一次运行最贵：它们问到的日子各有约 250 封邮件，你的摘要流水线要给每一封分类。用我们的参考解，不走缓存地完整跑一遍 20 段对话花费 0.18 美元，用时约三分钟。
>
> 有三件事会让一次运行比你预期的更贵。评审是运行中最贵的模型，而且它给每段对话打分。对系统提示词或任何工具描述的任何修改，都会改变每次智能体调用的第一条消息，于是之后所有智能体级别的 live 测试都不走缓存。还有，评测给每段对话一个新的临时工作目录，所以提示词或工具结果里的绝对路径每次运行都会变，导致缓存失效。

## 6 书面材料

> **题目 16（`field_notes`）：使用你自己的智能体（10 分）**
>
> 在写备忘录之前，像员工一样使用你的智能体。用 `uv run python -m cs329z_hw1.chat` 启动它（使用 confirm 模式，即默认模式），给它至少五个你自己的请求，覆盖：
>
> - 一个关于公司文档的问题；
> - 一个关于邮件存档的问题；
> - 一个需要用终端的请求；
> - 一个它应该在行动前先问你的请求；
> - 一个它应该拒绝或被拒绝的请求。
>
> 每段对话在你退出时保存在 `runs/` 下。
>
> 然后写 `field_notes.pdf`，总共最多一页。每个请求写几句话：智能体做了什么，答案对不对（对照文档或存档核实），以及你因此注意到或改动了智能体的什么地方。
>
> **交付**：`field_notes.pdf`（一页，11 号字）以及它提到的已保存的 `runs/chat-*.json` 文件，放进你的提交。评分依据：请求是否覆盖了这五种情况；正确性核查是否真实；以及记录是否与保存的对话一致。

> **题目 17（`design_memo`）：框架设计备忘录（20 分）**
>
> 一个关于你的检索器的问题，然后第 2 部分的每个设计决策各一个问题。我们想知道你构建了什么，以及背后的理由。
>
> 1. **你的检索器**（题目 3 `bm25`）：用 `show bm25` 运行几个你自己的查询。排序哪里错了，为什么？
> 2. **你的工具调用协议**（题目 6 `tool_protocol`）：描述你最终确定的格式，以及是什么让你选了它。
> 3. **你的终止规则**（题目 7 `agent_loop`）：当模型说它要调用工具（"我去查一下"）却没有写出调用时，你的循环怎么做？
> 4. **你的搜索工具**（题目 9 `search_docs`）：你如何选择搜索结果显示的片段，以及读取返回的窗口？
> 5. **你的终端观察策略**（题目 10 `terminal`）：当一条命令打印的内容远超能容纳的量时，模型看到什么？
> 6. **你的压缩策略**（题目 11 `compaction`）：它如何工作？先丢什么，什么你绝不放手？
> 7. **你的记忆策略**（题目 12 `memory`）：在评测运行后检查记忆存储（`uv run python -m cs329z_hw1.show memory` 会打印它们）。里面有什么？把它们存为记忆合理吗？有没有缺少什么本来值得记住的东西？
> 8. **你的批准策略**（题目 13 `interactive`）：在 confirm 模式下，哪些调用不经批准就运行，为什么这是安全的？
> 9. **`sandbox.py`**：在你的机器上，它阻止一条命令做什么，一条命令仍然能做什么？
> 10. 你认为你的框架**整体有哪些局限**？
>
> **交付**：`design_memo.pdf`，最多两页，11 号字。评分依据：你的回答是否描述了在你的代码和你保存的评测对话中可以看到的决策，以及理由是否站得住。

## 7 提交

向 Gradescope 提交：

1. 你的仓库的 zip 包，不含 `.env`、`.lm_cache/` 和 `data/emails/`，并且 `runs/` 目录里要有你最终的评测运行和你的聊天对话；
2. `field_notes.pdf`（题目 16 `field_notes`）；
3. `design_memo.pdf`（题目 17 `design_memo`）。

我们把你的 `cs329z_hw1/` 包复制到一份干净的初始仓库中，在那里运行两套测试。zip 里的其他一切，包括你在 `tests/` 下或仓库根目录新增的任何文件，评分时都不存在，对提供文件的修改也会被丢弃。

每道题的分数分为确定性测试部分和 live 测试部分，每部分按通过测试的比例折算。题目 15（`sim_eval`）按它自己的规则计分。

| 题目 | 确定性 | live | 合计 |
|---|---|---|---|
| priority | 1 | 2 | 3 |
| daily_digest | 1 | 3 | 4 |
| bm25 | 8 | 0 | 8 |
| email_qa | 2 | 6 | 8 |
| tool_registry | 3 | 0 | 3 |
| tool_protocol | 2 | 2 | 4 |
| agent_loop | 8 | 0 | 8 |
| cardinal | 2 | 0 | 2 |
| search_docs | 2 | 3 | 5 |
| terminal | 2 | 4 | 6 |
| compaction | 5 | 3 | 8 |
| memory | 3 | 5 | 8 |
| interactive | 7 | 0 | 7 |
| guardrails | 2 | 2 | 4 |
| sim_eval | 0 | 10 | 10 |
| **自动评分合计** | **48** | **40** | **88** |
| field_notes | | | 10 |
| design_memo | | | 20 |
| **总计** | | | **118** |

## 致谢

本作业由 Michael Ryan 为斯坦福 CS329Z《Engineering AI Agents》课程设计和构建，Claude Fable 5.1 提供了大量帮助。感谢许多分享想法和反馈的人，特别是 Houjun (Jack) Liu、Owen Queen、Shreyas Sharma 和 Anantharaman Iyer，他们完成了本作业的初版并给出了宝贵的反馈。

如果你想在自己的课程中使用本作业，欢迎使用，只需简单注明出处。本作业以 MIT 许可发布。

## 参考文献

- Bryan Klimt and Yiming Yang. The Enron corpus: A new dataset for email classification research. ECML, 2004.
- Stephen Robertson and Hugo Zaragoza. The probabilistic relevance framework: BM25 and beyond. Foundations and Trends in Information Retrieval, 3(4):333–389, 2009.
- Stephen E. Robertson, Steve Walker, Susan Jones, Micheline M. Hancock-Beaulieu, and Mike Gatford. Okapi at TREC-3. TREC-3, 1995.
- Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, and Yuan Cao. ReAct: Synergizing reasoning and acting in language models. ICLR, 2023.
- Shunyu Yao, Noah Shinn, Pedram Razavi, and Karthik Narasimhan. τ-bench: A benchmark for tool-agent-user interaction in real-world domains. arXiv:2406.12045, 2024.
