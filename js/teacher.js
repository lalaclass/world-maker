// 선생님 페이지: 학생이 보낸 사진을 날짜별로 모아 본다
firebase.initializeApp({apiKey:'AIzaSyAhg3BDuDCz-AfRtS87De1hv8gfZgzmCv8',authDomain:'turtle-coding.firebaseapp.com',projectId:'turtle-coding',appId:'1:198857698614:web:d9efa609440752a848d797'});
const auth=firebase.auth(),db=firebase.firestore(),COL=db.collection('worldshots'),$=q=>document.querySelector(q),STEP=150;
const el=(tag,o={},...kids)=>{const e=Object.assign(document.createElement(tag),o);e.append(...kids);return e;};
const pic=u=>typeof u==='string'&&/^data:image\/jpeg;base64,/.test(u)?u:'';
let shots=[],shown=[],kind='photo',g=0,c=0,max=STEP,stop=null,open=null;const full=new Map();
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
  const mine=shots.filter(s=>(s.kind||'photo')===kind),num=k=>shots.filter(s=>(s.kind||'photo')===k).length,tab=(k,n)=>{const b=el('button',{textContent:`${n} ${num(k)}`,className:k===kind?'on':''});b.onclick=()=>{kind=k;g=c=0;draw();};return b;};
  if(g&&!mine.some(s=>s.g===g))g=c=0;const inG=mine.filter(s=>!g||s.g===g);if(c&&!inG.some(s=>s.c===c))c=0;shown=inG.filter(s=>!c||s.c===c);
  const wipe=el('button',{className:'line end',textContent:`지금 보이는 ${shown.length}개 모두 지우기`});wipe.onclick=async()=>{const L=[...shown];if(confirm(`지금 보이는 ${kind==='story'?'동화':'사진'} ${L.length}개를 모두 지울까요? 되돌릴 수 없어요.`))await erase(L);};
  $('#bar').replaceChildren(tab('photo','사진'),tab('story','4컷 동화'),el('i'),...(mine.length?[...chips('학년',uniq(mine.map(s=>s.g)),g,v=>{g=v;c=0;}),...chips('반',uniq(inG.map(s=>s.c)),c,v=>c=v),wipe]:[]));
  const days=new Map();for(const s of shown){const k=day(when(s));days.has(k)?days.get(k).push(s):days.set(k,[s]);}
  $('#list').replaceChildren(...(shown.length?[...days].flatMap(([k,L])=>[el('h2',{},k+' ',el('small',{textContent:L.length+'개'})),el('div',{className:'gal'},...L.map(s=>{const b=el('button',{className:'t'},el('img',{src:pic(s.thumb),alt:''}),el('span',{},`${who(s)} ${s.name||''}`,el('small',{textContent:time(when(s))})),el('em',{textContent:s.title||''}));b.onclick=()=>show(s.id);return b;}))]):[el('p',{className:'empty',textContent:`아직 받은 ${kind==='story'?'동화가':'사진이'} 없어요. 학생이 보내면 여기에 저절로 나타나요.`})]));
  $('#more').hidden=shots.length<max;
  if(open)arrows();
}
$('#more').onclick=()=>{max+=STEP;watch();};
function arrows(){const i=shown.findIndex(s=>s.id===open);$('#prev').disabled=i<=0;$('#next').disabled=i<0||i>=shown.length-1;return i;}
// 큰 사진: 한 장이면 img, 4컷 동화면 c1~c4
const parts=s=>s.kind==='story'?['c1','c2','c3','c4']:['img'],word=(s,i)=>s.words?.[i]||'';
async function load(s){if(full.has(s.id))return full.get(s.id);const L=await Promise.all(parts(s).map(async k=>pic((await COL.doc(s.id).collection('full').doc(k).get()).data()?.img)));if(L.every(Boolean))full.set(s.id,L);return L;}
async function show(id){const s=shots.find(x=>x.id===id);if(!s)return;open=id;$('#view').hidden=false;$('#view h3').textContent=`${who(s)} ${s.name||''} · ${s.title||''}`;arrows();$('#close').focus({preventScroll:true});
  const st=s.kind==='story',put=L=>$('#view .pic').replaceChildren(st?el('div',{className:'book'},...L.map((u,i)=>el('figure',{},el('img',{src:u,alt:''}),el('figcaption',{textContent:`${i+1}. ${word(s,i)}`})))):el('img',{src:L[0],alt:''}));
  if(full.has(id)){put(full.get(id));return;}
  if(st)$('#view .pic').replaceChildren(el('p',{textContent:'동화를 불러오고 있어요...'}));else put([pic(s.thumb)]);
  try{const L=await load(s);if(open===id)put(L.every(Boolean)?L:[...L].map(u=>u||pic(s.thumb)));}catch(e){console.warn(e);if(open===id&&st)$('#view .pic').replaceChildren(el('p',{textContent:'동화를 불러오지 못했어요. 닫고 다시 눌러 주세요.'}));}}
// 4컷 동화를 제목·이름·이야기까지 넣어 한 장으로 만든다
async function page(s,L){await document.fonts.load('60px Pop','가');const c=document.createElement('canvas'),g=c.getContext('2d'),w=960,h=540,m=60,top=170,row=h+84;c.width=m*3+w*2;c.height=top+row*2+30;g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.fillStyle='#25184f';g.textBaseline='middle';g.font='72px Pop';g.fillText(s.title||'',m,90);g.font='700 34px Pretendard,sans-serif';g.textAlign='right';g.fillText(`${who(s)} ${s.name||''}`,c.width-m,96);g.textAlign='left';
  for(const[k,u]of L.entries()){const i=new Image();i.src=u;await i.decode();const x=m+k%2*(w+m),y=top+(k>>1)*row,z=Math.max(w/i.width,h/i.height),sw=w/z,sh=h/z;g.drawImage(i,(i.width-sw)/2,(i.height-sh)/2,sw,sh,x,y,w,h);g.font='700 36px Pretendard,sans-serif';g.fillText(`${k+1}. ${word(s,k)}`,x,y+h+38,w);}
  return c.toDataURL('image/jpeg',.9);}
function shut(){open=null;$('#view').hidden=true;}
const move=k=>{const s=shown[arrows()+k];if(s)show(s.id);};
$('#prev').onclick=()=>move(-1);$('#next').onclick=()=>move(1);$('#close').onclick=shut;$('#view').onclick=e=>{if(e.target===$('#view')||e.target.className==='pic')shut();};
$('#save').onclick=async()=>{const s=shots.find(x=>x.id===open);if(!s)return;let L;try{L=await load(s);if(!L.every(Boolean))throw 0;}catch{alert('사진을 다 불러오지 못했어요. 조금 뒤에 다시 눌러 주세요.');return;}const d=when(s);el('a',{href:s.kind==='story'?await page(s,L):L[0],download:`${s.g}학년${s.c}반${s.n}번_${(s.name||'').replace(/[\\/:*?"<>|]/g,'')}_${two(d.getMonth()+1)}${two(d.getDate())}_${time(d).replace(':','')}.jpg`}).click();};
$('#del').onclick=async()=>{const s=shots.find(x=>x.id===open);if(s&&confirm(`${who(s)} ${s.name||''} ${s.kind==='story'?'동화를':'사진을'} 지울까요? 되돌릴 수 없어요.`)){const n=shown[arrows()+1]||shown[arrows()-1];if(await erase([s]))n?show(n.id):shut();}};
// 작은 그림과 큰 사진을 함께 지운다
async function erase(L){try{for(let i=0;i<L.length;i+=80){const b=db.batch();for(const s of L.slice(i,i+80)){for(const k of parts(s))b.delete(COL.doc(s.id).collection('full').doc(k));b.delete(COL.doc(s.id));full.delete(s.id);}await b.commit();}return true;}catch(e){alert(`지우지 못했어요 (${e.code||e.message})`);return false;}}
addEventListener('keydown',e=>{if(!open)return;if(e.key==='Escape')shut();if(e.key==='ArrowLeft')move(-1);if(e.key==='ArrowRight')move(1);});
