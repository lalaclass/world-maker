// 찍은 사진을 선생님께 보낸다 (Firebase turtle-coding 프로젝트의 worldshots 모음, 보는 것은 선생님만)
const KEY='AIzaSyAhg3BDuDCz-AfRtS87De1hv8gfZgzmCv8',DOCS='projects/turtle-coding/databases/(default)/documents';
export function newId(){const ch='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789',a=new Uint32Array(16);crypto.getRandomValues(a);return Array.from(a,n=>ch[n%ch.length]).join('');}
async function resize(u,w,q){const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=w;c.height=Math.round(w*i.height/i.width);c.getContext('2d').drawImage(i,0,0,c.width,c.height);return c.toDataURL('image/jpeg',q);}
// 네 컷을 2×2 한 장으로 줄인 목록용 그림
async function sheet(L){const c=document.createElement('canvas');c.width=480;c.height=270;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,480,270);for(const[k,u]of L.entries()){const i=new Image();i.src=u;await i.decode();const w=238,h=133,z=Math.max(w/i.width,h/i.height),sw=w/z,sh=h/z;g.drawImage(i,(i.width-sw)/2,(i.height-sh)/2,sw,sh,k%2*242,(k>>1)*137,w,h);}return c.toDataURL('image/jpeg',.75);}
// 목록용 작은 그림과 큰 사진을 나누어 한 번에 저장한다. 같은 id 로 다시 보내면 하나로 남는다
export async function sendPhoto({id,g,c,n,name:who,title,imgs,words}){
  const many=imgs.length>1,thumb=many?await sheet(imgs):await resize(imgs[0],320,.75),big=[];for(const u of imgs)big.push(u.length>880000?await resize(u,1000,.75):u);
  const int=v=>({integerValue:String(v)}),str=v=>({stringValue:v}),name=`${DOCS}/worldshots/${id}`;
  const r=await fetch(`https://firestore.googleapis.com/v1/${DOCS}:commit?key=${KEY}`,{method:'POST',headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(40000),body:JSON.stringify({writes:[
    {update:{name,fields:{g:int(g),c:int(c),n:int(n),name:str(who.slice(0,10)),title:str(title.slice(0,20)),thumb:str(thumb),kind:str(many?'story':'photo'),words:{arrayValue:{values:words.map(w=>str(w.slice(0,25)))}}}},updateTransforms:[{fieldPath:'at',setToServerValue:'REQUEST_TIME'}]},
    ...big.map((u,i)=>({update:{name:`${name}/full/${many?'c'+(i+1):'img'}`,fields:{img:str(u)}}}))]})});
  if(!r.ok)throw Error('send '+r.status);
}
