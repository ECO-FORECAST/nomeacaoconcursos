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
