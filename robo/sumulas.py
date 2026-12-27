"""Súmulas e normas da OAB, sempre lidas na página do próprio tribunal ou da OAB."""
import re,os,json,time,sys,subprocess,io,unicodedata
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
PDF={'stj':'https://scon.stj.jus.br/docs_internet/jurisprudencia/tematica/download/SU/Verbetes/VerbetesSTJ.pdf','tst':'https://www.tst.jus.br/documents/d/guest/livro-precedentes-trabalhistas-v182025',
     'ced':'https://www.oab.org.br/publicacoes/AbrirPDF?LivroId=0000004085','rgoab':'https://www.oab.org.br/publicacoes/AbrirPDF?LivroId=0000004095'}
HTM={'tse':'https://www.tse.jus.br/legislacao/codigo-eleitoral/sumulas/sumulas-do-tse','stm':'https://www.stm.jus.br/servicos-stm/juridico/sumulas'}
def baixa(g,u):
    """primeiro como programa comum; se o site recusar, pelo próprio navegador do robô"""
    try:import pypdf,requests
    except ImportError:
        subprocess.run([sys.executable,'-m','pip','install','-q','pypdf','requests'],check=True);import pypdf,requests
    b=b'';er=[]
    try:
        q=requests.get(u,timeout=90,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'});er.append(q.status_code);b=q.content if q.ok else b''
    except Exception as e:er.append(repr(e)[:80])
    if b[:4]!=b'%PDF':
        try:q=g.request.get(u,timeout=90000);er.append(q.status);b=q.body()
        except Exception as e:er.append(repr(e)[:80])
    if b[:4]!=b'%PDF':raise RuntimeError(f'não é PDF: {er} {b[:60]!r}')
    baixa.b=b
    return '\n'.join(p.extract_text() or '' for p in pypdf.PdfReader(io.BytesIO(b)).pages)
AMOSTRA={'tjsp':'https://www.tjsp.jus.br/Download/SecaoDireitoPublico/pdf/SumulasEnunciados/SumulasSTFEnunciados_1_a_736.pdf'}
TESTE={'res225':'https://juslaboris.tst.jus.br/bitstream/handle/20.500.12178/251919/2025_res0225.pdf?sequence=1&isAllowed=y','tjba':'https://tjba.jus.br/juizadosespeciais/wp-content/uploads/2025/10/precedentes_vinculantes_STF_STJ_TST.pdf','sv_a':'https://juris.damasio.com.br/sumulas/stf-vinculante','sv_b':'https://modeloinicial.com.br/lei/129813/sumulas-vinculantes-stf','sv_c':'https://www.legjur.com/sumula/stf-vinculante','tst_b':'https://modeloinicial.com.br/lei/129815/sumulas-tst','tse_b':'https://modeloinicial.com.br/lei/130532/sumulas-tse','stm':'https://www.stm.jus.br/jurisprudencia/sumulas','dudh':'https://www.unicef.org/brazil/declaracao-universal-dos-direitos-humanos'}
FN=r'(?:Alterad|Ver |Vide|Inserid|Inclu[ií]d|Em vigor|Revogad|Regulament|Publicad|Acrescid|Suprimid|Reda[cç]|Disp|Cf|Resolu|Provimento|Renumerad|O |A |Nova|Decis|S[uú]mula|Mantid|Texto|Conforme|Transform|Atual|NR|Lei|Declarad|Suspens|Interpreta|Consulta|Norma|No |Na |Sobre|Aprovad|Convertid|Restabelec)'
def notas(pags,cab):
    """tira cabeçalho, número da página e notas de rodapé; a nota volta para o lugar em que é chamada"""
    n=1;out=[];N={}
    for t in pags:
        L=[re.sub(r'[ \t]+',' ',l).strip() for l in t.split('\n')];L=[l for l in L if not re.search(cab,l) and not re.fullmatch(r'\d{1,3}',l)]
        k=next((i for i,l in enumerate(L) if re.match(str(n)+r'\s+'+FN,l)),None);c=L if k is None else L[:k]
        if k is not None:
            for l in L[k:]:
                m=re.match(str(n)+r'\s+(?='+FN+')',l)
                if m:N[n]=l[m.end():];n+=1
                elif l and n-1 in N:N[n-1]+=' '+l
        out.append(c)
    T='\n\x0c\n'.join('\n'.join(c) for c in out);pos=0;fal=[]
    for k in sorted(N):
        m=re.compile(r'(?<=[A-Za-zÀ-ú.;:,)”"º])'+str(k)+r'(?=[\s.,;:)]|$)').search(T,pos)
        if not m:fal.append(k);continue
        a=T[max(0,m.start()-60):m.start()].split('\n')[-1];tit=not re.search(r'[a-zà-ú]{3}',a)
        nota='' if tit else ' ('+N[k].strip().rstrip('.')+')';T=T[:m.start()]+nota+T[m.end():];pos=m.start()+len(nota)
    return T,len(N),fal
def junta(T):
    """refaz os parágrafos quebrados em linhas pelo PDF"""
    ini=re.compile(r'^(Art\. ?\d|§ ?\d|Par[aá]grafo [uú]nico|CAP[IÍ]TULO|T[IÍ]TULO|SE[CÇ][AÃ]O|[IVXLC]+ ?[-–] |[a-z]\) |ANEXO)');out=[];vaz=True;ult=0;pag=False
    for l in T.split('\n'):
        l=l.strip()
        if l=='\x0c':pag=True;continue
        if not l:vaz=True;continue
        a=out[-1] if out else '';fim=bool(re.search(r'([.;:”"]|\(NR\)|\))$|; e$',a)) or not a;novo=False
        if ini.match(l):
            m=re.match(r'^Art\. ?(\d[\d.]*)',l)
            if m:x=int(m[1].replace('.','') or 0);novo=x in(ult,ult+1) and (fim or vaz or a.isupper()) or x==1 and (fim or vaz or a.isupper());ult=x if novo else ult
            else:novo=fim or vaz or a.isupper()
        elif re.fullmatch(r'(CAP[IÍ]TULO|T[IÍ]TULO|SE[CÇ][AÃ]O|SUBSE[CÇ][AÃ]O) [IVXLC]+(-[A-Z])?\d*',a):novo=True
        elif vaz and not pag:novo=fim or a.isupper() or l.isupper()
        elif a.isupper() and not l.isupper():novo=True
        if novo or not out:out.append(l)
        else:out[-1]=a+('' if re.search(r'[a-zà-ú]-$',a) else ' ')+l
        vaz=False;pag=False
    return out
def paginas(g,u):
    import io
    baixa(g,u);import pypdf
    return [p.extract_text() or '' for p in pypdf.PdfReader(io.BytesIO(baixa.b)).pages]
def grava(S,rel,lid,sigla,nome,url,it,grupo,rot,dia,tipo=None,av=''):
    import leis
    json.dump(dict(id=lid,itens=it),open(f'lei-{lid}.json','w'),ensure_ascii=False,separators=(',',':'))
    f=leis.ficha(lid,sigla,nome,url,it,av,dia)
    f['tipo']=tipo or 'norma'
    S['leis']=[x for x in S['leis'] if x['id']!=lid]+[f];G=next((G for G in S['grupos'] if G['nome']==grupo),None)
    if not G:
        G=dict(nome=grupo,itens=[]);k=next((i for i,x in enumerate(S['grupos']) if x['nome'].startswith('Leis especiais')),len(S['grupos']));S['grupos'].insert(k,G)
    v=next((i for i in G['itens'] if i[3]==lid),None)
    if v:v[:]=[nome,rot,url,lid]
    else:G['itens'].append([nome,rot,url,lid])
OAB={'ced':('CED','Código de Ética e Disciplina da OAB',r'^C[OÓ]DIGO DE [EÉ]TICA E DISCIPLINA – Resolu','Resolução 2/2015 da OAB'),'rgoab':('Regulamento Geral da OAB','Regulamento Geral do Estatuto da Advocacia',r'^REGULAMENTO GERAL\s*$','Regulamento de 1994, atualizado')}
def oab(g,S,rel,dia):
    import leis
    for k,(sg,nome,cab,rot) in OAB.items():
        try:
            T,n,fal=notas(paginas(g,PDF[k]),cab);L=junta(T);i=next((i for i,l in enumerate(L) if re.match(r'^REGULAMENTO GERAL DO ESTATUTO',l)),0) if k=='rgoab' else 0
            sob=re.findall(r'.{25}[a-zà-ú.;)”][1-9]\d{0,2}(?=[\s.,;])',re.sub(r'(?i)\bart\.\d+|n\.\d+|p\.\d+|\d[.,/]\d+','',T));rel.append(f'    sobras {k}: {sob[:12]}')
            open(f'robo/bruto/{k}_limpo.txt','w').write('\n'.join(L));it,pr,q,av=leis.processa('\n'.join(L[i:]),nome=nome,lid=k)
            for a in it or []:
                if a.get('n')=='decreto':a['r']='Resolução que aprovou este Código'
            na=[a['n'] for a in it or [] if 'n' in a]
            rel.append(f'{"OK" if not pr else "REPROVADA"}  {nome} [{len(na)} partes, até {na[-1:] }] notas {n}, sem lugar {fal[:12]} {pr[:5]} {q[:6]} {av}')
            if not pr:grava(S,rel,k,sg,nome,PDF[k],it,'Normas da OAB',rot,dia,av=av)
        except Exception as e:
            import traceback;rel.append(f'OAB {k}: {traceback.format_exc()[-500:]}')
def stj(g,S,rel,dia):
    L=[]
    for t in paginas(g,PDF['stj']):
        L+=[re.sub(r'\s+',' ',l).strip() for l in t.split('\n')]
    L=[l for l in L if l and not re.match(r'^(scon\.stj|https?:|Enunciados das$|S[uú]mulas do STJ$|\d{1,3}$)',l)];X={};c=None
    for l in L:
        m=re.match(r'^\W*S[UÚ]MULA (?:N\.? ?)?(\d{1,3})\b\s*(?:VEJA MAIS)?\s*(.*)$',l)
        if m and 'VEJA MAIS' in l or m and not m[2] and int(m[1]) not in X:c=X.setdefault(int(m[1]),[]);l=m[2]
        l=l.replace('VEJA MAIS','').strip()
        if c is not None and l:c.append(l)
    f=[n for n in range(1,max(X)+1) if n not in X];it=[];pr=[]
    for n in sorted(X):
        t=' '.join(X[n]);t=re.sub(r'(?<=[a-zà-ú])- (?=(se|lhe|lo|la|los|las|lhes|á|ão|ia|iam)\b)','-',t);s=re.search(r'\(S[UÚ]MULA (CANCELADA|REVOGADA|ALTERADA|REVISADA)\)',t)
        P=re.sub(r'\s*(\((?:S[UÚ]MULA \d+, )?(?:CORTE ESPECIAL|PRIMEIRA SE|SEGUNDA SE|TERCEIRA SE)[^()]*(?:\([^()]*\)[^()]*)*\)|\(S[UÚ]MULA (?:CANCELADA|REVOGADA|ALTERADA|REVISADA)\)|S[UÚ]MULA (?:REVISADA|CANCELADA|REVOGADA|ALTERADA):?|REDA[CÇ][AÃ]O ANTERIOR[^:]{0,60}:?)\s*',r'\n\1\n',t);P=[x.strip() for x in P.split('\n') if x.strip() and not re.fullmatch(r'\(S[UÚ]MULA \w+\)',x.strip())]
        for i in range(len(P)-1,0,-1):
            if re.fullmatch(r'(S[UÚ]MULA \w+|REDA[CÇ][AÃ]O ANTERIOR[^:]*):?',P[i-1]):P[i-1:i+1]=[P[i-1].rstrip(':')+': '+P[i]]
        it.append(dict(n=str(n),r=s[1].lower() if s else '',t=P))
        if len(t)<40 or not re.search('julgad|DJ',t):pr.append(f'{n}: {t[:80]}')
    rel.append(f'{"OK" if not f and len(pr)<6 else "REPROVADA"}  Súmulas do STJ: {len(X)}, até a {max(X)}, faltam {f[:10]}, estranhas {len(pr)} {pr[:6]}');rel.append('    situação: '+', '.join(a['n']+' '+a['r'] for a in it if a['r']))
    for n in(676,630,545,470,366,348,174,152,91,1):
        a=next((a for a in it if a['n']==str(n)),None);rel.append(f'    {n}: '+' | '.join(a['t'])[:420] if a else f'    {n} -')
    if not f and len(pr)<6:grava(S,rel,'sstj','Súmula STJ','Súmulas do STJ','https://scon.stj.jus.br/SCON/sumstj/',it,'Súmulas','Superior Tribunal de Justiça',dia,'sum')
SIT={3:'superada',4:'cancelada',152:'revogada',274:'revogada',301:'cancelada',359:'alterada',388:'revogada',394:'cancelada',563:'cancelada',584:'cancelada',599:'cancelada',619:'revogada'}   # lista do STF conferida em 27/12/2026
BAIXA=set('lei leis penal civil comercial eleitoral tributário militar processo economia polícia administração decreto decretos regulamento regimento sentença juiz tribunal tribunais juízo réu autor acórdão recurso ação imposto taxa contribuição município'.split())-{'município','juizado'}
SIG=set('icm icms ipi iof itbi iss isqn clt cpc inps iapi iapc iapb iapetc inss fgts cofap sesi sesc senai senac dner dnocs cacex bndes stf stj tst tfr df cf oab ibc rffsa pis cpmf ir ii coap sumoc petrobrás cnj trt'.split())
PAL=re.compile(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*|\d[\d.,/ºª-]*|[^\sA-Za-zÀ-ÿ\d]+")
def caixa():
    """aprende nas leis do site como cada palavra se escreve no meio da frase"""
    import glob,collections
    U=collections.defaultdict(collections.Counter);D=collections.defaultdict(collections.Counter)
    for f in glob.glob('lei-*.json'):
        if f=='lei-sstf.json':continue
        for a in json.load(open(f))['itens']:
            if 'n' not in a:continue
            for t in a['t']:
                if t[:1] in '#¦' or t.isupper():continue
                W=PAL.findall(t)
                for x,y in zip(W,W[1:]):
                    if y[0].isalpha() and x not in('.',';',':','!','?','-','–','“','"','(',').',').-','”') and not re.fullmatch(r'[IVXLC]+|[a-z]',x):
                        U[y.lower()][y]+=1
                        if x[0].isalpha():D[x.lower(),y.lower()][y]+=1
    return U,D
def minusculas(t,U,D,duv):
    P=PAL.findall(t);pos=0;ini=True;ant='';r=''
    for i,w in enumerate(P):
        k=t.index(w,pos);r+=t[pos:k];pos=k+len(w)
        if w[0].isalpha():
            l=w.lower();c=None;q=D.get((ant,l))
            if q and sum(q.values())>=3 and q.most_common(1)[0][1]/sum(q.values())>.6:c=q.most_common(1)[0][0]
            elif U.get(l):
                c=U[l].most_common(1)[0][0]
                if c!=l and U[l][c]/sum(U[l].values())<.75 and U[l][l]:c=l
                if sum(U[l].values())<2:duv.add(c)
            else:c=l;duv.add(w)
            if c!=l and l in BAIXA and not ((l in('penal','civil','comercial','eleitoral','tributário','militar') and re.search(r'Código (de Processo )?$',r) or l=='processo' and r.endswith('Código de '))):c=l
            if l=='processo' and r.endswith('Código de '):c='Processo'
            if l in('penal','civil','comercial','eleitoral','tributário','militar') and re.search(r'Código (de Processo )?$',r):c=l[0].upper()+l[1:]
            if l in('tribunal','tribunais') and (re.search(r'(Supremo|Superior|Superiores) $',r) or re.match(r'\s+(DE (JUSTIÇA|CONTAS|ALÇADA)|REGIONA|SUPERIOR|FEDERAL|PLENO)',t[pos:])):c=l.capitalize()
            if l in SIG or re.fullmatch(r'[IVX]{2,}',w):c=w
            if l in('lei','decreto','decreto-lei') and i+1<len(P) and P[i+1][0].isdigit():c=l[0].upper()+l[1:]
            if ini:c=c[0].upper()+c[1:]
            r+=c;ini=False;ant=l
        else:
            r+=w;ini=w[-1]=='.' and (w[0].isdigit() or ant not in('art','arts','n','nº','p','dec','inc','d','l')) or ini and not w[0].isdigit()
            if w!=',':ant=''
    return r+t[pos:]
def sstf(g,S,rel,dia):
    L=[re.sub(r'\s+',' ',l).strip() for t in paginas(g,AMOSTRA['tjsp']) for l in t.split('\n')];X={};OB={};c=None
    for l in L:
        m=re.fullmatch(r'S[uú]mula (\d{1,3})(?: ?\(.*\))?',l)
        if m and int(m[1])==len(X)+1:c=X.setdefault(int(m[1]),[]);continue
        if re.match(r'Observa',l) and X:c=OB.setdefault(len(X),[]);continue
        if c is not None and OB.get(len(X)) is c and re.match(r'S[uú]mula \d',l):c.append(l);continue
        if re.match(r'(Fonte de Publica|Refer[eê]ncia Legis|Legisla|Precedente|Data de|Indexa|Veja|Acórd|S[uú]mula \d)',l):c=None
        if c is not None and l and l!='Supremo Tribunal Federal' and not re.fullmatch(r'\d{1,3}/\d{3}',l):c.append(l)
    f=[n for n in range(1,737) if len(' '.join(X.get(n,[])))<25];U,D=caixa();duv=set();it=[]
    for n in sorted(X):
        t=re.sub(r'(?i) ?\((vide observa[cç][aã]o|cancelada|revogada|alterada|superada)\)','',' '.join(X[n]));t=re.sub(r'(?<=[A-ZÀ-Ú])- (?=(SE|LHE|LO|LA|LOS|LAS|LHES|Á|ÃO|O|A)\b)','-',t);it.append(dict(n=str(n),r=SIT.get(n,''),t=[minusculas(t,U,D,duv) if sum(x.isupper() for x in t)>.6*sum(x.isalpha() for x in t) else t]))
    import collections
    M=collections.Counter(w for a in it for w in re.findall(r'(?<=[a-zà-ú,] )[A-ZÀ-Ú][\wÀ-ÿ-]+',a['t'][0]));rel.append('    maiúsculas no meio: '+' '.join(f'{w}{c}' for w,c in M.most_common()));rel.append('    observações: '+' | '.join(f'{n}: '+' '.join(x)[:230] for n,x in OB.items() if n in SIT or 'bserva' in ' '.join(X[n]).lower()))
    rel.append(f'{"OK" if len(X)==736 and not f else "REPROVADA"}  Súmulas do STF: {len(X)}, curtas ou vazias {f[:15]}');rel.append('    palavras sem apoio nas leis: '+' '.join(sorted(duv))[:6000])
    for n in(1,4,14,18,145,231,266,279,346,359,394,473,523,619,621,690,711,718,736):
        a=next((a for a in it if a['n']==str(n)),None);rel.append(f'    {n}: '+' | '.join(a['t'])[:400] if a else f'    {n} -')
    for a in it:
        o=' '.join(OB.get(int(a['n']),[])).strip(' -')
        if o and len(o)<1800 and o[-1] in '.")”':a['nota']='Observação do STF: '+re.sub(r'\s+- (?=[A-ZÀ-Ú])',' ',o)
        elif o:rel.append(f"    observação cortada {a['n']}: {o[-90:]}")
    if len(X)==736 and not f:grava(S,rel,'sstf','Súmula STF','Súmulas do STF','https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=30',it,'Súmulas','Supremo Tribunal Federal, 1 a 736',dia,'sum',av='O STF publicou estes enunciados em letras maiúsculas. Aqui estão em minúsculas, para facilitar a leitura. As palavras são as mesmas.')
def amostra(g,rel):
    for k,u in TESTE.items():
        try:
            if '.pdf' in u:t=baixa(g,u)
            else:s=g.goto(u,wait_until='domcontentloaded').status;time.sleep(2);t=g.evaluate('()=>document.body.innerText');rel.append(f'TESTE {k}: resposta {s}')
            open(f'robo/bruto/{k}.txt','w').write(t);N=sorted({int(x) for x in re.findall(r'(?i)s[uú]mula (?:vinculante )?(?:n[ºo.° ]*)?(\d{1,3})\b',t)});rel.append(f'TESTE {k}: {len(t)} letras, súmulas citadas {len(N)} {N[:3]}..{N[-3:]}');m=re.search(r'(?i)s[uú]mula (?:vinculante )?(?:n[ºo.° ]*)?(?:11|13)\b',t);rel.append('   '+repr(t[(m.start() if m else 0):(m.start() if m else 0)+700]))
        except Exception as e:rel.append(f'TESTE {k}: {e!r}'[:200])
SVC={'tjsp':'https://www.tjsp.jus.br/Download/SecaoDireitoPublico/pdf/SumulasEnunciados/SumulasVinculantesSTF.pdf','conjur':'https://www.conjur.com.br/wp-content/uploads/2023/09/sumulasvincu.pdf','prev':'https://www.gov.br/previdencia/pt-br/assuntos/rpps/legislacao-dos-rpps/informes-tecnicos/InformeTcnicon12026SmulasVinculantesdoSTFsobrePrevidnciaSocialeServidoresPblicos.pdf',
     'damasio':'https://juris.damasio.com.br/sumulas/stf-vinculante','direitohd':'https://www.direitohd.com/sumulasvinculantesstf','tjba':TESTE['tjba']}
# conferidas na página do STF, uma a uma
SVF={63:'O tráfico privilegiado (art. 33, § 4º, da Lei 11.343/2006) não configura crime hediondo, afastando-se a aplicação dos parâmetros mais rigorosos de progressão de regime e de livramento condicional.'}
CAB=r'S[UÚuú]MULAS?(?:[ -]+VINCULANTES?)?(?:[ -]+(?:DO )?(?:STF|TSE))?[ -]*(?:N\.?\s?[ºo°.]*\s*)?(\d{1,2})(?!\d|[./]\d)(?: DO STF)?(\s*\((?:cancelada|revogada)\))?'
def enunciados(T,cab,lim,fim):
    """corta o texto corrido em cada cabeçalho de súmula; devolve as versões que cada número teve"""
    T=re.sub(r'[ \t\xa0]+',' ',T);M=[m for m in re.finditer(r'(?im)(?:^|(?<=[.)\]”"] )) *'+cab+r'(?= *(?:[-–:.]|\n|$))',T) if 1<=int(m[1])<=lim];X={}
    for k,m in enumerate(M):
        x=T[m.end():M[k+1].start() if k+1<len(M) else m.end()+1500];x=re.sub(r'\s+',' ',x).strip(' -–:.');x=re.split(fim,x)[0].strip()
        if len(x)>30:X.setdefault(int(m[1]),[]).append(x if x[-1] in '.”"' else x+'.')
    return X
FIMSV=r'(?i)\(Veja o Debate|Legisla[cç][aã]o correlata|Notas?:|Jurisprud[eê]ncia:|STF-VINC|\d\d/\d\d/\d{4}|Fonte de Publica|Data de (?:Aprova|Publica)|Precedente|Observa[cç]|DJe|http|Refer[eê]ncia|LEGISLA[CÇ][AÃ]O'
def fontes(g,R,C,cab,lim,fim):
    F={}
    for k,u in C.items():
        try:
            if '.pdf' in u or 'bitstreams' in u:T=baixa(g,u);s=200
            else:
                s=g.goto(u,wait_until='domcontentloaded').status;time.sleep(3)
                for _ in range(12):g.evaluate('()=>window.scrollTo(0,document.body.scrollHeight)');time.sleep(.4)
                g.evaluate("()=>document.querySelectorAll('[role=tabpanel],.tab-pane,[hidden]').forEach(e=>{e.hidden=false;e.style.display='block'})");T=g.evaluate('()=>document.body.innerText')
            open(f'robo/bruto/f_{k}.txt','w').write(T);F[k]=enunciados(T,cab,lim,fim);R.append(f'{k}: resposta {s}, {len(T)} letras, {len(F[k])} súmulas {sorted(F[k])[:3]}..{sorted(F[k])[-2:]}')
        except Exception as e:R.append(f'{k}: {e!r}'[:200])
    return F
def cruza(F,ofi,lim,R,nome):
    """só passa o enunciado que aparece igual, letra por letra, em duas fontes diferentes"""
    it={}
    for n in range(1,lim+1):
        V=[(k,x) for k,X in F.items() for x in X.get(n,[])]
        if n in ofi:V.insert(0,('oficial',ofi[n]))
        W=[(k,x) for k,x in V if any(k2!=k and nm(x2)==nm(x) for k2,x2 in V)];W=[(k,x) for k,x in W if not x.isupper()] or W
        if W and (n not in ofi or nm(W[0][1])==nm(ofi[n])):it[n]=W[0][1]
        else:R.append(f'  {nome} {n} SEM PAR: '+' || '.join(f'{k}: {x[:330]}' for k,x in V))
    return it
def arruma(t):
    t=re.sub(r'(\d|\bn)\.º',r'\1º',t);t=re.sub(r'(?<=[ao] )constituição(?= estadual)','Constituição',t);return re.sub(r'(?<=[ao] )constituição(?=[ .,;])','Constituição',t)
SVN={9:('cancelada','Observação do STF: A Súmula Vinculante 9 foi cancelada no julgamento conjunto da PSV 60 e da PSV 64 (DJe de 04/11/2025).'),30:('publicação suspensa',''),17:('','Observação do STF: Veja Constituição Federal de 1988, art. 100, § 1º (redação original) e art. 100, § 5º (redação dada pela Emenda Constitucional nº 62/2009).')}
def sv(g,S,rel,dia):
    """texto lido na base de jurisprudência do STF (sv_stf.txt); as cópias de fora só servem para achar erro meu e súmula nova"""
    import difflib
    X={int(l.split('|',1)[0]):l.split('|',1)[1].strip() for l in open('robo/sv_stf.txt') if '|' in l};R=[];F=fontes(g,R,{k:SVC[k] for k in('conjur','damasio','direitohd')},CAB,90,FIMSV);ig=0
    for n,x in sorted(X.items()):
        V=[(difflib.SequenceMatcher(None,nm(x),nm(y)).ratio(),k,y) for k,Y in F.items() for y in Y.get(n,[])]
        if not V:R.append(f'SV {n}: sem outra cópia');continue
        r,k,y=max(V)
        if r==1:ig+=1;continue
        a,b=x.split(),y.split();R.append(f'SV {n} ({k} {r:.3f}): '+'; '.join(f"STF[{' '.join(a[i:j])}] cópia[{' '.join(b[u:v])}]" for o,i,j,u,v in difflib.SequenceMatcher(None,a,b).get_opcodes() if o!='equal')[:600])
    nova=sorted({n for Y in F.values() for n in Y if n>max(X)});R.insert(0,f'Vinculantes: {len(X)} do STF, {ig} idênticas a uma cópia; números acima de {max(X)} nas cópias: {nova}');open('robo/rel_sv.txt','w').write('\n'.join(R));rel.append(R[0])
    it=[dict(n=str(n),r=SVN.get(n,('',''))[0],t=[x]) for n,x in sorted(X.items())]
    for a in it:
        o=SVN.get(int(a['n']),('',''))[1]
        if o:a['nota']=o
    if list(X)==list(range(1,max(X)+1)) and len(X)>=63:grava(S,rel,'sv','Súmula Vinculante','Súmulas Vinculantes do STF','https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=26',it,'Súmulas',f'Supremo Tribunal Federal, 1 a {max(X)}',dia,'sum')
def tse(g,S,rel,dia):
    """texto lido na página do TSE, que recusa o robô (tse.txt); 'c' depois do número = cancelada"""
    it=[]
    for l in open('robo/tse.txt'):
        m=re.match(r'(\d+)(c?)\|(.+)',l.strip())
        if m:it.append(dict(n=m[1],r='cancelada' if m[2] else '',t=[m[3]]))
    ok=[int(a['n']) for a in it]==list(range(1,len(it)+1)) and len(it)>=73;rel.append(f'{"OK" if ok else "REPROVADA"}  Súmulas do TSE: {len(it)}')
    if ok:grava(S,rel,'stse','Súmula TSE','Súmulas do TSE','https://www.tse.jus.br/legislacao/codigo-eleitoral/sumulas/sumulas-do-tse',it,'Súmulas',f'Tribunal Superior Eleitoral, 1 a {len(it)}','2026-12-27','sum')
TSTF={'trt3':'https://portal.trt3.jus.br/internet/jurisprudencia/uniformizacao-de-jurisprudencia/downloads/arquivo-versao-eletronica-28-6-2024-1.pdf','trt2':'https://ww2.trt2.jus.br/fileadmin/nugep/jurisconsolidada/Juris_consolidada.pdf','res225':TESTE['res225']}
# prefixo no livro: (id, sigla, nome, descrição)
TSTL={'SUM':('stst','Súmula TST','Súmulas do TST','Tribunal Superior do Trabalho'),'OJ-SDI1':('ojsdi1','OJ SDI-1','OJs da SDI-1 do TST','Subseção I Especializada em Dissídios Individuais'),'OJ-SDI1T':('ojsdi1t','OJ SDI-1 Transitória','OJs transitórias da SDI-1 do TST','Subseção I, transitórias'),
 'OJ-SDI2':('ojsdi2','OJ SDI-2','OJs da SDI-2 do TST','Subseção II Especializada em Dissídios Individuais'),'OJ-SDC':('ojsdc','OJ SDC','OJs da SDC do TST','Seção de Dissídios Coletivos'),'OJ-TP/OE':('ojtp','OJ Tribunal Pleno','OJs do Tribunal Pleno do TST','Tribunal Pleno e Órgão Especial'),'PN':('pntst','PN TST','Precedentes Normativos do TST','Dissídios coletivos')}
DATA=r'\d\d?[.º]*[./]\d\d[./]\d{4}'
def tst_bloco(b):
    """título, observação do cabeçalho e parágrafos do enunciado"""
    L=[re.sub(r'\s+',' ',l).strip() for l in b.split('\n')];L=[l for l in L if l and l!='\x0c' and not re.fullmatch(r'\d{1,3}|SUM[AÁ]RIO|[A-ZÀ-Ú0-9 ./-]+ ?[-–] ?TST',l)]
    k=next((i for i,l in enumerate(L) if re.match(r'Hist[oó]rico ?:|Reda[cç][aã]o original|•|Precedentes?:|N[º°] ?\d+ ',l) and i),len(L));L=L[:k];t=''
    for l in L:
        if t and re.match(r'(?:[IVX]+|[a-h]) ?[-–.)] ?\S',l) and not re.search(r'\b(?:item|itens|inciso|incisos|al[ií]nea|e|a|art\.|do|da|,)$',t):t+='\n'+l
        else:t+=('' if not t or re.search(r'[A-Za-zÀ-ú]-$',t) else ' ')+l
    m=re.search(r' \((?=[a-zà-ú])| ?[-–] (?=(?:Res\.|RA |DJ|DEJT|Inserid))',t)
    if not m:return t,'',[]
    tit=t[:m.start()].strip();r=t[m.start():]
    c=re.match(r'\s*(?:\((?:[^()]|\([^()]*\))*\)\s*)?(?:[-–\s]*(?:Res\.|RA |DJ|DEJT|[Ii]nserid|republicad).*?'+DATA+r'(?:\s*(?:,|e)\s*(?:DJ |DEJT )?(?:divulgado em )?(?:\d\d?(?:, | e ))*'+DATA+r')*\)?\.?)?(?:\s*[-–]\s*(?:DJ|DEJT)[^\n]*?'+DATA+r')?',r)
    cab=c[0].strip(' -–') if c else '';x=r[c.end():] if c else r
    return tit,cab,[y.strip() for y in x.split('\n') if y.strip()]
RES={'2017':'perda de eficácia a partir de 11/11/2017, pela Lei 13.467/2017','ADC':'perda de eficácia considerando a decisão da ADI 5867, ADI 6012, ADC 58 e ADC 59, a partir da publicação da ata de julgamento dos embargos de declaração em 09/12/2021','ARE':'perda de eficácia considerando a decisão do ARE 1.121.633, a partir da publicação da ata de julgamento em 14/06/2022'}
C225={'SUM':{**{n:'2017' for n in(90,114,152,219,268,277,294,320,329,366,377,426,429,437,444,449,452)},**{n:'ADC' for n in(307,311,439)},**{n:'ARE' for n in(375,423)},228:'perda de eficácia considerando a decisão da Rcl 6266, a partir da publicação em 18/04/2018',450:'perda de eficácia considerando a decisão da ADPF 501, a partir da publicação da ata de julgamento em 15/08/2022'},
 'OJ-SDI1':{n:'2017' for n in(14,270,355,383,418)},'OJ-SDI1T':{36:'2017'},'OJ-SDC':{16:'2017'},'OJ-TP/OE':{13:'perda de eficácia a partir de 19/12/2019, pela Resolução nº 303/2019 do Conselho Nacional de Justiça'},'PN':{100:'2017'}}
ITEM={6:('itens I, II, VI, b, e X cancelados','Itens I, II, VI, alínea “b”, e X cancelados',r'(?:I|II|X) [-–]|b\)'),331:('item I cancelado','Item I cancelado',r'I [-–]'),372:('item I cancelado','Item I cancelado',r'I [-–]')}
def tst(g,S,rel,dia,publica=True):
    """livro oficial de jurisprudência do TST, na edição do TRT da 3ª Região, conferido com a do TRT da 2ª; cancelamentos da Res. 225/2025 aplicados"""
    import collections
    R=[];T='\n\x0c\n'.join(paginas(g,TSTF['trt3']));V=nm('\n'.join(paginas(g,TSTF['trt2'])));pf='|'.join(sorted(map(re.escape,TSTL),key=len,reverse=True))
    R.append('prefixos: '+str(collections.Counter(re.findall(r'(?m)^ *([A-Z][A-Za-z0-9/-]*?)[- ]\d+ ',T)).most_common(25)))
    M=list(re.finditer(r'(?m)^ *('+pf+r')[- ](\d{1,3})(?=[ \n])',T));X=collections.defaultdict(dict)
    for a,b in zip(M,M[1:]+[None]):
        t=T[a.end():b.start() if b else a.end()+3000][:9000];n=int(a[2]);v=tst_bloco(t);q=(len(v[2])>0 and 'ist' in t,len(' '.join(v[2])))
        if n not in X[a[1]] or q>X[a[1]][n][0]:X[a[1]][n]=(q,v)
    for k,(lid,sg,nome,rot) in TSTL.items():
        Y=X.get(k,{});mx=max(Y) if Y else 0;f=[n for n in range(1,mx+1) if n not in Y];it=[];vz=[];nao=[];est=[]
        for n in sorted(Y):
            tit,cab,P=Y[n][1];r='cancelada' if re.match(r'\(?cancelad[ao]\b',cab) else '';nota=[cab[:1].upper()+cab[1:] if not cab.startswith('(') else cab] if cab else []
            if not P:vz.append(n)
            for x in P:
                if nm(x) not in V:nao.append(f'{n}: {x[:160]}')
            if P and (not re.match(r'[A-ZÀ-Ú"“\d]|[a-h]\)',P[0]) or not re.search(r'[.;:)”"]$',P[-1])):est.append(f'{n}: [{tit}] [{cab}] {P[0][:90]} ... {P[-1][-70:]}')
            if len(tit)>170 or len(tit)<4:est.append(f'{n}: título {tit[:200]!r} cab {cab[:80]!r}')
            c=C225.get(k,{}).get(n)
            if c:r='cancelada';nota.append('Cancelada pela Res. 225/2025, DEJT divulgado em 30.06.2025: '+RES.get(c,c)+'.')
            if k=='SUM' and n in ITEM:
                r,no,rx=ITEM[n];nota.append(no+' pela Res. 225/2025, DEJT divulgado em 30.06.2025: '+RES['2017']+'.');P=[x+(' (cancelado pela Res. 225/2025)' if re.match(rx,x) else '') for x in P]
            if k=='PN':r=r.replace('cancelada','cancelado')
            a=dict(n=str(n),r=r,t=['¦'+tit if False else tit]+(P or ['O livro oficial não traz o texto deste enunciado, só o título e o cancelamento.' if r else '']))
            if nota:a['nota']='Observação do TST: '+' '.join(nota)
            it.append(a)
        ok=bool(Y) and not f and all(any(a['n']==str(n) and a['r'] for a in it) for n in vz)
        R.append(f'=== {"OK" if ok else "REPROVADA"} {nome}: {len(Y)}, até {mx}, faltam {f[:30]}; sem texto {vz[:60]}; canceladas {sum(1 for a in it if a["r"])}; parágrafos que não achei iguais no TRT-2: {len(nao)}; estranhas {len(est)}');R+=['  E '+x for x in est[:40]]+['  N '+x for x in nao[:12]]
        for n in {'SUM':(1,6,11,85,331,372,437,463)}.get(k,(1,min(mx,5),mx)):
            a=next((a for a in it if a['n']==str(n)),None);R.append(f'  > {n} '+json.dumps(a,ensure_ascii=False)[:1500])
        if ok and publica:grava(S,rel,lid,sg,nome,TSTF['trt3'],it,'Súmulas',f'{rot}, 1 a {mx}',dia,'sum')
    open('robo/rel_tst.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]
def tstver(g,S,rel,dia):tst(g,S,rel,dia,False)
def dudh(g,S,rel,dia):
    u='https://www.unicef.org/brazil/declaracao-universal-dos-direitos-humanos';s=g.goto(u,wait_until='domcontentloaded').status;time.sleep(3);T=g.evaluate('()=>document.body.innerText');open('robo/bruto/dudh.txt','w').write(T)
    L=[re.sub(r'\s+',' ',l).strip() for l in T.split('\n')];L=[l for l in L if l];i=next((i for i,l in enumerate(L) if re.fullmatch(r'(?i)pre[aâ]mbulo',l)),None);X={};c=[] if i is not None else None;pre=c
    for l in L[(i+1 if i is not None else 0):]:
        m=re.fullmatch(r'(?i)artigo (\d+)[.ºo°]*',l)
        if m:
            if int(m[1])!=len(X)+1:break
            c=X.setdefault(int(m[1]),[]);continue
        if len(X)==30 and c:break
        if c is not None:c.append(l)
    it=[dict(n='preambulo',r='Preâmbulo',t=pre)] if pre else [];it+=[dict(n=str(n),r='',t=[(f'Artigo {n}. ' if j==0 else '')+l for j,l in enumerate(x)]) for n,x in X.items()]
    ok=len(X)==30 and all(sum(map(len,x))>40 for x in X.values()) and bool(pre) and sum(map(len,pre))>1500
    rel.append(f'{"OK" if ok else "REPROVADA"}  Declaração Universal: resposta {s}, {len(X)} artigos, preâmbulo {sum(map(len,pre or []))} letras')
    for a in it:rel.append(f"    {a['n']}: "+' | '.join(a['t'])[:900])
    if ok:grava(S,rel,'dudh','DUDH','Declaração Universal dos Direitos Humanos',u,it,'Tratados de direitos humanos e cooperação penal','ONU, 1948',dia,'norma')
def main(g,S,rel,tok):
    dia=time.strftime('%Y-%m-%d',time.gmtime(time.time()-10800));os.makedirs('robo/bruto',exist_ok=True)
    if 'amostra' in tok:amostra(g,rel)
    if not tok or 'oab' in tok:oab(g,S,rel,dia)
    for k,fn in(('sv',sv),('tse',tse),('tst',tst),('tstver',tstver),('dudh',dudh)):
        if tok and k not in tok or not tok and k=='tstver':continue
        try:fn(g,S,rel,dia)
        except Exception:
            import traceback;rel.append(k+': '+traceback.format_exc()[-500:])
    if not tok or 'sstf' in tok:
        try:sstf(g,S,rel,dia)
        except Exception:
            import traceback;rel.append('SSTF: '+traceback.format_exc()[-500:])
    if not tok or 'stj' in tok:
        try:stj(g,S,rel,dia)
        except Exception as e:
            import traceback;rel.append('STJ: '+traceback.format_exc()[-500:])
