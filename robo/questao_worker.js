/* Nomeação Concursos: uma página para cada questão, montada na hora com os arquivos do site.
   /questao/NQ967648            a questão
   /prova/<prova>               a prova, com todas as questões
   /questao/mapa-2026-1.xml     lista para o Google (quem lista os mapas é o /sitemap-nq.xml do site)
   /legislacao/cf/artigo-37     o artigo (e /legislacao/cf/artigo-5/inciso-xi, /legislacao/sumulas-stf/sumula-473, /legislacao/temas-stf/tema-725)
   /julgado/stj-022104          o julgado, com a parte pública
   /previa/...png               imagem 1200 x 630 de cada endereço, juntando as faixas que o robo/compartilha.py deixa prontas em og/
   /m/e e /m/ver                contagem de compartilhamentos: só números por dia, sem nada sobre quem compartilhou */
const SITE='https://nomeacaoconcursos.com.br',IMQ='https://eco-forecast.github.io/nomeacao-imagens/',PARTE=10000,DIA=86400;
const E=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=async c=>{const r=await fetch(SITE+c,{cf:{cacheEverything:true,cacheTtlByStatus:{'200-299':7200,'404':60,'500-599':0}}});if(r.status===404)return null;if(!r.ok)throw new Error(c+' '+r.status);return r.json()};
const corta=(s,n)=>{s=String(s||'').replace(/\s+/g,' ').trim();if(s.length<=n)return s;const c=s.slice(0,n-1),i=c.lastIndexOf(' ');return c.slice(0,i>n*.6?i:n-1).replace(/[\s,;:.]+$/,'')+'…'};
/* o texto como no caderno: linha em branco abre parágrafo */
const txt=s=>String(s||'').split(/\n{2,}/).map(p=>p.trim()).filter(Boolean).map(p=>`<p>${E(p).replace(/\n/g,'<br>')}</p>`).join('');
const https=u=>/^https:\/\//.test(u||'')?E(u):'';
const EPOCA=q=>{const a=q.ano,m=q.m||'',s=q.s||'';const r=s.startsWith('Improbidade')&&a<2022?'à mudança da Lei de Improbidade, de 2021':/^(Licitações|Contratos administrativos)/.test(s)&&a<2022?'à nova Lei de Licitações, de 2021':m==='Direito Processual Civil'&&a<2016?'ao Código de Processo Civil de 2015':m==='Direito do Trabalho'&&a<2018?'à reforma trabalhista de 2017':m==='Direito Previdenciário'&&a<2020?'à reforma da Previdência de 2019':/^(Direito Processual Penal|Direito Penal|Legislação Penal Especial)$/.test(m)&&a<2020?'ao Pacote Anticrime, de 2019':'';return r?`<p class="aviso">Prova de ${a}, anterior ${r}.</p>`:''};

function pagina({url,tit,desc,trilha,corpo,fora,base,img,cmp,can}){
  const mi=[['Início','/'],base||['Questões de concurso','/questoes-de-concurso/'],...trilha],im=SITE+(img||'/og/site.png');
  const ld=JSON.stringify({'@context':'https://schema.org','@type':'BreadcrumbList',itemListElement:mi.map(([n,u],i)=>({'@type':'ListItem',position:i+1,name:n,item:SITE+u}))}).replace(/</g,'\\u003c');
  const migalha=mi.map(([n,u],i)=>i<mi.length-1?`<a href="${E(u)}">${E(n)}</a>`:E(n)).join(' / ');
  return `<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><script>/^#(v|j|q)-/.test(location.hash)&&location.replace('/'+location.hash)</script><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${E(tit)}</title>
<meta name="description" content="${E(desc)}">
${fora?'<meta name="robots" content="noindex,follow">':''}${url?`<link rel="canonical" href="${E(can||url)}"><meta property="og:url" content="${E(url)}">`:''}
<meta property="og:title" content="${E(tit)}"><meta property="og:description" content="${E(desc)}"><meta property="og:site_name" content="Nomeação Concursos"><meta property="og:type" content="article"><meta property="og:locale" content="pt_BR">
<meta property="og:image" content="${E(im)}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="${E(tit)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="${E(im)}">
<script type="application/ld+json">${ld}</script>
<link rel="icon" href="/icone.svg"><link rel="apple-touch-icon" href="/icone-180.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,700&amp;family=Public+Sans:wght@400;600;700;800&amp;display=swap">
<link rel="stylesheet" href="/vade-mecum/estilo.css"><style>
.qx h1{font-size:clamp(26px,4vw,36px)}.dq{color:var(--mut);margin:0 0 18px}.enun p,.apo p{margin:12px 0;overflow-wrap:anywhere}.apo{border-left:4px solid var(--line);padding-left:16px;margin:16px 0}
.enun{font-size:17px}.alts{list-style:upper-alpha;padding-left:28px;margin:16px 0}.alts li{margin:10px 0;padding-left:6px;overflow-wrap:anywhere}.qx img{max-width:100%;height:auto;display:block;margin:16px 0;background:#fff;border-radius:4px}
.bt{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 8px}.nn{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.nn a,.nn b{min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--line);border-radius:4px;text-decoration:none}.nn b{background:var(--rub);color:#fff}.aviso{margin:12px 0}.li.qp{grid-template-columns:1fr;max-width:820px}.li .tr{display:block;color:var(--ink);margin-top:3px;overflow-wrap:anywhere}.li.qp b+span{margin-left:0}

.lz{font-size:18px;line-height:1.6;max-width:76ch}.lz p{margin:10px 0;overflow-wrap:anywhere}.lz .alvo{background:color-mix(in srgb,var(--gold) 26%,transparent);border-left:4px solid var(--gold);padding:6px 12px;border-radius:2px}.tese{border-left:4px solid var(--gold);padding:2px 0 2px 18px;margin:18px 0;font-size:19px;line-height:1.55;max-width:76ch}
.cmp{display:flex;flex-wrap:wrap;gap:2px 20px;margin:18px 0 6px;border-top:1px solid var(--line);padding-top:6px}.cmp button{display:inline-flex;align-items:center;gap:8px;min-height:44px;border:0;background:none;padding:0;font:600 15px/1.2 "Public Sans",Arial,sans-serif;color:var(--link);cursor:pointer}.cmp button:hover span{text-decoration:underline}.cmp svg{width:20px;height:20px;flex:none}
.cta{background:var(--rub);color:#fff;border-radius:6px;padding:24px;margin:30px 0;max-width:76ch}.cta h2{color:#fff;margin:0 0 8px;font-size:25px}.cta p{margin:0 0 16px}.cta .go{background:var(--gold);color:#2a1016}.cta[hidden]{display:none}
</style></head><body>
<header><div class="w"><a class="logo" href="/">Nomeação<small>Concursos</small></a><nav aria-label="Principal"><a href="/vade-mecum/">Vade-mécum</a><a href="/concursos/">Concursos</a><a href="/questoes-de-concurso/">Questões</a><a href="/jurisprudencia">Jurisprudência</a></nav></div></header>
<main><div class="w"><p class="mi">${migalha}</p>
${corpo}
</div></main>${cmp?`<script>${SCR(cmp)}</script>`:''}
<footer><div class="w"><div><a class="logo" href="/">Nomeação<small>Concursos</small></a></div><div><h3>Consultar</h3><a href="/vade-mecum/">Vade-mécum</a><a href="/vade-mecum/constituicao-federal">Constituição Federal</a><a href="/vade-mecum/codigo-penal">Código Penal</a><a href="/vade-mecum/codigo-civil">Código Civil</a></div><div><h3>Concursos</h3><a href="/concursos/">Editais abertos</a><a href="/questoes-de-concurso/">Questões de concurso</a><a href="/jurisprudencia">Jurisprudência</a><a href="/termos/">Termos de uso</a><a href="/privacidade/">Privacidade</a></div></div></footer>
</body></html>`}

/* compartilhar: a mensagem do WhatsApp, os botões e o convite para a conta grátis */
const SLG='Nomeação Concursos\nDo primeiro artigo até a nomeação.',IC={z:'M4 20l1.2-4.1A8 8 0 1 1 8.3 19zM9 8.6c0 3.4 3 6.4 6.4 6.4l.9-1.8-2.2-1.1-.9.9c-1-.4-1.9-1.3-2.3-2.3l.9-.9L10.700 7.700z',l:'M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.700-5.700L12 7M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.700 5.700L12 17',t:'M8 8h11v12H8zM5 16V4h11',n:'M12 15V4M8 7l4-4 4 4M6 11H5v9h14v-9h-1'},
 BOT=(x,tx)=>`<div class="cmp" role="group" aria-label="Compartilhar">${[['z','WhatsApp'],['l','Copiar link'],...(tx?[['t',tx]]:[]),['n','Compartilhar']].map(([k,n])=>`<button type="button" data-c="${k}"${k==='n'?' hidden':''}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${IC[k]}"/></svg><span>${n}</span></button>`).join('')}</div>`,
 CTA=`<aside class="cta" id="cta"><h2>Continue estudando gratuitamente no Nomeação Concursos.</h2><p>Vade-mécum completo, editais, jurisprudência e 10 questões por dia, sem pagar nada.</p><a class="go" href="/#conta-criar">CRIAR CONTA GRÁTIS</a></aside>`,
 SCR=c=>`(()=>{const C=${JSON.stringify(c).replace(/</g,'\\u003c')},U=k=>C.u+'?c='+k,M=(e)=>{try{navigator.sendBeacon('/m/e',JSON.stringify({e,t:C.t,i:C.i}))}catch(x){}},S=(b,t)=>{const s=b.querySelector('span'),a=s.textContent;s.textContent=t;setTimeout(()=>s.textContent=a,2500)},K=async(b,x,ok,e)=>{try{await navigator.clipboard.writeText(x);S(b,ok);M(e)}catch(r){prompt('Copie aqui:',x)}};
try{const q=new URLSearchParams(location.search).get('c');if(q){M('acesso');localStorage.setItem('nomeacao-origem',JSON.stringify({t:C.t,i:C.i,d:Date.now()}));history.replaceState(null,'',location.pathname+location.hash)}if(localStorage.getItem('nomeacao-conta')==='1')document.getElementById('cta').hidden=true}catch(x){}
document.getElementById('alvo')?.scrollIntoView({block:'center'});
const n=document.querySelector('[data-c=n]');if(n&&navigator.share)n.hidden=false;
document.addEventListener('click',e=>{const b=e.target.closest('[data-c]');if(!b)return;const k=b.dataset.c;if(k==='z'){M('zap');open('https://api.whatsapp.com/send?text='+encodeURIComponent(C.m.replace('{u}',U('z'))),'_blank','noopener')}else if(k==='l')K(b,U('l'),'Link copiado','copia');else if(k==='t')K(b,C.x+'\\n\\n'+C.u,'Texto copiado','texto');else navigator.share({title:C.n,text:C.n,url:U('n')}).then(()=>M('nativo'),()=>{})})})()`;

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
<p class="bt"><a class="go" href="/#q-NQ${num}">Responder e ver o gabarito</a></p>${BOT()}</article>${CTA}
${ant||pro?`<p class="bt">${ant?`<a class="alt" href="${url(b+ant)}">Questão anterior</a>`:''}${pro?`<a class="alt" href="${url(b+pro)}">Próxima questão</a>`:''}</p>`:''}
${irm.length?`<h2>Mesmo ${s[0]?'assunto':'conteúdo'} nesta prova</h2><p class="nn">${irm.map(x=>`<a href="${url(b+x)}">${x}</a>`).join('')}</p>`:''}
<h2>Todas as questões desta prova</h2><p><a href="/prova/${E(p.arq)}">${E([p.org,p.cargo,p.ano].filter(Boolean).join(', '))}</a></p><p class="nn">${p.n.map(x=>x===n?`<b aria-current="page">${x}</b>`:`<a href="${url(b+x)}">${x}</a>`).join('')}</p>
<h2>Mais questões</h2><ul class="li">${[m[1]&&[m[1],m[0]],s[1]&&[s[1],s[0]],p.lb&&[p.lb,'Provas da banca '+p.banca],p.lc&&[p.lc,p.car],p.lu&&[p.lu,p.uf==='Nacional'?'Órgãos nacionais':p.uf]].filter(Boolean).map(([u,t])=>`<li><a href="/questoes-de-concurso/${E(u)}"><b>${E(t)}</b></a></li>`).join('')}</ul>`;
  const tem=corta(`${nm||'Questão'}${s[0]?': '+s[0]:''}`,60),cab=`Questão NQ${num} — ${p.banca}, ${p.ano}`;
  return resp(pagina({img:`/previa/q/${num}.png`,cmp:{t:'q',i:'nq'+num,u:SITE+url(num),n:`${cab}: ${nm||p.org}`,m:`📝 *${cab}*\n${[nm,p.org,p.cargo].filter(Boolean).join(', ')}\n\n“${corta(q.q,220)}”\n\n✅ Responda e confira o gabarito no site.\n\n🔗 {u}\n\n${SLG}`},url:SITE+url(mesma||num),tit:corta(`${tem}. ${p.banca} ${p.ano}, ${p.org}, ${p.cargo} (NQ${num})`,130),desc:corta(q.q,155),trilha:[...(m[1]?[[m[0],'/questoes-de-concurso/'+m[1]]]:[]),['NQ'+num,url(num)]],corpo,fora:p.x?.includes(n)}))}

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

/* ---------- legislação: um endereço para cada artigo, parágrafo e inciso ---------- */
const FIXO={sstf:'sumulas-stf',sv:'sumulas-vinculantes',sstj:'sumulas-stj',stst:'sumulas-tst',stse:'sumulas-tse',sstm:'sumulas-stm',tstf:'temas-stf',tstj:'temas-stj',iacstj:'iac-stj',puilstj:'puil-stj'},
 TIPO=[['rcnj','resolucao-cnj-'],['pcnj','provimento-cnj-'],['lc','lei-complementar-'],['dl','decreto-lei-'],['ec','emenda-constitucional-'],['mp','medida-provisoria-'],['l','lei-'],['d','decreto-']],
 sl=i=>{if(FIXO[i])return FIXO[i];for(const[a,b]of TIPO)if(new RegExp('^'+a+'\\d+$').test(i))return b+i.slice(a.length);return i},
 idL=s=>{for(const k in FIXO)if(FIXO[k]===s)return k;for(const[a,b]of TIPO)if(s.startsWith(b)&&/^\d+$/.test(s.slice(b.length)))return a+s.slice(b.length);return s},
 seg=(l,n)=>/^\d/.test(n)?l.tipo+'-'+n.toLowerCase():n.toLowerCase(),chv=n=>/^\d/.test(n)?Math.floor(parseInt(n)/20):'x',
 ord1=n=>n.replace(/^(\d+)(\d{3})/,'$1.$2'),ordi=n=>ord1(n).replace(/^(\d)(?=-|$)/,'$1º'),dt=d=>String(d||'').slice(0,10).split('-').reverse().join('/'),mil=n=>String(n).replace(/\B(?=(\d{3})+$)/g,'.'),
 DOL=n=>(/^(Súmulas|Orientações|Teses|Leis|Emendas|Disposições|Normas|Regras)/.test(n)?'das ':/^(Temas|Precedentes|Princípios)/.test(n)?'dos ':/^(Código|Estatuto|Decreto|Regimento|Ato|Regulamento|Pacto|Tratado|Protocolo|Programa|Plano|Marco|Provimento)/.test(n)?'do ':'da ')+n,
 rotN=(l,a)=>{const n=String(a.n);return /^\D/.test(n)?a.r||n:l.tipo==='artigo'?'Art. '+ordi(n):{sumula:/Vinculante/.test(l.sigla)?'Súmula Vinculante':'Súmula',tema:'Tema',iac:'IAC',puil:'PUIL',precedente:'Precedente Normativo',orientacao:'OJ'}[l.tipo]+' '+ord1(n)},
 nomL=l=>l.tipo==='sum'||l.tipo&&l.tipo!=='artigo'||/^(Código|Estatuto|Constituição|Consolidação|Disposições|Lei |Regulamento|Regimento|Marco|Pacto|Protocolo|Convenção|Tratado|Carta das Nações|Declaração Universal|Provimento)/.test(l.nome)||!/^(Lei|LC|EC|Decreto|Decreto-lei|Medida Provisória|Resolução CNJ|Provimento CNJ|Instrução Normativa TST) \d/.test(l.sigla)?l.nome:`${l.sigla}${/\)$/.test(l.sigla)?', '+l.nome:` (${l.nome})`}`,
 deL=l=>l.tipo==='artigo'?DOL(nomL(l)):(x=>x?'do '+x[0]:DOL(l.nome))(/(STF|STJ|TST|TSE|STM)$/.exec(l.nome)),
 /* cada linha do artigo tem o seu lugar: § 2º, inciso I, alínea b */
 lugar=T=>{let p='',i='',P='',I='';return T.map(x=>{let m;if(m=/^§\s*(\d+)\s*[ºo°]?(-[A-Z])?/.exec(x)){p='paragrafo-'+m[1]+(m[2]||'').toLowerCase();P='§ '+m[1]+(+m[1]<10?'º':'')+(m[2]||'');i=I='';return[p,P]}if(/^Par[áa]grafo [úu]nico/i.test(x)){p='paragrafo-unico';P='parágrafo único';i=I='';return[p,P]}
  if(m=/^([IVXLCDM]+(?:-[A-Z])?)\s*[-–—]\s/.exec(x)){i='inciso-'+m[1].toLowerCase();I='inciso '+m[1];return[[p,i].filter(Boolean).join('-'),[P,I].filter(Boolean).join(', ')]}if((p||i)&&(m=/^([a-z])\)\s/.exec(x))||(m=/^([a-z])\)\s/.exec(x)))return[[p,i,'alinea-'+m[1]].filter(Boolean).join('-'),[P,I,`alínea ${m[1]}`].filter(Boolean).join(', ')];return null})},
 semN=x=>x.replace(/^Art\.?\s*[\d.]+\s*[ºo°]?(?:-[A-Z]+)?\s*[.–-]?\s*/,'').replace(/\s*\((?:Reda[cç]|Inclu[ií]d|Revogad|Vide|Vig[eê]nc|Renumerad|Regulament|Produ[cç]|Acrescid|Promulga)[^()]*(?:\([^()]*\)[^()]*)*\)/gi,'').trim(),
 NTL=/\((?:Reda[cç]|Inclu[ií]d|Revogad|Vide|Vig[eê]nc|Renumerad|Regulament|Produ[cç]|Acrescid|Suprimid|Promulga|Express|Mantid|Alterad|Inserid|Ver |Artigo incl)[^()]*(?:\([^()]*\)[^()]*)*\)/gi,
 linhas=(T,alvo)=>{let o='',tb=[];const fe=()=>{if(tb.length)o+=`<div class="tb"><table>${tb.map(x=>`<tr>${x.split('¦').slice(1,-1).map(c=>`<td>${E(c)}</td>`).join('')}</tr>`).join('')}</table></div>`;tb=[]};T.forEach((x,k)=>{if(x[0]==='¦'){tb.push(x);return}fe();if(x[0]==='#'){o+=`<p class="sub">${E(x.slice(1))}</p>`;return}let r='',i=0;for(const m of x.matchAll(NTL)){r+=E(x.slice(i,m.index))+`<span class="nt">${E(m[0])}</span>`;i=m.index+m[0].length}o+=`<p${k===alvo?' class="alvo" id="alvo"':''}>${r+E(x.slice(i))}</p>`});fe();return o},
 semT=x=>resp(pagina({tit:x+' não encontrado',desc:'Este endereço não existe no Nomeação Concursos.',base:['Vade-mécum','/vade-mecum/'],trilha:[['Não encontrado','/vade-mecum/']],fora:1,corpo:`<h1>${x} não encontrado</h1><p class="lead">Confira o endereço ou pesquise no vade-mécum.</p><p><a class="go" href="/vade-mecum/">Ver todas as leis</a></p>`}),404);
async function norma(s,a,d,cam){
  const id=idL(s);if(!/^[a-z0-9]{2,20}$/.test(id))return semT('Artigo');
  if(!a){const Z=await get('/robo/enderecos.json');return Z?.[id]?Response.redirect(SITE+'/vade-mecum/'+Z[id],301):semT('Norma')}
  const n=a.replace(/^(?:artigo|art|sumula|tema|iac|puil|precedente|orientacao)-(?=\d)/,'').replace(/\./g,''),B=await get(`/legislacao/d/${id}/${chv(n)}.json`),l=B?.l,x=B?.i?.[n];if(!x)return semT('Artigo');
  const T=x.t||[],LG=l.tipo==='artigo'?lugar(T):[],k=d?LG.findIndex(z=>z&&z[0]===d):-1,base=`/legislacao/${sl(id)}/${seg(l,String(x.n))}`,certo=base+(k>=0?'/'+d:'');if(cam!==certo)return Response.redirect(SITE+certo,301);
  const rt=rotN(l,x),no=`${rt}${k>=0?', '+LG[k][1]:''} ${deL(l)}`,app=`/#v-${id}-${n}`,tese=T.findIndex(z=>z[0]!=='#'&&z[0]!=='¦'),tr=semN(T[k>=0?k:tese<0?0:tese]||''),lk=z=>`/legislacao/${sl(id)}/${seg(l,z)}`,art=l.tipo==='artigo';
  const todo=T.filter(z=>z[0]!=='¦').map(z=>z.replace(/^#/,'')).join('\n'),tx=k>=0?`${T[k]}`:todo,[q,j]=[x.q,x.j],bt=BOT(0,art?k>=0?'Copiar trecho':'Copiar artigo':'Copiar texto');
  const corpo=`<article><h1>${E(no)}</h1>${x.r&&/^\d/.test(x.n)?`<p class="lead"><b>${E(x.r)}</b></p>`:''}${x.h?`<p class="mi" style="margin-top:-4px">${x.h.map(E).join('<br>')}</p>`:''}${todo.length>1800?bt:''}<div class="lz">${linhas(T,k)}</div>${x.novo?`<p class="aviso">${E(x.novo)}</p>`:''}${x.nota?`<p class="mi">${E(x.nota)}</p>`:''}
<p class="mi">Texto atualizado, conferido em ${dt(l.conf)}.</p>${todo.length>1800?'':bt}</article>
<p class="bt"><a class="go" href="${app}">Abrir no vade-mécum para grifar e anotar</a></p>
${j?`<h2>Jurisprudência</h2><ul class="li qp">${j[1].map(([c,t,o])=>`<li><a href="/julgado/${E(c)}"><b>${E(t)}</b><span>${E(o)}</span></a></li>`).join('')}</ul>${j[0]>j[1].length?`<p><a href="/#l-${id}-${n}">Ver os ${mil(j[0])} julgados sobre este artigo</a></p>`:''}`:''}
${q?`<h2>Questões</h2><ul class="li qp">${q[1].map(([c,o])=>`<li><a href="/questao/NQ${c}"><b>Questão NQ${c}</b><span>${E(o)}</span></a></li>`).join('')}</ul><p><a href="/#qa-${id}-${n}">${q[0]>1?`Resolver as ${mil(q[0])} questões`:'Resolver a questão'} ${art?'deste artigo':'deste enunciado'}</a></p>`:''}
${CTA}<p class="bt">${x.a?`<a class="alt" href="${lk(x.a)}">Anterior: ${E(rotN(l,{n:x.a}))}</a>`:''}${x.p?`<a class="alt" href="${lk(x.p)}">Próximo: ${E(rotN(l,{n:x.p}))}</a>`:''}</p>
<p><a href="/vade-mecum/${E(l.pag)}">${art?'Ler a norma inteira':'Ver a lista inteira'}: ${E(l.nome)}</a></p>`;
  const m=`⚖️ *${rt}${k>=0?', '+LG[k][1]:''} — ${art?nomL(l):(deL(l).replace(/^d[oae]s? /,''))}*\n\n“${corta(tr,220)}”\n\n📚 Leia ${art?'o artigo completo':'o texto completo'}, consulte a jurisprudência e resolva questões relacionadas.\n\n🔗 {u}\n\n${SLG}`;
  return resp(pagina({url:SITE+certo,can:SITE+base,img:`/previa/a/${id}/${n}.png`,tit:corta(no,70)+(no.length<46?': texto atualizado':'')+' | Nomeação',desc:corta(tr||todo,155),base:['Vade-mécum','/vade-mecum/'],trilha:[[l.nome,'/vade-mecum/'+l.pag],[rt+(k>=0?', '+LG[k][1]:''),certo]],corpo,cmp:{t:'v',i:`${id}-${n}`,u:SITE+certo,n:no,m,x:`${tx}\n\n(${art?nomL(l)+', '+rt.replace('Art.','art.')+(k>=0?', '+LG[k][1]:''):no})`}}))}
/* ---------- julgado: a parte pública ---------- */
const onde=k=>k.startsWith('stj')?k.replace(/\d\d$/,''):k.split('-').slice(0,2).join('-');
async function julgado(k){
  const g=(await get(`/julgado/d/${onde(k)}.json`))?.[k];if(!g)return semT('Julgado');const P=g.P||[g.p],T=g.T,tr=(g.d||[g.b||g.t||''])[0],url='/julgado/'+k,inf=`Informativo ${mil(g.e)} do ${T}`;
  const corpo=`<article><h1 style="font-size:clamp(26px,4vw,38px)">${E(g.tit)}</h1><p class="mi">${E(inf)}, de ${dt(g.D)}.${g.j?` Julgado em ${dt(g.j)}.`:''}${g.r?` ${g.r.map(E).join(', ')}.`:''}</p>${g.D<'2017'?`<p class="aviso">Julgado de ${g.D.slice(0,4)}. A lei ou o entendimento do tribunal pode ter mudado depois.</p>`:''}${g.s?`<p class="aviso">${E(g.s)}</p>`:''}
${g.d?`<h2>O que o tribunal decidiu</h2><div class="tese">${g.d.map(x=>`<p>${E(x)}</p>`).join('')}</div>`:''}${g.b?`<h2>Texto do informativo</h2><div class="lz">${txt(g.b)}</div>`:''}${g.t&&g.t.replace(/\.$/,'')!==g.tit?`<h2>Assunto</h2><p>${E(g.t)}</p>`:''}<h2>Processo</h2>${P.slice(0,12).map(x=>`<p>${E(x)}</p>`).join('')}${BOT(0,g.d?'Copiar tese':'')}</article>
<p class="bt"><a class="go" href="/#j-${E(k)}">Abrir o julgado completo</a></p>${g.c?'<p class="small">Com comentário: por que o tribunal decidiu assim, a doutrina e como cai na prova. Essa parte é do plano.</p>':''}
${g.l?.length?`<h2>Lei seca</h2><ul class="li">${g.l.slice(0,12).map(([l,a])=>`<li><a href="/legislacao/${E(sl(l))}/${/^\d/.test(a)&&!FIXO[l]?'artigo-':''}${E(String(a).toLowerCase())}"><b>Art. ${E(ordi(String(a)))}</b><span>${E(NOL(l))}</span></a></li>`).join('')}</ul>`:''}
${CTA}<p><a href="/informativos/${T.toLowerCase()}-${g.e}">Ver todos os julgados do ${E(inf)}</a></p>`;
  return resp(pagina({url:SITE+url,img:`/previa/j/${k}.png`,tit:corta(g.tit,90)+` | ${T}, Informativo ${mil(g.e)}`,desc:corta(tr,155),base:['Jurisprudência','/jurisprudencia'],trilha:[[`${T} ${mil(g.e)}`,`/informativos/${T.toLowerCase()}-${g.e}`],['Julgado',url]],corpo,cmp:{t:'j',i:k,u:SITE+url,n:corta(g.tit,110),m:`🏛️ *${corta(g.tit,140)}*\n${inf}\n\n“${corta((s=>/^“.*”\.?$/s.test(s)?s.replace(/^“|”(\.?)$/g,'$1'):s)(tr),260)}”\n\n📚 Leia o julgado, a lei e as questões sobre o tema.\n\n🔗 {u}\n\n${SLG}`,x:`${(g.d||[]).join('\n')}\n\n(${T}, ${P[0].replace(/\.$/,'')}, Informativo ${mil(g.e)})`}}))}
const NOL=i=>({cf:'Constituição Federal',adct:'ADCT',cc:'Código Civil',cpc:'Código de Processo Civil',cp:'Código Penal',cpp:'Código de Processo Penal',clt:'CLT',ctn:'Código Tributário Nacional',cdc:'Código de Defesa do Consumidor',ctb:'Código de Trânsito Brasileiro',ce:'Código Eleitoral',cpm:'Código Penal Militar',cppm:'Código de Processo Penal Militar',desarm:'Estatuto do Desarmamento'})[i]||(s=>s.replace(/^lei-complementar-/,'Lei Complementar ').replace(/^decreto-lei-/,'Decreto-lei ').replace(/^(lei|decreto)-/,(m,a)=>a[0].toUpperCase()+a.slice(1)+' ').replace(/\d{4,}$/,mil))(sl(i));
/* ---------- imagem de prévia: junta as faixas prontas; nada é desenhado aqui ---------- */
const bin=async c=>{const r=await fetch(SITE+c,{cf:{cacheEverything:true,cacheTtlByStatus:{'200-299':86400,'404':300,'500-599':0}}});return r.ok?new Uint8Array(await r.arrayBuffer()):null},
 slg=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,80).replace(/-$/,''),
 num_=async(t,n)=>{const k=t==='x'?'x':Math.floor(parseInt(n)/25),B=await get(`/og/n/${t}-${k}.json`),b=B?.b?.[n];return b?Uint8Array.from(atob(b),c=>c.charCodeAt(0)):null};
let CRC;const crc=u=>{CRC??=Int32Array.from({length:256},(_,n)=>{for(let k=0;k<8;k++)n=n&1?-306674912^n>>>1:n>>>1;return n});let c=-1;for(const x of u)c=CRC[(c^x)&255]^c>>>8;return(c^-1)>>>0};
const blc=(t,d)=>{const o=new Uint8Array(12+d.length),v=new DataView(o.buffer);v.setUint32(0,d.length);for(let i=0;i<4;i++)o[4+i]=t.charCodeAt(i);o.set(d,8);v.setUint32(8+d.length,crc(o.subarray(4,8+d.length)));return o},
 PAL=(()=>{const V=[95,5,34],B=[255,255,255],O=[244,201,90],C=[253,248,242],D=[224,172,53],o=[];for(const[a,b]of[[V,B],[V,O],[C,V],[V,D]])for(let i=0;i<16;i++)for(let k=0;k<3;k++)o.push(Math.round(a[k]+(b[k]-a[k])*i/15));return Uint8Array.from(o)})();
function junta(F){let a=1,b=0,h=0;const M=65521,N=[];for(const f of F){const v=new DataView(f.buffer,f.byteOffset),al=v.getUint32(0),ad=v.getUint32(4),n=al*1201,a2=ad&65535,b2=ad>>>16;b=(b+b2+(a-1)*(n%M))%M;a=(a+a2-1+M)%M;h+=al;N.push(f.subarray(8))}
  const I=new Uint8Array(13),v=new DataView(I.buffer);v.setUint32(0,1200);v.setUint32(4,h);I.set([8,3,0,0,0],8);const z=new Uint8Array(6);z[0]=3;new DataView(z.buffer).setUint32(2,(b*65536+a)>>>0);
  const P=[Uint8Array.of(137,80,78,71,13,10,26,10),blc('IHDR',I),blc('PLTE',PAL),blc('IDAT',Uint8Array.of(120,218)),...N,blc('IDAT',z),blc('IEND',new Uint8Array(0))],o=new Uint8Array(P.reduce((s,x)=>s+x.length,0));let i=0;for(const x of P){o.set(x,i);i+=x.length}return o}
async function previa(t,a,b){let F=[];const c=x=>bin(`/og/c/${x}.bin`);
  if(t==='a'){const B=await get(`/legislacao/d/${a}/${chv(b||'x')}.json`);if(!B?.i?.[b])return semT('Artigo');F=[c('topo'),num_(/^\d/.test(b)?B.l.tipo:'x',b),c('l-'+a),c('rod-lei')]}
  else if(t==='l')F=[c('topo'),c('vade'),c('l-'+a),c('rod-lei')];
  else if(t==='j'){const g=(await get(`/julgado/d/${onde(a)}.json`))?.[a];if(!g)return semT('Julgado');F=[c('topo'),num_('inf-'+g.T.toLowerCase(),String(g.e)),c('m-'+slg(g.r?.[0]||'Jurisprudência')).then(x=>x||c('m-jurisprudencia')),c('rod-jul')]}
  else if(t==='i'){const m=a.match(/^(st[fj])-(\d+)$/);if(!m)return semT('Informativo');F=[c('topo'),num_('inf-'+m[1],m[2]),c('m-jurisprudencia'),c('rod-inf')]}
  else{const n=+a,k=Math.floor((n-100001)/200),p=k>=0?(await get(`/questoes/nq/${Math.floor(k/50)}.json`))?.[k]:null;if(!p)return naoTem();const m=p.m[(p.q?.[n-100000-k*200]||[])[0]]?.[0];F=[c('topo'),c('questao'),c('q-'+slg(m||'')).then(x=>x||c('q-jurisprudencia')),c(`b-${slg(p.banca)}-${p.ano}`),c('rod-que')]}
  F=await Promise.all(F);if(F.some(x=>!x))return fetch(SITE+'/og/site.png');
  return new Response(junta(F),{headers:{'Content-Type':'image/png','Cache-Control':'public, max-age=86400','X-Content-Type-Options':'nosniff'}})}
/* ---------- contagem: quantas vezes cada conteúdo foi compartilhado, por dia. Não guarda quem foi, nem aparelho, nem endereço de internet ---------- */
const EV=['zap','copia','texto','nativo','acesso','cadastro','assinatura'],CHEFE='SdiVznX5XvV6LlJRKBtx014R8BH3',FBK='AIzaSyCyxjFyIe50saX-x0KIeZeStphxiBG-TSA',jso=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}});
async function conta(req,env,u){if(req.method!=='POST')return jso({erro:'não encontrado'},404);if(req.headers.get('Origin')!==SITE)return jso({erro:'origem'},403);const b=await req.json().catch(()=>({}));if(!env?.DB)return new Response(null,{status:204});
  const dia=n=>new Date(Date.now()-108e5-n*864e5).toISOString().slice(0,10);
  try{if(u.pathname==='/m/e'){if(!EV.includes(b.e)||!'vjqeli'.includes(b.t||'?')||!/^[a-z0-9-]{1,60}$/.test(b.i||''))return jso({erro:'dados'},400);
    await env.DB.prepare('INSERT INTO m(d,e,t,i,n) VALUES(?1,?2,?3,?4,1) ON CONFLICT(d,e,t,i) DO UPDATE SET n=n+1').bind(dia(0),b.e,b.t,b.i).run();return new Response(null,{status:204})}
   if(u.pathname==='/m/ver'){if(typeof b.t!=='string'||b.t.length<100||b.t.length>4000)return jso({erro:'Entre na sua conta.'},401);const r=await fetch('https://identitytoolkit.googleapis.com/v1/accounts:lookup?key='+FBK,{method:'POST',headers:{'Content-Type':'application/json',Referer:SITE+'/'},body:JSON.stringify({idToken:b.t})}),us=r.ok?(await r.json()).users?.[0]:null;if(us?.localId!==CHEFE)return jso({erro:'Só a conta do dono pode ver.'},403);
    const d=dia(Math.min(365,Math.max(1,+b.dias||30))-1),[a,c]=await env.DB.batch([env.DB.prepare('SELECT e,SUM(n) n FROM m WHERE d>=?1 GROUP BY e').bind(d),env.DB.prepare("SELECT t,i,SUM(CASE WHEN e IN('zap','copia','nativo') THEN n ELSE 0 END) s,SUM(CASE WHEN e='acesso' THEN n ELSE 0 END) a FROM m WHERE d>=?1 GROUP BY t,i ORDER BY s DESC,a DESC LIMIT 200").bind(d)]);
    return jso({tot:Object.fromEntries(a.results.map(x=>[x.e,x.n])),top:c.results})}
  }catch(x){console.log('contagem',String(x).slice(0,160));return new Response(null,{status:204})}
  return jso({erro:'não encontrado'},404)}

export default{async fetch(req,env,ctx){
  const u=new URL(req.url);if(req.method!=='GET'&&req.method!=='HEAD'&&!u.pathname.startsWith('/m/'))return new Response('',{status:405,headers:{Allow:'GET, HEAD'}});
  if(u.pathname.startsWith('/m/'))return conta(req,env,u);
  const casa=globalThis.caches?.default,chave=new Request(SITE+u.pathname+'?v=5');
  try{
    let x=u.pathname.match(/^\/questao\/mapa-(\d{4})-(\d{1,3})\.xml$/),r=casa&&await casa.match(chave);if(r)return r;
    if(x)r=await mapa(x[1],+x[2]);
    else if(x=u.pathname.match(/^\/questao\/NQ(\d{6,8})$/))r=await questao(+x[1]);
    else if(x=u.pathname.match(/^\/questao\/(?:nq)?-?(\d{6,8})\/?$/i))return Response.redirect(SITE+'/questao/NQ'+x[1],301);
    else if(x=u.pathname.match(/^\/prova\/([a-z0-9-]{3,120})$/))r=await prova(x[1]);
    else if(x=u.pathname.match(/^\/prova\/([a-z0-9-]{3,120})(?:\/|\.html)$/))return Response.redirect(SITE+'/prova/'+x[1],301);
    else if(/^\/(?:questao|prova)\/?$/.test(u.pathname))return Response.redirect(SITE+'/questoes-de-concurso/',301);
    else if(x=u.pathname.match(/^\/legislacao\/([a-z0-9-]{2,60})(?:\/([a-z0-9-]{1,40}))?(?:\/([a-z0-9-]{3,80}))?\/?$/i))r=await norma(x[1].toLowerCase(),x[2]?.toLowerCase(),x[3]?.toLowerCase(),u.pathname);
    else if(x=u.pathname.match(/^\/julgado\/(st[fj]-[0-9a-z-]{2,30})\/?$/i))r=await julgado(x[1].toLowerCase());
    else if(x=u.pathname.match(/^\/previa\/([aljqi])\/([a-z0-9-]{2,60})(?:\/([a-z0-9-]{1,40}))?\.png$/))r=await previa(x[1],x[2],x[3]);
    else if(/^\/(?:legislacao|julgado)\/?$/.test(u.pathname))return Response.redirect(SITE+(u.pathname[1]==='l'?'/vade-mecum/':'/jurisprudencia'),301);
    else r=naoTem();
    if(r.status===301||r.status===302)return r;
    if(casa&&r.status===200)ctx.waitUntil(casa.put(chave,r.clone()));
    return r
  }catch(e){console.log('erro',u.pathname,String(e).slice(0,200));return new Response('Não deu para abrir a questão agora. Tente de novo em alguns minutos.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Retry-After':'120','Cache-Control':'no-store'}})}
}};
