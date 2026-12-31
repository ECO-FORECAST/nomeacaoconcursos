"""Meu Concurso: o que cada edital cobra. Lê o edital inteiro, acha o conteúdo programático e lista as normas citadas nele
que já estão no site, as disciplinas e a data da prova. Também guarda os concursos com inscrição encerrada e prova por vir.
Saída: programas.json (por id do edital) e a lista "encerrados" dentro de editais.json."""
import re,io,json,os,subprocess,collections,datetime as dt,concurrent.futures as cf
import artigos
from pathlib import Path
RAIZ=Path(__file__).resolve().parent.parent;V=5;sem=artigos.sem
MES='janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro'.split()
DATA=re.compile(r'(?<!\d)(\d{1,2})\s?(?:[/.](\d{1,2})[/.](20\d\d)|o?\s*(?:de\s+)?('+'|'.join(MES)+r')\s+de\s+(20\d\d))(?!\d)')
def data(m):
    try:return dt.date(int(m[3] or m[5]),int(m[2]) if m[2] else MES.index(m[4])+1,int(m[1])).isoformat()
    except ValueError:return ''
NAO=re.compile(r'inscri|local|locais|consulta|gabarito|resultado|recurso|divulga|taxa|isencao|publica|convoca|titulos?\b|convocacao|homolog|curso de formacao|entrega|envio|laudo|lei\b|decreto')
def prova(t,ate):
    """Data da prova objetiva. t já sem acento. Só devolve quando uma data se destaca."""
    C=collections.Counter()
    for m in re.finditer(r'\bprovas?\b(?: escritas?| objetivas?| discursivas?| preambular| de conhecimentos?|,| e)*',t):
        w=t[m.end():m.end()+230];p=0
        for d in DATA.finditer(w):
            x=data(d);meio=w[:d.start()]
            if x and dt.date.fromisoformat(x).weekday()>4 and x>ate and x<(dt.date.fromisoformat(ate)+dt.timedelta(days=420)).isoformat() and not NAO.search(meio[-110:]) and not NAO.search(t[max(0,m.start()-45):m.start()]) and not re.search(r'[;]|\. [a-z]',meio[-90:]):
                C[x]+=3 if 'objetiva' in m[0] or 'objetiva' in meio else 2 if re.search(r'aplicad|realizad|data provavel|prevista',meio) else 1
                break
    if not C:return ''
    (a,n),*r=C.most_common()
    return min([a]+[x for x,k in r if k==n])      # duas datas empatadas: provas em dois fins de semana, vale a primeira
CAB=re.compile(r'conteudos? programaticos?|objetos? de avaliacao|programas? das? (?:provas?|disciplinas?)|programa de provas|conteudo das provas')
def programa(T):
    """Recorte do conteúdo programático: da primeira linha de título, na segunda metade do edital, até o fim."""
    L=T.split('\n');tot=len(T);p=0;K=[]
    for l in L:
        s=sem(l).strip()
        if CAB.search(s) and len(s)<110 and p>tot*.25 and not re.search(r'constante|conforme|estara|previsto|sera\b|serao',s):K.append(p)
        p+=len(l)+1
    return T[K[0]:] if K else ''
FALTA=re.compile(r'\b(lei complementar|lei|decreto-lei|decreto|resolucao|instrucao normativa|portaria|provimento)((?: [a-z/\-]{2,14}){0,3})\s*(?:n\s*\.?\s*o?s?\.?\s*)?(\d{1,3}(?:\.\d{3})+|\d{2,5})\s*(?:/|,? de (?:\d{1,2}o? de [a-z]+ de )?)\s*((?:19|20)\d\d|\d\d)\b')
NM={'lei complementar':'Lei Complementar','lei':'Lei','decreto-lei':'Decreto-lei','decreto':'Decreto','resolucao':'Resolução','instrucao normativa':'Instrução Normativa','portaria':'Portaria','provimento':'Provimento'}
FORA=re.compile(r'candidat|inscri|jurado|desempate|carteira de|porte de arma|isencao d|homologac')      # regra do concurso, não matéria da prova
def analisa(T,B,MAT):
    L,N,EST,ANO,TT=B;P=programa(T);R=dict(v=V,tam=len(P))
    if len(P)<600:return R
    def ler(X):
        r={}
        t=re.sub(r'\s+',' ',sem(X));C=[x for x in artigos.citadas(t,N,EST,2026) if not FORA.search(t[max(0,x[0]-220):x[0]+220])];c=collections.Counter(x[2] for x in C);pos={}
        for a,_,i in C:pos.setdefault(i,a)
        if re.search(r'sumulas? vinculantes?',t):c['sv']+=1;pos.setdefault('sv',9e9)
        if re.search(r'(?:nocoes de )?direito constitucional',t) and 'cf' not in c:c['cf']+=1;pos.setdefault('cf',-1)
        r['leis']=[i for i in sorted(c,key=lambda i:pos[i]) if i in L]
        achou={(a//1) for a,_,_ in C};F=collections.OrderedDict()
        for m in FALTA.finditer(t):
            if m.start() in achou or FORA.search(t[max(0,m.start()-220):m.start()+220]):continue
            n=m[3].replace('.','');a=m[4] if len(m[4])==4 else ('20' if int(m[4])<40 else '19')+m[4]
            if not 1800<int(a)<2028 or m[1] in('lei','decreto') and len(n)<3 and not re.search('munic|estad',m[2]):continue
            esf=' estadual' if 'estad' in m[2] else ' municipal' if 'munic' in m[2] else ''
            F[f"{NM[m[1]]}{esf} {int(n):,}/{a}".replace(',','.')]=1
        r['falta']=list(F)[:40]
        s=t;r['mat']=[x for x in MAT if len(x)>8 and re.search(r'\b'+re.escape(sem(x))+r'\b(?! artificial)',s)]
        return r
    R.update(ler(P));G=cargos(P,T[:max(0,len(T)-len(P))],ler)
    if G:R['cg']=G
    return R
PROF=r'advogad\w+|procurador\w*|analista|assistente|tecnic[oa]|agente|auxiliar|contador\w*|enfermeir\w+|engenheir\w+|medic[oa]|professor\w*|fiscal|auditor\w*|administrador\w*|arquitet[oa]|arquivista|bibliotecari[oa]|biologo|biomedic[oa]|cirurgia\w*|dentista|odontolog[oa]|odontologo|farmaceutic[oa]|fisioterapeuta|fonoaudiolog[oa]|nutricionista|psicolog[oa]|psicopedagog[oa]|pedagog[oa]|assessor\w*|controlador\w*|economista|estatistico|motorista|operador\w*|merendeir\w+|cozinheir\w+|vigia|vigilante|zelador\w*|guarda|delegado|escriva\w*|investigador\w*|perito|papiloscopista|policial|oficial|soldado|defensor\w*|juiz\w*|promotor\w*|secretari[oa]|monitor\w*|cuidador\w*|orientador\w*|supervisor\w*|coordenador\w*|instrutor\w*|designer|jornalista|relacoes publicas|publicitari[oa]|programador\w*|veterinari[oa]|zootecnista|agronomo|topografo|desenhista|eletricista|encanador|pedreiro|mecanico|condutor\w*|recepcionista|telefonista|almoxarife|tesoureir\w+|escriturari[oa]|inspetor\w*|educador\w*|bombeiro|musico|fotografo|museologo|historiador|geologo|geografo|quimico|fisico|sociologo|antropologo|terapeuta|socorrista|gari|coveiro|jardineiro|lavador|servente|especialista|gestor\w*|consultor\w*|atendente|digitador|tradutor|interprete|procurador'
RPROF=re.compile(r'^(?:'+PROF+r')\b')
NIVEL=re.compile(r'(?:ensino|nivel|escolaridade|cargos? de|empregos? de)[^a-z]{0,4}(?:de )?(?:nivel )?(superior|medio|tecnico|fundamental|alfabetizad)')
COMUM=re.compile(r'conhecimentos? (?:basicos?|gerais|comuns?)|comu(?:m|ns) (?:a|para) todos|todos os (?:cargos|empregos)|parte comum|modulo i\b(?!i)|lingua portuguesa|raciocinio logico|^matematica|nocoes de informatica|^informatica')
RUIM=re.compile(r'(?:^|[ -])(?:de|da|do|das|dos|e|em|a|o|para|com|no|na|dos|formacao|especialidade|area|apoio|recursos|quadro)$|fiscal de sala|consultoria|\bgl\b|secretari[ao] (?:municipal|de estado)|oficial eletronico|medica oficial|professores|^tecnica d|^orientador de prova|^coordenador d[eo] (?:prova|local)|fase|etapa|^secretaria (?:de|da|do) |^secretario executivo|^controladoria|^ministerio|^tribunal|\bengenha$|^oficial do estado|diario oficial|^quadro ')
GEN={'tecnico','tecnica','oficial','guarda','agente','analista','assistente','auxiliar','monitor','assessor','especialista','secretario','secretaria','gestor','operador','fisico','coordenador','supervisor','instrutor','analista judiciario','tecnico judiciario','auditoria'}
def arruma_cargo(l):
    """linha de título -> nome do cargo; '' se não é título de cargo"""
    x=re.sub(r'\s+',' ',l).strip();x=re.sub(r'^(?:ANEXO [IVX]+\s*[-–—]?\s*)?(?:\d{1,2}(?:\.\d{1,3})*\.?\)?\s*[-–—.]?\s*|[a-zA-Z]\)\s*|[•▪●-]\s*)?','',x)
    x=re.sub(r'(?i)^(?:conhecimentos? espec[íi]ficos?|conte[úu]do espec[íi]fico)\s*(?:para o|do|para|ao)?\s*(?:cargo|emprego)?s?\s*(?:de)?\s*[-–—:]?\s*','',x)
    x=re.sub(r'(?i)^(?:cargos?|empregos?|fun[çc](?:[ãa]o|[õo]es)|especialidade|perfil|c[óo]digo)\s*(?:n?[º°.]*\s*\d+)?\s*[-–—:]?\s*(?:de\s+)?','',x);x=re.sub(r'^[A-Z]?\d{2,4}\s*[-–—:.]\s*','',x)
    m=re.match(r'([^:.;]{4,95}?)\s*(?:\((?:c[óo]digos?|cargo|c[óo]d)\b[^)]*\))?\s*(?:[:;.]|$)',x,re.I)
    if not m:return ''
    n=re.sub(r'\s*\(?\*+\)?\s*$','',m[1]).strip(' -–—/');ch=[c for c in n if c.isalpha()]
    if not ch or not RPROF.match(sem(n)) or re.search(r'\b(?:deve|devera|sera|sao|foi|para o exercicio|conforme|segundo|entre|quando|que)\b',sem(n)):return ''
    z=sem(n)
    if ch[0].islower() or RUIM.search(z) or n.count('(')!=n.count(')') or z in GEN or sum(bool(RPROF.match(y.strip())) for y in re.split(r',| e ',z))>1:return ''
    alto=sum(c.isupper() for c in ch)/len(ch)
    if alto<.8 and not re.match(r'(?i)\s*(?:\d[\d.]*\s*)?(?:cargo|emprego|fun[çc][ãa]o)\b',l) and len(x)>len(n)+3:return ''
    return n
MINU={'de','da','do','das','dos','e','em','a','o','para','com','no','na','ao','à','às','aos','as','os'}
SIG=re.compile(r'^(?:TI|TIC|SUS|EJA|AEE|ITR|II|III|IV|VI|I|V|PEB|UTI|ESF|PSF|CRAS|CREAS|LIBRAS|SAMU|RH|CLT|MT|GO|IA|ADI|ACE|ACS|SUAS|ABA|AEDES|CAPS|NASF)$')
def bonito(n):
    if sum(c.isupper() for c in n if c.isalpha())<.6*sum(c.isalpha() for c in n):return n
    o=[]
    for w in re.split(r'(\s+|[-/(),])',n):o.append(w if SIG.match(w) else w.lower() if w.lower() in MINU and o else w[:1].upper()+w[1:].lower())
    return ''.join(o)
def cargos(P,antes,ler):
    """Separa o conteúdo programático por cargo: [comum por nível] + [cargo, nível, normas, disciplinas]. Só devolve quando a separação é segura."""
    L=P.split('\n');A=re.sub(r'[^a-z0-9]+',' ',sem(antes));nv='';alvo=('c','');S=collections.OrderedDict();S[alvo]=[];i=0
    while i<len(L):
        l=L[i];s=sem(l).strip();n=arruma_cargo(l[:170])
        if not n and len(l.strip())<140 and i+1<len(L):          # nome do cargo quebrado em duas linhas
            k=arruma_cargo(l.strip()+' '+L[i+1].strip()) if re.match(r'^\W*(?:\d[\d.]*\s*)?[A-ZÀ-Ý][A-ZÀ-Ý ,/()-]+$',l.strip()) and re.match(r'^[A-ZÀ-Ý ,/()-]{3,}[:.]?$',L[i+1].strip()) else ''
            if k and re.sub(r'[^a-z0-9]+',' ',sem(k)).strip() in A:n=k;i+=1
        q=re.sub(r'[^a-z0-9]+',' ',sem(n)).strip() if n else ''
        if n and q in A and not (alvo[0]=='g' and sem(alvo[1])==sem(n)):
            alvo=('g',bonito(n));S.setdefault(alvo,[nv]);S[alvo].append(l);i+=1;continue
        t=len(s)<150 and sum(c.isupper() for c in l if c.isalpha())>=.7*max(1,sum(c.isalpha() for c in l))
        m=NIVEL.search(s) if t else None
        if m:nv={'superior':'s','medio':'m','tecnico':'m'}.get(m[1],'f');alvo=('c',nv);S.setdefault(alvo,[])
        elif t and COMUM.search(s) and len(s)<90 and 'especific' not in s:alvo=('c',nv);S.setdefault(alvo,[])
        S[alvo].append(l);i+=1
    G=[(k[1],v[0],'\n'.join(v[1:])) for k,v in S.items() if k[0]=='g'];C={k[1]:'\n'.join(v) for k,v in S.items() if k[0]=='c'}
    G=[g for g in G if len(g[2])>170];tam=sum(len(g[2]) for g in G)
    if len(G)<2 or tam<.3*len(P) or max(len(g[2]) for g in G)>.75*len(P):return None
    O=dict(c={n:ler(t) for n,t in C.items() if len(t)>80},g=[])
    for n,v,t in G:r=ler(t);O['g'].append([n,v,r['leis'],r['mat'],r['falta']])
    return O
def fon(x):return x.get('txt') or x.get('ed') or ''      # txt: documentos conferidos à mão, separados por "|"
def ganzaroli(n,pega):
    """O edital da Ganzaroli só sai pelo botão da página (formulário), sem endereço próprio."""
    import requests
    from bs4 import BeautifulSoup
    u=f'https://app.ganzaroliassessoria.com.br/concurso_detalhes.aspx?conid={n}';s=requests.Session();s.headers['User-Agent']=UA
    d=BeautifulSoup(s.get(u,timeout=60).text,'html.parser')
    a=[x for x in d.select('a[href*=libDownloads]') if re.search('abertura',sem(x.get_text())) and not re.search('impugna|retifica itens',sem(x.get_text()))][-1]
    f={i['name']:i.get('value','') for i in d.select('input[type=hidden]') if i.get('name')};f['__EVENTTARGET']=re.search(r"__doPostBack\('([^']+)'",a['href'])[1];f['__EVENTARGUMENT']=''
    return s.post(u,data=f,timeout=120)
UA='Mozilla/5.0 (compatible; NomeacaoConcursos/1.0; leitura de editais publicos)'
def baixa(u,pega):
    if '|' in u:return '\n'.join(baixa(x,pega) for x in u.split('|'))
    r=ganzaroli(u[3:],pega) if u.startswith('gz:') else pega(u);b=r.content
    if b[:4]!=b'%PDF':
        from bs4 import BeautifulSoup
        d=BeautifulSoup(r.text,'html.parser');e=d.select_one('.texto-dou') or d.body or d
        return e.get_text('\n')
    from pypdf import PdfReader
    return '\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(b)).pages[:260])
def passados(chave):
    """Editais que já estiveram no site e venceram: vêm do histórico do repositório."""
    O={}
    try:
        if os.path.exists(RAIZ/'.git/shallow'):subprocess.run(['git','fetch','--unshallow','-q'],cwd=RAIZ,timeout=240)
        H=subprocess.run(['git','log','--format=%H','--','editais.json'],cwd=RAIZ,capture_output=True,text=True).stdout.split()
        for h in H[:400]:
            try:J=json.loads(subprocess.run(['git','show',h+':editais.json'],cwd=RAIZ,capture_output=True,text=True).stdout)
            except Exception:continue
            for x in J.get('itens',[]):O.setdefault(chave(x),x)
    except Exception as e:print('histórico:',repr(e)[:150])
    return O
def gera(ENC,pega,chave,ident,hoje,rel):
    m=RAIZ/'robo'/'manual_enc.json'                      # inscrições encerradas, conferidas à mão na página da banca
    if m.exists():ENC=ENC+[x for x in json.loads(m.read_text()) if x['prova']>=hoje]
    f=RAIZ/'editais.json';E=json.loads(f.read_text());c=RAIZ/'robo'/'programas_lidos.json';K=json.loads(c.read_text()) if c.exists() else {}
    vivos={chave(x) for x in E['itens']};lim=(dt.date.fromisoformat(hoje)-dt.timedelta(days=60)).isoformat();velhos={chave(x):x for x in E.get('encerrados',[])}
    if '_hist' not in K:
        for k,x in passados(chave).items():velhos.setdefault(k,x)
    K['_hist']=dict(v=V)
    M={}
    for x in list(velhos.values())+ENC:
        if chave(x) in vivos or x.get('ate','')>=hoje or not x.get('ate') or x['ate']<(dt.date.fromisoformat(hoje)-dt.timedelta(days=300)).isoformat():continue
        if x['banca']=='MB Gestão Pública' and not x['pag'].endswith('/120') or re.search(r'E CURSOS|PÚBLICOS|Inscrições|\d\d:\d\d',x['org']):continue      # leituras antigas erradas
        a=M.get(chave(x),{});M[chave(x)]={**a,**{k:v for k,v in x.items() if v not in('',None,0)}}
    for x in M.values():x['org']=re.sub(r'\s*(?:/\s*[A-Za-z]{2}|,?\s*\([A-Za-z]{2}\),?|,|- Prefeitura)$','',x['org'])
    B=artigos.carrega()
    try:MAT=[m for m in json.load(open(RAIZ/'questoes'/'resumo.json'))['m'] if 'conferência' not in m]
    except Exception:MAT=[]
    U={fon(x) for x in E['itens']+list(M.values()) if fon(x)}
    U=[u for u in U if K.get(u,{}).get('v')!=V or K[u].get('nl')!=len(B[0])]
    def um(u):
        try:return u,baixa(u,pega),''
        except Exception as e:return u,'',repr(e)[:100]
    with cf.ThreadPoolExecutor(6) as ex:
        for u,T,er in ex.map(um,U[:260]):
            if er or len(T)<800:rel.append(f'PROGRAMA sem texto: {u} {er}');K[u]=dict(v=V,nl=len(B[0]),em=hoje);continue
            try:R=analisa(T,B,MAT)
            except Exception as e:rel.append(f'PROGRAMA erro: {u} {e!r}'[:200]);continue
            at=max((x['ate'] for x in E['itens']+list(M.values()) if fon(x)==u),default=hoje);R['prova']=prova(re.sub(r'\s+',' ',sem(T)),at);R['nl']=len(B[0]);R['em']=hoje;K[u]=R
    P={};ids={x['id'] for x in E['itens']}
    def poe(x):
        R=K.get(fon(x),{})
        if x.get('prova_m'):rel.append(f"MANUAL {x['org']} prova {x['prova']} edital {R.get('prova') or '?'}{'' if R.get('prova')==x['prova'] else ' CONFERIR'}")
        if not x.get('prova_m'):
            x.pop('prova',0)
            if R.get('prova') and R['prova']>x['ate']:x['prova']=R['prova']
        x.pop('np',0)
        if R.get('leis') and len(R['leis'])>=2:
            x['np']=len(R['leis']);P[x['id']]={k:R[k] for k in('leis','falta','mat','cg') if R.get(k)}
    for x in E['itens']:poe(x)
    S=[]
    for x in M.values():
        x['id']=ident(x['org'],x['uf'],x['banca'],ids);poe(x)
        if x.get('prova','')>=hoje or not x.get('prova') and x['ate']>=lim:x.pop('desde',0);S.append(x)
        else:rel.append(f"ENC fora: {x['uf']} {x['org']} inscr. até {x['ate']} prova {x.get('prova','?')}")
    us={fon(x) for x in E['itens']+S}
    for x in E['itens']+S:x.pop('txt',0)
    S.sort(key=lambda x:(x.get('prova') or '9',x['org']));E['encerrados']=S
    f.write_text(json.dumps(E,ensure_ascii=False,indent=1));(RAIZ/'programas.json').write_text(json.dumps(P,ensure_ascii=False,separators=(',',':')))
    subprocess.run(['git','add','programas.json'],cwd=RAIZ)      # o fluxo só junta editais.json e robo
    c.write_text(json.dumps({u:v for u,v in K.items() if u in us or u=='_hist'},ensure_ascii=False,indent=0))
    rel.insert(0,f"{len(E['itens'])} no prazo ({sum('np' in x for x in E['itens'])} com programa, {sum('prova' in x for x in E['itens'])} com data da prova); {len(S)} encerrados com prova por vir ({sum('np' in x for x in S)} com programa)")
    for x in S:rel.append(f"ENC {x['uf']} | {x['org']} | {x.get('cargos','')} | {x['banca']} | até {x['ate']} | prova {x.get('prova','?')} | {x.get('np',0)} normas | {x['pag']}")
    for x in E['itens']:rel.append(f"ABE {x['uf']} | {x['org']} | {x['banca']} | até {x['ate']} | prova {x.get('prova','?')} | {x.get('np',0)} normas {' '.join(P.get(x['id'],{}).get('leis',[])[:14])} | falta {len(P.get(x['id'],{}).get('falta',[]))} | {(K.get(fon(x),{}) or {}).get('tam','-')} | CARGOS {'; '.join(f'{g[0]} [{g[1]}] {len(g[2])}n {len(g[3])}d' for g in (P.get(x['id'],{}).get('cg') or {}).get('g',[])) or 'não separou'}")
    (RAIZ/'robo'/'programa.txt').write_text('\n'.join(rel));print(rel[0])
