import re,json,collections
def key(n):
    p=n.split('-');return (int(p[0]),*[(len(x),x) for x in p[1:]])
AR=re.compile(r'^\W{0,3}(?:Artigo|ARTIGO|ART|Art|Ar|At|art)s?\s*[.,]*\s*[.]?\s*(?:-\s*)?(\d{1,2}\.\d{3}|\d+)\s?(?:[ºª°]|o(?=[\s.\-–]))?((?:[-–][A-Z]{1,2}(?![a-zà-ú]))*)')
HD=re.compile(r'^(PARTE|LIVRO|T[IÍ]TULO|SUBT[IÍ]TULO|CAP[IÍ]TULO|SE[CÇ][AÃ]O|SUBSE[CÇ][AÃ]O|SUB-?SE[CÇ][AÃ]O|DISPOSI[CÇ][OÕ]ES FINAIS E TRANSIT[OÓ]RIAS|PRE[AÂ]MBULO)\b',re.I)
NV={'PREAMBULO':1,'PARTE':1,'LIVRO':2,'TITULO':3,'DISPOSICOES':3,'SUBTITULO':4,'CAPITULO':5,'SECAO':6,'SUBSECAO':7,'SUB-SECAO':7}
MK=re.compile(r'^(§|Par[aá]grafo [uú]nico|[IVXLCDMl]+\s*(?:-[A-Z]{1,2})?\s*[-–—.)]|[a-z]{1,2}(?:-[A-Z])?\s*\)|\d+\s?[ºª°]|\d+\s*[-.)–]|\d+§|Pena|PENA|\d[\d.,]*$|\(|“|"|ʘ|¦|\.|[IVXL]+ [a-zà-ú])')
NOTA=re.compile(r'\((?:Reda[cç][aã]o|Inclu[ií]d|Revogad|Vide|Vig[eê]ncia|Renumerad|Regulamento|Produ[cç][aã]o|Acrescid|Acrescentad|Suprimid|Express[aã]o|Promulga|Partes? mantid|Transformad|Alterad|Riscad|Extint|Declarad|Revigorad|Restabelecid|Mantid|Suspens|Execu[cç][aã]o)[^()]*(?:\([^()]*\)[^()]*)*\)',re.I)
so=lambda s:NOTA.sub('',s).strip()
sv=lambda s:re.sub(r'Vig[eê]ncia|Regulamento|Produção de efeitos?','',so(s))
def sem(s):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').upper()
def prep(txt):
    import unicodedata
    txt=unicodedata.normalize('NFC',txt).replace('\u00ad','').replace('\u200b','')
    txt=re.sub(r'(?m)^(\s*)S eção',r'\1Seção',txt);txt=re.sub(r'(?m)^(\s*)rtigo (?=\d)',r'\1Artigo ',txt);txt=re.sub(r'(?m)^(\s*Art\. ?\d) (\d\.)(?=\s)',r'\1\2',txt)
    txt=re.sub(r'\b(?=[IVXl]*l)(?=[IVXl]*[IVX])[IVXl]{2,5}\b',lambda m:m[0].replace('l','I'),txt)
    txt=re.sub(r'(?m)^\s*P A R T E +G E R A L','PARTE GERAL',txt);txt=re.sub(r'(?m)^\s*P A R T E +E S P E C I A L','PARTE ESPECIAL',txt)
    txt=re.sub(r'(?m)^(\s*Art\. ?\d+[º°o]?)([A-Z])\. ',r'\1-\2. ',txt)
    txt=re.sub(r'\bIhe(s?)\b',r'lhe\1',txt);txt=re.sub(r'(?m)^(\s*)arágrafo',r'\1Parágrafo',txt)
    L=[]
    for l in txt.split('\n'):
        l=l.strip()
        if '⟦' in l:
            v=re.sub(r'[⟦⟧]','',l);v=re.sub(r'\s+',' ',v).strip()
            fora=re.sub(r'⟦[^⟧]*⟧','',l).strip();fora=re.sub(r'\s+',' ',fora)
            sofora=re.sub(r'Vig[eê]ncia','',so(fora)).strip(' .;:§A')
            ma=AR.match(v)
            if ma and not AR.match(fora) and re.match(r'^\W*(?:⟦|Art[.\s]*⟦)',l.strip()):
                # artigo riscado por inteiro: fica o número e o motivo
                x=re.findall(r'\(?((?:Revogad|Extint|Declarad|Execu[cç][aã]o suspensa|Suspens)[^()⟦⟧]*)\)?',l)
                q=v[:1] in '“"‘';z=f'Art. {ma[1]}{ma[2]} ('+(x[-1].strip() if x else 'Riscado no texto do Planalto')+')'
                L.append('“'+z+'”' if q else z+'ʙ');continue
            if not re.search(r'\w',sofora) and 'Revogad' in fora:
                rv=re.search(r'\(Revogad[^()]*\)',fora)[0]
                m=AR.match(v)
                if m:l=f'Art. {m[1]}{m[2]} {rv}'
                else:
                    m=re.match(r'(§\s*\d+\s?[º°o]?(?:-[A-Z])?|Par[aá]grafo [uú]nico\.?|[IVXL]+\s*[-–]|[a-z]\))',v)
                    if not m:continue
                    l=m[1].strip()+' '+rv
            else:l=fora
        l=re.sub(r'\s+',' ',l).strip()
        l=re.sub(r'(?<! a)(?<! e)(?<! à)\s+((?:Arts?\.?) ?\d[\d.ºa ]{0,16}\.? ?\(Revogad)',r'\n\1',l)
        for x in l.split('\n'):
            x=x.strip()
            if L and re.fullmatch(r'\W*Vig[eê]ncia encerrada\W*(?:\W*Vig[eê]ncia encerrada\W*)*',x):L[-1]=L[-1].rstrip('ʙ')+' (Vigência encerrada)'+('ʙ' if L[-1].endswith('ʙ') else '');continue
            if len(x)>1 and re.search(r'\w',x) and not re.fullmatch(r'\W*A\W*',so(x) or 'x'):L.append(x)
    num=lambda l:(m:=AR.match(l)) and str(int(m[1].replace('.','')))+m[2].replace('–','-')
    vivos=collections.Counter(num(l) for l in L if not l.endswith('ʙ') and AR.match(l) and l[:1] not in '“"‘(');ult={num(l):i for i,l in enumerate(L) if l.endswith('ʙ')}
    out=[]
    for i,l in enumerate(L):
        if l.endswith('ʙ'):
            n=num(l)
            if vivos[n] or ult[n]!=i or ('Riscado' in l and '-' in n):continue
            l=l[:-1]
        out.append(l)
    L=out;out=[];a=0;pend=[]
    # capítulo revogado por inteiro: os artigos dele ficam marcados como revogados
    for i,l in enumerate(L):
        m=AR.match(l)
        if pend and (m or HD.match(l)):out+=pend;pend=[]
        out.append(l)
        if m and l[:1] not in '“"‘':a=int(m[1].replace('.',''))
        if HD.match(l):
            x=re.search(r'\((Revogad[^()]*)',' '.join(L[i:i+3]));q=next((k for k in range(i+1,min(len(L),i+12)) if AR.match(L[k]) or HD.match(L[k]) and k>i+2),None)
            b=next((int(AR.match(y)[1].replace('.','')) for y in L[i+1:] if AR.match(y) and y[:1] not in '“"‘'),0)
            if x and a and a+1<b<=a+80 and not re.search('Medida Provis',x[1]):
                pend=[f'Art. {k} ({x[1].strip()})' for k in range(a+1,b)];a=b-1
    L=out
    return L
AMB=[]
def aspas(L,solta=False):
    # artigo de outra lei, citado entre aspas, não pode ser lido como artigo desta lei
    out=[];ab=False;ult=0
    pos={}
    for i,l in enumerate(L):
        m=AR.match(l)
        if m and not re.match(r'^\s*[“"‘\'´`]',l):pos.setdefault(int(m[1].replace('.','')),[]).append(i)
    for i,l in enumerate(L):
        abre=bool(re.match(r'^\s*[“"‘\'´`]',l));m=AR.match(l)
        if abre:ab=True
        if m and ab and not abre:
            n=int(m[1].replace('.',''))
            if n==ult+1:
                AMB.append(l[:80])
                if solta:ab=False
        q=ab;c=l[1:] if abre else l
        if m and not ab:
            n=int(m[1].replace('.',''));vazio=not re.search(r'[a-zà-ú]{4}',so(l)[8:])
            # número fora da vez, com o próximo artigo desta lei ainda por vir: é de outra lei
            if n>ult+1 and any(j>i for j in pos.get(ult+1,[])) or n<ult and vazio:out.append('ʘ'+l);continue
        if m and not ab and int(m[1].replace('.',''))<=ult+13:ult=int(m[1].replace('.',''))
        if ab and (re.search(r'[”"]\s*(?:\(NR\))?[\s.;,]*(?:\([^()]*\)[\s.]*)*$',c) or '(NR)' in c):ab=False
        out.append('ʘ'+l if q and (m or HD.match(l)) else l)
    return out
def igual(t,l):
    f=lambda x:re.sub(r'\W','',so(x).lower())
    return len(t)==1 and f(t[0])==f(l)
def rev(l):
    m=re.search(r'\(?(Revogad[oa]s?[^()]*)\)?\s*$',NOTA.sub(lambda k:k[0],l)) or re.search(r'\((Revogad[^()]*)\)?',l)
    return re.sub(r'^Revogad\w+',"Revogado",m[1]).strip() if m else 'Revogado'
def limpa(s):
    # nota solta do Planalto (Vigência, Regulamento): só no fim da linha ou antes de outra nota; no meio da frase a palavra é da lei
    s=re.sub(r'(?<=[.;:,)”"])\s+(\(?)(Vig[eê]ncia|Regulamento)(\)?)(?=\s*(?:$|\(|Vig[eê]ncia\b|Regulamento\b|Produ[cç][aã]o de))(?! encerrada)',lambda m:' ('+m[2]+')',s)
    s=re.sub(r'\s+([,.;:])(?=\s|$)',r'\1',s);s=re.sub(r'(?<=[a-zà-ú;.:])(\((?:Reda|Inclu|Revog|Vide))',r' \1',s)
    return re.sub(r'\s+',' ',s).strip()
def ler(txt,ini=None,fim=None,gap=12,log=print,nome='',rubricas=False,extra={}):
    L=txt if isinstance(txt,list) else prep(txt)
    if ini:
        i=next(i for i,l in enumerate(L) if re.match(ini,l));L=L[i:]
    if fim:
        j=[i for i,l in enumerate(L) if re.match(fim,l)]
        if j:L=L[:j[0]]
    p=next(i for i,l in enumerate(L) if (m:=AR.match(l)) and m[1]=='1' or AR.match(l) and ini)
    q=next((i for i,l in enumerate(L[:p]) if HD.match(l)),p);L=L[q:]
    it=[];solto=[];ult=(0,);cita=False
    def art(n,t,r=''):
        nonlocal ult
        it.append(dict(n=n,r=r,t=t));ult=key(n)
    def descarrega(dentro):
        # linhas soltas: rubrica do próximo artigo ou subtítulo dentro do artigo atual
        nonlocal solto
        s,solto=solto,[]
        return s
    i=0
    while i<len(L):
        l=L[i];i+=1
        if HD.match(l) and len(so(l))<200 and not (it and 'n' in it[-1] and it[-1]['t'][-1].endswith(('“','de o','do','da'))) and re.match(r'^(PRE|DISP|\w+[-\w]*\s+([IVXLC]+|[UÚ]NIC[OA]|GERAL|ESPECIAL|PRIMEIR|SEGUND|TERCEIR|QUART|COMPLEMENTAR|\d))',l,re.I):
            pal=sem(l).split()[0].replace('SUBSECAO','SUBSECAO')
            nv=NV.get(pal,5)
            if solto and it and 'n' in it[-1]:it[-1]['t']+=[limpa(x) for x in solto]
            solto=[]
            h=limpa(so(l) or l)
            # nome do título nas linhas seguintes
            while i<len(L) and not AR.match(L[i]) and not HD.match(L[i]) and (not MK.match(L[i]) or (L[i][0] in '(.' and not re.search(r'[A-Za-zÀ-ú]{3}',sv(L[i])))):
                if not re.search(r'[A-Za-zÀ-ú]{3}',sv(L[i])) or L[i][0]=='(':i+=1;continue
                prox=L[i]
                j=i+1
                while j<len(L) and L[j].startswith('(') and not so(L[j]):j+=1
                # se logo depois vem artigo e o código usa rubricas, a última linha minúscula é rubrica
                if rubricas and j<len(L) and AR.match(L[j]) and (re.search(r'[a-zà-ú]{3}',so(prox)) and h!=limpa(so(l) or l) or (re.search(r'[a-zà-ú]{3}',so(prox)) and nv<6 and re.search('[–]',h))):break
                h+=(' – ' if h==limpa(so(l) or l) and '–' not in h and ' - ' not in h else ' ')+limpa(so(prox));i+=1
            while i<len(L) and L[i].startswith('(') and not so(L[i]) :i+=1
            it.append(dict(h=nv,t=re.sub(r'\s+',' ',h).strip()));continue
        m=AR.match(l)
        if m:
            rv='';n=str(int(m[1].replace('.','')))+m[2].replace('–','-');k=key(n)
            r2=re.match(r'^\W*Arts?\.?\s*([\d.]+)[ºo.]*\s*(?:a|à|e)\s*(?:Art\.? ?)?([\d.]+)[\s.]*\(?(Revogad.*)',l)
            if r2 and int(r2[1].replace('.',''))>=ult[0]:
                a,b=[int(x.replace('.','')) for x in(r2[1],r2[2])]
                for z in range(a,b+1):art(str(z),[f'Art. {z} ({rev(l)})'.replace('((','(')],'Revogado')
                solto=[];continue
            if it and 'n' in it[-1] and k==ult and (not re.search(r'[a-zà-ú]{4}',re.sub(r'Par[aá]grafo [uú]nico|\(?[Vv]etad[oa]\)?|\(VETADO\)','',so(' '.join(it[-1]['t'])))[8:]) or igual(it[-1]['t'],l)):rv=it.pop()['r'];ult=key(it[-1]['n']) if it and 'n' in it[-1] else (0,)
            if k>ult and k[0]-ult[0]<=gap+(500 if ult==(0,) else 0) and n not in extra.get('cita',[]):
                if k[0]-ult[0]>1 and ult!=(0,):log(nome,'salto',ult[0],'→',n)
                r='';ant=[x for x in descarrega(0) if re.search(r'[A-Za-zÀ-ú]{3}',so(x))]
                if ant and it and 'n' in it[-1] and not rubricas and so(it[-1]['t'][-1]).endswith(':'):it[-1]['t']+=[limpa(x) for x in ant];ant=[]   # lista sem marcador do artigo anterior
                cab=[]
                while ant and re.search(r'[A-ZÀ-Ú]{4}',so(ant[0])) and not re.search(r'[a-zà-ú]{2}',so(ant[0])):cab.append(limpa(so(ant.pop(0)).strip(' .”“')))
                if cab:it.append(dict(h=5,t=' '.join(cab)))
                if ant and rubricas:
                    r=limpa(' '.join(so(x) for x in ant if so(x)))
                elif ant:
                    # o que termina em ponto é parágrafo do artigo anterior; só o resto é rubrica do próximo
                    z=max((i+1 for i,x in enumerate(ant) if re.search(r'[.;:]$',so(x))),default=0) if it and 'n' in it[-1] else 0
                    if z:it[-1]['t']+=[limpa(x) for x in ant[:z]]
                    r=limpa(' '.join(so(x) for x in ant[z:]))
                art(n,[limpa(l)],r or ('' if rv=='Revogado' else rv));continue
        if not it or 'n' not in it[-1]:
            solto.append(l);continue
        T=it[-1]['t']
        if l.startswith('(') and not so(l).strip(' .'):
            if solto:solto[-1]+=' '+l
            else:T[-1]=limpa(T[-1]+' '+l)
            continue
        if MK.match(l) or m:
            for x in descarrega(1):T.append(limpa(x))
            if l.startswith('(') and not so(l):T[-1]=limpa(T[-1]+' '+l)
            else:T.append(limpa(l))
        else:
            base=so((solto or T)[-1])
            if (base and base[-1] not in '.;:!?)”"' and l[0].islower()):
                if solto:solto[-1]+=' '+l
                else:T[-1]=limpa(T[-1]+' '+l)
            else:solto.append(l)
    if solto and it and 'n' in it[-1]:it[-1]['t']+=[limpa(x) for x in solto]
    while it and 'h' in it[-1]:it.pop()
    for a in it:
        if 'n' in a and a['r'].startswith('('):a['r']=''
    u=it[-1]
    c=[i for i,x in enumerate(u['t']) if re.match(r'^(Bras[ií]lia|Rio de Janeiro|Pal[aá]cio)\b.{0,60}(\d{4}|Independ)',x)]
    if c:u['t']=u['t'][:c[0]]
    # subtítulos dentro do artigo
    for a in it:
        if 'n' in a and rubricas:a['t']=[a['t'][0]]+[('#'+(so(x) or x) if not MK.match(x) and not AR.match(x) and len(so(x))<130 and not re.search(r'[.;:,]$',so(x)) else x) for x in a['t'][1:]]
    # sobra de medida provisória que perdeu a validade: linha só com "(Rejeitada)"
    for a in it:
        if 'n' in a:a['t']=[x for i,x in enumerate(a['t']) if not i or not re.match(r'^\s*(?:\([^()]*(?:\([^()]*\))?[^()]*\)\s*)*\(Rejeitad[ao]s?\)\.?\s*$',x)]
    # cabeças vazias consecutivas ficam; revogados
    for a in it:
        if 'n' in a:
            c=so(re.sub(AR,'',a['t'][0])).strip(' .-–')
            if len(a['t'])==1 and not c and 'Revogad' in a['t'][0]:a['r']=(a['r']+' (revogado)') if a['r'] and a['r']!='Revogado' else 'Revogado'
    return it
