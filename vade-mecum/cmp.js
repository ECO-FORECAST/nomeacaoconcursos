(()=>{const M=document.querySelector('main'),D=M&&M.dataset;if(!D||!D.t)return;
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
