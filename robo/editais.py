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
log = []

sem = lambda s: unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower()
limpo = lambda s: re.sub(r'\s+', ' ', s or '').strip()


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
        for m in pega('https://servicodados.ibge.gov.br/api/v1/localidades/municipios?view=nivelado').json():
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
        u = CID.get(m[1].strip())
        if u and len(u) == 1:
            return next(iter(u))
    m = re.search(r'[/(\-–]\s*(' + '|'.join(UFS) + r')\b', extra)
    return m[1] if m else padrao


FED = re.compile(r'universidade federal|instituto federal|\bif[a-z]{1,4}\b|\buf[a-z]{1,4}\b|conselho (regional|federal|nacional)|\b(cre|co|cr|ca)[a-z]{1,4}[-/ ](\d|[a-z]{2}\b)|\btr[fte]\b ?-?\d|tribunal regional|receita federal|marinha|exercito|aeronautica|policia federal|rodoviaria federal|ministerio|agencia nacional|agencia brasileira|senado|camara dos deputados|\b(anpd|cgu|tcu|stf|stj|tst|agsus|ibge|inss|abin|ebserh|embrapa|petrobras|transpetro|caixa economica|banco do brasil|banco central|inb|mpu|dpu|agu)\b')
MUN = re.compile(r'municip|prefeitura|camara d|camara mun|vereadores|guarda civil|\bsaae\b|consorcio (public|intermun)|autarquia mun|previdencia d')
FORA = re.compile(r'residencia|estagi|vestibular|jovem aprendiz|menor aprendiz|mestrado|doutorado|pos-graduacao|conselho tutelar|escolha suplementar|exame de (suficiencia|aptidao)|heteroidentifica|notari|cartori|processo seletivo interno|ensino em computacao|\benac\b|colegio')
SEL = re.compile(r'processo seletivo|selecao (publica )?simplificada|seletivo|temporari|substituto')
SUP = re.compile(r'n[ií]vel superior|ensino superior|superior completo|curso superior|gradua[cç][aã]o (completa|em|de n)|diploma[^.]{0,40}(superior|gradua)|bacharel|licenciatura', re.I)


def esfera(org):
    t = sem(org)
    if MUN.search(t) and 'camara dos deputados' not in t:
        return 'mun'
    return 'fed' if FED.search(t) else 'est'


# ---------- leitura do edital ----------
CARGOS = [('Delegado de Polícia', r'delegad[oa] de pol[ií]cia'), ('Defensor Público', r'defensor(a)? p[úu]blic[oa]( substitut[oa])?\b(?! geral)'), ('Promotor de Justiça', r'promotor(a)? de justi[cç]a substitut'), ('Juiz Substituto', r'cargo de juiz'), ('Procurador', r'procurador(a)?( (jur[ií]dic|do munic|municipal|do estado|legislativ|aut[aá]rquic)\w*)?'), ('Advogado', r'advogad[oa]'), ('Investigador de Polícia', r'investigador(a)?( de pol[ií]cia)?'), ('Escrivão de Polícia', r'escriv[ãa][o]?( de pol[ií]cia)?'), ('Oficial Investigador', r'oficial investigador'), ('Perito', r'perit[oa]'), ('Policial Penal', r'policial penal'), ('Analista Judiciário', r'analista judici[aá]rio'), ('Auditor fiscal', r'(auditor(a)?[- ]fiscal|fiscal (de tributos|tribut[aá]ri[oa]|de rendas))'), ('Controlador interno', r'(controlador(a)?|auditor(a)?)( de controle)? intern[oa]'), ('Contador', r'contador(a)?'), ('Administrador', r'administrador(a)?'), ('Analista', r'analista'), ('Professor', r'professor(a)?|docente|pefm'), ('Pedagogo', r'pedagog[oa]'), ('Médico', r'm[ée]dic[oa]'), ('Enfermeiro', r'enfermeir[oa]'), ('Dentista', r'(cirurgi[ãa][o]?[- ])?dentista|odont[oó]log[oa]'), ('Farmacêutico', r'farmac[eê]utic[oa]'), ('Fisioterapeuta', r'fisioterapeuta'), ('Fonoaudiólogo', r'fonoaudi[oó]log[oa]'), ('Nutricionista', r'nutricionista'), ('Psicólogo', r'psic[oó]log[oa]'), ('Assistente social', r'assistente social'), ('Engenheiro', r'engenheir[oa]'), ('Arquiteto', r'arquitet[oa]'), ('Biólogo', r'bi[oó]log[oa]'), ('Veterinário', r'(m[ée]dic[oa][ -])?veterin[aá]ri[oa]'), ('Bibliotecário', r'bibliotec[aá]ri[oa]'), ('Jornalista', r'jornalista')]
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
            if re.match(r'(?:cargo( de| \d+)?:? ?)?(' + rx + r')\b', l, re.I):
                vistos[nome] = vistos.get(nome, 0) + 1
                break
    return vistos


def periodo(t):
    t = re.sub(r'\s+', ' ', t)
    D = r'(\d{1,2}[/.]\d{1,2}[/.]\d{2,4})'
    for rx in (r'inscri[cç][õo]es[^.]{0,260}?(?:de|do dia|das?|entre|período)[^.]{0,60}?' + D + r'[^.]{0,70}?(?:a|até|ate|às|e|-|–)[^.\d]{0,30}(?:\d{1,2}h\d{0,2}[^\d]{0,30})?' + D, r'inscri[cç][õo]es[^.]{0,200}?' + D + r'.{0,60}?' + D):
        m = re.search(rx, t, re.I)
        if m:
            a, b = iso(m[1].replace('.', '/')), iso(m[2].replace('.', '/'))
            if a and b and a <= b and (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days < 150:
                return a, b
    MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
    m = re.search(r'inscri[cç][õo]es[^.]{0,260}?(\d{1,2})º? de (' + '|'.join(MES) + r')(?: de (\d{4}))?[^.]{0,80}?(\d{1,2})º? de (' + '|'.join(MES) + r') de (\d{4})', t, re.I)
    if m:
        try:
            b = dt.date(int(m[6]), MES.index(m[5].lower()) + 1, int(m[4]))
            a = dt.date(int(m[3] or (b.year if MES.index(m[2].lower()) <= b.month - 1 else b.year - 1)), MES.index(m[2].lower()) + 1, int(m[1]))
            if a <= b:
                return a.isoformat(), b.isoformat()
        except ValueError:
            pass
    return '', ''


def le_pdf(u, lidos):
    if u in lidos and lidos[u].get('v') == 3:
        return lidos[u]
    r = {'v': 3, 'em': HOJE}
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
SELECAO = {'Cotec': 'https://www.cotec.fadenor.com.br', 'FURB': 'https://concursos.furb.br'}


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
        p = pagina(u)
        t = texto(p)
        tit = limpo(' '.join(x.get_text(' ') for x in p.select('h1,h2')[:4]))
        tit = re.sub(r'^(/ )?Concursos( /)?', '', tit, flags=re.I).strip()
        if len(tit) < 8:
            m = re.search(r'(Concurso P[úu]blico|Processo Seletivo|Sele[cç][ãa]o P[úu]blica)[ :–-]*(.{5,110}?)(?: Edital| Inscri| Informa)', t)
            tit = m[2] if m else limpo(p.title.get_text() if p.title else '')
        m = re.search(r'Inscri[cç][õo]es:? (?:de )?(\d\d/\d\d/\d{4})(?: \d\d:\d\d)? a (\d\d/\d\d/\d{4})', t)
        v = re.search(r'(\d[\d.]*) (?:QUANTIDADE DE )?vagas?\b', t, re.I)
        out.append(item(banca, u, tit, iso(m[1]) if m else '', iso(m[2]) if m else '', pdfs(p, u), t[:6000], v[1].replace('.', '') if v else ''))
        time.sleep(.3)
    return out


GESTOR = {'Legalle': 'https://portal.editais.legalleconcursos.com.br', 'Império': 'https://portal.imperioconcursos.com.br', 'Versátil': 'https://portal.versatilsolucoesadm.com.br'}


def gestor(banca, host):
    out, vis = [], set()
    for st in ('abertos', 'futuros'):
        d = pagina(f'{host}/edital/index/{st}')
        for a in d.select('a[href*="/edital/ver/"]'):
            c = a
            while c is not None and 'PERÍODO DE INSCRI' not in c.get_text(' ').upper():
                c = c.parent
            t = limpo(c.get_text(' ')) if c is not None else ''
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
    for pg in ('concursoInscricaoAberta.html', 'concursoNovo.html'):
        for a in pagina(B + pg).select('a[href*="concursos/"]'):
            m = re.search(r'concursos/([a-z]+\d+)/index', a['href'])
            if not m or m[1] in vis:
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
        ed = [x for x in links if re.match(r'\s*edital', x[0], re.I)]
        out.append(item('FGV', B + h, org, '', '', ed or links, t[:3000]))
    return out


def igecs():
    B, out = 'https://www.igecs.org.br/', []
    d = pagina(B)
    for a in d.select('a[href]'):
        if 'INFORMA' not in a.get_text().upper():
            continue
        c = a
        while c is not None and not re.search(r'Edital', c.get_text(' ')):
            c = c.parent
        t = limpo(c.get_text(' ')) if c is not None else ''
        while c is not None and 'Até' not in t and len(t) < 260 and c.parent is not None:
            c = c.parent
            t = limpo(c.get_text(' '))
        m = re.search(r'Inscrições abertas Até (\d\d/\d\d/\d{4}) (CONCURSO PÚBLICO|PROCESSO SELETIVO) (.+?) (?:text_snippet )?Edital', t)
        if not m or t.count('Edital 0') > 1 or 'Superior' not in t:
            continue
        s2 = re.search(r'até R\$ ?([\d.]+,\d\d)', t)
        u = urljoin(B, a['href'])
        out.append(item('IGECS', u, m[3], '', iso(m[1]), pdfs(pagina(u), u), 'nível superior ' + t, sal=s2[1] if s2 else '', tipo='s' if m[2].startswith('PROC') else ''))
    if not out:
        log.append('IGECS viu: ' + texto(d)[:200])
    return out


def ibgp():
    B, out = 'https://novo.ibgpconcursos.com.br/', []
    d = pagina(B)
    vis = set()
    for a in d.select('a[href*="concurso.jsp"]'):
        u = urljoin(B, a['href'])
        c = a
        while c is not None and 'Período das Inscri' not in c.get_text(' '):
            c = c.parent
        t = limpo(c.get_text(' ')) if c is not None else ''
        if u in vis or t.count('Período das Inscri') != 1:
            continue
        m = re.search(r'Inscrições: ?(\d\d/\d\d/\d\d).{0,16}?(\d\d/\d\d/\d\d)', t)
        o = re.search(r'((?:MUNIC[IÍ]PIO|C[ÂA]MARA|PREFEITURA|INSTITUTO|CONS[ÓO]RCIO|SERVI[ÇC]O).{4,70}?/[A-Z]{2})', t)
        if not m or not o or iso(m[2]) < HOJE:
            continue
        vis.add(u)
        v = re.search(r'Vagas (\d+) (\d+)', t)
        p = pagina(u)
        out.append(item('IBGP', u, o[1], iso(m[1]), iso(m[2]), pdfs(p, u), t + ' ' + texto(p)[:5000], v[2] if v else '', tipo='s' if 'PROCESSO SELETIVO' in t.upper() and 'CONCURSO P' not in t.upper() else ''))
    if not out:
        log.append(f"IBGP viu: {len(d.select('a'))} links, {texto(d)[:200]}")
    return out


def diarios():
    """Diários oficiais dos municípios (projeto aberto Querido Diário). Por enquanto só aponta pistas no relatório."""
    out, B = [], 'https://api.queridodiario.ok.org.br/gazettes'
    q = '"concurso público" + "edital de abertura" + "nível superior"'
    r = S.get(B, params=dict(querystring=q, published_since=(AGORA.date() - dt.timedelta(days=12)).isoformat(), excerpt_size=1500, number_of_excerpts=2, size=100, sort_by='descending_date'), timeout=60)
    r.raise_for_status()
    j = r.json()
    for g in j.get('gazettes', []):
        t = limpo(re.sub(r'<[^>]+>', '', ' '.join(g.get('excerpts') or [])))
        de, ate = periodo(t)
        out.append(f"{g.get('territory_name')}/{g.get('state_code')} | {g.get('date')} | {de} a {ate} | {g.get('url')} | {t[:160]}")
    log.append(f"Diários municipais: {j.get('total_gazettes')} achados")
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
        if not ate or ate < HOJE or not SUP.search(t):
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
    if a['ate'] != b['ate'] and not (a.get('de') and a.get('de') == b.get('de')):
        return False
    g = {'universidade', 'federal', 'instituto', 'conselho', 'regional', 'estado', 'prefeitura', 'municipal', 'camara', 'fundacao', 'tribunal', 'secretaria', 'professor', 'nacional', 'ciencia', 'educacao', 'tecnologia', 'brasil'}
    w = lambda x: {p for p in re.findall(r'[a-z]{4,}', sem(x['org'])) if p not in g}
    return bool(w(a) & w(b)) or a['uf'] == b['uf'] and a['esf'] == b['esf'] == 'fed'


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
                    nov = t.split('Em Andamento')[0]
                    for a, h in g.evaluate(LK):
                        m = re.search(r'/concursos/([A-Za-z]+(?:_[A-Za-z0-9]+)+)$', h)
                        if m and re.sub('_', ' ', m[1]).upper().split(' ')[0] in nov.upper() and h not in L:
                            L.append(h)
                    L = L[:nov.count('MAIS INFORMAÇÕES')]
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
                for x in L[:40]:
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
    o = re.sub(r'(?i)prefeitura (municipal|do munic[ií]pio) d', 'Prefeitura d', o)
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


def main():
    velho = json.loads(SAIDA.read_text())
    lidos = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    antes = {chave(x): x for x in velho['itens']}
    cidades()
    brutos, ok = [], set()
    T = [(b, lambda b=b, h=h: selecao(b, h)) for b, h in SELECAO.items()] + [(b, lambda b=b, h=h: gestor(b, h)) for b, h in GESTOR.items()] + [('FCC', fcc), ('FGV', fgv), ('IGECS', igecs), ('IBGP', ibgp), ('Diário Oficial da União', lambda: dou(lidos))]
    with cf.ThreadPoolExecutor(8) as ex:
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
        N = [dict(banca='Cebraspe', lista='https://www.cebraspe.org.br/concursos/'), dict(banca='Instituto Avalia', lista='https://www.avalia.org.br/concursos/status/inscricoes-abertas', rx=r'/concursos/\d+$')]
        brutos += navegador(N)
    except Exception as e:
        log.append(f'Navegador: FALHOU {str(e)[:200]}')

    try:
        pistas = diarios()
    except Exception as e:
        pistas = [f'FALHOU {str(e)[:200]}']
    novos, susp, fora, vistos = [], [], [], set()
    U = {}
    for x in brutos:
        x['ed'] = x.get('ed') or escolhe_pdf(x['links'])
        if x['ed'] and not x.get('dou'):
            U[x['ed']] = None
    with cf.ThreadPoolExecutor(6) as ex:
        for u, r in zip(U, ex.map(lambda u: le_pdf(u, lidos), list(U))):
            U[u] = r
    brutos.sort(key=lambda x: x.get('dou', 0))
    for x in brutos:
        k, a = chave(x), antes.get(chave(x))
        vistos.add(k)
        org, uf, cg = x['org'], x['uf'], x['cargos']
        if x['banca'] == 'Cebraspe':
            org, uf, cg = cebraspe_nome(org.replace('_', ' '))
            org = {'AGSUS': 'AgSUS'}.get(org, org)
            uf = uf or estado(org) or ('BR' if FED.search(sem(org)) else '')
        r = U.get(x['ed']) or {}
        if r.get('erro'):
            x['ed'] = ''
        uf = uf or estado(org, x['corpo'][:900])
        de, ate = x['de'] or r.get('de', ''), x['ate'] or r.get('ate', '')
        esf = esfera(org)
        uf = uf or ('BR' if esf == 'fed' else '')
        limp = nome(org)
        tudo = sem(x['org'] + ' ' + x['corpo'][:700])
        parou = any(re.search(r'suspens', l[0], re.I) for l in x['links'][:6]) or re.search(r'inscri[cç][õo]es (temporari\w+ )?sus?pen|comunicado ?-? ?suspens[ãa]o do concurso|concurso suspenso', x['corpo'], re.I)
        if parou:
            susp.append(dict(uf=uf, org=limp, banca=x['banca'], pag=x['pag'], obs='Suspenso, segundo a banca'))
            continue
        why = 'fora do escopo' if FORA.search(sem(x['org'])) else 'sem prazo' if not ate else 'encerrado' if ate < HOJE else 'sem estado' if not uf else 'sem nível superior confirmado' if not (a or x.get('dou') or r.get('sup') or SUP.search(x['corpo'])) else ''
        if why:
            fora.append(f"{x['banca']} | {limp or x['org'][:60]} | {why} | {x['pag']}")
            continue
        c = r.get('cargos') or {}
        lista = [n for n, _ in CARGOS if n in c]
        if len(cg) < 5:
            cg = ''
        if not cg and lista:
            cg = lista[0] + (', ' + ', '.join(n[0].lower() + n[1:] for n in lista[1:4]) if len(lista) > 1 else '') + (' e outros' if len(lista) > 4 else '')
        if x.get('dou') and any(igual(dict(esf=esf, uf=uf, org=limp, de=de, ate=ate), y) for y in novos + list(antes.values()) if chave(y) != k):
            continue
        n = dict(esf=esf, uf=uf, org=limp, cargos=cg, vagas=x['vagas'], sal=x['sal'], de=de, ate=ate, banca=x['banca'], pag=x['pag'], ed=x['ed'], tipo=x['tipo'] or 's' if x['tipo'] or SEL.search(sem(x['org'] + ' ' + x['corpo'][:260])) and 'concurso publico' not in sem(x['org']) else 'c')
        if a:                                       # já conferido antes: mantém nome e cargos, atualiza prazo e edital
            n = {**n, **{q: a[q] for q in ('esf', 'uf', 'org', 'cargos', 'sal', 'vagas', 'tipo', 'cr', 'jur') if a.get(q)}}
            n['desde'] = a.get('desde', '')
        else:
            n['desde'] = HOJE
        if not n.get('jur') and (JUR & set(lista) or re.search(r'defensor|polici|procurador|delegad|juiz|advogad', sem(n['cargos'] + ' ' + n['org']))):
            n['jur'] = 1
        novos.append({q: v for q, v in n.items() if v not in ('', 0, None)})
    for k, a in antes.items():                      # o que nenhuma banca devolveu hoje fica até vencer
        if k not in vistos and a.get('ate', '') >= HOJE:
            novos.append(a)
    unicos = {}
    for x in novos:
        q = (x['uf'], re.sub(r'[^a-z0-9]', '', sem(x['org'])), x['ate'], '' if x['esf'] == 'mun' else sem(x.get('cargos', ''))[:14])
        y = unicos.get(q)
        if y and (chave(x) == chave(y) or x['banca'] != y['banca'] or not (x.get('ed') and y.get('ed'))):
            m, o = (x, y) if x.get('ed') and not y.get('ed') else (y, x)
            unicos[q] = {**o, **{a1: v for a1, v in m.items() if v}, 'desde': min(x.get('desde') or '0', y.get('desde') or '0').replace('0', '') if '0' in (x.get('desde') or '0', y.get('desde') or '0') else min(x['desde'], y['desde'])}
        else:
            unicos[q if not y else (*q, chave(x))] = x
    novos = [{a1: v for a1, v in x.items() if v not in ('', None)} for x in unicos.values()]
    ids = set()
    for x in novos:
        x['id'] = ident(x['org'], x['uf'], x['banca'], ids)
    ks = {chave(x) for x in susp}
    susp += [x for x in velho.get('suspensos', []) if chave(x) not in ks and chave(x) not in {chave(n) for n in novos}]
    for x in susp:
        x.update({q: v for q, v in next((y for y in velho.get('suspensos', []) if chave(y) == chave(x)), {}).items() if q in ('org', 'obs', 'uf')})
    if len(novos) < 0.5 * sum(1 for a in antes.values() if a.get('ate', '') >= HOJE):
        print('Resultado pequeno demais; nada foi alterado.')
        sys.exit(1)
    novos.sort(key=lambda x: (x['ate'], x['org']))
    SAIDA.write_text(json.dumps(dict(atualizado=HOJE, hora=AGORA.strftime('%H:%M'), itens=novos, suspensos=[x for x in susp if x.get('uf')]), ensure_ascii=False, indent=1))
    CACHE.write_text(json.dumps({u: v for u, v in lidos.items() if u == '_dou' or u in U or v.get('em', '') > (AGORA.date() - dt.timedelta(days=60)).isoformat()}, ensure_ascii=False, indent=0))
    add = [x for x in novos if chave(x) not in antes]
    (RAIZ / 'robo' / 'ultimo.txt').write_text('\n'.join([f'Rodou em {AGORA:%d/%m/%Y %H:%M}', f'{len(novos)} editais, {len(add)} novos, {sum(1 for x in novos if x.get("ed"))} com link direto', '', '== Bancas', *sorted(log), '', '== Novos', *[f"{x['uf']} {x['esf']} | {x['org']} | {x.get('cargos','')} | {x['banca']} | {x.get('de','')} a {x['ate']} | {x.get('ed','SEM PDF')}" for x in add], '', '== Pistas nos diários municipais', *pistas, '', '== Ficaram de fora', *sorted(fora), '', '== PDFs com erro', *[f'{u} {r["erro"]}' for u, r in U.items() if r and r.get('erro')]]))
    print((RAIZ / 'robo' / 'ultimo.txt').read_text())


if __name__ == '__main__':
    main()
