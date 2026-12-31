"""Diz a disciplina de cada questão que ainda não tem comentário. Aprende com as nossas questões já conferidas,
com os artigos do vade-mécum e com os julgados do STJ e do STF, que já vêm com o ramo do Direito."""
import json,glob,re,os
import numpy as np
A,C,V,E,PC,I,L,P,PP,K,S,F,T,H,B,M,TR,CO,EL=('Direito Administrativo','Direito Constitucional','Direito Civil','Direito Empresarial','Direito Processual Civil','Direito Internacional e Cooperação Penal','Legislação Penal Especial','Direito Penal','Direito Processual Penal','Criminologia','Direito Previdenciário','Direito Financeiro','Direito Tributário','Direitos Humanos','Direito Ambiental','Medicina Legal','Direito do Trabalho','Direito do Consumidor','Direito Eleitoral')
DUV='Disciplina em conferência'
LEIS={A:'l14133 l8429 l8112 l9784 l12846 l8987 l11079 l11107 l9637 l9790 l13019 dl200 dl3365 l13848 l14735 l13303 l12813 l13460 l9074',C:'cf adct l9868 l9882 l1079 l13300 l11417 l12562 l12016 l4717',V:'cc dl4657 l8245 l6015 l9610 l6766',E:'l11101 l6404 l9279 l7357 d57663 l8934 lc123 l5474',PC:'cpc l7347 l12153 l9307 l13140',I:'d5015 d5687 l13445 l9474 d4388 d154 d3413 d8767 d7030 d50215',L:'l7210 l11343 l11340 l8072 l12850 l13869 l9455 l7716 l9613 l9296 l12037 desarm l8137 l7492 l1521 dl201 l13260 l9099 l14344 ctb dl3688 l10741 l8069 l15358 l12694 l9807 l12594 l13431',P:'cp',PP:'cpp l12830 l7960',S:'l8213 l8212 l8742',F:'lc101 l4320 l10028',T:'ctn lc87 lc116 l6830 l8397 d70235',H:'d678 d592 d591 d40 d4377 d1973 d65810 d6949 dudh d10932',B:'cfl l9605 l6938 l9985 lc140 l9433 l11428 d6514 l12305',TR:'clt',CO:'cdc',EL:'ce l9504 lc64 l9096'}
RAMO={'administrativo':A,'constitucional':C,'civil':V,'empresarial':E,'processual civil':PC,'internacional':I,'penal':P,'processual penal':PP,'previdenciario':S,'financeiro':F,'tributario':T,'ambiental':B,'do consumidor':CO,'eleitoral':EL,'do trabalho':TR,'falimentar':E,'marcario':E}
ESP=re.compile(r'11\.343|tr[áa]fico|entorpecente|Lei de Drogas|Maria da Penha|11\.340|execu[çc][ãa]o penal|7\.210|Lavagem|9\.613|organiza[çc][ãa]o criminosa|12\.850|8\.072|hediond|arma de fogo|10\.826|Estatuto da Crian[çc]a|8\.069|8\.137|7\.492|7\.716|9\.455|abuso de autoridade|13\.869|remi[çc][ãa]o|progress[ãa]o de regime|falta grave|9\.099|9\.296',re.I)
sem=lambda s:__import__('unicodedata').normalize('NFD',s.lower()).encode('ascii','ignore').decode()
txt=lambda q:re.sub(r'https?\s*:\s*/\s*/\s*\S+|\bwww\.\S+',' ',' '.join([q.get('tx') or '',q['q'],*(q.get('o') or [])]),flags=re.I)
OUTRAS=[(n,re.compile(x,re.I)) for n,x in (
('Informática',r'\b(?:Windows|Microsoft|MS Office|Excel|PowerPoint|LibreOffice|Linux|Google Chrome|Mozilla|Outlook|malware|ransomware|phishing|firewall|antiv[íi]rus|SQL|TCP|intranet|planilha eletrônica|correio eletrônico|computação em nuvem|sistema operacional|big data|machine learning|aprendizado de máquina)\b'),
('Raciocínio Lógico',r'tabela[- ]verdade|proposi[çc][ãa]o (?:P|Q|R)\b|proposi[çc][õo]es (?:P|Q|l[óo]gicas)|senten[çc]as? l[óo]gicas?|racioc[íi]nio l[óo]gico|logicamente equivalente'),
('Contabilidade',r'balan[çc]o patrimonial|ativo circulante|ativo n[ãa]o circulante|lan[çc]amento cont[áa]bil|MCASP|PCASP|patrim[ôo]nio l[íi]quido|demonstra[çc][ãa]o (?:do resultado|das varia[çc][õo]es)|varia[çc][õo]es patrimoniais|regime de compet[êe]ncia cont'),
('Auditoria e Controle',r'NBC T|INTOSAI|ISSAI|pap[ée]is de trabalho|risco de auditoria|achados? de auditoria|\bCOSO\b|auditoria (?:interna|operacional|governamental|de conformidade|independente)|procedimentos? de auditoria'),
('Administração Geral e Pública',r'teoria (?:cl[áa]ssica da administra|das rela[çc][õo]es humanas|geral da administra)|administra[çc][ãa]o cient[íi]fica|gest[ãa]o de pessoas|gest[ãa]o por compet[êe]ncias|planejamento estrat[ée]gico|balanced scorecard|clima organizacional|cultura organizacional|departamentaliza|comportamento organizacional|ciclo PDCA|gest[ãa]o de projetos|gest[ãa]o de processos|avalia[çc][ãa]o de desempenho por|an[áa]lise SWOT|recrutamento e sele[çc][ãa]o|gest[ãa]o da qualidade|governan[çc]a corporativa'),
('Arquivologia',r'arquivolog|arquiv[íi]stic|tabela de temporalidade|arquivos? (?:corrente|intermedi[áa]rio|permanente)|gest[ãa]o de documentos'),
('Estatística',r'desvio[- ]padr[ãa]o|vari[âa]ncia|distribui[çc][ãa]o normal|teste de hip[óo]tese|intervalo de confian[çc]a|vari[áa]vel aleat[óo]ria'))]
def outra(t):
    """Matérias que não são Direito, só quando o termo é inconfundível. Citou lei ou jurisprudência, fica para o modelo."""
    if re.search(r'C[óo]digo de Tr[âa]nsito|\bCTB\b|\bCONTRAN\b|\bRENAVAM\b|\bCNH\b|Sistema Nacional de Tr[âa]nsito',t) and not re.search(r'crime|homic[íi]dio|les[ãa]o corporal|criminal|delito|\bdolos',t,re.I):return 'Legislação de Trânsito'
    if re.search(r'\bLei (?:n\.?º? ?)?\d|\bSTF\b|\bSTJ\b|Constitui[çc][ãa]o Federal|C[óo]digo (?:Penal|Civil|de Processo)|jurisprud',t):return ''
    return next((n for n,x in OUTRAS if x.search(t)),'')
def corpus():
    X=[];Y=[];W=[]
    for m,ids in LEIS.items():
        for i in ids.split():
            f=f'lei-{i}.json'
            if not os.path.exists(f):continue
            n=0
            for a in json.load(open(f))['itens']:
                t=a.get('t');t=' '.join(t) if isinstance(t,list) else str(t or '')
                if a.get('n') and len(t)>60 and n<900:X.append(re.sub(r'\([^)]*(?:Reda|Inclu|Vide|Vig|Revog)[^)]*\)','',(a.get('r') or '')+' '+t)[:1500]);Y.append(m);W.append(.5);n+=1
    N={}
    for f in sorted(glob.glob('julgados/a-*.json'),reverse=True):
        for j in json.load(open(f)):
            r=[RAMO.get(re.sub(r'^direito ','',sem(x))) for x in j.get('r') or []]
            if len(r)!=1 or not r[0]:continue
            t=' '.join([j.get('t') or '',*(j.get('d') or []),(j.get('b') or '')[:900]]);m=r[0]
            if m==P and ESP.search(t):m=L
            N[m]=N.get(m,0)+1
            if N[m]<=900 and len(t)>80:X.append(t);Y.append(m);W.append(.6)
    return X,Y,W
def nossas():
    R=[]
    for f in sorted(glob.glob('robo/com-*.json')):
        a=f[9:-5];g=next((x for x in(f'questoes/{a}.json',f'robo/espera/{a}.json') if os.path.exists(x)),None)
        if not g:continue
        c=json.load(open(f));q=json.load(open(g));q=q['itens'] if isinstance(q,dict) else q;R.append((a,[(txt(x),c[str(x['n'])]['m']) for x in q if str(x['n']) in c]))
    return R
class Mod:
    def __init__(s,X,Y,W):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        s.v=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,strip_accents='unicode',min_df=2,max_df=.4,token_pattern=r'(?u)\b[^\W_][\w.]+\b');Z=s.v.fit_transform(X)
        s.c=LogisticRegression(C=20,max_iter=400,class_weight='balanced').fit(Z,Y,sample_weight=W)
    def diz(s,TX,muda=2.2):
        """As questões vêm em blocos por disciplina: a vizinha ajuda a decidir (Viterbi, ida e volta para a certeza)."""
        E=s.c.predict_log_proba(s.v.transform(TX))*.9;n,k=E.shape;A=np.full((k,k),-muda-np.log(k));np.fill_diagonal(A,0)
        A-=np.logaddexp.reduce(A,1,keepdims=True);f=np.zeros((n,k));b=np.zeros((n,k));f[0]=E[0]
        for i in range(1,n):f[i]=E[i]+np.logaddexp.reduce(f[i-1][:,None]+A,0)
        for i in range(n-2,-1,-1):b[i]=np.logaddexp.reduce(A+E[i+1]+b[i+1],1)
        g=f+b;g=np.exp(g-np.logaddexp.reduce(g,1,keepdims=True));return[(s.c.classes_[j],float(p[j])) for p in g for j in[int(p.argmax())]]
def treina(diz):
    X,Y,W=corpus();N=nossas();diz('disciplinas: corpus',len(X),'textos; questões conferidas',sum(len(q) for _,q in N))
    R=[];lim=1.01
    ch=str(sum(len(q) for _,q in N))+'/'+str(len(X)//500);FL='robo/materia.json';ja=json.load(open(FL)) if os.path.exists(FL) else {}
    if ja.get('ch')==ch:lim=ja['lim'];diz('   certeza mínima já medida:',lim)
    elif len(N)>2:
        from collections import Counter
        er=Counter()
        for a,q in N:
            O=[x for b,r in N if b!=a for x in r];m=Mod(X+[t for t,_ in O],Y+[y for _,y in O],W+[2.]*len(O))
            for (t,y),(p,c) in zip(q,m.diz([t for t,_ in q])):R.append((c,p==y));p!=y and er.update([y+' > '+p])
        diz('   teste (cada prova conferida fora do treino): acerto',f'{sum(o for _,o in R)/len(R):.1%}','|',' '.join(f'certeza>={k}: {sum(o for c,o in R if c>=k)/max(1,sum(c>=k for c,_ in R)):.1%} em {sum(c>=k for c,_ in R)/len(R):.0%};' for k in(.6,.8,.9,.95,.99)));diz('   trocas:',er.most_common(14))
    if R:lim=next((k for k in(.5,.6,.7,.8,.9,.95,.98,.99,.995) if sum(c>=k for c,_ in R)>30 and sum(o for c,o in R if c>=k)/sum(c>=k for c,_ in R)>=.93),1.01)
    diz('   certeza mínima para dar a disciplina:',lim)
    if R:json.dump({'ch':ch,'lim':lim},open(FL,'w'))
    O=[x for _,r in N for x in r];return lim,Mod(X+[t for t,_ in O],Y+[y for _,y in O],W+[2.]*len(O))
