"""Prova em dois cadernos (Cebraspe): diz qual caderno de conhecimentos básicos completa cada prova específica.
casa(ix) devolve {prova específica: [cadernos que faltam antes dela]} e o relato das que ficaram sem par"""
import re,os,json
from collections import defaultdict
BAS=re.compile(r'^Conhecimentos (?:b[áa]sicos|gerais|complementares)',re.I)
def nums(s):
    m=re.search(r'cargos?\W+(\d.*)$',s or '',re.I);o=set()
    if m:
        for a,b in re.findall(r'(\d+)(?:\s*(?:a|à|ao)\s+(\d+))?',re.sub(r'(?i)n[íi]vel.*$','',m[1])):
            if int(b or a)-int(a)<80:o|=set(range(int(a),int(b or a)+1))
    return o
NIV=lambda s:'Superior' if re.search(r'superior|analista|auditor|especialista|m[ée]dico|procurador|professor|engenheiro|juiz|delegado|perito|pesquisador',s,re.I) else 'Médio' if re.search(r'm[ée]dio|t[ée]cnico|assistente|agente|oficial|soldado|escriv',s,re.I) else 'Fundamental' if re.search('fundamental|auxiliar',s,re.I) else ''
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
                N={b['arq']:nums(b['cargo']) or nums(desc.get(b['arq'],'')) for b in K};x=[b for b in K if n and n in N[b['arq']]]
                if len(x)!=1:
                    y=[b for b in K if re.sub(r'(-[co]\d+)-\d+$',r'\1',b['arq'])==raiz and not N[b['arq']]];x=y if len(y)==1 else x
                if len(x)!=1:
                    z=[b for b in K if not N[b['arq']]] if n else K;x=z if len(z)==1 else x
                    if len(z)>1 and len(x)!=1:
                        nv=p.get('nivel') or NIV(p['cargo']);d={b['arq']:NIV(desc.get(b['arq'],'')) for b in z};y=[b for b in z if d[b['arq']]==nv];x=y if len(y)==1 else x
                        if len(x)!=1:          # o nome do cargo aparece na descrição do caderno básico
                            w=lambda s:{t for t in re.findall(r'[a-zà-ú]{5,}',s.lower())}-{'conhecimentos','básicos','cargo','cargos','prova','definitivo','gabarito','oficial','nível'}
                            s=sorted(((len(w(p['cargo'])&w(desc.get(b['arq'],''))),b['arq']) for b in z),reverse=True);x=[b for b in z if b['arq']==s[0][1]] if s[0][0]>s[1][0] else x
                if len(x)!=1:F.append(f"{p['arq']} | {p['cargo'][:50]} | começa na {topo} | "+('; '.join(f"{b['arq']}: {desc.get(b['arq'],b['cargo'])[:90]}" for b in K[:6]) or 'nenhum caderno básico no site'));break
                R.insert(0,x[0]['arq']);topo=min(itens[x[0]['arq']])
            if R:C[p['arq']]=R
    return C,F
