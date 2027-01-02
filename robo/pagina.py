"""Questão que cita um texto da prova sem trazer o texto: acha a página do caderno em que o texto está, para o botão 'página do caderno'.
Não copia o texto. Grava robo/pagina_ok.json {prova:{questão:página}} e robo/pagina_rel.txt; quem publica é conserta.acertos()."""
import sys,re,os,json,glob,time
from collections import Counter
sys.path.insert(0,'robo');import auto,conserta
NU=lambda s:re.sub(r'\W+','',s or '').lower()
VP='2'          # muda quando a regra muda: a lista antiga é refeita
LING={'Língua Portuguesa','Língua Inglesa','Língua Espanhola','Letras','Conhecimentos específicos'}
COD=re.compile(r'\b[Tt]extos? ((?:[A-Z]{1,4})?\d+[A-Z]+\d*[A-Z]*(?:-[IVX]+)?)\b')
NUM=re.compile(r'\b(?:[Tt]extos?|TEXTOS?|[Tt]ext) (?:de )?(\d{1,2}|[IVX]{1,4})\b(?! de )')
LIN=re.compile(r'\b(?:linhas?|lines?|l\.|ℓ\.?|R\.) ?\(?\d{1,3}\b|\((?:l|L|R|linhas?|ℓ)\.? ?\d')
PAR=re.compile(r'\b(?:primeiro|segundo|terceiro|quarto|quinto|sexto|s[ée]timo|[úu]ltimo|pen[úu]ltimo|\d{1,2}[º°o]) par[áa]grafo|\bpar[áa]grafos? (?:\d|do texto)|(?:first|second|third|last) paragraph',re.I)
GEN=re.compile(r'\b(?:[dn]?[oa]|ao|pelo|d?[ne]?est[ea]|d?[ne]?ess[ea]|segundo [oa]|conforme [oa]) (?:(?:primeir|segund|terceir|[úu]ltim)[oa] )?(?:texto|cr[ôo]nica|poema|reportagem|f[áa]bula|conto|artigo de opini[ãa]o)(?= ?(?:[,.;:)]|é\b|acima|anterior|apresentad|lido|em (?:an[áa]lise|tela|quest)|tem\b|trata|aborda|permite|afirma|informa|defende|,|$))|\b(?:ideias|sentidos?|aspectos) (?:\w+ )?(?:e \w+ )?do texto\b|\bdo texto\b[,.]|\b(?:the|this) (?:text|passage|article)\b|\bel texto\b|\b(?:o|do) (?:autor|narrador|cronista|eu l[íi]rico)\b',re.I)
PROP=re.compile(r'texto (?:a seguir|abaixo|seguinte|que segue)|(?:leia|observe|considere|analise|atente para) (?:o|a|os|as) (?:seguintes? )?(?:texto|frase|per[íi]odo|trecho|fragmento|tirinha|charge|excerto|senten|verso)|texto argumentativo|textos? (?:narrativ|dissertativ|descritiv|injuntiv|oficia)|editor de texto|processador(?:es)? de texto|caixa de texto|mensagens? de texto|arquivos? de texto|formata',re.I)
FACE=re.compile(r'fiscal de sala|INFORMA[ÇC][ÕO]ES GERAIS|Boa prova|caderno de (?:prova|quest)|N[ÃA]O SER[ÁA] PERMITIDO',re.I)
CAB=re.compile(r'(?m)^\s*(?:(?:TEXTO|Texto|TEXT|Text)\s+(?:\d{1,2}|[IVX]{1,4})\s*[–:.-].{0,140}|(?:TEXTO|Texto|TEXT|Text)\b(?:\s+(?:\d{1,2}|[IVX]{1,4}|[A-Z]{0,4}\d+[A-Z]+\d*[A-Z]*(?:-[IVX]+)?))?\s*[.:–-]?\s*$|(?:Leia|Considere|Aten[çc][ãa]o).{0,120}?(?:texto|cr[ôo]nica|poema|quest[õo]es|itens)|.{0,40}(?:quest[õo]es|itens).{0,14}\d{1,3}\s*(?:a|e|à)\s*\d{1,3}.{0,120}|Read (?:the|TEXT|Text).{0,80}|Para responder.{0,120})')
def precisa(q,viz):
    """por que a questão pede o texto: cod, num, lin, par, gen; '' quando não pede ou já traz"""
    if q.get('pg') or len(q.get('tx') or '')>420:return ''
    t=' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]);c=' '.join([q.get('tx') or '',q['q']])
    if COD.search(c):return 'cod'
    if len(q['q'])>900:return ''
    lin=q.get('m') in LING and (q['m']!='Conhecimentos específicos' or sum(v in('Língua Portuguesa','Língua Inglesa','Língua Espanhola','Letras') for v in viz)>=3)
    if not lin or PROP.search(c):return ''
    if NUM.search(c):return 'num'
    if LIN.search(t):return 'lin'
    if PAR.search(t):return 'par'
    return 'gen' if GEN.search(c) else ''
def cobre(t,n):
    """título que diz para quais questões serve só vale para elas; 'Leia o texto' de outra questão não vale"""
    if re.search(r'quest|itens',t,re.I):
        N=[int(x) for x in re.findall(r'(?<![\d.])\d{1,3}(?![\d.]*\d)',re.sub(r'\d{4}','',t))]
        return len(N)<2 or min(N)<=n<=max(N)
    return bool(re.match(r'(?:texto|text)\b',t,re.I)) or bool(re.match(r'aten[çc][ãa]o|para responder',t,re.I))
def casos():
    A={}
    for f in sorted(glob.glob('questoes/*.json')):
        try:J=json.load(open(f))
        except Exception:continue
        if not isinstance(J,dict) or not isinstance(J.get('itens'),list):continue
        I=[q for q in J['itens'] if isinstance(q,dict) and q.get('q')];a=os.path.basename(f)[:-5];C=[]
        for i,q in enumerate(I):
            w=precisa(q,[x.get('m') for x in I[max(0,i-3):i+4] if x is not q])
            if not w and not q.get('o') and not q.get('me') and not q.get('tx') and not q.get('im') and not q.get('pg') and '\n' not in q['q'] and not re.search('julgue',q['q'],re.I):w='jul'          # certo ou errado sem o comando: a página em que o 'julgue os itens' está
            if w:C.append((q['n'],w))
        if C:A[a]=(C,[(q['n'],q.get('tx') or '',q['q'],q.get('m')) for q in I])
    return A
def prova(x):
    import pymupdf
    a,(C,I)=x;f=FI.get(a);R={};X=[];MT=Counter()
    if not f or not f.get('pdf'):return a,R,[f'{a}: sem caderno'],MT
    if re.search(r'\.(?:zip|rar|docx?)(?:$|\?)',f['pdf'],re.I):return a,R,[f'{a}: o endereço não é PDF'],MT
    try:
        if f['_k']=='f':import fgv;b=fgv.pega(f['pdf'])
        elif f['_k']=='u':import verbena;b=verbena.pega(f['pdf'])
        else:b=auto.pega(f['pdf'],90)
        if b[:5]!=b'%PDF-' and b'%PDF-' not in b[:1024]:return a,R,[f'{a}: o arquivo não é PDF'],MT
        D=pymupdf.open(stream=b,filetype='pdf');PG=[p.get_text('text') for p in D]
    except Exception as e:return a,R,[f'{a}: {len(C)} questões, erro {e!r}'[:220]],MT
    N=[NU(t) for t in PG];POS={};ult=0
    for n,tx,q,m in I:          # em que página (e em que ponto dela) a questão está
        k=NU(q)[:44]
        if len(k)<12:k=NU(tx)[-30:]+k
        if len(k)<12:continue
        for p in[*range(ult,len(N)),*range(0,ult)]:
            h=N[p].find(k)
            if h<0 and len(k)>30:h=N[p].find(k[:26])
            if h>=0:POS[n]=(p,h);ult=p if p>=ult else ult;break
    H=[(p,len(NU(PG[p][:m.start()])),m[0].strip()) for p in range(len(PG)) for m in CAB.finditer(PG[p])]
    T={n:(tx,q,m) for n,tx,q,m in I};O=[n for n,*_ in I]
    for n,w in C:
        if n not in POS:MT['questão não achada']+=1;continue
        p,h=POS[n];c=' '.join(T[n][:2]);pg=-1;como=''
        if w=='jul':
            Z=[(y,N[y].rfind('julgue',0,h if y==p else None)) for y in(p,p-1) if y>=0];Z=[y for y,z in Z if z>=0]
            if not Z:MT['comando não achado']+=1;continue
            R[n]=Z[0]+1;MT['comando / julgue']+=1
            if sum(map(ord,a+str(n)))%7==0:X.append(f'{a} #{n} jul pág. {Z[0]+1} (questão na {p+1}) | {T[n][1][:130]!r}')
            continue
        if w in('cod','num'):
            k=(COD if w=='cod' else NUM).search(c)[1];Z=[(y,z) for y,z,t in H if re.fullmatch(r'(?:texto|text)\s*'+re.escape(k.lower())+r'\s*(?:[.:–-].*)?',t.lower()) and (y,z)<(p,h)]
            if Z:pg=Z[-1][0];como='título do texto'
            elif w=='cod':
                Z=[y for y in range(p+1) if 'texto'+NU(k) in N[y]]
                if Z:pg=Z[0];como='código'
        if pg<0 and w=='num' and k not in('1','I'):MT['texto de outro número não achado']+=1;continue
        if pg<0 and w!='cod':
            Z=[(y,z,t) for y,z,t in H if (y,z)<(p,h) and p-y<=4 and cobre(t,n)]
            i=O.index(n)
            while i and T[O[i-1]][2]==T[n][2]:i-=1          # a primeira do bloco da matéria: o texto vem antes dela
            b=POS.get(O[i])
            if Z and (not b or (Z[-1][0],Z[-1][1])>=(max(0,b[0]-2),0)):pg=Z[-1][0];como='título: '+Z[-1][2][:50]
            elif b and b<=(p,h):
                if a[0]=='a':pg=b[0]-1 if b[1]<700 and b[0]>1 else b[0]
                elif b[1]>=800:pg=b[0]
                elif b[0]>1 and len(N[b[0]-1])>900 and not FACE.search(PG[b[0]-1]):pg=b[0]-1
                else:MT['prova sem texto antes da questão']+=1;continue
                como='começo da matéria'
        if pg<0:MT['texto não achado']+=1;continue
        if pg<1 and len(PG)>3 and len(N[0])<2500:MT['capa']+=1;continue
        R[n]=pg+1;MT[w+' / '+como.split(':')[0]]+=1
        if sum(map(ord,a+str(n)))%29==0:X.append(f'{a} #{n} {w} pág. {pg+1} (questão na {p+1}) {como} | {T[n][1][:130]!r} | página: {" ".join(PG[pg].split())[:260]!r}')
    return a,R,X,MT
def main():
    global FI
    from multiprocessing import get_context
    FI=conserta.fichas();A=casos();T=Counter();R={};X=[];ER=[];V=json.load(open('robo/pagina_ok.json')) if os.path.exists('robo/pagina_ok.json') and os.path.exists('robo/pagina_rel.txt') and open('robo/pagina_rel.txt').read().startswith('regra '+VP+'\n') else {}
    print(sum(len(c) for c,_ in A.values()),'questões em',len(A),'provas',flush=True);T0=time.time()
    with get_context('fork').Pool(6) as P:
        for a,r,x,m in P.imap_unordered(prova,sorted(A.items()),chunksize=1):
            if r:R[a]=r
            T.update(m);(X if r or m else ER).extend(x)
    for a,d in V.items():R[a]={**{int(k):v for k,v in d.items()},**R.get(a,{})}
    json.dump({a:dict(sorted(d.items())) for a,d in sorted(R.items())},open('robo/pagina_ok.json','w'),ensure_ascii=False,indent=0)
    ct=Counter(w for c,_ in A.values() for _,w in c)
    open('robo/pagina_rel.txt','w').write(f'regra {VP}\n{sum(ct.values())} questões pedem o texto ({dict(ct)}), {sum(map(len,R.values()))} com a página achada em {len(R)} provas, {time.time()-T0:.0f} s\n{T.most_common()}\n\n'+'\n'.join(sorted(X)[:260])+'\n\n'+'\n'.join(ER[:150]));print(open('robo/pagina_rel.txt').read()[:2500])
if __name__=='__main__':main()
