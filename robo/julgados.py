"""Monta a área de jurisprudência do site a partir dos informativos já guardados em julgados/<tribunal>-<ano>.json.

Escreve julgados/indice.json, recentes.json, a-<ano>.json, m-<matéria>.json e l-<lei>.json.
O texto do tribunal é copiado sem mudança; aqui só se separa por data, matéria e artigo de lei.
"""
import glob, json, os, re, unicodedata
from collections import Counter

sem = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', sem(s).lower()).strip('-')

# nomes de matéria que o tribunal usa de mais de um jeito
JUNTA = {'direito consumidor': 'Direito do Consumidor', 'direito processsual civil': 'Direito Processual Civil', 'direito processo civil': 'Direito Processual Civil', 'direito processo penal': 'Direito Processual Penal', 'direito adminstrativo': 'Direito Administrativo', 'direitos autorais': 'Direito da Propriedade Intelectual', 'direito da saude': 'Direito da Saúde', 'direito administrativo militar': 'Direito Administrativo', 'direito registral': 'Direito Notarial e Registral', 'direito notarial': 'Direito Notarial e Registral', 'direito registral e notarial': 'Direito Notarial e Registral', 'direito falimentar': 'Direito Empresarial', 'direito marcario': 'Direito da Propriedade Intelectual', 'direito autoral': 'Direito da Propriedade Intelectual', 'propriedade industrial': 'Direito da Propriedade Intelectual', 'direito da propriedade industrial': 'Direito da Propriedade Intelectual', 'direito processual do trabalho': 'Direito do Trabalho', 'execucao penal': 'Execução Penal', 'direito processual trabalhista': 'Direito do Trabalho', 'direito penal militar': 'Direito Militar', 'direito processual penal militar': 'Direito Militar', 'direito militar': 'Direito Militar', 'direito do idoso': 'Direito dos Grupos Vulneráveis', 'direito da pessoa idosa': 'Direito dos Grupos Vulneráveis', 'direito da pessoa com deficiencia': 'Direito dos Grupos Vulneráveis', 'direito dos povos originarios': 'Direito dos Grupos Vulneráveis', 'direito de familia': 'Direito Civil', 'direito das sucessoes': 'Direito Civil', 'direito comercial': 'Direito Empresarial', 'direito bancario': 'Direito Empresarial', 'direito financeiro': 'Direito Financeiro', 'recuperacao judicial': 'Direito Empresarial', 'direito internacional privado': 'Direito Internacional', 'direito internacional publico': 'Direito Internacional'}
MIN = {'da', 'de', 'do', 'das', 'dos', 'e'}
# começo de título antigo que parece matéria, mas é o assunto do julgado
ASSUNTO = re.compile(r'DIREITOS? (?:PATRIMONIA|DE PREFER|INTERTEMPORA|SUCESS|ADQUIRIDO|HEREDIT|ESTRANGEIRO|SUBJETIVO|DE PROPRIEDADE|AUTORAIS:|A SAUDE)')


def limpo(s):
    """conserta só espaço e pontuação que o arquivo do tribunal trouxe quebrados; nenhuma palavra muda"""
    s = re.sub(r'(?<=[\wº°ª)\]”"’%]) +(?=[,;](?:\s|$)|\.(?! ?\.)(?:\s|$))', '', s)
    s = re.sub(r'(?<!\.)\.\.(?!\.)', '.', s)
    if not re.search(r'www|https?:', s):
        s = re.sub(r'(?<=[a-zà-ú]{3})([.;])(?=[A-ZÀ-Ú][a-zà-ú])', r'\1 ', s)
        s = re.sub(r'(?<=/[A-Z]{2})\.(?=[A-Z][a-zà-ú])', '. ', s)
        s = re.sub(r'(?<=[a-zà-ú]{3}),(?=[a-zà-ú]{2})', ', ', s)
    s = re.sub(r'(?i)\b(auxílio|seguro|salário|licença|conta|pós|pré|não|suceder)- (?!e |ou )(?=[a-zà-ú]{2})', r'\1-', s)
    s = s.replace('transmissão ade energia', 'transmissão de energia')      # letra a mais no arquivo do STJ
    return re.sub(r'\bResp(?= (?:n\. )?\d)', 'REsp', s)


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
    o['d'] = [x for x in i.get('d', []) if x.strip().lower() != 'vazio']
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


# --------------------------------------------- edições antigas (1998 a novembro de 2016)
# Não têm campos separados: título em maiúsculas, um texto corrido e, no fim, o processo.
SIGLA = set('CDC CPC CPP CPPM CPM CP CC CTN CTB CF CLT CLPS ECA ADCT MP MPF MPE MPT MS HC RHC RMS MC AR AG AI RESP CR ICMS ICM IPI ISS ISSQN IPTU IPVA ITR ITBI ITCMD ITCD IR IRPJ IRPF IRRF CSLL CSSL PIS PASEP COFINS CPMF IOF IPMF FINSOCIAL FGTS INSS INPS OAB STJ STF TST TSE TCU TFR TRF TJ TRT SUS SFH SFI SAT DPVAT CADE ANS ANP ANATEL ANEEL ANVISA IBAMA INPI INCRA INMETRO CNJ LEP LEF LINDB LICC LOMAN LOAS LC EC DL UTI AIDS HIV ECAD CEF BNDES BNH FCVS PES SINASE JEF JECRIM ACP APP CDA CND CNH CVM BACEN SERASA SPC PROCON REFIS PAES TR TRD UFIR IPC INPC IGPM TDA CTPS PM RJU RISTJ PAD EUA CADIN DNER DNIT FUNRURAL SENAI SESI SESC SENAC SEBRAE LTDA QO CNPJ CPF GATT FIES ENEM MEC UF CDB LRP LPI LRF LGPD TAC FUNAI CREA CRM CRF CFM ICMBIO ZFM RPV TEC DJ URV PSS'.split())
MISTA = {'EDCL': 'EDcl', 'EDCLS': 'EDcls', 'ERESP': 'EREsp', 'ERESPS': 'EREsps', 'RESPS': 'REsps', 'ARESP': 'AREsp', 'AGRG': 'AgRg', 'AGINT': 'AgInt'}
NOMES = [(r'\bsimples nacional\b', 'Simples Nacional'), (r'\b(pelo|ao|no|do) simples(?! (?!e |para |com |por )[a-zà-ú])', r'\1 Simples'), (r'ministério público', 'Ministério Público'), (r'fazenda (pública|nacional|estadual|municipal)', lambda m: 'Fazenda ' + m[1].capitalize()), (r'justiça (federal|estadual|militar|do trabalho|eleitoral|comum)', lambda m: 'Justiça ' + (m[1] if m[1].startswith('do ') else m[1].capitalize()).replace('trabalho', 'Trabalho')), (r'defensoria pública', 'Defensoria Pública'), (r'tribunal do júri', 'Tribunal do Júri'), (r'receita federal', 'Receita Federal'), (r'código (penal|civil|florestal|eleitoral)\b', lambda m: 'Código ' + m[1].capitalize()), (r'constituição federal', 'Constituição Federal'), (r'lei maria da penha', 'Lei Maria da Penha'), (r'\blei (n\.|complementar|\d)', lambda m: 'Lei ' + m[1].replace('comp', 'Comp')), (r'(\d[º°]?-)([a-z])\b', lambda m: m[1] + m[2].upper()), (r'\bconstituição(?= (?:de 19|federal|da república)|[.,;)]|$)', 'Constituição'), (r'\bdecreto(-lei)? n\.', lambda m: 'Decreto' + (m[1] or '').replace('lei', 'Lei') + ' n.'), (r'\b[Ss]úm(ula)?\.? (n\. )?(\d+)([-/]st[fj])?', lambda m: f"Súmula {m[2] or ''}{m[3]}{(m[4] or '').upper()}"), (r'\bdistrito federal', 'Distrito Federal'), (r'ordem dos advogados', 'Ordem dos Advogados')]


def frase(t):
    """título em maiúsculas -> escrita comum, sem trocar nenhuma palavra"""
    def p(m):
        w = m[0]
        k = sem(w)
        if k in SIGLA or k in 'IVX' or re.fullmatch(r'(?=[IVXLC]{2})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})', k) or (2 <= len(k) <= 5 and not re.search('[AEIOU]', k)):
            return 'REsp' if k == 'RESP' else w
        if k in MISTA:
            return MISTA[k]
        return w.lower()
    t = re.sub(r'[A-ZÀ-Ú]+', p, t)
    for a, b in NOMES:
        t = re.sub(a, b, t)
    t = re.sub(r'\bn\. ?(?=\d)', 'n. ', t)
    return re.sub(r'(^|(?<![Nn])\. |[?!] )([a-zà-ú])', lambda m: m[1] + m[2].upper(), t)


PROC = re.compile(r'(?:^|(?<=[.;)”"]) |(?<=; e )|(?<=, e ))((?:[A-Z][\w\[\]]*\.?(?: (?:n[oa]s?|em|de|do|e|para)(?= [A-Z]))? ?){1,9}(?:n\. )?\d[\d.]*(?:/?-?[A-Z]{2})?(?:[^.]|\.(?=\d)){0,140}?,? ?(?:\(?[Rr]el(?:ator|atora|\.)|[Mm]in\.))')
SEGREDO = re.compile(r'(?:^|(?<=[.;)]) )((?:Processo (?:em|sob) segredo|(?:Rel\.|Relator)).{0,40})')


ABREV = re.compile(r'\b(?:Min|Mins|Rel|Des|Dr|Dra|Sr|Sra|Exmo|Exma|Cia|Ltda|Prof|Súm|Res|Dec|Inf|Proc|Cons|Gov|Pres|arts?|incs?|als?|fls?|segs?|min|rel|cf)\.$')


def velha(T, e, d, k, i, L):
    P = [p for p in i['cru'] if p]
    if i.get('h'):
        P = [i['h'].upper()] + [p for p in P if p != i['h']]
    t = P[0]
    mai = sum(c.isupper() for c in t)
    if len(P) > 1 and mai > .6 * max(1, sum(c.isalpha() for c in t)):
        P = P[1:]
        while len(P) > 1 and sum(c.isupper() for c in P[0]) > .6 * max(1, sum(c.isalpha() for c in P[0])):      # título em duas linhas
            t += ' ' + P.pop(0)
    else:
        t = ''
    if re.match(r'SÚMULAS? ', t) or re.match(r'S[úÚ]mulas? n', P[0]):
        return None
    o = dict(k=f"{T.lower()}-{e}-{i.get('c') or k + 1}", T=T, e=e, D=d)
    u = next((q for q in range(len(P) - 1, -1, -1) if re.search('julgad', P[q]) and PROC.search(P[q])), None)
    if u is not None:      # depois do processo só vêm os atalhos 'Saiba mais'
        P = P[:u + 1]
    else:
        P = [p for p in P if not re.match(r'(Saiba mais|Informativo N|Jurisprudência em Teses|Legislação Aplicada|Recursos? Repetitivos?:|Pesquisa Pronta|Súmulas Anotadas)', p)] or P
    x = P[-1]
    js = re.findall(r'julgad[oa]s? (?:em|no dia|na sessão de)? ?(\d{1,2})[ºo°]?[/.](\d{1,2})[/.](\d{2,4})', x)
    if js:
        a, m, y = js[-1]
        y = y if len(y) == 4 else ('19' if y > '50' else '20') + y
        if 1 <= int(m) <= 12 and y + m.zfill(2) <= d[:4] + d[5:7]:
            o['j'] = f'{y}-{int(m):02d}-{int(a):02d}'
    pr = list(PROC.finditer(x))
    ini = None
    if pr:
        ini = pr[-1].start(1)
        for q in reversed(pr[:-1]):      # dois processos no fim, separados por "; e"
            if re.fullmatch(r'[^.]*?(?:\.(?! [A-Z]{2,}|$)[^.]*?)*julgad[oa]s?[^;]*;? ?e? ?', x[q.end(1):ini] or 'n') and len(x[q.start(1):ini]) < 260 and 'recedent' not in x[q.start(1):ini]:
                ini = q.start(1)
            else:
                break
    if ini is None:
        g = [m.start(1) for m in SEGREDO.finditer(x)]
        ini = g[-1] if g and len(x) - g[-1] < 400 else None
    if ini is not None and len(x) - ini < 900:
        o['P'] = [x[ini:].strip()]
        P[-1] = x[:ini].strip()
        P = [p for p in P if p]
        n = re.match(r'(.{3,90}?\d(?:/?-?[A-Z]{2})?)(?=[,; (]|$)', o['P'][0])
        o['p'] = n[1] if n else 'Processo em segredo de justiça' if 'segredo' in o['P'][0] else o['P'][0][:80]
    else:
        o['p'] = ''
    # matéria: só a que o próprio tribunal escreveu no começo do título
    R = []
    m = re.match(r'((?:DIREITOS? |EXECUÇÃO PENAL)[^.]{0,80})\. ', t + ' ')
    if m and not ASSUNTO.match(sem(m[1])):
        t = t[m.end():].strip()
        for y in re.split(r',| E (?!DO ADOLESCENTE|DO COMPROMISSO)', m[1]):
            y = y.strip()
            if y:
                R.append(materia(y if re.match('DIREITO|EXECU', y) else 'DIREITO ' + re.sub(r'^D[OA]S? (?=TRABALHO)', 'DO ', y)))
    o['r'] = list(dict.fromkeys(R))
    if not R:
        o['o'] = ' '.join(w if w in MIN else w.capitalize() for w in (i.get('o') or '').lower().split())
    if 'REPETITIVO' in t or 'REPETITIVO' in (i.get('o') or '').upper() or re.search(r'543-C', t):
        o['R'] = 1
    m = re.search(r'TEMAS? (?:N\. )?(\d{1,2}\.\d{3}|\d{1,4})\b(?!/STF)', t)
    if m and o.get('R'):
        o['m'] = m[1].replace('.', '')
    o['t'] = frase(t) if t else ''
    o['d'] = []
    o['v'] = 1
    x = P or i['cru'][-1:]
    b = ''
    F = []
    for f in re.split(r'(?<=[a-zà-ú)\d”"]{2}\.) (?=[A-ZÀ-Ú"“(])', ' '.join(x)):
        if F and ABREV.search(F[-1]):      # 'Min.', 'Cia.' não terminam a frase
            F[-1] += ' ' + f
        else:
            F.append(f)
    for f in F:
        if b and len(b) + len(f) > 340:
            break
        b += (' ' if b else '') + f
    o['b'] = b if len(b) < 460 else re.sub(r'\s\S*$', '', b[:440]) + '…'
    c = L.cita('\n'.join([t] + x))
    q = o.get('j', d)
    txt = ' '.join([t] + x)
    fora = set()      # o número do artigo é de código que já foi trocado
    if not re.search(r'CPC/2015|CPC/15|[Nn]ovo (?:CPC|Código de Processo Civil)|Código de Processo Civil de 2015', txt):
        fora.add('cpc')
    if q < '2003-01-11' or re.search(r'CC/(?:19)?16|Código Civil de 1916', txt):
        fora.add('cc')
    if q < '2012-05-28':
        fora.add('cfl')
    c = [y for y in c if y[0] not in fora]
    if c:
        o['l'] = c[:14]
    return o, x


def curto(x, lei=None):
    """nas listas por matéria e por lei vai só o começo do texto; o resto está no arquivo do ano"""
    o = {c: y for c, y in x.items() if c not in ('P', 'l')}
    d = ' '.join(x['d'])
    if len(d) > 420:
        o['d'] = [re.sub(r'\s\S*$', '', d[:400]) + '…']
    if d:
        o.pop('b', None)
    if lei:
        o['l'] = [y for y in x['l'] if y[0] == lei]
    return o


def monta():
    S = json.load(open('leis.json'))
    L = Leis(S)
    I, ED, INT = [], [], {}
    for f in sorted(glob.glob('julgados/st[fj]-*.json')):
        A = json.load(open(f))
        for n, e in A['edicoes'].items():
            X = []
            F = {}
            for k, i in enumerate(e['itens']):
                if not i.get('cru'):
                    X.append(compacta(A['tribunal'], int(n), e['d'], k, i, L))
                elif int(n) < 594:
                    v = velha(A['tribunal'], int(n), e['d'], k, i, L)      # súmula já está em Súmulas do STJ
                    if v:
                        X.append(v[0])
                        F[v[0]['k']] = v[1]
            X = [x for x in X if x['d'] or x['t'] or x.get('b')]
            if F:
                INT[f"i-{A['tribunal'].lower()}-{n}"] = F
            if not X:
                continue
            ED.append([A['tribunal'], int(n), e['d'], len(X), sum('s' in x for x in X), X])
            I += X
    import supremo
    for n, e in supremo.itens().items():
        X = [supremo.julgado(L, int(n), e['d'], k, x) for k, x in enumerate(e['itens'])]
        INT[f'i-stf-{n}'] = {o['k']: F for o, F in X if F}
        ED.append(['STF', int(n), e['d'], len(X), sum('s' in o for o, _ in X), [o for o, _ in X]])
        I += [o for o, _ in X]
    vis = Counter(x['k'] for x in I)
    for x in I:
        if vis[x['k']] > 1:
            x['k'] += f"-{x['e']}"
    for x in I:
        x['t'], x['d'] = limpo(x['t']), [limpo(y) for y in x['d']]
        if x.get('b'):
            x['b'] = limpo(x['b'])
    for F in INT.values():
        for k in F:
            F[k] = [limpo(y) for y in F[k]]
    I.sort(key=lambda x: (x['D'], x['e']), reverse=True)
    ED.sort(key=lambda x: (x[2], x[1]), reverse=True)
    for f in glob.glob('julgados/[mlai]-*.json') + glob.glob('julgados/recentes.json'):
        os.remove(f)
    g = lambda n, o: json.dump(o, open(f'julgados/{n}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for n, F in INT.items():      # texto inteiro das antigas, uma edição por arquivo
        g(n, F)
    # o texto do STJ do informativo 592 em diante vem de robo/teor-stj-AAAA.json (não apagar essas fontes)
    import informativos
    informativos.textos([])
    n592 = sum(int(f.rsplit('-', 1)[1][:-5]) > 591 for f in glob.glob('julgados/i-stj-*.json'))
    assert n592 > 300, f'faltam textos do STJ: só {n592} edições do 592 em diante'
    for a in sorted({x['D'][:4] for x in I}):
        g('a-' + a, [x for x in I if x['D'][:4] == a])
    M = Counter(r for x in I for r in x['r'])
    # para a lista de informativos: destaques, matérias de cada edição e quantos julgados vieram sem matéria
    N = {r: n for n, (r, _) in enumerate(M.most_common())}
    AN = {}
    for e in ED:
        J = [x for x in e.pop() if 's' not in x]
        e += [sum(1 for x in J if x.get('R') or x.get('m') or x.get('G')), [N[r] for r in dict.fromkeys(r for x in J for r in x['r'])], sum(not x['r'] for x in J)]
        C, _ = A = AN.setdefault(e[2][:4], [Counter(), 0])
        C.update(N[r] for x in J for r in x['r'])
        A[1] += e[7]
    for r in M:
        g('m-' + slug(r), [curto(x) for x in I if r in x['r']])
    LE = {}
    for x in I:
        for l, a in x.get('l', []):
            LE.setdefault(l, Counter())[a] += 1
    for l in LE:
        g('l-' + l, [curto(x, l) for x in I if any(y[0] == l for y in x.get('l', []))])
    g('recentes', I[:80])
    g('indice', dict(atualizado=max(e[2] for e in ED), total=len(I), edicoes=ED, anos={a: [C.most_common(), n] for a, (C, n) in AN.items()}, materias=[[slug(r), r, n] for r, n in M.most_common()], leis={l: dict(c) for l, c in LE.items()}))
    return I, ED, M, LE


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    I, ED, M, LE = monta()
    print(len(I), len(ED), M.most_common(40), {k: sum(v.values()) for k, v in LE.items()})
