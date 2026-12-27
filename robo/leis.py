"""Busca leis no Planalto, separa artigo por artigo e só publica a que passa em todas as conferências."""
import json,re,os,sys,time,datetime,unicodedata,collections
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..');sys.path.insert(0,'robo')
import leis_parser as P
from leis_parser import AR,HD,prep,limpa,so,ler,aspas,key
B='https://www.planalto.gov.br/ccivil_03/'
JS='''()=>{const c=new Map(),risc=e=>{if(!e||e===document.body)return false;if(c.has(e))return c.get(e);const v=/^(STRIKE|S|DEL)$/.test(e.tagName)||getComputedStyle(e).textDecorationLine.includes('line-through')||risc(e.parentElement);c.set(e,v);return v};
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),N=[];while(w.nextNode())N.push(w.currentNode);
for(const n of N){const p=n.parentElement;if(!p||/^(SCRIPT|STYLE)$/.test(p.tagName))continue;if(n.data.trim()&&risc(p))n.data=' ⟦'+n.data.replace(/[⟦⟧]/g,'').replace(/\\s+/g,' ').trim()+'⟧ '}
return document.body.innerText}'''
SIG=re.compile(r'^\W*(Bras[ií]lia|Rio de Janeiro|Pal[aá]cio|Senado Federal|C[aâ]mara dos Deputados|Congresso Nacional|Belo Horizonte|Rio)\b.{0,110}(\d{4}|Independ|Rep[uú]blica)',re.I)
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def era(y):return next((f'_ato{a}-{b}/{y}' for a,b in((2004,2006),(2007,2010),(2011,2014),(2015,2018),(2019,2022),(2023,2026)) if a<=y<=b),None)
def urls(t,n,y):
    d=f'{n//1000}.{n%1000:03d}' if n>999 else str(n);e=era(y)
    if t=='C':return[f'leis/lcp/lcp{n}.htm',f'leis/lcp/lcp{n:03d}.htm']
    if t=='M':return[f'mpv/{n}.htm',f'mpv/antigas_2001/{n}.htm']
    if t=='I':return[f'decreto-lei/del{n:04d}.htm',f'decreto-lei/del{n}.htm',f'decreto-lei/1937-1946/del{n:04d}.htm',f'decreto-lei/1965-1988/del{n:04d}.htm']
    if t=='L':
        if e:return[f'{e}/lei/l{n}.htm',f'{e}/lei/L{n}.htm']
        a=[f'leis/l{n:04d}.htm',f'leis/{y}/l{n}.htm',f'leis/{y}/l{d}.htm',f'leis/leis_{y}/l{n}.htm']
        for i,f in((1930,1949),(1950,1969),(1970,1979),(1980,1988)):
            if i<=y<=f:a.append(f'leis/{i}-{f}/l{n:04d}.htm')
        if 1989<=y<=1994:a.append(f'leis/1989_1994/l{n}.htm')
        return a
    if e:return[f'{e}/decreto/d{n}.htm',f'{e}/decreto/D{n}.htm']
    a=[f'decreto/d{n:04d}.htm',f'decreto/{y}/d{n}.htm',f'decreto/{y}/d{d}.htm',f'decreto/antigos/d{n:04d}.htm']
    for i,f in((1930,1949),(1950,1969),(1970,1979),(1980,1989),(1990,1994)):
        if i<=y<=f:a.append(f'decreto/{i}-{f}/d{n:04d}.htm')
    return a
def certo(t,n,y):
    d=f'{n:,}'.replace(',','.');c=nm(t[:2500])
    return bool(re.search(r'N\W{0,4}(?:o|º|°)?\W{0,4}0*(?:'+re.escape(d)+'|'+str(n)+r')\b',t[:2500],re.I)) and str(y) in t[:2500]
def confere(L,it):
    """L: linhas do texto oficial até a assinatura. Devolve a lista de problemas."""
    pr=[];ns=[a['n'] for a in it if 'n' in a]
    if not ns:return['nenhum artigo']
    dup=[n for n,c in collections.Counter(ns).items() if c>1]
    if dup:pr.append(f'repetido {dup[:5]}')
    b=sorted({int(n.split('-')[0]) for n in ns});f=[n for n in range(1,b[-1]+1) if n not in b]
    if f:pr.append(f'faltam artigos {f[:12]}')
    if [key(n) for n in ns]!=sorted(key(n) for n in ns):pr.append('fora de ordem')
    p=next(i for i,l in enumerate(L) if AR.match(l))
    o1=nm(''.join((a.get('r','')+''.join(a['t'])) if 'n' in a else a['t'] for a in it));o2=nm(''.join(so(a.get('r','')+' '+' '.join(a['t'])) if 'n' in a else so(a['t']) for a in it))
    fx=re.compile(r'^\W*Arts?\.?\s*[\d.]+[ºo.]*\s*(?:a|à|e)\s*(?:Art\.? ?)?[\d.]+[\s.]*\(?Revogad')
    m=[l for l in L[p:] if not fx.match(l) and nm(so(l)) and nm(so(l)) not in o2 and nm(limpa(l)) not in o1]
    if m:pr.append(f'{len(m)} linhas de fora: '+' / '.join(x[:60] for x in m[:4]))
    for a in it:
        if 'n' not in a:continue
        x=AR.match(a['t'][0])
        if not x or str(int(x[1].replace('.','')))+x[2].replace('–','-')!=a['n']:pr.append(f"número do art. {a['n']}")
        r=[t[:50] for t in a['t'][1:] if AR.match(t)]
        if r:pr.append(f"artigo dentro do art. {a['n']}: {r[0]}")
        if not re.search(r'\w{2}',re.sub(AR,'',a['t'][0])) and len(a['t'])<2:pr.append(f"art. {a['n']} vazio")
    return pr
def rom(s):
    v=dict(I=1,V=5,X=10,L=50,C=100);t=0
    for a,b in zip(s,s[1:]+' '):t+=-v[a] if v.get(b,0)>v[a] else v[a]
    return t
def ordem(it):
    """incisos e parágrafos fora de sequência: não reprova, mas fica no relatório"""
    q=[]
    for a in it:
        if 'n' not in a:continue
        k=g=0
        for t in a['t'][1:]:
            if t[:1] in '“"ʘ':break
            m=re.match(r'§\s*(\d+)',t)
            if m:
                if int(m[1]) not in(g,g+1):q.append(f"{a['n']} §{m[1]}")
                g=int(m[1]);k=0;continue
            if t.startswith('Par'):k=0;continue
            m=re.match(r'([IVXLC]+)(-[A-Z]+)?\s*[-–.]',t)
            if m:
                n=rom(m[1])
                if n not in(k,k+1,1):q.append(f"{a['n']} {m[1]}")
                k=n
    return q
def processa(txt,rub=False):
    L=prep(txt);p=next((i for i,l in enumerate(L) if (m:=AR.match(l)) and int(m[1].replace('.',''))==1),None)
    if p is None:return None,['não achei o art. 1º'],[],''
    s=next((i for i in range(p+1,len(L)) if SIG.match(L[i])),None);av=''
    resto=L[s:] if s else [];pr=[]
    if s is None:
        s=next((i for i in range(p+1,len(L)) if re.match(r'^\W*(Este texto não substitui|\*)',L[i])),len(L));pr.append('sem assinatura no fim')
    if sum(bool(AR.match(l)) for l in resto)>1:pr.append(f'anexo com artigos ({sum(bool(AR.match(l)) for l in resto)})')
    if any(re.match(r'^\W*ANEXO',l) for l in resto):av='Os anexos desta norma não estão aqui. Consulte no Planalto.'
    P.AMB.clear();G=aspas(L[:s])
    try:it=ler(G,log=lambda *a:0,rubricas=rub)
    except Exception as e:return None,[f'leitura: {e!r}'[:120]],[],av
    if P.AMB:pr.append('citação duvidosa: '+P.AMB[0])
    pr+=confere(G,it)
    for a in it:
        if 'n' in a:a['t']=[x.replace('ʘ','') for x in a['t']];a['r']=a['r'].replace('ʘ','')
        else:a['t']=a['t'].replace('ʘ','')
    q=ordem(it);sr=[a['n']+': '+a['r'][:60] for a in it if a.get('r') and 'evogad' not in a['r']]
    if sr and not rub:q.append(f'{len(sr)} rubricas ('+' | '.join(sr[:3])+')')
    return it,pr,q,av
def ficha(lid,sigla,nome,url,it,av,dia):
    ns=[a['n'] for a in it if 'n' in a];fx=[]
    for n in[int(n) for n in ns if n.isdigit()]:
        if fx and fx[-1][1]==n-1:fx[-1][1]=n
        else:fx.append([n,n])
    d=dict(id=lid,sigla=sigla,nome=nome,url=url)
    if av:d['aviso']=av
    d.update(n=len(ns),fx=fx,sx=[n for n in ns if not n.isdigit()],conf=dia);return d
def main():
    from playwright.sync_api import sync_playwright
    Q=json.load(open('robo/leis_lista.json'));K=json.load(open('robo/leis_urls.json')) if os.path.exists('robo/leis_urls.json') else {}
    S=json.load(open('leis.json'));dia=(datetime.datetime.utcnow()-datetime.timedelta(hours=3)).strftime('%Y-%m-%d');rel=[];ok=0;falhas=0
    so_id=set(filter(None,os.environ.get('SO','').split(',')))
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome');g=b.new_context(locale='pt-BR').new_page();g.set_default_timeout(45000)
        g.route('**/*',lambda r:r.abort() if r.request.resource_type in('image','media','font') else r.continue_())
        def abre(u):
            time.sleep(1)
            for t in(1,2):
                try:
                    r=g.goto(u,wait_until='domcontentloaded');return r.status if r else 0
                except Exception as e:
                    er=str(e)[:80];time.sleep(4)
            return er
        for gr,L in Q.items():
            for cod,nome in L:
                t,n,y=cod[0],int(cod[1:].split('/')[0]),int(cod.split('/')[1]);lid={'L':'l','C':'lc','I':'dl','D':'d','M':'mp'}[t]+str(n)
                if so_id and lid not in so_id:continue
                d=f'{n:,}'.replace(',','.');sg={'L':'Lei','C':'Lei Complementar','I':'Decreto-lei','D':'Decreto','M':'Medida Provisória'}[t]
                num=f'{sg} {d}/{y}';ja=next((i for G in S['grupos'] for i in G['itens'] if i[1]==num),None)
                if ja and ja[3] and ja[3]!=lid:rel.append(f'JÁ TEM  {num}');continue
                cand=([K[lid]] if lid in K else [])+([ja[2]] if ja else [])+[B+u for u in urls(t,n,y)];txt=u0=None;st=[]
                for u in dict.fromkeys(cand):
                    s=abre(u);st.append(s)
                    if s!=200:continue
                    cb=g.evaluate('''()=>{const a=[...document.querySelectorAll('a[href]')].find(a=>/texto\\s+(compilado|consolidado|atualizado)/i.test(a.textContent)&&/planalto/.test(a.href)&&/\\.htm/i.test(a.href));return a?a.href:''}''')
                    x=g.evaluate(JS)
                    if not certo(x,n,y):st[-1]='outra norma';continue
                    txt,u0=x,u
                    if cb and cb.split('#')[0]!=u:
                        if abre(cb)==200:
                            x=g.evaluate(JS)
                            if certo(x,n,y):txt,u0=x,cb.split('#')[0]
                    break
                if not txt:falhas+=1;rel.append(f'NÃO ABRIU  {num} {nome}: {st}');continue
                K[lid]=u0;it,pr,q,av=processa(txt,rub=lid in('dl3688',))
                na=sum('n' in a for a in it) if it else 0
                if pr:rel.append(f'REPROVADA  {num} {nome} [{na} art.] {u0}\n    '+'\n    '.join(pr[:6]))
                else:
                    ok+=1;json.dump(dict(id=lid,itens=it),open(f'lei-{lid}.json','w'),ensure_ascii=False,separators=(',',':'))
                    f=ficha(lid,(sg if t!='C' else 'LC')+' '+d,nome,u0,it,av,dia);S['leis']=[x for x in S['leis'] if x['id']!=lid]+[f]
                    if ja:ja[2],ja[3]=u0,lid
                    else:
                        G=next((G for G in S['grupos'] if G['nome']==gr),None)
                        if not G:G=dict(nome=gr,itens=[]);S['grupos'].append(G)
                        G['itens'].append([nome,num,u0,lid])
                    rel.append(f'OK  {num} {nome} [{na} art., até o {[a["n"] for a in it if "n" in a][-1]}]'+(' ANEXO' if av else '')+(('\n    ver: '+'; '.join(q[:8])) if q else ''))
                print(rel[-1],flush=True)
        # prova: refaz leis já conferidas e compara
        for lid in('ctn','cdc','contrib','cfl','ctb','cpc'):
            f=next(x for x in S['leis'] if x['id']==lid)
            if so_id or abre(f['url'])!=200:rel.append(f'PROVA {lid}: não abriu');continue
            it,pr,q,av=processa(g.evaluate(JS));a={x['n']:nm(''.join(x['t'])) for x in json.load(open(f'lei-{lid}.json'))['itens'] if 'n' in x};c={x['n']:nm(''.join(x['t'])) for x in it or [] if 'n' in x}
            df=[n for n in a if a[n]!=c.get(n) and n!='anexo'];rel.append(f'PROVA {lid}: {len(a)} artigos guardados, {len(c)} relidos, diferentes {df[:12]} {pr[:3]}')
        b.close()
    json.dump(K,open('robo/leis_urls.json','w'),indent=0)
    json.dump(S,open('leis.json','w'),ensure_ascii=False,separators=(',',':'))
    o=[r for r in rel if not r.startswith('OK')]
    open('robo/leis_ultimo.txt','w').write(f'{dia}: {ok} aprovadas, {sum(r.startswith("REPROVADA") for r in rel)} reprovadas, {falhas} não abriram\n\n'+'\n'.join(o)+'\n\n== APROVADAS ==\n'+'\n'.join(r for r in rel if r.startswith('OK'))+'\n')
if __name__=='__main__':main()
