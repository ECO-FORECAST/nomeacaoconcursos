"""trava de segurança dos robôs: roda depois do 'git add' e antes do 'git commit'.
Se a rodada for apagar ou encolher conteúdo do site além do normal, para tudo e nada é publicado.
Cada pasta tem um limite de arquivos apagados e de perda de tamanho. Para liberar uma limpeza
combinada, gravar em robo/guarda_ok.txt a data do dia (AAAA-MM-DD); vale só naquele dia."""
import os, subprocess, sys, time

# pasta: (arquivos que podem sumir numa rodada, fração máxima de tamanho perdido)
LIMITES = {
    'comentarios/': (0, 0.0),          # robô nenhum mexe nos comentários
    'julgados/': (5, 0.01),
    'informativos/': (3, 0.02),
    'teses/': (3, 0.02),
    'vade-mecum/': (5, 0.02),
    'lei-': (3, 0.02),
    'questoes/': (5, 0.01),
    'prova/': (20, 0.05),
    'questoes-de-concurso/': (60, 0.10),
    'edital/': (400, 0.60),            # edital vencido sai mesmo
    'concursos/': (60, 0.40),
}
UNICOS = {'index.html': 0.05, 'leis.json': 0.03, 'juris.json': 0.03, 'dados.js': 0.05, 'editais.json': 0.50, 'indice-remissivo.json': 0.05, 'jurisprudencia.html': 0.20, 'sitemap.xml': 0.20}


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, check=True).stdout.decode('utf-8', 'surrogateescape')


def confere():
    antes = {}
    for l in git('ls-tree', '-r', '-l', '-z', 'HEAD').split('\0'):
        if l:
            m, n = l.split('\t', 1)
            t = m.split()[3]
            antes[n] = int(t) if t.isdigit() else 0
    R = git('diff', '--cached', '--raw', '--no-abbrev', '--no-renames', '-z', 'HEAD').split('\0')
    mud, blob = [], {}
    for i in range(0, len(R) - 1, 2):
        _, _, _, h, s = R[i].split()
        mud.append((s, R[i + 1]))
        blob[R[i + 1]] = h
    hs = sorted({h for (s, n), h in zip(mud, blob.values()) if s != 'D'})
    o = subprocess.run(['git', 'cat-file', '--batch-check'], input='\n'.join(hs).encode(), capture_output=True, check=True).stdout.decode().split('\n')
    T = {l.split()[0]: int(l.split()[2]) for l in o if l}
    erros = []

    def tam(s, n):
        return 0 if s == 'D' else T[blob[n]]
    for p, (nmax, fmax) in LIMITES.items():
        pasta = [(s, n) for s, n in mud if n.startswith(p) and not n.startswith('questoes/img/')]
        if not pasta:
            continue
        sumiu = [n for s, n in pasta if s == 'D']
        base = sum(t for n, t in antes.items() if n.startswith(p) and not n.startswith('questoes/img/'))
        dif = sum(tam(s, n) - antes.get(n, 0) for s, n in pasta)
        if len(sumiu) > nmax:
            erros.append(f'{p}: {len(sumiu)} arquivos apagados (limite {nmax}): ' + ', '.join(sumiu[:8]))
        if base and -dif > fmax * base and -dif > (0 if fmax == 0 else 2000):
            erros.append(f'{p}: perdeu {-dif} letras de {base} ({-dif / base:.1%}, limite {fmax:.0%})')
    for s, n in mud:
        if n in UNICOS and antes.get(n):
            d = antes[n] - tam(s, n)
            if d > UNICOS[n] * antes[n]:
                erros.append(f'{n}: perdeu {d} letras de {antes[n]}')
    return erros


if __name__ == '__main__':
    E = confere()
    if E:
        hoje = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 10800))
        if os.path.exists('robo/guarda_ok.txt') and open('robo/guarda_ok.txt').read().strip() == hoje:
            print('trava: liberada para hoje\n' + '\n'.join(E))
            sys.exit(0)
        print('::error::TRAVA: esta rodada ia apagar conteúdo do site. Nada foi publicado.')
        print('\n'.join(E))
        sys.exit(1)
    print('trava: ok')
