"""Constituições dos estados, lidas na fonte oficial de cada um. Primeiro a leitura (sonda), depois a conferência e só então a publicação."""
import re,os,json
JSC=r"""()=>{const O=[];let L='';const B=/^(P|DIV|H[1-6]|LI|TR|TABLE|UL|OL|SECTION|ARTICLE|BLOCKQUOTE|CENTER|DT|DD|PRE)$/;const fim=()=>{const t=L.replace(/[\s\u00a0]+/g,' ').trim();if(t)O.push(t);L=''};
const w=(e,r)=>{for(const c of e.childNodes){if(c.nodeType===3){const t=c.data;if(!t.trim()){L+=' ';continue}L+=r?'⟦'+t+'⟧':t;continue}if(c.nodeType!==1)continue;const t=c.tagName;if(/^(SCRIPT|STYLE|NOSCRIPT|NAV|HEADER|FOOTER|BUTTON|SELECT|INPUT)$/.test(t))continue;const s=getComputedStyle(c);if(s.display==='none'||s.visibility==='hidden')continue;if(t==='BR'){fim();continue}
const x=r||/^(S|DEL|STRIKE)$/.test(t)||/line-through/.test(s.textDecorationLine||s.textDecoration||'');if(t==='SUP'&&/^[oa]s?$/.test(c.textContent.trim())){L+='º';continue}const b=B.test(t)||/^(block|list-item|table|flex)/.test(s.display);if(b)fim();w(c,x);if(b)fim()}};w(document.body,false);fim();return O}"""
UF={'SP':['https://www.al.sp.gov.br/repositorio/legislacao/constituicao/1989/compilacao-constituicao-0-05.10.1989.html'],
 'MG':['https://www.almg.gov.br/legislacao-mineira/texto/CON/1989/1989/atualizado'],
 'RJ':['http://alerjln1.alerj.rj.gov.br/constest.nsf/PageConsEst?OpenPage','https://www2.alerj.rj.gov.br/lotus_notes/default.asp?id=73'],
 'SC':['https://leis.alesc.sc.gov.br/anexo-documento/101'],
 'PR':['https://www.legislacao.pr.gov.br/legislacao/listarAtosAno.do?action=exibir&codAto=9779&codTipoAto=10&tipoVisualizacao=compilado'],
 'RS':['https://www2.al.rs.gov.br/dal/LinkClick.aspx?fileticket=AixRs5bbgtw%3D&tabid=3683&mid=5359','https://ww3.al.rs.gov.br/dal/LegislaçãoEstadual/ConstituiçãoEstadual/tabid/3683/Default.aspx'],
 'BA':['https://www.legislabahia.ba.gov.br/documentos/constituicao-do-estado-da-bahia-de-05-de-outubro-de-1989']}
def linhas(g,u):
    """abre a página ou o PDF e devolve as linhas do texto, com o riscado entre colchetes duplos"""
    import io,sumulas as Z
    try:
        r=g.goto(u,wait_until='domcontentloaded',timeout=60000);st=r.status if r else 0;ct=(r.headers.get('content-type','') if r else '')
    except Exception as x:
        if 'ownload' not in str(x):return 'erro '+str(x)[:120],[]
        st,ct=200,'pdf'
    if 'pdf' in ct.lower() or 'octet' in ct.lower() or u.lower().endswith('.pdf'):
        P=Z.paginas(g,u);return f'{st} pdf {len(P)} páginas',[l for i,p in enumerate(P) for l in [f'@@{i+1}']+p.split('\n')]
    if st>=400:return f'{st} recusado',[]
    n=-1
    for _ in range(12):
        g.wait_for_timeout(1500);k=g.evaluate("document.body?document.body.innerText.length:0")
        if k>200000 and k==n or k==n and _>5:break
        n=k
    return f'{st} página {g.url}',g.evaluate(JSC)
def sonda(g,S,rel,dia,so=None):
    os.makedirs('robo/bruto',exist_ok=True);R=[]
    for uf,us in UF.items():
        for j,u in enumerate(us):
            try:
                st,L=linhas(g,u);T='\n'.join(L);R.append(f'##### {uf}{j} {st} | {len(L)} linhas, {len(T)} letras')
                if not L:continue
                open(f'robo/bruto/c_{uf}{j}.txt','w').write(T)
                E=sorted({int(x) for x in re.findall(r'(?i)(?:Emenda (?:Constitucional|à Constituição)[^\d\n]{0,25}|\bEC[^\d\n]{0,8})0*(\d{1,3})\b',T) if int(x)<200});R.append(f' emendas até {E[-3:]}; artigos {len(re.findall(r"(?m)^[⟦*“ ]*Art(?:igo|\.)? ?[0-9]",T))}; riscado {T.count("⟦")}')
                R+=['   '+l[:150] for l in L[:14]]+['   ...']
                R+=['   ~'+l[:230] for l in L if re.search(r'(?i)emenda',l)][30:44]
                R+=['   = '+f'{i}: '+l[:110] for i,l in enumerate(L) if re.search(r'(?i)^\W*(ATO DAS DISPOSI|DISPOSI[CÇ][OÕ]ES (CONSTITUCIONAIS )?TRANSIT|Art(igo|\.)? ?1 ?[ºo°.]|PRE[AÂ]MBULO)',l)][:12]+['   fim '+l[:120] for l in L[-4:]]
            except Exception as x:R.append(f'##### {uf}{j} falhou {str(x)[:200]}')
    open('robo/rel_consts.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('#####')]
