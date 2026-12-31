"""Rodapé, cabeçalho e sobra de página que entraram no texto da questão (cadernos antigos da Cebraspe). Uso: limpa.prova(itens) -> quantas mudou"""
import re
SIGLA=r'[A-ZÀ-Ú]{2,}[0-9]*(?![a-zà-ú])'
ORG=r'(?:Banco da Amazônia(?: S\.A\.)?|TR[TF] \d+\. ?[ªa](?: ?REGIÃO)?|EBC-\d|DPF – Aplicação: \d{4}|'+SIGLA+r'(?:(?: ?[/–-] ?| )(?:'+SIGLA+r'))*)'
CES=r'(?:UnB ?/ ?CESPE|CESPE ?/ ?UnB)(?: ?[–—-] ?'+ORG+r')?(?: ?[–/-]? ?20\d\d)?(?=[\s.]|$)'
R1=re.compile(r'\s*'+CES+r'[ \t]*')
TITC=r'(?:Com |Acerca|A respeito|No que|Julgue|Em rela|Consider|Quanto|Relativ|Tendo|À luz|De acordo|Judge|Suponha|Conforme|Sobre|Na |No |Um|Uma|O |Os |As |Texto|Ainda|Cada|Para|Pedro|Jo|Ma|Art\.)'
CARG=re.compile(r'(?:^|(?<=\n))\s*CARGO(?: \d+)?: (?:[^\n]*?– CLASSE A, PADRÃO I\b|[A-ZÀ-Ú]{2,}(?:[ ,/–-]+(?:[A-ZÀ-Ú]{2,}(?![a-zà-ú])|E\b))*)[ \t]*\n?')
EST='Roraima|Bahia|Piauí|Espírito Santo|Sergipe|Rondônia|Pernambuco|Santa Catarina|Mato Grosso'
LIN=re.compile(r'(?:^|(?<=\n))\s*(?:C ?a ?r ?g ?o ?(?:\d ?)*: (?:[^\n.]|\d\.(?=ª)){4,150}(?=\n|$)|Outorga das Delegações das Notas e de Registro do Estado d[eoa] (?:'+EST+r'))[ \t]*\n?')
PAG=re.compile(r'(?:^|(?<=\n))\s*(?:P[áa]gina \d{1,2}|Pag)(?=\s|$)\s*')
SEC=re.compile(r'^\s*(?:(?:PROVA OBJETIVA|OBJETIVA) P ?[₁₂₃123]\s*[–—-]\s*|\w[\w :.–]{0,75} – \d{1,2} –\s*(?='+TITC+r')|\d{3}_\d{2} |(?:CONHECIMENTOS\s+)?(?:ESPECÍFICOS|BÁSICOS|COMPLEMENTARES|GERAIS|CONHECIMENTOS)\s+(?=[A-ZÀ-Ú][a-zà-ú ]))')
MAIUS=re.compile(r'^\s*(?!CF\b|STF\b|STJ\b|LINUX|WINDOWS)[A-ZÀ-Ú]{6,}(?: (?:E|DE|DA|DO|[A-ZÀ-Ú]{4,}))*\s+(?=(?:Com |Acerca|A respeito|No que|Julgue|Em rela|Considerando|Quanto a|Relativ|Tendo))')
CMD=re.compile(r'\b(?:julgue|judge|assinale|responda|decide|juzgue)\b',re.I)
def limpo(t):
    if not t:return t
    a=t
    if 'CESPE' in t:t=R1.sub('\n',t)
    t=re.sub(r'\s*\bRASCUNHO\b[ \t]*','\n',t);t=PAG.sub('',t);t=CARG.sub('',t);t=LIN.sub('',t)
    if True:
        t=t.strip() if t!=a else t
        for _ in range(3):t=SEC.sub('',t)
        t=MAIUS.sub('',t)
    return re.sub(r'\n\s*\n+','\n',t).strip() if t!=a else a
SEMC=re.compile(r'^\s*(?:[a-zà-ú,;)\]]|\d{1,3}(?:[ ,%]|\n))')
DENT=re.compile(r'^\s*(\d{1,3}) (?=[A-ZÀ-Ú])')
def comando(t):
    """só a frase do comando, quando antes dela ficou um pedaço solto de texto"""
    F=re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Ú])',t.replace('\n',' '));k=[i for i,f in enumerate(F) if CMD.search(f)]
    return ' '.join(F[k[-1]:]).strip() if k and k[-1]>0 else ''
def prova(I):
    n=0;ant={}
    for i,q in enumerate(I):
        if q.get('k') and not (q.get('tx') or q.get('q')):continue
        a=(q.get('tx'),q['q'],tuple(q.get('o') or ()))
        if q.get('tx'):
            t=limpo(q['tx']);sumiu=t!=q['tx'] and not re.search(r'\w{3}',t)
            if sumiu:
                # o rodapé tinha tomado o lugar do comando: vale o da questão anterior (itens de certo ou errado)
                p=I[i-1] if i else None
                if not q.get('o') and p and p['n']==q['n']-1 and p.get('tx') and not p.get('o'):t=p['tx'];q.update({k:p[k] for k in('pg','tv') if p.get(k) and not q.get(k)})
                else:t=''
            m=DENT.match(t)
            if m and 0<q['n']-int(m[1])<4 and not q.get('o'):          # o item anterior entrou como comando
                p=I[i-1] if i else None;t=p['tx'] if p and p['n']==q['n']-1 and p.get('tx') and not DENT.match(p['tx']) else ''
            elif SEMC.match(t) and not q.get('im') and q.get('pg'):t=comando(t) or ''
            q['tx']=t
            if not t:q.pop('tx')
        q['q']=limpo(q['q']) or q['q']
        if q.get('o'):q['o']=[limpo(x) if x else x for x in q['o']]
        n+=a!=(q.get('tx'),q['q'],tuple(q.get('o') or ()))
    return n
def defeito(q):
    t=q.get('tx') or ''
    if re.search(r'(?:UnB ?/ ?CESPE|CESPE ?/ ?UnB)',t+' '+q['q']+' '.join(q.get('o') or [])):return 'rodapé no texto'
    if SEMC.match(t) and not q.get('pg') and not re.match(r'\s*\d+[ ,.]?\d* ?(?:km|cm|mg|kg)\b',t):return 'texto sem começo'
    return ''
