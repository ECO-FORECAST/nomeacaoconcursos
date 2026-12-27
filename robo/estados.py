"""Leis estaduais, lidas no PDF da Assembleia Legislativa. O PDF traz a redação nova com asterisco e, logo abaixo, a antiga: aqui fica só a nova."""
import re,os,json,time
ROT=re.compile(r'^(\*)?\s*(?:(Art)\.?\s*(\d[\d.]*)\s*[ºo°]?\s*(-[A-Z]+)?(?=[\s.º°–-])|(§)\s*(\d+)\s*[ºo°]?(-[A-Z])?|(Par[aá]grafo [uú]nico)|([IVXL]+)(-[A-Z])?\s*[-–.](?=\s)|([a-z]{1,2})\)|(\d{1,2})[.)]\s)')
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
EMCONF={'to1818'}   # lida, mas ainda sem conferência artigo por artigo: não publica
def tocantins(g,S,rel,dia,publica=True):
    import leis,sumulas as Z
    R=[]
    for lid,sg,nome,u,mx in TO:
        try:
            T='\n\x0c\n'.join(Z.paginas(g,u))
            # a Assembleia deixou cair o 'd)' na redação nova do art. 6º, II; conferido na Lei 2.808/2013
            if lid=='to2314':T=re.sub(r'(\*c\) o Conselho Superior da Polícia Civil atribuir merecimento;\s*\n)\s*(possuir curso)',r'\1*d) \2',T)
            P=frases(T);V,F=vigente(P);k=next((i for i,l in enumerate(V) if re.match(r'^[*“"]?ANEXO\b',l) and i>5 and any(ASS.search(x) for x in V[max(0,i-9):i])),len(V));V=V[:k]+anexos(V[k:],R)
            open(f'robo/bruto/{lid}.txt','w').write('\n'.join(V));it,pr,q,av=leis.processa('\n'.join(V),nome=nome,lid=lid);na=[a['n'] for a in it or [] if 'n' in a]
            brutos={x.replace('.','') for x in re.findall(r'(?m)^ *\*?Art\. ?(\d[\d.]*)',T)};fal=sorted({int(x) for x in brutos if x}-{int(n) for n in na if n.isdigit()})
            R.append(f'=== {"OK" if it and not pr and not fal else "REPROVADA"} {sg}: {len(na)} partes, último art. {[n for n in na if n[0].isdigit()][-1:]}, no PDF e não na lei {fal[:20]}, {pr[:6]} {q[:8]} {av}; tirei {len(F)} trechos de redação antiga')
            R+=[f'  fora art. {a}: {t[:150]}' for a,t in F[:60]]
            R+=['  nota: '+x[-210:] for x in V if re.search(r'\((Redação dada|Incluído|Revogado|Extinto|Renumerado)',x)][:25]
            for a in it or []:
                if a.get('n') in {'to3461':('2','76','258','anexo'),'to1818':('104',)}.get(lid,('1','2','3','4','5','6','7','8','anexo')):R.append(f"  > {a['n']} [{a['r']}] "+' | '.join(a['t'])[:2300 if a['n']!='anexo' else 3500])
            for q0 in {'to3461':('dar- ?\n? ?se-á de ofício','XV ?[-–]'),'to2314':('atribuir merecimento','(?m)^ *[*]?ANEXO')}.get(lid,()):
                for m in list(re.finditer(q0,T))[:2 if 'ANEXO' not in q0 else 1]:R.append('  CRU '+repr(T[max(0,m.start()-500):m.start()+(700 if 'ANEXO' not in q0 else 9000)]))
            if lid in EMCONF:
                X=[]
                for n in('14','16','18','20','29','49','50','95','117','157','165'):
                    k=re.search(r'(?m)^ *\*? *Art\. ?'+n+r'\b',T);f=max((x.end() for x in re.finditer(r'(?m)^ *\*? *Art\. ?'+n+r'\b',T)),default=0);z=re.search(r'(?m)^ *\*? *Art\. ?'+str(int(n)+1)+r'\b',T[f:])
                    X.append(f'##### {n} CRU\n'+T[k.start():f+(z.start() if z else 3000)] if k else n+'?');X+=['##### '+n+' SITE\n'+'\n'.join(a['t']) for a in it or [] if a.get('n')==n]
                open(f'robo/rel_{lid}.txt','w').write('\n'.join(X))
            if publica and lid not in EMCONF and it and not pr and not fal:Z.grava(S,rel,lid,sg,nome,u,it,'Leis do Tocantins',sg.replace(' (TO)',''),dia,'norma',av)
        except Exception:
            import traceback;R.append(f'{lid}: '+traceback.format_exc()[-700:])
    open('robo/rel_estados.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]
def stm(g,S,rel,dia):
    """texto conferido em duas fontes do STM: repositório oficial (dspace.stm.jus.br) e Regimento de 2023; 'c' = cancelada"""
    import sumulas as Z
    it=[]
    for l in open('robo/stm.txt'):
        m=re.match(r'(\d+)(c?)\|([^|]+)\|(.+)',l.strip())
        if m:it.append(dict(n=m[1],r='cancelada' if m[2] else '',t=[m[3]],nota='Publicação: '+m[4]+'.'))
    ok=[int(a['n']) for a in it]==list(range(1,19));rel.append(f'{"OK" if ok else "REPROVADA"}  Súmulas do STM: {len(it)}')
    if ok:Z.grava(S,rel,'sstm','Súmula STM','Súmulas do STM','https://dspace.stm.jus.br/handle/123456789/247',it,'Súmulas','Superior Tribunal Militar, 1 a 18','2026-12-27','sum')
def sonda(g,S,rel,dia):
    import sumulas as Z
    try:open('robo/rel_a.txt','w').write('\n'.join(Z.paginas(g,'https://www.al.to.leg.br/arquivo/35250')))
    except Exception as e:open('robo/rel_a.txt','w').write(repr(e))
    R=[]
    for u in('https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm','https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/L13712.htm','https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12382.htm'):
        try:
            g.goto(u,wait_until='domcontentloaded');t=g.evaluate("document.body.innerText");i=max([m.start() for m in re.finditer('Bras[ií]lia, ',t)] or [0]);j=t.find('ANEXO',i);R.append(f'##### {u} {len(t)} letras, assinatura {i}, anexo {j}, tabelas {g.evaluate("document.querySelectorAll(`table`).length")}\n'+(t[i:i+26000] if 'lcp123' in u else t[-7000:]))
        except Exception as e:R.append(u+repr(e))
    open('robo/rel_b.txt','w').write('\n'.join(R));R=[]
    for n in(88625,103152):
        try:
            g.goto(f'https://legisla.casacivil.go.gov.br/pesquisa_legislacao/{n}',wait_until='domcontentloaded');g.wait_for_timeout(9000)
            R.append(f'##### {n}\n'+g.evaluate("""()=>{const P=[...document.querySelectorAll('p')],H=e=>e.outerHTML.replace(/\\s+/g,' ').slice(0,900);const k=P.findIndex(p=>/^\\s*Art\\. ?1/.test(p.textContent));const q=P[k].parentElement;
 const d=P.filter(p=>p.querySelector('del,s,strike')||/line-through/.test(p.innerHTML));return 'pai '+q.tagName+'.'+q.className+' avo '+q.parentElement.tagName+'.'+q.parentElement.className+' p='+P.length+' riscados='+d.length+'\\n'+[...P.slice(k,k+4),...d.slice(0,12),...P.slice(-6)].map(H).join('\\n')+'\\nTABELAS '+document.querySelectorAll('table').length+'\\n'+[...document.querySelectorAll('table')].slice(0,1).map(H).join('\\n')}"""))
        except Exception as e:R.append(f'{n} {e!r}'[:300])
    open('robo/rel_c.txt','w').write('\n'.join(R));rel.append('sonda')
