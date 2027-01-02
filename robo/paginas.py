"""Uma página própria para cada lei, para as pesquisas do Google acharem o texto direto.

Lê o que já está conferido no site (leis.json, lei-*.json, editais.json e juris.json) e escreve:
  vade-mecum/<lei>.html   texto inteiro da norma
  vade-mecum/index.html   todas as leis
  concursos/<uf>.html e concursos/index.html
  jurisprudencia.html
  sitemap.xml
Não muda nenhum texto de lei: só copia.
"""
import json, os, re, subprocess, sys, time, unicodedata, pathlib, urllib.parse
from html import escape as E

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://nomeacaoconcursos.com.br/'
UFS = {'AC': ('Acre', 'no'), 'AL': ('Alagoas', 'em'), 'AP': ('Amapá', 'no'), 'AM': ('Amazonas', 'no'), 'BA': ('Bahia', 'na'), 'CE': ('Ceará', 'no'), 'DF': ('Distrito Federal', 'no'), 'ES': ('Espírito Santo', 'no'), 'GO': ('Goiás', 'em'), 'MA': ('Maranhão', 'no'), 'MT': ('Mato Grosso', 'em'), 'MS': ('Mato Grosso do Sul', 'em'), 'MG': ('Minas Gerais', 'em'), 'PA': ('Pará', 'no'), 'PB': ('Paraíba', 'na'), 'PR': ('Paraná', 'no'), 'PE': ('Pernambuco', 'em'), 'PI': ('Piauí', 'no'), 'RJ': ('Rio de Janeiro', 'no'), 'RN': ('Rio Grande do Norte', 'no'), 'RS': ('Rio Grande do Sul', 'no'), 'RO': ('Rondônia', 'em'), 'RR': ('Roraima', 'em'), 'SC': ('Santa Catarina', 'em'), 'SP': ('São Paulo', 'em'), 'SE': ('Sergipe', 'em'), 'TO': ('Tocantins', 'no')}

sem = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', sem(s).lower()).strip('-')[:80].strip('-')
data = lambda d: '/'.join(reversed(str(d or '')[:10].split('-')))
mil = lambda n: f'{n:,}'.replace(',', '.')


def estilo():
    """o mesmo estilo do site, copiado do index.html"""
    t = (RAIZ / 'index.html').read_text(encoding='utf-8')
    s = re.findall(r'<style>(.*?)</style>', t, re.S)
    pega = [x for x in s if re.match(r'\s*(:root\{color|header\{position|footer\{)', x)]
    if len(pega) != 3:
        raise SystemExit('estilo do site mudou: ' + str(len(pega)))
    return '\n'.join(pega) + '''
main{padding-block:28px 60px}h1{font-size:clamp(32px,5vw,46px);margin:10px 0 12px}h2{font-size:27px;margin:38px 0 10px}h3{font-size:20px}
main p:has(>.go){margin-bottom:24px}.mi{font-size:14px;color:var(--mut)}.mi a{display:inline-block;padding:8px 0}.lead{margin-bottom:18px}
.art{padding:18px 0;border-top:1px solid var(--line);scroll-margin-top:80px}.art h3 a{color:inherit;text-decoration:none}.art h3 a:hover{text-decoration:underline}
.art p{margin:7px 0;overflow-wrap:anywhere}.nt{color:var(--mut);font-size:.88em}.sub{font-weight:700}
.cz{display:flex;flex-wrap:wrap;align-items:center;gap:0 20px;margin:4px 0}.cz b{font-size:15px;color:var(--mut)}.cz button{display:inline-flex;align-items:center;gap:7px;min-height:44px;border:0;background:none;padding:0;font:600 15px/1.2 "Public Sans",Arial,sans-serif;color:var(--link);cursor:pointer}.cz button:hover span{text-decoration:underline}.cz svg,.czb svg{flex:none}.art .cz{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:2px 14px;margin:8px 0}.czh{display:flex;justify-content:space-between;align-items:center;gap:12px}.czb{flex:none;display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border:1.5px solid var(--line);border-radius:4px;background:none;color:var(--link);cursor:pointer}.czb[aria-expanded=true]{background:var(--soft)}
.tb{overflow-x:auto}.tb table{border-collapse:collapse;font-size:.92em}.tb td{border-bottom:1px solid var(--line);padding:7px 10px 7px 0;vertical-align:top}
.aviso{border-left:4px solid var(--gold);padding:8px 14px;background:var(--soft)}
.li{list-style:none;padding:0;max-width:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));column-gap:36px}.li li{margin:0;border-bottom:1px solid var(--line)}.li a{display:block;padding:11px 0;min-height:44px;text-decoration:none}.li b{display:block}.li a:hover b{text-decoration:underline}.li span{font-size:14px;color:var(--mut)}
details{margin:18px 0;border:1px solid var(--line);border-radius:4px;padding:4px 16px}summary{cursor:pointer;font-weight:700;padding:10px 0;color:var(--link)}
.ed{padding:16px 0;border-top:1px solid var(--line)}.ed p{margin-top:5px}
.cta{background:var(--rub);color:#fff;border-radius:6px;padding:24px;margin:30px 0;max-width:76ch}.cta h2{color:#fff;margin:0 0 8px;font-size:25px}.cta p{margin:0 0 16px}.cta .go{background:var(--gold);color:#2a1016}.cta[hidden]{display:none}
'''


NAV = [('vade-mecum/', 'Vade-mécum'), ('concursos/', 'Concursos'), ('questoes-de-concurso/', 'Questões'), ('jurisprudencia', 'Jurisprudência')]


# compartilhar nas páginas de leitura: a linha no alto da página e um botão no alto de cada artigo, tese ou julgado (pedido do Cristiano em 02/01/2027)
CMP = r'''(()=>{const M=document.querySelector('main'),D=M&&M.dataset;if(!D||!D.t)return;
const P={z:'M4 20l1.2-4.1A8 8 0 1 1 8.3 19zM9 8.6c0 3.4 3 6.4 6.4 6.4l.9-1.8-2.2-1.1-.9.9c-1-.4-1.9-1.3-2.3-2.3l.9-.9L10.7 7.7z',l:'M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.7-5.7L12 7M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.7 5.7L12 17',t:'M8 8h11v12H8zM5 16V4h11',n:'M12 15V4M8 7l4-4 4 4M6 11H5v9h14v-9h-1'},
S='https://nomeacaoconcursos.com.br',F='\n\n\u{1F517} {u}\n\nNomeação Concursos\nDo primeiro artigo até a nomeação.',
ic=k=>'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="'+P[k]+'"/></svg>',
bt=(k,n)=>'<button type="button" data-z="'+k+'">'+ic(k)+'<span>'+n+'</span></button>',
med=(e,t,i)=>{try{if(location.origin===S)navigator.sendBeacon('/m/e',JSON.stringify({e,t,i:String(i).toLowerCase().slice(0,60)}))}catch(x){}},
corta=(s,n)=>{s=s.replace(/\s+/g,' ').trim();return s.length<=n?s:s.slice(0,n).replace(/\s\S*$/,'')+'…'},
h1=M.querySelector('h1').textContent.trim(),canon=location.pathname.replace(/\.html$/,'');
try{const q=new URLSearchParams(location.search).get('c');if(q){med('acesso',D.t,D.i);localStorage.setItem('nomeacao-origem',JSON.stringify({t:D.t,i:D.i,d:Date.now()}));history.replaceState(null,'',location.pathname+location.hash)}}catch(x){}
const barra=a=>{const d=document.createElement('div');d.className='cz';d.setAttribute('role','group');d.setAttribute('aria-label','Compartilhar');d.innerHTML=(a?'':'<b>Compartilhar:</b>')+bt('z','WhatsApp')+bt('l','Copiar link')+(a?bt('t','Copiar texto'):'')+(navigator.share?bt('n','Mais opções'):'');return d},
dado=a=>{if(!a)return{t:D.t,i:D.i,u:canon,n:h1,m:D.m||(D.t==='i'?'\u{1F3DB}\uFE0F *'+h1+'*\n\nTodos os julgados da edição, com a tese de cada um.':'\u2696\uFE0F *'+h1+'*\n\nTexto atualizado, para ler, pesquisar e grifar de graça.')+F};
 const k=a.querySelector('h2,h3'),T=k.querySelector('a').textContent.trim(),L=[...a.querySelectorAll('p:not(.mi):not(.aviso)')].map(p=>p.textContent.trim()).filter(Boolean);
 if(D.t==='i'){const j=k.querySelector('a').getAttribute('href').slice(4),f=(a.querySelector('.mi')||{}).textContent||'';return{t:'j',i:j,u:'/julgado/'+j,n:corta(T,110),m:'\u{1F3DB}\uFE0F *'+corta(T,140)+'*\n'+h1+'\n\n“'+corta((L[0]||'').replace(/^“|”(\.?)$/g,'$1'),260)+'”\n\n\u{1F4DA} Leia o julgado, a lei e as questões sobre o tema.'+F,x:L.join('\n')+'\n\n('+f.trim().replace(/[.]$/,'')+', '+h1+')'}}
 const n=a.id.slice(2),s=/^\d/.test(n)?D.p+'-'+n:n,c=D.p==='artigo',R=c?T.replace(/:.*$/,''):T,lei=D.n||h1;
 return{t:'v',i:D.i+'-'+n,u:D.b+'/'+s,n:R+(c?' — '+lei:''),m:'\u2696\uFE0F *'+R+(c?' — '+lei:'')+'*\n\n“'+corta(L[0]||'',220)+'”\n\n\u{1F4DA} Leia o '+(c?'artigo':'texto')+' completo, consulte a jurisprudência e resolva questões relacionadas.'+F,x:L.join('\n')+'\n\n('+(c?lei+', '+R.replace(/^Art\./,'art.'):R)+')'}};
const lead=M.querySelector('.go');(lead?lead.closest('p'):M.querySelector('h1')).insertAdjacentElement('afterend',barra());
for(const a of M.querySelectorAll('.art')){const h=a.querySelector('h2,h3');if(!h||!h.querySelector('a')||D.t==='i'&&!/^\/#j-(stj-\d{6}|stf-\d+-\d+)$/.test(h.querySelector('a').getAttribute('href')))continue;h.classList.add('czh');h.insertAdjacentHTML('beforeend','<button type="button" class="czb" data-zb aria-expanded="false" aria-label="Compartilhar" title="Compartilhar">'+ic('n')+'</button>')}
document.addEventListener('click',async e=>{const g=e.target.closest('[data-zb]');
 if(g){const a=g.closest('.art'),v=a.querySelector('.cz');if(v)v.remove();else g.closest('h2,h3').insertAdjacentElement('afterend',barra(a));g.setAttribute('aria-expanded',String(!v));return}
 const b=e.target.closest('[data-z]');if(!b)return;const d=dado(b.closest('.art')),k=b.dataset.z,u=S+d.u,diz=x=>{const s=b.querySelector('span'),o=s.textContent;s.textContent=x;setTimeout(()=>{s.textContent=o},2200)};
 if(k==='z'){med('zap',d.t,d.i);open('https://api.whatsapp.com/send?text='+encodeURIComponent(d.m.replace('{u}',u+'?c=z')),'_blank','noopener');return}
 if(k==='n'){try{await navigator.share({title:d.n,text:d.n,url:u+'?c=n'});med('nativo',d.t,d.i)}catch(x){}return}
 const x=k==='l'?u+'?c=l':d.x+'\n\n'+u;try{await navigator.clipboard.writeText(x);diz('Copiado');med(k==='l'?'copia':'texto',d.t,d.i)}catch(r){prompt('Copie aqui:',x)}})})();
'''.replace('\\\\', '\\')


def versao(G=[]):
    """muda sozinha quando o visual muda, para o navegador de quem já visitou não usar o antigo"""
    if not G:
        import hashlib
        G.append(hashlib.sha256((estilo() + CMP).encode()).hexdigest()[:6])
    return G[0]


def attr(l, n=''):
    import compartilha as C
    return f' data-t="v" data-i="{E(l["id"])}" data-b="/legislacao/{C.sl(l["id"])}" data-p="{C.tipo(l)}" data-n="{E(C.nomeL(l))}"'


def pagina(cam, tit, desc, corpo, trilha, aqui='', img='og/site.png', z=''):
    url = SITE + cam
    nav = ''.join(f'<a href="/{u}"{" aria-current=page" if u == aqui else ""}>{E(t)}</a>' for u, t in NAV)
    mi = [('Início', '')] + trilha
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(mi)]}, ensure_ascii=False).replace('<', '\\u003c')
    migalha = ' / '.join(f'<a href="/{u}">{E(n)}</a>' for n, u in mi[:-1]) + f' / {E(mi[-1][0])}'
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(tit)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{E(tit)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Nomeação Concursos"><meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:image" content="{SITE}{img}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(tit)}"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<link rel="icon" href="/icone.svg"><link rel="apple-touch-icon" href="/icone-180.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,700&amp;family=Public+Sans:wght@400;600;700;800&amp;display=swap">
<link rel="stylesheet" href="/vade-mecum/estilo.css?v={versao()}">{f'<script src="/vade-mecum/cmp.js?v={versao()}" defer></script>' if z else ""}</head><body>
<header><div class="w"><a class="logo" href="/">Nomeação<small>Concursos</small></a><nav aria-label="Principal">{nav}</nav></div></header>
<main{z}><div class="w"><p class="mi">{migalha}</p>
{corpo}
</div></main>
<footer><div class="w"><div><a class="logo" href="/">Nomeação<small>Concursos</small></a></div><div><h3>Consultar</h3><a href="/vade-mecum/">Vade-mécum</a><a href="/vade-mecum/constituicao-federal">Constituição Federal</a><a href="/vade-mecum/codigo-penal">Código Penal</a><a href="/vade-mecum/codigo-civil">Código Civil</a></div><div><h3>Concursos</h3><a href="/concursos/">Editais abertos</a><a href="/questoes-de-concurso/">Questões de concurso</a><a href="/jurisprudencia">Jurisprudência</a><a href="/vade-mecum/sumulas-do-stf">Súmulas do STF</a><a href="/vade-mecum/sumulas-do-stj">Súmulas do STJ</a><a href="/termos/">Termos de uso</a><a href="/privacidade/">Privacidade</a></div></div></footer>
</body></html>
'''


NT = re.compile(r'\((?:Reda[cç]|Inclu[ií]d|Revogad|Vide|Vig[eê]nc|Renumerad|Regulament|Produ[cç]|Acrescid|Suprimid|Promulga|Express|Mantid|Alterad|Inserid|Ver |Artigo incl)[^()]*(?:\([^()]*\)[^()]*)*\)', re.I)


def linhas(t):
    o, tab = [], []

    def fecha():
        if tab:
            o.append('<div class="tb"><table>' + ''.join('<tr>' + ''.join(f'<td>{E(c)}</td>' for c in x.split('¦')[1:-1]) + '</tr>' for x in tab) + '</table></div>')
            tab.clear()
    for x in t:
        if x[:1] == '¦':
            tab.append(x)
            continue
        fecha()
        if x[:1] == '#':
            o.append(f'<p class="sub">{E(x[1:])}</p>')
        else:
            r, i = '', 0
            for m in NT.finditer(x):
                r += E(x[i:m.start()]) + f'<span class="nt">{E(m[0])}</span>'
                i = m.end()
            o.append('<p>' + r + E(x[i:]) + '</p>')
    fecha()
    return ''.join(o)


esp = lambda n: not n[:1].isdigit()
ord1 = lambda n: re.sub(r'^(\d+)(\d{3})', r'\1.\2', n)
ordi = lambda n: re.sub(r'^(\d)(?=-|$)', r'\1º', ord1(n))


def rotulo(l, a):
    n, r = a['n'], a.get('r') or ''
    if esp(n):
        return r or n
    if l.get('tipo') == 'sum':
        return f"{l['sigla']} {ord1(n)}" + (f' ({r})' if r else '')
    return f'Art. {ordi(n)}' + (f': {r}' if r else '')


tese = lambda l: re.match(r'(Tema|IAC|PUIL) ', l['sigla'])


def quantos(l):
    n = l['n']
    if l.get('tipo') == 'sum':
        s = ('tese', 'teses') if tese(l) else ('súmula', 'súmulas') if re.search('s[uú]mula', l['nome'], re.I) else ('precedente', 'precedentes') if l['sigla'].startswith('PN') else ('orientação', 'orientações')
    else:
        s = ('artigo', 'artigos')
    return f'{mil(n)} {s[n != 1]}'


def lei(l, num, sl, itens, dia):
    cam = 'vade-mecum/' + sl
    ano = dia[:4]
    num = num if re.match(r'(?i)^(lei|decreto|resolu|medida|c[oó]digo|estatuto|emenda)', num or '') and slug(num) not in slug(l['nome']) else ''
    sumu = l.get('tipo') == 'sum'
    nome = l['nome'] + (f' ({num})' if num else '')
    # o Google corta títulos longos: nome da lei primeiro, o resto só se couber
    tit = next((t for t in (f'{nome} atualizado {ano}: texto completo grátis', f'{nome}: texto atualizado {ano}', f'{nome} | Vade-mécum', nome) if len(t) <= 66), nome)
    tit = tit.replace(' atualizado ' + ano + ': texto completo', f': texto atualizado {ano},')
    q = quantos(l)
    desc = (f"{l['nome']}: {q} com o texto atualizado, {'' if tese(l) else 'inclusive as canceladas, '}para ler grátis. " if sumu else f"{nome}: texto atualizado e completo, {q}, para ler grátis e sem cadastro. ") + 'Pesquise, grife e anote no vade-mécum do Nomeação Concursos.'
    tits = [(i, x) for i, x in enumerate(itens) if x.get('h')]
    c = [f"<h1>{E(l['nome'])}</h1>", '<p class="lead">' + (f'{E(num)}. ' if num else '') + f"{q[0].upper() + q[1:]}, com o texto atualizado. Conferido em {data(l.get('conf') or dia)}.</p>",
         f'<p><a class="go" href="/#v-{l["id"]}">Pesquisar, grifar e anotar</a></p>']
    if l.get('aviso'):
        c.append(f'<p class="aviso" style="margin-top:18px">{E(l["aviso"])}</p>')
    if len(tits) > 4:
        c.append('<details><summary>Sumário</summary><ul>' + ''.join(f'<li><a href="#t{i}">{E(x["t"] if len(x["t"]) <= 260 else x["t"].split(" – ")[0][:60])}</a></li>' for i, x in tits if x['h'] <= 5) + '</ul></details>')
    for i, x in enumerate(itens):
        if x.get('h'):
            h = 2 if x['h'] < 5 else 3
            c.append(f'<p id="t{i}">{E(x["t"])}</p>' if len(x['t']) > 260 else f'<h{h} id="t{i}">{E(x["t"])}</h{h}>')      # o preâmbulo é texto, não título
            continue
        a = x['n'].lower()
        c.append(f'<div class="art" id="a-{E(a)}"><h3><a href="/#v-{l["id"]}-{E(a)}">{E(rotulo(l, x))}</a></h3>' + (f'<p class="mi">{E(x["parte"])}</p>' if x.get('parte') else '') + linhas(x['t']) + (f'<p class="aviso">{E(x["novo"])}</p>' if x.get('novo') else '') + (f'<p class="mi">{E(x["nota"])}</p>' if x.get('nota') else '') + '</div>')
    return cam, pagina(cam, tit, desc, '\n'.join(c), [('Vade-mécum', 'vade-mecum/'), (l['nome'], cam)], img=f"previa/l/{l['id']}.png", z=attr(l))


def teses(l, sl, itens, dia):
    """teses por matéria: uma página para cada matéria e uma de entrada"""
    trib = 'STF' if 'STF' in l['sigla'] else 'STJ'
    G, h = [], None
    for x in itens:
        if x.get('h'):
            h = (x['t'], [])
            G.append(h)
        elif h:
            h[1].append(x)
    base, feitas, ano = 'vade-mecum/' + sl, {}, dia[:4]
    lk = ''
    for t, I in G:
        c = f'teses/{trib.lower()}-{slug(t)}'
        q = f'{mil(len(I))} {"tema" if len(I) == 1 else "temas"}'
        lk += f'<li><a href="/{c}"><b>{E(t)}</b><span>{q}</span></a></li>'
        corpo = f'<h1>Teses do {trib}: {E(t)}</h1><p class="lead">{q} de {"repercussão geral" if trib == "STF" else "recursos repetitivos"}, do mais novo para o mais antigo. Texto do tribunal, conferido em {data(l.get("conf") or dia)}.</p><p><a class="go" href="/#v-{l["id"]}">Pesquisar, grifar e anotar</a></p>'
        for x in I:
            a = x['n'].lower()
            corpo += f'<div class="art" id="a-{E(a)}"><h2 style="font-size:20px;margin:0"><a href="/#v-{l["id"]}-{E(a)}" style="color:inherit;text-decoration:none">{E(rotulo(l, x))}</a></h2>' + linhas(x['t']) + '</div>'
        feitas[c] = (None, pagina(c, f'Teses do {trib} em {t} {ano}: {"repercussão geral" if trib == "STF" else "recursos repetitivos"}', f'{t} no {trib}: {q} de {"repercussão geral" if trib == "STF" else "recursos repetitivos"} com a tese firmada, a questão julgada e a situação. Grátis e sem cadastro.', corpo, [('Jurisprudência', 'jurisprudencia'), (l['nome'], base), (t, c)], 'jurisprudencia', z=attr(l)))
    corpo = f'<h1>{E(l["nome"])}</h1><p class="lead">{mil(l["n"])} temas separados por matéria, com a tese firmada, a questão julgada e a situação de cada um. Conferido em {data(l.get("conf") or dia)}.</p><p><a class="go" href="/#v-{l["id"]}">Pesquisar, grifar e anotar</a></p><h2>Por matéria</h2><ul class="li">{lk}</ul>'
    feitas[base] = (None, pagina(base, f'{l["nome"]} {ano}: lista por matéria', f'{l["nome"]}: {mil(l["n"])} temas separados por matéria, com a tese firmada, a questão julgada e a situação. Grátis e sem cadastro.', corpo, [('Jurisprudência', 'jurisprudencia'), (l['nome'], base)], 'jurisprudencia', z=attr(l)))
    return feitas


def informativos(feitas):
    """uma página para cada informativo, com o que o tribunal destacou"""
    f = RAIZ / 'julgados' / 'indice.json'
    if not f.exists():
        return None
    X = json.loads(f.read_text(encoding='utf-8'))
    extenso = {'STF': 'Supremo Tribunal Federal', 'STJ': 'Superior Tribunal de Justiça'}
    A = {}
    por = {}
    for T, n, d, q, *_ in X['edicoes']:
        a = d[:4]
        if a not in A:
            A[a] = json.loads((RAIZ / 'julgados' / f'a-{a}.json').read_text(encoding='utf-8'))
        c = f'informativos/{T.lower()}-{n}'
        por.setdefault(T, {}).setdefault(a, []).append((n, d, q, c))
        corpo = f'<h1>Informativo {n} do {T}</h1><p class="lead">{extenso[T]}, {"julgados até " if T == "STF" else ""}{data(d)}. {q} {"julgado" if q == 1 else "julgados"}, com o texto que o tribunal publicou.</p>{'' if a >= '2017' else '<p class="aviso">Edição de ' + a + '. A lei ou o entendimento do tribunal pode ter mudado depois.</p>'}<p><a class="go" href="/#i-{T.lower()}-{n}">Pesquisar e ver por matéria</a></p>'
        mats, G = [], {}
        for j in A[a]:
            if j['T'] != T or j['e'] != n:
                continue
            mats += [m for m in j['r'] if m not in mats]
            G.setdefault('Ainda sem decisão' if j.get('s') else (j['r'] or [j.get('o') or 'Outros'])[0], []).append(j)
        if 'Ainda sem decisão' in G:
            G['Ainda sem decisão'] = G.pop('Ainda sem decisão')      # vai para o fim
        for m, L in G.items():
            corpo += f'<h2>{E(m)}</h2>'
            for j in L:
                P = j.get('P') or [j['p']]
                corpo += f'<div class="art"><h3 style="font-size:21px;margin:0"><a href="/#j-{E(j["k"])}" style="color:inherit;text-decoration:none">{E(titulo(j))}</a></h3>' + (f'<p><b>{E(j["s"])}</b></p>' if j.get('s') else '') + ''.join(f'<p>{E(x)}</p>' for x in (j['d'] or [j.get('b') or j['t']])) + f'<p class="mi">{E(P[0])}' + (f' E mais {len(P) - 1} {"processo" if len(P) == 2 else "processos"}.' if len(P) > 1 else '') + '</p></div>'
        feitas[c] = (None, pagina(c, f'Informativo {n} do {T}: julgados de {data(d)}', f'Informativo {n} do {T}, de {data(d)}: {q} julgados' + (f' em {", ".join(mats[:4])}' if mats else '') + '. Texto do tribunal, grátis e sem cadastro.', corpo, [('Jurisprudência', 'jurisprudencia'), ('Informativos', 'informativos/'), (f'{T} {n}', c)], 'jurisprudencia', f'previa/i/{T.lower()}-{n}.png', f' data-t="i" data-i="{T.lower()}-{n}"'))
    co = f'<h1>Informativos do STF e do STJ</h1><p class="lead">{mil(X["total"])} julgados em {mil(len(X["edicoes"]))} informativos, separados por ano. Texto dos tribunais, grátis e sem cadastro.</p><p><a class="go" href="/#juris">Pesquisar nos julgados</a></p><h2>Por matéria</h2><ul class="li">' + ''.join(f'<li><a href="/#m-{s}"><b>{E(n)}</b><span>{mil(q)} julgados</span></a></li>' for s, n, q in X['materias']) + '</ul>'
    for T in sorted(por, reverse=True):
        for a in sorted(por[T], reverse=True):
            co += f'<h2>{T}, {a}</h2><ul class="li">' + ''.join(f'<li><a href="/{c}"><b>Informativo {n} do {T}</b><span>{data(d)}, {q} julgados</span></a></li>' for n, d, q, c in por[T][a]) + '</ul>'
    feitas['informativos/'] = (None, pagina('informativos/', 'Informativos do STF e do STJ: todos por data e matéria', 'Informativos do STF e do STJ para concursos, por data, matéria e artigo de lei, com a tese de cada julgado. Grátis e sem cadastro.', co, [('Jurisprudência', 'jurisprudencia'), ('Informativos', 'informativos/')], 'jurisprudencia'))
    return X


CTA = '''<aside class="cta" id="cta"><h2>Continue estudando gratuitamente no Nomeação Concursos.</h2><p>Vade-mécum completo, editais, jurisprudência e 10 questões por dia, sem pagar nada.</p><a class="go" href="/#conta-criar">CRIAR CONTA GRÁTIS</a></aside>
<script>try{const q=new URLSearchParams(location.search).get('c'),i=location.pathname.split('/').pop();if(q){navigator.sendBeacon('/m/e',JSON.stringify({e:'acesso',t:'e',i:i.slice(0,60)}));localStorage.setItem('nomeacao-origem',JSON.stringify({t:'e',i:i.slice(0,60),d:Date.now()}));history.replaceState(null,'',location.pathname)}if(localStorage.getItem('nomeacao-conta')==='1')document.getElementById('cta').hidden=true;document.querySelector('a[href*="api.whatsapp.com"]')?.addEventListener('click',()=>navigator.sendBeacon('/m/e',JSON.stringify({e:'zap',t:'e',i:i.slice(0,60)})))}catch(e){}</script>'''
GEN = re.compile(r'(?i)(relev[âa]ncia da quest[ãa]o|t[ée]cnica de forma|revis[ãa]o d[eao] tese|acr[ée]scimo redacional|reafirma[çc][ãa]o de jurisp|recursos? (especial )?repetitivos?|tema (repetitivo )?(n\.? ?)?[\d.]+|art\. 1\.0\d\d)')


def titulo(j, n=120):
    """as primeiras palavras do assunto dado pelo tribunal, sem as que servem para qualquer julgado"""
    t = re.sub(r'([A-Za-zà-ú0-9)]{2}\.) (?=[A-ZÀ-Ú"“(])', lambda m: m[0] if re.search(r'(?i)\b(arts?|incs?|al|Min|Rel|Dec|Res|vs)\.$', m.string[:m.end(1)]) else m[1] + '\n', j['t'] or (j['d'] or [j.get('b', '')])[0])
    F = t.split('\n')
    while len(F) > 1 and GEN.match(F[0]):
        F.pop(0)
    r = F.pop(0)
    while F and len(r + ' ' + F[0]) <= n:
        r += ' ' + F.pop(0)
    return re.sub(r'\s\S*$', '', r[:n]) + '…' if len(r) > n + 40 else r.rstrip('.')


def vagas(e):
    n, c = e.get('vagas'), e.get('cr')
    return (E(str(n)) + (f' imediatas e {c} de cadastro de reserva' if n != '1' else f' imediata e {c} de cadastro de reserva') if n and c and c != 1 else E(str(n)) + (', com cadastro de reserva' if c else '')) if n else 'cadastro de reserva'


def edital(e):
    cab = E(e['org']) + (f" ({e['uf']})" if e.get('uf') and e['uf'] != 'BR' and e['uf'] not in e['org'] else '')
    p = [x for x in (e.get('cargos') and E(str(e['cargos'])), (e.get('vagas') or e.get('cr')) and 'Vagas: ' + vagas(e), e.get('sal') and f"Salário: até R$ {E(str(e['sal']))}", e.get('banca') and f"Banca: {E(str(e['banca']))}") if x]
    ins = f"Inscrições de {data(e['de'])} a {data(e['ate'])}" if e.get('de') and e.get('ate') else f"Inscrições até {data(e['ate'])}" if e.get('ate') else ''
    p += [E(e['obs'])] if e.get('obs') else []
    return f'<div class="ed"><h3>{cab}</h3>' + (f'<p><b>{ins}</b></p>' if ins else '') + ''.join(f'<p>{x}</p>' for x in p) + f'<p><a href="/edital/{E(e["id"])}">Ver o concurso</a></p></div>'


def mensagem(e, L, url):
    """o que vai pronto para o WhatsApp: só o que está conferido no edital (igual ao msgE do index.html)"""
    D = dict(L)
    v, c = e.get('vagas'), e.get('cr')
    li = [f'📢 *Concurso {e["org"]}*'] + ([str(e['cargos'])] if e.get('cargos') else []) + ['']
    li += [f'• Vagas imediatas: {v}'] if v else []
    li += [f'• Cadastro de reserva: {c if c not in (1, "1", True) else "sim"}'] if c else []
    li += [f'• {a}: {D[b]}' for a, b in (('Salário', 'Salário'), ('Banca', 'Banca'), ('Inscrição', 'Inscrição'), ('Prova prevista', 'Prova')) if D.get(b)]
    return '\n'.join(li + ['', '📚 Veja o edital e estude as leis que ele cobra.', '', f'🔗 {url}?c=z', '', 'Nomeação Concursos', 'Do primeiro artigo até a nomeação.'])


def do_edital(e, hoje, at, P, feitas):
    """uma página para cada concurso, para compartilhar e para as pesquisas do Google"""
    i = e['id']
    if not re.fullmatch(r'[a-z0-9-]{3,120}', i):
        return
    n = UFS.get(e.get('uf'), ('Brasil', 'no'))[0]
    c = str(e.get('cargos') or '')
    nome = e['org'] + (f': {c}' if c and len(c) < 90 else '')
    enc = (e.get('ate') or '9') < hoje
    ins = f"{data(e['de'])} a {data(e['ate'])}" if e.get('de') and e.get('ate') else f"até {data(e['ate'])}" if e.get('ate') else ''
    L = [(a, b) for a, b in (('Cargos', c), ('Vagas', re.sub('<[^>]+>', '', vagas(e)) if e.get('vagas') or e.get('cr') else ''), ('Salário', f"até R$ {e['sal']}" if e.get('sal') else ''), ('Banca', e.get('banca')), ('Inscrição', ins + (f", às {e['hora']}" if e.get('hora') and not enc else '')), ('Pagamento da taxa', 'até ' + data(e['pg']) if e.get('pg') and not enc else ''), ('Prova', data(e['prova']) if e.get('prova') else ''), ('Local da prova', e.get('cid')), ('Estado', n)) if b]
    http = lambda u: E(u) if re.match(r'https?://', str(u or '')) else ''
    nor = [x for x in P.get(i, {}).get('leis', []) if x in NOMES]
    ln = f'<h2>Normas que o edital cobra</h2><ul class="li">' + ''.join(f'<li><a href="/vade-mecum/{NOMES[x][0]}"><b>{E(NOMES[x][1])}</b><span>Ler no vade-mécum</span></a></li>' for x in nor) + '</ul>' if nor else ''
    url = SITE + 'edital/' + i
    z = f' data-t="e" data-i="{E(i)[:60]}" data-m="{E(mensagem(e, L, url).replace(url + "?c=z", "{u}"))}"'
    sit = 'Inscrições encerradas' if enc else f"Inscrição de {ins}" if e.get('de') else f'Inscrição {ins}' if ins else ''
    corpo = f'<h1>Concurso {E(nome)}</h1><p class="lead"><b>{E(sit)}</b></p>' + (f'<p class="aviso">{E(e["obs"])}</p>' if e.get('obs') else '') + '<div class="tb"><table>' + ''.join(f'<tr><td><b>{a}</b></td><td>{E(str(b))}</td></tr>' for a, b in L) + f'</table></div><p style="margin-top:22px"><a class="go" href="/#meu-{E(i)}">Quero passar neste concurso</a></p><p>' + (f'<a href="{http(e["ed"])}" rel="noopener">Abrir o edital</a> &nbsp; ' if http(e.get('ed')) else '') + (f'<a href="{http(e["pag"])}" rel="noopener">Página da banca</a> &nbsp; ' if http(e.get('pag')) else '') + f'</p>{ln}{CTA}<p class="mi">Atualizado em {at}. Confira sempre o prazo no edital.</p>'
    uf = [(n, 'concursos/' + slug(n))] if e.get('uf') in UFS else []
    feitas['edital/' + i] = (at, pagina('edital/' + i, f'Concurso {nome} {(e.get("ate") or hoje)[:4]} | Nomeação'[:140], f'Concurso {nome}: {", ".join(f"{a.lower()} {b}" for a, b in L[1:5])}. Edital e normas para estudar.'[:300], corpo, [('Concursos abertos', 'concursos/')] + uf + [(e['org'], 'edital/' + i)], 'concursos/', f'og/e/{i}.png', z))


NOMES = {}


def concursos(dia, feitas):
    f = RAIZ / 'editais.json'
    if not f.exists():
        return
    J = json.loads(f.read_text(encoding='utf-8'))
    hoje = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 10800))
    V = [e for e in J['itens'] if (e.get('ate') or '9') >= hoje]
    V.sort(key=lambda e: (e.get('ate') or '9', e['org']))
    ano, at = hoje[:4], data(J['atualizado'])
    por = {u: [e for e in V if e.get('uf') == u] for u in UFS}
    nac = [e for e in V if e.get('uf') not in UFS]
    fp, fe, fl = RAIZ / 'programas.json', RAIZ / 'robo' / 'enderecos.json', RAIZ / 'leis.json'
    P = json.loads(fp.read_text(encoding='utf-8')) if fp.exists() else {}
    if fe.exists() and fl.exists():
        Z = json.loads(fe.read_text(encoding='utf-8'))
        NOMES.update({l['id']: (Z[l['id']], l['nome']) for l in json.loads(fl.read_text(encoding='utf-8'))['leis'] if l['id'] in Z})
    for e in J['itens'] + J.get('encerrados', []):
        if (e.get('ate') or '9') >= hoje or (e.get('prova') or '') >= hoje or e in J.get('encerrados', []):
            do_edital(e, hoje, at, P, feitas)
    lk = ''.join(f'<li><a href="/concursos/{slug(UFS[u][0])}"><b>{UFS[u][0]}</b><span>{len(por[u])} {"concurso aberto" if len(por[u]) == 1 else "concursos abertos"}</span></a></li>' for u in sorted(UFS, key=lambda u: sem(UFS[u][0])))
    corpo = f'<h1>Concursos abertos</h1><p class="lead">{len(V)} concursos públicos de nível superior com inscrição aberta ou prevista, separados por estado. Atualizado em {at}.</p><p><a class="go" href="/#editais">Pesquisar nos editais</a></p><h2>Por estado</h2><ul class="li">{lk}</ul><h2>Nacionais e federais</h2>' + (''.join(map(edital, nac)) or '<p>Nenhum com inscrição aberta hoje.</p>') + '<h2>Todos, pelo fim da inscrição</h2>' + ''.join(edital(e) for e in V if e not in nac)
    feitas['concursos/'] = (J['atualizado'], pagina('concursos/', f'Concursos abertos {ano}: editais por estado | Nomeação', f'Concursos públicos abertos em {ano}, por estado: inscrição, vagas, salário, banca e link do edital. Consulta grátis, atualizada todos os dias.', corpo, [('Concursos abertos', 'concursos/')], 'concursos/'))
    for u, (n, em) in UFS.items():
        c = 'concursos/' + slug(n)
        co = f'<h1>Concursos abertos {em} {n}</h1><p class="lead">Concursos públicos de nível superior {em} {n}, com inscrição, vagas, salário, banca e edital. Atualizado em {at}.</p>' + (''.join(map(edital, por[u])) or '<p>Nenhum com inscrição aberta hoje. A página é atualizada todos os dias.</p>') + (f'<h2>Concursos nacionais e federais</h2>' + ''.join(map(edital, nac)) if nac else '')
        feitas[c] = (J['atualizado'], pagina(c, f'Concursos {n} {ano}: editais abertos | Nomeação', f'Concursos públicos abertos {em} {n} em {ano}: inscrição, vagas, salário, banca e link do edital. Consulta grátis, atualizada todos os dias.', co, [('Concursos abertos', 'concursos/'), (n, c)]))


MUDAG = {'Códigos e CLT': 'clt', 'Estatutos': 'l14238', 'Leis especiais: constitucional e eleitoral': 'l12034 l13165 l6996 l14192', 'Leis especiais: civil, empresarial e processo': 'dl1075', 'Leis especiais: ambiental, agrário, saúde e educação': 'l7797 d12456 l9434 l11976 l9263 l15190 lc220', 'Leis especiais: trabalho e previdência': 'd12784 l15068', 'Leis especiais: administrativo e financeiro': 'l15391', 'Leis especiais: tributário': 'lc227', 'Polícias e segurança pública': 'l13675', 'Leis militares': 'lc97'}
NOMEG = {'Códigos': 'Códigos e CLT', 'Leis especiais: constitucional': 'Leis especiais: constitucional e eleitoral'}


def alfa(x):
    """chave da ordem alfabética: sem acento, sem da/de/do/e, e com os números pelo valor"""
    x = re.sub(r'\b(d[aeo]s?|e|a|o|as|os|em|na|no|nas|nos|para|por|ao|aos)\b', ' ', sem(x.replace('º', '')).lower())
    return [re.sub(r'\d+', lambda m: m[0].zfill(8), w) for w in re.sub(r'[^a-z0-9]+', ' ', x).split()]


def ordem(G):
    """grupos e normas em ordem alfabética, com a Constituição em primeiro (igual ao ordG do index.html)"""
    D = {i: g for g, x in MUDAG.items() for i in x.split()}
    R = [dict(nome=NOMEG.get(g['nome'], g['nome']), itens=[]) for g in G]
    for g, r in zip(G, R):
        for i in g['itens']:
            (next((x for x in R if x['nome'] == D.get(i[3])), None) or r)['itens'].append(i)
    for r in R:
        if r['nome'] not in ('Constituição', 'Emendas Constitucionais', 'Constituições estaduais'):
            r['itens'].sort(key=lambda i: alfa(i[0]))
    return [r for r in R if r['itens']]


def grupos_uf(G, L):
    """leis e constituições dos estados e do DF num grupo só, separadas por estado (igual ao ufg do index.html)"""
    R, U, pos = [], {}, None
    for g in ordem(G):
        it = [i for i in g['itens'] if i[3] in L]
        c = g['nome'] == 'Constituições estaduais'
        m = re.match(r'Leis d[eoa]s? (.+)', g['nome'])
        if not it:
            continue
        if not c and not m:
            R.append((g['nome'], it, None))
            continue
        pos = len(R) if pos is None else pos
        for i in it:
            t = c and i[1].endswith(', transitórias')
            u = i[1].replace(', transitórias', '') if c else m[1]
            r = ('Disposições transitórias' if t else 'Lei Orgânica' if u == 'Distrito Federal' else 'Constituição') if c else None
            U.setdefault(u, []).append(((1 if t else 0) if c else 2, i, r))
    if U:
        R.insert(pos, ('Leis e constituições estaduais', [1], [(u, [(i, r) for _, i, r in sorted(U[u], key=lambda x: (x[0], alfa(x[1][0])))]) for u in sorted(U, key=slug)]))
    return sorted(R, key=lambda g: (g[0] != 'Constituição', alfa(g[0])))


def gera(so_concursos=False):
    os.chdir(RAIZ)
    dia = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 10800))
    feitas = {}
    concursos(dia, feitas)
    fs = RAIZ / 'robo' / 'enderecos.json'      # endereço de cada lei: depois de criado, não muda mais
    N = json.loads(fs.read_text(encoding='utf-8')) if fs.exists() else {}
    fd = RAIZ / 'robo' / 'enderecos_dia.json'
    D = json.loads(fd.read_text(encoding='utf-8')) if fd.exists() else {}
    if not so_concursos:
        S = json.loads((RAIZ / 'leis.json').read_text(encoding='utf-8'))
        L = {l['id']: l for l in S['leis']}
        num = {i[3]: i[1] for g in S['grupos'] for i in g['itens'] if i[3]}
        usados = set(N.values())
        for l in S['leis']:
            if l['id'] not in N:
                s = slug(l['nome'])
                if s in usados:
                    s = slug(l['nome'] + ' ' + num.get(l['id'], l['id']))
                if s in usados:
                    s += '-' + slug(l['id'])
                usados.add(s)
                N[l['id']] = s
        fs.write_text(json.dumps(N, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8')
        for l in S['leis']:
            f = RAIZ / f"lei-{l['id']}.json"
            if not f.exists():
                continue
            it = json.loads(f.read_text(encoding='utf-8'))['itens']
            if tese(l) and any(x.get('h') for x in it):
                feitas.update(teses(l, N[l['id']], it, dia))
                continue
            c, h = lei(l, num.get(l['id'], ''), N[l['id']], it, dia)
            feitas[c] = (None, h)
        tot = sum(l['n'] for l in S['leis'])
        gr = ''
        li = lambda i, r=None: f'<li><a href="/vade-mecum/{N[i[3]]}"><b>{E(L[i[3]]["nome"])}</b><span>{E(i[1] if r is None else r)}, {quantos(L[i[3]])}</span></a></li>'
        GR = grupos_uf(S['grupos'], L)
        for nome, it, ufs in GR:
            gr += f'<h2 id="{slug(nome)}">{E(nome)}</h2>'
            if ufs:
                for u, x in ufs:
                    gr += f'<h3 id="{slug(u)}">{E(u)}</h3><ul class="li">' + ''.join(li(i, r) for i, r in x) + '</ul>'
            else:
                gr += '<ul class="li">' + ''.join(map(li, it)) + '</ul>'
        corpo = f'<h1>Vade-mécum online grátis</h1><p class="lead">{len(L)} leis, códigos, constituições e súmulas com o texto atualizado, em {mil(tot)} artigos e enunciados. Para qualquer concurso, da OAB à magistratura, sem cadastro.</p><p><a class="go" href="/#vade">Pesquisar, grifar e anotar</a></p><details><summary>Assuntos</summary><ul>' + ''.join(f'<li><a href="#{slug(n)}">{E(n)}</a></li>' for n, *_ in GR) + '</ul></details>' + gr
        feitas['vade-mecum/'] = (None, pagina('vade-mecum/', f'Vade-mécum online grátis {dia[:4]}: leis, códigos e súmulas', f'Vade mecum online, grátis e atualizado: Constituição, códigos, {len(L)} leis e súmulas do STF, STJ, TST, TSE e STM. Pesquise, grife e anote, sem cadastro.', corpo, [('Vade-mécum', 'vade-mecum/')], 'vade-mecum/'))
        su, te = ([i for g in S['grupos'] if g['nome'] == n for i in g['itens'] if i[3] in L] for n in ('Súmulas', 'Teses do STF e do STJ'))
        lis = lambda X: '<ul class="li">' + ''.join(f'<li><a href="/vade-mecum/{N[i[3]]}"><b>{E(L[i[3]]["nome"])}</b><span>{quantos(L[i[3]])}</span></a></li>' for i in X) + '</ul>'
        J = json.loads((RAIZ / 'juris.json').read_text(encoding='utf-8')) if (RAIZ / 'juris.json').exists() else dict(itens=[], atualizado=dia)
        X = informativos(feitas)
        inf = '<h2>Informativos</h2><ul class="li">' + ''.join(f'<li><a href="/informativos/{T.lower()}-{n}"><b>Informativo {n} do {T}</b><span>{data(d)}, {q} julgados</span></a></li>' for T, n, d, q, *_ in X['edicoes'][:8]) + f'<li><a href="/informativos/"><b>Todos os informativos</b><span>{mil(len(X["edicoes"]))} edições</span></a></li></ul>' if X else ''
        cj = '<h1>Jurisprudência do STF e do STJ para concursos</h1><p class="lead">Informativos por data e matéria, teses, súmulas completas, inclusive as canceladas, e julgados explicados.</p><p><a class="go" href="/#juris">Pesquisar na jurisprudência</a></p>' + inf + ('<h2>Teses</h2>' + lis(te) if te else '') + '<h2>Súmulas</h2>' + lis(su) + '<h2>Julgados recentes</h2>' + ''.join(f'<div class="ed"><h3>{E(j["tit"])}</h3><p>{E(j["trib"])}, {E(j["proc"])}, Informativo {j["inf"]}, de {data(j["div"])}. {E(j["ramo"])}.</p><p><a href="/#j-{E(j["id"])}">Ver o julgado</a></p></div>' for j in J['itens'])
        feitas['jurisprudencia'] = (J['atualizado'], pagina('jurisprudencia', 'Jurisprudência STF e STJ para concursos: súmulas e julgados', 'Jurisprudência para concursos: informativos por data e matéria, teses, súmulas do STF, STJ, TST, TSE e STM, súmulas vinculantes e julgados recentes explicados.', cj, [('Jurisprudência', 'jurisprudencia')], 'jurisprudencia'))
        for p in ('vade-mecum', 'teses') + (('informativos',) if X else ()):      # tira a página de lei que saiu do site
            (RAIZ / p).mkdir(exist_ok=True)
            for x in (RAIZ / p).glob('*.html'):
                if x.stem != 'index' and f'{p}/{x.stem}' not in feitas:
                    x.unlink()
                    D.pop(f'{p}/{x.stem}', None)
        (RAIZ / 'vade-mecum' / 'estilo.css').write_text(estilo(), encoding='utf-8')
        (RAIZ / 'vade-mecum' / 'cmp.js').write_text(CMP, encoding='utf-8')
    (RAIZ / 'edital').mkdir(exist_ok=True)
    for x in (RAIZ / 'edital').glob('*.html'):      # concurso que já passou sai do site e do mapa
        if f'edital/{x.stem}' not in feitas:
            x.unlink()
            D.pop(f'edital/{x.stem}', None)
    corte = lambda h: re.sub(r'Conferido em [\d/]+|Atualizado em [\d/]+', '', h)
    for c, (d, h) in feitas.items():
        f = RAIZ / (c + 'index.html' if c.endswith('/') else c + '.html')
        f.parent.mkdir(exist_ok=True)
        if not f.exists() or corte(f.read_text(encoding='utf-8')) != corte(h):
            D[c] = dia      # a data do mapa só muda quando o texto muda
        f.write_text(h, encoding='utf-8')
    fd.write_text(json.dumps(D, indent=0, sort_keys=True), encoding='utf-8')
    M = [('', dia)] + sorted(D.items(), key=lambda x: (x[0].count('/') and not x[0].endswith('/'), x[0]))
    (RAIZ / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<url><loc>{SITE}{c}</loc><lastmod>{d}</lastmod></url>' for c, d in M) + '\n</urlset>\n', encoding='utf-8')
    subprocess.run(['git', 'add', '-A', '--', 'vade-mecum', 'teses', 'concursos', 'edital', 'jurisprudencia.html', 'sitemap.xml', 'robo'] + [x for x in ('informativos', 'julgados') if (RAIZ / x).exists()], capture_output=True)
    return len(feitas)


if __name__ == '__main__':
    print(gera('concursos' in sys.argv[1:]))
