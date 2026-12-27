// 4컷 동화 표지 네 가지. 학생이 고르는 화면과 선생님 동화책이 함께 쓴다 (모양은 cover.css)
// COVER.make('A'|'C'|'G'|'I', 제목, 이름, 그림) → 표지 요소. 크기는 모두 표지 너비 기준(cqw)
window.COVER=(()=>{
  const LIST=[['A','종이 오리기'],['C','크레용 그림'],['G','깃발'],['I','스크랩북']],COLOR=['#e8483f','#f08a1d','#2f9e5b','#2f7fd1','#8a4fd0','#e0498f'],CRAYON=['#c23b2e','#1f6f8b','#3f7d2c','#8a3f8f'];
  const el=(c,...k)=>{const e=document.createElement('div');e.className=c;e.append(...k);return e;},span=(t,s='')=>{const e=document.createElement('span');e.textContent=t;e.style.cssText=s;return e;};
  const words=t=>t.trim().split(/\s+/),wide=(w,cw)=>Array.from(w).length*cw;
  // 너비 w 안에 lines 줄까지 들어가는 가장 큰 글자 크기
  const rows=(L,s,cw,w)=>{let n=1,x=0;for(const q of L){const a=wide(q,cw)*s;if(a>w)return 99;if(x&&x+.4*s+a>w){n++;x=a;}else x+=(x?.4*s:0)+a;}return n;};
  function fit(t,cw,w,one,small,two){const L=words(t);for(let s=one;s>=small;s-=.2)if(rows(L,s,cw,w)===1)return s;for(let s=two;s>2;s-=.2)if(rows(L,s,cw,w)<=2)return s;return 2;}
  // 글자마다 색·높이·기울기가 조금씩 다른 오린 글자
  function cut(t){const box=el('cv-cut');let k=0;for(const w of words(t)){const o=span('');for(const ch of Array.from(w)){o.append(span(ch,`color:${COLOR[k%6]};transform:translateY(${[0,.05,-.04,.03,-.05,.02][k%6]}em) rotate(${[-4,3,-2,5,-3,2][k%6]}deg);font-size:${[1,.94,1.08,.97,1.05,1][k%6]}em`));k++;}box.append(o,' ');}return box;}
  function flags(t){let L=words(t);const n=Array.from(L.join('')).length;let R=[L];
    if(n>9){if(L.length>1){let best=1,gap=1e9;for(let i=1;i<L.length;i++){const d=Math.abs(L.slice(0,i).join(' ').length-L.slice(i).join(' ').length);if(d<gap){gap=d;best=i;}}R=[L.slice(0,best),L.slice(best)];}else{const c=Array.from(L[0]),h=Math.ceil(c.length/2);R=[[c.slice(0,h).join('')],[c.slice(h).join('')]];}}
    const C=R.map(r=>Array.from(r.join(' '))),f=Math.min(R.length>1?7.6:9.6,...C.map(c=>(92-c.length*.5)/c.reduce((a,x)=>a+(x===' '?.45:1),0))),fl=el('cv-flags');let line='',m=0;
    C.forEach((c,r)=>{const W=c.map(x=>x===' '?f*.45:f);let x=(100-W.reduce((a,b)=>a+b,0)-.5*(c.length-1))/2;const y0=2+r*(f*1.22+1.2),sag=x=>y0+2.6*(1-((x-50)/50)**2);line+=`<path d="M0 ${sag(0)}Q50 ${2*sag(50)-sag(0)} 100 ${sag(100)}"/>`;
      c.forEach((ch,i)=>{const w=W[i];if(ch!==' ')fl.append(span(ch,`left:${x}cqw;top:${sag(x+w/2)-.2}cqw;width:${w}cqw;height:${w*1.25}cqw;background:${COLOR[m++%6]};font-size:${w*.84}cqw;transform:rotate(${Math.atan(-5.2*(x+w/2-50)/2500)*57.3}deg)`));x+=w+.5;});});
    fl.insertAdjacentHTML('afterbegin',`<svg viewBox="0 0 100 56.25" aria-hidden="true">${line}</svg>`);return fl;}
  function make(k,title,by,src){const t=title||'나의 동화',im=document.createElement('img');im.src=src;im.alt='';const name=el('cv-n',span(`글 · 그림  ${by}`)),c=el('cvr cv-'+k),ti=(...x)=>el('cv-t',...x);
    if(k==='C'){const s=span(t,`font-size:${fit(t,.86,69,9.6,7,6.6)}cqw`);c.append(im,el('cv-dc'),ti(s),name);}
    else if(k==='G')c.append(im,flags(t),name);
    else if(k==='I'){const s=span('',`font-size:${fit(t,.86,84,10.5,7,6.4)}cqw`);words(t).forEach((w,i)=>s.append(span(w,`color:${CRAYON[i%4]}`),' '));c.append(el('cv-ph',im),el('cv-tp'),el('cv-tp'),ti(s),name);}
    else{const b=ti(cut(t),cut(t));b.lastChild.setAttribute('aria-hidden','true');b.style.fontSize=fit(t,.86,86,11.6,7.4,8)+'cqw';c.append(im,b,name);}
    return c;}
  // 표지를 고르기 전에 받은 동화는 번호로 하나를 정해 늘 같은 표지로 보여 준다
  const of=(k,id='')=>LIST.some(x=>x[0]===k)?k:LIST[Array.from(id).reduce((a,x)=>a+x.charCodeAt(0),0)%4][0];
  return{LIST,make,of};
})();
