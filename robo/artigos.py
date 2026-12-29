"""Liga cada questão aos artigos de lei de que ela trata. Três fontes, da mais certa para a menos:
1. a base legal do nosso comentário; 2. o artigo ou a súmula citados pelo número na própria questão;
3. um trecho longo da questão igual ao texto de um artigo só. Na dúvida, não liga.
Saída: questoes/artigos.json {"p":[provas],"a":{"cf-37":[prova,n,prova,n...]}}, sem repetir a mesma questão."""
import json,glob,re,os,unicodedata,random,collections
sem=lambda s:unicodedata.normalize('NFD',s.replace('º','').replace('ª','').replace('°','').lower()).encode('ascii','ignore').decode()
R=[];diz=lambda *a:(print(*a,flush=True),R.append(' '.join(map(str,a))))
G=7;PARA=set('a o e as os de do da dos das em no na nos nas por pelo pela pelos pelas para com sem sob ao aos ou que se ser sera serao sao foi um uma seu sua seus suas quando como nao lei art inciso paragrafo caput mediante entre qualquer outro outros outra outras este esta esse essa'.split())
def carrega():
    S=json.load(open('leis.json'));L={l['id']:l for l in S['leis']};N={};EST=set();ANO={}
    for g in S['grupos']:
        for i in g['itens']:
            if len(i)<4 or not i[3] or i[3] not in L:continue
            est=bool(re.search(r'estad|goi[aá]s|tocantins',g['nome'],re.I)) or bool(re.match(r'Constitui[çc][ãa]o d[oae] (?!Federal)',i[0]));est and EST.add(i[3])
            for x in(i[1],i[0]):
                m=re.search(r'(\d[\d.]*)/(\d{4})',str(x))
                if m:
                    t=sem(str(x));t='ec' if t.startswith('emenda') else 'mp' if t.startswith('medida') else 'lc' if 'lei complementar' in t or t.startswith('lc') else 'dl' if 'decreto-lei' in t else 'd' if t.startswith('decreto') else 'l'
                    ANO.setdefault(i[3],int(m[2]))
                    if not est:N.setdefault((t,m[1].replace('.','')),[]).append((i[3],int(m[2])))
                    break
            if est and sem(i[0]).startswith('constituicao d'):N['ce',re.sub(r'^constituicao d[oea]s? (?:estado d[oea]s? )?','',sem(i[0]))]=i[3]
    ANO['cf']=1988
    T={}
    for i in L:
        f=f'lei-{i}.json'
        if os.path.exists(f):
            for a in json.load(open(f))['itens']:
                if a.get('n'):
                    t=a.get('t') or [];t=' '.join(t) if isinstance(t,list) else str(t)
                    T.setdefault(f"{i}-{a['n']}".lower(),(i,re.sub(r'\([^()]*(?:Reda|Inclu|Vide|Vig|Revog|Regul|Renum|Acresc|Promul)[^()]*\)','',t)))
    return L,N,EST,ANO,T
NOMES=[('cppm',r'codigo de processo penal militar|\bcppm\b'),('cpm',r'codigo penal militar|\bcpm\b'),('cpp',r'codigo de processo penal(?! militar)|\bcpp\b'),('cp',r'codigo penal(?! militar)|\bcp\b'),
('cpc',r'(?:novo )?codigo de processo civil|\bn?cpc\b'),('cc',r'codigo civil|\bcc\b(?!/)'),('clt',r'consolidacao das leis do trabalho|\bclt\b'),('ctn',r'codigo tributario nacional|\bctn\b'),('cdc',r'codigo de (?:defesa|protecao e defesa) do consumidor|\bcdc\b'),
('ctb',r'codigo de transito brasileiro|\bctb\b'),('ce',r'codigo eleitoral'),('cfl',r'codigo florestal'),('adct',r'\badct\b|ato das disposicoes constitucionais transitorias'),
('cf',r'constituicao (?:da republica )?federal|constituicao da republica|\bcf\b(?:/88)?|\bcrfb\b(?:/88)?|\bcf/88\b|(?:texto|carta) (?:constitucional|magna)|constituicao de 1988')]
POP={'8069':r'\beca\b|estatuto da crianca','7210':r'\blep\b|lei de execucao penal','8429':r'lei de improbidade','11343':r'lei (?:de |anti)drogas','11340':r'maria da penha','4657':r'\blindb\b|lei de introducao as normas do direito','14133':r'nova lei de licitacoes','10826':r'estatuto do desarmamento','8906':r'estatuto da (?:oab|advocacia)|\beoab\b','13869':r'lei de abuso de autoridade','8072':r'lei (?:de|dos) crimes hediondos','7347':r'lei da acao civil publica','13709':r'\blgpd\b|lei geral de protecao de dados','12527':r'lei de acesso a informacao','13146':r'estatuto da pessoa com deficiencia','10741':r'estatuto d[ao] (?:pessoa )?idos[ao]','6404':r'lei das (?:sociedades anonimas|s\.? ?a)','11101':r'lei de (?:falencias?|recuperacao)','6830':r'lei de execuc(?:ao|oes) fisca'}
NUM=re.compile(r'\b(leis?(?: federal| ordinaria)?|lei complementar(?: federal)?|lc|decreto-lei|decreto|dl)\s*(?:federal\s*)?(?:n\s*\.?\s*o?\.?\s*)?(\d{1,3}(?:\.\d{3})+|\d{2,5})(?:\s*/\s*(\d{4}|\d{2})\b)?')
def citadas(t,N,EST,ano):
    """Leis citadas no texto: lista de (início, fim, id)."""
    C=[]
    for m in NUM.finditer(t):
        if re.search(r'estadual|municipal|distrital',t[max(0,m.start()-4):m.end()+22]):continue
        k=m[1];k='lc' if 'complementar' in k or k=='lc' else 'dl' if k in('decreto-lei','dl') else 'd' if k=='decreto' else 'l'
        c=[i for i,a in N.get((k,m[2].replace('.','')),[]) if not m[3] or str(a).endswith(m[3])]
        if len(set(c))==1:C.append((m.start(),m.end(),c[0]))
    for i,x in NOMES:
        for m in re.finditer(x,t):
            if i=='cpc' and ano<2016 or i=='cfl' and ano<2013:continue
            C.append((m.start(),m.end(),i))
    for n,x in POP.items():
        c=N.get(('l',n)) or N.get(('dl',n)) 
        if c:C+=[(m.start(),m.end(),c[0][0]) for m in re.finditer(x,t)]
    for m in re.finditer(r'constituicao (?:estadual )?d[oea]s? (?:estado d[oea]s? )?([a-z ]{4,22})',t):
        for (k,u),i in ((k,v) for k,v in N.items() if k[0]=='ce'):
            if m[1].startswith(u) and not (u=='mato grosso' and m[1].startswith('mato grosso do sul')) and not(u=='para' and not re.match(r'para(?:\b(?!iba|na))',m[1])):C.append((m.start(),m.start(1)+len(u),i))
    return sorted(C)
ART=r'(\d{1,2}\.\d{3}|\d{1,4})\.?(?:\s*o\b)?(?:\s*-\s*([a-z])\b)?'
MEIO=re.compile(r'[\s,;.()"\'/]*(?:(?:caput|incisos?|inc|alineas?|paragrafos?|par|unico|primeiro|segundo|terceiro|todos?|ambos|combinado|c/c|§+|[ivxlcdm]+(?:-[a-z])?|\d+\s*o?|[a-z]|e|a|ate|d[aoe]s?|n[ao]|cabeca|parte final)\b[\s,;.()"\'/]*|§+\s*)*$')
def pelonum(t,C,T):
    """Artigos citados pelo número junto da lei. Sem lei ao lado, só vale se a questão inteira citar uma lei só."""
    S=set();ids={c[2] for c in C}
    for m in re.finditer(r'\b(arts?|artigos?)\b\s*\.?\s*'+ART,t):
        ns=[(m[2],m[3])];p=m.end()
        if m[1] in('arts','artigos'):
            while True:
                x=re.match(r'\s*(?:,|e)\s*'+ART,t[p:])
                if not x:break
                ns.append((x[1],x[2]));p+=x.end()
        i=next((c[2] for c in C if 0<=c[0]-p<=120 and MEIO.match(t[p:c[0]])),None)
        if not i:i=next((c[2] for c in reversed(C) if 0<=m.start()-c[1]<=30 and re.fullmatch(r'[\s,;:(]*(?:em seus?|n?os?|no|nos|,)*[\s,;:(]*',t[c[1]:m.start()])),None)
        if not i and len(ids)==1 and not re.match(r'[^.;]{0,90}\b(?:lei|codigo|decreto|constituicao|estatuto|regimento|resolucao|convencao)\b',t[p:]):i=next(iter(ids))
        if i:
            for n,l in ns:
                k=f"{i}-{n.replace('.','')}"+(f'-{l}' if l else '');k in T and S.add(k)
    for m in re.finditer(r'sumulas? (vinculantes?)?\s*(?:n\s*\.?\s*o?\.?\s*)?(\d{1,3})\b(?:\s*(?:,\s*)?(?:d[oa]|/)?\s*(stf|stj|supremo|superior tribunal de justica))?',t):
        k=f"sv-{m[2]}" if m[1] else {'st':'sstf','su':'sstf'}.get('') if not m[3] else (f"sstf-{m[2]}" if m[3] in('stf','supremo') else f"sstj-{m[2]}")
        if k and k in T:S.add(k)
    return S
# palavras que aparecem em todo canto da lei: sozinhas não provam nada
GER=set('uniao estados estado distrito federal federais municipios municipio municipal estadual tribunal tribunais justica publico publica publicos publicas administracao empresa empresas sociedade sociedades economia mista direito direitos ministerio orgao orgaos entidade entidades poder poderes executivo legislativo judiciario constituicao republica presidente governador conselho nacional servico servicos lei leis militares policia policias territorios regimento interno autarquias fundacoes pessoa pessoas juridica juridicas fisica'.split())
PAL=re.compile(r'[a-z0-9]+')
def main():
    L,N,EST,ANO,T=carrega();diz('leis:',len(L),'| estaduais:',len(EST),'| artigos e súmulas:',len(T),'| números:',len(N))
    P=json.load(open('questoes/indice.json'))['provas'];RS=json.load(open('questoes/resumo.json'));GR={(a,x[0]):x[4] for a,l in RS['p'].items() for x in l if len(x)>4}
    QS=[];vg=set();ix=set()
    for pi,p in enumerate(P):
        for q in json.load(open(f"questoes/{p['arq']}.json"))['itens']:
            g=GR.get((p['arq'],q['n']))
            if g is not None:
                if g in vg:continue
                vg.add(g)
            B=[PAL.findall(sem(x)) for x in [q['q'],*(q.get('o') or [])]];QS.append((pi,p,q,B))
            for w in B:
                for i in range(len(w)-G+1):ix.add(hash(tuple(w[i:i+G])))
    diz('questões diferentes:',len(QS))
    D=collections.defaultdict(list)
    for k,(i,t) in T.items():
        if i.startswith('ec'):continue   # a emenda repete o texto da Constituição
        if not re.match(r'\d',k.split('-',1)[1]):continue   # preâmbulo, anexo
        if re.search(r'passam? a vigorar|passam? a ter a seguinte',t):continue   # lei que só altera outra
        w=PAL.findall(sem(t));v=set()
        for j in range(len(w)-G+1):
            h=hash(tuple(w[j:j+G]))
            if h in ix and h not in v:v.add(h);D[h].append(k)
    ORD={i:n for n,i in enumerate(L)};A=collections.defaultdict(list);TOT=collections.Counter();AM=[];acerto=[0,0];ERR=[];LEI=collections.Counter()
    def portexto(p,q,B,nom):
        ano=p.get('ano') or 2026;F={}
        for w in B:
            run={}
            for i in range(len(w)-G+1):
                novo={}
                for k in D.get(hash(tuple(w[i:i+G])),()):
                    l=T[k][0]
                    if l in EST and l not in nom or ANO.get(l,0)>ano and l not in nom:continue
                    novo[k]=run.get(k,i);n=i+G-novo[k]
                    if n>F.get(k,(0,))[0]:F[k]=(n,w[novo[k]:i+G])
                run=novo
        X=[(n,k,w) for k,(n,w) in F.items() if n>=(16 if T[k][0] in('tstf','tstj') else 9 if T[k][0] in nom else 14 if nom else 12) and sum(1 for x in set(w) if x not in PARA and x not in GER and len(x)>2 and not x.isdigit())>=(4 if T[k][0] in nom else 6)]
        S=[]
        for n,k,w in sorted(X,key=lambda x:(-x[0],T[x[1]][0] not in nom,ORD.get(T[x[1]][0],999))):
            ig=[y for y in X if y[1]!=k and abs(y[0]-n)<=2 and (' '.join(w) in ' '.join(y[2]) or ' '.join(y[2]) in ' '.join(w))]   # o mesmo trecho em outro artigo
            if ig and T[k][0] not in nom:
                if len(ig)>1 or T[k][0]!='cf' and any(T[y[1]][0]!=T[k][0] for y in ig):continue
            if any(' '.join(w) in s for s,_ in S):continue
            S.append((' '.join(w),k))
        return S[:4]
    for pi,p,q,B in QS:
        t=sem(re.sub(r'\s+',' ',' | '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])])).replace('–','-'));C=citadas(t,N,EST,p.get('ano') or 2026);nom={c[2] for c in C}
        ba={v for _,v in q.get('ba') or [] if v in T};nu=pelonum(t,C,T);tx=portexto(p,q,B,nom);xt={k for _,k in tx}
        if q.get('ba'):
            for k in nu|xt:
                acerto[0]+=k in ba;acerto[1]+=1
                if k not in ba:ERR.append(f"{p['arq']}-{q['n']}: achou {k} ({'número' if k in nu else 'texto'}); comentário tem {sorted(ba)}")
            S=ba|nu
        else:S=nu|xt
        if S:TOT['com artigo']+=1;TOT['pelo comentário']+=bool(ba);TOT['pelo número']+=bool(nu and not ba);TOT['pelo texto']+=bool(xt-nu and not ba)
        for k in S:A[k]+=[pi,q['n']];LEI[T[k][0]]+=1
        if S and not ba:AM.append((p,q,nu,tx))
    json.dump({'p':[p['arq'] for p in P],'a':dict(A)},open('questoes/artigos.json','w'),separators=(',',':'))
    diz('TOTAL',dict(TOT),'| ligações:',sum(len(v)//2 for v in A.values()),'| artigos com questão:',len(A));diz('conferência com os comentários:',acerto[0],'iguais de',acerto[1])
    diz('leis com mais questões:',LEI.most_common(25));diz('artigos com mais questões:',sorted(((k,len(v)//2) for k,v in A.items()),key=lambda x:-x[1])[:25])
    diz('\n## diferentes do comentário');[diz(x) for x in ERR[:60]]
    random.seed(7);diz('\n## amostra pelo número')
    for p,q,nu,tx in random.sample([x for x in AM if x[2]],min(45,sum(1 for x in AM if x[2]))):diz(f"{p['arq']}-{q['n']}",sorted(nu),'<<',' / '.join(re.findall(r'.{0,45}\b[Aa]rt(?:s?\.|igos?).{0,75}|.{0,30}[Ss]úmula.{0,40}',' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]).replace('\n',' ')))[:330])
    diz('\n## amostra pelo texto')
    for p,q,nu,tx in random.sample([x for x in AM if x[3]],min(60,sum(1 for x in AM if x[3]))):diz(f"{p['arq']}-{q['n']} [{q.get('m')}]",[(k,s[:150]) for s,k in tx])
    open('robo/rel_artigos.txt','w').write('\n'.join(R))
if __name__=='__main__':main()
