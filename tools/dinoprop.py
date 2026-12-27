# 공룡 알·알 둥지·뼈·뼈 화석을 코드로 매끈하게 빚는다 (트리포 크레딧 안 듦)
import json,struct,io,sys,numpy as np
from PIL import Image,ImageFilter
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,map_coordinates
R=np.random.default_rng(7);O=sys.argv[1] if len(sys.argv)>1 else 's/'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def glb(out,parts):
    """parts: (P,N,F,UV 또는 None,색(점마다, 0~1 sRGB) 또는 None,그림 또는 None,거칠기)"""
    B=bytearray();j=dict(asset=dict(version='2.0',generator='dinoprop'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=[])],accessors=[],bufferViews=[],materials=[])
    def add(a,typ,ct,tg=None,mm=False):
        while len(B)%4:B.append(0)
        v=dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes);tg and v.update(target=tg);j['bufferViews'].append(v);B.extend(a.tobytes());d=dict(bufferView=len(j['bufferViews'])-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=typ)
        if mm:d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
        j['accessors'].append(d);return len(j['accessors'])-1
    for P,N,F,U,C,im,ro in parts:
        at=dict(POSITION=add(P.astype('<f4'),'VEC3',5126,34962,True),NORMAL=add(N.astype('<f4'),'VEC3',5126,34962))
        if U is not None:at['TEXCOORD_0']=add(U.astype('<f4'),'VEC2',5126,34962)
        if C is not None:at['COLOR_0']=add(np.c_[lin(C),np.ones(len(C))].astype('<f4'),'VEC4',5126,34962)
        m=dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=ro))
        if im is not None:
            b=io.BytesIO();im.save(b,'JPEG',quality=90);b=b.getvalue()
            while len(B)%4:B.append(0)
            j['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b)));B.extend(b);j.setdefault('images',[]).append(dict(bufferView=len(j['bufferViews'])-1,mimeType='image/jpeg'));j.setdefault('textures',[]).append(dict(source=len(j['images'])-1));m['pbrMetallicRoughness']['baseColorTexture']=dict(index=len(j['textures'])-1)
        j['materials'].append(m);j['meshes'][0]['primitives'].append(dict(attributes=at,indices=add(F.astype('<u4').ravel(),'SCALAR',5125,34963),material=len(j['materials'])-1))
    while len(B)%4:B.append(0)
    j['buffers']=[dict(byteLength=len(B))];J=json.dumps(j).encode();J+=b' '*(-len(J)%4);open(out,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(B))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(B),b'BIN\0')+B);print(out,sum(len(p[2]) for p in parts),'면',(len(J)+len(B))//1024,'KB')
def nrm(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.zeros_like(P)
    for k in range(3):
        for q in range(3):N[:,q]+=np.bincount(F[:,k],n[:,q],len(P))
    return N/np.linalg.norm(N,axis=1,keepdims=True).clip(1e-9)
# ---------- 알 ----------
def noise(h,w,s,seed):
    r=np.random.default_rng(seed);n=gaussian_filter(r.normal(size=(h,w)),s,mode=('nearest','wrap'));return n/n.std()
def eggtex(base,spot,dark,seed,W=1024,H=512):
    b,s,d=[np.array(c,float) for c in(base,spot,dark)];v=np.linspace(0,1,H)[:,None];im=np.ones((H,W,3))*b
    im*=(1+.035*noise(H,W,26,seed)[...,None]);r=np.random.default_rng(seed+1);y,x=np.mgrid[0:H,0:W];lat=np.sin(np.pi*(y+.5)/H).clip(.12)
    L=[]
    for size,n in((44,16),(26,34),(13,70),(6,130)):
        for _ in range(n):
            t=np.arccos(r.uniform(-.93,.93))/np.pi*H;u=r.uniform(0,W);q=size*r.uniform(.65,1.2)
            if size>12 and any(np.hypot(min(abs(u-a),W-abs(u-a))*np.sin(np.pi*t/H),t-c)<(q+e)*1.15 for a,c,e in L):continue
            L.append((u,t,q))
    wob=noise(H,W,9,seed+2)*.10
    for u,t,q in L:
        dx=np.abs(x-u);dx=np.minimum(dx,W-dx)*lat;k=ss(1.06,.86,np.hypot(dx,(y-t))/q+wob);c=s if q>12 else d;im=im*(1-k[...,None]*.92)+c*k[...,None]*.92
    im*=(.86+.17*ss(1,.35,v))[...,None];return Image.fromarray(im.clip(0,255).astype('uint8'))
def egg(h=.9,n=56,m=40):
    t=np.linspace(0,np.pi,m+1);y=(1-np.cos(np.pi-t))/2;r=np.sin(t)*(.375-.06*np.cos(t))
    P=[];U=[]
    for i in range(m+1):
        for k in range(n+1):a=2*np.pi*k/n;P.append((r[i]*np.sin(a),y[i]*1.0,r[i]*np.cos(a)));U.append((k/n,i/m))
    P=np.array(P)*h;U=np.array(U);I=np.arange((m+1)*(n+1)).reshape(m+1,n+1);a,b,c,d=I[:-1,:-1],I[:-1,1:],I[1:,:-1],I[1:,1:];F=np.r_[np.c_[a.ravel(),c.ravel(),b.ravel()],np.c_[b.ravel(),c.ravel(),d.ravel()]]
    N=nrm(P,F);N=N.reshape(m+1,n+1,3);q=N[:,0]+N[:,-1];N[:,0]=N[:,-1]=q;N[0]=(0,1,0);N[-1]=(0,-1,0);N=N.reshape(-1,3);N/=np.linalg.norm(N,axis=1,keepdims=True)
    if (N*(P-[0,h/2,0])).sum()<0:F=F[:,::-1];N=nrm(P,F);N[:n+1]=(0,1,0);N[-n-1:]=(0,-1,0)
    return P,N,F,U
def turn(P,N,rx,ry,rz,at,piv=(0,.4,0)):
    cx,sx,cy,sy,cz,sz=*(f(a) for a in(rx,ry,rz) for f in(np.cos,np.sin)),;M=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]);piv=np.array(piv);return (P-piv)@M.T+piv+at,N@M.T
T1=eggtex((244,232,203),(134,176,118),(96,128,84),3);T2=eggtex((238,222,200),(214,142,92),(150,88,54),11);T3=eggtex((226,234,226),(110,160,186),(66,106,132),23)
def tube(pts,rad,sides=8):
    pts=np.array(pts);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);up=np.array([0,1.,.02]);P=[];n=len(pts)
    for i in range(n):
        a=np.cross(T[i],up);a/=np.linalg.norm(a).clip(1e-6);b=np.cross(T[i],a)
        for k in range(sides):q=2*np.pi*k/sides;P.append(pts[i]+rad[i]*(np.cos(q)*a+np.sin(q)*b))
    P=np.array(P);F=[]
    for i in range(n-1):
        for k in range(sides):a,b=i*sides+k,i*sides+(k+1)%sides;F+=[(a,b,a+sides),(b,b+sides,a+sides)]
    c=len(P);P=np.r_[P,[pts[0]],[pts[-1]]]
    for k in range(sides):F+=[(c,(k+1)%sides,k),(c+1,(n-1)*sides+k,(n-1)*sides+(k+1)%sides)]
    F=np.array(F);N=nrm(P,F);mid=np.repeat(pts,sides,0)
    if (N[:len(mid)]*(P[:len(mid)]-mid)).sum()<0:F=F[:,::-1];N=-N
    return P,N,F
def nest(eggs=True):
    A=[];C=[];pal=np.array([(150,108,64),(182,138,84),(122,84,50),(204,166,108),(168,122,70)])/255.
    for i in range(330):
        lay=R.random();a0=R.uniform(0,2*np.pi);sp=R.uniform(.5,1.15);rr=.80+.16*np.sin(lay*np.pi)*R.choice((-1,1))*R.uniform(.3,1)+.10*lay;y=.05+.36*lay;w=np.linspace(-1,1,9)
        a=a0+w*sp/2;q=rr+R.normal(0,.035)+w*R.normal(0,.055)+w**2*R.uniform(-.02,.09);h=y+w*R.normal(0,.05)+R.normal(0,.012)+.02*np.sin(w*5+i)
        P,N,F=tube(np.c_[q*np.sin(a),h.clip(.025),q*np.cos(a)],R.uniform(.018,.034)*(1-.55*np.abs(w)**3),6);A.append((P,N,F));c=pal[R.integers(5)]*R.uniform(.85,1.08);C.append(np.ones((len(P),3))*c*(.62+.38*ss(.0,.36,P[:,1]))[:,None])
    # 바닥: 마른 풀
    g=np.linspace(0,1,14);P=[];Fa=[]
    for i,t in enumerate(g):
        for k in range(48):a=2*np.pi*k/48;P.append((.84*t*np.sin(a),.05+.20*t**2+.012*np.sin(k*7+i*5),.84*t*np.cos(a)))
    for i in range(13):
        for k in range(48):a,b=i*48+k,i*48+(k+1)%48;Fa+=[(a,a+48,b),(b,a+48,b+48)]
    P=np.array(P);Fa=np.array(Fa);N=nrm(P,Fa);
    if N[:,1].mean()<0:Fa=Fa[:,::-1];N=-N
    A.append((P,N,Fa));C.append(np.ones((len(P),3))*np.array((150,112,66))/255*(.75+.12*R.random((len(P),1))))
    n=0;PP=[];NN=[];FF=[]
    for P,N,F in A:PP.append(P);NN.append(N);FF.append(F+n);n+=len(P)
    return np.concatenate(PP),np.concatenate(NN),np.concatenate(FF),None,np.concatenate(C).clip(0,1),None,.95
def make_eggs():
    P,N,F,U=egg(.95);glb(O+'egg.glb',[(P,N,F,U,None,T1,.55)])
    L=[nest()]
    for (x,z,rx,ry,rz,s,t) in((-.31,.17,.16,.4,.32,.80,T1),(.32,.12,.14,2.2,-.34,.78,T2),(.0,-.30,-.30,4.0,.04,.84,T3)):
        p,q=turn(P*s,N,rx,ry,rz,np.array((x,.10,z)));L.append((p,q,F,U,None,t,.55))
    glb(O+'nest.glb',L)
# ---------- 뼈 ----------
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cap(G,a,b,ra,rb):a,b=np.array(a,float),np.array(b,float);d=b-a;t=np.clip(((G-a)@d)/(d@d),0,1);return np.linalg.norm(G-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def field(fn,lo,hi,h):
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype('f4');V=fn(G);P,F,_,_=marching_cubes(V,0,spacing=(h,)*3,step_size=1);g=np.stack(np.gradient(V,h),-1);uv=(P/h).T;N=np.stack([map_coordinates(g[...,k],uv,order=1) for k in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True).clip(1e-9)
    # 오목한 곳을 어둡게: 바깥으로 나간 자리의 거리로 잰다
    ao=np.zeros(len(P))
    for d in(.04,.08,.14):ao+=(map_coordinates(V,((P+N*d)/h).T,order=1,mode='nearest')/d).clip(0,1)/3
    f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if (f*N[F[:,0]]).sum()<0:F=F[:,::-1]
    return P+np.array(lo),N,F.copy(),ao
def bonecol(P,ao,seed=1,ground=None):
    r=np.random.default_rng(seed);n=gaussian_filter(r.normal(size=(48,48,48)),2.2);n/=n.std();q=((P-P.min(0))/(np.ptp(P,axis=0).max())*46).T;t=map_coordinates(n,q,order=1)
    c=np.array((246,234,206))/255.*np.ones((len(P),3));w=(ss(1,.35,ao)*.75)[:,None];c=c*(1-w)+np.array((168,128,82))/255*w;c*=1+.03*t[:,None];s=(ss(1.1,2.0,t)*.35)[:,None];c=c*(1-s)+np.array((206,172,118))/255*s
    if ground is not None:g=(ss(ground,0,P[:,1])*.45)[:,None];c=c*(1-g)+np.array((176,132,84))/255*g
    return c.clip(0,1)
def make_bone():
    def f(G):
        d=cap(G,(-.42,0,0),(0,0,0),.125,.095);d=np.minimum(d,cap(G,(0,0,0),(.42,0,0),.095,.125))
        for s in(-1,1):
            for q in(-1,1):e=np.linalg.norm(G-np.array((s*.60,q*.135+.01*s,.0)),axis=-1)-(.165 if q>0 else .152);d=smin(d,e,.075)
        return d
    P,N,F,ao=field(f,(-.86,-.4,-.26),(.86,.4,.26),.02);a=.12;c,s=np.cos(a),np.sin(a);M=np.array([[c,-s,0],[s,c,0],[0,0,1]]);glb(O+'bone.glb',[(P@M.T,N@M.T,F,None,bonecol(P,ao),None,.62)])
def make_fossil():
    sp=lambda x:.98-.30*((x-.05)/1.35)**2+.05*np.sin(x*2.2)       # 등뼈 높이
    def f(G):
        d=np.full(G.shape[:-1],9.,'f4');X=np.linspace(-1.42,1.36,17)
        for i,x in enumerate(X):    # 등뼈 마디와 가시
            r=.098*(1-.45*abs((x-.05)/1.5)**2);y=sp(x);e=np.linalg.norm((G-np.array((x,y,0)))/np.array((.86,1,1.1)),axis=-1)*.9-r;e=smin(e,cap(G,(x,y,0),(x-.05,y+.23*(1-.5*abs(x/1.5)),0),r*.55,r*.30),.04);d=smin(d,e,.035)
        for a,b in zip(X[:-1],X[1:]):d=smin(d,cap(G,(a,sp(a),0),(b,sp(b),0),.05,.05),.03)
        for i,x in enumerate(np.linspace(-.82,.86,7)):   # 갈비뼈 7쌍: 땅에서 휘어 올라온다
            L=1-.42*abs((x-.04)/.95)**2.2;y=sp(x)
            for s in(-1,1):
                a=np.linspace(0,1,15);w=.60*L;q=np.full(G.shape[:-1],9.,'f4');p=np.c_[x-.16*a*a+.02*s,y-(y+.10)*a**1.55,s*w*np.sin(np.pi*(.06+.80*a))/.98]
                for k in range(14):q=np.minimum(q,cap(G,p[k],p[k+1],.066*(1-.40*a[k]),.066*(1-.40*a[k+1])))
                d=smin(d,q,.03)
        return np.maximum(d,-G[...,1]-.03)
    P,N,F,ao=field(f,(-1.7,-.1,-.86),(1.6,1.4,.86),.022);Q=[(P,N,F,None,bonecol(P,ao,5,.34),None,.68)]
    # 흙무더기
    g=np.linspace(0,1,30);V=[];Fa=[];K=96
    for i,t in enumerate(g):
        for k in range(K):
            a=2*np.pi*k/K;rr=1+.07*np.sin(3*a+.6)+.05*np.sin(5*a+2);V.append((1.62*t*rr*np.sin(a),.20*(1-t**2.1)**1.2+.018*np.sin(9*t+4*a)*(1-t),.98*t*rr*np.cos(a)))
    for i in range(29):
        for k in range(K):a,b=i*K+k,i*K+(k+1)%K;Fa+=[(a,a+K,b),(b,a+K,b+K)]
    V=np.array(V);Fa=np.array(Fa);M=nrm(V,Fa)
    if M[:,1].mean()<0:Fa=Fa[:,::-1];M=-M
    n=gaussian_filter(np.random.default_rng(4).normal(size=(64,64)),1.4);n/=n.std();t=map_coordinates(n,((V[:,[0,2]]/3.6+.5)*62).T,order=1);C=np.array((198,152,98))/255*(1+.05*t[:,None])*(.86+.14*ss(0,.16,V[:,1]))[:,None];Q.append((V,M,Fa,None,C.clip(0,1),None,1.))
    glb(O+'fossil.glb',Q)
if __name__=='__main__':make_eggs();make_bone();make_fossil()
