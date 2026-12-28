"""Procura provas para a fila: lê a lista pública de concursos do Cebraspe, abre cada caderno que tem gabarito definitivo,
anota o cargo escrito na capa e o quanto o texto fala de Direito. Só escreve robo/fila.txt; não publica nada."""
import json,os,re,subprocess,time,urllib.request
UA='NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)';T0=time.time()
def pega(u,t=60):
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t) as r:return r.read()
FL='robo/fila.txt';ja={}
if os.path.exists(FL):
    for l in open(FL):
        c=l.rstrip('\n').split('|')
        if len(c)>=8:ja['|'.join(c[:2])]=l.rstrip('\n')
tem={x['pdf'].split('/')[-1].upper() for x in json.load(open('robo/provas_lista.json'))}
FORA=re.compile(r'adaptad|ampliad|b[áa]sic|gerais|complementar|discurs|ledor|brail|forma[çc][ãa]o|engenh|inform[áa]tica|sistemas|tecnologia|programa[çc]|psic|enferm|odont|sa[úu]de|m[ée]dic|contab|estat[íi]st|biblio|arquiv|servi[çc]o social|suporte|_C[BGE]\d|_0[2-9]\.pdf$|curso|resid[êe]n|professor|pedagog|libras|qu[íi]mic|f[íi]sic|biolog|farm[áa]c|nutri|veterin|agron|geolog|arquitet',re.I)
E=re.compile(r'\b(lei|leis|art|artigo|constitui[çc][ãa]o|constitucional|STF|STJ|TST|jurisprud[êe]ncia|c[óo]digo|judicial|judici[áa]ri[oa]|direito|jur[íi]dic[oa]|r[ée]u|penal|processual|crime|contrato|licita[çc][ãa]o|tribut[áa]ri[oa]|servidor|administra[çc][ãa]o p[úu]blica|a[çc][ãa]o|recurso)\b',re.I)
EV=json.load(open('robo/fila_eventos.json'));O=[];err=[];n=0
for c in EV:
    if time.time()-T0>3000:err.append('tempo: parou em '+c);break
    try:j=json.loads(pega('https://apis.cebraspe.org.br/cebraspe/eventos/'+c))
    except Exception as e:err.append(c+' '+repr(e)[:80]);continue
    if not O and not err:print(list(j)[:40])
    A=[(x.get('nomeArquivo') or '',x.get('descricaoArquivo') or '') for x in j.get('arquivosGabarito') or []];N={a.upper():a for a,_ in A}
    for g,d in A:
        m=re.match(r'gab_?definitivo_(.+)$',g,re.I)
        if not m or FORA.search(g+' '+d):continue
        p=N.get(m[1].upper()) or N.get('MATRIZ_'+m[1].upper())
        if not p:
            err.append('sem par: '+c+'|'+g+'|'+d[:80]+' >> '+', '.join(a for a,_ in A if not re.search('gab|just',a,re.I))[:600]);continue
        if p.upper() in tem:continue
        k=c+'|'+p
        if k in ja:O.append(ja[k]);continue
        try:
            time.sleep(1);b=pega(f'https://cdn.cebraspe.org.br/concursos/{c}/arquivos/{urllib.request.quote(p)}',90)
            if b[:5]!=b'%PDF-':raise ValueError('não é PDF')
            open('/tmp/f.pdf','wb').write(b);t=subprocess.run(['pdftotext','-layout','/tmp/f.pdf','-'],capture_output=True,text=True).stdout
        except Exception as e:err.append(k+' '+repr(e)[:80]);continue
        w=len(t.split()) or 1;cap=[re.sub(r'\s+',' ',l).strip() for l in t.split('\f')[0].split('\n')];cap=[l for l in cap if l and len(l)<110][:14]
        q=len(re.findall(r'^\s*QUEST[ÃA]O \d+',t,re.M|re.I));O.append('|'.join([k,g,d.replace('|','/').replace('\n',' ')[:150],str(round(1000*len(E.findall(t))/w)),str(w),str(q),' ~ '.join(x.replace('|','/') for x in cap)[:420]]));n+=1
        if n%25==0:open(FL,'w').write('\n'.join(O));print(n,k,flush=True)
F={'|'.join(o.split('|')[:2]) for o in O};O+=[l for k,l in ja.items() if k not in F]
open(FL,'w').write('\n'.join(O));open('robo/fila_erros.txt','w').write('\n'.join(err));print(len(O),'cadernos;',n,'novos;',len(err),'erros')
