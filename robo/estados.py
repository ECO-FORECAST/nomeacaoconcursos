"""Leis estaduais, lidas no PDF da Assembleia Legislativa. O PDF traz a redação nova com asterisco e, logo abaixo, a antiga: aqui fica só a nova."""
import re,os,json,time
ROT=re.compile(r'^(\*)?\s*(?:(Art)\.?\s*(\d[\d.]*)\s*[ºo°]?\s*(-[A-Z]+)?(?=[\s.º°–-])|(§)\s*(\d+)\s*[ºo°]?(-[A-Z])?|(Par[aá]grafo [uú]nico)|([IVXL]+)(-[A-Z])?(?:\s*[-–.](?=\s)|\s+[-–](?=\w)|\s(?=(?!deste|desta|dos |das |até |com )[a-zà-ú]{3}))|([a-z]{1,2})\)|(\d{1,2})[.)]\s)')
NOTA=re.compile(r'^\*\s*(?:\(?\s*)(?:(?:In[a-z]{2,4}os?|Arts?|Artigos?|§+|Par[aá]grafos?|Al[ií]neas?|Ite(?:m|ns)|N[uú]meros?|Caput|Ementa|T[ií]tulos?|Cap[ií]tulos?|Se[cç](?:[aã]o|ões)|Subse[cç][aã]o|Anexos?|Tabelas?)\b[^;]{0,45}?\s*)?(?P<a>com (?:nova )?reda[cç][aã]o|reda[cç][aã]o|acrescentad|acrescid|inclu[ií]d|Extint|extint|Revogad|revogad|renumerad|suprimid|Vide|Publicad|Republicad|Regulament|alterad|Obs)',re.I)
LEI=re.compile(r'(Lei Complementar|Emenda Constitucional|Lei|Medida Provis[oó]ria|Decreto|EC|LC)\s*(?:Estadual\s*)?(?:n[º°.o]*\s*)?([\d.]+)(?:/\d+)?,?\s*(?:de\s*)?(\d{1,2}[º°]?[/.]\d{1,2}[/.]\d{2,4}|\d{1,2}[º°]? de [a-zç]+ de \d{4})?',re.I)
ASS=re.compile(r'(?i)^pal[aá]cio |governador|assembleia legislativa, em')
CAB=re.compile(r'^(T[IÍ]TULO|CAP[IÍ]TULO|SE[CÇ][AÃ]O|Se[cç][aã]o|SUBSE[CÇ][AÃ]O|Subse[cç][aã]o|LIVRO|Pal[aá]cio \w+.{0,60}(?:Palmas|Goi[aâ]nia)|PAL[AÁ]CIO|DISPOSI[CÇ][OÕ]ES|ATO DAS DISPOSI)\b')
def frases(T):
    """refaz os parágrafos que o PDF quebrou em linhas"""
    out=[];vaz=True;anexo=False
    for l in T.replace('\x0c','\n').split('\n'):
        l=re.sub(r'\s+',' ',l).strip()
        if not l:vaz=True;continue
        if re.fullmatch(r'[-– ]*(?:P[aá]g(?:ina)?\.? ?)?\d{1,3}(?: ?(?:/|de) ?\d{1,3})?[-– ]*',l):continue
        if re.match(r'^[*“"]?ANEXO\b',l) and any(ASS.search(x) for x in out[-9:]):anexo=True
        if anexo:out.append(l);vaz=False;continue
        a=out[-1] if out else '';fim=bool(re.search(r'([.;:”"]|\(NR\)|\))$|[;,] (?:e|ou)$',a))
        m=ROT.match(l);n=NOTA.match(l)
        # número de artigo ou inciso no meio de uma frase ("nos termos do / art. 5º") não abre parágrafo
        ini=bool(n or CAB.match(l) or l[0]=='*' or m and (fim or vaz or a.isupper() or m[2]=='Art' and l[:3]=='Art') and not re.search(r'\b(?:o|do|no|ao|art\.|arts\.|§|inciso|incisos|al[ií]nea|e|a|da|na|pelo|deste|desta)$',a))
        if ini or not out or l.isupper() and not a.isupper() or a.isupper() and not l.isupper() or a.isupper() and l.isupper() and (CAB.match(a) and len(a)<30) or vaz and fim or NOTA.match(a) and fim:out.append(l)
        else:out[-1]=a+('' if re.search(r'[a-zà-ú]-$',a) else ' ')+l
        vaz=False
    return out
def nota(l):
    k=NOTA.match(l)['a'].lower();L=LEI.search(l);q=(f'{L[1]} nº {L[2].rstrip(".")}'+(f', de {L[3]}' if L[3] else '')) if L else ''
    v='Redação dada' if 'reda' in k or 'alterad' in k else 'Incluído' if k[:5] in('acres','inclu') else 'Revogado' if 'revog' in k else 'Extinto' if 'extin' in k else 'Renumerado' if 'renum' in k else ''
    return f'({v} pela {q})' if v and q else '('+l.lstrip('* ').rstrip('.')+')'
def vigente(P):
    """tira a redação antiga que vem repetida depois da nova; devolve o texto e a lista do que saiu"""
    out=[];fora=[];art=None;arts=set();esc=None;vis=set();velho=None;ult=None;anexo=False
    for l in P:
        if out and re.fullmatch(r'§ ?3º VETADO\.?',out[-1]) and l.startswith('§3º A remoção do Delegado'):out.append(l);continue
        if re.match(r'^[*“"]?ANEXO\b',l) and any(ASS.search(x) for x in out[-9:]):anexo=True
        if anexo:out.append(l);continue
        if NOTA.match(l):
            if ult=='fora':
                if re.search('Extint',l):pass
                continue
            if out:out[-1]=re.sub(r'\s+$','',out[-1])+' '+nota(l)
            continue
        m=ROT.match(l);est=l[:1]=='*';t=l.lstrip('* ')
        if CAB.match(t) or not m:
            if velho and not CAB.match(t) and not est:fora.append((art,t));ult='fora';continue
            if CAB.match(t):velho=None
            out.append(t);ult='dentro';continue
        if m[2]:nv,ro=0,m[3].replace('.','')+(m[4] or '')
        elif m[5] or m[8]:nv,ro=1,'§'+(m[6]+(m[7] or '') if m[5] else 'u')
        elif m[9]:nv,ro=2,m[9]+(m[10] or '')
        elif m[11]:nv,ro=3,m[11]
        else:nv,ro=4,m[12]
        if nv==0:
            ja=ro in arts
            if not ja:
                if ro!=art:vis=set();esc=[None]*5
                arts.add(ro);art=ro;velho=None;esc=[ro]+[None]*4;vis.add((ro,));out.append(t);ult='dentro'
            else:velho=0;fora.append((ro,t));ult='fora';esc=[ro]+[None]*4
            continue
        if art is None:out.append(t);ult='dentro';continue
        ch=tuple(esc[:nv])+(ro,)
        if est and velho is not None and ch not in vis and (nv<=1 or velho>=1 and nv<=velho+1 and False):velho=None
        if velho is not None and nv>velho and not est:fora.append((art,t));ult='fora';continue
        if ch in vis:velho=nv-1 if nv>1 else 1;fora.append((art,t));ult='fora';esc[nv]=ro;continue
        if velho is not None and nv<=velho:velho=None
        for z in range(nv,5):esc[z]=None
        esc[nv]=ro;vis.add(ch);out.append(t);ult='dentro'
    return out,fora
est2=lambda l:l[:1]=='*'
def vigente2(P):
    """Lei 1.818: a nova vem com asterisco e a antiga logo abaixo, no mesmo lugar. Só sai o trecho repetido;
    os filhos da redação antiga saem quando a nova tem os seus ou deixou de abrir lista (conferido com a Lei 2.871/2014)"""
    out=[];fora=[];esc=[None]*5;V={};pula=None;ult='dentro';lim=lambda t:re.sub(r'(?:\s*\.?\([^()]*(?:\([^()]*\)[^()]*)*\)\.?)+\s*$','',t).strip()
    for l in P:
        if NOTA.match(l) and not(ROT.match(l) and re.search(r'\((?:Reda|Acresc|Inclu|Revog)',l)):
            if ult=='dentro' and out:out[-1]=out[-1].rstrip()+' '+nota(l)
            continue
        t=l.lstrip('* ');m=ROT.match(l)
        if CAB.match(t) or not m or re.match(r'^[*“"]?ANEXO\b',l):
            if pula is not None and not CAB.match(t):fora.append((esc[0],t));ult='fora';continue
            pula=None;out.append(t);ult='dentro';continue
        if m[2]:nv,ro=0,m[3].replace('.','')+(m[4] or '')
        elif m[5] or m[8]:nv,ro=1,'§'+(m[6]+(m[7] or '') if m[5] else 'u')
        elif m[9]:nv,ro=2,m[9]+(m[10] or '')
        elif m[11]:nv,ro=3,m[11]
        else:nv,ro=4,m[12]
        if pula is not None and (nv<=pula or pula==0 and nv==1):pula=None
        esc[nv]=ro;esc[nv+1:]=[None]*(4-nv);ch=tuple(esc)
        if pula is not None:fora.append((esc[0],t));ult='fora';continue
        if ro=='§u' and not est2(l) and out and re.match(r'§ ?1[º°o]',out[-1]) and 'Redação determinada' in out[-1]:
            fora.append((esc[0],t));ult='fora';pula=1;continue   # o parágrafo único virou § 1º
        if ch in V:
            novo=V[ch];filhos=any(k!=ch and k[:nv+1]==ch[:nv+1] and (nv or k[1] is None) for k in V)
            if filhos or lim(t)[-1:]==':' and lim(novo)[-1:]!=':':pula=nv
            fora.append((esc[0],t));ult='fora';continue
        V[ch]=t;out.append(t);ult='dentro'
    return out,fora
def anexos(L,R):
    """o anexo novo vem antes do antigo: fica o primeiro de cada número"""
    B=[];nome=None
    for l in L:
        m=re.match(r'^[*“"]?ANEXO\s+([IVXL]+(?:-[A-Z])?|[UÚ]NICO)?',l)
        if NOTA.match(l):
            if B:B[-1][1].append(nota(l))
            continue
        if m and not (B and len(B[-1][1])<3 and not NOTA.match(l) and '“' in l):B.append((m[1] or '',[l.lstrip('*')]))
        elif B:B[-1][1].append(l)
    vis=set();o=[]
    for n,x in B:
        if n in vis and len({k for k,_ in B})>0 and not any('“' in y for y in x[:2]):R.append(f'  anexo {n} antigo, fora: {x[:3]} ({len(x)} linhas)');continue
        vis.add(n);o+=x
    return tabela(o)
def tabela(L):
    """linhas de valores dos anexos viram tabela"""
    D=r'\d{1,3}(?:\.\d{3})*,\d{2}';o=[]
    for l in L:
        k=re.match(r'^(.*?)\s*((?:'+D+r'\s*){2,})$',l)
        if k:o.append('¦'+(k[1].strip() or ' ')+'¦'+'¦'.join(re.findall(D,k[2]))+'¦')
        elif re.fullmatch(r'(?:CLASSES?\s*)?(?:[A-M]\s+){5,}[A-M]',l):o.append('¦'+('Classe' if 'CLASS' in l else ' ')+'¦'+'¦'.join(re.findall(r'\b[A-M]\b',l))+'¦')
        elif not re.fullmatch(r'[. ]{6,}',l):o.append(l)
    return o
TO=[('to3461','Lei 3.461/2019 (TO)','Estatuto dos Servidores da Polícia Civil do Tocantins','https://www.al.to.leg.br/arquivo/62254',263),
    ('to2314','Lei 2.314/2010 (TO)','Quadro Próprio de Delegados de Polícia Civil do Tocantins','https://www.al.to.leg.br/arquivo/58970',0),
    ('to4948','Lei 4.948/2025 (TO)','Classe de Substituto e subsídios da Polícia Civil do Tocantins','https://www.al.to.leg.br/arquivo/78762',7),
    ('to1818','Lei 1.818/2007 (TO)','Estatuto dos Servidores Públicos Civis do Tocantins','https://www.al.to.leg.br/arquivo/67187',0)]
EMCONF=set()   # lida, mas ainda sem conferência artigo por artigo: não publica
def tocantins(g,S,rel,dia,publica=True):
    import leis,sumulas as Z
    R=[]
    for lid,sg,nome,u,mx in TO:
        try:
            T='\n\x0c\n'.join(Z.paginas(g,u))
            if lid=='to1818':T=re.sub(r'(§ ?\d+) 167 ',r'\1º ',re.sub(r'(de 03/06/201)\s*(?=\n)',r'\g<1>4).',T))
            # a Assembleia deixou cair o 'd)' na redação nova do art. 6º, II; conferido na Lei 2.808/2013
            if lid=='to2314':T=re.sub(r'(\*c\) o Conselho Superior da Polícia Civil atribuir merecimento;\s*\n)\s*(possuir curso)',r'\1*d) \2',T)
            P=frases(T);V,F=(vigente2 if lid=='to1818' else vigente)(P);k=next((i for i,l in enumerate(V) if re.match(r'^[*“"]?ANEXO\b',l) and i>5 and any(ASS.search(x) for x in V[max(0,i-9):i])),len(V));V=V[:k]+anexos(V[k:],R)
            open(f'robo/bruto/{lid}.txt','w').write('\n'.join(V));it,pr,q,av=leis.processa('\n'.join(V),nome=nome,lid=lid);na=[a['n'] for a in it or [] if 'n' in a]
            brutos={x.replace('.','') for x in re.findall(r'(?m)^ *\*?Art\. ?(\d[\d.]*)',T)};fal=sorted({int(x) for x in brutos if x}-{int(n) for n in na if n.isdigit()})
            R.append(f'=== {"OK" if it and not pr and not fal else "REPROVADA"} {sg}: {len(na)} partes, último art. {[n for n in na if n[0].isdigit()][-1:]}, no PDF e não na lei {fal[:20]}, {pr[:6]} {q[:8]} {av}; tirei {len(F)} trechos de redação antiga')
            R+=[f'  fora art. {a}: {t[:110]}' for a,t in F[:60 if lid!='to1818' else 200]] if lid=='to1818' else []
            R+=[] if publica is not None else ['  nota: '+x[-210:] for x in V if re.search(r'\((Redação dada|Incluído|Revogado|Extinto|Renumerado)',x)][:25]
            for a in it or []:
                if a.get('n') in {'to3461':('26',)}.get(lid,()):R.append(f"  > {a['n']} [{a['r']}] "+' | '.join(a['t'])[:2300 if a['n']!='anexo' else 3500])
            for q0 in ():
                for m in list(re.finditer(q0,T))[:2 if 'ANEXO' not in q0 else 1]:R.append('  CRU '+repr(T[max(0,m.start()-500):m.start()+(700 if 'ANEXO' not in q0 else 9000)]))
            if lid in EMCONF:
                X=[]
                for n in('6','14','18','20','29','50','95','103','104','134','165','216'):
                    X+=['##### '+n+' SITE\n'+'\n'.join(a['t']) for a in it or [] if a.get('n')==n]
                open(f'robo/rel_{lid}.txt','w').write('\n'.join(X))
            R+=[f"  PU e §1º juntos: art. {a['n']}" for a in it or [] if 'n' in a and any(re.match('Par[aá]grafo [uú]nico',x) for x in a['t']) and any(re.match('§ ?1[º°o ]',x) for x in a['t'])]+[f"  sinal estranho: art. {a['n']} {x[:60]}" for a in it or [] if 'n' in a for x in a['t'] if re.search(r'^§ ?\d+ \d|\ufffd|\(cid',x)]
            if publica and lid not in EMCONF and it and not pr and not fal:Z.grava(S,rel,lid,sg,nome,u,it,'Leis do Tocantins',sg.replace(' (TO)',''),dia,'norma',av)
        except Exception:
            import traceback;R.append(f'{lid}: '+traceback.format_exc()[-700:])
    open('robo/rel_estados.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]
TOC='https://www.al.to.leg.br/arquivos/documento_68367.PDF'
def notas2(l):
    """observação da emenda em forma curta, com todas as emendas citadas"""
    o=[]
    for v,n,d in re.findall(r'(?i)(acrescentad|acrescid|inclu[ií]d|reda[cç][aã]o|revogad|renumerad|suprimid|alterad)[^()]*?Emendas? (?:Constituciona(?:l|is)|à Constitui[cç][aã]o)\s*(?:n[.º°o]*\s*)?(\d+)(?:/\d{4})?(?:,?\s*de\s*(\d{1,2}/\d{1,2}/\d{4}|\d{4}\b(?!/)))?',l):
        k=v.lower();o.append(('Incluído' if k[:5] in('acres','inclu') else 'Revogado' if k[:3]=='rev' else 'Renumerado' if k[:3]=='ren' else 'Suprimido' if k[:3]=='sup' else 'Redação dada')+f' pela Emenda Constitucional nº {int(n)}'+(f', de {d}' if d else ''))
    return '('+'; '.join(x if z==0 else x[0].lower()+x[1:] for z,x in enumerate(o))+')' if o else '('+l.strip('*() .')+')'
NT2=re.compile(r'(?i)^\*?\s*\((?=[^()]*(?:acresc|inclu[ií]d|reda[cç][aã]o|revogad|renumerad|suprimid|alterad))(?=.*(?:emenda|EC\b))')
def sotexto(t):return re.sub(r'[^a-z0-9à-ú]','',re.sub(r'\([^()]*\)|\bNR\b','',t).lower().replace('º','').replace('°',''))
def monta(P,DT={}):
    """parágrafos do PDF -> só o que vale. A redação nova vem primeiro; a antiga, repetida logo depois, sai com a sua observação"""
    out=[];fora=[];esc=[None]*5;V={};pula=None;ult='dentro'
    for l in P:
        l=re.sub(r'(?<=\d)o(?=[-,\s]|$)','º',l);l=re.sub(r'\*{2,}','*',l);l=re.sub(r'^(\*?[IVXL]+) ?[-–] ?(?=\(Rev)',r'\1 - ',l);l=re.sub(r'\s*["”]\s*\(NR\)\s*$','',l);l=re.sub(r'^(\*?)([a-z]) ?\)\s*',r'\1\2) ',l)
        if re.match(r'^\*[a-zà-ú](?!\))',l) and out and ult=='dentro':out[-1]+=' '+l;continue
        if re.match(r'^\*?(?:Inciso [IVXL]+|§ ?\d+[º°]?|Al[ií]nea .{1,4}) (?:acrescentad|acrescid|inclu[ií]d|com reda)[^()]{0,30}Emenda Constitucional n[^()]{0,40}$',l):l='('+l.lstrip('*')+')'
        if re.match(r'^\*?\(.*(?:\bADIN?\b|inconstitucion|liminar)',l) and not ROT.match(l):
            if ult=='dentro' and out:out[-1]=out[-1].rstrip()+' '+re.sub(r'^\*?\(\*?','(*' if 'xpress' in l and '*' in out[-1] else '(',l)
            else:fora.append((esc[0],l))
            continue
        if NT2.match(l) and not ROT.match(l):
            if ult=='dentro' and out:
                k=ROT.match(out[-1]);nt=('('+l.strip('*() .')+')') if '§§' in l else notas2(l)
                out[-1]=k[0].strip()+' '+nt if k and re.search('(?i)revogad',l) and not re.search('(?i)reda[cç]|acresc|restaur',l) else out[-1].rstrip()+' '+nt
            else:fora.append((esc[0],l))
            continue
        t=l.lstrip('* ');m=ROT.match(l)
        if CAB.match(t) or not m:
            if pula is not None and not CAB.match(t) and not t.isupper():fora.append((esc[0],t));ult='fora';continue
            pula=None;out.append(t);ult='dentro';continue
        if m[2]:nv,ro=0,m[3].replace('.','')+(m[4] or '')
        elif m[5] or m[8]:nv,ro=1,'§'+(m[6]+(m[7] or '') if m[5] else 'u')
        elif m[9]:nv,ro=2,m[9]+(m[10] or '')
        elif m[11]:nv,ro=3,m[11]
        else:nv,ro=4,m[12]
        if pula is not None and (nv<=pula or pula==0):pula=None   # caput antigo repetido não leva os parágrafos junto
        esc[nv]=ro;esc[nv+1:]=[None]*(4-nv);ch=tuple(esc)
        if pula is not None:fora.append((esc[0],t));ult='fora';continue
        if ch in V:pula=nv;fora.append((esc[0],t));ult='fora';continue
        t=re.sub(r'\((?:Revogad|Suprimid)[^()]*(?:\([^()]*\)[^()]*)*\)\.?',lambda k:notas2(k[0]),t)
        t=re.sub(r'^§ ?(\d+)[º°]?\.? ?(?=\S)',lambda k:'§ '+k[1]+('º' if int(k[1])<10 else '.')+' ',t);t=re.sub(r'^([IVXL]+(?:-[A-Z])?) ?[-–] ?(?=\S)',r'\1 - ',t)
        t=re.sub(r'^Art\. ?(\d+)[º°]\. ',lambda k:'Art. '+k[1]+('º ' if int(k[1])<10 else '. '),t)
        t=re.sub(r'\((?!Revog|Supr)(?:Caput|Inciso|Al[ií]nea|Art\.|§ ?\d|\d+º)[^()§]*Emendas? Constituciona[^()]*\)\.?$',lambda k:notas2(k[0]),t)
        V[ch]=t;out.append(t);ult='dentro'
    # a data de cada emenda vem do cabeçalho dela no próprio PDF
    out=[re.sub(r'(Emenda Constitucional nº )(\d+), de \d{1,2}/\d{1,2}/\d{4}',lambda k:k[1]+k[2]+', de '+DT.get(int(k[2]),k[0].split(', de ')[1]),x) for x in out]
    return out,fora
CORTO=[('entreoutras','entre outras'),('razãode ','razão de '),('empregospúblicos','empregos públicos'),('concederaposentadoria','conceder aposentadoria'),('PoderExecutivo','Poder Executivo'),
    ('com profissões regulamentadas; privativos de médico;','com profissões regulamentadas;'),   # sobra da redação antiga; ver a Emenda 24
    ('superior a cento e vinte dias. (Redação dada pela Emenda Constitucional nº 57','superior a cento e vinte dias. (Redação dada pela Emenda Constitucional nº 58')]   # o PDF cita a 57, mas foi a 58
def tocons(g,S,rel,dia,publica=True):
    """Constituição do Tocantins: PDF da Assembleia, consolidado, com o texto de cada emenda no fim: serve de prova"""
    import leis,sumulas as Z
    R=[];T='\n'.join(Z.paginas(g,TOC));L=T.split('\n');lim=lambda l:re.sub(r'\s+',' ',l).strip()
    a=[i for i,l in enumerate(L) if lim(l)=='TÍTULO I'][-1];b=next(i for i,l in enumerate(L) if i>a and re.match(r'\*?EMENDA CONSTITUCIONAL N',lim(l)));c=next(i for i in range(a,b) if re.match(r'(?i)^Ato das Disposi',lim(L[i])))
    pre=' '.join(lim(l) for l in T[T.index('A Assembleia Estadual Constituinte'):].split('promulga sua primeira Constituição.')[0].split('\n'))+' promulga sua primeira Constituição.'
    ultima=max(int(x) for x in re.findall(r'(?m)^\s*\*?EMENDA CONSTITUCIONAL N[º°.oO ]*\s*0?(\d+)',T))
    DT={int(n):f'{int(d):02d}/{MESES.index(m.lower())+1:02d}/{a4}' for n,d,m,a4 in re.findall(r'(?im)^\s*\*?EMENDA CONSTITUCIONAL N[º°.oO ]*\s*0?(\d+),? (?:de )?(\d{1,2}) DE ([A-ZÇ]+) (?:DE )?(\d{4})',T) if m.lower() in MESES}
    R.append(f'última emenda no PDF: {ultima}; datas {len(DT)}: {DT}');N=''
    for lid,sg,nome,x,y in(('tocons','Constituição do Tocantins','Constituição do Estado do Tocantins',a,c),('toadct','ADCT do Tocantins','Disposições Transitórias da Constituição do Tocantins',c,b)):
        if lid=='toadct':
            f=next((i for i in range(x,y) if 'Miracema do Tocantins, 5 de outubro' in lim(L[i])),y)
            R.append('  assinatura: '+' '.join(lim(l) for l in L[f-3:f+2]));y=f
        while re.match(r'(?i)^T[IÍ]TULO XVI',lim(L[y-1])):y-=1
        P=frases(re.sub(r'(?m)^(\s*\*?[a-z]) \) ?(?=\w)',r'\1) ','\n'.join(L[x:y])));BR=[] if lid=='tocons' else BR;BR+=P;V,F=monta(P,DT);V=[__import__('functools').reduce(lambda t,c:t.replace(*c),CORTO,l) for l in V];N+=sotexto(' '.join(V))
        open(f'robo/bruto/{lid}.txt','w').write('\n'.join(V));it,pr,q,av=leis.processa('\n'.join(V),nome=nome,lid=lid);pr=[z for z in pr if z!='sem assinatura no fim']
        if lid=='tocons' and it:it=[dict(n='preambulo',r='Preâmbulo',t=[pre])]+[z for z in it if z.get('n')!='preambulo']
        na=[z['n'] for z in it or [] if 'n' in z];nu={int(re.match(r'\d+',n)[0]) for n in na if n[:1].isdigit()};fal=sorted(set(range(1,max(nu or {0})+1))-nu)
        R.append(f'=== {"OK" if it and not pr and not fal else "REPROVADA"} {sg}: {len(na)} partes, até {max(nu or {0})}, faltam {fal}, {pr[:6]} {q[:30]} {av}')
        R+=[f'  fora {k}: {t[:170]}' for k,t in F]
        tx=' '.join(' '.join(z['t']) for z in it or []);R.append('  palavras: '+str(sorted({w for w in re.findall(r'[A-Za-zÀ-ú]+',tx) if len(w)>17 or re.search('[a-zà-ú][A-ZÀ-Ú]',w)})))
        R+=[f"  > {z['n']}: "+' | '.join(z['t'])[:2600] for z in it or [] if z.get('n') in(('9','15','24','35','41','56','114','116','117') if lid=='tocons' else ('3','19','20'))]
        R+=[f"  VER {z['n']}: {w[:140]}" for z in it or [] if 'n' in z and z['n']!='preambulo' for w in z['t'] if not ROT.match(w) or re.search(r'[a-zà-ú,] \*|\*$|§ ?\d+º? [a-z]{3}',w[4:]) and '*' in w]
        if publica and it and not pr and not fal:Z.grava(S,rel,lid,sg,nome,TOC,it,'Constituições estaduais','Tocantins' if lid=='tocons' else 'Tocantins, transitórias',dia,'norma',av)
    # prova: o texto que cada emenda mandou escrever tem de estar no corpo, salvo se outra emenda mudou depois
    E=re.split(r'(?m)^\s*\*?EMENDA CONSTITUCIONAL N[º°.oO ]*',"\n".join(L[b:]));R.append(f'=== prova: {len(E)-1} emendas')
    for e in E[1:]:
        n=int(re.match(r'\s*0*(\d+)',e)[1]);asp=0;art='';tot=ok=0;X=[]
        for l in frases(re.sub(r'\n\s*(?=["“”]?\s*(?:Art\.|§|[IVXL]+ ?[-–]|[a-z]\)|Par[aá]grafo))','\n\n',e)):
            t=l.strip(' *');q=re.match(r'^["“”\' ]*Art\. ?(\d+(?:-[A-Z])?)',t)
            if q and re.match(r'^["“”]',t):art=q[1]
            if t[:1] in '"“”':asp=1
            if asp and ROT.match(t.lstrip('"“” ')) and not re.search(r'\.{6}',t):
                k=sotexto(t.lstrip('"“” '));tot+=1
                if k and k in N:ok+=1
                else:X.append(f'   EC {n} art. {art}: {t[:150]}')
            if re.search(r'["”]\s*(?:\(NR\))?[.;]?$',t):asp=0
        R.append(f' EC {n}: {ok} de {tot} no corpo');R+=X
    A='';B=[]
    for l in BR:
        m=re.match(r'^\*?Art\. ?(\d+(?:-[A-Z])?)',l);A=m[1] if m else A
        if A in('15','16','24','33','41','56','57','81','81-A','116') or re.search(r'\*\*|ADI',l) or A in('19','35','40','44','48','125','26','3') and l[:1] in '*(':B.append(f'{A}| {l[:700]}')
    for e in E[1:]:
        if int(re.match(r'\s*0*(\d+)',e)[1]) in(31,56,57,58,61):B.append('EMENDA '+re.sub(r'\s+',' ',e)[:1800])
    open('robo/rel_tocons2.txt','w').write('\n'.join(B))
    import glob
    W=lambda f:re.findall(r'[A-Za-zÀ-ú]+',' '.join(' '.join(z.get('t') or []) for z in json.load(open(f))['itens']).lower());meus=['tocons','toadct','to3461','to2314','to4948','to1818','goce','goadct','go20756','go16901','go8033'];VO=set()
    for f in glob.glob('lei-*.json'):
        if f[4:-5] not in meus:VO|=set(W(f))
    for m in meus:
        try:R.append(f'  estranhas {m}: '+' '.join(sorted(set(w for w in W(f'lei-{m}.json') if w not in VO))))
        except Exception as x:R.append(f'{m} {x}')
    open('robo/rel_palavras.txt','w').write('\n'.join(x for x in R if 'estranhas' in x))
    open('robo/rel_tocons.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]
def stm(g,S,rel,dia):
    """texto conferido em duas fontes do STM: repositório oficial (dspace.stm.jus.br) e Regimento de 2023; 'c' = cancelada"""
    import sumulas as Z
    it=[]
    for l in open('robo/stm.txt'):
        m=re.match(r'(\d+)(c?)\|([^|]+)\|(.+)',l.strip())
        if m:it.append(dict(n=m[1],r='cancelada' if m[2] else '',t=[m[3]],nota='Publicação: '+m[4]+'.'))
    ok=[int(a['n']) for a in it]==list(range(1,19));rel.append(f'{"OK" if ok else "REPROVADA"}  Súmulas do STM: {len(it)}')
    if ok:Z.grava(S,rel,'sstm','Súmula STM','Súmulas do STM','https://dspace.stm.jus.br/handle/123456789/247',it,'Súmulas','Superior Tribunal Militar, 1 a 18','2026-12-27','sum')
# ---------- Goiás: site Legisla Goiás, da Casa Civil. O texto antigo vem riscado e as observações vêm em <nota> e <vide>
GO=[('goce','Constituição de Goiás','Constituição do Estado de Goiás',103152,'1989'),('go20756','Lei 20.756/2020 (GO)','Estatuto dos Servidores Públicos Civis de Goiás',100979,''),
    ('go16901','Lei 16.901/2010 (GO)','Lei Orgânica da Polícia Civil de Goiás',88625,''),('go8033','Lei 8.033/1975 (GO)','Estatuto dos Policiais Militares de Goiás',88165,'')]
JSGO=r"""()=>{const f=document.querySelector('.folha')||document.querySelector('.layout-antigo')||document.body;const VD=e=>e.tagName==='FONT'&&/^(#008000|green)$/i.test(e.getAttribute('color')||'')||/color: ?(green|#008000|rgb\(0, ?128, ?0\))/i.test(e.getAttribute('style')||'');const LT=e=>/^(S|DEL|STRIKE)$/.test(e.tagName)||/line-through/.test(e.style?.textDecoration||'')||/line-through/.test(e.style?.textDecorationLine||'');
const txt=(e,o)=>{let v='',s='';const n=[];const d=(x,r)=>{for(const c of x.childNodes){if(c.nodeType===3){if(r)s+=c.data.replace(/\s+/g,' ');else v+=c.data.replace(/\s+/g,' ')}else if(c.nodeType===1){const t=c.tagName;if(t==='BR'){if(r)s+='\n';else v+='\n';continue}if(t==='NOTA'||VD(c)){const z=c.textContent.replace(/\s+/g,' ').trim();if(z)n.push(z);continue}if(t==='VIDE'||t==='SCRIPT'||t==='STYLE')continue;if(t==='SUP'&&/^[oa]+$/.test(c.textContent.trim())){if(r)s+='º';else v+='º';continue}d(c,r||LT(c))}}};d(e,o);return{v:v.replace(/[ \u00a0]+/g,' ').trim(),s:s.replace(/[ \u00a0]+/g,' ').trim(),n}};
const R=[];const w=(e,r)=>{for(const c of e.children){const t=c.tagName,x=r||LT(c);if(t==='TABLE'&&c.querySelectorAll('p').length>12&&c.rows.length<=3){for(const l of c.rows)for(const k of l.cells)w(k,x);continue}if(t==='TABLE'){if(c.hasAttribute('data-v-d4c78952')||/Legislações Relacionadas/.test(c.textContent))continue;const Q=[...c.rows],L=Q.map(()=>[]);Q.forEach((l,i)=>{let j=0;for(const k of l.cells){while(L[i][j])j++;const q=txt(k,x),z=[q.v.replace(/\n/g,' ').trim(),q.s?1:0];for(let a=0;a<Math.min(k.rowSpan||1,Q.length-i);a++)for(let m=0;m<Math.min(k.colSpan||1,30);m++)L[i+a][j+m]=a||m?['',0]:z;j+=k.colSpan||1}});for(const l of L)for(let j=0;j<l.length;j++)l[j]=l[j]||['',0];R.push({tab:L,sn:/^SCRIPT/.test(t)});continue}
if(/^(P|H[1-6]|CENTER|LI)$/.test(t)&&!c.querySelector('table,p')){const q=txt(c,x);if(q.v||q.s||q.n.length)R.push(q);continue}if(t==='NOTA'){R.push({v:'',s:'',n:[c.textContent.replace(/\s+/g,' ').trim()]});continue}if(/^(VIDE|SCRIPT|STYLE)$/.test(t))continue;
if([...c.children].some(k=>/^(P|DIV|TABLE|CENTER|H[1-6]|UL|OL|FONT|SPAN|NOTA)$/.test(k.tagName))&&c.querySelector('p,table,div'))w(c,x);else{const q=txt(c,x);if(q.v||q.s||q.n.length)R.push(q)}}};w(f,false);return R}"""
NGO=re.compile(r'(?i)(Revogad|Reda[cç][aã]o dada|Reda[cç][aã]o conferida|Acrescid|Acrescentad|Inclu[ií]d|Constitu[ií]d|Renumerad|Transformad|Suprimid|Vetad|Promulgad|Nova reda[cç][aã]o)[ao]?s?[^()]*?(?:pel[ao]|por|d[ao])\s+(?:art[^,]{0,20},?\s*d[ao]\s+)?((?:Emenda Constitucional|Lei Complementar|Lei Delegada|Lei|Decreto|Medida Provis[oó]ria)[^,.]{0,30}?\d[\d.]*(?:, de \d{1,2}º?-\s?\d{1,2}-\s?\d{4})?)')
def ngo(n):
    """observação do site em forma curta; decisões que suspendem ou anulam o dispositivo ficam inteiras"""
    n=re.sub(r'^[-–\s]+','',n)
    if re.search(r'(?i)inconstitucional|suspens[ao]|\bADI\b|\bADIN\b',n):return '('+n.rstrip('. ')[:420]+')'
    m=NGO.search(n)
    if not m:return ''
    k=m[1].lower();v='Revogado' if k[:3]=='rev' else 'Redação dada' if 'reda' in k else 'Incluído' if k[:5] in('acres','inclu') else 'Renumerado' if k[:4] in('renu','cons','tran') else 'Vetado' if k[:3]=='vet' else 'Promulgado' if k[:3]=='pro' else 'Suprimido'
    return f'({v} pela {re.sub(chr(45)+chr(32),chr(45),m[2]).strip()})'.replace('pela Decreto','pelo Decreto')
def rotulo(l,esc):
    m=ROT.match(l.lstrip('“" '))
    if not m:return None,None,None
    if m[2]:nv,ro=0,m[3].replace('.','')+(m[4] or '')
    elif m[5] or m[8]:nv,ro=1,'§'+(m[6]+(m[7] or '') if m[5] else 'u')
    elif m[9]:nv,ro=2,m[9]+(m[10] or '')
    elif m[11]:nv,ro=3,m[11]
    else:nv,ro=4,m[12]
    return nv,ro,m[0].strip()
MESES='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
def dtn(x):
    m=re.search(r'(\d{1,2})[ºo°]?\s*-\s*(\d{1,2})\s*-\s*(\d{4})',x)
    return int(m[3])*10000+int(m[2])*100+int(m[1]) if m else 0
FV=[]   # linhas sem risco na página que ficaram fora do site
def le_goias(B):
    """blocos da página -> linhas vigentes. A página às vezes esquece de riscar a redação antiga: entre as versões do mesmo
    dispositivo vale a de data mais nova nas observações; devolve também os casos sem explicação"""
    I=[];esc=[None]*5;sec=['']
    def cam(t):
        if re.match(r'(?i)^ATO DAS DISPOSI',t):sec[0]='adct ';esc[:]=[None]*5
        nv,ro,lb=rotulo(t,esc)
        if nv is None:return None,''
        esc[nv]=sec[0]+ro if nv==0 else ro
        for z in range(nv+1,5):esc[z]=None
        return tuple(esc),lb
    for b in B:
        if 'tab' in b:
            R=b['tab']
            if not any(c[0] for r in R for c in r):continue
            if len(R)==1 and len([c for c in R[0] if c[0]])==1:I.append(dict(x=next(c[0] for c in R[0] if c[0]),c=None,viva=1,N=[]));continue
            for r in R:
                if any(c[0] for c in r):I.append(dict(x='¦'+'¦'.join(c[0].replace('¦','/') or ' ' for c in r)+'¦',c=None,viva=1,N=[]))
            continue
        # observação escrita como texto comum (páginas antigas)
        nt=[x.strip() for x in b['v'].split('\n') if re.match(r'^\s*[-–]\s*(Acresc|Reda[cç]|Revog|Inclu[ií]|Vide\b|Declarad|Promulg|Suprimid|Constitu[ií]d|Renumerad|Nova reda)',x)]
        if nt:b=dict(b,n=b['n']+nt,v='\n'.join(x for x in b['v'].split('\n') if x.strip() not in nt))
        # inciso novo sem travessão, às vezes colado no fim da linha anterior ("; VI regime jurídico")
        vv=re.sub(r'(?<=[:;]) (?=[IVXL]+ (?!d[aeo]s? |e |deste|desta|ou )[a-zà-ú])','\n',b['v']);vv=re.sub(r'(?<=:) (?=I de [a-zà-ú])','\n',vv);vv=re.sub(r'(?m)^([IVXL]+) (?=[a-zà-ú])',r'\1 - ',vv);vv=re.sub(r'(?m)^[ºª.\s]+$','',vv)
        b=dict(b,v=vv)
        N=[x for x in map(ngo,b['n']) if x];v=[x.strip() for x in b['v'].split('\n') if re.search(r'\w',x)];s=[x.strip() for x in b['s'].split('\n') if re.search(r'\w',x)]
        v=[y for x in v if not re.match(r'^(Ficha T[eé]cnica$|<strong>We|[-–]\s*(?:Vide\b|Identificad|(?:Lei|Decreto) n[º°.]))',x) for y in [ngo(x) if re.match(r'^[-–]\s*(Acresc|Reda|Revog|Inclu)',x) else x] if y]
        if len(v)==1 and s:
            m=ROT.match(v[0])
            if m and not re.search(r'\w',v[0][m.end():]):s=[v[0]+' '+s[0]]+s[1:];v=[]
        rev=[x for x in b['n'] if re.search(r'(?i)revogad|suprimid',x)];dv=max([dtn(x) for x in b['n'] if not re.search(r'(?i)revogad|suprimid',x) and re.search(r'(?i)reda[cç][aã]o (dada|conf)|acresc|inclu|constitu|renumer|nova reda',x)] or [0]);dr=max([dtn(x) or 1 for x in rev] or [0])
        if not v and not s:
            if N and I and I[-1]['viva'] and I[-1]['x'][:1]!='¦':I[-1]['N']+=[y for y in N if y not in I[-1]['N']]
            continue
        L=v or s
        for k,x in enumerate(L):
            c,lb=cam(x);I.append(dict(x=x,c=c,lb=lb,viva=bool(v),N=N if k==len(L)-1 else [],dv=dv,dr=dr,rv=next((y for y in N if y.startswith('(Revogad')),'(Revogado)' if any(re.search('(?i)revogad',y) for y in b['n']) else ''),inc=next((y for y in N if 'inconstit' in y.lower()),'')))
    G={}
    for k,a in enumerate(I):
        if a['c']:G.setdefault(a['c'],[]).append(k)
    ok={};susp=[];mortos=set()
    for c,K in G.items():
        vv=[k for k in K if I[k]['viva']];dr=max(I[k]['dr'] for k in K);w=max(vv,key=lambda k:(I[k]['dv'],-k)) if vv else None
        # revogado depois da última redação viva
        if dr and (w is None or I[w]['dr'] or I[w]['dv']<dr and dr>1 and (I[w]['dv'] or len(K)>1)):
            r=next((k for k in K if I[k]['rv'] and I[k]['dr']==dr),None);mortos.add(c)
            if r is not None:ok[r]=f"{I[r]['lb']} {I[r]['rv']}"
            continue
        if w is None:
            r=next((k for k in K if I[k]['inc']),None)
            if r is not None:ok[r]=f"{I[r]['lb']} {I[r]['inc']}";continue
            if c[1]=='§u' and any(g[:1]==c[:1] and g[1]=='§1' and any(I[k]['viva'] for k in G[g]) for g in G):continue   # virou § 1º
            if c[1]=='§1' and any(g[:1]==c[:1] and g[1]=='§u' and any(I[k]['viva'] for k in G[g]) for g in G):continue   # virou parágrafo único
            susp.append((c,I[K[0]]['x'][:140]));ok[K[0]]=f"{I[K[0]]['lb']} (sem texto em vigor: riscado na página oficial do Estado)";continue
        novas=[k for k in K if not I[k]['viva'] and I[k]['dv']>I[w]['dv']]
        if novas:susp.append((c,'riscada mais nova que a viva: '+I[novas[0]]['x'][:100]+' || '+I[w]['x'][:60]))
        if len(vv)>1 and sum(I[k]['dv']==I[w]['dv'] for k in vv)>1:susp.append((c,'duas vivas da mesma data: '+' || '.join(I[k]['x'][:70] for k in vv)))
        ok[w]=None
    artm={c[0] for c in mortos if not any(c[1:])};o=[]
    FV[:]=[('.'.join(str(z) for z in a['c'] if z),a['x'][:120],a['dv'],a['dr']) for k,a in enumerate(I) if a['c'] and a['viva'] and re.search(r'\w{3}',a['x'][len(a['lb']):]) and (ok.get(k,1) or a['c'][0] in artm and any(a['c'][1:]))]
    for k,a in enumerate(I):
        if not a['c']:
            if a['viva']:o.append(a['x']+(' '+' '.join(dict.fromkeys(a['N'])) if a['N'] else ''))
            continue
        if k not in ok or a['c'][0] in artm and any(a['c'][1:]):continue
        o.append(ok[k] if ok[k] else a['x']+(' '+' '.join(dict.fromkeys(n for n in a['N'] if not n.startswith('(Revogad'))) if a['N'] else ''))
    return o,[s for s in susp if s[0][0] not in artm]
GOCONF={'go20756','go16901','goce','goadct','go8033'}   # já conferidas; as outras só entram depois da conferência
def goias(g,S,rel,dia,publica=True):
    import leis,sumulas as Z
    R=[]
    for lid,sg,nome,cod,rot in GO:
        try:
            u=f'https://legisla.casacivil.go.gov.br/pesquisa_legislacao/{cod}';g.goto(u,wait_until='domcontentloaded');n=0
            for _ in range(20):
                g.wait_for_timeout(1500);k=g.evaluate("document.querySelectorAll('.folha p,.layout-antigo p').length")
                if k>20 and k==n:break
                n=k
            B=g.evaluate(JSGO);B=[dict(b,v=re.sub(r'^Art\. 11º(?= O Governador)','Art. 1º',re.sub(r'; (?=VI cria[cç][aã]o, incorpora)',';\n',b['v']))) if 'v' in b else b for b in B];V,susp=le_goias(B);R.append(f'### {lid}');R+=[f'  VIVA FORA {f}' for f in FV][:60];json.dump(B,open(f'robo/bruto/{lid}.json','w'),ensure_ascii=False)
            i=next((i for i,l in enumerate(V) if re.match(r'^Art\. ?1[ºo°.]',l)),0)
            partes=[(lid,sg,nome,V,rot)]
            if len(B)<30:R.append('HTML '+g.evaluate("(document.querySelector('.folha')||document.body).outerHTML.replace(/\\s+/g,' ')")[:5000])
            R+=[f"  ? {'.'.join(str(z) for z in c if z)}: {x[:110]}" for c,x in susp]
            if lid=='goce':
                k=next((j for j in range(i+50,len(V)) if re.match(r'(?i)^ATO DAS DISPOSI[CÇ][OÕ]ES CONSTITUCIONAIS TRANSIT',V[j])),None);R.append(f'ADCT na linha {k} de {len(V)}: {V[k-2:k+3] if k else None}')
                if k:V[k+1]=re.sub(r'^Art\. 11º O Governador','Art. 1º O Governador',V[k+1])
                if k:partes=[(lid,sg,nome,V[:k],rot),('goadct','ADCT de Goiás','Disposições Transitórias da Constituição de Goiás',V[k:],rot)]
            for lid,sg,nome,W,rot in partes:
                from consts import descola0
                W=[descola0(x) for x in W];T='\n'.join(W);open(f'robo/bruto/{lid}.txt','w').write(T);it,pr,q,av=leis.processa(T,nome=nome,lid=lid);pr=[x for x in pr if not(lid=='goce' and x=='sem assinatura no fim')];na=[a['n'] for a in it or [] if 'n' in a];nu={int(re.match(r'\d+',n)[0]) for n in na if n[:1].isdigit()};fal=sorted(set(range(1,max(nu or {0})+1))-nu)
                if lid=='go8033':R+=[f"  8033 v={b['v'][:120]!r} s={b['s'][:120]!r} {[n[:110] for n in b['n']]}" for b in B if 'v' in b and re.search(r'Art\.? ?(6|99|100)\b|^.{0,3}(6|99|100)[º. ]',b['v']+' '+b['s'])]
                R.append(f'=== {"OK" if it and not pr and not fal else "REPROVADA"} {sg}: {len(na)} partes, vai até {max(nu or {0})}, faltam {fal[:20]}, {pr[:6]} {q[:10]} {av}; riscado sem substituto: {len(susp)}')
                R+=[f"  > {a['n']} [{a['r']}] "+' | '.join(a['t'])[:1500] for a in it or [] if a.get('n') in {'goce':('59','61','65','69'),'goadct':('45',),'go8033':('3','6','11','40','41','47','48','49','90','139')}.get(lid,())]
                R+=[f"  VER {a['n']}: {x[:130]}" for a in it or [] if 'n' in a and a['n']!='anexo' for x in a['t'] if re.search(r'[:;] [IVXL]+ (?!d[aeo]s? |e |ou )[a-zà-ú]|^[ºª]',x) or not ROT.match(x) and len(x)<400 and lid!='go20756']
                R.append('  fim: '+' / '.join(x[:80] for x in W[-6:]))
                if publica and lid in GOCONF and it and not pr and not fal:Z.grava(S,rel,lid,sg,nome,u,it,'Constituições estaduais' if lid in('goce','goadct') else 'Leis de Goiás',{'goce':'Goiás','goadct':'Goiás, transitórias'}.get(lid) or rot or sg.replace(' (GO)',''),dia,'norma',av)
        except Exception:
            import traceback;R.append(f'{lid}: '+traceback.format_exc()[-700:])
    open('robo/rel_goias.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]
def simples(g,S,rel,dia,publica=True):
    """anexos do Simples Nacional: os da LC 155/2016 valem até 31/12/2026 e os da LC 214/2025 (arts. 519, 520 e 544, III) a partir de 1º/1/2027"""
    import leis
    def pega(u,ini,fim):
        g.goto(u,wait_until='domcontentloaded');t=re.sub(r'⟦[^⟧]*⟧','',g.evaluate(leis.JS)).replace('\xa0',' ');a=re.search(ini,t).start();z=re.search(fim,t[a:]);L=[]
        for l in t[a:a+z.start() if z else len(t)].split('\n'):
            l=re.sub(r'\s+',' ',l).strip();l=re.sub(r'\s*(Produção de efeitos?\s*)+$','',l)
            if not re.search(r'\w',l) or re.match(r'(?i)^(Este texto não|\(?Vigência\)?$)',l):continue
            l=re.sub(r'(?<=\d)a(?= [Ff]aixa)','ª',l);l=re.sub(r'(?<=§ \d)o(?=-[A-Z]\b)','º',l).replace('COMPLEMENTAR No ','COMPLEMENTAR Nº ').replace('comalíquota','com alíquota')
            if l[0]=='¦' and len(l)>100 and not l.strip('¦').count('¦'):l=l.strip('¦')
            L.append(l if l[0]=='¦' or re.search(r'[.;:]$',l) or len(l)>150 else '#'+l)
        o=[];i=0
        while i<len(L):   # tira as colunas que ficam vazias na tabela inteira
            j=i
            while L[i][0]=='¦' and j<len(L) and L[j][0]=='¦' and L[j].count('¦')==L[i].count('¦'):j+=1
            if j==i:o.append(L[i]);i+=1;continue
            C=[x[1:-1].split('¦') for x in L[i:j]];c=[k for k in range(len(C[0])) if any(x[k].strip() for x in C)];o+=['¦'+'¦'.join(x[k].strip() or ' ' for k in c)+'¦' for x in C];i=j
        return o
    A=pega('https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp155.htm',r'(?m)^\W*ANEXO I DA LEI COMPLEMENTAR',r'(?m)^\W*Presidência da República');B=pega('https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm',r'(?m)^\W*ANEXO XVIII\b',r'(?m)^\W*(ANEXO XXIV\b|\*\s*$|Este texto não|Presidência da República)')
    T=['#ANEXOS EM VIGOR ATÉ 31 DE DEZEMBRO DE 2026','Redação dada pela Lei Complementar nº 155, de 2016.']+A+['#ANEXOS EM VIGOR A PARTIR DE 1º DE JANEIRO DE 2027','Redação dada pelos arts. 519 e 520 da Lei Complementar nº 214, de 2025 (Anexos XVIII a XXIII daquela lei), com efeitos a partir de 1º de janeiro de 2027, conforme o art. 544, III.']+B
    na=[len([l for l in X if re.match(r'^#?\W*ANEXO\b',l)]) for X in(A,B)];tb=[sum(l[0]=='¦' for l in X) for X in(A,B)];ok=na[0]==5 and na[1]>=12 and tb[0]>=60 and tb[1]>200
    rel.append(f'{"OK" if ok else "REPROVADA"}  Anexos da LC 123: anexos {na}, linhas de tabela {tb}');open('robo/rel_simples.txt','w').write(rel[-1]+'\n'+'\n'.join(T))
    if ok and publica:
        J=json.load(open('lei-lc123.json'));J['itens']=[a for a in J['itens'] if a.get('n')!='anexo']+[dict(n='anexo',r='Anexos',t=T)];json.dump(J,open('lei-lc123.json','w'),ensure_ascii=False,separators=(',',':'))
        for f in S['leis']:
            if f['id']=='lc123':
                if 'anexo' not in f['sx']:f['sx'].append('anexo')
                for k,v in list(f.items()):
                    if isinstance(v,str) and 'anexos desta norma ainda não' in v:f[k]=v.replace('Os anexos desta norma ainda não estão aqui.','').strip()
                if not f.get('aviso',1):del f['aviso']
