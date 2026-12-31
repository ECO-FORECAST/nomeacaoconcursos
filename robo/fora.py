"""Normas que não ficam no Planalto, lidas no site oficial de quem as publicou (CNJ, STJ, CJF, ONU/UNICEF, TST)."""
import re,os,io
A='https://atos.cnj.jus.br/atos/detalhar/'
F={'rcnj35':A+'179','rcnj125':A+'156','rcnj175':A+'1754','rcnj615':A+'6001','cem':A+'127','pcnj149':A+'5243','rcnj696':A+'7011',
   'in39':'https://juslaboris.tst.jus.br/bitstream/handle/20.500.12178/81692/2016_res0203_in0039_vigente.pdf?sequence=2&isAllowed=y'}
# ainda em estudo: só a leitura, sem publicar
SO={'stnu':'https://cjf.jus.br/phpdoc/virtus/listaSumulas.php','ristj':'https://www.stj.jus.br/publicacaoinstitucional/index.php/Regimento/article/download/3115/3839',
    'intst41':'https://juslaboris.tst.jus.br/bitstream/handle/20.500.12178/138949/2018_res0221_in0041.pdf?sequence=1&isAllowed=y'}
def pdf_linhas(b):
    try:import pdfplumber
    except ImportError:
        import subprocess,sys;subprocess.run([sys.executable,'-m','pip','install','-q','pdfplumber'],check=True);import pdfplumber
    O=[]
    with pdfplumber.open(io.BytesIO(b)) as d:
        for i,p in enumerate(d.pages):
            O.append(f'@@{i+1}')
            for l in p.extract_text_lines(return_chars=False):O.append(f"{l['x0']:.0f}|{l['text']}")
    return O
def le(g,u):
    """devolve (linhas, links); a página diz se é PDF ou HTML"""
    import consts
    if '.pdf' in u or '/download/' in u:
        r=g.request.get(u,timeout=120000)
        if r.status!=200:return [f'STATUS {r.status}'],[]
        return pdf_linhas(r.body()),[]
    r=g.goto(u,wait_until='domcontentloaded',timeout=90000);g.wait_for_timeout(4000)
    if not r or r.status!=200:return [f'STATUS {r and r.status}'],[]
    return g.evaluate(consts.JSC),g.evaluate("()=>[...document.querySelectorAll('a[href]')].map(a=>a.textContent.trim().slice(0,60)+' => '+a.href).filter(x=>/pdf|bitstream|compilado|original/i.test(x))")
def sonda(g,rel):
    for k,u in SO.items():
        try:L,K=le(g,u)
        except Exception as e:rel.append(f'FORA {k}: {str(e)[:150]}');continue
        open(f'robo/bruto/fora_{k}.txt','w').write('\n'.join(L+['== LINKS']+K));rel.append(f'FORA {k}: {len(L)} linhas, {sum(map(len,L))} letras | {L[:1]} | '+' ; '.join(K[:6])[:400])
TR='Tribunais e CNJ: resoluções e regimentos'
N={'cem':('Código de Ética da Magistratura','Código de Ética da Magistratura Nacional','Resolução CNJ 60/2008'),
   'rcnj35':('Resolução CNJ 35','Inventário, Partilha e Divórcio em Cartório','Resolução CNJ 35/2007'),
   'rcnj125':('Resolução CNJ 125','Conciliação e Mediação no Judiciário','Resolução CNJ 125/2010'),
   'rcnj175':('Resolução CNJ 175','Casamento entre Pessoas do Mesmo Sexo','Resolução CNJ 175/2013'),
   'rcnj615':('Resolução CNJ 615','Inteligência Artificial no Judiciário','Resolução CNJ 615/2025'),
   'pcnj149':('Provimento CNJ 149','Código Nacional de Normas: Cartórios','Provimento CNJ 149/2023'),
   'rcnj696':('Resolução CNJ 696','Concursos de Cartório (Outorga de Delegações)','Resolução CNJ 696/2026'),
   'in39':('Instrução Normativa TST 39','CPC no Processo do Trabalho','Instrução Normativa TST 39/2016')}
def cnj(L,k):
    """do quadro de identificação fica só o ato; o riscado sai na leitura das leis"""
    i=max((i for i,l in enumerate(L) if l in('Texto Original','Texto Compilado')),default=None)
    if i is None:raise ValueError('sem o quadro do CNJ')
    if k=='rcnj696' and not re.search(r'RESOLU[CÇ][AÃ]O\s*N\S{0,2}\s*696',' '.join(L),re.I):raise ValueError('não é a Resolução 696')
    L=L[i+1:];O=[]
    if k=='cem':L=L[next(i for i,l in enumerate(L) if re.match(r'^CAP[IÍ]TULO I$',l)):]
    else:
        a=next(i for i,l in enumerate(L) if re.match(r'^\W*Art\. ?1\b|^\W*Art\. ?1[º°.]',l));z=a
        while z>0 and re.match(r'^\W*(CAP[IÍ]TULO|T[IÍ]TULO|LIVRO|PARTE|Se[cç][aã]o|SE[CÇ][AÃ]O|D[AEO]S? |DISPOSI)',L[z-1]):z-=1
        L=L[z:]
    fim=False
    for l in L:
        l=re.sub(r'⟧(\s*)⟦',r'\1',l).strip()
        l=re.sub(r'^rt\. ?(?=\d)','Art. ',l)          # a letra A caiu na página do CNJ
        l=re.sub(r'\((revogad|redação dada|inclu[ií]d)',lambda m:'('+m[1][0].upper()+m[1][1:],l)
        if re.fullmatch(r'[\s.,;()]*',re.sub(r'⟦[^⟦⟧]*⟧','',l)):
            # riscado por inteiro: só interessa quando a revogação vem escrita na própria linha
            continue
        if not fim and re.match(r'^\W*(Ministr[oa]|MINISTR[OA]) [A-ZÀ-Ú]',l):l='Brasília, 1º de janeiro de 2000';fim=True
        O.append(l)
    return O
def cnn(W,L0):
    """Código Nacional de Normas: fica o anexo do provimento (o código), sem o ato que o aprovou; o artigo riscado que ganhou redação nova sai, e o que só está riscado aparece como revogado"""
    AT=re.compile(r'^\W*Art\. ?(\d+(?:\.\d+)?)[.ºo°]*((?:\s?[-–‑][A-Z]{1,2}\b)?)');nu=lambda l:(m:=AT.match(l)) and m[1].replace('.','')+re.sub(r'\s|[–‑]',lambda x:'-' if x[0] in '–‑' else '',m[2])
    i=[k for k,l in enumerate(W) if nu(l)=='1'][1]
    while not re.match(r'^\W*LIVRO I\b',W[i]):i-=1
    W=W[i:];O=[];k=0
    while k<len(W):
        n=nu(W[k])
        if n and W[k].startswith('⟦'):
            j=next((j for j in range(k+1,min(k+60,len(W))) if nu(W[j])),None)
            if j and nu(W[j])==n:k=j;continue          # a redação nova vem logo abaixo
        l=re.sub(r'^(\W*Art\. ?\d+)\s?[-–‑]\s?(?=[A-Z]{1,2}[. ])',r'\1-',W[k]);l=re.sub(r'^(\W*Art\. ?\d+-[A-Z]{1,2}) (?=[A-ZÀ-Ú])',r'\1. ',l);k+=1
        if re.match(r'^\W*\((?:Sub)?(?:se[çc][ãa]o|t[íi]tulo|cap[íi]tulo) renumerad[oa] pelo',l,re.I) or re.match(r'^\W*\(titulo renumerado',l,re.I):continue
        # aspas que sobraram do provimento que alterou o código
        if l.count('"')%2 and '”' in l and '“' not in l:l=l.replace('"','“')
        l=re.sub(r'\s*\(NR\)','',l)
        if l.count('“')>l.count('”') or l.count('"')%2 and l[:1]=='"':l=re.sub(r'^["“]\s*','',l)
        if l.count('”')>l.count('“'):l=re.sub(r'\s*”(?=[^”]*$)','',l)
        if l.count('"')%2:l=re.sub(r'\s*"(?=[^"]*$)','',l)
        O.append(l)
    viv={nu(l) for l in O if nu(l)};R={}
    for l in L0:
        n=nu(l)
        if n and n not in viv and l.lstrip().startswith('⟦'):R.setdefault(n,re.sub(r'[⟦⟧]','',l).strip())
    for n,l in R.items():
        c=lambda x:(int(x.split('-')[0]),len(x),x);p=next((q for q,l2 in enumerate(O) if nu(l2) and c(nu(l2))>c(n)),None)
        if p is None:continue
        while p>0 and re.match(r'^\W*(CAP[IÍ]TULO|T[IÍ]TULO|LIVRO|PARTE|Se[cç][aã]o|SE[CÇ][AÃ]O|Subse|SUBSE|D[AEO]S? |\((Inclu|Reda|Renum|Revog))',O[p-1]) and not O[p-1].startswith('Art'):p-=1
        O.insert(p,f'Art. {n}. (Revogado)')
    p=next((q for q,l in enumerate(O) if re.match(r'^\W*ANEXO I\b',l)),None)
    if p:O.insert(p,'Brasília, 1º de janeiro de 2000')
    return O
def tst(L,num):
    """instrução normativa em PDF: junta as linhas pelo recuo, tira os rodapés e a exposição de motivos"""
    O=[];on=False
    for l in L:
        if l.startswith('@@'):continue
        x,t=l.split('|',1);x=int(x);t=t.strip()
        if re.match(rf'INSTRUÇÃO NORMATIVA Nº {num}/',t):on=True;continue
        if not on:continue
        if re.match(r'(Última alteração:|2024\.$|Este texto não substitui|Superior do Trabalho, (Brasília|p\. )|Fonte: Diário Eletr)',t):continue
        if re.match(r'(Ministro IVES|JOÃO BATISTA BRITO)',t):O.append('Brasília, 1º de janeiro de 2000');break
        if x>300 and not (O and O[0]!='' and O[0].startswith('Art')):continue
        if x>140 and not (O and re.search(r' (e|a|o|de|do|da)$',O[-1])):O.append(t)
        else:O[-1]+=('' if re.search(r'[a-zç]-$',O[-1]) and not t.startswith('§') else ' ')+t
    W=[]
    for t in O:
        t=re.sub(r'\s+',' ',t).replace('considerar-se- ão','considerar-se-ão')
        m=re.search(r'; ([IVXL]+)$',t)
        if W and re.match(r'^- ',t) and W[-1].startswith('\0'):W[-1]=W[-1][1:]+' '+t;continue
        if m:W+=[t[:m.start()+1],'\0'+m[1]]
        else:W.append(t)
    return W
def monta(g,S,rel,dia,k):
    import leis,sumulas
    L,_=le(g,F[k])
    W=tst(L,k[2:]) if k.startswith('in') else cnj(L,k);W=cnn(W,L) if k=='pcnj149' else W;sg,nome,rot=N[k];gr=TR
    open(f'robo/bruto/{k}_limpo.txt','w').write('\n'.join(W))
    it,pr,q,av=leis.processa('\n\n'.join(W),nome=rot,lid=k);na=[a['n'] for a in it or [] if 'n' in a]
    for y in it or []:
        if 't' in y and 'n' in y:y['t']=[t.replace('Riscado no texto do Planalto','Revogado') for t in y['t']]
    x=[a for a in it or [] if any(re.search('[⟦⟧ʘʙ]',t) for t in a.get('t',[]))]
    if x:pr.append(f'sinal estranho em {[a.get("n") for a in x][:5]}')
    rel.append(f'{"OK" if it and not pr else "REPROVADA"}  {rot} {nome} [{len(na)} partes, até {na[-1:]}] {pr[:6]} ver: {q[:8]} letras {sum(len(t) for a in it or [] for t in a.get("t",[]))} de {sum(map(len,W))} fora da conta {[n for n in na if not n[0].isdigit()]}')
    if it and not pr:sumulas.grava(S,rel,k,sg,nome,F[k],it,gr,rot,dia,av=av)
def main(g,S,rel,tok):
    import time
    os.makedirs('robo/bruto',exist_ok=True);dia=time.strftime('%Y-%m-%d',time.gmtime(time.time()-10800))
    if tok and 'forasonda' in tok:sonda(g,rel)
    for k in N:
        if tok and k not in tok:continue
        try:monta(g,S,rel,dia,k)
        except Exception:
            import traceback;rel.append(f'FORA {k}: '+traceback.format_exc()[-400:].replace('\n',' '))
