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
def palavras(pdf):
    """[(largura, [(x0,y0,x1,y1,texto)])] por página."""
    x=subprocess.run(['pdftotext','-bbox','-enc','UTF-8',pdf,'-'],capture_output=True,text=True).stdout
    return [(float(m[1]),[(*map(float,w[:4]),html.unescape(w[4])) for w in re.findall(r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>',m[2])]) for m in re.finditer(r'<page width="([\d.]+)"[^>]*>(.*?)</page>',x,re.S)]
def linhas(P):
    P=sorted(P,key=lambda w:((w[1]+w[3])/2,w[0]));o=[]
    for w in P:
        y=(w[1]+w[3])/2
        if o and abs(o[-1][0]-y)<4.5:o[-1][1].append(w)
        else:o.append([y,[w]])
    return [(y,sorted(l)) for y,l in o]
CAB=re.compile(r'^\W*(CEBRASPE|CESPE)\b.*(Aplica|Edital)',re.I)
def colunas(pdf):
    """Colunas do caderno, em ordem de leitura, a partir do título da prova objetiva."""
    ok=False
    for W,P in palavras(pdf):
        L=linhas(P);y0=0
        for y,l in L:
            t=' '.join(w[4] for w in l)
            if CAB.search(t) or re.search(r'^\W*Espaço livre\W*$',t,re.I):P=[w for w in P if w not in l]
            if not ok and re.search(r'^\W*(PROVAS? OBJETIVAS?|CONHECIMENTOS ESPEC[ÍI]FICOS)\W*$',t) and re.search(r'--',t):ok=True;y0=y+3
        if not ok:continue
        P=[w for w in P if (w[1]+w[3])/2>y0]
        for c in(0,1):
            C=[w for w in P if ((w[0]+w[2])/2>=W/2)==bool(c)]
            if C:yield linhas(C)
def junta(a,b):return a+b if re.search(r'\w-$',a) and re.match(r'[a-zà-ú]',b) else (a+' '+b).strip()
def itens_ce(pdf,N):
    n=0;I=[];cmd=[];cur=None;rec=0
    for col in colunas(pdf):
        xs=sorted(l[0][0] for _,l in col);L=xs[max(0,len(xs)//25)];L=min(x for x in xs if x>L-3)
        for y,l in col:
            x=l[0][0]-L;t=' '.join(w[4] for w in l)
            if x<7 and l[0][4]==str(n+1) and (len(l)==1 or l[1][0]-l[0][2]>1.5) and n<N:
                n+=1;cur={'n':n,'tx':'\n'.join(cmd),'q':' '.join(w[4] for w in l[1:])};I.append(cur)
                if len(l)>1:rec=l[1][0]-L
                continue
            if cur is not None and x>7 and (not rec or abs(x-rec)<5):cur['q']=junta(cur['q'],t);continue
            if cur is not None:cur=None;cmd=[]
            if not cmd or x>7:cmd.append(t)
            else:cmd[-1]=junta(cmd[-1],t)
    return I
def gabarito(pdf):
    t=subprocess.run(['pdftotext','-layout','-enc','UTF-8',pdf,'-'],capture_output=True,text=True).stdout;g={}
    for a,b in re.findall(r'^\s*Item\s+([\d ]+)\n\s*Gabarito\s+([A-EX ]+)$',t,re.M):
        a,b=a.split(),b.split();assert len(a)==len(b),(a,b);g.update(zip(map(int,a),b))
    return g,bool(re.search('DEFINITIVO',t))
def le(p):
    for k in('pdf','gab'):open(f'/tmp/{k}.pdf','wb').write(baixa(p[k]))
    t=re.sub(r'\s+',' ',subprocess.run(['pdftotext','-enc','UTF-8','/tmp/pdf.pdf','-'],capture_output=True,text=True).stdout)
    av=next((m for m in re.finditer(r'[^.!]{0,60}\breprodução\b[^.]{0,120}\.',t) if re.search(r'material|caderno|didátic|citada|desta prova|total ou parcial',m[0],re.I)),None);diz(p['arq'],'| aviso da banca:',av[0].strip() if av else 'nenhum')
    if av and re.search(r'proibid|vedad',av[0],re.I):diz('  A BANCA PROÍBE A REPRODUÇÃO: não publicada');return None
    I=itens_ce('/tmp/pdf.pdf',p['n']);g,df=gabarito('/tmp/gab.pdf');e=[]
    if len(I)!=p['n']:e.append(f"{len(I)} itens de {p['n']}")
    if len(g)!=p['n']:e.append(f'gabarito com {len(g)}')
    if not df:e.append('gabarito não é o definitivo')
    for q in I:
        if len(q['q'])<30 or not re.search(r'[.?!”"]$',q['q']):e.append(f"item {q['n']}: {q['q'][-60:]!r}")
        if not re.search(r'julgue|assinale',q['tx'],re.I):e.append(f"item {q['n']}: comando {q['tx'][-60:]!r}")
    f=f"robo/com-{p['arq']}.json";C=json.load(open(f)) if os.path.exists(f) else {}
    for q in I:
        x=g.get(q['n']);q.update(anu=1,c=None) if x=='X' else q.update(c={'C':0,'E':1}[x])
        c=C.get(str(q['n']));c and q.update(c)
    diz('  ',len(I),'itens;',sum(1 for q in I if q.get('anu')),'anulados;',sum(1 for q in I if q.get('com')),'comentados; problemas:',e or 'nenhum')
    return None if e else I
if __name__=='__main__':
    os.makedirs('questoes',exist_ok=True);ix=[]
    subprocess.run('rm -rf robo/provas_txt',shell=True)
    for p in json.load(open('robo/provas_lista.json')):
        s=f"questoes/{p['arq']}.json"
        try:
            I=le(p)
            if I:json.dump({'itens':I},open(s,'w'),ensure_ascii=False,separators=(',',':'))
        except Exception as e:diz('ERRO',p['arq'],repr(e)[:300])
        if os.path.exists(s):ix.append({k:v for k,v in p.items() if k not in('n','tipo','gab')}|{'total':p['n']})
    json.dump({'provas':ix},open('questoes/indice.json','w'),ensure_ascii=False,indent=0)
    open('robo/rel_provas.txt','w').write('\n'.join(R))
