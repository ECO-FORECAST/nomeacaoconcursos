"""Teses do STJ (recursos repetitivos, IAC, SIRDR e PUIL) a partir do arquivo de dados abertos do próprio tribunal.

A tese é copiada como o tribunal publicou. O que foi cancelado ou ainda não foi julgado entra marcado.
"""
import csv, html, io, json, os, re, time
from collections import Counter

BASE = 'https://dadosabertos.web.stj.jus.br/dataset/precedentes-qualificados'
R1 = 'https://dadosabertos.web.stj.jus.br/dataset/4238da2f-c07b-4c1a-b345-4402accacdcf/resource/'
CSVS = [R1 + 'df29da13-7d6b-41ba-ad96-cd1a5bbd191c/download/temas.csv', R1 + '764de222-f27b-4f1f-a1c6-53be1e91729c/download/temas.csv']
PDFS = {'tjba_julgado': 'https://www.tjba.jus.br/nugep/wp-content/uploads/2026/04/STF_Merito-julgado-0604.pdf', 'tjba_transito': 'https://www.tjba.jus.br/nugep/wp-content/uploads/2025/10/Planilha-Temas-STF_Transito-em-julgado.pdf',
        'tjsc': 'https://www.tjsc.jus.br/documents/3133632/3200309/RG+-+Repercuss%C3%A3o+Geral+%28STF%29+-+COMPLETA/ac315af7-e333-81a6-cb06-bda09a4f2533'}


def limpo(t):
    """tira as marcas de página da internet e devolve os parágrafos"""
    t = html.unescape(html.unescape(t or '')).replace('\xa0', ' ').replace('\r', '')
    t = re.sub(r'(?i)<br\s*/?>|</p>|</div>|</li>', '\n', t)
    t = re.sub(r'<[^<>]{1,200}>', '', t)
    P = [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n')]
    return [x for x in P if re.search(r'\w', x)]


def le(g):
    import urllib.request
    er = []
    for u in CSVS:
        try:
            q = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'}), timeout=120)
            b = q.read()
            er.append(q.status)
            if b'numeroPrecedente' in b[:3000]:
                yield u, b
        except Exception as e:
            er.append(repr(e)[:90])
    if 200 not in er:
        raise RuntimeError(f'STJ não abriu: {er}')


def tabela(b):
    try:
        t = b.decode('utf-8-sig')
    except UnicodeDecodeError:
        t = b.decode('cp1252')
    c = t.split('\n', 1)[0]
    sep = max(',;|\t', key=c.count)
    csv.field_size_limit(10 ** 8)
    return list(csv.DictReader(io.StringIO(t, newline=''), delimiter=sep))


ORG = {'CE': 'pela Corte Especial', 'S1': 'pela Primeira Seção', 'S2': 'pela Segunda Seção', 'S3': 'pela Terceira Seção'}
RAMO = [('PROCESSUAL PENAL MILITAR', 'Direito Processual Penal'), ('PENAL MILITAR', 'Direito Penal'), ('PROCESSUAL PENAL', 'Direito Processual Penal'), ('PENAL', 'Direito Penal'), ('PROCESSUAL CIVIL', 'Direito Processual Civil'), ('CONSUMIDOR', 'Direito do Consumidor'), ('PREVIDENCI', 'Direito Previdenciário'), ('TRIBUT', 'Direito Tributário'), ('ADMINISTRATIVO', 'Direito Administrativo'), ('SAÚDE', 'Direito da Saúde'), ('CRIANÇA', 'Direito da Criança e do Adolescente'), ('AMBIENTAL', 'Direito Ambiental'), ('ELEITORAL', 'Direito Eleitoral'), ('ASSISTENCIAL', 'Direito Assistencial'), ('TRABALHO', 'Direito do Trabalho'), ('INTERNACIONAL', 'Direito Internacional'), ('EDUCA', 'Direito à Educação'), ('MARÍTIMO', 'Direito Marítimo'), ('CIVIL', 'Direito Civil')]


def ramo_de(nome):
    n = nome.upper()
    return next((r for c, r in RAMO if c in n), None) if n.startswith('DIREITO') or n.startswith('REGISTROS') else None


def partes(a):
    """'287- DIREITO PENAL, 3603- Crimes Previstos...' -> [('287', 'DIREITO PENAL'), ...]"""
    return [(m[1], m[2].strip(' ,')) for m in re.finditer(r'(?:^|, )(\d{1,6})- (.*?)(?=, \d{1,6}- |$)', a)]


def ramos(T):
    """matéria de cada precedente: a do próprio assunto; se faltar, a que mais acompanha aquele assunto no arquivo"""
    par = {}
    for x in T:
        P = partes((x.get('Assuntos') or '').replace('\n', ' '))
        r = [ramo_de(n) for c, n in P if ramo_de(n)]
        for c, n in P:
            if r and not ramo_de(n):
                par.setdefault(c, Counter())[r[0]] += 1

    def f(assuntos, org):
        P = [p for a in assuntos for p in partes(a.replace('\n', ' '))]
        for c, n in P:
            if ramo_de(n):
                return ramo_de(n)
        v = Counter()
        for c, n in P:
            v += par.get(c, Counter())
        return v.most_common(1)[0][0] if v else {'S3': 'Direito Penal'}.get(org, 'Outras matérias')
    return f


def paragr(t):
    t = re.sub(r'([^\s.\d]|\d{3})([.;:])(?=(?:\d{1,2}\.){1,3} ?[A-ZÀ-Ú])', r'\1\2\n', t or '')
    t = re.sub(r'(?<=[.;:])(?=\d{1,2}\) ?[A-ZÀ-Ú]|\d\.\d\) ?\w|[a-h]\) ?\w)', '\n', t)
    t = re.sub(r'(?<=[a-zà-ú)]{3}\.)(?=[A-ZÀ-Ú][a-zà-ú]+ )', '\n', t)
    o = []
    for x in limpo(t):
        x = re.sub(r'\s+([,.;:])(?=\s|$)', r'\1', x).strip()
        if len(x) > 1 and x[0] in '"“' and x[-1] in '"”' and not re.search('["“”]', x[1:-1]):
            x = x[1:-1].strip()
        o.append(x)
    return o


ESTR = r'[<>�]|&\w+;|\s[,.;]\s|[a-zà-ú]\.[A-ZÀ-Ú][a-zà-ú]|https?:|  '
num = lambda v, m: int(v) if re.fullmatch(r'\d{1,4}', (v or '').strip()) and 0 < int(v) <= m else 0
dbr = lambda d, dia: '/'.join(reversed(d.split('-'))) if re.fullmatch(r'20\d\d-\d\d-\d\d', d or '') and '2008' < d <= dia else ''


def item(v, dia, ramo):
    te, qu = paragr(v.get('teseFirmada')), paragr(v.get('questaoSubmetidaAJulgamento'))
    s = v['situacao'].strip()
    r = 'cancelado' if s.startswith('Cancelad') else 'revisado' if s == 'Revisado' else '' if te else 'sem tese' if s.startswith(('Trânsito', 'Sem Processo')) else 'ainda sem tese'
    t = []
    if te:
        t += ['#Tese cancelada' if r == 'cancelado' else '#Tese firmada'] + te
    elif r == 'cancelado':
        t += ['Tema cancelado pelo STJ, sem tese em vigor.']
    elif r == 'sem tese':
        t += ['O arquivo do STJ não traz tese para este número.']
    else:
        t += ['O STJ ainda não firmou a tese deste tema.']
    if qu:
        t += ['#Questão submetida a julgamento'] + qu
    for c, n in (('delimitacaoJulgado', 'Delimitação do julgado'), ('entendimentoAnterior', 'Entendimento anterior')):
        x = paragr(v.get(c))
        if x and x != te:
            t += ['#' + n] + x
    j, p = dbr(v.get('dataJulgamento'), dia), dbr(v.get('dataPublicacaoAcordao'), dia)
    o = ORG.get((v.get('orgaoJulgador') or '').strip(), '')
    S = {'Trânsito em Julgado': 'trânsito em julgado', 'Acórdão Publicado': 'acórdão publicado', 'Acórdão Publicado - RE Pendente': 'acórdão publicado, com recurso extraordinário pendente no STF', 'Mérito Julgado': 'mérito julgado'}.get(s, s[:1].lower() + s[1:])
    f = [f'Matéria: {ramo}.', f'Situação: {S}.']
    if j and te:
        f.append(f'Julgado em {j}' + (f' {o}' if o else '') + (f', acórdão publicado em {p}' if p else '') + '.')
    su, rg = num(v.get('sumulaOriginada'), 700), num(v.get('numeroRepercussaoGeralSTF'), 1700)
    if su:
        f.append(f'Deu origem à Súmula {su} do STJ.')
    if rg and (v.get('descricaoRepercussaoGeral') or '').strip():
        f.append(f'Tema {rg:,} de repercussão geral do STF relacionado.'.replace(',', '.'))
    t += ['#Dados do julgamento', ' '.join(f)]
    return dict(n=str(int(re.sub(r'\D', '', v['numeroPrecedente']))), r=r, t=t), bool(te)


def stj(g, S, rel, dia, publica=True):
    import sumulas as Z
    R, V, T0 = [], {}, []
    for u, b in le(g):
        T = tabela(b)
        T0 += T
        if V:      # o primeiro arquivo é o mais novo; o segundo só ajuda a descobrir a matéria
            continue
        R.append(f'## {u[-60:]} {len(b)} letras, {len(T)} linhas')
        for x in T:
            k = ((x['tipoPrecedente'] or '').strip() or 'Tema', int(re.sub(r'\D', '', x['numeroPrecedente']) or 0))      # tema de relevância (desde 2026) vem sem o tipo e segue a numeração
            v = V.setdefault(k, dict(x, assuntos=[]))
            for c, y in x.items():
                if c and isinstance(y, str) and y.strip() and not (v.get(c) or '').strip():
                    v[c] = y
            a = (x.get('Assuntos') or '').strip()
            if a and a not in v['assuntos']:
                v['assuntos'].append(a)
    rm = ramos(T0)
    for tipo, lid, sg, nome in (('Tema', 'tstj', 'Tema STJ', 'Teses do STJ em recursos repetitivos'), ('IAC', 'iacstj', 'IAC STJ', 'Teses do STJ em assunção de competência (IAC)'), ('PUIL', 'puilstj', 'PUIL STJ', 'Teses do STJ em uniformização de interpretação de lei (PUIL)')):
        A = sorted((k[1], v) for k, v in ((k, v) for k, v in V.items() if k[0] == tipo) if k[1])
        G, C = {}, Counter()
        for n, v in A:
            r = rm(v['assuntos'], (v.get('orgaoJulgador') or '').strip())
            it, tem = item(v, dia, r)
            G.setdefault('Temas cancelados' if it['r'] == 'cancelado' else r if tem else 'Temas ainda sem tese', []).append(it)
            C[v['situacao'], tem] += 1
        ordem = sorted(x for x in G if not x.startswith('Temas') and x != 'Outras matérias') + [x for x in ('Outras matérias', 'Temas ainda sem tese', 'Temas cancelados') if x in G]
        I = []
        for r in ordem:
            if len(A) > 60:
                I.append(dict(h=3, t=r))
            I += sorted(G[r], key=lambda i: -int(i['n']))
        ns = [n for n, v in A]
        fal = [n for n in range(1, max(ns) + 1) if n not in ns]
        R.append(f'{"OK" if len(ns) == len(set(ns)) and len(fal) < 40 else "REPROVADA"} {nome}: {len(A)}, até {max(ns)}, faltam {fal}; ' + ', '.join(f'{r} {len(G[r])}' for r in ordem))
        R.append('   situações: ' + str(C.most_common(30)))
        cu = [f"{i['n']}: {y}" for x in G.values() for i in x for y in i['t'] if len(y) < 12 and y[0] != '#']
        es = [f"{i['n']}: {y[max(0, m.start() - 25):m.end() + 15]}" for x in G.values() for i in x for y in i['t'] for m in [re.search(ESTR, y)] if m]
        R.append(f'   curtos {cu[:20]}; estranhos {len(es)} {es[:25]}')
        for i in [i for x in G.values() for i in x][:3]:
            R.append('   ' + json.dumps(i, ensure_ascii=False)[:1500])
        if publica and len(ns) == len(set(ns)) and len(fal) < 40:
            Z.grava(S, rel, lid, sg, nome, BASE, I, 'Teses do STF e do STJ', 'Superior Tribunal de Justiça, 1 a ' + f'{max(ns):,}'.replace(',', '.'), dia, 'sum')
    open('robo/rel_teses.txt', 'w').write('\n'.join(R))
    rel += [x for x in R if x.startswith(('OK', 'REPROVADA'))]


def tab_pdf(g, u):
    """linhas de uma planilha publicada em PDF; a linha que continua na outra página é juntada"""
    import subprocess, sys
    import sumulas as Z
    try:
        import pdfplumber
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pdfplumber'], check=True)
        import pdfplumber
    Z.baixa(g, u)
    O = []
    with pdfplumber.open(io.BytesIO(Z.baixa.b)) as d:
        inf = str(d.metadata)[:300]
        for p in d.pages:
            for T in p.extract_tables():
                for l in T:
                    l = [(c or '').strip() for c in l]
                    if not any(l) or re.match(r'(?i)(n[uú]mero )?tema$', l[0].replace('\n', ' ')):
                        continue
                    n = re.match(r'^(\d{1,2}\.\d{3}|\d{1,4})$', l[0])
                    if n or not O:
                        O.append(l)
                    elif not l[0]:
                        O[-1] = [a + ('\n' if a and b else '') + b for a, b in zip(O[-1] + [''] * 9, l)][:max(len(l), len(O[-1]))]
                    else:
                        O.append(l)
            p.close()
    return O, inf


def une(t):
    t = re.sub(r'(?<=\w)-\n(?=\w)', '-', t or '')
    return re.sub(r'\s+', ' ', t).strip()


def paragr_stf(t):
    t = une(t)
    if t[:1] in '"“' and t[-1:] in '"”':
        t = t[1:-1].strip()
    t = re.sub(r'(?<=[;.:]) (?:e )?(?=(?:[IVX]{1,5}|\d{1,2}(?:\.\d{1,2})?) ?[-–)] ?\S|\d{1,2}(?:\.\d{1,2})?\. ?[A-ZÀ-Ú]|\([ivx]{1,4}\) |[a-h]\) )', '\n', t)
    return [x.strip() for x in t.split('\n') if x.strip()]


MAT = {'administrativo': 'Direito Administrativo', 'tributário': 'Direito Tributário', 'processual civil': 'Direito Processual Civil', 'civil': 'Direito Civil', 'consumidor': 'Direito do Consumidor', 'previdenciário': 'Direito Previdenciário', 'penal': 'Direito Penal', 'processual penal': 'Direito Processual Penal', 'eleitoral': 'Direito Eleitoral', 'trabalho': 'Direito do Trabalho', 'internacional': 'Direito Internacional', 'ambiental': 'Direito Ambiental', 'constitucional': 'Direito Constitucional'}


SIT = r'(?:[Tt]rânsito\s+em\s+julgado|Transitado\s+em\s+julgado|Sem\s+repercussão\s+geral|Cancelado|Afetado|Em\s+julgamento|Mérito\s+julgado|Julgado(?:\s+o)?\s+mérito|Acórdão(?:\s+de\s+mérito)?\s+publicado|Tese\s+(?:firmada|fixada)|Reconhecida(?:\s+a)?\s+repercussão\s+geral|Suspenso|Sobrestado|Aguarda[^\n]{0,40}|Julgado)'
MA = '(?:' + '|'.join(sorted(MAT, key=len, reverse=True)) + ')'


def le_tjsc(P):
    """a planilha em texto corrido: número e recurso, assunto, situação, suspensão, tese, matéria"""
    L = []
    for p in P:
        l = [re.sub(r'[ \t]+', ' ', x).strip() for x in p.split('\n')]
        L += [x for x in l if x and not re.match(r'^(TEMA RECURSO PARADIGMA|TESE FIRMADA Mat|Repercussão Geral \(STF\)$|Página \d+$|SUSPENSÃO$|Matéria 01)', x)]
    X = {}
    for x in L:
        u = max(X, default=0)
        x = re.sub(r'^(\d{1,4}) (RE|ARE|AI)(?=\d)', r'\1 \2 ', x)
        m = re.match(r'^(\d{1,4}|\d\.\d{3})(?: +(.*))?$', x)
        v = int(m[1].replace('.', '')) if m else 0
        if m and (v == u + 1 or v == u + 2 and re.match(r'(?:RE|ARE|AI) \d', m[2] or '')) and (not m[2] or re.match(r'(?:RE|ARE|AI|HC|TEMA|Vinculado|MS|RMS|ACO|ADI|Rcl|RHC|SL|SS|Pet|AO)\b', m[2]) or v > 1):
            if m[2] is None or re.match(r'(?:RE|ARE|AI|HC|TEMA|Vinculado|MS|RMS|ACO|ADI|Rcl|RHC|SL|SS|Pet|AO)\b', m[2]):
                X[v] = [m[2] or '']
                continue
        if u:
            X[u].append(x)
    O = {}
    for n, l in X.items():
        t = '\n'.join(l).strip()
        if not t:
            continue
        d = dict(cru=t)
        m = re.match(r'^((?:RE|ARE|AI|HC|MS|RMS|ACO|ADI|Rcl|RHC|SL|SS|Pet|AO)[- ]?[\d.]+(?: ?(?:e|,|/) ?(?:RE|ARE|AI)?[- ]?[\d.]{5,})*)', t)
        d['proc'] = m[1].replace('RE-', 'RE ').replace('ARE-', 'ARE ') if m else ''
        r = t[m.end():].strip() if m else t
        k = [x for x in re.finditer(r'(?:(?<=^)|(?<=\n)|(?<=[.?)”"] )|(?<= ))' + SIT + r'(?=\s|$)', r)]
        k0 = k
        k = [x for x in k if x.start() == 0 or r[x.start() - 1] == '\n' or r[:x.start()].rstrip()[-1:] in '.?)”";']
        k = k or [x for x in k0 if re.match(r'\s*\n', r[x.end():x.end() + 3])][:1]
        if re.match(r'(?:TEMA )?(?:CANCELADO|Cancelado|Vinculado)', r):
            d.update(desc='' if r.startswith('TEMA') else une(r.split('Cancelado')[0]), sit='Cancelado', tese='')
        elif k:
            d['desc'] = une(r[:k[0].start()])
            d['sit'] = une(k[0][0])
            c = r[k[0].end():].strip()
            mm = re.search(r'(?:(?<=\n)|(?<=[.;”"] )|^)((?:' + MA + r'(?:\s*-\s*|\s+|$))+)$', c)
            if mm:
                d['mat'] = re.findall(MA, mm[1])
                c = c[:mm.start()].strip()
            d['tese'] = c
        else:
            d['desc'], d['sit'], d['tese'] = une(r), '', ''
        O[n] = d
    return O


PRE = r'^["“(.\s]*(?:Reconhecida a repercussão geral, impende|Com base no art|Por todo o exposto|Ante o exposto|Pelo exposto|A?nte o exposto|De todo modo|Determino a|O Ministro Relator determinou|Implemento a medida|INDEFIRO|DEFIRO|CONCESSÃO DE EFEITO|Decisão do Ministro|Em \d{1,2}/\d{1,2}/\d{4} na Peti|nos termos do art\. 543-B|O Tribunal, por maioria, determinou a suspensão)'
# onde começa a tese quando antes dela vem a ordem de suspensão, visto um por um
COMECO = {284: '1. Considerando que o STF', 285: '1. Considerando que o STF', 1260: '(I) É possível', 1455: 'É inconstitucional a fixação', 1232: '1 - O cumprimento'}
SEM_TESE = {106, 966, 976, 1209}      # a planilha só traz a ordem de suspensão ou diz que não há tese
RAMO = {'DIREITO ADMINISTRATIVO E OUTRAS MATÉRIAS DE DIREITO PÚBLICO': 'Direito Administrativo e outras matérias de Direito Público', 'DIREITO À EDUCAÇÃO': 'Direito Administrativo e outras matérias de Direito Público', 'DIREITO PROCESSUAL CIVIL E DO TRABALHO': 'Direito Processual Civil e do Trabalho', 'DIREITO ELEITORAL E PROCESSO ELEITORAL DO STF': 'Direito Eleitoral', 'DIREITO ASSISTENCIAL': 'Direito Previdenciário e assistencial', 'DIREITO PREVIDENCIÁRIO': 'Direito Previdenciário e assistencial', 'DIREITO PROCESSUAL PENAL MILITAR': 'Direito Penal Militar', 'REGISTROS PÚBLICOS': 'Direito Civil',
        'administrativo': 'Direito Administrativo e outras matérias de Direito Público', 'processual civil': 'Direito Processual Civil e do Trabalho', 'previdenciário': 'Direito Previdenciário e assistencial'}
nz = lambda t: re.sub(r'[^a-z0-9]', '', une(t).lower())


def limpa_sc(n, t):
    """tira do texto da planilha o que não é tese: matéria que sobrou no fim e ordem de suspensão no começo"""
    t = une(t)
    t = re.sub(r'(?<=[.;”")]) ?(?:' + MA + r'|registros públicos)(?:(?: - | )(?:' + MA + r'|processual))*$', '', t).strip()
    t = re.sub(r'(?<=[.;”")]) ?(?:civil|penal) - processual$', '', t).strip()
    if n in COMECO:
        return t[t.index(COMECO[n]):]
    if re.match(PRE, t):
        m = re.search(r'\((?:[^()]*?)(?:publica|disponibiliza|proferida|decis)[^()]*?\)\.? ?', t)
        return t[m.end():].strip() if m else ''
    return '' if re.match(r'^https?:', t) else t


def limpa_ba(t):
    """'Decisão: O Tribunal ... fixou a seguinte tese: “...”. Tudo nos termos...' -> só a tese"""
    t = une(t)
    if not t.startswith('Decisão:'):
        return re.sub(r' ?\((?:A mesma tese foi fixada|Vide)[^()]*\)\.?$', '', t)
    m = re.search(r'tese[^"“”]{0,140}["“](.*)["”]', t)
    return m[1].strip() if m else ''


def tira_aspas(t):
    t = t.strip()
    if t[:1] in '"“' and not re.search('[”"]', t[1:-1]) and t[-1:] in '"”':
        return t[1:-1].strip()
    if t[:1] in '"“' and not re.search('[”"]', t[1:]) or t[-1:] in '"”' and not re.search('[“"]', t[:-1]):
        return t.strip('"“” ')
    return t


def escolhe(n, o, b):
    """(tese, complemento, motivo): compara as duas planilhas e fica com o texto conferido"""
    s = limpa_sc(n, o['tese']) if o['sit'] not in ('Afetado', 'Em julgamento') and n not in SEM_TESE else ''
    a = limpa_ba(b['tese']) if b else ''
    ns, na = nz(s), nz(a)
    if not s and not a:
        return '', '', 'sem tese'
    if not a:
        q = re.search(r' ?\*?(?:MODULAÇÃO|Modulação)', s)
        return (s[:q.start()], s[q.start():], 'só SC') if q else (s, '', 'só SC')
    if not s:
        return a, '', 'só BA'
    if ns == na:
        return a, '', 'igual'
    k = ns.find(na)
    if k >= 0:      # a planilha mais nova traz a mesma tese e mais alguma coisa depois
        c, fim = 0, len(s)
        for x, y in enumerate(s):
            if c == k + len(na):
                fim = x
                break
            c += bool(re.match('[a-z0-9]', y.lower())) and len(re.sub(r'[^a-z0-9]', '', y.lower()))
        return a, s[fim:].strip(' "”.;*'), 'igual, com complemento' + (', cortado o começo' if k else '')
    if na.find(ns) >= 0:
        return a, '', 'BA mais completa'
    import difflib
    if difflib.SequenceMatcher(None, ns, na, autojunk=False).ratio() > .97 and re.findall(r'\d+', ns) == re.findall(r'\d+', na):
        return a, '', 'quase igual'
    q = re.search(r' ?["”]? ?\*?(?:MODULAÇÃO|Modulação)', s)
    return (s[:q.start()], s[q.start():].strip(' "”'), 'REVER') if q and q.start() > 60 else (s, '', 'REVER')


def publica_stf(S, rel, dia, O, B, grava):
    import sumulas as Z
    aj = json.load(open('robo/teses_ajuste.json')) if os.path.exists('robo/teses_ajuste.json') else {}
    G, C, R = {}, Counter(), []
    for n in sorted(O):
        o, b = O[n], B.get(n)
        rg = b['rg'] if b else ''
        canc = o['sit'] == 'Cancelado' or 'ancelad' in rg
        nega = not canc and (o['sit'] == 'Sem repercussão geral' or 'negada' in rg and n != 63)
        ramo = b['ramo'] if b and b['ramo'] else (o.get('mat') or ['?'])[0]
        ramo = RAMO.get(ramo) or MAT.get(ramo) or ' '.join(w if w in ('DE', 'DO', 'DA', 'E') and 0 else w.lower() if w in ('DE', 'DO', 'DA', 'E') else w.capitalize() for w in ramo.split())
        desc = (b and une(b['desc'])) or o['desc']
        if canc:
            te, ob, mo = '', une(b['tese']) if b else '', 'cancelado'
        elif nega:
            te, ob, mo = '', une(b['tese']) if b else limpa_sc(n, o['tese']), 'sem repercussão geral'
        else:
            te, ob, mo = escolhe(n, o, b)
        if str(n) in aj:
            te, ob, mo = aj[str(n)].get('tese', te), aj[str(n)].get('obs', ob), 'visto'
        C[mo.split(',')[0]] += 1
        te, ob = tira_aspas(te), tira_aspas(ob)
        if mo.startswith(('REVER', 'só')) or ob and not (canc or nega):
            R.append(f'== {n} [{mo}] {o["sit"]}\n   T: {te}\n   O: {ob}' + (f'\n   BA: {une(b["tese"])[:1500]}' if b and mo == 'REVER' else ''))
        P = []
        if canc:
            r, P = 'cancelado', ['Tema cancelado pelo STF, sem tese em vigor.'] + ([ob] if ob else [])
        elif nega:
            r, P = 'sem repercussão geral', ['O STF não reconheceu a repercussão geral deste tema.'] + (['#O que o STF disse'] + paragr_stf(ob) if ob else [])
        elif te:
            r, P = '', ['#Tese firmada'] + paragr_stf(te)
            if ob:
                P += ['#Modulação dos efeitos' if re.search('(?i)modula', ob[:400]) else '#Complemento'] + paragr_stf(re.sub(r'^\W*(?:MODULAÇÃO|Modulação)(?: (?:DOS|dos|de|DE) (?:EFEITOS|efeitos))?(?: (?:DA TESE|da tese))?(?: \(Embargos\))?\W*', '', ob) or ob)
        else:
            r = 'ainda sem tese'
            P = ['O STF ainda não firmou a tese deste tema.' if o['sit'] in ('Afetado', 'Em julgamento') else 'O mérito foi julgado, mas a tese ainda não está na fonte consultada.']
        if desc and 'Sem descrição' not in desc:
            P += ['#Questão discutida'] + paragr_stf(desc)
        sit = {'Afetado': 'repercussão geral reconhecida, aguardando julgamento', 'Em julgamento': 'em julgamento'}.get(o['sit'], (o['sit'] or (b and b['sit']) or '').lower())
        d = [f'Matéria: {ramo}.'] + ([f'Recurso: {o["proc"]}.'] if o['proc'] else []) + ([f'Situação: {sit}.'] if sit and not canc else [])
        P += ['#Dados do julgamento', ' '.join(d)]
        G.setdefault('Temas cancelados' if canc else 'Temas sem repercussão geral' if nega else ramo if te else 'Temas ainda sem tese', []).append(dict(n=str(n), r=r, t=P))
    fim = ['Temas ainda sem tese', 'Temas sem repercussão geral', 'Temas cancelados']
    ordem = sorted(x for x in G if x not in fim) + [x for x in fim if x in G]
    I = []
    for r in ordem:
        I.append(dict(h=3, t=r))
        I += sorted(G[r], key=lambda i: -int(i['n']))
    ns = sorted(O)
    es = [f"{i['n']}: {y[max(0, m.start() - 25):m.end() + 15]}" for x in G.values() for i in x for y in i['t'] for m in [re.search(ESTR + r'|\(cid', y)] if m]
    ok = ns == list(range(1, ns[-1] + 1))
    T = [f'{"OK" if ok else "REPROVADA"} Teses do STF: {len(ns)} temas, até {ns[-1]}; ' + ', '.join(f'{r} {len(G[r])}' for r in ordem), str(C.most_common()), f'estranhos {len(es)} {es[:60]}'] + R
    open('robo/rel_tstf.txt', 'w').write('\n'.join(T))
    json.dump(I, open('robo/bruto/tstf.json', 'w'), ensure_ascii=False)
    if grava and ok:
        Z.grava(S, rel, 'tstf', 'Tema STF', 'Teses do STF em repercussão geral', PDFS['tjsc'], I, 'Teses do STF e do STJ', 'Supremo Tribunal Federal, 1 a ' + f'{ns[-1]:,}'.replace(',', '.'), dia, 'sum')
    rel.append(T[0])


def stf(g, S, rel, dia, publica=False):
    import sumulas as Z
    R = []
    O = le_tjsc(Z.paginas(g, PDFS['tjsc']))
    ns = sorted(O)
    R.append(f'TJSC: {len(ns)} temas, até {ns[-1]}, faltam {[n for n in range(1, ns[-1] + 1) if n not in O]}')
    B = {}
    for k in ('tjba_transito', 'tjba_julgado'):
        try:
            A, inf = tab_pdf(g, PDFS[k])
            q = 0
            for l in A:
                n = l[0].replace('.', '')
                if n.isdigit() and len(l) >= 6:
                    B[int(n)] = dict(ramo=une(l[1]), desc=une(l[2]), sit=une(l[3]), rg=une(l[4]), tese=l[5])
                    q += 1
                elif not n.isdigit():
                    R.append(f'  {k} sem número: {str(l)[:160]}')
            R.append(f'{k} {inf[:200]} linhas {len(A)}, temas {q}')
        except Exception as e:
            R.append(f'{k} falhou {e!r}'[:300])
    lig = lambda t: t.replace('(cid:415)', 'ti').replace('(cid:417)', 'tí').replace('(cid:304)', 'fí')
    for b in B.values():
        for k in b:
            b[k] = lig(b[k])
    R.append('letras perdidas BA ' + str(Counter(x for b in B.values() for x in re.findall(r'.{0,12}\(cid:\d+\).{0,8}', ' '.join(b.values()))).most_common(12)))
    import difflib
    C = Counter()
    D = []
    for n in range(1, max(max(O), max(B)) + 1):
        o, b = O.get(n), B.get(n)
        if not o or not b:
            C['só ' + ('TJBA' if b else 'TJSC' if o else 'nenhum') + ' ' + (o['sit'] if o else '')] += 1
            if not o and b:
                D.append(f'  FALTA EM SC {n}: {b["sit"]} {une(b["tese"])[:80]}')
            elif not o:
                D.append(f'  EM NENHUMA {n}')
            elif une(o['tese']):
                D.append(f'  NOVA {n} [{o["sit"]}] {o.get("mat")}: {une(o["tese"])[:900]}')
            continue
        t, u = une(o['tese']), une(b['tese'])
        sem_rg = 'negada' in b['rg'] or 'ancelad' in b['rg']
        if sem_rg != (o['sit'] in ('Sem repercussão geral', 'Cancelado')):
            D.append(f'  SITUAÇÃO {n}: SC {o["sit"]} / BA {b["rg"]} {b["sit"]} | {t[:200]} | {u[:200]}')
        if sem_rg:
            C['sem RG ou cancelado'] += 1
            continue
        a1, b1 = nz(t), nz(u)
        if a1 == b1:
            C['igual'] += 1
        elif not a1:
            C['só BA tem tese'] += 1
            D.append(f'  SC SEM TESE {n} [{o["sit"]}]: {u[:160]}')
        elif not b1:
            C['só SC tem tese'] += 1
            D.append(f'  BA SEM TESE {n} [{b["rg"]}]: {t[:500]}')
        elif a1.endswith(b1) and re.search(r'suspen|1\.035', t[:len(t) - len(u) + 5]):
            C['igual, com suspensão'] += 1
        else:
            q = difflib.SequenceMatcher(None, a1, b1, autojunk=False).ratio()
            if q > .985 and re.findall(r'\d+', a1) == re.findall(r'\d+', b1):
                C['quase igual'] += 1
            else:
                C['diferente'] += 1
                M = [x for x in difflib.SequenceMatcher(None, t, u, autojunk=False).get_opcodes() if x[0] != 'equal' and max(x[2] - x[1], x[4] - x[3]) > 3]
                D.append(f'  DIF {n} {q:.3f}: ' + ' ¦ '.join(f'SC«{t[x[1]:x[2]][:260]}» BA«{u[x[3]:x[4]][:260]}»' for x in M[:4]))
    R.append('conferência ' + str(C.most_common()))
    R.append('situações SC ' + str(Counter(o['sit'] for o in O.values()).most_common(30)))
    R.append('sem matéria ' + str([(n, une(O[n]['cru'])[-60:]) for n in ns if not O[n].get('mat') and O[n]['sit'] != 'Cancelado'][:40]))
    R.append('sem situação ' + str([(n, une(O[n]['cru'])[:200]) for n in ns if not O[n]['sit']][:30]))
    R.append('maiores ' + str(sorted(((len(o['cru']), n) for n, o in O.items()), reverse=True)[:12]))
    R += D
    json.dump(O, open('robo/bruto/stf_tjsc.json', 'w'), ensure_ascii=False, indent=0)
    json.dump(B, open('robo/bruto/stf_tjba.json', 'w'), ensure_ascii=False, indent=0)
    open('robo/rel_stf.txt', 'w').write('\n'.join(R))
    rel.append('STF: ' + R[0] + ' ' + str(C.most_common()))
    publica_stf(S, rel, dia, O, B, publica)


def stf_ver(g, S, rel, dia):
    """só leitura: planilhas de tribunais com todos os temas de repercussão geral"""
    import sumulas as Z
    R = []
    for k, u in PDFS.items():
        try:
            P = Z.paginas(g, u)
            open(f'robo/bruto/stf_{k}.txt', 'w').write('\n'.join(f'@@{i + 1}\n{p}' for i, p in enumerate(P)))
            R.append(f'{k}: {len(P)} páginas, {sum(map(len, P))} letras; ' + ' / '.join(P[0].split('\n')[:14])[:300] + ' ...... ' + ' / '.join(P[-1].split('\n')[:60])[:1800])
        except Exception as e:
            R.append(f'{k}: falhou {str(e)[:160]}')
    open('robo/rel_stf.txt', 'w').write('\n'.join(R))
    rel.append('STF: ' + ' | '.join(x[:60] for x in R))


def stf_oficial(g, S, rel, dia, conferido='2026-12-28'):
    """Repercussão geral com a tese da lista oficial do STF (robo/stf-teses.json, trazida da página de teses do tribunal).

    A questão discutida e a matéria vêm das planilhas dos tribunais já guardadas em robo/bruto; a tese, só do STF.
    """
    import sumulas as Z, supremo
    T = json.load(open('robo/stf-teses.json'))
    com, neg = ({int(k): v for k, v in T[c].items()} for c in ('com', 'sem'))
    le_b = lambda n: {int(k): v for k, v in json.load(open(f'robo/bruto/{n}.json')).items()} if os.path.exists(f'robo/bruto/{n}.json') else {}
    O, B = le_b('stf_tjsc'), le_b('stf_tjba')
    I = {}
    for e in supremo.itens().values():      # planilha dos informativos: matéria e assunto dos temas mais novos
        for x in e['itens']:
            m = x['m'].replace('.', '')
            if m.isdigit() and x['r']:
                I[int(m)] = (x['r'][0], x['t'], x['p'])
    G, C, R = {}, Counter(), []
    # na página do STF os itens da tese vêm colados: 'caso.2. É constitucional', 'ação:(a) negativa'
    junto = lambda t: re.sub(r'\s+', ' ', re.sub(r'(?<=[a-zà-ú)\]”"][.;:])(?=\d{1,2}(?:\.\d{1,2})?[.)] ?[A-ZÀ-Ú]|\([a-hivxIVX]{1,4}\) ?\w|[a-h]\) ?\w|[IVX]{1,4} ?[-–.)] ?[A-ZÀ-Ú])|(?<=[a-zà-ú]{3}\.)(?=[A-ZÀ-Ú][a-zà-ú]+ )', ' ', supremo.arruma(t))).strip()
    CURTO = {'Direito Administrativo e outras matérias de Direito Público': 'Direito Administrativo', 'Direito Processual Civil': 'Direito Processual Civil e do Trabalho', 'Direito Previdenciário': 'Direito Previdenciário e assistencial', 'Direito Processual do Trabalho': 'Direito Processual Civil e do Trabalho'}
    ult = max(set(com) | set(neg) | set(O))
    for n in range(1, ult + 1):
        o, b, i = O.get(n) or {}, B.get(n) or {}, I.get(n)
        ramo = b.get('ramo') or (o.get('mat') or [''])[0] or (i[0] if i else '')
        ramo = RAMO.get(ramo) or RAMO.get(ramo.upper()) or MAT.get(ramo) or (' '.join(w if w in ('de', 'do', 'da', 'e') else w.capitalize() for w in ramo.lower().split()) or 'Outras matérias')
        ramo = CURTO.get(ramo, ramo)
        desc = une(b.get('desc') or '') or o.get('desc') or ''
        if (not desc or 'Sem descrição' in desc) and i:
            desc = i[1]
        proc = dt = ''
        if n in com:
            te, proc, dt = com[n]
            te = tira_aspas(junto(te))
            r, P, gr = '', ['#Tese firmada'] + paragr_stf(te), ramo
        elif n in neg:
            te, proc, dt = neg[n]
            r, P, gr = 'sem repercussão geral', ['O STF não reconheceu a repercussão geral deste tema.', '#O que o STF disse'] + paragr_stf(junto(te)), 'Temas sem repercussão geral'
        elif o.get('sit') == 'Cancelado' or 'ancelad' in b.get('rg', ''):
            r, P, gr = 'cancelado', ['Tema cancelado pelo STF, sem tese em vigor.'], 'Temas cancelados'
        elif not o and not b and not i:
            R.append(f'sem nenhum dado: {n}')
            continue
        else:
            r, P, gr = 'ainda sem tese', [f'A lista de teses do STF, conferida em {"/".join(reversed(conferido.split("-")))}, ainda não traz tese para este tema.'], 'Temas ainda sem tese'
            if o.get('tese'):
                R.append(f'só nas planilhas dos tribunais: {n} [{o["sit"]}] {une(o["tese"])[:200]}')
        C[r or 'com tese'] += 1
        if desc and 'Sem descrição' not in desc:
            P += ['#Questão discutida'] + paragr_stf(desc)
        else:
            R.append(f'sem questão: {n} {r}')
        proc = proc or o.get('proc') or (i[2] if i else '')
        d = [f'Matéria: {ramo}.'] + ([f'Recurso: {proc}.'] if proc else []) + ([f'Andamento no STF em {dt}.'] if dt else [])
        P += ['#Dados do julgamento', ' '.join(d)]
        G.setdefault(gr, []).append(dict(n=str(n), r=r, t=P))
    fim = ['Outras matérias', 'Temas ainda sem tese', 'Temas sem repercussão geral', 'Temas cancelados']
    ordem = sorted(x for x in G if x not in fim) + [x for x in fim if x in G]
    it = []
    for r in ordem:
        it.append(dict(h=3, t=r))
        it += sorted(G[r], key=lambda y: -int(y['n']))
    q = sum(C.values())
    es = [f"{i['n']}: {y[max(0, m.start() - 25):m.end() + 15]}" for x in G.values() for i in x for y in i['t'] for m in [re.search(ESTR + r'|\(cid', y)] if m]
    rel.append(f'OK Teses do STF: {q} temas, até {ult}; {C.most_common()}; ' + ', '.join(f'{r} {len(G[r])}' for r in ordem))
    open('robo/rel_tstf.txt', 'w').write('\n'.join([rel[-1], f'estranhos {len(es)} {es[:60]}'] + R))
    Z.grava(S, rel, 'tstf', 'Tema STF', 'Teses do STF em repercussão geral', 'https://portal.stf.jus.br/repercussaogeral/teses.asp', it, 'Teses do STF e do STJ', 'Supremo Tribunal Federal, 1 a ' + f'{ult:,}'.replace(',', '.'), dia, 'sum')


def informativos_stf(g, S, rel, dia):
    """remonta a área de jurisprudência com a planilha dos informativos do STF"""
    import julgados, subprocess
    json.dump(S, open('leis.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    I, ED, M, LE = julgados.monta()
    X = [i for i in I if i['T'] == 'STF']
    subprocess.run(['git', 'add', '-A', '--', 'julgados'])
    rel.append(f'OK Informativos: {len(I)} julgados em {len(ED)} edições; STF {len(X)} em {sum(e[0] == "STF" for e in ED)}, com artigo ligado {sum(bool(i.get("l")) for i in X)}; matérias ' + ', '.join(f'{k} {v}' for k, v in M.most_common(12)))

