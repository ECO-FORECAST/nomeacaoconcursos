"""Caderno gravado sem espaço entre as palavras: acha os espaços pela posição de cada letra na página da banca e devolve a questão em texto.
Nenhuma letra muda: o resultado sem espaços tem de ser igual ao texto lido. Grava robo/espaco.json e robo/espaco_rel.txt; quem publica é conserta.acertos() com robo/espaco_ok.json."""
import sys,re,os,json,glob,time,unicodedata,subprocess
from collections import Counter,defaultdict
sys.path.insert(0,'robo');import provas,auto,conserta
T0=time.time();NU=lambda s:re.sub(r'\s+','',s)
PAL=re.compile(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*")
def glued(q):return bool(conserta.colado(q) or conserta.denso(q) or conserta.COLADAS.search(conserta.LS(q)))
def carrega():
    V=Counter();A={};n=0
    for f in sorted(glob.glob('questoes/*.json')):
        a=os.path.basename(f)[:-5]
        try:J=json.load(open(f))
        except Exception:continue
        if not isinstance(J,dict) or not isinstance(J.get('itens'),list):continue
        g=[q for q in J['itens'] if a[:2] in('a-','f-') and q.get('im') and glued(q)]
        if g:A[a]=g
        for q in J['itens']:
            if q.get('im') or glued(q):continue
            n+=1
            for w in set(PAL.findall(conserta.LS(q))):V[w.lower()]+=1
    return V,A,n
def camadas(pdf,rel):
    """{método:(letras, espaço antes de cada letra)}"""
    O={}
    def poe(nome,it):
        S=[];F=[]
        for c,e in it:
            for k,x in enumerate(unicodedata.normalize('NFKC',c) if c in 'ﬁﬂﬀﬃﬄ' else c):
                if x.isspace():e=True;continue
                S.append(x);F.append(e if k==0 else False);e=False
        O[nome]=(''.join(S),F)
    try:
        import pymupdf
        t=''.join(p.get_text('text') for p in pymupdf.open(pdf));it=[];e=False
        for c in t:
            if c.isspace():e=c!='\n' or e
            else:it.append((c,e));e=False
        poe('mu',it)
    except Exception as x:rel.append('mu '+repr(x)[:150])
    import pdfplumber
    C=[]
    with pdfplumber.open(pdf) as d:
        for p in d.pages:C+=[(c['text'],c['x0'],c['x1'],c['top'],c['size'] or 1,c['fontname'],p.page_number) for c in p.chars];p.close()
    it=[];e=False
    for i,c in enumerate(C):
        if c[0].isspace():e=True;continue
        it.append((c[0],e));e=False
    poe('sp',it)
    D=defaultdict(list)
    for a,b in zip(C,C[1:]):
        if a[6]==b[6] and abs(a[3]-b[3])<1.5 and 0<b[1]-a[1]<3*a[4]:D[a[5],a[0]].append((b[1]-a[1])/a[4])
    AD={k:sorted(v)[len(v)//5] for k,v in D.items() if len(v)>4}
    for nome,lim in(('g1',.09),('g2',.14)):
        it=[];e=False
        for i,c in enumerate(C):
            if c[0].isspace():e=True;continue
            b=C[i-1] if i else None
            if b and b[6]==c[6] and abs(b[3]-c[3])<1.5 and c[1]>b[1]:
                w=min(AD.get((b[5],b[0]),9),(b[2]-b[1])/b[4] if b[2]>b[1] else 9)
                if w<9 and (c[1]-b[1])/b[4]-w>lim:e=True
            it.append((c[0],e));e=False
        poe(nome,it)
    return O,C
def casa(T,S,F):
    """põe em T os espaços que a página mostra; devolve (texto, quantas letras não achou)"""
    L=[];E=[]
    for m in re.finditer(r'(\s*)(\S)',T):L.append(m[2]);E.append(m[1])
    t=''.join(L);p=0;ult=0;nao=0;K=[None]*len(t)
    while p<len(t):
        lo,hi=0,len(t)-p
        mn=min(6,hi)
        if mn<6 and p and S[ult:ult+mn]!=t[p:]:nao+=mn;break
        if S.find(t[p:p+mn])<0:nao+=1;p+=1;continue
        lo=mn
        while lo<hi:
            m=(lo+hi+1)//2
            if S.find(t[p:p+m])>=0:lo=m
            else:hi=m-1
        k=S.find(t[p:p+lo],max(0,ult-200));k=k if k>=0 else S.find(t[p:p+lo])
        for j in range(1,lo):K[p+j]=F[k+j]
        ult=k+lo;p+=lo
    o=[]
    for i,c in enumerate(L):
        e=E[i]
        if not e and i and K[i]:
            if not re.match(r'[,.;:!?)\]”’%]',c) and not L[i-1] in '([“‘':e=' '
        o.append(e+c)
    return ''.join(o).strip(),nao
def ruins(t,V):return [w for w in PAL.findall(t) if len(w)>1 and V[w.lower()]<3 and not (w[0].isupper() and len(w)<14) and not all(V[x.lower()]>=3 for x in w.split('-'))]
FICA=re.compile(r'sublinhad|destacad|grifad|negrito|it[áa]lico|tachad|\[…\]|veja a imagem',re.I)
VO=None;FI=None
def prova(x):
    a,Q=x;f=FI.get(a);rel=[];R={};mc=Counter();MT=Counter();rr=0;V=VO;t0=time.time();pdf=f'/tmp/p{os.getpid()}.pdf'
    if not f:return a,{},[f'{a}: fora da lista'],MT
    try:
        if f['_k']=='f':import fgv;b=fgv.pega(f['pdf'])
        else:b=auto.pega(f['pdf'],90)
        open(pdf,'wb').write(b);O,C=camadas(pdf,rel)
    except Exception as e:return a,{},[f'{a}: {len(Q)} questões, erro {e!r}'[:300]],MT
    for q in Q:
        try:
            B=None
            for nome,(S,F) in O.items():
                z={};nao=0
                for k in('tx','q'):
                    if q.get(k):
                        ls=[]
                        for l in q[k].split('\n'):x,y=casa(l,S,F);nao+=y;ls.append(x)
                        z[k]='\n'.join(ls)
                if q.get('o'):
                    z['o']=[]
                    for l in q['o']:x,y=casa(l or '',S,F);nao+=y;z['o'].append(x)
                t=conserta.LS(z);r=ruins(t,V);s=len(r)*3+nao*.2+sum(len(w)==1 and w.lower() not in 'aeoàéóiv' for w in PAL.findall(t))*.5
                if B is None or s<B[0]:B=(s,nome,z,r,nao)
            s,nome,z,r,nao=B;mc[nome]+=1;p=[];x=conserta.LS(q)
            if NU(conserta.LS(z))!=NU(x):p.append('LETRA MUDOU')
            if q.get('o') and not all((y or '').strip() for y in q['o']):p.append('alternativa vazia')
            if FICA.search(conserta.LS(z)):p.append('destaque')
            if auto.FIG.search(conserta.LS(z)):p.append('figura')
            if auto.RUIMT.search(x) or auto.MATI.search(x) or any(auto.PARTI.search(y) for y in(q.get('o') or [])):p.append('fórmula')
            if r:p.append('palavras: '+' '.join(r[:12]))
            if nao:p.append(f'não achou {nao}')
            R[q['n']]={**z,'p':p,'m':q.get('m'),'pg':q.get('pg')};rr+=bool(p);MT.update({re.sub(r':.*|\d+','',y) for y in p})
        except Exception as e:rel.append(f'{a}#{q["n"]} {e!r}'[:200])
    rel.append(f'{a}: {len(Q)} questões, {rr} a olhar, {dict(mc)}, {len(C)} letras, {time.time()-t0:.0f} s');print(rel[-1],flush=True)
    if a=='f-compesa-9b223' or sum(map(ord,a))%40==0:
        S=''.join(c[0] for c in C);k=S.find(NU(Q[0]['q'])[20:30]);rel.append('   '+' '.join(f'{c[0]}{c[1]:.1f}-{c[2]:.1f}' for c in C[max(0,k-20):k+30]))
    return a,R,rel,MT
def main():
    global VO,FI
    from multiprocessing import get_context
    V,A,n=carrega();VO=V;FI=conserta.fichas();rel=[f'{n} questões no vocabulário, {len(V)} palavras; {sum(map(len,A.values()))} em imagem com texto grudado, {len(A)} provas'];print(rel[0],flush=True);R={};MT=Counter()
    with get_context('fork').Pool(4) as P:
        for a,r,l,m in P.imap_unordered(prova,sorted(A.items()),chunksize=1):
            if r:R[a]=r
            rel+=l;MT.update(m)
    rel.insert(1,str(dict(MT))+f' em {sum(map(len,R.values()))} questões, {time.time()-T0:.0f} s')
    json.dump(R,open('robo/espaco.json','w'),ensure_ascii=False,indent=0);open('robo/espaco_rel.txt','w').write('\n'.join(rel));print('\n'.join(rel)[:3000])
if __name__=='__main__':main()
