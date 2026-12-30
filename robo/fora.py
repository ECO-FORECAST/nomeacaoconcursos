"""Normas que não ficam no Planalto, lidas no site oficial de quem as publicou (CNJ, STJ, CJF, ONU/UNICEF, TST)."""
import re,os,io
A='https://atos.cnj.jus.br/atos/detalhar/'
F={'rcnj35':A+'179','rcnj125':A+'156','rcnj175':A+'1754','rcnj615':A+'6001','cem':A+'127','pcnj149':A+'5243',
   'dudh':'https://www.unicef.org/brazil/declaracao-universal-dos-direitos-humanos',
   'stnu':'https://www.cjf.jus.br/phpdoc/virtus/listaSumulas.php',
   'ristj':'https://bdjur.stj.jus.br/server/api/core/bitstreams/34c899f9-2e95-42c8-bd0b-bbfa6fc1e8ae/content',
   'intst39':'https://juslaboris.tst.jus.br/handle/20.500.12178/81692','intst41':'https://juslaboris.tst.jus.br/handle/20.500.12178/138949'}
def pdf_linhas(b):
    try:import pdfplumber
    except ImportError:
        import subprocess,sys;subprocess.run([sys.executable,'-m','pip','install','-q','pdfplumber'],check=True);import pdfplumber
    O=[]
    with pdfplumber.open(io.BytesIO(b)) as d:
        for i,p in enumerate(d.pages):
            O.append(f'@@{i+1}')
            for l in p.extract_text_lines(return_chars=False):O.append(f"{l['x0']:.0f}|{l['text']}")
    return O
def le(g,u):
    """devolve (linhas, links); a página diz se é PDF ou HTML"""
    import consts
    if u.endswith('/content') or '.pdf' in u:
        r=g.request.get(u,timeout=120000)
        if r.status!=200:return [f'STATUS {r.status}'],[]
        return pdf_linhas(r.body()),[]
    r=g.goto(u,wait_until='domcontentloaded',timeout=90000);g.wait_for_timeout(4000)
    if not r or r.status!=200:return [f'STATUS {r and r.status}'],[]
    return g.evaluate(consts.JSC),g.evaluate("()=>[...document.querySelectorAll('a[href]')].map(a=>a.textContent.trim().slice(0,60)+' => '+a.href).filter(x=>/pdf|bitstream|compilado|original/i.test(x))")
def sonda(g,rel):
    for k,u in F.items():
        try:L,K=le(g,u)
        except Exception as e:rel.append(f'FORA {k}: {str(e)[:150]}');continue
        open(f'robo/bruto/fora_{k}.txt','w').write('\n'.join(L+['== LINKS']+K));rel.append(f'FORA {k}: {len(L)} linhas, {sum(map(len,L))} letras | {L[:1]} | '+' ; '.join(K[:6])[:400])
def main(g,S,rel,tok):
    os.makedirs('robo/bruto',exist_ok=True)
    if tok and 'forasonda' in tok:sonda(g,rel)
