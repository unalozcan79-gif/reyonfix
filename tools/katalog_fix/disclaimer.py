"""Katalog arka sayfa notunu (200 model) yeni metinle değiştirir; metin Chrome ile görüntü olarak çizilir (Arapça şekillendirme için)."""
import sys, io, os, glob, asyncio, pikepdf
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
sys.path.insert(0, '/home/claude/katnl')
from extract import blocks_of
from playwright.async_api import async_playwright
import base64
CAIRO = 'data:font/woff2;base64,' + base64.b64encode(open('/home/claude/pdfgen/static/cairo-ar.woff2','rb').read()).decode()
NEW = {
 'tr': [("Inter", "normal", "Katalogdaki ürünler, 700'ü aşkın ürün gamımızdan bir seçkidir; tüm modellerimiz için bizimle iletişime geçin. Tüm ürünler özel ölçü ve renkte üretilir; sahne görselleri temsilidir."),
        ("Lora", "italic", "This catalogue presents a selection from our range of 700+ models; contact us for the full range. All products are made to measure; scene images are illustrative.")],
 'en': [("Inter", "normal", "This catalogue presents a selection from our range of 700+ models; contact us for the full range. All products are made to measure in the size and colour you need; scene images are illustrative.")],
 'de': [("Inter", "normal", "Dieser Katalog zeigt eine Auswahl aus unserem Sortiment von über 700 Modellen; für das gesamte Sortiment kontaktieren Sie uns gern. Alle Produkte werden nach Maß in Ihrer Wunschgröße und -farbe gefertigt; die Szenenbilder dienen der Veranschaulichung.")],
 'fr': [("Inter", "normal", "Ce catalogue présente une sélection de notre gamme de plus de 700 modèles ; contactez-nous pour la gamme complète. Tous les produits sont fabriqués sur mesure, dans les dimensions et les couleurs de votre choix ; les mises en scène sont illustratives.")],
 'ar': [("Cairo", "normal", "يعرض هذا الكتالوج مختارات من تشكيلتنا التي تضم أكثر من 700 طراز؛ تواصلوا معنا للاطلاع على التشكيلة الكاملة. تُصنع جميع المنتجات حسب المقاس واللون المطلوبين، والصور المعروضة توضيحية.")],
}
async def render(paras, width, rtl):
    S = 8
    html = f'''<html><head><style>@font-face{{font-family:Cairo;src:url({CAIRO})}}html,body{{margin:0;background:transparent}}
    #d{{width:{width}px;color:#fff;font-size:7.5px;line-height:12px;direction:{'rtl' if rtl else 'ltr'};text-align:{'right' if rtl else 'left'}}}p{{margin:0}}</style></head>
    <body><div id="d">{''.join(f'<p style="font-family:{f};font-style:{s}">{t}</p>' for f,s,t in paras)}</div></body></html>'''
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(device_scale_factor=S)
        await pg.set_content(html); await pg.wait_for_timeout(400)
        el = await pg.query_selector('#d'); png = await el.screenshot(omit_background=True); bb = await el.bounding_box()
        await b.close()
    return png, bb['width'], bb['height']
def run(L):
    f = glob.glob(f'/home/claude/reyonfix/katalog/reyonfix-*-{L}.pdf')[0]
    pdf, pl, pages = blocks_of(f)
    pn = len(pages) - 1; bl = [b for b in pages[pn] if b['top'] > 495 and abs(b['size'] - 7.5) < 0.2]
    W, H = pl.pages[pn].width, pl.pages[pn].height
    top = min(b['top'] for b in bl); x0 = min(b['x0'] for b in bl); x1 = max(b['x1'] for b in bl)
    rtl = L == 'ar'
    if rtl: x0 = 62
    width = (x1 - x0) + 12 if not rtl else (x1 - x0)
    png, w, h = asyncio.run(render(NEW[L], width, rtl))
    page = pdf.pages[pn]; ops = pikepdf.parse_content_stream(page); drop = set()
    for b in bl: drop.update(range(b['a'], b['b'] + 1))
    page.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream([x for i, x in enumerate(ops) if i not in drop]))
    out = io.BytesIO(); cv = canvas.Canvas(out, pagesize=(W, H))
    xi = x0 if not rtl else x1 - w
    yt = top - 2.5  # satır kutusunun üstü
    cv.drawImage(ImageReader(io.BytesIO(png)), xi, H - yt - h, w, h, mask='auto'); cv.save()
    ov = pikepdf.open(io.BytesIO(out.getvalue())); page.add_overlay(ov.pages[0])
    pdf.save(f + '.tmp', compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate); os.replace(f + '.tmp', f)
    print('ok', L, len(bl), 'blok')
for L in sys.argv[1:]: run(L)
