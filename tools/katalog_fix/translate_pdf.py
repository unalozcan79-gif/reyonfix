"""Reyonfix katalog çevirisi: İngilizce (orijinal) katalogdaki metin bloklarını silip
Hollandaca/Gürcüce karşılıklarını aynı konuma yazar. Ardından katfix/fix.py marka düzeltmesi uygulanır."""
import io, re, sys, json, pikepdf, logging
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
sys.path.insert(0, '/home/claude/katnl'); sys.path.insert(0, '/home/claude/tr_nlka')
from extract import blocks_of, paragraphs
import cat_tr, rf1, rf2
logging.getLogger('pdfminer').setLevel(logging.ERROR)

F = '/home/claude/katfix/fonts/'
D = '/usr/share/fonts/truetype/dejavu/'
for n, f in [('MT', F + 'Montserrat-Thin.ttf'), ('ML', F + 'Montserrat-Light.ttf'), ('IR', F + 'Inter-Regular.ttf'),
             ('IS', F + 'Inter-SemiBold.ttf'), ('IM', F + 'Inter-Medium.ttf'),
             ('DXL', D + 'DejaVuSans-ExtraLight.ttf'), ('DR', D + 'DejaVuSansCondensed.ttf'), ('DB', D + 'DejaVuSansCondensed-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n, f))
LATIN = {'Montserrat-Thin': 'MT', 'Montserrat-Light': 'ML', 'Inter-Regular': 'IR', 'Inter-SemiBold': 'IS', 'Inter-Medium': 'IM'}
GEO = {'Montserrat-Thin': 'DXL', 'Montserrat-Light': 'DXL', 'Inter-Regular': 'DR', 'Inter-SemiBold': 'DB', 'Inter-Medium': 'DR'}

rest = json.load(open('/home/claude/tr_nlka/rf_rest.json'))
R = {**rf1.R, **rf2.R}
TR = {rest[i]: R[i] for i in R}
TR.update(cat_tr.C)
KEEP_RE = re.compile(r'^[\d\s+·.,/:²]*$')


def fnt(name, lang, text):
    if lang == 'ka' and re.search('[Ⴀ-ჿ]', text):
        return GEO.get(name, 'DR')
    return LATIN.get(name, 'IR')


def sw(t, f, s, cs):
    return pdfmetrics.stringWidth(t, f, s) + cs * max(len(t) - 1, 0)


def wrap(text, f, s, cs, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if cur and sw(t, f, s, cs) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur: lines.append(cur)
    return lines


def rgb(c):
    c = tuple(c or (0,))
    return c if len(c) == 3 else (c[0],) * 3


def run(src, dst, lang):
    k = {'nl': 0, 'ka': 1}[lang]
    pdf, pl, pages = blocks_of(src)
    W = pl.pages[0].width
    out = io.BytesIO(); cv = canvas.Canvas(out, pagesize=(W, pl.pages[0].height))
    stats = dict(tr=0, moved=0, shrink=0, wrapped=0)
    for pn, (page, bls) in enumerate(zip(pdf.pages, pages)):
        H = pl.pages[pn].height
        paras = paragraphs(bls)
        items = []
        for p in paras:
            src_t = ' '.join(b['text'] for b in p)
            b0 = p[0]
            orig_font = b0['font']
            ow = max(b['x1'] - b['x0'] for b in p)
            ref = b0['text']
            cs0 = (b0['x1'] - b0['x0'] - pdfmetrics.stringWidth(ref, LATIN.get(orig_font, 'IR'), b0['size'])) / max(len(ref) - 1, 1)
            cs0 = cs0 if abs(cs0) > 0.15 else 0
            lh = (p[1]['top'] - p[0]['top']) if len(p) > 1 else b0['size'] * 1.3
            items.append(dict(p=p, src=src_t, tr=TR[src_t][k] if src_t in TR else None, x0=b0['x0'], x1=max(b['x1'] for b in p),
                              top=b0['top'], base=b0['cs'][0]['y0'], size=b0['size'], font=orig_font, color=b0['color'],
                              cs=cs0, ow=ow, lh=lh, nlines=len(p)))
        # sağ sınırlar ve ekli kodlar (ürün adının hemen sağındaki altın kod)
        for it in items:
            it['attach'] = None
        for it in items:
            if not it['tr'] or it['nlines'] > 1:
                continue
            same = [o for o in items if o is not it and abs(o['top'] + o['size'] - it['top'] - it['size']) < it['size'] * 0.9 and o['x0'] > it['x1'] - 1]
            same.sort(key=lambda o: o['x0'])
            if same and same[0]['x0'] - it['x1'] < 20 and same[0]['size'] < it['size']:
                it['attach'] = same[0]; same[0]['attached'] = True
                rest_ = same[1:]
            else:
                rest_ = same
            it['limit'] = (rest_[0]['x0'] - 14) if rest_ else (W - 40)
        # çerçeveli kod kutuları (re + S)
        ops = pikepdf.parse_content_stream(page)
        reS = [(i, i + 1) for i in range(len(ops) - 1) if str(ops[i][1]) == 're' and str(ops[i + 1][1]) == 'S']
        prs = [r for r in pl.pages[pn].rects if r['stroke'] and not r['fill']]
        boxes = [dict(ops=o, x0=r['x0'], x1=r['x1'], top=r['top'], bottom=r['bottom'], color=r['stroking_color']) for o, r in zip(reS, prs)] if len(reS) == len(prs) else []
        if len(reS) != len(prs):
            print('kutu eşleşmedi s.', pn, len(reS), len(prs))
        def box_for(a):
            for bx in boxes:
                if bx['x0'] - 1 <= a['x0'] and bx['x1'] + 1 >= a['x1'] and bx['top'] - 1 <= a['top'] and bx['bottom'] + 2 >= a['top'] + a['size'] * 0.7:
                    return bx
        # sütun kaydırma
        shifts = []
        drop = set()
        for it in sorted(items, key=lambda i: i['top']):
            col = round(it['x0'] / 8)
            dy = sum(a for x0_, x1_, t_, a in shifts if x0_ - 2 <= it['x0'] <= x1_ and 0 < it['top'] - t_ < 60) if it['top'] < pl.pages[pn].height - 50 else 0
            if not it['tr'] and not dy:
                continue
            if it.get('attached'):
                continue
            text = it['tr'] or it['src']
            f = fnt(it['font'], lang, text)
            s, cs = it['size'], it['cs']
            if it['nlines'] > 1:
                maxw = it['ow'] * (1.03 if lang == 'nl' else 1.0)
                lines = wrap(text, f, s, cs, maxw)
            else:
                att_w = (sw(it['attach']['src'], 'IS', it['attach']['size'], it['attach']['cs']) + 8) if it['attach'] else 0
                limit = it.get('limit', W - 40) - it['x0'] - att_w
                lines = [text]
                if sw(text, f, s, cs) > limit:
                    s2 = max(s * 0.8, s * limit / sw(text, f, s, cs))
                    if sw(text, f, s2, cs) <= limit:
                        s = s2; stats['shrink'] += 1
                    else:
                        s = s * 0.86
                        lines = wrap(text, f, s, cs, limit); stats['wrapped'] += 1
            for b in it['p']:
                drop.update(range(b['a'], b['b'] + 1))
            cv.setFillColorRGB(*rgb(it['color']))
            y = it['base'] - dy
            lh = it['lh'] if it['nlines'] > 1 else s * 1.22
            for i, ln in enumerate(lines):
                t = cv.beginText(it['x0'], y - i * lh); t.setFont(f, s); t.setCharSpace(cs); t.textOut(ln); cv.drawText(t)
            extra = max(0, len(lines) - it['nlines']) * lh
            if extra:
                shifts.append((it['x0'], it['x0'] + max(sw(l, f, s, cs) for l in lines), it['top'], extra))
            if it['attach']:
                a = it['attach']
                for b in a['p']:
                    drop.update(range(b['a'], b['b'] + 1))
                ax = it['x0'] + sw(lines[-1], f, s, cs) + 8
                cv.setFillColorRGB(*rgb(a['color']))
                ay = (a['base'] - dy) - (len(lines) - 1) * lh
                t = cv.beginText(ax, ay); t.setFont('IS', a['size']); t.setCharSpace(a['cs']); t.textOut(a['src']); cv.drawText(t)
                bx = box_for(a)
                if bx:
                    drop.update(bx['ops'])
                    cv.setStrokeColorRGB(*rgb(bx['color'])); cv.setLineWidth(0.75)
                    ddx, ddy = ax - a['x0'], ay - a['base']
                    cv.rect(bx['x0'] + ddx, pl.pages[pn].height - bx['bottom'] + ddy, bx['x1'] - bx['x0'], bx['bottom'] - bx['top'], stroke=1, fill=0)
                stats['moved'] += 1
            stats['tr'] += 1 if it['tr'] else 0
        if drop:
            page.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream([x for i, x in enumerate(ops) if i not in drop]))
        cv.showPage()
    cv.save()
    ov = pikepdf.open(io.BytesIO(out.getvalue()))
    for pg, op in zip(pdf.pages, ov.pages):
        pg.add_overlay(op)
    pdf.save(dst)
    print(lang, stats)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3])
