# 불가사리·진주조개를 코드로 빚는다 (트리포 크레딧 안 듦).  python tools/seaprop.py 나올폴더/
import json,struct,sys,numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from dinoprop import ss,lin,nrm,smin,cap,field
O=sys.argv[1] if len(sys.argv)>1 else 's/'
rgb=lambda *c:np.array(c)/255.
def mix(a,b,k):k=np.asarray(k)[...,None];return a*(1-k)+b*k
def glb(out,meshes,nodes,clips=()):
    """meshes: [[(P,N,F,색,거칠기)...]...]  nodes: [dict(mesh,translation,rotation)]  clips: [(이름,마디,시간,돌림)]"""
    B=bytearray();j=dict(asset=dict(version='2.0',generator='seaprop'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='root',children=list(range(1,len(nodes)+1)))]+nodes,meshes=[],accessors=[],bufferViews=[],materials=[])
    def add(a,typ,ct,tg=None,mm=False):
        while len(B)%4:B.append(0)
        v=dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes);tg and v.update(target=tg);j['bufferViews'].append(v);B.extend(a.tobytes());d=dict(bufferView=len(j['bufferViews'])-1,componentType=ct,count=len(a),type=typ)
        if mm:d['min']=np.atleast_1d(a.min(0)).tolist();d['max']=np.atleast_1d(a.max(0)).tolist()
        j['accessors'].append(d);return len(j['accessors'])-1
    n=0
    for M in meshes:
        G={}   # 재질이 같은 조각은 하나로 합쳐 그리는 횟수를 줄인다
        for P,N,F,C,ro in M:g=G.setdefault(0 if ro==0 else .8,[[],[],[],[],0]);g[0].append(P);g[1].append(N);g[2].append(F+g[4]);g[3].append(np.clip(C,0,1));g[4]+=len(P)
        M=[(*[np.concatenate(x) for x in g[:4]],ro) for ro,g in G.items()]
        pr=[]
        for P,N,F,C,ro in M:
            n+=len(F);c=(np.c_[lin(np.clip(C,0,1)),np.ones(len(C))]*65535).round().astype('<u2');k=add(c,'VEC4',5123,34962);j['accessors'][k]['normalized']=True
            j['materials'].append(dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=ro),**(dict(extensions=dict(KHR_materials_unlit={})) if ro==0 else {})));pr.append(dict(attributes=dict(POSITION=add(P.astype('<f4'),'VEC3',5126,34962,True),NORMAL=add(N.astype('<f4'),'VEC3',5126,34962),COLOR_0=k),indices=add(F.astype('<u4').ravel(),'SCALAR',5125,34963),material=len(j['materials'])-1))
        j['meshes'].append(dict(primitives=pr))
    if clips:
        j['animations']=[dict(name=nm,channels=[dict(sampler=0,target=dict(node=nd,path='rotation'))],samplers=[dict(input=add(t.astype('<f4'),'SCALAR',5126,None,True),output=add(q.astype('<f4'),'VEC4',5126),interpolation='LINEAR')]) for nm,nd,t,q in clips]
    if any('extensions' in m for m in j['materials']):j['extensionsUsed']=['KHR_materials_unlit']
    while len(B)%4:B.append(0)
    j['buffers']=[dict(byteLength=len(B))];J=json.dumps(j).encode();J+=b' '*(-len(J)%4);open(out,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(B))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(B),b'BIN\0')+B);print(out,n,'면',len(B)//1024,'KB')
def ball(n=10,m=6):
    P=[(np.sin(t)*np.sin(a),np.cos(t),np.sin(t)*np.cos(a)) for t in np.linspace(0,np.pi,m+1) for a in np.linspace(0,2*np.pi,n,endpoint=False)];F=[]
    for i in range(m):
        for k in range(n):a,b=i*n+k,i*n+(k+1)%n;F+=[(a,a+n,b),(b,a+n,b+n)]
    P,F=np.array(P),np.array(F);w=(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*P[F].mean(1)).sum(1);F=F[np.abs(w)>1e-9];return P,(F if w.sum()>0 else F[:,::-1])
def star():
    r=np.random.default_rng(5);arms=[]
    for i in range(5):
        a=2*np.pi*i/5+r.normal(0,.05);bend=r.uniform(-.28,.28);L=r.uniform(.47,.52);t=np.linspace(0,1,7);b=a+bend*t**1.6
        arms.append(np.c_[np.cumsum(np.r_[0,np.sin(b[1:])*L/6]),np.full(7,.0),np.cumsum(np.r_[0,np.cos(b[1:])*L/6])])
    rad=lambda t:.150*(1-t)**.85+.050
    def f(G):
        Q=G*np.array((1,1.45,1));d=None
        for A in arms:
            e=np.full(G.shape[:-1],9.,'f4')
            for k in range(6):e=np.minimum(e,cap(Q,A[k],A[k+1],rad(k/6),rad((k+1)/6)))
            d=e if d is None else smin(d,e,.055)
        return -smin(-d/1.12,G[...,1]+.0,.018)
    P,N,F,ao=field(f,(-.72,-.05,-.72),(.72,.24,.72),.0135)
    R=np.hypot(P[:,0],P[:,2]);nz=gaussian_filter(r.normal(size=(90,90)),1.0);nz/=nz.std();fine=map_coordinates(nz,((P[:,[0,2]]+.75)*58).T,order=1)
    C=mix(rgb(128,92,186),rgb(236,140,158),ss(.16,.56,R));C=mix(C,rgb(250,196,186),ss(.02,-.0,P[:,1]-.03)*.45)*(1+.035*fine[:,None]);C*=(.80+.20*ss(.0,.75,ao))[:,None]
    top=N[:,1]>.25;T=cKDTree(P[top][:,[0,2]]);PT,NT=P[top],N[top];S,SF=ball();out=[];n=0
    Z=[]
    def bump(x,z,q,c):
        nonlocal n
        if q<.0145 and any(np.hypot(x-a,z-b)<(q+e)*1.12 for a,b,e in Z):return
        Z.append((x,z,q))
        i=T.query((x,z))[1];p,m=PT[i],NT[i];u=np.cross(m,(0,.1,1));u/=np.linalg.norm(u);v=np.cross(u,m);X=S*np.array((1,.72,1))*q;V=p+X[:,:1]*u+X[:,1:2]*m+X[:,2:]*v;M=S/np.array((1,.72,1));M=M[:,:1]*u+M[:,1:2]*m+M[:,2:]*v;M/=np.linalg.norm(M,axis=1,keepdims=True)
        out.append((V,M,SF+n,np.ones((len(S),3))*c*(.86+.14*S[:,1:2].clip(0,1))));n+=len(S)
    cr=rgb(255,240,214)
    for A in arms:
        s=np.linspace(0,1,7);at=lambda t:np.array([np.interp(t,s,A[:,k]) for k in(0,2)])
        for t in np.linspace(.115,.98,11):
            p=at(t);d=at(min(1,t+.02))-at(t-.02);d/=np.linalg.norm(d);w=np.array((d[1],-d[0]));bump(*p,.021*(1-.42*t),cr)
            for sd in(-1,1):
                if t>.2:bump(*(p+w*sd*rad(t)*.50+d*.02),.0140*(1-.35*t),cr)
                if t>.3:bump(*(p+w*sd*rad(t)*.84),.0105*(1-.25*t),cr*.97)
    pass
    bump(0,0,.019,cr);b=[np.concatenate(x) for x in zip(*out)]
    glb(O+'starfish.glb',[[(P,N,F,C,.72),(*b,.55)]],[dict(mesh=0)])
# ---------- 진주조개 ----------
NR=17;A0=1.50;dd,rr=.40,.50
def valve(sg):
    """sg=+1 위 껍데기, -1 아래 껍데기. 경첩이 (0,0,0), 앞은 +z. 두 장의 가장자리 물결이 맞물린다"""
    na,nt=170,24;a=np.linspace(-A0,A0,na+1)[:,None];t=np.linspace(0,1,nt+1)[None]**.85;rib=np.cos(a/A0*np.pi*NR);fade=ss(A0,A0*.72,np.abs(a))
    rho=(dd*np.cos(a)+np.sqrt((rr**2-(dd*np.sin(a))**2).clip(0)))*(1+.030*rib*fade);x=np.sin(a)*rho*t;z=np.cos(a)*rho*t
    r0=(dd*np.cos(a)+np.sqrt((rr**2-(dd*np.sin(a))**2).clip(0)))*t;q=np.hypot(np.sin(a)*r0,np.cos(a)*r0-dd)/rr;q=np.where(t>.999,1,q);dome=.185*(1-q.clip(0,1)**2.3)**.62*ss(0,.55,z*np.ones_like(t))**.55;rp=rib*fade*t**.8
    yo=sg*dome+.0135*rp+sg*.004;yi=sg*(dome-.022).clip(0)*.97+.0135*rp*t**2-sg*.004
    x=x*np.ones_like(t);sh=lambda y:np.stack([x,y,z],-1);W=nt+1;I=np.arange((na+1)*W).reshape(na+1,W);a_,b_,c_,d_=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel();G=np.r_[np.c_[a_,b_,c_],np.c_[b_,d_,c_]]
    tt=np.broadcast_to(t,x.shape);aa=np.broadcast_to(a,x.shape);R=np.broadcast_to(rib*fade,x.shape)
    band=.5+.5*np.sin(tt*17+.7*np.sin(aa*2.1)+.25*R);co=mix(rgb(250,232,214),rgb(232,142,146),band**1.6*.78*ss(.05,.35,tt));co=co*(.88+.12*ss(-.9,.5,R*tt**.5))[...,None]
    h=aa*2.6+tt*5.5;iri=np.stack([.975+.025*np.cos(h),.925+.030*np.cos(h+2.2),.955+.035*np.cos(h+4.2)],-1);ci=mix(iri,rgb(244,196,190),ss(.80,1.0,tt)*.75);ci=ci*(.93+.07*ss(-.9,.4,R*tt))[...,None]
    out=[]
    for Y,C,o in((yo,co,1),(yi,ci,-1)):
        V=sh(Y).reshape(-1,3);F=G if sg*o<0 else G[:,::-1];M=nrm(V,F)
        if (M[:,1]*sg*o).sum()<0:F=F[:,::-1];M=-M
        out.append((V,M,F,C.reshape(-1,3),.55 if o>0 else .28))
    # 테두리
    e=np.r_[I[:,-1]];U=np.r_[out[0][0][e],out[1][0][e]];k=len(e);i=np.arange(k-1);F=np.r_[np.c_[i,i+1,i+k],np.c_[i+1,i+k+1,i+k]];M=nrm(U,F)
    if (M*(U-(0,0,dd))).sum()<0:F=F[:,::-1];M=-M
    out.append((U,M,F,np.ones((len(U),3))*rgb(250,222,206),.5));return out
def clam():
    S,SF=ball(64,44);hy=.190;lo=valve(-1);up=valve(1);c=np.array((0,-.055,dd+.03))
    def f(G):
        X=G/np.array((.25,1,.215));q=np.hypot(X[...,0],X[...,2]);an=np.arctan2(X[...,0],X[...,2]);w=1+.055*np.sin(9*an)+.03*np.sin(5*an+1);d=None
        for y,s,th in((-.045,1.0,.040),(.012,.80,.034)):
            e=np.maximum((q/w-s)*.2,0);h=G[...,1]-y-.012*np.sin(9*an+y*60)*(q/s).clip(0,1)**2;g=np.sqrt((e*1.1)**2+(h*.9)**2)-th;d=g if d is None else smin(d,g,.012)
        W=G+c;q=np.hypot(W[...,0],W[...,2]-dd)/rr;return np.maximum(d,-(.185*(1-q.clip(0,1)**2.3)**.62*ss(0,.55,W[...,2])**.55-.026)-W[...,1])
    P,N,F,ao=field(f,(-.36,-.12,-.32),(.36,.10,.32),.0135);C=mix(rgb(222,150,128),rgb(255,222,198),ss(.15,.85,ao));flesh=(P+c,N,F,C,.42)
    pr=.092;p=S*pr+np.array((0,.045+pr*.80,0))+c;y=S[:,1]
    # 진주 윤기: 위는 크림빛, 허리는 분홍·연둣빛이 돌고, 아래는 잿빛 보라로 어두워졌다가 바닥에서 되비친 빛으로 다시 밝아진다
    pc=mix(rgb(150,130,156),rgb(226,198,204),ss(-.75,.15,y));pc=mix(pc,rgb(246,234,222),ss(.10,.8,y));pc=mix(pc,rgb(226,232,222),np.exp(-((y-.30)/.13)**2)*.55);pc=mix(pc,rgb(244,196,204),np.exp(-((y+.12)/.20)**2)*.55);pc=mix(pc,rgb(246,220,204),ss(-.55,-.95,y)*.8)
    for d,q,k in(((-.42,.62,.66),.17,1.),((-.42,.62,.66),.46,.55),((.55,.30,.78),.13,.40),((.3,.55,-.78),.20,.7)):
        d=np.array(d)/np.linalg.norm(d);an=np.arccos((S@d).clip(-1,1));pc=mix(pc,rgb(255,255,255),k*np.exp(-(an/q)**2 if q>.4 else -(an/q)**4))
    pearl=(p,S,SF,pc,0)
    
    # 경첩
    kn=S*np.array((.30,.017,.020));hin=(kn,S,pearl[2],np.ones((len(S),3))*rgb(196,150,112),.6)
    sh=np.array((0,hy,-dd));T=np.array((0,.35,1.0,1.35,1.5,1.62,2.1,2.4,2.9,3.3,3.6));A=np.array((62,62,60,24,4,0,0,5,40,60,62.));tt=np.linspace(0,3.6,73);from scipy.interpolate import PchipInterpolator as Pc
    an=-np.radians(Pc(T,A)(tt));q=np.c_[np.sin(an/2),0*an,0*an,np.cos(an/2)]
    glb(O+'clam.glb',[lo+[flesh,pearl,hin],up],[dict(name='low',mesh=0,translation=sh.tolist()),dict(name='lid',mesh=1,translation=sh.tolist(),rotation=q[0].tolist())],[('open',2,tt,q)])
if __name__=='__main__':star();clam()
