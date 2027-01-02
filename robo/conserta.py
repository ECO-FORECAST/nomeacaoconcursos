"""Conserto das questões. Nenhuma questão sai do site: a que está com defeito é lida de novo no caderno oficial e volta com o recorte da página.
Uso: conserta.py pede | conserta.py le I N   (quem grava é aplica(), chamada pelo auto.py junta)
pede: junta o que saiu, o que falta na numeração de cada prova e o que parece defeituoso -> robo/conserta_pede.json {prova:{n:motivo}}"""
import sys,re,os,json,time,glob,copy,subprocess,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas,auto,limpa
T0=time.time();VELHO='https://raw.githubusercontent.com/ECO-FORECAST/nomeacaoconcursos/26abc55e7fe149a72eca7ac0937af9625e313c10/questoes/%s.json'
def fichas():
    L={}
    for a,k in(('robo/provas_lista.json','m'),('robo/auto_lista.json','a'),('robo/fgv_lista.json','f'),('robo/verbena_lista.json','u'),('robo/ieses_lista.json','i')):
        if os.path.exists(a):
            for f in json.load(open(a)):L.setdefault(f['arq'],{**f,'_k':k})
    return L
LING=('Língua Portuguesa','Língua Inglesa','Língua Espanhola')
LS=lambda q:' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])])
CORTADA=re.compile(r'\b(?:de|da|do|que|e|a|o|os|as|em|para|com|por|um|uma|ao|à|no|na|pelo|pela|se)\s*$')
SOLTAS=re.compile(r'(?<!\S)(?<!\d )[b-df-hj-np-tv-zç](?=\s+[a-zà-ú]{1,}\b)')
COLADAS=re.compile(r'(?<![\w-])[a-zà-ú]{25,}(?![\w-])|[a-zà-ú]{3},[a-zà-ú]{4,}[a-zà-ú,]{6,}')
IMPOS=re.compile(r'\b(?:em (?:entre|de|com|em|sob)|de (?:de|com|para que)|com (?:com|de)|para (?:para|em)|(?:no|na|nos|nas) (?:em|com|entre|para)|por (?:por|em)|entre (?:de|em)|([a-zà-ú]{4,}) \1)\s+[a-zà-ú]')
def partido(q):
    """linha do caderno que foi parar no lugar errado: comando que acaba no meio, preposições que não combinam"""
    tx=(q.get('tx') or '').strip()
    if not q.get('o') and len(tx)>20 and re.search(r'[a-zà-ú]$',tx) and re.search(r'julgue|acerca|respeito|rela[çc]',tx,re.I):return 'comando partido'
    t=re.sub(r'[“"‘\'«][^”"’\'»]{0,80}[”"’\'»]','X',q['q'])
    if q.get('o') is None and IMPOS.search(t):return 'palavras fora do lugar'
    return ''
SOCMD=re.compile(r'^\W*(?:Est(?:á|ão) corret|É correto (?:apenas )?o que|As afirmativas s[ãa]o|A sequência correta|Assinale a (?:opção|alternativa) que (?:indica|apresenta) a (?:relação|sequência|associação) corret)',re.I)
def semafi(q):return bool(q.get('o')) and not q.get('im') and not q.get('tx') and len(q['q'])<95 and bool(SOCMD.match(q['q']))
MEIA={"a-sesa-es-13-c70","a-tj-ro-2012-c15"}          # caderno em que a coluna do leitor corta a margem: usa a meia página inteira
def calha(W,P):
    """x do vão entre as duas colunas: o trecho do meio da página que menos palavras atravessam"""
    X=[W*.42+i for i in range(int(W*.16))];Q=[sum(w[0]<x<w[2] for w in P) for x in X];k=min(Q);b=(0,0);i=0
    while i<len(Q):
        j=i
        while j<len(Q) and Q[j]==k:j+=1
        if j-i>b[1]-b[0]:b=(i,j)
        i=j+1
    return (X[b[0]]+X[max(b[0],b[1]-1)])/2
def vao2(RC,x,PG,meia=False):
    """da faixa "Questão x" até a faixa seguinte, coluna por coluna; leva junto o texto ou a figura que vem antes, sem a sobra da questão anterior"""
    A=RC[1].get(x);B=RC[1].get(x+1)
    if not A:return None
    K={}
    for v in RC[0].values():
        for pg,x0,y0,x1,y1 in v:
            k=(pg,round(x0));t=K.get(k,(x0,x1,y0,y1));K[k]=(t[0],max(t[1],x1),min(t[2],y0),max(t[3],y1))
    C=sorted(K);a=(A[0][0],round(A[0][1]));b=(B[0][0],round(B[0][1])) if B else a
    if a not in C or b not in C or not 0<=C.index(b)-C.index(a)<=3:return None
    o=[]
    for c in C[C.index(a):C.index(b)+1]:
        x0,x1,t,f=K[c];y0=A[0][2] if c==a else t;y1=(B[0][2]-2 if B else f) if c==b else f
        if meia:W=PG[c[0]-1][0];g=calha(W,PG[c[0]-1][1]);x0,x1=(20,g-1) if x0<W/2-60 else (g+2,W-20)
        if y1-y0>12:o.append((c[0],x0,y0,x1,y1))
    pre=RC[0].get(x,[]);pre=pre[:len(pre)-len(A)];p=[]
    for pg,x0,y0,x1,y1 in pre:
        if p:p.append((pg,x0,y0,x1,y1));continue
        for _,l in provas.linhas([w for w in PG[pg-1][1] if x0-1<=(w[0]+w[2])/2<=x1+1 and y0<=(w[1]+w[3])/2<=y1]):
            if re.match(r'(?:Texto|FIGURA|Figura|Tabela|Quadro|TEXTO)\b',l[0][4]) and len(l)<8:p.append((pg,x0,min(w[1] for w in l)-4,x1,y1));break
    return p+o
def colado(q):
    """palavras que o caderno gravou sem espaço (com maiúscula ou pontuação no meio)"""
    k=0
    for w in LS(q).split():
        w=re.sub(r'^\W+|\W+$','',w)
        if len(w)<24 or re.search(r'https?|www|\.(?:com|gov|org|net|br|txt)\b|[@/\\_=<>{}\[\]%]|[a-z]\(|^[a-z]+:',w):continue
        if re.search(r'[a-zà-ú][A-ZÀ-Ú“(‐]|[a-zà-ú][,;:.–][A-Za-zà-ú]{3}',w) and not re.fullmatch(r'[A-Za-z]+(?:\.[A-Za-z]+)+',w) or re.fullmatch(r'[a-zà-ú]{27,}',w) or len(w)>33 and re.search(r'[à-ú]',w):k+=2 if len(w)>33 or re.search(r'[à-ú“]',w) else 1
    return k>1
def denso(q):
    """caderno que perdeu os espaços: palavras compridas demais em média"""
    w=re.sub(r'\S*(?:www|http|@|/|\\|_)\S*','',LS(q)).split()
    return len(w)>7 and sum(map(len,w))/len(w)>8.2
def suspeita(q,serie=False):
    """motivo quando a questão que está no ar em texto parece defeituosa"""
    if q.get('im'):return ''
    if q.get('k') and (q.get('o') and not all(x.strip() for x in q['o']) or len(q['q'])<40 or '[…]' in q['q']):return 'sem o recorte'
    if serie:
        r=auto.faxina(copy.deepcopy(q),True)
        if r:return r
    if serie=='a':
        r=limpa.defeito(q)
        if r:return r
    if serie=='f' and semafi(q):return 'faltam as afirmativas'
    o=q.get('o');t=LS(q)
    if auto.RUIMT.search(t):return 'fórmula perdida'
    if auto.MATI.search(t) and any(auto.PARTI.search(x) for x in [q['q'],*(o or [])]):return 'fórmula partida'
    if o is not None and any(o) and (not all(x.strip() for x in o) or len({x.strip() for x in o})<len(o)):return 'alternativa vazia ou repetida'
    if o is not None and not any(o) and not q.get('pg'):return 'sem alternativas'
    if o is None and not re.search(r'[.!?…”"\'’)\]:;%]\s*$',q['q']):return 'enunciado cortado'
    if o is None and len(q['q'])<30:return 'enunciado curto'
    if o and CORTADA.search(o[-1]) and len(o[-1])>25:return 'alternativa cortada'
    if serie=='a' and auto.JM.search(t) and not re.search(r'[;{}]|\*\(|/\*',t):return 'justificativa no texto'
    if serie=='a' and partido(q):return partido(q)
    if len(COLADAS.findall(re.sub(r'\S*(?:www|http|@|/|\\|_)\S*','',t)))>(0 if serie=='a' else 1):return 'palavras coladas'
    if len(SOLTAS.findall(t))>3 and len(SOLTAS.findall(t))/max(1,len(t.split()))>.03:return 'palavras partidas'
    if not q.get('pg') and auto.FIG.search(q['q']) and not re.search(r'\b(?:tabela|quadro)\b',q['q'],re.I) and not q.get('tx'):return 'figura faltando'
    return ''
OKMAO={'u-24-tj-ac-4ede8#35','u-24-concurso-ifs-tae-ea6cd#48','u-22-concurso-itiquira-e395a#50','u-25-prefeitura-flores-goias-1a063#40','f-compesa2016-cb114#55','f-cmfor-66361#66','f-rfb22-a498a#26','f-dataprev24-c356d#69','f-tjrr24-299be#62'}          # letra repetida no caderno, ou questão que a banca imprimiu duas vezes e anulou
def pente(a,I,n=0):
    """pente fino da prova nova: devolve os defeitos; com um só, a prova não entra no site"""
    from collections import Counter
    D=[];N=[q['n'] for q in I];se=a[0] if a[:2] in('a-','f-','u-','i-') else ''
    if len(set(N))<len(N):D.append('número repetido')
    f=sorted(set(range(min(N),max(N)+1))-set(N))
    if f:D.append(f'faltam as questões {f[:12]}')
    if n and n>len(N):D.append(f'tem {len(N)} questões e o gabarito tem {n}')
    al=Counter(len(q['o']) if q.get('o') else 0 for q in I).most_common(1)[0][0];VE={}
    AL=set(json.load(open('robo/conserta_alt.json'))) if os.path.exists('robo/conserta_alt.json') else set();SA=json.load(open('robo/conserta_semalt.json')).get(a,[]) if os.path.exists('robo/conserta_semalt.json') else []
    if any(q.get('im') and q.get('o') for q in I) and a not in AL:D.append('imagens ainda não conferidas')
    for q in I:
        x=suspeita(q,se);t=re.sub(r'\W','',LS(q)).lower()
        if not x and q['n'] in SA:x='imagem sem todas as alternativas'
        if not x and q.get('c') is None and not q.get('anu'):x='sem gabarito'
        if not x and (len(q['o']) if q.get('o') else 0)!=al:x='número de alternativas diferente do resto da prova'
        if not x and q.get('o') and q.get('c') is not None and not 0<=q['c']<len(q['o']):x='gabarito fora das alternativas'
        if not x and not q.get('im') and len(t)>60 and t in VE:x=f'igual à questão {VE[t]}'
        VE.setdefault(t,q['n'])
        if x and f"{a}#{q['n']}" not in OKMAO:D.append(f"#{q['n']} {x}")
    return D
def pede():
    from collections import Counter
    L=fichas();FE=json.load(open('robo/auto_feitas.json'));P={};C=Counter();EX={}
    def poe(a,n,m,ex=''):
        if a not in L:C['fora da lista: '+a]+=1;return
        if str(n) not in P.setdefault(a,{}):P[a][str(n)]=m;C[m]+=1;ex and EX.setdefault(m,[]).append(f'{a} #{n} {ex[:220]!r}')
    CF=set(json.load(open('robo/conserta_ok.json'))) if os.path.exists('robo/conserta_ok.json') else set()
    AP=set(json.load(open('robo/conserta_apara.json'))) if os.path.exists('robo/conserta_apara.json') else set()
    LF=set(json.load(open('robo/conserta_linha.json'))) if os.path.exists('robo/conserta_linha.json') else set()
    MAO_=json.load(open('robo/recorte_mao.json')) if os.path.exists('robo/recorte_mao.json') else {};MF=json.load(open('robo/conserta_mao.json')) if os.path.exists('robo/conserta_mao.json') else []
    SA_=json.load(open('robo/conserta_semalt.json')) if os.path.exists('robo/conserta_semalt.json') else {}
    AL=set(json.load(open('robo/conserta_alt.json'))) if os.path.exists('robo/conserta_alt.json') else set()
    if os.path.exists('questoes/numeros.json'):
        for a in json.load(open('questoes/numeros.json')):
            if a in L and not os.path.exists(f'questoes/{a}.json') and str(FE.get(a,{}).get('e','')).startswith('sobrou'):poe(a,0,'faltam questões: a prova toda')
    for a in (open('robo/conserta_lote.txt').read().split('\n')+['']*5)[3].split():poe(a,0,'olhar')
    if os.path.exists('robo/just_rel.txt'):
        for l in open('robo/just_rel.txt'):
            m=re.match(r'SAI (.*?) \| (\S+) #(\d+)',l)
            if m and 'JUSTIF' in L.get(m[2],{}).get('pdf','').upper():poe(m[2],int(m[3]),'saiu: '+m[1])
    for f in sorted(glob.glob('questoes/*.json')):
        a=os.path.basename(f)[:-5]
        if a not in L:continue
        J=json.load(open(f))
        if not isinstance(J,dict) or not J.get('itens'):continue
        I=J['itens'];N={q['n'] for q in I};fe=FE.get(a,{}).get('n') or 0
        for n in range(min(N),max(N)):
            if n not in N:poe(a,n,'buraco na numeração')
        if fe>len(N)+sum(1 for n in P.get(a,{}) if int(n) not in N):poe(a,0,'faltam questões no começo ou no fim')
        if a[:2]=='a-' and L[a].get('ano',2020)<=2014 and a not in AP:
            for q in I:
                if q.get('im'):poe(a,q['n'],'aparar o recorte')
        if L[a]['_k'] in 'am' and L[a].get('ano',0)>2014 and a not in LF:
            for q in I:
                if q.get('im') and not q.get('o'):poe(a,q['n'],'fim da linha')
        if a[:2]=='a-' and a not in CF:
            for q in I:
                if q.get('im'):poe(a,q['n'],'recorte a conferir')
        if a not in AL:
            for q in I:
                if q.get('im') and q.get('o'):poe(a,q['n'],'alternativas do recorte')
        for n in MAO_.get(a,{}):
            if f'{a}#{n}@{MAO_[a][n]}' not in MF:poe(a,int(n),'à mão')
        if L[a]['_k'] in 'amf':          # só tem o botão do caderno porque as alternativas são figura ou fórmula: agora dá para recortar
            for q in I:
                if q.get('pg') and not q.get('im') and q.get('o') and not all(x.strip() for x in q['o']) and q.get('m') not in LING and f"{a}#{q['n']}@v" not in MF:poe(a,q['n'],'à mão')
        for n in SA_.get(a,[]):
            if f'{a}#{n}' not in OKMAO:poe(a,n,'alternativas do recorte')
        cola=sum(bool(denso(q) or COLADAS.search(LS(q)) or a[:2] in('a-','f-') and colado(q)) for q in I if not q.get('im'))>max(3,len(I)*.13)
        for q in I:
            if cola and not q.get('im') and a[:2] in('a-','f-') and (a[:2]=='a-' or colado(q) or denso(q) or COLADAS.search(LS(q))):poe(a,q['n'],'caderno sem espaço entre as palavras',LS(q)[-220:]);continue
            r=suspeita(q,a[0] if a[:2] in('a-','f-','u-','i-') else '')
            if not r and a[:2] in('a-','f-','u-') and not q.get('im') and q.get('m')!='Tecnologia da Informação' and colado(q):r='palavras coladas'
            if r:poe(a,q['n'],r,LS(q)[-220:])
    FT=json.load(open('robo/conserta_feitas.json')) if os.path.exists('robo/conserta_feitas.json') else {}
    EO={a:set(d) for a,d in json.load(open('robo/espaco_ok.json')).items()} if os.path.exists('robo/espaco_ok.json') else {}
    P={a:{n:m for n,m in d.items() if FT.get(f'{a}#{n}',0)<4 and n not in EO.get(a,())} for a,d in P.items()};P={a:d for a,d in P.items() if d}
    json.dump(P,open('robo/conserta_pede.json','w'),ensure_ascii=False,indent=0);import random;random.seed(4)
    open('robo/conserta_rel.txt','w').write(f'{sum(map(len,P.values()))} questões em {len(P)} provas\n'+'\n'.join(f'{n} {m}' for m,n in C.most_common())+'\n\n'+'\n'.join(f'== {m}\n'+'\n'.join(random.sample(x,min(14,len(x)))) for m,x in EX.items()))
    print(open('robo/conserta_rel.txt').read()[:6000])
# ---------------- leitura
def tem_just(pdf='/tmp/pdf.pdf'):
    t=subprocess.run(['pdftotext','-enc','UTF-8',pdf,'-'],capture_output=True,text=True).stdout
    return len(re.findall(r'JUSTIFICATIVA\s*[-–—:]|_\s*(?:IN)?CORRETA|[-–]\s?(?:Inc|C)orreta\s*\.',t))>4
CI={}
def limpo(f):
    """caderno do mesmo concurso sem a justificativa impressa, se a banca publicou"""
    u=f['pdf'];b=urllib.parse.unquote(u.split('/')[-1]);base=u[:u.rindex('/')+1];ev=u.split('/concursos/')[1].split('/')[0];T=[]
    n=re.sub(r'(?:_? ?COM_? ?)?JUSTIFICATIVAS?|_?JUST(?=\.)','',re.sub(r'\.pdf$','',b,flags=re.I),flags=re.I).strip('_ ')
    if ev not in CI:
        try:
            j=json.loads(auto.pega(auto.API+urllib.parse.quote(ev),40));CI[ev]=[(k,x.get('nomeArquivo') or '',x.get('descricaoArquivo') or '') for k,v in j.items() if isinstance(v,list) for x in v if isinstance(x,dict) and (x.get('nomeArquivo') or '').lower().endswith('.pdf')]
        except Exception as e:CI[ev]=[];print('evento',ev,repr(e)[:100])
    k0=lambda s:re.sub(r'^MATRIZ_?|(?:_COM_?|_? ?COM ?)JUSTIF.*$|_?OK$|\.PDF$|[^A-Z0-9]','',re.sub(r'\.PDF$','',s.upper()))
    T=[base+urllib.parse.quote(x[1]) for x in CI[ev] if k0(x[1])==k0(b) and 'JUST' not in (x[1]+x[2]).upper()]+[base+urllib.parse.quote(n+s) for s in('.PDF','.pdf')]
    for t in dict.fromkeys(T):
        if t==u:continue
        try:
            z=auto.pega(t,60)
            if z[:5]!=b'%PDF-':continue
            open('/tmp/lim.pdf','wb').write(z)
            if not tem_just('/tmp/lim.pdf'):return t
        except Exception:pass
    return ''
CJ=re.compile(r'JUSTIFICATIVA|_\s*(?:IN)?CORRET[AO]|\b(?:IN)?CORRETA\s*[.:]|^\W*[-–]\s*(?:Inc|C)orreta|^\s*[-–]\s*\d{1,2}(?:\.\d+)*\.?\s|^\s*[-–]\s*(?:ERRAD|CERT)[OA]|\*/')
def sem_just(TR,PG,ME):
    """corta o recorte na primeira linha da justificativa; devolve None se ela continuar aparecendo"""
    o=[];alt=not ME
    for pg,x0,y0,x1,y1 in TR:
        W=[w for w in PG[pg-1][1] if x0-1<=(w[0]+w[2])/2<=x1+1 and y0<=(w[1]+w[3])/2<=y1];corta=None
        for y,l in provas.linhas(W):
            t=' '.join(w[4] for w in l)
            if re.match(r'\(?E\)?(?:\s|$)',t):alt=True
            if CJ.search(t) and alt:
                if not ME:          # item de certo ou errado: o fim da frase fica na mesma linha da justificativa
                    lt=min(w[1] for w in l);lb=max(w[3] for w in l);cx=None
                    for w in l:
                        i=re.search(r'JUSTIF',w[4])
                        if i:
                            p=lambda s:sum(1.4 if c.isupper() else 1 for c in s);cx=w[0]+(w[2]-w[0])*p(w[4][:i.start()])/p(w[4])-1;break
                    if cx and cx-l[0][0]>8:
                        if lt-1-y0>8:o.append((pg,x0,y0,x1,lt-1))
                        o.append((pg,x0,lt-1,cx,lb+1));return o
                k=next((w for w in l if re.fullmatch(r'\(?E\)?',w[4])),None) if ME and re.match(r'\(?E\)?\s',t) else None;ab=[w[1] for w in l if k and w[1]>k[1]+3]
                if k and not ab:return None          # a justificativa começa na mesma linha da alternativa E
                corta=(min(ab) if k else min(w[1] for w in l))-1;break
            if CJ.search(t):return None
        if corta is None:o.append((pg,x0,y0,x1,y1));continue
        if corta-y0>8:o.append((pg,x0,y0,x1,corta))
        break
    return o or None
def abre(f,parte=None):
    """questões do caderno e os trechos de cada uma, pelo leitor da banca"""
    k=f['_k'];lj=''
    if k in'am':
        p={**f,'tudo':1,'ok':1};p.pop('pula',None)
        if parte:p.pop('partes');p.update(parte)
        if 'JUSTIF' in p['pdf'].upper():
            lj=limpo(p)
            if lj:p['pdf']=lj
            if parte:lj=''
            else:p['just']=1
        kk=len(provas.R);I=provas.le(p)
        if not I:raise ValueError('leitura: '+' // '.join(provas.R[kk:])[:700])
        ME=any(q.get('o') for q in I);RC=provas.recortes(ME,{q['n']:q.get('tx') for q in I});d=min(q['n'] for q in I)-min(RC[0]) if RC[0] else 0
        if d:RC=tuple({n+d:v for n,v in x.items()} for x in RC)
        return I,RC,lj
    if k=='f':
        import fgv
        g,e=fgv.casa(f)
        if not g:          # o gabarito da página mudou de nome: valem as respostas que já estão no site
            a=f['arq'];E={q['n']:q for q in json.load(open(f'questoes/{a}.json'))['itens']} if os.path.exists(f'questoes/{a}.json') else {};n=json.load(open('robo/auto_feitas.json')).get(a,{}).get('n')
            if not n or len(E)<n*.8:raise ValueError(e)
            g={i:'ABCDE'[E[i]['c']] if i in E and E[i].get('c') is not None else 'X' for i in range(1,n+1)}
        N=max(g);NA=5 if any(x=='E' for x in g.values()) else 4;provas.NA[0]=NA;open('/tmp/pdf.pdf','wb').write(fgv.pega(f['pdf']));I,RC=fgv.prova('/tmp/pdf.pdf',N,NA)
        if len(I)!=N:raise ValueError(f'{len(I)} questões de {N}')
        for q in I:
            x=g[q['n']];q.update(c='ABCDE'.index(x)) if x in 'ABCDE' else q.update(anu=1,c=None)
            if len(q['o'])!=NA or not all(q['o']) or len(q['q'])<8:q['_f']='leitura'
        return I,RC,''
    if k=='i':
        import ieses
        I,_=ieses.uma(f);NA=provas.NA[0];_,RC=ieses.prova('/tmp/pdf.pdf',len(I),NA);return I,RC,''
    import verbena
    I,_=verbena.uma(f);NA=provas.NA[0];_,RC=verbena.prova('/tmp/pdf.pdf',len(I),NA);return I,RC,''
LET=re.compile(r'^\W{0,2}([A-Ea-e])(?:\W{0,2}$|\)|\s|\W\s)')
def letras(tr,PG):
    """letras das alternativas que aparecem no começo das linhas do recorte"""
    V=set()
    for pg,x0,y0,x1,y1 in tr or []:
        for _,l in provas.linhas([w for w in PG[pg-1][1] if x0-1<=(w[0]+w[2])/2<=x1+1 and y0<=(w[1]+w[3])/2<=y1]):
            for w in l:          # alternativas lado a lado também contam
                m=re.fullmatch(r'\(([A-E])\)',w[4])
                if m:V.add(m[1])
            m=LET.match(' '.join(w[4] for w in l));m and V.add(m[1].upper())
    return V
def inteiro(tr,PG,NA):return bool({'ABCDE'[NA-1]}&letras(tr,PG))
def vao(RC,x,so=0):
    """do começo da questão x até o começo da seguinte, para quando o trecho do leitor ficou curto"""
    A,B=(RC[0].get(x) or RC[1].get(x)),(RC[so].get(x+1) or RC[1].get(x+1))
    if not A:return None
    pg,x0,y0,x1,_=A[0];T=[t for v in RC[0].values() for t in v];fim=lambda p:max(t[4] for t in T if t[0]==p);topo=lambda p:min(t[2] for t in T if t[0]==p)
    if not B:return [(pg,x0,y0,x1,fim(pg))]
    p2,u0,v0,u1,_=B[0]
    if p2==pg and abs(u0-x0)<20:return [(pg,x0,y0,x1,v0-2)] if v0-y0>20 else None
    o=[(pg,x0,y0,x1,fim(pg))]
    if v0-topo(p2)>14:o.append((p2,u0,topo(p2),u1,v0-2))
    return o if p2-pg in(0,1) else o[:1]
def le(i,n):
    import shutil,hashlib
    MAO=json.load(open('robo/recorte_mao.json')) if os.path.exists('robo/recorte_mao.json') else {}
    P=json.load(open('robo/conserta_pede.json'));L=fichas();os.makedirs('saida',exist_ok=True);tmax=int(os.environ.get('TMAX') or 6000);R={}
    D=sorted((a for a in P if int(hashlib.sha1(L[a].get('pag','').encode()).hexdigest(),16)%n==i),key=lambda a:(not any(m.startswith(('saiu','buraco','faltam')) for m in P[a].values()),L[a].get('pag','')));print(len(D),'provas para esta máquina')
    lote=int(os.environ.get('LOTE') or 9999);D=D[::max(1,len(D)//lote)][:lote] if lote<9999 else D
    SA=json.load(open('robo/conserta_semalt.json')) if os.path.exists('robo/conserta_semalt.json') else {}
    for a in D:
        if time.time()-T0>tmax:break
        f=L[a];r={};S=[];J=[]
        if 'olhar' in P[a].values():          # raio-x do caderno que não se deixa ler
            try:
                kk=len(provas.R)
                try:provas.le({**f,'tudo':1,'ok':1,**({'just':1} if 'JUSTIF' in f['pdf'].upper() else {})})
                except Exception as e:r['e']=repr(e)[:300]
                C=list(provas.colunas('/tmp/pdf.pdf'));r['olha']=[' // '.join(provas.R[kk:])[:900]]+[f'{i}|{l[0][0]:.0f}|{y:.0f}|'+' '.join(w[4] for w in l)[:46] for i in range(min(5,len(C))) for y,l in C[i]][:230]+['--']+[f'{i}|{l[0][0]:.0f}|{y:.0f}|'+' '.join(w[4] for w in l)[:40] for i in range(len(C)) for y,l in C[i] if re.match(r'\d{1,3}\b|JUSTIF',l[0][4])][:200]
            except Exception as e:r['e']=repr(e)[:300]
            R[a]=r;json.dump(R,open(f'saida/cons-{i}.txt','w'),ensure_ascii=False);continue
        try:
            for pt in f.get('partes') or [None]:
                I,RC,lj=abre(f,pt);ME=any(q.get('o') for q in I);J={q['n']:q for q in I};no={q['n'] for q in json.load(open(f'questoes/{a}.json'))['itens']} if os.path.exists(f'questoes/{a}.json') else set()
                A={int(x):m for x,m in P[a].items() if int(x)}
                if '0' in P[a]:A.update({q:'falta' for q in J if q not in no and q not in A})
                ju=f['_k'] in 'am' and tem_just();PG=provas.palavras('/tmp/pdf.pdf') if ju or ME else None
                if lj:r['limpo']=lj;r['pgs']={x:v for x,v in RC[2].items()}
                pasta=f'saida/img/{a}';NA=provas.NA[0]
                for x,m in A.items():
                    q=J.get(x)
                    if m=='recorte a conferir' and not (ju or any(t[0] in provas.MEIO for t in RC[0].get(x) or [])):r['ok']=r.get('ok',0)+1;continue
                    if m=='fim da linha' and not ju:r['ok']=r.get('ok',0)+1;continue
                    if not q:
                        if not pt:r.setdefault('nao',[]).append(x)
                        continue
                    z={k:v for k,v in q.items() if k in('n','tx','q','o','c','anu','m')};z['tx']=provas.html.unescape(auto.semlixo(z.get('tx') or ''))
                    if ju:
                        t=z['tx'];k=t.rfind('*/');t=t[k+2:].strip(' -–\n') if k>=0 else t;z['tx']='' if auto.JM.search(t) or len(t)<70 and not re.search(r'[.:;,?]',t) else t
                        if z.get('o'):z['o'][-1]=auto.JN.sub('',auto.JE.sub('',auto.JT.sub('',auto.JC.sub('',z['o'][-1])))).strip()
                        z['q']=re.split(r'\s*\bJUSTIFICATIVA',z['q'])[0].strip()
                    T=z['tx'];dep=bool(auto.DETX.search(z['q']) or auto.SEMTX.search(z['q']+' '+T[-300:]));alheio=bool(auto.CITA.search(T)) or bool(re.search(r'Adaptad[oa]\b|\bO Globo\b|Folha de S|\bVeja\b|\bRevista\b',T)) or q.get('m') in LING and len(T)>250 or len(T)>700 and not re.search(r'julgue|situação hipotética',T) or dep and (len(T)<200 or bool(provas.PORT.search(T+' '+z['q']))) or bool(re.search(r'\btexto\s+(?:C[BG]\w*|\d+[A-Z]\d*)',z['q']+T[-300:]))
                    if alheio and (m=='faltam as afirmativas' and SOCMD.match(z['q']) and len(z['q'])<95 or m=='sem o recorte' and z.get('o') and not all(z['o']) and q.get('m') not in LING):alheio=False
                    NV=m=='à mão' or m=='alternativas do recorte' and ME and not ju and x in SA.get(a,[]) and q.get('m') not in LING
                    if NV:alheio=False
                    tr=(RC[1] if alheio or ju and ME and not T else RC[0]).get(x) or []
                    if ju and tr:
                        it=RC[1].get(x) or [];pre=tr[:len(tr)-len(it)];tem=any(CJ.search(' '.join(w[4] for w in l)) for pg,x0,y0,x1,y1 in pre for _,l in provas.linhas([w for w in PG[pg-1][1] if x0-1<=(w[0]+w[2])/2<=x1+1 and y0<=(w[1]+w[3])/2<=y1]))
                        tr=sem_just(it,PG,ME)
                        if tr and pre and not tem:tr=pre+tr
                        elif tr and z['tx']:z['tv']=1          # o comando fica em texto, em cima do recorte
                        if not tr:r.setdefault('just',[]).append(x)
                    d=None
                    w2=([tuple(t) for t in MAO.get(a,{}).get(str(x),[])] if m=='à mão' else []) or vao2(RC,x,PG,a in MEIA) if NV else None          # recorte que saiu cortado: refeito da questão até a seguinte
                    if w2 and (m=='à mão' or f['_k'] in 'am' or inteiro(w2,PG,NA)):tr=w2;r.setdefault('novo',[]).append(x)
                    elif ME and not inteiro(tr,PG,NA):          # o recorte tem de mostrar até a última alternativa
                        v=next((v for v in(vao(RC,x,0),vao(RC,x,1)) if v and inteiro(v,PG,NA)),None) if not alheio and not ju else None
                        if f['_k'] in 'am' and not alheio and not ju:          # letras desenhadas: vale da faixa da questão até a faixa seguinte
                            v=vao2(RC,x,PG) or v
                            if v:r.setdefault('olho',[]).append(x)
                        if v:tr=v;r.setdefault('alt',[]).append(x)
                        else:r.setdefault('semalt',[]).append(x)
                        if (m=='alternativas do recorte' or m=='à mão') and not v:continue
                    elif m=='alternativas do recorte' and x not in SA.get(a,[]):r['ok']=r.get('ok',0)+1;continue
                    if tr:
                        try:d=provas.imagem('/tmp/pdf.pdf',tr,f'{pasta}/{x}.webp')
                        except Exception as e:r['ie']=repr(e)[:120]
                    if d and d[1]<(110 if ME else 13):
                        os.remove(f'{pasta}/{x}.webp');d=None;r.setdefault('vazio',[]).append(x)
                    for so in(0,1):
                        if d or alheio or ju or not vao(RC,x,so):continue          # trecho curto demais: vai da questão até a seguinte
                        try:d=provas.imagem('/tmp/pdf.pdf',vao(RC,x,so),f'{pasta}/{x}.webp');r.setdefault('vao',[]).append(x)
                        except Exception as e:r['ie']=repr(e)[:120]
                        if d and d[1]<(90 if ME else 13):os.remove(f'{pasta}/{x}.webp');d=None
                    if d:z['im']=d
                    if alheio:
                        z['pg']=RC[2].get(x) or 1;z['tx']=auto.ultimo(T)
                    if ju and alheio:z['gj']=1
                    if ME:z['o']=(list(z.get('o') or [])+['']*5)[:NA]
                    if not z['tx']:z.pop('tx')
                    if not d and not z.get('pg'):z['pg']=(RC[2].get(x) or 1)
                    z['k']=1;S.append(z);r['im']=r.get('im',0)+bool(d);r['q']=r.get('q',0)+1
        except Exception as e:r['e']=repr(e)[:760]
        if S:json.dump({'itens':S},open(f'saida/cons_{a}.json','w'),ensure_ascii=False,separators=(',',':'))
        R[a]=r;json.dump(R,open(f'saida/cons-{i}.txt','w'),ensure_ascii=False)
    print(len(R),'provas,',sum(r.get('q',0) for r in R.values()),'questões,',sum(r.get('im',0) for r in R.values()),'com recorte,',sum('e' in r for r in R.values()),'com erro,',round(time.time()-T0),'s')
# ---------------- gravação
def aplica():
    P=json.load(open('robo/conserta_pede.json')) if os.path.exists('robo/conserta_pede.json') else {};R={}
    for f in glob.glob('saida/**/cons-*.txt',recursive=True):R.update(json.load(open(f)))
    N={os.path.basename(f)[5:-5]:{q['n']:q for q in json.load(open(f))['itens']} for f in glob.glob('saida/**/cons_*.json',recursive=True)}
    if not R and not N:return
    MF=json.load(open('robo/conserta_mao.json')) if os.path.exists('robo/conserta_mao.json') else [];MO=json.load(open('robo/recorte_mao.json')) if os.path.exists('robo/recorte_mao.json') else {};MF=sorted({*MF,*(f"{a}#{n}@{MO.get(a,{}).get(n,'v')}" for a in R if not R[a].get('e') for n,m in P.get(a,{}).items() if m=='à mão')});json.dump(MF,open('robo/conserta_mao.json','w'),indent=0)
    LF=set(json.load(open('robo/conserta_linha.json'))) if os.path.exists('robo/conserta_linha.json') else set();LF|={a for a in R if 'fim da linha' in P.get(a,{}).values() and not R[a].get('e')};json.dump(sorted(LF),open('robo/conserta_linha.json','w'),indent=0)
    AP=set(json.load(open('robo/conserta_apara.json'))) if os.path.exists('robo/conserta_apara.json') else set();AP|={a for a in R if 'aparar o recorte' in P.get(a,{}).values() and not R[a].get('e')};json.dump(sorted(AP),open('robo/conserta_apara.json','w'),indent=0)
    FT=json.load(open('robo/conserta_feitas.json')) if os.path.exists('robo/conserta_feitas.json') else {};LI=json.load(open('robo/pdf_limpo.json')) if os.path.exists('robo/pdf_limpo.json') else {};O=[];nv=tr=vt=0
    for a in sorted(set(P)&set(R)|set(N)):
        if 'olhar' in P.get(a,{}).values():continue
        s=f'questoes/{a}.json';J=json.load(open(s)) if os.path.exists(s) else {'itens':[]};E={q['n']:q for q in J['itens']};V={}
        if not os.path.exists(s) or any(m.startswith('saiu') for m in P.get(a,{}).values()):
            try:V={q['n']:q for q in json.loads(urllib.request.urlopen(VELHO%a,timeout=60).read())['itens']}
            except Exception as e:O.append(f'{a} | sem a versão antiga {e!r}')
        if R.get(a,{}).get('limpo'):LI[a]=R[a]['limpo']
        for n,q in E.items():          # caderno trocado pelo limpo: a página do texto muda junto
            if q.get('pg') and R.get(a,{}).get('pgs',{}).get(str(n)):q['pg']=R[a]['pgs'][str(n)]
        for n,z in N.get(a,{}).items():
            b=E.get(n) or V.get(n)
            if b:
                if b.get('c') is not None:
                    if z.get('c') is not None and b['c']!=z['c']:O.append(f"{a} #{n} | gabarito era {b['c']} e a leitura nova deu {z['c']}: ficou o que estava")
                    z['c']=b['c'];z.pop('anu',0)
                for k in('m','s','sr','w','com','des','anu'):
                    if k in b:z[k]=b[k]
                if not z.get('im') and n in E and (E[n].get('im') or not z.get('pg')):continue
            z.setdefault('m','Disciplina em conferência');nv+=n not in E;tr+=n in E;E[n]=z
        for n,m in P.get(a,{}).items():          # não deu para ler de novo: volta como estava, com a página do caderno, e fica na fila
            n=int(n)
            if n and n not in E and n in V:
                z=V[n];z.pop('im',0);z['pg']=z.get('pg') or 1;z['o']=[x or '' for x in z['o']] if z.get('o') else z.get('o')
                if z['o'] is None:z.pop('o')
                E[n]=z;vt+=1;O.append(f'{a} #{n} | voltou em texto, falta o recorte ({m}) {str(R.get(a,{}).get("e",""))[:160]}')
            elif n and n not in E:O.append(f'{a} #{n} | AINDA FALTA ({m}) {str(R.get(a,{}).get("e",""))[:200]}')
            if a in R and m not in('recorte a conferir','alternativas do recorte','aparar o recorte','fim da linha','à mão'):FT[f'{a}#{n}']=FT.get(f'{a}#{n}',0)+1
        if not E:continue
        json.dump({**J,'itens':[E[n] for n in sorted(E)]},open(s,'w'),ensure_ascii=False,separators=(',',':'))
    CF=set(json.load(open('robo/conserta_ok.json'))) if os.path.exists('robo/conserta_ok.json') else set();CF|={a for a,r in R.items() if not r.get('e') and not r.get('olha')};OL={a:r.pop('olha') for a,r in R.items() if r.get('olha')};open('robo/conserta_olha.txt','w').write('\n\n'.join('### '+a+'\n'+'\n'.join(x) for a,x in OL.items())) if OL else 0;json.dump(sorted(CF),open('robo/conserta_ok.json','w'),indent=0)
    AL=set(json.load(open('robo/conserta_alt.json'))) if os.path.exists('robo/conserta_alt.json') else set();AL|={a for a,r in R.items() if not r.get('e') and not r.get('olha')};json.dump(sorted(AL),open('robo/conserta_alt.json','w'),indent=0)
    SA=json.load(open('robo/conserta_semalt.json')) if os.path.exists('robo/conserta_semalt.json') else {}
    for a,r in R.items():
        if r.get('semalt'):SA[a]=r['semalt']
        elif not r.get('e'):SA.pop(a,0)
    json.dump(SA,open('robo/conserta_semalt.json','w'),indent=0)
    json.dump(FT,open('robo/conserta_feitas.json','w'),indent=0);json.dump(LI,open('robo/pdf_limpo.json','w'),indent=0)
    er=[f'{a} | {r["e"]}' for a,r in R.items() if r.get('e')];x=f'{nv} questões voltaram, {tr} trocadas por recorte, {vt} voltaram em texto, {len(er)} provas com erro de leitura, {len(LI)} cadernos limpos';print('conserto:',x)
    open('robo/conserta_feito.txt','w').write(x+'\n'+'\n'.join(O)+'\n\nERROS\n'+'\n'.join(er)+'\n\nRELATO\n'+'\n'.join(f'{a} '+json.dumps({k:v for k,v in r.items() if k!='pgs'},ensure_ascii=False) for a,r in R.items()))
ESPFORA={'f-compesa-acee3#23','f-compesa-acee3#40','f-inea13-e6efa#45','f-inea13-e6efa#51','f-inea13-b4d0b#56','a-correios2011-3d2e0#53','a-abin-17-c2-4#87','a-abin-17-c2-4#88','a-abin-17-c2-4#90','a-abin-17-c2-4#91','a-antt-13-c15#116','a-cbmdfcomplementar-saude2011-c14#119','a-cbmdfcomplementar-saude2011-c14#120','a-seduc-am2011-16516#118','a-funpresp-21-c2#69'}          # fórmula que o texto perde: ficam em imagem
def espacos():
    """texto com os espaços achados na página da banca (robo/espaco_ok.json): entra no lugar da imagem só se nenhuma letra mudou"""
    if not os.path.exists('robo/espaco_ok.json'):return
    nu=lambda q:re.sub(r'\s+','',LS(q));R=[];k=0
    for a,D in json.load(open('robo/espaco_ok.json')).items():
        s=f'questoes/{a}.json'
        if not os.path.exists(s):continue
        J=json.load(open(s));Q={q['n']:q for q in J['itens']};mu=0
        for n,d in D.items():
            q=Q.get(int(n))
            if not q or not q.get('im') or f'{a}#{n}' in ESPFORA or re.search(r'\n\s*[,.;]',LS(d)):continue
            if d.get('pg') and not q.get('pg'):          # página do texto de apoio: a mesma das questões vizinhas
                v=[x['pg'] for x in J['itens'] if x.get('pg') and abs(x['n']-q['n'])<9 and q['n']<=20]
                if v:d={**d,'pg':min(v)}
            z={**q,**{c:d[c] for c in('tx','q','o','pg') if d.get(c)}}
            if nu(z)!=nu(q):R.append(f'{a}#{n} letra diferente');continue
            for c in('im','k','gj','tv'):z.pop(c,None)
            q.clear();q.update(z);mu+=1
            if os.path.exists(f'questoes/img/{a}/{n}.webp'):os.remove(f'questoes/img/{a}/{n}.webp')
        k+=mu
        if mu:json.dump(J,open(s,'w'),ensure_ascii=False,separators=(',',':'))
    print('espaços:',k,'questões voltaram para texto;',R[:20]);open('robo/espaco_feito.txt','w').write(f'{k} voltaram para texto\n'+'\n'.join(R))
def paginas_texto():
    """questão que cita um texto da prova e não traz o texto: leva o número da página do caderno (robo/pagina_ok.json, feito por robo/pagina.py)"""
    if not os.path.exists('robo/pagina_ok.json'):return
    k=0
    for a,D in json.load(open('robo/pagina_ok.json')).items():
        s=f'questoes/{a}.json'
        if not os.path.exists(s):continue
        J=json.load(open(s));mu=0
        for q in J['itens']:
            if str(q['n']) in D and not q.get('pg') and len(q.get('tx') or '')<=420:q['pg']=D[str(q['n'])];mu+=1
        if mu:k+=mu;json.dump(J,open(s,'w'),ensure_ascii=False,separators=(',',':'))
    print('página do texto:',k,'questões')
def acertos():
    """correções conferidas à mão no caderno oficial: robo/acerta.json {prova:{n:{campo:valor ou null}}}; "+o4" completa a alternativa, "=tx78" copia o comando do item 78"""
    if not os.path.exists('robo/acerta.json'):return
    for a,D in json.load(open('robo/acerta.json')).items():
        s=f'questoes/{a}.json'
        if not os.path.exists(s):continue
        J=json.load(open(s));Q={q['n']:q for q in J['itens']}
        for n,d in D.items():
            q=Q.get(int(n))
            if not q:continue
            for k,v in d.items():
                if k[:2]=='+o':
                    i=int(k[2:])
                    if not q['o'][i].endswith(v):q['o'][i]+=v
                elif v is None:
                    q.pop(k,None)
                    if k=='im' and os.path.exists(f'questoes/img/{a}/{n}.webp'):os.remove(f'questoes/img/{a}/{n}.webp')
                elif isinstance(v,str) and v[:3]=='=tx':q['tx']=Q[int(v[3:])]['tx']
                else:q[k]=v
        json.dump(J,open(s,'w'),ensure_ascii=False,separators=(',',':'))
    paginas_texto()
if __name__=='__main__':
    c=sys.argv[1];pede() if c=='pede' else le(int(sys.argv[2]),int(sys.argv[3]))
