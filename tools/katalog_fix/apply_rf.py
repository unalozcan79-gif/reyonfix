import json,glob,re,sys
sys.path.insert(0,'.')
import rf1,rf2
rest=json.load(open('rf_rest.json'))
R={**rf1.R,**rf2.R}
assert sorted(R)==list(range(len(rest))), set(range(len(rest)))-set(R)
M={rest[i]:R[i] for i in R}
NAMES={}
files=sorted(glob.glob('/home/claude/reyonfix/content/categories/*.json'))+sorted(glob.glob('/home/claude/reyonfix/content/products/*.json'))
for f in files:
    d=json.load(open(f)); 
    if 'names' in d: NAMES[d['names']['en']]=M.get(d['names']['en'])
miss=set()
def seg(s,k):
    if s in M: return M[s][k]
    for t,v in rf2.TPL.items():
        if s.endswith(t):
            n=s[:-len(t)]
            if n in M: return v[k].format(n=M[n][k])
    miss.add(s); return None
for f in files:
    d=json.load(open(f))
    for fld in ['names','descs','features','uses','details']:
        v=d.get(fld)
        if not isinstance(v,dict) or 'en' not in v: continue
        for k,L in ((0,'nl'),(1,'ka')):
            x=v['en']
            if isinstance(x,list): out=[seg(i.strip(),k) for i in x]
            elif fld=='details':
                out='\n\n'.join(' '.join(seg(s.strip(),k) or '' for s in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',p.strip()) if s.strip()) for p in x.split('\n\n'))
            else: out=seg(x.strip(),k)
            v[L]=out
    if '--write' in sys.argv:
        open(f,'w').write(json.dumps(d,ensure_ascii=False,indent=2))
print('miss',len(miss)); [print(repr(m)) for m in miss]
