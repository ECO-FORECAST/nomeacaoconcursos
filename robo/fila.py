"""Segunda parte da fila: para os cadernos com muita matéria jurídica (robo/fila.txt), lê no gabarito definitivo o nome do cargo.
Escreve robo/fila_cargos.txt e robo/fila_pares.txt. Não publica nada. A busca completa está em fila_busca.py."""
import json,re,subprocess,time,urllib.request
import runpy;runpy.run_path('robo/fila_busca.py')   # primeiro procura os cadernos dos concursos de fila_eventos.json
EV=set(json.load(open('robo/fila_eventos.json')))
UA='NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'
def pega(u,t=60):
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t) as r:return r.read()
def texto(c,a):
    time.sleep(1);b=pega(f'https://cdn.cebraspe.org.br/concursos/{c}/arquivos/{urllib.request.quote(a)}',90);open('/tmp/f.pdf','wb').write(b)
    return subprocess.run(['pdftotext','-layout','/tmp/f.pdf','-'],capture_output=True,text=True).stdout
O=[]
for l in open('robo/fila.txt'):
    c=l.rstrip('\n').split('|')
    if len(c)<8 or c[0] not in EV or not c[4].isdigit() or int(c[4])<18:continue
    try:
        t=texto(c[0],c[2]);L=[re.sub(r'\s+',' ',x).strip() for x in t.split('\n')];L=[x for x in L if x]
        cab=[x for x in L[:24] if not re.fullmatch(r'[\dA-EXCO*\s]+|(Item|Quest|Gabarito)\b[\s\dA-E]*.*|Obs.*',x)][:7]
        num=[int(x) for x in re.findall(r'\b\d{1,3}\b',' '.join(x for x in L if re.match(r'(Item|Quest)',x)))]
        O.append('|'.join([c[0],c[1],c[2],c[4],c[6],f'{min(num)}-{max(num)}' if num else '?',c[3][-70:],' ~ '.join(cab)[:330].replace('|','/')]))
    except Exception as e:O.append('|'.join(c[:3]+[c[4],c[6],'erro '+repr(e)[:80]]))
open('robo/fila_cargos.txt','w').write('\n'.join(O));print(len(O))
P=[]
for l in open('robo/fila_erros.txt'):
    if l.strip():P.append(l.strip()[:700])
open('robo/fila_pares.txt','w').write('\n'.join(P))
