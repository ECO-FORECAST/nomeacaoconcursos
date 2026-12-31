"""Robô das provas do Instituto Verbena (UFG). Abre a lista de concursos da banca, a página "Provas e Gabaritos Finais" de cada um,
casa o caderno com o gabarito final do mesmo cargo (e confere o nome do cargo escrito nos dois PDFs) e separa as questões pelo desenho da página.
Uso: verbena.py lista | verbena.py le I N   (a publicação é a do auto.py junta)"""
import sys,re,os,html,json,time,glob,hashlib,difflib,subprocess,unicodedata,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas,auto,fgv
from auto import sem
from fgv import tira
B='https://sistemas.institutoverbena.ufg.br';V='u5';T0=time.time();LISTA='robo/verbena_lista.json';BANCA='Instituto Verbena'
def pega(u,t=45):
    time.sleep(1)
    for i in(1,2):
        try:
            with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=':/?&=%#+'),headers={'User-Agent':provas.UA}),timeout=t) as r:return r.read()
        except Exception as e:
            if i==2 or getattr(e,'code',0) in(400,403,404):raise
            time.sleep(6*i)
def txt(b):
    try:return b.decode('utf8')
    except UnicodeDecodeError:return b.decode('cp1252','ignore')
FORA=re.compile(r'\btestes?\b|sorteio|vestibular|\bsisu\b|\bppg\b|\bprpg\b|\bps\b|pos.?graduac|mestrado|doutorado|especializacao|\bmba\b|coremu|coreme|residencia|grau academico|portador|remanescente|ufginclui|cepae|estagi|educacao do campo|intercultural|licenciatura|graduacao|transferencia|enem|proficiencia|revalida|olimpiada|alunos especiais|bolsa|curso de|procampo|\bcurso\b|musica')
NAO=re.compile(r'discursiv|resposta|redac|espelho|ampliad|ledor|braile|libras|resultado|edital|retific|pratic|oral\b|recurso|justific|ficha|titulos|preliminar')
def lista():
    fgv.cidades();L=[];S=[];C=[];vistos=set()
    for y in range(2026,2009,-1):
        try:t=txt(pega(f'{B}/cms/home?ano_ps={y}'))
        except Exception as e:S.append(f'{y} '+repr(e)[:90]);continue
        op=re.search(r'<select[^>]*name="id_ps".*?</select>',t,re.S)
        for v,n in re.findall(r'<option[^>]*value="(\d+)"[^>]*>(.*?)</option>',op[0],re.S) if op else ():C.append((y,tira(n),v,''))
        for u,n in re.findall(r'<a[^>]*href="('+re.escape(B)+r'/20\d\d/[^"]+)"[^>]*>(.*?)</a>',t,re.S):C.append((y,tira(n),'',u))
    am=int(os.environ.get('AMOSTRA') or 0);C=[c for c in C if not FORA.search(sem(c[1])) or S.append('pulado: '+c[1][:90])]
    if am:C=C[::max(1,len(C)//am)]
    print(len(C),'concursos')
    def um(c):
        y,nome,v,u=c;L=[];S=[];t0=time.time()
        try:
            if v:
                t=txt(pega(f'{B}/cms/home?ano_ps={y}&id_ps={v}'));m=re.search(r'<a[^>]*href="([^"]+)"[^>]*>[^<]*(?:<[^a/][^>]*>[^<]*)*ir direto ao site',t,re.I)
                if not m:S.append(f'{y} sem o endereço do concurso: {nome[:90]}');return L,S
                u=urllib.parse.urljoin(B,html.unescape(m[1]))
            u=re.sub(r'^http:','https:',u.split('#')[0]).rstrip('/')+'/'
            if not u.startswith(B) or u in vistos:return L,S
            vistos.add(u);h=txt(pega(u))
            A=[(urllib.parse.urljoin(u,html.unescape(a)).replace('https://centrodeselecao.ufg.br/',B+'/').replace('http://centrodeselecao.ufg.br/',B+'/').replace('http://sistemas.','https://sistemas.'),tira(b)) for a,b in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',h,re.S|re.I)]
            P=[x for x in A if re.search(r'gabarito|prova',sem(x[0].split('/')[-1]+' '+x[1])) and re.search(r'\.html?$',x[0]) and re.search('provas_(?:e_)?gabaritos',x[0])]
            F=[x[0] for x in P if re.search(r'fina(?:l|is)|definitiv',sem(x[0].split('/')[-1]+' '+x[1]))];F=list(dict.fromkeys(F))
            chk=not F and any(re.fullmatch(r'\W*provas e gabaritos?\W*',sem(x[1])) for x in P)
            if chk:F=list(dict.fromkeys(x[0] for x in P if re.fullmatch(r'\W*provas e gabaritos?\W*',sem(x[1]))))
            if not F:S.append(f'{y} sem gabarito final: {nome[:80]} {u} | '+' / '.join(x[1][:40] for x in A if re.search('gabarit|prova',sem(x[1])))[:200]);return L,S
            n0=len(L)
            for pu in F:L+=[dict(f,chk=1) if chk else f for f in pagina(pu,y,nome,u,S)]
            if len(L)==n0:S.append(f'{y} nada casou: {nome[:80]} {F}')
        except Exception as e:S.append(f'{y} {nome[:70]} {u} '+repr(e)[:120])
        if time.time()-t0>40:S.append(f'   demorou {time.time()-t0:.0f} s: {nome[:60]} {u}')
        print(len(L),nome[:70],f'{time.time()-t0:.0f} s',flush=True);return L,S
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for a,b in ex.map(um,C):L+=a;S+=b
    D={};[D.setdefault(f['pdf'],f) for f in L];L=list(D.values())
    L.sort(key=lambda f:hashlib.sha1(f['arq'].encode()).hexdigest());L=auto.guarda(LISTA,L);json.dump(L,open(LISTA,'w'),ensure_ascii=False,indent=0);open('robo/verbena_fora.txt','w').write('\n'.join(S));print(len(L),'provas;',len(S),'de fora')
MIN=lambda s:re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]+',' ',re.sub(r'\((?:a|o|as|os)\)','',sem(s)))).strip()
ORG=[('ufscar|sao carlos','Universidade Federal de São Carlos (UFSCar)'),('sebrae','Sebrae (Goiás)'),('cotec','Cotec (Colégios Tecnológicos de Goiás)'),('escolas? do futuro','Escolas do Futuro de Goiás'),('filarmonica','Orquestra Filarmônica de Goiás'),('tribunal de justica.*goias|\\btj.?go','Tribunal de Justiça de Goiás'),('defensor publico|defensoria','Defensoria Pública de Goiás'),(r'\bifg\b|instituto federal de goias','Instituto Federal de Goiás (IFG)'),('instituto federal goiano|\\bif goiano','Instituto Federal Goiano'),(r'tecnico.administrativ\w*.*\bufg\b|^concurso.*\bufg\b|universidade federal de goias','Universidade Federal de Goiás (UFG)'),(r'\bufj\b|federal de jatai','Universidade Federal de Jataí (UFJ)'),(r'\bufcat\b|federal de catalao','Universidade Federal de Catalão (UFCAT)')]
def orgao(t):
    """CONCURSO PÚBLICO DA PREFEITURA MUNICIPAL DE CARMO DO RIO VERDE - GO -> Prefeitura de Carmo do Rio Verde"""
    for r,n in ORG:
        if re.search(r,sem(t)):return n
    s=re.sub(r'\s*[-–/]?\s*\(?(?:20\d\d|N\.?º.*|EDITAL.*)\)?\s*$','',t,flags=re.I).strip(' -–/');s=re.sub(r'\s*[-–/]\s*(?:GO|MT|MS|MG|TO|SP|BA|DF)$','',s)
    if s.isupper() or sum(c.isupper() for c in s)>len(s)*.5:s=' '.join(w if re.fullmatch(r'[A-Z]{2}|[A-Z]*(?:/[A-Z]{2})',w) and w not in('DA','DE','DO','EM','NO','NA') else w.lower() if sem(w) in auto.MIN else w[:1].upper()+w[1:].lower() for w in s.split())
    o=fgv.orgao(s);o=re.sub(r'\s*[-–/(]\s*(?:GO|Go|[A-Z]{2})\)?$','',o).strip(' -–/');o=re.sub(r'^Munic[íi]pio de ','Prefeitura de ',o);o=re.sub(r'^(Prefeitura|C[âa]mara) Municipal d[eo] ',r'\1 de ' if ' do ' not in o[:26] else r'\1 do ',o)
    o=o.replace('Câmara de ','Câmara Municipal de ')
    if not re.match(r'Prefeitura|C[âa]mara',o) and re.sub(r'^(?:o |a )','',sem(o)) in fgv.CID:o='Prefeitura de '+o          # CONCURSO PÚBLICO CIDADE OCIDENTAL
    return o
def pagina(pu,y,nome,site,S):
    """cadernos e gabaritos da página de provas, casados pelo nome do cargo e pelo nível"""
    t=re.sub(r'<!--.*?-->','',txt(pega(pu)),flags=re.S);sec=niv='';dia='';CD=[];GB=[];org=orgao(nome);uf='São Paulo' if 'UFSCar' in org else 'Goiás' if any(org==n for _,n in ORG) or re.match('Prefeitura|Câmara',org) and not re.search(r'[/–-]\s*(?!GO)[A-Z]{2}\b',nome) else fgv.estado(org,nome)
    h=re.search(r'<title>(.*?)</title>',t,re.S)
    for m in re.finditer(r'<a[^>]*href="([^"]+?\.pdf)[^"]*"[^>]*>(.*?)</a>|<(h\d|p|div|span|strong|b|legend|button|summary|th|td|li|label)\b[^>]*>([^<]{3,90})<',t,re.S|re.I):
        if not m[1]:
            x=tira(m[4]);s=sem(x)
            if re.search(r'gabarito',s) and len(s)<70:sec='g' if not NAO.search(s) else 'n';niv=''
            elif re.fullmatch(r'\W*(?:cadernos? de )?(?:provas?|questoes)\b.{0,40}',s):sec='p' if not NAO.search(s) else 'n';niv=''
            elif NAO.search(s) and len(s)<70:sec='n'
            k=re.search(r'(?:nivel|ensino)\s+(superior|medio|fundamental|tecnico|alfabetizado)',s)
            if k:niv={'superior':'Superior','medio':'Médio','tecnico':'Médio'}.get(k[1],'Fundamental')
            continue
        a=urllib.parse.urljoin(pu,html.unescape(m[1]).replace('\\','/'));a=re.sub(r'^https?://(?:centrodeselecao\.ufg\.br|sistemas\.institutoverbena\.ufg\.br)',B,a);b=tira(m[2]);sa=sem(urllib.parse.unquote(a));d=sa.split('/')[-2];fn=sa.split('/')[-1][:-4]
        if NAO.search(d+' '+fn+' '+sem(b)):continue
        tp='g' if 'gabarito' in d else 'p' if re.match(r'(?:provas?|cadernos?)',d) else sec
        if tp=='g':GB.append((b,a,niv))
        elif tp=='p' and re.search(r'[A-Za-z]{3}',b):CD.append((b,a,niv))
    R=[];cod=re.sub(r'[^a-z0-9]+','-',sem(urllib.parse.unquote(site.split('/')[-2]))).strip('-')[:46].strip('-')
    for b,a,nv in CD:
        if len(b)>110:continue
        X=[g for g in GB if MIN(g[0])==MIN(b)];pasta=lambda z:re.sub(r'\D','',urllib.parse.unquote(z).split('/')[-2])
        if len(X)>1:X=[g for g in X if g[2]==nv] or X
        if len(X)>1:X=[g for g in X if pasta(g[1])==pasta(a)] or X
        if not X:
            Z=sorted(((difflib.SequenceMatcher(None,MIN(g[0]),MIN(b)).ratio(),g) for g in GB),key=lambda z:-z[0])
            if Z and Z[0][0]>.9 and (len(Z)<2 or Z[1][0]<Z[0][0]-.03) and re.findall(r'\b(?:[ivx]+|\d+)\b',MIN(Z[0][1][0]))==re.findall(r'\b(?:[ivx]+|\d+)\b',MIN(b)):X=[Z[0][1]]
        if len({g[1] for g in X})!=1:S.append(f'{y} {org}: {b[:60]}: {len(X)} gabaritos');continue
        cg=auto.nomeia(re.sub(r'\s+[-–]\s+',', ',b));car,at=fgv.carreira(org,cg)
        f=dict(arq=f"u-{y%100}-{cod}-{hashlib.sha1(a.encode()).hexdigest()[:5]}",nome=f'{BANCA}, {y}, {org}, {cg}',banca=BANCA,org=org,ano=y,dt='',cargo=cg,nivel=nv or auto.nivel(cg) or ('Superior' if re.match(r'Profissional de Educa|Prof\b',cg) else ''),at=at,pag=pu,pdf=a,gab=X[0][1],car=car,uf=uf)
        if not f['nivel']:f.pop('nivel')
        R.append(f)
    return R
CEDO=r'(?:Leia|Observe|Considere|Analise|Examine|Para responder|As? quest(?:ão|ões)|Texto\b|Use |Utilize|Com base|O (?:texto|caso|quadro|gr[áa]fico)|A (?:figura|tabela|imagem))'
FONTE=re.compile(r'Dispon[íi]vel em|Acesso em|\[?\(?Adaptado|\bFonte:|<https?|\bIn: |(?:^|[.!?”"\]>] )\W*[A-ZÀ-Ý][A-ZÀ-Ý’\'-]{2,}(?: [A-ZÀ-Ý]{2,})*, [A-ZÀ-Ý](?:\.|[a-zà-ú]+)|\b[A-ZÀ-Ý][\w ]{2,24}: [A-ZÀ-Ý0-9][^.:;]{2,40}, (?:19|20)\d\d\b')
QQ=re.compile(r'\W*QUEST[ÃA]O\W+0?(\d{1,3})\W*$',re.I)
CAB=re.compile(r'(?:L[ÍI]NGUA |MATEM[ÁA]TICA|RACIOC[ÍI]NIO|CONHECIMENTOS |NO[ÇC][ÕO]ES |LEGISLA[ÇC][ÃA]O|ATUALIDADES|INFORM[ÁA]TICA|HIST[ÓO]RIA|DIREITO|ADMINISTRA[ÇC][ÃA]O|REALIDADE|FUNDAMENTOS|POL[ÍI]TICAS)[A-ZÀ-Ý ,/–-]*$')
liga=lambda a,b:a+'\u2060'+b if re.search(r'\w-$',a) and re.match(r'[A-Za-zÀ-ú]',b) else (a+' '+b).strip()
FIMP=re.compile(r'^\W*(?:PROVA (?:DISCURSIVA|DE REDA|ESCRITA|DISSERT)|REDA[ÇC][ÃA]O\b|QUEST(?:ÃO|ÕES) DISCURSIVA|FOLHA DE|INSTRU[ÇC][ÕO]ES)')
REC={}
def itens(pdf,N,NA):
    I=[];cur=None;cmd=[];n=0;EV=[];COL=[];uc=None;alt=0;pula=0;PG=provas.palavras(pdf);H=sorted(round(w[3]-w[1],1) for W,P in PG[1:9] for w in P if len(w[4])>3 and 60<w[1]<780);cor=H[len(H)//2] if H else 11;FT={}
    for W,P in PG[1:]:
        P=[w for w in P if 42<(w[1]+w[3])/2<792]+[w for _,l in provas.linhas([w for w in P if 792<=(w[1]+w[3])/2<804]) for w in l if not re.search(r'IV/UFG|\w_\w|^\W*\d{0,3}\W*$|(?:Superior|M[ée]dio|T[ée]cnico|Fundamental)$',' '.join(z[4] for z in l))]
        if not P:continue
        LN=provas.linhas(P);cruza=sum(any(w[0]<W/2-3 and w[2]>W/2+3 for w in l) for _,l in LN)/max(1,len(LN));uma=cruza>.3
        for c in((0,) if uma else (0,1)):
            C=[w for w in P if uma or ((w[0]+w[2])/2>=W/2)==bool(c)]
            if not C:continue
            col=provas.linhas(C);gs=sorted(round(b[0]-a[0],1) for a,b in zip(col,col[1:]) if 6<b[0]-a[0]<18);mg=max(cor*.95,min(gs[len(gs)//2],cor*1.6)) if gs else cor*1.1;xs=sorted(l[0][0] for _,l in col);L=xs[len(xs)//12];ci=len(COL);COL.append((C[0][5],L-5,42,W-20 if c or uma else W/2-1,805));yp=None;fb=40
            for y,l in col:
                x=l[0][0]-L;t=' '.join(w[4] for w in l);h=max(w[3]-w[1] for w in l);y0=min(w[1] for w in l);gap=(y-yp) if yp is not None else 0;yp=y;f0=fb;fb=max(w[3] for w in l)
                if y0<66 and re.search(r'IV/UFG|INSTITUTO VERBENA|CS/UFG|CONCURSO P[ÚU]BLICO$|PROCESSO SELETIVO$',t):yp=None;continue
                if CAB.match(t) and (cur is None or len(cur['o'])==NA) and x<60:cur=None;cmd=[];uc=None;continue
                if (cur is None or len(cur['o'])==NA) and re.fullmatch(r'\W*Quest(?:ões|ão)\s+(?:de\s+)?\d+\s*(?:a|à|e)\s*\d+\W*',t,re.I):cur=None;cmd=[];uc=None;continue
                m=QQ.match(t)
                if m:
                    if int(m[1])!=n+1 or n>=N:
                        if n>=N:return I,EV,COL
                        raise ValueError(f'depois da questão {n} vem a {m[1]}')
                    n+=1;cur={'n':n,'q':'','o':[]};I.append(cur);EV.append(('i',n,ci,y0));cur['_c']=uc if cmd else None;cur['tx']='\n'.join(cmd);cmd=[];alt=0;pula=0;continue
                if re.match(r'\W*(?:RASCUNHO|ESPAÇO PARA RASCUNHO|ÁREA (?:LIVRE|PARA RASC))',t):EV.append(('r',0,ci,y0));cur=None;cmd=[];uc=None;pula=1;continue
                if n>=N and FIMP.match(t):EV.append(('r',0,ci,y0));return I,EV,COL
                if pula and not re.match(CEDO,t):continue
                pula=0;a=re.match(r'\(([A-E])\)',t)
                if cur is not None and a and a[1]=='ABCDE'[len(cur['o']):][:1] and len(cur['o'])<NA and x<12 and cur['q']:
                    cur['o'].append(re.sub(r'^\([A-E]\)\s*','',t));alt=1
                    if gap>cor*4.2:cur['_f']='figura'
                    while len(cur['o'])<NA:
                        k=re.search(r'(?:^|\s)\('+'ABCDE'[len(cur['o'])]+r'\)\s*',cur['o'][-1])
                        if not k:break
                        z=cur['o'].pop();cur['o']+=[z[:k.start()].strip(),z[k.end():].strip()]
                    continue
                if cur is not None:
                    meio=alt and re.match(r'[a-zà-ú]',t) and not re.search(r'[.;:!?]$',cur['o'][-1])          # a alternativa parou no meio da frase
                    novo=len(cur['o'])==NA and not meio and (gap>mg*1.45 or re.match(CEDO,t) and x<8) or alt and x<12 and bool(re.match(r'(?:Leia|Observe|Considere|Analise|Use|Utilize)\b.{0,60}(?:responder|quest(?:ão|ões))',t))
                    if not novo:
                        if alt:
                            if gap>cor*2.6:cur['_f']='leitura'
                            cur['o'][-1]=liga(cur['o'][-1],t);continue
                        if gap>cor*4.2 and cur['q']:cur['_g']=1
                        ant=cur['q'].split('\n')[-1];col_=not cur['q'] or gap<mg*1.22 or gap<mg*1.6 and not re.search(r'[.:;?!”"’)\]]$',ant)
                        if FONTE.search(t) or cur.get('_fo')==1 and h<cor*.93 and gap<mg*1.45:cur['_fo']=1;FT[n]=(ci,fb)          # fim da fonte: daqui em diante é o comando
                        elif cur.get('_fo') and cur['_fo']==1:cur['_fo']=2;cur['q']+='\n@@\n'+t;continue
                        lst=re.match(r'(?:[IVX]+\s*[.)–-]|[-•–]\s|\d\s*[.)]\s|\(\s*\))',t)
                        cur['q']=liga(cur['q'],t) if cur['q'] and col_ and not lst else cur['q']+('\n' if cur['q'] else '')+t;continue
                    cur=None;cmd=[]
                if not cmd:uc=len(EV);EV.append(('c',0,ci,min(y0,f0+4)))
                cmd.append(t) if not cmd or gap>=mg*1.3 else cmd.__setitem__(-1,liga(cmd[-1],t))
                r=re.search(r'quest(?:ões|ão)\s+(?:de\s+(?:n[úu]meros?\s+)?)?0?(\d{1,3})\s*(?:a|à|e|até|,)\s*(?:a\s+)?0?(\d{1,3})',' '.join(cmd),re.I)
                if r:REC[int(r[1]),int(r[2])]=uc
    itens.ft=FT;return I,EV,COL
itens.ft={}
def prova(pdf,N,NA):
    REC.clear();itens.ft={};I,EV,COL=itens(pdf,N,NA);FT=itens.ft;T=[]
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
        if q.pop('_fo',0):          # texto, tirinha ou foto com a fonte embaixo: é de outro autor. Fica só o comando
            P=q['q'].split('\n@@\n');q['tx']=(q['tx']+'\n'+'\n'.join(P[:-1])).strip() if len(P)>1 else q['tx'];q['q']=P[-1].strip() if len(P)>1 else q['q'];q['_t']=1
            if len(P)<2:q['_f']='leitura'
            q.pop('_g',0);G[n]=T[pos[n]][0][0];ft=FT.get(n)
            if ft:
                pg=COL[ft[0]][0];k=next((i for i,z in enumerate(S[n]) if z[0]==pg and abs(z[1]-COL[ft[0]][1])<1),None)
                if k is not None:z=S[n][k];S[n]=([(z[0],z[1],max(z[2],ft[1]+2),z[3],z[4])] if z[4]-ft[1]>8 else [])+S[n][k+1:]
        elif q.pop('_g',0):q['_f']=q.get('_f') or 'figura'
        q['q']=re.sub(r'\n?@@\n?','\n',q['q']).strip()
        if not q['tx']:q.pop('tx')
    return I,(R,S,G)
le_txt=lambda p,*a:subprocess.run(['pdftotext',*a,'-enc','UTF-8',p,'-'],capture_output=True,text=True).stdout
def gabarito(b,final=True):
    """(nome do cargo escrito no gabarito, {questão: letra})"""
    open('/tmp/g.pdf','wb').write(b);t=le_txt('/tmp/g.pdf','-layout');g={};num=None;top=[]
    if re.search(r'gabarito\s+preliminar',t,re.I) and not re.search(r'gabarito\s+(?:final|definitivo)',t,re.I):raise ValueError('gabarito preliminar')
    if not final and not re.search(r'gabarito\s+(?:oficial\s+)?(?:final|definitivo)|(?:final|definitivo)\s+gabarito|p[óo]s.?recurso',t,re.I):raise ValueError('não diz se o gabarito é o final')
    lg=re.search(r'(?m)(?:^|\s{2,})\W*\*+\W*([A-Za-zÀ-ÿ]{4}[^\n]{3,80})',t);alt=bool(lg and re.search(r'altera|retific|mud|corrig|troca',lg[1],re.I))
    for l in t.split('\n'):
        w=re.sub(r'(?<=[A-E]) ?\*|\* ?(?=[A-E]\b)','',l).split() if alt else l.split()
        if w and all(re.fullmatch(r'\d{1,3}',x) for x in w) and [int(x) for x in w]==list(range(int(w[0]),int(w[0])+len(w))):
            if int(w[0]) in g:raise ValueError('dois quadros no gabarito')
            num=[int(x) for x in w];continue
        if num and w:
            if len(w)==len(num) and all(re.fullmatch(r'[A-E]|[X*#]+|N|ANULADA',x,re.I) for x in w):g.update(zip(num,(x.upper() for x in w)))
            elif re.search('[A-E]',l):raise ValueError('linha do gabarito não lida: '+l.strip()[:60])
            num=None
        elif not g and w:top.append(' '.join(w))
    return ' '.join(top),g
def capa():
    """nome do cargo, data e quadro de disciplinas da capa do caderno"""
    W,P=provas.palavras('/tmp/pdf.pdf')[0];LN=provas.linhas(P);k=' '.join(w[4] for _,l in LN for w in l);D=re.findall(r'\b(\d\d)/(\d\d)/(20\d\d)\b',k);F=[];xf=0
    for y,l in LN:          # linha com a faixa: "01 a 10"
        m=re.search(r'(?:^|\s)0?(\d{1,3}) [aà] 0?(\d{1,3})$',' '.join(w[4] for w in l))
        if m and int(m[1])<int(m[2]) and len(l)>=3:F.append([y,int(m[1]),int(m[2]),[]]);xf=l[-3][0]
    if F:
        ys=[r[0] for r in F];cab=next((y for y,l in LN if re.search('DISCIPLINA|QUEST[ÕO]ES$',' '.join(w[4] for w in l)) and ys[0]-60<y<ys[0]),ys[0]-28)
        for y,l in LN:
            if not cab+2<y<ys[-1]+24:continue
            s=' '.join(w[4] for w in l if w[2]<xf);r=min(F,key=lambda r:abs(r[0]-y))
            if s and not re.search('SOMENTE|LEIA|INSTRU',s):r[3].append(s)
    return k,('-'.join(D[0][::-1]) if D else ''),[(' '.join(r[3]),r[1],r[2]) for r in F]
def disciplina(s):
    s1=sem(s)
    if re.search(r'especific|legislac',s1) and not re.search(r'transito',s1):return ''
    if re.search(r'saude|\bsus\b',s1) and not re.search('atualidade|historia',s1):return 'Saúde Pública'
    if re.search(r'atualidade|conhecimentos gerais|realidade|historia.*geografia|goias',s1):return 'Atualidades e Conhecimentos Gerais'
    m=fgv.titulo(s)
    if m:return m
    for r,n in((r'^(?:lingua )?portugues','Língua Portuguesa'),(r'raciocinio','Raciocínio Lógico'),(r'^matematica','Matemática'),(r'informatica','Informática'),(r'\bsus\b|saude (?:publica|coletiva)|sistema unico','Saúde Pública'),(r'pedagog|didatic|fundamentos da educacao','Conhecimentos Pedagógicos')):
        if re.search(r,s1):return n
    return ''
def bate(cargo,texto):
    """o nome do cargo da página tem de estar escrito no PDF"""
    A=[w for w in MIN(cargo).split() if len(w)>2 and w not in('para','das','dos','area','cargo')];Z=set(MIN(texto).split())
    if not A:return True
    ok=sum(w in Z or any(difflib.SequenceMatcher(None,w,z).ratio()>.86 for z in Z if abs(len(z)-len(w))<3) for w in A);return ok/len(A)>=.75
VOC={}
def vocab(t):
    if not VOC:
        for a in sorted(glob.glob('questoes/*.json'))[::60][:90]:
            for w in re.findall(r'[A-Za-zÀ-ÿ]{3,}(?:-[A-Za-zÀ-ÿ]+)*',open(a,errors='ignore').read()):w=w.lower();VOC[w]=VOC.get(w,0)+1
        VOC['']=1
    for w in re.findall(r'[A-Za-zÀ-ÿ]{3,}(?:-[A-Za-zÀ-ÿ]+)*',re.sub(r'-\s','-\u2060 ',t)):w=w.lower();VOC[w]=VOC.get(w,0)+1
CLIT=set('se lo la los las me te nos vos lhe lhes o a os as na no'.split());PREF=set('pós pré pró recém bem mal meio ex vice sem auto anti contra extra infra inter intra micro mini multi semi sobre sub super ultra além aquém guarda médico técnico sócio físico não'.split())
def junta_hifen(t):
    """palavra partida no fim da linha: "gestacio-nal" vira gestacional; "refere-se" e "médico-hospitalar" ficam"""
    def f(m):
        a,b=m[1],m[2];j=(a+b).lower();h=(a+'-'+b).lower()
        if '-' in a or b[0].isupper() or b.lower() in CLIT:return a+'-'+b
        if VOC.get(j,0)>=1 and VOC.get(j,0)>=VOC.get(h,0):return a+b
        if VOC.get(h,0) or a.lower() in PREF or VOC.get(a.lower(),0)>2 and VOC.get(b.lower(),0)>2:return a+'-'+b
        return a+b
    t=re.sub(r'([A-Za-zÀ-ÿ-]+)-\u2060([A-Za-zÀ-ÿ]+)',f,t).replace('\u2060','')
    return DUPLA.search(t) and t or re.sub('[\U0001D400-\U0001D7FF]',lambda m:unicodedata.normalize('NFKC',m[0]),t)
DUPLA=re.compile('([\U0001D400-\U0001D7FF])\\1')
CASO=re.compile(r'\b(?:casos?|situa[çc][ãa]o|paciente|empresa|servidor(?:a|es)?|balan[çc]\w+|lan[çc]amento|saldos?|sexo (?:masculino|feminino)|anos de idade|Art(?:igo)?\.? ?\d)\b',re.I)
ARTE=re.compile(r'\b(?:poemas?|poesia|versos?|estrofe|can[çc][ãa]o|letra d[ae]|m[úu]sica|cr[ôo]nica|conto|romance|charge|tirinha|tira|quadrinhos?|cartum|meme|propaganda|an[úu]ncio)\b',re.I)
LING=('Língua Portuguesa','Língua Inglesa','Língua Espanhola')
def separa(q):
    """texto que é de outra pessoa (crônica, poema, letra, reportagem) não é copiado: fica o comando, e o botão leva à página do caderno.
    1 = o texto estava antes da questão; 2 = estava dentro dela"""
    T=q.get('tx') or '';n=len(T.split());cs=bool(CASO.search(T[:260]));x=0
    if T and (re.search(r'\bTexto\s+(?:\d|[IVX]+)\b',T) or FONTE.search(T) or q.get('m') in LING or ARTE.search(T[:300]) or n>45 and not cs):x=1
    P=[p for p in q['q'].split('\n') if p.strip()];L=re.match(r'\W*(?:Leia|Observe|Considere|Analise|Examine)\b[^\n]{0,90}',q['q'])
    if not x and L and not CASO.search(L[0]):
        k=sum(len(p.split()) for p in P[1:-1]) if len(P)>2 else 0;sab=re.search(r'\b(?:textos?|trechos?|fragmento|excerto|relato|reportagem|not[íi]cia|manchete|depoimento|cita[çc][ãa]o)\b',L[0]) or ARTE.search(L[0])
        if len(P)>2 and (ARTE.search(L[0]) and k>8 or q.get('m') in LING and k>25 or sab and k>45 and not CASO.search(' '.join(P[1:-1])[:200])):q['q']=P[-1];x=2
        elif len(P)<3 and sab and (len(q['q'].split())>70 or ARTE.search(L[0]) and len(q['q'].split())>45):
            z=re.split(r'(?<=[.!?”"\]]) (?=[A-ZÀ-Ý])',P[-1])[-1]
            q['q']=z if 25<len(z)<420 else 'Leia o texto no caderno da prova e responda.';x=2
    if x:q['tx']='Texto de outro autor. Acesso em: caderno.'
    return x
def uma(f):
    b=pega(f['gab']);assert b[:5]==b'%PDF-','gabarito não é PDF';top,g=gabarito(b,not f.get('chk'))
    if not g or sorted(g)!=list(range(1,max(g)+1)):raise ValueError(f'gabarito com buraco ({len(g)})')
    if not bate(f['cargo'],top):raise ValueError('gabarito de outro cargo: '+top[-90:])
    N=max(g);b=pega(f['pdf']);assert b[:5]==b'%PDF-','não é PDF';open('/tmp/pdf.pdf','wb').write(b);t=re.sub(r'\s+',' ',le_txt('/tmp/pdf.pdf'))
    if re.search(r'(?:proibid|vedad)[^.]{0,80}reprodu[çc]|reprodu[çc][^.]{0,80}(?:proibid|vedad)',t,re.I):raise ValueError('a banca proíbe a reprodução')
    cp,dt,F=capa()
    if not bate(f['cargo'],cp):raise ValueError('caderno de outro cargo: '+cp[:120])
    NA=5 if any(x=='E' for x in g.values()) or len(re.findall(r'\(E\) ',t))>N*.6 else 4;provas.NA[0]=NA;I,cortes=prova('/tmp/pdf.pdf',N,NA)
    if len(I)!=N:raise ValueError(f'{len(I)} questões de {N}')
    TR=set();NC=set();vocab(le_txt('/tmp/pdf.pdf','-layout'))
    for q in I:
        x=g[q['n']]
        if x in 'ABCDE':q['c']='ABCDE'.index(x)
        else:q.update(anu=1,c=None)
        m=next((disciplina(s) if z-a<10 or not disciplina(s).startswith('Atual') else '' for s,a,z in F if a<=q['n']<=z),'')
        if m:q['m']=m
        q['q']=junta_hifen(q['q']);q['o']=[junta_hifen(o) for o in q['o']]
        if q.get('tx'):q['tx']=junta_hifen(q['tx'])
        if DUPLA.search(q['q']+' '.join(q['o'])):q['_f']='leitura'
        if q.pop('_t',0):TR.add(q['n'])
        if len(q['o'])!=NA or not all(q['o']) or len(q['q'])<8 or re.search(r'[A-Za-zÀ-ú]-\W*$',q['q']) or any(re.search(r'[a-zà-ú]{2}-$',o) for o in q['o']):q['_f']='leitura'
        x=separa(q)
        if x:
            TR.add(q['n'])
            if x==2:NC.add(q['n'])
    rl=sum(q.get('_f')=='leitura' for q in I)
    if rl>max(6,N//4):raise ValueError(f'{rl} questões mal lidas')
    OP={q['n']:(q['q'],list(q['o'])) for q in I};LE={q['n'] for q in I if q.get('_f')!='leitura'};I,k=auto.completa(f,I,cortes)
    for q in I:          # o comando que se lê bem não precisa de recorte só porque o texto da outra pessoa ficou de fora
        n=q['n']
        if n in TR and n in LE and q.get('im') and q.get('pg') and all(OP[n][1]) and not auto.EST.search(' '.join([OP[n][0],*OP[n][1]])):
            q.pop('im');q['o']=OP[n][1];k['im']-=1
            try:os.remove(f"saida/img/{f['arq']}/{n}.webp")
            except OSError:pass
    for q in I:          # o recorte levaria junto o texto do outro autor
        if q['n'] in NC and q.get('im'):
            q.pop('im');k['im']-=1;q['pg']=q.get('pg') or cortes[2].get(q['n']) or 1;q['o']=OP[q['n']][1] if q['n'] in LE else ['']*NA
            try:os.remove(f"saida/img/{f['arq']}/{q['n']}.webp")
            except OSError:pass
    return I,dict(k,q=len(I),**({'dt':dt} if dt else {}))
def le(i,n):
    L=json.load(open(LISTA));FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};os.makedirs('saida',exist_ok=True);mx=int(os.environ.get('LOTE') or 9999);tmax=int(os.environ.get('TMAX') or 3000);R={}
    D=[f for f in L if FE.get(f['arq'],{}).get('v')!=V][i::n]
    if mx<9999:D=D[::max(1,len(D)//mx)][:mx]
    print(len(D),'para esta máquina')
    for f in D:
        if time.time()-T0>tmax:break
        r=dict(v=V)
        try:
            I,k=uma(f);r.update(k);json.dump({'itens':I},open(f"saida/{f['arq']}.json",'w'),ensure_ascii=False,separators=(',',':'))
        except Exception as e:r['e']=(repr(e) if not isinstance(e,(ValueError,AssertionError)) else str(e))[:240]
        R[f['arq']]=r;json.dump(R,open(f'saida/rel-u{i}.txt','w'),ensure_ascii=False)
    ok=[r for r in R.values() if r.get('q')];print(f"{len(R)} lidas, {len(ok)} aprovadas, {sum(r['q'] for r in ok)} questões, {time.time()-T0:.0f} s")
    for a,r in R.items():
        if r.get('e'):print(a,r['e'])
def ficha(p,r):
    """a data da capa do caderno vale mais que o ano da pasta"""
    d=r.get('dt') or ''
    if d and abs(int(d[:4])-p['ano'])<2:p['dt']=d;p['ano']=int(d[:4]);p['nome']=f"{p['banca']}, {p['ano']}, {p['org']}, {p['cargo']}"
    return p
if __name__=='__main__':
    c=sys.argv[1];lista() if c=='lista' else le(int(sys.argv[2]),int(sys.argv[3]))
