"""Constituições dos estados, lidas na fonte oficial de cada um. Primeiro a leitura (sonda), depois a conferência e só então a publicação."""
import re,os,json
JSC=r"""()=>{const O=[];let L='';const B=/^(P|DIV|H[1-6]|LI|TR|TABLE|UL|OL|SECTION|ARTICLE|BLOCKQUOTE|CENTER|DT|DD|PRE)$/;const fim=()=>{const t=L.replace(/[\s\u00a0]+/g,' ').trim();if(t)O.push(t);L=''};
const w=(e,r)=>{for(const c of e.childNodes){if(c.nodeType===3){const t=c.data;if(!t.trim()){L+=' ';continue}L+=r?'⟦'+t+'⟧':t;continue}if(c.nodeType!==1)continue;const t=c.tagName;if(/^(SCRIPT|STYLE|NOSCRIPT|NAV|HEADER|FOOTER|BUTTON|SELECT|INPUT)$/.test(t))continue;const s=getComputedStyle(c);if(s.display==='none'||s.visibility==='hidden')continue;if(t==='BR'){fim();continue}
const x=r||/^(S|DEL|STRIKE)$/.test(t)||/line-through/.test(s.textDecorationLine||s.textDecoration||'');if(t==='SUP'&&/^[oa]s?$/.test(c.textContent.trim())){L+='º';continue}const b=B.test(t)||/^(block|list-item|table|flex)/.test(s.display);if(b)fim();w(c,x);if(b)fim()}};w(document.body,false);fim();return O}"""
UF={'DF':['https://dflegis.df.gov.br/ato.php?p=lei-org%C3%A2nica-do-distrito-federal'],'RO':['https://www.al.ro.leg.br/downloads/constituicao-do-estado-de-rondonia'],
 'SE':['https://aleselegis.al.se.leg.br/Arquivo/Documents/legislacao/html/CE11989.html'],'PE':['https://legis.alepe.pe.gov.br/texto.aspx?tiponorma=12&numero=1989&complemento=0&ano=1989&tipo=&url='],
 'RN':['http://www.al.rn.gov.br/documentos/Constituicao_Estadual_versao_final_2023.pdf'],'MS':['http://aacpdappls.net.ms.gov.br/appls/legislacao/secoge/govato.nsf/0a67c456bc566b8a04257e590063f1fd/dfde24a4767ddcbf04257e4b006c0233?OpenDocument'],
 'PB':['http://www.al.pb.leg.br/wp-content/uploads/2023/11/Constituic%CC%A7a%CC%83o-Estadual-EC-54-completa.pdf'],'CE':['https://www.al.ce.gov.br/paginas/constituicao-do-estado-do-ceara'],
 'ES':['https://www3.al.es.gov.br/arquivo/documents/legislacao/html/coe11989.html'],'MA':['https://legislacao.al.ma.leg.br/ged/constituicao-estadual/detalhe.html'],'AM':['https://legisla.imprensaoficial.am.gov.br/diario_am/12/1989/10/746'],
'MT':['https://storage.al.mt.gov.br/api/v1/download/default/1118053'],
 'SP':['https://www.al.sp.gov.br/repositorio/legislacao/constituicao/1989/compilacao-constituicao-0-05.10.1989.html'],
 'MG':['https://www.almg.gov.br/legislacao-mineira/texto/CON/1989/1989/atualizado'],
 'RJ':['http://alerjln1.alerj.rj.gov.br/constest.nsf/PageConsEst?OpenPage','https://www2.alerj.rj.gov.br/lotus_notes/default.asp?id=73'],
 'SC':['http://leis.alesc.sc.gov.br/html/constituicao_estadual_1989.html','https://leis.alesc.sc.gov.br/anexo-documento/101'],
 'PR':['https://www.legislacao.pr.gov.br/legislacao/listarAtosAno.do?action=exibir&codAto=9779&codTipoAto=10&tipoVisualizacao=compilado'],
 'RS':['https://www2.al.rs.gov.br/dal/LinkClick.aspx?fileticket=AixRs5bbgtw%3D&tabid=3683&mid=5359','https://ww3.al.rs.gov.br/dal/LegislaçãoEstadual/ConstituiçãoEstadual/tabid/3683/Default.aspx'],
 'BA':['https://www.legislabahia.ba.gov.br/documentos/constituicao-do-estado-da-bahia-de-05-de-outubro-de-1989']}
def linhas(g,u):
    """abre a página ou o PDF e devolve as linhas do texto, com o riscado entre colchetes duplos"""
    import io,sumulas as Z
    try:
        r=g.goto(u,wait_until='domcontentloaded',timeout=35000);st=r.status if r else 0;ct=(r.headers.get('content-type','') if r else '')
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
        if so and uf not in so:continue
        for j,u in enumerate(us):
            try:
                st,L=linhas(g,u);T='\n'.join(L);R.append(f'##### {uf}{j} {st} | {len(L)} linhas, {len(T)} letras')
                if not L:continue
                open(f'robo/bruto/c_{uf}{j}.txt','w').write(T)
                E=sorted({int(x) for x in re.findall(r'(?i)(?:Emenda (?:Constitucional|à Constituição)[^\d\n]{0,25}|\bEC[^\d\n]{0,8})0*(\d{1,3})\b',T) if int(x)<200});R.append(f' emendas até {E[-3:]}; artigos {len(re.findall(r"(?m)^[⟦*“ ]*Art(?:igo|\.)? ?[0-9]",T))}; riscado {T.count("⟦")}')
                R+=['   '+l[:150] for l in L[:7]]+['   ...']
                R+=['   ~'+l[:170] for l in L if re.search(r'(?i)emenda',l)][30:37]
                R+=['   = '+f'{i}: '+l[:110] for i,l in enumerate(L) if re.search(r'(?i)^\W*(ATO DAS DISPOSI|DISPOSI[CÇ][OÕ]ES (CONSTITUCIONAIS )?TRANSIT|Art(igo|\.)? ?1 ?[ºo°.]|PRE[AÂ]MBULO)',l)][:5]+['   fim '+l[:120] for l in L[-4:]]
            except Exception as x:R.append(f'##### {uf}{j} falhou {str(x)[:200]}')
    open('robo/rel_consts.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('#####')]
# ---------- montagem comum
NOMES={'SP':'São Paulo','PR':'Paraná','BA':'Bahia','MG':'Minas Gerais','RJ':'Rio de Janeiro','SC':'Santa Catarina','RS':'Rio Grande do Sul','MT':'Mato Grosso','MS':'Mato Grosso do Sul','ES':'Espírito Santo','PE':'Pernambuco','CE':'Ceará','PA':'Pará','PB':'Paraíba','PI':'Piauí','RN':'Rio Grande do Norte','RO':'Rondônia','RR':'Roraima','SE':'Sergipe','AC':'Acre','AL':'Alagoas','AP':'Amapá','AM':'Amazonas','MA':'Maranhão'}
DE={'SP':'de','MG':'de','SC':'de','PE':'de','RO':'de','RR':'de','SE':'de','AL':'de','MT':'de','MS':'de','BA':'da','PB':'da'}
RT=re.compile(r'^(?:(Art(?:igo|\.)?)\s*(\d[\d.]*)(?:\s*[º°oª])?((?:-?[A-Z]{1,2}\b(?=\s*[-–.])|-[A-Z]{1,2}\b)*)\s*\.?\s*|(§)\s*(\d+)\s*[º°oª]?((?:-[A-Z]\b)*)\s*\.?\s*|(Par[aá]grafo [uú]nico)|([IVXLC]+)((?:-[A-Z]\b)*)(?=\s*[-–.])|(\d{1,3})(?=\s*[-–.)]\s)|([a-z]{1,2})(?=\s?\)))\s*[.)]?\s*[-–—]*\s*')
CB=re.compile(r'(?i)^(T[IÍ]TULO|CAP[IÍ]TULO|(?:SUB)?SE[CÇ][AÃ]O|LIVRO)\s+([IVXLC]+|[UÚ]NIC[OA])\b')
def lig(t):
    for a,b in(('ﬁ','fi'),('ﬂ','fl'),('ﬀ','ff'),('ﬃ','ffi'),('ﬄ','ffl')):t=t.replace(a,b)
    return re.sub(r'\s+',' ',t.replace('\xad','')).strip()
def rot(l):
    """nível, rótulo e o texto depois dele, com o rótulo no padrão do site"""
    m=RT.match(l)
    if not m:return None
    r=l[m.end():]
    if m[1]:
        n=m[2].replace('.','').strip();s=re.sub(r'\s','',m[3] or '');s='-'+s if s and s[0]!='-' else s;return 0,n+s,f"Art. {n}{'º' if int(n)<10 else ''}{s}{'' if int(n)<10 and not s else '.'} ",r
    if m[4]:n=m[5];s=re.sub(r'\s','',m[6] or '');return 1,'§'+n+s,f"§ {n}{'º' if int(n)<10 else ''}{s}{'' if int(n)<10 and not s else '.'} ",r
    if m[7]:return 1,'§u','Parágrafo único. ',r
    if m[8]:return 2,m[8]+(m[9] or ''),f'{m[8]}{m[9] or ""} - ',r
    if m[10]:return 3,m[10],f'{m[10]} - ',r
    return 4,m[11],m[11]+') ',r
def obs(l):
    """observação de emenda em forma curta; decisões judiciais ficam inteiras"""
    from estados import notas2
    l=l.strip(' -–')
    if re.search(r'(?i)inconstitu|restaurad|suspens|liminar|\bADIN?\b|repristin',l):return '('+l.strip('() .')+')'
    return notas2(l)
def junta(P):
    """P: linhas já limpas, uma por dispositivo, com as observações em ('obs', texto). Aponta repetições em vez de escolher sozinha"""
    out=[];rep=[];esc=[None]*5;V={}
    for l in P:
        if isinstance(l,tuple):
            if not out:continue
            n=obs(l[1]);k=rot(out[-1])
            if n in out[-1]:continue
            if k and re.match(r'(?i)\W*(revogad|declarad|suprimid|vetad|sem efeito)[^;]{0,120}$',k[3].strip()) and re.search(r'(?i)revogad|suprimid|inconstitu',n):out[-1]=k[2]+n
            else:out[-1]+=' '+n
            continue
        k=rot(l)
        if CB.match(l) or not k:out.append(l);continue
        nv,ro,rt,r=k
        if nv==0 and '.' in l[:12]:pass
        esc[nv]=ro;esc[nv+1:]=[None]*(4-nv);ch=tuple(esc)
        if ch in V:rep.append(('.'.join(x for x in ch if x),V[ch][:90],l[:90]))
        V[ch]=l;out.append(rt+r if r else rt.strip())
    return out,rep
def SP(L):
    a=next(i for i,l in enumerate(L) if l.strip()=='PREÂMBULO');b=next(i for i,l in enumerate(L) if i>a and re.match('ATO DAS DISPOSI',l));c=next(i for i,l in enumerate(L) if i>b and l.startswith('Sala das Sess'))
    P=[]
    for l in L[a:c]:
        l=re.sub(r'\s*\(NR\)\s*$','',lig(l).replace('°','º'));l=re.sub(r' ([.;,])(?=\s|$)',r'\1',l)
        if re.match(r'^- ',l):
            if re.search(r'(?i)^- vide',l) and 'ADI' not in l:continue
            P.append(('obs',l[2:]))
        elif l:P.append(l)
    b=next(i for i,l in enumerate(P) if isinstance(l,str) and l.startswith('ATO DAS DISPOSI'))
    return P[2:b],P[b:],P[1]
def PR(L):
    a=next(i for i,l in enumerate(L) if l.strip()=='PREÂMBULO');b=next(i for i,l in enumerate(L) if i>a and re.match('ATO DAS DISPOSI',l))
    P=[];fora=[];pend=None
    for l in L[a:]:
        l=lig(l).replace('°','º')
        l=re.sub(r'\s*\((?:vide|Vide)(?![^()]*\bADI)[^()]*(?:\([^()]*\)[^()]*)*\)','',l)
        S=re.sub(r'\s+',' ',' '.join(re.findall(r'⟦([^⟧]*)⟧',l))).strip();V=re.sub(r'\s+',' ',re.sub(r'⟦[^⟧]*⟧','',l)).strip()
        N=re.findall(r'\((?:[^()]|\([^()]*\))*(?:Emenda Constitucional|ADI|inconstitu)(?:[^()]|\([^()]*\))*\)',V);t=V
        for n in N:t=t.replace(n,'')
        t=re.sub(r'\s+',' ',t).strip()
        if S and not re.search(r'\w{2}',t):
            k=rot(S)
            if k and any(re.search('(?i)revogad',n) for n in N):P.append(k[2].strip()+' '+obs(next(n for n in N if re.search('(?i)revogad',n))));fora.append(S[:120])
            else:fora.append('SEM NOTA '+S[:140]+' | '+V[:60])
            continue
        if S:fora.append('PARTE '+S[:90]+' || '+t[:90])
        if not t:
            P+=[('obs',n) for n in N];continue
        P.append(t);P+=[('obs',n) for n in N]
    PR.fora=fora
    PR.ctx=[lig(x)[:200] for i,x in enumerate(L) if any(re.search(r'Art\. ?(103|104|209)\b|Aos terceiros de boa',L[j]) for j in range(max(0,i-2),min(len(L),i+3)))]
    b=next(i for i,l in enumerate(P) if isinstance(l,str) and l.startswith('ATO DAS DISPOSI'))
    c=next((i for i in range(b+5,len(P)) if isinstance(P[i],str) and re.search(r'(?i)5 de outubro de 1989\W*$|^Curitiba,|^topo$|^Anexos?\b',P[i])),len(P))
    PR.fim=[str(x)[:140] for x in P[c-3:c+4]]
    return P[2:b],P[b:c],P[1]
PRONTOS={'SP':SP,'PR':PR}
CONF={'SP'}      # estados já conferidos: só esses vão para o site
def consts(g,S,rel,dia,publica=True):
    """monta, confere e publica as constituições dos estados"""
    import leis,sumulas as Z
    os.makedirs('robo/bruto',exist_ok=True)
    for uf,f in PRONTOS.items():
        R=[]
        try:
            st,L=linhas(g,UF[uf][0]);T='\n'.join(L)
            if len(T)<100000:rel.append(f'{uf}: leitura falhou, {st}');continue
            open(f'robo/bruto/c_{uf}0.txt','w').write(T);A,B,pre=f(L);nm=NOMES[uf];d=DE.get(uf,'do');E=sorted({int(x) for x in re.findall(r'(?i)Emenda (?:Constitucional|à Constituição)(?: Estadual)?\s*(?:n[º°.o]*\s*)?0*(\d{1,3})\b(?!\d*\.\d)',T)});R.append(f'emendas citadas: {E[-8:]}')
            for lid,sg,no,P in((f'c{uf.lower()}',f'Constituição {d} {nm}',f'Constituição do Estado {d} {nm}',A),(f'c{uf.lower()}dt',f'ADCT {d} {nm}',f'Disposições Transitórias da Constituição {d} {nm}',B)):
                V,rep=junta(P);open(f'robo/bruto/{lid}.txt','w').write('\n'.join(V));it,pr,q,av=leis.processa('\n'.join(V),nome=no,lid=lid);pr=[z for z in pr if z!='sem assinatura no fim']
                if not lid.endswith('dt') and it:it=[dict(n='preambulo',r='Preâmbulo',t=[pre])]+[z for z in it if z.get('n')!='preambulo']
                na=[z['n'] for z in it or [] if 'n' in z];nu={int(re.match(r'\d+',n)[0]) for n in na if n[:1].isdigit()};fal=sorted(set(range(1,max(nu or {0})+1))-nu)
                txt=sum(len(x) for z in it or [] for x in z.get('t',[]));ori=sum(len(x) for x in V if not CB.match(x))
                R.append(f'=== {"OK" if it and not pr and not fal else "REPROVADA"} {sg}: {len(na)} partes, até {max(nu or {0})}, faltam {fal[:20]}, {pr[:6]} {q[:25]}; letras {ori} -> {txt}; repetidos {len(rep)}')
                R+=[f'  REP {k}: {x} || {y}' for k,x,y in rep[:40]]
                R+=[f"  SEM ROTULO {z['n']}: {w[:150]}" for z in it or [] if 'n' in z and z['n']!='preambulo' for w in z['t'] if not rot(w)][:40]
                ns=[w for z in it or [] for w in z.get('t',[]) if re.search(r'\((?:Redação|Incluíd|Revogad|Renumer|Suprim)',w)];R.append(f'  notas {len(ns)}; exemplos: '+' ## '.join(w[-150:] for w in ns[5::max(1,len(ns)//5)][:5]))
                R+=['  JUIZ '+w[-260:] for z in it or [] for w in z.get('t',[]) if re.search(r'(?i)\([^()]*inconstitu',w)][:12]
                R.append('  títulos: '+' / '.join(str(z.get('t') or z['h'])[:60] for z in it or [] if 'h' in z)[:900])
                if publica and uf in CONF and it and not pr and not fal:Z.grava(S,rel,lid,sg,no,UF[uf][0],it,'Constituições estaduais',nm if not lid.endswith('dt') else nm+', transitórias',dia,'norma',av)
            if hasattr(f,'fora'):R+=['  riscado: '+x for x in f.fora if not x.startswith('§') or 1][:200]
            if hasattr(f,'ctx'):R+=['  CTX '+x for x in f.ctx][:40]
            if hasattr(f,'fim'):R.append('  fim: '+' / '.join(f.fim))
        except Exception:
            import traceback;R.append(uf+': '+traceback.format_exc()[-900:])
        open(f'robo/rel_c_{uf}.txt','w').write('\n'.join(R));rel+=[x for x in R if x.startswith('===')]

def fontes(g,S,rel,dia):
    """anda pelos links da lista do TCE-SP e mede o que cada página oficial entrega"""
    R=[];K=[];V=set()
    for u in('https://tce.sp.gov.br/constituicao','https://www.tce.sp.gov.br/legislacao?page=112','https://www.tce.sp.gov.br/legislacao?page=111'):
        try:
            g.goto(u,wait_until='domcontentloaded',timeout=60000);g.wait_for_timeout(2500)
            for t,h in g.evaluate("()=>[...document.querySelectorAll('a')].map(a=>[a.textContent.trim(),a.href])"):
                if re.search('(?i)CONSTITUI.{2,5}O DO ESTADO|LEI ORG.NICA DO DISTRITO',t) and h not in V:V.add(h);K.append((t,h))
        except Exception as x:R.append(f'{u} {str(x)[:90]}')
    R.append(f'{len(K)} links')
    for t,h in K:
        try:
            if 'tce.sp.gov.br' in h:
                g.goto(h,wait_until='domcontentloaded',timeout=40000);g.wait_for_timeout(800)
                e=[x for x in g.evaluate("()=>[...document.querySelectorAll('a')].map(a=>a.href)") if re.search(r'(?i)(constitui|\\.pdf|legis)',x) and 'tce.sp.gov.br' not in x and 'planalto' not in x and not re.search('facebook|twitter|whats|linkedin',x)]
                R.append(f'- {t[:60]} | {h} -> {e[:3]}')
            else:R.append(f'- {t[:60]} | {h}')
        except Exception as x:R.append(f'- {t[:60]} | {h} falhou {str(x)[:70]}')
    open('robo/rel_fontes.txt','w').write('\n'.join(R));rel.append(f'fontes: {len(K)}')
