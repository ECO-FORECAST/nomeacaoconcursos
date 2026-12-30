"""Robô das provas da FGV. Lê a lista de concursos do site da FGV, casa cada caderno (tipo 1) com o gabarito definitivo do mesmo cargo e tipo,
separa as questões pelo desenho da página (número sozinho na margem, alternativas (A) a (E), título da matéria em letra maior) e entrega a prova inteira.
Uso: fgv.py lista | fgv.py le I N   (a publicação é a do auto.py junta)"""
import sys,re,os,html,json,time,glob,hashlib,difflib,subprocess,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas,auto
from auto import sem
B='https://conhecimento.fgv.br';V='f2';T0=time.time();LISTA='robo/fgv_lista.json'
def pega(u,t=90):
    time.sleep(1.2)
    for i in(1,2,3):
        try:
            with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=':/?&=%#'),headers={'User-Agent':provas.UA}),timeout=t) as r:return r.read()
        except Exception as e:
            if i==3 or getattr(e,'code',0) in(400,403,404):raise
            time.sleep(6*i)
tira=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
NAO=re.compile(r'discursiv|\bpraticas?\b|\bsentenca|\btitulos\b|\boral\b|\bredac|dissertativ|\bpecas?\b|espelho|padrao de resposta|braile|ampliad|\bledor|\bresultados?\b|\bedital\b|\bcomunicado|resposta aos|\brecursos? contra|\bvista\b|justificativ|convoca|cronograma|\baviso\b|\brelacao\b|\blista\b|psicotec|\btaf\b|heteroident|questionario',re.I);lp=lambda x:re.sub(r'[-_%+]+',' ',x)
FORA=re.compile(r'portfolio|certifica|exame|/cfc|enem|vestibular|residencia|reshu|psabdi|fempar|olimpiad|estagi',re.I)
UFN=sorted(auto.UF.values(),key=len,reverse=True)
def orgao(t):
    t=re.sub(r'\s*\|\s*FGV.*$','',t);t=re.sub(r'^.*?(?:Concurso P[úu]blico|Processo Seletivo(?: Simplificado| P[úu]blico)?|Sele[çc][ãa]o P[úu]blica|Concurso)\b','',t,flags=re.I)
    t=re.sub(r'^\W*(?:Unificado )?(?:de Provas e T[íi]tulos )?(?:destinado |para (?:o )?(?:provimento|ingresso|outorga|preenchimento)[^–-]*?\b(?:d[oae]s?|n[oa]) (?=[A-ZÀ-Ý]))?','',t).strip();t=re.sub(r'^(?:para|d[oae]s?|n[oa])\s+(?:[oa]s?\s+)?','',t,flags=re.I);t=re.sub(r'^[oa]s? (?=[A-ZÀ-Ý])','',t)
    t=re.sub(r'\s+[-–]\s+[A-Z]{2,9}$','',t).replace('Prefeitura Municipal de','Prefeitura de').replace('Prefeitura do Município de','Prefeitura de').strip(' -–')
    t=re.split(r'\s+[-–]\s+',t)[0].strip()
    if re.match(r'Outorga|Delega',t):n=next((n for n in UFN if sem(n) in sem(t)),'');t='Tribunal de Justiça de '+n if n else t
    t=re.sub(r'^Juiz Federal Substituto da','Tribunal Regional Federal da',t)
    m=re.search(r'\b(?:Tribunal|Minist[ée]rio P[úu]blico|Secretaria|Prefeitura|C[âa]mara|Assembleia|Pol[íi]cia|Defensoria|Procuradoria|Controladoria|Funda[çc][ãa]o|Universidade|Empresa|Ag[êe]ncia|Receita|Banco|Conselho|Instituto|Corpo de|Companhia|Superintend[êe]ncia|Senado|Departamento|Autarquia|Guarda)\b.*',t)
    t=m[0] if m else t;t=re.sub(r'\s+e (?:a|o|para|da|do) (?=Secretaria|Funda|Instituto).*$','',t);t=re.sub(r'\s*/\s*[A-Z]{2}$','',t)
    t=re.sub(r'^((?:Tribunal|Minist[ée]rio|Defensoria|Pol[íi]cia|Assembleia|Secretaria|Corpo|Departamento)\b.*?) do Estado (?=d[eao] )',r'\1 ',t)
    return t[:1].upper()+t[1:]
CID={}
def cidades():
    try:
        for m in json.loads(pega('https://servicodados.ibge.gov.br/api/v1/localidades/municipios?view=nivelado')):CID.setdefault(sem(m['municipio-nome']),set()).add(auto.UF.get(m['UF-sigla'],''))
    except Exception as e:print('IBGE',e)
def estado(o,ti):
    if not re.search(r'\bPará\b',o):o0=re.sub(r'\bpara\b','',o,flags=re.I)
    else:o0=o
    ti=ti if 'Pará' in ti else re.sub(r'\bpara\b','',ti,flags=re.I)
    x=next((n for n in UFN if re.search(r'\b(?:estado )?d[eoa] '+sem(n)+r'$|\b'+sem(n)+r'\b',sem(o0))),'') if not re.match(r'Prefeitura|C[âa]mara|Secretaria Municipal|Guarda',o) else ''
    if x:return x
    m=re.search(r'[/(-]\s*([A-Z]{2})\b',ti)
    if m and m[1] in auto.UF:return auto.UF[m[1]]
    m=re.search(r'(?:prefeitura|camara municipal|municipio|municipal.*?)\s+d[eoa]s?\s+(?:municipio de\s+)?([a-z\' -]+)$',sem(o));p=m[1].split() if m else []
    for n in range(len(p),0,-1):
        u=CID.get(' '.join(p[:n]))
        if u and len(u)==1:return next(iter(u))
    if m and sem(m[1]) in('sao paulo','rio de janeiro'):return auto.UF['SP' if 'paulo' in m[1] else 'RJ']
    return next((n for n in UFN if re.search(r'\b'+sem(n)+r'\b',sem(ti))),'Nacional')
def carreira(o,c):
    k=sem(c);so=sem(o)
    if re.match(r'ju[ií]z',k) or 'juiz' in k and 'substitut' in k:return 'Magistratura','Judiciária'
    if re.match(r'promotor',k):return 'Ministério Público','Ministério Público'
    if re.match(r'defensor',k):return 'Defensoria Pública','Defensoria'
    if re.search(r'delegado de policia|^delegado',k) and 'notar' not in k and 'regist' not in k:return 'Delegado de Polícia','Policial'
    if re.search(r'notari|registrador|serventia|cartor|provimento|remocao',k+' '+so) and re.search('tribunal|corregedoria|notari',so):return 'Cartórios','Notarial e registral'
    if re.search(r'^procurador',k) and re.search(r'procuradoria|municip|prefeitura|estado',so):return 'Procuradorias estaduais e municipais','Advocacia pública'
    return auto.carreira(o,c,'')
def lista():
    C={};cidades()
    for n in range(0,40):
        t=pega(f'{B}/concursos?page={n}').decode('utf8','ignore');novo=0
        for a,b in re.findall(r'href="((?:https://conhecimento\.fgv\.br)?/concursos?/[^"#?]+)"[^>]*>(.*?)</a>',t,re.S):
            u=urllib.parse.urljoin(B,a).rstrip('/')
            if u.count('/')!=4 or FORA.search(u) or u in C:continue
            C[u]=tira(b);novo+=1
        if n>1 and not novo:break
    print(len(C),'concursos');L=[];S=[];ids=set()
    for u,nome in C.items():
        try:t=pega(u).decode('utf8','ignore')
        except Exception as e:S.append(u+' '+repr(e)[:80]);continue
        ti=tira((re.search(r'<title>(.*?)</title>',t,re.S) or [0,nome])[1]);org=orgao(ti)
        if FORA.search(sem(ti)):S.append('pulado: '+u+' '+ti[:80]);continue
        data='';bloco='';cargo='';niv='';CD=[];GB=[];usa=1
        z=re.sub(r'<time[^>]*datetime="(\d{4}-\d\d-\d\d)[^>]*>.*?</time>',r'\n@@\1\n',t,flags=re.S);z=re.sub(r'\s*\n\s*',' ',z).replace('@@','\n@@');z=re.sub(r'(@@\d{4}-\d\d-\d\d)',r'\1\n',z)
        z=re.sub(r'<(?:/?(?:p|li|ul|ol|h\d|div|tr|td|th|table|tbody|section)\b[^>]*|br\s*/?)>','\n',z,flags=re.I)
        for ln in z.split('\n'):
            m=re.match(r'\s*@@(\d{4}-\d\d-\d\d)',ln)
            if m:data=m[1];bloco=cargo='';usa=1;continue
            tx=tira(ln);AS=re.findall(r'href="([^"]+?\.pdf[^"]*)"[^>]*>(.*?)</a>',ln,re.S|re.I);s=sem(tx)
            if not data:continue
            if not AS:
                if not tx or len(tx)>170:continue
                if re.search(r'^provas?\b|caderno',s):bloco=tx;usa=not NAO.search(s);cargo=''
                elif re.match(r'(?:nivel|ensino) |(?:manha|tarde)$|\d\d/\d\d',s):niv=tx
                else:cargo=tx
                continue
            for a,b in AS:
                b=tira(b);sb=sem(b);a=urllib.parse.urljoin(B,html.unescape(a));sa=lp(sem(urllib.parse.unquote(a.split('/')[-1])))
                if not b:continue
                if 'gabarito' in sb or re.search(r'gabarito',sa) and not re.search('caderno|tipo',sb):
                    if not re.search(r'comunicado|resposta|recurso|julgamento|justific|interposi|edital',sb):GB.append(dict(u=a,t=b,d=data,df=bool(re.search('definitiv|final|pos.?recurso',sb+' '+sa)),pr=bool(re.search('prelimin',sb+' '+sa))))
                    continue
                tp=re.search(r'tipo\W*0?(\d)|\bt(\d)\b|cor\W+branca|branca',sb) or re.search(r'tipo *0?(\d)| t(\d)\b',sa);k=int(tp[1] or tp[2] or 1) if tp and tp.lastindex else 1
                if not usa or NAO.search(sb+' '+bloco if len(sb)<120 else sb) or NAO.search(sa):continue
                nome_c=cargo if re.fullmatch(r'(?:prova )?(?:tipo|cor|caderno)?\W*(?:\d|branca|verde|amarela|azul|unico)?(?:\W+(?:branca|verde|amarela|azul))?\W*',sb) else re.sub(r'\s*[-–(]?\s*tipo\W*\d.*$','',b,flags=re.I)
                if not (re.search(r'tipo|caderno|prova',sa+' '+sb+' '+sem(bloco)) and nome_c):continue
                CD.append((k,re.sub(r'^\W*(?:\w?\d+\s*[-–.:]\s*)','',nome_c).strip(' :-–'),a,data))
        df=[g for g in GB if g['df'] and not NAO.search(sem(g['t']))] or [g for g in GB if not g['pr'] and not NAO.search(sem(g['t'])) and re.match(r'gabarito oficial d',sem(g['t']))]
        if not CD or not df:S.append(f'sem caderno ou sem definitivo: {u} cadernos {len(CD)} gabaritos {[g["t"][:60] for g in GB][:4]}');continue
        uf=estado(org,ti);cod=re.sub(r'[^a-z0-9]+','-',u.split('/')[-1].lower());visto=set()
        for k,c,a,d in CD:
            if k!=1 or a in visto or len(c)<4:continue
            visto.add(a);cg=auto.nomeia(c);ano=int(d[:4] or 0)
            if ano<2010:continue
            car,at=carreira(org,cg);b=f"f-{cod}-{hashlib.sha1(a.encode()).hexdigest()[:5]}"
            f=dict(arq=b,nome=f'FGV, {ano}, {org}, {cg}',banca='FGV',org=org,ano=ano,dt=d,cargo=cg,nivel='',at=at,pag=u,pdf=a,gab=df[0]['u'],gabs=[g['u'] for g in df][:6],car=car,uf=uf)
            f['nivel']=auto.nivel(cg) or ('Superior' if car in('Magistratura','Ministério Público','Defensoria Pública','Delegado de Polícia','Cartórios') else '')
            if not f['nivel']:f.pop('nivel')
            L.append(f)
    L.sort(key=lambda f:hashlib.sha1(f['arq'].encode()).hexdigest());json.dump(L,open(LISTA,'w'),ensure_ascii=False,indent=0);open('robo/fgv_fora.txt','w').write('\n'.join(S));print(len(L),'provas;',len(S),'de fora')
# título da matéria, como a FGV escreve, para o nome usado no site
MAT={'lingua portuguesa':'Língua Portuguesa','portugues':'Língua Portuguesa','lingua inglesa':'Língua Inglesa','ingles':'Língua Inglesa','lingua espanhola':'Língua Espanhola','raciocinio logico':'Raciocínio Lógico','raciocinio logico-matematico':'Raciocínio Lógico','raciocinio logico matematico':'Raciocínio Lógico','matematica':'Matemática','matematica e raciocinio logico':'Raciocínio Lógico','informatica':'Informática','nocoes de informatica':'Informática','informatica basica':'Informática','estatistica':'Estatística','tecnologia da informacao':'Tecnologia da Informação','administracao geral':'Administração Geral e Pública','administracao publica':'Administração Geral e Pública','administracao':'Administração Geral e Pública','administracao geral e publica':'Administração Geral e Pública','gestao publica':'Administração Geral e Pública','contabilidade':'Contabilidade','contabilidade geral':'Contabilidade','contabilidade publica':'Contabilidade','contabilidade avancada':'Contabilidade','contabilidade de custos':'Contabilidade','auditoria':'Auditoria e Controle','auditoria governamental':'Auditoria e Controle','controle externo':'Auditoria e Controle','economia':'Economia','administracao financeira e orcamentaria':'Administração Financeira e Orçamentária','orcamento publico':'Administração Financeira e Orçamentária','direitos humanos':'Direitos Humanos','criminologia':'Criminologia','medicina legal':'Medicina Legal','arquivologia':'Arquivologia','conhecimentos pedagogicos':'Conhecimentos Pedagógicos','legislacao tributaria':'Direito Tributário','direito trabalhista':'Direito do Trabalho','direito individual do trabalho':'Direito do Trabalho','direito coletivo do trabalho':'Direito do Trabalho','direito processual do trabalho':'Direito do Trabalho','direito comercial':'Direito Empresarial','direito da infancia e da juventude':'Direito da Criança e do Adolescente','direito da infancia e juventude':'Direito da Criança e do Adolescente','direito da crianca e do adolescente':'Direito da Criança e do Adolescente','direito processual civil':'Direito Processual Civil','legislacao penal especial':'Legislação Penal Especial','legislacao de transito':'Legislação de Trânsito','politicas publicas':'Políticas Públicas','comunicacao social':'Comunicação Social'}
for n in('Administrativo','Constitucional','Civil','Penal','Processual Penal','Tributário','Previdenciário','Eleitoral','Ambiental','Empresarial','Financeiro','do Consumidor','Urbanístico','do Trabalho'):MAT[sem('direito '+n)]='Direito '+n
MAT['direito do consumidor']='Direito do Consumidor'
titulo=lambda t:MAT.get(re.sub(r'^(?:nocoes|legislacao|elementos) (?:de|do) (?=direito)|^(?:bloco|modulo|parte|prova) [ivx\d]+\W*','',re.sub(r'\s+',' ',sem(t))).strip(' :-–.'),'')
REC={}
def itens(pdf,N,NA):
    """questões do caderno, com a posição de cada uma (para o recorte)"""
    I=[];cur=None;cmd=[];n=0;m='';EV=[];COL=[];uc=None;alt=0;yp=None;fb=0;paginas=provas.palavras(pdf);H=[]
    for W,P in paginas[1:9]:H+=[round(w[3]-w[1],1) for w in P if len(w[4])>3 and 60<w[1]<780]
    H.sort();cor=H[len(H)//2] if H else 9
    for W,P in paginas[1:]:
        P=[w for w in P if 54<(w[1]+w[3])/2<788]
        if not P:continue
        V=[]
        for _,l in provas.linhas(P):
            a=[w[2] for w in l if (w[0]+w[2])/2<W/2];b=[w[0] for w in l if (w[0]+w[2])/2>=W/2]
            if a and b:V.append(min(b)-max(a))
        uma=bool(V) and sorted(V)[len(V)//2]<7
        for c in((0,) if uma else (0,1)):
            C=[w for w in P if uma or ((w[0]+w[2])/2>=W/2)==bool(c)]
            if not C:continue
            col=provas.linhas(C);xs=sorted(l[0][0] for _,l in col);L=xs[len(xs)//12];ci=len(COL);COL.append((C[0][5],L-6,54,(W if c or uma else W/2-2) if c or uma else W/2-2,790));yp=None;fb=51
            for y,l in col:
                x=l[0][0]-L;t=' '.join(w[4] for w in l);h=max(w[3]-w[1] for w in l);y0=min(w[1] for w in l);gap=(y-yp) if yp is not None else 0;yp=y;f0=fb;fb=max(w[3] for w in l)
                if h>cor*1.32 and len(t)<110 and x<120 and not re.match(r'\(?[A-E]\)',t):
                    if n>=N:return I,EV,COL,'fim'
                    if titulo(t):m=titulo(t)
                    elif re.search(r'[A-Za-z]{4}',t) and not re.match(r'(?i)bloco|m[óo]dulo',t):m=''
                    cur=None;cmd=[];uc=None;continue
                if re.fullmatch(r'(?:Quest[ãa]o\s+)?0?\d{1,3}\W?',t,re.I) and int(re.sub(r'\D','',t))==n+1 and x<14 and n<N:
                    n+=1;cur={'n':n,'q':'','o':[],'m':m,'_l':[]};I.append(cur);EV.append(('i',n,ci,y0));cur['_c']=uc if cmd else None;cur['tx']='\n'.join(cmd);cmd=[];alt=0;continue
                a=re.match(r'\(([A-E])\)$',l[0][4]) or re.match(r'\(([A-E])\)',l[0][4])
                if cur is not None and a and a[1]=='ABCDE'[len(cur['o']):][:1] and x<9 and cur['q']:
                    cur['o'].append(re.sub(r'^\([A-E]\)\s*','',t));alt=1
                    if gap>42:cur['_f']='figura'
                    # alternativas curtas na mesma linha
                    while len(cur['o'])<5:
                        k=re.search(r'\s\('+'ABCDE'[len(cur['o'])]+r'\)\s*',cur['o'][-1])
                        if not k:break
                        z=cur['o'].pop();cur['o']+=[z[:k.start()].strip(),z[k.end():].strip()]
                    continue
                if cur is not None:
                    if gap>42 and (cur['q'] or alt):cur['_f']='figura'
                    if not alt:cur['q']+=(' ' if cur['q'] and (gap<cor*1.32 or gap<cor*1.75 and not re.search(r'[.:;?!”"’)]$',cur['q'])) and not re.match(r'(?:[IVX]+\.|[-•–(]|\d\.)',t) else '\n' if cur['q'] else '')+t;continue
                    if x>8 or len(cur['o'])<NA and gap<cor*1.32:cur['o'][-1]=(cur['o'][-1]+' '+t).strip();continue
                    if len(cur['o'])<NA:cur['_f']='leitura';cur['o'][-1]+=' '+t;continue
                    cur=None;cmd=[]
                if not cmd:uc=len(EV);EV.append(('c',0,ci,min(y0,f0+4)))
                cmd.append(t) if not cmd or gap>=cor*1.32 else cmd.__setitem__(-1,cmd[-1]+' '+t)
                r=re.search(r'quest(?:ões|ão)\s+(?:de\s+(?:n[úu]meros?\s+)?)?(\d{1,3})\s*(?:a|à|e|até|,)\s*(?:a\s+)?(\d{1,3})',' '.join(cmd),re.I)
                if r:REC[int(r[1]),int(r[2])]=uc
    return I,EV,COL,''
def prova(pdf,N,NA):
    REC.clear();I,EV,COL,_=itens(pdf,N,NA);T=[]
    for k,e in enumerate(EV):
        f=EV[k+1] if k+1<len(EV) else (0,0,e[2],99999);r=[]
        for c in range(e[2],min(f[2],len(COL)-1)+1):
            pg,xa,ya,xb,yb=COL[c];a=e[3]-3 if c==e[2] else ya;b=min(yb,f[3]-3) if c==f[2] else yb
            if b-a>6:r.append((pg,xa,a,xb,b))
        T.append(r)
    R={};S={};G={};pos={e[1]:k for k,e in enumerate(EV) if e[0]=='i'};dono={}
    for q in I:
        if q['tx']:dono[q['_c']]=q['tx']
    for q in I:
        n=q['n'];c=q.pop('_c')
        for (a,b),u in REC.items():
            if a<=n<=b:c=u;q['tx']=dono.get(u,'') or q['tx']
        pre=T[c] if c is not None and q['tx'] else [];S[n]=T[pos[n]];R[n]=pre+S[n];G[n]=(pre+S[n] or [(1,)])[0][0]
        # texto longo de outro autor dentro do enunciado: separa do comando
        P=[x for x in q['q'].split('\n') if x.strip()]
        if len(q['q'])>650 and auto.CITA.search(q['q']) and len(P)>1:q['tx']=(q['tx']+'\n'+'\n'.join(P[:-1])).strip();q['q']=P[-1]
        q.pop('_l',0)
        if not q['tx']:q.pop('tx')
        if not q['m']:q.pop('m')
    return I,(R,S,G)
def gabs(u,cache={}):
    """[(nome do cargo e tipo, {questão: letra})] do PDF de gabaritos"""
    if u in cache:return cache[u]
    open('/tmp/g.pdf','wb').write(pega(u));t=subprocess.run(['pdftotext','-layout','-enc','UTF-8','/tmp/g.pdf','-'],capture_output=True,text=True).stdout;B_=[];nome=[];num=None
    for l in t.split('\n'):
        w=l.split()
        if len(w)>1 and all(re.fullmatch(r'\d{1,3}',x) for x in w) and [int(x) for x in w]==list(range(int(w[0]),int(w[0])+len(w))):
            num=[int(x) for x in w]
            if num[0]==1:B_.append((nome[-3:],{}));nome=[]
            continue
        if num and w and all(re.fullmatch(r'[A-E]|\*+|X|N|ANULADA',x,re.I) for x in w):
            if len(w)==len(num) and B_:B_[-1][1].update(zip(num,(x.upper() for x in w)))
            num=None;continue
        if len(w)>0 and re.search(r'[A-Za-zÀ-ÿ]{3}|tipo',l,re.I) and not re.search(r'anulad|p[áa]gina|gabarito|\bedital\b|concurso p|aplicad|alterad|retificad|preliminar|definitiv',l,re.I):nome.append(' '.join(w))
    cache[u]=B_;return B_
lim=lambda s:re.sub(r'[^a-z0-9 ]+',' ',re.sub(r'\btipo\W*\d+.*$|\s[-–]\s*\d\s*(?:[-–].*)?$|\b(?:turno|manha|tarde|branca|nivel (?:superior|medio)|prova objetiva)\b|^\W*(?:c[a-z]{2})?\d{2,4}\b|\((?:[^)]*)\)','',sem(s)))
def casa(f,nq=None):
    c=lim(f['cargo']);M=[]
    for gi,u in enumerate(f['gabs']):
        for ls,g in gabs(u):
            jn=[' '.join(ls[-k:]) for k in range(1,len(ls)+1)] or [''];tp=re.search(r'tipo\W*0?(\d)|\s[-–]\s*(\d)\s*(?:[-–]|$)',jn[-1],re.I)
            if tp and (tp[1] or tp[2])!='1' or not g:continue
            sc,nome=0,jn[0]
            for x in jn:
                b=lim(x);A,Z=set(c.split()),set(b.split());v=max(difflib.SequenceMatcher(None,' '.join(c.split()),' '.join(b.split())).ratio(),len(A&Z)/max(1,len(A|Z)))
                if A and len(A)>1 and A<=Z:v=max(v,.86-.02*min(4,len(Z-A)))          # o gabarito traz o cargo inteiro e a página só a especialidade
                if v>sc:sc,nome=v,x
            M.append((sc,-gi,nome,g))
        if M and max(x[0] for x in M)>.93:break
    if not M:return None,'gabarito ilegível'
    M.sort(key=lambda x:(-x[0],-x[1]));t=M[0]
    if t[0]<.8:
        if len(M)==1 and len(gabs(f['gabs'][0]))<=8:return t[3],''
        return None,'cargo não achado no gabarito: '+' // '.join(f'{x[2][:60]} {x[0]:.2f}' for x in M[:3])
    if len(M)>1 and M[1][0]>t[0]-.02 and M[1][1]==t[1] and M[1][3]!=t[3]:return None,'dois gabaritos para o cargo: '+M[0][2][:60]+' // '+M[1][2][:60]
    return t[3],''
def le(i,n):
    L=json.load(open(LISTA));FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};os.makedirs('saida',exist_ok=True);mx=int(os.environ.get('LOTE') or 9999);tmax=int(os.environ.get('TMAX') or 3000);R={}
    # as máquinas dividem por concurso, para abrir cada gabarito uma vez só
    D=sorted((f for f in L if FE.get(f['arq'],{}).get('v')!=V and int(hashlib.sha1(f['pag'].encode()).hexdigest(),16)%n==i),key=lambda f:hashlib.sha1(f['pag'].encode()).hexdigest())
    if mx<9999:D=D[::max(1,len(D)//mx)][:mx]
    print(len(D),'para esta máquina')
    for f in D:
        if time.time()-T0>tmax:break
        r=dict(v=V)
        try:
            g,e=casa(f)
            if not g:r['e']=e
            else:
                N=max(g);NA=5 if any(x=='E' for x in g.values()) else 4;provas.NA[0]=NA
                if sorted(g)!=list(range(1,N+1)):raise ValueError('gabarito com buraco')
                b=pega(f['pdf']);assert b[:5]==b'%PDF-','não é PDF';open('/tmp/pdf.pdf','wb').write(b)
                t=re.sub(r'\s+',' ',subprocess.run(['pdftotext','-enc','UTF-8','/tmp/pdf.pdf','-'],capture_output=True,text=True).stdout)
                if re.search(r'(?:proibid|vedad)[^.]{0,80}reprodu[çc]|reprodu[çc][^.]{0,80}(?:proibid|vedad)',t,re.I):r['e']='a banca proíbe a reprodução';R[f['arq']]=r;continue
                I,cortes=prova('/tmp/pdf.pdf',N,NA)
                if len(I)!=N:r['e']=f'{len(I)} questões de {N}; última: '+(I[-1]['q'][-60:] if I else '')+' || '+' / '.join(' '.join(w[4] for w in l)[:40]+f'<{l[0][0]:.0f},{l[0][3]-l[0][1]:.0f}>' for _,l in (lambda P:provas.linhas(P[min(2,len(P)-1)][1])[:9])(provas.palavras('/tmp/pdf.pdf')))
                else:
                    for q in I:
                        x=g[q['n']]
                        if x in 'ABCDE':q['c']='ABCDE'.index(x)
                        else:q.update(anu=1,c=None)
                        if len(q['o'])!=NA or not all(q['o']) or len(q['q'])<8:q['_f']='leitura'
                    rl=sum(q.get('_f')=='leitura' for q in I)
                    if rl>max(6,N//4):r['e']=f'{rl} questões mal lidas'
                    else:
                        I,k=auto.completa(f,I,cortes);r.update(k,q=len(I));json.dump({'itens':I},open(f"saida/{f['arq']}.json",'w'),ensure_ascii=False,separators=(',',':'))
        except Exception as e:r['e']='ERRO '+repr(e)[:200]
        R[f['arq']]=r;json.dump(R,open(f'saida/rel-f{i}.txt','w'),ensure_ascii=False)
    json.dump(R,open(f'saida/rel-f{i}.txt','w'),ensure_ascii=False);ok=[r for r in R.values() if r.get('q')];print(f"{len(R)} lidas, {len(ok)} aprovadas, {sum(r['q'] for r in ok)} questões, {time.time()-T0:.0f} s")
    for a,r in R.items():
        if r.get('e'):print(a,r['e'][:200])
if __name__=='__main__':
    c=sys.argv[1];lista() if c=='lista' else le(int(sys.argv[2]),int(sys.argv[3]))
