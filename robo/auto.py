"""Robô das provas em série. Monta sozinho a ficha de cada prova do Cebraspe que tem gabarito definitivo, lê com a mesma conferência do provas.py
e só publica a prova em que o caderno e o gabarito batem item por item.  Uso: auto.py lista | auto.py le I N | auto.py junta"""
import json,os,re,sys,time,glob,hashlib,subprocess,unicodedata,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas
API='https://apis.cebraspe.org.br/cebraspe/eventos/';CDN='https://cdn.cebraspe.org.br/concursos/';T0=time.time();VA='2'
def pega(u,t=60):
    for i in(1,2,3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':provas.UA}),timeout=t) as r:return r.read()
        except Exception as e:
            if i==3 or getattr(e,'code',0) in(400,403,404):raise
            time.sleep(5*i)
sem=lambda s:unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
UF={'AC':'Acre','AL':'Alagoas','AP':'Amapá','AM':'Amazonas','BA':'Bahia','CE':'Ceará','DF':'Distrito Federal','ES':'Espírito Santo','GO':'Goiás','MA':'Maranhão','MT':'Mato Grosso','MS':'Mato Grosso do Sul','MG':'Minas Gerais','PA':'Pará','PB':'Paraíba','PR':'Paraná','PE':'Pernambuco','PI':'Piauí','RJ':'Rio de Janeiro','RN':'Rio Grande do Norte','RS':'Rio Grande do Sul','RO':'Rondônia','RR':'Roraima','SC':'Santa Catarina','SP':'São Paulo','SE':'Sergipe','TO':'Tocantins'}
PULA=re.compile(r'ESTAGI|RESID|RMULTI|MULTIPROF|VESTIB|_CF\b|CURSO_DE_FORM|HUB_|PAS_|ENEM|EXAME|ENAM|CERTIF',re.I)
RUIM=re.compile(r'ADAPTAD|AMPLIAD|LEDOR|BRAIL|DISCURSIV|PROVA ORAL|PADR[ÃA]?O|T[ÍI]TULOS|PR[ÁA]TICA|VLIBRAS|LIBRAS|CURSO DE FORMA|SUPERAMP',re.I)
GERAL=re.compile(r'B.{0,3}SICOS|GERAIS|COMPLEMENTAR|L[ÍI]NGUA',re.I)
MIN={'de','da','do','das','dos','e','em','para','a','o','com','ao','à','na','no','nas','nos','por'};SG={'ti','tic','sus','ii','iii','iv','vi','i','v','x'}
def nomeia(s):
    """CARGO 5: ANALISTA JUDICIÁRIO – ÁREA: ADMINISTRATIVA -> Analista Judiciário, Administrativa"""
    s=re.sub(r'\s+',' ',s).strip();s=re.sub(r'^\W*(?:CARGO|EMPREGO|PERFIL|ÊNFASE|ÁREA|ATIVIDADE|DISCIPLINA|FUNÇÃO|OPÇÃO|C[ÓO]DIGO)S?\s*(?:N\.?º?\s*)?[\dA-Z]{0,10}\d\s*[:–—-]?\s*','',s,flags=re.I)
    s=re.sub(r'^\d{4,}\s*[:–-]\s*','',s)
    s=re.sub(r'\s*[–—-]\s*(?=(?:ÁREA|ESPECIALIDADE|APOIO|ESPECIALIZA|SUB[ÁA]REA|PERFIL|OPÇÃO|FORMAÇÃO)\b)',', ',s,flags=re.I);s=re.sub(r'\b(?:ÁREA(?: DE ATIVIDADE| DE ATUAÇÃO)?|ESPECIALIDADE|ESPECIALIZAÇÃO|SUB[ÁA]REA|PERFIL|FORMAÇÃO)\s*:\s*','',s,flags=re.I);s=re.sub(r'\s*[–—]\s*',', ',s);s=re.sub(r'\s+,',',',s).strip(' ,.;:-')
    if s.isupper() or sum(c.isupper() for c in s)>len(s)*.5:s=' '.join(w.upper() if sem(w).strip('(),') in SG else w.lower() if sem(w) in MIN or w.lower() in MIN else (w[0].upper()+w[1:].lower() if w[:1]!='(' else '('+w[1:2].upper()+w[2:].lower()) for w in s.split(' '))
    v=[];[v.append(x) for x in s.split(', ') if x not in v];s=', '.join(v)
    return s[:1].upper()+s[1:140]
AREAS=[(n,re.compile(x)) for n,x in (('Enfermagem','enfermag|enfermeir'),('Odontologia','odonto|dentista|cirurgi[ao]o?-dent'),('Farmácia','farmac'),('Fisioterapia','fisioterap'),('Fonoaudiologia','fonoaudi'),('Nutrição','nutri'),('Psicologia','psicolog'),('Serviço Social','servico social|assistente social'),('Terapia Ocupacional','terap\\w+ ocupac'),('Educação Física','educacao fisica'),('Medicina Veterinária','veterin'),('Medicina','\\bmedic[oai]|medicina|psiquiatr|cardiolog|pediatr|ginecolog|anestes|neurolog|ortoped|radiolog(?!ia tecn)'),
 ('Engenharia Civil','engenh\\w* civil|\\bedifica'),('Engenharia Elétrica','engenh\\w* (?:de )?eletr|eletrotecn|eletricist|engenh\\w* eletro'),('Engenharia Mecânica','engenh\\w* mecan'),('Engenharia Ambiental','engenh\\w* (?:sanit|ambient|florest)'),('Agronomia','agronom|agropec|agricol'),('Engenharia de Segurança do Trabalho','seguranca do trabalho'),('Engenharia Química','engenh\\w* quimic'),('Arquitetura e Urbanismo','arquitet'),
 ('Tecnologia da Informação','tecnologia da informacao|informatica|analista de sistemas\\b(?! de san)|\\bti\\b|\\btic\\b|desenvolv\\w+ de (?:sistemas|software)|banco de dados|ciencia de dados|infraestrutura de ti|redes|computac|suporte (?:em|a|de|tecn)|seguranca da informacao|programad|processamento de dados'),('Contabilidade','contab|contador'),('Economia','economi[as]|economista|ciencias economicas'),('Estatística','estatistic'),('Arquivologia','arquiv'),('Biblioteconomia','bibliotec'),('Museologia','museolog'),('Pedagogia','pedagog'),('Comunicação Social','comunicacao social|jornalis|publicidade|relacoes publicas'),
 ('Biologia','biolog'),('Química','quimic'),('Física','\\bfisic[ao]\\b(?! nuclear)'),('Geologia','geolog'),('Geografia','geograf|cartograf'),('Meteorologia','meteorolog'),('História','histori'),('Matemática','matematic'),('Letras','letras|lingua portuguesa|revis\\w+ de texto'),('Turismo','turism'),('Secretariado','secretari[ao]do|secretario executivo'))]
def area(c):
    c=sem(c);r=[n for n,x in AREAS if re.search(x,c)]
    if 'Medicina' in r and 'Medicina Veterinária' in r:r.remove('Medicina')
    if 'Química' in r and 'Engenharia Química' in r:r.remove('Química')
    return r[0] if len(r)==1 else ''
def carreira(o,c,cod):
    o,k=sem(o+' '+cod.replace('_',' ')),sem(c);adv=re.search(r'advogad|procurador|jurid',k)
    for n,at,x in (('Polícia Penal','Policial',r'penitenc|policia penal|depen|seris|seap'),('Polícia Militar e Bombeiros','Segurança Pública',r'policia militar|bombeiro|\bpm |\bcbm'),('Polícia Rodoviária Federal','Policial',r'rodoviaria federal|\bprf\b'),
      ('Polícia Civil: agente, escrivão e investigador','Policial',r'policia civil|\bpc |pjc|policia cientifica|pericia|politec|\bitep'),('Polícia Federal','Policial',r'policia federal|\bpf\b|\bdpf'),('Defensoria Pública: servidores','Defensoria',r'defensoria|\bdpe\b|\bdpu\b'),('Ministério Público: servidores','Ministério Público',r'ministerio publico|\bmp[eu]?\b|cnmp'),
      ('Tribunais de Contas: auditor e analista','Tribunal de Contas',r'tribunal de contas|tribunal de conta|\btce|\btcu\b|\btc '),('Tribunais: analista e técnico','Tribunal',r'tribunal|\btj|\btr[efti]\d*\b|\bst[jmf]\b|\btse\b|\btst\b|conselho nacional de justica|\bcnj\b|justica'),('Procuradorias: servidores','Advocacia pública',r'procuradoria|\bpg[em]\b|advocacia|\bagu\b'),
      ('Poder Legislativo','Legislativa',r'camara|assembleia|senado|\bal '),('Fiscal','Fiscal',r'fazenda|sefa[zs]?|sefin|receita|economia'),('Controladorias','Controle e Gestão',r'controladoria|\bcgu\b|\bcge\b|secont'),('Agências reguladoras','Agência Reguladora',r'agencia|\banatel|\banvisa|\bana\b|\banac|\bantt|\bantaq|\banp\b|\bans\b|\baneel|\banm\b'),
      ('Bancos e fundos','Bancária',r'banco|\bbndes|\bbdmg|\bbnb|caixa econom|funpresp|previd'),('Educação','Educação',r'educac|seduc|\bsee|professor|universidade|\bfub\b|instituto federal|\bif[a-z]{2}\b|ufs|escola'),('Saúde','Saúde',r'saude|hospital|ebserh|sesa|\bsus\b|\bses\b'),('Conselhos profissionais','Conselho Profissional',r'conselho'),('Prefeituras','Municipal',r'prefeitura|municipi|\bpref')):
        if re.search(x,o):
            if n.startswith('Polícia Civil') and re.search('delegad',k):n='Delegado de Polícia'
            return n,at
    if adv:return 'Advogado de empresas e conselhos','Jurídica'
    return 'Empresas públicas e outros órgãos','Administrativa'
def nivel(c):
    k=sem(c)
    if re.match(r'(?:tecnic[oa]|assistente(?! social)|auxiliar|agente (?:adm|de |pen|com)|escrivao|escrivan|soldado|motorista|operador|cuidador|guarda|recepcion|monitor)',k) and not re.search(r'superior|legislativo|cientific|tecnico[- ]cientif|especializad|agente de policia|escriva|controle externo|judiciari',k):return 'Médio'
    if re.search(r'analista|auditor|especialista|medic|enfermeir|engenheir|arquitet|professor|pesquisador|procurador|advogad|delegad|perit|psicolog|assistente social|nutricion|farmaceut|contador|economista|administrador|bibliotecari|arquivista|gestor|juiz|promotor|defensor|odont|dentista|fisioter|jornalist|estatistic|biolog|quimic[oa]\b|veterin',k):return 'Superior'
    return ''
def lista():
    man=json.load(open('robo/provas_lista.json'));tem={(P.get('gab') or '').split('/')[-1].upper() for p in man for P in p.get('partes') or [p]};nomes={p['pag'].split('/')[-1]:p['org'] for p in man}
    EV=[]
    for f in('encerrado','em-andamento'):
        for b in json.loads(pega(API+'tipo/concursos/fase/'+f)):EV+=[e['eventoURL'] for e in b.get('eventos') or [] if e.get('eventoURL')]
    EV=list(dict.fromkeys(EV));L=[];S=[];ids=set()
    from concurrent.futures import ThreadPoolExecutor
    k=[0]
    def um(c):
        k[0]+=1
        if k[0]%25==1:print(k[0],c,round(time.time()-T0),'s',flush=True)
        try:return c,json.loads(pega(API+urllib.parse.quote(c),30))
        except Exception as e:return c,repr(e)
    with ThreadPoolExecutor(4) as X:JS=dict(X.map(um,[c for c in EV if not PULA.search(c)]))
    print(len(JS),'lidos',round(time.time()-T0),'s',flush=True)
    for c in EV:
        if PULA.search(c):continue
        j=JS.get(c)
        if not isinstance(j,dict):S.append(c+' '+str(j)[:80]);continue
        A=[(x.get('nomeArquivo') or '',re.sub(r'\s+',' ',x.get('descricaoArquivo') or '').strip(),(x.get('dataArquivoObj') or '')[:10]) for x in j.get('arquivosGabarito') or []];A=[a for a in A if a[0].lower().endswith('.pdf') and not RUIM.search(a[1]+' '+a[0])]
        CG={}
        for x in j.get('eventoCargos') or []:
            m=re.search(r'(?:CARGO|EMPREGO|PERFIL|ÊNFASE|ÁREA|ATIVIDADE|DISCIPLINA|OPÇÃO)\s*0*(\d+)',x.get('area') or '',re.I)
            if m:CG[int(m[1])]=nomeia(x['area'])
        org=nomes.get(c) or re.sub(r'\s+',' ',j.get('eventoNomeCompleto') or '').strip();ab=re.sub(r'[_ ]*(?:20)?\d\d$','',(j.get('eventoNomeAbreviado') or c).strip())
        if not org or re.fullmatch(r'[A-Z0-9_ ./-]+',org) and len(org)<22:org=re.sub(r'[_ ]*\d\d$','',(org or ab).replace('_',' ')).strip()
        elif org.isupper():org=nomeia(org)
        m=re.search(r'_([A-Z]{2})(?=_|$)','_'+re.sub(r'_\d\d(?=_|$)','',c));uf=UF.get(m[1],'') if m else ''
        if not uf:uf=next((n for n in sorted(UF.values(),key=len,reverse=True) if re.search(r'\b'+sem(n)+r'\b',sem(org))),'Nacional')
        N={a[0].upper():a for a in A};G=[a for a in A if re.search('DEFINITIVO',a[1]+a[0],re.I)];C=[a for a in A if a not in G and not re.match(r'\W*(?:GABARITO|JUSTIF)',a[1],re.I) and not re.match('gab_|just',a[0],re.I)]
        k0=lambda s:re.sub(r'^MATRIZ_?|^XX?|(?:_COM_?|_? ?COM ?)JUSTIF.*$|_?OK$|_?PAG_?\d+$|\.PDF$|[^A-Z0-9]','',re.sub(r'\.PDF$','',s.upper()));k1=lambda s:re.sub(r'[^a-z0-9]+',' ',re.sub(r'e? *gabaritos? (oficia(l|is) )?preliminar(es)?.*|prova e gabarito definitivo|gabaritos? (oficia(l|is) )?definitivos?|com justificativas?|cadernos? de prova|provas? objetivas?|\(p\d\)','',sem(s))).strip()
        for g,d,dg in G:
            if GERAL.search(d) or re.search(r'_C[BGE]\d?_|_CG\d|_CB\d',g,re.I) or g.upper() in tem:continue
            m=re.match(r'gab_?_?definitivo_?(.+)$',g,re.I);P=[]
            if m:P=[a for a in C if k0(a[0])==k0(m[1])]
            if not P:P=[a for a in C if k1(a[1]) and k1(a[1])==k1(d)]
            if not P and len(G)==1 and len(C)==1:P=C
            if not P and re.search('PROVA E GABARITO DEFINITIVO',d,re.I):P=[(g,d,dg)]
            if not P:S.append('sem par: '+c+' | '+g+' | '+d[:90]);continue
            P.sort(key=lambda a:(bool(re.search('JUSTIF',a[0]+a[1],re.I)),a[2]));p=P[0];n=re.search(r'(?:CARGO|EMPREGO|PERFIL|ÊNFASE|ÁREA|ATIVIDADE|DISCIPLINA)\s*0*(\d+)\s*[:–—-]?\s*(.*)$',d,re.I);o=re.search(r'OPÇÃO\s*(\d+)\s*:\s*(.+)$',d,re.I);cg=''
            if o:cg=nomeia(o[2])
            elif n:cg=CG.get(int(n[1]),'') or (nomeia(n[2]) if len(n[2])>4 else '')
            elif len(CG)==1:cg=next(iter(CG.values()))
            elif re.search(r'ESPEC[ÍI]FICOS\s*[–—-]\s*(.{5,})$',d,re.I):cg=nomeia(re.search(r'ESPEC[ÍI]FICOS\s*[–—-]\s*(.{5,})$',d,re.I)[1])
            if not cg or re.search(r'\bcargos?\b|\d{3}|\?|�',cg,re.I):S.append('sem cargo: '+c+' | '+d[:110]);continue
            ano=int(dg[:4] or 0) or j.get('eventoAno') or 0
            if ano<2014:continue
            a=re.sub(r'[^a-z0-9]+','-',sem(c+'-'+('c'+n[1] if n else 'o'+o[1] if o else hashlib.sha1(d.encode()).hexdigest()[:5]))).strip('-');b=a;i=2
            while b in ids:b=f'{a}-{i}';i+=1
            ids.add(b);car,at=carreira(org,cg,c);u=CDN+c+'/arquivos/'
            f=dict(arq='a-'+b,nome=f'Cebraspe, {ano}, {org}, {cg}',banca='Cebraspe',org=org,ano=ano,dt=dg,cargo=cg,nivel=nivel(cg),form='',at=at,pag='https://www.cebraspe.org.br/concursos/'+c,pdf=u+urllib.parse.quote(p[0]),gab=u+urllib.parse.quote(g),car=car,uf=uf)
            if not f['nivel']:f.pop('nivel')
            f.pop('form');L.append(f)
    # grava a ordem do sorteio fixo, para cada máquina pegar um pouco de tudo
    L.sort(key=lambda f:hashlib.sha1(f['arq'].encode()).hexdigest());json.dump(L,open('robo/auto_lista.json','w'),ensure_ascii=False,indent=0);open('robo/auto_fora.txt','w').write('\n'.join(S));print(len(EV),'concursos;',len(L),'provas;',len(S),'de fora')
# item que depende de figura, fórmula ou texto que não veio inteiro fica de fora
FIG=re.compile(r'\b(?:figuras?|gr[áa]ficos?|imagem|imagens|diagramas?|fotografias?|charge|tirinha|esquema|croqui|mapa|ilustra\w+|desenho|planta baixa|circuito)\b[^.]{0,60}\b(?:a seguir|abaixo|acima|precedentes?|anterior|seguintes?|apresentad\w+|mostrad\w+|ilustrad\w+|exibid\w+)|\b(?:tabela|quadro)\b[^.]{0,50}\b(?:a seguir|abaixo|acima|precedentes?|anterior|seguintes?)|(?:figura|gr[áa]fico|imagem|tabela|quadro|c[óo]digo|script|trecho de c[óo]digo) (?:a seguir|abaixo|acima|precedente|anterior|seguinte)|espa[çc]o livre',re.I)
EST=re.compile(r'[\uE000-\uF8FF\uFFFD\u0000-\u0008]|[∫∑∏√∂∇≡⊂⊃∪∩∀∃⇒⇔↔∧∨¬]|\(cid:|\b\w\s\d\s[+=]\s|[=+×÷<>≤≥]\s*[=+×÷<>≤≥]')
# questão que fala de um texto, figura ou caso que não está junto dela
FIG2=re.compile(r'(?:figuras?|gr[áa]ficos?|tabelas?|quadros?|imagem|imagens|mapa|esquema|diagrama)\s+(?:[IVX]+|\d+)\w*\b|\b(?:precedentes?|seguintes?|apresentad[ao]s?|mostrad[ao]s?|ilustrad[ao]s?|esquematizad[ao]s?|esbo[çc]ad[ao]s?|representad[ao]s?)[^.]{0,25}\b(?:figuras?|gr[áa]ficos?|tabelas?|imagem|imagens|diagramas?|esquema|croqui|mapa|equa[çc][ãa]o|express[ãa]o)\b|\b(?:figuras?|gr[áa]ficos?|imagem|diagramas?|croqui) (?:em quest[ãa]o|em apre[çc]o|do texto|hipot)|(?:equa[çc][ãa]o|express[ãa]o|f[óo]rmula|c[óo]digo|comando|consulta|script)[^.]{0,40}\b(?:a seguir|abaixo|acima|precedente|seguinte)\b',re.I)
SEMTX=re.compile(r'\btextos? (?:precedente|anterior|acima|apresentad|em quest|em apre|CG|CB|[IVX]+\b|\d)|\b(?:n[oa]|d[oa]|ao|pelo) texto\b(?! (?:constitucional|legal|da lei|normativo|da constitui|do art|do projeto|de lei|original|expresso))|\bpar[áa]grafo do texto|\b(?:primeiro|segundo|terceiro|quarto|quinto|sexto|[úu]ltimo) (?:par[áa]grafo|per[íi]odo)\b|\b(?:referid[oa]|mencionad[oa]|descrit[oa]|hipot[ée]tic[oa]|citad[oa]|supracitad[oa]) (?:caso|situa[çc]|paciente|texto|trecho)|\b(?:caso cl[íi]nico|situa[çc][ãa]o hipot[ée]tica|hip[óo]tese|paciente|empresa|servidor) (?:em (?:quest|apre|tela)|referid|mencionad|descrit|apresentad|citad)',re.I)
SOLTA=re.compile(r'^(?:Ainda )?(?:Nessa|Nesse|Nesta|Neste|N[ao] referid[oa]|N[ao] (?:hip[óo]tese|situa[çc][ãa]o|caso) (?:em|apresentad|descrit|referid|mencionad))\b|^Ainda (?:na|no|em|com|[àa]|de acordo|a respeito|acerca|sobre)',re.I)
NO=re.compile(r'\bn\. ?o (?=\d)')
def arruma(q):
    f=lambda t:re.sub(r'(?<=\w) \.(?=\s|$)','.',NO.sub('n.º ',t)) if t else t
    q['q']=f(q['q'])
    if q.get('tx'):q['tx']=f(q['tx'])
    if q.get('o'):q['o']=[f(x) for x in q['o']]
ING=re.compile(r'\b(?:the|and|of|is|are|which|that|with|from|been|their)\b');ESPN=re.compile(r'\b(?:el|los|las|una|pero|también|según|más|está|hay)\b')
def limpa(I):
    fora={}
    for q in I:
        arruma(q);T=q.get('tx') or '';curto=len(T)<(200 if not q.get('o') else 120)
        t=' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]);w=len(t.split()) or 1
        r='figura' if FIG.search(t) or FIG2.search(t) or re.fullmatch(r'(?:Figura|Texto|Quadro|Tabela|Imagem) \w[\w-]*\s*',T) else 'sem o texto' if curto and SEMTX.search(q['q']+' '+T+' '+' '.join(q.get('o') or [])) or not T and SOLTA.search(q['q']) else 'símbolo' if EST.search(t) else 'língua' if len(ING.findall(t))>max(4,w/12) or len(ESPN.findall(t))>max(5,w/10) else 'espaço' if len(re.findall(r'(?:\b\w ){5,}',t)) else 'curto' if len(q['q'])<35 and not q.get('o') else 'texto longo' if len(q.get('tx') or '')>2600 else 'texto de fora' if re.search(r'Internet:|<www|\bIn: |Op\. cit|\(com adapta[çc]|Acesso em:',q.get('tx') or '') else ''
        if r:fora[q['n']]=r
    return [q for q in I if q['n'] not in fora],fora
def le(i,n):
    L=json.load(open('robo/auto_lista.json'));FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};os.makedirs('saida',exist_ok=True);lim=int(os.environ.get('LOTE') or 9999);tmax=int(os.environ.get('TMAX') or 3000);R={};D=[f for f in L if FE.get(f['arq'],{}).get('v')!=VA][i::n][:lim]
    print(len(D),'para esta máquina')
    for f in D:
        if time.time()-T0>tmax:break
        k0=len(provas.R);r=dict(v=VA)
        try:
            p={**f,'pag':f['pag']}
            if 'JUSTIF' in f['pdf'].upper():p['just']=1
            I=provas.le(p)
            if I:
                I,fora=limpa(I);r['fora']=len(fora)
                if len(I)>=8:
                    r['q']=len(I);json.dump({'itens':I},open(f"saida/{f['arq']}.json",'w'),ensure_ascii=False,separators=(',',':'))
                else:r['e']='sobrou pouco: '+str(len(I))
            else:r['e']=' // '.join(provas.R[k0:])[-420:]
        except Exception as e:r['e']='ERRO '+repr(e)[:200]
        R[f['arq']]=r;json.dump(R,open(f'saida/rel-{i}.txt','w'),ensure_ascii=False)
    ok=[r for r in R.values() if r.get('q')];print(f"{len(R)} lidas, {len(ok)} aprovadas, {sum(r['q'] for r in ok)} questões, {time.time()-T0:.0f} s")
LEI=re.compile(r'\b(?:lei|leis|decreto|constitui[çc][ãa]o|constitucional|STF|STJ|TST|s[úu]mula|jurisprud[êe]ncia|c[óo]digo (?:civil|penal|de processo|tribut)|r[ée]u|crime|penal|direito|jur[íi]dic[oa]s?|licita[çc][ãa]o|ato administrativo|tribut[áa]ri[oa]s?|mandado de seguran[çc]a|servidor p[úu]blico)\b',re.I)
def junta():
    import materia,cmd_mat
    L={f['arq']:f for f in json.load(open('robo/auto_lista.json'))};FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};NV={}
    for f in glob.glob('saida/**/rel-*.txt',recursive=True):FE.update(json.load(open(f)))
    for f in glob.glob('saida/**/a-*.json',recursive=True):NV[os.path.basename(f)[:-5]]=json.load(open(f))['itens']
    print(len(NV),'provas novas')
    if NV:
        LIM,M=materia.treina(print)
        for a,I in NV.items():
            ar=area(L[a]['cargo']) if a in L else '';dr=bool(re.search(r'advogad|procurador|jur[íi]dic|direito|delegad|ju[íi]z|promotor|defensor|judici[áa]ria$',L.get(a,{}).get('cargo',''),re.I));TX=[materia.txt(q) for q in I];OU=[materia.outra(t) for t in TX]
            for i,(q,(m,c)) in enumerate(zip(I,M.diz(TX))):
                if q.get('m'):continue
                h=len(LEI.findall(TX[i]));q['m']=cmd_mat.comando(q) or OU[i] or (m if c>=max(LIM,.9) and (h>=2 or dr and h) else '') or cmd_mat.comando(q,True) or (ar if ar and not h else '' if h else 'Conhecimentos específicos') or materia.DUV
            json.dump({'itens':I},open(f'questoes/{a}.json','w'),ensure_ascii=False,separators=(',',':'))
    for a,r in FE.items():
        if not r.get('q') and os.path.exists(f'questoes/{a}.json'):os.remove(f'questoes/{a}.json')
    json.dump(FE,open('robo/auto_feitas.json','w'),ensure_ascii=False,indent=0);provas.indice()
    ok=[r for r in FE.values() if r.get('q')];er={}
    for r in FE.values():
        if r.get('e'):
            k=re.sub(r'\d+','#',re.sub(r".*problemas: \['",'',r['e']))[:60];er[k]=er.get(k,0)+1
    open('robo/auto_rel.txt','w').write(f"{len(L)} na lista, {len(FE)} lidas, {len(ok)} aprovadas, {sum(r['q'] for r in ok)} questões, {sum(r.get('fora',0) for r in FE.values())} itens deixados de fora\n"+'\n'.join(f'{n} {k}' for k,n in sorted(er.items(),key=lambda x:-x[1])[:60])+'\n\n'+'\n'.join(f'{a} | {r["e"][-300:]}' for a,r in list(FE.items()) if r.get('e'))[:200000])
    print(open('robo/auto_rel.txt').read()[:1500])
if __name__=='__main__':
    c=sys.argv[1];lista() if c=='lista' else le(int(sys.argv[2]),int(sys.argv[3])) if c=='le' else junta()
