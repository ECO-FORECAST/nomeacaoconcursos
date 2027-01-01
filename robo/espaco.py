"""Caderno gravado sem espaço entre as palavras: acha os espaços pela posição de cada letra na página da banca e devolve a questão em texto.
Nenhuma letra muda: o resultado sem espaços tem de ser igual ao texto lido. Grava robo/espaco.json e robo/espaco_rel.txt; quem publica é conserta.acertos() com robo/espaco_ok.json."""
import sys,re,os,json,glob,time,unicodedata,subprocess
from collections import Counter,defaultdict
sys.path.insert(0,'robo');import provas,auto,conserta
T0=time.time();NU=lambda s:re.sub(r'\s+','',s);IG=str.maketrans('‐‑‒–—−“”‘’´`­','------""\'\'\'\'-');ig=lambda s:s.translate(IG)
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
        O[nome]=(ig(''.join(S)),F)
    try:
        import pymupdf
        t=''.join(p.get_text('text') for p in pymupdf.open(pdf));it=[];e=False
        for c in t:
            if c.isspace():e=c!='\n' or e
            else:it.append((c,e));e=False
        poe('mu',it)
    except Exception as x:rel.append('mu '+repr(x)[:150])
    import pdfplumber
    C=[];G=[]
    with pdfplumber.open(pdf) as d:
        for p in d.pages:
            G+=[(p.page_number,g['x0'],g['top'],g['x1'],g['bottom'],k) for k,L in(('im',p.images),('cv',p.curves),('li',p.lines+p.rects)) for g in L if (g['x1']-g['x0']<p.width*.8 or k=='im') and (k=='li' or g['x1']-g['x0']>14 and g['bottom']-g['top']>6)]
            C+=[(c['text'],c['x0'],c['x1'],c['top'],c['size'] or 1,c['fontname'],p.page_number) for c in p.chars];p.close()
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
    PG_=defaultdict(list)
    for c in C:PG_[c[6]].append(c)
    it=[];CO=[]
    for pg in sorted(PG_):
        LN=[]
        for c in sorted(PG_[pg],key=lambda c:c[3]+c[4]):
            b=c[3]+c[4]
            if LN and abs(LN[-1][0]-b)<2.2:LN[-1][1].append(c)
            else:LN.append([b,[c]])
        SG=[]
        for b,l in LN:
            l.sort(key=lambda c:c[1]);a=[l[0]]
            for c in l[1:]:
                if c[1]-a[-1][2]>14:SG.append((a[0][1]>290,b,a));a=[c]
                else:a.append(c)
            SG.append((a[0][1]>290,b,a))
        for _,_,l in sorted(SG,key=lambda x:x[:2]):
            e=False;ult=None
            for c in l:
                if c[0].isspace():e=True;continue
                if ult and not e:
                    w=min(AD.get((ult[5],ult[0]),9),(ult[2]-ult[1])/ult[4] if ult[2]>ult[1] else 9)
                    if w<9 and (c[1]-ult[1])/ult[4]-w>.14:e=True
                it.append((c[0],e));CO.append(c);e=False;ult=c
    poe('geo',it);O['_co']=CO
    return O,C,G
def casa(T,S,F):
    """põe em T os espaços que a página mostra; devolve (texto, quantas letras não achou)"""
    L=[];E=[]
    for m in re.finditer(r'(\s*)(\S)',T):L.append(m[2]);E.append(m[1])
    t=ig(''.join(L));p=0;ult=0;nao=0;K=[None]*len(t)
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
FICA=re.compile(r'sublinhad|em destaque|assinalad[oa]s? (?:no|na|em|nos)\b|em caixa|destacad|grifad|negrito|it[áa]lico|tachad|\[…\]|veja a imagem',re.I)
VO=None;FI=None
kp=lambda y:y if y.startswith('suspeita') else re.sub(r':.*|\d+','',y).strip()
EXATA=re.compile(r'Matem|F[íi]sica$|Qu[íi]mica|Estat[íi]stica|Engenharia|Tecnologia|Inform[áa]tica|Racioc|Econom|Contab|Arquitet|Geolog')
NT={};CURTA=set('a o e é à as os ao da do de em no na um se ou eu ir só já há às foi que não por nos nas aos das dos uma com mas seu sua são sem ser'.split())
import math,functools
TORTO=re.compile(r"briga de|a pensa|quitar d|as um|com partida|a para|(?:^|\s)(?:mente|ncias?|idades?|dor(?:es|a)?|riam?|ando|endo|iros?|iras?|ados?|ante|ana|rio|mos|ter|fica|tese)(?:\s|$)|^(?:contra|micro|anti|semi|auto|autor|inter|meta|macro|mega|super|supra|pseudo|trans|tras|mono|tetra|astro|dual|linear|basic|ecos|entre|sub|pré|pós|sobre|multi|geo|bio|cost|sem) |(?:ar|er|ir) (?:em|os|se|nos|as|a)(?: a| os)?$|[aiu] d[oa]s?$|[a-zà-ú] [A-Z][a-z]+ [A-Z]|\b(?:os|as|a|o|e) (?:os|as|a|e|o)\b")
def formas(l,V,ma,mc,lim=60):
    """todas as divisões possíveis em palavras conhecidas"""
    n=len(l);M={n:[()]}
    for i in range(n-1,-1,-1):
        o=[]
        for j in range(i+1,min(n,i+22)+1):
            p=l[i:j]
            if p in CURTA or len(p)>3 and V[p]>=ma or len(p)==3 and V[p]>=mc:o+=[(p,)+r for r in M[j]]
        M[i]=sorted(o,key=len)[:lim]
    return [x for x in M[0] if len(x)>1]
def parte(w):
    """separa a palavra que continuou grudada em palavras conhecidas; '' quando não há um jeito só"""
    V=VO;l=w.lower()
    if not 4<=len(l)<=40:return ''
    B=formas(l,V,150,1500)
    if not B:return ''
    b=B[0];T=[x for x in formas(l,V,4,60) if len(x)<=len(b) and x!=b]
    if T or len(b)>6:return ''
    o=[];k=0
    for p in b:o.append(w[k:k+len(p)]);k+=len(p)
    y=' '.join(o);return '' if TORTO.search(y) else y
def caixa(q,SP,CC,G):
    """(desenhos dentro da questão, letras que a questão tem na página e não estão no texto)"""
    a=ig(NU(q['q']))[:14];F=[ig(NU(x)) for x in(q.get('o') or [q['q']]) if NU(x)]
    if not a or not F:return None
    b=F[-1][-9:];i=SP.find(a)
    if i<0:return None
    j=SP.find(b,i+max(0,len(NU(q['q']))-len(b)))
    if j<0 or j-i>6000:return None
    K={}
    for c in CC[i:j+len(b)]:
        k=(c[6],c[1]>290);t=K.get(k,(c[1],c[3],c[2],c[3]));K[k]=(min(t[0],c[1]),min(t[1],c[3]),max(t[2],c[2]),max(t[3],c[3]+c[4]))
    D={g[5] for g in G for (pg,_),t in K.items() if g[0]==pg and g[1]<t[2]+4 and g[3]>t[0]-4 and g[2]<t[3]-1 and g[4]>t[1]+1}
    ex=j+len(b)-i-sum(len(NU(x)) for x in [q['q'],*(q.get('o') or [])])
    return D,(ex if len(K)==1 else 0)
def prova(x):
    a,Q=x;f=FI.get(a);rel=[];R={};mc=Counter();MT=Counter();rr=0;V=VO;t0=time.time();pdf=f'/tmp/p{os.getpid()}.pdf'
    if not f:return a,{},[f'{a}: fora da lista'],MT
    try:
        if f['_k']=='f':import fgv;b=fgv.pega(f['pdf'])
        else:b=auto.pega(f['pdf'],90)
        open(pdf,'wb').write(b);O,C,G=camadas(pdf,rel);SP=ig(''.join(c[0] if len(c[0])==1 else c[0][:1] for c in C if not c[0].isspace()));CC=[c for c in C if not c[0].isspace()];CO=O.pop('_co');SO=ig(''.join(c[0][:1] for c in CO))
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
            s,nome,z,r,nao=B;mc[nome]+=1;p=[];x=conserta.LS(q);dv=[]
            arr=lambda t:re.sub(r'(?<=[a-zà-ÿ])‐ (?=[a-zà-ÿ])','‐',ar0(t))
            ar0=lambda t:re.sub(r'([a-zà-ÿ]{2}\.)(?=[A-ZÀ-Ý][a-zà-ÿ]+ )',r'\1 ',re.sub(r'([a-zà-ÿ][,;])(?=[a-zà-ÿ])',r'\1 ',t)) if not re.search(r'www|http|@',t) else t
            for k in('tx','q'):
                if z.get(k):z[k]=arr(z[k])
            if z.get('o'):z['o']=[arr(y) for y in z['o']]
            if r:
                def tr(t):
                    def g(m):
                        w=m[0]
                        if w not in SR or not ruins(w,V):return w
                        y=parte(w) if '-' not in w else ''
                        if y:dv.append(y)
                        return y or w
                    return PAL.sub(g,t)
                SR=set(r)
                for k in('tx','q'):
                    if z.get(k):z[k]=tr(z[k])
                if z.get('o'):z['o']=[tr(y) for y in z['o']]
                r=ruins(conserta.LS(z),V)
            if NU(conserta.LS(z))!=NU(x):p.append('LETRA MUDOU')
            if q.get('o') and not all((y or '').strip() for y in q['o']):p.append('alternativa vazia')
            if FICA.search(conserta.LS(z)):p.append('destaque')
            if auto.FIG.search(conserta.LS(z)):p.append('figura')
            if auto.RUIMT.search(x) or auto.MATI.search(x) or any(auto.PARTI.search(y) for y in(q.get('o') or [])):p.append('fórmula')
            if r:p.append('palavras: '+' '.join(r[:12]))
            if nao:p.append(f'não achou {nao}')
            u={**{k:v for k,v in q.items() if k not in('im','k','gj','tv')},**z};y=conserta.suspeita(u,a[0])
            if y:p.append('suspeita: '+y)
            cx=caixa(q,SP,CC,G) or caixa(q,SO,CO,G);ex=bool(EXATA.search(q.get('m') or ''))
            if cx is None:p.append('sem posição')
            else:
                if cx[0]&({'im','cv','li'} if ex else {'im','cv'}):p.append('desenho')
                if cx[1]>28:p.append(f'sobra {cx[1]}')
            if ex:p.append('exata')
            w1=[w for w in PAL.findall(re.sub(r'\([A-Za-z]\)|\d\s*[a-zA-Z°]{1,3}\b'+(r'|\by\b' if len(re.findall(r'\b(?:el|los|las|del|una|en)\b',conserta.LS(z)))>2 else ''),'',conserta.LS(z))) if len(w)==1 and w in 'bcdfghjklmnpqrstuvwxyz']
            if len(w1)>2:p.append('soltas')
            zz=conserta.LS(z)
            if re.search(r"[=<>×÷√∑∫≤≥≠±∈∀∃$^_{}\[\]|\\∧∨→↔¬#*]|(?<![\wà-ÿ”\x22’)])!\s*[\w(]|\b10[-–]\d|\b[fgFP]\s?\(|\d[a-z]\d",re.sub(r'R\$|US\$|_{3,}|\[\.\.\.\]|\(\.\.\.\)','',zz)):p.append('conta')
            if re.search(r'\(\s{1,4}\)',zz) or re.search(r'\b(?:Relacione|Associe|Correlacione|Numere|coluna)\b',zz,re.I):p.append('colunas')
            if re.search(r'(?<!\w)(?:eo|oe|ea|ae|aa|oo|eos|eas|edo|eda|doe|dae|dea|deo|ede|eem|ese|oque|eque)(?!\w)',zz):p.append('resto grudado')
            if a[0]=='a' and not q.get('o') and len(re.sub(r'CONHECIMENTOS|[A-ZÀ-Ý]{4,}|\W','',q.get('tx') or ''))<12:p.append('sem comando')
            if re.search(r'figura|imagem|gr[áa]fico|charge|tirinha|quadrinho|mapa\b|tabela|quadro (?:a|ab|ac|s)|fluxograma|diagrama|código|foto\b|fotografia|desenho',re.sub(r'figuras? de linguagem|c[óo]digos? (?:de|penal|civil|tribut|florestal|do)|c[óo]digo de [ée]tica|desenhou?\b','',zz,flags=re.I),re.I):p.append('figura')
            lx=[w for w in r if not re.fullmatch(r"[a-zà-ÿ]{5,18}(?:-[a-zà-ÿ]+)*",w.lower())]
            if lx:p.append('palavra estranha')
            M={kp(y) for y in p};RUIM={'LETRA MUDOU','alternativa vazia','destaque','figura','fórmula','desenho','sobra','sem posição','soltas','conta','colunas','resto grudado','sem comando','palavra estranha'}
            okk=not M&RUIM and not any(y.startswith('suspeita') for y in M)
            pg=q.get('pg')
            if not pg and not q.get('tx') and re.search(r'\b(?:[dn]?[oa]|ao|pelo|d?[ne]?esse|d?[ne]?este|segundo o|segmento d[eo]) (?:primeir\w |segund\w |terceir\w |quart\w |[úu]ltim\w )?(?:texto|segmento|par[áa]grafo)\b|\btexto \d|ess[ea] paciente|del? texto\b|al texto\b|los textos\b',zz,re.I):
                m=re.search(r'\btexto (\d+[A-Z]\d*(?:-[IVX]+)?)',zz);h=SP.find('Texto'+ig(m[1])) if m else -1
                if h<0 and q['n']<=20 and a[0]=='f':
                    g=re.search(r'Atenção:?|Texto(?:I|1)?(?=[A-Z“"])|L[ÍI]NGUAPORTUGUESA|CONHECIMENTOSB[ÁA]SICOS',SP[2500:]);h=g.start()+2500 if g else -1
                if h>=0:pg=CC[h][6]
                else:
                    h=SO.find(ig(NU(q['q']))[:14])
                    if h>=0:pg=CO[h][6]
            R[q['n']]={**z,'ok':int(okk),'pgn':pg,'p':p,'dv':dv,'nq':len(Q),'m':q.get('m'),'pg':pg,'pg0':q.get('pg')};rr+=bool(p);MT.update({re.sub(r':.*|\d+','',y) for y in p})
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
    OK={a:{n:{k:z[k] for k in('tx','q','o','pg') if z.get(k)} for n,z in D.items() if z['ok']} for a,D in sorted(R.items())};OK={a:D for a,D in OK.items() if D};VE=json.load(open('robo/espaco_ok.json')) if os.path.exists('robo/espaco_ok.json') else {};NO=sum(map(len,OK.values()))
    json.dump({a:sorted(D) for a,D in OK.items()},open('robo/espaco_novas.json','w'))
    for a,D in VE.items():OK[a]={**{int(n):z for n,z in D.items() if int(n) not in R.get(a,{})},**OK.get(a,{})}
    OK={a:D for a,D in OK.items() if D};rel.insert(1,f'{NO} novas nesta passada')
    rel.insert(1,f'{sum(map(len,OK.values()))} aprovadas em {len(OK)} provas')
    json.dump(OK,open('robo/espaco_ok.json','w'),ensure_ascii=False,indent=0);json.dump(R,open('robo/espaco.json','w'),ensure_ascii=False,indent=0);open('robo/espaco_rel.txt','w').write('\n'.join(rel));print('\n'.join(rel)[:3000])
if __name__=='__main__':main()
