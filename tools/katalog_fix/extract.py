import pikepdf, pdfplumber, logging, re, sys, json
sys.path.insert(0,'/home/claude/katfix')
from fix import parse_cmap
logging.getLogger('pdfminer').setLevel(logging.ERROR)

def blocks_of(path):
    pdf=pikepdf.open(path); pl=pdfplumber.open(path); cache={}; out=[]
    for pn,page in enumerate(pdf.pages):
        fonts=page.Resources.get('/Font',{}); maps={}
        for k in fonts.keys():
            fo=fonts[k]; key=fo.objgen
            if key not in cache: cache[key]=parse_cmap(fo.ToUnicode.read_bytes()) if '/ToUnicode' in fo else {}
            maps[k]=cache[key]
        ops=pikepdf.parse_content_stream(page); cur=None; font=None; bl=[]
        for i,(o,op) in enumerate(ops):
            s=str(op)
            if s=='BT': cur=[i,None,'']
            elif s=='Tf': font=str(o[0])
            elif s in('Tj','TJ',"'",'"') and cur is not None:
                for it in (o[0] if s=='TJ' else [o[-1]]):
                    if isinstance(it,pikepdf.String): cur[2]+=''.join(maps.get(font,{}).get(b,'?') for b in bytes(it))
            elif s=='ET' and cur is not None:
                cur[1]=i; bl.append(cur); cur=None
        chars=[c for c in pl.pages[pn].chars if c['text'].strip()]
        k=0; res=[]
        for (a,b,t) in bl:
            n=len(re.sub(r'\s','',t))
            cs=chars[k:k+n]; k+=n
            got=''.join(c['text'] for c in cs)
            if got!=re.sub(r'\s','',t): raise SystemExit(f'mismatch p{pn}: {t!r} vs {got!r}')
            if not cs: continue
            c0=cs[0]
            res.append(dict(a=a,b=b,text=t.replace('\n',' ').strip(),x0=min(c['x0'] for c in cs),x1=max(c['x1'] for c in cs),
                top=min(c['top'] for c in cs),bottom=max(c['bottom'] for c in cs),size=round(c0['size'],2),font=c0['fontname'].split('+')[-1],
                color=tuple(round(x,4) for x in (c0['non_stroking_color'] or (0,))), cs=cs))
        if k!=len(chars): print('leftover chars p',pn,len(chars)-k, file=sys.stderr)
        out.append(res)
    return pdf, pl, out

def paragraphs(blocks):
    paras=[]
    for bl in blocks:
        if paras:
            p=paras[-1]; q=p[-1]
            same=(q['font']==bl['font'] and q['size']==bl['size'] and q['color']==bl['color'])
            dy=bl['top']-q['top']
            if same and abs(bl['x0']-q['x0'])<1.5 and 1.05*bl['size']<dy<2.2*bl['size']:
                p.append(bl); continue
        paras.append([bl])
    return paras

if __name__=='__main__':
    pdf,pl,pages=blocks_of(sys.argv[1])
    seen=[]
    for pn,bls in enumerate(pages):
        for p in paragraphs(bls):
            t=' '.join(b['text'] for b in p)
            if t not in seen: seen.append(t)
    json.dump(seen,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
    print(len(seen))
