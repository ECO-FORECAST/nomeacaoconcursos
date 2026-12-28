"""Robô das provas: lê a página oficial de cada concurso na banca, baixa provas e gabaritos definitivos
e guarda o texto. Só páginas públicas da banca; se a banca recusar, anota no relatório e segue adiante."""
import json,os,re,subprocess,time,urllib.request,html,unicodedata
UA='NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'
L=json.load(open('robo/provas_lista.json'));R=[];D='robo/provas_txt';os.makedirs(D,exist_ok=True)
def diz(*a):
    s=' '.join(map(str,a));print(s,flush=True);R.append(s)
def baixa(u,t=60):
    time.sleep(2)
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t) as r:return r.read()
P=None
def pagina(u):
    """Página depois de montada (os links das provas entram por script)."""
    global P
    if P is None:
        from playwright.sync_api import sync_playwright
        P=sync_playwright().start().chromium.launch().new_page(user_agent=UA)
    r=P.goto(u,wait_until='domcontentloaded',timeout=60000);P.wait_for_timeout(5000)
    li=P.eval_on_selector_all('a[href]','a=>a.map(x=>[x.href,(x.innerText||x.textContent||"").trim().replace(/\\s+/g," ")])')
    return r.status if r else 0,li
def nome(s):
    s=unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z0-9]+','-',s).strip('-')[:80]
def texto(b,modo):
    open('/tmp/x.pdf','wb').write(b);return subprocess.run(['pdftotext',*modo,'-enc','UTF-8','/tmp/x.pdf','-'],capture_output=True,text=True).stdout
for u in L.get('descobrir',[]):
    try:
        st,li=pagina(u);c={}
        for h,t in li:
            m=re.search(r'cebraspe\.org\.br/concursos/([A-Za-z0-9_\-]+)/?$',h)
            if m:c[m[1]]=t[:140]
        diz('LISTA',u,st,len(li),'links;',len(c),'concursos');json.dump(c,open(f'{D}/lista-{nome(u)[-20:]}.json','w'),ensure_ascii=False,indent=0)
    except Exception as e:diz('ERRO',u,repr(e)[:200])
for c in L['cebraspe']:
    try:st,li=pagina(f'https://www.cebraspe.org.br/concursos/{c}')
    except Exception as e:diz('ERRO',c,repr(e)[:200]);continue
    li=[(h,t) for h,t in li if '.pdf' in h.lower()];diz('CONCURSO',c,st,len(li),'arquivos')
    for h,t in li:
        diz('  ',t[:130],'|',h)
    for h,t in li:
        n=nome(t+' '+h.rsplit('/',1)[-1])
        if not re.search(r'delegad',n) or not re.search(r'prova-objetiva|gab|justificativ|matriz|cargo-1',n) or re.search(r'edital|discursiv|padrao',n):continue
        try:
            b=baixa(h);x=texto(b,[]);y=texto(b,['-layout'])
            open(f'{D}/{c}-{n}.txt','w').write(h+'\n'+x);open(f'{D}/{c}-{n}.lay.txt','w').write(h+'\n'+y);diz('  LIDO',n,len(b),len(x))
        except Exception as e:diz('  ERRO',h,repr(e)[:200])
open('robo/rel_provas.txt','w').write('\n'.join(R))
