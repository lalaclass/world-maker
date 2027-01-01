// 선생님 페이지: 학생이 보낸 사진을 날짜별로 모아 본다
firebase.initializeApp({apiKey:'AIzaSyAhg3BDuDCz-AfRtS87De1hv8gfZgzmCv8',authDomain:'turtle-coding.firebaseapp.com',projectId:'turtle-coding',appId:'1:198857698614:web:d9efa609440752a848d797'});
const auth=firebase.auth(),db=firebase.firestore(),COL=db.collection('worldshots'),$=q=>document.querySelector(q),STEP=150;
const el=(tag,o={},...kids)=>{const e=Object.assign(document.createElement(tag),o);e.append(...kids);return e;};
const pic=u=>typeof u==='string'&&/^(data:image\/jpeg;base64,|samples\/[\w-]+\.webp(\?v=\d+)?$)/.test(u)?u:'';
let shots=[],shown=[],kind='photo',g=0,c=0,max=STEP,stop=null,open=null,best=[],stopBest=null;const full=new Map();
// 추천 작품 = 옮겨 온 학생 작품(best) + 사이트에 들어 있는 작품(SAMPLES). 둘 다 지우기가 안 된다
const find=id=>best.find(s=>s.id===id)||shots.find(s=>s.id===id)||SAMPLES.find(s=>s.id===id),label=s=>s.best?`${s.g}학년 ${s.name||''}`:`${who(s)} ${s.name||''}`;
const who=s=>`${s.g}학년 ${s.c}반 ${s.n}번`,when=s=>s.at?.toDate?.()||new Date(),two=n=>String(n).padStart(2,'0'),time=d=>`${two(d.getHours())}:${two(d.getMinutes())}`;
const day=d=>`${d.getFullYear()}년 ${d.getMonth()+1}월 ${d.getDate()}일 ${'일월화수목금토'[d.getDay()]}요일`;
$('#login').onsubmit=async e=>{e.preventDefault();$('#err').textContent='';try{await auth.signInWithEmailAndPassword($('#user').value.trim()+'@turtle-coding.local',$('#pw').value);$('#pw').value='';}catch{$('#err').textContent='로그인하지 못했어요. 이름과 비밀번호를 확인해 주세요.';}};
$('#out').onclick=()=>auth.signOut();
auth.onAuthStateChanged(u=>{$('#login').hidden=!!u;$('main').hidden=$('#out').hidden=!u;stop?.();stopBest?.();stop=stopBest=null;shots=[];best=[];full.clear();shut();if(u){watch();watchBest();}});
// 켜 두면 새로 보낸 사진이 저절로 나타난다
function watch(){stop?.();stop=COL.orderBy('at','desc').limit(max).onSnapshot(q=>{shots=q.docs.map(d=>({id:d.id,...d.data({serverTimestamps:'estimate'})}));draw();if(open&&!find(open))shut();},e=>{$('#list').replaceChildren(el('p',{className:'empty',textContent:`사진을 불러오지 못했어요 (${e.code}). F5를 눌러 주세요.`}));});}
function watchBest(){stopBest=COL.where('best','==',true).onSnapshot(q=>{best=q.docs.map(d=>({id:d.id,...d.data({serverTimestamps:'estimate'})})).sort((a,b)=>when(b)-when(a));draw();if(open&&!find(open))shut();},e=>console.warn(e));}
function chips(name,list,now,set){const all=[0,...list].map(v=>{const b=el('button',{textContent:v?v+name:'전체',className:v===now?'on':''});b.onclick=()=>{set(v);draw();};return b;});return[el('b',{textContent:name}),...all,el('i')];}
const uniq=a=>[...new Set(a)].sort((x,y)=>x-y);
function draw(){
  const isBest=kind==='best',plain=shots.filter(s=>!s.best),mine=isBest?[]:plain.filter(s=>(s.kind||'photo')===kind),num=k=>k==='best'?best.length+SAMPLES.length:plain.filter(s=>(s.kind||'photo')===k).length,tab=(k,n)=>{const b=el('button',{textContent:`${n} ${num(k)}`,className:k===kind?'on':''});b.onclick=()=>{kind=k;g=c=0;draw();};return b;};
  if(g&&!mine.some(s=>s.g===g))g=c=0;const inG=mine.filter(s=>!g||s.g===g);if(c&&!inG.some(s=>s.c===c))c=0;shown=isBest?[...best,...SAMPLES]:inG.filter(s=>!c||s.c===c);
  for(const id of picked)if(!shown.some(s=>s.id===id))picked.delete(id);if(!shown.length||isBest)picking=false;
  $('#bar').replaceChildren(tab('photo','사진'),tab('story','4컷 동화'),tab('best','추천 작품'),el('i'),...(mine.length?[...chips('학년',uniq(mine.map(s=>s.g)),g,v=>{g=v;c=0;}),...chips('반',uniq(inG.map(s=>s.c)),c,v=>c=v),el('span',{id:'sel',className:'end'})]:[]));if(mine.length)selBar();$('#list').classList.toggle('picking',picking);
  const days=new Map();if(!isBest)for(const s of shown){const k=day(when(s));days.has(k)?days.get(k).push(s):days.set(k,[s]);}
  if(isBest){const part=(t,L,none)=>[el('h2',{},t+' ',el('small',{textContent:L.length+'개'})),L.length?el('div',{className:'gal'},...L.map(card)):el('p',{className:'hint',textContent:none})];
    $('#list').replaceChildren(...part('우리 학생 작품',best,"아직 없어요. 잘한 작품을 열고 '추천 작품으로 옮기기'를 누르면 여기로 와요."),...[...new Set(SAMPLES.map(s=>s.group))].flatMap(n=>part(n,SAMPLES.filter(s=>s.group===n))));}
  else $('#list').replaceChildren(...(shown.length?[...days].flatMap(([k,L])=>[el('h2',{},k+' ',el('small',{textContent:L.length+'개'})),el('div',{className:'gal'},...L.map(card))]):[el('p',{className:'empty',textContent:`아직 받은 ${kind==='story'?'동화가':'사진이'} 없어요. 학생이 보내면 여기에 저절로 나타나요.`})]));
  $('#more').hidden=isBest||shots.length<max;
  if(open)arrows();
}
const card=s=>{const b=el('button',{className:'t'},s.kind==='story'?el('div',{className:'cv'},front(s)):el('img',{src:pic(s.thumb),alt:''}),el('span',{},label(s),...(s.best?[]:[el('small',{textContent:time(when(s))})])),el('em',{textContent:s.title||''}));b.append(el('i',{className:'ck'}));if(picking)b.ariaPressed=String(picked.has(s.id));b.onclick=()=>{if(!picking)return show(s.id);picked.has(s.id)?picked.delete(s.id):picked.add(s.id);b.ariaPressed=String(picked.has(s.id));selBar();};return b;};
// 지우기 두 가지: 골라서 지우기(켜면 카드를 눌러 고른 것만)와 지금 보이는 것 모두 지우기
let picking=false;const picked=new Set();
function selBar(){const btn=(t,f,o={})=>{const b=el('button',{textContent:t,...o});b.onclick=f;return b;},n=picked.size,all=n===shown.length,noun=kind==='story'?'동화':'사진';
  $('#sel').replaceChildren(...(picking?[btn(all?'고르기 풀기':'모두 고르기',()=>{picked.clear();if(!all)shown.forEach(s=>picked.add(s.id));draw();}),btn('그만두기',()=>{picking=false;picked.clear();draw();}),
    btn(n?`고른 ${n}개 지우기`:'지울 것을 눌러 고르세요',async()=>{const L=shown.filter(s=>picked.has(s.id));if(!L.length||!confirm(`고른 ${noun} ${L.length}개를 지울까요? 되돌릴 수 없어요.`))return;if(await erase(L)){picking=false;picked.clear();draw();}},{className:'red',disabled:!n})]
    :[btn(saving||`지금 보이는 ${shown.length}개 모두 내려받기`,saveAll,{disabled:!!saving}),btn('골라서 지우기',()=>{picking=true;picked.clear();draw();},{className:'line'}),
      btn(`지금 보이는 ${shown.length}개 모두 지우기`,async()=>{const L=[...shown];if(confirm(`지금 보이는 ${noun} ${L.length}개를 모두 지울까요? 되돌릴 수 없어요.`))await erase(L);},{className:'line'})]));}
// 목록의 동화는 표지로 보여 준다. 표지 고르기가 생기기 전 동화는 작은 그림이 네 컷짜리라 첫 컷만 오려 쓴다
const cutOf=new Map();
function front(s){const u=pic(s.thumb),c=COVER.make(COVER.of(s.cover,s.id),s.title,s.name||who(s),s.cover?u:cutOf.get(s.id)||u);
  if(!s.cover&&u&&!cutOf.has(s.id)){const im=c.querySelector('img'),i=new Image();i.src=u;i.decode().then(()=>{const k=document.createElement('canvas');k.width=i.width/2-2;k.height=i.height/2-2;k.getContext('2d').drawImage(i,0,0);cutOf.set(s.id,im.src=k.toDataURL('image/jpeg',.85));}).catch(()=>{});}
  return c;}
$('#more').onclick=()=>{max+=STEP;watch();};
// 사진은 화살표로 다음 사진, 동화는 화살표로 책장을 넘기고 아래 단추로 다음 동화
let leaf=0;const LAST=4,isBook=()=>find(open)?.kind==='story';
function arrows(){const i=shown.findIndex(s=>s.id===open),st=isBook(),a=i<=0,z=i<0||i>=shown.length-1;$('#prev').disabled=st?leaf<=0:a;$('#next').disabled=st?leaf>=LAST:z;$('#prev').ariaLabel=st?'앞 장':'앞 사진';$('#next').ariaLabel=st?'다음 장':'다음 사진';
  $('#pb').hidden=$('#nb').hidden=$('#pg').hidden=!st;$('#pb').disabled=a;$('#nb').disabled=z;const s=find(open);$('#best').hidden=!s||!!s.fixed;$('#best').textContent=s?.best?'추천 작품에서 빼기':'추천 작품으로 옮기기';$('#del').hidden=!s||!!s.best;$('#pg').textContent=leaf?`${leaf} / ${LAST}`:'표지';return i;}
const face=()=>document.querySelectorAll('.pg').forEach((p,i)=>{p.classList.toggle('on',i===leaf);p.inert=i!==leaf;});
// 책장 넘기기: 종이를 세로 띠 28개로 나누어 바깥쪽 끝부터 휘어지며 넘어간다 (t 0→1)
const BAND=28,TURN=1500;let flip=null;
function sheet(p){const w=p.offsetWidth/BAND,root=el('div',{className:'sheet'}),bands=[];let at=root;for(let i=0;i<BAND;i++){const c=p.cloneNode(true);c.className+=' on';c.style.cssText=`width:${w*BAND}px;left:${-i*w}px`;const b=el('div',{className:'band'},el('div',{className:'front'},c,el('i')),el('div',{className:'back'},el('i')));b.style.cssText=`width:${w+1}px;left:${i?w:0}px`;at.append(b);bands.push(b);at=b;}root.bands=bands;return root;}
function pose(root,t){const e=t*t*(3-2*t),bend=75*Math.sin(Math.PI*t),spine=Math.min(0,-180*e+bend/2),each=Math.max(-180-spine,-bend)/(BAND-1);root.bands.forEach((b,i)=>{b.style.transform=`rotateY(${i?each:spine}deg)`;const d=Math.abs(Math.sin((spine+each*i)*Math.PI/180))*.3;b.shade??=b.querySelectorAll(':scope>div>i');b.shade[0].style.opacity=d;b.shade[1].style.opacity=d*.45;});root.style.opacity=t>.72?(1-t)/.28:1;}
function turn(k){flip?.();const n=Math.max(0,Math.min(LAST,leaf+k));if(n===leaf)return;const P=document.querySelectorAll('.pg'),from=leaf,fwd=n>from;leaf=n;arrows();
  if(matchMedia('(prefers-reduced-motion:reduce)').matches||!P.length){face();return;}
  const r=sheet(P[fwd?from:n]);if(fwd)face();pose(r,fwd?0:1);P[0].parentNode.append(r);let id,t0;const end=()=>{cancelAnimationFrame(id);r.remove();flip=null;face();};flip=end;
  const step=now=>{t0??=now;const t=Math.min(1,(now-t0)/TURN);if(t>=1)return end();pose(r,fwd?t:1-t);id=requestAnimationFrame(step);};id=requestAnimationFrame(step);}
function book(s,L){const pg=(i,...kids)=>{const p=el('div',{className:'pg'+(i?'':' cover')+(i===leaf?' on':'')},...kids);p.inert=i!==leaf;return p;},b=el('div',{className:'bk'+(long(s)?' long':'')},pg(0,COVER.make(COVER.of(s.cover,s.id),s.title,s.name||who(s),L[0])),...L.map((u,i)=>pg(i+1,el('img',{src:u,alt:`${i+1}번째 장면`}),...(word(s,i)?[el('p',{textContent:word(s,i)})]:[]))));
  b.onclick=e=>{const r=b.getBoundingClientRect();turn(e.clientX<r.left+r.width/3?-1:1);};return b;}
// 큰 사진: 한 장이면 img, 4컷 동화면 c1~c4
const parts=s=>s.kind==='story'?['c1','c2','c3','c4']:['img'],word=(s,i)=>s.words?.[i]||'';
// 한 컷이라도 25자가 넘으면 네 컷 모두 작은 글씨로 맞춘다
const long=s=>!!s.words?.some(w=>w.length>25);
// 낱말 단위로 너비 w 안에 줄을 나눈다 (띄어쓰기 없이 긴 글은 글자에서 끊는다)
function wrap(g,t,w){const L=[''];for(const p of t.match(/\S+\s*/g)||[]){const k=L.length-1;if(g.measureText((L[k]+p).trimEnd()).width<=w){L[k]+=p;continue;}if(L[k])L.push('');for(const ch of p){const j=L.length-1;if(L[j]&&g.measureText((L[j]+ch).trimEnd()).width>w)L.push(ch);else L[j]+=ch;}}return L;}
async function load(s){if(s.imgs)return s.imgs;if(full.has(s.id))return full.get(s.id);const L=await Promise.all(parts(s).map(async k=>pic((await COL.doc(s.id).collection('full').doc(k).get()).data()?.img)));if(L.every(Boolean))full.set(s.id,L);return L;}
async function show(id){const s=find(id);if(!s)return;flip?.();if(open!==id)leaf=0;open=id;$('#view').hidden=false;$('#view h3').textContent=`${label(s)} · ${s.title||''}`;arrows();$('#close').focus({preventScroll:true});
  const st=s.kind==='story',put=L=>$('#view .pic').replaceChildren(st?book(s,L):el('img',{src:L[0],alt:''}));
  if(full.has(id)){put(full.get(id));return;}
  if(st)$('#view .pic').replaceChildren(el('p',{textContent:'동화를 불러오고 있어요...'}));else put([pic(s.thumb)]);
  try{const L=await load(s);if(open===id)put(L.every(Boolean)?L:[...L].map(u=>u||pic(s.thumb)));}catch(e){console.warn(e);if(open===id&&st)$('#view .pic').replaceChildren(el('p',{textContent:'동화를 불러오지 못했어요. 닫고 다시 눌러 주세요.'}));}}
// 4컷 동화를 제목·이름·이야기까지 넣어 한 장으로 만든다
async function page(s,L){await document.fonts.load('60px Pop','가');const c=document.createElement('canvas'),g=c.getContext('2d'),w=960,h=540,m=60,top=170,sm=long(s),row=h+(sm?122:84);c.width=m*3+w*2;c.height=top+row*2+30;g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.fillStyle='#25184f';g.textBaseline='middle';g.font='72px Pop';g.fillText(s.title||'',m,90);g.font='700 34px Pretendard,sans-serif';g.textAlign='right';g.fillText(label(s),c.width-m,96);g.textAlign='left';
  for(const[k,u]of L.entries()){const i=new Image();i.src=u;await i.decode();const x=m+k%2*(w+m),y=top+(k>>1)*row,z=Math.max(w/i.width,h/i.height),sw=w/z,sh=h/z;g.drawImage(i,(i.width-sw)/2,(i.height-sh)/2,sw,sh,x,y,w,h);g.font=`700 ${sm?31:36}px Pretendard,sans-serif`;wrap(g,`${k+1}. ${word(s,k)}`,w).forEach((t,j)=>g.fillText(t,x,y+h+(sm?32:38)+j*41,w));}
  return c.toDataURL('image/jpeg',.9);}
function shut(){flip?.();open=null;$('#view').hidden=true;}
// 모두 내려받기: 지금 보이는 작품을 반별 폴더로 나누어 압축 파일 하나로 받는다
let saving='';
const CRC=Array.from({length:256},(_,n)=>{for(let k=0;k<8;k++)n=n&1?n>>>1^0xEDB88320:n>>>1;return n>>>0;}),crc=b=>{let c=~0;for(const x of b)c=CRC[(c^x)&255]^c>>>8;return~c>>>0;};
// JPG는 이미 줄어든 파일이라 다시 압축하지 않고 묶기만 한다. files = [[경로, Uint8Array, Date]]
function zip(files){const out=[],dir=[],bin=(...v)=>{const b=new Uint8Array(v.reduce((a,[n])=>a+n,0)),d=new DataView(b.buffer);let o=0;for(const[n,x]of v){n===2?d.setUint16(o,x,true):d.setUint32(o,x,true);o+=n;}return b;};let at=0,len=0;
  for(const[path,data,d]of files){const nm=new TextEncoder().encode(path),h=[[2,20],[2,0x800],[2,0],[2,d.getHours()<<11|d.getMinutes()<<5|d.getSeconds()>>1],[2,d.getFullYear()-1980<<9|d.getMonth()+1<<5|d.getDate()],[4,crc(data)],[4,data.length],[4,data.length],[2,nm.length],[2,0]];
    const one=bin([4,0x04034b50],...h),two=bin([4,0x02014b50],[2,20],...h,[2,0],[2,0],[2,0],[4,0],[4,at]);out.push(one,nm,data);dir.push(two,nm);at+=one.length+nm.length+data.length;len+=two.length+nm.length;}
  return new Blob([...out,...dir,bin([4,0x06054b50],[2,0],[2,0],[2,files.length],[2,files.length],[4,len],[4,at],[2,0])],{type:'application/zip'});}
const clean=t=>(t||'').replace(/[\\/:*?"<>|\x00-\x1f]/g,'').replace(/^[\s.]+|[\s.]+$/g,'');
// 네 개씩 나누어 받고, 못 받은 작품은 miss 에 모은다
async function pack(L,tick){const files=[],miss=[],used=new Set();let k=0,done=0;
  await Promise.all([0,1,2,3].map(async()=>{while(k<L.length){const i=k++,s=L[i],had=full.has(s.id);
    try{const im=await load(s);if(!im.length||!im.every(Boolean))throw Error('empty');const u=s.kind==='story'?await page(s,im):im[0];files[i]=[s,Uint8Array.from(atob(u.split(',')[1]),c=>c.charCodeAt(0))];}catch(e){console.warn(e);miss.push(s);}
    if(!had)full.delete(s.id);tick(++done);}}));
  return{miss,files:files.filter(Boolean).map(([s,b])=>{const p=`${s.g}학년 ${s.c}반/${[two(s.n)+'번',clean(s.name),clean(s.title)].filter(Boolean).join('_')}`;let q=p;for(let n=2;used.has(q.toLowerCase());n++)q=`${p} (${n})`;used.add(q.toLowerCase());return[q+'.jpg',b,when(s)];})};}
async function saveAll(){if(saving||!shown.length)return;const L=[...shown],noun=kind==='story'?'동화':'사진',d=new Date(),name=`${noun}_${g?g+'학년_':''}${c?c+'반_':''}${d.getFullYear()}-${two(d.getMonth()+1)}-${two(d.getDate())}.zip`,say=t=>{saving=t;if($('#sel'))selBar();};
  say(`모으고 있어요 0 / ${L.length}`);let r;
  try{r=await pack(L,n=>say(`모으고 있어요 ${n} / ${L.length}`));if(r.files.length){const u=URL.createObjectURL(zip(r.files));el('a',{href:u,download:name}).click();setTimeout(()=>URL.revokeObjectURL(u),60000);}}
  catch(e){console.warn(e);alert('내려받을 파일을 만들지 못했어요. 다시 눌러 주세요.');return;}finally{say('');}
  if(r.miss.length)alert(`${noun} ${r.miss.length}개는 받지 못했어요. 지우기 전에 다시 내려받아 주세요.\n\n${r.miss.slice(0,15).map(s=>`${label(s)} 「${s.title||''}」`).join('\n')}${r.miss.length>15?'\n...':''}`);}
const move=k=>{const s=shown[arrows()+k];if(s)show(s.id);};
const go=k=>isBook()?turn(k):move(k);$('#prev').onclick=()=>go(-1);$('#next').onclick=()=>go(1);$('#pb').onclick=()=>move(-1);$('#nb').onclick=()=>move(1);$('#close').onclick=$('#x').onclick=shut;$('#view').onclick=e=>{if(e.target===$('#view')||e.target.className==='pic')shut();};
$('#save').onclick=async()=>{const s=find(open);if(!s)return;let L;try{L=await load(s);if(!L.every(Boolean))throw 0;}catch{alert('사진을 다 불러오지 못했어요. 조금 뒤에 다시 눌러 주세요.');return;}const d=when(s);el('a',{href:s.kind==='story'?await page(s,L):L[0],download:s.best?`추천작품_${(s.title||'').replace(/[\\/:*?"<>|]/g,'')}.jpg`:`${s.g}학년${s.c}반${s.n}번_${(s.name||'').replace(/[\\/:*?"<>|]/g,'')}_${two(d.getMonth()+1)}${two(d.getDate())}_${time(d).replace(':','')}.jpg`}).click();};
$('#best').onclick=async()=>{const s=find(open);if(!s||s.fixed)return;$('#best').disabled=true;try{await COL.doc(s.id).update({best:!s.best});}catch(e){alert(`옮기지 못했어요 (${e.code||e.message})`);}$('#best').disabled=false;};
$('#del').onclick=async()=>{const s=find(open);if(s&&!s.best&&confirm(`${who(s)} ${s.name||''} ${s.kind==='story'?'동화를':'사진을'} 지울까요? 되돌릴 수 없어요.`)){const n=shown[arrows()+1]||shown[arrows()-1];if(await erase([s]))n?show(n.id):shut();}};
// 작은 그림과 큰 사진을 함께 지운다
async function erase(L){L=L.filter(s=>!s.best&&!find(s.id)?.best);try{for(let i=0;i<L.length;i+=80){const b=db.batch();for(const s of L.slice(i,i+80)){for(const k of parts(s))b.delete(COL.doc(s.id).collection('full').doc(k));b.delete(COL.doc(s.id));full.delete(s.id);}await b.commit();}return true;}catch(e){alert(`지우지 못했어요 (${e.code||e.message})`);return false;}}
addEventListener('keydown',e=>{if(!open)return;if(e.key==='Escape')shut();if(e.key==='ArrowLeft')go(-1);if(e.key==='ArrowRight')go(1);});
