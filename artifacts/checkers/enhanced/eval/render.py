import textwrap, sys
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 17)
BOLD = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 17)
def render(txt_file, out, title, width=104):
    raw = open(txt_file).read().rstrip('\n').split('\n')
    lines = []
    for ln in raw:
        if len(ln) <= width: lines.append(ln)
        else:
            ind = len(ln) - len(ln.lstrip())
            lines += textwrap.wrap(ln, width, subsequent_indent=' ' * (ind + 2), initial_indent='', drop_whitespace=False) 
    cw, lh = 10.2, 24
    W = int(width * cw) + 40
    H = int(len(lines) * lh) + 40 + 34
    im = Image.new('RGB', (W, H), '#f8fafc')
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 30], fill='#1e293b')
    d.text((14, 6), title, font=BOLD, fill='#e2e8f0')
    y = 46
    for i, ln in enumerate(lines):
        f = BOLD if (i == 0) else FONT
        d.text((20, y), ln, font=f, fill='#0f172a')
        y += lh
    d.rectangle([0, 0, W - 1, H - 1], outline='#94a3b8')
    im.save(out)
    return im.size
if __name__ == '__main__':
    for n, t in [(1, 'run1.txt'), (2, 'run2.txt'), (3, 'run3.txt'), (4, 'run4.txt'), (5, 'run5.txt'), (6, 'run6.txt'), (7, 'run7.txt'), (8, 'run8.txt')]:
        print(n, render(t, 'fig_run%d.png' % n, 'python eval/experiments.py  >  %s' % t))
