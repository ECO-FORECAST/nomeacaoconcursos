"""Dados das páginas que se compartilham (/legislacao/<lei>/artigo-<n> e /julgado/<k>) e as faixas das imagens de prévia (1200 x 630).
Quem monta a página e a imagem é o Worker nomeacao-questao (robo/questao_worker.js). Não muda nenhum texto de lei: só copia.
  legislacao/d/<lei>/<k>.json    vinte artigos por arquivo
  julgado/d/<trib>-<k>.json      julgados do STJ de cem em cem; do STF, por informativo
  og/...                         faixas já comprimidas: o Worker só junta uma na outra
  og/e/<id>.png                  imagem pronta de cada concurso
  sitemap-legislacao.xml e sitemap-leg-<n>.xml"""
import json, os, re, sys, zlib, base64, struct, shutil, urllib.request, time
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paginas as P
R, SITE, slug = P.RAIZ, P.SITE, P.slug
mil = P.mil
POR = 20

# ------------------------------------------------ endereços (iguais aos do Worker e do index.html)
FIXO = {'sstf': 'sumulas-stf', 'sv': 'sumulas-vinculantes', 'sstj': 'sumulas-stj', 'stst': 'sumulas-tst', 'stse': 'sumulas-tse', 'sstm': 'sumulas-stm', 'tstf': 'temas-stf', 'tstj': 'temas-stj', 'iacstj': 'iac-stj', 'puilstj': 'puil-stj'}
TIPO = [('rcnj', 'resolucao-cnj-'), ('pcnj', 'provimento-cnj-'), ('lc', 'lei-complementar-'), ('dl', 'decreto-lei-'), ('ec', 'emenda-constitucional-'), ('mp', 'medida-provisoria-'), ('l', 'lei-'), ('d', 'decreto-')]


def sl(i):
    if i in FIXO:
        return FIXO[i]
    for a, b in TIPO:
        if re.fullmatch(a + r'\d+', i):
            return b + i[len(a):]
    return i


def tipo(l):
    if l.get('tipo') != 'sum':
        return 'artigo'
    s = l['sigla']
    return 'tema' if s.startswith('Tema') else 'iac' if s.startswith('IAC') else 'puil' if s.startswith('PUIL') else 'precedente' if s.startswith('PN') else 'orientacao' if s.startswith('OJ') else 'sumula'


def seg(l, n):
    n = str(n).lower()
    return n if not n[:1].isdigit() else f'{tipo(l)}-{n}'


def nomeL(l):
    """o nome que vai na página e na imagem: lei sem nome próprio leva o número na frente."""
    if tipo(l) != 'artigo' or re.match(r"^(Código|Estatuto|Constituição|Consolidação|Disposições|Lei |Regulamento|Regimento|Marco|Pacto|Protocolo|Convenção|Tratado|Carta das Nações|Declaração Universal|Provimento)", l['nome']) or not re.match(r"^(Lei|LC|EC|Decreto|Decreto-lei|Medida Provisória|Resolução CNJ|Provimento CNJ|Instrução Normativa TST) \d", l['sigla']):
        return l['nome']
    return l['sigla'] + (', ' + l['nome'] if l['sigla'].endswith(')') else f" ({l['nome']})")


chave = lambda n: 'x' if not str(n)[:1].isdigit() else str(int(re.match(r'\d+', str(n))[0]) // POR)

# ------------------------------------------------ imagens
L_, A_ = 1200, 630
VINHO, BRANCO, OURO, CREME, OURO2 = (95, 5, 34), (255, 255, 255), (244, 201, 90), (253, 248, 242), (224, 172, 53)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
PAL = [mix(VINHO, BRANCO, i / 15) for i in range(16)] + [mix(VINHO, OURO, i / 15) for i in range(16)] + [mix(CREME, VINHO, i / 15) for i in range(16)] + [mix(VINHO, OURO2, i / 15) for i in range(16)]
FT = {}


def fontes():
    from PIL import ImageFont
    d = Path('/tmp/fontes')
    d.mkdir(exist_ok=True)
    for nome, u in (('news', 'newsreader/Newsreader%5Bopsz,wght%5D.ttf'), ('sans', 'publicsans/PublicSans%5Bwght%5D.ttf')):
        f = d / (nome + '.ttf')
        if not f.exists():
            for i in range(4):
                try:
                    f.write_bytes(urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/' + u, timeout=60).read())
                    break
                except Exception:
                    if i == 3:
                        raise
                    time.sleep(5)

    def pega(nome, tam):
        if (nome, tam) not in FT:
            try:
                f = ImageFont.truetype(str(d / (nome + '.ttf')), tam)
                ex = f.get_variation_axes()          # a ordem dos eixos muda de fonte para fonte
                nm = lambda e: (e['name'].decode() if isinstance(e['name'], bytes) else str(e['name'])).lower()
                f.set_variation_by_axes([700 if nm(e).startswith('weight') else max(e['minimum'], min(e['maximum'], tam)) for e in ex])
                assert any(nm(e).startswith('weight') for e in ex), [nm(e) for e in ex]
            except Exception:
                if os.environ.get('GITHUB_ACTIONS'):
                    raise
                f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf' if nome == 'news' else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', tam)
            FT[nome, tam] = f
        return FT[nome, tam]
    return pega


PEGA = None


def quebra(t, f, larg, maxl):
    o, a = [], ''
    for w in t.split():
        b = (a + ' ' + w).strip()
        if a and f.getlength(b) > larg:
            o.append(a)
            a = w
        else:
            a = b
    o.append(a)
    return o if len(o) <= maxl and all(f.getlength(x) <= larg for x in o) else None


def texto(t, alt, nome, tams, base, larg=1040, maxl=1, x=80, y=None, esp=1.16):
    """uma faixa de texto de uma cor só, no maior tamanho que couber"""
    import numpy as np
    from PIL import Image, ImageDraw
    for tam in tams:
        f = PEGA(nome, tam)
        ls = quebra(t, f, larg, maxl)
        if ls:
            break
    else:
        ls = []
        while t and not ls:          # não coube nem no menor: corta no fim de uma palavra
            t = t.rsplit(' ', 1)[0] if ' ' in t else t[:-1]
            ls = quebra(t.rstrip(' ,;:.') + '…', f, larg, maxl) or []
    im = Image.new('L', (L_, alt), 0)
    d = ImageDraw.Draw(im)
    h = tam * esp
    y0 = (alt - h * len(ls)) / 2 if y is None else y
    for i, l in enumerate(ls):
        d.text((x, y0 + h * i + h / 2), l, font=f, fill=255, anchor='lm')
    return (np.asarray(im, dtype=np.uint16) * 15 + 127) // 255 + base


def soma(a, b, base):
    """põe b por cima de a onde b tem tinta"""
    import numpy as np
    return np.where(b % 16 > 0, b, a)


def topo():
    import numpy as np
    from PIL import Image, ImageDraw
    k = 4
    def poli(pts, base):
        im = Image.new('L', (L_ * k, 150 * k), 0)
        s = 66 / 178
        ImageDraw.Draw(im).polygon([((80 + x * s) * k, (46 + y * s) * k) for x, y in pts], fill=255)
        return (np.asarray(im.resize((L_, 150), Image.LANCZOS), dtype=np.uint16) * 15 + 127) // 255 + base
    a = np.zeros((150, L_), np.uint16)
    for pts, b in ((((0, 32), (46, 32), (46, 178), (0, 178)), 0), (((126, 109), (171, 49), (171, 178), (127, 178)), 0), (((46, 32), (102, 84), (126, 109), (127, 178), (46, 87)), 48), (((102, 84), (178, 0), (206, 0), (126, 109)), 16)):
        a = soma(a, poli(pts, b), b)
    a = soma(a, texto('Nomeação', 150, 'sans', [46], 0, x=172, y=38), 0)
    a = soma(a, texto('Concursos', 150, 'sans', [24], 16, x=173, y=87), 16)
    a[140:143, 80:1120] = 48 + 15
    return a


def rodape(t):
    import numpy as np
    a = texto(t, 110, 'sans', [30, 28, 26], 32, larg=640)
    b = texto('nomeacaoconcursos.com.br', 110, 'sans', [26, 24, 22, 20], 32, x=770, larg=360)
    return soma(a, b, 32)


def faixa(a):
    """pedaço de PNG já comprimido: altura, soma Adler e o bloco IDAT inteiro"""
    import numpy as np
    a = np.asarray(a, dtype=np.uint8)
    cru = np.concatenate([np.zeros((a.shape[0], 1), np.uint8), a], axis=1).tobytes()
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(cru) + c.flush(zlib.Z_FULL_FLUSH)
    return struct.pack('>II', a.shape[0], zlib.adler32(cru)) + bloco(b'IDAT', z)


def bloco(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))


def junta(F):
    """PNG a partir das faixas (o Worker faz igual)"""
    M, a, b, h = 65521, 1, 0, 0
    for f in F:
        al, ad = struct.unpack('>II', f[:8])
        n, a2, b2 = al * (L_ + 1), ad & 65535, ad >> 16
        b = (b + b2 + (a - 1) * (n % M)) % M
        a = (a + a2 - 1) % M
        h += al
    assert h == A_, h
    return b'\x89PNG\r\n\x1a\n' + bloco(b'IHDR', struct.pack('>IIBBBBB', L_, h, 8, 3, 0, 0, 0)) + bloco(b'PLTE', bytes(x for c in PAL for x in c)) + bloco(b'IDAT', b'\x78\xda') + b''.join(f[8:] for f in F) + bloco(b'IDAT', b'\x03\x00' + struct.pack('>I', b << 16 | a)) + bloco(b'IEND', b'')


TAM1, TAM2 = [150, 130, 112, 96, 84, 72, 64], [62, 56, 50, 45, 40, 36, 32]
rot = lambda t: faixa(texto(t, 190, 'news', TAM1 if len(t) < 30 else [76, 68, 60, 52], 0, maxl=1 if len(t) < 30 else 2, esp=1.1))
nome2 = lambda t, alt=180: faixa(texto(t, alt, 'sans', TAM2 if alt > 100 else TAM2[1:], 16, maxl=2 if alt > 100 else 1))


def grava(f, b):
    f = R / f
    if f.exists() and f.read_bytes() == b:
        return
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(b)


gj = lambda f, o: grava(f, json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode())
corta = lambda s, n: s if len(s) <= n else re.sub(r'[\s,;:.]+$', '', s[:n].rsplit(' ', 1)[0]) + '…'

# ------------------------------------------------ dados


def julgados():
    """cada julgado com o que a página pública mostra, e a lista de julgados de cada artigo"""
    X = json.loads((R / 'julgados/indice.json').read_text(encoding='utf-8'))
    CO = R / 'comentarios/indice.json'
    com = {k for v in json.loads(CO.read_text(encoding='utf-8')).values() for k in v} if CO.exists() else set()
    G, A, todos = defaultdict(dict), defaultdict(list), []
    for a in sorted({d[:4] for _, _, d, *_ in X['edicoes']}, reverse=True):
        for j in json.loads((R / f'julgados/a-{a}.json').read_text(encoding='utf-8')):
            t = P.titulo(j)
            o = {c: j[c] for c in ('k', 'T', 'e', 'D', 'j', 'P', 'p', 'r', 't', 'd', 's', 'l') if j.get(c)}
            o['tit'] = t
            if j.get('b'):
                o['b'] = corta(j['b'], 1500)
            if j['k'] in com:
                o['c'] = 1
            k = re.sub(r'\d\d$', '', j['k']) if j['T'] == 'STJ' else '-'.join(j['k'].split('-')[:2])
            G[k][j['k']] = o
            todos.append(j['k'])
            for l, n in j.get('l') or []:
                A[l, str(n).upper()].append((j['k'], t, f"{j['T']}, Informativo {mil(j['e'])}"))
    for k, v in G.items():
        gj(f'julgado/d/{k}.json', v)
    return A, todos, X


def questoes():
    """as questões de cada artigo, da mais nova para a mais antiga"""
    fa, fi = R / 'questoes/artigos.json', R / 'questoes/indice.json'
    if not fa.exists() or not fi.exists():
        return {}, []
    Z, I = json.loads(fa.read_text(encoding='utf-8')), {p['arq']: p for p in json.loads(fi.read_text(encoding='utf-8'))['provas']}
    Q = {}
    for k, v in Z['a'].items():
        L = []
        for a, n in zip(v[::2], v[1::2]):
            p = I.get(Z['p'][a])
            if p and p.get('b'):
                L.append((p['ano'], p['b'] + n, f"{p['banca']}, {p['ano']}, {p['org']}"))
        L.sort(reverse=True)
        Q[k] = (len(L), [[x[1], x[2]] for x in L[:4]])
    return Q, list(I.values())


def leis(A, Q):
    S = json.loads((R / 'leis.json').read_text(encoding='utf-8'))
    N = json.loads((R / 'robo/enderecos.json').read_text(encoding='utf-8'))
    num = {i[3]: i[1] for g in S['grupos'] for i in g['itens'] if i[3]}
    U, RO, vivos = [], defaultdict(dict), set()
    for l in S['leis']:
        f = R / f"lei-{l['id']}.json"
        if not f.exists():
            continue
        it = json.loads(f.read_text(encoding='utf-8'))['itens']
        so = [x for x in it if x.get('n')]
        ficha = dict(id=l['id'], nome=l['nome'], sigla=l['sigla'], tipo=tipo(l), num=num.get(l['id'], ''), pag=N.get(l['id'], ''), conf=l.get('conf') or S.get('conferido') or '')
        G, H, i = defaultdict(dict), [], 0
        for x in it:
            if x.get('h'):
                while H and H[-1][0] >= x['h']:
                    H.pop()
                H.append((x['h'], x['t']))
                continue
            n = str(x['n'])
            o = {c: x[c] for c in ('n', 'r', 't', 'nota', 'novo', 'parte') if x.get(c)}
            pa = [corta(t, 120) for h, t in H if len(t) < 300][-2:]
            if pa:
                o['h'] = pa
            if i:
                o['a'] = str(so[i - 1]['n'])
            if i + 1 < len(so):
                o['p'] = str(so[i + 1]['n'])
            i += 1
            j = A.get((l['id'], n.upper()))
            if j:
                o['j'] = [len(j), [[a, b, c] for a, b, c in j[:4]]]
            q = Q.get(f"{l['id']}-{n.lower()}")
            if q and q[0]:
                o['q'] = list(q)
            G[chave(n)][n.lower()] = o
            U.append(f"legislacao/{sl(l['id'])}/{seg(l, n)}")
            t = tipo(l)
            RO[('x' if chave(n) == 'x' else t)][n.lower()] = (x.get('r') or n if chave(n) == 'x' else 'Art. ' + P.ordi(n) if t == 'artigo' else {'sumula': 'Súmula ', 'tema': 'Tema ', 'iac': 'IAC ', 'puil': 'PUIL ', 'precedente': 'Precedente ', 'orientacao': 'OJ '}[t] + P.ord1(n))
        for k, v in G.items():
            c = f"legislacao/d/{l['id']}/{k}.json"
            gj(c, dict(l=ficha, i=v))
            vivos.add(c)
        grava(f"og/c/l-{l['id']}.bin", nome2(nomeL(l)))
    for f in (R / 'legislacao/d').rglob('*.json'):
        if str(f.relative_to(R)) not in vivos:
            f.unlink()
    return S, U, RO


def rotulos(RO, X):
    """o número grande da imagem: Art. 37, Súmula 473, Tema 725, Informativo 914"""
    for T in ('STF', 'STJ'):
        for t, n, *_ in X['edicoes']:
            if t == T:
                RO['inf-' + T.lower()][str(n)] = f'Informativo {P.ord1(str(n))} do {T}'
    for t, D in RO.items():
        G = defaultdict(dict)
        for n, x in D.items():
            G['x' if t == 'x' else str(int(re.match(r'\d+', n)[0]) // 25)][n] = corta(str(x), 40)
        for k, v in G.items():
            f = R / f'og/n/{t}-{k}.json'
            try:
                V = json.loads(f.read_text())
            except Exception:
                V = {}
            if V.get('v') == VERS and all(V.get('t', {}).get(n) == x for n, x in v.items()):
                continue
            gj(f'og/n/{t}-{k}.json', dict(v=VERS, t=v, b={n: base64.b64encode(rot(x)).decode() for n, x in v.items()}))


VERS = 2  # muda quando o desenho da imagem muda


def edital(e):
    cargo = str(e.get('cargos') or '')
    t = e['org'] + (f': {cargo}' if cargo and len(cargo) < 60 else '')
    hoje = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 10800))
    s = 'Inscrições encerradas' if (e.get('ate') or '9') < hoje else f"Inscrição até {P.data(e['ate'])}" if e.get('ate') else 'Concurso previsto'
    return 'Concurso público' if e.get('tipo') != 's' else 'Seleção pública', t, s


def main():
    global PEGA
    os.chdir(R)
    PEGA = fontes()
    A, JK, X = julgados()
    Q, PR = questoes()
    S, U, RO = leis(A, Q)
    rotulos(RO, X)
    T = topo()
    grava('og/c/topo.bin', faixa(T))
    for k, t in (('lei', 'Leia o texto, os julgados e as questões'), ('jul', 'Leia a tese e o que o tribunal decidiu'), ('que', 'Responda e confira o gabarito'), ('inf', 'Todos os julgados da edição')):
        grava(f'og/c/rod-{k}.bin', faixa(rodape(t)))
    grava('og/c/questao.bin', rot('Questão de concurso'))
    grava('og/c/julgado.bin', rot('Julgado'))
    grava('og/c/vade.bin', rot('Vade-mécum'))
    M = {m for _, m, *_ in X['materias']} | {'Jurisprudência'}
    rs = R / 'questoes/resumo.json'
    if rs.exists():
        M |= {m for m in json.loads(rs.read_text(encoding='utf-8'))['m'] if m}
    for m in M:
        grava(f'og/c/m-{slug(m)}.bin', nome2(m))
        grava(f'og/c/q-{slug(m)}.bin', nome2(m, 90))
    for b, a in {(p['banca'], p['ano']) for p in PR}:
        grava(f'og/c/b-{slug(b)}-{a}.bin', faixa(texto(f'{b}, {a}', 90, 'sans', [40, 36, 32], 0)))
    topoB, rodE = (R / 'og/c/topo.bin').read_bytes(), {}
    F = R / 'editais.json'
    vivo = set()
    if F.exists():
        J = json.loads(F.read_text(encoding='utf-8'))
        for e in J['itens'] + J.get('encerrados', []):
            if not re.fullmatch(r'[a-z0-9-]{3,120}', e['id']):
                continue
            a, t, s = edital(e)
            rodE[s] = rodE.get(s) or faixa(rodape(s))
            grava(f"og/e/{e['id']}.png", junta([topoB, rot(a), nome2(t), rodE[s]]))
            vivo.add(e['id'])
        for f in (R / 'og/e').glob('*.png'):
            if f.stem not in vivo:
                f.unlink()
    grava('og/site.png', junta([topoB, rot('Do primeiro artigo até a nomeação'), nome2('Vade-mécum, jurisprudência, questões e editais'), faixa(rodape('Grátis para começar a estudar'))]))
    U += ['julgado/' + k for k in JK]
    n = 0
    for n, i in enumerate(range(0, len(U), 40000), 1):
        grava(f'sitemap-leg-{n}.xml', ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<url><loc>{SITE}{u}</loc></url>' for u in U[i:i + 40000]) + '\n</urlset>\n').encode())
    grava('sitemap-legislacao.xml', ('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<sitemap><loc>{SITE}sitemap-leg-{k}.xml</loc></sitemap>' for k in range(1, n + 1)) + '\n</sitemapindex>\n').encode())
    sz = sum(f.stat().st_size for p in ('legislacao', 'julgado', 'og') for f in (R / p).rglob('*') if f.is_file())
    (R / 'robo/compartilha_rel.txt').write_text(f"{len(S['leis'])} normas, {len(U) - len(JK)} artigos, {len(JK)} julgados, {len(vivo)} concursos, {len(A)} artigos com julgado, {len(Q)} com questão, {sz // 1048576} MB, {sum(1 for p in ('legislacao', 'julgado', 'og') for f in (R / p).rglob('*') if f.is_file())} arquivos\n")
    print((R / 'robo/compartilha_rel.txt').read_text())


if __name__ == '__main__':
    main()
