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


def stj(g, S, rel, dia, publica=True):
    R, V = [], {}
    for u, b in le(g):
        T = tabela(b)
        R.append(f'## {u[-60:]} {len(b)} letras, {len(T)} linhas, colunas {list(T[0])}')
        R.append(str(Counter(x['tipoPrecedente'] for x in T).most_common(12)))
        for x in T:
            k = (x['tipoPrecedente'].strip(), x['numeroPrecedente'].strip())
            v = V.setdefault(k, dict(x, assuntos=[]))
            for c, y in x.items():
                if c and isinstance(y, str) and y.strip() and not (v.get(c) or '').strip():
                    v[c] = y
            a = (x.get('Assuntos') or x.get('assuntos') or '').strip()
            if a and a not in v['assuntos']:
                v['assuntos'].append(a)
    R.append('tipos: ' + str(Counter(k[0] for k in V).most_common(12)))
    for t in {k[0] for k in V}:
        R.append(f'{t}: ' + str(Counter(v['situacao'] for k, v in V.items() if k[0] == t).most_common(25)))
    R.append('ramos: ' + str(Counter(re.split(r'[|>/;]', a)[0].strip()[:50] for v in V.values() for a in v['assuntos']).most_common(40)))
    os.makedirs('robo/bruto', exist_ok=True)
    A = sorted((v for k, v in V.items() if not k[0].lower().startswith('controv')), key=lambda v: int(re.sub(r'\D', '', v['numeroPrecedente']) or 0))
    for v in A[:6] + A[600:604] + A[-6:]:
        R.append(json.dumps({c: (y[:420] if isinstance(y, str) else y[:4]) for c, y in v.items() if y}, ensure_ascii=False))
    open('robo/rel_teses.txt', 'w').write('\n'.join(R))
    json.dump(A, open('robo/bruto/stj_temas.json', 'w'), ensure_ascii=False, indent=0)
    rel.append(f'teses STJ: {len(A)} precedentes')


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
