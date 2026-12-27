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
return document.body.innerText}'''
SIG=re.compile(r'^\W*(Bras[ií]lia|Rio de Janeiro|Pal[aá]cio|Senado Federal|C[aâ]mara dos Deputados|Congresso Nacional|Belo Horizonte|Rio)\b.{0,110}(\d{4}|Independ|Rep[uú]blica)|^\W*[A-ZÀ-Ú][a-zà-ú]+(?: [A-Za-zÀ-ú]+){0,3}, (?:em )?\d{1,2}[ºo°]? de [a-zç]+ de \d{4}\b',re.I)
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def era(y):return next((f'_ato{a}-{b}/{y}' for a,b in((2004,2006),(2007,2010),(2011,2014),(2015,2018),(2019,2022),(2023,2026)) if a<=y<=b),None)
def urls(t,n,y):
    d=f'{n//1000}.{n%1000:03d}' if n>999 else str(n);e=era(y)
    if t=='C':return[f'leis/lcp/lcp{n}.htm',f'leis/lcp/lcp{n:03d}.htm']
    if t=='M':return[f'mpv/{n}.htm',f'mpv/antigas_2001/{n}.htm']
    if t=='I':return[f'decreto-lei/del{n:04d}.htm',f'decreto-lei/del{n}.htm',f'decreto-lei/1937-1946/del{n:04d}.htm',f'decreto-lei/1965-1988/del{n:04d}.htm']
    if t=='L':
        if e:return[f'{e}/lei/l{n}.htm',f'{e}/lei/l{d}.htm',f'{e}/lei/L{n}.htm']
        a=[f'leis/l{n:04d}.htm',f'leis/l{n}cons.htm',f'leis/l{n}consol.htm',f'leis/l{n}compilado.htm',f'leis/l{n}compilada.htm',f'leis/{y}/l{n}.htm',f'leis/{y}/l{d}.htm',f'leis/leis_{y}/l{n}.htm']
        for i,f in((1930,1949),(1950,1969),(1970,1979),(1980,1988)):
            if i<=y<=f:a.append(f'leis/{i}-{f}/l{n:04d}.htm')
        if 1989<=y<=1994:a.append(f'leis/1989_1994/l{n}.htm')
        return a
    if e:return[f'{e}/decreto/d{n}.htm',f'{e}/decreto/D{n}.htm']
    a=[f'decreto/d{n:04d}.htm',f'decreto/d{n}cons.htm',f'decreto/d{n}compilado.htm',f'decreto/{y}/d{n}.htm',f'decreto/{y}/d{d}.htm',f'decreto/antigos/d{n:04d}.htm']
    for i,f in((1930,1949),(1950,1969),(1970,1979),(1980,1989),(1990,1994)):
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
FIX={'Decreto 4.377/2002':[(r'(?m)^\W*(As Agências Especializadas terão direito)',r'Artigo 22\n\1')],'Lei 4.729/1965':[(r'A ⟦rt 9º',r'⟦Art 9º')],
     # número que não existe na página oficial: fica o aviso no lugar
     'Lei 8.745/1993':[(r'(?m)^(\W*Art\. 16\. O tempo de serviço)',r'Art. 15 (Não consta na página do Planalto)\n\1')],
     'Lei 4.878/1965':[(r'(?m)^(\W*Art\. 56\.)',r'Art. 55 (Não consta na página do Planalto)\n\1')],
     'Decreto-lei 1.455/1976':[(r'(?m)^(\W*Art 14\. A Secretaria)',r'Art. 13 (Não consta na página do Planalto)\n\1')]}
ANX={'Decreto 1.171/1994','Decreto 8.793/2016'}
ALIAS={'l10826':'desarm'}   # leis que já estavam no site com outro nome interno
C='https://www2.camara.leg.br/legin/fed/decret/'
# endereços oficiais fora do padrão
U0={'d2044':B+'decreto/historicos/dpl/DPL2044-1908.htm','dl58':B+'decreto-lei/1937-1946/Del058.htm','d65810':B+'decreto/1950-1969/D65810.html','d30822':B+'Atos/decretos/1952/D30822.html','d4410':B+'decreto/2002/D4410.htm','d3956':B+'decreto/2001/D3956.htm','d8793':B+'_ato2015-2018/2016/decreto/D8793.htm',
    'd50215':C+'1960-1969/decreto-50215-28-janeiro-1961-389887-publicacaooriginal-1-pe.html','d57663':'https://www.bcb.gov.br/pre/leisedecretos/Port/dec57663.pdf'}
TRAT={'d65810','d30822','d4410','d3956','d50215'}
def arab(txt):
    """tratados numerados em romanos: Artigo XIV vira Artigo 14, para a leitura e a conferência"""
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
        ant=out[-1] if out else ''
        if out and not ini.match(l) and not (re.match(r'^(CAP|T[IÍ]T|Se[cç]|SE[CÇ])',ant) and len(ant)<22) and not (re.search(r'[.;:]$',ant)):out[-1]=ant+(' ' if not ant.endswith('-') else '')+l
        else:out.append(l)
    return 'DECRETO Nº 57.663, DE 24 DE JANEIRO DE 1966\n'+'\n'.join(out)
def processa(txt,rub=False,nome='',lid=''):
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
        L=resto[min(i,k):];av='Aqui está o texto anexo ao decreto. O decreto em si está no Planalto.'
        p,s=corta(L)
        if p is None:return None,['anexo sem art. 1º'],[],''
        resto=L[s:] if s else []
    if s is None:
        u=max((i for i in range(p,len(L)) if AR.match(L[i])),default=p)
        s=next((i for i in range(u+1,len(L)) if re.fullmatch(r"[A-ZÀ-Ú][A-ZÀ-Ú.'\- ]{7,48}",L[i]) and not HD.match(L[i]) and L[i-1].endswith('.')),None)
    if s is None:
        s=next((i for i in range(p+1,len(L)) if re.match(r'^\W*(Este texto não substitui|\*)|^(Em fé do que|Em testemunho)',L[i])),len(L))
        if not av and lid not in TRAT and lid!='d57663':pr.append('sem assinatura no fim')
    if lid in TRAT:   # assinaturas dos países no fim do tratado
        s=next((i for i in range(p+1,s) if re.match(r'^\W*(Pel[oa]s? [A-ZÀ-Ú].{0,70}:?|EM F[EÉ] DO QUE|Em f[eé] do que|EM TESTEMUNHO|Em testemunho)',L[i]) and not re.search(r'[.;]$',L[i][:60])),s)
    # estatuto anexado depois de um tratado: a contagem recomeça do art. 1
    c=[i for i in range(p+1,s) if (m:=AR.match(L[i])) and int(m[1].replace('.',''))==1 and not m[2]]
    if c and na(L[p:c[0]])>50 and any(re.match(r'^\W*(ESTATUTO|ANEXO|PROTOCOLO|REGULAMENTO)',x,re.I) for x in L[c[0]-10:c[0]]):
        k=next(i for i in range(max(p,c[0]-10),c[0]) if re.match(r'^\W*(ESTATUTO|ANEXO|PROTOCOLO|REGULAMENTO)',L[i],re.I));av=(av+' ' if av else '')+f'O texto que vem depois ({limpa(L[k])[:80]}) está no Planalto.';s=k
    it,q1,amb,G=melhor(L[:s],rub);pr+=q1
    if it and na(resto)>=1:
        f=promulgadas(resto,it)
        if f and isinstance(f[0],str):pr+=f
        elif f and sum(len(l) for _,l in f)<4000:av=(av+' ' if av else '')+'Trechos vetados e depois promulgados pelo Congresso, que o Planalto traz no fim da página: '+' '.join(f'(art. {n}) {limpa(l)}' for n,l in f)
        elif f:pr.append(f'promulgado que não está no texto: {len(f)}: '+' / '.join(l[:70] for _,l in f[:3]))
    if any(re.match(r'^\W*ANEXO',l) for l in resto):av=av+(' Os demais' if 'texto anexo' in av else ' Os')+' anexos não estão aqui. Consulte no Planalto.' if av else 'Os anexos desta norma não estão aqui. Consulte no Planalto.'
    if pr:diag(nome,G,it,pr,txt)
    if it is None:return None,pr,[],av
    out=[]
    for a in it:
        if 'n' in a:
            a['t']=[x.replace('ʘ','') for x in a['t']];a['r']=re.sub(r'^\(?(Vigência|Produção de efeitos?)\)?(?=\s|$)(?! encerrada)\s*','',a['r'].replace('ʘ','')).strip()
            if len(a['r'])>150 and not nart(out):a['r']='';av=(av+' ' if av else '')+'O preâmbulo está no Planalto.'
            if not rub and a['r'] and 'evogad' not in a['r'] and (HD.match(a['r']) or re.match(r'^(Da|Do|Das|Dos|DA|DO|DAS|DOS) ',a['r'])):out.append(dict(h=6,t=a['r']));a['r']=''
        else:a['t']=a['t'].replace('ʘ','')
        out.append(a)
    for a in out:
        x=a['t'] if 'h' in a else ' '.join(a['t'])
        if re.search('[ʘʙ⟦⟧\ufffd]',x):pr.append('sinal estranho em '+a.get('n',x[:30]))
    if nome in ANX and s:
        k=next((i for i,l in enumerate(L[s:]) if re.match(r'^\W*(ANEXO|POL[IÍ]TICA NACIONAL DE INTELIG)',l)),None);A=[]
        for l in L[s+(k or 0):] if k is not None else []:
            if re.match(r'^\W*(Este texto não substitui|\*)',l):break
            A.append(limpa(l))
        if len(' '.join(A))<1500:pr.append('anexo não encontrado')
        else:
            out.append(dict(n='anexo',r='Anexo',t=['#'+A[0]]+[('#'+x if len(x)<110 and not re.search(r'[.;:,]$',x) and not re.match(r'^([IVXL]+|[a-z]\)|\d)',x) else x) for x in A[1:]]));av=''
    q=ordem([a for a in out if a.get('n')!='anexo'])+[f"{a['n']} com {len(' '.join(a['t']))} letras" for a in out if 'n' in a and len(' '.join(a['t']))>16000];sr=[a['n']+': '+a['r'][:60] for a in out if a.get('r') and 'evogad' not in a['r']]
    if sr and not rub:q.append(f'{len(sr)} rubricas ('+' | '.join(sr[:3])+')')
    return out,pr,q,av
def ficha(lid,sigla,nome,url,it,av,dia):
    ns=[a['n'] for a in it if 'n' in a];fx=[]
    for n in[int(n) for n in ns if n.isdigit()]:
        if fx and fx[-1][1]==n-1:fx[-1][1]=n
        else:fx.append([n,n])
    d=dict(id=lid,sigla=sigla,nome=nome,url=url)
    if av:d['aviso']=av
    d.update(n=len([n for n in ns if n!='anexo']),fx=fx,sx=[n for n in ns if not n.isdigit()],conf=dia);return d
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
                t,n,y=cod[0],int(cod[1:].split('/')[0]),int(cod.split('/')[1]);lid={'L':'l','C':'lc','I':'dl','D':'d','M':'mp'}[t]+str(n);lid=ALIAS.get(lid,lid)
                if so_id and lid not in so_id:continue
                d=f'{n:,}'.replace(',','.');sg={'L':'Lei','C':'Lei Complementar','I':'Decreto-lei','D':'Decreto','M':'Medida Provisória'}[t]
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
                K[lid]=u0;it,pr,q,av=processa(txt,rub=lid in('dl3688',),nome=num,lid=lid)
                na=sum('n' in a for a in it) if it else 0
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
                    f=ficha(lid,(sg if t!='C' else 'LC')+' '+d,nome,u0,it,av,dia);S['leis']=[x for x in S['leis'] if x['id']!=lid]+[f]
                    if ja:ja[2],ja[3]=u0,lid
                    else:
                        G=next((G for G in S['grupos'] if G['nome']==gr),None)
                        if not G:G=dict(nome=gr,itens=[]);S['grupos'].append(G)
                        G['itens'].append([nome,num,u0,lid])
                    rel.append(f'OK  {num} {nome} [{na} art., até o {[a["n"] for a in it if "n" in a][-1]}]'+(' ANEXO' if av else '')+(('\n    ver: '+'; '.join(q[:8])) if q else ''))
                print(rel[-1],flush=True)
        # prova: refaz todas as leis montadas antes do robô e compara, artigo por artigo
        for f in [x for x in S['leis'] if not x.get('conf')]:
            lid=f['id'];a={x['n']:nm(''.join(x['t'])) for x in json.load(open(f'lei-{lid}.json'))['itens'] if 'n' in x}
            if so_id and 'prova' not in so_id or abre(f['url'])!=200:rel.append(f'PROVA {lid}: não abriu');continue
            T=g.evaluate(JS)
            if lid in('adct','comtu'):T=T[T.upper().rfind('ATO DAS DISPOSI' if lid=='adct' else 'TÍTULO ÚNICO'):]
            M=None
            for rb in(False,True):
                try:it,pr,q,av=processa(T,rub=rb)
                except Exception as e:it,pr=None,[repr(e)[:90]]
                c={x['n']:nm(''.join(x['t'])) for x in it or [] if 'n' in x};df=[n for n in a if a[n]!=c.get(n) and n!='anexo'];nv=[n for n in c if n not in a]
                if M is None or len(df)<len(M[0]):M=(df,nv,len(c),pr)
            rel.append(f'PROVA {lid}: {len(a)} artigos no site, {M[2]} relidos, diferentes {len(M[0])} {M[0][:25]}, só no Planalto {M[1][:25]} {[x[:160] for x in M[3][:3]]}')
        b.close()
    open('robo/leis_diag.txt','w').write('\n'.join(DIAG))
    # sai do site a lei que saiu da lista
    ids={{'L':'l','C':'lc','I':'dl','D':'d','M':'mp'}[c[0]]+str(int(c[1:].split('/')[0])) for L in Q.values() for c,_ in L};ids={ALIAS.get(x,x) for x in ids}
    for x in [x['id'] for x in S['leis'] if x.get('conf') and x['id'] not in ids]:
        S['leis']=[l for l in S['leis'] if l['id']!=x]
        for G in S['grupos']:G['itens']=[i for i in G['itens'] if i[3]!=x]
        if os.path.exists(f'lei-{x}.json'):os.remove(f'lei-{x}.json')
        rel.append(f'RETIRADA  {x}')
    json.dump(K,open('robo/leis_urls.json','w'),indent=0)
    json.dump(S,open('leis.json','w'),ensure_ascii=False,separators=(',',':'))
    subprocess.run(['git','add','-A','--','lei-*.json','robo'])  # inclui as leis retiradas
    o=[r for r in rel if not r.startswith('OK')]
    open('robo/leis_curta.txt' if curta else 'robo/leis_ultimo.txt','w').write(f'{dia}: {ok} aprovadas, {sum(r.startswith("REPROVADA") for r in rel)} reprovadas, {falhas} não abriram\n\n'+'\n'.join(o)+'\n\n== APROVADAS ==\n'+'\n'.join(r for r in rel if r.startswith('OK'))+'\n')
if __name__=='__main__':main()
