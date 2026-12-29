"""Fila por descrição: desde 2025 o Cebraspe dá nome em código aos arquivos, então caderno e gabarito definitivo são casados pela descrição.
Lê robo/fila_eventos.json e escreve robo/fila_cargos.txt (pares achados) e robo/fila_pares.txt (o que ficou sem par). Não publica nada."""
import json,re,subprocess,time,unicodedata,urllib.request,urllib.parse
UA='NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)';T0=time.time();O=[];S=[]
def pega(u,t=60):
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t) as r:return r.read()
def pdf(c,a):
    time.sleep(1);b=pega(f'https://cdn.cebraspe.org.br/concursos/{c}/arquivos/{urllib.parse.quote(a)}',90)
    if b[:5]!=b'%PDF-':raise ValueError('não é PDF')
    open('/tmp/f.pdf','wb').write(b);return subprocess.run(['pdftotext','-layout','/tmp/f.pdf','-'],capture_output=True,text=True).stdout
def nk(x):
    x=unicodedata.normalize('NFD',x.upper()).encode('ascii','ignore').decode()
    x=re.sub(r'E? *GABARITOS? (OFICIA(L|IS) )?PRELIMINAR(ES)?.*|GABARITOS? (OFICIA(L|IS) )?DEFINITIVOS?|COM JUSTIFICATIVAS?|CADERNOS? DE|PROVAS? OBJETIVAS?|\(P1\)',' ',x)
    return re.sub(r'[^A-Z0-9]+',' ',x).strip()
RUIM=re.compile(r'ADAPTAD|AMPLIAD|LEDOR|BRAILE|DISCURSIVA|PROVA ORAL|PADR[ÃA]O|T[ÍI]TULOS|PR[ÁA]TICA|VLIBRAS',re.I)
E=re.compile(r'\b(lei|leis|artigo|constitui[çc][ãa]o|constitucional|STF|STJ|jurisprud[êe]ncia|c[óo]digo|judicial|direito|jur[íi]dic[oa]|r[ée]u|penal|processual|crime|contrato|licita[çc][ãa]o|tribut[áa]ri[oa]|servidor)\b',re.I)
um=lambda t,n:re.sub(r'\s+',' ',t).strip()[:n].replace('|','/')
# de onde o site da banca tira a lista de concursos (para a busca automática)
try:
    h=pega('https://www.cebraspe.org.br/concursos/em-andamento/').decode('utf8','ignore')
    J=[urllib.parse.urljoin('https://www.cebraspe.org.br/',s) for s in re.findall(r'<script[^>]+src="([^"]+)"',h)]
    for s in J:
        if 'cebraspe' not in s:continue
        try:t=pega(s).decode('utf8','ignore')
        except Exception:continue
        for m in list(re.finditer(r'eventos?[/"\'?`]|apis\.cebraspe',t))[:25]:S.append('JS '+s[-50:]+' :: '+um(t[max(0,m.start()-110):m.end()+130],250))
    for m in list(re.finditer(r'apis\.cebraspe',h))[:8]:S.append('HTML :: '+um(h[max(0,m.start()-110):m.end()+150],270))
except Exception as e:S.append('lista: '+repr(e)[:120])
def grava():
    open('robo/fila_cargos.txt','w').write('\n'.join(O));open('robo/fila_pares.txt','w').write('\n'.join(S))
for c in json.load(open('robo/fila_eventos.json')):
    if time.time()-T0>3000:S.append('TEMPO: parou em '+c);break
    try:j=json.loads(pega('https://apis.cebraspe.org.br/cebraspe/eventos/'+c))
    except Exception as e:S.append(c+' '+repr(e)[:80]);continue
    A=[(x.get('descricaoArquivo') or '',x.get('nomeArquivo') or '',(x.get('dataArquivoObj') or '')[:10]) for x in j.get('arquivosGabarito') or []]
    A=[a for a in A if a[1].lower().endswith('.pdf') and not RUIM.search(a[0])]
    G=[a for a in A if re.search('DEFINITIVO',a[0],re.I)];C=[a for a in A if not re.search(r'DEFINITIVO|JUSTIFICATIVAS? DE|^\W*GABARITO',a[0],re.I)]
    S.append('EV '+c+' | '+str(j.get('eventoAno'))+' | '+'; '.join(f"{x.get('idArea')} {x.get('area')}" for x in j.get('eventoCargos') or [])[:1800]+f' | {len(G)} gabaritos, {len(C)} cadernos')
    for d,g,dt in G:
        P=[a for a in C if nk(a[0])==nk(d)] or ([a for a in C] if len(G)==1 and len(C)==1 else [])
        if not P:S.append('  sem par: '+um(d,120)+' ['+nk(d)[:60]+'] >> '+' ; '.join(um(a[0],80) for a in C)[:500]);continue
        P.sort(key=lambda a:a[2]);d2,p,dp=P[-1]
        if re.search(r'B[ÁA]SICOS|GERAIS',d,re.I):S.append('  parte geral: '+um(d,100));continue
        try:
            t=pdf(c,p);w=len(t.split()) or 1;y=t.find('CONHECIMENTOS ESPEC',len(t)//40);J=len(re.findall('JUSTIFICATIVA',t,re.I))
            rp=re.search(r'[^.!]{0,50}\breprodução\b[^.]{0,90}\.',re.sub(r'\s+',' ',t))
            q=len(re.findall(r'^\s*QUEST[ÃA]O \d+',t,re.M|re.I));ds=round(1000*len(E.findall(t))/w)
            cap=um(t[:1500],330);jj=re.search('JUSTIFICATIVA',t,re.I);jx=um(t[max(0,jj.start()-200):jj.end()+200],400) if jj else ''
            tg=pdf(c,g);N=[int(x) for x in re.findall(r'\b\d{1,3}\b',' '.join(x for x in tg.split('\n') if re.match(r'\s*(Item|Quest)',x)))];N=[x for x in N if x]
            ap=re.search(r'Aplica[çc][ãa]o:?\s*([\d/]+)',tg+t);cg=re.search(r'CARGO[^\n]*',tg)
            O.append('|'.join([c,um(d,110),um(d2,110),p,g,dp,f'direito {ds}',f'itens {min(N)}-{max(N)}' if N else 'itens ?',f'QUESTÃO {q}',ap[1] if ap else '',um(cg[0],140) if cg else '',f'just {J} {jx}',um(rp[0],150) if rp else '',cap]))
        except Exception as e:O.append('|'.join([c,um(d,110),p,g,'erro '+repr(e)[:90]]))
    grava()
grava();print(len(O),'pares;',len(S),'avisos;',round(time.time()-T0),'s')
