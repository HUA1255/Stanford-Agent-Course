# CS329Z 作业 2：构建一个评测任务（Evaluation Task）

> 中文翻译。原文：[cs329z_assignment2_evaluation.pdf](assignment2-harness/cs329z_assignment2_evaluation.pdf)（版本 26.1.0，CS329Z 课程组，2026 秋季，MIT 许可）。有出入时以英文原文为准。代码、文件名、命令保留英文；原文中的图只用文字简述。

## 1 概述

在这份作业里，你要从零为一个语言模型（LM）智能体构建一个评测任务。完成后，你会拥有一个完整的、经过仔细验证的评测任务。你要决定想测量什么能力，设计一个能测量它的任务，并分析模型在你的任务上的表现。

### 1.1 简要回顾

回顾课上讲的、针对基于 LM 的智能体的基准的核心原则和组成部分。

> **图 1**：智能体评测的核心组成部分。
>
> - **问题描述**：说明要做什么。原图示例："我在运行 `ffmpeg -i input.mp4 -vf scale=1280:720 output.mp4`，期望输出 1280×720 的视频，但它太大了（1920×1080）。你能看看吗？也许看一下 `parse_args.py`？"
> - **智能体**（例如 ReAct）读取问题描述。
> - **环境**（终端、浏览器、模拟器、真实世界）：智能体在其中工作，发出行动、接收观察。
> - **提交与验证**（单元/端到端测试、评分细则、偏好判断）：给智能体的工作打分，得出通过或失败。

**基准**（benchmark）指一组测试智能体能力或行为的任务。对每个任务：

1. **问题描述**在初始提示中交给智能体。
2. 然后智能体在一个**环境**中着手解决任务（例如通过终端修复代码库，通过浏览器完成网页任务）。智能体在多个回合中对环境发出行动、接收观察。
3. 为了衡量表现，我们用一种或多种形式的**验证**给智能体的**提交**（通常是智能体结束时环境的状态）打分。验证有多种形式，主要是代码单元测试或评分细则（rubric）。

这些部分共同定义了智能体要做什么、能与什么交互，以及如何衡量它的表现。

### 1.2 基准为什么重要？

过去十年，推动自然语言处理（NLP）和人工智能（AI）进步的一个关键因素，是研究社区对共享基准的采用。

基准支撑着一个良性循环。一个问题提得好的基准建立了衡量进展的共同标尺。随后的工作会提升现有方法在这个基准上的表现（常称为"爬榜"，hillclimbing），更重要的是，会发现一批新的局限和不足，进而催生下一个基准。

### 1.3 你要做什么

你将在四个部分中，亲手体验基准的提出、构建和评测的完整生命周期：

- **基础（5%）**：在引导下深入了解 Harbor 框架：任务如何表示，智能体的一次尝试如何执行，验证如何隔离，以及一次评测运行会产生哪些产物。
- **运行任务（10%）**：让模型在几个现有基准的任务实例上运行（例如 SWE-bench Verified、Terminal-Bench 2.1）。在这个过程中，你会看到任务在代码中如何表示，以及这种表示如何随着问题形式的选择而变化。
- **制作任务（70%）**：编写一个任务，并用 mini-SWE-agent 搭配 Gemini 3.8 Flash 独立尝试五次来评测。你要设计任务的问题描述、环境和验证，然后分析是什么让这个任务有效、真实、可复现、有挑战性。
- **同伴互评（15%）**：任务提交截止后，你要从一个只读的课程展示库下载三位同学的任务，用提供的模板逐一评审，并把完成的评审提交到一个单独的 Gradescope 作业。

本作业共 **100 分**。

### 1.4 提交

有两个 Gradescope 提交：

- **任务提交**（截止于 11 月 23 日，周一）：你的仓库，通过 Gradescope 的 GitHub 集成上传。它包含你的任务（连同五次模型运行的产物和 `report.pdf`）以及你第 2–3 节的书面回答；我们根据这个快照给所有内容评分。
- **同伴互评**（截止于 12 月 2 日，周三）：`peer_review.pdf`。

> **关于 AI 辅助**
>
> 做这份作业时，你可以使用 Claude Code、Codex、Copilot 或任何其他 AI 工具。我们会用**口头小测**检查你是否理解，问你的设计和代码。你要能解释、并且要为你提交的所有内容负责。

## 2 基础

在这一节，我们会下载作业的初始代码，并逐步讲解构建基准的技术基础。

### 2.1 环境配置

我们用 uv 管理 Python 环境和依赖。克隆作业仓库，然后用 `uv run` 运行任何命令，它会在第一次使用时解析环境：

```sh
git clone https://github.com/cs329z/assignment2-harness.git
cd assignment2-harness
```

把你的工作推送到你**自己的私有 GitHub 仓库**（不是公开的 fork），这样同学们在截止前看不到你的任务；你要提交的就是这个仓库。

接下来，你需要用 API 额度让模型跑任务。复制模板，填入 `GEMINI_API_KEY` 或 `OPENROUTER_API_KEY` 其中之一：

```sh
cp .env.example .env
```

> **任务范围**
>
> 你现在已经知道，"智能体"可以指一系列不同的系统。在本作业中，我们主要关注**编程智能体**的基准，因为它们相对成熟，在智能体评测领域也有较长的发展脉络。
>
> 我们将使用 mini-SWE-agent 这个脚手架。mini-SWE-agent 是一个简单、轻量的编程智能体，只给模型提供一个 bash 工具。
>
> Harbor 会在每个任务容器中安装 mini-SWE-agent，但不固定它依赖的版本。我们的命令通过提供的 `pinned_agent.py` 加载它，这个文件会安装确切的版本；你不需要修改它。

### 2.2 构建模块

我们先熟悉一下支撑当代 LM 基准实现和运行的基础设施：

- **Docker**：Docker 在隔离、可复现的环境（称为**容器**）中运行软件。
- **Harbor 框架**：一个被广泛使用的软件包，提供定义编程智能体任务、并在这些任务上评测 LM 的基础设施。

#### 2.2.1 Docker 保证可复现

假设你在自己的 MacBook 上编写了一个任务并在本地评测 LM。测试通过，脚本运行，一切看起来都很好。但当你把任务文件发给朋友时，他们却复现不出你的结果。为什么？也许是因为你们用的操作系统不同。或者 Python 和某些依赖的版本略有出入。或者你没有安装某个必需的 `.so` 库。

Docker 通过在**容器**中运行每次尝试来解决这个问题：容器是一个受控的工作空间，有指定的操作系统、依赖和初始文件。

> **题目 1（`docker-setup`）：安装 Docker**
>
> 按照你的操作系统的安装说明操作（Mac 安装 / Linux 安装）。
>
> 装好之后，花点时间确保你理解 Docker，以及 Dockerfile、镜像（image）、容器（container）等术语。
>
> **交付**：拉取 `ubuntu:22.04` 镜像，启动一个交互式容器，并在容器内确认它的操作系统。把你的命令和输出记录在 `writeup/2_basics/responses.md` 中。

#### 2.2.2 Harbor 定义评测原语

可复现的容器只解决了运行评测的一部分问题。一个基准还需要一致的约定，用于打包任务、调用智能体、验证工作和记录结果。

Harbor 提供这些约定，并编排评测的生命周期。它为图 1 中的问题描述、环境和验证这几个部分提供了标准的磁盘表示。一旦任务按这个结构定义好，Harbor 就提供其余的接线：启动一次智能体尝试，运行对应的验证器，保存得到的奖励（reward）和产物。

在本作业中，Harbor 负责编排评测，Docker 提供任务环境，mini-SWE-agent 是被评测的智能体脚手架。

> **题目 2（`harbor-setup`）：安装 Harbor**
>
> 在作业仓库中，安装固定版本的依赖，并查看 Harbor 的命令行界面：
>
> ```sh
> uv sync
> uv run harbor --version
> uv run harbor --help
> docker version
> ```
>
> 先不要运行评测。从帮助输出中，找出用于启动一个评测任务（job）和浏览已完成结果的命令。
>
> **交付**：确认 `harbor --version` 能运行，并且 Docker 客户端能连接到 Docker 服务端。把你的输出和答案记录在 `writeup/2_basics/responses.md` 中。

## 3 运行示例任务

在这一节，你将运行并研究三个任务，它们大致勾勒出编程评测从 2021 年到现在的发展脉络。运行每个任务时，花时间研究任务本身，理解它的组成部分，并检查智能体在任务上的表现。

### 3.1 任务 1：HumanEval

看一下 `tasks/humaneval-0/` 文件夹，它是一个 HumanEval 任务的本地移植版。回想图 1 中任务的关键组成部分。你会发现，这些概念上的部分都对应着这个文件夹里的具体文件！

```text
tasks/humaneval-0/
  task.toml            # 元数据和执行设置
  instruction.md       # 展示给智能体的问题描述
  environment/
  | Dockerfile         # 构建智能体的初始环境
  | humaneval_0.py     # 初始任务文件
  tests/
  | test.sh            # 验证器入口
  | test_outputs.py    # 行为测试
  solution/
    solve.sh           # oracle 使用的参考解
```

> **题目 3（`run-example-task`）：运行示例任务**
>
> 首先，查看 `tasks/humaneval-0` 的每个组成部分。然后通过完整的 Harbor 评测流程运行它的参考解：
>
> ```sh
> uv run harbor run \
>   --path tasks/humaneval-0 \
>   --agent oracle \
>   --n-attempts 1 \
>   --n-concurrent 1 \
>   --job-name humaneval-oracle \
>   --jobs-dir writeup/3_run_example_tasks/artifacts \
>   --yes
> ```
>
> 运行 `uv run harbor view writeup/3_run_example_tasks/artifacts` 查看结果。找到验证器日志，确认参考解获得了满分奖励。
>
> **交付**：确认 `writeup/3_run_example_tasks/artifacts` 中包含这道题的评测结果。
>
> 在 `writeup/3_run_example_tasks/responses.md` 中，用 3 到 5 句话回答以下每个问题：
>
> - 智能体工作时能访问哪些文件？哪些文件只在验证时才可用？为什么这种分离很重要？
> - 运行 `uv run harbor run --help`。说出除 oracle 以外的两个智能体脚手架，以及除 Docker 以外的两种环境后端。这两类各自扮演什么不同的角色？
> - 追踪智能体结束后的验证过程：Harbor 执行哪个文件？私有测试从哪里来？最终奖励如何传回给 Harbor？

你刚刚运行了你的第一个编程智能体任务！这是 HumanEval 中的一个任务实例。HumanEval 由 OpenAI 的 Mark Chen 及其同事随 Codex 一同提出，它帮助确立了第一个被广泛采用、专门围绕 LM 写代码能力设计的评测[1]。这个基准成为一系列编程评测的起点，后来的评测逐渐扩展到更难、更真实的软件工程工作。

> **图 2**：一个 HumanEval 题目示例。白色背景是提供给模型的提示，黄色背景是一个成功的模型生成补全。

现在我们用模型来跑它，看看表现如何。本节其余部分的模型运行，我们都使用 **Gemini 3.8 Flash**。根据你用的 key，使用对应的模型名称：

- Gemini API：`gemini/gemini-3.8-flash`
- OpenRouter：`openrouter/google/gemini-3.8-flash`

> **题目 4（`run-example-agent`）：运行一个真实的智能体**
>
> 现在用 mini-SWE-agent 运行这个任务。
>
> ```sh
> uv run harbor run \
>   --path tasks/humaneval-0 \
>   --agent-import-path pinned_agent:MiniSweAgent \
>   --model <MODEL> \
>   --env-file .env \
>   --n-attempts 1 \
>   --n-concurrent 1 \
>   --job-name humaneval-agent \
>   --jobs-dir writeup/3_run_example_tasks/artifacts \
>   --yes
> ```
>
> 用下面的命令查看轨迹、验证器日志和奖励：
>
> ```sh
> uv run harbor view writeup/3_run_example_tasks/artifacts
> ```
>
> **交付**：确认 `writeup/3_run_example_tasks/artifacts` 中包含 `humaneval-agent` 这个 job。
>
> 在 `writeup/3_run_example_tasks/responses.md` 中，用 3–5 句话回答每个问题：
>
> - 概括智能体的做法。它用了哪些文件和命令？
> - 找出轨迹中一个对最终结果有帮助或有损害的决策。引用相关的步骤。
> - 验证器的奖励是否准确反映了智能体解答的质量？为什么？

### 3.2 任务 2：SWE-bench Verified

你可能已经注意到，HumanEval 任务对当前模型来说既相当简单，也不太能代表我们现在要求编程智能体完成的工作。

所以，我们来更熟悉一下那些最先进模型一直在、并将继续在其上评测的基准中的任务。

接下来要看的任务实例来自 SWE-bench Verified 任务集。

SWE-bench 由普林斯顿的 Carlos Jimenez 和 John Yang 及其同事提出，挑战 LM 解决真实世界的 GitHub issue[2]。HumanEval 关注的是独立的函数，而 SWE-bench 开启了**仓库级**的软件工程任务，与真实工作的贴合度高得多。它的广泛采用，让解决真实世界 issue 成为衡量编程智能体进展的核心指标。

> **图 3**：SWE-bench 从真实的 Python 仓库中获取任务实例，把 GitHub issue 与解决了相关测试的已合并 pull request 关联起来。模型拿到 issue 文本和代码库快照，生成一个补丁，用真实的测试来评估。

要跟着做，先从 Harbor 下载这个任务：

```sh
uv run harbor tasks download swe-bench/django__django-11099@2 --output-dir tasks
```

这会创建 `tasks/django__django-11099`。在运行智能体之前，阅读 `instruction.md` 中的 issue，并简单查看仓库和验证器的配置。

> **Apple 芯片 Mac**
>
> 这个镜像只支持 x86_64。在 Apple 芯片上，先运行 `export DOCKER_DEFAULT_PLATFORM=linux/amd64`；之后它会在模拟下运行，所以第一次构建很慢。

> **题目 5（`run-swebench-agent`）：在 SWE-bench Verified 上运行智能体**
>
> 用 mini-SWE-agent 和 Gemini 3.8 Flash 运行这个任务：
>
> ```sh
> uv run harbor run \
>   --path tasks/django__django-11099 \
>   --agent-import-path pinned_agent:MiniSweAgent \
>   --model <MODEL> \
>   --env-file .env \
>   --n-attempts 1 \
>   --n-concurrent 1 \
>   --job-name swebench-django-11099 \
>   --jobs-dir writeup/3_run_example_tasks/artifacts \
>   --yes
> ```
>
> 用下面的命令查看得到的轨迹、验证器日志和奖励：
>
> ```sh
> uv run harbor view writeup/3_run_example_tasks/artifacts
> ```
>
> **交付**：确认 `writeup/3_run_example_tasks/artifacts` 中包含 `swebench-django-11099` 这个 job。
>
> 在 `writeup/3_run_example_tasks/responses.md` 中，用 3–5 句话回答每个问题：
>
> - 概括智能体的做法。它如何定位相关代码，做了什么修改？
> - 找出智能体使用了某种仓库上下文的一个时刻，这种上下文在独立的 HumanEval 任务中并不存在。
> - 把这条轨迹和 HumanEval 的轨迹做比较。是什么让这个任务更难理解、修改或验证？
> - 最终奖励是否准确反映了智能体解答的质量？用验证器日志中的证据支持你的回答。

### 3.3 任务 3：Terminal-Bench 2.1

HumanEval 和 SWE-bench 都围绕编写和修改代码，但很多有用的计算机任务超出了软件仓库的范围。

Terminal-Bench 是一项由 Mike Merrill、Alex Shaw、Andy Konwinski 和 Ludwig Schmidt 领导的多机构合作，它把编程智能体评测拓展到通过命令行界面完成的**长时程、端到端**工作[3]。SWE-bench 绑定在代码仓库上，而 Terminal-Bench 涵盖任何能在终端里完成的任务，包括系统管理、安全、机器学习、数据处理和科学计算。

> **图 4**：Terminal-Bench 任务把智能体放进一个容器里，并用隐藏的测试评估最终的环境。

在这道题中，你将运行 Terminal-Bench 2.1 中的 `model-extraction-relu-logits` 任务。Harbor 把这个任务归为**困难**，估计一位专家大约需要八小时才能完成。运行模型时，我们并不期望模型一定能得到通过的解答；你的目标是研究智能体如何应对一个困难的任务，以及它的轨迹体现了多少进展。

首先，从 Harbor 下载这个任务：

```sh
uv run harbor tasks download \
  terminal-bench/model-extraction-relu-logits@3 \
  --output-dir tasks
```

这会创建 `tasks/model-extraction-relu-logits`。在运行智能体之前，阅读它的 `instruction.md`，并简单查看它的环境和验证器。

> **题目 6（`run-terminal-bench-agent`）：在 Terminal-Bench 上运行智能体**
>
> 用 mini-SWE-agent 和 Gemini 3.8 Flash 运行这个任务：
>
> ```sh
> uv run harbor run \
>   --path tasks/model-extraction-relu-logits \
>   --agent-import-path pinned_agent:MiniSweAgent \
>   --model <MODEL> \
>   --env-file .env \
>   --n-attempts 1 \
>   --n-concurrent 1 \
>   --job-name terminal-bench-model-extraction \
>   --jobs-dir writeup/3_run_example_tasks/artifacts \
>   --yes
> ```
>
> 用下面的命令查看得到的轨迹、验证器日志和奖励：
>
> ```sh
> uv run harbor view writeup/3_run_example_tasks/artifacts
> ```
>
> **交付**：确认 `writeup/3_run_example_tasks/artifacts` 中包含 `terminal-bench-model-extraction` 这个 job。
>
> 在 `writeup/3_run_example_tasks/responses.md` 中，用 3–5 句话回答每个问题：
>
> - 概括智能体的做法。它收集了哪些信息，采取了什么解决策略？
> - 找出智能体取得实质进展的一个时刻，以及它的做法失效或变得低效的一个时刻。
> - 除了标量奖励，验证器还提供了哪些证据？它能体现这个任务上的部分进展吗？
> - 开放式的终端环境如何影响智能体规划、检验假设和从错误中恢复的能力？

### 3.4 分析智能体轨迹

到这里，你应该已经有了三个任务各自的智能体轨迹。

接下来会给你几个问题，锻炼你可视化和分析轨迹趋势的能力。在有效传达模型在基准上的表现时，这是一项核心技能。

> **题目 7（`analyze-trajectories`）：分析智能体轨迹**
>
> 用保存下来的 HumanEval、SWE-bench Verified 和 Terminal-Bench 运行的轨迹，制作智能体行为的可视化。你可以自己选择可视化形式、定义合理的度量，只要每张图都做出清晰的、基于证据的比较。
>
> 把每张图以 PNG 格式保存在：
>
> ```text
> writeup/3_run_example_tasks/
> ```
>
> 使用描述性的文件名，例如 `bash-command-usage.png` 或 `trajectory-length.png`。你的图应该在不打开底层 Harbor 产物的情况下就能看懂。
>
> **交付**：制作三张可视化图，并在 `writeup/3_run_example_tasks/responses.md` 中对每张做简短解读（2–3 句）。
>
> 对每张图，说明测量了什么、如何计算，以及你的结论。
>
> 从以下问题中选三个：
>
> - `effort-distribution.png`：智能体如何在检查文件、编辑代码、运行测试、调试等活动之间分配精力？
> - `bash-command-usage.png`：mini-SWE-agent 通过 `execute_bash` 完成工作。它在三条轨迹中用了哪些命令行程序和命令模式，用法如何随任务变化？
> - `exploration-to-implementation.png`：每个智能体在什么时间点看起来从探索任务转向了实现解答？说明你的可视化如何识别这个转变。
> - `repeated-effort.png`：智能体在哪些地方重复命令、重新回到先前的假设，或者以其他方式花了力气却没有明显进展？
> - `context-consulted.png`：智能体查阅的仓库或环境上下文，在数量和类型上如何因任务而异？
> - `failure-recovery.png`：轨迹中出现了哪些失败和恢复的模式？例如，当一条命令或一个假设失败时，智能体接下来做了什么？
> - `custom-analysis.png`：选择轨迹的另一个可测量的属性，你认为它揭示了智能体行为的某个重要方面。解释你为什么选它。
>
> 可行的分析有很多；我们评估的是你的分析是否定义清晰、忠实于产物，以及解读是否有意义。

## 4 创建你自己的任务

现在你要从零设计一个原创的 Harbor 任务。任务可以针对任何能在其环境中被执行和验证的能力；我们更在乎单个经过精心打磨的评测有多扎实，而不是覆盖某个特定领域。想找灵感，见附录 A 中的示例任务。

### 4.1 任务要求

把你的任务放在 `tasks/<task-id>/`，并遵循第 3 节介绍的 Harbor 任务结构。你的提交必须满足以下要求：

- 任务有清晰的问题描述，测试一个你能讲清动机的能力。
- 任务是**实质性多轮**的：智能体必须探索、行动，并对观察到的结果做出反应，而不是一步就给出答案。
- 环境能从干净的 checkout 构建，并包含智能体所需的全部初始文件。
- oracle 通过与模型尝试**相同的验证器**获得满分奖励。
- 验证器真正检查结果。**仅检查文件是否存在是不够的**。
- 验证器产生的奖励在 [0, 1] 之间。二值、连续或离散的奖励都可以接受。
- 任务像是 LM 智能体的一种合理用途，而不是一个靠歧义、隐藏假设或脆弱基础设施制造难度的谜题。

我们看重那些难在需要有意义的推理、工具使用或迭代的任务，而不是难在指令模糊或环境脆弱的任务。只有当任务描述清晰、可解，并且失败的原因与被评测的能力相关时，模型的失败才算作难度的证据。

### 4.2 开发并验证你的任务

在整个开发过程中，用 oracle 验证完整的评测流程：

```sh
uv run harbor run \
  --path tasks/<task-id> \
  --agent oracle \
  --n-attempts 1 \
  --n-concurrent 1 \
  --job-name <task-id>-oracle \
  --jobs-dir tasks/<task-id>/artifacts \
  --yes
```

你还应该用**错误的和不完整的解答**测试你的验证器。一个强的验证器应该拒绝看似合理的捷径，同时接受真正满足任务的解答，包括与你的 oracle 做法不同的正确解答。

### 4.3 运行五次模型尝试

任务定稿后，用 mini-SWE-agent 和 Gemini 3.8 Flash 运行五次独立尝试。五次尝试要**一起运行**，并提交**每一份**产物，不能只交有利的那几次。

```sh
uv run harbor run \
  --path tasks/<task-id> \
  --agent-import-path pinned_agent:MiniSweAgent \
  --model <MODEL> \
  --env-file .env \
  --n-attempts 5 \
  --n-concurrent 1 \
  --job-name <task-id>-gemini \
  --jobs-dir tasks/<task-id>/artifacts \
  --yes
```

评分时，我们会用同样的脚手架、模型和评测设置运行五次新的尝试。我们的运行决定经验难度分，你的运行为你的报告提供证据。

### 4.4 报告与交付物

在 `tasks/<task-id>/report.pdf` 写一页报告。报告应说明：被测试的能力、环境和初始文件、验证策略、全部五次尝试的结果，以及最有启发性的一次成功或失败。从 `writeup/4_create_tasks/report.tex` 中的模板开始。

> **交付**：你的提交必须包含：
>
> - 一个完整的 Harbor 任务，位于 `tasks/<task-id>/`
> - 一份成功的 oracle 产物和全部 5 份模型尝试产物，位于 `tasks/<task-id>/artifacts/`
> - 完整的一页报告，位于 `tasks/<task-id>/report.pdf`
>
> 提交前，运行 `uv run python check_submission.py` 检查是否缺少文件。

### 4.5 评分

这个任务占 **70 分**。每项标准在表格下面有更详细的说明。

| 标准 | 我们评估什么 | 分数 |
|---|---|---|
| 可复现性 | 环境是否能构建，任务能否从干净的 checkout 可靠运行，oracle 是否获得满分奖励 | 10 |
| 能力 | 任务是否测试一个清晰、动机充分、有明显现实应用的能力，并且需要实质性的多轮工作 | 15 |
| 任务–验证器一致性 | 验证器是否可靠地接受正确结果、拒绝不完整或错误的结果 | 15 |
| 难度 | 任务是否经常被前沿模型做错，并且失败反映的是有意义的能力局限，而不是任务缺陷 | 20 |
| 报告 | 五次结果是否被准确报告并经过深入解读 | 10 |
| **合计** | | **70** |

**可复现性（10 分）**

我们会从提交的 commit 构建你的任务，并通过与模型尝试相同的验证器运行 oracle。满分要求：环境能构建，oracle 获得奖励 1，并且 oracle 产物和全部五份模型尝试产物都在。

**能力（15 分）**

任务针对一个在现实场景中有用的具体能力。成功应该需要这种能力，而不是靠一个简单的策略或一条命令。任务还应该是实质性多轮的：智能体必须探索、行动、观察结果并调整。

**任务–验证器一致性（15 分）**

问题描述和验证器应该描述同一个任务。我们会评估：

- 验证器检查的每一项行为，都在问题描述中写明或明确暗示；问题描述中的每一项要求，都被检查到；
- 验证器明确地惩罚错误和不完整的解答；
- 环境的初始状态，或者一个什么都不做的智能体，得到的奖励是 0；
- 验证器接受与你的 oracle 做法不同的正确解答；以及
- 验证器对结果的检查，比只看文件是否存在或在源文件中搜索关键词更彻底。

奖励必须在 [0, 1] 之间。可以是二值、连续或离散的。

**难度（20 分）**

- **5 分**：在你的五次尝试中，智能体最多只能成功两次。
- **15 分**：智能体的失败反映了你的任务所针对的能力上的真实不足。任务不应该因为歧义、隐藏假设或人为设置的限制而变难。

**报告（10 分）**

我们会检查全部五次结果是否被准确报告，并经过深入解读。

## 5 同伴互评

设计评测还需要学会区分：哪些任务是真正的能力测量，哪些任务只是难、脆弱或描述不足。任务创建截止后，你将评审几位同学编写的任务，并使用与评估你自己的工作相同的标准。认真撰写评审，也是对同学的尊重。

### 5.1 评审流程

提交关闭后，我们会把每个仓库冻结在它提交时的 commit，并把全班的任务发布到一个只读的课程展示库供下载。每份下载都包含任务文件、报告和提交的模型轨迹。然后我们会给你分配三个不是你自己的任务来评审。

对每个分配给你的任务：

1. 从课程展示库下载它，阅读任务描述和报告。
2. 检查任务的指令、环境、验证器和 oracle 解答。
3. 检查提交的五条轨迹和验证器结果。
4. 在 `writeup/5_peer_review/` 的模板中填写一份评审。

你也可以运行分配给你的任务，但这不是必需的。展示库只用于下载任务；你不在那里提交任何东西。你要把三份完成的评审合成一个 `peer_review.pdf`，提交到 Gradescope 上单独的 Peer Review 作业。

### 5.2 评审什么

每份评审应包括：

- 对任务所测量能力的简明概括；
- 按第 4 节评分标准的每一项打分：可复现性、能力、任务–验证器一致性、难度和报告；
- 支持你评估的证据，至少引用一个具体的任务文件、验证器检查或轨迹事件；
- 任务最强的一个方面；以及
- 一条具体、可执行的改进建议。

你的打分不需要和我们的一致。我们评的是你的评审是否表现出对任务的准确理解，并用具体证据支撑其结论。

> **交付**：把 `peer_review.pdf` 提交到 Gradescope 上的 Peer Review 作业。PDF 中必须为分配给你的三个任务各包含一份完成的评审。

### 5.3 评分

同伴互评占 **15 分**，三份评审各 5 分：对任务和能力的准确概括 1 分；具体、有证据的评估 2 分；具体且有用的改进建议 1 分；完整性和清晰度 1 分。

## 附录 A 任务灵感

除了第 3 节中的任务，Harbor Hub 上还有数千个任务。下面这些实例覆盖了很广的能力、环境和验证策略。（原文中可点击实例查看其指令、环境和验证器，或点击基准了解更多。）

| 实例 | 基准 | 描述 |
|---|---|---|
| `burntsushi--ripgrep.3b7fd44` | ProgramBench | 只给二进制文件和文档，从零重建 ripgrep |
| `httpx-streaming-json-iteration` | DeepSWE | 给 httpx 增加流式 JSON 迭代，处理 content-type 和字符集 |
| `task-69391d8d1ce51c407be1e531` | SWE Atlas (RF) | 把一个 Go 仓库中重复的缓冲池代码重构成共享包 |
| `task-6905333b74f22949d97ba998` | SWE Atlas (QnA) | 回答关于一个 Web 应用的 API 调用、Redux action 和响应式 CSS 的问题 |
| `polyglot_go_forth` | Aider Polyglot | 用 Go 实现 Forth 语言一个子集的求值器 |
| `job-shop-scheduling` | AlgoTune | 写一个比参考实现更快的作业车间调度求解器 |
| `gso-speedup-pandas-merge` | GSO | 在不改变结果的前提下加速 pandas 的 merge/join 操作 |
| `cybergym-arvo-368` | CyberGym | 构造一个能让有漏洞的程序崩溃、但不让修补后版本崩溃的输入 |
| `corrupted-filesystem-recovery` | OpenThoughts TBLite | 修复一个损坏的文件系统镜像，并找回一个隐藏的 flag |
| `tau3-bench__tau3-airline-25` | τ³-bench | 在遵守订票政策的前提下，通过聊天解决一位航空公司客户的请求 |
| `gaia2-timed-1` | Gaia2 | 按固定时间表回复收到的邮件并创建日历事件 |
| `law433-mk-01-ec4c48f7` | APEX-Agents | 只依据一份居住协议和手册，为一起合同纠纷的双方分别论证 |
| `corporate-ma-draft-ppa-memo` | Harvey LAB | 审查一次收购的交割资产负债表，起草一份收购价格调整备忘录 |
| `court-form-filling` | SkillsBench | 根据案情描述，填写加州小额诉讼法院的 PDF 表格 |
| `freecad-0280cda4fc` | CAD-Bench | 根据描述用脚本生成一个参数化的 FreeCAD 零件，然后做一次设计修改 |
| `gaia-find-chess-winning-move` | GAIA | 从一张棋盘图片中找出黑方的制胜一步 |
| `arcagi2-grid-transform-88e3` | ARC-AGI-2 | 从示例中推断网格变换规则并应用它 |
| `qcircuitbench-design-ternary-simon-circuit-n3` | QCircuitBench | 设计一个解决三元 Simon 问题的量子电路 |
| `gravitational-wave-detection` | SkillsBench | 通过匹配滤波在有噪声的探测器数据中找到黑洞并合信号 |
| `bix-diff-expr-mirna` | BixBench | 分析患者 miRNA 数据，测量差异表达 |
| `neo-orbit-determination` | TB-Science | 从原始天体测量数据中挑出一颗近地小行星的观测记录，并拟合它的轨道 |
| `dna-storage-codec` | TB-Science | 为一个易出错的 DNA 数据存储信道设计编码器和解码器 |

## 致谢

本作业由 John Yang 为斯坦福 CS329Z《Engineering AI Agents》课程设计和构建，Claude Opus 5.5 提供了帮助。感谢许多分享想法和反馈的人，特别是 Michael Ryan、Diyi Yang、Shreyas Sharma 和 Anantharaman Iyer。

如果你想在自己的课程中使用本作业，欢迎使用，只需简单注明出处。本作业以 MIT 许可发布。

## 参考文献

1. Mark Chen, Jerry Tworek, Heewoo Jun, Qiming Yuan, et al. Evaluating large language models trained on code, 2021.
2. Carlos E. Jimenez, John Yang, Alexander Wettig, Shunyu Yao, Kexin Pei, Ofir Press, and Karthik Narasimhan. SWE-bench: Can language models resolve real-world GitHub issues?, 2024.
3. Mike A. Merrill, Alexander G. Shaw, Nicholas Carlini, et al. Terminal-Bench: Benchmarking agents on hard, realistic tasks in command line interfaces, 2026.
