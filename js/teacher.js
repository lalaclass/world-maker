// 선생님 페이지: 학생이 보낸 사진을 날짜별로 모아 본다
firebase.initializeApp({apiKey:'AIzaSyAhg3BDuDCz-AfRtS87De1hv8gfZgzmCv8',authDomain:'turtle-coding.firebaseapp.com',projectId:'turtle-coding',appId:'1:198857698614:web:d9efa609440752a848d797'});
const auth=firebase.auth(),db=firebase.firestore(),COL=db.collection('worldshots'),$=q=>document.querySelector(q),STEP=150;
const el=(tag,o={},...kids)=>{const e=Object.assign(document.createElement(tag),o);e.append(...kids);return e;};
const pic=u=>typeof u==='string'&&/^data:image\/jpeg;base64,/.test(u)?u:'';
let shots=[],shown=[],g=0,c=0,max=STEP,stop=null,open=null;const full=new Map();
const who=s=>`${s.g}학년 ${s.c}반 ${s.n}번`,when=s=>s.at?.toDate?.()||new Date(),two=n=>String(n).padStart(2,'0'),time=d=>`${two(d.getHours())}:${two(d.getMinutes())}`;
const day=d=>`${d.getFullYear()}년 ${d.getMonth()+1}월 ${d.getDate()}일 ${'일월화수목금토'[d.getDay()]}요일`;
$('#login').onsubmit=async e=>{e.preventDefault();$('#err').textContent='';try{await auth.signInWithEmailAndPassword($('#user').value.trim()+'@turtle-coding.local',$('#pw').value);$('#pw').value='';}catch{$('#err').textContent='로그인하지 못했어요. 이름과 비밀번호를 확인해 주세요.';}};
$('#out').onclick=()=>auth.signOut();
auth.onAuthStateChanged(u=>{$('#login').hidden=!!u;$('main').hidden=$('#out').hidden=!u;stop?.();stop=null;shots=[];full.clear();shut();if(u)watch();});
// 켜 두면 새로 보낸 사진이 저절로 나타난다
function watch(){stop?.();stop=COL.orderBy('at','desc').limit(max).onSnapshot(q=>{shots=q.docs.map(d=>({id:d.id,...d.data({serverTimestamps:'estimate'})}));draw();if(open&&!shots.some(s=>s.id===open))shut();},e=>{$('#list').replaceChildren(el('p',{className:'empty',textContent:`사진을 불러오지 못했어요 (${e.code}). F5를 눌러 주세요.`}));});}
function chips(name,list,now,set){const all=[0,...list].map(v=>{const b=el('button',{textContent:v?v+name:'전체',className:v===now?'on':''});b.onclick=()=>{set(v);draw();};return b;});return[el('b',{textContent:name}),...all,el('i')];}
const uniq=a=>[...new Set(a)].sort((x,y)=>x-y);
function draw(){
  if(g&&!shots.some(s=>s.g===g))g=c=0;const inG=shots.filter(s=>!g||s.g===g);if(c&&!inG.some(s=>s.c===c))c=0;shown=inG.filter(s=>!c||s.c===c);
  const wipe=el('button',{className:'line end',textContent:`지금 보이는 ${shown.length}장 모두 지우기`});wipe.onclick=async()=>{const L=[...shown];if(confirm(`지금 보이는 사진 ${L.length}장을 모두 지울까요? 되돌릴 수 없어요.`))await erase(L);};
  $('#bar').replaceChildren(...(shots.length?[...chips('학년',uniq(shots.map(s=>s.g)),g,v=>{g=v;c=0;}),...chips('반',uniq(inG.map(s=>s.c)),c,v=>c=v),wipe]:[]));
  const days=new Map();for(const s of shown){const k=day(when(s));days.has(k)?days.get(k).push(s):days.set(k,[s]);}
  $('#list').replaceChildren(...(shown.length?[...days].flatMap(([k,L])=>[el('h2',{},k+' ',el('small',{textContent:L.length+'장'})),el('div',{className:'gal'},...L.map(s=>{const b=el('button',{className:'t'},el('img',{src:pic(s.thumb),alt:''}),el('span',{},`${who(s)} ${s.name||''}`,el('small',{textContent:time(when(s))})),el('em',{textContent:s.title||''}));b.onclick=()=>show(s.id);return b;}))]):[el('p',{className:'empty',textContent:'아직 받은 사진이 없어요. 학생이 보내면 여기에 저절로 나타나요.'})]));
  $('#more').hidden=shots.length<max;
  if(open)arrows();
}
$('#more').onclick=()=>{max+=STEP;watch();};
function arrows(){const i=shown.findIndex(s=>s.id===open);$('#prev').disabled=i<=0;$('#next').disabled=i<0||i>=shown.length-1;return i;}
async function show(id){const s=shots.find(x=>x.id===id);if(!s)return;open=id;$('#view').hidden=false;$('#view h3').textContent=`${who(s)} ${s.name||''} · ${s.title||''}`;const im=$('#view img');im.src=full.get(id)||pic(s.thumb);im.style.width=im.style.height='100%';im.style.objectFit='contain';arrows();$('#close').focus({preventScroll:true});
  if(!full.has(id))try{const d=await COL.doc(id).collection('full').doc('img').get(),u=pic(d.data()?.img);if(u){full.set(id,u);if(open===id)im.src=u;}}catch(e){console.warn(e);}}
function shut(){open=null;$('#view').hidden=true;}
const move=k=>{const s=shown[arrows()+k];if(s)show(s.id);};
$('#prev').onclick=()=>move(-1);$('#next').onclick=()=>move(1);$('#close').onclick=shut;$('#view').onclick=e=>{if(e.target===$('#view')||e.target.className==='pic')shut();};
$('#save').onclick=()=>{const s=shots.find(x=>x.id===open);if(!s)return;const d=when(s);el('a',{href:full.get(open)||pic(s.thumb),download:`${s.g}학년${s.c}반${s.n}번_${(s.name||'').replace(/[\\/:*?"<>|]/g,'')}_${two(d.getMonth()+1)}${two(d.getDate())}_${time(d).replace(':','')}.jpg`}).click();};
$('#del').onclick=async()=>{const s=shots.find(x=>x.id===open);if(s&&confirm(`${who(s)} ${s.name||''} 사진을 지울까요? 되돌릴 수 없어요.`)){const n=shown[arrows()+1]||shown[arrows()-1];if(await erase([s]))n?show(n.id):shut();}};
// 작은 그림과 큰 사진을 함께 지운다
async function erase(L){try{for(let i=0;i<L.length;i+=200){const b=db.batch();for(const s of L.slice(i,i+200)){b.delete(COL.doc(s.id).collection('full').doc('img'));b.delete(COL.doc(s.id));full.delete(s.id);}await b.commit();}return true;}catch(e){alert(`지우지 못했어요 (${e.code||e.message})`);return false;}}
addEventListener('keydown',e=>{if(!open)return;if(e.key==='Escape')shut();if(e.key==='ArrowLeft')move(-1);if(e.key==='ArrowRight')move(1);});
