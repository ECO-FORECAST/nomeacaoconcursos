"""Monta a área de jurisprudência do site a partir dos informativos já guardados em julgados/<tribunal>-<ano>.json.

Escreve julgados/indice.json, recentes.json, a-<ano>.json, m-<matéria>.json e l-<lei>.json.
O texto do tribunal é copiado sem mudança; aqui só se separa por data, matéria e artigo de lei.
"""
import glob, json, os, re, unicodedata
from collections import Counter

sem = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', sem(s).lower()).strip('-')

# nomes de matéria que o tribunal usa de mais de um jeito
JUNTA = {'direito administrativo militar': 'Direito Administrativo', 'direito registral': 'Direito Notarial e Registral', 'direito notarial': 'Direito Notarial e Registral', 'direito registral e notarial': 'Direito Notarial e Registral', 'direito falimentar': 'Direito Empresarial', 'direito marcario': 'Direito da Propriedade Intelectual', 'direito autoral': 'Direito da Propriedade Intelectual', 'propriedade industrial': 'Direito da Propriedade Intelectual', 'direito da propriedade industrial': 'Direito da Propriedade Intelectual', 'direito processual do trabalho': 'Direito do Trabalho', 'execucao penal': 'Execução Penal', 'direito processual trabalhista': 'Direito do Trabalho', 'direito penal militar': 'Direito Militar', 'direito processual penal militar': 'Direito Militar', 'direito militar': 'Direito Militar', 'direito do idoso': 'Direito dos Grupos Vulneráveis', 'direito da pessoa idosa': 'Direito dos Grupos Vulneráveis', 'direito da pessoa com deficiencia': 'Direito dos Grupos Vulneráveis', 'direito dos povos originarios': 'Direito dos Grupos Vulneráveis', 'direito de familia': 'Direito Civil', 'direito das sucessoes': 'Direito Civil', 'direito comercial': 'Direito Empresarial', 'direito bancario': 'Direito Empresarial', 'direito financeiro': 'Direito Financeiro', 'recuperacao judicial': 'Direito Empresarial', 'direito internacional privado': 'Direito Internacional', 'direito internacional publico': 'Direito Internacional'}
MIN = {'da', 'de', 'do', 'das', 'dos', 'e'}


def materia(r):
    r = re.sub(r'\s+', ' ', r).strip(' .')
    k = sem(r).lower()
    if k in JUNTA:
        return JUNTA[k]
    return ' '.join(w if w in MIN else w.capitalize() for w in r.lower().split())


def separa(r):
    """'DIREITO CIVIL E PROCESSUAL CIVIL' são duas matérias"""
    m = re.match(r'(?i)(.*\S) E (?:DIREITO )?(PROCESSUAL .+|DO TRABALHO)$', r.strip())
    return [m[1], 'DIREITO ' + m[2]] if m else [r]


# ------------------------------------------------- artigos de lei citados
CODIGO = [('cf', r'Constitui[çc][ãa]o(?: da Rep[úu]blica)?(?: Federal)?(?: de 1988|/1988|/88)?(?: \(CF(?:/1988|/88)?\))?|\bCRFB(?:/1988|/88)?|\bCF(?:/1988|/88)?\b'), ('cpc', r'C[óo]digo de Processo Civil(?: de 2015|/2015)?(?: \(CPC(?:/2015)?\))?|\bCPC(?:/2015|/15)?\b'), ('cpp', r'C[óo]digo de Processo Penal(?! Militar)(?: \(CPP\))?|\bCPP\b'), ('cppm', r'C[óo]digo de Processo Penal Militar(?: \(CPPM\))?|\bCPPM\b'), ('cpm', r'C[óo]digo Penal Militar(?: \(CPM\))?|\bCPM\b'), ('cp', r'C[óo]digo Penal(?! Militar)(?: \(CP\))?|\bCP\b'), ('cc', r'C[óo]digo Civil(?: de 2002|/2002)?(?: \(CC(?:/2002)?\))?|\bCC(?:/2002|/02)?\b'), ('cdc', r'C[óo]digo de Defesa do Consumidor(?: \(CDC\))?|\bCDC\b'), ('ctn', r'C[óo]digo Tribut[áa]rio Nacional(?: \(CTN\))?|\bCTN\b'), ('ctb', r'C[óo]digo de Tr[âa]nsito Brasileiro(?: \(CTB\))?|\bCTB\b'), ('ce', r'C[óo]digo Eleitoral'), ('cfl', r'C[óo]digo Florestal'), ('clt', r'Consolida[çc][ãa]o das Leis do Trabalho(?: \(CLT\))?|\bCLT\b'), ('adct', r'Ato das Disposi[çc][õo]es Constitucionais Transit[óo]rias(?: \(?-? ?ADCT\)?)?|\bADCT\b')]
APELIDO = {r'Estatuto da Crian[çc]a e do Adolescente(?: [(-] ?ECA\)?)?|\bECA\b': 'lei 8069', r'Lei de Execu[çc][ãa]o Penal(?: \(LEP\))?|\bLEP\b': 'lei 7210', r'Lei Maria da Penha': 'lei 11340', r'Lei de Drogas': 'lei 11343', r'Lei de Introdu[çc][ãa]o [àa]s Normas do Direito Brasileiro(?: \(LINDB\))?|\bLINDB\b': 'decreto-lei 4657', r'Lei de Improbidade Administrativa': 'lei 8429', r'Estatuto do Desarmamento': 'lei 10826', r'Estatuto da Pessoa Idosa|Estatuto do Idoso': 'lei 10741', r'Lei de Arbitragem': 'lei 9307', r'Lei de Execu[çc][ãa]o Fiscal(?: \(LEF\))?|Lei de Execu[çc][õo]es Fiscais|\bLEF\b': 'lei 6830', r'Lei Geral de Prote[çc][ãa]o de Dados(?: Pessoais)?(?: \(LGPD\))?|\bLGPD\b': 'lei 13709', r'Marco Civil da Internet': 'lei 12965', r'Lei de Registros P[úu]blicos(?: \(LRP\))?': 'lei 6015', r'Lei de Propriedade Industrial(?: \(LPI\))?': 'lei 9279', r'Estatuto da Advocacia(?: e da OAB)?|Estatuto da OAB|\bEAOAB\b': 'lei 8906'}
NUM = r'(?P<t>Lei Complementar|LC|Decreto[- ]?[Ll]ei|DL|Lei|Decreto)(?: Federal)?(?: n[.º°o]*)? ?(?P<n>\d{1,2}\.\d{3}|\d{2,5})(?:/(?P<a>\d{2,4}))?'
VELHO = r'(?:CPC(?:/| de )(?:19)?73|C[óo]digo de Processo Civil (?:de |/)1973(?: \(CPC/1973\))?|CC(?:/| de )(?:19)?16|C[óo]digo Civil (?:de |/)1916(?: \(CC/1916\))?|C[óo]digo de Processo Civil de 1939)'
ART = r'\b[Aa]rts?\. ?(?P<l>\d{1,2}\.\d{3}|\d{1,4})'


class Leis:
    """acha, no vade-mécum do site, a lei que o julgado cita"""

    def __init__(s, S):
        s.nome = {l['id']: l['nome'] for l in S['leis']}
        s.l = {l['id']: l for l in S['leis']}
        s.por = {}
        est = {g['nome'] for g in S['grupos'] if g['nome'].startswith(('Leis de ', 'Leis do ', 'Constituições'))}
        for g in S['grupos']:
            for i in g['itens']:
                m = re.match(r'(Lei Complementar|Decreto-lei|Lei|Decreto) ([\d.]+)/(\d{4})$', i[1] or '', re.I)
                if m and i[3] and g['nome'] not in est:
                    s.por[f"{m[1].lower()} {m[2].replace('.', '')}"] = (i[3], m[3])
        p = [(VELHO, None)] + [(r, k) for k, r in CODIGO]
        for r, k in APELIDO.items():
            if k in s.por:
                p.append((r, s.por[k][0]))
        s.p = [(re.compile(r), k) for r, k in p if k is None or k in s.l]
        s.num = re.compile(NUM)

    def tem(s, lei, a):
        l = s.l[lei]
        a = a.upper()
        return any(int(a) >= f[0] and int(a) <= f[1] for f in l['fx']) if a.isdigit() else a in [x.upper() for x in l['sx']]

    def leis(s, t):
        """(começo, fim, lei) de cada lei citada; None quando não está no site ou não vale mais"""
        O = []
        livre = lambda a, b: not any(a < y and b > x for x, y, _ in O)
        for r, k in s.p:
            for m in r.finditer(t):
                if livre(*m.span()):
                    O.append((*m.span(), k))
        for m in s.num.finditer(t):
            if livre(*m.span()):
                tp = {'lc': 'lei complementar', 'dl': 'decreto-lei'}.get(m['t'].lower(), m['t'].lower().replace('decreto lei', 'decreto-lei'))
                v = s.por.get(f"{tp} {m['n'].replace('.', '')}")
                ok = v and (not m['a'] or m['a'][-2:] == v[1][-2:])
                O.append((*m.span(), v[0] if ok else None))
        return sorted(O, key=lambda x: x[0])

    def cita(s, t):
        """pares (lei, artigo) citados em um texto"""
        R = []
        for f in re.split(r'(?<=[a-zà-ú)\d]{2})[;.] (?=[A-ZÀ-Ú(])|\n', t):
            L = s.leis(f)
            if not L:
                continue
            for m in re.finditer(ART, f):
                # números da lista: "arts. 5º, 37 e 109"
                c = f[m.start():]
                q = re.match(r'[Aa]rts?\. ?((?:\d{1,2}\.\d{3}|\d{1,4})[º°o]?(?:-[A-Z]{1,2}\b)?(?:(?:, (?:[IVXL]+|caput)(?=[ ,]))*(?:, e |, | e | c/c | a )(?:\d{1,2}\.\d{3}|\d{1,4})[º°]?(?:-[A-Z]{1,2}\b)?(?![\d/.]*/\d))*)', c)
                if not q:
                    continue
                ns = [re.sub(r'[.º°]', '', x) for x in re.findall(r'(?:\d{1,2}\.\d{3}|\d{1,4})(?:[º°]|(?=-))?(?:-[A-Z]{1,2}\b)?', q[1])]
                fim = m.start() + q.end()
                if re.match(r'[Aa]rt\.', c):
                    ns = ns[:1]
                dep = next((x for x in L if x[0] >= fim), None)
                ant = next((x for x in reversed(L) if x[1] <= m.start()), None)
                alvo = None
                meio = f[fim:dep[0]] if dep else ''
                if dep and re.search(r'(?:\bd[oa]s?|\bao?|\bc/c)\s*$', meio.rstrip() + ' ') and not re.search(r'\bLei\b', meio):
                    alvo = dep
                elif ant and re.match(r'[\s,(–-]*', f[ant[1]:]) and ant[0] < 12:
                    alvo = ant
                if alvo and alvo[2]:
                    for n in ns:
                        if s.tem(alvo[2], n) and (alvo[2], n) not in R:
                            R.append((alvo[2], n))
        return R


def compacta(T, e, d, k, i, L):
    P = i.get('p', [])
    pr = re.match(r'(.{4,80}?), (?:Rel|Min|relat)', P[0]) if P else None
    o = dict(k=f"{T.lower()}-{i.get('c') or f'{e}-{k + 1}'}", T=T, e=e, D=d)
    if i.get('j'):
        o['j'] = i['j']
    o['p'] = pr[1].strip() if pr else 'Processo em segredo de justiça' if P and 'segredo' in P[0][:60] else (P[0][:80] if P else '')
    if P:
        o['P'] = P
    o['r'] = list(dict.fromkeys(materia(y) for r in i.get('r', []) for y in separa(r)))
    o['t'] = i.get('t', '')
    o['d'] = i.get('d', [])
    b = i.get('o', '').upper()
    if 'CANCELAMENTO' in b:
        o['s'] = 'Afetação cancelada'
    elif 'AFETA' in b:
        o['s'] = 'Vai ser julgado, ainda sem tese'
    elif 'PROPOSTA' in b and not o['d']:
        o['s'] = 'Proposta, ainda sem decisão'
    elif 'CONCLU' in b:
        o['s'] = 'Julgamento não concluído'
    elif not o['d']:
        o['s'] = 'Sem tese publicada no informativo'
    if 'REPETITIVO' in b:
        o['R'] = 1
    txt = '\n'.join(i.get('a', []) + [o['t']] + o['d'])
    c = L.cita(txt)
    if c:
        o['l'] = c[:14]
    m = re.findall(r'Tema(?: Repetitivo)?(?: n\.)? (\d{1,2}\.\d{3}|\d{1,4})(?!\d*/STF)', ' '.join(P))
    if m and T == 'STJ':
        o['m'] = m[0].replace('.', '')
    return o


def monta():
    S = json.load(open('leis.json'))
    L = Leis(S)
    I, ED = [], []
    for f in sorted(glob.glob('julgados/st[fj]-*.json')):
        A = json.load(open(f))
        for n, e in A['edicoes'].items():
            X = [compacta(A['tribunal'], int(n), e['d'], k, i, L) for k, i in enumerate(e['itens']) if not i.get('cru')]      # súmula nova já está em Súmulas do STJ
            X = [x for x in X if x['d'] or x['t']]
            ED.append([A['tribunal'], int(n), e['d'], len(X), sum('s' in x for x in X)])
            I += X
    vis = Counter(x['k'] for x in I)
    for x in I:
        if vis[x['k']] > 1:
            x['k'] += f"-{x['e']}"
    I.sort(key=lambda x: (x['D'], x['e']), reverse=True)
    ED.sort(key=lambda x: (x[2], x[1]), reverse=True)
    for f in glob.glob('julgados/[mla]-*.json') + glob.glob('julgados/recentes.json'):
        os.remove(f)
    g = lambda n, o: json.dump(o, open(f'julgados/{n}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for a in sorted({x['D'][:4] for x in I}):
        g('a-' + a, [x for x in I if x['D'][:4] == a])
    M = Counter(r for x in I for r in x['r'])
    for r in M:
        g('m-' + slug(r), [x for x in I if r in x['r']])
    LE = {}
    for x in I:
        for l, a in x.get('l', []):
            LE.setdefault(l, Counter())[a] += 1
    for l in LE:
        g('l-' + l, [x for x in I if any(y[0] == l for y in x.get('l', []))])
    g('recentes', I[:80])
    g('indice', dict(atualizado=max(e[2] for e in ED), total=len(I), edicoes=ED, materias=[[slug(r), r, n] for r, n in M.most_common()], leis={l: dict(c) for l, c in LE.items()}))
    return I, ED, M, LE


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    I, ED, M, LE = monta()
    print(len(I), len(ED), M.most_common(40), {k: sum(v.values()) for k, v in LE.items()})
