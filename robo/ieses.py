"""Robô das provas do IESES (cartórios, tribunais, conselhos e prefeituras). Lê os cadernos e gabaritos que a própria banca publica.
Uso: ieses.py sonda | ieses.py teste | ieses.py lista | ieses.py le I N   (a publicação é a do auto.py junta)"""
import sys,re,os,html,json,time,hashlib,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas,auto,fgv,verbena
from auto import sem
from fgv import tira
B='https://ieses.org';V='i2';T0=time.time();LISTA='robo/ieses_lista.json';BANCA='IESES'
def pega(u,t=60):
    time.sleep(1.2)
    for i in(1,2):
        try:
            with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=':/?&=%#+'),headers={'User-Agent':provas.UA}),timeout=t) as r:return r.read()
        except Exception as e:
            if i==2 or getattr(e,'code',0) in(400,403,404):raise
            time.sleep(6)
txt=verbena.txt
LK=re.compile(r'<a[^>]*href\s*=\s*["\']?([^"\'>\s]+)["\']?[^>]*>(.*?)</a>',re.S|re.I)
def elos(u,t):return [(urllib.parse.urljoin(u,html.unescape(a)),re.sub(r'\s*\(abre em nova janela\)','',tira(b))) for a,b in LK.findall(t)]
def projetos():
    """endereços dos concursos na lista da banca (página que carrega aos poucos)"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto(B+'/projetos',wait_until='domcontentloaded',timeout=90000);g.wait_for_timeout(5000);n=0
        for _ in range(80):
            k=g.get_by_role('button',name='Carregar mais projetos')
            if not k.count() or not k.first.is_visible():break
            k.first.click();g.wait_for_timeout(1500);m=g.locator('article').count()
            if m==n:break
            n=m
        R=g.evaluate("()=>[...document.querySelectorAll('article')].map(a=>[a.innerText.replace(/\\s+/g,' ').trim(),(a.querySelector('a[href]')||a.parentElement.querySelector('a[href]')||{}).href||''])");b.close()
    return R
def paginas(u):
    """a página do concurso e os quadros dela (os sites antigos são de quadros)"""
    P=[];F=[u];V_=set()
    while F and len(V_)<14:
        x=F.pop(0)
        if x in V_:continue
        V_.add(x)
        try:t=txt(pega(x))
        except Exception as e:P.append((x,'',repr(e)[:80]));continue
        P.append((x,t,''))
        for a in re.findall(r'<i?frame[^>]*src\s*=\s*["\']?([^"\'>\s]+)',t,re.I):
            y=urllib.parse.urljoin(x,html.unescape(a))
            if 'ieses.org' in y and 'google' not in y:F.append(y)
        for a,b in elos(x,t):
            if 'ieses.org' in a and re.search(r'documento|prova|gabarito',sem(a+' '+b)) and re.search(r'\.html?$|\.asp|/$|/\w+$',a) and '#' not in a:F.append(a)
    return P
def sonda():
    O=[];U=[]
    try:R=projetos()
    except Exception as e:R=[];O.append('PROJETOS '+repr(e)[:300])
    O.append(f'{len(R)} projetos');U+=R;tem={u for _,u in R}
    for k in range(1,60):
        if f'{B}/{k:04d}' not in tem:U.append((f'numero {k}',f'{B}/{k:04d}'))
    for s in('www.cartorio.tjrs','www.cartorio.tjsc','www.cartorio.tjro','www.cartorio.tjpa','www.cartorio.tjma','www.cartorio.tjpb','www.cartorio.tjce','www.cartorio.tjgo','www.cartorio.tjms','www.cartorio.tjam','www.cartorio.tjac','www.cartorio.tjap','www.cartorio.tjrn','www.cartorio.tjmg','www.cartorio.tjto','www.cartorio.tjal','www.cartorio.tjes','www.cartorio.tjpr'):U.append((s,f'http://{s}.ieses.org/'))
    vis=set();mau=0
    for nome,u in U:
        if not u or u in vis:continue
        vis.add(u);A={}
        P=paginas(u)
        if all(e for _,_,e in P):O.append(f'NÃO ABRE {nome[:80]} {u} {P[0][2]}');continue
        h=next((tira(m[1]) for _,t,_ in P for m in [re.search(r'<title>(.*?)</title>',t,re.S|re.I)] if m),'');h1=next((tira(m[1]) for _,t,_ in P for m in [re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S|re.I)] if m),'')
        for x,t,_ in P:
            for a,b in elos(x,t):
                if re.search(r'\.pdf|\.docx?$',a,re.I) and re.search(r'prova|gabarito|caderno|recurso|revis',sem(urllib.parse.unquote(a)+' '+b)):A.setdefault(a,b)
        O.append(f'== {nome[:110]} | {u} | {h[:80]} | {h1[:80]} | {len(P)} páginas, {len(A)} arquivos');O+=[f'   {b[:90]} => {a}' for a,b in list(A.items())[:70]]
        print(O[-1-min(70,len(A))],flush=True)
        if time.time()-T0>3000:O.append('parou no tempo');break
    open('robo/ieses_sonda.txt','w').write('\n'.join(O))
QN=re.compile(r'^(\d{1,3})\s?[.)-]$|^(\d{1,3})[.)](?=[A-ZÀ-Ý“"(])')
CABE=re.compile(r'Planejamento e Execu[çc][ãa]o IESES|^\W*P[áa]gina \d+ de \d+\W*$|^\W*PODER JUDICI[ÁA]RIO\b|TIPO (?:\d|I{1,3}|IV)\s*$|\bEdital(?: n\S*)? ?\d{1,3}/(?:\w+/)?\d{4}\W*(?:TIPO.*)?$|^\W*Cargo: ?\d{4}|^\d{4} ?[-–] ?[A-ZÀ-Ý]')
liga=verbena.liga
def itens(pdf,N,NA):
    I=[];cur=None;cmd=[];n=0;EV=[];COL=[];uc=None;PG=provas.palavras(pdf);H=sorted(round(w[3]-w[1],1) for W,P in PG for w in P if len(w[4])>3);cor=H[len(H)//2] if H else 10;FT={};alt=0
    for W,P in PG:
        if not P:continue
        LN=provas.linhas(P);topo=max((max(w[3] for w in l) for y,l in LN if y<95 and CABE.search(' '.join(w[4] for w in l))),default=0);pe=min((min(w[1] for w in l) for y,l in LN if y>700 and CABE.search(' '.join(w[4] for w in l))),default=842)
        P=[w for w in P if (w[1]+w[3])/2>topo+1 and (w[1]+w[3])/2<pe-1]
        if not P:continue
        LN=provas.linhas(P);uma=sum(any(w[0]<W/2-3 and w[2]>W/2+3 for w in l) for _,l in LN)/max(1,len(LN))>.3
        for c in((0,) if uma else (0,1)):
            C=[w for w in P if uma or ((w[0]+w[2])/2>=W/2)==bool(c)]
            if not C:continue
            col=provas.linhas(C);gs=sorted(b[0]-a[0] for a,b in zip(col,col[1:]) if 6<b[0]-a[0]<20);mg=gs[len(gs)//2] if gs else cor*1.15;nq=sorted(l[0][0] for _,l in col if QN.match(l[0][4]));L=min(l[0][0] for _,l in col);L=nq[0] if nq and 0<nq[0]-L<30 and sum(l[0][0]<nq[0]-6 for _,l in col)<3 else L;ci=len(COL);COL.append((C[0][5],L-5,max(20,topo),W-14 if c or uma else W/2-1,pe));yp=None
            for y,l in col:
                x=l[0][0]-L;t=' '.join(w[4] for w in l);y0=min(w[1] for w in l);fb=max(w[3] for w in l);gap=y-yp if yp is not None else 0;yp=y;w0=l[0][4]
                m=QN.match(w0);k=int(m[1] or m[2]) if m else 0
                if m and k==n+1 and n<N and x<9 and (cur is None or len(cur['o'])==NA or len(cur['o'])>=4):
                    n+=1;cur={'n':n,'q':(w0[m.end():]+' '+' '.join(w[4] for w in l[1:])).strip(),'o':[],'_c':uc if cmd else None,'tx':'\n'.join(cmd)};cmd=[];alt=0;I.append(cur);EV.append(('i',n,ci,y0));continue
                a=re.match(r'\(?([a-eA-E])\s?[)]\s*',t)
                if cur is not None and a and len(cur['o'])<NA and a[1].upper()=='ABCDE'[len(cur['o'])] and x<30 and cur['q']:
                    cur['o'].append(t[a.end():]);alt=1;continue
                if cur is not None and not(alt and len(cur['o'])==NA and x<7 and (gap>mg*1.6 or yp is None or re.match(verbena.CEDO,t) or re.fullmatch(r'[A-ZÀ-Ý ,/–-]{8,}',t))):
                    if alt:cur['o'][-1]=liga(cur['o'][-1],t);continue
                    if gap>cor*4.5:cur['_g']=1
                    ant=cur['q'].split('\n')[-1];lst=re.match(r'(?:[IVX]+\s*[.)–-]|[-•–]\s|\(\s*\)|\d\s*[.)]\s)',t);junto=not lst and (gap<mg*1.3 or not re.search(r'[.:;?!”"’)\]]$',ant))
                    if verbena.FONTE.search(t):cur['_fo']=1;FT[n]=(ci,fb)
                    elif cur.get('_fo')==1:cur['_fo']=2;cur['q']+='\n@@\n'+t;continue
                    cur['q']=liga(cur['q'],t) if junto and cur['q'] else (cur['q']+'\n'+t).strip();continue
                cur=None
                if re.fullmatch(r'[A-ZÀ-Ý ,/–-]{5,}',t) and not cmd:continue
                if not cmd:uc=len(EV);EV.append(('c',0,ci,y0))
                cmd.append(t) if not cmd or gap>=mg*1.3 else cmd.__setitem__(-1,liga(cmd[-1],t))
                r=re.search(r'quest(?:ões|ão)\s+(?:de\s+)?0?(\d{1,3})\s*(?:a|à|e|até)\s*0?(\d{1,3})',' '.join(cmd),re.I)
                if r:verbena.REC[int(r[1]),int(r[2])]=uc
    if n>=N and EV and EV[-1][0]=='c':pass
    verbena.itens.ft=FT;return I,EV,COL
itens.ft={}
DEF=[False]
def gabarito(b,tipo=1,cod=''):
    """quadro "Qst T1 T2 T3 T4": a coluna do tipo do caderno; X é anulada"""
    open('/tmp/g.pdf','wb').write(b);t=verbena.le_txt('/tmp/g.pdf','-layout');DEF[0]=bool(re.search('definitiv',t,re.I));g={};top=[];pos=None
    for l in t.split('\n'):
        w=l.split()
        if not w:continue
        T=re.findall(r'\bT(?:IPO)?\s?(\d)\b',l)
        if T and not g:pos=T.index(str(tipo)) if str(tipo) in T else None;continue
        if re.fullmatch(r'\d{1,3}',w[0]) and len(w)>1 and all(re.fullmatch(r'[A-E]|[X*#]|ANULADA',x,re.I) for x in w[1:]):
            n=int(w[0]);j=pos if pos is not None else 0
            if n in g:raise ValueError('dois quadros no gabarito')
            if j<len(w)-1:g[n]=w[1+j].upper()
        elif not g:top.append(' '.join(w))
    return ' '.join(top),g
def uma(f):
    """o leitor do Verbena com o desenho de página e o gabarito do IESES"""
    S={k:getattr(verbena,k) for k in('itens','gabarito','capa','bate','pega')}
    try:
        verbena.itens=itens;verbena.gabarito=lambda b,final=True:gabarito(b,f.get('tipo',1));verbena.pega=pega;verbena.capa=lambda:('','',[]);verbena.bate=lambda a,b:True
        I,k=verbena.uma(f)
        if not f.get('df') and not any(q.get('anu') for q in I) and not DEF[0]:raise ValueError('o gabarito não diz se é o definitivo')
    finally:
        for a,b in S.items():setattr(verbena,a,b)
    return I,k
def prova(pdf,N,NA):
    s=verbena.itens;verbena.itens=itens
    try:return verbena.prova(pdf,N,NA)
    finally:verbena.itens=s
ORG={1:'Prefeitura de Gaspar',5:'Prefeitura de Gaspar',11:'Prefeitura de Gaspar',12:'Prefeitura de Gaspar',13:'Prefeitura de Gaspar',2:'Prefeitura de Biguaçu',15:'Prefeitura de Biguaçu',16:'Prefeitura de Biguaçu',17:'Prefeitura de Biguaçu',18:'Prefeitura de Biguaçu',19:'Prefeitura de Biguaçu',
     6:'Conselho Regional de Contabilidade de Santa Catarina (CRC-SC)',7:'Sergipe Gás (Sergas)',8:'Companhia de Gás de Mato Grosso do Sul (MSGÁS)',22:'Companhia de Gás de Mato Grosso do Sul (MSGÁS)',9:'Tribunal de Justiça do Amazonas',14:'Tribunal de Justiça do Pará',24:'Instituto Beneficente de Habitação, Assistência Social, Educação e Saúde (Ibhases)',25:'Conselho Regional de Medicina Veterinária de Santa Catarina (CRMV-SC)'}
UF={7:'Sergipe',8:'Mato Grosso do Sul',22:'Mato Grosso do Sul',9:'Amazonas',14:'Pará'}
SIG={'APO':'Analista de Processos Organizacionais'}
def lista():
    """caderno do tipo 1 com o gabarito do mesmo código, na mesma página do concurso"""
    L=[];S=[];mau=0
    for k in range(1,400):
        u=f'{B}/{k:04d}'
        try:t=txt(pega(u))
        except Exception as e:
            mau+=1
            if mau>4:break
            continue
        mau=0;h1=re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S|re.I);h1=tira(h1[1]) if h1 else '';org=ORG.get(k) or ('Companhia de Gás de Santa Catarina (SCGÁS)' if re.search('SCG[AÁ]S',h1,re.I) else verbena.orgao(h1));CD={};GB={}
        for a,b in elos(u,t):
            if not re.search(r'\.pdf$',a.split('?')[0],re.I):continue
            fn=urllib.parse.unquote(a.split('/')[-1]);m=re.match(r'(\d\d)/(\d\d)/(\d{4})\W+(.*)',b);d='-'.join(m.group(3,2,1)) if m else '';b1=m[4] if m else b;s=sem(b1+' '+fn)
            if re.search(r'portaria|recurso|revisao|resultado|convoca|classifica|aprovado|edital|ata\b|discursiv|pratica|titulos|entrevista|homolog|criterio|aviso|suspens|adiament|retifica',s):continue
            c=re.findall(r'(?<!\d)([1-9]\d{3})(?!\d)',b1) or re.findall(r'^([1-9]\d{3})(?!\d)',fn)
            if not c:continue
            if re.search('gabarito|/gabaritos/|todos os tipos|definitiv',sem(a+' '+b1)):
                cs=c
                r=re.match(r'\W*(\d{4})\s*a\s*(\d{4})',b1)
                for x in cs:GB.setdefault(x,[]).append((a,b1,d))
                if r:GB.setdefault('faixa',[]).append((int(r[1]),int(r[2]),(a,b1,d)))
            else:
                tp=re.search(r'\b(?:tipo|t)\W?0?([1-4])\b',sem(b1)) or re.search(r'\dt0?([1-4])(?!\d)|_t0?([1-4])(?!\d)|tipo_?0?([1-4])',sem(fn));q=int(next(x for x in tp.groups() if x)) if tp else 1
                nm=re.sub(r'\s*[-–]?\s*(?:prova)?\s*(?:tipo|\bT)\s*0?\d\s*$','',re.sub(r'^\W*[\d/ ]+\s*[-–]\s*','',b1),flags=re.I).strip(' -–')
                CD.setdefault(c[0],{}).setdefault(q,(a,nm,d))
        S.append(f'{k:04d} {org}: {len(CD)} cadernos, {len(GB)} gabaritos')
        for c,T in CD.items():
            a,nm,d=T.get(1) or T[min(T)];tipo=1 if 1 in T else min(T);G=GB.get(c) or [g for x,y,g in GB.get('faixa',[]) if x<=int(c)<=y]
            if not G:S.append(f'   sem gabarito: {c} {nm} {a}');continue
            de=[g for g in G if re.search(r'definitiv|oficial|_def\b|_def\.',sem(g[1]+' '+g[0]))];g=(de or sorted(G,key=lambda g:g[2]))[-1]
            cart=c in('6015','6104') and 'Tribunal' in org;nm=('Notário e registrador (provimento)' if c=='6015' else 'Notário e registrador (remoção)') if cart else auto.nomeia(re.sub(r'\s+[-–]\s+',', ',re.sub(r'\(a\)','',re.sub(r'^APO\b','Analista de Processos Organizacionais',nm)).strip()))
            y=re.search(r'/(20\d\d)/',a);ano=int(d[:4]) if d else int(y[1]);car,at=fgv.carreira(org,nm);car,at=('Cartórios','Notarial e registral') if cart else (car,at)
            f=dict(arq=f"i-{k:04d}-{c}",nome=f'{BANCA}, {ano}, {org}, {nm}',banca=BANCA,org=org,ano=ano,dt=d,cargo=nm,nivel='Superior' if c[0] in '16' else 'Médio' if c[0]=='2' else auto.nivel(nm) or '',at=at,pag=u,pdf=a,gab=g[0],tipo=tipo,df=int(bool(de)),car=car,uf=UF.get(k,'Santa Catarina'))
            if not f['nivel']:f.pop('nivel')
            if len(nm)<4:S.append(f'   sem nome: {c} {a}');continue
            L.append(f)
    L=auto.guarda(LISTA,L);json.dump(L,open(LISTA,'w'),ensure_ascii=False,indent=0);open('robo/ieses_fora.txt','w').write('\n'.join(S)+'\n\n'+'\n'.join(f"{f['arq']} | {f['org']} | {f['cargo']} | {f['ano']} | def {f['df']} | {f['car']}" for f in L));print(len(L),'provas')
def le(i,n):
    s=(verbena.LISTA,verbena.V,verbena.uma);verbena.LISTA=LISTA;verbena.V=V;u0=verbena.uma
    def u(f):
        verbena.uma=u0
        try:return uma(f)
        finally:verbena.uma=u
    verbena.uma=u;verbena.le(i,n)
C='https://iesesconcursos.nyc3.cdn.digitaloceanspaces.com/2025/tjpa_001_2025/documentos/'
def teste():
    os.makedirs('robo/ieses_teste',exist_ok=True);R={}
    for c in('6015','6104'):
        f=dict(arq=f'i-teste-{c}',cargo='Provimento',pdf=C+f'provas/{c}t1.pdf',gab=C+f'gabaritos/{c}.pdf',tipo=1)
        try:I,k=uma(f);R[c]=k;json.dump({'itens':I},open(f'robo/ieses_teste/{c}.json','w'),ensure_ascii=False)
        except Exception as e:
            import traceback;R[c]=traceback.format_exc()[-700:]
    json.dump(R,open('robo/ieses_teste/rel.json','w'),ensure_ascii=False,indent=0);print(R)
if __name__=='__main__':
    c=sys.argv[1];le(int(sys.argv[2]),int(sys.argv[3])) if c=='le' else dict(sonda=sonda,teste=teste,lista=lista)[c]()
