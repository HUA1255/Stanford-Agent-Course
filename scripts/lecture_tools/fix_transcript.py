"""按勘误表批量订正转录稿 transcript.md / 字幕 transcript.srt。

勘误表是 UTF-8 文本，每行「错误<TAB>正确」，# 开头为注释；按顺序替换，所以长的、具体的写在前面，
通用的词级替换（如 A证→agent）写在后面。

用法：
  python3 -I fix_transcript.py 勘误表.tsv transcript.md --dry-run   # 只报告每条命中次数和未命中（MISS）
  python3 -I fix_transcript.py 勘误表.tsv transcript.md transcript.srt
  python3 -I fix_transcript.py 勘误表.tsv transcript.md transcript.srt --source=本地语音识别

行为：
  - 第一次改某文件前，自动备份为 <名>.原始.<扩展名>（已存在则不覆盖）。
  - .srt 只改字幕文字行，不动序号和时间轴。
  - .md 在第一个一级标题下插入一段订正说明（已有则不重复插）；
    --source= 写明文字来源（默认「自动字幕」；本地转录的稿子用「本地语音识别」）。
  - 字幕每条很短，长短语常被拆在相邻两条里而 MISS：用 grep -n -B1 -A1 找到后手工改。
"""
import sys, os, re, shutil

UNCLEAR = "〔转录不清〕"


def load_rules(path):
    rules = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        a, _, b = line.partition("\t")
        rules.append((a, b.replace("{U}", UNCLEAR)))
    return rules


def apply(text, rules, srt=False):
    hits = {}
    if srt:
        lines = text.split("\n")
        idx = [i for i, l in enumerate(lines) if l.strip() and not l.strip().isdigit() and "-->" not in l]
        body = "\n".join(lines[i] for i in idx)
    else:
        body = text
    for a, b in rules:
        hits[a] = body.count(a)
        body = body.replace(a, b)
    if srt:
        for i, l in zip(idx, body.split("\n")):
            lines[i] = l
        body = "\n".join(lines)
    return body, hits


def add_note(text, source):
    if "订正说明" in text:
        return text
    m = re.search(r"^# .*\n", text, re.M)
    if not m:
        return text
    note = (f"\n> 订正说明：本稿由{source}转写，已对照课程幻灯片订正人名、术语和明显听写错误；"
            f"无法辨认处标为 {UNCLEAR}。原始版本见同文件夹的 transcript.原始.md。\n")
    return text[:m.end()] + note + text[m.end():]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    source = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--source=")), "自动字幕")
    rules = load_rules(args[0])
    for path in args[1:]:
        srt = path.endswith(".srt")
        text = open(path, encoding="utf-8").read()
        new, hits = apply(text, rules, srt)
        print(f"== {path}")
        for a, n in hits.items():
            if n == 0:
                print("  MISS:", a)
        print(f"  命中 {sum(1 for n in hits.values() if n)} / {len(hits)} 条规则，共替换 {sum(hits.values())} 处")
        if dry:
            continue
        root, ext = os.path.splitext(path)
        backup = f"{root}.原始{ext}"
        if not os.path.exists(backup):
            shutil.copy2(path, backup)
            print("  已备份:", backup)
        if not srt:
            new = add_note(new, source)
        open(path, "w", encoding="utf-8").write(new)
        print("  已写入")


if __name__ == "__main__":
    main()
