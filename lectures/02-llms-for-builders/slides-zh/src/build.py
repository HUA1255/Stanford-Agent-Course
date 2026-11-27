"""CS329Z Lecture 02 中文译制幻灯片：每页放什么。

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

d = zh_slides.Deck(__file__, title="CS329Z Lecture 02 · 面向开发者的大语言模型")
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


def whole(n, x, y, w, covers=(), box=(0, 0, 1280, 665)):
    """整页（或大块）原图 + 白底中文覆盖块。covers 的坐标是原图（1280 宽）坐标：(x0, y0, x1, y1, html, style)。"""
    s = w / (box[2] - box[0])
    h = fig(n, box, x, y, w)
    for cx0, cy0, cx1, cy1, html, st in covers:
        px, py = x + (cx0 - box[0]) * s, y + (cy0 - box[1]) * s
        h += at(int(px), int(py), int((cx1 - cx0) * s), html,
                f"background:#fff;height:{int((cy1 - cy0) * s)}px;{st}")
    return h


def P(t):
    return f'<p class="h">{t}</p>'


# ---------------- 一、开场 ----------------
page(2, "LLM 技术栈", "The LLM Stack",
     whole(2, 30, 115, 840, [(40, 15, 470, 85, "", "")], box=(0, 0, 1280, 640))
     + at(900, 125, 350, P("三层") + """<p>顶层 · LLM 应用 Applications：智能体 Agents、聊天机器人 Chatbots、RAG</p>
<p>中层 · LLM 适配 Adaptation：微调 Finetuning、蒸馏 Distillation、上下文学习 In-Context Learning、LoRA、从反馈中学习（RLHF / DPO）</p>
<p>底层 · LLM 工程 Engineering：分布式计算、架构 Architectures、GPU 内核、扩展定律 Scaling Laws、后训练、预训练、强化学习 RL、分词器 Tokenizer</p>"""
          + P("三门课的范围") + """<p><span style="color:#e0457b">粉：CS329Z</span>——右上框：智能体框架、多智能体、智能体记忆、主动式智能体、智能体评测、智能体设计……</p>
<p><span style="color:#2a9d2a">绿：CS224N</span>　<span style="color:#1f77b4">蓝：CS336</span></p>""", "font-size:15.5px"))

page(3, "我们工作在技术栈的最高层，但仍要懂一点原理", "（原页无标题）",
     at(80, 230, 1120, "我们将在 <b class='red'>LLM 技术栈的最高层</b>工作，<br>但了解一点<b class='red'>它们是如何工作的</b>仍然很重要……",
        "font-size:44px;line-height:1.6;text-align:center;font-weight:600"))

page(4, "学习目标", "Learning Objectives",
     bul(60, 170, 1160, ["理解并解释训练和推理现代大语言模型（LLM）时的核心设计决策。",
                         "综合理解这些设计决策会带来哪些局限，以及这些局限如何影响应用使用 LLM 的方式。"], 30))

# ---------------- 二、什么是语言模型 ----------------
page(8, "语言模型：一串 token 的概率", "（原页无标题）",
     whole(8, 30, 125, 900, [], box=(100, 30, 1280, 665))
     + at(960, 130, 290, P("公式读法（p7）") + """<p>一串 token 的概率 = 从第一个到最后一个 token，每个 token 在「给定前面所有 token」条件下的概率之<b>乘积</b>。</p>"""
          + P("例：The class was about agents.") + """<p>P(The) = 0.0377<br>P(class | The) = 0.0001<br>P(was | The, class) = 0.0344<br>……<br>P(. | The, class, was, about, agents) = 0.0252<br>乘起来 ≈ 1.2e-17</p>
<p style="font-size:14px;color:#555">*实践中通常改为对各概率取对数再求和，以保证数值稳定。</p>""", "font-size:16px"))

page(11, "生成式 vs. 判别式模型", "Generative vs. Discriminative Models",
     fig(11, (283, 28, 997, 488), 40, 130, 640)
     + at(720, 160, 520, P("判别式 Discriminative") + "<p>学习<b>区分类别</b>（画一条分界线）<br>例：逻辑回归、SVM</p>"
          + P("生成式 Generative") + "<p>学习<b>数据的分布</b><br>例：朴素贝叶斯、扩散模型</p>", "font-size:24px")
     + src_line("图片来源：Akanksha Malhotra | medium.com"))

page(13, "语言模型是生成式的", "LMs are generative",
     at(60, 140, 1160, "小测（p12）：按 P(x<sub>1:T</sub>) = ∏<sub>t=1</sub><sup>T</sup> P(x<sub>t</sub> | x<sub>&lt;t</sub>) 建模 token 序列概率的语言模型，是生成式还是判别式？（这不是脑筋急转弯，只是记号容易让人绕进去。）",
        "font-size:22px;color:#444")
     + at(60, 300, 1160, "P(x<sub>1:T</sub>) = P(x<sub>1</sub>, x<sub>2</sub>, x<sub>3</sub>, …, x<sub>T</sub>)",
          "font-size:44px;text-align:center;font-family:'Times New Roman',serif;font-style:italic")
     + at(60, 420, 1160, "语言模型是<b class='red'>生成式</b>的，<br>这意味着我们可以从中<b>采样</b>。", "font-size:46px;text-align:center;font-weight:600;line-height:1.5"))

page(18, "采样（解码）策略", "（原页无标题）",
     whole(18, 40, 125, 559, [], box=(0, 20, 680, 665))
     + at(640, 140, 600, "<p>并不一定要选<b>最可能</b>的下一个 token，有多种不同的<b>采样（解码）策略</b>：</p>", "font-size:25px")
     + bul(640, 250, 600, ["贪心 Greedy", "核采样 Nucleus（top-p）", "Top-k", "……"], 25)
     + at(640, 500, 600, "图：在 “… about to” 之后的候选：be 0.1501、begin 0.0855、go 0.0627……橙框标出的 begin 并不是概率最高的；下一页 p19 采样结果为 “The class was about to begin.”", cls="cap"))

page(20, "温度", "Temperature",
     fr(20, (197, 137, 856, 663), P("<span class='red'>把所有概率除以某个温度 T，再重新归一化，使总和为 1。</span>")
        + "<p>图：句子 “I am tired, I will take a ___”（我累了，我要去___）的下一个 token 分布，候选 nap（小睡）、break（休息一下）、rest、bath、shower。</p>"
        + "<p>T = 0.1：几乎全部概率集中在 nap；<br>T = 0.5 → 1.0 → 2.0：分布越来越平，其他候选被选中的机会变大。</p>"
        + "<p>纵轴：概率（%）</p>", wmax=680)
     + src_line("图片来源：towardsdatascience.com/decoding-the-temperature-parameter-in-llms/"))

page(21, "束搜索", "Beam Search",
     fr(21, (279, 132, 938, 640), "<p>每一步不只保留一个候选，而是保留得分最高的若干条部分序列（「束」），在它们基础上继续展开，最后选整体概率最高的序列。</p>"
        + "<p>图：从 start 出发逐层展开候选词（a、the、arrived、witch、green……），绿色节点是每一步被保留下来的候选。</p>", wmax=700)
     + src_line("图片来源：medium.com/@chawthirisan（Beam Search: Navigating Possibilities with Controlled Exploration）"))

page(22, "采样的考量", "Considerations for Sampling",
     bul(60, 150, 1160, ["每种采样策略都有不同的权衡",
                         "温度与 Top-p / Top-k 有助于提高多样性",
                         ("采用哪种策略取决于你的任务", ["数学 / 代码更可预测（用更低的温度）", "创意写作可能受益于更高的多样性"]),
                         "策略还取决于你的预算（束搜索的时间和内存复杂度更高）"], 27))

# ---------------- 三、语言模型架构 ----------------
page(25, "语言模型架构简史", "A brief history of Language Model Architectures",
     bul(60, 160, 1160, ["N-gram 模型（2010 年代以前）", "第一个神经语言模型（2003）",
                         "循环神经网络 RNN 语言模型（2010）",
                         "长短期记忆网络 LSTM（1997 年提出，2014 年在语言模型中流行）"], 28))

page(27, "Transformer（2017）", "Attention Is All You Need",
     at(56, 112, 1180, "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin", "font-size:15px;color:#555")
     + fr(27, (459, 172, 821, 707), "<p>原始 Transformer 由<b>编码器 Encoder</b>（左）和<b>解码器 Decoder</b>（右）组成。</p>"
          + "<p>图中编码器一侧被红块盖住，只突出解码器：后面讲的是今天 LLM 常用的<b>仅解码器</b>（decoder-only）Transformer。</p>"
          + "<p>解码器内部自下而上：输出嵌入 + 位置编码 → 带掩码的多头注意力 → 多头注意力 → 前馈层（每层后接 Add &amp; Norm），重复 N 次 → Linear → Softmax → 输出概率。</p>",
          y=145, x=200, size=19)
     + src_line("图片来源：Attention Is All You Need"))

page(48, "多头注意力层", "Multi-Head Attention Layer",
     whole(48, 40, 120, 950, [(55, 55, 362, 118, "", ""), (55, 118, 318, 245, "", "")])
     + at(1010, 125, 245, P("单头注意力（p33–42）") + """<p>Layer Norm 后，用 W<sub>Q</sub>、W<sub>K</sub>、W<sub>V</sub> 相乘得到 Q、K、V；Q × K<sup>T</sup>，除以 √d<sub>k</sub>，加因果注意力掩码（只看前面的 token），Softmax 后乘 V；再用 W<sub>O</sub> 投影回模型维度，残差连接加回输入。</p>"""
          + P("多头（p44–47）") + "<p>1. 多组权重矩阵<br>2. 拼接各头的注意力输出<br>3. 更大的投影矩阵 W<sub>O</sub></p>", "font-size:15px"))

page(60, "仅解码器 Transformer：全貌", "Decoder-only Transformer",
     whole(60, 40, 120, 950)
     + at(1010, 125, 245, """<p>自下而上（p28–60）：</p>
<p>token → 词向量 Embedding（p29）+ 位置向量 Positional Embedding（p30）</p>
<p>→ <b>Transformer 块</b>：Layer Norm → 多头因果自注意力 → 残差相加 → Layer Norm → 前馈层 Feed Forward → 残差相加；重复 <b>N</b> 次</p>
<p>→ Layer Norm → <b>LM Head</b> → 每个位置做 Softmax，得到下一个 token 的概率分布</p>""", "font-size:16px"))

page(61, "注意力 vs. 循环", "Attention vs Recurrence",
     fb(61, (97, 193, 1183, 527), "<p>表 1：不同层类型的最大路径长度、每层复杂度与最少顺序操作数（n 为序列长度，d 为表示维度，k 为卷积核大小，r 为受限自注意力的邻域大小）。行：自注意力、循环、卷积、受限自注意力。</p>"
        + "<p class='red' style='font-size:22px'>只需 O(1) 次顺序操作——对在 GPU 上并行训练意义重大！<br>对序列长度是 O(n²)——长上下文会变得昂贵。</p>", y=125, w=1000)
     + src_line("表格来源：Attention Is All You Need"))

page(62, "Transformer 更好也更便宜", "Transformers were better and cheaper",
     fb(62, (73, 153, 1226, 613), "<p>机器翻译结果：BLEU（英→德 EN-DE、英→法 EN-FR，越高越好）与训练成本（FLOPs）。红框：Transformer base 27.3 / 38.1，训练成本 3.3·10<sup>18</sup>；Transformer big 28.4 / 41.8，2.3·10<sup>19</sup>——比 ByteNet、GNMT、ConvS2S、MoE 等此前的模型（及其集成）得分更高、训练成本更低。</p>", y=120, w=980)
     + src_line("表格来源：Attention Is All You Need"))

page(67, "线性注意力", "Linear Attention",
     whole(67, 40, 120, 950, [(15, 45, 330, 530, "", "")])
     + at(1010, 140, 245, "<p class='red'>「去掉 Softmax」</p><p class='red'>这里的一切都变成线性运算了！</p><p class='red'>于是可以改变结合律（先算哪个乘法）。</p><p class='red'>改成先把 K 和 V 相乘。</p>"
          + "<p style='color:#555'>红框：原来的 Q × K<sup>T</sup> → Softmax → × V，去掉 Softmax 后只剩矩阵乘法。</p>", "font-size:19px"))

page(74, "线性注意力：更新规则", "Linear Attention Update Rule",
     whole(74, 40, 120, 950, [(20, 40, 295, 290, "", ""), (1020, 155, 1245, 205, "保存状态", "color:var(--accent);font-size:20px")])
     + at(1010, 130, 245, "<p>K<sup>T</sup> 与 V 先相乘，得到<b>状态 S<sub>1</sub></b>，把它保存下来；</p><p>Q 与状态相乘得到输出，再经 W<sub>O</sub> 投影、残差相加。</p>"
          + "<p>p73：清掉不重要的中间结果，只留下状态。</p>", "font-size:18px"))

page(82, "线性注意力：逐 token 更新状态", "Linear Attention Update Rule",
     whole(82, 40, 120, 950, [(25, 55, 295, 300, "", "")])
     + at(1010, 130, 245, "<p>每来一个新 token（The → class → was → about），就把它的 K<sup>T</sup>·V 加到上一个状态上：S<sub>1</sub> → S<sub>2</sub> → S<sub>3</sub> → S<sub>4</sub>（p75–82）。</p>"
          + "<p>新 token 只和这个<b>压缩后的状态</b>交互，不再回看之前每个 token。</p>", "font-size:18px"))

page(83, "线性注意力快得多，内存占用也更小", "Linear Attention is way faster and has a better memory footprint",
     fb(83, (51, 136, 1229, 584), "<p>一次前向 + 反向所需的计算资源对比。左：时间（毫秒）；右：GPU 显存（MB）；横轴：序列长度（2<sup>9</sup>–2<sup>16</sup>）。黑线 linear（该论文的线性注意力）、红线 softmax、蓝线 lsh-1/4/8（Reformer）。线性注意力和 Reformer 随序列长度线性增长，softmax 注意力随序列长度的平方增长。</p>", y=120, w=1100)
     + src_line("图片来源：Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention"))

page(84, "但是……它更难处理长上下文", "However… it struggles more with longer context",
     fig(84, (10, 204, 819, 556), 30, 130, 760) + fig(84, (809, 170, 1226, 590), 820, 125, 430)
     + at(30, 475, 760, "<p><b>左：RULER 的「大海捞针」NIAH 任务</b>——在长文本（干草堆）里藏入 “special magic number”，让模型找出来。单针 S-NIAH；多键 MK-NIAH（藏了好几个键，只问其中一个）；多值 MV-NIAH（同一个键有多个值，要全部找出）。</p>", "font-size:17px")
     + at(820, 570, 430, "<b>右：架构对比</b>　纵轴准确率，横轴序列长度 1K–8K：Llama2-7b、RWKV-v5-7b、Mamba-2.8b-slimpj", cls="cap")
     + src_line("图片来源：RULER: What’s the Real Context Size of Your Long-Context Language Models?"))

page(85, "关于上下文长度", "A Note about Context Length",
     at(60, 170, 1160, "<p>Transformer 和线性注意力本身都<b>没有</b>强制规定严格的上下文长度……</p><p>除了模型处理<b class='red'>位置向量</b>的方式。</p>"
        + "<p style='margin-top:40px'>实践中，模型需要<b>学会</b>使用位置向量，所以我们受限于<b>训练模型时所用的上下文长度</b>。</p>", "font-size:30px;line-height:1.6"))

T87 = """<table style="width:1160px;font-size:26px;line-height:1.5">
<tr><th style="width:50%;text-align:left;padding:8px 20px;border-bottom:2px solid #222">完整 Softmax 注意力 <span class="en" style="font-size:18px">Full Softmax Attention</span></th>
<th style="text-align:left;padding:8px 20px;border-bottom:2px solid #222;border-left:3px solid #222">线性注意力 <span class="en" style="font-size:18px">Linear Attention</span></th></tr>
<tr><td style="padding:14px 20px">上下文长度上 O(n²)</td><td style="padding:14px 20px;border-left:3px solid #222">上下文长度上 O(n)</td></tr>
<tr><td style="padding:14px 20px">所有 token 都能回看之前的所有 token<br><span style="padding-left:30px">→ 有利于长上下文</span></td>
<td style="padding:14px 20px;border-left:3px solid #222">新 token 与一个压缩后的状态表示交互<br><span style="padding-left:30px">→ 更难处理长上下文</span></td></tr>
<tr><td style="padding:14px 20px">KV 缓存（内存）按 O(n) 增长</td><td style="padding:14px 20px;border-left:3px solid #222">状态表示只占常数内存</td></tr></table>"""
page(87, "Softmax 注意力 vs. 线性注意力", "Full Softmax vs Linear", at(60, 160, 1160, T87))

page(88, "实践中人们混用全局注意力和线性注意力", "In practice people mix global and linear attention",
     fr(88, (203, 156, 1077, 643), "<p><b>左</b>：滑动窗口注意力 SWA 与 DeltaNet 层交替堆叠。</p><p><b>右</b>：大部分层是 DeltaNet，每隔几层插入一层<b>全局注意力</b> Global Attention。</p>"
        + "<p>两侧小方格是对应的注意力掩码：滑动窗口只看邻近的 token（左），全局注意力看所有之前的 token（右）。</p>", y=125, wmax=800)
     + src_line("图片来源：DeltaNet Explained (Part III) | Songlin Yang"))

T89 = """<table style="width:1000px;font-size:24px;background:#1f1f1f;color:#eee">
<tr style="font-weight:700"><td style="padding:14px 20px">模型</td><td style="padding:14px 20px">Wiki. 困惑度 ↓</td><td style="padding:14px 20px">常识推理均分 ↑</td><td style="padding:14px 20px">检索均分 ↑</td></tr>
<tr><td style="padding:12px 20px;border-top:1px solid #444">DeltaNet</td><td style="padding:12px 20px;border-top:1px solid #444">28.24</td><td style="padding:12px 20px;border-top:1px solid #444">42.1</td><td style="padding:12px 20px;border-top:1px solid #444">22.7</td></tr>
<tr><td style="padding:12px 20px;border-top:1px solid #444">+ 滑动窗口注意力</td><td style="padding:12px 20px;border-top:1px solid #444">27.06</td><td style="padding:12px 20px;border-top:1px solid #444">42.1</td><td style="padding:12px 20px;border-top:1px solid #444">30.2</td></tr>
<tr><td style="padding:12px 20px;border-top:1px solid #444">+ 全局注意力</td><td style="padding:12px 20px;border-top:1px solid #444">27.51</td><td style="padding:12px 20px;border-top:1px solid #444">42.1</td><td style="padding:12px 20px;border-top:1px solid #444">32.7</td></tr></table>"""
page(89, "实践中人们混用全局注意力和线性注意力", "In practice people mix global and linear attention",
     at(140, 210, 1000, T89)
     + at(140, 480, 1000, "原表列名：Wiki. ppl ↓、Avg. Common-sense ↑、Avg. Retrieval ↑；行：DeltaNet、+ Sliding Attn、+ Global Attn。↓ 越低越好，↑ 越高越好。", cls="cap")
     + src_line("图片来源：DeltaNet Explained (Part III) | Songlin Yang"))

page(90, "Kimi K3", "Kimi K3",
     fr(90, (300, 50, 995, 665), "<p>Kimi K3 的层结构：几种层交替堆叠——</p>"
        + "<p><span style='color:#d00'>红框</span>：前馈层 Feed Forward（Stable LatentMoE）</p>"
        + "<p><span style='color:#1f77b4'>蓝框</span>：多头（潜在）注意力 Multi-Head (Latent) Attention（Gated MLA）</p>"
        + "<p><span style='color:#2a9d2a'>绿框</span>：线性注意力 Linear Attention（KDA）</p>"
        + "<p>左上：混合专家层（共享专家 + 路由专家）；左下：Kimi Delta Attention 的内部结构。</p>", y=120, wmax=620, size=18)
     + src_line("图片来源：Kimi K3: Open Frontier Intelligence | arXiv 2607.24653"))

page(91, "这些对智能体有什么意义？", "Why does all of this matter for agents?",
     bul(60, 160, 1160, ["智能体可能要处理极长的上下文",
                         "推理效率是构建智能体系统时的一个设计考量",
                         "了解底层模型架构，有助于为你的智能体应用选对模型",
                         "围绕你所用模型的长处和短处来开发运行框架（harness）和脚手架，会让你成为更好的智能体工程师！"], 28))

# ---------------- 四、训练 ----------------
page(99, "定义损失", "Defining the Loss",
     at(80, 160, 1120, "训练数据：“The class was about <span class='red'>how</span> agents work…”", "font-size:30px")
     + at(80, 240, 1120, "模型在 “… about” 之后对整个词表给出概率分布（p95–97），从中找出数据里<b>真实出现</b>的下一个 token：<b>how</b>，模型给它的概率只有 <b>0.0124</b>（p98）。", "font-size:24px;line-height:1.6")
     + at(80, 400, 1120, "Loss = − log(0.0124) = 1.907", "font-size:46px;text-align:center;font-weight:600")
     + at(80, 500, 1120, "真实 token 的概率越低，损失越大；训练就是让这个损失变小。<span style='color:#888'>（注：1.907 是按以 10 为底的对数算出的）</span>", "font-size:22px;color:#444"))

page(100, "交叉熵损失", "Cross Entropy Loss",
     at(100, 200, 700, "L = − <span style='color:#d00;display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;line-height:1'><span style='font-size:32px'>V</span><span style='font-style:normal'>Σ</span><span style='font-size:32px'>i=1</span></span> <span style='color:#1f77b4'>y<sub>i</sub></span> <span style='color:#2a9d2a'>log(p<sub>i</sub>)</span>",
        "font-size:70px;font-family:'Times New Roman',serif;font-style:italic")
     + at(760, 170, 480, "<p style='color:#d00'><b>Σ</b>：对词表里的每一个 token 求和</p><p style='color:#1f77b4'><b>y<sub>i</sub></b>：这个 token 正是数据里的那个时为 1，否则为 0</p><p style='color:#2a9d2a'><b>log(p<sub>i</sub>)</b>：模型给这个 token 的对数概率</p>"
          + "<p style='margin-top:20px'>因为只有真实 token 的 y<sub>i</sub> = 1，交叉熵就等于上一页的 −log(真实 token 的概率)。</p>", "font-size:22px"))

flow = ["HTML", "文本提取<br><span class='en' style='font-size:15px'>Text Extraction</span>", "语言识别<br><span class='en' style='font-size:15px'>Lang ID</span>",
        "规则过滤<br><span class='en' style='font-size:15px'>Rule-Based Filters</span>", "质量过滤<br><span class='en' style='font-size:15px'>Quality Filters</span>",
        "去重<br><span class='en' style='font-size:15px'>Deduplication</span>", "最终训练数据<br><span class='en' style='font-size:15px'>Final Training Data</span>"]
fh = ""
for i, t in enumerate(flow):
    x = 40 + i * 175
    fh += at(x, 300, 150, t, "font-size:21px;text-align:center;border:2px solid #888;border-radius:10px;padding:18px 4px;height:110px")
    if i:
        fh += at(x - 25, 335, 25, "→", "font-size:24px;color:#666")
page(102, "数据：预训练数据处理流程", "Data", fh
     + at(60, 160, 1160, "从网页抓取的原始 HTML 到最终训练数据，要经过一系列提取、识别、过滤和去重：", "font-size:25px"))

page(103, "数据：DCLM-Baseline 的构建", "Data",
     fb(103, (109, 128, 1205, 592), "<p>从 Common Crawl 抽取的 DCLM-Pool 出发：启发式清洗（URL、英语、页面长度、重复、词删除比例等过滤器）→ 去重（Bloom filter）→ 基于模型的过滤（FastText），最终只留下 <b>1.4%</b> 的文档成为 DCLM-Baseline。百分比都相对原始文档总数。</p>", y=120, w=1060)
     + src_line("图片来源：DataComp-LM: In Search of the Next Generation of Training Sets for Language Models. arXiv:2406.11794"))

page(104, "数据：Nemotron-CC-Math 的构建", "Data",
     fb(104, (50, 140, 1230, 580), "<p>从 98 个 Common Crawl 快照中，按数学 URL 列表（MegaMath、FineMath、OWM、InfiMM-WebMath）筛出 2.2954 亿个网页；用 Lynx 渲染（而不是 Resiliparse / Trafilatura）、LLM 清洗、质量过滤、去重与去污染，得到 1.0115 亿文档、1332.6 亿 token。右侧饼图为主题分布：数学 60.28%、计算机科学 11.99%、物理 11.22%……</p>", y=120, w=1100)
     + src_line("图片来源：Nemotron-CC-Math: A 133 Billion-Token-Scale High Quality Math Pretraining Dataset. arXiv:2508.15096"))

page(106, "数据：The Pile 的构成", "Data",
     fr(106, (197, 90, 1083, 630), "<p>The Pile 按类别的构成（面积 = 占比）：</p>"
        + "<p><span style='color:#4472c4'>■</span> 学术 Academic：PubMed Central、ArXiv、FreeLaw、USPTO、PMA、Phil、NIH</p>"
        + "<p><span style='color:#70ad47'>■</span> 互联网 Internet：Pile-CC、OpenWebText2、StackExchange、Wikipedia</p>"
        + "<p><span style='color:#ed7d31'>■</span> 散文 Prose：Bibliotik、PG-19、BC2</p>"
        + "<p><span style='color:#ffc000'>■</span> 对话 Dialogue：Subtitles、IRC、EP、HN、YT</p>"
        + "<p><span style='color:#a5a5a5'>■</span> 其他 Misc：Github、DM Math</p>", y=120, wmax=780)
     + src_line("图片来源：The Pile: An 800GB Dataset of Diverse Text for Language Modeling. arXiv:2101.00027"))

page(107, "数据配比", "Data Mixing",
     fb(107, (86, 195, 1194, 525), "<p>① <b>Swarm</b>：用多组不同的混合比例 p 训练小的代理模型 proxy，得到各自的性能 y；② <b>回归 Regression</b>：拟合「混合比例 → 性能」的预测函数 f̂(p)，与真实 f(p) 对照；③ <b>优化 Optimization</b>：在可行集合 S 里找使 f̂(p) 最小的混合比例 p*。</p>", y=140, w=1080)
     + src_line("图片来源：Olmix: A Framework for Data Mixing Throughout LM Development | arXiv 2602.12237"))

page(109, "数据配比向目标领域倾斜", "Change your data mix to be focused more on your target domains (math, code, etc)",
     at(56, 105, 600, "中期训练 Midtraining（p108）", "font-size:20px;color:var(--accent)")
     + fb(109, (45, 229, 1235, 491), "<p>图：预训练 Pretraining 阶段与收尾 Cooldown 阶段，各领域 Domain（应用与 Web 开发、艺术历史与文化、商业软件与战略……）× 质量分档 Quality Band（Q0–Q4）的数据配比色块。</p>", y=170, w=1180)
     + src_line("图片来源：Curating 25 Trillion Tokens for LLM Pretraining | openathena.ai"))

page(110, "多混入目标领域数据往往有帮助", "Mixing in more of your target domain data into “pretraining” tends to help",
     fr(110, (177, 187, 1066, 621), "<p><b>左</b>：专门化预训练配比 = 通用数据 + 领域数据重复 10–50 次（蓝格 = 领域数据集的 1 个 epoch）。</p>"
        + "<p><b>右</b>：微调过程中，领域测试损失（蓝）与通用损失（橙）；实线 = 用 33 倍领域数据做专门化预训练，虚线 = 普通预训练（基座模型都训练 200B token）。</p>"
        + "<p>图标题：领域内泛化更好，微调时遗忘更少。</p>", y=130, wmax=880, size=16)
     + src_line("图片来源：The Finetuner’s Fallacy: When to Pretrain with Your Finetuning Data. arXiv 2603.16177"))

page(111, "中期训练：在预训练与后训练之间架桥", "（原页无标题）",
     fr(111, (229, 101, 1051, 584), "<p>示意图：从预训练参数 θ<sub>pre</sub> 走到目标参数 θ<sub>target</sub>。</p>"
        + "<p>红虚线：标准微调 Standard FT，直接走过去；<br>白线：中期训练 Midtraining，先经过 θ<sub>mid</sub> 再到目标。</p>"
        + "<p>背景颜色表示梯度对齐程度（示意，见右侧色条）。</p>", y=125, wmax=780)
     + src_line("图片来源：Midtraining Bridges Pretraining and Posttraining Distributions. arXiv 2510.14865"))

page(113, "指令微调", "Instruction Finetuning",
     fr(113, (170, 142, 1110, 626), "<p>把各种任务写成<b>指令</b>来微调语言模型：直接回答（如「氮的沸点是多少？」→ −320.4F），或思维链回答（先写推理再给答案）。</p>"
        + "<p>多任务指令微调（1.8K 个任务）后，推理时能<b>泛化到没见过的任务</b>。</p>"
        + "<p>例：「Geoffrey Hinton 能和 George Washington 对话吗？」→ 模型说明 Hinton 生于 1947 年、Washington 卒于 1799 年，答「不能」。</p>", y=125, wmax=860, size=16)
     + src_line("图片来源：Scaling Instruction-Finetuned Language Models. arXiv 2210.11416"))

page(114, "从人类偏好中学习", "Learning from Human Preferences",
     fr(114, (209, 141, 1071, 659), "<p><b>第 1 步</b>：收集示范数据，监督微调出一个策略（SFT）。</p>"
        + "<p><b>第 2 步</b>：收集比较数据——对同一提示采样多个输出，标注员从好到差排序，用来训练<b>奖励模型</b> RM。</p>"
        + "<p><b>第 3 步</b>：用强化学习（PPO）针对奖励模型优化策略：策略生成输出，奖励模型打分，奖励用来更新策略。</p>", y=125, wmax=780)
     + src_line("图片来源：Training language models to follow instructions with human feedback. arXiv 2203.02155"))

page(115, "人类反馈的问题", "Problems with Human Feedback",
     bul(60, 160, 1160, ["人类标注员可能不可靠", "每个人的偏好都不同",
                         "给模型优化带来坏的激励（谄媚 sycophancy、装权威 authoritativeness）",
                         "数据本身可能来源不道德"], 28)
     + src_line("幻灯片灵感：CS329X"))

page(116, "基于可验证奖励的强化学习（RLVR）", "Reinforcement Learning with Verifiable Rewards",
     bul(50, 140, 640, ["让奖励<b>可验证</b>", "非常适合数学和代码！", "要小心设计验证器"], 27)
     + at(760, 125, 440, "<p style='font-size:28px;margin-bottom:14px'>可验证的奖励</p><p>- 单元测试</p><p>- Lean 证明</p><p>- 精确匹配</p><p>- 系统状态</p><p>- ……</p>",
          "background:#9b1050;color:#fff;padding:18px 30px;font-size:22px;line-height:1.3")
     + fig(116, (175, 453, 1170, 658), 100, 445, 900)
     + src_line("下图 GRPO 示意，图片来源：DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models | arXiv 2402.03300"))

page(117, "面向智能体的训练：SWE-smith", "Agent-Specific Training (E.g. SWE-Smith)",
     fb(117, (41, 223, 1239, 546), "<p>真实仓库（源码 + 单元测试）→ <b>构建环境</b>（SWE-agent 尝试安装仓库并运行测试；开发者据此写 Dockerfile）→ <b>任务生成策略</b>（程序化修改、LM 生成、合并多个 bug、PR 镜像）→ <b>新任务实例</b>（环境镜像 + 合成任务：生成的 issue、带 bug 的补丁、验证测试）。</p>", y=130, w=1180)
     + src_line("图片来源：SWE-smith: Scaling Data for Software Engineering Agents | arXiv 2504.21798"))

page(118, "SWE-smith 的结果", "SWE-Smith",
     fr(118, (197, 135, 1083, 654), "<p>SWE-bench Lite / Verified 的解决率（%）。</p>"
        + "<p><b>闭源模型</b>：最好的是 Claude 3.7 Sonnet + SWE-agent（48.0 / 58.2）。</p>"
        + "<p><b>开源权重模型</b>：SWE-agent-LM-32B（用 5k 条 SWE-smith 轨迹训练）达到 30.7 / 40.2，是表中开源权重模型的最好成绩。</p>"
        + "<p>Train Size 列：训练用的轨迹数。</p>", y=115, wmax=800)
     + src_line("图片来源：SWE-smith: Scaling Data for Software Engineering Agents | arXiv 2504.21798"))

# ---------------- 五、推理 ----------------
page(121, "GPU", "GPUs",
     fr(121, (174, 145, 1106, 613), "<p><b>CPU</b>：大块控制单元 Control 和缓存 Cache，少量算术逻辑单元 ALU。</p><p><b>GPU</b>：大量简单的计算单元（绿色小格），共享 DRAM 显存。</p>", y=140, wmax=880, size=20)
     + src_line("图片来源：developer.nvidia.com/blog/cuda-refresher-reviewing-the-origins-of-gpu-computing/"))

ROOF = "<p>横轴：算术强度（每字节数据做多少次浮点运算，FLOP : Byte）；纵轴：能达到的 FLOP/s。</p><p>左侧斜线区：<b>受带宽限制</b> Bandwidth-bound，性能随算术强度上升；</p><p>右侧水平区：<b>受算力限制</b> Compute-bound，到达峰值 FLOP/s。</p>"
page(122, "Roofline 性能模型", "Roofline Performance Model",
     fr(122, (309, 142, 971, 648), ROOF, y=135, x=60, wmax=640, size=20)
     + src_line("图片来源：docs.nersc.gov/tools/performance/roofline/"))

page(123, "预填充与解码", "Prefill and Decode",
     fb(123, (70, 144, 1210, 576), "<p><b>预填充 prefill</b>：一次性<b>并行</b>处理整个提示（The quick brown fox），算出每个 token 的 KV 向量并缓存（cached）。<br><b>解码 decode</b>：之后每一步只生成一个新 token（jumps、over……），复用缓存的 KV。</p>", y=125, w=1080)
     + src_line("图片来源：huggingface.co/blog/tngtech/llm-performance-prefill-decode-concurrent-requests"))

page(134, "Roofline 性能模型：预填充 vs. 解码", "Roofline Performance Model",
     fr(134, (309, 142, 971, 648), "<p><b>解码 Decode</b> 落在<b>受带宽限制</b>一侧；<b>预填充 Prefill</b> 落在<b>受算力限制</b>一侧。</p>" + ROOF, y=135, x=60, wmax=640, size=19)
     + src_line("图片来源：docs.nersc.gov/tools/performance/roofline/"))

page(135, "指标", "Metrics",
     fb(135, (140, 220, 1140, 500), "<p>横轴为经过的时间：<b>首 token 时间</b>（time to first token）对应预填充阶段；之后<b>每个输出 token 的时间</b>（time per output token）对应解码阶段。</p>", y=170, w=1000, size=22)
     + src_line("图片来源：docs.nersc.gov/tools/performance/roofline/"))

page(136, "投机解码", "Speculative Decoding",
     fb(136, (0, 145, 1280, 630), "<p>左：小的<b>草稿模型</b> Draft Model 逐个快速猜出几个 token（Once → upon → a → time → there）。<br>右：大的<b>目标模型</b> Target Model 一次前向并行验证：前 3 个（upon、a、time）接受 ✓，第 4 个 there 被拒绝 ✗。</p>", y=120, w=1080)
     + src_line("图片灵感：Speed Up LLM Inference with Speculative Decoding | medium.com"))

page(137, "投机解码：效果因领域而异", "Speculative Decoding",
     fb(137, (118, 150, 1162, 612), "<p>左：生成 128 个 token 的平均采样时间（ms）；中：接受率；右：总循环时间；横轴均为草稿 token 数 K。HumanEval（代码）的接受率高于 XSum（摘要）——<span class='red'>有些领域比另一些更可预测</span>。</p>", y=120, w=1000)
     + src_line("图片来源：Accelerating Large Language Model Decoding with Speculative Sampling | arXiv 2302.01318"))

page(139, "思维链", "Chain of Thought",
     fr(139, (146, 155, 1134, 644), "<p><b>标准提示</b>：示例里只给答案（The answer is 11），模型对新问题直接答 27，答错 ✗。</p>"
        + "<p><b>思维链提示</b>：示例里写出推理过程（5 个球 + 2 罐 × 3 个 = 11），模型照着逐步推理：23 − 20 = 3，3 + 6 = 9，答对 ✓。</p>", y=125, wmax=880, size=18)
     + src_line("图片来源：Chain-of-Thought Prompting Elicits Reasoning in Large Language Models | arXiv 2201.11903"))

BOX = "background:#5bbcf5;padding:12px 16px;font-size:17px;line-height:1.5"
page(140, "推理型 LLM", "Reasoning LLM",
     at(60, 120, 560, "提问 Query", "font-size:24px")
     + at(60, 160, 560, "一件夹克 80 美元。商店先涨价 25%，再在新价格上打 25% 的折扣。最终价格是多少？", "background:#f9ab00;padding:12px 16px;font-size:18px;line-height:1.5")
     + at(60, 300, 560, "传统 LLM Traditional LLM", "font-size:24px")
     + at(60, 340, 560, "涨价 25% 后，夹克价格：<br>$80 × 1.25 = $100。<br>25% 的折扣作用于新价格：<br>$100 × 0.75 = $75。", BOX)
     + '<div class="abs" style="left:650px;top:110px;height:560px;border-left:2px solid #333"></div>'
     + at(680, 120, 560, "推理型 LLM Reasoning LLM", "font-size:24px")
     + at(680, 160, 560, "<p>加 25% 再减 25% 看起来没有变化，似乎最终价格是 $80。</p><p>等等……这种抵消要求两个百分比用同一个基数。这里折扣作用于涨价后的价格。</p>"
          "<p>所以涨价是 $80 的 25%，即 $20，价格变为 $100。然后折扣是 $100 的 25%，即 $25，价格变为 $75。</p><p>我检查一下：$80 + $20 − $25 = $75。没错。</p><p>夹克最终价格是 $75，比原价低 $5。</p>", BOX)
     + src_line("图片灵感：magazine.sebastianraschka.com/p/controlling-reasoning-effort-in-llms"))

page(141, "推理型 LLM：「顿悟」时刻", "Reasoning LLM: “Aha” moments",
     fr(141, (272, 134, 1008, 655), "<p><b>提示</b>：电影票和爆米花一共 18 美元，票比爆米花贵 6 美元，票多少钱？</p>"
        + "<p><b>回答</b>（&lt;think&gt; 里）：设爆米花 p，票 p + 6；先列 p + 6 = 18，得 p = 12、票 18——</p>"
        + "<p class='red'>「等等，不对。」</p><p>意识到只用了票价，而不是票 + 爆米花的总价；改为 p + (p + 6) = 18，得 p = 6，票价 12。</p>"
        + "<p>左下红字：模型学会了自我纠正。</p>", y=120, wmax=720, size=17)
     + src_line("图片来源：magazine.sebastianraschka.com/p/controlling-reasoning-effort-in-llms"))

page(142, "推理强度：越高越准，也越贵", "（原页无标题）",
     fr(142, (150, 30, 1150, 640), "<p>OpenAI 发布 GPT-6 Sol / Luna 时的图：Agents’ Last Exam 上的得分（纵轴）与每个任务的成本（横轴）。</p>"
        + "<p>同一个模型在不同<b>推理强度</b>下的结果连成一条线；红框放大 GPT-6 Astra：低 Low → 中 Medium → 最高 Max，分数和成本一起上升。</p>"
        + "<p>右下：在界面里用滑块选择推理强度（High）。</p>", y=120, wmax=860, size=17)
     + src_line("图片来源：openai.com/index/introducing-gpt-6-sol-and-luna/"))

SP = "background:#0a73b7;color:#fff;padding:6px 12px;font-size:21px;font-weight:600"
SB = "background:#5bbcf5;padding:8px 12px;font-size:21px;font-family:'SF Mono',Menlo,monospace"
h143 = ""
for i, lv in enumerate(["low", "medium", "high"]):
    y = 135 + i * 115
    h143 += at(190, y, 620, "系统提示 System Prompt", SP) + at(190, y + 42, 620, f"Reasoning: {lv}", SB)
h143 += at(190, 495, 620, "用户提示 User Prompt", SP.replace("#0a73b7", "#555")) + at(190, 537, 620, "Solve this math problem...", SB.replace("#5bbcf5", "#ddd"))
page(143, "设置推理强度（GPT-OSS）", "Setting the Reasoning Level (GPT-OSS)",
     h143 + at(860, 220, 380, "GPT-OSS 在<b>系统提示</b>里写一行 Reasoning: low / medium / high 来设定推理强度，用户提示照常写。", "font-size:22px;line-height:1.6"))

GRID = [("#5bbcf5", "#d62728", "#e7298a"), ("#1f8fd6", "#e8622a", "#e7298a"), ("#0a73b7", "#f08a5d", "#f39ac7")]
NAMES = ["通用任务", "通用智能体", "编程智能体"]
LV = ["高", "中", "低"]
g = ""
for r in range(3):
    for c in range(3):
        g += at(720 + c * 175, 330 + r * 72, 165, f"{NAMES[c]}<br>教师（{LV[r]}）",
                f"background:{GRID[r][c]};color:#fff;text-align:center;font-size:17px;padding:6px 0;line-height:1.35")
page(144, "一些做法", "Some ways it is done:",
     at(60, 140, 560, "<b>Inkling（Thinking Machines）</b>", "font-size:24px;text-align:center")
     + at(60, 220, 560, "R(e) = R<sub>task</sub> − λ(e)·N<sub>tokens</sub>", "font-size:34px;text-align:center;font-family:'Times New Roman',serif;font-style:italic")
     + at(60, 340, 560, "<p>低推理强度：把 λ 设得更高</p><p>高推理强度：把 λ 设得更低</p><p style='font-size:17px;color:#555'>（N<sub>tokens</sub> 为生成的 token 数，λ 越大越惩罚长输出）</p>", "font-size:24px;text-align:center")
     + '<div class="abs" style="left:660px;top:130px;height:520px;border-left:3px solid #222"></div>'
     + at(700, 140, 540, "<b>Kimi K3（Moonshot）</b>", "font-size:24px;text-align:center")
     + at(700, 200, 540, "奖励 = 答对 1，答错 0，<br>答错且超出预算 −1", "font-size:23px;text-align:center")
     + g + at(880, 560, 180, "学生 Student", "background:#000;color:#fff;text-align:center;font-size:18px;padding:8px 0")
     + at(700, 610, 540, "多教师蒸馏 Multi Teacher Distillation", "font-size:20px;text-align:center"))

page(145, "用重复采样来扩展", "Scaling with Repeated Sampling",
     fb(145, (50, 226, 1230, 494), "<p><b>第 1 步</b>：生成大量候选解。<b>第 2 步</b>：用验证器（如单元测试、证明检查器、多数投票）挑出最终答案。</p>"
        + "<p>问题 1（<b>覆盖率</b> coverage）：能不能生成出正确解？问题 2（<b>精确率</b> precision）：能不能从生成的样本里认出正确解？</p>", y=140, w=1180, size=19)
     + src_line("图片来源：Large Language Monkeys: Scaling Inference Compute with Repeated Sampling | arXiv 2407.21787"))

page(146, "用重复采样来扩展：覆盖率随样本数上升", "Scaling with Repeated Sampling",
     fr(146, (345, 137, 935, 652), "<p>覆盖率 pass@k 随采样数 k（1 到 10<sup>4</sup>）的变化：MiniF2F-MATH（形式化证明）、CodeContests、MATH 与 GSM8K（后两个用理想验证器 oracle）。</p>"
        + "<p>蓝：Llama-3-8B-Instruct；绿：Llama-3-70B-Instruct；红虚线：GPT-4o 单次尝试。</p>"
        + "<p>采样次数足够多时，这两个开源模型的覆盖率都升到红虚线以上。</p>", y=125, wmax=620, size=18)
     + src_line("图片来源：Large Language Monkeys: Scaling Inference Compute with Repeated Sampling | arXiv 2407.21787"))

page(147, "没有验证器怎么办？自一致性", "What if you don’t have a verifier? Self-Consistency",
     fb(147, (104, 123, 1176, 623), "<p>不用贪心解码只出一条推理（答 $14），而是采样多条不同的推理路径（$18、$26、$18），再对最终答案做<b>多数投票</b>（把推理路径「边缘化」掉），得到 $18。</p>", y=118, w=1030)
     + src_line("图片来源：Self-Consistency Improves Chain of Thought Reasoning in Language Models | arXiv 2203.11171"))

page(148, "没有验证器怎么办？自一致性：效果", "What if you don’t have a verifier? Self-Consistency",
     fr(148, (250, 156, 1030, 633), "<p>ARC（Challenge）准确率随采样推理路径数（0–40）的变化：</p>"
        + "<p><span style='color:#4472c4'>★ 自一致性</span>（多路径投票）：从约 35% 升到约 53%；</p>"
        + "<p><span style='color:#2a9d2a'>■ 采样后排序</span>（多路径）：升到约 44%；</p>"
        + "<p><span style='color:#e8622a'>● 贪心解码</span>（单路径）：约 43%，不变。</p>", y=125, wmax=720, size=19)
     + src_line("图片来源：Self-Consistency Improves Chain of Thought Reasoning in Language Models | arXiv 2203.11171"))

# ---------------- 六、面向智能体的 LLM：结构化输入输出 ----------------
page(152, "为什么需要结构化输入输出", "Motivating Structured I/O",
     fig(152, (102, 143, 1178, 465), 190, 130, 900)
     + at(80, 430, 1120, "<i>越来越多新的 AI 成果来自复合系统。</i>", "font-size:30px;text-align:center;color:#555;font-family:serif")
     + at(80, 510, 1120, "需要一份<b>共享的约定</b>，规定这些系统组件之间如何通信。", "font-size:30px;text-align:center")
     + src_line("图片来源：bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/"))

page(153, "约束解码", "Constrained Decoding",
     at(56, 115, 1180, "强制语言模型按某种特定结构输出", "font-size:26px")
     + fb(153, (87, 289, 1193, 530), "<p>(a) 正则 {\"summary\": \" 对应的普通有限状态机 FSM（逐字符一个状态）；(b) 压缩后的 FSM；(c) 用普通 FSM 解码：每个 token 之间都要调用一次 LLM 解码；(d) 用压缩 FSM 解码：确定的一整段一次填入，只在需要模型决定的地方调用 LLM。</p>", y=200, w=1106)
     + src_line("图片来源：SGLang: Efficient Execution of Structured Language Model Programs | arXiv 2312.07104"))

page(154, "约束解码：SGLang", "Constrained Decoding",
     at(56, 115, 1180, "强制语言模型按某种特定结构输出", "font-size:26px")
     + fb(154, (53, 239, 1227, 481), "<p>图 5：Llama-7B 上的归一化吞吐量（越高越好），对比 SGLang、vLLM、Guidance、LMQL；任务包括 MMLU、ReAct 智能体、生成式智能体、思维树、思维骨架、LLM 评审、HellaSwag、JSON 解码、多轮对话（短 / 长）、DSPy RAG 流水线。</p>"
           + "<p style='font-size:22px;text-align:center'>SGLang 用<b>有限状态机</b>来解码（还有其他优化）。</p>", y=180, w=1150)
     + src_line("图片来源：SGLang: Efficient Execution of Structured Language Model Programs | arXiv 2312.07104"))

page(155, "DSPy 签名", "DSPy Signatures",
     fr(155, (122, 179, 1158, 610), "<p>用一个 <code>Signature</code> 类声明：</p><p>输入字段 <code>message</code>；<br>输出字段 <code>name</code>、<code>email</code>（可以为空）、<code>intent</code>（只能是 meeting / intro / follow-up 之一）。</p>"
        + "<p><code>dspy.Predict</code> 就会返回结构化的 <code>Prediction</code>（name=\"Sarah\"……）。</p><p>图下小字：签名定义任务，并约束输出类型。</p>", y=140, wmax=860, size=18)
     + src_line("图片来源：dspy.ai/current/"))

page(156, "DSPy 签名：看看里面", "DSPy Signatures: Peek inside",
     fr(156, (200, 120, 1085, 668), "<p>DSPy 实际发给模型的提示：</p><p><b>系统提示</b>（蓝）：列出输入字段、输出字段及其类型；规定用 <code>[[ ## 字段名 ## ]]</code> 标记分隔；email 要符合 JSON schema，intent 必须恰好是 meeting / intro / follow-up 之一；最后写明目标「Extract contact info.」</p>"
        + "<p><b>用户提示</b>（灰）：放入 message，要求依次输出 name、email、intent，最后以 <code>[[ ## completed ## ]]</code> 结束。</p>", y=122, wmax=860, size=16))

page(157, "约束模型：分类器", "Constrain the Model: Classifiers",
     at(56, 115, 1180, "在嵌入之上训练一个小的头，把它映射到类别标签", "font-size:26px")
     + fr(157, (266, 174, 1014, 626), "<p>模型 1：DistilBERT 编码句子 “a visually stunning rumination on love”；</p><p>取出的句向量作为模型 2（逻辑回归）的输入；</p><p>模型 2 输出：正面 1 的概率 85%、负面 0 的概率 15% → 判为 1（正面）。</p>", y=175, x=60, wmax=740, size=19)
     + src_line("图片来源：jalammar.github.io/a-visual-guide-to-using-bert-for-the-first-time/"))

page(158, "约束模型：System One 模型", "Constrain the Model: System One Models",
     at(56, 115, 1180, "当下的热门说法，大致就是带可调选项的分类器（用于「决策」）", "font-size:24px")
     + fr(158, (137, 173, 1143, 672), "<p>1. <b>对比式状态-动作预训练</b>：状态编码器（游戏画面）和动作编码器（right jump 等）对齐。</p>"
          + "<p>2. <b>生成候选动作</b>：left / jump / right run，填入 “Mario should {action}.”</p>"
          + "<p>3. <b>零样本动作分类</b>：当前画面与各候选动作算相似度并做 Softmax，选出 jump（80%），在游戏里执行。</p>", y=170, wmax=860, size=16)
     + src_line("图片来源：contrastive-lm.notion.site/"))

page(159, "例子：工具调用", "Example: Tool Calling",
     fr(159, (393, 139, 887, 661), "<p>Toolformer：模型在文本里插入 API 调用，拿到结果后接着写。</p>"
        + "<p>问答 QA：「《新英格兰医学杂志》的出版者是谁？」→ 马萨诸塞医学会</p>"
        + "<p>计算器 Calculator(400 / 1400) → 0.29（29% 通过了测试）</p>"
        + "<p>机器翻译 MT(\"tortuga\") → turtle（乌龟）</p>"
        + "<p>维基搜索 WikiSearch(\"Brown Act\") → 布朗法案是加州保障公众参加地方立法机构会议权利的法案</p>", y=120, x=60, wmax=520, size=18)
     + src_line("图片来源：Toolformer: Language Models Can Teach Themselves to Use Tools | arXiv 2302.04761"))

# ---------------- 七、上下文工程 ----------------
page(161, "提示工程 vs. 上下文工程", "（原页无标题）",
     fr(161, (79, 15, 1201, 646), "<p><b>左：提示工程</b>，针对单轮查询：上下文窗口里只有系统提示和用户消息。</p>"
        + "<p><b>右：面向智能体的上下文工程</b>：可以给模型的东西很多（文档、工具、记忆文件、详细指令、领域知识、消息历史……），每一轮都要<b>精选</b> Curation 放进上下文窗口；工具调用的结果又回到候选池里。</p>", y=120, wmax=900, size=17)
     + src_line("图片来源：anthropic.com/engineering/effective-context-engineering-for-ai-agents"))

page(162, "智能体的上下文里放什么？", "What goes in the context of an agent?",
     bul(60, 170, 1160, ["系统提示 System Prompt", "消息历史 Message History", "记忆 Memories", "工具调用结果 Tool Call Results", "附加文件 Attached Files"], 30))

page(163, "为什么不把一切都放进去？上下文腐烂", "Why not just put everything? Context Rot",
     fb(163, (92, 149, 1188, 650), "<p>OOLONG 的任务要逐条判断再汇总：左「9 月和 8 月，哪个月关于经济的新闻更多？」；右「在这组剧集（12 小时对话转录）里，角色 Jester 施放了几次 Healing Word？」</p>", y=118, w=1000)
     + src_line("图片来源：OOLONG: Evaluating Long Context Reasoning and Aggregation Capabilities | arXiv 2511.02817"))

page(164, "为什么不把一切都放进去？上下文腐烂", "Why not just put everything? Context Rot",
     fr(164, (194, 156, 1086, 633), "<p>各模型在 OOLONG-synth（左）和 OOLONG-real（右）上的得分，横轴为上下文长度（8K–512K）；虚线为随机基线。</p>"
        + "<p>上下文越长，各模型得分越低。</p>", y=125, wmax=820, size=19)
     + src_line("图片来源：OOLONG: Evaluating Long Context Reasoning and Aggregation Capabilities | arXiv 2511.02817"))

page(165, "构建上下文没有唯一做法", "（原页无标题）",
     at(60, 170, 1160, "<p>构建上下文没有唯一的方法，这会是你们在 <b>HW1</b> 里自己动手实验的内容。</p><p style='margin-top:50px'>我们只提供一些实用的建议和考量。</p>",
        "font-size:38px;line-height:1.5;font-weight:600"))

page(166, "避免臃肿", "Avoid bloat",
     at(56, 112, 1180, "有时几个工具就够了。Pi 只有 read、write、edit、bash 四个工具。", "font-size:24px")
     + fr(166, (181, 164, 1099, 635), "<p>Terminal-Bench 2：同一个模型配不同运行框架（Pi、Codex、Claude Code）的每次运行成本（美元）和成功率。</p>"
          + "<p>例：Claude Opus 4.8 上，Pi $0.76 / 72.2%，Codex $0.85 / 72.2%，Claude Code $0.90 / 68.9%；Claude Haiku 4.5 上，Pi 47.8%，Codex 31.1%，Claude Code 41.1%。</p>"
          + "<p>绿框标出每组里的最优项。</p>", y=165, wmax=900, size=16)
     + src_line("图片来源：arena.ai/blog/coding-agents-harness-tax"))

page(167, "避免臃肿：用检索", "Avoid bloat",
     at(56, 112, 1180, "用检索找回最相关的记忆或文件", "font-size:26px")
     + fb(167, (112, 294, 1168, 507), "<p>检索链 Retrieval Chain：提示 → 嵌入模型 → 向量库搜索 → 重排序模型 → 与提示一起交给 LLM → 回复。</p>"
          + "<p style='font-size:24px;text-align:center'>下一讲（RAG）会详细展开！</p>", y=230, w=1056, size=20)
     + src_line("图片来源：developer.nvidia.com/blog/build-a-rag-agent-with-nvidia-nemotron/"))

page(169, "按顺序追加", "Add sequentially",
     at(56, 112, 600, "避免让 KV 缓存失效", "font-size:26px")
     + whole(169, 40, 175, 1000, [(380, 415, 1075, 470, "这些位置向量全都变了。", "color:var(--accent);font-size:21px;text-align:center")], box=(0, 185, 1280, 655))
     + at(560, 135, 260, "失效 Invalidated", "font-size:24px;color:var(--accent);font-weight:700;text-align:center")
     + at(1060, 200, 190, "在最前面插入一个新 token（Actually），后面所有 token 的位置都变了，已缓存的 K、V 全部作废，要重新预填充。", "font-size:16px"))

page(170, "用实验评估上下文选择", "Evaluate context choices empirically",
     at(56, 112, 1180, "可以搭建基准 / 评测来检验你的改动", "font-size:26px")
     + fb(170, (109, 182, 1171, 607), "<p>例：Toolformer 论文在 LAMA、数学基准、问答基准上，对比 Toolformer、禁用 API 的 Toolformer 与 GPT-3（虚线）；横轴为模型参数量（百万）。</p>", y=175, w=1000)
     + src_line("图片来源：Toolformer: Language Models Can Teach Themselves to Use Tools | arXiv 2302.04761"))

page(171, "压缩", "Compaction",
     bul(50, 125, 1180, ["到了需要压缩的时候，上下文已经变得极长。", "新的决策是：新上下文里保留什么。",
                         "留得太多，很快又得再压缩一次。", "丢得太多，可能丢掉完成任务所需的关键上下文。"], 23)
     + fig(171, (313, 375, 968, 660), 50, 370, 610)
     + at(690, 375, 560, "截图（therundownai，2026-02-23）：Meta 超级智能实验室的安全与对齐负责人 Summer Yue 让 OpenClaw 先<b>建议</b>要删的邮件，在她确认前不要动手。但收件箱太大，触发了上下文压缩，智能体丢掉了「先确认再行动」这条指令，开始自行删除邮件；她只好冲到 Mac mini 前把进程杀掉。", "font-size:17px")
     + src_line("图片来源：threads.com/@therundownai"))

page(172, "不同的思路：递归语言模型（RLM）", "Different Philosophy: Recursive LMs (RLMs)",
     whole(172, 30, 120, 690, [(785, 18, 1085, 180, "", "")], box=(208, 14, 1072, 667))
     + at(750, 125, 500, "<p>把超长提示作为<b>变量</b>载入 Python 环境（REPL），根模型（depth=0）不直接读入整段提示（图中红 ✗）。</p>"
          + "<p>根模型写代码查看、切分提示：print(prompt[:100])、prompt.split(\"Chapter 2\")……</p>"
          + "<p>对切出来的片段用 llm_query 递归调用子模型（depth=1），子模型返回子回答。</p>"
          + "<p>最后汇总出最终回答 Final Response。</p>", "font-size:18px")
     + src_line("图片来源：Recursive Language Models | arXiv 2512.24601"))

page(173, "递归语言模型（RLM）：效果", "Recursive LMs (RLMs)",
     fr(173, (190, 78, 1080, 654), "<p>OOLONG trec_coarse（26.3 万 token 上下文）得分：</p>"
        + "<p>GPT-5：34.2%<br>GPT-5-mini：23.2%<br><b>RLM(GPT-5-mini)：51.1%</b><br>RLM(GPT-5)，不用子调用：40.9%<br>ReAct + GPT-5 + BM25：30.7%</p>", y=125, wmax=800, size=20)
     + src_line("图片来源：alexzhang13.github.io/blog/2025/rlm/"))

page(175, "总结", "Summary",
     bul(60, 160, 1160, ["什么是语言模型？",
                         "语言模型架构（Transformer、线性注意力）",
                         "语言模型训练（预训练、中期训练、后训练、面向智能体的训练）",
                         "语言模型推理（预填充 / 解码、推理时扩展）",
                         "面向智能体的 LLM（结构化输入输出、上下文工程）"], 28))

# ==================== 全量译制补页（原 PPT 每一页都有中文版） ====================
# 分节页、动画逐帧页、标题页等。动画帧沿用 p48 / p60 的做法：整页原图 + 盖住英文大标题 + 右侧中文说明；
# 图里的红字标注按 PDF 文字位置盖上中文。


def _spans(n):
    """原 PDF 第 n 页的文字片段：(文字, 字号, 1280 宽坐标框)。"""
    out = []
    for b in d.doc[n - 1].get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            for sp in ln["spans"]:
                if sp["text"].strip():
                    out.append((sp["text"].strip(), sp["size"], [v / d.S for v in sp["bbox"]]))
    return out


def _union(rs, pad=5):
    return (int(min(r[0] for r in rs)) - pad, int(min(r[1] for r in rs)) - pad,
            int(max(r[2] for r in rs)) + pad, int(max(r[3] for r in rs)) + pad)


def tcover(n):
    """盖住原页的英文大标题（字号 ≥ 80 的文字）；逐行盖，不殃及标题旁边的连线。"""
    return [_union([r], 3) + ("", "") for t, s, r in _spans(n) if s >= 80]


LABST = "color:var(--accent);line-height:1.2;text-align:center;display:flex;align-items:center;justify-content:center;"


def lab(n, keys, zh, size=17, color=None, pad=5, extra=""):
    """把原图里的标注（中号字，以 keys 中任一开头的文字行）盖成中文。"""
    rs = [r for t, s, r in _spans(n) if 40 <= s < 80 and any(t.startswith(k) for k in keys)]
    assert rs, (n, keys)
    st = LABST + f"font-size:{size}px;" + (f"color:{color};" if color else "") + extra
    return _union(rs, pad) + (zh, st)


def clr(n):
    """红框标注「Clear Unimportant Memory」：连原红框一起盖掉，重画一个闭合红框。"""
    return lab(n, ["Clear", "Unimportant", "Memory"], "清除不重要的<br>中间结果", 17, "#111", pad=15,
               extra="border:3px solid var(--accent);box-sizing:border-box;")


FOOT = (40, 668, 420, 702, "", "")  # 盖住原页左下角的课程页脚


def step(n, zh, en_title, note, labels=(), size=17, cover_title=True, box=None, foot=True):
    """动画逐帧页：整页原图（盖住英文标题、标注换中文）+ 右侧说明。"""
    covers = (tcover(n) if cover_title else []) + list(labels) + ([FOOT] if foot else [])
    page(n, zh, en_title, whole(n, 40, 120, 950, covers, box=box or FRAME) + at(1010, 125, 245, note, f"font-size:{size}px"))


def bigtitle(zh, en_title, y=250):
    return at(60, y, 1160, zh + "<br>" + en(en_title, 26), "font-size:54px;font-weight:700;text-align:center;line-height:1.35")


TABS = [("什么是语言模型？", "Language Models?"), ("语言模型架构", "Architecture"), ("训练", "Training"),
        ("推理", "Inference"), ("面向智能体的 LLM", "LLMs for Agents")]


def divider(n, zh, en_title, active):
    """大节分隔页：大标题 + 底部五段进度条（当前节红色）。"""
    bar = ""
    for i, (a, b) in enumerate(TABS):
        x = 60 + i * 236
        c = "var(--accent)" if i == active else "#111"
        bar += f'<div class="abs" style="left:{x}px;top:560px;width:220px;border-top:5px solid {c}"></div>'
        bar += at(x, 574, 220, a + "<br>" + en(b, 14), "font-size:18px;text-align:center;line-height:1.35")
    page(n, "", "", bigtitle(zh, en_title, 230) + bar)


def section(n, zh, en_title, extra=""):
    """小节标题页（原页只有一行标题）。"""
    page(n, "", "", bigtitle(zh, en_title, 270) + extra)


FRAME = (0, 0, 1280, 669)  # 比 whole() 默认多留 4px，token 方框底边不被裁掉（页脚从 671 开始）
CREDIT = src_line("图片来源：DeltaNet Explained (Part III) | Songlin Yang")

# ---------------- 开场 ----------------
page(1, "CS 329Z：AI 智能体工程", "CS 329Z: Engineering AI Agents",
     fig(1, (1041, 32, 1236, 227), 1060, 40, 170)
     + at(60, 250, 1160, "面向开发者的大语言模型", "font-size:60px;font-weight:700;color:var(--accent);text-align:center")
     + at(60, 340, 1160, en("LLMs for Builders", 28), "text-align:center")
     + at(60, 470, 1160, "Diyi Yang、Michael Ryan、John Yang", "font-size:32px;text-align:center"))

page(5, "本讲概览", "Lecture Overview",
     bul(60, 160, 1160, ["什么是语言模型？ " + en("What is a Language Model?", 18), "语言模型架构 " + en("Language Model Architecture", 18),
                         "训练 " + en("Training", 18), "推理 " + en("Inference", 18), "面向智能体的 LLM " + en("LLMs for Agents", 18)], 30))

# ---------------- 一、什么是语言模型 ----------------
divider(6, "什么是语言模型？", "What is a Language Model?", 0)

page(7, "语言模型的定义", "（原页无标题）",
     whole(7, 50, 125, 1180, [(38, 500, 348, 583, "一串 token<br>的概率", LABST + "color:#1a73b8;font-size:22px"),
                              (350, 518, 464, 566, "等于", LABST + "color:#111;font-size:22px"),
                              (477, 500, 755, 583, "从第一个到最后一个<br>token 的乘积", LABST + "font-size:22px"),
                              (755, 500, 1254, 583, "每个 token 在给定前面所有<br>token 条件下的概率", LABST + "color:#1a7a1a;font-size:22px")],
           box=(0, 130, 1280, 600)))

page(9, "这就是语言模型", "（原页无标题）",
     whole(9, 50, 125, 1180, [(115, 505, 425, 590, "这就是<br>语言模型", LABST + "font-size:26px")], box=(0, 130, 1280, 600))
     + at(60, 590, 1160, "被圈出的 P(x<sub>1:T</sub>)，即整串 token 的概率，就是语言模型要建模的东西", cls="cap", style="text-align:center;font-size:18px"))

section(10, "生成式 vs. 判别式模型", "Generative vs. Discriminative Models")

page(12, "小测验", "Knowledge Check",
     at(60, 130, 1160, "按下式对 token 序列的概率建模的语言模型，是<b>生成式</b>还是<b>判别式</b>的？", "font-size:28px")
     + fig(12, (100, 205, 1150, 520), 170, 200, 940)
     + at(60, 530, 1160, "这不是脑筋急转弯，只是这里的记号容易让人绕进去。", "font-size:26px;text-align:center"))

section(14, "语言模型采样", "Language Model Sampling")


def _tree(n):
    page(n, "下一个 token 的候选", "（原页无标题）",
         whole(n, 40, 120, 900, [FOOT], box=(0, 0, 1280, 705))
         + at(1010, 140, 245, "<p>给定前文 <b>The class was about</b>，模型对下一个 token 给出一组候选：</p>"
              "<p>to、as、the、a、two、how、getting、three、time、“ ……</p>", "font-size:18px"))


_tree(15)

page(16, "每个候选的条件概率", "（原页无标题）",
     whole(16, 40, 120, 950, [FOOT], box=FRAME)
     + at(1010, 130, 245, "<p>P(to | The, class, was, about) = 0.3171</p><p>as 0.0491 · the 0.036 · a 0.033 · two 0.0147 · how 0.0124 · "
          "getting 0.0101 · three 0.01 · time 0.0091 · “ 0.0081</p><p>每个候选都是「给定前面四个 token」时的条件概率。</p>", "font-size:17px"))


def _bars(n, note):
    page(n, "下一个 token 的概率分布", "（原页无标题）", whole(n, 40, 120, 950, [FOOT], box=FRAME) + at(1010, 140, 245, note, "font-size:18px"))


_bars(17, "<p>把各候选的概率画成条形图。</p><p>橙框：概率最高的 <b>to</b>（0.3171）。</p>")

page(19, "采样结果", "（原页无标题）",
     whole(19, 40, 120, 950, [FOOT], box=FRAME)
     + at(1010, 140, 245, "<p>一步步采样下去，得到：</p><p><b>The class was about to begin.</b></p><p>（p18：被选中的 begin 并不是概率最高的候选）</p>", "font-size:18px"))

page(23, "延伸阅读", "Further Reading",
     bul(60, 150, 1160, ["<b>大语言模型的解码策略</b> " + en("Decoding Strategies in Large Language Models", 18)
                         + "<br><span class='mono' style='font-size:20px'>https://huggingface.co/blog/mlabonne/decoding-strategies</span>",
                         "<b>分词器</b> " + en("Tokenizers", 18) + "<br><span class='mono' style='font-size:20px'>https://huggingface.co/learn/llm-course/en/chapter2/4</span>",
                         "<b>生成模型</b> " + en("Generative Models", 18) + "<br><span class='mono' style='font-size:20px'>https://deepgenerativemodels.github.io/notes/introduction/</span>"], 27))

# ---------------- 二、语言模型架构 ----------------
divider(24, "语言模型架构", "Language Model Architecture", 1)
section(26, "Transformer", "Transformers", CREDIT)

DEC = ("仅解码器 Transformer", "Decoder-only Transformer")
step(28, *DEC, "<p>输入是一串 token：<b>The、class、was、about</b>。</p><p>接下来 p28–60 一步步搭出仅解码器 Transformer。</p>")
step(29, *DEC, "<p>每个 token 先查表得到一个<b>词向量</b>（Embedding，彩色圆点组成的向量，每种颜色对应一个 token）。</p>",
     [lab(29, ["Embedding"], "词向量", 20)])
step(30, *DEC, "<p>再加上<b>位置向量</b>（Positional Embedding，黑点向量）：词向量 + 位置向量，模型才知道每个 token 在第几位。</p>",
     [lab(30, ["Positional", "Embedding"], "位置向量", 20)])
step(31, *DEC, "<p>把各位置的向量堆叠成一个矩阵（每行对应一个 token），送进后面的层。</p>")

page(32, "", "",
     at(60, 250, 1160, "<span class='red'>重要！</span>注意力这里要<i style='color:#1a8be0'>仔细听</i>！", "font-size:52px;font-weight:700;text-align:center")
     + at(60, 340, 1160, en("Important! Pay Close Attention Here!", 22), "text-align:center")
     + at(60, 410, 1160, "这里跟不上的话，本讲后面的大部分内容都会很难懂！", "font-size:32px;font-weight:600;text-align:center")
     + at(60, 470, 1160, en("If you get lost here much of the rest of the lecture will be very confusing!", 18), "text-align:center"))

ATT = ("注意力层", "Attention Layer")
step(33, *ATT, "<p>注意力层的输入：上一步堆叠好的矩阵（每行对应一个 token）。</p>")
step(34, *ATT, "<p>先做<b>层归一化</b>（Layer Norm）。</p>")
step(35, *ATT, "<p>分别乘以三个权重矩阵 W<sub>Q</sub>、W<sub>K</sub>、W<sub>V</sub>，得到<b>查询 Q、键 K、值 V</b> 三组激活值（K 画成转置 K<sup>T</sup>）。</p>",
     [lab(35, ["Matrix", "Multiply", "obtain", "activations"], "矩阵乘法，<br>得到 Q、K、V<br>激活值", 18)])
step(36, *ATT, "<p>左边是注意力公式 Attention(Q, K, V) = softmax(QK<sup>T</sup>/√d<sub>k</sub>)V，灰色部分还没讲到。</p>"
     "<p>第一步：<b>Q × K<sup>T</sup></b>，得到每对 token 之间的打分矩阵。</p>")
step(37, *ATT, "<p>加上<b>因果注意力掩码</b>：每个 token 只能看自己和前面的 token，表示「未来」的右上角被涂黑。</p>",
     [lab(37, ["Causal", "Attention", "Mask"], "因果<br>注意力<br>掩码", 18)])
step(38, *ATT, "<p>打分除以 <b>√d<sub>k</sub></b>（d<sub>k</sub> 是键向量的维度）。</p>")
step(39, *ATT, "<p>做 <b>Softmax</b>：每一行变成一组和为 1 的注意力权重。</p>")
step(40, *ATT, "<p>注意力权重 <b>× V</b>：按权重把各 token 的值向量加权求和。公式至此完整。</p>")
step(41, *ATT, "<p>再乘输出矩阵 <b>W<sub>O</sub></b>，投影回模型维度。</p>",
     [lab(41, ["Matrix", "Multiply", "project", "to model", "dimensions"], "矩阵乘法，<br>投影回<br>模型维度", 18)])
step(42, *ATT, "<p><b>残差连接</b>：把注意力层的结果加回到它的输入上。</p>",
     [lab(42, ["Residual", "Connection"], "残差连接", 20)])
step(43, "注意力层 → 多头注意力层", "Attention Layer → Multi-Head Attention Layer",
     "<p>以上就是一个（单头）注意力层。</p><p>接下来把它扩展成<b>多头注意力层</b>，分三步。</p>", cover_title=False)

MHA = ("多头注意力层", "Multi-Head Attention Layer")
step(44, *MHA, "<p>第 1 步：<b>多组权重矩阵</b>（下一页展开成多份）。</p>", [lab(44, ["1. Multiple", "Weight", "Matrices"], "1. 多组<br>权重矩阵", 20)])
step(45, *MHA, "<p>每个头各有一组 W<sub>Q</sub>、W<sub>K</sub>、W<sub>V</sub>（图中层叠的方块），各自独立算一遍注意力。</p>",
     [lab(45, ["1. Multiple", "Weight", "Matrices"], "1. 多组<br>权重矩阵", 20)])
step(46, *MHA, "<p>第 2 步：把各个头的注意力输出<b>拼接</b>起来（右上角变宽的矩阵）。</p>",
     [lab(46, ["1. Multiple", "Weight", "Matrices"], "1. 多组<br>权重矩阵", 20),
      lab(46, ["2. Concatenate", "Attention", "Outputs"], "2. 拼接各头的<br>注意力输出", 18)])
step(47, *MHA, "<p>第 3 步：用一个<b>更大的投影矩阵</b> W<sub>O</sub> 把拼接结果投影回模型维度，再经残差连接加回输入。</p>",
     [lab(47, ["1. Multiple", "Weight", "Matrices"], "1. 多组<br>权重矩阵", 20),
      lab(47, ["2. Concatenate", "Attention", "Outputs"], "2. 拼接各头的<br>注意力输出", 18),
      lab(47, ["3. Bigger", "Projection"], "3. 更大的<br>投影矩阵", 18)], cover_title=False)

step(49, *DEC, "<p>回到全局视角：粉色大块就是刚搭好的整个多头注意力层，下一页把它收成一个方块。</p>", cover_title=False)
step(50, *DEC, "<p>粉色方块：<b>多头因果自注意力层</b>（Multi-head, Causal Self-Attention Layer）。输入先经 Layer Norm 再送进它。</p>")
step(51, *DEC, "<p>注意力层的输出再做一次 <b>Layer Norm</b>。</p>")
step(52, *DEC, "<p><b>残差连接</b>：把注意力层的输入加到它的输出上（左侧带 + 的箭头），再进入 Layer Norm。</p>")
step(53, *DEC, "<p>接着是<b>前馈层</b>（Feed Forward），输出蓝色向量。</p>")
step(54, *DEC, "<p>第二条<b>残差连接</b>：把前馈层的输入加到它的输出上（右侧带 + 的箭头）。</p>")
step(55, *DEC, "<p>红色大块 = 上面这一整套：Layer Norm → 多头因果自注意力 → 残差 → Layer Norm → 前馈层 → 残差。</p>")
step(56, *DEC, "<p>这一整套叫一个 <b>Transformer 块</b>（Transformer Block），重复堆叠 <b>N</b> 次（x N）。</p>")
step(57, *DEC, "<p>N 个块之后再做一次 Layer Norm，接 <b>LM Head</b>（语言模型输出头）。</p>")
step(58, *DEC, "<p>LM Head 为每个位置输出一个打分向量（深红色）。</p>")
step(59, *DEC, "<p>对它做 <b>Softmax</b>，得到每个位置上下一个 token 的概率分布。</p>")

section(63, "线性注意力", "Linear Attention", CREDIT)
step(64, "注意力层 → 线性注意力", "Attention Layer → Linear Attention",
     "<p>从刚才的注意力层出发，看它怎样变成<b>线性注意力</b>。</p><p>为了看清楚，先只看第一个 token：The。</p>")
LIN = ("线性注意力", "Linear Attention")
step(65, *LIN, "<p>这是标准 Softmax 注意力的完整计算过程：Q × K<sup>T</sup> → ÷√d<sub>k</sub> → Softmax → × V → W<sub>O</sub> → 残差。</p>")
step(66, *LIN, "<p><b>去掉 Softmax</b>：Q × K<sup>T</sup> 之后不再做 ÷√d<sub>k</sub> 和 Softmax，只剩矩阵乘法。</p>",
     [lab(66, ["“Drop"], "「去掉 Softmax」", 20)])
step(68, *LIN, "<p>重新从头看：输入经 Layer Norm，由 W<sub>Q</sub>、W<sub>K</sub>、W<sub>V</sub> 得到 Q、K、V。</p>")
step(69, *LIN, "<p>换个结合顺序：<b>先算 K<sup>T</sup> × V</b>，得到状态 <b>S<sub>1</sub></b>。</p><p>红框：此时只处理了第一个 token。</p>", box=(0, 0, 1280, 692), foot=False)
step(70, *LIN, "<p>再用 <b>Q 乘状态 S<sub>1</sub></b>，得到这个位置的输出。</p>")
step(71, *LIN, "<p>输出经 W<sub>O</sub> 投影回模型维度，再经残差连接加回输入。</p>")

UPD = ("线性注意力：更新规则", "Linear Attention Update Rule")
CLR = "清除不重要的<br>中间结果"
step(72, *UPD, "<p>下面看新 token 到来时，状态怎样<b>更新</b>。</p>")
step(73, *UPD, "<p>清除不重要的中间结果：只需留下状态 S<sub>1</sub>。</p>", [clr(73)])
step(75, *UPD, "<p>下一个 token <b>class</b> 进来：同样先经 Layer Norm。上一步只留下了状态 S<sub>1</sub>。</p>")
step(76, *UPD, "<p>算出 class 的 Q、K、V。</p>")
step(77, *UPD, "<p>算出 class 的 K<sup>T</sup> × V。</p>")
step(78, *UPD, "<p>把它<b>加到旧状态 S<sub>1</sub> 上</b>，得到新状态 S<sub>2</sub>；再用 Q 乘 S<sub>2</sub>。</p>")
step(79, *UPD, "<p>得到 class 位置的输出，经 W<sub>O</sub> 投影、残差相加。</p>")
step(80, *UPD, "<p>再次清除中间结果，只留下状态 S<sub>2</sub>。</p>", [clr(80)])
step(81, *UPD, "<p>第三个 token <b>was</b>：S<sub>2</sub> 加上 was 的 K<sup>T</sup>V 得到 S<sub>3</sub>，依此类推。</p>"
     "<p>每来一个 token，只和这个压缩后的状态交互（p82）。</p>")
section(86, "汇总", "Bringing it together", CREDIT)

# ---------------- 三、训练 ----------------
divider(92, "LLM 训练", "LLM Training", 2)
section(93, "定义损失", "Defining the Loss")

page(94, "训练数据（示例）", "Training Data (Example)",
     whole(94, 40, 120, 950, [c for c in tcover(94) if c[1] < 150] + [FOOT], box=FRAME)
     + at(1010, 140, 245, "<p>一段训练文本：</p><p>「这门课讲的是智能体如何工作，以及如何构建能<b>使用工具、检索信息、跨多个步骤完成任务</b>的 AI 系统……」</p>", "font-size:18px"))

_tree(95)
_bars(96, "<p>训练时我们知道真实文本是：</p><p><b>The class was about how agents work…</b></p><p>左边是模型在 “about” 之后给出的下一个 token 分布。</p>")
_bars(97, "<p>红框：真实的下一个 token 是 <b class='red'>how</b>，模型只给了它 <b>0.0124</b> 的概率。</p>")
page(98, "只看真实 token 的概率", "（原页无标题）",
     whole(98, 40, 120, 950, [FOOT], box=FRAME)
     + at(1010, 140, 245, "<p>只保留真实 token：P(<b class='red'>how</b>) = 0.0124。</p><p>训练要做的，就是把真实下一个 token 的概率调高（下一页起：交叉熵损失）。</p>", "font-size:18px"))

section(101, "预训练", "Pretraining")
page(105, "数据：DCLM 数据示例", "Data — Examples of Data from DCLM",
     whole(105, 40, 120, 950, tcover(105) + [_union([r for t, s, r in _spans(105) if t.startswith("Examples of Data")]) + ("", ""), FOOT], box=FRAME)
     + at(1010, 140, 245, "<p>DCLM 数据集里的几份网页文本，叠放展示：</p><p>Fortran 内置函数 EOSHIFT 的文档、AnimeSuki 动漫论坛的帖子、美国烹饪学院（Culinary Institute of America）烘焙课的报道……</p>"
          "<p>预训练数据就是这样五花八门的原始网页文字。</p>", "font-size:17px"))
section(108, "中期训练", "Midtraining")
section(112, "后训练", "Posttraining")

# ---------------- 四、推理 ----------------
divider(119, "LLM 推理", "LLM Inference", 3)
section(120, "预填充与解码", "Prefill and Decode")
step(124, "预填充", "Prefill", "<p><b>预填充</b>：把提示里的全部 token（The class was about）一次性并行送进注意力层计算。</p>")
DECD = ("解码", "Decode")
step(125, *DECD, "<p><b>解码</b>：一个一个地生成 token。先算第一个 token The。</p>")
step(126, *DECD, "<p>清除不重要的中间结果：<b>K 和 V 保留下来</b>（K<sup>T</sup>、V 里的点还在）。</p>",
     [clr(126)])
step(127, *DECD, "<p>下一个 token class：只为它算新的 q、k、v，k、v 接到保留的 K、V 后面，再和全部 K、V 做注意力。</p>")
step(128, *DECD, "<p>再次清除中间结果，K、V 继续保留（现在有 2 个 token）。</p>",
     [clr(128)])
step(129, *DECD, "<p>第三个 token was：同样只算新 token，K、V 再加一列。</p>")
step(130, *DECD, "<p>清除中间结果，K、V 保留 3 个 token。</p>", [clr(130)])
step(131, *DECD, "<p>第四个 token about。</p>")
step(132, *DECD, "<p>清除中间结果，K、V 保留 4 个 token。</p>", [clr(132)])
step(133, "KV 缓存", "（原页无标题）",
     "<p>这些保留下来的 K 和 V 就是 <b>KV 缓存</b>：每个已处理 token 的键和值。生成新 token 时直接复用，不用重算。</p>",
     [lab(133, ["KV Cache"], "KV 缓存", 22)], cover_title=False)
section(138, "推理时扩展（测试时扩展）", "Inference Time Scaling (Test Time Scaling)")

# ---------------- 五、面向智能体的 LLM ----------------
divider(149, "面向智能体的 LLM", "LLMs for Agents", 4)
page(150, "智能体：关键组件", "Agents: Key Components",
     zh_slides.components("检索、计算器、代码、搜索、文件操作……", hl="core"))
section(151, "结构化输入输出", "Structured I/O")
section(160, "上下文工程", "Context Engineering")
step(168, "按顺序追加：避免让 KV 缓存失效", "Add sequentially",
     "<p>新内容<b>按顺序追加</b>到上下文末尾，前面 token 的 K、V 就能继续复用。</p><p>如果改动了前面的内容，从改动处往后的 KV 缓存都得重算。</p>",
     [lab(168, ["Avoid invalidating"], "", 18)])
divider(174, "总结", "Summary", None)
section(176, "周三见，下一讲：RAG！", "See you on Wednesday for RAG!")


d.run()
