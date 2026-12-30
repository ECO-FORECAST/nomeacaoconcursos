"""Páginas das questões para as pesquisas do Google. Lê questoes/*.json e escreve:
  questoes-de-concurso/index.html            todas as matérias, carreiras, bancas e estados
  questoes-de-concurso/<assunto>.html        uma por matéria, assunto, carreira, banca e estado
  prova/<prova>.html                         uma por prova, da mais nova para a mais antiga, até o limite de espaço
  sitemap-questoes.xml
Mostra o enunciado e as alternativas. O gabarito fica no site, depois de responder."""
import json, os, re, sys, time, subprocess
from html import escape as E
from urllib.parse import quote
import paginas as P

R, SITE, mil, slug = P.RAIZ, P.SITE, P.mil, P.slug
H = 'questoes-de-concurso/'
LIMITE = int(os.environ.get('LIMITE_MB', '950')) * 10**6      # o GitHub Pages aceita até 1 GB no site inteiro
POR, POR_PROVA, MINIMO = 12, 8, 20
DUV = ('', 'A conferir', 'Outras')
CSS = '''
.qs{padding:22px 0;border-top:1px solid var(--line)}.qs p{margin:8px 0;overflow-wrap:anywhere}.qs h3{font:600 15px/1.5 "Public Sans",Arial,sans-serif;color:var(--mut)}.qs h3 b{color:var(--ink)}
.qs ol{list-style:upper-alpha;padding-left:26px;margin:10px 0}.qs ol li{margin:6px 0;padding-left:4px}.qs .go{margin-top:8px}
'''


def le():
    ix = json.loads((R / 'questoes/indice.json').read_text(encoding='utf-8'))['provas']
    ix.sort(key=lambda p: (p['ano'], p.get('dt') or '', p['arq']), reverse=True)
    rs = json.loads((R / 'questoes/resumo.json').read_text(encoding='utf-8'))
    return ix, rs


def cabe(q):
    """só entra na página a questão que se lê inteira em texto"""
    return not (q.get('im') or q.get('pg') or q.get('anu') or q.get('des')) and 40 < len(q['q']) < 1500 and len(q.get('tx') or '') < 700 and not re.search(r'\w-\s+[a-zà-ú]{2,}.*\w-\s+[a-zà-ú]{2,}.*\w-\s+[a-zà-ú]{2,}|\ufffd', q['q'])


def questao(p, q, prova=True):
    o = q.get('o')
    alt = '<ol>' + ''.join(f'<li>{E(str(x))}</li>' for x in o) + '</ol>' if o and all(o) else '<p>( ) Certo &nbsp; ( ) Errado</p>' if not o else ''
    nq = p['b'] + q['n']
    de = f"{E(p['banca'])}, {p['ano']}, {E(p['org'])}, {E(p['cargo'])}" if prova else f"Questão {q['n']}"
    m = E(q.get('m') or '') + (f", {E(q['s'])}" if q.get('s') else '')
    return f'<article class="qs"><h3><b><a href="/questao/NQ{nq}">NQ{nq}</a></b> {de}' + (f'<br>{m}' if m else '') + '</h3>' + (f'<p>{E(q["tx"])}</p>' if q.get('tx') else '') + f'<p>{E(q["q"])}</p>{alt}<p><a class="go" href="/#q-NQ{nq}">Responder e ver o gabarito</a></p></article>'


class Provas:
    """abre cada arquivo de prova uma vez"""
    def __init__(s): s.c, s.o = {}, []
    def __call__(s, a):
        if a not in s.c:
            s.c[a] = json.loads((R / f'questoes/{a}.json').read_text(encoding='utf-8'))['itens']
            s.o.append(a)
            if len(s.o) > 400: s.c.pop(s.o.pop(0), None)
        return s.c[a]


def filtro(**k):
    return '/#filtro-' + quote(json.dumps(k, ensure_ascii=False, separators=(',', ':')))


def gera():
    os.chdir(R)
    dia = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 10800))
    ix, rs = le(); abre = Provas(); ano = ix[0]['ano']
    fe = R / 'robo/enderecos_q.json'; N = json.loads(fe.read_text(encoding='utf-8')) if fe.exists() else {}
    fd = R / 'robo/enderecos_q_dia.json'; D0 = json.loads(fd.read_text(encoding='utf-8')) if fd.exists() else {}
    G = {}      # (tipo, nome[, matéria]) -> {'n': total sem repetir, 'x': [(prova, número)]}
    def soma(k, p, z, unico):
        g = G.setdefault(k, {'v': set(), 'x': []})
        if unico in g['v']: return
        g['v'].add(unico)
        if len(g['x']) < 400 and (k[0] not in 'ms' or QM[p['arq'], z[1]] >= 5): g['x'].append((p, z[0]))      # exemplo só de prova que cobra mesmo a matéria
    QM = {}      # quantas questões de cada matéria a prova tem
    for p in ix:
        for z in rs['p'].get(p['arq'], []): QM[p['arq'], z[1]] = QM.get((p['arq'], z[1]), 0) + 1
    for p in ix:
        for z in rs['p'].get(p['arq'], []):
            u = z[4] if len(z) > 4 else (p['arq'], z[0]); m = rs['m'][z[1]]; s = rs['s'][z[2]] if z[2] >= 0 else ''
            if m not in DUV:
                soma(('m', m), p, z, u)
                if s: soma(('s', s, m), p, z, u)
            soma(('banca', p['banca']), p, z, u)
            if p.get('car'): soma(('car', p['car']), p, z, u)
            if p.get('uf'): soma(('uf', p['uf']), p, z, u)
    usados = set(N.values())
    def end(k, base):
        c = '|'.join(k)
        if c not in N:
            s = slug(base); s = s if s not in usados and s != 'index' else slug(base + ' ' + (k[2] if len(k) > 2 else k[0]))
            while s in usados: s += '-2'
            usados.add(s); N[c] = s
        return H + N[c]
    G = {k: g for k, g in G.items() if len(g['v']) >= MINIMO}
    nuf = lambda u: 'órgãos nacionais' if u == 'Nacional' else P.UFS.get(u, (u,))[0]
    U = {k: end(k, k[1] if k[0] in 'ms' else {'banca': 'banca ', 'car': 'carreira ', 'uf': 'concursos '}[k[0]] + (nuf(k[1]) if k[0] == 'uf' else k[1])) for k in G}
    F = {}
    li = lambda K: '<ul class="li">' + ''.join(f'<li><a href="/{U[k]}"><b>{E(nuf(k[1]) if k[0] == "uf" else k[1])}</b><span>{mil(len(G[k]["v"]))} questões</span></a></li>' for k in K) + '</ul>'
    maior = lambda t, f=lambda k: True: sorted((k for k in G if k[0] == t and f(k)), key=lambda k: -len(G[k]['v']))
    raiz = ('Questões de concurso', H); bancas = ' e '.join(sorted({p['banca'] for p in ix}))
    for k, g in G.items():
        t, nome = k[0], k[1]; n = mil(len(g['v']))
        h1 = {'m': f'Questões de {nome}', 's': f'Questões sobre {nome}' + (f' em {k[2]}' if len(k) > 2 else ''), 'banca': f'Questões da banca {nome}', 'car': f'Questões para {nome}', 'uf': f'Questões de concursos de {nuf(nome)}'}[t]
        X, vistos, porprova = [], set(), {}
        for p, num in g['x']:
            if len(X) >= POR: break
            if porprova.get(p['arq'], 0) >= 3: continue
            q = next((q for q in abre(p['arq']) if q['n'] == num), None)
            if not q or not cabe(q) or q['q'][:120] in vistos: continue
            vistos.add(q['q'][:120]); porprova[p['arq']] = porprova.get(p['arq'], 0) + 1; X.append(questao(p, q))
        if len(X) < 3: continue
        fl = {'m': dict(m=[nome]), 's': dict(m=[k[2]] if len(k) > 2 else [], s=[nome])}.get(t, {t: [nome]})
        tr = [raiz] + ([(k[2], U[('m', k[2])])] if t == 's' and ('m', k[2]) in U else []) + [(nome if t != 'uf' else nuf(nome), U[k])]
        ass = maior('s', lambda j: j[2] == nome) if t == 'm' else maior('s', lambda j: j[2] == k[2] and j != k)[:12] if t == 's' else maior('m')[:12]
        corpo = f'<h1>{E(h1)}</h1><p class="lead">{n} questões de provas de concurso, com o gabarito da banca. As mais novas aparecem primeiro.</p><p><a class="go" href="{E(filtro(**fl))}">Resolver as {n} questões</a></p><h2>Questões recentes</h2>' + ''.join(X) + (f'<h2>{"Assuntos" if t == "m" else "Outros assuntos" if t == "s" else "Por matéria"}</h2>' + li(ass) if ass else '')
        F[U[k]] = P.pagina(U[k], h1 + next((x for x in (' para concurso, com gabarito', ', com gabarito', '') if len(h1 + x) <= 65), ''), f'{h1}: {n} questões de provas das bancas {bancas}, com o gabarito da banca. Comece grátis, 10 por dia.'[:300], corpo, tr, H)
    ok = [k for k in G if U[k] in F]; G = {k: G[k] for k in ok}
    tot = json.loads((R / 'questoes/total.json').read_text(encoding='utf-8'))
    # links para páginas que não saíram são retirados
    morto = {U[k] for k in U if U[k] not in F}
    limpa = lambda h: re.sub(r'<li><a href="/([^"]+)"><b>.*?</a></li>', lambda m: '' if m[1] in morto else m[0], h)
    F = {c: limpa(h) for c, h in F.items()}
    novas = lambda L: '<ul class="li">' + ''.join(f'<li><a href="/prova/{p["arq"]}"><b>{E(p["org"])}</b><span>{E(p["cargo"])}, {E(p["banca"])}, {p["ano"]}</span></a></li>' for p in L) + '</ul>'
    # provas: das mais novas para as mais antigas, sem estourar o espaço do site
    peso = sum(f.stat().st_size for f in R.rglob('*') if f.is_file() and '.git' not in f.parts and f.parts[len(R.parts)] != 'prova') + sum(len(h.encode()) for h in F.values())
    Q = {}; por = {}
    for p in ix: por.setdefault(p['org'], []).append(p)
    for p in ix:
        I = [q for q in abre(p['arq']) if cabe(q)]; rp = {z[0]: len(z) > 4 for z in rs['p'].get(p['arq'], [])}
        I.sort(key=lambda q: (rp.get(q['n'], False), q['n'])); I = sorted(I[:POR_PROVA], key=lambda q: q['n'])      # primeiro as que só existem nesta prova
        if len(I) < 3: continue
        c = 'prova/' + p['arq']; mt = {}
        for z in rs['p'].get(p['arq'], []): mt[rs['m'][z[1]]] = mt.get(rs['m'][z[1]], 0) + 1
        tab = ''.join(f'<tr><td>{f"""<a href="/{U[("m", m)]}">{E(m)}</a>""" if ("m", m) in G else E(m)}</td><td>{v}</td></tr>' for m, v in sorted(mt.items(), key=lambda x: -x[1]) if m not in DUV)
        irm = [x for x in por[p['org']] if x is not p][:6]
        nome = f"{p['org']}: {p['cargo']}"
        corpo = f'<h1>Prova {E(nome)}, {p["ano"]}</h1><p class="lead">Prova da banca {E(p["banca"])} com {p["total"]} questões e o gabarito da banca.</p><p><a class="go" href="{E(filtro(prova=[p["nome"]]))}">Resolver a prova</a></p>' + (f'<h2>O que caiu na prova</h2><div class="tb"><table>{tab}</table></div>' if tab else '') + '<h2>Questões da prova</h2>' + ''.join(questao(p, q, False) for q in I) + (f'<h2>Outras provas deste órgão</h2>' + novas(irm) if irm else '')
        h = P.pagina(c, f'Prova {p["cargo"]} {p["org"]} {p["ano"]} {p["banca"]}'[:90], f'Prova {p["banca"]} {p["ano"]}, {nome}: {p["total"]} questões com o gabarito da banca, para resolver online.'[:300], corpo, [raiz, (nome[:80], c)], H)
        t = len(h.encode())
        if peso + t > LIMITE: print('limite de espaço: ficaram de fora as provas a partir de', p['ano'], p['arq']); break
        peso += t; Q[c] = h
    fora = lambda h: re.sub(r'<li><a href="/(prova/[^"]+)"><b>.*?</a></li>', lambda m: m[0] if m[1] in Q else '', h)
    Q = {c: fora(h) for c, h in Q.items()}
    M = [k for k in maior('m')]
    corpo = f'<h1>Questões de concurso com gabarito</h1><p class="lead">{mil(tot["q"])} questões de {mil(tot["p"])} provas das bancas {bancas}, por matéria, assunto, carreira, banca e estado. Com a conta grátis, você responde 10 por dia.</p><p><a class="go" href="/#questoes">Resolver questões</a></p><h2>Por matéria</h2>' + li(M) + '<h2>Por carreira</h2>' + li(maior('car')) + '<h2>Por banca</h2>' + li(maior('banca')) + '<h2>Por estado</h2>' + li(sorted((k for k in G if k[0] == 'uf'), key=lambda k: slug(nuf(k[1])))) + '<h2>Provas mais novas</h2>' + novas([p for p in ix if 'prova/' + p['arq'] in Q][:60])
    F[H] = P.pagina(H, 'Questões de concurso com gabarito: resolver online', f'Resolva {mil(tot["q"])} questões de provas das bancas {bancas}, com o gabarito da banca, por matéria, carreira, banca e estado. Comece grátis.', corpo, [raiz], H)
    T = {**F, **Q}; D = {}
    for d in ('prova', 'questoes-de-concurso'):
        (R / d).mkdir(exist_ok=True)
        for x in (R / d).glob('*.html'):
            if x.stem != 'index' and f'{d}/{x.stem}' not in T: x.unlink()
    (R / 'questoes-de-concurso/estilo.css').write_text(CSS, encoding='utf-8')
    for c, h in T.items():
        h = h.replace('<link rel="stylesheet" href="/vade-mecum/estilo.css">', '<link rel="stylesheet" href="/vade-mecum/estilo.css"><link rel="stylesheet" href="/questoes-de-concurso/estilo.css">')
        f = R / (c + 'index.html' if c.endswith('/') else c + '.html')
        D[c] = D0.get(c, dia) if f.exists() and f.read_text(encoding='utf-8') == h else dia
        f.write_text(h, encoding='utf-8')
    fe.write_text(json.dumps(N, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8')
    fd.write_text(json.dumps(D, indent=0, sort_keys=True), encoding='utf-8')
    (R / 'sitemap-questoes.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<url><loc>{SITE}{c}</loc><lastmod>{D[c]}</lastmod></url>' for c in sorted(D, key=lambda c: (c.startswith('prova/'), c))) + '\n</urlset>\n', encoding='utf-8')
    cada_questao(ix, rs, abre, {k: v[len(H):] for k, v in U.items()}, dia)
    print(len(F), 'páginas de questões;', len(Q), 'provas;', round(peso / 1e6), 'MB no site')


RUIM = re.compile(r'\w-\s+[a-zà-ú]{2,}.*\w-\s+[a-zà-ú]{2,}.*\w-\s+[a-zà-ú]{2,}|\ufffd', re.S)
PARTE = 10000      # igual ao _worker.js das páginas de cada questão


def cada_questao(ix, rs, abre, U, dia):
    """dados para a página de cada questão (/questao/NQ...): questoes/nq/<bloco>.json, mapa-<ano>.json e sitemap-nq.xml"""
    d = R / 'questoes/nq'; d.mkdir(exist_ok=True)
    grupo = {}      # a mesma questão em vários cargos: vale o menor número, que nunca muda
    for p in ix:
        for z in rs['p'].get(p['arq'], []):
            if len(z) > 4 and p.get('b'): grupo[z[4]] = min(grupo.get(z[4], 10**9), p['b'] + z[0])
    B, M, tot = {}, {}, 0
    for p in ix:
        if not p.get('b') or (p['b'] - 100000) % 200: continue
        k = (p['b'] - 100000) // 200; Z = sorted(rs['p'].get(p['arq'], [])); ms, ss, q, dd, x = [], [], {}, {}, []
        I = {i['n']: i for i in abre(p['arq'])}; ns = [z[0] for z in Z if z[0] in I]
        for z in Z:
            n = z[0]
            if n not in I: continue
            m = rs['m'][z[1]]; s = rs['s'][z[2]] if z[2] >= 0 else ''
            a = [m, U.get(('m', m), '')]; c = [s, U.get(('s', s, m), '')]
            if a not in ms: ms.append(a)
            if s and c not in ss: ss.append(c)
            q[n] = [ms.index(a), ss.index(c) if s else -1]
            if len(z) > 4 and grupo[z[4]] != p['b'] + n: dd[n] = grupo[z[4]]
            i = I[n]
            if RUIM.search(i['q']) or len(i['q']) + len(i.get('tx') or '') < 30: x.append(n)
        r = {c: p.get(c) for c in ('arq', 'banca', 'ano', 'org', 'cargo', 'car', 'uf', 'pdf') if p.get(c)}
        r.update(n=ns, m=ms, s=ss, q=q, lb=U.get(('banca', p['banca']), ''), lc=U.get(('car', p.get('car')), ''), lu=U.get(('uf', p.get('uf')), ''))
        if dd: r['d'] = dd
        if x: r['x'] = x
        B.setdefault(k // 50, {})[k] = r
        v = [n for n in ns if n not in dd and n not in x]
        if v: M.setdefault(p['ano'], []).append([p['b'], v]); tot += len(v)
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    novo = {f'{b}.json': J(o) for b, o in B.items()} | {f'mapa-{a}.json': J(l) for a, l in M.items()}
    for f in d.glob('*.json'):
        if f.name not in novo: f.unlink()
    for n, t in novo.items(): (d / n).write_text(t, encoding='utf-8')
    L = [f'{SITE}questao/mapa-{a}-{i + 1}.xml' for a in sorted(M, reverse=True) for i in range(-(-sum(len(l) for _, l in M[a]) // PARTE))]
    (R / 'sitemap-nq.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<sitemap><loc>{u}</loc></sitemap>' for u in L) + '\n</sitemapindex>\n', encoding='utf-8')
    print(tot, 'questões na lista do Google, em', len(L), 'mapas;', round(sum(len(t.encode()) for t in novo.values()) / 1e6, 1), 'MB em questoes/nq')


if __name__ == '__main__':
    gera()
