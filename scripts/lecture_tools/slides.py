"""课程幻灯片 PDF：逐页抽文字 + 把纯图页拼成总览图，方便对照转录稿阅读。

用法：
  python3 -I slides.py <slides.pdf> <输出目录>              # 抽文字，打印每页文字，标出纯图页
  python3 -I slides.py <slides.pdf> <输出目录> 14,16,21,22   # 另把这些页拼成总览图 sheet_*.png（每张 8 页）
  python3 -I slides.py <slides.pdf> <输出目录> --render 5,6,29-31   # 导出单页图片 p05.jpg…，供笔记插图（不打印文字）

依赖：pymupdf（pip install pymupdf）
"""
import sys, os, re
import pymupdf


def dump_text(doc):
    empty = []
    for i, p in enumerate(doc, 1):
        t = p.get_text().strip().replace("\n", " | ")
        print(f"--- p{i}: {t[:600]}")
        if len(re.sub(r"https?://\S+", "", t)) < 20:  # 只有网址的页也算图片页
            empty.append(i)
    print(f"\n共 {len(doc)} 页；文字很少（多半是图片/截图，需要看图）的页：{','.join(map(str, empty))}")


def parse_pages(spec):
    pages = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        pages += range(int(a), int(b or a) + 1)
    return pages


def render_pages(doc, pages, out, width=1280, quality=80):
    """单页导出为 JPEG：宽 width 像素，文件名 pNN.jpg（两位页码，便于排序和在笔记里引用）。"""
    for n in pages:
        page = doc[n - 1]
        z = width / page.rect.width
        path = os.path.join(out, f"p{n:02d}.jpg")
        page.get_pixmap(matrix=pymupdf.Matrix(z, z)).save(path, jpg_quality=quality)
        print("导出:", path)


def contact_sheets(doc, pages, out):
    W, H, cols, per = 640, 360, 2, 8
    for s in range(0, len(pages), per):
        chunk = pages[s:s + per]
        rows = (len(chunk) + 1) // cols
        sheet = pymupdf.open()
        pg = sheet.new_page(width=W * cols, height=H * rows)
        for k, n in enumerate(chunk):
            r = pymupdf.Rect((k % cols) * W, (k // cols) * H, (k % cols + 1) * W, (k // cols + 1) * H)
            pg.show_pdf_page(r, doc, n - 1)
            pg.insert_text((r.x0 + 6, r.y0 + 16), str(n), fontsize=14, color=(1, 0, 0))
        path = os.path.join(out, f"sheet_{s // per + 1}.png")
        pg.get_pixmap(dpi=110).save(path)
        print("总览图:", path, "页:", chunk)


if __name__ == "__main__":
    doc = pymupdf.open(sys.argv[1])
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 4 and sys.argv[3] == "--render":
        render_pages(doc, parse_pages(sys.argv[4]), out)
        sys.exit()
    dump_text(doc)
    if len(sys.argv) > 3:
        contact_sheets(doc, parse_pages(sys.argv[3]), out)
