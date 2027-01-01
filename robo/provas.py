"""Robô das provas. Para cada prova de robo/provas_lista.json: baixa do site da banca o caderno e o gabarito
definitivo, separa os itens e junta a matéria e o comentário (robo/com-<arq>.json).
Grava questoes/<arq>.json e questoes/indice.json. Prova que não passa na conferência não é publicada."""
import json,os,re,subprocess,time,urllib.request,html
UA='NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)';R=[]
def diz(*a):
    s=' '.join(map(str,a));print(s,flush=True);R.append(s)
def baixa(u):
    time.sleep(2)
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=90) as r:b=r.read()
    assert b[:5]==b'%PDF-','não é PDF';return b
SUP=str.maketrans('0123456789+-−–n','⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻ⁿ');SUB=str.maketrans('0123456789+-−–','₀₁₂₃₄₅₆₇₈₉₊₋₋₋')
PART=re.compile(r'^[b-df-hj-np-tv-zç][,.;]?$')
def junta_partidas(PG):
    """caderno antigo em que o PDF parte as palavras ("Es tas"): junta de novo pelo tamanho do espaço"""
    W=[w[4] for _,P in PG for w in P]
    if len(W)<300 or sum(bool(PART.match(x)) for x in W)/len(W)<.02:return PG
    pares=lambda P:((k,(P[k][0]-P[k-1][2])/max(4,P[k][3]-P[k][1])) for k in range(1,len(P)) if abs(P[k][1]-P[k-1][1])<2 and P[k][0]>P[k-1][0])
    G=sorted(g for _,P in PG for _,g in pares(P) if -.1<g<.7)
    if len(G)<200:return PG
    # corte que melhor separa o espaço falso do verdadeiro
    n=len(G);ac=[0]
    for g in G:ac.append(ac[-1]+g)
    k=max(range(n//50,n-n//50,max(1,n//400)),key=lambda k:k*(n-k)*((ac[n]-ac[k])/(n-k)-ac[k]/k)**2);cut=(G[k-1]+G[k])/2;O=[]
    for W_,P in PG:
        J=dict(pares(P));o=[]
        for k,w in enumerate(P):
            if o and k in J and -.1<J[k]<cut:a=o[-1];o[-1]=(a[0],min(a[1],w[1]),w[2],max(a[3],w[3]),a[4]+w[4],a[5])
            else:o.append(w)
        O.append((W_,o))
    return O
def expoentes(P):
    """número pequeno levantado ou abaixado vira expoente ou índice: m², 10⁻⁵, CO₂"""
    o=[]
    for w in P:
        a=o[-1] if o else None
        if a and re.fullmatch(r'[+\-−–]?(?:\d{1,3}|n)[,.;:)]?',w[4]) and re.search(r'[\w)\]⁰-⁹₀-₉]$',a[4]):
            ha,hw=a[3]-a[1],w[3]-w[1];g=w[0]-a[2]
            if hw<.8*ha and -.5<g<.3*ha and w[1]<a[3] and w[3]>a[1]-.3*ha:
                m=re.fullmatch(r'(.*?)([,.;:)]?)',w[4]);sobe=(w[1]+w[3])/2<(a[1]+a[3])/2-.06*ha;desce=(w[1]+w[3])/2>(a[1]+a[3])/2+.06*ha
                if sobe or desce and 'n' not in w[4]:
                    o[-1]=(a[0],a[1],w[2],a[3],a[4]+m[1].translate(SUP if sobe else SUB)+m[2],a[5]);continue
        o.append(w)
    return o
def palavras(pdf):
    """[(largura, [(x0,y0,x1,y1,texto)])] por página."""
    x=subprocess.run(['pdftotext','-bbox','-enc','UTF-8',pdf,'-'],capture_output=True,text=True).stdout
    PG=[(float(m[1]),[(*map(float,w[:4]),html.unescape(w[4]),pg) for w in re.findall(r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>',m[2])]) for pg,m in enumerate(re.finditer(r'<page width="([\d.]+)"[^>]*>(.*?)</page>',x,re.S),1)]
    return [(W,expoentes(P)) for W,P in junta_partidas(PG)]
def linhas(P):
    P=sorted(P,key=lambda w:((w[1]+w[3])/2,w[0]));o=[]
    for w in P:
        y=(w[1]+w[3])/2
        if o and abs(o[-1][0]-y)<4.5:o[-1][1].append(w)
        else:o.append([y,[w]])
    return [(y,sorted(l)) for y,l in o]
CAB=re.compile(r'^\W*(CEBRASPE|CESPE)\b.*(Aplica|Edital)',re.I)
TIT=re.compile(r'^\W*(PROVAS?( ESCRITAS?)?(\W+(OBJETIVAS?|PREAMBULAR(ES)?|SELETIVAS?|PRELIMINAR(ES)?|DE SELEÇÃO|P ?\d?))+|FASE (MATUTINA|VESPERTINA) OBJETIVA( P ?\d)?|CONHECIMENTOS (ESPEC[ÍI]FICOS|ESPECIALIZADOS|GERAIS|B[ÁA]SICOS|COMPLEMENTARES|I{1,3}))\W*$')
COD=re.compile(r'^(?=(?:.*\d){7})[A-Z0-9_]{9,22}$')
MEIO=set();EV=[];COLM=[]   # onde começa cada comando e cada item, e a caixa de cada coluna: servem para recortar a questão do caderno
def meio(P,W):
    """x que separa as duas colunas; quase sempre o meio da página, mas há caderno com a divisa deslocada"""
    c=lambda x:sum(w[0]<x-1 and w[2]>x+1 for w in P);n=c(W/2)
    if n<4:
        d=sum(W/2-40<w[0]<W/2-6 and (w[0]+w[2])/2<W/2 for w in P)
        if d<6:return W/2
    X=[W/2+k for k in range(-45,46)];Q=[c(x) for x in X];b=(0,0);i=0
    while i<len(Q):
        k=i
        while k<len(Q) and Q[k]==0:k+=1
        if k-i>b[1]-b[0]:b=(i,k)
        i=k+1
    if b[1]-b[0]<5:return W/2
    g=(X[b[0]]+X[b[1]-1])/2;L=linhas(P);dir=[min([w[0] for w in l if w[0]>g] or [0]) for _,l in L]
    al=max((sum(abs(x-y)<2.5 for x in dir) for y in dir if y),default=0)          # a coluna da direita começa alinhada
    dois=sum(any(w[2]<=g for w in l) and any(w[0]>=g for w in l) for _,l in L)
    return g if al>=6 and dois>=12 and abs(g-W/2)>4 else W/2
def mista(P,W):
    """y onde a página deixa de ter duas colunas e passa a uma só; 0 quando não é o caso"""
    F=[]
    for y,l in linhas(P):
        a=[w[2] for w in l if (w[0]+w[2])/2<W/2];b=[w[0] for w in l if (w[0]+w[2])/2>=W/2];u=any(w[0]<W/2-3 and w[2]>W/2+3 for w in l)
        F.append((min(w[1] for w in l),'u' if u or a and b and min(b)-max(a)<7 else 'd' if a and b else '.'))
    d=[i for i,(y,k) in enumerate(F) if k=='d'];u=[i for i,(y,k) in enumerate(F) if k=='u']
    if len(d)<8 or len(u)<6 or sum(i<max(d) for i in u)>1:return 0
    i=next((i for i in u if i>max(d)),0)
    return F[i][0]-1 if i and sum(j>=i for j in u)>=6 else 0
def colunas(pdf):
    """Colunas do caderno, em ordem de leitura, a partir do título da prova. Primeiro procura o título entre traços; se não houver, aceita sem traços."""
    PE={}
    for W,P in palavras(pdf):
        for w in P:
            if w[4].startswith('||') or COD.match(w[4]) and w[1]>600:PE[w[5]]=min(PE.get(w[5],9999),w[1]-1)
    MEIO.clear()
    for _,P in palavras(pdf):          # código no meio da página (caderno com justificativa) não é o fim dela
        if P and P[0][5] in PE and sum(w[1]>PE[P[0][5]]+6 for w in P)>14:MEIO.add(P[0][5]);PE.pop(P[0][5])
    PG=[(W,[w for w in P if not COD.match(w[4]) and not re.fullmatch(r'<[A-Z0-9_]+>|<FimJust>',w[4]) and not w[4].startswith('||')]) for W,P in palavras(pdf)]
    for traco in(1,0,-1):   # -1: o título ficou na capa, junto das instruções; começa na página seguinte
        o=[];ok=False;COLM.clear()
        for W,P in PG:
            L=linhas(P);y0=0;yc=0
            if not ok and not traco and re.search(r'Ao receber|LEIA COM ATEN',' '.join(w[4] for w in P)):continue
            if traco<0 and not ok and not re.search(r'Ao receber|LEIA COM ATEN|INSTRUÇÕES',' '.join(w[4] for w in P)):ok=True
            for y,l in L:
                t=' '.join(w[4] for w in l)
                if CAB.search(t) or re.match(r'^\W*Matriz_\d',t,re.I) or re.search(r'^\W*Espaço livre\W*$',t,re.I):
                    if CAB.search(t) and y<120:yc=max(yc,max(w[3] for w in l)+2)
                    P=[w for w in P if w not in l]
                if not ok and traco>=0 and TIT.search(t) and (not traco or '--' in t):ok=True;y0=y+3
            if not ok:continue
            P=[w for w in P if (w[1]+w[3])/2>y0]
            if P:cx=lambda C,a,b:COLM.append((C[0][5],max(a,min(w[0] for w in C)-7),b,max(yc,y0,0) or max(0,min(w[1] for w in C)-60),PE.get(C[0][5],99999)))
            H=meio(P,W)
            V=[]
            for _,l in linhas(P):
                a=[w[2] for w in l if (w[0]+w[2])/2<H];b=[w[0] for w in l if (w[0]+w[2])/2>=H]
                if a and b:V.append(min(b)-max(a))
            s=mista(P,2*H)          # duas colunas em cima e uma só embaixo: lê as de cima e depois a de baixo
            if s:
                A=[w for w in P if (w[1]+w[3])/2<s];B=[w for w in P if (w[1]+w[3])/2>=s]
                for c in(0,1):
                    C=[w for w in A if ((w[0]+w[2])/2>=H)==bool(c)]
                    if C:o.append(linhas(C));cx(C,H+2 if c else 0,W if c else H-2);COLM[-1]=(*COLM[-1][:4],s-2)
                o.append(linhas(B));cx(B,0,W);COLM[-1]=(*COLM[-1][:3],s-3,COLM[-1][4]);continue
            if V and sorted(V)[len(V)//2]<7:o.append(linhas(P));cx(P,0,W);continue   # página de uma coluna só
            for c in(0,1):
                C=[w for w in P if ((w[0]+w[2])/2>=H)==bool(c)]
                if C:o.append(linhas(C));cx(C,H+2 if c else 0,W if c else H-2)
        if o:return o
    return []
def seq(col,ci,fim):
    for y,l in col:
        yield y,l
        fim[:]=[ci,max(w[3] for w in l)]
def junta(a,b):return a+b if re.search(r'\w-$',a) and re.match(r'[a-zà-ú]',b) else (a+' '+b).strip()
def margens(CO):
    """onde ficam os números dos itens em cada lado da página: a posição mais à esquerda que se repete em linhas que começam com número"""
    from collections import Counter
    M=[0,0]
    for k in(0,1):
        C=Counter(round(l[0][0]) for col in CO for _,l in col if (l[0][0]>200)==bool(k) and len(l)>1 and re.fullmatch(r'\d{1,3}',l[0][4]) and l[1][0]-l[0][2]>1.5)
        B=[x for x in sorted(C) if C[x]+C.get(x+1,0)>=3];M[k]=B[0] if B else 0
    return M
def itens_ce(pdf,N,n=0,estrito=False):
    I=[];cmd=[];cur=None;rec=0;N0=n;EV.clear();topo=lambda l:min(w[1] for w in l);fim=[-1,0];ini=lambda ci,l:fim[1]+4 if fim[0]==ci and fim[1]+4<topo(l)+3 else topo(l) if fim[0]==ci else COLM[ci][3]+3
    CO=list(colunas(pdf));mg=lambda col:(lambda xs:min(x for x in xs if x>xs[max(0,len(xs)//25)]-3))(sorted(l[0][0] for _,l in col))
    MG=margens(CO) if estrito else None
    J=any('JUSTIFICATIVA' in w[4] for col in CO for _,l in col for w in l)   # caderno com a justificativa da banca: a margem vale para o caderno todo
    ML=[min([mg(col) for col in CO if (mg(col)>200)==bool(k)] or [0]) for k in(0,1)]
    for ci,col in enumerate(CO):
        xs=sorted(l[0][0] for _,l in col);L=xs[max(0,len(xs)//25)];L=min(x for x in xs if x>L-3)
        if J:L=ML[mg(col)>200]
        if estrito:L=MG[sorted(l[0][0] for _,l in col)[len(col)//2]>200] or L
        for y,l in seq(col,ci,fim):
            x=l[0][0]-L;t=' '.join(w[4] for w in l)
            if l is col[0][1] and cur is not None and not re.search(r'[.?!”"]$',cur['q']) and not re.match(r'\d+$',l[0][4]):cur['q']=junta(cur['q'],t);continue
            if not estrito and x<7 and n==N0+1 and len(I)==1 and l[0][4]==str(n) and cur is None and len(l)>1 and l[1][0]-l[0][2]>1.5 and not re.search(r'[.?!”"]$',I[0]['q']):
                I.clear();n-=1;EV[:]=[e for e in EV if e[0]!='i']          # o "1" de antes era o número da linha do texto, não a questão
            if x<(2.6 if estrito else 7) and (not estrito or x>-3) and l[0][4]==str(n+1) and (len(l)==1 or l[1][0]-l[0][2]>1.5) and n<N:
                n+=1;cur={'n':n,'tx':'\n'.join(cmd),'q':' '.join(w[4] for w in l[1:])};I.append(cur);EV.append(('i',n,ci,topo(l)))
                if len(l)>1:rec=l[1][0]-L
                continue
            if cur is not None and x>7 and (not rec or abs(x-rec)<5):cur['q']=junta(cur['q'],t);continue
            if cur is not None:cur=None;cmd=[]
            if not cmd:EV.append(('c',0,ci,ini(ci,l)))
            if not cmd or x>7:cmd.append(t)
            else:cmd[-1]=junta(cmd[-1],t)
    for q in I:q['q']=re.sub(r'\s*JUSTIFICATIVAS?\s*[-–—:]\s*(?:Cert|Errad|Anulad|Item).*$','',q['q'],flags=re.S)   # a justificativa da banca, impressa junto do item, não entra no enunciado
    return I
NA=[5]
BOM=re.compile(r'julgu|julgad|assinale|iten[s ]|item|considerando|respeito|acerca|judge',re.I)
def recortes(ME,TX={}):
    """n -> trechos do caderno [(página,x0,y0,x1,y1)] com o comando e o item; e n -> página do começo"""
    E=list(EV);C=list(COLM)
    if not ME and TX:      # começo de comando falso (resto de fórmula ou de lista do item anterior) não separa nada
        E=[e for k,e in enumerate(E) if e[0]=='i' or (lambda i:i is None or BOM.search(TX.get(i[1]) or ''))(next((x for x in E[k+1:] if x[0]=='i'),None))]
    def trecho(e,f):
        r=[]
        for c in range(e[2],min(f[2],len(C)-1)+1):
            pg,xa,xb,ya,yb=C[c];a=e[3]-3 if c==e[2] else ya;b=min(yb,f[3]-3) if c==f[2] else yb
            if b-a>6:r.append((pg,xa,a,xb,b))
        return r
    T=[trecho(e,E[k+1] if k+1<len(E) else (0,0,e[2],99999)) for k,e in enumerate(E)]
    R={};P={};S={};uc=None
    for k,e in enumerate(E):
        if e[0]=='c':uc=k;continue
        pre=T[uc] if uc is not None and (not ME or uc==k-1) else []
        R[e[1]]=pre+T[k];S[e[1]]=T[k];P[e[1]]=(pre+T[k] or [(0,)])[0][0]
    return R,S,P
SUJO=re.compile(r'^\W*(?:(?:UnB ?/ ?CESPE|CESPE ?/ ?UnB)\b.*|RASCUNHO|P[áa]gina \d{1,3}|(?:CARGO|Cargo)(?: \d+)?: .{3,90}|Outorga das Delegações das Notas.*|Juiz Federal Substituto(?: da.*)?)\W*$|^\|\|.*|.*\|\|$|^[-–—] ?\d{1,3} ?[-–—]$')
def apara(tr,PG):
    """tira do recorte o cabeçalho, o rodapé e o quadro de rascunho que ficaram no meio da página"""
    o=[]
    for pg,x0,y0,x1,y1 in tr:
        if not 0<pg<=len(PG):o.append((pg,x0,y0,x1,y1));continue
        L=[(min(w[1] for w in l),max(w[3] for w in l),bool(SUJO.search(' '.join(w[4] for w in l))),'RASCUNHO' in ' '.join(w[4] for w in l)) for _,l in linhas([w for w in PG[pg-1][1] if x0-1<=(w[0]+w[2])/2<=x1+1 and y0<=(w[1]+w[3])/2<=y1])]
        if not any(l[2] for l in L):o.append((pg,x0,y0,x1,y1));continue
        a=y0;i=0
        while i<len(L):
            if not L[i][2]:i+=1;continue
            j=i;ras=L[i][3]
            while j+1<len(L) and L[j+1][2]:j+=1;ras=ras or L[j][3]
            b=L[i][0]-(9 if L[i][3] else 3)          # fim do trecho bom antes da sujeira
            if i==0 and not L[i][3] and L[i][0]-a<26:b=a          # cabeçalho no alto: nada antes dele
            if b-a>9:o.append((pg,x0,a,x1,b))
            a=(L[j+1][0]-3 if ras else L[j][1]+5) if j+1<len(L) else (y1 if ras or y1-L[j][1]<40 else L[j][1]+5)
            i=j+1
        if y1-a>9:o.append((pg,x0,a,x1,y1))
    return o or tr
_PG={}
def imagem(pdf,trechos,sai,cache={}):
    """recorta do caderno da banca e grava em webp; devolve [largura, altura] ou None"""
    from PIL import Image,ImageOps
    import io
    k=pdf+str(os.path.getmtime(pdf))
    if _PG.get('de')!=k:_PG.clear();_PG.update(de=k,pg=palavras(pdf))
    trechos=apara(trechos,_PG['pg'])
    D=160;z=D/72;L=[]
    for pg,x0,y0,x1,y1 in trechos:
        if cache.get('de')!=pdf+str(os.path.getmtime(pdf)):cache.clear();cache['de']=pdf+str(os.path.getmtime(pdf))
        if pg not in cache:cache[pg]=Image.open(io.BytesIO(subprocess.run(['pdftoppm','-r',str(D),'-gray','-f',str(pg),'-l',str(pg),pdf],capture_output=True).stdout)).convert('L')
        im=cache[pg]
        if x1-x0<8 or y1-y0<4 or y0*z>=im.height-24*z:continue
        im=im.crop((int(x0*z),int(max(0,y0)*z),int(min(x1*z,im.width)),int(min(y1*z,im.height-24*z))))
        if im.width<20 or im.height<8:continue
        bb=ImageOps.invert(im).point(lambda v:255 if v>60 else 0).getbbox()
        if bb:L.append(im.crop((0,max(0,bb[1]-3),im.width,min(im.height,bb[3]+4))))
    if not L:return None
    w=max(i.width for i in L);h=sum(i.height for i in L)+10*(len(L)-1)
    if h>4200:return None
    o=Image.new('L',(w,h),255);y=0
    for i in L:o.paste(i,(0,y));y+=i.height+10
    bb=ImageOps.invert(o).point(lambda v:255 if v>60 else 0).getbbox();o=o.crop((max(0,bb[0]-6),0,min(w,bb[2]+6),h)) if bb else o
    a=io.BytesIO();o.point(lambda v:min(255,(v+8)//17*17)).save(a,'WEBP',lossless=True,method=4);b=io.BytesIO();o.save(b,'WEBP',quality=55,method=4)
    os.makedirs(os.path.dirname(sai),exist_ok=True);open(sai,'wb').write(min(a.getvalue(),b.getvalue(),key=len));return [o.width,o.height]
PORT=re.compile(r'correção gramatical|sentidos? (?:originais |original )?do (?:texto|primeiro|segundo|último)|coerência (?:do|e) |Texto C[A-Z]\w*\d|sinal indicativo de crase|vírgula|(?:primeiro|segundo|terceiro|quarto|último) parágrafo do texto|ideias (?:do|veiculadas)|forma verbal|classe gramatical|[Nn]o texto (?:CB|CG|1A)|oração |estrutura linguística|aspectos linguísticos',re.I)
def itens_me(pdf,N,n=0):
    """Múltipla escolha: QUESTÃO n, enunciado e alternativas A a E. O que vem depois da última alternativa, na margem, é texto da questão seguinte."""
    I=[];cur=None;cmd=[];alt=None;rec=0;just=False;EV.clear();topo=lambda l:min(w[1] for w in l);fim=[-1,0];ini=lambda ci,l:fim[1]+4 if fim[0]==ci and fim[1]+4<topo(l)+3 else topo(l) if fim[0]==ci else COLM[ci][3]+3
    for ci,col in enumerate(list(colunas(pdf))):
        xs=sorted(l[0][0] for _,l in col);L=xs[max(0,len(xs)//25)];L=min(x for x in xs if x>L-3)
        for y,l in seq(col,ci,fim):
            x=l[0][0]-L;t=' '.join(w[4] for w in l);m=re.match(r'^\W*QUEST[ÃA]O\s*(?:E\s+|\W\s+)?(\d+)\W*$',t,re.I)
            if m and int(m[1])==n+1 and n<N:
                n+=1;cur={'n':n,'tx':'\n'.join(cmd),'q':'','o':[]};I.append(cur);EV.append(('i',n,ci,topo(l)));cmd=[];alt=None;just=False;continue
            if re.match(r'[-–] (?:Inc|C)orreta\b',t) and cur is not None and len(cur['o'])==NA[0]:just=True   # justificativas da banca, depois das alternativas
            if just:cur=None;cmd=[];continue
            f=l[0][4].strip('()')
            if t.isupper() and len(t)<90 and x>14 and not re.search(r'\d',t) and not re.fullmatch(r'[A-ZÀ-Ú/() -]{1,14}[.;,?)]+',t):continue   # nome da matéria ("MP." é fim de frase)
            if cur is not None and len(cur['o'])==1 and x<8 and f!='B':cur['q']+='\nA '+cur['o'].pop();alt=None   # não era a alternativa A, era parágrafo do enunciado
            if cur is not None and len(cur['o'])<NA[0] and f=='ABCDE'[len(cur['o'])] and x<9 and (len(l)==1 or l[1][0]-l[0][2]>1.5) and cur['q']:
                cur['o'].append('');ant=l[0]
                for w in l[1:]:
                    if len(cur['o'])<NA[0] and w[4]=='ABCDE'[len(cur['o'])] and w[0]-ant[2]>6 and cur['o'][-1]:cur['o'].append('')
                    else:cur['o'][-1]=(cur['o'][-1]+' '+w[4]).strip()
                    ant=w
                alt=1
                if len(l)>1:rec=l[1][0]-L
                continue
            if cur is None:
                if not cmd:EV.append(('c',0,ci,ini(ci,l)))
                if not cmd or x>7:cmd.append(t)
                else:cmd[-1]=junta(cmd[-1],t)
            elif alt is None:
                q=cur['q'];cur['q']=t if not q else q+'\n'+t if x>7 and re.search(r'[.:;?!”"]$',q) else junta(q,t)
            elif x>7 and (not rec or abs(x-rec)<6):cur['o'][-1]=junta(cur['o'][-1],t)
            else:cur=None;cmd=[t];EV.append(('c',0,ci,ini(ci,l)))
    for q in I:
        if re.fullmatch(r'\W*\d{1,3}\W*',q['tx']):q['tx']=''   # número de página
        q['q']=re.sub(r'\bm 2\b ?(?=[,.;)])','m²',q['q']);q['q']=re.sub(r'\bm 2\b','m²',q['q']);q['o']=[re.sub(r'\bm 2\b','m²',re.sub(r'\bm 2 (?=[,.;)])','m²',x)) for x in q['o']]
        if re.search(r' I .+[.;] II ',q['q'],re.S):   # itens I, II, III em linhas próprias
            for r in('I','II','III','IV','V'):q['q']=re.sub(r'(?<=\S) '+r+r' (?=[A-ZÀ-Ý][a-zà-ÿ]|[AEOÉ] |[a-z]|[A-Z]{2,} )','\n'+r+'. ',q['q'],count=1) if r=='I' or '\n'+{'II':'I','III':'II','IV':'III','V':'IV'}[r]+'. ' in q['q'] else q['q']
            q['q']=re.sub(r' (?=Assinale a opção correta\.$)','\n',q['q'])
    return I
def gabarito(pdf):
    t=subprocess.run(['pdftotext','-layout','-enc','UTF-8',pdf,'-'],capture_output=True,text=True).stdout;g={}
    for a,b in re.findall(r'^\s*(?:Item|Quest[ãa]o)\s+([\d ]+)\n\s*Gabarito\s+([A-EX0* ]+)$',t,re.M):
        a,b=a.split(),b.split();b=b[:len(a)];assert len(a)==len(b),(a,b);g.update((int(i),x) for i,x in zip(a,b) if x not in'0*' and int(i))
    return g,bool(re.search('DEFINITIVO',t))
COL=re.compile(r'^(\d{1,3})\s+[A-Z]\d{5,8}\s*[-–]\s*((?:[A-ZÇÃÕÁÉÍÓÚ]+\s+){0,3}?(?:CORRETO|CERTO|ERRADO|ANULAD[OA]))\s*\|\s*(.*)$')
def itens_colados(pdf):
    """caderno em que cada item já traz a resposta na frente ("1 B0702506 - ERRADO | texto"), com o comando repetido em cima de cada um. Sem recorte: a imagem mostraria a resposta."""
    I=[];cmd='';cur=None;PG=palavras(pdf);EV.clear();COLM.clear()
    if not any(COL.match(' '.join(w[4] for w in l)) for _,P in PG[:2] for _,l in linhas(P)):return []
    for W,P in PG:
        for y,l in linhas(P):
            t=' '.join(w[4] for w in l);x=l[0][0];m=COL.match(t)
            if y<64 and re.search(r'GABARITO|BLOCO|PROVA DE',t) or re.fullmatch(r'\W*(?:\d+|P[áa]gina \d+.*)\W*',t) or y>800:continue
            if m:
                cur={'n':int(m[1]),'tx':cmd.strip(),'q':m[3],'_g':'X' if 'ANULAD' in m[2] else 'E' if m[2].endswith('ERRADO') else 'C'};I.append(cur);cmd=''
            elif cur is not None and x>40:cur['q']=junta(cur['q'],t)
            elif I or re.search(r'julgue|considerando|acerca|respeito|rela[çc]|com base|no que|a seguir',t,re.I) or cmd:cur=None;cmd=junta(cmd,t) if cmd else t
    return I
def le(p):
    I=[];g={};e=[];n0=p.get('ini',0);ME=p.get('tipo')=='ME'
    for P in p.get('partes') or [p]:
        for k in('pdf','gab'):open(f'/tmp/{k}.pdf','wb').write(baixa(P[k]))
        t=re.sub(r'\s+',' ',subprocess.run(['pdftotext','-enc','UTF-8','/tmp/pdf.pdf','-'],capture_output=True,text=True).stdout)
        av=next((m for m in re.finditer(r'[^.!]{0,60}\breprodução\b[^.]{0,120}\.',t) if re.search(r'material|caderno|didátic|citada|desta prova|total ou parcial',m[0],re.I)),None);diz(p['arq'],'| aviso da banca:',av[0].strip() if av else 'nenhum')
        if av and re.search(r'proibid|vedad',av[0],re.I):diz('  A BANCA PROÍBE A REPRODUÇÃO: não publicada');return None
        G,df=gabarito('/tmp/gab.pdf')
        if p.get('olha'):   # só mostra como o caderno é por dentro, para ajustar a leitura
            C=list(colunas('/tmp/pdf.pdf'));open('robo/diag.txt','a').write('\n### '+p['arq']+f' {len(C)} colunas, gabarito {len(G)}\n'+'\n'.join(f'{i}|{l[0][0]:.0f}|{y:.0f}|'+' '.join(w[4] for w in l) for i in(0,1,2,len(C)//2) if i<len(C) for y,l in C[i])[:9000]);continue
        if 'n' not in P:   # tamanho e tipo saem do gabarito
            if not G:
                K=itens_colados('/tmp/pdf.pdf')
                if K:
                    N=[q['n'] for q in K];ru=[q['n'] for q in K if len(q['q'])<30 or not re.search(r'[.?!”"]$',q['q']) or not re.search(r'julgue|julgad',q['tx'],re.I)]
                    if N!=list(range(1,len(N)+1)) or len(N)<8 or ru:diz('   itens colados: numeração',N[:4],N[-3:],len(N),'mal lidos',ru[:10],[(q['tx'][-60:],q['q'][-60:]) for q in K if q['n'] in ru[:3]]);return None
                    for q in K:
                        x=q.pop('_g');q['gj']=1;q.update(anu=1,c=None) if x=='X' else q.update(c={'C':0,'E':1}[x])
                    diz('  ',len(K),'itens colados; problemas: nenhum');return K
            if not G:diz('   gabarito ilegível:',repr(subprocess.run(['pdftotext','-layout','-enc','UTF-8','/tmp/gab.pdf','-'],capture_output=True,text=True).stdout[:300]));return None
            ME=bool(set(G.values())&set('ABD'));n0=P.get('ini') or min(G)-1;P['n']=max(G)-n0
        NA[0]=4 if ME and 'E' not in G.values() else 5
        f=itens_me if ME else itens_ce;N=n0+P['n'];d=0;K=[q for q in f('/tmp/pdf.pdf',N,0) if q['n']>n0] if P.get('ini') else f('/tmp/pdf.pdf',N,n0)   # com ini: conta desde o item 1, para não confundir com número de linha
        if not K and n0:K=f('/tmp/pdf.pdf',P['n']);d=n0
        if not ME and len(K)!=P['n']:          # texto com linhas numeradas confunde a contagem: lê de novo só com a margem exata
            for a0,d0 in((n0,0),(0,n0)):
                K2=itens_ce('/tmp/pdf.pdf',N if not d0 else P['n'],a0,True)
                if len(K2)==P['n'] or len(K2)>len(K) and len(K)<P['n']:K,d=K2,d0
                if len(K)==P['n']:break
        for q in K:q['n']+=d
        if G and min(G)<=n0:G={k:v for k,v in G.items() if n0<k<=N} if max(G)>=N else {k+n0:v for k,v in G.items()}
        if n0==0 and K and not p.get('geral') and not p.get('tudo') and (sum(1 for q in K if PORT.search(q['tx']+' '+q['q']))>2 or re.search(r'CONHECIMENTOS (B[ÁA]SICOS|GERAIS)\W',t)):
            pp=[q['n'] for q in K if PORT.search(q['tx']+' '+q['q'])]
            e.append(f"parte geral junto (texto de terceiros): português nos itens {pp[:1]} a {pp[-1:]}; dizer ini na ficha. "+' // '.join(t[max(0,m.start()-60):m.end()+60] for m in list(re.finditer(r'CONHECIMENTOS ESPEC[ÍI]FICOS|L[ÍI]NGUA PORTUGUESA',t))[:4]))
        if len(K)!=P['n']:
            C=list(colunas('/tmp/pdf.pdf'));e.append(f"{len(K)} itens de {P['n']}; último: {K[-1]['q'][-50:] if K else ''}; colunas {len(C)}; início: "+' / '.join(' '.join(w[4] for w in l)[:60]+f'[{l[0][0]:.0f}]' for _,l in (C[0] if C else [])[:7]))
            if not C:e.append('linhas: '+' / '.join(repr(' '.join(w[4] for w in l))+f'[{y:.0f}]' for _,PP in palavras('/tmp/pdf.pdf')[1:3] for y,l in linhas(PP)[:14])[:1500])
            if not C:e.append('títulos: '+' / '.join(x.strip()[:60] for x in subprocess.run(['pdftotext','-layout','-enc','UTF-8','/tmp/pdf.pdf','-'],capture_output=True,text=True).stdout.split('\n') if '--' in x or x.strip().isupper())[:400])
        G={k:v for k,v in G.items() if n0<k<=N}
        if len(G)!=P['n']:e.append(f'gabarito com {len(G)} de {P["n"]}')
        if not df:e.append('gabarito não é o definitivo')
        I+=K;g.update(G);n0=N
    if p.get('olha'):return None
    ruim={}
    if p.get('pula'):   # bloco de português no meio da prova: fica de fora, e o relatório mostra o começo e o fim dele
        a,b=p['pula'];F=[q for q in I if a<=q['n']<=b];I=[q for q in I if not a<=q['n']<=b];diz('   bloco deixado de fora:',' // '.join(f"{q['n']}: {q['tx'][:70]} | {q['q'][:110]}" for q in F))
    if not ME and any(re.search(r'JUSTIFICATIVA|∑',q['q']+q['tx']) or not re.search(r'julgue|julgad[ao]|a seguir|base n|acerca|respeito|considerando',q['tx']+' '+q['q'],re.I) for q in I) and p.get('just'):ruim.update({q['n']:'comando '+repr(q['tx'][-90:]) for q in I if re.search(r'JUSTIFICATIVA|∑',q['q']+q['tx']) or not re.search(r'julgue|julgad[ao]|a seguir|base n|acerca|respeito|considerando',q['tx']+' '+q['q'],re.I)})
    for q in I:
        if re.fullmatch(r'\W*\d{0,3}\W*',q['tx']):q['tx']=''   # número de página
        if not ME:q['q']=re.sub(r'(?<=[.?!”"]) (?:[A-ZÀ-Ý]{2,}[ ,–-]*){1,9}$','',q['q'])   # nome da matéria seguinte
        if len(q['q'])<(8 if ME else 30) or not ME and not re.search(r'[.?!”"]$',q['q']):ruim[q['n']]=repr(q['q'][-60:])
        if not ME and 0<len(q['tx'])<25:ruim[q['n']]='comando '+repr(q['tx'][-60:])
        if ME and (len(q['o'])!=NA[0] or not all(q['o'])):ruim[q['n']]=f"{len(q['o'])} alternativas: {q['q'][-40:]!r}"
    TT=[q['n'] for q in I if not p.get('ok') and sum(1 for _ in PORT.finditer(q['tx']+' '+q['q']))>1]   # interpretação de texto: o texto-base é de terceiros
    if p.get('tudo'):
        for q in I:
            if q['n'] in TT:q['_f']='português'
            if q['n'] in ruim:q['_f']='leitura'
        if len(ruim)>max(8,len(I)//2):e.append(f'leitura ruim em {len(ruim)} itens: '+str(list(ruim.items())[:4]))
        ruim={}
    elif TT:diz('   de língua portuguesa, fora:',TT);I=[q for q in I if q['n'] not in TT];[ruim.pop(n,0) for n in TT]
    if ruim and len(ruim)<=max(2,len(I)//25) and not e:
        # poucas questões mal lidas: ficam de fora, junto com as que dependem do mesmo trecho, e o resto da prova entra
        fora=set(ruim)
        for n in ruim:
            v=next((q for q in I if q['n']==n+1),None)
            if v:fora|={q['n'] for q in I if q['n']>n and q['n']<=n+12 and (q['tx']==v['tx'] and v['tx'] or q is v)}
        diz('   deixadas de fora:',sorted(fora),ruim);I=[q for q in I if q['n'] not in fora]
    else:e+=[f'item {n}: {t}' for n,t in ruim.items()]
    f=f"robo/com-{p['arq']}.json";C=json.load(open(f)) if os.path.exists(f) else {}
    for q in I:
        x=g.get(q['n']);q.update(anu=1,c=None) if x=='X' else q.update(c='ABCDE'.index(x) if ME and x else {'C':0,'E':1}.get(x))
        if 'c' in q and q['c'] is None and not q.get('anu'):e.append(f"item {q['n']}: sem gabarito")
        c=C.get(str(q['n']));c and q.update(c)
    if e:
        F=[(i,round(l[0][0]),round(y),' '.join(w[4] for w in l)+' <'+','.join(f'{w[0]:.0f}' for w in l[1:3])+'>') for i,c in enumerate(colunas('/tmp/pdf.pdf')) for y,l in c];D=[]
        for x in [int(m[2])+1 if m[2] else int(m[1]) for m in (re.match(r'(?:item|questão) (\d+)|(\d+) itens de',a) for a in e) if m][:16:3 if len(e)>9 else 1]:
            j=next((i for i,f in enumerate(F) if re.match(rf'QUEST[ÃA]O {x}\b' if ME else rf'{x} ',f[3],re.I)),None)
            if j is None and ME:j=next((i for i,f in enumerate(F) if re.search(rf'QUEST[ÃA]O {x}\b|QUEST[ÃA]O {x-1}\b',f[3],re.I)),None)
            if j is not None:D+=[f'== {x}']+[f'{f[0]}|{f[1]}|{f[2]}|{f[3]}' for f in F[max(0,j-(1 if ME else 9)):j+(24 if ME else 4)]]
        open('robo/diag.txt','a').write('\n### '+p['arq']+'\n'+'\n'.join(D[:130]))
    diz('  ',len(I),'itens;',sum(1 for q in I if q.get('anu')),'anulados;',sum(1 for q in I if q.get('com')),'comentados; problemas:',e[:9] or 'nenhum',len(e))
    x=f"robo/espera/{p['arq']}.json";os.path.exists(x) and os.remove(x)
    return None if e else I
def indice():
    """junta as provas escolhidas à mão e as da série automática nos arquivos que o site abre"""
    import hashlib,materia
    L=json.load(open('robo/provas_lista.json'));ix=[]
    if os.path.exists('robo/auto_lista.json'):
        ja={(P.get('gab') or '').upper() for p in L for P in p.get('partes') or [p]};import nomes,auto
        FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {}
        for f in json.load(open('robo/auto_lista.json')):
            if f['gab'].upper() in ja:continue
            cg=FE.get(f['arq'],{}).get('cg')
            if cg:
                f['cargo']=cg;f['car'],f['at']=auto.carreira(f['org'],cg,f['pag'].split('/')[-1]);nv=auto.nivel(cg)
                if nv:f['nivel']=nv
            L.append(nomes.certo(f))
    if os.path.exists('robo/fgv_lista.json'):L+=json.load(open('robo/fgv_lista.json'))
    if os.path.exists('robo/verbena_lista.json'):
        import verbena;FE=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};L+=[verbena.ficha(f,FE.get(f['arq'],{})) for f in json.load(open('robo/verbena_lista.json'))]
    if os.path.exists('robo/ieses_lista.json'):L+=json.load(open('robo/ieses_lista.json'))
    for f in L:          # a FGV pôs o nome do concurso no lugar do tribunal
        if f['org'].startswith('Ingresso na Atividade Notarial'):f['org']='Tribunal de Justiça de Santa Catarina';f['nome']=f"{f['banca']}, {f['ano']}, {f['org']}, {f['cargo']}"
    for f in L:          # o estado que está no nome do órgão vale para o filtro
        if f.get('uf') in(None,'','Nacional') and nomes.estado(f['org']):f['uf']=nomes.estado(f['org'])
    LI=json.load(open('robo/pdf_limpo.json')) if os.path.exists('robo/pdf_limpo.json') else {}
    # pente fino: prova que nunca esteve no site só entra sem nenhum defeito; enquanto isso espera em robo/espera_novas.txt
    PR=[];JN=json.load(open('questoes/numeros.json')) if os.path.exists('questoes/numeros.json') else {};FX=json.load(open('robo/auto_feitas.json')) if os.path.exists('robo/auto_feitas.json') else {};ES=[];nl=[]
    import conserta
    for p in L:
        s=f"questoes/{p['arq']}.json"
        if os.path.exists(s):
            try:D=conserta.pente(p['arq'],json.load(open(s))['itens'],FX.get(p['arq'],{}).get('n') or 0)
            except Exception as e:D=['conferência não rodou: '+repr(e)[:120]]
            if D and p['arq'] in JN:PR.append(f"{p['arq']} | {len(D)} | "+'; '.join(D[:40]))
            elif D:ES.append(f"{p['arq']} | {p.get('nome','')} | {len(D)} defeitos: "+'; '.join(D[:12]))
            if D and p['arq'] not in JN:continue
        nl.append(p)
    from collections import Counter
    CT=Counter(re.sub(r'\d+','N',re.sub(r'^#\d+ ','',re.sub(r'\[.*\]','',d))) for l in PR for d in l.split(' | ',2)[2].split('; '))
    open('robo/pente_rel.txt','w').write(f'{len(PR)} provas do site com algo a olhar\n'+'\n'.join(f'{n} {k}' for k,n in CT.most_common())+'\n\n'+'\n'.join(PR))
    L=nl;open('robo/espera_novas.txt','w').write(f'{len(ES)} provas novas esperando correção\n'+'\n'.join(ES));diz('pente fino:',len(ES),'provas novas em espera')
    for p in L:
        if p['arq'] in LI:p['pdf']=LI[p['arq']]
        import nomes;o=nomes.IGUAL.get(p['org'])
        if o:p['nome']=p['nome'].replace(p['org'],o);p['org']=o
        s=f"questoes/{p['arq']}.json"
        if os.path.exists(s):ix.append({k:v for k,v in p.items() if k not in('n','tipo','gab','partes','ini','olha','v','geral','pula','just','ok','gabs','ler','gd')}|{'total':len(json.load(open(s))['itens'])})
    # prova em dois cadernos: a ficha da específica diz qual caderno básico a completa
    try:
        import basica
        C,F=basica.casa(ix,{p['arq']:[q['n'] for q in json.load(open(f"questoes/{p['arq']}.json"))['itens']] for p in ix if p['banca']=='Cebraspe'},{p['arq']:p.get('gd') or '' for p in L})
        for p in ix:
            if p['arq'] in C:p['bas']=C[p['arq']]
        open('robo/basica_rel.txt','w').write(f'{len(C)} provas completadas com o caderno básico; {len(F)} sem par\n'+'\n'.join(F));diz('básicas:',len(C),'casadas;',len(F),'sem par')
    except Exception as e:diz('básicas: não rodou',repr(e)[:200])
    # número fixo de cada questão (Q100201): a prova ganha uma faixa de 200 e nunca mais muda; questão = faixa + número no caderno
    NU=json.load(open('questoes/numeros.json')) if os.path.exists('questoes/numeros.json') else {};pr=NU.pop('_',100000)
    for p in sorted(ix,key=lambda p:(p['ano'],p.get('dt') or '',p['arq'])):
        if p['arq'] not in NU:
            mx=max([q['n'] for q in json.load(open(f"questoes/{p['arq']}.json"))['itens']] or [1]);NU[p['arq']]=pr;pr+=200*max(1,-(-mx//200))
        p['b']=NU[p['arq']]
    json.dump(NU|{'_':pr},open('questoes/numeros.json','w'),indent=0)
    # resumo leve para os filtros: o texto de cada prova só é baixado quando a questão aparece na tela
    import unicodedata;GR={};QT={};TD=0
    nk=lambda x:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',x.lower()).encode('ascii','ignore').decode())
    for p in ix:
        for q in json.load(open(f"questoes/{p['arq']}.json"))['itens']:
            k=nk(' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]));QT[p['arq'],q['n']]=k=hashlib.sha1(f"{p['banca']}|{p['ano']}|{q.get('c')}|{q.get('anu')}|{k}".encode()).hexdigest() if len(k)>50 and not q.get('im') else (p['arq'],q['n']);GR[k]=GR.get(k,0)+1
    GN={k:i for i,k in enumerate(k for k,n in GR.items() if n>1)};TD=len(GR)
    MS=[];SS=[];pos=lambda l,x:l.index(x) if x in l else (l.append(x) or len(l)-1);RZ=[]
    for p in ix:RZ.append([[q['n'],pos(MS,q.get('m') or materia.DUV),pos(SS,q['s']) if q.get('s') else -1,(1 if q.get('anu') else 0)|(2 if q.get('des') else 0)|(4 if q.get('com') else 0)|(8 if q.get('o') else 0)]+([GN[QT[p['arq'],q['n']]]] if QT[p['arq'],q['n']] in GN else []) for q in json.load(open(f"questoes/{p['arq']}.json"))['itens']])
    json.dump({'m':MS,'s':SS,'p':{p['arq']:z for p,z in zip(ix,RZ)}},open('questoes/resumo.json','w'),ensure_ascii=False,separators=(',',':'))
    CA={}
    CP={p['arq']:p.get('car') or p['cargo'] for p in ix}
    for (a,_),k in QT.items():CA.setdefault(CP[a],set()).add(k)
    json.dump({'q':TD,'p':len(ix),'car':sorted(([c,len(v)] for c,v in CA.items()),key=lambda x:-x[1])},open('questoes/total.json','w'),ensure_ascii=False)
    json.dump({'provas':ix},open('questoes/indice.json','w'),ensure_ascii=False,indent=0)
    diz('TOTAL',sum(p['total'] for p in ix),'questões em',len(ix),'provas; sem contar a mesma questão duas vezes:',TD)
VER='3'   # mude quando a leitura mudar: refaz todas as provas
if __name__=='__main__':
    import hashlib,materia
    os.makedirs('questoes',exist_ok=True);ix=[];subprocess.run('rm -rf robo/provas_txt robo/diag.txt',shell=True)
    FE=json.load(open('robo/feitas.json')) if os.path.exists('robo/feitas.json') else {};NV={}
    L=json.load(open('robo/provas_lista.json'))
    for p in L:
        p0=json.dumps({k:v for k,v in p.items() if k!='dt'},sort_keys=True);s=f"questoes/{p['arq']}.json";c=f"robo/com-{p['arq']}.json"
        h=hashlib.sha1((VER+p0+(open(c).read() if os.path.exists(c) else '')).encode()).hexdigest()[:12]
        if FE.get(p['arq'])==h and os.path.exists(s):diz(p['arq'],'sem mudança');continue
        try:
            I=le(p)
            if I:NV[p['arq']]=(I,h)
        except Exception as e:diz('ERRO',p['arq'],repr(e)[:300])
    sem=[a for a,(I,_) in NV.items() if any(not q.get('m') for q in I)]
    # primeiro grava as comentadas: elas também servem de treino
    for a,(I,h) in NV.items():
        if a not in sem:json.dump({'itens':I},open(f'questoes/{a}.json','w'),ensure_ascii=False,separators=(',',':'));FE[a]=h
    if sem:
        try:
            LIM,M=materia.treina(diz)
            for a in sem:
                I,h=NV[a];d=0
                FD=[materia.outra(materia.txt(q)) for q in I]
                for i,(q,(m,c)) in enumerate(zip(I,M.diz([materia.txt(q) for q in I]))):
                    if q.get('m'):continue
                    viz=sum(1 for x in FD[max(0,i-3):i+4] if x)   # no meio de matéria que não é Direito, não arrisca
                    q['m']=FD[i] or (m if c>=LIM and viz<3 else materia.DUV);d+=q['m']==materia.DUV
                diz(a,'| disciplina dada pelo robô;',d,'em conferência de',len(I));diz('   ',' '.join(f"{q['n']}:{''.join(w[0] for w in q['m'].replace('Direito ','').split()) if q['m']!=materia.DUV else '?'}" for q in I))
                json.dump({'itens':I},open(f'questoes/{a}.json','w'),ensure_ascii=False,separators=(',',':'));FE[a]=h
        except Exception as e:
            import traceback;diz('ERRO disciplinas',traceback.format_exc()[-900:])
    json.dump(FE,open('robo/feitas.json','w'),indent=0);indice()
    open('robo/rel_provas.txt','w').write('\n'.join(R))
