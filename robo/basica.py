"""Prova em dois cadernos (Cebraspe): diz qual caderno de conhecimentos básicos completa cada prova específica.
casa(ix) devolve {prova específica: [cadernos que faltam antes dela]} e o relato das que ficaram sem par"""
import re,os,json
from collections import defaultdict
BAS=re.compile(r'^Conhecimentos (?:b[áa]sicos|gerais|complementares)',re.I)
def nums(t):
    o=set()
    for a,b in re.findall(r'(?<![\d/.])(\d+)(?![/.]\d)(?:\s*(?:a|à|ao|até|-|–)\s*(\d+))?',re.sub(r'tipo\s*\d+|\(?\bp\s?\d\)?|\d+\s*(?:horas|h)\b','',t,flags=re.I),re.I):
        if int(b or a)-int(a)<90:o|=set(range(int(a),int(b or a)+1))
    return o
def le_desc(t):
    """(cargos que o caderno atende, cargos que ele exclui, tipo, grupo)"""
    t=re.sub(r'(?i)(\bcargo\s+\d+)\s*[-–]\s*\S{0,8}[áa]?reas?\b.*$',r'\1',t or '');t=re.sub(r'(?i)^.*?conhecimentos\s+\w+','',t);p=re.split(r'(?i)\bexceto\b',t,maxsplit=1);tp=re.search(r'(?i)\btipo\s*(\d)',t);g=re.search(r'\b(?:GRUPO|Grupo|PERFIL|Perfil)\s+([IVX]+|\d)\b',t)
    return nums(p[0])-(nums(p[1]) if len(p)>1 else set()),nums(p[1]) if len(p)>1 else set(),tp and tp[1],g and g[1]
NIV=lambda s:'Superior' if re.search(r'superior|analista|auditor|especialista|m[ée]dico|procurador|professor|engenheiro|juiz|delegado|perito|pesquisador|pedagog|psic[óo]log|terapeuta|fonoaudi|nutricion|farmac[êe]ut|enfermeir|odont[óo]log|fisioterap|tecn[óo]logo|bi[óo]log|economista|contador|advogado|administrador|arquivista|bibliotec|assuntos educacionais|jornalista|profissional de educa',s,re.I) else 'Médio' if re.search(r'm[ée]dio|t[ée]cnico|assistente|agente|oficial|soldado|escriv',s,re.I) else 'Fundamental' if re.search('fundamental|auxiliar',s,re.I) else ''
def casa(ix,itens,desc):
    """itens: prova -> números que ela tem; desc: prova -> como a banca descreve o caderno"""
    G=defaultdict(list);C={};F=[]
    for p in ix:
        if p['banca']=='Cebraspe' and itens.get(p['arq']):G[p['pag'].rstrip('/').split('/')[-1].lower()].append(p)
    for ev,L in G.items():
        B=[p for p in L if BAS.match(p['cargo'])]
        for p in L:
            if BAS.match(p['cargo']):continue
            topo=min(itens[p['arq']]);R=[];v=0
            while topo>3 and v<3:
                v+=1;K=[b for b in B if abs(max(itens[b['arq']])-(topo-1))<=2 and min(itens[b['arq']])<topo-3];n=re.search(r'-[co](\d+)(?=-|$)',p['arq']);n=int(n[1]) if n else 0;raiz=re.sub(r'(-[co]\d+)-\d+$',r'\1',p['arq'])
                D={b['arq']:le_desc(desc.get(b['arq']) or b['cargo']) for b in K};x=[b for b in K if n and n in D[b['arq']][0]]
                if len(x)!=1:
                    tp=re.search(r'(?i)\btipo\s*(\d)',p['cargo']);g=re.search(r'\b(?:Grupo|Perfil)\s+([IVX]+|\d)\b',p['cargo']);nv=p.get('nivel') or NIV(p['cargo'])
                    pal=lambda t:set(re.findall(r'[a-zà-ú]{4,}',t.lower()));esp=pal(p['cargo'].split(',',1)[-1])
                    def serve(b):
                        inc,exc,t,gr=D[b['arq']];d=desc.get(b['arq']) or '';l=NIV(re.sub(r'(?i)exceto.*$','',d)) if re.search(r'(?i)n[íi]vel',d) else ''
                        if not inc and not exc and esp and re.search(r'(?i)\bcargos?\b',d):          # caderno descrito pelo nome do cargo
                            pt=re.split(r'(?i)\bexceto\b',d,maxsplit=1)
                            if re.search(r'(?i)\btodos\b|n[íi]vel',pt[0]):
                                if len(pt)>1 and esp<=pal(pt[1]):return False
                            elif not esp<=pal(pt[0]):return False
                        return not(n and (inc or n in exc)) and not(t and tp and t!=tp[1]) and not(gr and g and gr!=g[1]) and not(l and nv and l!=nv)
                    z=x or [b for b in K if serve(b)];x=z
                    if len(z)>1:
                        y=[b for b in z if re.sub(r'(-[co]\d+)-\d+$',r'\1',b['arq'])==raiz and not desc.get(b['arq'])]
                        w=lambda s:{t for t in re.findall(r'[a-zà-ú]{5,}',s.lower())}-{'conhecimentos','básicos','gerais','complementares','cargo','cargos','prova','definitivo','gabarito','oficial','nível','todos','somente','exceto','para'}
                        s=sorted(((len(w(p['cargo'])&w(re.sub(r'(?i)exceto.*$','',desc.get(b['arq'],'')))),b['arq']) for b in z),reverse=True)
                        x=y if len(y)==1 else [b for b in z if b['arq']==s[0][1]] if s[0][0]>s[1][0] else z
                if len(x)!=1:F.append(f"{p['arq']} | {p['cargo'][:50]} | começa na {topo} | "+('; '.join(f"{b['arq']}: {desc.get(b['arq'],b['cargo'])[:90]}" for b in K[:6]) or 'nenhum caderno básico no site'));break
                R.insert(0,x[0]['arq']);topo=min(itens[x[0]['arq']])
            if R:C[p['arq']]=R
    return C,F
