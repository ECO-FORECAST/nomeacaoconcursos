"""Constituições dos estados, lidas na fonte oficial de cada um. Primeiro a leitura (sonda), depois a conferência e só então a publicação."""
import re,os,json
JSC=r"""()=>{const O=[];let L='';const B=/^(P|DIV|H[1-6]|LI|TR|TABLE|UL|OL|SECTION|ARTICLE|BLOCKQUOTE|CENTER|DT|DD|PRE)$/;const fim=()=>{const t=L.replace(/[\s\u00a0]+/g,' ').trim();if(t)O.push(t);L=''};
const w=(e,r)=>{for(const c of e.childNodes){if(c.nodeType===3){const t=c.data;if(!t.trim()){L+=' ';continue}L+=r?'⟦'+t+'⟧':t;continue}if(c.nodeType!==1)continue;const t=c.tagName;if(/^(SCRIPT|STYLE|NOSCRIPT|NAV|HEADER|FOOTER|BUTTON|SELECT|INPUT)$/.test(t))continue;const s=getComputedStyle(c);if(s.display==='none'||s.visibility==='hidden')continue;if(t==='BR'){fim();continue}
const x=r||/^(S|DEL|STRIKE)$/.test(t)||/line-through/.test(s.textDecorationLine||s.textDecoration||'');if(t==='SUP'&&/^[oa]s?$/.test(c.textContent.trim())){L+='º';continue}const b=B.test(t)||/^(block|list-item|table|flex)/.test(s.display);if(b)fim();w(c,x);if(b)fim()}};w(document.body,false);fim();return O}"""
UF={'DF':['https://dflegis.df.gov.br/ato.php?p=lei-org%C3%A2nica-do-distrito-federal'],'RO':['https://www.al.ro.leg.br/downloads/constituicao-do-estado-de-rondonia'],
 'SE':['https://aleselegis.al.se.leg.br/Arquivo/Documents/legislacao/html/CE11989.html'],'PE':['https://legis.alepe.pe.gov.br/texto.aspx?tiponorma=12&numero=1989&complemento=0&ano=1989&tipo=&url='],
 'RN':['https://www.al.rn.leg.br/documentos/legislacao/Constituicao_Estadual_2026_Dezembro_de_2026.pdf'],'MS':['http://aacpdappls.net.ms.gov.br/appls/legislacao/secoge/govato.nsf/0a67c456bc566b8a04257e590063f1fd/dfde24a4767ddcbf04257e4b006c0233?OpenDocument'],
 'PB':['http://www.al.pb.leg.br/wp-content/uploads/2023/11/Constituic%CC%A7a%CC%83o-Estadual-EC-54-completa.pdf'],'CE':['https://www.al.ce.gov.br/paginas/constituicao-do-estado-do-ceara'],
 'ES':['https://www3.al.es.gov.br/arquivo/documents/legislacao/html/coe11989.html'],'MA':['https://legislacao.al.ma.leg.br/ged/constituicao-estadual/detalhe.html'],'AM':['https://legisla.imprensaoficial.am.gov.br/diario_am/12/1989/10/746'],
'MT':['https://storage.al.mt.gov.br/api/v1/download/default/1118053'],
 'SP':['https://www.al.sp.gov.br/repositorio/legislacao/constituicao/1989/compilacao-constituicao-0-05.10.1989.html'],
 'MG':['https://www.almg.gov.br/legislacao-mineira/texto/CON/1989/1989/atualizado'],
 'RJ':['http://alerjln1.alerj.rj.gov.br/constest.nsf/PageConsEst?OpenPage','https://www2.alerj.rj.gov.br/lotus_notes/default.asp?id=73'],
 'SC':['http://leis.alesc.sc.gov.br/html/constituicao_estadual_1989.html','https://leis.alesc.sc.gov.br/anexo-documento/101'],
 'PR':['https://www.legislacao.pr.gov.br/legislacao/listarAtosAno.do?action=exibir&codAto=9779&codTipoAto=10&tipoVisualizacao=compilado'],
 'RS':['https://www2.al.rs.gov.br/dal/LinkClick.aspx?fileticket=AixRs5bbgtw%3D&tabid=3683&mid=5359','https://ww3.al.rs.gov.br/dal/LegislaçãoEstadual/ConstituiçãoEstadual/tabid/3683/Default.aspx'],
 'BA':['https://www.legislabahia.ba.gov.br/documentos/constituicao-do-estado-da-bahia-de-05-de-outubro-de-1989']}
# paginas oficiais que so abrem dentro do Brasil: o texto fica guardado em robo/fonte
ARQ={'RJ':'https://alerjln1.alerj.rj.gov.br/constest.nsf/PageConsEst?OpenPage','SC':'https://leis.alesc.sc.gov.br/ato-normativo/52785','MG':'https://www.almg.gov.br/legislacao-mineira/texto/CON/1989/1989/atualizado','PI':'https://sapl.al.pi.leg.br/ta/42/text','ES':'https://www3.al.es.gov.br/arquivo/documents/legislacao/html/coe11989.html','SE':'https://aleselegis.al.se.leg.br/Arquivo/Documents/legislacao/html/CE11989.html'}
def pdf_risco(b):
    """PDF em que o texto antigo vem riscado: um parágrafo por linha (pelo recuo) e o riscado entre ⟦ ⟧"""
    import io,pdfplumber
    from collections import Counter
    G=[]
    with pdfplumber.open(io.BytesIO(b)) as d:
        for n,p in enumerate(d.pages):
            H=[(o['x0'],o['x1'],(o['top']+o['bottom'])/2) for o in p.rects+p.lines+p.curves if o['bottom']-o['top']<2.5 and o['x1']-o['x0']>2]
            W=[]
            for w in p.extract_words(x_tolerance=2,y_tolerance=3,return_chars=True):
                c=[x for x in w['chars'] if x['text'].strip()] or w['chars'];h=lambda x:x['bottom']-x['top']
                k=sum(any(a-1<=(x['x0']+x['x1'])/2<=z+1 and x['top']+.3*h(x)<=y<=x['top']+.76*h(x) for a,z,y in H) for x in c)
                W.append((w['bottom'],w['x0'],w['x1'],w['text'],k*2>len(c)))
            W.sort();R=[]
            for w in W:
                if R and abs(R[-1][0][0]-w[0])<=4:R[-1].append(w)
                else:R.append([w])
            for l in R:
                l.sort(key=lambda w:w[1]);t='';on=False
                for w in l:
                    if w[4]!=on:t+=' ⟦' if w[4] else '⟧';on=w[4]
                    t+=('' if t.endswith('⟦') else ' ')+w[3]
                t=(t+('⟧' if on else '')).strip()
                if not re.search(r'P[áa]gina \d+$',t):G.append((n+1,l[0][1],l[-1][2],t))
    U=[x for x in G if x[0]>G[-1][0]*.2] if len(G)>2000 else G
    M=min(k for k,v in Counter(round(x[1]) for x in U).items() if v>len(U)*(.03 if len(G)<500 else .15));D=max(k for k,v in Counter(round(x[2]) for x in U).items() if v>len(U)*.05);O=[];sub=lambda x:re.sub('[⟦⟧]','',x);pdf_risco.log=[f'margens {M} {D}'];ant=None
    for n,x0,x1,t in G:
        novo=x0>M+12 or not O
        if not novo and ant and ant[2]<D-45 and rot(sub(t)):novo=True;pdf_risco.log.append(f'p{n} rótulo sem recuo: '+t[:70])
        if novo and O and x0>M+60 and ant[1]>M+60 and sub(t).isupper() and sub(O[-1]).isupper() and not CB.match(sub(t)) and not CB.match(sub(O[-1])):novo=False
        if novo:O.append(t)
        else:O[-1]+=('' if re.search(r'\w-⟧?$',O[-1]) else ' ')+t      # no texto do Word, hífen no fim da linha é hífen mesmo
        ant=(n,x0,x1)
    return ['@@RISCO']+[re.sub(r'⟧(\s*)⟦',r'\1',l).replace('Ǫ','Q') for l in O]
def linhas(g,u):
    """abre a página ou o PDF e devolve as linhas do texto, com o riscado entre colchetes duplos"""
    import io,sumulas as Z
    a=next((k for k,v in ARQ.items() if v==u),None)
    if a and os.path.exists(f'robo/fonte/{a}.txt'):return '200 texto oficial guardado em robo/fonte',open(f'robo/fonte/{a}.txt').read().replace('\r','').split('\n')
    if 'silegis.al.ap.leg.br' in u and os.path.exists('robo/fonte/AP.pdf'):      # o servidor do Amapá não atende o robô: o PDF oficial fica guardado
        import subprocess,sys
        try:import pdfplumber
        except ImportError:subprocess.run([sys.executable,'-m','pip','install','-q','pdfplumber'],check=True)
        return '200 PDF oficial guardado em robo/fonte',pdf_risco(open('robo/fonte/AP.pdf','rb').read())
    if '/bdsf/bitstream' in u:
        n=re.search(r'/id/(\d+)/',u)[1];c=f'robo/bruto/b_{n}.txt'
        if os.path.exists(c) and os.path.getsize(c)>100000:return f'200 pdf (cópia de {n})',open(c).read().split('\n')
        for k in range(3):   # abre a ficha do livro, como qualquer visitante, e só depois o arquivo
            try:
                g.goto(f'https://www2.senado.leg.br/bdsf/handle/id/{n}',wait_until='load',timeout=90000);g.wait_for_timeout(4000)
                P=Z.paginas(g,u);L=[l for i,p in enumerate(P) for l in [f'@@{i+1}']+p.split('\n')];open(c,'w').write('\n'.join(L));return f'200 pdf {len(P)} páginas',L
            except Exception as x:st='erro '+str(x)[:200];g.wait_for_timeout(8000)
        return st,[]
    try:
        r=g.goto(u,wait_until='domcontentloaded',timeout=50000);st=r.status if r else 0;ct=(r.headers.get('content-type','') if r else '')
    except Exception as x:
        if 'ownload' not in str(x):return 'erro '+str(x)[:120],[]
        st,ct=200,'pdf'
    if 'sapl.al.al.leg.br/media' in u or 'silegis.al.ap.leg.br' in u:      # o livro de Alagoas guarda os pedaços de cada página fora de ordem: lê pela posição na folha
        import subprocess,sys
        Z.baixa(g,u)
        try:import pdfplumber
        except ImportError:subprocess.run([sys.executable,'-m','pip','install','-q','pdfplumber'],check=True);import pdfplumber
        if 'silegis' in u:return f'{st} pdf lido com os riscos',pdf_risco(Z.baixa.b)
        with pdfplumber.open(io.BytesIO(Z.baixa.b)) as d:P=[p.extract_text(x_tolerance=2,y_tolerance=3) or '' for p in d.pages]
        return f'{st} pdf {len(P)} páginas, pela posição',[l for i,p in enumerate(P) for l in [f'@@{i+1}']+p.split('\n')]
    if 'pdf' in ct.lower() or 'octet' in ct.lower() or u.lower().endswith('.pdf'):
        P=Z.paginas(g,u);return f'{st} pdf {len(P)} páginas',[l for i,p in enumerate(P) for l in [f'@@{i+1}']+p.split('\n')]
    if st>=400:return f'{st} recusado',[]
    n=-1
    for _ in range(12):
        g.wait_for_timeout(1500);k=g.evaluate("document.body?document.body.innerText.length:0")
        if k>200000 and k==n or k==n and _>5:break
        n=k
    return f'{st} página {g.url}',g.evaluate(JSC)
def sonda(g,S,rel,dia,so=None):
    os.makedirs('robo/bruto',exist_ok=True);R=[]
    for uf,us in UF.items():
        if so and uf not in so:continue
        for j,u in enumerate(us):
            try:
                st,L=linhas(g,u);T='\n'.join(L);R.append(f'##### {uf}{j} {st} | {len(L)} linhas, {len(T)} letras')
                if not L:continue
                open(f'robo/bruto/c_{uf}{j}.txt','w').write(T)
                E=sorted({int(x) for x in re.findall(r'(?i)(?:Emenda (?:Constitucional|à Constituição)[^\d\n]{0,25}|\bEC[^\d\n]{0,8})0*(\d{1,3})\b',T) if int(x)<200});R.append(f' emendas até {E[-3:]}; artigos {len(re.findall(r"(?m)^[⟦*“ ]*Art(?:igo|\.)? ?[0-9]",T))}; riscado {T.count("⟦")}')
                R+=['   '+l[:150] for l in L[:7]]+['   ...']
                R+=['   ~'+l[:170] for l in L if re.search(r'(?i)emenda',l)][30:37]
                R+=['   = '+f'{i}: '+l[:110] for i,l in enumerate(L) if re.search(r'(?i)^\W*(ATO DAS DISPOSI|DISPOSI[CÇ][OÕ]ES (CONSTITUCIONAIS )?TRANSIT|Art(igo|\.)? ?1 ?[ºo°.]|PRE[AÂ]MBULO)',l)][:5]+['   fim '+l[:120] for l in L[-4:]]
            except Exception as x:R.append(f'##### {uf}{j} falhou {str(x)[:200]}')
    open('robo/rel_consts.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('#####')]
# ---------- montagem comum
NOMES={'SP':'São Paulo','PR':'Paraná','BA':'Bahia','MG':'Minas Gerais','RJ':'Rio de Janeiro','SC':'Santa Catarina','RS':'Rio Grande do Sul','MT':'Mato Grosso','MS':'Mato Grosso do Sul','ES':'Espírito Santo','PE':'Pernambuco','CE':'Ceará','PA':'Pará','PB':'Paraíba','PI':'Piauí','RN':'Rio Grande do Norte','RO':'Rondônia','RR':'Roraima','SE':'Sergipe','AC':'Acre','AL':'Alagoas','AP':'Amapá','AM':'Amazonas','MA':'Maranhão'}
DE={'SP':'de','MG':'de','SC':'de','PE':'de','RO':'de','RR':'de','SE':'de','AL':'de','MT':'de','MS':'de','BA':'da','PB':'da'}
RT=re.compile(r'^(?:(Art(?:igo|\.)?)\s*(\d[\d.]*)(?:\s*[º°oª])?((?:-?[A-Z]{1,2}\b(?=\s*[-–.])|-[A-Z]{1,2}\b)*)\s*\.?\s*|(§)\s*(\d+)\s*[º°oª]?((?:-[A-Z]\b)*)\s*\.?\s*|(Par[aá]grafo [uúUÚ]nico|PAR[AÁ]GRAFO [UÚ]NICO)|([IVXLC]+)((?:-[A-Z]\b|\s-\s[A-Z](?=\s[-–]))*)(?=\s*[-–—.])|(\d{1,3})(?=\s*[-–—.)]\s)|([a-z]{1,2})(?=\s?\)))\s*[.)]?\s*[-–—]*\s*')
CB=re.compile(r'(?i)^(T[IÍ]TULO|CAP[IÍ]TULO|(?:SUB)?SE[CÇ][AÃ]O|LIVRO)\s+([IVXLC]+|[UÚ]NIC[OA])\b')
def lig(t):
    for a,b in(('ﬁ','fi'),('ﬂ','fl'),('ﬀ','ff'),('ﬃ','ffi'),('ﬄ','ffl')):t=t.replace(a,b)
    return re.sub(r'\s+',' ',t.replace('\xad','')).strip()
def rot(l):
    """nível, rótulo e o texto depois dele, com o rótulo no padrão do site"""
    l=re.sub(r'^["“”]\s*(?=(?:Art|§|[IVXLC]+\s*[-–—]))','',l)
    m=RT.match(l)
    if not m:return None
    r=l[m.end():]
    if m[1]:
        n=m[2].replace('.','').strip();s=re.sub(r'\s','',m[3] or '');s='-'+s if s and s[0]!='-' else s;return 0,n+s,f"Art. {n}{'º' if int(n)<10 else ''}{s}{'' if int(n)<10 and not s else '.'} ",r
    if m[4]:n=m[5];s=re.sub(r'\s','',m[6] or '');return 1,'§'+n+s,f"§ {n}{'º' if int(n)<10 else ''}{s}{'' if int(n)<10 and not s else '.'} ",r
    if m[7]:return 1,'§u','Parágrafo único. ',r
    if m[8]:s=re.sub(r'\s','',m[9] or '');return 2,m[8]+s,f'{m[8]}{s} - ',r
    if m[10]:return 3,m[10],f'{m[10]} - ',r
    return 4,m[11],m[11]+') ',r
def obs(l):
    """observação de emenda em forma curta; decisões judiciais ficam inteiras"""
    from estados import notas2
    l=dt(l.strip(' -–'))
    if re.search(r'(?i)declarado\(a\)',l):l=re.sub(r'(?i)(declarad|suspens)[oa]\(a\)',lambda m:m[1]+'o',l);l=re.sub(r'(?i)(express[aã]o(?: "[^"]*")?) declarado',r'\1 declarada',l);l=re.sub(r'pelo\(a\)','pela',re.sub('Inconstitucional','inconstitucional',l))
    if l.startswith('inconstitu@ '):return '('+re.sub(r'\s*\.$','',l[12:])+')'
    if re.search(r'(?i)inconstitu|restaurad|suspens|liminar|\bADIN?\b|repristin',l):return '('+l.strip('() .')+')'
    return notas2(l)
def prazo(w):
    """nota com data marcada: depois do dia, diz o que passou a valer"""
    import datetime as D
    h=(D.datetime.utcnow()-D.timedelta(hours=3)).date();ja=lambda d:D.date(*map(int,d.split('/')[::-1]))<=h
    w=re.sub(r'\(Dispositivo vigente até \d\d/\d\d/\d{4}: revogado a partir de (\d\d/\d\d/\d{4}) (pel[ao] [^()]+)\)',lambda m:f'(Revogado desde {m[1]} {m[2]})' if ja(m[1]) else m[0],w)
    w=re.sub(r'\(Vale até \d\d/\d\d/\d{4}: a (Emenda Constitucional[^()]+?),? revoga este dispositivo a partir de (\d\d/\d\d/\d{4})\)',lambda m:f'(Revogado desde {m[2]} pela {m[1]})' if ja(m[2]) else m[0],w)
    w=re.sub(r'\(Efeitos a partir de (\d\d/\d\d/\d{4})\)',lambda m:f'(Em vigor desde {m[1]})' if ja(m[1]) else m[0],w)
    return re.sub(r'OBS: Vigência em (\d\d/\d\d/\d{4})\.?',lambda m:f'(Em vigor desde {m[1]})' if ja(m[1]) else m[0],w)
def acerta(w):
    w=re.sub(r'(?<=[.;]) \)\s*(?=\()',' ',w);w=re.sub(r'(?<=[;.]) (Redação dada pela Emenda Constitucional [^()]*\))$',r' (\1',w)
    w=re.sub(r'(?<=;)\s*\d{4}\)$','',re.sub(r'^(Art\. \d+\.)(?:\s*nº \d+\))+',r'\1',w));w=re.sub(r'^(\S+ -) ?[;.,](?= ?\()',r'\1',w);w=re.sub(r'(?<=[a-zà-ú\d])\.\.(?= \(|$)','.',w);w=re.sub(r'(?<=[.;])\s+[A-ZÀ-Ú][\wÀ-ú ]{3,28}(?:\s?\([A-Z]{2}\))?,\s*\d\d/(?:09|10|12)/(?:1989|1991)\s*[-–—.].*?(?=\((?:Reda|Renum|Inclu|Revog)|$)',' ',w).strip();w=re.sub(r'\(VIDE ADI \((Revogad)',r'(\1',w);return re.sub(r';\.(?= \()',';',w)
def junta(P):
    """P: linhas já limpas, uma por dispositivo, com as observações em ('obs', texto). Aponta repetições em vez de escolher sozinha"""
    out=[];rep=[];esc=[None]*5;V={}
    for l in P:
        if isinstance(l,tuple):
            if not out:continue
            n=obs(l[1]);k=rot(out[-1])
            if n in out[-1]:continue
            if k and re.match(r'(?i)\W*(revogad|declarad|suprimid|vetad|sem efeito)[^;]{0,120}$',k[3].strip()) and re.search(r'(?i)revogad|suprimid|inconstitu',n):out[-1]=k[2]+n
            else:out[-1]+=' '+n
            continue
        k=rot(l)
        if CB.match(l) or not k:out.append(l);continue
        nv,ro,rt,r=k
        if nv==0 and '.' in l[:12]:pass
        esc[nv]=ro;esc[nv+1:]=[None]*(4-nv);ch=tuple(esc)
        out.append(rt+r if r else rt.strip())
        if ch in V:rep.append(('.'.join(x for x in ch if x),V[ch],len(out)-1))
        V[ch]=len(out)-1
    return out,[(k,out[a][:100]+' ... '+out[a][-60:],out[b][:100]+' ... '+out[b][-60:]) for k,a,b in rep]
def SP(L):
    a=next(i for i,l in enumerate(L) if l.strip()=='PREÂMBULO');b=next(i for i,l in enumerate(L) if i>a and re.match('ATO DAS DISPOSI',l));c=next(i for i,l in enumerate(L) if i>b and l.startswith('Sala das Sess'))
    P=[]
    for l in L[a:c]:
        l=re.sub(r'\s*\(NR\)\s*$','',lig(l).replace('°','º'));l=re.sub(r' ([.;,])(?=\s|$)',r'\1',l)
        if re.match(r'^- ',l):
            if re.search(r'(?i)^- vide',l) and 'ADI' not in l:continue
            P.append(('obs',l[2:]))
        elif l:P.append(l)
    b=next(i for i,l in enumerate(P) if isinstance(l,str) and l.startswith('ATO DAS DISPOSI'))
    return P[2:b],P[b:],P[1]
MES={m:f'{i+1:02d}' for i,m in enumerate('janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split())}
def dt(l):
    """datas por extenso viram 21/08/2023; EC vira Emenda Constitucional"""
    l=re.sub(r'(?i)\b(\d{1,2})[º°]?\s*de\s*(janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\s*de\s*(\d{4})',lambda m:f"{int(m[1]):02d}/{MES[m[2].lower().replace('marco','março')]}/{m[3]}",l)
    l=re.sub(r'(?<=[a-z\d]) +,',',',l);l=re.sub(r'(?i)(?<=\bde )(\d{1,2})[./](\d{1,2})[./](\d{4}|\d\d)\b(?!\.\d)',lambda m:f"{int(m[1]):02d}/{int(m[2]):02d}/{m[3] if len(m[3])==4 else ('19' if int(m[3])>60 else '20')+m[3]}",l)
    l=re.sub(r'\b[nN]\s?[˚°º.]+\s*','nº ',l);l=re.sub(r'(?<=\d)\.º','º',l);return re.sub(r'\bE\.?C\.?(?=\s*(?:nº|\d))','Emenda Constitucional',l)
def lodf(n):
    m=re.search(r'(?i)(acrescid|inclu[ií]d|alterad|revogad|renumerad|suprimid|reda)[^()]*(?:\([^()]*\)[^()]*)*?emenda[s]? à lei orgânica\s*(?:nº\s*)?(\d+)(?:,? de (\d{4})|,? de \d\d/\d\d/(\d{4}))?',n)
    if not m:return None
    k=m[1].lower()[:3];return '('+{'acr':'Incluído','inc':'Incluído','rev':'Revogado','ren':'Renumerado','sup':'Suprimido'}.get(k,'Redação dada')+f" pela Emenda à Lei Orgânica nº {int(m[2])}"+(f"/{m[3] or m[4]}" if m[3] or m[4] else '')+')'
NOT=r'\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*(?:(?i:Emendas? (?:Const|à|n|\d))|\bADI|inconstitu|(?i:revogad|suprimid))(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)'
def limpa(L,f,juiz=None,correl=r'(?i)\((?:vide|ver|legisla[cç][aã]o correlata)\b(?![^()]*\bADI)(?:[^()]|\([^()]*\))*\)'):
    """páginas com o texto antigo riscado: fica só o que vale, e o que foi revogado aparece como revogado"""
    P=[];fora=[];pend=None;rev=None;esc=[None]*5;viva=set();trocado=set()
    sc=['']
    def cam(k):
        e=list(esc);e[k[0]]=k[1] if k[0] else sc[0]+k[1];e[k[0]+1:]=[None]*(4-k[0]);return tuple(e)
    for l in L:
        l=dt(lig(l).replace('°','º'));l=re.sub(correl,'',l);l=re.sub(r'\bNota https?://\S+','',l)
        l=re.sub(r'⟦\s*\(\s*(?:revogad|reda[cç]|acresc|inclu)[^⟧]*⟧','',l) if re.sub(r'⟦[^⟧]*⟧','',l).strip() and re.search(r'\w{4}.*\w{4}',re.sub(r'\([^()]*\)','',re.sub(r'⟦[^⟧]*⟧','',l))) else l
        if '⟦' in l and re.search(r'(?i)inconstitu',re.sub(r'⟦[^⟧]*⟧','',l)) and re.search(r'\w{3}.*\w{3}',re.sub(NOT,'',re.sub(r'⟦[^⟧]*⟧','',l))) and not re.match(r'^[\W]*(⟦[^⟧]*⟧\s*)+\W*(Obs|Declarad)',l,re.I) and re.search(r'⟦[^⟧]*\w{4,}[^⟧]*⟧',l) and not re.match(r'^\W*⟦\s*Art',l):
            l=re.sub(r'\]\s*\[',' ',re.sub(r'⟦\s*([^⟧]*?)\s*⟧',lambda m:'['+m[1]+']' if re.search(r'\w{2}',m[1]) else m[1],l));q=next((n for n in re.findall(NOT,l) if re.search('(?i)inconstitu',n)),None);l=l.replace(q,'(Trecho entre colchetes: '+q[1:]) if q else l;fora.append('COLCHETES '+l[:200]+' ... '+l[-120:])
        if re.match(r'(?i)^\W*ATO DAS DISPOSI',l):sc[0]='t'
        S=re.sub(r'\s+',' ',' '.join(re.findall(r'⟦([^⟧]*)⟧',l))).strip();V=re.sub(r'\s+',' ',re.sub(r'⟦[^⟧]*⟧','',l)).strip()
        N=re.findall(NOT,V);N=[n for n in N if len(n)>12 or re.search('(?i)revogad|suprimid',n)];t=V
        for n in N:t=t.replace(n,'')
        t=re.sub(r'(?<=\w)\.\.$','.',t);t=re.sub(r'\s+([.;,])(?=\s|$)',r'\1',re.sub(r'\s*\(NR\)\s*',' ',re.sub(r'\s+',' ',t))).strip()
        if len(N)>1:N=[n for n in N if len(n)>14] or N[:1]
        if S and rot(S) and re.match(r'(?i)^(Obs\W+)?Declarad',t):N=[*N,'('+re.sub(r'(?i)^Obs\W+','',t).strip('. ')+')'];t=''
        if S and not re.search(r'\w{2}',t):N+=[n for n in re.findall(NOT,S) if re.search(r'(?i)inconstitu|revogad|suprimid|liminar|suspens',n)]
        if S and not re.search(r'\w{2}',t):
            k=rot(S)
            if not k:fora.append('SEM ROTULO '+S[:90]);continue
            if rev is not None and k[0]>rev:fora.append('FILHO '+S[:50]);continue
            r=[n for n in N if re.search('(?i)revogad|suprimid|inconstitu|suspens',n)]
            if r:P.append(('rot',k[2].strip()+' '+(lodf(r[0]) or obs(r[0])),cam(k)));esc[:]=cam(k);rev=k[0];pend=None
            else:
                P.append(('pend',k,cam(k),S))
                trocado.add(cam(k))
                if k[0]==0:esc[:]=cam(k)
                if pend is None or k[0]<=pend[1][0]:pend=P[-1]
            continue
        if S:fora.append('PARTE '+S[:90]+' || '+t[:90])
        if not re.search(r'\w',t):
            r=[n for n in N if re.search('(?i)revogad|suprimid',n)]
            if pend and r:
                x=P.index(pend);k=pend[1];P[x]=('rot',k[2].strip()+' '+(lodf(r[0]) or obs(r[0])),pend[2]);P[x+1:]=[y for y in P[x+1:] if y[0]!='pend'];rev=k[0];pend=None
            elif pend:fora.append('NOTA DO RISCADO '+' '.join(N)[:120])
            else:P+=[('obs',lodf(n) or n) for n in N]
            continue
        if juiz and re.search(juiz,t) and not rot(t) and 'ispositivo vigente at' not in t:
            N=[n for n in N if re.search(r'(?i)inconstitu|revogad',n) and not re.match(r'(?i)\(vide',n)]
            if pend:
                x=P.index(pend);k=pend[1];P[x]=('rot',k[2].strip()+' ('+re.sub(r'(?i)^Obs\W+','',t).strip('() .')+')'+''.join(' '+obs(n) for n in N),pend[2]);rev=k[0];pend=None;continue
            P.append(('obs','inconstitu@ '+re.sub(r'(?i)^Obs\W+','',t+(' '+' '.join(N) if N else '')).strip()));continue
        if re.match(r'(?i)^OBS\W+Dispositivo vigente at',t):P.append(('obs','inconstitu@ '+re.sub(r'(?i)^OBS\W+Dispositivo v','Dispositivo v',t).strip('. ')+': '+re.sub(r', publicad.*','',' '.join(N).strip('()'))));continue
        if t.endswith('"') and t.count('"')%2 or t.endswith('”') and '“' not in t:t=t[:-1].rstrip()
        k=rot(t)
        if k and not re.search(r'\w{2}',k[3]) and any(re.search('(?i)revogad|suprimid',n) for n in N):
            n=next((n for n in N if re.search('(?i)(revogad|suprimid).*emenda',n)),N[0]);esc[:]=cam(k);rev=k[0];pend=None;P.append(('rot',k[2].strip()+' '+(lodf(n) or obs(n)),tuple(esc)));continue
        if k and re.fullmatch(r'\W*[.…]{2,}\W*',k[3]):
            j=next((j for j in range(len(P)-1,-1,-1) if P[j][0]=='pend' and P[j][2]==cam(k)),None);fora.append('RETICENCIAS '+t[:40]+(' = '+P[j][3][:200] if j is not None else ' SEM ANTERIOR'))
            if j is not None:P[j]=('txt',re.sub(r'\s*\((?:Reda|Inclu|Acres)[^()]*\)\s*$','',P[j][3]));viva.add(cam(k));pend=None
            continue   # sem texto anterior na fonte, a linha de reticências não diz nada
        if k:
            if t.rstrip()==k[2].strip() and N and all(re.search('(?i)revogad|suprimid',n) for n in N):pass
            esc[:]=cam(k);viva.add(tuple(esc));rev=k[0] if N and not re.search(r'\w{3}',k[3]) and re.search('(?i)revogad|suprimid',' '.join(N)) else None
        elif not CB.match(t) and rev is not None:pass
        pend=None;P.append(('txt',t));P+=[('obs',lodf(n) or n) for n in N]
    txt=set(viva);viva|={x[2] for x in P if x[0]=='rot'};ultr={x[2]:i for i,x in enumerate(P) if x[0]=='rot'};O=[];vis=set()
    for i,x in enumerate(P):
        if x[0]=='rot' and x[2][1]=='§u' and not any(x[2][2:]) and (x[2][0],'§1',None,None,None) in txt:fora.append('PAR UNICO VIROU § 1º '+x[1][:60]);continue
        if x[0]=='rot' and (x[2] in txt or ultr[x[2]]!=i):fora.append('VIVA VENCE '+x[1][:90]);continue
        if x[0]=='pend':
            c=x[2]
            if c in viva or c in vis:continue
            if c[1]=='§u' and (c[0],'§1',None,None,None) in viva:continue
            pai=[c[:i]+(None,)*(5-i) for i in range(1,5) if any(c[i:])]
            if x[1][0] and any(q in vis or q in trocado for q in pai):fora.append('SUMIU '+'.'.join(z for z in c if z)+' '+x[3][:70]);continue
            vis.add(c);O.append(x[1][2].strip()+' (Revogado ou sem efeito, conforme a publicação oficial)');fora.append('REVOGADO SEM NOTA '+'.'.join(z for z in c if z)+' '+x[3][:70]+' ... '+x[3][-110:])
        elif x[0]=='obs':O.append(x)
        else:O.append(x[1])
    f.fora=[x for x in fora if x[:5]!='FILHO'];return O
def corta(P,fim,ini='PREÂMBULO',f=None,atoe=r'ATO DAS DISPOSI'):
    """separa preâmbulo, corpo e disposições transitórias"""
    s=lambda x:isinstance(x,str)
    a=next(i for i,l in enumerate(P) if s(l) and l.strip(' .').upper()==ini);b=next(i for i,l in enumerate(P) if i>a and s(l) and re.match(atoe,l,re.I) and not re.search(r'\d$',l))
    p1=next(i for i in range(a+1,b) if s(P[i]) and CB.match(P[i]) or s(P[i]) and (k:=rot(P[i])) and k[0]==0)
    q=next(i for i in range(b,len(P)) if s(P[i]) and (k:=rot(P[i])) and k[0]==0)
    c=next((i for i in range(q,len(P)) if s(P[i]) and re.search(fim,P[i])),len(P))
    if f:f.fim=[str(x)[:140] for x in P[c-3:c+4]]
    # assinaturas do corpo antes do ato das disposições transitórias
    z=next((i for i in range(b-1,a,-1) if s(P[i]) and rot(P[i])),b);u=next((i for i in range(z+1,b) if s(P[i]) and not rot(P[i]) and re.search(fim,P[i])),b)
    return P[p1:u],[P[b]]+P[q:c],' '.join(x for x in P[a+1:p1] if s(x))
JUIZG=r'(?i)^(Obs\W|\(i{1,3}\) |Declarad[oa] inconst|Express[õã]\w+ .*declarad|\(?Express)'
JUIZPR=r'^(A Emenda Constitucional \d+|O Supremo Tribunal|Declarar a inconst|O inc\. )'
def PR(L):
    L=[re.sub(r'\bfi xad','fixad',re.sub(r'(?<!^)(A Emenda Constitucional 10, de 16/10/2001, foi declarada .*?2\.?616)\.?',r'(\1)',re.sub(r'^(Art\. ?46\.) Art\.? ?46\.? ',r'\1 ',l))) for l in L]
    L=L[next(i for i,l in enumerate(L) if l.strip()=='PREÂMBULO'):]
    i=next(i for i,l in enumerate(L) if 'Aos terceiros de boa-fé serão indenizados' in l);del L[i:i+2]   # art. 40 da EC 14/2001, declarada inconstitucional
    L.insert(i,'(Outro art. 40, da Emenda Constitucional nº 14/2001, sobre indenização por ato de exceção, foi declarado inconstitucional pelo Supremo Tribunal Federal em 08/02/2006)')
    i=next(i for i,l in enumerate(L) if re.match('Art. 210\\. O Estado, juntamente',l))
    while L[i-1].isupper():i-=1
    L.insert(i,'Art. 209. (Declarado inconstitucional pelo Supremo Tribunal Federal na ADI nº 7.076, em 24/06/2022)')
    return corta(limpa(L,PR,JUIZPR),r'(?i)5 de outubro de 1989\W*$|05/10/1989\W*$|^Curitiba,|^topo$|^Anexos?\b',f=PR)
def DF(L):
    L=[re.sub(r'(?i)⟦\s*secret[aá]ri[oa]s? de governo\s*⟧','',l) for l in L if l.strip()!='Nota' and 'ADI 1557 ' not in l]
    L=[re.sub(r'^(a mudança de função concedida|ter caráter educativo, informativo ou)',r'a) \1',re.sub(r'^(a transferência concedida a servidor que|ser suspensa noventa dias antes das)',r'b) \1',l)) for l in L]
    L=[re.sub(r'\b([Aa]os|[DdNnPp]?[eoOa]?[lLsS]?[oO]s)\s+Secret[aá]rio de Estado',r'\1 Secretários de Estado',re.sub(r'(⟧\s*)Secretário de Estado',r'\1Secretário de Estado',l)) for l in L]
    L=[re.sub(r'\((?:Legislação [Cc]orrelata|Vide)[^)]*\)?$','',l) for l in L]
    return corta(limpa(L,DF,JUIZG),r'(?i)^Bras[ií]lia, |^ENVIAR',f=DF)
def PE(L):return corta(limpa(L,PE,JUIZG),r'(?i)^(Recife,|Sala das|Assembl[eé]ia Legislativa|JO[AÃ]O FERREIRA)|05/10/1989',f=PE)
def tit(L):
    O=[];i=0
    while i<len(L):
        m=re.match(r'^((?:T[ií]tulo|Cap[ií]tulo|Se[cç][aã]o|Subse[cç][aã]o) [IVXLC]+)\s+([A-ZÀ-Ú].*)$',L[i].strip())
        if m:
            t=m[2]
            if i+1<len(L) and len(L[i+1])<60 and not rot(L[i+1]) and not CB.match(L[i+1]) and '⟦' not in L[i+1]:t+=' '+L[i+1].strip();i+=1
            O+=[m[1],t]
        else:O.append(L[i])
        i+=1
    return O
def MS(L):return corta(limpa(tit(L),MS,JUIZG),r'(?i)^Campo Grande|05/10/1989\W*$|^Deputad[oa] ',f=MS)
def vence(P,f):
    def em(i):
        t=P[i] if isinstance(P[i],str) else '';j=i+1
        while j<len(P) and isinstance(P[j],tuple):t+=' '+obs(str(P[j][1]));j+=1
        return max([int(x) for x in re.findall(r'(?:Emenda Constitucional|EC)\s*(?:nº\s*)?(\d+)',t)] or [0]),j
    while 1:
        esc=[None]*5;V={};sc='';ok=True
        for i,l in enumerate(P):
            if not isinstance(l,str):continue
            if re.match('(?i)ATO DAS DISPOSI',l):sc='t'
            k=rot(l)
            if not k or CB.match(l):continue
            esc[k[0]]=sc+k[1] if not k[0] else k[1];esc[k[0]+1:]=[None]*(4-k[0]);c=tuple(esc)
            if c in V:
                a,j=em(V[c]);b,z=em(i)
                if re.search(r'(?i)vig[eê]ncia restaurada|repristin',' '.join(str(x[1]) for x in P[i+1:z] if isinstance(x,tuple))):b=a+1
                if b>a or a==b and getattr(f,'ultima',0):
                    while (k[0] or getattr(f,'bloco',0)) and j<i and (isinstance(P[j],tuple) or (q:=rot(P[j])) and q[0]>k[0]):j+=1
                    f.fora.append(f'REDACAO ANTIGA SAIU {c} EC {a} < {b}: '+' / '.join(str(x)[:60] for x in P[V[c]:j]));del P[V[c]:j];ok=False;break
                if (a>b or getattr(f,'primeira',0)) and getattr(f,'velha_depois',0):
                    j=i+1
                    while j<len(P) and (isinstance(P[j],tuple) or not CB.match(P[j]) and not re.match('(?i)ATO DAS DISPOSI',P[j]) and (not (q:=rot(P[j])) or q[0]>k[0])):j+=1
                    f.fora.append(f'REDACAO ANTIGA (DEPOIS) SAIU {c} EC {a} > {b}: '+' / '.join(str(x)[:60] for x in P[i:j]));del P[i:j];ok=False;break
                f.fora.append(f'DUAS REDACOES {c} EC {a} {b}')
            V[c]=i
        if ok:return P
def AM(L):return corta(vence(limpa(L,AM,JUIZG),AM),r'(?i)^Manaus, |05/10/1989\W*$|^Sala das|^Este texto',f=AM)
BAE=[('13',"Art. 13. A Administração Pública direta e indireta de qualquer dos Poderes do Estado e dos Municípios deverá pautar-se pela governança pública, e obedecerá aos princípios de legalidade, impessoalidade, moralidade, publicidade e eficiência.",34,'18/11/2025'),
 ('13+',"Parágrafo único. A lei disporá sobre os princípios, diretrizes, mecanismos e instrumentos da política de governança da administração pública estadual direta e indireta.",34,'18/11/2025'),
 ('94.§1',"§ 1º Só poderão ser investidos no cargo de Conselheiro brasileiros, maiores de trinta e cinco anos e com menos de setenta anos de idade, de idoneidade moral e reputação ilibada e de notórios conhecimentos jurídicos, contábeis, econômicos, financeiros ou de administração pública, com mais de dez anos de exercício de função ou atividade profissional que exija os conhecimentos mencionados.",35,'18/11/2025'),
 ('122.II',"II - um quinto reservado, alternadamente, a membros do Ministério Público e a advogados, com mais de dez anos de carreira ou de efetiva atividade profissional, e menos de setenta anos de idade, indicados em lista sêxtupla pelos órgãos representativos das respectivas classes.",35,'18/11/2025'),
 ('100.§3',"§ 3º O Governador e o Vice-Governador tomarão posse no dia 6 de janeiro do ano subsequente ao de sua eleição.",37,'26/05/2026')]
def BA(L):
    L=[re.sub(r'\bno (?=\d+-\d|0?\d, de)','nº ',re.sub(r'Emenda Consitucional','Emenda Constitucional',re.sub(r'(?i)Emenda à (Constiuição|Constituição) (Estadual|Esadual)','Emenda à Constituição Estadual',re.sub(r'de acordo com a Constituição Estadual nº 07','de acordo com a Emenda à Constituição Estadual nº 07',l)))) for l in L]
    L=L[next(i for i,l in enumerate(L) if l.strip()=='PREÂMBULO'):];P=[];fora=[];vel=False;ult='vivo';n=0;nrev=None
    for l in L:
        l=dt(lig(l).replace('°','º'))
        nota=re.match(r'^\W*(?:(§ ?\d+º?|Inciso [IVXLC]+|Par[aá]grafo [uú]nico|Al[ií]nea .{1,4}|Art\. ?\d+\S*)\s+)?(Alterad|Inserid|Revogad|Acr[eé]scid|Acrescentad|Supress|Suprimid|Reda[cç][aã]o|Renumerad|Declarad|Inclu[ií]d)',dt(re.sub(r'(?i)(?<=\d)º?-[A-Z]\b| do art\. ?\d+| e al[ií]neas',lambda m:'',l)),re.I) and not re.match(r'^(revogado|<Revogado>|<Supresso>)\W{0,3}(§|Art|Par|[IVXLC]+ ?-|[a-z]\))',l,re.I) and re.search(r'(?i)emenda|original|ADI|anterior',l)
        ant=re.match(r'(?i)^\W*Reda[cç][aã]o (?:original|anterior|(?:de acordo com|dada)[^:"“]*\d\s*:)[^:"“]*:?(.*)$',l)
        if ant:
            r=ant[1].strip();vel=False if len(re.findall(r'["“”]',r))>=2 else not re.search(r'["”]\W*$',r) if re.search(r'["“]',r) or not r else (not r);n=0;ult='velho'
            if r and not re.search(r'["“”]',r):vel=False
            continue
        if vel:
            n+=1;q=re.match(r'^Art\. ?(\d+)',l);u=next((int(k[1].split('-')[0]) for x in reversed(P) if isinstance(x,str) and (k:=rot(x)) and k[0]==0),0)
            if q and int(q[1])==u+1:vel=False;fora.append('FIM DO VELHO '+l[:60])
            elif not nota:
                if re.search(r'["”]\W{0,3}(\(.*\)\W*)?$',l):vel=False
                if n>25:fora.append('ASPAS ABERTAS '+l[:100]);vel=False
                continue
            vel=False
        if re.match(r'^Art\. ?\d+, do Ato das Disp.*supresso',l):P.append(('obs','Suprimido '+l[l.index('pela'):].replace('à Constituição Estadual','Constitucional')));continue
        if re.match(r'^(Objeto da ADI|Inciso [IVX]+ regulamentado)',l):P.append(('obs','inconstitu@ '+l));continue
        if re.match(r'(?i)^\W*ver tamb[eé]m',l):ult='ver';continue
        if ult=='ver' and re.match(r'(?i)^\W*(Lei|Decreto|Resolu|Emenda|Portaria|Constitui|LC|Instru)',l):fora.append('VER '+l[:80]);continue
        if re.match(r'^\(?\W*(D|d)eclarad.{0,4}inconst',l):
            if ult!='velho':P.append(('obs',l))
            else:fora.append('JUIZ DO VELHO '+l[:120])
            continue
        if nota:
            m=re.match(r'^\W*(?:§ ?(\d+)º?((?:-[A-Z])?)|Inciso ([IVXLC]+)|Par[aá]grafo [uú]nico|(Art)\. ?(\d+(?:-[A-Z])?))\s+(?:acr|ins)',l,re.I);x=('obs',re.sub(r'(?i)Inserido|Acr[eé]scido','Incluído',re.sub('Supresso','Suprimido',re.sub(r'(?i)Emenda à Constituição Estadual','Emenda Constitucional',re.sub(r'(?i)^Alterad[oa]','Redação dada',re.sub(r'^\W*(§ ?\d+º?(?:-[A-Z])?|Inciso [IVXLC]+|Par[aá]grafo [uú]nico|Al[ií]nea .{1,4}|Art\. ?\d+\S*) (?:acrescid|inserid)[oa].*?(?=pela Emenda)','Incluído ',l))))))
            if nrev is not None and not re.search('(?i)revogad|supr',l):continue
            if m:
                q=m[5] if m[4] else '§'+m[1]+m[2] if m[1] else m[3] or '§u';j=next((j for j in range(len(P)-1,-1,-1) if isinstance(P[j],str) and (k:=rot(P[j])) and k[1]==q),None)
                if j is not None:P.insert(j+1,x);continue
            P.append(x);continue
        ult='vivo';m=re.match(r'^(?:<?(?:revogado|supresso)>?)\W{0,3}(?=(?:§|Art|Par|[IVXLC]+ ?-|[a-z] ?\)))',l,re.I)
        if m:
            k=rot(l[m.end():])
            if nrev is not None and k[0]>nrev:continue
            nrev=k[0];P.append(k[2].strip()+' revogado');continue
        k=rot(l);nrev=None
        if k and (z:=re.match(r'(?i)^(revogad|supress|suprimid)\w*.*emenda',k[3])):P.append(k[2].strip()+' '+obs(re.sub(r'(?i)Emenda à Constituição Estadual','Emenda Constitucional',re.sub('Supresso','Suprimido',k[3]))));nrev=k[0];continue
        P.append(re.sub(r'\s*[–-]$','',re.sub(r'\.\.$','.',l)) if CB.match(l) else re.sub(r'\.\.$','.',l))
    # emendas 34, 35 e 37, que a página oficial ainda não traz (textos do Diário Oficial)
    esc=[None]*5;pos={}
    for i,l in enumerate(P):
        if isinstance(l,str) and re.match('ATO DAS DISPOSI',l,re.I):break
        if isinstance(l,str) and (k:=rot(l)):esc[k[0]]=k[1];esc[k[0]+1:]=[None]*(4-k[0]);pos['.'.join(x for x in esc if x)]=i
    for c,t,e,d in sorted(BAE,key=lambda x:-pos[x[0].strip('+')]*2-('+' in x[0])):
        i=pos[c.strip('+')];o=('obs',f'(Redação dada pela Emenda Constitucional nº {e}, de {d})' if '+' not in c else f'(Incluído pela Emenda Constitucional nº {e}, de {d})')
        j=i+1
        while j<len(P) and isinstance(P[j],tuple):j+=1
        fora.append(f'EMENDA {e} {c}: '+str(P[i:j])[:300])
        if '+' in c:P[j:j]=[t,o]
        else:P[i:j]=[t,o] if e else [t]
    BA.fora=fora
    return corta(P,r'(?i)^Salvador\b.*1989|^Salvador, |05/10/1989\W*$|^Sala das|^(Coriolano|Mesa da Assembl)|^Voltar',f=BA)
CTX={'PR':[r'^.{0,20}[uú]nico.{0,3} ?\.\.\.',r'^Art\.? ?46\b']}
def ctx(uf,L):
    R=[]
    for q in CTX.get(uf,[]):
        I=[i for i,l in enumerate(L) if re.search(q,l)][:4]
        for i in I:R.append(f'  CTX [{q[-22:]}] '+' / '.join(re.sub(r'\s+',' ',x)[:150]+(' ... '+x[-70:] if len(x)>230 else '') for x in L[max(0,i-4 if uf=='PR' else i-1):i+(5 if len(I)<3 else 3)]))
    return R
def aplica(P,EM,f):
    """emendas mais novas que a fonte: ('caminho' ou 'caminho+' para incluir depois, texto, número, data). 't' na frente = transitórias"""
    for c,t,e,d in EM:
        esc=[None]*5;pos={};sc=''
        for i,l in enumerate(P):
            if not isinstance(l,str):continue
            if re.match('(?i)ATO DAS DISPOSI',l):sc='t'
            k=rot(l)
            if k and not CB.match(l):esc[k[0]]=k[1] if k[0] else sc+k[1];esc[k[0]+1:]=[None]*(4-k[0]);pos['.'.join(x for x in esc if x)]=i
        i=pos[c.strip('+*')];mais='+' in c;n=rot(P[i])[0]
        rev=isinstance(t,str) and t=='REV';txt=rot(P[i])[2].strip()+' ' if rev else t
        o=('obs','') if not e else ('obs',f"({'Revogado' if rev else 'Incluído' if mais else 'Redação dada'} pela Emenda Constitucional nº {e}, de {d})")
        j=i+1
        while j<len(P) and isinstance(P[j],tuple):j+=1
        if mais or rev or '*' in c:
            while j<len(P) and (isinstance(P[j],tuple) or (q:=rot(P[j])) and q[0]>n):j+=1
        f.fora.append(f'EMENDA {e} {c}: '+(str(P[i:j])[:160] if not mais else ''))
        if isinstance(t,list) and '*' in c:P[i:j]=[t[0],o,*t[1:]]
        elif isinstance(t,list):P[j:j]=[t[0],('obs',o[1].replace('(Incl','(Artigo incl')),*t[1:]]
        elif mais:P[j:j]=[t,o] if e else [t]
        elif rev:P[i:j]=[txt.strip()+' '+o[1]]
        else:P[i:j]=[t,o] if e else [t]
    return P
NVR=re.compile(r'^\s*(?:,|;|(?:d[aoe]s?|deste|desta|c/c|combinado|do art)\b)')
LETRA=r'^(\W*Art\. ?\d+)\s*[º°]?(?:\s*[-–]|[-–]\s*)([A-Z])\b(?:\.|(?<=[B-DF-NP-Z])(?=\s*[A-Z(–-])|(?=\s+[AO]s?\s|\s*\())'
ANT=r'(?i)^.*(?:\bREDAÇÃO (?:ORIGINAL|ANTERIOR|DADA PELA EMENDA CONSTITUCIONAL[^:“]{0,40})|\bDISPOSITIVO (?:REVOGADO|SUPRIMIDO))\s*:?\s*$'
def tira_antiga(O,f):
    '''texto antigo entre aspas, depois de "Redacao original:" ou "Dispositivo revogado:", sai'''
    R=[];i=0
    while i<len(O):
        l=O[i]
        if re.match(ANT,l):
            m=re.sub(r'(?i)[•\s]*\b(?:REDAÇÃO (?:ORIGINAL|ANTERIOR|DADA PELA EMENDA CONSTITUCIONAL[^:“]{0,40})|DISPOSITIVO (?:REVOGADO|SUPRIMIDO))\s*:?\s*$','',l).strip()
            if m:R.append(m)
            i+=1;n=0
            if i<len(O) and re.match(r'^[•\s]*[“"]',O[i]):
                j=i
                while j<len(O) and j<i+60 and not re.search(r'[”"][\s.;,•]*(?:\([^()]*\)\W*)?$',O[j]):j+=1
                if j<len(O) and j<i+60:f.velhas=getattr(f,'velhas',0)+1;i=j+1
            continue
        if re.match(r'^NOTA:\s*$',l):
            i+=2 if i+1<len(O) and not rot(O[i+1]) else 1;continue
        R.append(re.sub(r'\s*•\s*(?=\(|$|•)',' ',re.sub(r'^•\s*','',l)).strip());i+=1
    return [x for x in R if x]
def tira_anterior(O,f):
    """'Redação anterior: X' logo depois de X é só a frase antiga; depois dos filhos de X é o artigo antigo inteiro, com os filhos dele"""
    R=[];cur=[None]*5;d=None
    for l in O:
        m=re.match(r'(?is)^\W*(?:Reda[çc][ãa]o anterior|Dispositivo revogado)\W*(.*)$',l)
        k=rot(m[1] if m else l) if not CB.match(l) else None
        if m:
            if not k:continue
            c=cur[:k[0]]+[k[1]]
            if cur[:k[0]+1]==c and any(cur[k[0]+1:]):d=k[0];f.dump.append('ANTIGO INTEIRO '+'.'.join(x for x in c if x)+' depois de '+'.'.join(x for x in cur if x)+': '+m[1][:60])
            else:d=None
            continue
        if CB.match(l) or re.match('(?i)ATO DAS DISPOSI',l):d=None
        if d is not None and k:
            if k[0]<=d or re.search(r'REVOGADO|nconstituc|EC n|Emenda Constitucional',l):
                if k[0]>d:f.dump.append('   fica '+l[:80])
                d=None if k[0]<=d else d
            else:f.dump.append('   sai '+l[:90]);continue
        if k:cur[k[0]]=k[1];cur[k[0]+1:]=[None]*(4-k[0])
        R.append(l)
    return R
def paragrafos(L,f):
    """linhas de um PDF -> parágrafos: tira cabeçalho e rodapé repetidos e só abre parágrafo novo em rótulo, título ou observação"""
    PG=[];
    for l in L:
        if re.match(r'^@@\d+$',l):PG.append([])
        elif PG and lig(l):PG[-1].append(re.sub(r'^(T[IÍ]TULO|CAP[IÍ]TULO|SE[CÇ][AÃ]O|SUBSE[CÇ][AÃ]O)(?=[IVXLC]+\b)',r'\1 ',re.sub(r'(?<=\d)\.\s?º','º',lig(l))))
    from collections import Counter
    sd=lambda l:re.sub(r'\d+','#',l);C=Counter(sd(l) for g in PG for l in set(g[:4]+g[-4:]));lim=max(4,len(PG)*.12);rep={k for k,v in C.items() if v>=lim and not re.match(r'^(Art|§|Par[aá]|[IVX]+ ?[-–]|(?:Emenda|Constitucional|n[º°]|de) .*\)?\W*$)',k)}
    f.cab=sorted(rep)[:12];O=[];ult=0
    for g in PG:
        g=[l for i,l in enumerate(g) if not ((i<5 or i>=len(g)-5) and sd(l) in rep) and not re.fullmatch(r'[-– ]*\d{1,3}[-– ]*',l)]
        for l in g:
            a=O[-1] if O else '';fim=bool(re.search(r'([.;:”"!]|\(NR\)|\(AC\)|\)|; e|; ou)$',a)) or not a;k=rot(l);novo=False
            if re.match(r'^(DJ[EUe]?\b|DOU|D[Oo][- ]?e\b|D\.O|Plenário\W|Acórdão|Relatora?\b|Rel\.|ADIN?\b)',l):novo=False
            elif CB.match(l) or re.match(r'(?i)^(ATO DAS DISPOSI|PRE[AÂ]MBULO)',l) and len(l)<90 or re.match(r'(?i)^\W*(Redação (anterior|original|dada pela emenda[^(]{0,60}:\s*$)|Dispositivo revogado|NOTA:|\d{1,3} V ?er ADI)',l) or (getattr(f,'__name__','') in('AL','MG') and O and re.match(ANT,O[-1]) and not re.search(r'\([^()]*$',O[-1])):novo=True
            elif k and not (k[0]<2 and NVR.match(l[len(RT.match(re.sub(r'^["“”]\s*(?=(?:Art|§|[IVXLC]+\s*[-–—]))','',l))[0]):] if RT.match(l) else '')):
                if k[0]==0:
                    x=int(k[1].split('-')[0]);novo=x in(ult,ult+1) and (fim or a.isupper() or x==ult+1) or x==1 and (fim or a.isupper()) or ((fim or getattr(f,'__name__','')=='AP' and (CB.match(a) or a.isupper())) and ult<x<ult+4);ult=x if novo else ult
                elif k[0]==4:novo=fim or a.rstrip().endswith(',')
                else:novo=fim or a.isupper() or k[0]<=2 and l[:1] in '§P'
            elif re.match(r'^[("“\[*]*\s*(?:Reda|Revog|Inclu|Acres|Acr[eé]s|Renum|Supr|Vide|Alter|NR|Par[aá]grafo (?:com|acr|inc|rev)|Inciso (?:com|acr|inc|rev)|Artigo (?:com|acr|inc|rev))',l) and l[0] in '(*' :novo=False
            elif CB.match(a) and re.search(r'^\S+\s+\S+\s*[-–]?$',a):novo=True
            elif fim and re.match(r'^(Pal[aá]cio|Sala d|Plen[aá]rio|Mesa da|[A-ZÀ-Ú][a-zà-ú]+(?: [A-ZÀ-Ú][a-zà-ú]+)?(?:\s?[/(][A-Z]{2}\)?)?, (?:em )?\d)',l):novo=True
            elif a.isupper() and not l.isupper() and not rot(a):novo=True
            elif fim and not a.isupper() and (l.isupper() or re.match(r'^(Seção|Capítulo|Título|Subseção)',l)):novo=True
            if novo or not O:O.append(l)
            elif re.search(r'[A-Za-zà-ú]-$',a):O[-1]=(a[:-1] if l[:1].islower() else a)+l
            else:O[-1]=a+' '+l
    return O
def preSC(L):
    O=[]
    for l in L:
        l=re.sub(r'(\d{1,2})F\1F(?:\d{1,3}F)*\s*(?:/\s*)?',' ',l) if not l.startswith('@@') else l
        l=re.sub(r'^(\s*Art\. ?\d+(?:-[A-Z])?)\s+\.\s',r'\1. ',l)
        if re.match(r'^\W*(?:E\.?C\.?|Emendas? Constituciona(?:l|is))\s*n?[º°s.]*\s*\d+\s*[–-]',l):continue
        l=re.sub(r'\(Revogado\s*[–-]\s*EC\s*(?:nº\s*)?(\d+)\)',r'(Revogado pela Emenda Constitucional nº \1)',l);O.append(re.sub(r'^(\s*[IVXLC]+)- ',r'\1 - ',re.sub(r'\s*\((?:NR|AC)\)','',l)))
    return O
EMD={'PB':[('59+','Art. 59-A. Em caso de vacância do cargo de Presidente da Assembleia Legislativa ou sendo este afastado por determinação judicial transitada em julgado, a sucessão far-se-á, de forma imediata e permanente, pelo 1º, 2º, 3º e 4º Vice-Presidentes, respectivamente, conforme ordem estabelecida no Regimento Interno da Casa Legislativa.',60,'18/06/2025'),('172+','Art. 172-A. (Incluído pela Emenda Constitucional nº 61, de 18/06/2025, e declarado inconstitucional pelo Supremo Tribunal Federal na ADI nº 7.868)',0,'')]}
ASS=r'(?i)^\W*[A-ZÀ-Ú][\wÀ-ú .]{2,28}(?:\s?[(/-]\s?\w\w\)?)?,\s*(?:em\s+)?\d+º?\s+de\s+(?:setembro|outubro|dezembro)\s+de\s+(?:1989|1991)'
EMD['MA']=[('92.II','II - o Procurador-Geral do Estado, o Procurador-Geral da Justiça e o Defensor Público-Geral do Estado;',102,'11/12/2025'),
 ('109','Art. 109. A Defensoria Pública é instituição permanente, essencial à função jurisdicional do Estado, incumbindo-lhe, como expressão e instrumento do regime democrático, a orientação jurídica, a promoção dos direitos humanos e a defesa, em todos os graus, judicial e extrajudicial, dos direitos individuais e coletivos, de forma integral e gratuita, aos necessitados, na forma do inciso LXXIV do art. 5º da Constituição Federal.',102,'11/12/2025'),
 ('111.§u','REV',102,'11/12/2025'),
 ('111+',['Art. 111-A. À Defensoria Pública é assegurada autonomia funcional e administrativa, bem como a iniciativa de sua proposta orçamentária, dentro dos limites estabelecidos na lei de diretrizes orçamentárias e nos termos do art. 99, § 2º, da Constituição Federal.',
  '§ 1º São princípios institucionais da Defensoria Pública a unidade, a indivisibilidade e a independência funcional, aplicando-se também, no que couber, o disposto no art. 93 e no inciso II do art. 96 da Constituição Federal.',
  '§ 2º Caberá à Defensoria Pública, no exercício de sua autonomia:','I - organizar os serviços auxiliares;','II - praticar atos próprios de gestão;','III - compor os seus órgãos de administração superior e de atuação;','IV - elaborar suas folhas de pagamento e expedir os competentes demonstrativos;','V - praticar atos e decidir sobre a situação funcional e administração do pessoal ativo e inativo da carreira e dos serviços auxiliares, organizados em quadros próprios;','VI - exercer outras competências decorrentes de sua autonomia.',
  '§ 3º Compete privativamente ao Defensor Pública-Geral propor ao Poder Legislativo a criação e a extinção dos cargos da carreira e dos serviços auxiliares, bem como a fixação e revisão dos subsídios dos membros e dos vencimentos dos servidores, além de dispor sobre a organização e o funcionamento da administração da Defensoria Pública, observadas as normas constitucionais aplicáveis.'],102,'11/12/2025'),
 ('136-B','Art. 136-B. As Emendas Parlamentares individuais ao Projeto de Lei Orçamentária serão aprovadas no limite de 1,55% (um inteiro e cinquenta e cinco centésimos por cento) da receita corrente líquida do exercício anterior ao do encaminhamento do projeto, observado que a metade desse percentual será destinada a ações e serviços públicos de saúde.',103,'19/12/2025'),
 ('136-B.§1','§ 1º É obrigatória a execução orçamentária e financeira das programações oriundas de emendas individuais, em montante correspondente ao limite a que se refere o caput deste artigo, conforme os critérios para a execução equitativa da programação definidos na lei complementar prevista no § 9º do art. 136 desta Constituição.',103,'19/12/2025'),
 ('136-B.§1+','§ 1º-B As programações orçamentárias previstas no caput deste artigo não serão de execução obrigatória nos casos dos impedimentos de ordem técnica.',103,'19/12/2025'),
 ('136-B.§1+','§ 1º-A A execução do montante destinado a ações e serviços públicos de saúde previsto no caput deste artigo, inclusive custeio, será computada para fins do cumprimento do inciso II do § 2º do art. 198 da Constituição Federal, vedada a destinação para pagamento de pessoal ou encargos sociais.',103,'19/12/2025')]
def PDF(uf,fim=r'(?i)^(Pal[aá]cio|Sala das|Sala de|Plen[aá]rio|Mesa da|Este texto|EMENDAS? CONSTITUCION)|^[^.;]{3,40},\s*(?:em )?\d\d/(?:09|10|12)/(?:1989|1991)\b|, (?:em )?\d+º? de (?:outubro|setembro|dezembro) de (?:1989|1991)',pre=None,atoe=r'(ATO DAS DISPOSI|DISPOSI[CÇ][OÕ]ES CONSTITUCIONAIS TRANSIT|DISPOSI[CÇ][OÕ]ES TRANSIT)'):
    def f(L):
        if uf=='SC':L=preSC(L)
        if pre:L=pre(L)
        # titulo das disposicoes transitorias, inteiro e em uma linha so
        M=[]
        for l in L:
            l=re.sub(r'(?i)^\s*T[IÍ]TULO\s+[IVXLC]+\s*[-–—]\s*(?=ATO\s+DAS\s+DISPOSI)','',l)
            if M and re.match(r'^\W*TRANSIT[OÓ]RIAS\W*$',l) and re.match(r'^\W*(ATO )?(DAS )?DISPOSI[CÇ][OÕ]ES CONSTITUCIONAIS\W*$',M[-1]):M[-1]='ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS';continue
            if uf in('AP','RO','CE'):l=re.sub(LETRA,r'\1-\2.',l)
            if uf=='RO':l=re.sub(r'(?i)\b(?:Nova Redação|NR) dada pela','Redação dada pela',re.sub(r'\s*Dispositivo revogado:.*$','',l))
            M.append(l)
        if uf=='AL':M=[l for l in M if not re.search(r'\.{6,}\s*\d*\s*$',l)]
        O=paragrafos(M,f)
        if uf in('AL','MG'):O=tira_antiga(O,f)
        if uf=='RO':
            f.dump=[];O=tira_anterior(O,f);O=[x for x in O if not re.match(r'(?i)^\W*Redação original',x)]
            for i,x in enumerate(O):
                x=re.sub(r'\s*[–-]\s*(?:Republicad[ao]|D\.?[Oo]\.?[- ]?[eE]?\b)(?:[^()]|\([^()]*\))*?(?=\))','',x)
                k=rot(x)
                if k and re.match(r'\W*REVOGADO\b',k[3]):
                    n=re.search(r'\((?:Dispositivo )?[Rr]evogad[^()]*\)',x);x=k[2].strip()+' '+(n[0] if n else '(Revogado)')
                O[i]=x
        O=[x for x in O if not re.match(r'(?i)^\W*(Redação anterior|Dispositivo revogado|\d{1,3} V ?er ADI)\b',x)]
        if uf=='CE':
            O=[re.sub(r'(?<=[.;,a-zà-ú)])\s*\.{0,2}\s?\d{1,3}(?=\s*\((?:Reda|Inser|Inclu|Revog|Supr|Decl|Renum|Subst))','',re.sub(r'^((?:Art\. ?\d+(?:-[A-Z])?\.?|§ ?\d+º?\.?|[IVXLC]+ ?[-–]|[a-z]\))\s*[. ]*)\d{1,3}\.?\s*(?=\()',r'\1 ',re.sub(r'\s*\b\d{1,3} V ?er ADI[^()]*?Anexo II\.?','',x))) for x in O]
        # o que vem depois da assinatura (emendas, indice) nao e a constituicao
        ar1=lambda i:any((k:=rot(x)) and k[0]==0 and k[1]=='1' for x in O[i+1:i+4])
        q=next((i for i,l in enumerate(O) if i>100 and re.match(atoe,l,re.I) and ar1(i)),None)
        if q:
            for i in range(q-1,100,-1):
                if re.match(atoe,O[i],re.I):O[i-1]+=' '+O[i];del O[i];q-=1
            if not re.match('(?i)ATO DAS',O[q]):O[q]='ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS'
            z=next((i for i in range(q+5,len(O)) if re.match(ASS,O[i]) or re.match(r'(?i)^\W*EMENDAS? (CONSTITUCIONA(L|IS)|À CONSTITUI)',O[i])),None);f.corte=str(O[z-1:z+2])[:330] if z else 'SEM CORTE'
            if z:O=O[:z]
        # pula o sumário: começa no preâmbulo que vem logo antes do art. 1º com texto
        i1=next(i for i,l in enumerate(O) if (k:=rot(l)) and k[0]==0 and k[1]=='1' and len(l)>60);a=max([i for i,l in enumerate(O[:i1]) if re.match(r'(?i)^\W*PRE[AÂ]MBULO',l)] or [None],key=lambda x:x or 0)
        if a is None:a=i1-1;O.insert(a,'PREÂMBULO')
        if len(O[a])>14:O[a:a+1]=['PREÂMBULO',re.sub(r'(?i)^\W*PRE[AÂ]MBULO\W*','',O[a])]
        O=O[a:];O[0]='PREÂMBULO';f.longos=[l[:70] for l in O if len(l)>1700][:12];f.baixos=[l[:80] for l in O if l[:1].islower() and not rot(l)][:12]
        P=vence(limpa(O,f,JUIZG),f) if uf in('RO','RS','SE','ES','SC','CE','AP','AL','MG') else limpa(O,f,JUIZG)
        i=next((i for i,l in enumerate(P) if isinstance(l,str) and re.match(atoe,l,re.I) and i>100),None)
        if i is not None and not re.match('(?i)ATO DAS',P[i]):P[i]='ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS'
        aplica(P,EMD.get(uf,[]),f);return corta(P,fim,f=f)
    f.__name__=uf;f.bloco=uf in('RS','SE','ES','SC','CE');f.ultima=uf=='CE';f.velha_depois=uf in('RS','SC','CE','AP','RO');f.primeira=uf in('SC','AP','RO');return f
BD='https://www2.senado.leg.br/bdsf/bitstream/handle/id/'
UF.update({'RR':[BD+'70439/Constituicao_Estado_RR.pdf?sequence=8&isAllowed=y'],'AP':[BD+'70441/Constituicao_Estado_AP.pdf?sequence=8&isAllowed=y'],'MA':[BD+'70443/Constituicao_Estado_MA.pdf?sequence=15&isAllowed=y'],'MT':[BD+'70444/Constituicao_Estado_MT.pdf?sequence=5&isAllowed=y'],'PB':[BD+'70448/Constituicao_Estado_PB.pdf?sequence=8&isAllowed=y'],'RS':[BD+'70451/Constituicao_Estado_RS.pdf?sequence=13&isAllowed=y'],'SC':[BD+'70453/Constituicao_Estado_SC.pdf?sequence=9&isAllowed=y'],'SE':[ARQ['SE']]})
UF.update({'RS':['https://www2.al.rs.gov.br/dal/LinkClick.aspx?fileticket=AixRs5bbgtw%3D&tabid=3683&mid=5359'],'MT':['https://storage.al.mt.gov.br/api/v1/download/default/1118053'],'SC':['https://leis.alesc.sc.gov.br/anexo-documento/101'],'ES':[ARQ['ES']],'CE':[BD+'70432/Constituicao_Estado_CE.pdf?sequence=9&isAllowed=y'],'MG':[BD+'70446/Constituicao_Estado_MG.pdf?sequence=11&isAllowed=y'],'AL':[BD+'70455/Constituicao_Estado_AL.pdf?sequence=5&isAllowed=y'],'AC':['https://www.al.ac.leg.br/wp-content/uploads/2017/05/CONSTITUICAO_ACRE.pdf'],'RR':['https://atos.tjrr.jus.br/atos/detalhar/11'],
 'PI':['https://www.tcepi.tc.br/wp-content/uploads/2025/09/Constituicao-do-Estado-do-Piaui-de-1989.pdf']})
def RR(L):
    L=[re.sub(r'^(\W*Art\s*\.?\s*10)[\s.º°oª–—-]*([B-Z])\s*[.º–-]+\s*(?=[A-Z])',r'\1-\2. ',l) for l in L]
    return corta(vence(limpa(L[next(i for i,l in enumerate(L) if re.match(r'(?i)^\W*PRE[AÂ]MBULO',l)):],RR,JUIZG),RR),r'(?i)^(Pal[aá]cio|Sala das|Boa Vista)|^Este texto|05/10/1989\W*$|31/12/1991\W*$',f=RR)
PRONTOS={'SP':SP,'PR':PR,'BA':BA,'DF':DF,'PE':PE,'MS':MS,'AM':AM}
def AC(L):
    i=next((i for i,l in enumerate(L) if re.match(r'(?i)^\W*PRE[AÂ]MBULO',l)),None);L=L[i:] if i is not None else ['PREÂMBULO']+L
    L[0]='PREÂMBULO';return corta(vence(limpa(L,AC,JUIZG),AC),r'(?i)^(Pal[aá]cio|Sala das|Rio Branco|Assembleia Legislativa do Estado do Acre, com)|05/10/1989\W*$',f=AC)
NE=r'((?:Redação dada|Nova redação dada|Dispositivo (?:\w+ )?(?:inclu[ií]do|revogado|renumerado|acrescentado|acrescido|alterado|suprimido|inserido|exclu[ií]do)|(?:Artigo|Parágrafo|Inciso|Alínea|Caput|Item|Título|Capítulo|Seção|Subseção|Expressão)[^.()]{0,40}?(?:inclu[ií]d|revogad|renumerad|acrescentad|acrescid|alterad|suprimid)[oa])[^.()]{0,60}?Emendas? Constituciona(?:l|is) n[º°.o]*\s*\d+(?:/\d{4})?(?:\s*,?\s*de\s+\d{1,2}[º°]?(?:\s+de\s+\w+\s+de\s+|[/.]\d{1,2}[/.])\d{2,4})?(?:,? produzindo efeitos a partir de \d{1,2}[º°]?(?: de \w+ de |[/.]\d{1,2}[/.])\d{4})?)\.?'
DIN=r'(?:(?<=[.;\]⟧):,”"])|(?<=⟧ ))\s*\.?\s*((?:Dispositivo (?:declarado|revigorado|conferido|com )|Declarad[oa] |A express[ãa]o|As express[õo]es|Express[ãa]o:|Express[õo]es:|ADI n)(?:[^⟦⟧()]|\([^()]*\))*?(?:[Ii]nconstitu|revigorad|interpreta)(?:[^⟦⟧()]|\([^()]*\))*?)(?=\s*(?:\(Suprimido|\(Revogado|\(Inclu|\(Reda|$))'
def ES(L):
    i=next(i for i,l in enumerate(L) if re.match(r'^\W*N[óo]s, ',l));L=['PREÂMBULO']+L[i:];O=[];b=None
    def fecha():
        nonlocal b
        if b:
            d=' '.join(x for x in b if not re.match(r'(?i)^(Relator|Requerente|Requerid|Interess)',x));d=re.sub(r'(?i)^Nota:\s*','',d)
            if re.search(r'(?i)inconstitu',d) and not re.search(r'(?i)perdeu o objeto|prejudicad|improcedente|negou seguimento|não conhec|julgou extint',d):O.append('Obs: '+d.strip(' .'))
        b=None
    for l in L:
        c=re.sub('[⟦⟧]','',l).strip()
        if re.match(r'(?i)^\W*(Nota:|ADI ?(n|\d))',c):fecha();b=[c];continue
        if b is not None and re.match(r'(?i)^(Relator|Requerente|Requerid|Interess|Decis|Liminar|Medida Caut|Resultado|Julgamento|Publica)',c):b.append(c);continue
        fecha()
        l=re.sub(r'^\s*([A-Za-z]{1,3})⟦(?=[a-z]*\.? ?\d)',r'⟦\1',l)
        l=re.sub(r'\s*Dispositivo ficar[áa] revogado,? a partir de 1º de janeiro de (\d{4}),? por for[çc]a da (Emenda Constitucional nº \d+, de [^.]{6,24}\d{4})\.?',lambda m:f' (Vale até 31/12/{int(m[1])-1}: a {m[2]}, revoga este dispositivo a partir de 01/01/{m[1]})',l)
        l=re.sub(NE,lambda m:'('+re.sub(r'^Dispositivo (\w)',lambda q:q[1].upper(),m[1]).replace('Excluído','Suprimido').replace('excluído','suprimido')+')',l)
        l=re.sub(r',? produzindo efeitos a partir de ([^()]+)\)',r') (Efeitos a partir de \1)',l);l=re.sub(r'(?<=[.:;]) (Parágrafo único transformado em [^()]*?Emenda Constitucional nº \d+, de [^.()]*\d{4})\.?',r' (\1)',l)
        if '⟦' in l and re.search('(?i)revigorad',l):l=re.sub('[⟦⟧]','',l)
        l=re.sub(DIN,lambda m:' ('+re.sub(r'^Dispositivo d','D',m[1].strip(' .'))+')',l);O.append(l)
    fecha();O=[re.sub(r'\(\(([^()]*)\)\)',r'(\1)',l) for l in O if not re.fullmatch(r'[a-zà-ú]{1,6}\.',l.strip())]
    P=[re.sub(r'^\[(Art\. \d+\S*|§ ?\d+º?(?:-[A-Z])?\.?|Parágrafo único\.|[IVXLC]+ -|[a-z]\)) ',r'\1 [',x) if isinstance(x,str) else x for x in vence(limpa(O,ES,JUIZG),ES) if x!='ual.']
    return corta(P,r'(?i)^(Vit[oó]ria,|Sala das|Pal[aá]cio)|05/10/1989',f=ES)
def SE(L):
    i=next(i for i,l in enumerate(L) if re.match(r'(?i)^\W*PRE[AÂ]MBULO',l));L=['PREÂMBULO']+[re.sub(r'^(⟦?)/(?=[IVXLC§])',r'\1',l) for l in L[i+1:] if l.strip()!='Texto compilado']
    return corta(vence(limpa(L,SE,JUIZG),SE),r'(?i)^(Aracaju,|Sala das|Pal[aá]cio)|05/10/1989',f=SE)
ES.primeira=ES.velha_depois=False
EMD['RN']=[('t33+','Art. 34. O Governador do Estado poderá propor, em 2023, por meio de projeto de lei complementar, alteração do método de correção dos limites a que se refere o § 1º do art. 33 deste Ato das Disposições Constitucionais Transitórias.',19,'19/12/2019')]
EMD['RO']=[('99.§u','Parágrafo único. (Inconstitucional) (ADI 5281 e 5324 - Decisão 11/05/2021)',0,''),('16.§4+','§ 4º-A. Compete ao Estado explorar, diretamente ou mediante autorização, concessão ou permissão, os serviços de transporte rodoviário intermunicipal de passageiros, na forma da lei, observada a exigência de prévia licitação para a concessão e a permissão.',180,'18/12/2026')]
def PI(L):
    return corta(limpa([re.sub(r'\s*(?:Altera[çc][ãa]o|Inclus[ãa]o) feita pel[oa] .*$','',l) for l in L],PI,JUIZG),r'(?i)^(Teresina|Sala das)|05/10/1989',f=PI)
PRONTOS['PI']=PI;PRONTOS['AC']=AC
ANO_RN={'13':'2014','18':'2019','19':'2019','20':'2020'}
def preRN(L):
    """o PDF solta o fim de algumas notas ("de 2014)") em outra linha: fecha a nota e tira a sobra"""
    L=[l for l in L if l.strip()];O=[];ab=lambda x:x.count('(')-x.count(')')
    for i,l in enumerate(L):
        c=l.strip()
        if re.fullmatch(r'(?:de )?\d{4}\)',c) and O:
            j=len(O)-1
            while j and O[j].startswith('@@'):j-=1
            u=' '.join(O[max(0,j-2):j+1]);k=u.rfind('(')
            if k<0 or ')' in u[k:]:continue
        m=re.search(r'\((?:Inclu|Reda|Renum|Repos|Acres)[^()]*Constitucional nº (\d+),?(?: de)?$',c)
        n=next((x.strip() for x in L[i+1:] if not x.startswith('@@')),'')
        if m and m[1] in ANO_RN and rot(n):c=re.sub(r',?(?: de)?$','',c)+f', de {ANO_RN[m[1]]})'
        O.append(c)
    return O
def prePA(L):
    L=[re.sub(r'\(INCONSTITUCIONAL\)\s*\d+','(Inconstitucional)',l).replace('(INCONSTITUCIONAL)','(Inconstitucional)') for l in L]
    """notas com marcador (▪ ou *) viram parenteses"""
    L=[y for l in L for y in re.split(r'(?<=\S)\s*(?=[▪\uf0a7\uf0b7])',l)]
    O=[];n=None
    for l in L:
        c=re.sub(r'^\.(?=▪)','',l.strip())
        if n is not None:
            if c and not c.startswith('@@') and (not rot(c) or n=='') and not CB.match(c) and not re.match(r'^[▪•*]',c) and not re.search(r'\d/\d{2,4}\W*$|\d{4}\W*$|\)\W*$',n):n+=' '+c;continue
            if c.startswith('@@') and not re.search(r'\d/\d{2,4}\W*$|\d{4}\W*$|\)\W*$',n):continue
            O.append('('+n.strip(' .;')+')');n=None
        if re.fullmatch(r'[▪•\uf0a7\uf0b7]',c):n='';continue
        m=re.match(r'^[▪•*\uf0a7\uf0b7]\s*(?=\S)(.*)$',c)
        if m and (c[0]!='*' or re.search(r'(?i)emenda|reda[çc]|inclu|acresc|revog|inser|ADI|suspens|inconst|renumer|suprim',m[1])):n=re.sub(r'^V\.\s*(?=lei|art|decreto|ADI)','Vide ',m[1]);continue
        O.append(l)
    if n:O.append('('+n.strip(' .;')+')')
    return [re.sub(r'(?<=[.;])\s+\.$','',x) for x in O]
def MG(L):
    """texto atualizado da ALMG (corpo e transitórias): sai a transcrição do que foi revogado e o que está riscado"""
    ROTU=r'^(Art\. ?[\d.]+[º°]?(?:-[A-Z]+)?|§ ?\d+[º°]?(?:-[A-Z]+)?|Parágrafo único|[IVXLC]+(?:-[A-Z]+)?|[a-z]\))';O=[];i=0;f=MG;f.velhas=0;f.risc=[]
    L=[l.strip() for l in L if l.strip()]
    while i<len(L):
        l=L[i]
        if re.match(r'(?i)^Dispositivos? (revogado|suprimido)s?:',l):
            j=i+1
            while not re.search(r'["”]\W*$',L[j]) and j<i+12 and not L[j+1].startswith('('):j+=1
            f.velhas+=1;i=j+1;continue
        if l.startswith('⟦'):          # riscado: vale a redação que vem depois; se foi revogado, fica o aviso
            j=i+1
            while L[j].startswith('('):j+=1
            r=[x for x in L[i+1:j] if re.search('(?i)revogad|suprimid',x)];f.risc.append(l[1:60]+' -> '+(r[0][:80] if r else L[j][:80]))
            if r:O.append(re.match(ROTU,l[1:])[1]+' - '+r[-1])
            i=j;continue
        if O and (re.match(r'^[a-zà-ú]',l) and not re.match(r'^[a-z]\)',l) or re.match('^Deficiência e do Idoso',l)) and not O[-1].startswith('('):O[-1]+=' '+l;i+=1;continue
        if l.startswith('(') and l.count('(')>l.count(')'):l+=')'
        if re.match(r'(?i)^\([^()]*regulamentad',l) and not re.search(r'ADI',l):i+=1;continue
        m=re.match(r'^(\(.*?Emenda à Constituição nº \d+, de [\d/]+), produzindo (efeitos [^()]*)\)$',l)
        if m:
            l=m[1]+')';k=len(O)-1
            while k and O[k].startswith('('):k-=1
            O[k]+=f' (Observação: produz {m[2].strip(" .")})'
        O.append(l);i+=1
    return corta(limpa(O,MG,JUIZG),r'(?i)^(Pal[aá]cio|Sala das|PARTICIPANTES)',f=MG)
RJN={'13.V':'(Inconstitucional: ADI nº 1.221, STF)','69':'(Interpretação do STF na ADI nº 234: a autorização legislativa só é exigida quando a venda das ações fizer o Estado perder o controle acionário)','77.XVII':'P:ADI nº 227, STF','82.§3':'(Inconstitucional: ADI nº 247, STF)',
 '90.§3':'(Inconstitucional a expressão “pelo prazo máximo de um ano” e não recepcionada a expressão “com vencimentos e vantagens integrais”: ADI nº 239, STF)','99.IV':'(Inconstitucional: ADI nº 678, STF)','99.XIII':'(Inconstitucional: ADI nº 4.772, STF)','99.XIV':'(Inconstitucional quanto ao Defensor Público Geral do Estado: ADI nº 558, STF)',
 '99.XX':'(Inconstitucional: ADI nº 676, STF)','99.XXXI':'(Inconstitucional: ADI nº 676, STF)','99.XXXIII':'(Inconstitucional: ADI nº 234, STF)','100':'(Inconstitucional a expressão “e Procuradores Gerais”: ADI nº 558, STF)','101':'P:ADI nº 4.700, STF','143.§1':'P:ADI nº 678, STF','147':'P:ADI nº 4.772, STF','147.§1.I':'(Inconstitucional: ADI nº 4.772, STF)','147.§1.II':'P:ADI nº 4.772, STF',
 '147.§3':'(Inconstitucional: ADI nº 1.022, STF)','147.§4':'(Inconstitucional: ADI nº 1.022, STF)','156':'(Redação original, restabelecida pela ADI nº 2.700, STF)','161.IV.d.2':'(Inconstitucional quanto aos membros das Procuradorias Gerais do Estado, da Assembleia Legislativa e da Defensoria Pública e aos Delegados de Polícia: ADI nº 558, STF)','161.IV.d.3':'(Inconstitucional quanto aos Vice-Prefeitos e Vereadores: ADI nº 558, STF)',
 '171.§1':'(Inconstitucional quanto à eleição por voto secreto e universal e à exigência de mais de dois anos de atividade: ADI nº 558, STF)','179.§2':'(Declarado inconstitucional quando era o § 3º: ADI nº 558, STF)','182.§u':'(Inconstitucional: ADI nº 138, STF)','196.VI.d':'L:ADI nº 773, STF','218':'P:ADI nº 238, STF','248.I':'P:ADI nº 241, STF',
 '308.XII':'(Inconstitucional: ADI nº 2.997, STF)','309':'(Inconstitucional: ADI nº 4.102, STF)','309.§1':'(Inconstitucional: ADI nº 4.102, STF)','314':'(Inconstitucional: ADI nº 4.102, STF)','314.§2':'P:ADI nº 4.102, STF','314.§5':'(Inconstitucional: ADI nº 4.102, STF)','345.VI':'(Inconstitucional quanto ao Vice-Prefeito: ADI nº 558, STF)',
 '349':'(Inconstitucional: ADI nº 558, STF)','355.§u':'(Inconstitucional: ADI nº 558, STF)','357.§u':'(Inconstitucional: ADI nº 1.841, STF)','t51.§u':'P:ADI nº 3.463, STF','t92':'(Inconstitucional: ADI nº 237, STF)','90.§4':'(Declarado inconstitucional: TJRJ, representação nº 0031439-78.2010.8.19.0000)','91.§13':'(Declarado inconstitucional: TJRJ, representação nº 0031439-78.2010.8.19.0000)','102.§9':'(Inconstitucional: TJRJ, ADI nº 0044492-72.2023.8.19.0000)',
 '183.§4.b':'(Inconstitucional: ADI nº 244, STF)','128.§6':'(Eficácia suspensa: ADI nº 4.190, STF, medida cautelar)','128.§7':'(Eficácia suspensa: ADI nº 4.190, STF, medida cautelar)'}
RJP={'238','234','243','2931','227','4782','3848','3478','858','3208','244','3644','245','138','237','553','240','1348','552','233','551','242','248','1448','249','231','250','308','139','222','247','230','241','4102','4609'}
def RJ100(L):
    """Emenda Constitucional nº 100, de 17/12/2026 (texto do banco de leis da ALERJ), posterior à página consolidada"""
    if any('Constitucional nº 100/2026' in l or re.search(r'Emenda Constitucional nº 100, de 17',l) for l in L):return L
    L=list(L);N='¤* Nova redação dada pela Emenda Constitucional nº 100, de 17 de dezembro de 2026';A=N.replace('Nova redação dada','Acrescentado');R=N.replace('Nova redação dada','Parágrafo renumerado')
    def acha(r,a=0):return next(i for i in range(a,len(L)) if re.match(r,L[i]))
    FIM=r'^[¤* ]*(?:Art\.|@@@|TÍTULO|CAP[IÍ]TULO|Cap[ií]tulo|Seção|Subseção)'
    i=acha(r'^\* *Parágrafo único\. Cada Poder e cada Instituição Constitucional instituirá');L[i]=re.sub(r'^\* *Parágrafo único\.','§ 1º',L[i])
    j=acha(r'^[¤* ]*II - o Fundo Público Especial será submetido',i);k=j+1
    while not re.match(FIM,L[k]):k+=1
    L[k:k]=['III - Lei específica, de iniciativa do respectivo órgão dirigente, poderá autorizar a utilização de receitas próprias e disponibilidades financeiras dos fundos públicos especiais para o financiamento de despesas de pessoal e encargos sociais dos respectivos Poderes e instituições constitucionais, inclusive despesas de exercícios anteriores e obrigações decorrentes de decisões judiciais, desde que observadas as vinculações constitucionais e federais, as finalidades legalmente estabelecidas e as normas de responsabilidade fiscal.',A,
     '§ 2º É vedada a transferência aos fundos públicos especiais de recursos financeiros provenientes dos repasses duodecimais de que trata o caput deste artigo, inclusive dos respectivos rendimentos de aplicação financeira, observado o disposto no § 1º do art. 168 da Constituição Federal.',A,
     '§ 3º Os saldos financeiros decorrentes dos recursos entregues na forma do caput deste artigo, inclusive os respectivos rendimentos de aplicação financeira, deverão ser restituídos ao caixa único do Tesouro Estadual ou terão seus valores deduzidos das primeiras parcelas duodecimais do exercício seguinte, nos termos do § 2º do art. 168 da Constituição Federal.',A]
    L.insert(i+1,R)
    i=acha(r'^[¤* ]*Parágrafo único\. Excetuam-se da transferência ao Tesouro');k=i+1
    while not re.match(FIM,L[k]):k+=1
    I=['I - recursos destinados ao financiamento das ações e serviços públicos de saúde e à manutenção e desenvolvimento do ensino de que tratam, respectivamente, os incisos II e III do § 2º do art. 198 e o art. 212 da Constituição Federal;','II - receitas de contribuições previdenciárias;','III - receitas de contribuições dos servidores para assistência à saúde;','IV - receitas que pertencem aos Municípios ou à União;','V - demais transferências obrigatórias e voluntárias entre entes da Federação com destinação especificada em lei;','VI - recursos de convênios, acordos judiciais, e ajustes com Ministério Público e Tribunal de Contas, bem como operações de crédito, quando houver;','VII - fundos dos Poderes Legislativo e Judiciário, do Ministério Público, Defensoria Pública e da Procuradoria Geral do Estado do Rio de Janeiro;','VIII - recursos públicos provenientes da exploração do petróleo e do gás natural, com a finalidade de constituir uma poupança pública para gerações futuras.']
    L[i:k]=['Parágrafo único. Excetuam-se da transferência ao Tesouro de que trata o caput deste artigo:',N]+[y for x in I for y in(x,N)]
    i=acha(r'^Art\. 333\.')
    L[i:i]=['§ 1º Os passivos não liquidados, cuja competência tenha ocorrido a partir do ano de 2015 até 31 de dezembro de 2020, serão extintos, salvo se for o caso de despesas de exercícios anteriores, nos termos da Lei Federal nº 4.320, de 17 de março de 1964.',A,'§ 2º Os valores correspondentes aos percentuais não destinados à Fundação Carlos Chagas Filho de Amparo à Pesquisa do Estado do Rio de Janeiro – FAPERJ –, nos exercícios financeiros de 2015 a 2020, não constituirão obrigação de compensação ou de aplicação pelo Estado em exercícios financeiros subsequentes.',A]
    i=acha(r'^[¤* ]*Art\. 96\. Enquanto perdurar o Estado de Calamidade');k=i+1
    while not re.match(FIM,L[k]):k+=1
    L[i:k]=['Art. 96. Durante a vigência da participação do Estado do Rio de Janeiro no Programa de Pleno Pagamento de Dívidas dos Estados – PROPAG –, instituído pela Lei Complementar Federal nº 212, de 13 de janeiro de 2025, além do percentual disposto no art. 94 deste Ato das Disposições Constitucionais Transitórias, o Poder Executivo poderá desvincular e utilizar o percentual adicional de 20% (vinte por cento) da disponibilidade financeira do Fundo Estadual de Conservação Ambiental e Desenvolvimento Urbano – FECAM –, observadas as vinculações e restrições estabelecidas pela Constituição Federal e pela legislação federal aplicável.',N]
    return L
def RJ(L):
    """seções da Constituição na página da ALERJ: ¤ = letra pequena (notas e decisões), ⟦⟧ = riscado"""
    L=RJ100(L) if len(L)>2000 or 'EC100' in L[0] else L
    f=RJ;f.log=[];f.usou=set();f.risc=[];O=[];K=[];esc=[None]*5;sc='';pula=True;titulo=False;p156=False;grupo=[]
    LAB=r'^(?:Art\. ?\d|§ ?\d|Parágrafo único\b|[IVXLC]+(?:-[A-Z])? ?[-–]|[a-z]\)|\d{1,2} ?[-–.] )';TIT=r'^(TÍTULO|CAPÍTULO|Capítulo|Seção|Subseção)\b'
    fmt=lambda n:f'{int(n):,}'.replace(',','.')
    def cam(l,fixa=True):
        k=rot(re.sub('[⟦⟧]','',l))
        if not k:return None
        e=list(esc);e[k[0]]=(sc+k[1]) if not k[0] else k[1];e[k[0]+1:]=[None]*(4-k[0])
        if fixa:esc[:]=e
        return '.'.join(x for x in e if x)
    cheio=lambda l:l.startswith('⟦') and '⟧' in l and not re.search(r'\w{2}',re.sub(r'\([^()]*\)','',re.sub(r'⟦[^⟧]*⟧','',l)))
    def poe(i,n):
        if n not in O[i]:O[i]+=' '+n
    i=0
    while i<len(L):
        c=L[i];i+=1
        if c.startswith('@@@'):pula=True;continue
        if pula:
            if re.match(r'^Texto d[ao]\b',c.strip('¤ ')):pula=False
            continue
        p=c.startswith('¤');l=lig(c.lstrip('¤')).replace('°','º');l=re.sub(r'⟧(\s*)⟦',r'\1',l);l=re.sub(r'⟦([\s.,;:º*()]*)⟧',r'\1',l);l=re.sub(r'^[\s*]+','',l)
        l=re.sub(r'^\**\s*SUSPENSA A EFICÁCIA DO \* ⟦§ \dº⟧ (§ \dº)\.? ⟦',r'⟦\1 ',l);l=re.sub(r'^⟦[\s*]+','⟦',l);l=re.sub(r'⟧(\w)([.;]?)\s*$',r'\1\2⟧',l);l=re.sub(r'(?<= )(\w)⟦(?=\w)',r'⟦\1',l);l=re.sub(r'^(⟦?)Il(?=\.? ?[-–])',r'\1II',l);l=re.sub(r'^II\. -','II -',l)
        if re.match(r'^(§ 1º Ficam diferidos para|§ 2º O montante nominal dos valores não pagos|§§ 1º e 2º acrescentados pela Emenda Constitucional nº 67)',l):continue      # regra da própria EC 58, transcrita em nota
        if re.match(r'^199\d(?: a 199\d)? - \d',l) and O and re.search(r'(?:redução:|\))\.?$',O[-1]):O[-1]+=' '+l;continue
        if not l or re.fullmatch(r'[_\W]+',l) or l=='FIM DO TEXTO':continue
        if re.match(r'^Art\. (?:163 -|13\.) ⟦(?:Os Tribunais de Alçada|Ficam elevadas)',l):      # suprimidos inteiros pela EC 7/1998
            esc[:]=[sc+re.search(r'\d+',l)[0]]+[None]*4;O.append('⟦'+re.sub('[⟦⟧]','',l)+'⟧ (Suprimido pela Emenda Constitucional nº 7, de 27/05/1998)')
            while '⟦' in L[i]:i+=1
            if re.search(r'nº 0?7, de 27 de maio de 1998',L[i]):i+=1
            continue
        if re.match(r'^NOTA DE CONSOLIDAÇÃO - REDAÇÃO ORIGINAL DO ARTIGO 156',l):p156=False;continue
        s1=re.sub(r'\s*\(arts?\.? [^()]*\)?\s*$','',l).strip()
        if re.match(TIT,l) and len(l)<60:O.append(re.sub(r'^Capítulo','CAPÍTULO',s1));titulo=True;continue
        if re.match('^ATO DAS DISPOSI',l) and len(l)<70:sc='t';esc[:]=[None]*5;O.append('ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS');titulo=False;continue
        if titulo and '⟦' not in l and re.sub(r'^[IVXLC]+ - ','',s1).isupper():
            t=re.sub(r'^[IVXLC]+ - (?=[A-ZÀ-Ú]{2})','',s1)
            if re.match(TIT,O[-1]) and len(O[-1])<26:O.append(t)
            else:O[-1]+=' '+t
            continue
        if l=='PREÂMBULO' or l.startswith('Nós, Deputados'):O.append(l);continue
        # notas de emenda
        if '⟦' not in l and re.match(r'(?i)^\(?(?:Nova|Reda|Acresc|Revog|Suprim|Inclu|Renum|(?:Artigos?|Par[aá]grafos?(?: único)?|Incisos?|Al[ií]neas?|Caput|§§?)[^.]{0,60}?(?:acresc|revog|suprim|renum|inclu|nova reda))',l) and re.search(r'(?i)Emenda',l) and not re.match(LAB+r'(?!.{0,40}acrescentad)',l):
            titulo=False
            m=re.search(r'(?i)Emenda(?: Constituciona?l)?\s*(?:n\s?[º°.]*\s*)*0*(\d+)(?:\s*/\s*(\d{4}))?(?:,?\s*de\s*((?:\d{1,2}º? (?:de )?\w+(?: de)? \d{4})|\d{1,2}/\d{1,2}/\d{4}|\w+ de \d{4}))?',l)
            if not m or not O or p156:continue
            q=l[:m.start()].lower();v='Revogado' if 'revog' in q else 'Suprimido' if 'suprim' in q else 'Renumerado' if 'renumer' in q else 'Incluído' if re.search('acresc|inclu',q) else 'Redação dada'
            d=m[3] or m[2] or '';d=re.sub(r'(\d{1,2}) (?!de )(\w+)',r'\1 de \2',d) if re.match(r'\d{1,2} [a-z]',d) and ' de ' not in d[:6] else d;d=re.sub(r'([a-zç]+) (\d{4})$',r'\1 de \2',re.sub(r' de (\d{4})$',r' \1',d)) if re.search('[a-z]',d) else d
            n=f'({v} pela Emenda Constitucional nº {m[1]}'+(f', de {d}' if d else '')+('; emenda declarada inconstitucional: ADI nº 2.700, STF' if re.search(r'(?i)declarada inconstitucional',l) and '2700' in l else '; declarada inconstitucional' if re.search(r'(?i)declarada inconstitucional',l) else '')+')'
            j=len(O)-1
            if v in('Revogado','Suprimido') and not O[j].startswith('⟦') and rot(O[j]) and re.search(r'(?i)^(par[aá]grafo|inciso|al[ií]nea|artigo)',l):
                k=rot(O[j]);O[j]=k[2].strip()+' '+n
            elif n not in O[j]:O[j]+=' '+n
            continue
        # decisões
        if re.match(r'(?i)^(STF|ADI|ADIN|AÇÃO DIRETA|Declarado Inconst\w*|Norma submetida)\b',l) or re.match(r'^STF - ',l):
            t=l
            while i<len(L) and L[i].startswith('¤') and '⟦' not in L[i] and not re.match(r'^[\s*]*(Nova|Acresc|Revog|STF|ADI|Regul|Suprim|Inclu|Renum|Par[aá]grafo|Inciso|Artigo|AÇÃO DIRETA)|'+LAB,L[i].lstrip('¤* ')):t+=' '+L[i][1:];i+=1
            m=re.search(r'(?:ADIN?|INCONSTITUCIONALIDADE[^\d]{0,30})\D{0,14}(\d[\d.]*)',t);nu=m[1].replace('.','') if m else ''
            if nu in RJP and not p156:
                G=[]
                for j in range(len(O)-1,-1,-1):
                    if not cheio(O[j]):break
                    G.append(j)
                if G:
                    ks={j:rot(re.sub('[⟦⟧]','',O[j])) for j in G};ks={j:k for j,k in ks.items() if k}
                    if ks:
                        top=min(k[0] for k in ks.values())
                        for j,k in ks.items():
                            if k[0]==top:poe(j,f'(Inconstitucional: ADI nº {fmt(nu)}, STF)');f.risc.append(f'{K[j] if j<len(K) else ""}{k[1]}={nu}')
            continue
        if re.match(r'(?i)^(Decis|Ementa|Acórd|A C Ó R|COMPETÊNCIA NORM|Lei(?: Complementar)? n|Lei \d|· ?Lei|Regulament|(?:Inciso|Parágrafo|Artigo|Alínea)s? (?:com )?regulament|Referendo|Nota\b|https?:|Incidentes|DATA DE PUB|MIN\.|\(?RTJ|Em virtude|- Incid|Criado por|Última Alt|Revis)',l):continue
        if p156:continue
        lab=re.match(LAB,re.sub('[⟦⟧]','',l))
        l=re.sub(r'\s*\(norma submetida[^()]*(?:\([^()]*\)[^()]*)*\)','',l);l=re.sub(r'\s*\((?:NR|AC)\)\s*[”"]?',' ',l).strip();l=re.sub(r'^Il -','II -',l);l=re.sub(r'^(Art\. ?\d+º?\.?(?: ?-)?) (?:\* ?)?0 (?=[a-z])',r'\1 O ',l);l=re.sub(r'^(Art\. ?\d+º?(?:-[A-Z])?\.?(?: ?-)?)\s*\*\s*',r'\1 ',l)
        if p and '⟦' not in l and not re.match(r'^(§ 3º O mandato do Governador|Art\. 92\. Ficam restabelecidos)',l):continue
        if not lab:
            if re.match(r'^Rio de Janeiro, ',l):O.append(l);break
            f.log.append('SEM LUGAR '+l[:110]);continue
        titulo=False
        if re.match(r'^(⟦)?Art\. 156\b',l) and L[i-1].find('1549')<0 and not any('Art. 156' in x for x in O) and any(x.startswith('NOTA DE CONSOLIDAÇÃO - REDAÇÃO ORIGINAL DO ARTIGO 156') for x in L[i:i+120]):p156=True;continue
        if re.match(r'^SUSPENSA',l):continue
        l=re.sub(r'^⟦Parágrafo único⟧\.?\s*(?=§)','',l);l=re.sub(r'^(§ 1º -) ⟦Parágrafo único⟧\.?\s*',r'\1 ',l);l=re.sub(r'^§ ⟦4º⟧ 5º-?\s*','§ 5º ',l);l=re.sub(r'^(§ 2º) ⟦§ 3º -⟧\s*',r'\1 ',l)
        l=re.sub(r'⟦(Procuradoria Geral|Procurador-Geral da Defensoria Pública|que inclui a vigilância intramuros nos estabelecimentos penais)⟧[,;]?\s*','',l)
        if re.match(r'^Art\. 348 - ⟦Fixada',l):l='⟦'+re.sub('[⟦⟧]','',l)+'⟧'
        x=re.search(r'(?i)\(\s*Expressão Declarada Inconstitucional\s*\)',l);l=re.sub(r'(?i)\(\s*Expressão Declarada Inconstitucional\s*\)','',l).strip()
        l=re.sub(r'(?i)\((revogad|suprimid)o pel[oa][^()]*?emenda const[a-z]* nº\s*0*(\d+)(?:/(\d{4})|,? de ([^()]*?))?\.?\)',lambda m:f'({m[1].capitalize()}o pela Emenda Constitucional nº {m[2]}'+(f', de {m[3] or m[4]}' if m[3] or m[4] else '')+')',l)
        m=re.match(r'^((?:Art\. ?\d+º?(?:-[A-Z])?\.?|§ ?\d+º?\.?|Parágrafo único\.?|[IVXLC]+(?:-[A-Z])?|[a-z]\)|\d{1,2})\s*[-–.]*\s*)⟦([^⟧]*)⟧([\s.;,:”"]*)((?:\([^()]*\))?)$',l)
        if m:l='⟦'+m[1]+m[2]+'⟧ '+m[4]
        elif l.startswith('⟦') and l.count('⟧')==1 and re.fullmatch(r'[\s.;,:”"]*',l[l.index('⟧')+1:]):l=l[:l.index('⟧')+1]
        l=re.sub(r'(?<=\d)de (?=[a-z]+bro|março|abril|maio|julho|junho|agosto|janeiro)',' de ',re.sub(r'\*+$','',re.sub(r' ?\*+ ?(?=\w)',' ',l)))
        ch=cheio(l);k=cam(l);k='161.IV.d.'+k[-1] if k in('161.IV.2','161.IV.3') and re.match(r'^(2 - os juízes|3 - os Prefeitos)',l) else k;n=RJN.get(k)
        if k in('128.§6','128.§7') and not ch:n=None
        if x and ch:l+=' (Declarado inconstitucional, conforme a publicação oficial da Assembleia)'
        if n:
            if n[:2] in('P:','L:'):
                if '⟦' in l and not ch:l=l.replace('⟦','[').replace('⟧',']')+(' (Trecho entre colchetes declarado inconstitucional: ' if n[0]=='P' else ' (Trecho entre colchetes suspenso por liminar: ')+n[2:]+')';f.usou.add(k)
            elif k in('99.XIII',) or not ch or re.search('TJRJ|suspensa|4.772|nº 244|4.102',n):l+=' '+n;f.usou.add(k)
        if '⟦' in l and not l.startswith('⟦'):f.log.append('RISCO SOLTO '+l[:120])
        O.append(l);K+=['']*(len(O)-1-len(K))+['.'.join(str(z) for z in esc if z)+':']
    f.log+=['SEM USO '+k for k in RJN if k not in f.usou]
    return corta(vence(limpa(O,RJ,JUIZG),RJ),r'(?i)^(Rio de Janeiro,|Sala das|Pal[aá]cio)|05/10/1989',f=RJ)
def AL(L):
    """livro da Assembleia de Alagoas (EC 53): tira a redação antiga entre aspas e transforma as notas em observação"""
    f=AL;f.velhas=0;f.log=[];f.notas=[]
    a=max(i for i,l in enumerate(L) if i<900 and re.match(r'^Art\. ?1º O Estado de Alagoas',l));z=next(i for i,l in enumerate(L) if i>3000 and re.match(r'^EMENDAS À CONSTITUIÇÃO',l))
    p=next((i for i in range(a,max(0,a-60),-1) if re.search(r'(?i)PRE[AÂ]MBULO',L[i])),None);n=next((i for i in range(a,max(0,a-60),-1) if re.match(r'^\W*N[óÓ][sS]\b|^\W*A ASSEMBL[EÉ]IA|^\W*O POVO',L[i])),None);t=max([i for i in range(max(0,a-12),a) if re.match(r'^T[IÍ]TULO I$',L[i].strip())] or [a])
    f.ini=' / '.join(L[max(0,a-34):a+1])[:900]
    X=['PREÂMBULO']+([' '.join(l for l in L[n:t] if not re.match(r'^(@@\d+|\d{1,3})$',l.strip()))] if n is not None and n<t else [])+L[t:z];Y=[]
    for i,l in enumerate(X):
        l=lig(l)
        if not l or re.match(r'^@@\d+$',l) or re.fullmatch(r'\d{1,3}',l) and any(re.match(r'^@@\d+$',x.strip()) for x in X[max(0,i-2):i+3]):continue
        l=re.sub(r'^Ar\. (?=\d+\.)','Art. ',l)
        if Y and re.search(r'[A-Za-zÀ-ú\d]-$',Y[-1]) and not re.match(r'^(Art\.|§)',l):Y[-1]+=l
        else:Y.append(l)
    ROT=r'^(Art\. ?\d|§ ?\d|Parágrafo [úÚ]nico|[IVXLC]+(?:-[A-Z])? ?[–-]|[a-z]\) ?)';TIT=r'^(TÍTULO|CAPÍTULO|Seção|SEÇÃO|Subseção|SUBSEÇÃO)\b|^ATO DAS DISPOSI';ANTI=r'^(REDAÇÃO|DISPOSITIVO|TEXTO)\b(?! FINAL)';O=[];i=0
    q=lambda t:t.count('“')-t.count('”')
    while i<len(Y):
        l=Y[i]
        if re.match(ANTI,l):
            t=l;j=i+1
            while j<len(Y) and j<i+70 and not (re.search(r'[”"]\W*$',t) and re.search(r'[“"].*\w{2}',t) and (re.match(ROT+'|'+TIT+'|'+ANTI+r'|^(NOTA|\()|^[A-ZÀ-Ú]',Y[j]))):
                if re.match(ANTI+'|^NOTA:',Y[j]) and re.search(r'\w{3}',t.split(':',1)[-1]):break
                w=re.match(r'^§ ?(\d+)',Y[j])       # faltou fechar as aspas no livro: o parágrafo seguinte já é o texto que vale
                if w and re.search(r'[.;]$',Y[j-1]) and int(w[1])-1 in [int(x) for x in re.findall(r'§ ?(\d+)(?:º|\.)(?:-[A-Z]\.?)? ?[A-ZÀ-Ú]',t)]:break
                t+=' '+Y[j];j+=1
            f.velhas+=1
            if j-i>28 or not re.search(r'[”"]\W*$',t):f.log.append(f'BLOCO {j-i}: '+t[:70]+' ... '+t[-70:]+' >> '+(Y[j][:50] if j<len(Y) else ''))
            i=j;continue
        if l.startswith('NOTA:'):
            t=l;j=i+1
            while j<len(Y) and j<i+30 and (q(t)>0 or not re.match(ROT+'|'+TIT+'|'+ANTI+r'|^(NOTA:|\()',Y[j])):t+=' '+Y[j];j+=1
            i=j;t=re.sub(r'n[ºo°]s\.?(?= )','números',re.sub(r'^NOTA:\s*','',t));k=re.search(r'ADI(?:-MC)?\s*(?:nº\s*)?([\d.]+)(?:-\d)?',t.replace('ADI-MC nº','ADI nº'));k=k[1].strip('.') if k else ''
            ex=re.search(r'express(?:ão|ões)[^“]*((?:“[^”]+”(?:\s*e\s*)?)+)',t);alvo=('a expressão ' if ex and ex[1].count('“')==1 else 'as expressões ')+ex[1].strip() if ex else ''
            if re.search(r'(?i)erros? materia|indeferi|não conhecer|deveria alterar|padece de erro|numeração dos incisos|prejudicad[oa]|perda superveniente|perdeu seu objeto',t):f.notas.append('FORA '+t[:90]);continue
            if re.search(r'(?i)procedente|declarou-se a inconstitucionalidade|transitado em julgado',t):n=f'(Inconstitucional{" "+alvo if alvo else ""}: ADI nº {k}, STF)'
            elif 'Redação proposta' in t:
                e=re.search(r'Emenda(?: Constitucional nº)? (\d+/\d+)',t);n=f'(A redação proposta pela Emenda Constitucional nº {e[1] if e else ""} foi suspensa por liminar: ADI nº {k}, STF)'
            elif 'Resultado: ' in t or re.search('(?i)eficácia suspensa|suspensa a eficácia',t):
                d=re.search(r'julgad[ao] pelo Pleno do STF,? em ([\d/. ]+\d)',t);d=re.sub(r'\s','',d[1]).replace('.','/') if d else ''
                n=f'(Eficácia suspensa por liminar{", quanto "+("à expressão " if alvo.startswith("a ") else "às expressões ")+ex[1].strip() if alvo else ""}: ADI nº {k}, STF'+(f', {d}' if d else '')+('; a ação foi julgada em 29/11/2021, procedente em parte' if k=='127' else '')+')'
            else:n='(Nota da Assembleia Legislativa: '+re.sub(r'\.$','',t.replace('(',', ').replace(')',''))+' ADI)'.replace(' ADI','')
            if k and O and isinstance(O[-1],str) and 'eclarado Inconstitucional' in O[-1] and re.search(r'ADI\W*nº\s*'+re.escape(k),O[-1]):continue
            f.notas.append('NOTA '+t[:60]+' => '+n[:170]);O.append(('n',n));continue
        if re.match(ROT+'|'+TIT+r'|^Maceió, \d',l) or not O or isinstance(O[-1],tuple) or O[-1]=='PREÂMBULO':O.append(l)
        elif re.match(TIT,O[-1]) and len(O[-1])<30 and not O[-1].startswith('ATO'):O.append(l)
        elif O[-1].startswith('ATO DAS') and l.isupper():O[-1]+=' '+l
        elif O[-1].isupper() and l.isupper():O[-1]+=' '+l
        else:O[-1]+=' '+l
        i+=1
    R=[]
    for x in O:
        if isinstance(x,tuple):
            if R:R[-1]+=' '+x[1]
            continue
        x=re.sub(r'\(Redação (?:da|dada)? ?pela','(Redação dada pela',x);x=re.sub(r'(?i)\(Redação (acrescentada|acrescida|incluída) pel[ao]','(Incluído pela',x);x=re.sub(r'(?i)\(Redação (revogada|suprimida) pel[ao]',lambda m:'(Revogado pela' if m[1][0] in 'rR' else '(Suprimido pela',x)
        x=re.sub(r'\bE(?:mendas?|MENADA) CONSTITUCI?O?NAL|EMENADA CONSTITUCINAL','Emenda Constitucional',x);x=re.sub(r'(?<=\))\s*\.(?=\s|$)','',x);x=re.sub(r'Constitucional nº (\d+)/(\d{4})',r'Constitucional nº \1, de \2',x)
        x=re.sub(r'\(REVOGAD[OA]\)\.?\s*\(Revogado','(Revogado',x)
        x=re.sub(r'(?i)\(Declarado Inconstitucional,.{0,260}?ADI nº ([\d.]+)(?:-\d)?,.*?(?:julgad[ao] em ([\d/]+)).*?\)\)?\.?(?=\s|$)',lambda m:f'(Declarado inconstitucional: ADI nº {m[1]}, STF, {m[2]})',x)
        R.append(x)
    return corta(vence(limpa(R,AL,JUIZG),AL),r'(?i)^(Macei[óo],|Sala das|Pal[aá]cio)|05/10/1989',f=AL)
def SC(L):
    """texto completo da ALESC, com o antigo riscado; decisões do STF em linha própria"""
    T=lambda l:re.sub(r'\s+',' ',l).strip();O=[];alvo=[];SC.adi=[];SC.risc=[]
    def nota(m):
        t=m[0];n=re.search(r'\b[EL]C\s*/?\s*0*(\d+)\W*(?:de\s*)?(\d{4})?',t)
        if not n:return t
        q=t[:n.start()].lower();v='Revogado' if 'revogad' in q else 'Suprimido' if 'suprimid' in q else 'Renumerado' if 'renumerad' in q or 'denominar' in q else 'Incluído' if re.search('inclu[ií]d|inserid|acresc[ie]',q) else 'Redação dada'
        return f'({v} pela Emenda Constitucional nº {n[1]}'+(f', de {n[2]}' if n[2] else '')+')'
    def rotulo(l):return rot(re.sub('[⟦⟧]','',l).strip())
    cheio=lambda l:'⟦' in l and not re.search(r'\w',re.sub(r'\((?:[^()]|\([^()]*\))*\)','',re.sub(r'⟦[^⟧]*⟧','',l)))
    for l in L[next(i for i,l in enumerate(L) if l.strip()=='PREÂMBULO'):]:
        l=re.sub(r'(?i)Redação','Redação',T(l.replace('°','º')));l=T(re.sub(r'⟧(\s*)⟦',r'\1',l));l=re.sub(r'⟧\)',')⟧',l);l=re.sub(r'⟦([º.\s,;:()]*)⟧',r'\1',l)
        l=re.sub(r'\s*[;.]?\s*\((?:NR|AC)\)\s*\.?',lambda m:(re.search('[;.]',m[0]) or [''])[0]+' ',l);l=T(re.sub(r'\s+⟧','⟧ ',l))
        l=re.sub(r'^⟦(?:[IVXLC]+|Parágrafo único)⟧\.?\s*(?=[IVXLC]+ [-–]|§ 1º)','',l);l=re.sub(r'^CAPÍTULO i$','CAPÍTULO I',l)
        a=re.sub('[⟦⟧]','',l)
        if re.match(r'^\W*(VER )?(ADI|ADIN)\b',a):
            c=re.sub(r'^\W*(VER )?','',a).strip();c=c[:-1] if c.endswith(')') and c.count(')')>c.count('(') else c
            while re.search(r'\([^()]*\)',c):c=re.sub(r'\s*\(([^()]*)\)',r', \1',c)
            c=T(re.sub(r'\bEC/0*(\d+)',r'EC \1',c).replace('(',', ').replace('pocedente','procedente').replace(' ,',',')).strip(' .');c=re.sub(r'\.\s*–',' –',c)
            ruim=re.search(r'(?i)improcedente|prejudicad|não conhec|neg(?:ado|o|ou) (?:seguimento|provimento)|extint|ilegitimidade|perda de objeto',c);SC.adi.append(('FORA ' if ruim else 'NOTA ')+c[:110])
            if ruim or not O:continue
            n='('+('' if re.search('(?i)inconstitu',c) else 'Inconstitucional: ')+c+')'
            G=[]
            for i in range(len(O)-1,-1,-1):
                if not cheio(O[i]) or not rotulo(O[i]):break
                G.append(i)
            if not G:
                if '⟦' in O[-1]:O[-1]=O[-1].replace('⟦','[').replace('⟧',']')+' (Trecho entre colchetes declarado inconstitucional: '+c+')'
                else:O[-1]+=' '+n
                alvo=[];continue
            z=re.split(r'(?i)julg|decis[aã]o|procedente',c)[0] if re.search(r'(?i)§|inciso|al[ií]nea|parágrafo',re.split(r'(?i)julg|decis[aã]o|procedente',c)[0]) else c
            ps={x for w in re.findall(r'§§?[ºª]?\s*((?:\d+º?(?:-[A-Z])?(?:\s*,\s*|\s+e\s+|\s+)?)+)',z) for x in re.findall(r'\d+',w)};inc={x for w in re.findall(r'(?i)incisos? ((?:[IVXLC]+(?:\s*,\s*|\s+e\s+)?)+)',z) for x in re.findall('[IVXLC]+',w)};al=set(re.findall(r'(?i)al[ií]neas? [“"]?([a-z])\b',z));pu=bool(re.search('(?i)parágrafo único',z))
            K={i:rotulo(O[i]) for i in G};top=min(k[0] for k in K.values());E=[]
            if al:E=[i for i in G if K[i][0]==4 and K[i][1] in al]
            if not E and inc:E=[i for i in G if K[i][0]==2 and K[i][1] in inc]
            if ps:E+=[i for i in G if K[i][0]==1 and K[i][1].strip('§') in ps and (not inc or K[i][1].strip('§') not in re.findall(r'(?:do|no) § (\d+)',z))]
            if not E and pu:E=[i for i in G if K[i][1]=='§u']
            if not E:E=[next(i for i in G if K[i][0]==top)]
            for i in range(len(O)-1,max(-1,len(O)-20),-1):      # outros dispositivos do mesmo artigo citados na decisão
                k=rotulo(O[i])
                if k and k[0]==0 and i not in G:break
                if k and i not in E and cheio(O[i]) and '(' not in re.sub(r'⟦[^⟧]*⟧','',O[i]) and (k[0]==2 and k[1] in inc or k[0]==1 and k[1].strip('§') in ps and not inc):E.append(i)
            for i in E:O[i]+=' '+n
            SC.risc.append(c[:50]+' => '+', '.join(rotulo(O[i])[1] for i in E));alvo=E;continue
        if re.match(r'^\W*EC\s*/?\d',a):
            m=re.search(r'(?i)revoga (o|a|os|as) ',a)
            if m and not re.search('(?i)express',a):
                for i in alvo:O[i]+=' (Revogado pela Emenda Constitucional nº 38, de 2004)'
            continue
        l=re.sub(r'\((?:Reda|Revog)[^()]*\b[EL]C\b[^()]*\)?',nota,l)
        l=re.sub(r'\(Revogado pela Emenda Constitucional nº (\d+), de (\d{4})\)\.? \(Entra em vigor a contar de 1º de janeiro de (\d{4})\)',lambda m:f'(Vale até 31/12/{int(m[3])-1}: a Emenda Constitucional nº {m[1]}, de {m[2]}, revoga este dispositivo a partir de 01/01/{m[3]})',l)
        l=re.sub(r'\(Entra em vigor a contar de 1º de janeiro de (\d{4})\)',r'(Em vigor a partir de 01/01/\1)',l);l=re.sub(r'(?<=\))\.(?=$| )','',l)
        m=re.match(r'^((?:Art\. ?\d+º?(?:-[A-Z])?\.?|§ ?\d+º?|Parágrafo único\.?|[IVXLC]+(?:-[A-Z])? ?[-–]|[a-z]\))\s*)⟦([^⟧]*)⟧([.;,\s]*)((?:\(.*)?)$',l)
        if m:l='⟦'+m[1]+m[2]+'⟧ '+m[4]
        if l.count('⟦')>l.count('⟧'):      # o risco pegou a nota junto: fecha antes dela
            m=re.match(r'^(⟦.*?)\s*((?:\((?:Redação|Inclu|Revog|Renum|Supr)[^()]*\)\s*)+)$',l);l=m[1]+'⟧ '+m[2] if m else l+'⟧'
        if (l.startswith('(') or re.match(r'^[a-zà-ú]',l) and not rot(l)) and O:O[-1]+=' '+l;continue
        if l:O.append(l)
    SC.parte=[l[:200]+' ... '+l[-90:] for l in O if '⟦' in l and not cheio(l)]
    return corta(vence(limpa(O,SC,JUIZG),SC),r'(?i)^(Florian[óo]polis,|Sala das|Pal[aá]cio)|05/10/1989',f=SC)
PRONTOS['RR']=RR;PRONTOS['ES']=ES;PRONTOS['SE']=SE;PRONTOS.update({x:PDF(x,pre=prePA if x=='PA' else preRN if x=='RN' else None) for x in('PA','AP','MA','MT','PB','RS','RO','RN','CE','AL')})
APv=PRONTOS['AP']
def AP(L):
    """texto consolidado pela Assembleia do Amapá, com o antigo riscado"""
    if L[0]!='@@RISCO':
        r=APv(L);AP.__dict__.update(APv.__dict__);return r
    f=AP;O=[re.sub(LETRA,r'\1-\2.',re.sub(r'\s*\((?:NR|AC)\)','',l)) for l in L[1:]];f.log=list(getattr(pdf_risco,'log',[]))
    s=lambda x:re.sub('[⟦⟧]','',x)
    O=O[:next((i for i,l in enumerate(O) if i>1000 and re.match(r'^Macap[áa]\W.{0,30}1991',l)),len(O))]      # depois da assinatura vêm as emendas, uma a uma
    O=[re.sub(r'^\.(?=Art)','',re.sub(r'⟧( ?Emenda Constitucional[^()]*\))',r'\1⟧',l)) for l in O if not re.fullmatch(r'TÍTULO X\W*',l)]
    O=[y for l in O for y in ([l[:-9].strip(),'PREÂMBULO'] if re.search(r'\w PREÂMBULO$',l) else [l])]
    for i in range(len(O)-1,0,-1):
        if O[i]=='Substitutos':O[i-1]+=' Substitutos';del O[i]
        elif O[i].startswith('⟦Art. 82. A Polícia Militar') and 'nomeado pelo Governador' in O[i]:O[i]='⟦'+s(O[i])+'⟧'
    # a edição de 2025 perdeu, por engano de edição, o § 9º do art. 107 e o art. 108 (sobrou só o ponto antes do art. 109); texto da edição oficial de 2024, sem emenda posterior
    i=next(i for i,l in enumerate(O) if l.startswith('Art. 109. Além de outros'))
    if not any(l.startswith('Art. 108.') for l in O):O[i:i]=['§ 9º A matéria constante do projeto de lei rejeitado somente poderá constituir objeto de novo projeto, na mesma sessão legislativa, mediante proposta da maioria absoluta dos Deputados.','Art. 108. As leis delegadas serão elaboradas pelo Governador do Estado, que deverá solicitar a delegação à Assembleia Legislativa.','§ 1º Não serão objeto de delegação os atos de competência exclusiva da Assembleia Legislativa, a matéria reservada à lei complementar, nem a legislação sobre planos plurianuais, diretrizes orçamentárias e orçamentos.','§ 2º A delegação ao Governador do Estado terá forma de resolução da Assembleia Legislativa, que especificará seu conteúdo e os termos do seu exercício.','§ 3º Se a resolução determinar a apreciação do projeto pela Assembleia Legislativa, esta a fará em votação única, vedada qualquer emenda.']
    i1=next(i for i,l in enumerate(O) if (k:=rot(s(l))) and k[0]==0 and k[1]=='1' and len(l)>60);a=next((i for i in range(i1,-1,-1) if re.match(r'(?i)^\W*PRE[AÂ]MBULO',O[i])),None)
    if a is None:a=i1-1;O.insert(a,'PREÂMBULO');f.log.append('SEM PREÂMBULO: '+' / '.join(O[max(0,a-4):a+3])[:300])
    if len(O[a])>14:O[a:a+1]=['PREÂMBULO',re.sub(r'(?i)^\W*PRE[AÂ]MBULO\W*','',O[a])]
    O=O[a:];O[0]='PREÂMBULO'
    P=vence(limpa(O,f,JUIZG),f);aplica(P,EMD['AP'],f)
    Q=corta(P,r'(?i)^(Pal[aá]cio|Sala das|Plen[aá]rio|Mesa da|EMENDAS? CONSTITUCION)|^Macap[áa]\W.{0,30}1991',f=f)
    try:      # confere com a edição anterior (Biblioteca do Senado): o que havia lá e não há aqui
        def cam(X,sc):
            esc=[None]*5;D={}
            for l in X:
                k=rot(l) if isinstance(l,str) else None
                if k:esc[k[0]]=k[1];esc[k[0]+1:]=[None]*(4-k[0]);D.setdefault(sc+'.'.join(x for x in esc if x),l)
            return D
        W=APv(open('robo/bruto/b_70441.txt').read().split('\n'))
        for sc,X,Y in(('',W[0],Q[0]),('t',W[1],Q[1])):
            A,B=cam(X,sc),cam(Y,sc);f.log+=['SÓ NA DE 2024 '+k+': '+A[k][:90] for k in A if k not in B]+['SÓ NA NOVA '+k+': '+B[k][:90] for k in B if k not in A]
            n=lambda x:re.sub(r'\W+','',re.sub(r'\([^()]*\)','',x)).lower().replace('assembléia','assembleia')
            f.log+=['TEXTO DIFERE '+k+': '+A[k][:70]+' || '+B[k][:70] for k in A if k in B and n(A[k])[:60]!=n(B[k])[:60]]
    except Exception as x:f.log.append('SEM COMPARAÇÃO '+repr(x)[:150])
    return Q
EMD['AP']=[('117','Art. 117. A eleição do Governador e do Vice-Governador do Estado, para mandato de 4 (quatro) anos, realizar-se-á no primeiro domingo de outubro, em primeiro turno, e no último domingo de outubro, em segundo turno, se houver, do ano anterior ao do término do mandato de seus antecessores, e a posse ocorrerá em 6 de janeiro do ano subsequente, observado, quanto ao mais, o disposto no art. 77 da Constituição Federal.',72,'27/11/2026'),
 ('176.§8','§ 8º As emendas individuais ao projeto de lei orçamentária serão aprovadas até o limite de 1,55% (um vírgula cinquenta e cinco por cento) da receita corrente líquida prevista no projeto encaminhado pelo Poder Executivo, sendo que 25% (vinte e cinco por cento) do percentual definido serão destinados a ações e serviços públicos de saúde.',72,'27/11/2026'),
 ('176.§9','§ 9º O percentual de que trata o § 8º será previsto e definido na redação do projeto de lei orçamentária encaminhado pelo Poder Executivo.',72,'27/11/2026'),
 ('176.§10','§ 10. É obrigatória a execução orçamentária e financeira das emendas previstas no § 8º deste artigo, até o limite definido na forma do § 9º, respeitado o fluxo de caixa do Tesouro Estadual.',72,'27/11/2026'),
 ('176.§11','§ 11. As programações orçamentárias previstas nos §§ 8º e 8º-A deste artigo não serão de execução obrigatória nos casos dos impedimentos de ordem técnica.',72,'27/11/2026'),
 ('176.§12','§ 12. Para fins de cumprimento do disposto nos §§ 8º, 9º, 10 e 11 deste artigo, os órgãos de execução deverão observar, nos termos da lei de diretrizes orçamentárias, cronograma para análise e verificação de eventuais impedimentos das programações e demais procedimentos necessários à viabilização da execução dos respectivos montantes.',72,'27/11/2026')]
PRONTOS['AP']=AP;PRONTOS['AL']=AL;PRONTOS['RJ']=RJ;PRONTOS['MG']=MG;PRONTOS['SC']=SC;UF['MG']=[ARQ['MG']];UF['SC']=[ARQ['SC']];UF['RJ']=[ARQ['RJ']];UF['AP']=['https://silegis.al.ap.leg.br/proposicaopdf/2CEatualizadaeconsolidadaateEC071comSumario.pdf']
def RS(L):
    """texto consolidado pela Assembleia gaúcha (EC 86), com o inconstitucional riscado"""
    f=RS;f.log=[];O=[];i=0
    while i<len(L):
        l=re.sub(r'\s+',' ',L[i].replace('⟦(⟧','(')).strip();i+=1
        if re.fullmatch(r'⟦\s*(?:Seção|Subseção|SEÇÃO|CAPÍTULO)\b[^⟧]*⟧',l):
            x=[l]
            while i<len(L) and not rot(re.sub('[⟦⟧]','',L[i])) and not CB.match(re.sub('[⟦⟧]','',L[i])):x.append(L[i]);i+=1
            f.log.append('TITULO SUPRIMIDO '+' / '.join(x)[:180]);continue
        l=re.sub(r'⟧(\s*)⟦',r'\1',l);m=re.match(r'^((?:Art\. ?\d+[.º]*(?:-[A-Z])?\.?|§ ?\d+[.º]*|Parágrafo único\.?|[IVXLC]+ ?-|[a-z]\))\s*)⟦([^⟧]*)⟧(\W*)$',l)
        if m:f.log.append('RISCADO INTEIRO '+l[:80]);l='⟦'+m[1]+m[2]+'⟧'
        if l:O.append(l)
    O[0]='PREÂMBULO';j=next((i for i,l in enumerate(O) if l.startswith('para o Desenvolvimento Econômico e Social') and O[i-1].endswith('Fiscal Setorial')),None)
    if j:O[j-1:j+1]=[O[j-1]+' '+O[j]]
    O=[l.replace('atribuições .a elab','atribuições a elab') for l in O];f.log.append(f'TITULO JUNTO {bool(j)}')
    return corta(limpa(O,f,JUIZG),r'(?i)^Porto Alegre, ',f=f)
NCE=r'\((?:Reda|Inser|Inclu|Acres|Revog|Supr|Renum|Alter|Decl|Parágrafo|Decis)'
def preCE(L,f):
    """tira as 170 notas de rodapé da compilação e as chamadas delas no texto"""
    O=[];n=1;i=0;f.notas=[];f.ch=[];fim=lambda l:re.search(r'(?:\.|[Aa]nexo I{1,3})\s*$',l)
    while i<len(L):
        l=L[i].rstrip()
        if i>700 and re.match(rf'^{n}\s+(?=[A-Z(])',l):
            x=[l];i+=1
            while i<len(L) and len(x)<7 and (not fim(x[-1]) or re.match(r'^\s*(?:V ?er |Posteriormente|Contudo|No entanto|Al ?ém d)',L[i])):x.append(L[i].rstrip());i+=1
            f.notas.append(f'{n}: '+' '.join(x)[-150:]) if len(x)>2 or not re.search('[Aa]nexo I|Belt',x[-1]) else None
            n+=1;continue
        if O and re.search(r'\b(?:arts?|[Ll]ei|nº)\.?$',O[-1]) and re.match(r'^\d',l) and len(O[-1])<200:O[-1]+=' '+l;i+=1;continue
        O.append(l);i+=1
    def ch(l):
        def g(m):f.ch.append(m[0]);return ''
        l=re.sub(r'(?<=[;:.)”])(?<!art\.)(?<!rts\.)\s+(?:[4-9]|\d\d|1[0-7]\d)$',g,l);l=re.sub(r'(?<=[a-zà-ú]{4})\d{1,3}(?=[.,;:])',g,l)
        return re.sub(r'(?:(?<=[A-Za-zà-ú)”"][.;,:])|(?<=[a-zà-ú)”"]))(?<!art\.)(?<!arts\.)(?<!nº\.)\d{1,3}(?=\s*$|\s+[A-ZÀ-Ú(–])',g,l)
    O=[ch(l) if not l.startswith('@@') and not re.match(r'^\d+\s+\|',l) else l for l in O];f.nn=n-1;return O
def CE(L):
    """compilação da Assembleia do Ceará (EC 126), em que cada redação nova vem logo depois da antiga"""
    f=CE;f.log=[];M=[]
    for l in preCE(L,f):
        l=re.sub(LETRA,r'\1-\2.',l)
        if M and re.match(r'^\W*TRANSIT[OÓ]RIAS\W*$',l) and re.match(r'^\W*(ATO )?(DAS )?DISPOSI[CÇ][OÕ]ES CONSTITUCIONAIS\W*$',M[-1]):M[-1]='ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS';continue
        M.append(l)
    O=paragrafos(M,f);i1=next(i for i,l in enumerate(O) if (k:=rot(l)) and k[0]==0 and k[1]=='1' and len(l)>60);a=max(i for i in range(i1) if re.match(r'(?i)^\W*PRE[AÂ]MBULO',O[i]))
    if len(O[a])>14:O[a:a+1]=['PREÂMBULO',re.sub(r'(?i)^\W*PRE[AÂ]MBULO\W*','',O[a])]
    O=O[a:];O[0]='PREÂMBULO';z=next(i for i,l in enumerate(O) if i>1500 and re.match(r'^Fortaleza, (?:aos )?5 de outubro',l));O=O[:z]
    q=next(i for i,l in enumerate(O) if i>1000 and re.match('^ATO DAS DISPOSI',l) and any((k:=rot(x)) and k[1]=='1' for x in O[i+1:i+4]))
    P=[];esc=[None]*5;sc=''      # P: [caminho, texto]
    for i,l in enumerate(O):
        l=re.sub(r'('+NCE+r'[^()]*(?:\([^()]*\)[^()]*)*\))\s*\.+',r'\1',l)
        if l.count('(')>l.count(')') and re.search(r'\d{4}\W*$',l):l=l.rstrip('. ')+')'
        if i==q:sc='t';esc=[None]*5;P.append([None,'ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS']);continue
        k=rot(l)
        if not k or CB.match(l):P.append([None,l]);continue
        esc[k[0]]=k[1] if k[0] else sc+k[1];esc[k[0]+1:]=[None]*(4-k[0]);c=tuple(esc);r=k[3].strip(' .–-')
        m=re.match(r'(?i)^\(\s*(?:revogad|suprimid)[oa]s?\s*\)[\s.]*(\(.*\))?',r)
        if m:l=k[2].strip()+' '+re.sub('Redação dada','Suprimido' if 'uprim' in r[:12] else 'Revogado',m[1] or '(Revogado)')
        m=re.match(r'(?i)^\(\s*declarad[oa] inconstitucional.*?\)[\s.]*\(Decisão[^()]*?ADI (nº [\d.,/-]+?),? (?:no|na|em|do) .*?(?:dia )?(\d.*? de \d{4})',r)
        if m:l=k[2].strip()+f' (Declarado inconstitucional pelo Supremo Tribunal Federal: ADI {m[1].strip(",")}, decisão de {dt(m[2])})'
        elif re.match(r'(?i)^\(\s*declarad',r):f.log.append('DECLARADO SEM DECISÃO '+l[:160])
        A=next((j for j in range(len(P)-1,-1,-1) if P[j][0] and P[j][0][0]==c[0] and not any(P[j][0][1:])),None)
        dentro=lambda d,c:d and all(x is None or x==y for x,y in zip(c,d))
        if k[0]==0:
            v=[j for j in range(len(P)) if P[j][0] and P[j][0][0]==c[0]]
            if v and any(p[0] and p[0][0]!=c[0] for p in P[v[0]:]):f.log.append('ARTIGO LONGE '+l[:60])
            if v:
                if len(v)>1:f.log.append(f'TROCA {c[0]}: saem {len(v)-1} filhos: '+' / '.join(P[j][1][:26] for j in v[1:6]))
                P=[p for j,p in enumerate(P) if j not in v]
        elif A is not None:
            v=[j for j in range(A,len(P)) if dentro(P[j][0],c)]
            if v:
                if len(v)>1:f.log.append(f'TROCA {".".join(x for x in c if x)}: saem {len(v)-1} filhos: '+' / '.join(P[j][1][:26] for j in v[1:6]))
                P=[p for j,p in enumerate(P) if j not in v]
            if c[1]=='§1' and not any(c[2:]):
                v=[j for j in range(A,len(P)) if P[j][0] and P[j][0][0]==c[0] and P[j][0][1]=='§u']
                if v:f.log.append(f'PARÁGRAFO ÚNICO SAIU {c[0]}: '+P[v[0]][1][:60]);P=[p for j,p in enumerate(P) if j not in v]
            if c[1]=='§u' and not any(c[2:]) and any(P[j][0] and P[j][0][0]==c[0] and P[j][0][1]=='§1' for j in range(A,len(P))):
                v=[j for j in range(A,len(P)) if dentro(P[j][0],(c[0],'§1',None,None,None))];igual=lambda x:rot(x)[3].strip()[:40]
                if igual(P[v[0]][1])==igual(l):f.log.append(f'§ 1º VIROU PARÁGRAFO ÚNICO {c[0]}');P=[p for j,p in enumerate(P) if j not in v]
                else:f.log.append(f'§ 1º E PARÁGRAFO ÚNICO {c[0]}')
        else:f.log.append('SEM ARTIGO '+l[:60])
        P.append([c,l])
    R=[];mor=None
    for c,l in P:
        if c and mor and all(x is None or x==y for x,y in zip(mor,c)):
            if not re.search(r'(?i)\((?:revogad|suprimid|declarad)[oa]',l[:60]):f.log.append('FILHO DE REVOGADO SAIU '+l[:70])
            continue
        mor=c if c and re.match(r'(?i)^\W*\((?:revogad|suprimid|declarado incons)',rot(l)[3]) else None if c else mor
        R.append(l)
    f.longos=[l[:70] for l in R if len(l)>1700][:12]
    R=[re.sub(r'\bde(?=\d\d de )','de ',l.replace('dezembrlo','dezembro').replace('Procurador--Geral','Procurador-Geral').replace('órgãos, do, do ','órgãos, do ').replace('processo (0622098-92.2017.8.06.0000)).','processo 0622098-92.2017.8.06.0000)').replace('processo (0622098-92.2017.8.06.0000))','processo 0622098-92.2017.8.06.0000)').replace('processo (0622098-92.2017.8.06.0000).','processo 0622098-92.2017.8.06.0000)')) for l in R]
    P=limpa(R,f,JUIZG);n=0
    for i,x in enumerate(P):
        if isinstance(x,tuple):
            t=re.sub(r'(?i)emenda constitucional n[º°]? ?(?=\d)','Emenda Constitucional nº ',x[1])
            if re.search(r'(?i)suprimida a express|suprimida a palavra',t):t='inconstitu@ '+dt(t).strip('() .');n+=1
            P[i]=(x[0],t)
        else:P[i]=re.sub(r'^§ (\d+)º ?([A-H])\.',r'§ \1º-\2.',x)
    f.log.append(f'EXPRESSÕES SUPRIMIDAS {n}');aplica(P,EMD['CE'],f)
    return corta(P,r'(?i)^Fortaleza, ',f=f)
EMD['MT']=[('3.III','III - propiciar educação, habitação, saúde e assistência pública à maternidade, à infância, à adolescência, à pessoa idosa e à pessoa com deficiência;',121,'17/12/2025'),
 ('85.§2+','§ 3º Considera-se como policial penal o cargo de assistente do sistema penitenciário perfil assistente administrativo.',122,'07/04/2026'),
 ('106.VI','VI - exercício da fiscalização dos estabelecimentos prisionais e dos que abrigam pessoas idosas, menores, incapazes ou pessoas com deficiências;',121,'17/12/2025'),
 ('228.I','I - a proteção à família, à maternidade, à infância, à adolescência e à pessoa idosa;',121,'17/12/2025'),
 ('232','Art. 232. O Estado criará e desenvolverá, na forma da lei, a Política de Assistência Integral à Pessoa Idosa, visando a assegurar e a implementar os direitos da pessoa idosa.',121,'17/12/2025'),
 ('247+','Parágrafo único. O Plano Estadual de Cultura estabelecido em lei terá duração decenal, sendo revisto periodicamente, e visa ao desenvolvimento cultural do Estado e à integração das ações do Poder Público que conduzem à:',120,'17/12/2025')]
EMD['MT']+=[('247.§u'+c,t,120,'17/12/2025') for c,t in(('+','I - defesa e valorização do patrimônio cultural mato-grossense;'),('.I+','II - produção, promoção e difusão de bens culturais;'),('.II+','III - formação de pessoal qualificado para a gestão da cultura em suas múltiplas dimensões;'),('.III+','IV - democratização do acesso aos bens de cultura;'),('.IV+','V - valorização da diversidade étnica e regional.'))]
UF['MT']=[BD+'70444/Constituicao_Estado_MT.pdf?sequence=5&isAllowed=y']      # livro da Assembleia guardado no Senado (EC 119); as EC 120 a 122 vêm do texto oficial de 2026
_7,_8='15/12/2026',137
EMD['CE']=[('330.§2','§ 2º São segurados obrigatórios do Regime Geral de Previdência Social os titulares de mandato eletivo estadual ou municipal, salvo se vinculados a regime próprio de previdência social, na forma da legislação específica.',127,'07/05/2025'),
 ('248.§2+','§ 3º O Estado promoverá políticas públicas de incentivo e apoio à saúde mental, com o objetivo de prevenir, diagnosticar e tratar os transtornos mentais, bem como promover a saúde mental e o bem-estar da população.',128,'21/05/2025'),
 ('132*','Art. 132. O Conselho Superior do Ministério Público, sob a presidência do Procurador-Geral de Justiça, exercerá o controle hierárquico de ordem administrativa e disciplinar sobre todos os membros da instituição e será constituído por membros do Ministério Público, observados os limites e as condições previstos em lei complementar.',129,'26/08/2025'),
 ('t42*','Art. 42. Fica instituído o Novo Regime Fiscal no âmbito dos orçamentos Fiscal e da Seguridade Social do Estado, que vigorará por 15 (quinze) exercícios financeiros, nos termos dos arts. 43 a 49 deste Ato das Disposições Constitucionais Transitórias.',130,'25/09/2025'),
 ('t43.§9.II+','III - despesas relativas à Segurança Pública – correspondente a despesas da Função 06 – Segurança Pública, definida na Portaria SOF/SETO/ME nº 42, de 14 de abril de 1999, referente aos exercícios financeiros de 2025 e 2026.',130,'25/09/2025'),
 ('t43.§10+','§ 11. Em razão do disposto no inciso III do § 9º deste artigo, o limite individualizado para o exercício de 2027 corresponderá ao limite de cada Poder ou instituição calculado para o exercício anterior, considerando apenas o que dispõem os incisos I e II do § 9º e observando a atualização entre 7% (sete por cento) e as alternativas dispostas no inciso II do § 1º deste artigo, conforme definido na Lei de Diretrizes Orçamentárias.',130,'25/09/2025'),
 ('t43.§11+','§ 12. A partir de 2028, o limite individualizado para o exercício corresponderá ao limite de cada Poder ou instituição calculado para o exercício anterior, considerando apenas o que dispõem os incisos I e II do § 9º, e observando a regra de atualização do inciso II do § 1º deste artigo.',130,'25/09/2025'),
 ('14.XX+','XXI - garantia progressiva do direito à internet segura e livre como ferramenta de acesso à informação, educação e participação cívico-democrática.',131,'16/10/2025'),
 ('56*','Art. 56. As Comissões Parlamentares de Inquérito, que terão poderes de investigação próprios das autoridades judiciais, além de outros previstos na lei e no regimento interno da Assembleia Legislativa, serão criadas mediante requerimento de, no mínimo, um terço de seus membros, para apuração de fato determinado e por prazo certo, sendo suas conclusões, se for o caso, encaminhadas ao Ministério Público, para que promova a responsabilidade civil ou criminal dos infratores.',133,'05/11/2025'),
 ('209+',['Art. 209-A. O orçamento público contará com dotações destinadas à implementação de políticas, de programas e de ações de atenção à primeira infância.','Parágrafo único. O disposto neste artigo poderá abranger iniciativas na área da educação, da saúde e da assistência social, além de outras ações intersetoriais que tenham as crianças de até 6 (seis) anos de idade ou suas famílias como beneficiárias diretas, sem prejuízo de outras medidas prioritárias, de acordo com a Lei Federal nº 13.257, de 8 de março de 2016.'],134,'05/11/2025'),
 ('153-A.§5+','§ 6º As carreiras específicas da Administração Fazendária são compostas por cargos cujos ocupantes, para todos os efeitos legais, são considerados autoridades fiscais integrantes da Administração tributária do Estado, com competência cumulativa para fiscalizar o cumprimento de obrigações tributárias principais e acessórias e para constituir o crédito tributário, especialmente no que se refere ao imposto de competência compartilhada de que trata o art. 156-A da Constituição Federal e à hipótese de delegação prevista no § 7º deste artigo, observado o disposto em lei complementar nacional que disponha sobre o referido tributo e os termos da lei orgânica de que trata o § 1º.',_8,_7),
 ('153-A.§6+','§ 7º Nos processos fiscais de pequeno valor, assim considerados aqueles cujo lançamento não supere limite único estabelecido em legislação nacional específica, a Administração Fazendária do Estado do Ceará poderá celebrar convênio com a Receita Federal do Brasil – RFB e as administrações tributárias dos demais Estados, do Distrito Federal e dos Municípios para delegação recíproca das atividades de fiscalização e lançamento do Imposto sobre Bens e Serviços – IBS e a Contribuição sobre Bens e Serviços – CBS de que tratam, respectivamente, os arts. 156-A e 195, inciso V, da Constituição Federal.',_8,_7),
 ('153-A.§7+','§ 8º A Administração Fazendária disporá dos meios necessários e da estrutura tributária, administrativa, tecnológica, normativa, orçamentária e financeira para atender ao modelo tributário instituído pela Emenda à Constituição Federal nº 132, de 20 de dezembro de 2023, observadas as suas regulamentações posteriores.',_8,_7),
 ('153-A.§8+','§ 9º A cessão dos integrantes da Administração Fazendária para atuarem no Comitê Gestor do Imposto sobre Bens e Serviços observará o disposto no art. 202-F desta Constituição.',_8,_7),
 ('153-A+','Art. 153-B. A lei orgânica de que trata o § 1º do art. 153-A observará o disposto em lei complementar nacional que estabeleça normas gerais aplicáveis às administrações tributárias da União, dos Estados, do Distrito Federal e dos Municípios, prevista no § 17 do art. 37 da Constituição Federal, acrescentado pelo art. 3º da Emenda Constitucional nº 132, de 2023, não podendo restringir ou afastar os direitos, os deveres, as garantias e as prerrogativas nela previstos.',_8,_7),
 ('154.§15+','§ 16. A aplicação do disposto no inciso XI do caput do art. 37 da Constituição Federal aos servidores de carreira da Administração Fazendária dar-se-á conforme previsão contida no § 18 do referido artigo, acrescentado pelo art. 3º da Emenda Constitucional nº 132, de 20 de dezembro de 2023.',_8,_7),
 ('192.§2+','§ 3º A previsão do § 1º deste artigo não se aplica ao imposto de competência compartilhada referido no art. 202-B desta Constituição, que incidirá, relativamente às operações envolvendo sociedades cooperativas, na forma da lei complementar nacional de que trata o art. 156-A, § 6º, inciso III, da Constituição Federal e que também definirá, por força da alínea “a” do mesmo dispositivo, as hipóteses em que o imposto não incidirá sobre as operações realizadas entre a sociedade cooperativa e seus associados, entre estes e aquela e pelas sociedades cooperativas entre si quando associadas para a consecução dos objetivos sociais.',_8,_7),
 ('195+','Parágrafo único. O disposto no caput deste artigo não se aplica ao processo administrativo fiscal relativo ao Imposto sobre Bens e Serviços de que trata o art. 156-A da Constituição Federal, a ser disciplinado por lei complementar nacional, conforme o § 5º, inciso VII, do referido artigo.',_8,_7),
 ('195+','Art. 195-A. Lei de iniciativa do Poder Executivo estabelecerá os critérios para a aplicação dos recursos que o Estado receber da União provenientes do Fundo Nacional de Desenvolvimento Regional, instituído pelo art. 159-A da Constituição Federal, com o objetivo de reduzir as desigualdades regionais e sociais, observado o disposto na Constituição Federal.',_8,_7),
 ('195-A+',['Art. 195-B. O Estado poderá prever, por meio da lei específica a que se refere o art. 48, § 4º, da Lei Complementar Federal nº 227, de 13 de janeiro de 2026, percentual da arrecadação corrente do Imposto sobre Bens e Serviços de que trata o art. 156-A da Constituição Federal, a ser utilizado em programas de incentivo à cidadania fiscal, por meio de estímulo à exigência, pelos consumidores, da emissão de documentos fiscais.','Parágrafo único. Observados os critérios estabelecidos pelo Comitê Gestor do Imposto sobre Bens e Serviços, os programas de que trata o caput deste artigo terão como objetivo a destinação às pessoas físicas de parcela do imposto incidente sobre as suas aquisições que não geram direito a crédito, podendo haver a possibilidade de destinação a entidades de direito privado sem fins lucrativos que prestem serviços de interesse público e atendam às seguintes condições:','I - sejam previamente cadastradas no Estado; e','II - sejam indicadas pela pessoa física adquirente do bem ou serviço.'],_8,_7),
 ('196.I.c','c) a propriedade de veículos automotores terrestres, aquáticos e aéreos, excetuados aqueles previstos no art. 155, § 6º, inciso III, da Constituição Federal;',_8,_7),
 ('196.§1','§ 1º A competência para a instituição do imposto referido na alínea “a” do inciso I do caput deste artigo, quando se tratar das hipóteses previstas no inciso III do § 1º do art. 155 da Constituição Federal, será regulada em lei complementar nacional.',_8,_7),
 ('197.II*','II - relativamente a bens móveis, títulos e créditos, quando nele tiver domicílio o doador ou era domiciliado o de cujus.',_8,_7),
 ('198*',['Art. 198. Pertencem aos Municípios:','I - 50% (cinquenta por cento) do produto da arrecadação do imposto do Estado sobre a propriedade de veículos automotores licenciados em seus territórios e, em relação a veículos aquáticos e aéreos, cujos proprietários sejam domiciliados em seus territórios;','II - 25% (vinte e cinco por cento) do produto da arrecadação do imposto do Estado sobre operações relativas à circulação de mercadorias e sobre prestações de serviços de transporte interestadual e intermunicipal e de comunicação, observados os critérios previstos no § 1º do art. 158 da Constituição Federal para definição da parcela de receita que caberá ao Município;','III - 25% (vinte e cinco por cento) do produto da arrecadação do imposto previsto no art. 156-A da Constituição Federal distribuída ao Estado, observados os critérios previstos em seu art. 158, § 2º, para definição da parcela de receita que caberá ao Município;','IV - 25% (vinte e cinco por cento) dos recursos que o Estado receber em razão do disposto no inciso II do caput do art. 159 da Constituição Federal, observados os critérios previstos no § 3º do mesmo artigo;','V - 25% (vinte e cinco por cento) do montante que o Estado receber dos recursos de que trata o inciso III do caput do art. 159 da Constituição Federal, observado o disposto no § 4º do mesmo artigo.','§ 1º O repasse dos recursos que deva ser efetuado pelo Estado aos Municípios ocorrerá nos prazos previstos na legislação, sob pena de responsabilização na forma da lei.','§ 2º O Estado informará ao Comitê Gestor do Imposto sobre Bens e Serviços, na forma e no prazo previstos em legislação nacional, os coeficientes de participação de cada Município a serem considerados na distribuição dos recursos de que trata o inciso III do caput deste artigo.'],_8,_7),
 ('199.V*','V - caberá ao Estado fixar as suas alíquotas, observado o disposto no art. 155, § 2º, incisos IV a VI, e § 4º, inciso IV, da Constituição Federal;',_8,_7),
 ('199.VI','REV',_8,_7),
 ('199.VII*',['VII - sem prejuízo do disposto nos incisos I a III do § 4º do art. 155 da Constituição Federal, nas operações e prestações que destinem bens e serviços a consumidor final, contribuinte ou não do imposto:','a) localizado em outro Estado, adotar-se-á a alíquota interestadual; e','b) nos casos em que o destinatário estiver localizado no Estado do Ceará, caberá a este o imposto correspondente à diferença entre a sua alíquota interna e a alíquota interestadual;'],_8,_7),
 ('199.VIII*','VIII - incidirá, ainda, sobre a entrada de bem ou mercadoria importados do exterior por pessoa física ou jurídica, ainda que não seja contribuinte habitual do imposto, qualquer que seja a sua finalidade, assim como sobre o serviço prestado no exterior, cabendo o imposto ao Estado quando neste estiver situado o domicílio ou o estabelecimento do destinatário da mercadoria, do bem ou serviço;',_8,_7),
 ('199.IX.a','a) sobre operações que destinem mercadorias para o exterior, nem sobre serviços prestados a destinatários no exterior, assegurada a manutenção e o aproveitamento do montante do imposto cobrado nas operações e prestações anteriores;',_8,_7),
 ('199.XII+','§ 1º As alíquotas e os incentivos e benefícios financeiros ou fiscais referentes ao imposto de que trata este artigo serão reduzidos de modo a se adequarem aos limites definidos de acordo com o que dispuser a Constituição Federal quanto à fase de transição para a cobrança integral do Imposto sobre Bens e Serviços de que trata o art. 156-A da Constituição Federal.',_8,_7),
 ('199.§1+','§ 2º Fica vedada a prorrogação dos prazos de que trata o art. 3º, §§ 2º e 2º-A, da Lei Complementar Federal nº 160, de 7 de agosto de 2017.',_8,_7),
 ('199.§2+','§ 3º O disposto no inciso XII do caput deste artigo aplica-se, ainda, ao imposto de competência compartilhada de que trata o art. 156-A da Constituição Federal.',_8,_7),
 ('199.§3+','§ 4º Salvo disposição em contrário amparada pela Constituição Federal, fica extinto, a partir de 2033, o imposto de que trata este artigo.',_8,_7),
 ('202*',['Art. 202. Compete aos Municípios instituir impostos sobre:','I - propriedade predial e territorial urbana;','II - transmissão “inter vivos”, a qualquer título, por ato oneroso, de bens imóveis, por natureza ou acessão física, e de direitos reais sobre imóveis, exceto os de garantia, bem como cessão de direitos a sua aquisição;','III - serviços de qualquer natureza, não compreendidos no art. 155, inciso II, da Constituição Federal, definidos em lei complementar nacional.','§ 1º Sem prejuízo da progressividade no tempo a que se refere o art. 182, § 4º, inciso II, da Constituição Federal, o imposto previsto no inciso I do caput deste artigo poderá:','I - ser progressivo em razão do valor do imóvel;','II - ter alíquotas diferentes de acordo com a localização e o uso do imóvel;','III - ter sua base de cálculo atualizada pelo Poder Executivo municipal, conforme critérios estabelecidos em lei do respectivo Município.','§ 2º O imposto previsto no inciso I do caput deste artigo não incide sobre templos de qualquer culto, ainda que as entidades abrangidas pela imunidade de que trata a alínea “b” do inciso VI do caput do art. 150 da Constituição Federal sejam apenas locatárias do bem imóvel.','§ 3º O imposto previsto no inciso II do caput deste artigo:','I - não incide sobre a transmissão de bens ou direitos incorporados ao patrimônio de pessoa jurídica em realização de capital nem sobre a transmissão de bens ou direitos decorrente de fusão, incorporação, cisão ou extinção de pessoa jurídica, salvo se, nesses casos, a atividade preponderante do adquirente for a compra e venda desses bens ou direitos, a locação de bens imóveis ou o arrendamento mercantil;','II - compete ao Município da situação do bem.','§ 4º Salvo disposição em contrário amparada pela Constituição Federal, fica extinto, a partir de 2033, o imposto de que trata o inciso III do caput deste artigo.'],_8,_7),
 ('202+',['Art. 202-A. Em conformidade com o art. 149-A da Constituição Federal, e observados os incisos I e III do caput de seu art. 150, os Municípios poderão instituir contribuição, na forma das respectivas leis, para o custeio, a expansão e a melhoria do serviço de iluminação pública e de sistemas de monitoramento para segurança e preservação de logradouros públicos.','§ 1º Para os fins do disposto neste artigo, considera-se:','I - custeio, expansão e melhoria do serviço de iluminação pública: a aquisição, a implementação, a instalação, a expansão, a manutenção, a operação, a gestão e o desenvolvimento dos projetos, dos equipamentos, das tecnologias, dos serviços e dos ativos destinados à prestação de serviços relativos à rede de iluminação pública, temporária ou permanente, com o objetivo de prover iluminância em vias, logradouros públicos e equipamentos públicos comunitários e urbanos, em qualquer área do território municipal ou distrital; e','II - custeio, expansão e melhoria de sistemas de monitoramento para segurança e preservação de logradouros públicos: a aquisição, a implementação, a instalação, a expansão, a manutenção, a operação, a gestão e o desenvolvimento dos projetos, dos sistemas, das tecnologias, dos meios de transmissão da informação, da infraestrutura e dos equipamentos destinados ao monitoramento para administração, controle, segurança, preservação e prevenção a desastres em vias, logradouros públicos e equipamentos públicos comunitários e urbanos, em qualquer área do território municipal ou distrital, incluídos os ativos necessários ao funcionamento de centros integrados de operação e controle e à integração de sistemas de gestão de monitoramento pela administração pública.','§ 2º É facultada a cobrança da contribuição a que se refere este artigo na fatura de consumo de energia elétrica.',
  'CAPÍTULO III-A','DO IMPOSTO DE COMPETÊNCIA COMPARTILHADA ENTRE ESTADOS, DISTRITO FEDERAL E MUNICÍPIOS',
  'Art. 202-B. O Imposto sobre Bens e Serviços de que trata o art. 156-A da Constituição Federal será de competência compartilhada entre o Estado do Ceará, os demais Estados, o Distrito Federal e os Municípios. (Artigo incluído pela Emenda Constitucional nº 137, de 15/12/2026)','Parágrafo único. A instituição, a cobrança e a arrecadação do imposto referido no caput deste artigo observarão a Constituição Federal e a legislação tributária editada em decorrência de suas disposições, devendo ser preservadas, no âmbito do Estado, a neutralidade do imposto bem como a unicidade e a uniformidade da legislação vigente em todo o território nacional, sem prejuízo do exercício da competência legislativa de que trata o art. 202-C desta Constituição.',
  'Art. 202-C. A alíquota do imposto será estabelecida em lei ordinária específica do Estado, devendo ser a mesma para todas as operações com bens materiais ou imateriais, inclusive direitos, ou com serviços, ressalvadas as exceções previstas na Constituição Federal e na legislação tributária editada em decorrência de suas disposições. (Artigo incluído pela Emenda Constitucional nº 137, de 15/12/2026)','§ 1º Inexistindo a alíquota de que trata o caput deste artigo, esta corresponderá àquela fixada em resolução do Senado Federal como alíquota de referência para o Estado.','§ 2º A lei ordinária de que trata o caput deste artigo poderá estabelecer que a alíquota do imposto:','I - vincule-se à alíquota de referência do Estado fixada em resolução do Senado Federal, por meio de acréscimo ou decréscimo de pontos percentuais;','II - não se vincule à alíquota de referência prevista no inciso I deste parágrafo, definindo outra a ser aplicada.',
  'Art. 202-D. O Estado não concederá incentivos e benefícios financeiros ou fiscais relativos ao imposto ou a regimes específicos, diferenciados ou favorecidos de tributação, observado o disposto no art. 156-A, § 1º, inciso X, da Constituição Federal. (Artigo incluído pela Emenda Constitucional nº 137, de 15/12/2026)',
  'Art. 202-E. A distribuição do produto da arrecadação do imposto observará as disposições da Constituição Federal e da lei complementar nacional de que trata o seu art. 156-A, § 5º, inciso I. (Artigo incluído pela Emenda Constitucional nº 137, de 15/12/2026)',
  'Art. 202-F. O Estado do Ceará exercerá, de forma integrada com os demais Estados, o Distrito Federal e os Municípios, exclusivamente por meio do Comitê Gestor do Imposto sobre Bens e Serviços, as competências administrativas de que trata o art. 156-B da Constituição Federal, devendo indicar, na forma prevista no mesmo artigo, seus representantes e membros que irão compor o referido Comitê. (Artigo incluído pela Emenda Constitucional nº 137, de 15/12/2026)','§ 1º Poderão ser cedidos pelo Estado servidores efetivos integrantes da carreira de Administração Fazendária, referidos no inciso II do caput do art. 153-A, desta Constituição, e da Procuradoria-Geral do Estado, para atuarem no Comitê Gestor do Imposto sobre Bens e Serviços, nos termos do seu regimento interno.','§ 2º As vantagens remuneratórias ou indenizatórias eventualmente devidas aos membros indicados pelo Estado e aos servidores cedidos observarão a Constituição Federal, a legislação complementar nacional, a legislação estadual aplicável e os limites remuneratórios constitucionais.','§ 3º Independentemente de cessão, poderão ser disponibilizados servidores das carreiras de que trata o caput deste artigo para atuarem provisoriamente na entidade até a data prevista em lei complementar nacional, permanecendo o servidor, para todos os efeitos funcionais, vinculado ao Estado, inclusive no que tange ao ônus remuneratório e demais encargos legais.','§ 4º A Procuradoria-Geral do Estado promoverá a representação e a defesa jurídica da Fazenda Pública perante os órgãos de julgamento integrantes do Comitê Gestor do Imposto sobre Bens e Serviços.','§ 5º O Estado do Ceará, em conjunto com os demais Estados, o Distrito Federal e os Municípios, exercerão o controle externo do Comitê Gestor, em conformidade com o art. 156-B, § 2º, inciso IV, da Constituição Federal, sem prejuízo do disposto na legislação nacional aplicável.','§ 6º A retenção de recursos destinados ao financiamento do Comitê Gestor observará a legislação complementar nacional aplicável e as normas constitucionais, legais e orçamentárias pertinentes.'],_8,_7),
 ('t50+',['Art. 51. Até que seja realizado o aporte da União para custeio das despesas necessárias à atuação do Conselho Superior do Comitê Gestor do Imposto sobre Bens e Serviços, essas serão custeadas pelo Estado juntamente com os demais entes de origem dos seus respectivos membros, devendo as despesas serem ressarcidas na forma prevista em lei complementar nacional.','Parágrafo único. O custeio pelo Estado dependerá de dotação orçamentária própria, na forma da legislação pertinente.'],_8,_7),
 ('t51+',['Art. 52. Excepcionalmente, no ano de 2026, os Poderes ou os órgãos de que trata o caput do art. 43 deste Ato das Disposições Constitucionais Transitórias poderão remanejar, para acrescer ao limite individualizado de despesas primárias correntes previsto para o referido exercício, parte do respectivo valor de limite individualizado projetado para o exercício de 2027.','Parágrafo único. O remanejamento de que trata o caput deste artigo:','I - implicará redução, na exata proporção, do limite individualizado previsto para o Poder ou órgão demandante, no exercício de 2027;','II - dependerá da aquiescência formal do Poder ou órgão demandante e será formalizado por Decreto do Poder Executivo.'],138,'15/12/2026')]
PRONTOS['RS']=RS;PRONTOS['CE']=CE
ARQ['RS']='https://www2.al.rs.gov.br/dal/LinkClick.aspx?fileticket=AixRs5bbgtw%3D&tabid=3683&mid=5359';UF['RS']=[ARQ['RS']]
UF.update({'PI':[ARQ['PI']],'AC':['https://legis.ac.gov.br/detalhar_constituicao/0'],'PA':['https://alepa.pa.gov.br/Servicos/Download?Id=33'],'AL':['https://sapl.al.al.leg.br/media/sapl/public/normajuridica/1989/2/constituicao_de_alagoas_novo_livro_ate_ec_53.pdf']})
CONF={'RS','MT','CE','AL','MG','SC','SP','PR','BA','DF','MS','AM','PE','RR','PB','MA','SE','PI','PA','AC','RN','ES','RO','RJ','AP'}      # estados já conferidos: só esses vão para o site
# palavras que a quebra de linha ou a falta de espaço da publicação grudou
GRUDA=[('didático','escolar','-'),('didático','pedagógic[ao]s?','-'),('artístico','culturais','-'),('político','parlamentar(?:es)?','-'),('médico','social','-'),('ecológico','econômic[ao]s?','-'),('afro','brasileir[ao]s?','-'),('não','incidência','-'),('auto','organização','-'),('inter','vivos','-'),('extra','orçamentári[ao]s?','-'),
 ('tóxico','inebriantes','-'),('delegacão','(?= de atribui)','delegação'),('bem','estar','-'),('procurador','geral','-'),('vice','(?:prefeito|presidência|presidente|governador)','-'),('segunda','feira','-'),('mato','grossenses?','-'),('matérias','primas','-'),('pré','escolas?','-'),
 ('plano','plurianual',' '),('agente','público',' '),('quando','convocado',' '),('caput','poderão',' '),('no','caput',' '),('cujo','ingresso',' '),('sem','prévia',' '),('a','cobrança',' '),('e','patrimonial',' '),('deque','(?= trata)','de que'),('acultura','(?= dos índios)','a cultura'),('dispusera','(?= lei estadual)','dispuser a')]
GRUDA=[(re.compile(r'(?i)\b('+a+')('+b+r')\b' if len(c)==1 else r'\b'+a+b),c) for a,b,c in GRUDA]
_VC={}
def descola0(w):
    for r,c in GRUDA:w=r.sub(lambda m:m[1]+c+m[2] if len(c)==1 else c,w)
    return re.sub(r'\b(\w{2,}[áêôí])(l[oa]s?)\b',r'\1-\2',w)
def descola(w,S,f):
    """hífen perdido na quebra de linha: só recoloca quando a palavra grudada não existe em nenhuma lei federal do site"""
    import glob
    if not _VC:
        UFs={i[3] for G in S['grupos'] if G['nome']=='Constituições estaduais' for i in G['itens']};_VC['']=1
        for x in glob.glob('lei-*.json'):
            if x[4:-5] in UFs:continue
            for p in set(re.findall(r'[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*',open(x).read().lower())):_VC[p]=_VC.get(p,0)+1
    w=descola0(w)
    def g(m):
        p,b,s=m[0].lower(),m[1],m[2]
        if p in _VC or b.lower() not in _VC or re.search('[^aeiouáéíóúâêôrzm]$',b.lower()):return m[0]
        f.log=getattr(f,'log',[]);f.log.append(f'HÍFEN {m[0]} -> {b}-{s}');return b+'-'+s
    return re.sub(r'\b([A-Za-zÀ-ÿ]{3,}?)(se|lhes?)\b',g,w)
def consts(g,S,rel,dia,publica=True):
    """monta, confere e publica as constituições dos estados"""
    import glob
    for x in glob.glob('robo/bruto/lw_*.txt')+['robo/rel_novas.txt']:
        if os.path.exists(x):os.remove(x)      # página só para assinantes: não é fonte deste site
    import leis,sumulas as Z
    os.makedirs('robo/bruto',exist_ok=True)
    for l in (open('robo/ver.txt').read().split('\n') if os.path.exists('robo/ver.txt') else []):      # documentos oficiais só para leitura: "nome endereço"
        if len(l.split())!=2:continue
        n,u=l.split()
        try:t='\n'.join(f'@@{i+1}\n'+p for i,p in enumerate(Z.paginas(g,u)))
        except Exception as x:t='ERRO '+repr(x)[:300]
        open(f'robo/bruto/v_{n}.txt','w').write(t)
    if os.path.exists('robo/ver.txt'):os.remove('robo/ver.txt')
    so=open('robo/uf.txt').read().split() if os.path.exists('robo/uf.txt') else []
    if os.path.exists('robo/uf.txt'):os.remove('robo/uf.txt')      # vale só para a rodada pedida; sem ele, todos os estados
    for uf,f in PRONTOS.items():
        if so and uf not in so:continue
        R=[];L=[]
        try:
            T=''
            for _ in range(3):
                if len(T)>=100000:break
                pg=g.context.new_page();st,L=linhas(pg,UF[uf][0]);T='\n'.join(L);pg.close()
            if len(T)<100000 and os.path.exists(f'robo/bruto/c_{uf}0.txt'):T=open(f'robo/bruto/c_{uf}0.txt').read();L=T.split('\n');R.append(f'LIDO DA CÓPIA GUARDADA ({st})')
            if len(T)<100000 and False:pass
            if len(T)<100000:rel.append(f'{uf}: leitura falhou, {st}');open(f'robo/rel_c_{uf}.txt','w').write(f'leitura falhou {st} {len(T)}');continue
            open(f'robo/bruto/c_{uf}0.txt','w').write(T);A,B,pre=f(L);pre=descola0(pre) if isinstance(pre,str) else pre;nm=NOMES.get(uf,'Distrito Federal');d=DE.get(uf,'do');E=sorted({int(x) for x in re.findall(r'(?i)Emenda (?:Constitucional|à Constituição)(?: Estadual)?\s*(?:n[º°.o]*\s*)?0*(\d{1,3})\b(?!\d*\.\d)',T)});R.append(f'emendas citadas: {E[-8:]}')
            PUB=[]
            for lid,sg,no,P in((f'c{uf.lower()}',f'Constituição {d} {nm}' if uf!='DF' else 'Lei Orgânica do DF',f'Constituição do Estado {d} {nm}' if uf!='DF' else 'Lei Orgânica do Distrito Federal',A),(f'c{uf.lower()}dt',f'ADCT {d} {nm}',f'Disposições Transitórias da Constituição {d} {nm}',B)):
                V,rep=junta(P);V=[prazo(descola(acerta(w),S,f)) for w in V];open(f'robo/bruto/{lid}.txt','w').write('\n'.join(V));it,pr,q,av=leis.processa('\n'.join(V),nome=no,lid=lid);pr=[z for z in pr if z!='sem assinatura no fim']
                if not lid.endswith('dt') and it and pre.strip():it=[dict(n='preambulo',r='Preâmbulo',t=[pre])]+[z for z in it if z.get('n')!='preambulo']
                na=[z['n'] for z in it or [] if 'n' in z];nu={int(re.match(r'\d+',n)[0]) for n in na if n[:1].isdigit()};fal=sorted(set(range(1,max(nu or {0})+1))-nu)
                txt=sum(len(x) for z in it or [] for x in z.get('t',[]));ori=sum(len(x) for x in V if not CB.match(x))
                R.append(f'=== {"OK" if it and not pr and not fal else "REPROVADA"} {sg}: {len(na)} partes, até {max(nu or {0})}, faltam {fal[:20]}, {pr[:6]} {q[:25]}; letras {ori} -> {txt}; repetidos {len(rep)}')
                R+=[f'  REP {k}: {x} || {y}' for k,x,y in rep[:9]]
                for n in fal[:9]:R+=[f'  FALTA {n}: '+' / '.join(x[:80] for x in L[max(0,i-1):i+2]) for i,l in enumerate(L) if re.match(r'^\W*Art\w*\W{0,3}'+str(n)+r'(?!\d)',l) or re.match(r'^\W*Art\w*\W{0,3}'+str(n)+r'\d{1,2}F',l)][:3]
                R+=[f"  SEM ROTULO {z['n']}: {w[:150]}" for z in it or [] if 'n' in z and z['n']!='preambulo' for w in z['t'] if not rot(w)][:8]
                ns=[w for z in it or [] for w in z.get('t',[]) if re.search(r'\((?:Redação|Incluíd|Revogad|Renumer|Suprim)',w)];R.append(f'  notas {len(ns)}; exemplos: '+' ## '.join(w[-150:] for w in ns[5::max(1,len(ns)//5)][:2]))
                F={}
                for w in (w for z in it or [] for w in z.get('t',[])):
                    for q in re.findall(r'\((?:[^()]|\([^()]*\))*(?:Emenda|EC )(?:[^()]|\([^()]*\))*\)',w):F.setdefault(re.sub(r'\d+','9',q)[:120],[]).append(q)
                R+=[f'  FORMA {len(v)}x {v[0][:170]}' for k,v in sorted(F.items(),key=lambda x:-len(x[1]))[4:9]]
                R+=['  JUIZ '+w[-260:] for z in it or [] for w in z.get('t',[]) if re.search(r'(?i)\([^()]*inconstitu',w)][:3]
                PUB.append((it and not pr and not fal,(lid,sg,no,UF[uf][0],it,'Constituições estaduais',nm if uf!='DF' and not lid.endswith('dt') else 'Distrito Federal' if uf=='DF' and not lid.endswith('dt') else nm if not lid.endswith('dt') else nm+', transitórias',dia,'norma',av)))
            if publica and uf in CONF and len(PUB)==2 and all(x[0] for x in PUB):      # só entra inteira: corpo e transitórias
                for x in PUB:Z.grava(S,rel,*x[1])
            if hasattr(f,'fora'):R+=['  '+x[:240] for x in f.fora if not x.startswith(('VIVA VENCE','PARTE','SEM ROTULO','NOTA DO','VER ','RETICENCIAS')) or 'EMENDA' in x][:25]
            R+=ctx(uf,L)
            if uf=='RR':R+=['  RR10 '+repr(l[:60]) for l in L if re.match(r'\W*Art\W*10\W',l)][:14]
            if getattr(f,'dump',0):open(f'robo/rel_{uf.lower()}_antigas.txt','w').write('\n'.join(f.dump))
            if getattr(f,'velhas',0):R.append(f'  textos antigos tirados: {f.velhas}')
            if getattr(f,'risc',0):R.append('  riscados: '+' ## '.join(f.risc))
            if getattr(f,'parte',0):R.append('  riscado em parte: '+' ## '.join(f.parte[:9]))
            R+=['  '+x for x in getattr(f,'log',[]) if x.startswith('HÍFEN')][:40]
            if uf=='RJ':R+=['  RISCOS '+' '.join(f.risc)]+['  '+x[:230] for x in f.log]
            if uf in('RS','CE'):R+=['  '+x[:230] for x in getattr(f,'log',[])[:150]]+([f'  notas {f.nn}; chamadas {len(f.ch)}: '+' '.join(f.ch)]+['  RODAPE '+x for x in f.notas] if uf=='CE' else [])
            if uf=='AP':R+=['  '+x[:190] for x in getattr(f,'log',[])[:160]]
            if uf=='AL':R+=['  INI '+f.ini]+['  '+x[:230] for x in f.log+f.notas]
            if uf=='SC':R.append('  adi: '+' ## '.join(f.adi))
            if getattr(f,'corte',None):R.append('  corte: '+f.corte)
            for w in('cab','longos','baixos'):
                if getattr(f,w,None):R.append(f'  {w}: '+' ## '.join(getattr(f,w)[:5]))
            if uf not in CONF:
                Q=[lig(l) for l in L if lig(l)];i=next((i for i,l in enumerate(Q) if i>len(Q)*.45 and re.search('(?i)(Reda|Revog).*(Emenda|EC)',l)),0);R.append('  CRU: '+' / '.join(x[:110] for x in Q[i-6:i+14]))
                j=next((i for i,l in enumerate(Q) if re.match(r'^Art[.igo]* ?1[º°.]',l) and i>10),0);R.append('  INICIO: '+' / '.join(x[:90] for x in Q[max(0,j-5):j+8]))
            if hasattr(f,'fim'):R.append('  fim: '+' / '.join(f.fim))
        except Exception:
            import traceback;R.append(uf+': '+traceback.format_exc()[-260:])
            Q=[lig(l) for l in L if lig(l)];R.append(f'{len(Q)} linhas')
            for q,n in((r'(?i)TRANSIT[OÓ]RIAS',9),(r'(?i)PRE.?[AÂ].?M ?B',5),(r'^\W*Art\w*\W{0,3}1\D',6)):
                for i in [i for i,l in enumerate(Q) if re.search(q,l)][:n]:R.append(f'  ~{i}: '+' / '.join(x[:90] for x in Q[max(0,i-1):i+3]))
        open(f'robo/rel_c_{uf}.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]
    import unicodedata
    muda={'goce':'Goiás','goadct':'Goiás, transitórias','tocons':'Tocantins','toadct':'Tocantins, transitórias'};CE=next((G for G in S['grupos'] if G['nome']=='Constituições estaduais'),None)
    for G in S['grupos']:
        if CE and G is not CE:
            for i in [i for i in G['itens'] if len(i)>3 and i[3] in muda]:G['itens'].remove(i);CE['itens'].append([i[0],muda[i[3]],i[2],i[3]])
    for G in S['grupos']:
        if G['nome']=='Constituições estaduais':G['itens'].sort(key=lambda i:unicodedata.normalize('NFD',i[1]).encode('ascii','ignore').decode().lower())

def fontes(g,S,rel,dia):
    """anda pelos links da lista do TCE-SP e mede o que cada página oficial entrega"""
    R=[];K=[];V=set()
    for u in('https://tce.sp.gov.br/constituicao','https://www.tce.sp.gov.br/legislacao?page=112','https://www.tce.sp.gov.br/legislacao?page=111'):
        try:
            g.goto(u,wait_until='domcontentloaded',timeout=60000);g.wait_for_timeout(2500)
            for t,h in g.evaluate("()=>[...document.querySelectorAll('a')].map(a=>[a.textContent.trim(),a.href])"):
                if re.search('(?i)CONSTITUI.{2,5}O DO ESTADO|LEI ORG.NICA DO DISTRITO',t) and h not in V:V.add(h);K.append((t,h))
        except Exception as x:R.append(f'{u} {str(x)[:90]}')
    R.append(f'{len(K)} links')
    for t,h in K:
        try:
            if 'tce.sp.gov.br' in h:
                g.goto(h,wait_until='domcontentloaded',timeout=40000);g.wait_for_timeout(800)
                e=[x for x in g.evaluate("()=>[...document.querySelectorAll('a')].map(a=>a.href)") if re.search(r'(?i)(constitui|\\.pdf|legis)',x) and 'tce.sp.gov.br' not in x and 'planalto' not in x and not re.search('facebook|twitter|whats|linkedin',x)]
                R.append(f'- {t[:60]} | {h} -> {e[:3]}')
            else:R.append(f'- {t[:60]} | {h}')
        except Exception as x:R.append(f'- {t[:60]} | {h} falhou {str(x)[:70]}')
    open('robo/rel_fontes.txt','w').write('\n'.join(R));rel.append(f'fontes: {len(K)}')

OUT={}
def amostra(P):
    T='\n'.join(P);E=[int(x) for x in re.findall(r'(?i)(?:Emendas? (?:Constituciona(?:l|is)|à Constituição)(?: Estadual)?|\bE\.?C\.?)[\s,]*(?:n[.º°o˚ ]*)?0*(\d{1,3})\b(?!\d*\.\d)',T) if int(x)<200]
    L=T.split('\n');N=[l for l in L if re.search(r'(?i)emenda const|\bEC\b',l)]
    return f'{len(P)} páginas, {len(T)} letras, emendas até {sorted(set(E))[-6:]}, artigos {len(re.findall(r"(?m)^ *Art(?:igo|[.]) ?[0-9]",T))}; notas: '+' ## '.join(x.strip()[:140] for x in N[len(N)//2:len(N)//2+3])
def senado(g,S,rel,dia):
    """catálogo da Biblioteca do Senado: uma página por constituição estadual"""
    import sumulas as Z
    os.makedirs('robo/bruto',exist_ok=True);R=[]
    for n in [70430,70431,70440,70447,70449,70424,70432,70438,70450,70455]:
        try:
            pg=g.context.new_page();r=pg.goto(f'https://www2.senado.leg.br/bdsf/handle/id/{n}',wait_until='load',timeout=120000);pg.wait_for_timeout(2500)
            t=pg.evaluate("()=>document.body.innerText");h=sorted({*pg.evaluate("()=>[...document.querySelectorAll('a')].map(a=>a.href).filter(h=>/bitstream/.test(h)&&/pdf/i.test(h))")},key=lambda z:('Constituicao' not in z,z));pg.close()
            m=re.search(r'(?i)constitui[cç][aã]o do estado[^\n]{0,60}|lei org[aâ]nica[^\n]{0,60}',t);a=re.search(r'(?i)[^\n.]{0,60}(?:atualizad|at[eé] a emenda)[^\n]{0,120}',t)
            R.append(f'## {n} {r.status} {m[0] if m else t[:80]!r} | {a[0] if a else "?"} | {h}')
            if h and m:
                try:P=Z.paginas(g,h[0]);open(f'robo/bruto/s_{n}.txt','w').write('\n'.join(P));R.append('   '+amostra(P))
                except Exception as x:R.append('   pdf falhou '+str(x)[:150])
                for w in h[1:]:
                    try:R.append('   EMENDAS '+w.split('/')[-1]+': '+re.sub(r'\s+',' ',' '.join(Z.paginas(g,w)))[:14000])
                    except Exception as x:R.append('   emenda falhou '+str(x)[:150])
        except Exception as x:R.append(f'## {n} erro {str(x)[:90]}')
    for k,u in OUT.items():
        try:
            if 'paginas/' in u:
                pg=g.context.new_page();pg.goto(u,wait_until='domcontentloaded',timeout=40000);pg.wait_for_timeout(5000);R.append(f'== {k} links '+str(pg.evaluate("()=>[...document.querySelectorAll('a,iframe,embed')].map(a=>a.href||a.src).filter(h=>/pdf|constitui|drive|docx/i.test(h))")[:8]));pg.close();continue
            P=Z.paginas(g,u);open(f'robo/bruto/o_{k}.txt','w').write('\n'.join(P));R.append(f'== {k} '+amostra(P))
        except Exception as x:R.append(f'== {k} falhou {str(x)[:150]}')
    open('robo/rel_senado.txt','w').write('\n'.join(R));rel.append('senado: '+str(len(R)))


DIA={'MA':['https://www.al.ma.leg.br/sitealema/wp-content/uploads/2025/12/DIARIO_%d_%s.12.2025%s.pdf'%(n,d,x) for n,d in((214,'09'),(215,'10'),(216,'11'),(217,'12'),(218,'15'),(219,'16'),(220,'17'),(221,'18'),(222,'19'),(223,'22'),(224,'23')) for x in('','_')],
 'PB':['https://auniao.pb.gov.br/servicos/doe/2025-1/junho/diario-oficial-19-06-2025-portal.pdf']}
LST={'CE':'https://belt.al.ce.gov.br/index.php/constituicao-do-ceara/emendas-a-constituicao-do-ceara','SE':'https://aleselegis.al.se.leg.br/Arquivo/Documents/legislacao/html/CE11989.html','AP':'https://www.al.ap.gov.br/pagina.php?pg=exibir_legislacao&tipo=EC','RN':'https://atos.tjrn.jus.br/atos/detalhar/3509','AC':'https://www.al.ac.leg.br/leis/?cat=5','ES':'https://www3.al.es.gov.br/arquivo/documents/legislacao/html/coe11989.html','RJ':'https://www2.alerj.rj.gov.br/lotus_notes/default.asp?id=73'}
def diarios(g,S,rel,dia):
    """emendas novas lidas no diário oficial de cada assembleia"""
    import sumulas as Z
    R=[]
    import requests,io,pypdf
    for uf,us in {}.items():
        ruim=0
        for u in us:
            if ruim>1:break
            try:
                q=requests.get(u,timeout=20,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'})
                if q.content[:4]!=b'%PDF':R.append(f'{uf} {u[-34:]} {q.status_code}');continue
                T='\n'.join(p.extract_text() or '' for p in pypdf.PdfReader(io.BytesIO(q.content)).pages)
            except Exception as x:R.append(f'{uf} {u[-34:]} {str(x)[:60]}');ruim+=1;continue
            I=[m.start() for m in re.finditer(r'(?i)EMENDA\s+CONSTITUCIONAL\s+N[º°.o]*\s*\d+[^\n]{0,20}DE\s+\d',T)];R.append(f'== {uf} {u[-34:]} {len(T)} letras, {len(I)} achados');f=-1
            for i in I[:6]:
                if i>f:R.append(re.sub(r'\s+',' ',T[i:i+4200]));f=i+4200
    import glob
    AV=[]
    for fn in sorted(glob.glob('robo/bruto/c_*0.txt')+glob.glob('robo/fonte/*.txt')):
        b=re.sub(r'\s+',' ',open(fn,errors='ignore').read());m=re.search(r'(?i).{0,80}(reprodu[çc][ãa]o (parcial|total|deste|desta|do cont)|fins comerciais|direitos (autorais )?reservados|autoriza[çc][ãa]o escrita|(vedada|proibida) a venda|venda proibida).{0,120}',b);AV.append(fn+' '+str(len(b))+' '+(m[0] if m else 'ok'));o=[b[max(0,z.start()-60):z.end()+50] for z in re.finditer(r'(?i)ficar[áa]o? revogad|efeitos? a partir d|a partir de (1º|01) de janeiro de 20(2[6-9]|3\d)|a partir de \d\d/\d\d/20(2[7-9]|3\d)',b)];AV+=[f'   FUTURO {len(o)}: '+' || '.join(o[:5])] if o else []
    open('robo/rel_avisos.txt','w').write('\n'.join(AV))
    open('robo/rel_diarios.txt','w').write('\n'.join(R));rel.append(f'diarios {len(R)}')
