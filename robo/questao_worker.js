/* Nomeação Concursos: uma página para cada questão, montada na hora com os arquivos do site.
   /questao/NQ967648            a questão
   /prova/<prova>               a prova, com todas as questões
   /questao/mapa-2026-1.xml     lista para o Google (quem lista os mapas é o /sitemap-nq.xml do site) */
const SITE='https://nomeacaoconcursos.com.br',IMQ='https://eco-forecast.github.io/nomeacao-imagens/',PARTE=10000,DIA=86400;
const E=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=async c=>{const r=await fetch(SITE+c,{cf:{cacheEverything:true,cacheTtlByStatus:{'200-299':7200,'404':60,'500-599':0}}});if(r.status===404)return null;if(!r.ok)throw new Error(c+' '+r.status);return r.json()};
const corta=(s,n)=>{s=String(s||'').replace(/\s+/g,' ').trim();if(s.length<=n)return s;const c=s.slice(0,n-1),i=c.lastIndexOf(' ');return c.slice(0,i>n*.6?i:n-1).replace(/[\s,;:.]+$/,'')+'…'};
/* o texto como no caderno: linha em branco abre parágrafo */
const txt=s=>String(s||'').split(/\n{2,}/).map(p=>p.trim()).filter(Boolean).map(p=>`<p>${E(p).replace(/\n/g,'<br>')}</p>`).join('');
const https=u=>/^https:\/\//.test(u||'')?E(u):'';
const EPOCA=q=>{const a=q.ano,m=q.m||'',s=q.s||'';const r=s.startsWith('Improbidade')&&a<2022?'à mudança da Lei de Improbidade, de 2021':/^(Licitações|Contratos administrativos)/.test(s)&&a<2022?'à nova Lei de Licitações, de 2021':m==='Direito Processual Civil'&&a<2016?'ao Código de Processo Civil de 2015':m==='Direito do Trabalho'&&a<2018?'à reforma trabalhista de 2017':m==='Direito Previdenciário'&&a<2020?'à reforma da Previdência de 2019':/^(Direito Processual Penal|Direito Penal|Legislação Penal Especial)$/.test(m)&&a<2020?'ao Pacote Anticrime, de 2019':'';return r?`<p class="aviso">Prova de ${a}, anterior ${r}.</p>`:''};

function pagina({url,tit,desc,trilha,corpo,fora}){
  const mi=[['Início','/'],['Questões de concurso','/questoes-de-concurso/'],...trilha];
  const ld=JSON.stringify({'@context':'https://schema.org','@type':'BreadcrumbList',itemListElement:mi.map(([n,u],i)=>({'@type':'ListItem',position:i+1,name:n,item:SITE+u}))}).replace(/</g,'\\u003c');
  const migalha=mi.map(([n,u],i)=>i<mi.length-1?`<a href="${E(u)}">${E(n)}</a>`:E(n)).join(' / ');
  return `<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${E(tit)}</title>
<meta name="description" content="${E(desc)}">
${fora?'<meta name="robots" content="noindex,follow">':''}${url?`<link rel="canonical" href="${E(url)}"><meta property="og:url" content="${E(url)}">`:''}
<meta property="og:title" content="${E(tit)}"><meta property="og:description" content="${E(desc)}"><meta property="og:site_name" content="Nomeação Concursos">
<script type="application/ld+json">${ld}</script>
<link rel="icon" href="/icone.svg"><link rel="apple-touch-icon" href="/icone-180.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,700&amp;family=Public+Sans:wght@400;600;700;800&amp;display=swap">
<link rel="stylesheet" href="/vade-mecum/estilo.css"><style>
.qx h1{font-size:clamp(26px,4vw,36px)}.dq{color:var(--mut);margin:0 0 18px}.enun p,.apo p{margin:12px 0;overflow-wrap:anywhere}.apo{border-left:4px solid var(--line);padding-left:16px;margin:16px 0}
.enun{font-size:17px}.alts{list-style:upper-alpha;padding-left:28px;margin:16px 0}.alts li{margin:10px 0;padding-left:6px;overflow-wrap:anywhere}.qx img{max-width:100%;height:auto;display:block;margin:16px 0;background:#fff;border-radius:4px}
.bt{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 8px}.nn{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.nn a,.nn b{min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--line);border-radius:4px;text-decoration:none}.nn b{background:var(--rub);color:#fff}.aviso{margin:12px 0}.li.qp{grid-template-columns:1fr;max-width:820px}.li .tr{display:block;color:var(--ink);margin-top:3px;overflow-wrap:anywhere}.li.qp b+span{margin-left:0}
</style></head><body>
<header><div class="w"><a class="logo" href="/">Nomeação<small>Concursos</small></a><nav aria-label="Principal"><a href="/vade-mecum/">Vade-mécum</a><a href="/concursos/">Concursos</a><a href="/questoes-de-concurso/">Questões</a><a href="/jurisprudencia">Jurisprudência</a></nav></div></header>
<main><div class="w"><p class="mi">${migalha}</p>
${corpo}
</div></main>
<footer><div class="w"><div><a class="logo" href="/">Nomeação<small>Concursos</small></a></div><div><h3>Consultar</h3><a href="/vade-mecum/">Vade-mécum</a><a href="/vade-mecum/constituicao-federal">Constituição Federal</a><a href="/vade-mecum/codigo-penal">Código Penal</a><a href="/vade-mecum/codigo-civil">Código Civil</a></div><div><h3>Concursos</h3><a href="/concursos/">Editais abertos</a><a href="/questoes-de-concurso/">Questões de concurso</a><a href="/jurisprudencia">Jurisprudência</a><a href="/termos/">Termos de uso</a><a href="/privacidade/">Privacidade</a></div></div></footer>
</body></html>`}

const resp=(h,s=200,t='text/html; charset=utf-8',seg=3600)=>new Response(h,{status:s,headers:{'Content-Type':t,'Cache-Control':s===200?`public, max-age=${seg}`:'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'strict-origin-when-cross-origin'}});
const naoTem=x=>resp(pagina({tit:x?'Prova não encontrada':'Questão não encontrada',desc:'Este endereço não existe no Nomeação Concursos.',trilha:[['Não encontrada','/questoes-de-concurso/']],fora:1,corpo:`<h1>Não achamos esta ${x||'questão'}</h1><p class="lead">Confira o endereço ou procure pela matéria.</p><p><a class="go" href="/questoes-de-concurso/">Ver as questões por matéria</a></p>`}),404);

async function questao(num){
  const k=Math.floor((num-100001)/200);if(k<0)return naoTem();
  const F=await get(`/questoes/nq/${Math.floor(k/50)}.json`),p=F?.[k];if(!p)return naoTem();
  const b=100000+k*200,n=num-b,P=await get(`/questoes/${p.arq}.json`),q=P?.itens?.find(x=>x.n===n);if(!q)return naoTem();
  q.ano=p.ano;const cl=p.q?.[n]||[],m=p.m[cl[0]]||[],s=p.s[cl[1]]||[],url=c=>`/questao/NQ${c}`;
  const mesma=p.d?.[n],nm=m[0]&&!['Outras','A conferir'].includes(m[0])?m[0]:'',onde=[p.banca,p.ano,p.org,p.cargo].filter(Boolean).join(', ');
  const o=q.o,cheia=o&&o.every(Boolean)&&!q.im;
  const alt=!o?'<p>( ) Certo &nbsp; ( ) Errado</p>':cheia?`<ol class="alts">${o.map(x=>`<li>${E(x)}</li>`).join('')}</ol>`:'';
  const enun=q.im?`<img src="${IMQ}${E(p.arq)}/${n}.webp" onerror="this.onerror=null;this.src='/questoes/img/${E(p.arq)}/${n}.webp'" width="${+q.im[0]}" height="${+q.im[1]}" alt="Questão ${n}, como está no caderno da banca. ${E(corta(q.q,300))}"><details><summary>Enunciado em texto</summary>${txt(q.q)}</details>`:txt(q.q);
  const pdf=q.pg&&https(p.pdf);
  const irm=p.n.filter(x=>x!==n&&(p.q[x]||[])[s[0]?1:0]===cl[s[0]?1:0]&&cl[s[0]?1:0]>=0).slice(0,30);
  const pos=p.n.indexOf(n),ant=p.n[pos-1],pro=pos<0?0:p.n[pos+1];
  const corpo=`<article class="qx"><h1>Questão NQ${num}${nm?`: ${E(nm)}`:''}</h1><p class="dq">${E(onde)}. Questão ${n} da prova.${s[0]?`<br>Assunto: ${s[1]?`<a href="/questoes-de-concurso/${E(s[1])}">${E(s[0])}</a>`:E(s[0])}`:''}</p>
${q.anu?'<p class="aviso">Questão anulada pela banca</p>':''}${q.des?`<p class="aviso">Desatualizada. ${E(q.des)}</p>`:EPOCA({...q,m:m[0],s:s[0]})}
${q.tx&&(!q.im||q.pg||q.tv)?`<div class="apo">${txt(q.tx)}</div>`:''}${pdf?`<p class="aviso">Esta questão depende de um texto do caderno. <a href="${pdf}#page=${+q.pg}" rel="noopener nofollow" target="_blank">Ver o texto no caderno oficial</a>${q.gj?' Este caderno da banca traz também as respostas comentadas.':''}</p>`:''}
<div class="enun">${enun}</div>${alt}
<p class="bt"><a class="go" href="/#q-NQ${num}">Responder e ver o gabarito</a></p><p class="small">Com a conta grátis, você responde 10 questões por dia.</p></article>
${ant||pro?`<p class="bt">${ant?`<a class="alt" href="${url(b+ant)}">Questão anterior</a>`:''}${pro?`<a class="alt" href="${url(b+pro)}">Próxima questão</a>`:''}</p>`:''}
${irm.length?`<h2>Mesmo ${s[0]?'assunto':'conteúdo'} nesta prova</h2><p class="nn">${irm.map(x=>`<a href="${url(b+x)}">${x}</a>`).join('')}</p>`:''}
<h2>Todas as questões desta prova</h2><p><a href="/prova/${E(p.arq)}">${E([p.org,p.cargo,p.ano].filter(Boolean).join(', '))}</a></p><p class="nn">${p.n.map(x=>x===n?`<b aria-current="page">${x}</b>`:`<a href="${url(b+x)}">${x}</a>`).join('')}</p>
<h2>Mais questões</h2><ul class="li">${[m[1]&&[m[1],m[0]],s[1]&&[s[1],s[0]],p.lb&&[p.lb,'Provas da banca '+p.banca],p.lc&&[p.lc,p.car],p.lu&&[p.lu,p.uf==='Nacional'?'Órgãos nacionais':p.uf]].filter(Boolean).map(([u,t])=>`<li><a href="/questoes-de-concurso/${E(u)}"><b>${E(t)}</b></a></li>`).join('')}</ul>`;
  const tem=corta(`${nm||'Questão'}${s[0]?': '+s[0]:''}`,60);
  return resp(pagina({url:SITE+url(mesma||num),tit:corta(`${tem}. ${p.banca} ${p.ano}, ${p.org}, ${p.cargo} (NQ${num})`,130),desc:corta(q.q,155),trilha:[...(m[1]?[[m[0],'/questoes-de-concurso/'+m[1]]]:[]),['NQ'+num,url(num)]],corpo,fora:p.x?.includes(n)}))}

async function prova(a){
  const K=await get('/questoes/nq/provas.json'),k=Object.hasOwn(K||{},a)?K[a]:-1;if(k<0)return naoTem('prova');
  const p=(await get(`/questoes/nq/${Math.floor(k/50)}.json`))?.[k],P=p&&p.arq===a&&await get(`/questoes/${a}.json`);if(!P)return naoTem('prova');
  const b=100000+k*200,I=new Map(P.itens.map(q=>[q.n,q])),X=[],c={},nome=`${p.org}: ${p.cargo}`;
  for(const n of p.n){const i=p.q[n]?.[0];c[i]=(c[i]||0)+1}
  for(const[x,bb]of p.bas||[]){const T=await get(`/questoes/${x}.json`);for(const q of T?.itens||[])X.push([bb,q])}X.sort((a,b)=>a[1].n-b[1].n);const tot=X.length+p.n.length;
  const mat=Object.entries(c).map(([i,n])=>[p.m[i],n]).filter(([m])=>m&&!['Outras','A conferir',''].includes(m[0])).sort((x,y)=>y[1]-x[1]);
  const fl='/#filtro-'+encodeURIComponent(JSON.stringify({prova:[p.nome]})),pdf=https(p.pdf);
  const corpo=`<h1>Prova ${E(nome)}, ${p.ano}</h1><p class="lead">Prova da banca ${E(p.banca)} com ${tot} questões e o gabarito da banca.${X.length?` A banca aplicou em dois cadernos: conhecimentos básicos (questões ${X[0][1].n} a ${X.at(-1)[1].n}) e específicos (${p.n[0]} a ${p.n.at(-1)}).`:''}</p>
<p class="bt"><a class="go" href="${E(fl)}">Resolver a prova</a>${pdf?`<a class="alt" href="${pdf}" target="_blank" rel="noopener nofollow">Abrir o caderno da banca</a>`:''}</p><p class="small">Com a conta grátis, você responde 10 questões por dia.</p>
${mat.length?`<h2>O que caiu na ${X.length?'parte específica':'prova'}</h2><div class="tb"><table>${mat.map(([m,n])=>`<tr><td>${m[1]?`<a href="/questoes-de-concurso/${E(m[1])}">${E(m[0])}</a>`:E(m[0])}</td><td>${n} ${n>1?'questões':'questão'}</td></tr>`).join('')}</table></div>`:''}
<h2>Questões da prova</h2><ul class="li qp">${X.map(([bb,q])=>`<li><a href="/questao/NQ${bb+q.n}"><b>Questão ${q.n}</b><span>${E([/confer/.test(q.m||'')?'':q.m,q.s].filter(Boolean).join(', '))}${q.anu?' (anulada)':''}</span><span class="tr">${E(corta(q.q,170))}</span></a></li>`).join('')}${p.n.map(n=>{const q=I.get(n),m=p.m[p.q[n]?.[0]]?.[0],s=p.s[p.q[n]?.[1]]?.[0];return q?`<li><a href="/questao/NQ${b+n}"><b>Questão ${n}</b><span>${E([m==='A conferir'?'':m,s].filter(Boolean).join(', '))}${q.anu?' (anulada)':''}</span><span class="tr">${E(corta(q.q,170))}</span></a></li>`:''}).join('')}</ul>
${p.o?.length?`<h2>Outras provas deste órgão</h2><ul class="li">${p.o.map(([u,g,y,bc])=>`<li><a href="/prova/${E(u)}"><b>${E(g)}</b><span>${E(bc)}, ${y}</span></a></li>`).join('')}</ul>`:''}
<h2>Mais questões</h2><ul class="li">${[p.lb&&[p.lb,'Provas da banca '+p.banca],p.lc&&[p.lc,p.car],p.lu&&[p.lu,p.uf==='Nacional'?'Órgãos nacionais':p.uf]].filter(Boolean).map(([u,t])=>`<li><a href="/questoes-de-concurso/${E(u)}"><b>${E(t)}</b></a></li>`).join('')}</ul>`;
  return resp(pagina({url:SITE+'/prova/'+a,tit:corta(`Prova ${p.cargo}, ${p.org} ${p.ano}, ${p.banca}`,110),desc:corta(`Prova ${p.banca} ${p.ano}, ${nome}: ${tot} questões com o gabarito da banca, para resolver online.`,200),trilha:[[corta(nome,80),'/prova/'+a]],corpo}))}

async function mapa(ano,parte){
  const L=await get(`/questoes/nq/mapa-${ano}.json`);if(!L)return naoTem();
  let i=0;const de=(parte-1)*PARTE,ate=parte*PARTE,o=[];
  fora:for(const[b,l]of L){if(i+l.length<=de){i+=l.length;continue}for(const n of l){if(i>=ate)break fora;if(i++>=de)o.push(`<url><loc>${SITE}/questao/NQ${b+n}</loc></url>`)}}
  return o.length?resp('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+o.join('\n')+'\n</urlset>\n',200,'application/xml; charset=utf-8',DIA/4):naoTem()}

export default{async fetch(req,env,ctx){
  const u=new URL(req.url);if(req.method!=='GET'&&req.method!=='HEAD')return new Response('',{status:405,headers:{Allow:'GET, HEAD'}});
  const casa=globalThis.caches?.default,chave=new Request(SITE+u.pathname+'?v=3');
  try{
    let x=u.pathname.match(/^\/questao\/mapa-(\d{4})-(\d{1,3})\.xml$/),r=casa&&await casa.match(chave);if(r)return r;
    if(x)r=await mapa(x[1],+x[2]);
    else if(x=u.pathname.match(/^\/questao\/NQ(\d{6,8})$/))r=await questao(+x[1]);
    else if(x=u.pathname.match(/^\/questao\/(?:nq)?-?(\d{6,8})\/?$/i))return Response.redirect(SITE+'/questao/NQ'+x[1],301);
    else if(x=u.pathname.match(/^\/prova\/([a-z0-9-]{3,120})$/))r=await prova(x[1]);
    else if(x=u.pathname.match(/^\/prova\/([a-z0-9-]{3,120})(?:\/|\.html)$/))return Response.redirect(SITE+'/prova/'+x[1],301);
    else if(/^\/(?:questao|prova)\/?$/.test(u.pathname))return Response.redirect(SITE+'/questoes-de-concurso/',301);
    else r=naoTem();
    if(casa&&r.status===200)ctx.waitUntil(casa.put(chave,r.clone()));
    return r
  }catch(e){console.log('erro',u.pathname,String(e).slice(0,200));return new Response('Não deu para abrir a questão agora. Tente de novo em alguns minutos.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Retry-After':'120','Cache-Control':'no-store'}})}
}};
