# CS329Z Lecture 18 课堂笔记：编程智能体 —— 评测与智能体框架的共同演化

> 课程：Stanford CS329Z《AI 智能体工程》（Engineering AI Agents）2026 秋季 · 2026-11-30（Mon）「Coding & Software Agents」
> 讲者：John Yang（幻灯片署名 Diyi Yang、Michael Ryan、John Yang；本讲由 John Yang 主讲。他是 InterCode、SWE-bench、SWE-agent 的作者之一）
> 材料：[课程主页](https://cs329z.stanford.edu/) · 幻灯片 [slides.pdf](slides.pdf)（共 84 页，原址 https://web.stanford.edu/class/cs329z/slides/lecture18.pdf）· 中文幻灯片翻页浏览 [slides-zh/index.html](slides-zh/index.html)
> 课程阅读：https://arxiv.org/abs/2405.15793（SWE-agent）· https://arxiv.org/abs/2407.16741（OpenHands）· https://www.anthropic.com/engineering/claude-code-best-practices · https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
>
> 同系列：[上一讲：Lecture 17 智能体安全与风险](../17-agent-safety-guardrails/notes.md) · 下一讲：Lecture 19 个人智能体
>
> 整理说明：依据英文原声的本地转录稿和幻灯片原文整理；B 站分 P 标题写的是「Lecture 15」，实际是课程第 18 讲。讲者说，这一讲的论文大家做作业时多半都见过，听的重点是**这些工作为什么一个引出下一个**：评测怎样推动智能体设计，智能体又怎样推动更难的评测。

## 总结

1. **编程智能体的定义**：把 ReAct 落到终端里。环境是终端（CLI），动作是 bash 代码，观察是命令的标准输出和环境状态的变化。
2. **前史**：从 1950 年代的编译器、1960 年代起的程序合成（归纳式：从输入输出例子搜程序；演绎式：从形式规约推出程序），到 2010 年代「把自然语言当规约」、借用 BERT / ELMo 思路的神经方法（code2vec、NL2Bash、CodeBERT、CodeBLEU）。
3. **评测第一阶段**的三次转向：① 代码像不像不重要，要看能不能跑通（HumanEval、pass@k）；② 写代码是交互的，要给模型终端多轮修改（InterCode）；③ 面试题不代表真实软件工程，要用真实仓库的 issue（SWE-bench）。
4. **智能体框架（harness）**：直接把模型接进终端效果很差，SWE-agent 设计了「智能体-计算机接口」（专用编辑、带 linter 的编辑、搜索、文件查看器、上下文管理），同一模型从 1.31% 提到 12.47%。之后出现工作流派（AutoCodeRover、Agentless）、通用平台（OpenHands）、测试时搜索（SWE-Search）等；到 2025 年又回归简单：mini-SWE-agent 约 100 行，live-SWE-agent 让模型自己造工具。
5. **趋势**：harness 是补模型短板的临时支架；前沿实验室在多种 harness 上做后训练，模型把这些能力「吸收」进去，harness 就能变简单。评测和模型共同演化，新评测转向从零写代码库、训练模型、网络安全、主动找 bug，以及「任何能用代码做出来的制品」。

## 课程结构

| 部分 | 幻灯片 | 视频时间 | 内容 |
|---|---|---|---|
| 开场：什么是编程智能体 | p1–11 | 00:00–07:43 | 路线图；定义：ReAct + 终端；ProgramBench 轨迹示例 |
| 一、会写代码的机器：简史 | p12–25 | 07:43–20:51 | 编译器、程序合成（归纳 / 演绎）、软件的自然性、早期神经方法 |
| 二、评测第一部分 | p26–50 | 20:51–43:16 | 三个观察：HumanEval、InterCode、SWE-bench |
| 三、智能体 | p51–73 | 43:16–1:13:58 | SWE-agent 的接口设计与消融；之后的各种框架；回归简单 |
| 四、评测第二部分 | p74–82 | 1:13:58–1:21:37 | 评测与模型共生；SWE-bench 系列、Terminal-Bench、训练模型、从零写代码库、网络安全、主动找 bug |
| 总结 | p83–84 | 1:21:37–1:22:31 | 六条结论 |

---

## 开场：什么是编程智能体（p1–11）

### 路线图（p2）

![幻灯片 p02（中文）](slides-zh/p02.jpg)
[英文原图 p02](slides/p02.jpg)

| 部分 | 时长 |
|---|---|
| 什么是编程 / SWE 智能体 | 5 分钟 |
| 会写代码的机器：简史 | 10 分钟 |
| 会写代码的大模型：评测（一） | 30 分钟 |
| 会写代码的大模型：智能体 | 30 分钟 |
| 会写代码的大模型：评测（二） | 5 分钟 |

- 一句话：先在研究语境下把「编程智能体」定义清楚，再讲**评测和智能体设计怎样共同演化**，走到今天基于大模型的编程系统。
- 讲者说这是他在本课的最后一讲。前几周讲了数据、评测以及两者的关系，这一讲能看到「智能体、数据、评测」三条线在编程 AI 的不同阶段怎样交织。

### 定义：ReAct 落到终端里（p4–8）

- 路边到处是编程智能体的广告牌（p4）：OpenHands、Claude Code、Codex、Cursor、Devin、Factory、Muse Code、Antigravity、GitHub Copilot、xAI Grok Code。讲者说有一阵几乎每天都有新的编程 harness 出来。
- 回顾 **ReAct**（p5–6）：让模型给出动作、接收观察，在「动作-观察」循环里和环境交互。ReAct 只是概念框架，**没有规定**环境、动作、观察具体是什么。
- 本讲的定义（p7）：**编程智能体 = ReAct 的一个具体实例，环境是终端，动作空间是 bash 代码**。模型发 bash 命令，收到标准输出作为观察，也可以去环境里看哪些文件变了。
- 评测任务（p8）：凡是能在终端里完成的任务都行，例如修一个 GitHub issue（SWE-bench），或者从零写一个代码库（vibecoding）。早期评测范围窄，偏传统软件工程（写代码让单元测试通过）；后来这种设定被证明可以装进很多领域的任务。

![幻灯片 p04（中文）](slides-zh/p04.jpg)
[英文原图 p04](slides/p04.jpg)

![幻灯片 p05（中文）](slides-zh/p05.jpg)
[英文原图 p05](slides/p05.jpg)

![幻灯片 p06（中文）](slides-zh/p06.jpg)
[英文原图 p06](slides/p06.jpg)

![幻灯片 p07（中文）](slides-zh/p07.jpg)
[英文原图 p07](slides/p07.jpg)

![幻灯片 p08（中文）](slides-zh/p08.jpg)
[英文原图 p08](slides/p08.jpg)

### 一条轨迹的前三步（p9–11）

![幻灯片 p09（中文）](slides-zh/p09.jpg)
[英文原图 p09](slides/p09.jpg)

![幻灯片 p10（中文）](slides-zh/p10.jpg)
[英文原图 p10](slides/p10.jpg)

![幻灯片 p11（中文）](slides-zh/p11.jpg)
[英文原图 p11](slides/p11.jpg)

例子来自 **ProgramBench**（Yang 2026）：给模型一个目标可执行文件，让它写一个行为相同的代码库（讲者举例「比如复刻 ffmpeg」）。这里的目标是一个 ZIP 密码破解工具 `zip-password-finder`。

| 步 | 动作 | 观察到什么 |
|---|---|---|
| #1 | 「我先看看工作区」`ls -la` | 有 `.git`、`LICENSE`、`README.md`、`assets/` 和一个只有执行权限的 `executable` |
| #2 | `cat README.md; ls -la assets; head -30 LICENSE` | README：这是找出加密 ZIP 密码的工具，支持 ZipCrypto 和 AES，字典攻击、暴力破解、多线程 |
| #3 | `./executable --help; echo "RC=$?"; ./executable -V; ...` | 用法和全部选项（`--inputFile`、`--workers`、`--passwordDictionary`、`--charset`、`--minPasswordLen` 等） |

- 开头先四处看、读文档，然后开始调用可执行文件、试不同参数。写代码 → 拿到标准输出 → 代码也可能改变环境状态 → 重复。

---

## 一、会写代码的机器：简史（p12–25）

副标题：「AI 编程还不叫 AI 编程的时候」。讲者说这部分和大模型、智能体关系不大，但了解来龙去脉有用；想研究 AI 编程，应该知道这些早期工作。

### 从符号合成到神经代码生成（p13）

![幻灯片 p13（中文）](slides-zh/p13.jpg)
[英文原图 p13](slides/p13.jpg)

p13 是一张时间轴（1960–2021），纵轴是「规约」的四种形式：

| 规约形式 | 含义 | 时间轴上的代表 |
|---|---|---|
| 自然语言 | 你说要「什么」 | 「Code is natural」（Hindle 等 2012）、Hearthstone、Spider、CoNaLa、APPS、**HumanEval（2021）** |
| 例子和测试 | 你示范要「什么」 | Summers 的 LISP from I/O、遗传编程（Koza）、GenProg（修复）、FlashFill、DeepCoder、RobustFill |
| 形式规约 | 你证明要「什么」 | Green、Waldinger & Lee、Manna & Waldinger、KIDS（Kestrel）、Sketch |
| 代码 | 你写「怎么做」 | FORTRAN（Backus） |

- 整体趋势：编程系统从**符号**合成走向**神经**代码生成；规约越来越接近人说的话。

### 1950 年代：编译器（p14）

![幻灯片 p14（中文）](slides-zh/p14.jpg)
[英文原图 p14](slides/p14.jpg)

- 编译器常被看作第一种「会写代码的机器」：你用高级语言写程序，机器替你写出汇编。当时叫「自动编程」（Automatic Programming），图上是 Fortran → 汇编。
- 讲者的说法：编程语言一层层地给下一层做抽象，从指令集到 Fortran、C；「把一句高层描述变成可执行程序」的想法早就有，只是那时离自然语言还很远。

### 1960 年代起：程序合成（p15–19）

- **程序合成**（Program Synthesis）是编程语言（PL）领域的一个分支，最早尝试从规约自动生成程序。按规约分两种（p15）：

| | 演绎式 Deductive | 归纳式 Inductive |
|---|---|---|
| 输入 | 形式规约，如 `len(out) = len(in) = n`、`∀i < n: out[i] = in[n−1−i]` | 输入输出例子，如 `[1,2,3] → [3,2,1]`、`[7,4] → [4,7]` |
| 怎么得到程序 | 用定理证明或逐步求精推导出来 | 搜索一个能满足所有例子的程序 |
| 优点 / 缺点 | 构造即正确，但规约很难写 | 例子容易给，但程序可能过拟合这些例子 |
| 代表 | Green '69、Manna & Waldinger '80、KIDS '90 | Summers '77、FlashFill '11、DeepCoder '17 |

两种方式得到的是同一个程序：`def f(xs): return xs[::-1]`。

![幻灯片 p15（中文）](slides-zh/p15.jpg)
[英文原图 p15](slides/p15.jpg)

- **归纳合成**（p16–18）提出了「从例子编程」：给一堆输入输出对，生成程序，把问题建模成在程序空间里搜索。
  - p16：Summers《A Methodology for LISP Program Construction from Examples》（IBM），系统 THESYS 从例子构造递归 LISP 程序。
  - p17：Weimer 等《Automatically Finding Patches Using Genetic Programming》，用遗传编程自动修 bug。
  - p18 遗传编程的示意：目标是拟合 `1→2, 2→5, 3→10`。父代 1 `x·x+x` 只对 1 个，父代 2 `x+1` 也只对 1 个；交换两棵语法树里高亮的部分，得到子代 `x·x+1`，3 个全对。流程：给每个程序打分 → 留下最好的 → 交换片段、微调 → 重复。
  - 讲者补充的做法：先让程序满足第一个例子，再加入第二个，修改程序去满足它，一直到覆盖所有例子。
- **演绎合成**（p19，1980 年代）：输入形式规约（约束、不变量），一步步通过证明或保持正确性的改写推出程序，所以构造出来就是对的。图上是 Manna 和 Waldinger《A Deductive Approach to Program Synthesis》。讲者说它今天仍活跃在数学和形式化的领域里；比如把卫星送上月球这种高精度场景，不能靠几个例子，要能**证明**程序正确。

![幻灯片 p16（中文）](slides-zh/p16.jpg)
[英文原图 p16](slides/p16.jpg)

![幻灯片 p17（中文）](slides-zh/p17.jpg)
[英文原图 p17](slides/p17.jpg)

![幻灯片 p18（中文）](slides-zh/p18.jpg)
[英文原图 p18](slides/p18.jpg)

![幻灯片 p19（中文）](slides-zh/p19.jpg)
[英文原图 p19](slides/p19.jpg)

### 2010 年代：把自然语言当规约（p20–25）

- **《On the Naturalness of Software》**（Hindle 等，p20）：大部分软件也是「自然的」，和自然语言一样重复、可预测，可以用统计语言模型（n-gram）来建模。讲者说这篇对他和一些同行影响很大：编程语言越来越照顾人的可读性（Python 去掉了 Java 的样板代码），那么从自然语言规约到可运行程序的「最后一层」，也许能被补上。
- 方法开始变成神经网络（p21），既训练模型**像程序一样运行**（程序归纳，如 Neural Programmer-Interpreters），也训练模型**写程序**（程序合成，如 DeepCoder）。
- 到 2020 年前后，很多工作把早期语言模型（BERT、ELMo）的训练和评测方法搬到代码上（p22–25）：

![幻灯片 p20（中文）](slides-zh/p20.jpg)
[英文原图 p20](slides/p20.jpg)

![幻灯片 p21（中文）](slides-zh/p21.jpg)
[英文原图 p21](slides/p21.jpg)

| 工作 | 做什么 | 幻灯片里的例子 |
|---|---|---|
| code2vec（Alon 等 2018，p22） | 把代码变成向量，思路来自 word2vec | 一段反转数组的 Java 函数，模型预测函数名 `reverseArray` 77.34%、`reverse` 18.18%；表 1 是语义相近的方法名，如 `size` ≈ `getSize, length, getCount` |
| NL2Bash（Lin 等 2018，p23） | 从自然语言描述生成 bash 命令 | 「在当前目录树里找出包含 TODO 的 .java 文件并打印文件名」对应 `grep -l "TODO" *.java` 等三种写法 |
| CodeBERT（Feng 等 2020，p24） | 在「自然语言-代码」对上预训练的编码器 | 函数文档的第一段当作自然语言；NL 生成器、代码生成器 + 判别器的替换词检测预训练 |
| CodeBLEU（Ren 等 2020，p25） | 把 BLEU 改造成适合代码的指标 | CodeBLEU = α·n-gram 匹配（BLEU）+ β·加权 n-gram 匹配 + γ·语法 AST 匹配 + δ·语义数据流匹配 |

![幻灯片 p22（中文）](slides-zh/p22.jpg)
[英文原图 p22](slides/p22.jpg)

![幻灯片 p23（中文）](slides-zh/p23.jpg)
[英文原图 p23](slides/p23.jpg)

![幻灯片 p24（中文）](slides-zh/p24.jpg)
[英文原图 p24](slides/p24.jpg)

![幻灯片 p25（中文）](slides-zh/p25.jpg)
[英文原图 p25](slides/p25.jpg)

- 讲者特别说明：这时离「智能体」阶段还很远，还在 seq2seq 时代。NL2Bash 作为基准，模型不在环境里试错，只是直接生成命令，再和标准答案做模糊文本匹配来打分。
- 讲者顺带提到：编码器模型多用于代码检索（把自然语言和代码都放进向量空间比相似度）；编码器-解码器模型开始做「填空」，Daniel Fried 在 Meta 时提出 **fill-in-the-middle**（同时看空白前后的代码来补中间），代码是展示这个目标效果的好场景。
- 讲者还提到，Terminal-Bench 最初由斯坦福的 Ludwig Schmidt 提出时，他一度觉得和 NL2Bash 差不多，后来发现完全不同、好得多。

---

## 二、评测第一部分（p26–50）

### 起点：2020 年前后的状况（p27）

![幻灯片 p27（中文）](slides-zh/p27.jpg)
[英文原图 p27](slides/p27.jpg)

- 已经有能建模、能生成程序的神经方法：code2vec、CodeBERT 把代码和查询变成向量；CodeXGLUE、CodeT5、PLBART 做自然语言到代码。
- 生成式方法一般用「输出程序和参考程序的文本相似度」来评，比如 CodeBLEU。
- 接下来是一连串观察，把评测从「简单程序的语义相似度」推到「在 GitHub 仓库上按执行结果评测」。讲者请大家关注的是**这些工作为什么一个引出下一个**，并鼓励想做代码方向的同学以后发表自己的编程基准。

### 观察一：代码像不像其实不重要（p28–33）

**写法很不同，目的可以一样**（p29），反过来，很像的代码也可能是错的：

| | 参考答案（迭代） | 候选 A（递归） | 候选 B（差一错误） |
|---|---|---|---|
| 和参考答案的 BLEU | — | 23 | **86** |
| 跑测试 `factorial(5)` | 120 | 120，**通过** | 24，**失败**（应为 120） |

- 候选 B 的循环写成 `range(2, n)`，漏了 n 本身。如果是面试，面试官会说你漏了一个重要的边界情况。讲者补充：Python 里少一个符号，代码就跑不起来，再相似也没用；这种指标既不能代表正确性，也不适合拿来爬坡。

![幻灯片 p29（中文）](slides-zh/p29.jpg)
[英文原图 p29](slides/p29.jpg)

**讲者的延伸：「像人写代码」还是「把任务做对」**
- 设计方法时要想清楚：你在乎代码和人写的一样，还是在乎它解决问题？两者没有绝对的对错。
- 例子：大约一年前，用户抱怨 Claude Code 往代码里塞太多 try-except。讲者转述的推测是：后训练时 RL 让模型很想「不出错、不暴露错误」，结果它只是**压住了报错，没解决问题**。这说明奖励信号不对或有漏洞时，模型会出现怪行为。

**HumanEval**（p30–32）
- OpenAI 2021 年的论文《Evaluating Large Language Models Trained on Code》（Mark Chen 等）。讲者提醒：当时的 Codex 指 OpenAI 发布的一个代码模型，不是今天那个编程 harness；HumanEval 随 Codex 一起发布。
- 关键转变：**用执行来评测**。任务是从 docstring 生成独立的 Python 函数，用**单元测试**自动判断对错；数据集有 **164 道**原创编程题，考语言理解、算法和简单数学，有些相当于简单的软件面试题（p31）。
- 题目难度是简单到中等的技术面试题（p32），例如：给一个非空整数列表，返回所有偶数位置上的奇数元素之和；`solution([5, 8, 7, 1]) ==> 12`。

![幻灯片 p30（中文）](slides-zh/p30.jpg)
[英文原图 p30](slides/p30.jpg)

![幻灯片 p31（中文）](slides-zh/p31.jpg)
[英文原图 p31](slides/p31.jpg)

![幻灯片 p32（中文）](slides-zh/p32.jpg)
[英文原图 p32](slides/p32.jpg)

**同一道题，模型每次写的都不一样**（p33）
- 所以 HumanEval 形式化了 **pass@k**：每题生成 n ≥ k 个样本（论文里 n = 200，k ≤ 100），数出通过测试的 c 个，用无偏估计 pass@k = E[1 − C(n−c, k) / C(n, k)]。
- 讲者：这和是不是智能体无关，是语言模型本身带来的。符号方法基本是确定的；神经方法只生成一次方差太大，所以要多生成、再用一个和顺序无关的公式算「k 次里至少解出一次」的概率。这也是作业里要多跑几次的原因。
- 表 1 里的数（HumanEval）：

| 模型 | pass@1 | pass@10 | pass@100 |
|---|---|---|---|
| GPT-Neo 2.7B | 6.41% | 11.27% | 21.37% |
| GPT-J 6B | 11.62% | 15.74% | 27.74% |
| TabNine | 2.58% | 4.35% | 7.59% |
| Codex-300M | 13.17% | 20.37% | 36.27% |
| Codex-12B | 28.81% | 46.81% | 72.31% |

- 讲者感慨：五年前模型在简单的 LeetCode 题上只有十几到三十几的通过率，现在已经能从零写很复杂的东西。

![幻灯片 p33（中文）](slides-zh/p33.jpg)
[英文原图 p33](slides/p33.jpg)

### 观察二：写代码是交互的（p34–41）

- 人写代码是「写 → 运行 → 修改」的循环；评测模型也应该放在**有执行反馈的多轮循环**里（p34）。
- HumanEval、APPS、MBPP 都是「函数补全」式任务（p35）：题目进、代码出、跑测试，没有交互。图是 APPS（Hendrycks 等 2021）的 H-Index 例题。讲者的比喻：就像不让你碰电脑，直接在黑板上写归并排序，只有一次机会。
- 所以要用 ReAct 范式，给模型一个**终端环境**去改进答案（p36）：**InterCode**（John Yang、Akshara Prabhakar、Karthik Narasimhan、Shunyu Yao，Princeton）。摘要（p37）：现有编程基准大多把问题当成静态的「指令到代码」转换，容易错误累积，生成的代码和最终执行环境脱节；InterCode 把交互式编程做成标准的强化学习环境，**代码是动作，执行反馈是观察**。
- 做法（p38–39）：
  - **单轮**：初始消息（「你在帮用户操作 MySQL 数据库，请给出正确的 SQL」）+ 问题 → 模型给一个动作 → 只评测第一个动作。
  - **ReAct**：模型交替输出思考和动作，环境返回标准输出，最多 n 轮；思考链结束或超过 n 轮就终止。
  - 基础设施：Dockerfile + 数据集 + 奖励函数 → 初始化 InterCode 环境（执行上下文、执行处理器、数据管理器、奖励函数）；`step(action) → reward, observation, done, info`。
- InterCode 把 MBPP、HumanEval、NL2Bash，以及当时流行的 Bird SQL（自然语言转 SQL）都装进了终端。讲者说：SWE-bench 和 Terminal-Bench 之前就有 InterCode；当时最难的反而是接线：把 GPT 的调用接到终端里，远不像今天有 Harbor 和 Dockerfile 这么顺手。

![幻灯片 p35（中文）](slides-zh/p35.jpg)
[英文原图 p35](slides/p35.jpg)

![幻灯片 p36（中文）](slides-zh/p36.jpg)
[英文原图 p36](slides/p36.jpg)

![幻灯片 p37（中文）](slides-zh/p37.jpg)
[英文原图 p37](slides/p37.jpg)

![幻灯片 p38（中文）](slides-zh/p38.jpg)
[英文原图 p38](slides/p38.jpg)

![幻灯片 p39（中文）](slides-zh/p39.jpg)
[英文原图 p39](slides/p39.jpg)

- **结果：有终端可以写和调试时，模型在所有任务上都更好**（p40，InterCode-Bash，单轮 vs. 「再试一次」n = 10，四个文件系统，All 列）：

| 模型 | 单轮 | 再试一次 |
|---|---|---|
| text-davinci-003 | 24.6 | 38.7 |
| gpt-3.5-turbo | 34.5 | 46.5 |
| gpt-4 | 34.0 | 48.5 |
| text-bison-001 | 17.0 | 22.5 |
| chat-bison-001 | 17.7 | 19.2 |
| Vicuna-13B | 16.0 | 24.5 |
| StarChat-16B | 17.7 | 23.7 |

![幻灯片 p40（中文）](slides-zh/p40.jpg)
[英文原图 p40](slides/p40.jpg)

- 讲者自己指出的不公平之处：「再试一次」（Try Again）其实就是 ReAct 设定，取这个名字是因为会给一点提示，告诉模型「答案不对，继续改」（但不说错在哪）。严格的审稿人会觉得这不太公平，但数字说明迭代有帮助。
- **另一个结论**：提升有限（四十几到六十左右，远不到一百），说明**当时的模型还没准备好应对交互式设定**。这正是 Carlos 在 SWE-bench 嘉宾讲座里说的：做 SWE-agent 时要大量「调教」提示词和观察，把终端输出包装得更像对话，因为模型是按聊天训练的。这些基准暴露问题后，前沿实验室开始专门为这类设定训练，问题就消失了。
- p41：成功率随交互轮数变化（InterCode-Bash、InterCode-SQL）。较弱的模型几轮后就平了，GPT-4 一直在涨（SQL 上从约 10% 涨到 70% 以上）。讲者说这其实是很早的**测试时计算**曲线；后来人们看到「跑一百次有时能解出来」，才想到能不能调整权重让模型更偏向正确解，这也是 GRPO 等方法受关注的一个来源。

![幻灯片 p41（中文）](slides-zh/p41.jpg)
[英文原图 p41](slides/p41.jpg)

> **问：多轮交互怎样给奖励？**
> 答：这是过程奖励和结果奖励的问题。结果奖励只看最后对不对；过程奖励还要看做法对不对，比如给轨迹打分。在编程领域，目前**结果奖励**用得更多。加过程奖励时，RL 压力下容易出怪行为：比如按文档行数给奖励，模型就会写一大段废话来拿奖励。想让模型「像人一样做」（代码更可读）的话，过程奖励可能有用，但现在主要还是结果奖励。
>
> **问：客服这类多轮对话怎样设计奖励？**
> 答：可以看 τ-bench，它就是这种设定，用的仍是结果奖励：检查请求有没有被满足。比如用户要取消订单，就去订单数据库里看这个订单号的状态是不是「已取消」，可以用单元测试表示。τ-bench 没有规定「十轮内完成」或「对客户要礼貌」；讲者说主流基准很少这样做，因为大家不喜欢基准规定**怎么做**。

### 观察三：现有题目不反映真实软件工程（p42–49）

- 好吧，HumanEval 确实反映了真实编程的一个环节：**面试**（p43，LeetCode 第 3 题「无重复字符的最长子串」）。讲者开玩笑：过了归并排序那关拿到工作后，但愿你不用再写第二次，因为那多半意味着你又在面试了。

![幻灯片 p43（中文）](slides-zh/p43.jpg)
[英文原图 p43](slides/p43.jpg)

- **真实的软件工作是什么样**（p44，scikit-learn 仓库的依赖图）：

| 真实代码库有 | 带来的挑战 |
|---|---|
| 大量 API 和功能 | 非常长的上下文 |
| 复杂的依赖图 | 找出 bug 和要改的位置 |
| 大量文档 | 理解函数之间的关系 |
| 很多维护者，更多用户 | 遵守代码结构和风格 |
| | 不同的解法有不同的后果，还有很多很多 |

![幻灯片 p44（中文）](slides-zh/p44.jpg)
[英文原图 p44](slides/p44.jpg)

- 开源开发的一个例子（p45）：v1.1 发布后有人提了 issue #14363「ascii.qdp 假设 QDP 命令是大写」（QDP 本身不区分大小写）；随后一个 PR「让 ascii.qdp 不区分大小写」合并进来，写明 Fixes #14363，之后发布 v1.2。一个 issue 加上修复它的 PR，就是一对天然的任务和答案。

![幻灯片 p45（中文）](slides-zh/p45.jpg)
[英文原图 p45](slides/p45.jpg)

- **能不能把 issue-PR 对变成编程任务？**（p46–48）这就是 SWE-bench（Jimenez 等 2023）：给模型 issue 文本和代码库快照，模型生成补丁，用真实测试评测（修复前失败、修复后通过）。
  - 一个任务实例（p47）：sympy/sympy 的 issue 17006，问题是用 `lambdify` 处理含单位矩阵的表达式时结果出错；有测试补丁和标准补丁（Gold Patch）。
  - 数据集统计（p48）：来自 12 个流行的 Python 仓库，任务最多的是 django（850）、sympy（386）、scikit-learn（229）、sphinx（187）、matplotlib（184）。

| 属性 | | 均值 | 最大值 |
|---|---|---|---|
| issue 文本 | 长度（词） | 195.1 | 4477 |
| 代码库 | 文件数（不含测试） | 3,010 | 5,890 |
| | 行数（不含测试） | 438K | 886K |
| 标准补丁 | 改动行数 | 32.8 | 5888 |
| | 改动文件数 | 1.7 | 31 |
| | 改动函数数 | 3 | 36 |
| 测试 | 修复后才通过的测试数 | 9.1 | 1633 |
| | 测试总数 | 120.8 | 9459 |

![幻灯片 p46（中文）](slides-zh/p46.jpg)
[英文原图 p46](slides/p46.jpg)

![幻灯片 p47（中文）](slides-zh/p47.jpg)
[英文原图 p47](slides/p47.jpg)

![幻灯片 p48（中文）](slides-zh/p48.jpg)
[英文原图 p48](slides/p48.jpg)

- 讲者强调 SWE-bench 的另一个价值：**能规模化**。手工写题（像 Terminal-Bench 那样十几个人一人一天写一道）当然可行，但当时 MMLU、SuperGLUE 都是成百上千题；而 GitHub 上天然有大量 issue-PR 对，可以批量造环境。今天模型已经很大，这一点容易被忽略，但在模型只有几百万参数的年代它很重要。
- **模型在这个任务上非常吃力**（p49，2023 年 9 月的结果）：

| 模型 | 解决率 % | 补丁能应用 % |
|---|---|---|
| Claude 3 Opus | **3.79** | 46.56 |
| Claude 2 | 1.97 | 43.07 |
| ChatGPT-3.5 | 0.17 | 26.33 |
| GPT-4-turbo | 1.31 | 26.90 |
| SWE-Llama 7b | 0.70 | 51.74 |
| SWE-Llama 13b | 0.70 | **53.62** |

  - 右图：Claude 2 的表现随输入长度、issue 长度变长而下降。
  - 讲者说，有了整个代码库后多出一个子问题：**先定位，再修复**；早期模型大约 90% 的轨迹在代码库里漫无目的地翻，找不到要改的地方。这就是 Carlos 说的「SWE-bench 是一个长上下文评测」。到 2025 年模型分数非常高后，大家就不再用 SWE-bench Verified 了，但在那之前它很适合追踪进步。

![幻灯片 p49（中文）](slides-zh/p49.jpg)
[英文原图 p49](slides/p49.jpg)

### 评测第一部分小结（p50）

| | 起点（2020） | 到了（2024） |
|---|---|---|
| 模型怎么做 | 从自然语言提示直接生成程序 | 在终端环境里编写、开发解法 |
| 怎么评测 | 输出和参考答案的语义相似度 | 输出能否通过一组隐藏的单元测试 |

讲者的总结：评测的**打分方式、设定、题目本身**都变得更交互、更真实、更难。

---

## 三、智能体（p51–73）

### 模型怎样接触环境，决定了表现（p52）

![幻灯片 p52（中文）](slides-zh/p52.jpg)
[英文原图 p52](slides/p52.jpg)

- 接着上面的小结：模型的表现很大程度上取决于它**怎样接触环境**。能不能设计中间的「脚手架」来提高表现？
- 讲者的时间线：2024 年是编程智能体 harness 诞生的一年，大家研究 harness 该长什么样、该有哪些工具；2025 年开始「让 harness 改进自己」（Darwin Gödel Machine、斯坦福的 Meta-Harness），并生成大量轨迹让模型学会用 harness 解题。
- 讲者对 RSI（递归自我改进）的解读：它是从 harness 开发开始的，先在离评测、离推理最近的一层看能不能递归改进 harness；有了信心后再往前推到后训练（PostTrainBench 这类评测出现），现在已推到预训练。所谓「AI 做 AI 研究」，就是编程智能体去改进 harness、后训练或预训练。

### SWE-bench 最初的基线是 RAG（p53）

![幻灯片 p53（中文）](slides-zh/p53.jpg)
[英文原图 p53](slides/p53.jpg)

- 给定 issue，用稀疏检索器（BM25）找出相关文件，让模型直接改这些文件，生成补丁；模型**不能迭代**。讲者对比作业一：作业一里模型是把检索当工具用的智能体，这里只是检索一次再生成。
- 论文还微调了自己的模型：CodeLlama-Python 7/13b（在代码和 Python 上微调过的 Llama 2）+ SWE-bench-train（37 个仓库、19000 个 issue-PR 对）→ 用 LoRA 微调，序列最长 30K token，Flash Attention 加多 GPU 序列处理 → SWE-Llama 7b / 13b。
- 原论文里模型要直接生成 `git diff` 格式的补丁，这个格式很难写；有了 SWE-agent 以后，模型直接改代码库，补丁由框架用 `git diff` 生成。

### 为什么不直接把 GPT-4 接进终端？（p54–55）

- 最简单的做法：模型给 bash 动作，标准输出原样还给模型。左图是例子：模型 `pwd`、`ls`、`find /testbed -type f -name '*.txt'`……最后 `submit`。
- 问题是**模型很难看懂原始的终端输出**。人做软件靠 bash、VS Code、vim 这些工具，可模型用不了它们。为什么？

![幻灯片 p54（中文）](slides-zh/p54.jpg)
[英文原图 p54](slides/p54.jpg)

- 模型和人、和普通软件用户不同（p55）：

| 模型的特点 | 设计上的含义 |
|---|---|
| 在环境里一步一步离散地操作 | 每一步的命令和反馈都要设计好 |
| 对嘈杂的输入很敏感 | 反馈要精简、结构化 |
| 不能依赖图形界面和视觉信息 | 只能通过文本交互 |
| **但**，人用的很多功能对它也有用 | 搜索、文件查看、编辑这些功能可以做成模型友好的版本 |

- 讲者讲的一个早期轨迹（ChatGPT 3.5）：模型 `rm` 了一个文件，终端没有任何输出，框架把空输出原样传回去；模型以为是对话里用户不说话，「用户一定生我的气了，我得再删一次」，十轮之后「我已经试着删了十次，用户还是不说话，我做得太糟了」。修复办法很简单：输出为空时告诉模型「（没有标准输出）」。讲者说这说明：模型换到新环境里表现差，通常是因为**动作不合适**或**没正确接收观察**；harness 是第一道防线，用来施加这些干预。

![幻灯片 p55（中文）](slides-zh/p55.jpg)
[英文原图 p55](slides/p55.jpg)

### SWE-agent：智能体-计算机接口（p56–57）

![幻灯片 p57（中文）](slides-zh/p57.jpg)
[英文原图 p57](slides/p57.jpg)

- **SWE-agent**（Yang 等 2024）：把 InterCode 的 ReAct 编程循环用到 SWE-bench 上（p56）。
- 结构：LM 智能体 ↔ **智能体-计算机接口**（ACI）↔ 计算机（终端、文件系统）。ACI 提供**模型友好的命令**（浏览仓库、搜索文件、使用文件查看器、编辑行）和**模型友好的环境反馈**。
- 术语（p57）：「智能体-计算机接口」「harness」「脚手架（scaffold）」「智能体」**指的是同一个东西**：促成模型和终端环境交互的接口。

### 为什么原版 InterCode 在这里不行（p58–60）

**编辑**（p58，sympy 24102：`parse_mathematica` 不能解析希腊字母）

| 策略 | 发生了什么 | 结论 |
|---|---|---|
| 只用 bash | 用 `cat` 看文件（还有 1075 行被省略），用 `sed -i` 加映射，要写一堆反斜杠转义；`sed` 没有输出，模型以为没理解对，又写 Python 脚本去改 | 失败模式：① 没有标准输出让模型不确定；② `cat` 把上下文窗口塞满；③ 模型要自己记住很多状态（行号、改前改后） |
| 编辑函数 `edit 1055:1058 [代码] end_of_edit` | 按起止行号替换 | |
| 　没有 linter | 改出了缩进错误，文件已经坏了 | 自己造成的编辑错误很难恢复 |
| 　有 linter | 「你的修改引入了新的语法错误 E999 IndentationError，修改**没有生效**，请修正编辑命令再试」，并展示改前改后 | 「以模型为中心」的编辑：① 显示改前改后；② 防止错误 |

- 讲者补充细节：`sed` 对空格很苛刻，要用分隔符和反斜杠，模型很难写对，而且模型当时还不擅长在长文件里找准位置。改成按行号编辑后成功率上去了，但模型又搞不清 1055 到 1058 是**含头含尾**还是不含尾、后面的行会怎样，于是引入新 bug；所以给编辑加上自动的 Python linter，有语法错误就拦下。失败案例也有：有条轨迹连着写了 17 个右花括号，一直犯同一个错。

![幻灯片 p58（中文）](slides-zh/p58.jpg)
[英文原图 p58](slides/p58.jpg)

**搜索**（p59，pvlib-python 1224：不该能用空数组创建 PVSystem）

| 策略 | 发生了什么 | 结论 |
|---|---|---|
| 只用 bash | 先 `ls` 列出所有文件，再 `cd pvlib/` | 失败模式：① 反复 `ls` + `cd`；② `grep`、`find` 返回的结果数极端（太多或太少） |
| 搜索 V1 | `search_all "PVSystem"` 返回第 1/15 条结果，模型用 `next` 一条条翻 | 智能体一直 next、prev，直到翻完所有结果 |
| 搜索 V2 | `search_dir "class PVSystem"` 一次给出全部匹配（1 个），模型直接 `open` | 「以模型为中心」的搜索：① 结果一次性给全；② 结果太多就让模型换个更精确的词重试 |

![幻灯片 p59（中文）](slides-zh/p59.jpg)
[英文原图 p59](slides/p59.jpg)

**上下文管理**（p60）
- 当时的模型（Claude 3 Opus、GPT-4 Turbo）常出现**连锁失败**：一个错误引出下一个。
- 早期研究把**上下文管理**当作防止这类错误的干预手段；从历史里删掉出错的动作，似乎有助于提高表现。
- 右图是 SWE-agent 的上下文结构：系统提示（描述设定、给出说明、命令文档）→ 示范（一条完整的成功轨迹）→ issue 描述 → 「思考 / 动作」与环境响应交替 → 提交 → 补丁文件。其中**格式出错的旧动作被删掉**，**旧观察被折叠**，**没有输出时明确告诉模型**。
- 讲者：保留「犯错并恢复」的记录，模型能回头参考；但也可能让模型过拟合，以为「先犯错再改」才是对的做法。两种都有道理。现在模型强多了，这已经不是问题；但今天更复杂的记忆设计，很多选择也写在 harness 里。

![幻灯片 p60（中文）](slides-zh/p60.jpg)
[英文原图 p60](slides/p60.jpg)

### 结果与消融（p61–62）

**主结果**（p61，SWE-bench 全集 2,294 题和 Lite 子集）：

| 设定 | 模型 | SWE-bench 解决率 % | 平均成本 $ | Lite 解决率 % | 平均成本 $ |
|---|---|---|---|---|---|
| RAG | GPT-4 Turbo | 1.31 | 0.13 | 2.67 | 0.13 |
| | Claude 3 Opus | 3.79 | 0.25 | 4.33 | 0.25 |
| 只用 shell 的智能体 | GPT-4 Turbo | – | – | 11.00 | 1.46 |
| | 　不带示范 | – | – | 7.33 | 0.79 |
| SWE-agent | GPT-4 Turbo | **12.47** | 1.59 | **18.00** | 1.67 |
| | Claude 3 Opus | 10.46 | 2.59 | 13.00 | 2.18 |

- 同一个模型从 1.31% 提到 12.47%，提升幅度和 InterCode 当年看到的增益相呼应。讲者说这是 2024 年初，Devin 刚发布不久，编程智能体从这时真正起飞；做自己的 harness 时，正是这些设计决定决定了 harness 的好坏。

![幻灯片 p61（中文）](slides-zh/p61.jpg)
[英文原图 p61](slides/p61.jpg)

**消融**（p62，SWE-bench Lite，⭐ 是 SWE-agent 的默认设置）：

| 编辑 | | 搜索 | | 文件查看器 | | 上下文 | |
|---|---|---|---|---|---|---|---|
| edit 动作 | 15.0（↓3.0） | 汇总结果 ⭐ | 18.0 | 30 行 | 14.3（↓3.7） | 只留最近 5 条观察 ⭐ | 18.0 |
| 带 linting ⭐ | 18.0 | 迭代翻页 | 12.0（↓6.0） | 100 行 ⭐ | 18.0 | 完整历史 | 15.0（↓3.0） |
| 不能编辑 | 10.3（↓7.7） | 不能搜索 | 15.7（↓2.3） | 整个文件 | 12.7（↓5.3） | 不带示范 | 16.3（↓1.7） |

- 文件查看器有一个「刚刚好」的长度：太短看不到上下文，1000 行的文件整个 `cat` 出来又会把模型淹没。讲者说：现在去看 Codex 的轨迹，模型自己就会先 `wc` 数行数，或者 `cat 文件 | head -100 | tail -50` 只看一段。harness 层的设计，在后训练之后变成了**模型自己的行为**。

![幻灯片 p62（中文）](slides-zh/p62.jpg)
[英文原图 p62](slides/p62.jpg)

> **问：写论文时主实验和消融怎么做？用什么分数判断主实验够好？消融会不会干扰主实验？**
> 答：先做主结果，这是论文的核心。智能体相关的实验建议跑 3–5 次，给出置信区间，别人想知道重跑一次会差多少。这里的消融因为太贵，只在一部分评测集上做：大约 300 题的子集，跑了约 5 次，说明增益是真的，不是运气。现在条件好了，可以在全集或部分测试集上改变主表设置的关键部分来做消融。

**分析轨迹**（p63）
- 左图：SWE-agent + GPT-4 在解出的任务里，每一轮调用各种动作的频率（286 条轨迹）。第一轮通常只做两件事：**搜索**（按 issue 找问题在哪），或 **create**（新建文件）：很多 issue 带了复现代码，模型把它放进新的 Python 文件里运行，先复现问题。
- 右图：SWE-agent + GPT-4 Turbo 没解出的任务里失败模式的分布（用 LM 自动标注）：实现不正确 39.9%、编辑后没能恢复 23.4%、没找到要改的位置 12.9%、实现过于针对特例 12.1%，其余是放弃太早、没能复现、超时、没找到相关文件等小类。
- 讲者鼓励做轨迹分析：它能证明模型不是在瞎试，而是有结构、有意义地在做事。今天还要考虑安全，每天几百万条 rollout 时，怎样做**大规模轨迹监控**是值得想的问题。

![幻灯片 p63（中文）](slides-zh/p63.jpg)
[英文原图 p63](slides/p63.jpg)

### 脚手架创新大爆发（p64–72）

- 2024 年起，脚手架创新一个接一个：表现更好、成本更低、工具更强（p64，LLMStats 上 SWE-bench Verified 的进度图）。
- 2024 年到 2025 年初，研究者同时在做**基于智能体**和**基于工作流**的系统；到 2025 年中，几乎所有 AI 编程系统都是基于智能体的（p65）。讲者说：SWE-agent 式的系统完全交给模型决定，没有规定流程；工作流式系统规定「第一阶段找文件，第二阶段……」。模型变强后，智能体式更流行，但两者仍值得比较。

![幻灯片 p64（中文）](slides-zh/p64.jpg)
[英文原图 p64](slides/p64.jpg)

![幻灯片 p65（中文）](slides-zh/p65.jpg)
[英文原图 p65](slides/p65.jpg)

| 工作 | 路线 | 要点 |
|---|---|---|
| AutoCodeRover（Zhang 等 2024，p66） | 工作流，偏 RAG | 但严格约束搜索过程。上下文检索阶段：调用代码搜索 API 收集上下文，分析结果，判断够不够；够了得到「有 bug 的位置」。补丁生成阶段：生成补丁，检查能否应用，不能就重试 |
| OpenHands（Wang 等 2024，p67） | 类似 SWE-agent | 更广的工具集，更大范围的评测（软件、网页、杂项任务）。三部分：智能体抽象、记录所有动作和观察的事件流、执行动作的运行时（Docker 沙箱、Bash、Jupyter、浏览器）。问题：**编程智能体 = 通用智能体？** |
| Agentless（Xia 等 2024，p68） | 工作流 | SWE-agent 让模型决定每一步；Agentless 把决定全部去掉，固定为「定位 → 修复 → 验证」，表现仍有竞争力，成本只是零头 |
| SWE-Search（Antoniades 等 2024，p69） | 测试时搜索 | SWE-agent 只走一条轨迹；SWE-Search 用蒙特卡洛树搜索探索多条，走进死路能回退，用更多测试时计算换更好的结果。SWE-bench Lite 上 5 个模型平均提升 23% |
| mini-SWE-agent（Lieret 等 2025，p70） | 回归简单 | SWE-agent 主张模型需要专门的接口；mini-SWE-agent 说明模型够强以后，**大约 100 行、只用 bash** 的脚手架就够了。「回到 InterCode！」在 SWE-bench Verified 上超过 74% |
| live-SWE-agent（Xia 等 2025，p71） | 自我演化 | 建在 mini-SWE-agent 之上，模型能在解题过程中**自己合成工具** |

![幻灯片 p66（中文）](slides-zh/p66.jpg)
[英文原图 p66](slides/p66.jpg)

![幻灯片 p67（中文）](slides-zh/p67.jpg)
[英文原图 p67](slides/p67.jpg)

![幻灯片 p68（中文）](slides-zh/p68.jpg)
[英文原图 p68](slides/p68.jpg)

![幻灯片 p69（中文）](slides-zh/p69.jpg)
[英文原图 p69](slides/p69.jpg)

![幻灯片 p70（中文）](slides-zh/p70.jpg)
[英文原图 p70](slides/p70.jpg)

![幻灯片 p71（中文）](slides-zh/p71.jpg)
[英文原图 p71](slides/p71.jpg)

讲者对各家的补充：
- **OpenHands**：做了大量「管道」工作，能插网页浏览、图像查看等工具；发现给什么工具模型就能做什么事（比如给图像查看器就能看图），又推动了超出原版 SWE-bench 的新基准，如 **SWE-bench Multimodal**（issue 是图片或视频，看模型能否修视觉类 bug）。它也说明编程智能体其实就是**通用智能体**，很多任务都能装进终端里做。
- **Agentless**：来自 UIUC 张令明（Lingming Zhang）老师的团队，他们做过很多编程语言方向的工作。如果只读一篇工作流方向的论文，讲者推荐这篇：除了 BM25 这类检索，还用了代码图、AST、语言服务器，建起整个代码库里类和函数的调用关系图，把这张图作为上下文，模型解题更容易。讲者说，OpenAI 做推理模型时有很长一段时间用的是这类工作流方法，而不是 SWE-agent 那样的智能体式 harness；后来整体上让位给更放手的 harness。
- **SWE-Search 和 CodeMonkeys**：pass@k 说明跑一百次总有一次解出来，那就在推理时真的跑一百次，再加一步从中挑出正确解（CodeMonkeys 来自 Azalia Mirhoseini 和斯坦福的 Jordan Juravsky、Bradley Brown 等）。这类工作说明投入的 token 越多，表现越好，自然引出「在这些设定上做后训练」。
- **回归简单的原因**：复杂 harness 有各自的工具、提示词和定制，大家担心它只适合 Claude 或只适合 GPT。前沿实验室的结论是：需要一个**在谁的 harness 上都好用**的模型；今天的商业模式多是「自带 harness」，接 OpenCode、Pi、Claude Code、Gemini CLI、Qwen CLI 都行。所以实验室在后训练时用多种 harness（Codex、SWE-agent、OpenCode、Devin……）做 rollout，同一道题用不同工具集去解。讲者说效果是**模型把 harness「吃」了进去**：harness 本来是补模型短板的临时办法，后训练够了，这些问题就反传进模型里，模型不再有 `sed` 的问题、乱 `cat` 的问题，harness 也就可以变简单。
- **Claude Code**：今年早些时候 Claude Code 的源码因为某个漏洞泄露了。讲者说，进去看会发现它的 ReAct 循环其实非常简单，代码库大部分是插件、回退（rewind）、各种斜杠命令这些用户功能；看 harness 本身（工具、循环、记忆管理），除了上下文压缩，都很简单。在编程智能体这里，不再需要五十种工具，**模型能写 bash、能上网，基本就够了**。SWE-agent 一度有几十万行代码，mini-SWE-agent 只有大约一百行，现在很多基准都在用它。
- **live-SWE-agent**：就是在 mini-SWE-agent 的提示里加一句：解题时如果发现某些工具会有帮助（比如一直在重复同样的动作，不如写个脚本把五轮的活一轮做完），就自己写出来。表现比 mini-SWE-agent 还好。说明不仅 harness 可以很简单，人类在工具设计上的归纳偏置也可能不需要，可以交给模型；这也引出了 Meta-Harness 和 harness 层面的递归改进。

**结果**（p72）：2024 年起，SWE-bench 上的进步和模型能力的提高同步；出现了一批专做强脚手架的公司，图上是 Cognition 发布 Devin、Factory「Build your software factory」、Composer（「我们的第一个智能体模型」）等公告，以及各家模型卡里的 SWE-bench Verified、Terminal-Bench 2.0 成绩。讲者说 SWE-bench 从 2% 涨到 90% 多，按 Opus 5.5 模型卡是 98%，「修 GitHub issue」这种设定基本算解决了。

![幻灯片 p72（中文）](slides-zh/p72.jpg)
[英文原图 p72](slides/p72.jpg)

### 智能体部分小结（p73）

![幻灯片 p73（中文）](slides-zh/p73.jpg)
[英文原图 p73](slides/p73.jpg)

| | 起点（2024） | 到了（2025） |
|---|---|---|
| 系统形态 | 还相当偏工作流（RAG） | 高度 ReAct 化：模型坐在驾驶座上 |
| 和模型的关系 | | 模型越强，越不需要「看护」（提示词、工具） |

- 结论：脚手架创新 → 模型在这些脚手架上训练 → 得到能适应各种脚手架的高性能模型。这是一个**共同演化**的过程。

---

## 四、评测第二部分（p74–82）

### 评测和模型能力已经共生（p75–76）

1. 评测找出现有模型做不好的、真实而困难的任务；
2. 大规模造出类似这些评测的任务和环境；
3. 在这些任务上后训练模型；
4. 重复。

- 下面看一系列被业界和学界用来衡量不同时期模型表现的评测。评测总在试图覆盖**还没被追踪**的软件任务。
- 讲者说，现在想出好题更难了，因为模型在很多方面已经超过人类；但做评测仍然是接近前沿的好起点。

![幻灯片 p75（中文）](slides-zh/p75.jpg)
[英文原图 p75](slides/p75.jpg)

- p76：各基准出现在 Anthropic 模型卡里的时间线（2023–2026）：HumanEval → SWE-bench Verified → Terminal-Bench 1.0 → SWE-bench Multilingual、Terminal-Bench 2.0 → SWE-bench Multimodal、SWE-bench Pro → Terminal-Bench 2.1。讲者说图里还没包括 Terminal-Bench 4、DeepSWE 等今年报告的新基准。

![幻灯片 p76（中文）](slides-zh/p76.jpg)
[英文原图 p76](slides/p76.jpg)

### 各方向的新评测（p77–82）

| 方向 | 代表 | 要点 |
|---|---|---|
| SWE-bench 的后续（p77） | SWE-bench Verified（OpenAI 2024-08-13，人工验证子集）、SWE-bench Pro、Multi-SWE-bench、SWE-bench Multimodal、SWE-PolyBench、SWE-bench Science、SWE-bench Multilingual、SWE-bench Goes Live!、SWE-rebench | 扩大语言、仓库、功能的覆盖面 |
| 超出 GitHub 仓库（p78） | Terminal-Bench 1.0 / 2.1 / 4.0、Terminal-Bench-Science 0.1 | 「大杂烩」式评测：每套 70–100 道人工精选、审过的任务 |
| 训练模型（p79） | MLE-bench（Chan 等 2024）、PaperBench（Starace 等 2025）、PostTrainBench（Rank 等 2026） | 考模型训练模型的能力：Kaggle 式比赛、复现论文、在 H100 上 10 小时内把基础模型后训练到最好 |
| 从零写代码库（p80） | Commit0（Zhao 等 2024）、NL2Repo（Ding 等 2025）、ProgramBench（Yang 等 2026） | Commit0：给只有函数签名的起始仓库、规范和单元测试，要实现到测试通过。ProgramBench：给一个程序（可执行文件）和文档，智能体要写出能重建原程序的源码和构建脚本，按行为等价评测 |
| 网络安全（p81） | CyBench（Zhang 等 2025）、CyberGym（Wang 等 2025） | 夺旗（CTF）等任务。CyberGym 有来自 188 个项目的 1,507 个真实漏洞实例，要生成能复现漏洞的 PoC |
| 主动找 bug（p82） | SWE-sweep、SWEeper-bench | 不给问题描述，让模型自己在代码库里发现并修复尽可能多的 bug，用隐藏测试评分 |

![幻灯片 p77（中文）](slides-zh/p77.jpg)
[英文原图 p77](slides/p77.jpg)

![幻灯片 p78（中文）](slides-zh/p78.jpg)
[英文原图 p78](slides/p78.jpg)

![幻灯片 p79（中文）](slides-zh/p79.jpg)
[英文原图 p79](slides/p79.jpg)

![幻灯片 p80（中文）](slides-zh/p80.jpg)
[英文原图 p80](slides/p80.jpg)

![幻灯片 p81（中文）](slides-zh/p81.jpg)
[英文原图 p81](slides/p81.jpg)

![幻灯片 p82（中文）](slides-zh/p82.jpg)
[英文原图 p82](slides/p82.jpg)

讲者的补充：
- **SWE-bench 系列**：有不同语言、多模态、科学方向，还有「只用上个月的题」、保证没进预训练数据的实时版本。
- **Terminal-Bench**：做得很好的一点是**版本化**：基准是活的，要不断堵住奖励劫持之类的漏洞。它走人工精选路线；手写题是不是未来还有争议，现在 Terminal-Bench 更多是**人和 AI 一起设计题目**。
- **看 Terminal-Bench 各版本题目的变化**：1.0 原论文的表里大约 60% 是软件工程题，有一大块像 SWE-bench；到 2.0、4.0，题目越来越少是「为了更好的软件而写软件」，越来越多是让模型处理**很大的制品**。讲者给的思考：别再把评测局限在「代码坏了，模型能不能修好、让测试通过」，更有意思的是「有没有从代码到某种制品的路径」：能不能用代码做一部电影（Blender、three.js）、画一幅画、从零做一个 Mac app？任何数字制品只要能接到代码上，就可能成为评测，**代码只是完成任务的动作空间**。Terminal-Bench 4 里几乎没有纯软件工程题了，而是做很酷的大制品、跑一次大型后训练并中途修改、从零写 Ruby、按一份很长的产品需求文档做游戏再让不同模型对战。
- **训练模型**：讲者说，RSI 听起来吓人又玄，其实就是让模型做 AI 研究任务：能不能把一次预训练做好？改算法或数据能不能让损失更低？后训练能不能提高 Qwen 在 MATH-500 上的分数？
- **从零写代码库**：讲者自己最喜欢这个方向。Commit0（2024）→ NL2Repo（2025）→ ProgramBench（2026），难度递增；最初的动机是「能不能给 vibe coding 做基准」，现在 ProgramBench 暗示模型也许能做出很大的制品，不只是重新实现 SymPy 这种库。
- **网络安全**：和安全话题衔接得好；吸引人的地方是有**对抗性**：比如一方维护网站，另一方用 DDoS 攻击，让模型互相对抗。前几周讲过，对抗式评测饱和得慢得多。
- **SWE-sweep**：讲者同事的工作（SWE-sweep 作者里有 Kilian Lieret 和 John Yang）。它基本是 SWE-bench，但题目经过筛选，确保不看问题描述也能合理地期望模型发现问题，模型要自己去代码库里找。讲者说：现在人还得一直推着模型「做这个、做那个」，像赶一匹干活的马；能不能做出有意义的**主动性**评测，让「决定修什么」也成为题目的一部分，是开放问题。

---

## 总结（p83–84）

![幻灯片 p84（中文）](slides-zh/p84.jpg)
[英文原图 p84](slides/p84.jpg)

1. 早期的自动编程系统是**符号式**的。
2. 早期的神经方法很大程度上受 2010 年代中期语言模型研究的启发。
3. HumanEval 把**执行**确立为评测的核心原则。
4. InterCode、SWE-bench 系列、SWE-agent 开启了**智能体式编程**。
5. 评测和智能体**共生演化**：更难的评测 ⇒ 更好的智能体、更好的模型 ⇒ 推动更难的评测。
6. Terminal-Bench 系列、DeepSWE、ProgramBench、SWE-sweep 是最新的评测，继续推进编程能力的前沿。

讲者最后说：过去七十年里发生了很多事，最近四五年是拐点。很多人担心「还剩什么可做」，但在评测、智能体、模型方面，近期仍有很多事情可做。

---

## 问答精选

**Q：多轮交互（ReAct 循环）怎样给奖励？**
A：编程领域目前以结果奖励为主，只看最终结果。过程奖励在 RL 压力下容易被钻空子，比如按文档行数奖励，模型就写废话。

**Q：客服这类多轮任务怎样设计奖励？**
A：参考 τ-bench：仍是结果奖励，检查数据库状态（比如订单是否变成「已取消」），可以写成单元测试；主流基准一般不规定「几轮内完成」「要礼貌」这类做法。

**Q：论文里主实验和消融怎样做才可信？**
A：主结果跑 3–5 次给置信区间；消融可以在子集上做（SWE-agent 在约 300 题上跑了约 5 次），证明增益不是偶然。

---

## 要点提炼

1. **编程智能体 = ReAct + 终端**：动作是 bash，观察是标准输出和环境变化。凡是能在终端里完成的任务都能拿来评测。
2. **评测推动方法**：HumanEval 解决「怎么判对」（执行 + pass@k），InterCode 解决「能不能交互」，SWE-bench 解决「题目真不真实、能不能规模化」。每个新基准都在回应上一个暴露的问题。
3. **harness 决定表现**：同一个 GPT-4 Turbo，RAG 1.31%，SWE-agent 12.47%。关键是模型友好的接口：带 linter 的编辑、一次给全的搜索、约 100 行的文件查看窗口、折叠旧观察。
4. **harness 是临时支架**：每一层干预都对应模型当时的一个缺陷；在多种 harness 上后训练后，模型吸收了这些能力，harness 回归简单（mini-SWE-agent 约 100 行，live-SWE-agent 自己造工具）。
5. **评测和模型共生**：找难题 → 大规模造类似任务 → 后训练 → 再找更难的题。新方向是从零写代码库、训练模型、网络安全、主动找 bug，以及「任何能用代码做出来的制品」。
6. **「像人写」和「做对」不总是一回事**：奖励设计有漏洞时，模型会用 try-except 压住报错；设计基准要想清楚自己在优化哪一个。

## 转录稿勘误（对照幻灯片）

本讲转录稿是英文原声的本地语音识别稿，完整规则见本条目的 `勘误表.tsv`。

| 转录稿 | 应为 |
|---|---|
| Sweetbench、Suitebench、Sweepbench、Sweet Bench | SWE-bench |
| Suite Agent、Sweet Agent、SuiteAgent | SWE-agent |
| Mini Suite Agent、Live Suite Agent | mini-SWE-agent、live-SWE-agent |
| Sweet Search、Suite Search | SWE-Search |
| Sweep Sweep | SWE-sweep |
| React | ReAct |
| code blue、blue score | CodeBLEU、BLEU score |
| seek to seek | seq2seq |
| Intercode、inner code | InterCode |
| AgentList | Agentless |
| Open Hands | OpenHands |
| pass at k、Passat K | pass@k |
| code to vec、NL to bash | code2vec、NL2Bash |
| Taobench、Tau Bench | τ-bench |
| Darwin Goodell machine | Darwin Gödel Machine |
| Delta Repo | NL2Repo |
| Commit Zero、Program Bench、post train bench | Commit0、ProgramBench、PostTrainBench |
| Quan CLI、Quan、Py | Qwen CLI、Qwen、Pi |
| Daniel Freed、Jordan Jurafsky、Azalia | Daniel Fried、Jordan Juravsky、Azalia Mirhoseini |
| Deep Suite | DeepSWE |
| Killian | Kilian（Lieret） |
