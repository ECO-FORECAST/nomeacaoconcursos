"""Súmulas e normas da OAB, sempre lidas na página do próprio tribunal ou da OAB."""
import re,os,json,time,sys,subprocess,io,unicodedata
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
PDF={'stj':'https://scon.stj.jus.br/docs_internet/jurisprudencia/tematica/download/SU/Verbetes/VerbetesSTJ.pdf','tst':'https://www.tst.jus.br/documents/d/guest/livro-precedentes-trabalhistas-v182025',
     'ced':'https://www.oab.org.br/publicacoes/AbrirPDF?LivroId=0000004085','rgoab':'https://www.oab.org.br/publicacoes/AbrirPDF?LivroId=0000004095'}
HTM={'tse':'https://www.tse.jus.br/legislacao/codigo-eleitoral/sumulas/sumulas-do-tse','stm':'https://www.stm.jus.br/servicos-stm/juridico/sumulas'}
def baixa(g,u):
    """primeiro como programa comum; se o site recusar, pelo próprio navegador do robô"""
    try:import pypdf,requests
    except ImportError:
        subprocess.run([sys.executable,'-m','pip','install','-q','pypdf','requests'],check=True);import pypdf,requests
    b=b'';er=[]
    try:
        q=requests.get(u,timeout=90,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'});er.append(q.status_code);b=q.content if q.ok else b''
    except Exception as e:er.append(repr(e)[:80])
    if b[:4]!=b'%PDF':
        try:q=g.request.get(u,timeout=90000);er.append(q.status);b=q.body()
        except Exception as e:er.append(repr(e)[:80])
    if b[:4]!=b'%PDF':raise RuntimeError(f'não é PDF: {er} {b[:60]!r}')
    return '\n'.join(p.extract_text() or '' for p in pypdf.PdfReader(io.BytesIO(b)).pages)
def bruto(g,rel):
    os.makedirs('robo/bruto',exist_ok=True)
    for k,u in PDF.items():
        try:t=baixa(g,u);open(f'robo/bruto/{k}.txt','w').write(t);rel.append(f'BRUTO {k}: {len(t)} letras')
        except Exception as e:rel.append(f'BRUTO {k}: {e!r}'[:300])
    for k,u in HTM.items():
        try:
            r=g.goto(u,wait_until='domcontentloaded');time.sleep(3);t=g.evaluate('()=>document.body.innerText');open(f'robo/bruto/{k}.txt','w').write(t);rel.append(f'BRUTO {k}: {r.status} {len(t)} letras')
        except Exception as e:rel.append(f'BRUTO {k}: {e!r}'[:300])
B='https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base='
FIM=re.compile(r'^\s*(Precedentes? |Jurisprud[eê]ncia |Teses? |Observa[cç]|Data de|Aprova[cç]|Reda[cç][aã]o|Legisla[cç]|Para informa|Mapa do Site|Fonte)',re.I)
def stf(g,base,rel,limite):
    """lista de súmulas e situação de cada uma; o texto fica guardado e é relido aos poucos"""
    c=f'robo/stf_{base}.json';C=json.load(open(c)) if os.path.exists(c) else {}
    r=g.goto(B+str(base),wait_until='domcontentloaded');time.sleep(1)
    I=g.evaluate('''()=>[...document.querySelectorAll('a[href*="sumula="]')].map(a=>[a.textContent.replace(/\\s+/g,' ').trim(),a.href])''');L={}
    for t,u in I:
        m=re.match(r'S[uú]mula (?:Vinculante )?(\d+)\s*(?:\((.+)\))?$',t)
        if m:L[m[1]]=(u,(m[2] or '').strip())
    N=[int(n) for n in L];f=[n for n in range(1,max(N,default=0)+1) if n not in N]
    if not N or f:rel.append(f'STF {base}: lista com falha {r.status} {len(N)} {f[:10]}');return None
    ordem=sorted(L,key=lambda n:(n in C and C[n]['s']==L[n][1],C.get(n,{}).get('d',''),int(n)));er=0
    for n in ordem[:limite]:
        try:
            g.goto(L[n][0],wait_until='domcontentloaded');T=[x.strip() for x in g.evaluate('()=>document.body.innerText').split('\n') if x.strip()]
            i=next(i for i,x in enumerate(T) if re.match(r'S[uú]mula (Vinculante )?'+n+r'\b',x));t=[]
            for x in T[i+1:]:
                if FIM.match(x):break
                t.append(re.sub(r'\s+',' ',x))
            if t and t[0].startswith('(') and len(t[0])<40:t=t[1:]
            if len(' '.join(t))<20:raise ValueError('curto '+str(T[i:i+4])[:150])
            d=next((x for x in T if x.startswith('Data de publicação do enunciado')),'')
            C[n]=dict(t=t,s=L[n][1],p=re.sub(r'\s+',' ',d),d=time.strftime('%Y-%m-%d'))
        except Exception as e:
            er+=1;rel.append(f'STF {base} súmula {n}: {e!r}'[:200])
            if er>8:break
        time.sleep(.6)
    json.dump(C,open(c,'w'),ensure_ascii=False,separators=(',',':'))
    rel.append(f'STF {base}: {len(L)} na lista, {len(C)} com texto, situações: '+', '.join(f'{n} {s[1]}' for n,s in L.items() if s[1])[:600])
    return {n:C.get(n) for n in L}
def main(g,S,rel,tok):
    if 'bruto' in tok:bruto(g,rel)
    if not tok or 'sum' in tok or 'sumteste' in tok:
        for base in(26,30):
            try:stf(g,base,rel,6 if 'sumteste' in tok else 900)
            except Exception as e:rel.append(f'STF {base}: {e!r}'[:300])
