"""Robô das provas em série. Monta sozinho a ficha de cada prova do Cebraspe que tem gabarito definitivo, lê com a mesma conferência do provas.py
e só publica a prova em que o caderno e o gabarito batem item por item.  Uso: auto.py lista | auto.py le I N | auto.py junta"""
import json,os,re,sys,time,glob,hashlib,shutil,subprocess,unicodedata,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas
API='https://apis.cebraspe.org.br/cebraspe/eventos/';CDN='https://cdn.cebraspe.org.br/concursos/';T0=time.time();VA='6'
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
    if 'NOTARIO' in cod.upper():return 'Cartórios','Notarial e registral'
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
certo8=lambda s:(lambda b:b if b else s)(next((x for x in [_u8(s)] if x),''))
def _u8(s):
    try:return s.encode('latin-1').decode('utf-8')
    except Exception:return ''
CARGO_EV=(('AGENTE','Agente'),('ESCRIVAO','Escrivão'),('PAPILOSCOP','Papiloscopista'),('PERITO','Perito'),('DELEGADO','Delegado de Polícia'),('PROMOTOR','Promotor de Justiça'),('DEFENSOR','Defensor Público'),('PROCURADOR','Procurador'),('PGBC','Procurador'),('PGF','Procurador Federal'),('DIPLOMACIA','Diplomata'),('SOLDADO','Soldado'),('INSPETOR','Inspetor'),('NOTARIOS','Notários e registradores'),('JUIZ','Juiz Substituto'),('_ADV','Advogado'),('AUDITOR','Auditor'))
from concurrent.futures import ThreadPoolExecutor
def antigos(ja):
    """acervo do Cebraspe com os concursos de 2010 a 2018, que não estão na lista nova: devolve o mesmo formato da lista nova"""
    from html import unescape as U
    b=pega('https://cdn.cebraspe.org.br/concursos/_antigos/',90).decode('latin-1');J={};L=[]
    for h,x in re.findall(r'<a[^>]+href="\.\./([^"/]+)/?"[^>]*>(.*?)</a>',b,re.S|re.I):
        x=re.sub(r'\s+',' ',U(re.sub('<[^>]+>',' ',x))).strip();m=re.search(r'(20(?:0\d|1\d))(?!\d)',h) or re.search(r'_(\d\d)(?=_|$)',h);a=int(m[1]) if m else 0;a+=2000 if 0<a<100 else 0
        if 2010<=a<=2018 and h.upper() not in ja and not PULA.search(h) and not re.search('bolsa|proficien|semecaf|estagi|revalid',h,re.I):ja.add(h.upper());L.append((h,a))
    print(len(L),'concursos do acervo antigo',flush=True)
    def um(z):
        h,a=z
        for i in(1,2):
            lento=0
            for f in('/','/default.asp','/index.asp'):
                try:
                    with urllib.request.urlopen(urllib.request.Request(CDN+urllib.parse.quote(h)+f,headers={'User-Agent':provas.UA}),timeout=25) as r:r=r.read().decode('latin-1')
                    if 'arquivos/' in r:return h,a,r
                except urllib.error.HTTPError:pass          # página que não existe mais ou quebrada no servidor deles
                except Exception:lento=1
            if not lento:break
            time.sleep(4)
        return h,a,''
    with ThreadPoolExecutor(3) as X:
        for h,a,r in X.map(um,L):
            if not r:J[h]='acervo: a página não abriu';continue
            A=[dict(nomeArquivo=urllib.parse.unquote(U(u)).strip(),descricaoArquivo=certo8(re.sub(r'\s+',' ',U(re.sub('<[^>]+>',' ',x))).strip())) for u,x in re.findall(r'href="(?:\./)?arquivos/([^"]+)"[^>]*>(.*?)</a>',r,re.S|re.I)]
            A=[x for x in A if not re.search(r'tipo\s+(?:II|III|IV|V|[2-9])\b|curso de forma',x['descricaoArquivo'],re.I) and not re.match(r'(?:edital|comunicado|rela[çc]|resultado|demanda|justific|capa|formul)',x['descricaoArquivo'],re.I)]
            t=re.sub(r'\s+',' ',U(re.sub('<[^>]+>',' ',re.sub(r'(?s)<(script|style).*?</\1>',' ',r))));t=t.split('Ajuda',1)[-1];o=certo8(t[:400]);m=re.match(r'\W*((?:[A-ZÀ-Ý0-9ª.º/()–-]+\s+){2,16})',o)
            o=re.split(r'\s(?:CONCURSO|PROCESSO SELETIVO|SELE[ÇC][ÃA]O|EDITAL)\b',(m[1] if m else '').strip())[0];v=o.split()
            k=next((k for k in range(3,len(v)-1) if v[k:k+2]==v[:2]),0)          # o nome vem repetido no título
            if k:v=v[:k]
            while v and re.fullmatch(r'[-–A-Z]{1,2}',v[-1]) and v[-1] not in('II',):v=v[:-1]
            J[h]=dict(eventoNomeCompleto=' '.join(v).strip(' –-'),eventoNomeAbreviado=h,eventoAno=a,arquivosGabarito=A,eventoCargos=[],antigo=1)
    return J
RELE={'a-pc-df-24-adm-c17':1,'a-sesa-es-13-c70':1,'a-tj-ro-2012-c15':1,'a-tj-ro-2012-c14':1,'a-tre-ms-12-c2-2':2}          # provas a ler de novo com o leitor de colunas corrigido (subir o número repete)
def refaz(FE):
    """leitura que falhou com a regra antiga: tenta outra vez com a segunda leitura"""
    for a in RELE:
        if a in FE and FE[a].get('rl')!=RELE[a]:FE[a]['v']='0'
    for a,r in FE.items():
        if a[:2]=='a-' and r.get('s')!=2 and (r.get('aviso') or not r.get('q')) and a not in EXC and not re.search(r'sem o nome do cargo|PRO[ÍI]BE',str(r.get('e',''))+str(r.get('aviso',''))):r['v']='0'
    return FE
def guarda(arqv,L):
    """prova que já entrou no site nunca sai da lista, mesmo que a página da banca falhe num dia"""
    if not os.path.exists(arqv):return L
    ja={f['arq'] for f in L};pd={f.get('pdf') for f in L};V=[f for f in json.load(open(arqv)) if f['arq'] not in ja and f.get('pdf') not in pd and os.path.exists(f"questoes/{f['arq']}.json")]
    print(len(V),'provas guardadas da lista anterior');return L+V
def recupera():
    """provas com número fixo e arquivo no site, mas fora das listas: a ficha volta do histórico"""
    if not os.path.exists('questoes/numeros.json'):return
    A={a:json.load(open(a)) for a in('robo/auto_lista.json','robo/fgv_lista.json','robo/verbena_lista.json','robo/ieses_lista.json') if os.path.exists(a)};tem={f['arq'] for l in A.values() for f in l}|{f['arq'] for f in json.load(open('robo/provas_lista.json'))}
    F=[a for a in json.load(open('questoes/numeros.json')) if a!='_' and a not in tem and os.path.exists(f'questoes/{a}.json')]
    if not F:return
    for sha in('e9f9423bf8e0e897ef1dbb41855bbe80fd98feb7','34d4584b456a8836d1c0d075773e314cce5c2876'):
        try:
            for f in json.loads(pega(f'https://raw.githubusercontent.com/ECO-FORECAST/nomeacaoconcursos/{sha}/robo/fgv_lista.json')):
                if f['arq'] in F:A['robo/fgv_lista.json'].append(f);F.remove(f['arq'])
        except Exception as e:print('recupera',repr(e)[:200])
    json.dump(A['robo/fgv_lista.json'],open('robo/fgv_lista.json','w'),ensure_ascii=False,indent=0);print('sem ficha:',F)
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
    try:AN=antigos({c.upper() for c in EV});JS.update(AN);EV+=list(AN)
    except Exception as e:S.append('acervo antigo: '+repr(e)[:200])
    print(len(JS),'lidos',round(time.time()-T0),'s',flush=True)
    for c in EV:
        if PULA.search(c):continue
        j=JS.get(c)
        if not isinstance(j,dict):S.append(c+' '+str(j)[:80]);continue
        A=[((x.get('nomeArquivo') or '').strip(),re.sub(r'\s+',' ',x.get('descricaoArquivo') or '').strip(),(x.get('dataArquivoObj') or '')[:10]) for x in j.get('arquivosGabarito') or []];A=[a for a in A if a[0].lower().endswith('.pdf') and not RUIM.search(a[1]+' '+a[0])]
        CG={}
        for x in j.get('eventoCargos') or []:
            m=re.search(r'(?:CARGO|EMPREGO|PERFIL|ÊNFASE|ÁREA|ATIVIDADE|DISCIPLINA|OPÇÃO)\s*0*(\d+)',x.get('area') or '',re.I)
            if m:CG[int(m[1])]=nomeia(x['area'])
        org=nomes.get(c) or re.sub(r'\s+',' ',j.get('eventoNomeCompleto') or '').strip();ab=re.sub(r'[_ ]*(?:20)?\d\d$','',(j.get('eventoNomeAbreviado') or c).strip())
        if not org or re.fullmatch(r'[A-Z0-9_ ./-]+',org) and len(org)<22:org=re.sub(r'[_ ]*\d\d$','',(org or ab).replace('_',' ')).strip()
        elif org.isupper():org=nomeia(org)
        m=re.search(r'_([A-Z]{2})(?=_|$)','_'+re.sub(r'_\d\d(?=_|$)|20\d\d$','',c));uf=UF.get(m[1],'') if m else ''
        if not uf:uf=next((n for n in sorted(UF.values(),key=len,reverse=True) if re.search(r'\b'+sem(n)+r'\b',sem(org))),'Nacional')
        N={a[0].upper():a for a in A};G=[a for a in A if re.search('DEFINITIVO',a[1]+a[0],re.I)];C=[a for a in A if a not in G and not re.match(r'\W*(?:GABARITO|JUSTIF)',a[1],re.I) and not re.match('gab_|just',a[0],re.I)]
        k0=lambda s:re.sub(r'^\d{1,3}\.(?=GAB)|MATRIZ|BONECA|^XX?|(?:_COM_?|_? ?COM ?)JUSTIF.*$|_?OK$|_?PAG_?\d+$|\.PDF$|[^A-Z0-9]','',re.sub(r'\.PDF$','',s.upper()));k1=lambda s:re.sub(r'[^a-z0-9]+',' ',re.sub(r'e? *gabaritos? (oficia(l|is) )?preliminar(es)?.*|prova e gabarito definitivo|gabaritos? (oficia(l|is) )?definitivos?|com justificativas?|cadernos? de prova|provas? objetivas?|\(p\d\)','',sem(s))).strip()
        for g,d,dg in G:
            if g.upper() in tem:continue
            ge=GERAL.search(d) or re.search(r'_C[BGE]\d?_|_CG\d|_CB\d',g,re.I)
            m=re.match(r'(?:\d{1,3}\.)?gab_?_?definitivo_?(.+)$',g,re.I);P=[]
            if m:P=[a for a in C if k0(a[0])==k0(m[1])]
            if not P:P=[a for a in C if k1(a[1]) and k1(a[1])==k1(d)]
            if not P and len(G)==1 and len(C)==1:P=C
            if not P and re.search('PROVA E GABARITO DEFINITIVO',d,re.I):P=[(g,d,dg)]
            if not P and not ge and (y:=re.search(r'\bCARGO\s*0*(\d+)\b',d,re.I)):          # o caderno tem outro nome, mas é o único daquele cargo
                P=[a for a in C if re.search(rf'\bCARGO\s*0*{y[1]}\b',a[1],re.I) and re.search('objetiva',a[1],re.I) and not re.search('forma[çc]',a[1],re.I)];P=P if len(P)==1 else []
            if not P:S.append('sem par: '+c+' | '+g+' | '+d[:90]);continue
            P.sort(key=lambda a:(bool(re.search('JUSTIF',a[0]+a[1],re.I)),a[2]));p=P[0];n=re.search(r'(?:CARGO|EMPREGO|PERFIL|ÊNFASE|ÁREA|ATIVIDADE|DISCIPLINA)\s*0*(\d+)\s*[:–—-]?\s*(.*)$',d,re.I);o=re.search(r'OPÇÃO\s*(\d+)\s*:\s*(.+)$',d,re.I);cg=''
            if ge:m=re.search(r'CARGOS?\s*:?\s*(\d[\d ,AEeaà]*\d)',d);cg='Conhecimentos básicos'+(', cargos '+re.sub(r'\s+',' ',m[1].lower()).strip() if m else '')
            elif o:cg=nomeia(o[2])
            elif n:cg=CG.get(int(n[1]),'') or (nomeia(n[2]) if len(n[2])>4 else '')
            elif len(CG)==1:cg=next(iter(CG.values()))
            elif re.search(r'ESPEC[ÍI]FICOS\s*[–—-]\s*(.{5,})$',d,re.I):cg=nomeia(re.search(r'ESPEC[ÍI]FICOS\s*[–—-]\s*(.{5,})$',d,re.I)[1])
            if 'NOTARIO' in c.upper():cg='Notários e registradores'+(' (remoção)' if re.search('REMO[ÇC]',d,re.I) or 'REM' in g.upper().split('DEFINITIVO')[-1] else ' (provimento)' if re.search('PROVIMENTO',d,re.I) or 'PROV' in g.upper() else '')
            if not cg and n and (y:=re.search(rf'CARGO\s*0*{n[1]}\s*[:–—-]\s*(.{{5,}})$',p[1],re.I)):cg=nomeia(re.sub(r'\s*[-–]\s*tipo\s.*$','',y[1],flags=re.I))
            if not cg and j.get('antigo'):
                x=re.sub(r'^\W*(?:gabaritos?|provas?|caderno)\W*(?:oficia\w+ )?definitivos?\W*|\btipo\s+I\b\W*|\s*[-–]\s*\d\d horas\b.*$|\s+e\s+Professor\b.*$|\bP\s?\d\b\W*','',d,flags=re.I).strip(' -–:');cg=nomeia(x) if len(x)>4 and not re.search('objetiva|quest',x,re.I) else next((n for k,n in CARGO_EV if k in c.upper()),'')
            ler=0
            if j.get('antigo'):
                cg=re.sub(r'\s*[-–,]?\s*\btipo\s+(?:\d+|I)\b\W*$','',cg,flags=re.I).strip(' -–,')
                if not cg or re.match(r'gabarito|prova\b|P\s?\d',cg,re.I):cg=next((n for k,n in CARGO_EV if k in c.upper()),'')
                if not cg:cg='Cargo a ler';ler=1
            if not ge and not ler and (not cg or re.search(r'\bcargos?\b|\d{3}|\?|�',cg,re.I)):cg='Cargo a ler';ler=1          # o nome sai da capa do caderno
            if not cg:S.append('sem cargo: '+c+' | '+d[:110]);continue
            ano=int(dg[:4] or 0) or j.get('eventoAno') or 0
            if ano<2010:continue
            a=re.sub(r'[^a-z0-9]+','-',sem(c+'-'+('c'+n[1] if n else 'o'+o[1] if o else hashlib.sha1(d.encode()).hexdigest()[:5]))).strip('-');b=a;i=2
            while b in ids:b=f'{a}-{i}';i+=1
            ids.add(b);car,at=carreira(org,cg,c);u=CDN+c+'/arquivos/'
            f=dict(arq='a-'+b,gd=d[:700],nome=f'Cebraspe, {ano}, {org}, {cg}',banca='Cebraspe',org=org,ano=ano,dt=dg,cargo=cg,nivel='Superior' if 'NOTARIO' in c.upper() else nivel(cg),form='',at=at,pag='https://www.cebraspe.org.br/concursos/'+c,pdf=u+urllib.parse.quote(p[0]),gab=u+urllib.parse.quote(g),car=car,uf=uf)
            if not f['nivel']:f.pop('nivel')
            if ler:f['ler']=1
            f.pop('form');L.append(f)
    if os.path.exists('robo/auto_feitas.json'):FE=refaz(json.load(open('robo/auto_feitas.json')));json.dump(FE,open('robo/auto_feitas.json','w'),ensure_ascii=False,indent=0)
    # grava a ordem do sorteio fixo, para cada máquina pegar um pouco de tudo
    L=guarda('robo/auto_lista.json',L);L.sort(key=lambda f:hashlib.sha1(f['arq'].encode()).hexdigest());json.dump(L,open('robo/auto_lista.json','w'),ensure_ascii=False,indent=0);open('robo/auto_fora.txt','w').write('\n'.join(S));print(len(EV),'concursos;',len(L),'provas;',len(S),'de fora')
# item que depende de figura, fórmula ou texto que não veio inteiro fica de fora
FIG=re.compile(r'\b(?:figuras?|gr[áa]ficos?|imagem|imagens|diagramas?|fotografias?|charge|tirinha|esquema|croqui|mapa|ilustra\w+|desenho|planta baixa|circuito)\b[^.]{0,60}\b(?:a seguir|abaixo|acima|precedentes?|anterior|seguintes?|apresentad\w+|mostrad\w+|ilustrad\w+|exibid\w+)|\b(?:tabela|quadro)\b[^.]{0,50}\b(?:a seguir|abaixo|acima|precedentes?|anterior|seguintes?)|(?:figura|gr[áa]fico|imagem|tabela|quadro|c[óo]digo|script|trecho de c[óo]digo) (?:a seguir|abaixo|acima|precedente|anterior|seguinte)|espa[çc]o livre|\b(?:in|of|this|the) (?:poster|picture|cartoon|comic|infographic|chart|graph|image)\b',re.I)
EST=re.compile(r'[\uE000-\uF8FF\uFFFD\u0000-\u0008]|[∫∑∏√∂∇≡⊂⊃∪∩∀∃⇒⇔↔∧∨¬]|\(cid:|\|\s*\)|\(\s*\||[=≤≥×÷]\s*[,.;)]|\bSe denota\b|\bentre e\b|\b\w\s\d\s[+=]\s|[=+×÷<>≤≥]\s*[=+×÷<>≤≥]')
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
        r='figura' if FIG.search(t) or FIG2.search(t) or re.fullmatch(r'(?:Figura|Texto|Quadro|Tabela|Imagem) \w[\w-]*\s*',T) else 'sem o texto' if curto and SEMTX.search(q['q']+' '+T+' '+' '.join(q.get('o') or [])) or not T and SOLTA.search(q['q']) else 'símbolo' if EST.search(t) else 'língua' if len(ING.findall(t))>max(4,w/12) or len(ESPN.findall(t))>max(5,w/10) else 'espaço' if len(re.findall(r'(?:\b\w ){5,}',t)) or (lambda c:c>3 and c/w>.05)(len(re.findall(r'(?:^|\s)[b-df-hj-np-tv-zç](?=\s)',re.sub(r'\d\s+\w|[=+×<>]\s*\w|\w\s*[=+×<>]','',t)))) else 'curto' if len(q['q'])<35 and not q.get('o') else 'texto longo' if len(q.get('tx') or '')>2600 else 'texto de fora' if re.search(r'Internet:|<www|\bIn: |Op\. cit|\(com adapta[çc]|Acesso em:',q.get('tx') or '') else ''
        if r:fora[q['n']]=r
    return [q for q in I if q['n'] not in fora],fora
DOTX=re.compile(r'\btextos? (?:[A-Z]*\d\w*|[IVX]+\b|precedente|anterior|acima|apresentad)|\b(?:n[oa]|d[oa]|ao|pelo) texto\b(?! (?:constitucional|legal|da lei|normativo|da constitui|do art|do projeto|de lei|original|expresso))')
CITA=re.compile(r'Internet:|<www|<https?|\bIn: |Op\. cit|adapta[çc]|Acesso em:|\bEd\.|\bEditora\b|\bcharge|\btirinha|quadrinho|can[çc][ãa]o|poema|cr[ôo]nica|fotografi',re.I)
def ultimo(t):
    """só o comando, sem o texto de outro autor que vem antes dele"""
    P=[x.strip() for x in (t or '').split('\n') if x.strip()]
    for x in P[::-1]:
        if len(x)<520 and not CITA.search(x) and re.search(r'julgue|assinale|com base|considerando|acerca|a respeito|no que se refere|com relação|em relação|tendo como|de acordo|judge|based on|considering|según|juzgue',x,re.I):return x
    return ''
def semlixo(t):
    """instrução da capa, rodapé e marca de página que se misturaram ao comando"""
    t=re.sub(r'FimDoTexto\s*','',t or '');t=re.sub(r'(?i)(^|\n)\s*espaço livre\s+(?=[A-ZÀ-Ý])',r'\1',t);t=re.sub(r'(^|\n)\s*[-–—]\s*\d{1,2}\s*[-–—]\s*',r'\1',t)
    if re.search(r'folhas? de respostas|campo designado|código [CE], caso julgue|cada um dos itens a seguir se refira|único documento válido',t,re.I):
        m=re.findall(r'(?:^|[.\n])\s*([A-ZÀ-Ý][^.\n]{10,420}?\bjulgue[^.\n]{0,160}\.)(?=\s|$)',t);m=[x for x in m if not re.search(r'folhas? de resp|campo designado|caso julgue|se refira',x,re.I)]
        t=m[-1] if m else ''
    return re.sub(r'(?m)^\s*(?:Cargo \d+: .*|CESPE/UnB\s*[–-].{0,40})$\n?','',t).strip()
CAPA=re.compile(r'\bCargos?\s+\d+\s*:\s*([A-ZÀ-Ý][^\n]{4,150}?)\s*(?:\n|–\s*\d+\s*–|CESPE|Cebraspe|$)',re.I)
def cargo_capa(pdf='/tmp/pdf.pdf'):
    """nome do cargo escrito no próprio caderno, para as provas antigas em que a página da banca não diz"""
    from collections import Counter
    t=subprocess.run(['pdftotext','-enc','UTF-8',pdf,'-'],capture_output=True,text=True).stdout;C=Counter(re.sub(r'\s+',' ',x).strip(' .–-') for x in CAPA.findall(t))
    if not C:return ''
    x,n=C.most_common(1)[0];return nomeia(x) if n>1 or len(C)==1 else ''
def completa(f,I,cortes=None):
    """a prova entra inteira: o que não se lê bem como texto vai com o recorte do caderno; o que depende de texto de outro autor vai com a página do caderno oficial"""
    import copy
    ME=any(q.get('o') for q in I);RC,SO,PG=cortes or provas.recortes(ME,{q['n']:q.get('tx') for q in I});N0=len(I);nim=npg=nf=0;TX={}
    for q in I:
        if q.get('tx'):
            q['tx']=semlixo(q['tx'])
            if not q['tx']:q.pop('tx');q['_f']=q.get('_f') or 'instrução ou justificativa no texto'
    TO={q['n']:q.get('tx') or '' for q in I};SY=set()
    OK,fora=limpa(copy.deepcopy([q for q in I]));PT={q.get('tx') for q in I if q.get('_f')=='português' and len(q.get('tx') or '')>300}
    lim={q['n']:q for q in OK};o=[]
    for q in I:
        n=q['n'];r=q.pop('_f','') or fora.get(n,'');T=q.get('tx') or '';todo=' '.join([T,q['q'],*(q.get('o') or [])]);w=len(todo.split()) or 1
        if r=='texto longo' and not CITA.search(T):r=''
        if r=='símbolo' and T:SY.add(T)
        perto=T in PT;port=bool(provas.PORT.search(T+' '+q['q']));dotx=bool(DOTX.search(q['q']+' '+T[-300:]))
        if r=='sem o texto' and ME and not dotx:r=''          # na múltipla escolha o caso está no próprio enunciado
        z=copy.deepcopy(lim.get(n) or q)
        if n not in lim:arruma(z)
        if not r:r=faxina(z,True)
        z.pop('_m',None)
        ing=len(ING.findall(todo))>max(4,w/12);esp=len(ESPN.findall(todo))>max(5,w/10)
        alheio=bool(CITA.search(T)) or perto or r in('português','língua','texto de fora') or r=='sem o texto' and (ME or port) or r=='verso ou tabela' and port or ing or esp
        if not r and not alheio:o.append(z);continue
        nf+=1;q=z;faxina(q,False);q.pop('_m',None)
        if ing:q['m']='Língua Inglesa'
        elif esp:q['m']='Língua Espanhola'
        elif r=='português' or perto or dotx and port:q['m']='Língua Portuguesa'
        ruimtx=r in('sem o texto','verso ou tabela','leitura','cortada','alternativa vazia','tabela ou código colado','símbolo','figura','espaço','tabela','código','instrução ou justificativa no texto','curto')
        if alheio:
            q['tx']=ultimo(T);q['pg']=PG.get(n) or 1;npg+=1
            if not q['tx']:q.pop('tx')
            if ruimtx and r not in('sem o texto','verso ou tabela') and RC.get(n):          # o texto é de outro autor e o item não se lê: recorta só o item
                d=provas.imagem('/tmp/pdf.pdf',SO.get(n) or [],f"saida/img/{f['arq']}/{n}.webp")
                if d:q['im']=d;nim+=1
        elif RC.get(n):
            d=provas.imagem('/tmp/pdf.pdf',RC[n],f"saida/img/{f['arq']}/{n}.webp")
            if d:
                q['im']=d;nim+=1
                if dotx and ME:q['pg']=PG.get(n) or 1;npg+=1
            else:q['pg']=PG.get(n) or 1;npg+=1
        else:q['pg']=1;npg+=1
        if q.get('im') and ME:q['o']=(list(q.get('o') or [])+['']*5)[:provas.NA[0]]
        if ME and not q.get('im') and (len(q.get('o') or [])!=provas.NA[0] or not all(q['o'])):
            q['o']=['']*provas.NA[0]
        o.append(q)
    # a fórmula do comando vale para todos os itens dele: se um foi com o recorte, os irmãos também vão
    for q in o:
        n=q['n']
        if not q.get('im') and not q.get('pg') and TO[n] in SY and RC.get(n):
            d=provas.imagem('/tmp/pdf.pdf',RC[n],f"saida/img/{f['arq']}/{n}.webp")
            if d:
                q['im']=d;nim+=1
                if ME:q['o']=(list(q.get('o') or [])+['']*5)[:provas.NA[0]]
    assert len(o)==N0;return o,{'n':N0,'im':nim,'pg':npg}
def le(i,n):
    L=json.load(open('robo/auto_lista.json'));FE=refaz(json.load(open('robo/auto_feitas.json'))) if os.path.exists('robo/auto_feitas.json') else {};os.makedirs('saida',exist_ok=True);lim=int(os.environ.get('LOTE') or 9999);tmax=int(os.environ.get('TMAX') or 3000);R={};D=[f for f in L if FE.get(f['arq'],{}).get('v')!=VA][i::n][:lim]
    print(len(D),'para esta máquina')
    for f in D:
        if time.time()-T0>tmax:break
        k0=len(provas.R);r=dict(v=VA,s=2,**({'rl':RELE[f['arq']]} if f['arq'] in RELE else {}))
        try:
            p={**f,'pag':f['pag'],'tudo':1}
            if 'JUSTIF' in f['pdf'].upper():p['just']=1
            I=provas.le(p)
            if I:
                if f.get('ler'):
                    r['cg']=cargo_capa()
                    if not r['cg'] or re.match(r'tipo\b|gabarito',r['cg'],re.I):r.pop('cg');r['e']='sem o nome do cargo no caderno';R[f['arq']]=r;continue
                I,k=completa(f,I);r.update(k,q=len(I));json.dump({'itens':I},open(f"saida/{f['arq']}.json",'w'),ensure_ascii=False,separators=(',',':'))
            else:r['e']=' // '.join(provas.R[k0:])[-420:]
        except Exception as e:r['e']='ERRO '+repr(e)[:200]
        R[f['arq']]=r;json.dump(R,open(f'saida/rel-{i}.txt','w'),ensure_ascii=False)
    ok=[r for r in R.values() if r.get('q')];print(f"{len(R)} lidas, {len(ok)} aprovadas, {sum(r['q'] for r in ok)} questões, {time.time()-T0:.0f} s")
# fichas com o gabarito trocado ou só preliminar, achadas na conferência geral de 30/12
EXC={'a-ebserh-18-medica-c55':'caderno de outro cargo','a-pc-pb-21-c3':'gabarito de outra prova','a-pref-piresrio-go-21-c4-2':'gabarito preliminar','a-pref-piresrio-go-21-c1-2':'gabarito preliminar','a-anp-22-pss-c1':'gabarito preliminar'}
CAR=re.compile('[\u0400-\u1cff\u2500-\u25ce\u25d0-\u266c\u266e-\u2e39\u2e3b-\ufaff\ufb07-\uffff]')
TIT=re.compile(r'^(?:(?:[A-ZÀ-Ý()\[\],/–-]{2,}|[EO]|\d{1,2})\s+){2,}(?=[A-ZÀ-Ý][a-zà-ý]|À |A |O )')
def faxina(q,auto):
    """tira o que é da página e não da questão; devolve o motivo quando a questão não se salva"""
    def f(t):
        t=semlixo(t).replace('\u2e3a','—').replace('ﬁ','fi').replace('ﬂ','fl').replace('●','•')
        t=re.sub(r'(?:CEBRASPE|CESPE(?: ?\| ?CEBRASPE)?) – [^\n]{0,60}?(?:Aplicação|Edital): ?\d{4}','',t);t=re.sub(r'\|\|[^|\n]{0,40}\|\||\b\d*N\d+\|\||\|\|\d\w*\b','',t)
        return re.sub(r'[ \t]{2,}',' ',t).strip()
    tx=f(q.get('tx'));m=re.match(r'[\s\S]{0,900}?-- ?',tx)
    if m and re.search(r'ESPEC[ÍI]FICOS|B[ÁA]SICOS|CONHECIMENTOS|PROVA|[Ff]olha de|^-- ?$',m[0]+tx[m.end():m.end()+20]):tx=tx[m.end():]
    m=TIT.match(tx)
    if m and len(re.findall(r'[A-ZÀ-Ý]{4,}',m[0])):tx=tx[m.end():]
    tx=re.sub(r'(?:\n(?:\w ){1,}\w)+$','',tx.strip()).strip();tx='' if re.fullmatch(r"[A-ZÀ-Ý\W\d]{0,80}",tx) else tx
    a=(q.get('tx') or '',q['q'],list(q.get('o') or []));q['q']=re.split(r'\s*\bJUSTIFICATIVA\b',f(q['q']))[0].strip()
    if q.get('o'):q['o']=[re.split(r'\s*\bJUSTIFICATIVA\b',f(x))[0].strip() for x in q['o']]
    if tx!=(q.get('tx') or ''):q['tx']=tx
    q['_m']=(q.get('tx') or '',q['q'],list(q.get('o') or []))!=a
    if not auto or q.get('im') or q.get('pg'):return ''
    t=' '.join([tx,q['q'],*(q.get('o') or [])]);L=[x for x in tx.split('\n') if x.strip()]
    if 'JUSTIFICATIVA' in tx or re.search(r'[Ff]olha de [Rr]esposta',tx):return 'instrução ou justificativa no texto'
    if CAR.search(t):return 'símbolo'
    if len(q['q'])<(8 if q.get('o') else 30) or not q.get('o') and not re.search(r'[.?!”"\')]$',q['q']):return 'cortada'
    if q.get('o') and not all(q['o']):return 'alternativa vazia'
    if q.get('o') and not tx and re.match(r'[a-zà-ÿ,.;)]',q['q']):return 'tabela ou código colado'
    if re.search(r'(?<![\w.])(?:R?\$? ?\d[\d.]*(?:,\d+)?%?\s+){6}',t):return 'tabela'
    if '-----' in t or '{{' in t or re.search(r'(?:[{};]\s*){3}',t):return 'código'
    if len(L)>5 and sorted(len(x) for x in L)[len(L)//2]<46 and not re.search(r'^[IVX]+\b|^\W',L[1]):return 'verso ou tabela'
    return ''
def materias(diz=print):
    """aprende com as questões em que o próprio comando diz a matéria e completa as que ficaram sem; só aplica com acerto medido de 95%"""
    import numpy as np,cmd_mat,materia
    from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
    from sklearn.linear_model import SGDClassifier
    X=[];Y=[];Z=[];A=[];R=[];visto=set()
    for f in sorted(glob.glob('questoes/[afui]-*.json')):
        for i,q in enumerate(json.load(open(f))['itens']):
            t=' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]);m=q['m'];sem_m=m in('Conhecimentos específicos',materia.DUV);h=hashlib.sha1(t.encode()).hexdigest()
            if sem_m:R.append((f,i,t,hashlib.sha1((q.get('tx') or t).encode()).hexdigest()))
            elif h not in visto and not q.get('w'):visto.add(h);X.append(t);Y.append(m);A.append(f)
    if not R:return
    from collections import Counter
    C=Counter(Y);K=[i for i,y in enumerate(Y) if C[y]>=60];X=[X[i] for i in K];Y=np.array([Y[i] for i in K]);A=[A[i] for i in K]
    V=HashingVectorizer(ngram_range=(1,2),n_features=2**20,alternate_sign=False,strip_accents='unicode',norm=None,binary=True);T=TfidfTransformer(sublinear_tf=True);M=T.fit_transform(V.transform(X))
    gr=np.array([int(hashlib.sha1(a.encode()).hexdigest(),16)%5==0 for a in A]);nv=lambda:SGDClassifier(loss='modified_huber',alpha=2e-5,max_iter=12,class_weight='balanced',random_state=1,n_jobs=-1)
    c=nv().fit(M[~gr],Y[~gr]);P=c.predict_proba(M[gr]);j=P.argmax(1);ce=P[np.arange(len(j)),j];ok=c.classes_[j]==Y[gr]
    lim=next((k for k in(.5,.6,.7,.8,.9,.95,.98) if (ce>=k).sum()>50 and ok[ce>=k].mean()>=.95),1.01);diz('matérias: treino',len(Y),'teste',int(gr.sum()),'acerto geral',round(float(ok.mean()),3),'certeza mínima',lim,'cobre',round(float((ce>=lim).mean()),2),'acerto nela',round(float(ok[ce>=lim].mean()),3) if (ce>=lim).any() else '')
    if lim>1:return
    c=nv().fit(M,Y);P=c.predict_proba(T.transform(V.transform([r[2] for r in R])));G={}
    for k,r in enumerate(R):G.setdefault((r[0],r[3]),[]).append(k)
    for l in G.values():P[l]=P[l].mean(0)          # itens do mesmo comando são da mesma matéria
    por={};n=0
    for k,r in enumerate(R):
        x=int(P[k].argmax())
        if P[k,x]>=lim:por.setdefault(r[0],{})[r[1]]=str(c.classes_[x]);n+=1
    for f,d in por.items():
        J=json.load(open(f))
        for i,m in d.items():J['itens'][i].update(m=m,w=1)
        json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    diz('matérias completadas:',n,'de',len(R))
SAUDE={'Medicina','Enfermagem','Odontologia','Farmácia','Fisioterapia','Fonoaudiologia','Nutrição','Medicina Veterinária','Terapia Ocupacional','Educação Física','Psicologia'}
JUR={'Direito Administrativo','Direito Constitucional','Direito Civil','Direito Empresarial','Direito Processual Civil','Direito Penal','Direito Processual Penal','Legislação Penal Especial','Direito Tributário','Direito Financeiro','Direito do Trabalho','Direito Previdenciário','Direito Ambiental','Direito Urbanístico','Direito do Consumidor','Direito Eleitoral','Direito da Criança e do Adolescente','Direitos Humanos','Direito Internacional','Legislação de Trânsito'}
GERAIS={'Língua Portuguesa','Raciocínio Lógico','Informática','Matemática','Atualidades e Conhecimentos Gerais','Saúde Pública','Conhecimentos Pedagógicos','Língua Inglesa','Língua Espanhola','Letras','Conhecimentos específicos','Disciplina em conferência','Ética no Serviço Público','História','Geografia','Pedagogia','Políticas Públicas','Administração Geral e Pública'}
PERTO={'Engenharia Civil':{'Engenharia Cartográfica e Geoprocessamento','Arquitetura e Urbanismo','Engenharia de Segurança do Trabalho','Engenharia Ambiental'},'Arquitetura e Urbanismo':{'Engenharia Civil','Direito Urbanístico','Engenharia Cartográfica e Geoprocessamento'},'Contabilidade':{'Auditoria e Controle','Administração Financeira e Orçamentária'},'Economia':{'Estatística','Contabilidade','Administração Financeira e Orçamentária'},'Engenharia Elétrica':{'Física','Tecnologia da Informação'},'Engenharia Mecânica':{'Física'},'Engenharia Química':{'Química','Física'},'Agronomia':{'Biologia'},'Medicina Veterinária':{'Biologia'},'Farmácia':{'Química'},'Arquivologia':{'Biblioteconomia'},'Biblioteconomia':{'Arquivologia'}}
NUMO=re.compile(r'^\W*(?:R\$ ?|US\$ ?)?-?\d[\d.,/\s]*(?:%|mil|milh[õo]es|reais|centavos|anos?|meses|dias?|horas?|minutos?|min|h|segundos|pessoas|alunos|metros|cm|m|km|kg|g|litros|L|m²|cm²|m³|km/h|vezes|unidades|e \d+)?(?: e \d+ ?(?:min|minutos|centavos)?)?\W*$',re.I)
CONTA=re.compile(r'desconto|%|por cento|\bsoma\b|\braz[ãa]o entre|proporc|\bm[ée]dia\b|\bquant[oa]s\b|probabilidade|\b[áa]rea\b|per[íi]metro|tri[âa]ngulo|ret[âa]ngulo|quadrado|velocidade|\bjuros\b|total de|sorte|n[úu]meros?\b|dobro|triplo|metade|um ter[çc]o|diferen[çc]a|\bidades?\b|maneiras|\bfila\b|sequ[êe]ncia|\bgastou|\bcomprou|custa|caixas?\b|\bpre[çc]o',re.I)
NCONTA=re.compile(r'pacient|\bmg\b|mmHg|\bdose|\bmL\b|gota|sorol|vacin|\bleis?\b|\bart(?:igo|\.)|decreto|constitui|resolu[çc]|\bSUS\b|prazo|servidor|norma|\bNBR\b|\bNR\b|estatuto|c[óo]digo|crian[çc]as? (?:de|com) \d|gesta|semanas|cl[íi]nic|pena\b|mandato|di[áa]metro (?:da|do) (?:agulha|canal)|exame|sanguin|corp[óo]re|dent[eá]|v[ée]rtebra|escala|teste|medicament|insulin|glic|frequ[êe]ncia (?:card|resp|m[íi]nima)|excel|\bcalc\b|planilha|microsoft|obrigat|mol[ée]cul|estrutura representada|subst[âa]ncia|pavimentos|fluxo de caixa|atuari|anuidade|contribuinte',re.I)
NMAT=[(re.compile(r'\bexcel\b|libre ?office|\bcalc\b|microsoft',re.I),'Informática'),(re.compile(r'morfina|mol[ée]cul|subst[âa]ncias? (?:qu[íi]mica|an[áa]log)|carbonos?\b',re.I),'Química'),(re.compile(r'obrigat[óo]ria a instala|sistema municipal de ensino',re.I),'Conhecimentos específicos')]
def conta(q):
    """conta de matemática básica: todas as alternativas são números e o enunciado não fala de lei nem de saúde"""
    o=q.get('o') or [];t=q['q']
    return len(o)>=4 and all(NUMO.match(x or '') for x in o) and len(t)>50 and bool(CONTA.search(t)) and not NCONTA.search((q.get('tx') or '')[-600:]+' '+t)
def revisa(diz=print):
    """segunda opinião da matéria: modelo treinado nas outras provas; troca só quando ele tem certeza e a matéria marcada é improvável. robo/revisa.txt: teste (só relatório) ou vale"""
    modo=open('robo/revisa.txt').read().strip() if os.path.exists('robo/revisa.txt') else ''
    if not modo:return
    import numpy as np,materia,random
    from collections import Counter
    from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
    from sklearn.linear_model import SGDClassifier
    X=[];Y=[];K=[];GR=[]
    for f in sorted(glob.glob('questoes/[afui]-*.json')):
        g=int(hashlib.sha1(re.sub(r'-[0-9a-z]+$','',f[9:-5]).encode()).hexdigest(),16)%3
        for i,q in enumerate(json.load(open(f))['itens']):X.append(materia.txt(q));Y.append(q.get('m') or materia.DUV);K.append((f,i,q['n'],bool(q.get('com')),bool(q.get('im'))));GR.append(g)
    V=HashingVectorizer(ngram_range=(1,2),n_features=2**20,alternate_sign=False,strip_accents='unicode',norm=None,binary=True);M=TfidfTransformer(sublinear_tf=True).fit_transform(V.transform(X));Y=np.array(Y);GR=np.array(GR)
    C=Counter(Y);bom=np.array([C[y]>=150 and y not in('Conhecimentos específicos',materia.DUV) for y in Y]);T=Counter();EX=[];MU={}
    for g in range(3):
        tr=np.where((GR!=g)&bom)[0];c=SGDClassifier(loss='modified_huber',alpha=3e-5,max_iter=10,class_weight='balanced',random_state=1,n_jobs=-1).fit(M[tr],Y[tr]);te=np.where(GR==g)[0];P=c.predict_proba(M[te]);cl=list(c.classes_)
        P=P/np.maximum(P.sum(1,keepdims=True),1e-9)
        for z,k in enumerate(te):
            j=int(P[z].argmax());p=float(P[z,j]);m=Y[k];pm=float(P[z,cl.index(m)]) if m in cl else 0
            if p>=.9 and pm<.02 and cl[j]!=m and not K[k][3] and len(X[k])>110 and not(cl[j]=='Contabilidade' and not re.search(r'cont[áa]b|contabil|patrim[ôo]n|balan[çc]o|\bativo|passivo|receita|despesa|capital|estoque|deprecia|\bCPC\b|custos?\b',X[k],re.I)):
                T[(m,cl[j])]+=1;MU.setdefault(K[k][0],{})[K[k][1]]=cl[j];EX.append(f"{K[k][0][9:-5]} #{K[k][2]} | {m} > {cl[j]} {p:.2f} | {X[k][:230]!r}")
        diz('revisão da matéria: parte',g,'pronta')
    if modo=='vale':
        for f,d in MU.items():
            J=json.load(open(f))
            for i,m in d.items():
                q=J['itens'][i];q['m']=m
                for k in('s','sr','w'):q.pop(k,0)
            json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    random.shuffle(EX);open('robo/revisa_rel.txt','w').write(f'{modo}: {len(EX)} de {len(X)}\n'+'\n'.join(f'{n} {a} > {b}' for (a,b),n in T.most_common(120))+'\n\n'+'\n'.join(EX[:260]));diz('revisão da matéria:',modo,len(EX))
def blocos(diz=print):
    """matéria pela ordem do caderno: as questões vêm em blocos, então a vizinha e o texto decidem juntos. robo/blocos.txt: teste (só relatório) ou vale"""
    modo=open('robo/blocos.txt').read().split()[0] if os.path.exists('robo/blocos.txt') else ''
    if not modo:return
    import numpy as np,materia,random,time
    from collections import Counter
    from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
    from sklearn.linear_model import SGDClassifier
    t0=time.time();CE='Conhecimentos específicos';X=[];Y=[];K=[];GR=[];PR=[]
    for f in sorted(glob.glob('questoes/*.json')):
        J=json.load(open(f))
        if not isinstance(J,dict) or not isinstance(J.get('itens'),list) or not J['itens'] or 'q' not in J['itens'][0]:continue
        g=int(hashlib.sha1(re.sub(r'-[0-9a-z]+$','',re.sub(r'-c\d+(?:-\d+)?$','-c',f[9:-5])).encode()).hexdigest(),16)%3;PR.append((f,len(X),len(J['itens'])))
        for i,q in enumerate(J['itens']):X.append(materia.txt(q));Y.append(q.get('m') or materia.DUV);K.append((f,i,q['n'],bool(q.get('com'))));GR.append(g)
    V=HashingVectorizer(ngram_range=(1,2),n_features=2**20,alternate_sign=False,strip_accents='unicode',norm=None,binary=True);M=TfidfTransformer(sublinear_tf=True).fit_transform(V.transform(X));Y=np.array(Y);GR=np.array(GR)
    C=Counter(Y);cl=sorted(y for y in C if C[y]>=150 and y not in(CE,materia.DUV));ix={y:j for j,y in enumerate(cl)};bom=np.array([y in ix for y in Y]);S=np.full((len(X),len(cl)),-3.,np.float32)
    rng=np.random.RandomState(3)
    for g in range(3):
        tr=np.where((GR!=g)&bom)[0];tr=rng.permutation(tr)[:220000];c=SGDClassifier(loss='modified_huber',alpha=3e-5,max_iter=8,class_weight='balanced',random_state=1,n_jobs=-1).fit(M[tr],Y[tr]);te=np.where(GR==g)[0];S[np.ix_(te,[ix[y] for y in c.classes_])]=c.decision_function(M[te]);diz('blocos: parte',g,round(time.time()-t0),'s')
    lse=lambda A:(lambda m:m[...,0]+np.log(np.exp(A-m).sum(-1)))(A.max(-1,keepdims=True))
    yi=np.array([ix.get(y,-1) for y in Y]);am=rng.choice(np.where(bom)[0],min(40000,int(bom.sum())),False);NL=[]
    for t in(1.5,2,3,4,5,6,8):
        E=S[am]*t;NL.append((float(-(E[np.arange(len(am)),yi[am]]-lse(E)).mean()),t))
    T=min(NL)[1];E=S*T;E=(E-lse(E)[:,None]).astype(np.float32);diz('   nitidez',T,NL)
    k=len(cl);ep=.06;a0=np.log(1-ep);a1=np.log(ep/k)
    def passa(E):          # ida e volta: ficar na mesma matéria é o comum; mudar custa
        n=len(E);f=np.empty((n,k));b=np.zeros((n,k));f[0]=E[0]
        for i in range(1,n):
            p=f[i-1];m=p.max();f[i]=E[i]+np.logaddexp(p+a0,m+np.log(np.exp(p-m).sum())+a1);f[i]-=f[i].max()
        for i in range(n-2,-1,-1):
            p=E[i+1]+b[i+1];m=p.max();b[i]=np.logaddexp(p+a0,m+np.log(np.exp(p-m).sum())+a1);b[i]-=b[i].max()
        g=f+b;g-=g.max(1,keepdims=True);g=np.exp(g);return g/g.sum(1,keepdims=True)
    TR=Counter();EX=[];MU={};AC=[];R0=np.exp(E)
    for f,i0,n in PR:
        e=E[i0:i0+n].astype(float);y=yi[i0:i0+n];com=[K[i0+i][3] for i in range(n)];o=np.zeros((n,k))
        for i in range(n):
            if y[i]>=0:o[i,y[i]]=1.6
        G=passa(e+o)
        if any(com):          # prova com matéria conferida à mão: mede o acerto sem olhar a resposta
            H=passa(e)
            for i in range(n):
                if com[i] and y[i]>=0:AC.append((float(H[i].max()),int(H[i].argmax())==y[i]))
        for i in range(n):
            if com[i]:continue
            z=i0+i;j=int(G[i].argmax());p=float(G[i,j]);r=float(R0[z,j]);m=Y[z]
            if cl[j]==m or len(X[z])<50:continue
            if m==CE:ok=p>=.93 and r>=.55
            elif m==materia.DUV:ok=p>=.8 and r>=.2
            else:ok=p>=.95 and G[i,y[i]]<.03 if y[i]>=0 else p>=.95;ok=ok and (int(R0[z].argmax())==j or y[i]<0 or r>=3*float(R0[z,y[i]]))
            if ok:TR[(m,cl[j])]+=1;MU.setdefault(f,{})[i]=cl[j];EX.append(f"{f[9:-5]} #{K[z][2]} | {m} > {cl[j]} {p:.2f} {r:.2f} | {X[z][:330]!r}")
    if modo=='vale':
        for f,d in MU.items():
            J=json.load(open(f))
            for i,m in d.items():
                q=J['itens'][i];q['m']=m
                for x in('s','sr','w'):q.pop(x,0)
            json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    mede=' | '.join(f'certeza>={c}: {sum(o for p,o in AC if p>=c)/max(1,sum(p>=c for p,_ in AC)):.1%} de {sum(p>=c for p,_ in AC)}' for c in(0,.8,.9,.95))
    random.shuffle(EX);A1=[x for x in EX if '| '+CE+' >' in x];A2=[x for x in EX if '| '+materia.DUV+' >' in x];A3=[x for x in EX if x not in set(A1)|set(A2)]
    open('robo/blocos_rel.txt','w').write(f'{modo}: {len(EX)} de {len(X)} | específicos {len(A1)} | em conferência {len(A2)} | trocadas {len(A3)}\nconferidas à mão: {mede}\n'+'; '.join(f'{n} {a} > {b}' for (a,b),n in TR.most_common(90))+'\n\n'+'\n'.join(A3[:110])+'\n\n'+'\n'.join(A1[:60])+'\n\n'+'\n'.join(A2[:60]));diz('blocos:',modo,len(EX),mede,round(time.time()-t0),'s')
CARTM=set(JUR)-{'Conhecimentos específicos','Disciplina em conferência'}|{'Direito Notarial e Registral','Atualidades e Conhecimentos Gerais','Teoria do Direito e Formação Humanística'}
ENAM_T=[(16,'Direito Constitucional'),(26,'Direito Administrativo'),(32,'Teoria do Direito e Formação Humanística'),(38,'Direitos Humanos'),(50,'Direito Processual Civil'),(62,'Direito Civil'),(68,'Direito Empresarial'),(80,'Direito Penal')]
NOTF=re.compile(r'Lei de Registros P[úu]blicos|registro civil das pessoas|8\.935|6\.015|9\.492|Código Nacional de Normas|usucapi[ãa]o extrajudicial|d[úu]vida registral|suscit\w+ (?:de )?d[úu]vida|ata notarial|prenota[çc]|emolument',re.I)
NOTV=re.compile(r'tabeli\w+|not[áa]ri\w+|registrador\w*|ofici(?:al|ais) (?:de|do) registro|registros? de im[óo]ve\w+|registro de t[íi]tulos|registro civil|matr[íi]cula|escritura p[úu]blica|protest\w+|serventia\w*|delegat[áa]ri\w+|averba\w+|registros? p[úu]blicos?|incorpora[çc][ãa]o imobili|loteament\w+|apostil\w+|cart[óo]rio|nubente\w*|circunscri[çc][ãa]o|assento de|Provimento n',re.I)
def exames(diz=print):
    """Enam e Enac: a matéria é a da ordem do edital, que o caderno segue. Provas de cartório: o que é de notas e registro sai de Civil e das que estavam sem matéria."""
    from collections import Counter
    L={f['arq']:f for a in('robo/provas_lista.json','robo/auto_lista.json','robo/fgv_lista.json','robo/ieses_lista.json') if os.path.exists(a) for f in json.load(open(a))};T=Counter();R=[]
    for a,f in L.items():
        s=f'questoes/{a}.json';enam=a.startswith('f-enam');enac=a.startswith('f-enac')
        if not(enam or enac or f.get('car')=='Cartórios' or re.search('not[áa]rios',f.get('cargo',''),re.I)) or not os.path.exists(s):continue
        J=json.load(open(s));I=J['itens'];mu=0
        if enam:
            certo=[(q.get('m'),next(m for k,m in ENAM_T if q['n']<=k)) for q in I if q['n']<=80];bate=sum(x==y for x,y in certo);sab=sum(x in {m for _,m in ENAM_T} for x,_ in certo);R.append(f'{a} {len(I)} questões, {bate} de {sab} já batiam')
            if len(I)!=80 or bate<sab*.55:continue
        for q in I:
            m=q.get('m');n=m
            if enam:n=next(x for k,x in ENAM_T if q['n']<=k)
            elif enac and q['n']<=60:n='Direito Notarial e Registral'
            elif enac and q['n']<=68:n='Direito Constitucional'
            elif not enac and (m in('Direito Civil','Direito Administrativo','Direito Empresarial','Direito Constitucional','Direito Processual Civil') or m not in CARTM):
                t=' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]);v={x.lower()[:9] for x in NOTV.findall(t)};k=len(v)+2*len({x.lower() for x in NOTF.findall(t)})
                if k>=(4 if m in('Direito Administrativo','Direito Processual Civil') else 3 if m in('Direito Empresarial','Direito Civil','Direito Constitucional') else 1 if m in('Conhecimentos específicos','Disciplina em conferência') and NOTF.search(t) else 2):n='Direito Notarial e Registral'
            if n==m and not(enam or enac) and m not in CARTM:n=''          # matéria que não cai em cartório ou em branco: decide abaixo
            if not n:
                i=I.index(q);t=' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]);viz=Counter(x.get('m') for x in I[max(0,i-4):i+5] if x is not q and x.get('m') in CARTM).most_common(1)
                if NOTV.search(t) and not re.search(r'\bcrime|\bpena\b|tribut|imposto',t,re.I):n='Direito Notarial e Registral'
                elif q['n']>len(I)-8 and not re.search(r'\blei\b|\bart\.|c[óo]digo|tribunal|jur[íi]d|direito|crime',t,re.I):n='Atualidades e Conhecimentos Gerais'
                else:n=viz[0][0] if viz and viz[0][1]>=3 else m
            if n!=m:
                q['m']=n;mu=1;T[(m,n)]+=1;q.pop('w',0)
                if q.pop('sr',0) or q.get('s'):q.pop('s',0)
        if mu:json.dump(J,open(s,'w'),ensure_ascii=False,separators=(',',':'))
    open('robo/exames_rel.txt','w').write('\n'.join(R)+'\n'+'\n'.join(f'{n} {x} > {y}' for (x,y),n in T.most_common()));diz('exames nacionais e cartórios:',sum(T.values()),'matérias acertadas')
OAB_T=[(8,'Estatuto da OAB e Ética Profissional'),(10,'Teoria do Direito e Formação Humanística'),(16,'Direito Constitucional'),(18,'Direitos Humanos'),(20,'Direito Eleitoral'),(22,'Direito Internacional'),(24,'Direito Financeiro'),(29,'Direito Tributário'),(34,'Direito Administrativo'),(36,'Direito Ambiental'),(42,'Direito Civil'),(44,'Direito da Criança e do Adolescente'),(46,'Direito do Consumidor'),(50,'Direito Empresarial'),(56,'Direito Processual Civil'),(62,'Direito Penal'),(68,'Direito Processual Penal'),(70,'Direito Previdenciário'),(80,'Direito do Trabalho')]
def materia_final(diz=print):
    """a última palavra na matéria: 1) o que foi lido à mão (materias_final.json); 2) Exame de Ordem, pela ordem do edital; 3) o que sobrou sem matéria, pelas regras de texto e de cargo, pelos vizinhos, e no fim 'Conhecimentos específicos'."""
    import materia,unicodedata
    from collections import Counter
    sa=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
    M=json.load(open('robo/materias_final.json'));G=json.load(open('robo/materias_regras.json'));FE=json.load(open('robo/auto_feitas.json'));REN={'Direito Internacional e Cooperação Penal':'Direito Internacional','Legislação Institucional':'Legislação Específica','Propriedade Industrial':'Propriedade Intelectual','Atuária':'Ciências Atuariais'}
    L={f['arq']:f for a in('robo/provas_lista.json','robo/auto_lista.json','robo/fgv_lista.json','robo/verbena_lista.json','robo/ieses_lista.json') if os.path.exists(a) for f in json.load(open(a))}
    RT=[(REN.get(m,m),re.compile(r)) for m,r in G['texto']];RC=[(REN.get(m,m),re.compile(r)) for m,r in G['cargo']];T=Counter();R=[];EX=[]
    for s in sorted(glob.glob('questoes/*.json')):
        J=json.load(open(s))
        if not isinstance(J,dict) or not isinstance(J.get('itens'),list) or not J['itens'] or 'q' not in J['itens'][0]:continue
        a=os.path.basename(s)[:-5];I=J['itens'];H=M.get(a,{});mu=0;oab=False;cg=sa(FE.get(a,{}).get('cg') or L.get(a,{}).get('cargo') or '')
        if a.startswith('f-oab'):
            c=[(q.get('m'),next((m for k,m in OAB_T if q['n']<=k),'')) for q in I if q['n']>10];b=sum(x==y for x,y in c);oab=len(I)<=80 and max(q['n'] for q in I)<=80 and b>=len(c)*.6;R.append(f'{a}: {b} de {len(c)} já batiam com a ordem do edital, aplicada: {oab}')
        for i,q in enumerate(I):
            m=q.get('m') or materia.DUV;n=REN.get(m,m)
            if oab:n=next(x for k,x in OAB_T if q['n']<=k);o='oab'
            elif str(q['n']) in H:n=H[str(q['n'])];o='mão'
            else:o='nome'
            if n in('',materia.DUV):
                t=sa(' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]));o='texto';n=next((x for x,r in RT if r.search(t)),'')
                if not n:o='cargo';n=next((x for x,r in RC if r.search(cg)),'')
                if not n:
                    v=Counter(x.get('m') for x in I[max(0,i-4):i+5] if x is not q and x.get('m') not in('',None,materia.DUV)).most_common(1);o='vizinhos';n=v[0][0] if v and v[0][1]>=4 else ''
                if not n:o='sobra';n='Conhecimentos específicos'
                if len(EX)<200:EX.append(f"{a} #{q['n']} {o}: {n} | {q['q'][:140]!r}")
            if n!=m:
                q['m']=n;mu=1;T[o]+=1
                for x in('s','sr','w'):q.pop(x,0)
        if mu:json.dump(J,open(s,'w'),ensure_ascii=False,separators=(',',':'))
    open('robo/materia_final_rel.txt','w').write(f'{dict(T)}\n'+'\n'.join(R+EX));diz('matéria final:',dict(T))
def matematica(diz=print):
    """conta de porcentagem, área ou probabilidade no caderno do psicólogo é Matemática, não Psicologia"""
    import random
    N=SAUDE|JUR|{'Serviço Social','Comunicação Social','Biblioteconomia','Arquivologia','Conhecimentos específicos','Disciplina em conferência','Conhecimentos Pedagógicos','Pedagogia','Administração Geral e Pública','Políticas Públicas','Segurança Institucional','História','Letras','Artes','Música','Informática','Língua Portuguesa','Atualidades e Conhecimentos Gerais','Saúde Pública','Biologia'};n=VO=0;EX=[]
    for f in sorted(glob.glob('questoes/[afui]-*.json')):
        J=json.load(open(f));I=J['itens'];vo=0
        for q in I:          # planilha é Informática e molécula é Química, ainda que as alternativas sejam números
            if q.get('m')=='Matemática' and not q.get('com'):
                m=next((m for r,m in NMAT if r.search(q['q'])),None)
                if m:
                    q['m']=m;vo+=1
                    for k in('s','sr','w'):q.pop(k,0)
        if vo:json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'));VO+=vo
        ct=[conta(q) for q in I]
        if not any(ct):continue
        mt=[c or q.get('m') in('Matemática','Raciocínio Lógico') for c,q in zip(ct,I)];mu=0
        for i,q in enumerate(I):
            if q.get('m') not in N or q.get('com'):continue
            viz=sum(mt[j] for j in range(max(0,i-2),min(len(I),i+3)) if j!=i)
            if ct[i] and viz or q.get('im') and viz>=3 and any(ct[max(0,i-2):i+3]):
                EX.append(f"{f[9:-5]} #{q['n']} | {q['m']} | {q['q'][:150]!r} {(q.get('o') or [''])[0]!r}");q['m']='Matemática';mu=1;n+=1
                for k in('s','sr','w'):q.pop(k,0)
        if mu:json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    random.shuffle(EX);open('robo/mat_rel.txt','w').write(f'{n} viraram Matemática, {VO} deixaram de ser\n'+'\n'.join(EX[:200]));diz('matemática:',n)
def coerencia(diz=print):
    """matéria que destoa do cargo só fica com prova: o comando diz, dois termos próprios dela aparecem ou as questões vizinhas são da mesma matéria. Sem prova, volta para a área do cargo."""
    import cmd_mat,random
    from collections import Counter
    L={f['arq']:f for a in('robo/auto_lista.json','robo/fgv_lista.json','robo/verbena_lista.json','robo/ieses_lista.json') if os.path.exists(a) for f in json.load(open(a))};FE=json.load(open('robo/auto_feitas.json'));T=Counter();EX=[];nt=0;fica=Counter();EF=[]
    for f in sorted(glob.glob('questoes/[afui]-*.json')):
        a=os.path.basename(f)[:-5];cg=FE.get(a,{}).get('cg') or L.get(a,{}).get('cargo','')
        if not cg:continue
        k=sem(cg);ar=area(cg)
        esp=ar and ar!='Tecnologia da Informação' or re.search(r'professor|docente|music|\barte|danca|design|fotogr|motorista|operador|instrutor|interprete|\blibras|ciencias|musico|merend|cozinh|vigi[al]|zelador|eletric|mecanic|pedreir|gari|coveiro',k)
        if re.search(r'advogad|procurador|juridic|direito|delegad|juiz|promotor|defensor',k):esp=False
        if not esp and ar=='Tecnologia da Informação':continue
        J=json.load(open(f));I=J['itens'];M=[q.get('m') or '' for q in I];mu=0
        AR=ar or 'Conhecimentos específicos';s0=next((i for i in range(len(M)) if M[i]==AR and AR in M[i+1:i+2] and M[i:i+6].count(AR)>=min(4,len(M)-i)),0) if esp else 0          # onde começa a parte específica do caderno
        for i,q in enumerate(I):
            m=M[i]
            if m in GERAIS or m==ar or m in PERTO.get(ar,()) or not m or q.get('com'):continue
            if not esp and m!='Tecnologia da Informação':continue
            t=' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]);viz=[M[j] for j in range(max(0,i-3),min(len(M),i+4)) if j!=i]
            irm=JUR if m in JUR else {m,'Informática'} if m=='Tecnologia da Informação' else {m};nv=sum(v in irm for v in viz)
            n=cmd_mat.provas_de(m,t);lei=len(LEI.findall(t))
            if not esp and not cmd_mat.URL.search(t):continue        # nos outros cargos, só o erro do endereço de internet
            if cmd_mat.comando(q)==m or nv>=3 or n>=2 or m in JUR and (n and lei or lei>=2):
                fica[m]+=1
                if random.random()<.004:EF.append(f"{a} #{q['n']} {cg[:40]} | FICOU {m} | {q['q'][:170]!r}")
                continue
            c=Counter(v for v in viz if v in GERAIS and v not in('Conhecimentos específicos','Disciplina em conferência')).most_common(1)
            d=ar or ('Conhecimentos específicos' if esp else 'Disciplina em conferência')
            if i<s0:          # parte básica: nunca vira a área do cargo
                if m not in('Tecnologia da Informação','Biologia'):continue
                d='Língua Portuguesa' if viz.count('Língua Portuguesa')>=3 else 'Disciplina em conferência'
            if c and c[0][1]>=4 and d not in viz:d=c[0][0]          # dentro do bloco de conhecimentos básicos
            q['m']=d;q.pop('w',0);mu=1;nt+=1;T[(m,d)]+=1
            if q.pop('sr',0):q.pop('s',0)
            elif q.get('s'):q.pop('s')
            EX.append(f"{a} #{q['n']} {cg[:40]} | {m} > {d} | {q['q'][:170]!r}")
        import materia
        for i in range(s0):          # questão da área do cargo perdida no meio da parte básica
            q=I[i];viz=[M[j] for j in range(max(0,i-3),min(len(M),i+4)) if j!=i]
            if not ar or q['m']!=ar or sum(M[j]==ar for j in range(max(0,i-3),min(s0,i+4)) if j!=i)>1 or q.get('com'):continue
            t=materia.txt(q);d=cmd_mat.comando(q) or cmd_mat.comando(q,True) or materia.outra(t) or ('Língua Portuguesa' if viz.count('Língua Portuguesa')>=4 and len(t)>250 else 'Disciplina em conferência')
            if d==ar:continue
            q['m']=d;q.pop('s',0);q.pop('sr',0);q.pop('w',0);mu=1;nt+=1;T[('básica: '+ar,d)]+=1;EX.append(f"{a} #{q['n']} {cg[:40]} | {ar} > {d} (básica) | {q['q'][:170]!r}")
        if mu:json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    random.shuffle(EX);open('robo/coer_rel.txt','w').write(f'{nt} trocadas\n'+'\n'.join(f'{x} > {y}: {n}' for (x,y),n in T.most_common(70))+'\n\nFICARAM '+str(fica.most_common(30))+'\n\n'+'\n'.join(EX[:130])+'\n\n'+'\n'.join(EF[:60]));diz('coerência com o cargo:',nt,'trocadas')
def assuntos_todos():
    import assuntos as A,random
    from collections import Counter
    T=Counter();S=Counter();cert=tot=0;AM=[];random.seed(7)
    for f in sorted(glob.glob('questoes/*.json')):
        J=json.load(open(f))
        if not isinstance(J,dict) or not isinstance(J.get('itens'),list) or not J['itens'] or 'q' not in J['itens'][0]:continue
        mu=0
        for q in J['itens']:
            m=q['m'];ja=q.get('s') if not q.get('sr') else '';s=A.assunto(m,q,ja)
            if ja:tot+=1;cert+=A.assunto(m,q)==s
            T[m]+=1;S[m]+=bool(s)
            if s and not ja and random.random()<.004:AM.append(f"{m} > {s} | {(q.get('tx') or '')[-110:]} || {q['q'][:200]}")
            if s!=(q.get('s') or ''):
                mu=1;q.pop('s',0);q.pop('sr',0)
                if s:
                    q['s']=s
                    if not ja:q['sr']=1
        if mu:json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    open('robo/ass_rel.txt','w').write(f'conferência com as classificadas à mão: {cert} de {tot}\n'+'\n'.join(f'{m}: {S[m]} de {n}' for m,n in T.most_common())+'\n\n'+'\n'.join(AM));print('assuntos:',sum(S.values()),'de',sum(T.values()),'; conferência',cert,tot)
# caderno "com justificativa": a explicação da banca vem impressa junto da questão e entregava a resposta (NQ342017, 31/12)
JM=re.compile(r'_\s*(?:IN)?CORRET[AO]|\b(?:IN)?CORRETA\s*[.:]|[-–]\s?(?:Inc|C)orreta\s*\.|\*/|\bO item I+V? est[áa] (?:errado|certo|ERRADO|CERTO)|JUSTIFICATIVA')
JC=re.compile(r'\s*(?:[-–]\s*)?(?:_\s*)?(?:(?:IN)?CORRET[AO]\b\s*[.:_]?|[-–]\s?(?:Inc|C)orreta\s*\.|[-–]\s*(?:ERRAD|CERT)[OA]\b)[\s\S]*$')
JT=re.compile(r'\s+[-–]\s*\d{1,2}(?:\.\d+)*\.?\s+(?=[A-ZÀ-ÖØ-Ý])[\s\S]*$');JE=re.compile(r'\s+[-–]\s*(?:Errad|Cert)[oa]\.?\s*$')
RUIMT=re.compile(r'[\x01-\x08\x0e-\x1f\ue000-\uf8ff⎧⎨⎩⎛⎝⎞⎠⎡⎣⎤⎦]|√(?=\s|$|[.,;)])')
SIMB=dict(zip(map(ord,'\uf02d\uf02b\uf03d\uf0b7\uf0a7\uf0b4\uf0a3\uf0b3\uf0b0\uf070\uf0d7\uf0b1\uf061\uf062\uf044\uf06d\uf073\uf071\uf06c\uf020\uf0ae\uf0e0\uf0ce\uf0a5\uf0b9\uf0bb'),'−+=••×≤≥°π·±αβΔμσθλ →→∈∞≠≈'))
MATI=re.compile('[\U0001D400-\U0001D7FF]')
PARTI=re.compile(r'\(\s*[∙·×+=]|[∙·×+−=]\s*[),.;](?!\d)|^\d+\s+[A-ZÀ-ÖØ-Ý]|\b(?:é|por|de|igual a)\s*[.,;](?!\d)|=\s*$|=\s+(?:é|são|um|uma|e|que)\s|⌊\s*⌋|(?<!\n)\(\s*\)(?!\s*[A-ZÀ-Ý“\"])|\{[^{}]*$|(?:^|\n)\s*\d+ \d+ \d+\s*\n|\b\d+\s+\d+\s*$|^\s*[.,]\s*\d|^\s*$')
JN=re.compile(r'\s+[-–]\s*\d{1,2}(?:\.\d+)+\.?\s*$|(?<=\.)\s+[-–]\s*\d{1,2}\s*$')
DEPEN=re.compile(r'\b(?:figura|gr[áa]fico|imagem|circuito|tabela|quadro|diagrama|esquema|ilustra)',re.I);DETX=re.compile(r'\btexto\s+(?:C[BG]\s?)?\d+\s?[A-Z]\d|\b(?:do|no|ao|pelo) texto\b|\btexto (?:precedente|anterior|apresentado)|\b(?:first|second|third|fourth|last) (?:sentence|paragraph)|\bthe text\b|\b(?:CG)?\d{1,2}[A-Z]\d{1,2}(?:-[IVX]+)?\b|\b(?:primeiro|segundo|terceiro|quarto|quinto|sexto|último) parágrafo(?! d[oe]s? art)',re.I)
def justif():
    """limpa a justificativa impressa e o recorte de imagem que a mostrava; o que não se salva sai do site"""
    L={f['arq']:f for f in json.load(open('robo/auto_lista.json'))};R=[];sai=0;lim=0
    for f in sorted(glob.glob('questoes/*.json')):
        a=os.path.basename(f)[:-5]
        if a[:2] not in('a-','f-','u-','i-'):continue
        J=json.load(open(f));ju='JUSTIF' in L.get(a,{}).get('pdf','').upper();N=[];mu=0
        for q in J['itens']:
            if q.get('k'):N.append(q);continue
            a0=json.dumps(q)
            for k in('tx','q'):
                if q.get(k):q[k]=q[k].translate(SIMB)
            if q.get('o'):q['o']=[x.translate(SIMB) for x in q['o']]
            o=q.get('o');mot=''
            if ju:
                t=q.get('tx') or '';k=t.rfind('*/')
                if k>=0:t=re.sub(r'^[\s\-–]+','',t[k+2:])
                if len(t)<70 and not re.search(r'[.:;,?]',t) or JM.search(t):t=''
                if t!=(q.get('tx') or ''):
                    if t:q['tx']=t
                    else:q.pop('tx',0)
                if o:o[-1]=JN.sub('',JE.sub('',JT.sub('',JC.sub('',o[-1])))).strip()
                q['q']=re.split(r'\s*\bJUSTIFICATIVA',q['q'])[0].strip()
            h=(q.get('im') or [0,999])[1];T=' '.join([q.get('tx') or '',q['q'],*(o or [])])
            tirou=False
            if q.get('im') and ju:
                q.pop('im');tirou=True
                if DEPEN.search(q['q']) or re.search(r'(?<![\w.])(?:\d[\d.,]*%?\s+){5}',T):mot='depende da figura'
            if ju and not mot:
                dep=DETX.search(q['q']) and not q.get('tx')
                if dep:mot='texto só no caderno que traz a resposta'
                elif q.get('pg'):q.pop('pg')
            if not q.get('im'):
                if RUIMT.search(T):mot=mot or 'fórmula perdida'
                if MATI.search(T) and any(PARTI.search(x) for x in [q['q'],*(o or [])]):mot=mot or 'fórmula partida'
                if ju and JM.search(T):mot=mot or 'ainda tem justificativa'
                if tirou and not o and not re.search(r'[.!?…”"\')\]]\s*$',q['q']):mot=mot or 'enunciado cortado'
                if (ju or tirou) and o and (len(o) not in((5,) if ju else (4,5)) or not all(x.strip() for x in o) or len({x.strip() for x in o})<len(o)):mot=mot or 'alternativa'
            if json.dumps(q)!=a0 or mot:
                mu=1;lim+=1;R.append(f"{'DEFEITO '+mot if mot else 'LIMPA'} | {a} #{q['n']} | c={q.get('c')} | pg={q.get('pg')} | TX {(q.get('tx') or '')[:90]!r} | {q['q'][:150]!r} | {(o or [''])[-1][-110:]!r}")
            sai+=bool(mot);N.append(q)          # nada sai do site: o conserta.py acha a que tem defeito e traz o recorte do caderno
        if mu:J['itens']=N;json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    if R:open('robo/just_rel2.txt','w').write(f'{lim} mexidas, {sai} com defeito\n'+'\n'.join(R))
    print('justificativa:',lim,'mexidas,',sai,'com defeito')
LEI=re.compile(r'\b(?:lei|leis|decreto|constitui[çc][ãa]o|constitucional|STF|STJ|TST|s[úu]mula|jurisprud[êe]ncia|c[óo]digo (?:civil|penal|de processo|tribut)|r[ée]u|crime|penal|direito|jur[íi]dic[oa]s?|licita[çc][ãa]o|ato administrativo|tribut[áa]ri[oa]s?|mandado de seguran[çc]a|servidor p[úu]blico)\b',re.I)
def junta():
    import materia,cmd_mat,limpa
    recupera()
    L={f['arq']:f for a in('robo/auto_lista.json','robo/fgv_lista.json','robo/verbena_lista.json','robo/ieses_lista.json') if os.path.exists(a) for f in json.load(open(a))};FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};NV={}
    for f in glob.glob('saida/**/rel-*.txt',recursive=True):
        for a,r in json.load(open(f)).items():
            if not r.get('q') and FE.get(a,{}).get('q'):r={**FE[a],**({'rl':r['rl']} if r.get('rl') else {}),'v':r.get('v',VA),'aviso':r.get('e','')[-300:],'s':r.get('s',0)}   # a leitura nova falhou: fica a que já estava no ar
            FE[a]=r
    for f in glob.glob('saida/**/[afui]-*.json',recursive=True):NV[os.path.basename(f)[:-5]]=json.load(open(f))['itens']
    print(len(NV),'provas novas')
    if NV:
        LIM,M=materia.treina(print)
        for a,I in NV.items():
            if a in L and FE.get(a,{}).get('cg'):L[a]['cargo']=FE[a]['cg']
            ar=area(L[a]['cargo']) if a in L else '';dr=bool(re.search(r'advogad|procurador|jur[íi]dic|direito|delegad|ju[íi]z|promotor|defensor|judici[áa]ria$',L.get(a,{}).get('cargo',''),re.I));TX=[materia.txt(q) for q in I];OU=[materia.outra(t) for t in TX]
            for i,(q,(m,c)) in enumerate(zip(I,M.diz(TX))):
                if q.get('m'):continue
                h=len(LEI.findall(TX[i]));q['m']=cmd_mat.comando(q) or OU[i] or (m if c>=max(LIM,.9) and (h>=2 or dr and h) else '') or cmd_mat.comando(q,True) or (ar if ar and not h else '' if h else 'Conhecimentos específicos') or materia.DUV
            json.dump({'itens':I},open(f'questoes/{a}.json','w'),ensure_ascii=False,separators=(',',':'))
    for d in glob.glob('saida/**/img/*',recursive=True):
        a=os.path.basename(d);shutil.rmtree('questoes/img/'+a,ignore_errors=True);os.makedirs('questoes/img',exist_ok=True);shutil.move(d,'questoes/img/'+a)
    for a,m in EXC.items():FE[a]={'v':VA,'e':m}
    try:
        import conserta;conserta.aplica();conserta.espacos();conserta.acertos()
    except Exception as e:print('conserto: não rodou',repr(e)[:300]);open('robo/conserta_feito.txt','w').write('ERRO '+repr(e))
    try:justif()
    except Exception as e:print('justificativa: não rodou',repr(e)[:300]);open('robo/just_rel2.txt','w').write('ERRO '+repr(e))
    mot={}
    for f in sorted(glob.glob('questoes/*.json')):
        J=json.load(open(f))
        if not isinstance(J,dict) or not isinstance(J.get('itens'),list) or not J['itens'] or 'q' not in J['itens'][0]:continue
        a=os.path.basename(f)[:-5];N=[];mu=0
        if a[:2]=='a-':mu=bool(limpa.prova(J['itens']))
        for q in J['itens']:
            if q.get('tx') and re.match(r'(?:CONHECIMENTOS|ESPECÍFICOS|BÁSICOS|COMPLEMENTARES|GERAIS|ESPECIALIZADOS)\s',q['tx']):q['tx']=re.sub(r'^(?:(?:CONHECIMENTOS|ESPECÍFICOS|BÁSICOS|COMPLEMENTARES|GERAIS|ESPECIALIZADOS|E|--?)\s+)+(?=[A-ZÀ-Ú][a-zà-ú ])','',q['tx']);mu=1
            if q.get('im') or q.get('pg'):          # o texto da questão com imagem aparece nas listas e na busca: sem símbolo perdido
                t0=(q.get('tx'),q['q']);b=q['q'].replace('<R>','').replace('<L>','')
                if RUIMT.search(b):b=re.split(RUIMT,b)[0].strip(' ,.;:(=');b=b+' […]' if len(b)>24 else 'Questão com fórmula: veja a imagem do caderno.'
                q['q']=b.strip() or 'Veja a questão na imagem do caderno.'
                if q.get('tx'):
                    q['tx']=q['tx'].replace('<R>','').replace('<L>','').strip()
                    if RUIMT.search(q['tx']) and q.get('im') and not q.get('tv'):q.pop('tx')
                if q.get('im') and q.get('o'):q['o']=['' if RUIMT.search(x or '') else x for x in q['o']]
                mu|=(q.get('tx'),q['q'])!=t0
            r='' if q.get('k') else faxina(q,a[:2] in('a-','f-','u-','i-'));mu|=q.pop('_m',False);N.append(q)
            if r:mot[r]=mot.get(r,0)+1
        if mu:J['itens']=N;json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
        if a in FE and FE[a].get('q'):FE[a]['q']=len(N)
        if a in FE and not FE[a].get('q') and str(FE[a].get('e','')).startswith('sobrou pouco') and len(N)>=8:FE[a]={'v':VA,'n':len(N),'q':len(N)}
    print('faxina:',mot)
    for a,r in FE.items():
        if not r.get('q') and os.path.exists(f'questoes/{a}.json'):os.remove(f'questoes/{a}.json')
    for r in FE.values():          # relação de candidatos lida por engano: nenhum nome de pessoa fica guardado
        if re.search(r'\d{8,}, [A-ZÀ-Ú]',r.get('e') or ''):r['e']='não é caderno de prova'
    refaz(FE)
    json.dump(FE,open('robo/auto_feitas.json','w'),ensure_ascii=False,indent=0)
    try:materias()
    except Exception as e:print('matérias: não rodou',repr(e)[:300])
    try:matematica()
    except Exception as e:print('matemática: não rodou',repr(e)[:300])
    try:coerencia()
    except Exception as e:print('coerência: não rodou',repr(e)[:300])
    try:revisa()
    except Exception as e:print('revisão: não rodou',repr(e)[:300]);open('robo/revisa_rel.txt','w').write('ERRO '+repr(e))
    try:blocos()
    except Exception as e:print('blocos: não rodou',repr(e)[:400]);open('robo/blocos_rel.txt','w').write('ERRO '+repr(e))
    try:exames()
    except Exception as e:print('exames: não rodou',repr(e)[:300]);open('robo/exames_rel.txt','w').write('ERRO '+repr(e))
    try:materia_final()
    except Exception as e:print('matéria final: não rodou',repr(e)[:300]);open('robo/materia_final_rel.txt','w').write('ERRO '+repr(e))
    try:assuntos_todos()
    except Exception as e:print('assuntos: não rodou',repr(e)[:300])
    provas.indice()
    ok=[r for r in FE.values() if r.get('q')];er={}
    for r in FE.values():
        if r.get('e'):
            k=re.sub(r'\d+','#',re.sub(r".*problemas: \['",'',r['e']))[:60];er[k]=er.get(k,0)+1
    open('robo/auto_rel.txt','w').write(f"faxina: {mot}\n{len(L)} na lista, {len(FE)} lidas, {len(ok)} aprovadas, {sum(r['q'] for r in ok)} questões, {sum(r.get('im',0) for r in FE.values())} com recorte do caderno, {sum(r.get('pg',0) for r in FE.values())} com a página do caderno, {sum(r.get('v') in(VA,'f4','u5') for r in FE.values())} na leitura nova\n"+'\n'.join(f'{n} {k}' for k,n in sorted(er.items(),key=lambda x:-x[1])[:60])+'\n\n'+'\n'.join(f'{a} | {r["e"][-300:]}' for a,r in list(FE.items()) if r.get('e'))[:200000])
    print(open('robo/auto_rel.txt').read()[:1500])
if __name__=='__main__':
    c=sys.argv[1];lista() if c=='lista' else le(int(sys.argv[2]),int(sys.argv[3])) if c=='le' else junta()
