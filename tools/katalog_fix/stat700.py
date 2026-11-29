import sys, io, re, pikepdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
sys.path.insert(0,'/home/claude/katnl')
from extract import blocks_of
pdfmetrics.registerFont(TTFont('MT','/home/claude/katfix/fonts/Montserrat-Light.ttf'))
def run(path):
    pdf, pl, pages = blocks_of(path)
    pn = 1; bl = [b for b in pages[pn] if re.sub(r'\W','',b['text'])=='200' and b['size']>15]
    assert len(bl)==1, [(b['text'],b['size']) for b in pages[pn] if '200' in b['text']]
    b = bl[0]; c0 = b['cs'][0]
    page = pdf.pages[pn]; ops = pikepdf.parse_content_stream(page)
    page.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream([x for i,x in enumerate(ops) if not (b['a']<=i<=b['b'])]))
    out = io.BytesIO(); W,H = pl.pages[pn].width, pl.pages[pn].height; cv = canvas.Canvas(out, pagesize=(W,H))
    col = b['color']; col = col if len(col)==3 else (col[0],)*3
    cv.setFillColorRGB(*col); cv.setFont('MT', b['size'])
    txt='700+'
    x = b['x0'] if path.find('-ar.')<0 else b['x1'] - pdfmetrics.stringWidth(txt,'MT',b['size'])
    cv.drawString(x, c0['y0'], txt); cv.save()
    ov = pikepdf.open(io.BytesIO(out.getvalue())); page.add_overlay(ov.pages[0])
    pdf.save(path + '.tmp', compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    import os; os.replace(path + '.tmp', path); print('ok', path.split('/')[-1], b['text'])
for p in sys.argv[1:]: run(p)
