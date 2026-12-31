// 찍은 사진을 선생님께 보낸다 (Firebase turtle-coding 프로젝트의 worldshots 모음, 보는 것은 선생님만)
const KEY='AIzaSyAhg3BDuDCz-AfRtS87De1hv8gfZgzmCv8',DOCS='projects/turtle-coding/databases/(default)/documents';
export function newId(){const ch='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789',a=new Uint32Array(16);crypto.getRandomValues(a);return Array.from(a,n=>ch[n%ch.length]).join('');}
async function resize(u,w,q){const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=w;c.height=Math.round(w*i.height/i.width);c.getContext('2d').drawImage(i,0,0,c.width,c.height);return c.toDataURL('image/jpeg',q);}
// 목록용 작은 그림(동화는 표지에 쓸 첫 컷)과 큰 사진을 나누어 한 번에 저장한다. 같은 id 로 다시 보내면 하나로 남는다
export async function sendPhoto({id,g,c,n,name:who,title,imgs,words,cover}){
  const many=imgs.length>1,thumb=await resize(imgs[0],many?480:320,.75),big=[];for(const u of imgs)big.push(u.length>880000?await resize(u,1000,.75):u);
  const int=v=>({integerValue:String(v)}),str=v=>({stringValue:v}),name=`${DOCS}/worldshots/${id}`;
  const r=await fetch(`https://firestore.googleapis.com/v1/${DOCS}:commit?key=${KEY}`,{method:'POST',headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(40000),body:JSON.stringify({writes:[
    {update:{name,fields:{g:int(g),c:int(c),n:int(n),name:str(who.slice(0,10)),title:str(title.slice(0,20)),thumb:str(thumb),kind:str(many?'story':'photo'),words:{arrayValue:{values:words.map(w=>str(w.slice(0,50)))}},...(cover?{cover:str(cover)}:{})}},updateTransforms:[{fieldPath:'at',setToServerValue:'REQUEST_TIME'}]},
    ...big.map((u,i)=>({update:{name:`${name}/full/${many?'c'+(i+1):'img'}`,fields:{img:str(u)}}}))]})});
  if(!r.ok)throw Error('send '+r.status);
}
