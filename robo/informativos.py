"""Informativos do STF e do STJ, das publicações oficiais dos próprios tribunais."""
import io, json, re, time, traceback

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) NomeacaoConcursos/1.0 (+https://nomeacaoconcursos.com.br)'}
STF = 'https://www.stf.jus.br/arquivo/cms/informativoSTF/anexo/Informativo_Dados/Dados_InformativosSTF.xlsx'
STJ = 'https://scon.stj.jus.br/'


def pega(u, t=120):
    import urllib.request, urllib.error
    try:
        q = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return q.status, q.headers.get('content-type', ''), q.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('content-type', ''), e.read()[:400]
    except Exception as e:
        return 0, repr(e)[:120], b''


def ver(g, S, rel, dia):
    """só leitura: que fontes oficiais abrem e como são por dentro"""
    import subprocess, sys
    R = []
    s, c, b = pega(STF)
    R.append(f'STF planilha {s} {c} {len(b)} bytes {b[:60] if s != 200 else ""}')
    if b[:2] == b'PK':
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'openpyxl'], check=True)
        import openpyxl
        w = openpyxl.load_workbook(io.BytesIO(b), read_only=False)
        for p in w.worksheets:
            L = [[('' if v is None else str(v)) for v in l] for l in p.iter_rows(values_only=True)]
            L = [l for l in L if any(l)]
            R.append(f'  aba {p.title}: {len(L)} linhas; {L[0] if L else ""}')
            for l in L[1:3] + L[-2:]:
                R.append('    ' + ' ¦ '.join(x[:260] for x in l))
            json.dump(L, open('robo/bruto/inf_stf_' + re.sub(r'\W', '', p.title)[:20] + '.json', 'w'), ensure_ascii=False)
    for nome, u in {'stj html ultima': 'jurisprudencia/externo/informativo/', 'stj html 700': 'jurisprudencia/externo/informativo/?acao=pesquisar&livre=0700.cod.', 'stj pdf 914': 'SCON/GetPDFINFJ?edicao=0914', 'stj pdf 700': 'SCON/GetPDFINFJ?edicao=0700', 'stj pdf 300': 'SCON/GetPDFINFJ?edicao=0300', 'stj pdf 26E': 'SCON/GetPDFINFJ?edicao=0026E'}.items():
        s, c, b = pega(STJ + u)
        R.append(f'{nome} {s} {c} {len(b)} {b[:80]!r}')
        if s == 200:
            open('robo/bruto/inf_' + nome.replace(' ', '_') + ('.pdf' if b[:4] == b'%PDF' else '.html'), 'wb').write(b)
        time.sleep(3)
    try:
        import sumulas as Z, teses as T
        try:
            import pdfplumber
        except ImportError:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pdfplumber'], check=True)
            import pdfplumber
        for k in ('tjsc', 'tjba_transito'):
            Z.baixa(g, T.PDFS[k])
            with pdfplumber.open(io.BytesIO(Z.baixa.b)) as d:
                p = d.pages[0]
                R.append(f'{k} página {p.width}x{p.height} rot {p.rotation}, traços {len(p.lines)}, caixas {len(p.rects)}, bordas {len(p.edges)}, tabelas {[(len(t), len(t[0]), t[0][:9], t[1][:9] if len(t) > 1 else 0) for t in p.extract_tables()]}'[:1500])
                R.append('  x ' + ' '.join(f"{w['text'][:12]}@{w['x0']:.0f},{w['top']:.0f}" for w in p.extract_words()[:90]))
    except Exception:
        R.append(traceback.format_exc()[-600:])
    open('robo/rel_inf.txt', 'w').write('\n'.join(R))
    rel.append('INF: ' + ' | '.join(x[:70] for x in R[:3]))


# ---------------------------------------------------------------- informativos do STJ
ED = STJ + 'jurisprudencia/externo/informativo/?acao=pesquisar&livre={}.cod.&l=100&i=1'
MESES = {m: i + 1 for i, m in enumerate('janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split())}


def sopa(b):
    import subprocess, sys
    try:
        import bs4, lxml
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'beautifulsoup4', 'lxml'], check=True)
        import bs4
    return bs4.BeautifulSoup(b.decode('cp1252', 'replace'), 'lxml')


def paragrafos(e):
    """parágrafos de um campo, como o tribunal escreveu"""
    P = [p for p in e.find_all(['p', 'li']) if not p.find(['p', 'li'])]
    if not P:
        for q in e.find_all('br'):
            q.replace_with('\n')
        T = e.get_text().split('\n')
    else:
        T = [p.get_text() for p in P]
    T = [re.sub(r'\s+', ' ', t).strip() for t in T]
    return [re.sub(r' ([,.;:)])', r'\1', t) for t in T if re.search(r'\w', t)]


def le_stj(b):
    """uma edição do Informativo de Jurisprudência do STJ"""
    d = sopa(b)
    for x in d.select('.clsBarraCompartilhamento,script,style'):
        x.decompose()
    t = d.select_one('.clsInformativoTituloBloco')
    if not t:
        return None
    t = re.sub(r'\s+', ' ', t.get_text(' ')).strip()
    m = re.search(r'n[º°.o]* *(\d+)\D+?(\d{1,2})º? de (\w+) de (\d{4})', t) or re.search(r'n[º°.o]* *(\d+)\b.*?(\d{1,2})º?(?: de)? ([a-zç]+)(?: de)? (\d{4})\W*$', t)      # as antigas trazem o período: vale o último dia
    if not m:
        return dict(titulo=t, itens=[])
    q = d.select_one('.clsInformativoPaginacaoPesquisaDocumentosValor')
    O = dict(n=int(m[1]), d=f'{m[4]}-{MESES.get(m[3].lower(), 0):02d}-{int(m[2]):02d}', titulo=t[:160], qtd=re.sub(r'\s+', ' ', q.get_text()).strip() if q else '', itens=[], campos={})
    org = ''
    for e in d.select('.clsInformativoOrgaojulgador,.clsInformativoTextoBloco'):
        if 'clsInformativoOrgaojulgador' in e.get('class', []):
            org = re.sub(r'\s+', ' ', e.get_text(' ')).strip()
            continue
        I = dict(o=org)
        c = e.find_parent(class_='clsInformativoBlocoItem')
        k = c and re.search(r'@CNOT=\D{0,3}(\d+)', str(c))
        if k:
            I['c'] = k[1]
        rot = None
        for l in e.select('.divLinha'):
            r = l.select_one('.clsInformativoLabel')
            v = l.select_one('.clsInformativoTexto,.clsInformativoTextoFormatado')
            if r:
                rot = re.sub(r'\s+', ' ', r.get_text(' ')).strip().lower()
            if v and rot:
                s = v.select_one('.clsInformativoLabel') if not r else None
                I.setdefault(rot, []).extend(paragrafos(v))
                O['campos'][rot] = O['campos'].get(rot, 0) + 1
        if not any(k in I for k in ('processo', 'destaque', 'tema')):
            I['cru'] = paragrafos(e)
            h = c and c.select_one('.clsInformativoTextoTitulo')      # nas antigas o título fica fora do texto
            if h:
                I['h'] = re.sub(r'\s+', ' ', h.get_text(' ')).strip()
        O['itens'].append(I)
    return O


CAMPO = {'processo': 'p', 'ramo do direito': 'r', 'tema': 't', 'destaque': 'd', 'informações adicionais': 'a', 'informações do inteiro teor': 'x'}


def arruma(O):
    """guarda o que o site usa; o texto longo do tribunal não é copiado, só medido"""
    L = []
    for i in O['itens']:
        j = dict(e=O['n'], o=i['o'])
        if 'c' in i:
            j['c'] = i['c']
        for k, v in CAMPO.items():
            if i.get(k):
                j[v] = i[k]
        if 'r' in j:
            j['r'] = [x.strip().upper() for x in re.split(r'[,;/]| - ', ' , '.join(j['r'])) if x.strip()]
        if 't' in j:
            j['t'] = ' '.join(j['t'])
        m = re.search(r'julgad[oa] (?:em|no dia) (\d{1,2})[/.](\d{1,2})[/.](\d{4})', ' '.join(j.get('p', [])))
        if m:
            j['j'] = f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}'
        if 'x' in j:
            j['x'] = sum(map(len, j['x']))
        if 'cru' in i:
            j['cru'] = i['cru']
            if i.get('h'):
                j['h'] = i['h']
        L.append(j)
    return L


def stj(g, S, rel, dia, desde=1, minutos=62):
    """junta as edições que faltam, da mais nova para a mais antiga, com uma pausa entre uma página e outra"""
    import os, glob, subprocess
    os.makedirs('julgados', exist_ok=True)
    ini = time.time()
    A = {}
    for f in glob.glob('julgados/stj-*.json'):
        for n, e in json.load(open(f))['edicoes'].items():
            A[int(n)] = e
    s, c, b = pega(STJ + 'jurisprudencia/externo/informativo/')
    U = le_stj(b)
    R = [f'última edição: {U and U.get("n")}, {U and U.get("d")}, {U and len(U["itens"])} julgados; já guardadas {len(A)}']
    ult = U['n']
    refaz = desde is not None      # rodada pedida: relê as antigas guardadas sem o título
    if desde is None:      # rodada da semana: só o que saiu depois da mais nova já guardada
        desde, minutos = max(A, default=ult - 5), 15
    fila = [ult] + [n for n in range(ult - 1, desde - 1, -1) if n not in A or refaz and n < 594 and not A[n].get('h')]
    R.append(f'na fila: {len(fila)}')
    ruim = 0

    def salva():
        Y = {}
        for n, e in A.items():
            Y.setdefault(e['d'][:4], {})[str(n)] = e
        for y, E in Y.items():
            json.dump(dict(tribunal='STJ', ano=int(y), edicoes={k: E[k] for k in sorted(E, key=int, reverse=True)}), open(f'julgados/stj-{y}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for k, n in enumerate(fila):
        if time.time() - ini > minutos * 60 or ruim > 6:
            R.append(f'parou na {n}: {int(time.time() - ini)} s, {ruim} falhas seguidas')
            break
        s, c, b = pega(ED.format(f'{n:04d}'))
        try:
            O = le_stj(b) if s == 200 and b else None
        except Exception:
            O = None
            R.append(f'{n}: ' + traceback.format_exc()[-300:])
        if not O or O.get('n') != n or not O['itens']:
            ruim += 1
            R.append(f'{n}: não veio, resposta {s}, {len(b)} letras, {O and O.get("titulo")}, {O and len(O["itens"])} itens')
        else:
            ruim = 0
            A[n] = dict(d=O['d'], itens=arruma(O))
            if n < 594:
                A[n]['h'] = 1
            q = re.search(r'(\d+)\s*$', O['qtd'])
            if q and int(q[1]) != len(O['itens']):
                R.append(f'{n}: a página diz {O["qtd"]!r} e vieram {len(O["itens"])}')
            A[n]['campos'] = O['campos']
        if k % 25 == 24:
            salva()
        time.sleep(3)
    from collections import Counter
    for n in sorted(A):
        ca = A[n].pop('campos', None)
        L = A[n]['itens']
        f = [x for x in ('p', 'r', 't', 'd', 'j') if any(x not in i for i in L)]
        if ca is not None and n < 594:
            f = sum('cru' in i and 'h' not in i for i in L)
            if f:
                R.append(f'{n}: {f} de {len(L)} sem título')
        elif ca is not None and f:
            R.append(f'{n}: {len(L)} itens, falta ' + ', '.join(f'{x} em {sum(x not in i for i in L)}' for x in f))
    salva()
    C = Counter(r for e in A.values() for i in e['itens'] for r in i.get('r', []))
    R.append(f'guardadas {len(A)}, de {min(A)} a {max(A)}; faltam {[n for n in range(min(A), max(A)) if n not in A][:60]}; julgados {sum(len(e["itens"]) for e in A.values())}')
    R.append('ramos ' + str(C.most_common(80)))
    R.append('órgãos ' + str(Counter(i['o'] for e in A.values() for i in e['itens']).most_common(30)))
    for n in (max(A), min(A)):
        R.append(json.dumps(A[n]['itens'][0], ensure_ascii=False)[:2500])
    open('robo/rel_infstj.txt', 'w').write('\n'.join(R))
    import julgados
    I, EE, M, LE = julgados.monta()
    R.append(f'montado: {len(I)} julgados, {len(EE)} informativos; matérias ' + ', '.join(f'{k} {v}' for k, v in M.most_common()))
    R.append('leis ' + ', '.join(f'{k} {sum(v.values())}' for k, v in sorted(LE.items(), key=lambda x: -sum(x[1].values()))))
    V = [i for i in I if i.get('v')]
    if V:
        falta = lambda c: [i['k'] for i in V if not i.get(c)]
        R.append(f'antigas: {len(V)}; sem processo {len(falta("P"))} {falta("P")[:25]}; sem data {len(falta("j"))} {falta("j")[:25]}; sem título {len(falta("t"))} {falta("t")[:25]}; sem matéria {len(falta("r"))}')
        R.append('títulos ' + ' ¦ '.join(f"{i['k']} {i['t'][:110]} [{i['p'][:30]}]" for i in V[::max(1, len(V) // 60)]))
        R.append('processos longos ' + ' ¦ '.join(i['k'] + ' ' + i['P'][0][:140] for i in V if i.get('P') and (len(i['p']) > 45 or len(i['P'][0]) > 420))[:3000])
    R.append('sem artigo ligado: ' + str(sum(not i.get('l') for i in I)))
    subprocess.run(['git', 'add', '-A', '--', 'julgados'])
    open('robo/rel_infstj.txt', 'w').write('\n'.join(R))
    rel.append(f'OK Informativos do STJ: {len(A)} edições guardadas, até a {max(A)}')


def teor(g, S, rel, dia, ano=None):
    """texto do inteiro teor das edições do STJ de um ano (ou de vários: 2018+2017) e as páginas julgados/i-stj-N.json com esse texto"""
    for a in str(ano).split('+') if ano else [None]:
        teor1(g, S, rel, dia, a)
    textos(rel)


def textos(rel):
    """grava o texto do tribunal de cada julgado do STJ, do informativo 592 em diante, para a página do julgado"""
    import glob, os
    ne = nj = 0
    for f in sorted(glob.glob('robo/teor-stj-*.json')):
        for n, I in json.load(open(f)).items():
            if int(n) < 592:
                continue
            p = f'julgados/i-stj-{n}.json'
            O = json.load(open(p)) if os.path.exists(p) else {}
            for c, t in I.items():
                t = [' '.join(x.split()) for x in t if x.strip()]
                if t:
                    O['stj-' + c] = t
            if O:
                json.dump(O, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
                ne += 1
                nj += len(O)
    rel.append(f'OK Texto do STJ nos julgados: {ne} edições, {nj} julgados')


def teor1(g, S, rel, dia, ano=None):
    import glob, os
    ano = ano or time.strftime('%Y', time.gmtime(time.time() - 10800 - 86400 * 60))
    N = sorted(json.load(open(f'julgados/stj-{ano}.json'))['edicoes'], key=int, reverse=True)
    F = f'robo/teor-stj-{ano}.json'
    T = json.load(open(F)) if os.path.exists(F) else {}
    fal = []
    for n in N:
        if n in T:
            continue
        s, c, b = pega(ED.format(f'{int(n):04d}'))
        O = le_stj(b) if s == 200 else None
        if O and O.get('n') == int(n) and O['itens']:
            T[n] = {i.get('c', str(k)): i.get('informações do inteiro teor', []) for k, i in enumerate(O['itens'])}
        else:
            fal.append((n, s))
            if len(fal) > 4:
                break
        time.sleep(4)
    json.dump(T, open(F, 'w'), ensure_ascii=False, indent=0)
    rel.append(f'OK Inteiro teor do STJ de {ano}: {len(T)} edições, {sum(len(x) for x in T.values())} julgados, {sum(len(y) for x in T.values() for z in x.values() for y in z)} letras; faltaram {fal}')
