/* Conta do Nomeação: entrar, criar, recuperar a senha, sair e excluir. As senhas ficam só no Google (Firebase); o site nunca as guarda. */
const V='12.7.0',B=`https://www.gstatic.com/firebasejs/${V}/`;
const CHEFE='SdiVznX5XvV6LlJRKBtx014R8BH3';
export async function abre(CFG){
 const[{initializeApp},A,F]=await Promise.all([import(B+'firebase-app.js'),import(B+'firebase-auth.js'),import(B+'firebase-firestore.js')]);
 const ap=initializeApp(CFG),au=A.getAuth(ap),db=F.getFirestore(ap);au.languageCode='pt-BR';
 const d=(...p)=>F.doc(db,...p),E={'auth/invalid-credential':'E-mail ou senha não conferem.','auth/wrong-password':'E-mail ou senha não conferem.','auth/user-not-found':'E-mail ou senha não conferem.','auth/email-already-in-use':'Já existe uma conta com este e-mail. Entre ou recupere a senha.','auth/weak-password':'Use uma senha com pelo menos 8 caracteres.','auth/invalid-email':'Confira o e-mail digitado.','auth/too-many-requests':'Muitas tentativas. Espere alguns minutos e tente de novo.','auth/network-request-failed':'Sem conexão. Confira a internet.','auth/popup-closed-by-user':'','auth/cancelled-popup-request':'','auth/requires-recent-login':'Por segurança, entre de novo antes de excluir a conta.'};
 const erro=e=>{const t=E[e?.code];throw new Error(t===undefined?'Não deu certo agora. Tente de novo em instantes.':t)};
 const perfil=async(u,nome,termos)=>{const r=d('usuarios',u.uid),s=await F.getDoc(r);if(!s.exists())await F.setDoc(r,{nome:(nome||u.displayName||'Aluno').trim().slice(0,80),criado:F.serverTimestamp(),termos});return s.data()||{nome:nome||u.displayName||'Aluno'}};
 const N={
  ouvir:f=>A.onAuthStateChanged(au,async u=>{if(!u)return f(null);let nome=u.displayName||'',ate=0,equipe=false,bolsa=false,foto='',pago=false;try{const[p,a,t,g]=await Promise.all([F.getDoc(d('usuarios',u.uid)),F.getDoc(d('acesso',u.uid)),u.getIdTokenResult(),F.getDoc(d('perfis',u.uid)).catch(()=>null)]);foto=g?.data()?.foto||'';nome=p.data()?.nome||nome;ate=a.data()?.ate?.toMillis?.()||0;bolsa=!!a.data()?.bolsa;pago=a.data()?.cortesia===false&&ate>Date.now();equipe=!!t.claims.equipe}catch(e){}f({id:u.uid,email:u.email,nome,foto,conf:u.emailVerified,pago,criada:+new Date(u.metadata.creationTime)||0,ate,bolsa,equipe,chefe:u.uid===CHEFE,ativo:equipe||ate>Date.now(),senha:u.providerData.some(p=>p.providerId==='password')})}),
  entrar:(e,s)=>A.signInWithEmailAndPassword(au,e,s).catch(erro),
  criar:async(n,e,s,termos)=>{try{const r=await A.createUserWithEmailAndPassword(au,e,s);await A.updateProfile(r.user,{displayName:n});await perfil(r.user,n,termos);await A.sendEmailVerification(r.user)}catch(x){erro(x)}},
  google:async termos=>{try{const r=await A.signInWithPopup(au,new A.GoogleAuthProvider());await perfil(r.user,(r.user.displayName||'').split(' ')[0],termos)}catch(x){erro(x)}},
  esqueci:e=>A.sendPasswordResetEmail(au,e).catch(x=>{if(x.code!=='auth/user-not-found')erro(x)}),
  reenviar:()=>A.sendEmailVerification(au.currentUser).catch(erro),
  ficha:()=>au.currentUser.getIdToken(),
  conferi:async()=>{await au.currentUser.reload();await au.currentUser.getIdToken(true);return au.currentUser.emailVerified},
  nome:n=>F.updateDoc(d('usuarios',au.currentUser.uid),{nome:n.trim().slice(0,80)}).catch(erro),
  /* foto do perfil: já chega aqui recortada e pequena; vazia apaga */
  foto:j=>(j?F.setDoc(d('perfis',au.currentUser.uid),{foto:j}):F.deleteDoc(d('perfis',au.currentUser.uid))).catch(erro),
  fotoDe:async id=>(await F.getDoc(d('perfis',id))).data()?.foto||'',
  sair:()=>A.signOut(au),
  /* só a conta do dono consegue contar (regra do banco); traz números, não traz pessoas */
  numeros:async h=>{const c=async q=>(await F.getCountFromServer(q)).data().count,U=F.collection(db,'usuarios'),T=x=>F.Timestamp.fromMillis(x),[total,hoje,sem,a]=await Promise.all([c(U),c(F.query(U,F.where('criado','>=',T(h)))),c(F.query(U,F.where('criado','>=',T(h-6*864e5)))),c(F.query(F.collection(db,'acesso'),F.where('ate','>',T(Date.now()))))]);const d=await F.getDoc(F.doc(db,'acesso',CHEFE)),g=await F.getDocs(F.query(F.collection(db,'acesso'),F.where('cortesia','==',true))),cort=g.docs.filter(x=>x.id!==CHEFE&&x.data().ate?.toMillis()>Date.now()).length;return{total,hoje,sem,cort,ass:Math.max(0,a-(d.exists()?1:0)-cort)}},
  /* apaga tudo o que é da pessoa antes de apagar a conta */
  excluir:async s=>{const u=au.currentUser;try{if(u.providerData.some(p=>p.providerId==='password'))await A.reauthenticateWithCredential(u,A.EmailAuthProvider.credential(u.email,s));else await A.reauthenticateWithPopup(u,new A.GoogleAuthProvider());
   const L=[];for(const p of['marcas','tinta','progresso'])L.push(...(await F.getDocs(F.collection(db,'usuarios',u.uid,p))).docs);L.push(...(await F.getDocs(F.query(F.collection(db,'comentarios'),F.where('uid','==',u.uid))).catch(()=>({docs:[]}))).docs);
   while(L.length){const w=F.writeBatch(db);L.splice(0,400).forEach(x=>w.delete(x.ref));await w.commit()}{const w=F.writeBatch(db);w.delete(d('usuarios',u.uid));w.delete(d('perfis',u.uid));w.delete(d('usuarios',u.uid,'livre','cota'));await w.commit()}await A.deleteUser(u)}catch(x){erro(x)}},
  /* marcações: um documento por lei (ou por grupo de 100 artigos), para gastar poucas leituras */
  marcas:id=>{const c=F.collection(db,'usuarios',id,'marcas'),g=k=>{if(k[1]==='~')return k.replace(/-\d+$/,'').slice(0,120);const i=k.indexOf('-'),n=parseInt(k.slice(i+1));return k.slice(0,i)+'.'+(n>=0?Math.floor(n/100):'x')};
   return{doc:k=>({set:x=>F.setDoc(F.doc(c,g(k)),{i:{[k]:x.m?.length||x.nota||x.mk?x:F.deleteField()}},{merge:true})}),onSnapshot:(f,e)=>F.onSnapshot(c,s=>f({docs:s.docs.flatMap(z=>Object.values(z.data().i||{}).map(v=>({data:()=>v}))),metadata:s.metadata}),e)}},
  /* conta grátis: uma resposta por vez, numa operação só; repetir a mesma questão no mesmo dia não desconta de novo */
  uso:async()=>(await F.getDoc(d('usuarios',au.currentUser.uid,'livre','cota'))).data()||null,
  cota:(q,dia,max)=>F.runTransaction(db,async t=>{const r=d('usuarios',au.currentUser.uid,'livre','cota'),x=(await t.get(r)).data(),l=x?.d===dia?x.q:[];if(l.includes(q))return{d:dia,n:l.length};if(l.length>=max)throw{fim:1};const n={d:dia,q:[...l,q],n:l.length+1};t.set(r,n);return{d:dia,n:n.n}}),
  progresso:id=>({le:async()=>(await F.getDoc(d('usuarios',id,'progresso','questoes'))).data()?.j||null,grava:j=>F.setDoc(d('usuarios',id,'progresso','questoes'),{j,at:Date.now()})}),
  coment:{ouvir:(q,f,e)=>F.onSnapshot(F.query(F.collection(db,'comentarios'),F.where('q','==',q)),s=>f(s.docs.map(x=>({i:x.id,...x.data(),d:x.data().d?.toMillis?.()||Date.now()}))),e),
   cria:(q,pai,t,nome)=>F.addDoc(F.collection(db,'comentarios'),{q,pai,uid:au.currentUser.uid,nome,t,d:F.serverTimestamp(),uteis:[]}),
   edita:(i,t)=>F.updateDoc(d('comentarios',i),{t,ed:F.serverTimestamp()}),
   util:(i,s)=>F.updateDoc(d('comentarios',i),{uteis:s?F.arrayUnion(au.currentUser.uid):F.arrayRemove(au.currentUser.uid)}),
   tira:i=>F.deleteDoc(d('comentarios',i))},
  avisa:(tipo,alvo,t)=>F.addDoc(F.collection(db,'avisos'),{tipo,alvo,uid:au.currentUser.uid,t,d:F.serverTimestamp()})
 };return N}
