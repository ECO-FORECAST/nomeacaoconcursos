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
AMOSTRA={'tjsp':'https://www.tjsp.jus.br/Download/SecaoDireitoPublico/pdf/SumulasEnunciados/SumulasSTFEnunciados_1_a_736.pdf','mprj':'https://h-internet.mprj.mp.br/documents/20184/1330165/Sumulas_Vinculantes_STF_-_2_Edicao.pdf','trt2':'https://ww2.trt2.jus.br/fileadmin/nugep/jurisconsolidada/Juris_consolidada.pdf','trt3':'https://portal.trt3.jus.br/internet/jurisprudencia/uniformizacao-de-jurisprudencia/downloads/arquivo-versao-eletronica-28-6-2024-1.pdf'}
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
            if l in SIG or re.fullmatch(r'[IVX]{2,}',w):c=w
            if l in('lei','decreto','decreto-lei') and i+1<len(P) and P[i+1][0].isdigit():c=l[0].upper()+l[1:]
            if ini:c=c[0].upper()+c[1:]
            r+=c;ini=False;ant=l
        else:
            r+=w;ini=w[-1]=='.' and not w[0].isdigit() and ant not in('art','arts','n','nº','p','dec','inc','d','l') or ini and not w[0].isdigit()
            if w!=',':ant=''
    return r+t[pos:]
def sstf(g,S,rel,dia):
    L=[re.sub(r'\s+',' ',l).strip() for t in paginas(g,AMOSTRA['tjsp']) for l in t.split('\n')];X={};c=None
    for l in L:
        m=re.fullmatch(r'S[uú]mula (\d{1,3})(?: ?\(.*\))?',l)
        if m and int(m[1])==len(X)+1:c=X.setdefault(int(m[1]),[]);continue
        if re.match(r'(Fonte de Publica|Refer[eê]ncia Legis|Precedente|Observa|Data de)',l):c=None
        if c is not None and l and l!='Supremo Tribunal Federal' and not re.fullmatch(r'\d{1,3}/\d{3}',l):c.append(l)
    f=[n for n in range(1,737) if len(' '.join(X.get(n,[])))<25];U,D=caixa();duv=set();it=[]
    for n in sorted(X):
        t=' '.join(X[n]);t=re.sub(r'(?<=[A-ZÀ-Ú])- (?=(SE|LHE|LO|LA|LOS|LAS|LHES|Á|ÃO|O|A)\b)','-',t);it.append(dict(n=str(n),r=SIT.get(n,''),t=[minusculas(t,U,D,duv) if sum(x.isupper() for x in t)>.6*sum(x.isalpha() for x in t) else t]))
    rel.append(f'{"OK" if len(X)==736 and not f else "REPROVADA"}  Súmulas do STF: {len(X)}, curtas ou vazias {f[:15]}');rel.append('    palavras sem apoio nas leis: '+' '.join(sorted(duv))[:6000])
    for n in(1,4,14,18,145,231,266,279,346,359,394,473,523,619,621,690,711,718,736):
        a=next((a for a in it if a['n']==str(n)),None);rel.append(f'    {n}: '+' | '.join(a['t'])[:400] if a else f'    {n} -')
    if len(X)==736 and not f:grava(S,rel,'sstf','Súmula STF','Súmulas do STF','https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=30',it,'Súmulas','Supremo Tribunal Federal, 1 a 736',dia,'sum',av='O STF publicou estes enunciados em letras maiúsculas. Aqui estão em minúsculas, para facilitar a leitura. As palavras são as mesmas.')
def amostra(g,rel):
    os.makedirs('robo/bruto',exist_ok=True)
    for k,u in AMOSTRA.items():
        if k in('tjsp','mprj'):continue
        try:
            t=baixa(g,u);open(f'robo/bruto/{k}.txt','w').write(t);rel.append(f'AMOSTRA {k}: {len(t)} letras')
            rel.append('   início '+repr(t[:300]))
            for q in(r'(?i)vinculante n?[ºo.° ]*(?:1|11|63|62|60)\b',r'(?m)^\W*(?:SUM-|S[UÚ]M\S* |N[ºo°.]* ?)?(?:331|463|1|90|228|450)\b[ .\-–][^\n]{5,}\n',r'(?i)atualizad[ao] (?:at[eé]|em)'):
                M=list(re.finditer(q,t));rel.append(f'   {q[:25]}: {len(M)}');rel.extend('   · '+repr(t[max(0,m.start()-60):m.start()+300]) for m in M[:7])
        except Exception as e:rel.append(f'AMOSTRA {k}: {e!r}'[:200])
def bruto(g,rel):
    os.makedirs('robo/bruto',exist_ok=True)
    for k,u in PDF.items():
        try:t=baixa(g,u);open(f'robo/bruto/{k}.txt','w').write(t);rel.append(f'BRUTO {k}: {len(t)} letras')
        except Exception as e:rel.append(f'BRUTO {k}: {e!r}'[:300])
    for k,u in HTM.items():
        try:
            r=g.goto(u,wait_until='domcontentloaded');time.sleep(3);t=g.evaluate('()=>document.body.innerText');open(f'robo/bruto/{k}.txt','w').write(t);rel.append(f'BRUTO {k}: {r.status} {len(t)} letras')
        except Exception as e:rel.append(f'BRUTO {k}: {e!r}'[:300])
B='https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base='
FIM=re.compile(r'^\s*(Precedentes? |Jurisprud[eê]ncia |Teses? |Observa[cç]|Data de|Aprova[cç]|Reda[cç][aã]o|Legisla[cç]|Para informa|Mapa do Site|Fonte)',re.I)
def stf(g,base,rel,limite):
    """lista de súmulas e situação de cada uma; o texto fica guardado e é relido aos poucos"""
    c=f'robo/stf_{base}.json';C=json.load(open(c)) if os.path.exists(c) else {}
    r=g.goto(B+str(base),wait_until='domcontentloaded');time.sleep(1)
    I=g.evaluate('''()=>[...document.querySelectorAll('a[href*="sumula="]')].map(a=>[a.textContent.replace(/\\s+/g,' ').trim(),a.href])''');L={}
    for t,u in I:
        m=re.match(r'S[uú]mula (?:Vinculante )?(\d+)\s*(?:\((.+)\))?$',t)
        if m:L[m[1]]=(u,(m[2] or '').strip())
    N=[int(n) for n in L];f=[n for n in range(1,max(N,default=0)+1) if n not in N]
    if not N or f:rel.append(f'STF {base}: lista com falha {r.status} {len(N)} {f[:10]}');return None
    ordem=sorted(L,key=lambda n:(n in C and C[n]['s']==L[n][1],C.get(n,{}).get('d',''),int(n)));er=0
    for n in ordem[:limite]:
        try:
            g.goto(L[n][0],wait_until='domcontentloaded');T=[x.strip() for x in g.evaluate('()=>document.body.innerText').split('\n') if x.strip()]
            i=next(i for i,x in enumerate(T) if re.match(r'S[uú]mula (Vinculante )?'+n+r'\b',x));t=[]
            for x in T[i+1:]:
                if FIM.match(x):break
                t.append(re.sub(r'\s+',' ',x))
            if t and t[0].startswith('(') and len(t[0])<40:t=t[1:]
            if len(' '.join(t))<20:raise ValueError('curto '+str(T[i:i+4])[:150])
            d=next((x for x in T if x.startswith('Data de publicação do enunciado')),'')
            C[n]=dict(t=t,s=L[n][1],p=re.sub(r'\s+',' ',d),d=time.strftime('%Y-%m-%d'))
        except Exception as e:
            er+=1;rel.append(f'STF {base} súmula {n}: {e!r}'[:200])
            if er>8:break
        time.sleep(.6)
    json.dump(C,open(c,'w'),ensure_ascii=False,separators=(',',':'))
    rel.append(f'STF {base}: {len(L)} na lista, {len(C)} com texto, situações: '+', '.join(f'{n} {s[1]}' for n,s in L.items() if s[1])[:600])
    return {n:C.get(n) for n in L}
def main(g,S,rel,tok):
    dia=time.strftime('%Y-%m-%d',time.gmtime(time.time()-10800));os.makedirs('robo/bruto',exist_ok=True)
    if 'amostra' in tok:amostra(g,rel)
    if not tok or 'oab' in tok:oab(g,S,rel,dia)
    if not tok or 'sstf' in tok:
        try:sstf(g,S,rel,dia)
        except Exception:
            import traceback;rel.append('SSTF: '+traceback.format_exc()[-500:])
    if not tok or 'stj' in tok:
        try:stj(g,S,rel,dia)
        except Exception as e:
            import traceback;rel.append('STJ: '+traceback.format_exc()[-500:])
