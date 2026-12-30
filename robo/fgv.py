"""Robô das provas da FGV: por enquanto só mostra como a página, o caderno e o gabarito são por dentro."""
import sys,re,os,html,json,time,urllib.request,urllib.parse
sys.path.insert(0,'robo');import provas
B='https://conhecimento.fgv.br'
def pega(u):
    time.sleep(1.5);return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':provas.UA}),timeout=60).read()
O=[]
p=pega(B+'/concursos?page=2').decode('utf8','ignore');L=re.findall(r'href="([^"]*/concursos?/[^"/]+)"[^>]*>(.*?)</a>',p,re.S);O.append('PAG2: '+' | '.join(a+' = '+re.sub(r'<[^>]+>|\s+',' ',b).strip()[:80] for a,b in L)[:3500])
for c in('alema23','csjt23','tjmsjuiz23','tcees22'):
    try:t=pega(B+'/concursos/'+c).decode('utf8','ignore')
    except Exception as e:O.append(c+repr(e));continue
    i=[m.start() for m in re.finditer(r'\.pdf',t)];O.append(f'\n### {c} {len(i)} pdfs; título: '+' '.join(re.findall(r'<title>(.*?)</title>|<h1[^>]*>(.*?)</h1>',t,re.S)[0])[:200])
    k=next((m.start() for m in re.finditer(r'(?i)tipo[-_ ]?1[^"]*\.pdf',t)),0);O.append(re.sub(r'[ \t]+',' ',t[max(0,k-3500):k+2500]))
    g=[(a,re.sub(r'<[^>]+>|\s+',' ',b).strip()) for a,b in re.findall(r'href="([^"]+\.pdf)"[^>]*>(.*?)</a>',t,re.S|re.I)];O.append('GAB: '+' | '.join(f'{a} = {b[:90]}' for a,b in g if re.search('gabarito',a+b,re.I)))
    x=[a for a,b in g if re.search(r'tipo[-_ ]?1\.pdf',a,re.I)][:1]+[a for a,b in g if re.search('gabarito',a+b,re.I) and re.search('defini|final',a+b,re.I)][:1]
    for n,u in enumerate(x):
        try:open('/tmp/x.pdf','wb').write(pega(urllib.parse.urljoin(B,u)))
        except Exception as e:O.append(u+repr(e));continue
        if 'abarito' in u:
            import subprocess;O.append(subprocess.run(['pdftotext','-layout','/tmp/x.pdf','-'],capture_output=True,text=True).stdout[:3500]);continue
        P=provas.palavras('/tmp/x.pdf');O.append(f'CADERNO {u} páginas {len(P)}')
        for pg in(0,1,2,3,4,len(P)-2):
            if pg<len(P):
                W,ws=P[pg];O.append(f'-- pág {pg+1} W{W}')
                for y,l in provas.linhas(ws)[:200 if pg in(2,3) else 25]:O.append(f'{y:.0f}|'+' '.join((f'<{w[0]:.0f},{w[3]-w[1]:.0f}>' if i==0 or w[0]-l[i-1][2]>9 else '')+w[4] for i,w in enumerate(l)))
open('robo/fgv_diag.txt','w').write('\n'.join(O))
