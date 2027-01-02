"""Informativos do STF, da planilha que o próprio tribunal publica (Dados_InformativosSTF.xlsx).

O texto é o do tribunal. Aqui só se juntam as linhas repetidas do mesmo julgamento e se arruma sinal quebrado.
robo/stf-dados-*.xz guarda a planilha já reduzida; julgados.py usa itens().
"""
import glob, json, lzma, re
from collections import Counter, defaultdict
from statistics import median

nz = lambda t: re.sub(r'\W+', '', str(t or '').lower())


def arruma(t):
    """sinais quebrados da planilha, sem trocar palavra"""
    t = str(t or '').replace('\r', '').replace('\xa0', ' ').replace('\u200b', '').replace('\xad', '').replace('¬', '')
    t = re.sub(r'(?<=no)¿(?=\d)|(?<=n)¿(?= ?\d)', 'º ', t)
    t = re.sub(r'(?<=\s)¾(?=\s)', '—', t)
    t = t.replace('¿', ' ').replace('c¸ã', 'çã').replace('ç¸', 'ç')
    t = re.sub(r'[ \t]+', ' ', t)
    return re.sub(r' +([,.;:])(?=\s|$)', r'\1', t).strip()


par = lambda t: [x.strip() for x in arruma(t).split('\n') if re.search(r'\w', x)]
MIN = {'da', 'de', 'do', 'das', 'dos', 'e'}
nome = lambda m: 'Ministro Presidente' if 'PRESIDENTE' in str(m).upper() else 'Min. ' + ' '.join(w if w in MIN else w.capitalize() for w in re.sub(r'(?i)^min\.? ', '', arruma(m)).lower().split())
mil = lambda n: f'{int(n):,}'.replace(',', '.') if str(n).isdigit() else str(n)


def le_planilha(arq):
    import openpyxl
    s = openpyxl.load_workbook(arq, read_only=True).active
    R = s.iter_rows(values_only=True)
    H = next(R)
    return [dict(zip(H, r)) for r in R if r and r[0]]


def reduz(L):
    """uma entrada por texto; o mesmo julgamento com vários processos vem em várias linhas"""
    E = defaultdict(dict)
    med = {}
    dia = lambda l: str(l['Data Julgamento'])[:10] if l['Data Julgamento'] else ''
    for l in L:
        med.setdefault(int(l['Informativo']), []).append(dia(l))
    import datetime as D
    o = lambda d: D.date.fromisoformat(d).toordinal()
    med = {e: median([o(d) for d in v if d] or [0]) for e, v in med.items()}
    es = sorted(med)
    viz = {e: median([med[x] for x in es[max(0, i - 4):i + 5] if med[x]]) for i, e in enumerate(es)}
    fora = []
    for l in L:
        e = int(l['Informativo'])
        cl, u = arruma(l['Classe Processo']), arruma(l['UF'])
        inc = arruma(l['Incidente Julgamento'])
        p = f"{cl} {mil(l['Número Processo'])}{' ' + inc if inc else ''}{'/' + u if u else ''}"
        d = dia(l)
        if d and abs(o(d) - viz[e]) > 150:
            fora.append((e, p, d))
            d = ''
        rd = arruma(l['Redator Acórdão'])
        P = f"{p}, Rel. {nome(l['Relator'])}" + (f", redator do acórdão {nome(rd)}" if rd else '') + f", {arruma(l['Órgão Julgador'])}" + (f", julgado em {'/'.join(reversed(d.split('-')))}" if d else '') + (' (sessão virtual)' if l['Tipo Julgamento'] == 'Virtual' and e >= 900 else '') + '.'
        te, re_ = par(l['Tese Julgado']), par(l['Resumo'])
        n = par(l['Notícia']) or par(l['Notícia completa'])
        if not l['Notícia']:      # na coluna completa, o começo repete a tese e o resumo
            ja = {nz(x) for x in te + re_}
            while n and nz(n[0]) in ja:
                n.pop(0)
        if n and re_ and nz(n[0]) == nz(' '.join(re_)) and len(n) > 1:
            n = n[1:]
        k = nz(' '.join(n))[:3000] + '|' + nz(' '.join(te + re_))[:600] or nz(l['Título']) + p
        x = E[e].get(k)
        if not x:
            x = E[e][k] = dict(t=' '.join(par(l['Título'])), p=p, P=[], j=d, r=[], T=te, R=re_, N=n, L=[], m='', g=0, s='', o='')
        if P not in x['P']:
            x['P'].append(P)
        x['j'] = x['j'] or d
        for r in str(l['Ramo Direito'] or '').split(';'):
            if r.strip() and r.strip() not in x['r']:
                x['r'].append(r.strip())
        for y in par(l['Legislação']):
            if y not in x['L']:
                x['L'].append(y)
        if l['Tema RG']:
            x['m'] = x['m'] or str(l['Tema RG']).strip()
        if l['Repercussão Geral'] == 'Sim':
            x['g'] = 1
        if l['Data Julgamento'] and not d:
            x['z'] = 1      # data que não combina com a edição: não é mostrada
        if l['Situação Julgamento'] == 'Suspenso':
            x['s'] = 'Julgamento suspenso'
        ob = ' '.join(par(l['Observação']))
        if ob and not x['o'] and not re.match(r'(?i)clipping', ob):
            x['o'] = ob
        if max(len(str(l['Notícia'] or '')), len(str(l['Notícia completa'] or ''))) > 32700:
            x['c'] = 1      # a planilha corta o texto que passa do limite da célula
    # data da edição: a do julgamento mais novo. Data digitada errada na planilha aparece porque quebra a ordem das edições
    import bisect
    C = {e: sorted({x['j'] for x in E[e].values() if x['j'] and abs(o(x['j']) - viz[e]) < 75}) for e in es}
    T, I, ant = [], [], {}      # maior sequência de edições em ordem de data
    for e in es:
        if C[e]:
            z = bisect.bisect_right(T, C[e][-1])
            ant[e] = I[z - 1] if z else None
            T[z:z + 1], I[z:z + 1] = [C[e][-1]], [e]
    bom, e = set(), I[-1]
    while e is not None:
        bom.add(e)
        e = ant[e]
    ED, u = {}, ''
    for i, e in enumerate(es):
        if e in bom:
            u = C[e][-1]
        else:
            teto = next((C[y][-1] for y in es[i:] if y in bom), '9999')
            v = [d for d in C[e] if u <= d <= teto]
            u = v[-1] if v else u
        ED[e] = dict(d=u, itens=list(E[e].values()))
    return ED, fora


def guarda(ED, base='robo/stf-dados', parte=3500000):
    b = lzma.compress(json.dumps(ED, ensure_ascii=False, separators=(',', ':')).encode(), preset=9 | lzma.PRESET_EXTREME)
    for i in range(0, len(b), parte):
        open(f'{base}-{i // parte + 1}.xz', 'wb').write(b[i:i + parte])
    return len(b)


# erros da planilha do tribunal, conferidos no texto do próprio julgado e no processo (02/01/2027)
ACERTO = {
    ('1030', 'HC 162.553 AgR/CE'): [('Plenário', 'Segunda Turma')],
    ('1030', 'RE 1.313.494/MG'): [('Plenário', 'Primeira Turma')],
    ('999', 'HC 181.978 AgR/RJ'): [('Plenário', 'Segunda Turma')],
    ('894', 'HC 136.720 QO/PB'): [('Primeira Turma', 'Segunda Turma')],
    ('894', 'HC 141.949/DF'): [('Primeira Turma', 'Segunda Turma')],
    ('961', 'Rcl 15.551 AgR/GO'): [('Primeira Turma', 'Segunda Turma')],
    ('924', 'Inq 4.244/DF'): [('Primeira Turma', 'Segunda Turma')],
    ('927', 'ADI 3.510/DF'): [('ADI 3.510/DF', 'ADI 3.150/DF'), ('Rel. Min. Marco Aurélio,', 'Rel. Min. Marco Aurélio, redator do acórdão Min. Luís Roberto Barroso,')],
    ('954', 'ADI 1.151.237/SP'): [('ADI 1.151.237/SP', 'RE 1.151.237/SP')],
    ('919', 'RE 514 MC-Ref/SP'): [('RE 514 MC-Ref/SP', 'ADPF 514 MC-Ref/SP'), ('Min. Marco Aurélio', 'Min. Edson Fachin')],
}


def itens():
    F = sorted(glob.glob('robo/stf-dados-*.xz'))
    E = json.loads(lzma.decompress(b''.join(open(f, 'rb').read() for f in F))) if F else {}
    for (e, p), T in ACERTO.items():
        for x in E.get(e, {}).get('itens', []):
            for i, P in enumerate(x['P']):
                if P.startswith(p + ','):
                    for a, b in T:
                        P = P.replace(a, b)
                    x['P'][i] = P
                    if x['p'] == p:
                        x['p'] = P.split(', Rel.')[0]
    return E


# ------------------------------------------- legislação citada, campo próprio da planilha
def legislacao(L, linhas, ano, texto):
    """(lei, artigo) do campo Legislação: 'CF/1988: arts. 5º, LV; 37, § 6º' e 'art. 2º, § 1º, da Lei 8.072/1990'"""
    R = []
    fora = set()
    if ano < '2016-03-18' and not re.search(r'CPC/(?:20)?15|[Nn]ovo CPC', texto):
        fora.add('cpc')
    if ano < '2003-01-11' or re.search(r'CC/(?:19)?16|Código Civil de 1916', texto):
        fora.add('cc')
    if ano < '2012-05-28':
        fora.add('cfl')

    def arts(t):
        """números de artigo; os de parágrafo (§) ficam de fora"""
        O, q, dup = [], False, False
        for m in re.finditer(r'§§|§|[Pp]ar[áa]grafos?|(?i:\barts?\b\.?|\bartigos?\b)|;|\b(?:\d{1,2}\.\d{3}|\d{1,4})(?:[º°ª]|o\b)?(?:-[A-Z]{1,2}\b)?|\be\b|,', t):
            x = m[0]
            if x == '§§' or x.lower() == 'parágrafos':
                q = dup = True
            elif x == '§' or x.lower().startswith('par'):
                q, dup = True, False
            elif x == ';' or re.match('(?i)art', x):
                q = dup = False
            elif x[0].isdigit():
                if t[max(0, m.start() - 3):m.start()].strip().endswith(('n.', 'nº', '/')) or re.match(r'/\d|%', t[m.end():]):
                    continue
                if q:
                    q = dup
                else:
                    O.append(re.sub(r'[.º°ª]|o$', '', x))
        return O

    def poe(l, ns):
        for n in ns:
            if l not in fora and L.tem(l, n) and (l, n) not in R:
                R.append((l, n))
    for li in linhas:
        if re.search(r'(?i)\bestad(?:o|ual)\b|munic|\bdistrit|CF/(?:19)?(?:67|69|46|37)|EC 1/(?:19)?69|[Cc]onstitui[çc][ãa]o (?:de|do|da) (?!18|Rep|19?88)', li) and not re.match(r'\W*(?:CF/1988|CF|CP|CPP|CPC|CTN)\b[^A-Z]*$', li):
            li = re.split(r'(?i)(?:lei|lc|constitui)[^:;\n]*(?:estad|munic|distrit)', li)[0]
            if re.search(r'CF/(?:19)?(?:67|69|46)', li):
                continue
        V = L.leis(li)
        if not V:
            continue
        ini = [(a, b, l) for a, b, l in V]
        # 'LEI: arts.' ou 'LEI, arts.'  ->  o que vem depois é dela; 'arts. da LEI' -> o que vem antes
        ant = 0
        for i, (a, b, l) in enumerate(ini):
            antes = li[ant:a]
            prox = ini[i + 1][0] if i + 1 < len(ini) else len(li)
            dep = li[b:prox]
            if re.search(r'(?i)\bart(?:s|igos?)?\b', antes) and re.search(r'(?:\bd[oa]s?|\bc/c)\s*$', antes):
                if l:
                    poe(l, arts(antes[re.search(r'(?i)\bart(?:s|igos?)?\b', antes).start():]))
                ant = b
            else:
                m = re.match(r'[^A-Za-z]*(?:\([^)]*\)[^A-Za-z]*)?(?:de (?:19|20)\d\d\W*)?(?=[Aa]rts?\b|[Aa]rtigos?\b|ART)', dep)
                if m:
                    # se a próxima lei está ligada por 'da', os últimos artigos são dela
                    y = dep
                    z = re.search(r'(?:[;,]| e) *(?=[Aa]rt(?:s|igos?)?\.?[^;]*\bd[oa]s?\s*$)', y) if i + 1 < len(ini) else None
                    if z:
                        ant = b + z.end()
                        y = y[:z.start()]
                    else:
                        ant = prox
                    if l:
                        poe(l, arts(y))
                else:
                    ant = b
    return R


def resumo(P, n=340):
    """as primeiras frases do texto, sem cortar no meio de abreviatura"""
    import julgados
    F = []
    for f in re.split(r'(?<=[a-zà-ú)\d”"]{2}\.) (?=[A-ZÀ-Ú"“(])', ' '.join(P)):
        if F and julgados.ABREV.search(F[-1]):
            F[-1] += ' ' + f
        else:
            F.append(f)
    b = ''
    for f in F:
        if b and len(b) + len(f) > n:
            break
        b += (' ' if b else '') + f
    return b if len(b) < 460 else re.sub(r'\s\S*$', '', b[:440]) + '…'


def julgado(L, e, D, i, x):
    """(ficha curta, texto inteiro) no formato de julgados.py; v=2 diz que o texto inteiro está em i-stf-<edição>.json"""
    import julgados
    o = dict(k=f'stf-{e}-{i + 1}', T='STF', e=e, D=D)
    if x['j']:
        o['j'] = x['j']
    o['p'] = x['p']
    o['P'] = x['P'] + ([x['o']] if x['o'] and not re.match(r'(?i)julgamento conjunto|julgamento em conjunto', x['o']) else [])
    o['r'] = list(dict.fromkeys(julgados.materia(r) for r in x['r']))
    o['t'] = x['t'] or resumo(x['N'] or x['R'], 100)
    o['d'] = [y for t in (x['T'] or x['R']) for y in re.sub(r'(?<=[;.:]) (?:e )?(?=(?:[IVX]{1,5}|\d{1,2}) ?[-–)] ?[A-ZÀ-Ú]|\([ivx]{1,4}\) )', '\n', t).split('\n')]
    F = list(x['N'])
    if x['T'] and x['R']:
        F = ['Resumo: ' + x['R'][0]] + x['R'][1:] + F
    ja = nz(' '.join(o['d']))
    o['b'] = resumo(next((P for P in ([x['R']] if x['T'] else []) + [x['N'][i:] for i in range(len(x['N']))] if P and nz(P[0])[:200] not in ja), []))
    if F:
        o['v'] = 2
    else:
        del o['b']
    if x.get('c'):
        F.append('O arquivo do STF corta este texto aqui, por causa do tamanho. A íntegra está na edição do informativo, no site do tribunal.')
    if x['s']:
        o['s'] = x['s']
    if x['g'] or x['m']:
        o['G'] = 1
    m = re.fullmatch(r'\d{1,4}', x['m'].replace('.', ''))
    if m:
        o['g'] = m[0]
    q = x['j'] or D
    c = legislacao(L, x['L'], q, ' '.join(x['L'] + x['N'])) if x['L'] else [y for y in L.cita('\n'.join(x['T'] + x['R'] + x['N'])) if not (y[0] == 'cpc' and q < '2016-03-18' or y[0] == 'cc' and q < '2003-01-11' or y[0] == 'cfl' and q < '2012-05-28')]
    if c:
        o['l'] = c[:20]
    return o, F
