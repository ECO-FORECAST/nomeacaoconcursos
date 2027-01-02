"""Busca leis no Planalto, separa artigo por artigo e só publica a que passa em todas as conferências."""
import json,re,os,sys,time,datetime,unicodedata,collections,subprocess
sys.dont_write_bytecode=True
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..');sys.path.insert(0,'robo')
import leis_parser as P
from leis_parser import AR,HD,prep,limpa,so,ler,aspas,key
B='https://www.planalto.gov.br/ccivil_03/'
JS='''()=>{const c=new Map(),risc=e=>{if(!e||e===document.body)return false;if(c.has(e))return c.get(e);const v=/^(STRIKE|S|DEL)$/.test(e.tagName)||getComputedStyle(e).textDecorationLine.includes('line-through')||risc(e.parentElement);c.set(e,v);return v};
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),N=[];while(w.nextNode())N.push(w.currentNode);
for(const n of N){const p=n.parentElement;if(!p||/^(SCRIPT|STYLE)$/.test(p.tagName))continue;if(n.data.trim()&&risc(p))n.data=' ⟦'+n.data.replace(/[⟦⟧]/g,'').replace(/\\s+/g,' ').trim()+'⟧ '}
const a=N.find(n=>/^\\s*ANEXO/.test(n.data));
if(a)for(const t of [...document.querySelectorAll('table')].filter(t=>!t.querySelector('table')&&(a.parentElement.compareDocumentPosition(t)&4||t.contains(a)))){const R=[...t.rows];if(R.length<2||Math.max(...R.map(r=>r.cells.length))<2)continue;
const G=R.map(()=>[]);R.forEach((r,i)=>{let j=0;for(const c of r.cells){while(G[i][j]!=null)j++;const x=(c.innerText||'').replace(/\\s+/g,' ').trim();for(let k=0;k<Math.min(c.rowSpan||1,R.length-i);k++)for(let m=0;m<Math.min(c.colSpan||1,30);m++)G[i+k][j+m]=k||m?'':x;j+=c.colSpan||1}});
if(G.some(g=>g.some(x=>x&&x.length>120&&/^\\W*Art\\.? ?\\d/.test(x))))continue;
const cols=[...Array(Math.max(...G.map(g=>g.length))).keys()].filter(j=>G.some(g=>g[j]));const d=document.createElement('pre');d.textContent=G.filter(g=>g.some(x=>x)).map(g=>cols.length<2?g[cols[0]]:'¦'+cols.map(j=>g[j]||'').join('¦')+'¦').join('\\n');t.replaceWith(d)}
return document.body.innerText}'''
SIG=re.compile(r'^\W*(Sala das Sess[oõ]es|Bras[ií]lia|Rio de Janeiro|Pal[aá]cio|Senado Federal|C[aâ]mara dos Deputados|Congresso Nacional|Belo Horizonte|Rio)\b.{0,110}(\d{4}|Independ|Rep[uú]blica)|^\W*[A-ZÀ-Ú][a-zà-ú]+(?: [A-Za-zÀ-ú]+){0,3}, (?:em )?\d{1,2}[ºo°]? de [a-zç]+ de \d{4}\b',re.I)
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def era(y):return next((f'_ato{a}-{b}/{y}' for a,b in((2004,2006),(2007,2010),(2011,2014),(2015,2018),(2019,2022),(2023,2026)) if a<=y<=b),None)
def urls(t,n,y):
    d=f'{n//1000}.{n%1000:03d}' if n>999 else str(n);e=era(y)
    if t=='C':return[f'leis/lcp/lcp{n}.htm',f'leis/lcp/lcp{n:03d}.htm']
    if t=='E':return[f'constituicao/Emendas/Emc/emc{n:02d}.htm',f'constituicao/Emendas/Emc/emc{n}.htm']
    if t=='M':return[f'mpv/{n}.htm',f'mpv/antigas_2001/{n}.htm']
    if t=='I':return[f'decreto-lei/del{n:04d}.htm',f'decreto-lei/del{n}.htm',f'decreto-lei/1937-1946/del{n:04d}.htm',f'decreto-lei/1965-1988/del{n:04d}.htm',f'decreto-lei/1965-1988/del{n:04d}-{y%100}.htm',f'decreto-lei/del{n:04d}-{y%100}.htm',f'decreto-lei/1937-1946/del{n:04d}-{y%100}.htm']
    if t=='L':
        if e:return[f'{e}/lei/l{n}.htm',f'{e}/lei/l{d}.htm',f'{e}/lei/L{n}.htm']
        a=[f'leis/l{n:04d}.htm',f'leis/l{n}cons.htm',f'leis/l{n}consol.htm',f'leis/l{n}compilado.htm',f'leis/l{n}compilada.htm',f'leis/{y}/l{n}.htm',f'leis/{y}/l{d}.htm',f'leis/leis_{y}/l{n}.htm',f'leis/l{n:04d}-{y%100}.htm',f'leis/l{n}-{y%100}.htm',f'leis/1930-1949/l{n}.htm']
        for i,f in((1930,1949),(1950,1969),(1970,1979),(1980,1988)):
            if i<=y<=f:a.append(f'leis/{i}-{f}/l{n:04d}.htm')
        if 1989<=y<=1994:a.append(f'leis/1989_1994/l{n}.htm')
        return a
    if e:return[f'{e}/decreto/d{n}.htm',f'{e}/decreto/D{n}.htm']
    a=[f'decreto/d{n:04d}.htm',f'decreto/d{n}cons.htm',f'decreto/d{n}compilado.htm',f'decreto/{y}/d{n}.htm',f'decreto/{y}/d{d}.htm',f'decreto/antigos/d{n:04d}.htm']
    for i,f in((1910,1929),(1930,1949),(1950,1969),(1970,1979),(1980,1989),(1990,1994)):
        if i<=y<=f:a.append(f'decreto/{i}-{f}/d{n:04d}.htm')
    return a
def certo(t,n,y):
    d=f'{n:,}'.replace(',','.');c=nm(t[:2500])
    return bool(re.search(r'N\W{0,4}(?:o|º|°)?\W{0,4}0*(?:'+re.escape(d)+'|'+str(n)+r')\b',t[:2500],re.I)) and str(y) in t[:2500]
def confere(L,it):
    """L: linhas do texto oficial até a assinatura. Devolve a lista de problemas."""
    pr=[];ns=[a['n'] for a in it if 'n' in a]
    if not ns:return['nenhum artigo']
    dup=[n for n,c in collections.Counter(ns).items() if c>1]
    if dup:pr.append(f'repetido {dup[:5]}')
    b=sorted({int(n.split('-')[0]) for n in ns});f=[n for n in range(1,b[-1]+1) if n not in b]
    if f:pr.append(f'faltam artigos {f[:12]}')
    if [key(n) for n in ns]!=sorted(key(n) for n in ns):pr.append('fora de ordem')
    p=next(i for i,l in enumerate(L) if AR.match(l));tem=set(ns)
    o1=nm(''.join((a.get('r','')+''.join(a['t'])) if 'n' in a else a['t'] for a in it));o2=nm(''.join(so(a.get('r','')+' '+' '.join(a['t'])) if 'n' in a else so(a['t']) for a in it))
    fx=re.compile(r'^\W*Arts?\.?\s*[\d.]+[ºo.]*\s*(?:a|à|e)\s*(?:Art\.? ?)?[\d.]+[\s.]*\(?Revogad')
    m=[l for l in L[p:] if not fx.match(l) and not re.fullmatch(r'\W*(Par[aá]grafo [uú]nico|§\W*\d+\W*(-[A-Z])?|[IVXL]+|[a-z])?\W*(vetad[oa])?\W*',so(l),re.I) and not re.match(r'^\W*Art\.? ?\d+[º°o]?\W*\(VETADO\)\W*$',l) and nm(so(l)) and nm(so(l)) not in o2 and nm(limpa(l)) not in o1]
    if m:pr.append(f'{len(m)} linhas de fora: '+' / '.join(x[:60] for x in m[:4]))
    for a in it:
        if 'n' not in a:continue
        x=AR.match(a['t'][0])
        if not x or str(int(x[1].replace('.','')))+x[2].replace('–','-')!=a['n']:pr.append(f"número do art. {a['n']}")
        r=[t[:50] for t in a['t'][1:] if (y:=AR.match(t)) and not t.startswith('(') and int(y[1].replace('.',''))<=b[-1]]
        if r:pr.append(f"artigo dentro do art. {a['n']}: {r[0]}")
        if len(a.get('r',''))>200 and a is not next(z for z in it if 'n' in z):pr.append(f"rubrica longa no art. {a['n']}: {a['r'][:60]}")
        if not re.search(r'\w{2}',re.sub(AR,'',a['t'][0])) and len(a['t'])<2:pr.append(f"art. {a['n']} vazio")
    return pr
def rom(s):
    v=dict(I=1,V=5,X=10,L=50,C=100);t=0
    for a,b in zip(s,s[1:]+' '):t+=-v[a] if v.get(b,0)>v[a] else v[a]
    return t
def ordem(it):
    """incisos e parágrafos fora de sequência: não reprova, mas fica no relatório"""
    q=[]
    for a in it:
        if 'n' not in a:continue
        k=g=0
        for t in a['t'][1:]:
            if t[:1] in '“"ʘ':break
            m=re.match(r'§\s*(\d+)',t)
            if m:
                if int(m[1]) not in(g,g+1):q.append(f"{a['n']} §{m[1]}")
                g=int(m[1]);k=0;continue
            if t.startswith('Par'):k=0;continue
            m=re.match(r'([IVXLC]+)(-[A-Z]+)?\s*[-–.]',t)
            if m:
                n=rom(m[1])
                if n not in(k,k+1,1):q.append(f"{a['n']} {m[1]}")
                k=n
    return q
DIAG=[]
def le(L,rub,solta):
    P.AMB.clear();G=aspas(L,solta);amb=list(P.AMB)
    try:it=ler(G,log=lambda *a:0,rubricas=rub)
    except Exception as e:return None,[f'leitura: {e!r}'[:120]],amb,G
    return it,confere(G,it),amb,G
def nart(it):return sum('n' in a for a in it or [])
def melhor(L,rub):
    """aspas que não fecham: testa as duas leituras e só aceita a que fecha a conta"""
    a=le(L,rub,False)
    if not a[2]:return a
    b=le(L,rub,True);fim=lambda x:re.search(r'vigor|vig[eê]ncia|revog|VETADO|convalid',' '.join(next(i for i in reversed(x[0]) if 'n' in i)['t']),re.I)
    ok=[x for x in(a,b) if x[0] and not x[1]]
    if len(ok)==2:
        if nart(b[0])>nart(a[0]) and fim(b):return b
        if nart(b[0])==nart(a[0]):return a
        return a[0],['citação duvidosa: '+a[2][0]],a[2],a[3]
    return ok[0] if ok else (b if len(b[1])<len(a[1]) else a)
def promulgadas(resto,it):
    """partes vetadas e depois promulgadas aparecem repetidas depois da assinatura: precisam já estar no texto da lei"""
    import difflib
    i=next((i for i,l in enumerate(resto) if re.search(r'promulg',l,re.I)),None);j=next((i for i,l in enumerate(resto) if AR.match(l) and l[:1]!='('),None)
    if i is None or j is None or i>j:return[] if any(re.match(r'^\W*(ANEXO|Atualiza|\*|\d+ Artigo alterado)',l) for l in resto[:j]) else ['anexo com artigos: '+' / '.join(l[:60] for l in resto[max(0,(j or 0)-2):(j or 0)+3])]
    dots=lambda x:re.sub(r'\.{4,}|\(NR\)|^[\W]+',' ',so(x));T=[(a['n'],t) for a in it if 'n' in a for t in a['t']];o=nm(''.join(so(t) for _,t in T));f=[];art=None
    rot=lambda x:(re.match(r'^\W*(§\s*\d+|Par[aá]grafo [uú]nico|[IVXL]+(?=\s*[-–])|[a-z]\))',x) or [None])[0]
    for l in resto[j:]:
        if SIG.match(l) or re.match(r'^\W*(Este texto|ANEXO)',l):break
        m=AR.match(l)
        if m:art=str(int(m[1].replace('.','')))+m[2].replace('–','-')
        x=nm(dots(l));y=nm(re.sub(AR,'',dots(l)))
        if len(y)<6 or l.count('.')>len(y) or x in o or y in o or HD.match(re.sub(r'^\W+','',l)) or not re.search(r'[.;:,”"]\W*(\(NR\))?$',so(l)) and len(l)<110:continue
        # linhas do mesmo artigo, desta lei ou da lei que ela altera
        C=[t for n,t in T if n==art];cit=False
        for _,t in T:
            k=AR.match(t.replace('ʘ',''))
            if k:cit=(str(int(k[1].replace('.','')))+k[2].replace('–','-')==art)
            if cit:C.append(t)
        if any(difflib.SequenceMatcher(None,y,nm(so(t)),False).ratio()>.8 for t in C):continue
        q=rot(l) if not m else 'art'
        viv=[t for t in C if (AR.match(t.replace('ʘ','')) if q=='art' else rot(t) and nm(rot(t))==nm(q or '#'))]
        if any('VETADO' not in t.upper() and (len(nm(so(t)))>25 or 'evogad' in t) for t in viv):continue
        if not viv and C and re.search('Reda[cç][aã]o dada|Revogad',' '.join(C)):continue
        f.append((art,l))
    return f
def diag(nome,L,it,pr,txt):
    I=set()
    for m in re.findall(r'faltam artigos \[([\d, ]+)\]',' '.join(pr)):
        for n in m.split(', ')[:4]:
            k=[i for i,l in enumerate(L) if (x:=AR.match(l)) and x[1].replace('.','')==str(int(n)-1)]
            if k:I|=set(range(k[-1],k[-1]+9))
            w=re.search(r'(?m)^\W*Art\w*\W{0,8}'+str(int(n)-1)+r'(?!\d)[\s\S]*?(?=^\W*Art\w*\W{0,8}'+str(int(n)+1)+r'(?!\d))',txt);DIAG.append(f'  trecho {n}: {re.sub(chr(160)," ",w[0])[-700:]!r}' if w else f'  trecho {n}: -')
            d=[x.strip()[:200] for x in txt.split('\n') if re.search(r'Arts?\W{0,8}'+n+r'(?!\d)',x)][:3];DIAG.append(f'  bruto {n}: {d}')
    for q in re.findall(r"(?:linhas de fora: |artigo dentro do art\. \S+: |citação duvidosa: |repetido )(.{12,40})",'\n'.join(pr)):
        k=[i for i,l in enumerate(L) if q.split(' / ')[0][:38] in l][:2]
        for i in k:I|=set(range(i-5,i+4))
    if 'sem assinatura' in ' '.join(pr):I|=set(range(len(L)-6,len(L)))
    DIAG.append(f'## {nome}: {pr}');DIAG.extend(f'  {i}: {L[i][:150]}' for i in sorted(I) if 0<=i<len(L))
# falhas da própria página do Planalto, conferidas uma a uma
# Lei 11.196: os arts. 84 a 87, revogados, aparecem na página oficial só como "Art. (Revogado...)", sem o número
def n84(m):
    P=r'(?m)^([^\w\n]*)Art\.\W*?(\(Revogad)';b=m[0]
    if len(re.findall(P,b))!=4:return b
    c=iter(range(84,88));return re.sub(P,lambda x:f'{x[1]}Art. {next(c)}. {x[2]}',b)
FIX={'Lei 11.196/2005':[(r'(?s)Art\. 83\..*?(?=\n[^\w\n]*Art\. 88\.)',n84)],'Lei 4.506/1964':[(r'A\s*⟦\s*rt\. 11\.','⟦Art. 11.')],
     'Decreto 9.580/2018':[(r'(?m)^[^\w\n]*rt\. 758\.','Art. 758.')],'Lei 9.294/1996':[(r'Art\. 3oC\b','Art. 3o-C')],
     'Decreto-lei 1.027/1939':[(r'(?s)Este texto não substitui.*','Este texto não substitui o publicado no DOU')],'Lei 5.010/1966':[(r'(?m)^\W*Art\. 75\.[^\n]*\n(?=\s*(?:\n\s*)*\W*Art\. 75\.)','')],
     'Decreto 9.579/2018':[(r'(?m)^\W*Art\. 89\.[^\n]*\n(?=\s*(?:\n\s*)*\W*Art\. 89\.)','')],
     'Lei 6.739/1979':[(r'Art\. 8oA\s+A União','Art. 8º-A. A União'),(r'Art\. 8o([A-Z])\b\.?',r'Art. 8º-\1.')],
     'Lei 9.615/1998':[(r'Arts\. 60 a arts\. 81','Arts. 60 a 81')],
     'Decreto 1.901/1996':[(r'(?m)^\W*(A Comissão Parlamentar Conjunta é o órgão)',r'Artigo 22\n\1')],
     'Lei 6.683/1979':[(r'(?m)^(\W*)Arts\. 4º e 5º (\(Revogad)os( pela[^\n]*)',r'\1Art. 4º \2o\3\n\1Art. 5º \2o\3')],
     'Lei 13.999/2020':[(r'(CAPÍTULO IV\s+)(\(VETADO\))',r'\1\2\n\nArt. 7º (VETADO)\n')],
     'Decreto 70.946/1972':[(r'(?m)^\W*ARTIVO X\W*$','ARTIGO 10')],
     # a página do Planalto esqueceu o título do artigo 9 (o art. 10 remete ao internamento, tratado nele)
     'Decreto 55.929/1965':[(r'(?m)^\W*(A pedido do Estado interessado, o país)',r'ARTIGO 9\n\1')],
     'Lei 13.240/2015':[(r'(?m)^(\W*Art\. \d+º) -A',r'\1-A')],'Decreto 4.377/2002':[(r'(?m)^\W*(As Agências Especializadas terão direito)',r'Artigo 22\n\1')],'Lei 12.382/2011':[(r'\bA\s+rt\.\s*1º','Art. 1º')],'Lei 4.729/1965':[(r'A ⟦rt 9º',r'⟦Art 9º')],
     # número que não existe na página oficial: fica o aviso no lugar
     'Lei 8.745/1993':[(r'(?m)^(\W*Art\. 16\. O tempo de serviço)',r'Art. 15 (Não consta na página do Planalto)\n\1')],
     'Lei 4.878/1965':[(r'(?m)^(\W*Art\. 56\.)',r'Art. 55 (Não consta na página do Planalto)\n\1')],
     'Decreto-lei 1.455/1976':[(r'(?m)^(\W*Art 14\. A Secretaria)',r'Art. 13 (Não consta na página do Planalto)\n\1')]}
# decretos cuja página traz só o ato que promulgou o tratado
SO_DEC={'d1355','d1979','d2626','d12953'}
ANX={'Decreto 1.171/1994','Decreto 8.793/2016'}
# diferenças já conferidas à mão: a página do Planalto não traz o número ou repete a nota
FICA={'com':('518','732'),'comtu':('30',),'cpp':('194','611'),'cpm':('65',),'cppm':('457','459'),'clt':('922',)}
ALIAS={'l10826':'desarm','l9507':'hd','l8009':'bf','l15378':'pac'}   # leis que já estavam no site com outro nome interno
C='https://www2.camara.leg.br/legin/fed/decret/'
# endereços oficiais fora do padrão
U0={'d2044':B+'decreto/historicos/dpl/DPL2044-1908.htm','dl58':B+'decreto-lei/1937-1946/Del058.htm','d65810':B+'decreto/1950-1969/D65810.html','d30822':B+'Atos/decretos/1952/D30822.html','d4410':B+'decreto/2002/D4410.htm','d3956':B+'decreto/2001/D3956.htm','d8793':B+'_ato2015-2018/2016/decreto/D8793.htm',
    'd50215':C+'1960-1969/decreto-50215-28-janeiro-1961-389887-publicacaooriginal-1-pe.html','d57663':'https://www.bcb.gov.br/pre/leisedecretos/Port/dec57663.pdf','mp2172':B+'mpv/2172-32.htm','l810':B+'leis/1930-1949/l810-49.htm',
    'dl1027':'https://www2.camara.leg.br/legin/fed/declei/1930-1939/decreto-lei-1027-2-janeiro-1939-349926-publicacaooriginal-1-pe.html'}
TRAT={'d42628','d55929','d56435','d61078','d64362','d70946','d57595','d18871','d18956','d65810','d30822','d4410','d3956','d50215'}
def arab(txt):
    """tratados numerados em romanos: Artigo XIV vira Artigo 14, para a leitura e a conferência"""
    txt=re.sub(r'(?mi)^\W*(Primeira|Segunda|Terceira|Quarta|Quinta|Sexta) Parte\W*$',lambda m:'PARTE '+dict(primeira='I',segunda='II',terceira='III',quarta='IV',quinta='V',sexta='VI')[m[1].lower()],txt)
    txt=re.sub(r'(?m)^(\W*)l\. ',r'\g<1>1. ',txt).replace('"','').replace('“','').replace('”','')   # aspas de tratado nunca citam artigo de outra lei
    return re.sub(r'(?m)^(\W*(?:ARTIGO|Artigo))\s+([IVXLC]+)\b(?=\W*$|\s*[-–.])',lambda m:m[1]+' '+str(rom(m[2])),txt)
def pdf(u):
    """a Lei Uniforme só está inteira, em texto, na página do Banco Central"""
    try:import pypdf,requests
    except ImportError:
        subprocess.run([sys.executable,'-m','pip','install','-q','pypdf','requests'],check=True);import pypdf,requests
    import io
    q=requests.get(u,timeout=90);q.raise_for_status()
    T='\n'.join(p.extract_text() or '' for p in pypdf.PdfReader(io.BytesIO(q.content)).pages);open('robo/pdf_bruto.txt','w').write(T)
    L=[re.sub(r'\s+',' ',l).strip() for l in T.split('\n')];L=[l for l in L if l and not re.match(r'^(Banco Central do Brasil|BANCO CENTRAL DO BRASIL|ESTA VERS|ORIGINAL PUBLICADO|\d+$)',l)]
    i=next(i for i,l in enumerate(L) if re.match(r'^\W*Art\w*\.? ?1\s?[º°o.]',l));k=i
    while k>0 and i-k<8 and not re.match(r'^\W*(CAP[IÍ]TULO I\b|T[IÍ]TULO I\b)',L[k]):k-=1
    out=[]
    ini=re.compile(r'^(Art\w*\.? ?\d|CAP[IÍ]TULO|T[IÍ]TULO|Se[cç][aã]o [IVX]+|SE[CÇ][AÃ]O|\d{1,2}\s*[-–.)º°]|[a-z]\)|[IVX]+\s*[-–.])')
    for l in L[k:]:
        if len(out)>3 and l in out[-60:] and re.match(r'^(Se[cç]|Do Pagamento$)',l):continue   # cabeçalho repetido na virada da página
        ant=out[-1] if out else ''
        if out and not ini.match(l) and not (re.match(r'^(CAP|T[IÍ]T|Se[cç]|SE[CÇ])',ant) and len(ant)<22) and not (re.search(r'[.;:]$',ant)):out[-1]=ant+(' ' if not ant.endswith('-') else '')+l
        else:out.append(l)
    return 'DECRETO Nº 57.663, DE 24 DE JANEIRO DE 1966\n'+'\n'.join(out)
def processa(txt,rub=False,nome='',lid=''):
    EX=[]   # partes fora da numeração: decreto aprovador, preâmbulo, disposições transitórias, anexos
    if lid in TRAT:txt=arab(txt)
    for a,b in FIX.get(nome,[]):txt=re.sub(a,b,txt)
    L0=prep(txt);L=L0;av='';pr=[]
    def corta(L):
        p=next((i for i,l in enumerate(L) if (m:=AR.match(l)) and int(m[1].replace('.',''))==1),None)
        if p is None:return None,None
        return p,next((i for i in range(p+1,len(L)) if SIG.match(L[i])),None)
    p,s=corta(L)
    if p is None:return None,['não achei o art. 1º'],[],''
    rv=next((l for l in L[:p] if re.match(r'^\W*Revogad[oa]\W',l,re.I) and not re.search(r'Medida Provis|Vig[eê]ncia encerrada',l)),None)
    if rv:return None,['norma revogada: '+rv[:90]],[],''
    resto=L[s:] if s else []
    na=lambda X:sum(bool(AR.match(l)) and l[:1]!='(' for l in X)
    apr=s and re.search(r'(aprovad|institu|promulgad|executad)[\s\S]{0,400}(anex|apens)',' '.join(L[p:s][:12]),re.I)
    if s and (na(resto)>=8 and na(L[p:s])<=8 or (apr or lid in TRAT) and na(resto)>=3) and not any(re.search('promulgo|partes vetadas',l,re.I) for l in resto):
        # decreto curto que aprova um regulamento ou promulga um tratado: o texto útil é o anexo
        k=next(i for i,l in enumerate(resto) if AR.match(l));i=next((i for i,l in enumerate(resto) if re.match(r'^\W*(ANEXO|REGULAMENTO|CONVEN|PACTO|PROTOCOLO|ESTATUTO|TRATADO|ACORDO)',l,re.I)),0)
        EX.append(('decreto','Decreto que aprovou este texto',L[p:s]));L=resto[min(i,k):];av=''
        p,s=corta(L)
        if p is None:return None,['anexo sem art. 1º'],[],''
        resto=L[s:] if s else []
    # preâmbulo: vira uma parte própria, em vez de título gigante
    z=next((i for i,l in enumerate(L[:p]) if re.fullmatch(r'\W*PRE[AÂ]MBULO\W*',l,re.I)),None);y=None
    if z is not None:y=next((i for i in range(z+1,p) if HD.match(L[i])),p);z+=1
    elif EX:z=1;y=next((i for i,l in enumerate(L[:p]) if HD.match(l)),p)
    if y and len(' '.join(L[z:y]))>150:
        pre=[limpa(x) for x in L[z:y]];EX.append(('preambulo','Preâmbulo',pre));k=y-(z-1 if re.match(r'^\W*PRE[AÂ]MB',L[z-1],re.I) else z);L=L[:y-k]+L[y:];p-=k;s=s and s-k
    if s is None:
        u=max((i for i in range(p,len(L)) if AR.match(L[i])),default=p)
        s=next((i for i in range(u+1,len(L)) if re.fullmatch(r"[A-ZÀ-Ú][A-ZÀ-Ú.'\- ]{7,48}",L[i]) and not HD.match(L[i]) and L[i-1].endswith('.')),None)
    if s is None and re.match(r'ec\d+$',lid):   # emendas cuja página não traz a linha "Brasília, ..."
        s=next((i for i in range(u+1,len(L)) if re.match(r'^\W*(A Mesa|Mesa d|MESA D|Bras[ií]lia|Deputad[oa] [A-Z]|Senador[a]? [A-Z])',L[i])),None)
    if s is None:
        s=next((i for i in range(p+1,len(L)) if re.match(r'^\W*(Este texto não substitui|\*)|^(Em fé do que|Em testemunho)',L[i])),len(L))
        if not av and not any(e[0]=='decreto' for e in EX) and lid not in TRAT and lid!='d57663':pr.append('sem assinatura no fim')
    if lid in TRAT:   # assinaturas dos países no fim do tratado
        s=next((i for i in range(p+1,s) if re.match(r'^\W*(Pel[oa]s? [A-ZÀ-Ú].{0,70}:?|EM F[EÉ] DO QUE|Em f[eé] do que|EM TESTEMUNHO|Em testemunho)',L[i]) and not re.search(r'[.;]$',L[i][:60])),s)
    # estatuto anexado depois de um tratado: a contagem recomeça do art. 1
    c=[i for i in range(p+1,s) if (m:=AR.match(L[i])) and int(m[1].replace('.',''))==1 and not m[2]]
    if c and na(L[p:c[0]])>50 and any(re.match(r'^\W*(ESTATUTO|ANEXO|PROTOCOLO|REGULAMENTO)',x,re.I) for x in L[c[0]-10:c[0]]):
        k=next(i for i in range(max(p,c[0]-10),c[0]) if re.match(r'^\W*(ESTATUTO|ANEXO|PROTOCOLO|REGULAMENTO)',L[i],re.I));EX.append(('anexo2',limpa(L[k])[:110],L[k+1:s]));s=k
    c=[i for i in range(p+1,s) if (m:=AR.match(L[i])) and int(m[1].replace('.',''))==1 and not m[2] and re.match(r'^\W*DISPOSI[CÇ][OÕ]ES TRANSIT',L[i-1],re.I)]
    if c and na(L[p:c[0]])>5:EX.append(('dt','Disposições transitórias',L[c[0]:s]));s=c[0]-1
    it,q1,amb,G=melhor(L[:s],rub);pr+=q1
    if it and na(resto)>=1:
        f=promulgadas(resto,it)
        if f and isinstance(f[0],str):pr+=f
        elif f and sum(len(l) for _,l in f)<4000:av=(av+' ' if av else '')+'Trechos vetados e depois promulgados pelo Congresso, que o Planalto traz no fim da página: '+' '.join(f'(art. {n}) {limpa(l)}' for n,l in f)
        elif f:pr.append(f'promulgado que não está no texto: {len(f)}: '+' / '.join(l[:70] for _,l in f[:3]))
    # anexos: tudo o que vem depois da assinatura, a partir da palavra ANEXO
    k=next((i for i,l in enumerate(resto) if re.match(r'^\W*ANEXO',l) or nome in ANX and re.match(r'^\W*(1\.? INTRODU|POL[IÍ]TICA NACIONAL DE INTELIG)',l)),None)
    if k is None:
        z=max((i for i,l in enumerate(resto[:40]) if re.match(r'^\W*Este texto não substitui',l)),default=None);z2=next((i for i,l in enumerate(resto) if re.match(r'^\W*(Lista de servi|TABELA|QUADRO|AP[EÊ]NDICE)',l,re.I)),None)
        if z is not None and len(nm(' '.join(resto[z+1:])))>200 and not na(resto[z+1:]):k=z+1
        elif z2 is not None:k=z2
    ruim=lambda l:AR.match(l) and l[:1]!='(' and l[:1]!='¦'
    if k is not None and any(ruim(l) for l in resto[k:]) and any(re.search(r'promulg',l,re.I) for l in resto):
        # depois do anexo vêm os trechos vetados e promulgados, já tratados acima
        x=next(i for i,l in enumerate(resto) if i>=k and (ruim(l) or re.match(r'^\W*(Atualiza[cç][aã]o|LEI N|O PRESIDENTE|O VICE|Partes? vetad|Fa[cç]o saber)',l)));resto=resto[:x]
    if k is not None and not any(ruim(l) for l in resto[k:]):
        A=[limpa(l) for l in resto[k:] if not re.match(r'^\W*(Este texto não substitui|\*|Download)',l)];f=next((i for i,l in enumerate(A) if re.search(r'partes vetadas|que promulg|mantid[ao]s? pelo Congresso',l)),None);A=A[:f]
        c=' '.join(re.sub(r'\W*ANEXO[\sIVXLC\d\-–A-Z.º]*(?=\(|$|\s)','',l) for l in A)
        if len(nm(so(c)))<60 and re.search('Revogad',c) or not c:pass
        elif len(nm(so(c)))<120 and 'R$' not in c or len(c)>250000:av='Os anexos desta norma ainda não estão aqui.';DIAG.append(f'ANEXO {nome}: {len(c)} letras '+' / '.join(x[:90] for x in A[:8]))
        else:EX.append(('anexo','Anexos' if sum(bool(re.match(r'^\W*ANEXO',l)) for l in A)>1 else 'Anexo',A))
    elif k is not None:av='Os anexos desta norma ainda não estão aqui.';DIAG.append(f'ANEXO COM ARTIGO {nome}: '+' / '.join(x[:90] for x in [l for l in resto[k:] if ruim(l)][:5]+resto[k:k+6]))
    if 'demais' not in av and 'anexos desta' in av:DIAG.append(f'FIM {nome}: '+' / '.join(l[:70] for l in resto[-45:]))
    if pr:diag(nome,G,it,pr,txt)
    if it is None:return None,pr,[],av
    out=[]
    for a in it:
        if 'n' in a:
            a['t']=[x.replace('ʘ','') for x in a['t']];a['r']=re.sub(r'^\(?(Vigência|Produção de efeitos?)\)?(?=\s|$)(?! encerrada)\s*','',a['r'].replace('ʘ','')).strip()
            if len(a['r'])>150 and not nart(out):
                z=nm(a['r']);out.append(dict(n='preambulo',r='Preâmbulo',t=[limpa(l) for l in G[:next(i for i,l in enumerate(G) if AR.match(l))] if nm(so(l)) and nm(so(l)) in z]));a['r']=''
            if not rub and a['r'] and 'evogad' not in a['r'] and (HD.match(a['r']) or re.match(r'^(Da|Do|Das|Dos|DA|DO|DAS|DOS) ',a['r'])):out.append(dict(h=6,t=a['r']));a['r']=''
        else:a['t']=a['t'].replace('ʘ','')
        out.append(a)
    for a in out:
        x=a['t'] if 'h' in a else ' '.join(a['t'])
        if re.search('[ʘʙ⟦⟧\ufffd]',x):pr.append('sinal estranho em '+a.get('n',x[:30]))
    if nome in ANX and not any(e[0]=='anexo' for e in EX):pr.append('anexo não encontrado')
    TT=lambda x:'#'+x if x[:1]!='¦' and len(x)<140 and (re.match(r'^\W*ANEXO|^Art(igo)?\W*\d+\W*$',x) or HD.match(x) or not re.search(r'[.;:,]$',x) and re.fullmatch(r'[^a-zà-ú]{6,}',x) or nome in ANX and re.match(r'^\d[\d.]* [A-ZÀ-Ú]',x) and not re.search(r'[.;:]$',x)) else x
    for ch,tit,T in sorted((e for e in EX if e[0]!='preambulo'),key=lambda e:['dt','anexo2','anexo','decreto'].index(e[0])):
        T=[TT(limpa(x)) for x in T if re.search(r'\w',x)]
        if T:out.append(dict(n=ch,r=tit,t=T))
    pre=next((e for e in EX if e[0]=='preambulo'),None)
    if pre:out=[a for a in out if a.get('n')!='preambulo'];out.insert(0,dict(n='preambulo',r='Preâmbulo',t=[x for x in pre[2] if re.search(r'\w',x)]))
    if any(e[0]=='decreto' for e in EX):
        for a in out:
            if a.get('n','x')[0].isdigit() and len(a['t'])>2 and re.fullmatch(r'Art(igo|\.)?\W*\d+\W*(-[A-Z])?\W*',a['t'][0],re.I) and len(a['t'][1])<110 and not re.search(r'[.;:,]$',a['t'][1]) and not re.match(r'^(\d|[a-z]\))',a['t'][1]):a['t'][1]='#'+a['t'][1]
    for a in out:
        f=lambda x:x.replace('','"').replace('','“').replace('','”')
        for c in('t','r'):
            if c in a:a[c]=[f(x) for x in a[c]] if isinstance(a[c],list) else f(a[c])
    q=ordem([a for a in out if a.get('n','x')[0].isdigit()])+[f"{a['n']} com {len(' '.join(a['t']))} letras" for a in out if a.get('n','x')[0].isdigit() and len(' '.join(a['t']))>16000];sr=[a['n']+': '+a['r'][:60] for a in out if a.get('r') and 'evogad' not in a['r'] and a['n'][0].isdigit()]
    if sr and not rub:q.append(f'{len(sr)} rubricas ('+' | '.join(sr[:3])+')')
    return out,pr,q,av
def ficha(lid,sigla,nome,url,it,av,dia):
    ns=[a['n'] for a in it if 'n' in a];fx=[]
    for n in[int(n) for n in ns if n.isdigit()]:
        if fx and fx[-1][1]==n-1:fx[-1][1]=n
        else:fx.append([n,n])
    d=dict(id=lid,sigla=sigla,nome=nome,url=url)
    if av:d['aviso']=av
    d.update(n=len([n for n in ns if n[0].isdigit()]),fx=fx,sx=[n for n in ns if not n.isdigit()],conf=dia);return d
def auditoria(S):
    o=[]
    for f in S['leis']:
        d=json.load(open(f"lei-{f['id']}.json"))['itens'];A=[x for x in d if x.get('n','x')[0].isdigit()];ns=[x['n'] for x in A];v=[]
        b={int(n.split('-')[0]) for n in ns};fal=[n for n in range(min(b),max(b)+1) if n not in b]
        if min(b)!=1 or fal:v.append(f'começa no {min(b)}, faltam {fal[:20]}')
        r=[x['n'] for x in A if len(x.get('r',''))>110]
        if r:v.append(f'rubrica longa {r[:15]}')
        r=[x['n'] for x in A if re.search('Não consta|Riscado',' '.join(x['t']))]
        if r:v.append(f'não consta/riscado {r[:15]}')
        r=[x['n'] for x in A if len(nm(re.sub(AR,'',' '.join(x['t']))))<12 and not re.search('(?i)revogad|vetado',' '.join(x['t']))]
        if r:v.append(f'curto {r[:15]}')
        r=[x['n'] for x in A if re.search(r'[:,]$',so(x['t'][-1]))]
        if r:v.append(f'termina aberto {r[:15]}')
        if f.get('parcial'):v.append('PARCIAL')
        if f.get('aviso'):v.append('aviso: '+f['aviso'])
        if v:o.append(f"{f['id']} | {f['sigla']} | {f['nome']} | {f['n']} art. | "+' | '.join(v))
    s=[i for G in S['grupos'] for i in G['itens'] if not i[3]]
    open('robo/auditoria.txt','w').write(f"{len(S['leis'])} leis no site, {len(s)} sem texto {s}\n"+'; '.join(G['nome']+' '+str(len(G['itens'])) for G in S['grupos'])+'\n\n'+'\n'.join(o)+'\n')
def main():
    from playwright.sync_api import sync_playwright
    Q=json.load(open('robo/leis_lista.json'));K=json.load(open('robo/leis_urls.json')) if os.path.exists('robo/leis_urls.json') else {}
    S=json.load(open('leis.json'));dia=(datetime.datetime.utcnow()-datetime.timedelta(hours=3)).strftime('%Y-%m-%d');rel=[];ok=0;falhas=0
    # rodada curta: robo/so.txt lista só o que deve ser relido (e 'prova'); o arquivo é apagado depois de usado
    so_id=set(filter(None,re.split(r'[,\s]+',os.environ.get('SO','') or (open('robo/so.txt').read() if os.path.exists('robo/so.txt') else ''))));curta=bool(so_id)
    if os.path.exists('robo/so.txt'):os.remove('robo/so.txt')
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome');g=b.new_context(locale='pt-BR').new_page();g.set_default_timeout(45000)
        g.route('**/*',lambda r:r.abort() if r.request.resource_type in('image','media','font') else r.continue_())
        def abre(u):
            time.sleep(1)
            for t in(1,2):
                try:
                    r=g.goto(u,wait_until='domcontentloaded');return r.status if r else 0
                except Exception as e:
                    er=str(e)[:80];time.sleep(4)
            return er
        for gr,L in Q.items():
            for cod,nome in L:
                t,n,y=cod[0],int(cod[1:].split('/')[0]),int(cod.split('/')[1]);lid={'L':'l','C':'lc','I':'dl','D':'d','M':'mp','E':'ec'}[t]+str(n);lid=ALIAS.get(lid,lid)
                if so_id and lid not in so_id and 'tudo' not in so_id:continue
                d=f'{n:,}'.replace(',','.');sg={'L':'Lei','C':'Lei Complementar','I':'Decreto-lei','D':'Decreto','M':'Medida Provisória','E':'Emenda Constitucional'}[t]
                num=f'{sg} {d}/{y}';ja=next((i for G in S['grupos'] for i in G['itens'] if i[1]==num),None)
                if ja and ja[3] and ja[3]!=lid:rel.append(f'JÁ TEM  {num}');continue
                cand=([U0[lid]] if lid in U0 else [])+([K[lid]] if lid in K else [])+([ja[2]] if ja else [])+[B+u for u in urls(t,n,y)];txt=u0=None;st=[]
                if lid=='d57663':
                    try:txt,u0=pdf(U0[lid]),U0[lid]
                    except Exception as e:st.append(repr(e)[:120])
                    cand=[]
                for u in dict.fromkeys(cand):
                    s=abre(u);st.append(s)
                    if s!=200:continue
                    cb=g.evaluate('''()=>{const a=[...document.querySelectorAll('a[href]')].find(a=>/texto\\s+(compilado|consolidado|atualizado)/i.test(a.textContent)&&/planalto/.test(a.href)&&/\\.htm/i.test(a.href));return a?a.href:''}''')
                    x=g.evaluate(JS)
                    if not certo(x,n,y):st[-1]='outra norma';continue
                    txt,u0=x,u
                    if cb and cb.split('#')[0]!=u:
                        if abre(cb)==200:
                            x=g.evaluate(JS)
                            if certo(x,n,y):txt,u0=x,cb.split('#')[0]
                    break
                if not txt:falhas+=1;rel.append(f'NÃO ABRIU  {num} {nome}: {st}');continue
                K[lid]=u0
                un=t=='E' and re.search(r'(?m)^\W*Art(?:\.|igo) [úu]nico\b\W*',txt) and not re.search(r'(?m)^\W*Art(?:\.|igo) ?1\W',txt)   # emenda de artigo único: lida como art. 1º e devolvida ao texto original
                if un:un=re.search(r'(?m)^\W*(Art(?:\.|igo) [úu]nico)',txt)[1];txt=re.sub(r'(?m)^(\W*)Art(?:\.|igo) [úu]nico\b\W*',r'\1Art. 1º ',txt,count=1)
                try:it,pr,q,av=processa(txt,rub=lid in('dl3688','desarm'),nome=num,lid=lid)
                except Exception as e:
                    import traceback;it,pr,q,av=None,['erro no robô: '+traceback.format_exc()[-400:].replace('\n',' ')],[],''
                if lid=='d57663' and it:av='Texto da Lei Uniforme (Anexo I) como publicado pelo Banco Central, porque a página do Planalto não traz o anexo. O Brasil adotou a lei com reservas previstas no Anexo II, que não está aqui.'
                if un and it:
                    for a in it:
                        if a.get('n')=='1':a['t'][0]=re.sub(r'^\W*Art\. 1º\s*',un+'. ',a['t'][0])
                if lid in SO_DEC:av='Aqui está só o decreto que promulgou o acordo. O texto do acordo, que é um anexo, ainda não está no site.'
                na=sum(a.get('n','x')[0].isdigit() for a in it) if it else 0
                if pr and re.search('norma revogada|promulgado que',' '.join(pr)):
                    S['leis']=[x for x in S['leis'] if x['id']!=lid]
                    for G in S['grupos']:
                        for i in G['itens']:
                            if i[3]==lid:i[3]=None
                    if 'norma revogada' in pr[0]:
                        for G in S['grupos']:G['itens']=[i for i in G['itens'] if i[1]!=num]
                    if os.path.exists(f'lei-{lid}.json'):os.remove(f'lei-{lid}.json')
                if pr:rel.append(f'REPROVADA  {num} {nome} [{na} art.] {u0}\n    '+'\n    '.join(pr[:6]))
                else:
                    ok+=1;json.dump(dict(id=lid,itens=it),open(f'lei-{lid}.json','w'),ensure_ascii=False,separators=(',',':'))
                    f=ficha(lid,{'C':'LC','E':'EC'}.get(t,sg)+' '+d,nome,u0,it,av,dia);S['leis']=[x for x in S['leis'] if x['id']!=lid]+[f]
                    if ja:ja[2],ja[3]=u0,lid
                    else:
                        G=next((G for G in S['grupos'] if G['nome']==gr),None)
                        if not G:G=dict(nome=gr,itens=[]);S['grupos'].insert(2 if t=='E' else len(S['grupos']),G)
                        G['itens'].append([nome,num,u0,lid])
                    rel.append(f'OK  {num} {nome} [{na} art., até o {[a["n"] for a in it if a.get("n","x")[0].isdigit()][-1]}]'+''.join(f' +{a["n"]}({len(" ".join(a["t"]))})' for a in it if 'n' in a and not a['n'][0].isdigit())+(' AVISO: '+av if av else '')+(('\n    ver: '+'; '.join(q[:8])) if q else ''))
                print(rel[-1],flush=True)
        try:
            import sumulas;sumulas.main(g,S,rel,so_id)
        except Exception as e:rel.append(f'SÚMULAS: {e!r}'[:300])
        try:
            import fora;fora.main(g,S,rel,so_id)
        except Exception as e:rel.append(f'FORA: {e!r}'[:300])
        # prova: refaz todas as leis montadas antes do robô e compara, artigo por artigo
        for f in [x for x in S['leis'] if not x.get('conf')]:
            lid=f['id'];a={x['n']:nm(''.join(x['t'])) for x in json.load(open(f'lei-{lid}.json'))['itens'] if 'n' in x}
            if so_id and 'prova' not in so_id or abre(f['url'])!=200:rel.append(f'PROVA {lid}: não abriu');continue
            T=g.evaluate(JS)
            if lid=='adct':T=T[next((m.start() for m in re.finditer(r'(?i)ATO DAS DISPOSI[CÇ][OÕ]ES CONSTITUCIONAIS TRANSIT',T) if re.search(r'Art\. ?1',T[m.start():m.start()+400])),0):]
            if lid=='comtu':T=T[T.upper().rfind('TÍTULO ÚNICO'):]
            M=None;Bs={x['n']:x for x in json.load(open(f'lei-{lid}.json'))['itens'] if 'n' in x}
            for rb in(False,True):
                try:
                    if lid=='com':
                        T1=T[:T.upper().rfind('TÍTULO ÚNICO')];z3=[m.start() for m in re.finditer(r'PARTE\s+TERCEIRA',T1.upper())];T1=T1[:z3[-1]] if z3 else T1;G1=aspas(prep(T1));it=ler(G1,ini=r'^\W*Art\.? ?457\b',log=lambda *a:0,rubricas=rb);pr=[]
                    else:it,pr,q,av=processa(T,rub=rb)
                except Exception as e:it,pr=None,[repr(e)[:90]]
                D={x['n']:x for x in it or [] if 'n' in x};c={n:nm(''.join(x['t'])) for n,x in D.items()};df=[n for n in a if a[n]!=c.get(n) and n[0].isdigit()];nv=[n for n in c if n not in a and n[0].isdigit()]
                if M is None or len(df)+len(nv)<len(M[0])+len(M[1]):M=(df,nv,len(c),pr,D)
            rel.append(f'PROVA {lid}: {len(a)} artigos no site, {M[2]} relidos, diferentes {len(M[0])} {M[0][:25]}, só no Planalto {M[1][:25]} {[x[:160] for x in M[3][:3]]}')
            muda=[n for n in M[0]+M[1] if n not in FICA.get(lid,()) and n in M[4] and M[4][n]['t'] and len(nm(' '.join(M[4][n]['t'])))>4 and not re.search('[ʘʙ⟦⟧\ufffd]',' '.join(M[4][n]['t']))]
            muda+=[n for n in a if n not in muda and n in M[4] and re.search(r'(?<![.;:,)”"]) \((Regulamento|Vigência)\)',' '.join(Bs[n]['t'])) and M[4][n]['t']!=Bs[n]['t']]   # parênteses postos por engano no meio da frase
            for n in [n for n in M[0]+M[1] if n not in FICA.get(lid,())][:14]:
                x=' / '.join(Bs[n]['t']) if n in Bs else '(não havia)';y=' / '.join(M[4][n]['t']) if n in M[4] else '(não há)';k=next((i for i,(u,v) in enumerate(zip(x,y)) if u.lower()!=v.lower()),min(len(x),len(y)))
                rel.append(f'    {n} site: …{x[max(0,k-40):k+130]}\n    {n} plan: …{y[max(0,k-40):k+130]}')
            if muda and len(muda)<=40 and M[2]>=.98*len([n for n in a if n[0].isdigit()]):
                J=json.load(open(f'lei-{lid}.json'));I=J['itens']
                for n in muda:
                    v=next((x for x in I if x.get('n')==n),None)
                    if v:v['t']=M[4][n]['t']
                    else:
                        z=max((i for i,x in enumerate(I) if x.get('n','x')[0].isdigit() and key(x['n'])<key(n)),default=-1);I.insert(z+1,dict(n=n,r=M[4][n].get('r',''),t=M[4][n]['t']))
                json.dump(J,open(f'lei-{lid}.json','w'),ensure_ascii=False,separators=(',',':'))
                w=ficha(lid,f['sigla'],f['nome'],f['url'],I,'',dia);f.update(n=w['n'],fx=w['fx'],sx=w['sx']);rel.append(f'    ATUALIZADA {lid}: {muda}')
            if lid=='clt' and '922' in M[4] and not any(x.get('n')=='anexo' for x in json.load(open('lei-clt.json'))['itens']):
                T9=M[4]['922']['t'];z=next((i for i,x in enumerate(T9) if x.startswith('ANEXO')),None)
                if z:J=json.load(open('lei-clt.json'));J['itens'].append(dict(n='anexo',r='Anexo',t=['#ANEXO']+T9[z+1:]));json.dump(J,open('lei-clt.json','w'),ensure_ascii=False,separators=(',',':'))
        if not so_id or 'prova' in so_id:
            if not any('não abriu' in r for r in rel if r.startswith('PROVA')):S['conferido']=dia
        b.close()
    auditoria(S)
    open('robo/leis_diag.txt','w').write('\n'.join(DIAG))
    # Código Comercial (31/12): só a Parte Segunda (arts. 457 a 796) vale; saem as quebras (797 a 913) e o Título Único
    S['leis']=[l for l in S['leis'] if l['id']!='comtu']
    for G in S['grupos']:G['itens']=[i for i in G['itens'] if i[3]!='comtu']
    if os.path.exists('lei-comtu.json'):os.remove('lei-comtu.json')
    fc=next((l for l in S['leis'] if l['id']=='com'),None)
    if fc:
        J=json.load(open('lei-com.json'));k=next((i for i,x in enumerate(J['itens']) if re.match(r'PARTE TERCEIRA',x.get('t','') if isinstance(x.get('t'),str) else '')),None)
        if k:
            J['itens']=J['itens'][:k];json.dump(J,open('lei-com.json','w'),ensure_ascii=False,separators=(',',':'));w=ficha('com',fc['sigla'],fc['nome'],fc['url'],J['itens'],'',dia);fc.update(n=w['n'],fx=w['fx'],sx=w['sx']);rel.append(f"COMERCIAL: {fc['n']} artigos {fc['fx']}")
        fc['aviso']='Só a Parte Segunda (arts. 457 a 796), sobre o comércio marítimo, continua em vigor. A Parte Primeira foi revogada pelo Código Civil de 2002, e a Parte Terceira, sobre quebras, deu lugar à legislação de falências.'
    # sai do site a lei que saiu da lista
    ids={{'L':'l','C':'lc','I':'dl','D':'d','M':'mp','E':'ec'}[c[0]]+str(int(c[1:].split('/')[0])) for L in Q.values() for c,_ in L};ids={ALIAS.get(x,x) for x in ids}
    for x in [x['id'] for x in S['leis'] if x.get('conf') and not x.get('tipo') and x['id'] not in ids]:
        S['leis']=[l for l in S['leis'] if l['id']!=x]
        for G in S['grupos']:G['itens']=[i for i in G['itens'] if i[3]!=x]
        if os.path.exists(f'lei-{x}.json'):os.remove(f'lei-{x}.json')
        rel.append(f'RETIRADA  {x}')
    json.dump(K,open('robo/leis_urls.json','w'),indent=0)
    for G in S['grupos']:
        if G['nome']=='Emendas Constitucionais':G['itens'].sort(key=lambda i:int(re.search(r'(\d+)/',i[1])[1]))
    json.dump(S,open('leis.json','w'),ensure_ascii=False,separators=(',',':'))
    try:
        import paginas;print('páginas:',paginas.gera())
        if os.path.exists('robo/paginas_erro.txt'):os.remove('robo/paginas_erro.txt')
    except Exception:
        import traceback;open('robo/paginas_erro.txt','w').write(traceback.format_exc())
    subprocess.run(['git','add','-A','--','lei-*.json','robo'])  # inclui as leis retiradas
    o=[r for r in rel if not r.startswith('OK')]
    open('robo/leis_curta.txt' if curta else 'robo/leis_ultimo.txt','w').write(f'{dia}: {ok} aprovadas, {sum(r.startswith("REPROVADA") for r in rel)} reprovadas, {falhas} não abriram\n\n'+'\n'.join(o)+'\n\n== APROVADAS ==\n'+'\n'.join(r for r in rel if r.startswith('OK'))+'\n')
if __name__=='__main__':
    try:main()
    except Exception:
        import traceback;open('robo/leis_erro.txt','w').write(time.strftime('%Y-%m-%d %H:%M ')+traceback.format_exc());print(traceback.format_exc())
# rodada de 28/12/2026, 17h30: edição 275 do STJ e resumo sem cortar em abreviação
# rodada: informativos e teses do STF (28/12/2026)
# rodada de 29/12/2026: normas do Vade Mecum Saraiva 2026 que faltavam
# emendas constitucionais e normas do Rideel (29/12/2026)
# rodada: IN TST 39 (29/12) 2
# rodada 115
# rodada pedida em 01/01/2027: constituições de MS, PR e ES (dispositivos com data marcada)
# rodada pedida em 01/01/2027: remontar os informativos (matérias por edição, espaços e nomes de matéria)
# rodada pedida em 01/01/2027: inteiro teor do STJ de 2026, para os comentários
# rodada pedida em 01/01/2027: remontar os informativos (letra a mais em um julgado)
# rodada pedida em 01/01/2027: inteiro teor do STJ de 2025, para os comentários
# rodada pedida em 01/01/2027: inteiro teor do STJ de 2024, para os comentários
# rodada pedida em 01/01/2027: inteiro teor do STJ de 2023, para os comentários
# rodada pedida em 01/01/2027: inteiro teor do STJ de 2022, para os comentários
# rodada pedida em 01/01/2027: inteiro teor do STJ de 2021, para os comentários
# rodada pedida em 01/01/2027: texto do tribunal nos julgados do STJ, de 2017 a 2026
# rodada pedida em 02/01/2027: volta do texto do tribunal nos julgados do STJ
# rodada pedida em 02/01/2027: remonta os informativos, para conferir a trava e o texto do STJ
# rodada pedida em 02/01/2027: turma e número certos em 10 julgados do STF
