"""Robô dos editais do Nomeação Concursos.

Lê as páginas públicas das bancas, abre o edital (PDF) e atualiza editais.json.
Só entra concurso com vaga de nível superior confirmada no edital ou na página da banca.
Se uma banca falhar, o que já estava no site continua (até o prazo vencer).
"""
import concurrent.futures as cf, datetime as dt, io, json, re, sys, time, unicodedata
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs, unquote
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parent.parent
SAIDA, CACHE = RAIZ / 'editais.json', RAIZ / 'robo' / 'lidos.json'
AGORA = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3)))
HOJE = AGORA.date().isoformat()
S = requests.Session()
S.headers.update({'User-Agent': 'Mozilla/5.0 (compatible; NomeacaoConcursos/1.0; leitura de editais publicos)', 'Accept-Language': 'pt-BR,pt;q=0.9'})
log, duvida, prova, ENC = [], [], [], []
EM_PROVA, APROVADAS, PADRAO = 1, {'Instituto Mais', 'FAPERP'}, {'Instituto Mais': 'SP', 'FAPERP': 'SP'}   # 1: o que vem das bancas de GERAIS só aparece no relatório, para conferência

sem = lambda s: unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower()
limpo = lambda s: re.sub(r'\s+', ' ', (s or '').replace('\x96', '–').replace('\x97', '—')).strip()


def pega(u, n=2):
    for i in range(n):
        try:
            r = S.get(u, timeout=40)
            r.raise_for_status()
            return r
        except Exception as e:
            erro = e
            time.sleep(2)
    raise erro


def pagina(u):
    r = pega(u)
    m = re.search(rb'charset=["\']?([\w-]+)', r.content[:3000])
    cod = (m.group(1).decode() if m else r.encoding or 'utf-8')
    t = r.content.decode(cod, 'replace')
    if t.count('\ufffd') > 3:
        t = r.content.decode('latin-1')
    d = BeautifulSoup(t, 'html.parser')
    for x in d(['script', 'style', 'noscript']):
        x.decompose()
    return d


def texto(d):
    return limpo(d.get_text(' '))


def iso(s):
    m = re.search(r'(\d{1,2})/(\d{1,2})/(\d{2,4})', s or '')
    if not m:
        return ''
    a = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
    try:
        return dt.date(a, int(m[2]), int(m[1])).isoformat()
    except ValueError:
        return ''


# ---------- município -> estado ----------
UFS = 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split()
NOMES = {'acre': 'AC', 'alagoas': 'AL', 'amapa': 'AP', 'amazonas': 'AM', 'bahia': 'BA', 'ceara': 'CE', 'distrito federal': 'DF', 'espirito santo': 'ES', 'goias': 'GO', 'maranhao': 'MA', 'mato grosso do sul': 'MS', 'mato grosso': 'MT', 'minas gerais': 'MG', 'paraiba': 'PB', 'parana': 'PR', 'pernambuco': 'PE', 'piaui': 'PI', 'rio de janeiro': 'RJ', 'rio grande do norte': 'RN', 'rio grande do sul': 'RS', 'rondonia': 'RO', 'roraima': 'RR', 'santa catarina': 'SC', 'sao paulo': 'SP', 'sergipe': 'SE', 'tocantins': 'TO', 'para': 'PA'}
CID = {}


def cidades():
    try:
        for m in pega('https://servicodados.ibge.gov.br/api/v1/localidades/municipios?view=nivelado', 5).json():
            CID.setdefault(sem(m['municipio-nome']), set()).add(m['UF-sigla'])
    except Exception as e:
        log.append(f'IBGE: {e}')


def estado(org, extra='', padrao=''):
    m = re.search(r'(?:[/(\-–]\s*)(' + '|'.join(UFS) + r')\b', org) or re.search(r'\b[A-ZÀ-Ú]{2,}[ _-](' + '|'.join(UFS) + r')\b', org)
    if m:
        return m[1]
    t = sem(org)
    m = re.search(r'(?:municipal|municipio|prefeitura|camara|cidade|estancia turistica)(?: municipal)?(?: d[eoa]s?)? ([a-z\' -]+)', t)
    if m:
        p = m[1].split()
        for n in range(min(6, len(p)), 0, -1):
            u = CID.get(' '.join(p[:n]))
            if u and len(u) == 1:
                return next(iter(u))
    m = re.search(r'\bdo para\b', t)
    if m:
        return 'PA'
    m = re.search(r'(?:estado|governo)(?: do estado)? d[eoa] (' + '|'.join(NOMES) + r')\b', t)
    if m:
        return NOMES[m[1]]
    for k, v in NOMES.items():
        if k != 'para' and re.search(r'\b' + k + r'\b', t):
            return v
    m = re.search(r'(?:universidade|instituto|fundacao)\b.*? d[eoa] ([a-z\' -]+)$', t)
    if m:
        p = m[1].split()
        for n in range(len(p)):
            u = CID.get(' '.join(p[n:]))
            if u and len(u) == 1:
                return next(iter(u))
    m = re.search(r'[/(\-–]\s*(' + '|'.join(UFS) + r')\b', extra)
    return m[1] if m else padrao


FED = re.compile(r'universidade federal|instituto federal|\bif[a-z]{1,4}\b|\buf[a-z]{1,4}\b|conselho (regional|federal|nacional)|\b(cre|co|cr|ca)[a-z]{1,4}[-/ ](\d|[a-z]{2}\b)|\btr[fte]\b ?-?\d|tribunal regional|receita federal|marinha|exercito|aeronautica|policia federal|rodoviaria federal|ministerio|agencia nacional|agencia brasileira|senado|camara dos deputados|\b(anpd|cgu|tcu|stf|stj|tst|agsus|ibge|inss|abin|ebserh|embrapa|petrobras|transpetro|caixa economica|banco do brasil|banco central|inb|mpu|dpu|agu)\b')
MUN = re.compile(r'municip|prefeitura|camara d|camara mun|vereadores|guarda civil|\bsaae\b|consorcio (public|intermun)|autarquia mun|previdencia d')
FORA = re.compile(r'residencia|estagi|vestibular|jovem aprendiz|menor aprendiz|mestrado|doutorado|pos-graduacao|conselho tutelar|escolha suplementar|exame de (suficiencia|aptidao)|heteroidentifica|notari|cartori|processo seletivo interno|ensino em computacao|\benac\b|colegio')
def salok(s):                                    # taxa de inscrição lida como salário não vai para o site
    v = re.sub(r'[^\d,]', '', str(s or '')).replace(',', '.')
    return '' if v and v.count('.') < 2 and float(v.strip('.') or 0) < 900 else s


SEL = re.compile(r'processo seletivo|selecao (publica )?simplificada|seletivo|temporari|professor(es)?( \w+){0,3} substitut')
SUP = re.compile(r'n[ií]vel superior|ensino superior|superior completo|curso superior|gradua[cç][aã]o (completa|em|de n)|diploma[^.]{0,40}(superior|gradua)|bacharel|licenciatura', re.I)


def esfera(org):
    t = sem(org)
    if MUN.search(t) and 'camara dos deputados' not in t:
        return 'mun'
    return 'fed' if FED.search(t) else 'est'


# ---------- leitura do edital ----------
CARGOS = [('Delegado de Polícia', r'delegad[oa] de pol[ií]cia'), ('Defensor Público', r'defensor(a)? p[úu]blic[oa]( substitut[oa])?\b(?! geral)'), ('Promotor de Justiça', r'promotor(a)? de justi[cç]a substitut'), ('Juiz Substituto', r'cargo de juiz'), ('Procurador', r'procurador(a)?( (jur[ií]dic|do munic|municipal|do estado|legislativ|aut[aá]rquic)\w*)?'), ('Advogado', r'advogad[oa]'), ('Investigador de Polícia', r'investigador(a)?( de pol[ií]cia)?'), ('Escrivão de Polícia', r'escriv[ãa][o]?( de pol[ií]cia)?'), ('Oficial Investigador', r'oficial investigador'), ('Perito', r'perit[oa]'), ('Policial Penal', r'policial penal'), ('Analista Judiciário', r'analista judici[aá]rio'), ('Auditor fiscal', r'(auditor(a)?[- ]fiscal|fiscal (de tributos|tribut[aá]ri[oa]|de rendas))'), ('Controlador interno', r'(controlador(a)?|auditor(a)?)( de controle)? intern[oa]'), ('Contador', r'contador(a)?'), ('Administrador', r'administrador(a)?'), ('Analista', r'analista'), ('Professor', r'professor(a)?|docente|pefm'), ('Pedagogo', r'pedagog[oa]'), ('Médico', r'm[ée]dic[oa]s?(?= *(?:[-–(/]|\d|cl[ií]nic|da fam|de fam|do trab|psiq|pedia|gineco|cardio|ortop|plant|esf|psf|generalista|especial|veterin|$))(?! *[-–(]? *(?:que|respons|emit|com |ou ))'), ('Enfermeiro', r'enfermeir[oa]'), ('Dentista', r'(cirurgi[ãa][o]?[- ])?dentista|odont[oó]log[oa]'), ('Farmacêutico', r'farmac[eê]utic[oa]'), ('Fisioterapeuta', r'fisioterapeuta'), ('Fonoaudiólogo', r'fonoaudi[oó]log[oa]'), ('Nutricionista', r'nutricionista'), ('Psicólogo', r'psic[oó]log[oa]'), ('Assistente social', r'assistente social'), ('Engenheiro', r'engenheir[oa]'), ('Arquiteto', r'arquitet[oa]'), ('Biólogo', r'bi[oó]log[oa]'), ('Veterinário', r'(m[ée]dic[oa][ -])?veterin[aá]ri[oa]'), ('Bibliotecário', r'bibliotec[aá]ri[oa]'), ('Jornalista', r'jornalista')]
JUR = {'Delegado de Polícia', 'Defensor Público', 'Promotor de Justiça', 'Juiz Substituto', 'Procurador', 'Advogado', 'Investigador de Polícia', 'Escrivão de Polícia', 'Oficial Investigador', 'Perito', 'Policial Penal', 'Analista Judiciário'}


def acha_cargos(linhas):
    """Só vale quando o nome do cargo abre uma linha de tabela (com vagas, salário ou carga horária por perto)."""
    vistos = {}
    for i, l in enumerate(linhas):
        l = re.sub(r'^[\s\d.\-–|:)•º°]+', '', l).strip()
        if not 3 < len(l) < 160:
            continue
        perto = l + ' ' + ' '.join(linhas[i + 1:i + 4])
        if not re.search(r'R\$|\bCR\b|\b\d{2,3} ?h|\b\d{1,3}\b.*\b\d{1,3}\b', perto):
            continue
        for nome, rx in CARGOS:
            if nome == 'Médico' and not re.search(r'R\$|\d{2} ?h|\bCR\b|medicina|crm', perto, re.I):
                continue
            if re.match(r'(?:cargo( de| \d+)?:? ?)?(' + rx + r')\b', l, re.I):
                vistos[nome] = vistos.get(nome, 0) + 1
                break
    return vistos


MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
DATA = re.compile(r'(\d{1,2})(?:[/.](\d{1,2})(?:[/.](20\d\d|\d\d)(?!\d))?|º? de (' + '|'.join(MES) + r')(?: de (20\d\d))?)', re.I)
ANCORA = re.compile(r'per[ií]odo (?:de|para|das?) (?:solicita[cç][ãa]o d[ea] )?inscri[cç](?:[ãa]o|[õo]es)|\binscri[cç](?:[ãa]o|[õo]es)\b[^.;]{0,170}?(?:ser[ãa]o|ser[áa]|estar[ãa]o|estar[áa]|ficar[ãa]o|poder[ãa]o|dever[ãa]o|dever[áa]|devem ser|deve ser|ocorrer[ãa]o|far-se-[ãa]o)[^.;]{0,60}?(?:realizada|efetuada|aberta|feita|recebida|solicitada|ocorrer|efetivada)?|per[ií]odo e hor[áa]rio[^:]{0,70}:', re.I)
SO_FIM = re.compile(r'(?:admitida a inscri[cç][ãa]o|inscri[cç][ãa]o (?:ser[áa] )?(?:admitida|realizada|efetuada)) exclusivamente (?:via|pela) internet.{0,150}?at[ée] ', re.I)
OUTRA = re.compile(r'isen[cç]|recurso|indefer|deferi|homolog|pagamento|pagar|boleto|cotas?\b|defici[êe]n|impugna|laudo|condi[cç][ãa]o especial|reserva|resultado|cancel|altera[cç]', re.I)


def periodo(t):
    """Prazo de inscrição. Só devolve quando o edital diz uma coisa só; na dúvida, devolve vazio."""
    t, achados = re.sub(r'\s+', ' ', t), []
    for m in ANCORA.finditer(t):
        antes = t[max(0, m.start() - 500):m.start()]
        if re.search(r'\bnovo $', antes) or t[m.start():m.start() + 18].lower().startswith(('período e hor', 'periodo e hor')) and 'inscri' not in antes.lower():
            continue
        w = t[m.end():m.end() + 260]
        ds = [d for d in DATA.finditer(w) if (d[2] and 1 <= int(d[2]) <= 12 or d[4]) and 1 <= int(d[1]) <= 31]
        if len(ds) < 2 or ds[1].start() - ds[0].end() > 90 or ds[0].start() > 190:
            continue
        if OUTRA.search(t[m.start():m.end()] + w[:ds[1].start()]) or not re.search(r'\ba\b|at[ée]|\be\b|às|[-–]|t[ée]rmino', w[ds[0].end():ds[1].start()], re.I):
            continue
        def mes(d):
            return int(d[2]) if d[2] else MES.index(d[4].lower()) + 1
        ano = ds[1][3] or ds[1][5]
        if not ano:
            continue
        ano = int(ano) + (2000 if int(ano) < 100 else 0)
        a0 = ds[0][3] or ds[0][5]
        a0 = int(a0) + (2000 if int(a0) < 100 else 0) if a0 else (ano if mes(ds[0]) <= mes(ds[1]) else ano - 1)
        try:
            a, b = dt.date(a0, mes(ds[0]), int(ds[0][1])), dt.date(ano, mes(ds[1]), int(ds[1][1]))
        except ValueError:
            continue
        if 3 <= (b - a).days < 150:
            achados.append((a.isoformat(), b.isoformat()))
    if not achados:                                  # editais que só dizem o último dia
        for m in SO_FIM.finditer(t):
            d = DATA.search(t[m.end():m.end() + 60])
            if d and (d[3] or d[5]):
                try:
                    achados.append(('', dt.date(int(d[3] or d[5]), int(d[2]) if d[2] else MES.index(d[4].lower()) + 1, int(d[1])).isoformat()))
                except ValueError:
                    pass
    fins = {b for _, b in achados}
    return achados[0] if len(fins) == 1 else ('', '')


def le_pdf(u, lidos):
    if u in lidos and lidos[u].get('v') == 5:
        return lidos[u]
    r = {'v': 5, 'em': HOJE}
    try:
        b = pega(u).content
        if b[:4] != b'%PDF':
            return {'erro': 'não é PDF'}
        P = PdfReader(io.BytesIO(b)).pages
        pg = [(p.extract_text() or '') for p in P[:70]]
        t = '\n'.join(pg)
        r['pag'] = len(P)
        if len(t) < 500:
            r['imagem'] = 1
        r['sup'] = int(bool(SUP.search(t)))
        r['cargos'] = acha_cargos(t.split('\n'))
        r['de'], r['ate'] = periodo(t)
    except Exception as e:
        return {'erro': str(e)[:120]}
    lidos[u] = r
    return r


def escolhe_pdf(links):
    """links: [(texto, url)] na ordem da página. Devolve o edital de abertura mais atual."""
    ok = [(limpo(a), u) for a, u in links if re.search(r'edital|abertura|regulamento', a, re.I) and not re.search(r'isen[cç]|impugna|gabarito|homolog|resultado|libras|convoca|local|deferi|errata|comunicado|recurso|cronograma|anexo|extrato', a, re.I)]
    alto = [x for x in ok if re.search(r'superior', x[0] + ' ' + x[1], re.I)]
    ok = alto or [x for x in ok if not re.search(r'(ensino|n[ií]vel|_|-) ?_?(m[ée]dio|fundamental|t[ée]cnico)', x[0] + ' ' + x[1], re.I)] or ok
    for rx in (r'abertura.*(consolid|atualiz|retificad)|(consolid|atualiz|retificad).*abertura|\(retificado', r'abertura', r'edital (de )?(regulamento|concurso|completo)|^edital$|edital n?.{0,4}0*1\b'):
        c = [x for x in ok if re.search(rx, x[0], re.I) and not re.match(r'(\S+ ){0,6}retifica[cç][ãa]o', x[0], re.I)]
        if c:
            return c[0][1]
    c = [x for x in ok if not re.search(r'retifica|altera', x[0], re.I)]
    return c[-1][1] if c else ''


# ---------- bancas ----------
def item(banca, pag, org, de='', ate='', links=(), corpo='', vagas='', uf='', cargos='', sal='', tipo=''):
    return dict(banca=banca, pag=pag, org=limpo(org), de=de, ate=ate, links=list(links), corpo=corpo, vagas=vagas, uf=uf, cargos=cargos, sal=sal, tipo=tipo)


def pdfs(d, base):
    out = []
    for a in d.select('a[href]'):
        h = urljoin(base, a['href'])
        q = {} if 'arquivo.php' in h else parse_qs(urlparse(h).query)
        for v in q.values():                       # leitores que levam o PDF no endereço
            if re.search(r'\.pdf', v[0], re.I):
                h = urljoin(base, unquote(v[0]))
        if re.search(r'\.pdf($|\?)', h, re.I) or re.search(r'/download/?$|arquivo\.php', h):
            tx, q2 = limpo(a.get_text(' ')), a.parent
            while q2 is not None and re.fullmatch(r'(?i)(download|baixar|abrir|ver)?', tx):
                tx, q2 = limpo(re.sub(r'(?i)\bdownload\b', '', q2.get_text(' '))), q2.parent
            out.append((tx[:200], h.replace('http://', 'https://')))
    return out


# As demais bancas deste sistema (Quadrix, Access, Objetiva, IGEDUC, Itame, Avança SP, Indepac, Consulpam, IBFC, IBAM...),
# a Vunesp, o AOCP, a Consulplan, a Cesgranrio, a Fundatec e a Idecan recusam robôs. O robô não insiste nem se disfarça: esses editais entram pela conferência manual
# ou pelo Diário Oficial da União.
SELECAO = {'Cotec': 'https://www.cotec.fadenor.com.br', 'FURB': 'https://concursos.furb.br', 'ICAP': 'https://concursos.icap-to.com.br', 'IBDO': 'https://concursos.ibdoprojetos.org.br', 'Facet': 'https://concursos.facetconcursos.com.br', 'Instituto DOM': 'https://institutodom.com'}


def selecao(banca, host):
    d = pagina(host + '/index/abertos/')
    L = {}
    for a in d.select('a[href]'):
        m = re.search(r'/(informacoes/\d+|concurso/\d+[\w-]*)', a['href'])
        if m:
            L[re.search(r'\d+', m[1])[0]] = host + '/' + m[1] + ('/' if m[1].startswith('inf') else '')
    for u in (host + '/index/7/',):                 # próximos
        try:
            for a in pagina(u).select('a[href]'):
                m = re.search(r'/informacoes/(\d+)', a['href'])
                if m:
                    L.setdefault(m[1], f'{host}/informacoes/{m[1]}/')
        except Exception:
            pass
    out = []
    for n, u in list(L.items())[:60]:
        out.append(ficha(banca, u))
        time.sleep(.3)
    return out


def ficha(banca, u):
    out = []
    if 1:
        p = pagina(u)
        t = texto(p)
        tit = limpo(' '.join(x.get_text(' ') for x in p.select('h1,h2')[:4]))
        tit = re.sub(r'^(/ )?Concursos( /)?', '', tit, flags=re.I).strip()
        h = [limpo(x.get_text(' ')) for x in p.select('h1,h2')]
        h = [x for x in h if re.search(r'/20\d\d', x) and (ORGAO.search(x) or FED.search(sem(x)))]
        if h:
            tit = h[0]
        elif not (ORGAO.search(tit) or FED.search(sem(tit))):
            c = [limpo(x.get_text(' ')) for x in p.select('h1,h2,h3,h4,h5,strong')]
            c = [x for x in c if ORGAO.search(x) and 8 < len(x) < 170 and not re.search(r'^inscri|edital completo|política', x, re.I)]
            q = NOMEORG.search(t[:2500])
            tit = c[0] if c else q[1] if q else tit
        if len(tit) < 8:
            m = re.search(r'(Concurso P[úu]blico|Processo Seletivo|Sele[cç][ãa]o P[úu]blica)[ :–-]*(.{5,110}?)(?: Edital| Inscri| Informa)', t)
            tit = m[2] if m else limpo(p.title.get_text() if p.title else '')
        m = re.search(r'Inscri[cç][õo]es:? (?:de )?(\d\d/\d\d/\d{4})(?: \d\d:\d\d)? a (\d\d/\d\d/\d{4})', t)
        v = re.search(r'(\d[\d.]*) (?:QUANTIDADE DE )?vagas?\b', t, re.I)
        out.append(item(banca, u, tit, iso(m[1]) if m else '', iso(m[2]) if m else '', pdfs(p, u), t[:6000], v[1].replace('.', '') if v and not re.fullmatch(r'20[23]\d', v[1]) else ''))
    return out[0]


GESTOR = {'Legalle': 'https://portal.editais.legalleconcursos.com.br', 'Império': 'https://portal.imperioconcursos.com.br', 'Versátil': 'https://portal.versatilsolucoesadm.com.br', 'CEPASF': 'https://portal.cepasf.com.br', 'CMM': 'https://portal.cmmconcursos.com.br', 'Fênix': 'https://portal.fenix.selecao.site', 'GL Consultoria': 'https://portal.glconsultoria.com.br', 'MB Gestão Pública': 'https://portal.mbgestaopublica.com.br', 'Progestap': 'https://portal.progestap.com.br', 'Prefeitura de São Félix do Araguaia': 'https://portal.saofelixdoaraguaia.selecao.site'}


def gestor(banca, host):
    out, vis = [], set()
    for st in ('abertos', 'futuros'):
        d = pagina(f'{host}/edital/index/{st}')
        for a in d.select('a[href*="/edital/ver/"]'):
            c = a
            while c is not None and 'PERÍODO DE INSCRI' not in c.get_text(' ').upper():
                c = c.parent
            t = limpo(c.get_text(' ')) if c is not None else ''
            if c is None or len({z['href'].rstrip('/') for z in c.select('a[href*="/edital/ver/"]')}) != 1:   # o período é de outro concurso
                continue
            if t.upper().count('PERÍODO DE INSCRI') != 1 or 'Inscrições Abertas' not in t and st == 'abertos':
                continue
            u = urljoin(host, a['href'])
            if u in vis:
                continue
            vis.add(u)
            m = re.search(r'De: (\d\d/\d\d/\d{4}).*?At[ée]: (\d\d/\d\d/\d{4})', t)
            if not m or iso(m[2]) < HOJE:
                continue
            p = pagina(u)
            tp = texto(p)
            o = re.search(r'\d{2,4} (.{5,110}?) INSCRI[ÇC][ÕO]ES DE', tp, re.I)
            org = o[1] if o else limpo((c.find(['h2', 'h3', 'h4', 'strong']) or c).get_text(' '))[:90]
            l = re.search(r'\d\d:\d\d ([^\d]{3,45}?) - ([A-Z]{2})\b', tp)
            out.append(item(banca, u, org, iso(m[1]), iso(m[2]), pdfs(p, u), t + ' ' + tp[:6000], uf=l[2] if l and l[2] in UFS else '', tipo='s' if re.search(r'processo seletivo', t, re.I) and not re.search(r'concurso p', t, re.I) else ''))
    return out


def fcc():
    out, B = [], 'https://www.concursosfcc.com.br/'
    vis = set()
    for pg in ('concursoInscricaoAberta.html', 'concursoNovo.html', 'concursoAndamento.html'):
        for a in pagina(B + pg).select('a[href*="concursos/"]'):
            m = re.search(r'concursos/([a-z]+\d+)/index', a['href'])
            if not m or m[1] in vis or pg == 'concursoAndamento.html' and not re.search(r'\d2[67]$', m[1]):
                continue
            vis.add(m[1])
            u = f'{B}concursos/{m[1]}/index.html'
            p = pagina(u)
            t = texto(p)
            i = t.find('para todos os candidatos')
            m2 = re.search(r'(\d\d/\d\d/\d{4}).{0,30}?(\d\d/\d\d/\d{4})', t[i:i + 160]) if i >= 0 else None
            pr = re.search(r'PRORROGADAS? at[ée].{0,30}?(\d\d/\d\d/\d{4})', t, re.I)
            de, ate = (iso(m2[1]), iso(m2[2])) if m2 else ('', '')
            if pr:
                ate = iso(pr[1])
            s = re.findall(r'R\$ ?([\d.]+,\d\d)', t)
            out.append(item('FCC', u, a.get_text(' '), de, ate, pdfs(p, u), t[:7000], sal=max(s, key=lambda x: float(x.replace('.', '').replace(',', '.'))) if s else ''))
    return out


def fgv():
    B, out = 'https://conhecimento.fgv.br', []
    L = []
    for a in pagina(B + '/concursos').select('a[href^="/concursos/"]'):
        if re.fullmatch(r'/concursos/[a-z0-9-]*2[67]', a['href']) or re.search(r'concurso p|processo sel', a.get_text(), re.I):
            if a['href'] not in L and not re.search(r'\D(2[0-5]|202[0-5])$', a['href']):
                L.append(a['href'])
    for h in L[:26]:
        p = pagina(B + h)
        t = texto(p.find('article') or p)
        links = pdfs(p, B + h)
        t0 = limpo((p.find('h1') or p.title).get_text(' '))
        org = re.sub(r'^(Concurso|Processo Seletivo)( Público)?( para)?( [oa]s?)?( provimento de vagas d[eoa])? ', '', t0)
        if re.search(r'gabarito|resultado definitivo de homologa', t, re.I):
            continue
        subs = {}                                    # concurso dividido em uma página por cargo (ex.: Banco Central, 12/2026)
        for z in (p.find('article') or p).select('a[href]') if not pdfs(p.find('article') or p, B + h) else []:
            u = urljoin(B + h, z['href']).split('#')[0].rstrip('/')
            if u.startswith(B + h + '/') and len(limpo(z.get_text(' '))) > 4:
                subs.setdefault(u, limpo(z.get_text(' ')))
        for u, cargo in list(subs.items())[:12]:
            q = pagina(u)
            k = pdfs(q.find('article') or q, u)
            ed = [x for x in k if re.match(r'\s*edital', x[0], re.I)]
            out.append(item('FGV', u, org, '', '', ed or k, texto(q.find('article') or q)[:3000], cargos=re.sub(r' d[oe]s? (?=[A-ZÀ-Ú]).*', '', cargo)))
        if subs:
            continue
        ed = [x for x in links if re.match(r'\s*edital', x[0], re.I)]
        out.append(item('FGV', B + h, org, '', '', ed or links, t[:3000]))
    return out


ROBOTIZADAS = {'CEPASF', 'CMM', 'Fênix', 'GL Consultoria', 'MB Gestão Pública', 'ICAP', 'Facet', 'Instituto DOM', 'FAPERP', 'Instituto Mais'}
# Bancas com página própria: (nome, lista, endereço de cada concurso)
GERAIS = [('FUNVAPI', 'https://funvapi.com.br/', r'/20(26|27)/\d\d/\d\d/'), ('FAPERP', 'https://portalfaperp.com.br/site/concursos/', r'/(concurso|processo|edital|informacoes)[^#]*\d'), ('Instituto Unicampo', 'https://institutounicampo.com.br/', r'/concurso/[^#]+'), ('MS Concursos', 'https://msconcursos.com.br/', r'/concurso/\d+/'), ('Instituto AOCP', 'https://www.institutoaocp.org.br/', r'/concursos/\d+'), ('Fadesp', 'https://portalfadesp.org.br/', r'concurso|seletivo'), ('Comperve', 'https://www.comperve.ufrn.br/', r'concurso|seletivo'), ('Funcern', 'https://funcern.br/concursos/', r'/concursos?/[^#]+'), ('Fepese', 'https://fepese.org.br/', r'fepese\.org\.br/?$|concurso|seletivo'), ('Fundep', 'https://www.gestaodeconcursos.com.br/', r'concurso'), ('IESES', 'https://www.ieses.org/', r'ieses\.org|concurso'), ('Instituto Mais', 'https://www.institutomais.org.br/', r'/Concursos?/'), ('RBO', 'https://www.rboconcursos.com.br/', r'concurso|informacoes')]
ORGAO = re.compile(r'prefeitura|munic[ií]pi|c[âa]mara|universidade|instituto federal|cons[óo]rcio|autarquia|companhia|conselho|tribunal|defensoria|minist[ée]rio|secretaria|pol[ií]cia|procuradoria|servi[cç]o (aut[ôo]nomo|municipal)|previd[êe]ncia|funda[cç][ãa]o (municipal|estadual)|hospital|departamento|\bsaae\b|\bsamae\b', re.I)
NOMEORG = re.compile(r'((?:Prefeitura|C[âa]mara|Munic[ií]pio|Cons[óo]rcio|Conselho Regional|Autarquia|Instituto de Previd[êe]ncia|Servi[cç]o Aut[ôo]nomo|Funda[cç][ãa]o Municipal)[^.;|]{4,90})', re.I)
ROB = {}


def permite(u):
    """Respeita o robots.txt de cada site."""
    from urllib.robotparser import RobotFileParser
    h = '{0.scheme}://{0.netloc}'.format(urlparse(u))
    if h not in ROB:
        rp = RobotFileParser()
        try:
            r = S.get(h + '/robots.txt', timeout=20)
            rp.parse(r.text.splitlines() if r.ok and '<html' not in r.text[:400].lower() else [])
        except Exception:
            rp.parse([])
        ROB[h] = rp
    return ROB[h].can_fetch('NomeacaoConcursos', u)


def geral(banca, lista, rx, lidos):
    if not permite(lista):
        log.append(f'{banca}: o site não autoriza robô')
        return []
    d, L = pagina(lista), {}
    for a in d.select('a[href]'):
        u = urljoin(lista, a['href']).split('#')[0]
        if u.startswith('http') and re.search(rx, u, re.I) and u.rstrip('/') != lista.rstrip('/') and not re.search(r'\.(pdf|jpe?g|png|zip|docx?)($|\?)|login|category|/tag/|/page/|facebook|instagram|whatsapp|youtube|linkedin|twitter', u, re.I):
            t = limpo(a.get_text(' '))
            L[u] = max(L.get(u, ''), t, key=len)
    out, n = [], 0
    for u, t0 in list(L.items())[:35]:
        try:
            if not permite(u):
                continue
            p = pagina(u)
        except Exception:
            continue
        n += 1
        t = texto(p)
        tit = [t0, limpo(p.title.get_text()) if p.title else ''] + [limpo(x.get_text(' ')) for x in p.select('h1,h2,h3')[:4]]
        org = next((x for x in tit if ORGAO.search(x) and 8 < len(x) < 170), '')
        m = NOMEORG.search(org)
        org = m[1] if m else org
        if not org:
            continue
        de, ate = periodo(t)
        if not ate:
            q = re.search(r'inscri[cç][õo]es?:?[^\d]{0,60}(\d\d/\d\d/\d{4})[^\d]{1,25}(?:\d\d[:h]\d\d[^\d]{0,20})?(\d\d/\d\d/\d{4})', t, re.I)
            if q and not OUTRA.search(q[0]):
                de, ate = iso(q[1]), iso(q[2])
        if ate and ate < (AGORA.date() - dt.timedelta(days=240)).isoformat():
            continue
        lk = pdfs(p, u)
        if not lk and not ate:
            continue
        out.append({**item(banca, u, org, de, ate, lk, t[:6000]), 'geral': 1})
        time.sleep(.4)
    log.append(f'{banca}: {len(L)} endereços, {n} lidos, {len(out)} aproveitados' + ('' if L else ' | a página mostrou: ' + texto(d)[:140]))
    return out


def diarios(lidos):
    """Diários oficiais dos municípios, pela API aberta do Querido Diário (Open Knowledge Brasil)."""
    API, feitos = 'https://api.queridodiario.org.br/gazettes', lidos.setdefault('_qd5', {})
    desde = AGORA.date() - dt.timedelta(days=45 if not feitos else 8)
    G = {}
    for q in ('"concurso público" + "período de inscrição" + edital', '"concurso público" + "período de inscrições" + edital', '"edital de concurso público" + inscrições + "nível superior"', '"edital de abertura" + "concurso público" + inscrições', '"abertura de concurso público" + inscrições'):
        for i in range(6):
            try:
                R = S.get(API, params=dict(querystring=q, published_since=desde.isoformat(), size=100, offset=i * 100, sort_by='descending_date', excerpt_size=200, number_of_excerpts=1), timeout=60)
                R.raise_for_status()
                L = R.json().get('gazettes', [])
            except Exception as e:
                log.append(f'Diários municipais: {str(e)[:120]}')
                break
            for g in L:
                G[g['url']] = g
            time.sleep(1.1)
            if len(L) < 100:
                break
    novos = [g for u, g in G.items() if u not in feitos]
    log.append(f'Diários municipais: {len(G)} edições com concurso, {len(novos)} para ler')
    ABRE = re.compile(r'edital[^\n]{0,90}concurso p[úu]blico|concurso p[úu]blico[^\n]{0,40}edital|edital (?:de|n)[^\n]{0,60}abertura', re.I)

    def le(g):
        try:
            t = S.get(g['txt_url'], timeout=90)
            t.raise_for_status()
            t = t.content.decode('utf-8', 'replace')
        except Exception:
            return g, []
        ach, fim = [], 0
        for m in ABRE.finditer(t):
            if m.start() < fim:
                continue
            seg = t[m.start():m.start() + 45000]
            ini = limpo(seg[:900])
            if not re.search(r'concurso p[úu]blico', ini, re.I) or not re.search(r'torna(?:m)? p[úu]blic|faz(?:em)? saber|realiza[cç][ãa]o d|estar[ãa]o abertas|abertura d', ini, re.I) or re.search(r'retifica|homologa|resultado|convoca|gabarito|classifica[cç][ãa]o final|prorrog|nomea|licita|preg[ãa]o|processo seletivo|extrato|deferi', ini[:420], re.I):
                continue
            de, ate = periodo(seg)
            if not ate or not SUP.search(seg):
                continue
            fim = m.start() + 30000
            cam = re.search(r'c[âa]mara municipal', ini[:600], re.I) and not re.search(r'prefeit', ini[:600], re.I)
            b = re.search(r'\b(' + BANCAS + '|' + BANCAS.upper() + r')\b', seg[:15000])
            bn = {'VUNESP': 'Vunesp', 'CEBRASPE': 'Cebraspe', 'FUNDAÇÃO CARLOS CHAGAS': 'FCC', 'FUNDAÇÃO GETULIO VARGAS': 'FGV'}.get(b[1].upper(), b[1]) if b else 'Ver no edital'
            c = acha_cargos(seg.split('\n'))
            nomes = [n for n, _ in CARGOS if n in c]
            ach.append(dict(org=('Câmara de ' if cam else 'Prefeitura de ') + g['territory_name'], uf=g['state_code'], de=de, ate=ate, banca=bn, cargos=nomes[0] + (', ' + ', '.join(n[0].lower() + n[1:] for n in nomes[1:4]) if len(nomes) > 1 else '') + (' e outros' if len(nomes) > 4 else '') if nomes else '', trecho=ini[:160], url=g['url'], data=g['date']))
        return g, ach
    with cf.ThreadPoolExecutor(6) as ex:
        for g, ach in ex.map(le, novos):
            feitos[g['url']] = dict(em=HOJE, a=ach)
    out, vis = [], set()
    for u, f in feitos.items():
        for a in f['a']:
            q = (a['org'], a['uf'], a['ate'])
            if a['ate'] < HOJE or q in vis:
                continue
            vis.add(q)
            out.append({**item(a['banca'], u, a['org'], a['de'], a['ate'], [], a['trecho'], uf=a['uf'], cargos=a['cargos']), 'ed': u, 'dou': 1, 'qd': 1, 'geral': 1})
    return out


NOTICIA = 'https://noticiasconcursos.com.br/calendario/'
IMPRENSA = re.compile(r'noticiasconcursos|facebook|instagram|whatsapp|wa\.me|twitter|//x\.com|youtube|linkedin|t\.me|telegram|google|threads|pinterest|planalto|gov\.br/(mec|gestao|anpd)|agenciabrasil|atlaspublico|cloudfront|apple\.com', re.I)


RECUSA = re.compile(r'quadrix|access|objetivas|igeduc|itame|avancasp|indepac|consulpam|ibfc|ibam|idcap|ibest|fundatec|idecan|vunesp|institutoaocp|consulplan|cesgranrio|abcp|aplicativa|ipell|inbraedem|institutoselecao|concursosjcm|selecon-mt|univali|vicentenelson|w2consultores|consesp|fafipa|universidadepatativa', re.I)


def pista(lidos):  # DESLIGADA em 27/12/2026: o site de notícias recusou o robô (403)
    """O calendário de notícias só avisa que o concurso existe. O que vai para o site é lido na página oficial."""
    M = lidos.setdefault('_pista2', {'dia': '', 'mat': {}, 'faltam': []})
    if M['dia'] == HOJE:
        return []
    if not permite(NOTICIA):
        log.append('Notícias Concursos: o site não autoriza')
        return []
    d, L = pagina(NOTICIA), {}
    for e in d.select('.c'):
        t, a = texto(e), e.find('a', href=True)
        m = re.search(r'[ÚU]ltimo dia: ?(\d\d/\d\d/\d{4})', t)
        if a and m and iso(m[1]) >= HOJE:
            b = re.search(r'Banca: (.{2,60}?)(?= (?:[A-Z]{2}\b)|$| ·)', t)
            L.setdefault(urljoin(NOTICIA, a['href']).split('?')[0], (limpo(a.get_text(' '))[:150], b[1] if b else '', iso(m[1])))
    log.append(f'Notícias Concursos: {len(L)} matérias com prazo aberto')
    if not L:
        return []
    of = {}
    for u, (tit, b, ate) in L.items():
        if u not in M['mat']:
            try:
                p = pagina(u)
            except Exception:
                continue
            c = p.find('article') or p
            M['mat'][u] = dict(em=HOJE, l=[[limpo(x.get_text(' '))[:80], x['href'].split('#')[0]] for x in c.select('a[href^="http"]') if not IMPRENSA.search(x['href'])][:12])
            time.sleep(1.5)
        for _, h in M['mat'][u]['l']:
            of.setdefault(re.sub(r'\?(_gl|utm_|fbclid|gclid).*$', '', h), (tit, b))
    out, falta = [], []
    for h, (tit, b) in of.items():
        host = urlparse(h).netloc.replace('www.', '')
        if urlparse(h).path.strip('/') in ('', 'concursos', 'site', 'index.php', 'concurso') or re.search(r'\.pdf$', h, re.I):
            falta.append(f'só a página inicial | {tit} | {h}')
            continue
        try:
            if RECUSA.search(host) or M.setdefault('recusa', {}).get(host, '') > (AGORA.date() - dt.timedelta(days=30)).isoformat() or not permite(h):
                raise PermissionError('robots')
            if re.search(r'/informacoes/\d+', h):
                x = ficha(host, h)
                x['banca'] = next((k for k, v in {**SELECAO, **GESTOR}.items() if urlparse(v).netloc.replace('www.', '') == host), b if b and ',' not in b else host)
                x['pista'] = 2
            else:
                p = pagina(h)
                t = texto(p)
                ts = [limpo(p.title.get_text()) if p.title else ''] + [limpo(z.get_text(' ')) for z in p.select('h1,h2,h3,h4')[:8]]
                q = next((z for z in ts if ORGAO.search(z) and 8 < len(z) < 170), '')
                m = NOMEORG.search(q)
                de, ate = periodo(t)
                if not ate:
                    k = re.search(r'inscri[cç][õo]es:?[^\d]{0,60}(\d\d/\d\d/\d{4})[^\d]{1,25}(?:\d\d[:h]\d\d[^\d]{0,20})?(\d\d/\d\d/\d{4})', t, re.I)
                    if k and not OUTRA.search(k[0]):
                        de, ate = iso(k[1]), iso(k[2])
                x = item(host, h, m[1] if m else q, de, ate, pdfs(p, h), t[:6000])
            out.append({**x, 'geral': 0 if x.get('pista') == 2 else 1, 'pista': 1})
        except Exception as e:
            if '403' in str(e):                       # recusou: não insiste por 30 dias
                M.setdefault('recusa', {})[host] = HOJE
            falta.append(f'{"a banca recusa robô" if "403" in str(e) or "robots" in str(e) else "página não abriu"} | {tit} | {h}')
        time.sleep(.6)
    M.update(dia=HOJE, faltam=sorted(set(falta)), mat={u: v for u, v in M['mat'].items() if u in L})
    log.append(f'Notícias Concursos: {len(of)} links oficiais, {len(out)} lidos, {len(M["faltam"])} sem leitura')
    return out


BANCAS = 'Cebraspe|FGV|Fundação Getulio Vargas|Fundação Carlos Chagas|Vunesp|Quadrix|AOCP|Avalia|Access|IBFC|IBADE|Idecan|Fundatec|Consulplan|Selecon|Cesgranrio|Consulpam|Legalle|Fundep|Cotec|Fadesp|Comperve|Funcern|Fepese|IESES|IDCAP|IGEDUC|UPENET|Verbena|Nosso Rumo|Cetrede|CEV/UECE'


def dou(lidos):
    """Diário Oficial da União, seção 3: editais de abertura no dia em que saem."""
    B, feitos, out = 'https://www.in.gov.br', lidos.setdefault('_dou', {}), []
    dias = [AGORA.date() - dt.timedelta(days=i) for i in range(35 if not feitos else 6)]
    dias = [d for d in dias if d.weekday() < 5]
    cand = []
    for d in dias:
        try:
            h = pega(f'{B}/leiturajornal?data={d:%d-%m-%Y}&secao=do3').text
        except Exception as e:
            log.append(f'DOU {d}: {str(e)[:80]}')
            continue
        for m in re.findall(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>', h, re.S):
            if 'jsonArray' not in m:
                continue
            for x in json.loads(m).get('jsonArray', []):
                t = limpo(re.sub(r'<[^>]+>', ' ', f"{x.get('title', '')} {x.get('content', '')}"))
                if 'edital' in sem(x.get('artType', '') + x.get('title', '')) and re.search(r'concurso p[úu]blico|abertura', t, re.I) and not re.search(r'retifica|homolog|resultado|convoca|gabarito|prorrog|licita|preg[ãa]o|nomea|classifica|citação|intima|aditivo|extrato', t[:260], re.I):
                    if x['urlTitle'] not in feitos:
                        cand.append((x['urlTitle'], x.get('hierarchyStr', '')))
    log.append(f'DOU: {len(dias)} dias, {len(cand)} editais abertos para leitura')

    def le(c):
        u = f'{B}/web/dou/-/{c[0]}'
        try:
            p = pagina(u)
        except Exception:
            return None
        e = p.select_one('.texto-dou') or p
        t = limpo(e.get_text(' '))
        feitos[c[0]] = HOJE
        ini = t[:1500]
        if not re.search(r'concurso p[úu]blico', ini, re.I) or not re.search(r'abertura|torna p[úu]blic[ao]|realiza[cç][ãa]o', ini, re.I) or re.search(r'retifica|homolog|resultado|convoca|prorrog|reabert', t[:350], re.I):
            return None
        de, ate = periodo(t)
        if re.search(r'aproveitamento|complementar ao edital|chamada p[úu]blica', t[:420], re.I) or not SUP.search(t):
            return None
        if not ate:
            duvida.append(f"{c[1][:90]} | prazo não ficou claro | {u}")
            return None
        if ate < HOJE:
            return None
        hp = [x.strip() for x in c[1].split('/') if x.strip()]
        org = next((x for x in hp if re.search(r'universidade|instituto federal|conselho|prefeitura|c[âa]mara m|tribunal|defensoria|centro federal|col[ée]gio|funda[cç][ãa]o|minist[ée]rio p[úu]blico|empresa|companhia|ag[êe]ncia', x, re.I) and not x.lower().startswith('entidades')), hp[1] if len(hp) > 1 else (hp[0] if hp else ''))
        b = re.search(r'\b(' + BANCAS + '|' + BANCAS.upper() + r')\b', t)
        s2 = [float(x.replace('.', '').replace(',', '.')) for x in re.findall(r'R\$ ?(\d{1,2}\.\d{3},\d\d)', t)]
        k = acha_cargos(re.split(r'(?<=[.;:]) | (?=[A-ZÀ-Ú][a-zà-ú]+ )', t)[:4000])
        x = item({'fundação getulio vargas': 'FGV', 'fundação carlos chagas': 'FCC', 'fgv': 'FGV', 'aocp': 'Instituto AOCP', 'access': 'Instituto Access', 'avalia': 'Instituto Avalia', 'vunesp': 'Vunesp', 'quadrix': 'Quadrix', 'cebraspe': 'Cebraspe', 'ibfc': 'IBFC'}.get(b[1].lower(), b[1]) if b else 'Própria', u, org, de, ate, [], t[:3000], uf=estado(org, '', 'BR'), tipo='')
        x['ed'], x['dou'] = u, 1
        x['cargos'] = 'Professor' if re.search(r'magist[ée]rio superior|cargo de professor|professor (adjunto|assistente|titular|efetivo|do magist)|\bEBTT\b', t, re.I) else ''
        return x
    with cf.ThreadPoolExecutor(8) as ex:
        out = [x for x in ex.map(le, cand) if x]
    return out


def igual(a, b):
    """O mesmo concurso achado na banca e no Diário Oficial."""
    diario = 'in.gov.br' in a.get('pag', '') and 'in.gov.br' in b.get('pag', '')
    g = {'universidade', 'federal', 'instituto', 'conselho', 'regional', 'estado', 'prefeitura', 'municipal', 'camara', 'fundacao', 'tribunal', 'secretaria', 'professor', 'nacional', 'ciencia', 'educacao', 'tecnologia', 'brasil', 'santa', 'santo', 'grande', 'norte', 'oeste', 'leste'}
    w = lambda x: {p for p in re.findall(r'[a-z]{4,}', sem(x['org'])) if p not in g}
    mesmo = a['uf'] == b['uf'] or 'BR' in (a['uf'], b['uf'])
    if diario:
        return bool(w(a) & w(b)) and a['ate'] == b['ate']
    return mesmo and a['esf'] == b['esf'] and (bool(w(a) & w(b)) or a['ate'] == b['ate'] and a['esf'] == b['esf'] == 'fed')


def navegador(fontes):
    """Bancas que montam a página com JavaScript."""
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(locale='pt-BR', viewport={'width': 1300, 'height': 900})
        g.set_default_timeout(40000)
        def abre(u, esp=2500):
            g.goto(u, wait_until='domcontentloaded')
            try:
                g.wait_for_load_state('networkidle', timeout=15000)
            except Exception:
                pass
            g.wait_for_timeout(esp)
        LK = "()=>[...document.querySelectorAll('a[href]')].map(a=>[a.innerText.replace(/\\s+/g,' ').trim(),a.href])"
        for f in fontes:
            try:
                abre(f['lista'])
                t = g.evaluate('()=>document.body.innerText')
                L = []
                if f['banca'] == 'Cebraspe':
                    nov = t.split('Em Andamento')[0] if not f.get('anda') else t
                    for a, h in g.evaluate(LK):
                        m = re.search(r'/concursos/([A-Za-z]+(?:_[A-Za-z0-9]+)+)$', h)
                        if f.get('anda'):
                            if m and re.search(r'_2[67](_|$)', m[1]) and h not in L:
                                L.append(h)
                            continue
                        if m and re.sub('_', ' ', m[1]).upper().split(' ')[0] in nov.upper() and h not in L:
                            L.append(h)
                    L = L[:nov.count('MAIS INFORMAÇÕES')] if not f.get('anda') else L
                elif f['banca'] == 'Vunesp':
                    c = g.evaluate("()=>[...document.querySelectorAll('article')].map(a=>[a.innerText.replace(/\\s+/g,' '),(a.querySelector('a')||{}).href||''])")
                    for t1, h in c:
                        m = re.search(r'INSCRI[ÇC][ÕO]ES: (\d\d)/(\d\d) (\d\d)/(\d\d)', t1)
                        if not m or 'SUPERIOR' not in t1.upper():
                            continue
                        fim = dt.date(AGORA.year, int(m[4]), int(m[3]))
                        if (AGORA.date() - fim).days > 60:
                            fim = fim.replace(year=fim.year + 1)
                        ini = dt.date(fim.year, int(m[2]), int(m[1]))
                        if ini > fim:
                            ini = ini.replace(year=ini.year - 1)
                        o = re.search(r'CONCURSO (.+?) ([A-Z]{2}) (?:CONCURSO|EDITAL|PROCESSO|SELE)', t1)
                        s = re.findall(r'R\$ ?([\d.]+,\d\d)', t1.split('Vagas')[0])
                        v = re.search(r'Vagas ([\d.]+)', t1)
                        L.append((h, o[1].title() if o else t1[:60], o[2] if o else 'SP', ini.isoformat(), fim.isoformat(), s[-1] if s else '', v[1].replace('.', '') if v else ''))
                else:
                    if f.get('corta'):
                        a, z = f['corta']
                    for a, h in g.evaluate(LK):
                        if re.search(f['rx'], h) and h not in L:
                            L.append(h)
                    if f.get('corta'):
                        n = max(1, len(re.findall('Mais Informações', (t.split(a)[-1] if a else t).split(z)[0])))
                        L = L[:n]
                for x in L[:80 if f.get('anda') else 40]:
                    h = x[0] if isinstance(x, tuple) else x
                    abre(h, 1800)
                    t2 = limpo(g.evaluate('()=>(document.querySelector("main")||document.body).innerText'))
                    lk = [(a, u) for a, u in g.evaluate(LK) if re.search(r'\.pdf($|\?)', u, re.I)]
                    if isinstance(x, tuple):
                        out.append(item('Vunesp', h, x[1], x[3], x[4], lk, 'nível superior ' + t2[:4000], x[6], x[2], sal=x[5]))
                        continue
                    if f['banca'] == 'Cebraspe':
                        m = re.search(r'PERÍODO DE INSCRIÇÕES De (\d\d/\d\d/\d{4}) até (\d\d/\d\d/\d{4})', t2)
                        if not m:
                            continue
                        v = re.search(r'VAGAS ([\d.]+)', t2)
                        s = re.search(r'ATÉ R\$ ([\d.]+,\d\d)', t2)
                        c = re.search(r'CARGOS (.{5,200}?) (?:EDITAIS|ACESSO)', t2)
                        out.append(item('Cebraspe', h, g.evaluate("()=>(document.querySelector('h1,h2,.titulo')||{}).innerText||''") or h.split('/')[-1].replace('_', ' '), iso(m[1]), iso(m[2]), lk, t2[:4000], v[1].replace('.', '') if v else '', sal=s[1] if s else ''))
                    else:
                        i = t2.find('Atendimento ao Candidato')
                        q = re.search(r'(?:at[ée]|→)[^\d]{0,30}(?:\d\dh\d\d[^\d]{0,20})?(\d\d/\d\d/\d{4})', t2)
                        a1 = re.search(r'Período de Inscrição: (\d\d/\d\d/\d{4}).{0,30}?→ (\d\d/\d\d/\d{4})', t2)
                        org = g.evaluate("()=>{const e=[...document.querySelectorAll('h1,h2,h3')].map(x=>x.innerText.trim()).filter(x=>x.length>7);return e[0]||''}")
                        out.append(item(f['banca'], h, org or t2[i + 24:i + 110], iso(a1[1]) if a1 else '', iso(a1[2]) if a1 else (iso(q[1]) if q and f['banca'] != 'Consulplan' else ''), lk, t2[:5000]))
                log.append(f"{f['banca']}: {len(L)} páginas" + ('' if L else ' | a página mostrou: ' + limpo(t)[:160]))
            except Exception as e:
                log.append(f"{f['banca']}: FALHOU {str(e)[:140]}")
                f['falhou'] = 1
        b.close()
    return out


# ---------- junta tudo ----------
def chave(x):
    return re.sub(r'^https?://(www\.)?', '', x.get('pag', '')).rstrip('/').lower()


def ident(org, uf, banca, vistos):
    b = re.sub(r'[^a-z0-9]+', '-', sem(f'{uf} {org}')).strip('-')[:70]
    n, i = b, 2
    while n in vistos:
        n, i = f'{b}-{i}', i + 1
    vistos.add(n)
    return n


PEQ = {'de', 'da', 'do', 'das', 'dos', 'e', 'em', 'para', 'a', 'o', 'no', 'na'}


NOMES_FIXOS = {'FURB - PSPS': 'FURB (Universidade Regional de Blumenau)', 'Tribunal Regional do Trabalho da': None}


def nome(o):
    for k, v in NOMES_FIXOS.items():
        if v and o.startswith(k):
            return v
    o = re.sub(r'(?i)^\s*(concurso p[úu]blico|processo seletivo( simplificado)?|sele[cç][ãa]o p[úu]blica( simplificada)?|processo de sele[cç][ãa]o)\b[\s:–\-]*(edital)?[\sn.ºo°]*[\d/.\-]*\s*[-–]?\s*', '', limpo(o))
    o = re.sub(r'(?i)\s*[-–]?\s*(concurso p[úu]blico|processo seletivo|concurso e processo|edital n|sele[cç][ãa]o p[úu]blica|destinad|para o provimento).*$', '', o)
    o = re.sub(r'(?i)^(e )?\d{1,3}(/\d{4})?( e \d+/\d{4})? ', '', o)
    o = re.sub(r'(?i)^(prfeitura|perfeitura|prefeitura)\b', 'Prefeitura', re.sub(r'\bUscs\b', 'USCS', o))
    o = re.sub(r'\bd([EAO]S?)\b', lambda m: 'd' + m[1].lower(), re.sub(r'(?i)\bmuncicipal\b', 'Municipal', o))
    o = re.sub(r'(?i)\s*-?\s*\bcnpj\b.*$|(?<!\bdo)(?<!\bda)(?<!\bno)(?<!\bpelo)\s+estado de s[ãa]o paulo\b.*$|\s*[-–]\s*(prefeitura|c[âa]mara)( municipal)?\s*$|\s*[–-]\s*faperp\s*$', '', o)
    o = re.sub(r'(?i)\s*[/–-]\s*(rn|pb|pi|ce|sp|mg|pr)\b(?=$|\s*[-–]\s| edital).*$', '', o) if re.match(r'(?i)(prefeitura|c[âa]mara)', o) else o
    o = ' '.join((w.lower() if w.lower() in PEQ else w.capitalize()) if len(w) > 1 and w.isupper() and re.match(r'(?i)(prefeitura|c[âa]mara|munic|saae|samae)', o) and w not in ('SAAE', 'SAMAE') and w not in UFS else w for w in o.split())
    o = re.sub(r'(?i)prefeitura (municipal|do munic[ií]pio) d', 'Prefeitura d', o)
    o = re.sub(r'\s+(MG|SP|SC|PR|RS|RJ|ES|GO|TO|MT|MS|BA|PE|PB|RN|CE|MA|PI)$', '', o) if re.match(r'(?i)(prefeitura|c[âa]mara|saae)', o) else o
    o = re.sub(r'(?i)^(munic[ií]pio) d', 'Prefeitura d', o)
    o = re.sub(r'(?i)c[âa]mara municipal d', 'Câmara d', o)
    m = re.match(r'^([A-ZÀ-Ú\' ]+)/([A-Z]{2}) ?- ?Munic[ií]pio', o)
    if m:
        o = 'Prefeitura de ' + m[1].title() + '/' + m[2]
    o = re.sub(r'\s*[/(\-–]\s*(' + '|'.join(UFS) + r')\)?\s*(-?\s*\d{4})?\s*$', '', o).strip(' -–/')
    o = re.sub(r'\s*\([^)]*$', '', o)
    if len(o) > 12 and sum(c.isupper() for c in o) > .6 * sum(c.isalpha() for c in o):
        o = ' '.join(w.lower() if w.lower() in PEQ else w.capitalize() for w in o.split())
    return o[:110]


SIGLAS = {'PC': 'Polícia Civil', 'PM': 'Polícia Militar', 'DPE': 'Defensoria Pública', 'SEAP': 'Administração Penitenciária', 'SES': 'Secretaria de Saúde', 'PGE': 'Procuradoria-Geral do Estado', 'TCE': 'Tribunal de Contas', 'TJ': 'Tribunal de Justiça', 'MP': 'Ministério Público', 'SEDUC': 'Secretaria de Educação', 'SEFAZ': 'Secretaria da Fazenda', 'CBM': 'Corpo de Bombeiros', 'PGM': 'Procuradoria Municipal'}
PREP = {'AC': 'do Acre', 'AL': 'de Alagoas', 'AP': 'do Amapá', 'AM': 'do Amazonas', 'BA': 'da Bahia', 'CE': 'do Ceará', 'DF': 'do Distrito Federal', 'ES': 'do Espírito Santo', 'GO': 'de Goiás', 'MA': 'do Maranhão', 'MT': 'de Mato Grosso', 'MS': 'de Mato Grosso do Sul', 'MG': 'de Minas Gerais', 'PA': 'do Pará', 'PB': 'da Paraíba', 'PR': 'do Paraná', 'PE': 'de Pernambuco', 'PI': 'do Piauí', 'RJ': 'do Rio de Janeiro', 'RN': 'do Rio Grande do Norte', 'RS': 'do Rio Grande do Sul', 'RO': 'de Rondônia', 'RR': 'de Roraima', 'SC': 'de Santa Catarina', 'SP': 'de São Paulo', 'SE': 'de Sergipe', 'TO': 'do Tocantins'}


def cebraspe_nome(o):
    m = re.match(r'^([A-Z]+) ([A-Z]{2}) \d\d ?(.*)$', limpo(o).upper().replace('_', ' '))
    if m and m[1] in SIGLAS and m[2] in PREP:
        return f'{SIGLAS[m[1]]} {PREP[m[2]]}', m[2], m[3].capitalize()
    m = re.match(r'^(.+?) \d\d ?(.*)$', limpo(o))
    return (m[1], '', m[2].capitalize()) if m else (o, '', '')


def corrige(L):  # correções do relatório de 30/12
    """Correções conferidas à mão no documento oficial (robo/correcoes.json): valem por cima da leitura do robô.
    fora: não entra; entra: acrescenta; muda: troca os campos (com "se", só enquanto o valor antigo ainda estiver lá)."""
    f = RAIZ / 'robo' / 'correcoes.json'
    for c in json.loads(f.read_text()) if f.exists() else []:
        k = chave(c)
        if c.get('fora'):
            L = [x for x in L if chave(x) != k]
        if c.get('entra') and c['entra']['ate'] >= HOJE and not any(chave(x) == k for x in L):
            L.append(dict(c['entra']))
        for x in L:
            if chave(x) != k or not c.get('muda'):
                continue
            m, se = dict(c['muda']), c.get('se') or {}
            if any(x.get(a) != v for a, v in se.items()) and any(x.get(a) != m[a] for a in se):
                for a in list(se) + ['hora', 'pg', 'prova', 'prova_m']:          # saiu prazo novo depois da correção: fica o novo
                    m.pop(a, 0)
                    a in ('hora', 'pg', 'prova', 'prova_m') and x.pop(a, 0)
            x.update(m)
            if x.get('pg', '9') < x['ate']:
                x.pop('pg')
    return [x for x in L if x.get('ate', '') >= HOJE]


def main():
    velho = json.loads(SAIDA.read_text())
    lidos = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    velho['itens'] = [x for x in velho['itens'] if not re.fullmatch(r'E CURSOS|PÚBLICOS', x['org']) and not (x['banca'] == 'MB Gestão Pública' and not x['pag'].endswith('/120'))]
    tem = {chave(x) for x in velho['itens']}
    man = RAIZ / 'robo' / 'manual.json'                # conferidos à mão, de bancas que não aceitam robô
    for x in json.loads(man.read_text()) if man.exists() else []:
        for y in velho['itens']:                       # correção feita à mão também vale para o que já está no site
            if y.get('man') and chave(y) == chave(x):
                y.update({k: v for k, v in x.items() if k != 'desde'})
        if chave(x) not in tem and x.get('ate', '') >= HOJE:
            velho['itens'].append({**x, 'desde': x.get('desde') or HOJE})
    for x in velho['itens']:
        x['org'] = nome(x['org']) if re.match(r'(?i)(pr?e?feitura|c[âa]mara)', x['org']) and (re.search(r'(?i:muncicipal|^prfeitura)| dE | - Prefeitura|[A-ZÀ-Ú]{6,}', x['org']) or x['org'].endswith((' Mg', '/sp'))) else x['org']
        x['org'], x['banca'] = x['org'].replace('– Uscs', '– USCS'), {'VUNESP': 'Vunesp'}.get(x['banca'], x['banca'])
        if x['banca'] in ROBOTIZADAS or 'queridodiario' in x['pag']:   # nunca conferidos à mão: cargos e vagas vêm da leitura de hoje
            x.pop('cargos', 0), x.pop('vagas', 0), x.pop('jur', 0)
    antes = {chave(x): x for x in velho['itens']}
    cidades()
    brutos, ok = [], set()
    T = [(b, lambda b=b, h=h: selecao(b, h)) for b, h in SELECAO.items()] + [(b, lambda b=b, h=h: gestor(b, h)) for b, h in GESTOR.items()] + [('FCC', fcc), ('FGV', fgv), ('Diário Oficial da União', lambda: dou(lidos)), ('Diários municipais', lambda: diarios(lidos))] + [('página ' + b, lambda b=b, l=l, x=x: geral(b, l, x, lidos)) for b, l, x in GERAIS]
    with cf.ThreadPoolExecutor(12) as ex:
        fs = {ex.submit(f): b for b, f in T}
        for f in cf.as_completed(fs):
            b = fs[f]
            try:
                r = f.result()
                brutos += r
                ok.add(b)
                log.append(f'{b}: {len(r)}')
            except Exception as e:
                log.append(f'{b}: FALHOU {str(e)[:140]}')
    try:
        N = [dict(banca='Cebraspe', lista='https://www.cebraspe.org.br/concursos/'), dict(banca='Cebraspe', lista='https://www.cebraspe.org.br/concursos/em-andamento', anda=1), dict(banca='Instituto Avalia', lista='https://www.avalia.org.br/concursos/status/inscricoes-abertas', rx=r'/concursos/\d+$'), dict(banca='Instituto Avalia', lista='https://www.avalia.org.br/concursos/status/novos', rx=r'/concursos/\d+$')]
        brutos += navegador(N)
    except Exception as e:
        log.append(f'Navegador: FALHOU {str(e)[:200]}')

    novos, susp, fora, vistos = [], [], [], set()
    U = {}
    for x in brutos:
        x['ed'] = x.get('ed') or escolhe_pdf(x['links'])
        if x['ed'] and not x.get('dou'):
            U[x['ed']] = None
    with cf.ThreadPoolExecutor(6) as ex:
        for u, r in zip(U, ex.map(lambda u: le_pdf(u, lidos), list(U))):
            U[u] = r
    cont = {}
    for x in brutos:
        if not x.get('dou') and x['ate']:
            cont.setdefault((x['banca'], x['de'], x['ate']), []).append(x)
    for (b, _, fim), L in cont.items():              # muitos concursos da mesma banca com o mesmo prazo: leitura suspeita
        if len(L) > 12:
            log.append(f'{b}: {len(L)} com o mesmo prazo ({fim}); leitura descartada')
            ruins = {id(x) for x in L}
            brutos = [x for x in brutos if id(x) not in ruins]
    brutos.sort(key=lambda x: x.get('dou', 0))
    for x in brutos:
        k, a = chave(x), antes.get(chave(x))
        vistos.add(k)
        org, uf, cg = x['org'], x['uf'], x['cargos']
        if x['banca'] == 'Cebraspe':
            org, uf, cg = cebraspe_nome(org.replace('_', ' '))
            org = {'AGSUS': 'AgSUS'}.get(org, org)
            uf = uf or estado(org) or ('BR' if FED.search(sem(org)) else '')
        uf = uf or (a or {}).get('uf', '')              # já conferido antes: o estado não muda
        r = U.get(x['ed']) or {}
        if r.get('erro'):
            x['ed'] = ''
        uf = uf or estado(org, x['corpo'][:900]) or PADRAO.get(x['banca'], '')
        de, ate = x['de'] or r.get('de', ''), x['ate'] or r.get('ate', '')
        if a and not x['ate']:                       # prazo já conferido só muda se saiu outro edital com prazo maior
            if ate and ate != a['ate'] and not (x['ed'] and x['ed'] != a.get('ed') and ate > a['ate']):
                duvida.append(f"{a['org']} | no site: {a['ate']}, lido agora: {ate} | {x['pag']}")
                ate = a['ate']
            de, ate = a.get('de') or de, ate or a['ate']
        if a and not x['ed'] and a.get('ed') and not r.get('erro'):
            x['ed'] = a['ed']
        esf = esfera(org)
        uf = uf or ('BR' if esf == 'fed' else '')
        limp = nome(org)
        tudo = sem(x['org'] + ' ' + x['corpo'][:700])
        parou = any(re.search(r'suspens', l[0], re.I) for l in x['links'][:6]) or re.search(r'inscri[cç][õo]es (temporari\w+ )?sus?pen|comunicado ?-? ?suspens[ãa]o do concurso|concurso suspenso', x['corpo'], re.I)
        if parou:
            susp.append(dict(uf=uf, org=limp, banca=x['banca'], pag=x['pag'], obs='Suspenso, segundo a banca'))
            continue
        why = 'nome do órgão não ficou claro' if not a and not x.get('dou') and not (ORGAO.search(limp) or FED.search(sem(limp)) or MUN.search(sem(limp)) or x['banca'] in ('Cebraspe', 'FCC', 'FGV', 'FURB', 'Instituto Avalia')) else 'fora do escopo' if FORA.search(sem(x['org'])) else 'sem prazo' if not ate else 'encerrado' if ate < HOJE else 'sem estado' if not uf else 'sem nível superior confirmado' if not (a or x.get('dou') or r.get('sup') or SUP.search(x['corpo'])) else ''
        if why == 'encerrado' and uf and ate and not FORA.search(sem(x['org'])) and (a or x.get('dou') or r.get('sup') or SUP.search(x['corpo'])):
            c = [n for n, _ in CARGOS if n in (r.get('cargos') or {})]
            cz = (a or {}).get('cargos') or (cg if len(cg) > 4 else '') or ', '.join(c[:1] + [n[0].lower() + n[1:] for n in c[1:4]]) + (' e outros' if len(c) > 4 else '')
            ENC.append(dict(esf=esf, uf=uf, org=(a or {}).get('org') or limp, cargos=cz, vagas=x['vagas'], sal=salok(x['sal']), de=de, ate=ate, banca=x['banca'], pag=x['pag'], ed=x['ed'], tipo='s' if x['tipo'] or SEL.search(sem(x['org'] + ' ' + x['corpo'][:260])) and 'concurso publico' not in sem(x['org']) else 'c', jur=1 if JUR & set(c) or re.search(r'defensor|polici|procurador|delegad|juiz|advogad|promotor', sem(cz + ' ' + limp)) else 0))
        if why:
            (duvida if why in ('sem prazo', 'sem estado', 'nome do órgão não ficou claro') else fora).append(f"{x['banca']} | {limp or x['org'][:60]} | {why} | {x['pag']}")
            continue
        c = r.get('cargos') or {}
        lista = [n for n, _ in CARGOS if n in c]
        if len(cg) < 5:
            cg = ''
        if not cg and lista:
            cg = lista[0] + (', ' + ', '.join(n[0].lower() + n[1:] for n in lista[1:4]) if len(lista) > 1 else '') + (' e outros' if len(lista) > 4 else '')
        lug = lambda z: re.sub(r'^(prefeitura|camara|municipio)( municipal)? d[eoa]s? |\(.*', '', sem(z)).strip()
        if x.get('qd') and any(y['uf'] == uf and lug(y['org']) == lug(limp) and (y['ate'] == ate or y['org'] == limp) for y in novos + list(antes.values()) if chave(y) != k):
            continue
        if x.get('dou') and not x.get('qd') and any(igual(dict(esf=esf, uf=uf, org=limp, de=de, ate=ate, pag=x['pag']), y) for y in novos + list(antes.values()) if chave(y) != k):
            continue
        n = dict(esf=esf, uf=uf, org=limp, cargos=cg, vagas=x['vagas'], sal=x['sal'], de=de, ate=ate, banca=x['banca'], pag=x['pag'], ed=x['ed'], tipo=x['tipo'] or 's' if x['tipo'] or SEL.search(sem(x['org'] + ' ' + x['corpo'][:260])) and 'concurso publico' not in sem(x['org']) else 'c')
        if a:                                       # já conferido antes: mantém nome e cargos, atualiza prazo e edital
            n = {**n, **{q: a[q] for q in ('esf', 'uf', 'org', 'cargos', 'sal', 'vagas', 'tipo', 'cr', 'jur') if a.get(q)}}
            n['desde'] = a.get('desde', '')
        else:
            n['desde'] = HOJE
        if not n.get('jur') and (JUR & set(lista) or re.search(r'defensor|polici|procurador|delegad|juiz|advogad', sem(n['cargos'] + ' ' + n['org']))):
            n['jur'] = 1
        if EM_PROVA and x.get('geral') and not x.get('qd') and any(y['uf'] == uf and sem(y['org']) == sem(limp) and y['ate'] == ate for y in list(antes.values()) + novos) and not a:
            continue
        if EM_PROVA and x.get('geral') and not x.get('qd') and x['banca'] not in APROVADAS and not a:
            prova.append(f"{uf} {esf} | {limp} | {cg} | {x['banca']} | {de} a {ate} | {x['pag']} | {x['ed'] or 'SEM PDF'}")
            continue
        novos.append({q: v for q, v in n.items() if v not in ('', 0, None)})
    for a in velho['itens']:                        # o que nenhuma banca devolveu hoje fica até vencer
        if chave(a) not in vistos and a.get('ate', '') >= HOJE:
            novos.append(a)
    unicos = {}
    for x in novos:
        q = (x['uf'], re.sub(r'[^a-z0-9]', '', sem(x['org'])), x['ate'], x.get('tipo', 'c'), '' if x['esf'] == 'mun' else sem(x.get('cargos', ''))[:14])
        y = unicos.get(q)
        if y and not (x.get('man') and y.get('man')) and (chave(x) == chave(y) and x['org'] == y['org'] or x['banca'] != y['banca'] or not (x.get('ed') and y.get('ed'))):
            m, o = (x, y) if x.get('ed') and not y.get('ed') else (y, x)
            unicos[q] = {**o, **{a1: v for a1, v in m.items() if v}, 'desde': min(x.get('desde') or '0', y.get('desde') or '0').replace('0', '') if '0' in (x.get('desde') or '0', y.get('desde') or '0') else min(x['desde'], y['desde'])}
        else:
            unicos[q if not y else (*q, chave(x))] = x
    novos = [{a1: v for a1, v in x.items() if v not in ('', None)} for x in unicos.values()]
    novos = [x for x in novos if not re.match(r'(?i)área de ', x['org'])]      # título de cargo lido no lugar do órgão
    for x in novos:
        x['org'] = re.sub(r'\s*/\s*[A-Za-z]{2}$', '', x['org'])
        v = re.sub(r'[^\d,]', '', str(x.get('sal', ''))).replace(',', '.')
        if v and v.count('.') < 2 and float(v.strip('.') or 0) < 900:      # taxa de inscrição lida como salário
            x.pop('sal')
    novos = corrige(novos)
    ids = set()
    for x in novos:
        x['id'] = ident(x['org'], x['uf'], x['banca'], ids)
    ks = {chave(x) for x in susp}
    susp = [x for x in susp if len(x['org']) > 16 and not x['org'].endswith(' Mun')]
    susp += [x for x in velho.get('suspensos', []) if not re.search(r' Mun$| dE ', x['org']) and chave(x) not in ks and chave(x) not in {chave(n) for n in novos}]
    for x in susp:
        x.update({q: v for q, v in next((y for y in velho.get('suspensos', []) if chave(y) == chave(x)), {}).items() if q in ('org', 'obs', 'uf')})
    if len(novos) < 0.5 * sum(1 for a in antes.values() if a.get('ate', '') >= HOJE):
        print('Resultado pequeno demais; nada foi alterado.')
        sys.exit(1)
    novos.sort(key=lambda x: (x['ate'], x['org']))
    SAIDA.write_text(json.dumps(dict(atualizado=HOJE, hora=AGORA.strftime('%H:%M'), itens=novos, encerrados=velho.get('encerrados', []) + [x for x in velho['itens'] if x.get('ate', '') < HOJE], suspensos=[x for x in susp if x.get('uf')]), ensure_ascii=False, indent=1))
    lidos.pop('_qd', 0)
    lidos['_qd5'] = {u: v for u, v in lidos.get('_qd5', {}).items() if v['em'] > (AGORA.date() - dt.timedelta(days=60)).isoformat()}
    CACHE.write_text(json.dumps({u: v for u, v in lidos.items() if u in ('_dou', '_qd5', '_pista2') or u in U or v.get('em', '') > (AGORA.date() - dt.timedelta(days=60)).isoformat()}, ensure_ascii=False, indent=0))
    add = [x for x in novos if chave(x) not in antes]
    (RAIZ / 'robo' / 'ultimo.txt').write_text('\n'.join([f'Rodou em {AGORA:%d/%m/%Y %H:%M}', f'{len(novos)} editais, {len(add)} novos, {sum(1 for x in novos if x.get("ed"))} com link direto', '', '== Bancas', *sorted(log), '', '== Novos', *[f"{x['uf']} {x['esf']} | {x['org']} | {x.get('cargos','')} | {x['banca']} | {x.get('de','')} a {x['ate']} | {x.get('ed','SEM PDF')}" for x in add], '', '== Em prova', *sorted(prova), '', '== Faltando (pista sem confirmação oficial)', *lidos.get('_pista2', {}).get('faltam', []), '', '== Para conferir (não foram para o site por este dado)', *sorted(set(duvida)), '', '== Ficaram de fora', *sorted(fora), '', '== PDFs com erro', *[f'{u} {r["erro"]}' for u, r in U.items() if r and r.get('erro')]]))
    print((RAIZ / 'robo' / 'ultimo.txt').read_text())
    try:
        import programa
        programa.gera(ENC, pega, chave, ident, HOJE, [])
    except Exception:
        import traceback
        (RAIZ / 'robo' / 'programa.txt').write_text('ERRO ' + traceback.format_exc())
        print(traceback.format_exc())
    if (RAIZ / 'robo' / 'delta.json').exists() and not (RAIZ / 'robo' / 'delta_rel2.txt').exists():   # conferência única do lote de 30/12
        try:
            import delta
            delta.confere(pega)
        except Exception as e:
            (RAIZ / 'robo' / 'delta_rel2.txt').write_text('ERRO ' + repr(e))
    try:
        import paginas
        print('páginas de concursos:', paginas.gera(True))
    except Exception as e:
        print('páginas não geradas:', repr(e))


if __name__ == '__main__':
    main()
# leitura dos programas, versão 2 (29/12)
# Goiás conferido à mão em 30/12

# nomes de cargo, filtro 5 (30/12)
# inteligência artificial não é a matéria Inteligência (30/12)
