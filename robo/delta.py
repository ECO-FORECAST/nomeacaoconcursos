"""Conferência única do lote de 30/12 (robo/delta.json) nos editais oficiais: diz se cada data e número proposto está escrito no documento. Não altera o site."""
import json, re, concurrent.futures as cf
from pathlib import Path
import programa
A = Path(__file__).resolve().parent
MES = 'janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro'.split()


def formas(d):
    y, m, k = d.split('-')
    return rf'(?<!\d)0?{int(k)}\s*[/.\-]\s*0?{int(m)}\s*[/.\-]\s*(?:{y}|{y[2:]})(?!\d)|(?<!\d)0?{int(k)}\s*(?:o|º|°)?\s*(?:\([a-z ]+\))?\s*de\s*{MES[int(m) - 1]}(?:\s*de\s*{y})?|(?<!\d)0?{int(k)}\s*/\s*0?{int(m)}(?![\d/])'


def acha(t, rx, perto):
    """trechos onde a data aparece; primeiro os que têm a palavra esperada por perto"""
    T = [(bool(re.search(perto, t[max(0, m.start() - 170):m.end() + 90])), t[max(0, m.start() - 420):m.end() + 90]) for m in re.finditer(rx, t)]
    T.sort(key=lambda x: not x[0])
    return T


def confere(pega):
    P = json.loads((A / 'delta.json').read_text())

    def um(x):
        T = []
        er = []
        for u in x['docs']:
            try:
                s = programa.baixa(u, pega)
                T.append(re.sub(r'\s+', ' ', programa.sem(s)))
            except Exception as e:
                er.append(repr(e)[:70])
        t = ' ## '.join(T)
        o = [f"\n#{x['id'][-8:]} {x['org']} | {len(t)} letras {' '.join(er)}"]
        for k, perto in (('ate', 'inscri'), ('pg', 'pagamento|boleto|taxa'), ('de', 'inscri')):
            if x.get(k):
                r = acha(t, formas(x[k][:10]), perto)
                o.append(f"{k} {x[k][:10]}: {'SIM' if r and r[0][0] else 'fraco' if r else 'NAO'} {r[0][1] if r and k != 'de' else ''}")
        for d in x['prova']:
            r = acha(t, formas(d), 'prova|objetiva')
            o.append(f"prova {d}: {'SIM' if r and r[0][0] else 'fraco' if r else 'NAO'} {r[0][1] if r else ''}")
        for k in ('vagas', 'cr'):
            if x.get(k):
                r = acha(t, rf'(?<![\d.,])0*{x[k]}(?![\d,/])|(?<!\d){int(x[k]):,}(?!\d)'.replace(',', r'\.?') if int(x[k]) > 999 else rf'(?<![\d.,/])0*{int(x[k])}(?![\d,/])', 'total|vagas|reserva')
                o.append(f"{k} {x[k]}: {'SIM' if r and r[0][0] else 'NAO'} {r[0][1][60:] if r else ''}")
        return '\n'.join(o)
    with cf.ThreadPoolExecutor(6) as ex:
        R = list(ex.map(um, P))
    (A / 'delta_rel2.txt').write_text('\n'.join(R))
