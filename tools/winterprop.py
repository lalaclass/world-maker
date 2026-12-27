# 이글루·지팡이 사탕을 코드로 빚는다 (트리포 크레딧 안 듦).  python tools/winterprop.py 나올폴더/
import sys,numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from dinoprop import ss,smin,cap,field,nrm
from seaprop import rgb,mix,glb
from natureprop import grid
O=sys.argv[1] if len(sys.argv)>1 else 's/'
def smax(a,b,k):return -smin(-a,-b,k)
def noise(P,fr,seed):
    r=np.random.default_rng(seed);v=gaussian_filter(r.normal(size=(40,40,40)),1.2,mode='wrap');v/=v.std();return map_coordinates(v,(P*fr).T.reshape(3,-1),order=1,mode='wrap').reshape(P.shape[:-1])
snow=lambda P,N,ao:mix(rgb(176,202,232),rgb(255,255,255),ss(.10,.85,ao))
def igloo():
    R,Ri=1.0,.84;nr=6;Z0,Z1,Rt=.55,1.42,.46   # 둥근 지붕, 앞으로 나온 문굴
    jit=np.random.default_rng(4).uniform(0,1,(12,))
    def bricks(G):
        """눈벽돌 사이 홈까지의 거리"""
        r=np.linalg.norm(G,axis=-1);el=np.arcsin((G[...,1]/r.clip(1e-6)).clip(-1,1));a=np.arctan2(G[...,0],G[...,2]);h=np.pi/2*.93/nr;row=np.floor(el/h).clip(0,nr);dv=np.abs(el/h-np.round(el/h))*h
        n=np.maximum(3,np.round(np.cos((row+.35)*h)*15));u=a/(2*np.pi)*n+jit[row.astype(int)%12];dh=np.abs(u-np.round(u))/n*2*np.pi*np.cos(el);return np.minimum(dv,np.where(row>=nr,9,dh)),row*37+np.round(np.floor(u))
    def tb(G):
        a=np.arctan2(G[...,1],G[...,0]);h=np.pi/7;dv=np.abs(a/h-np.round(a/h))*h*Rt;w=(Z1-Z0)/3;z=(G[...,2]-Z1)/w;return np.minimum(dv,np.where(np.round(z)==0,9,np.abs(z-np.round(z))*w))
    gr=lambda d:.030*np.exp(-(d/.017)**2)
    def f(G):
        r=np.linalg.norm(G*(1,1.06,1),axis=-1);e,_=bricks(G);q=np.hypot(G[...,0],G[...,1]);out=smin(r-R+gr(e),smax(smax(q-Rt+gr(tb(G)),G[...,2]-Z1,.04),Z0-G[...,2],.02),.035)
        inn=np.minimum(r-Ri,np.maximum(q-Rt+.15,.2-G[...,2]));d=smax(out,-inn,.03)
        for s in S:d=smin(d,np.linalg.norm((G-s[:3])*(1,1.5,1),axis=-1)-s[3],.05)
        g=np.hypot(G[...,0],G[...,2]*.92-.08);gd=np.maximum(np.abs(G[...,1])-.075,g-1.16);d=smin(d,gd,.07)
        return np.maximum(d,-G[...,1])
    r=np.random.default_rng(2);S=[]
    for a in np.r_[np.linspace(.62,2*np.pi-.62,15)]:S.append((np.sin(a)*1.03,.02,np.cos(a)*1.03,r.uniform(.13,.22)))
    for s in(-1,1):S+= [(s*.50,.02,1.02,.15),(s*.52,.02,1.28,.17),(s*.47,.02,1.42,.11)]
    P,N,F,ao=field(f,(-1.34,-.04,-1.36),(1.34,1.06,1.60),.0255)
    e,i=bricks(P);tone=np.random.default_rng(1).uniform(-1,1,997)[(np.abs(i).astype(int)*7)%997];wall=ss(.93,.965,np.linalg.norm(P*(1,1.06,1),axis=1))
    C=snow(P,N,ao);C=mix(C*rgb(236,244,253),rgb(196,220,246),(.5+.5*tone)*wall*.55)*(1+.010*noise(P,14,3)[:,None]);C=mix(C,rgb(104,150,208),np.exp(-(e/.024)**2)*.85*wall*(P[:,1]>.1)*(np.linalg.norm(P*(1,1.06,1),axis=1)<1.03))
    ins=(np.linalg.norm(P*(1,1.06,1),axis=1)<.90)|((np.hypot(P[:,0],P[:,1])<Rt-.10)&(P[:,2]<Z1-.02)&(P[:,2]>0));C=np.where(ins[:,None],mix(rgb(44,78,136),C*rgb(170,200,238),ss(.75,1.5,P[:,2])),C)
    glb(O+'igloo.glb',[[(P,N,F,C.clip(0,1),.85)]],[dict(mesh=0)])
def cane(at,H,r,turn,tilt,n,L):
    """지팡이 사탕 하나"""
    R=H*.185;h=H-R-r;y0=.01;t1=(h-y0);tl=t1+np.pi*R*1.06;s=np.linspace(0,tl,n)
    def cen(s):
        a=((s-t1)/R).clip(0);u=np.where(s<t1,0,R-R*np.cos(a));y=np.where(s<t1,y0+s,h+R*np.sin(a));return u,y,a
    k=56;f=np.linspace(0,2*np.pi,k,endpoint=False)[:,None];u,y,a=cen(s);
    # 끝은 둥글게
    e=(tl-s);rr=r*np.sqrt(np.clip(1-((r*.9-e)/(r*.9)).clip(0,1)**2,0,1));bu=-np.cos(a);bv=np.sin(a);X=np.stack([u+np.cos(f)*rr*bu,y+np.cos(f)*rr*bv,np.sin(f)*rr],-1)
    w=(s/(r*4.6)+f/(2*np.pi))%1;red=ss(.0,.035,w)*(1-ss(.46,.495,w));thin=ss(.70,.725,w)*(1-ss(.775,.80,w));C=mix(np.ones(3)*rgb(255,250,244),rgb(214,36,44),np.maximum(red,thin))
    c,sn=np.cos(turn),np.sin(turn)
    def pl(V):V=V+0;x=V[...,0]+V[...,1]*tilt;return np.stack([x*c+V[...,2]*sn+at[0],V[...,1],-x*sn+V[...,2]*c+at[1]],-1)
    ce=np.broadcast_to(np.stack([u,y,0*u],-1),X.shape).reshape(-1,3);ce=pl(ce);L.append(grid(pl(X),C,.55,True,lambda P,ce=ce:P-ce));return pl
def bow(c,sz,pl,r):
    def f(G):
        G=(G-c)/sz;d=None
        for s in(-1,1):
            q=G*(s,1,1);x=q[...,0];lo=np.sqrt(((x-.52)/.50)**2+(q[...,1]/(.12+.30*x.clip(0,1)))**2+((q[...,2]-.05)/.24)**2)-1;lo=lo*.20;hole=(np.sqrt(((x-.62)/.24)**2+(q[...,1]/.15)**2)-1)*.13;lo=smax(lo,-np.maximum(hole,.10-q[...,2]),.05)
            tl=cap(q,(.05,-.05,.0),(.42,-.95,.10),.11,.17);tl=smax(tl,np.abs(q[...,2]-.03+q[...,1]*.10)-.055,.03);tl=np.maximum(tl,-(q[...,1]+.98-np.abs(x-.40)*.9));e=np.minimum(lo,tl);d=e if d is None else np.minimum(d,e)
        return smin(d,np.linalg.norm(G*(1,1,1.1)-(0,0,.10),axis=-1)-.20,.03)*sz
    P,N,F,ao=field(f,tuple(c-sz*np.array((1.15,1.25,.45))),tuple(c+sz*np.array((1.15,.6,.5))),sz*.036);return P,N,F,mix(rgb(18,92,52),rgb(44,150,82),ss(.2,.9,ao)),.7
def candy():
    L=[];cs=[((-.13,0),1.62,.105,0,0,150)]
    for at,H,r,tn,ti,n in cs:
        n=int(n*1.5)
        pl=cane(at,H,r,tn,ti,n,L);y=H*.50;c=pl(np.array((0,y,0.)));P,N,F,C,ro=bow(np.array((0,0,r*1.18)),r*2.5,None,r);co,sn=np.cos(tn),np.sin(tn);M=np.array([[co,0,sn],[0,1,0],[-sn,0,co]]);L.append((P@M.T+c,N@M.T,F,C,ro))
        # 리본 허리띠
        f=np.linspace(0,2*np.pi,40,endpoint=False)[:,None];v=np.linspace(-1,1,7)[None];q=r*(1.02+.12*(1-v**4));X=pl(np.stack([np.cos(f)*q,y+v*r*.42*np.ones_like(f),np.sin(f)*q],-1));L.append(grid(X,np.ones_like(X)*rgb(36,132,72),.7,True,lambda P,c=c:(P-c)*(1,0,1)))
    r=np.random.default_rng(6);S=[(-.13,0,0,.25),(.07,-.02,.05,.19),(-.31,-.02,.07,.16),(-.02,-.02,-.13,.17),(-.13,-.02,.17,.15),(-.27,-.02,-.10,.13)]
    def f(G):
        d=None
        for x,y,z,q in S:e=np.linalg.norm((G-(x,y,z))*(1,1.75,1),axis=-1)-q;d=e if d is None else smin(d,e,.07)
        return np.maximum(d+.0035*noise(G,6,2),-G[...,1])
    P,N,F,ao=field(f,(-.55,-.04,-.38),(.34,.24,.40),.017);L.append((P,N,F,mix(rgb(188,210,236),rgb(255,255,255),ss(.0,.10,P[:,1])),.9))
    glb(O+'candycane.glb',[L],[dict(mesh=0)])
def rot(rx,ry,rz):
    f=lambda i,t:np.roll(np.roll(np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]]),i,0),i,1)
    return f(1,ry)@f(0,rx)@f(2,rz)
def gift(at,sz,R,c1,c2,h=.019):
    """리본 묶은 선물 상자"""
    b=np.array(sz)/2;w=.17*min(sz[0],sz[2])
    rb=lambda G,b,r:np.linalg.norm((np.abs(G)-(b-r)).clip(0),axis=-1)+np.minimum((np.abs(G)-(b-r)).max(-1),0)-r
    band=lambda G:np.minimum(np.abs(G[...,0]),np.abs(G[...,2]))-w/2
    def f(G):return smin(rb(G,b,.022),smax(rb(G,b+.011,.028),band(G),.006),.004)
    P,N,F,ao=field(f,tuple(-b-.04),tuple(b+.04),h);k=1-ss(-.004,.006,band(P));C=mix(np.ones((len(P),3))*c1,c2,k)*(.90+.10*ss(-b[1],b[1],P[:,1]))[:,None]
    out=[(P,N,F,C,.7)];q=min(sz[0],sz[2])*.34;T=rot(-1.15,.5,0);A,B,D,_,ro=bow(np.zeros(3),q,None,0);out.append((A@T.T+(0,b[1]+q*.16,0),B@T.T,D,np.ones((len(A),3))*c2*(.80+.20*ss(-.5,.8,B[:,2]))[:,None],ro))
    return [(P@R.T+at,N@R.T,F,C,ro) for P,N,F,C,ro in out]
def sack():
    from scipy.interpolate import PchipInterpolator as Pc
    k=np.array([0,.10,.20,.38,.56,.70,.80,.90,1.]);RR=Pc(k,[0,.40,.505,.55,.50,.40,.315,.345,.40]);YY=Pc(k,[0,.0,.07,.27,.48,.62,.71,.80,.87]);n=176;A=np.linspace(0,2*np.pi,n,endpoint=False)[:,None]
    def wall(t,d=0):
        g=ss(.35,.80,t);fold=(.034*np.cos(13*A+.8*np.sin(2*A))+.016*np.cos(21*A+1.3))*g*(1-.45*ss(.84,1,t))+.012*np.sin(3*A+1+5*t)*ss(.1,.3,t)+.010*np.cos(7*A+9*t)*ss(.12,.3,t)*(1-g)
        r=RR(t)*(1+fold/.36*(1 if d==0 else .8))-d;y=YY(t)+.022*np.sin(2*A+.6)*ss(.5,1,t);return np.stack([np.sin(A)*r*1.04+.03*ss(.2,.9,t),y*np.ones_like(A),np.cos(A)*r*.96],-1),fold*g
    t=np.linspace(0,1,66)[None];X,fo=wall(t);L=[];red=rgb(196,30,38)
    C=mix(red*.62,rgb(222,52,54),ss(-.035,.035,fo+.012*np.sin(9*A)*0));C=C*(.72+.28*ss(0,.25,X[...,1]))[...,None];cen=np.array((.02,.42,0.));L.append(grid(X,C,.85,True,lambda P:P-cen))
    ti=np.linspace(1,.62,16)[None];Xi,_=wall(ti,.02);L.append(grid(Xi,np.ones_like(Xi)*mix(rgb(120,18,26),rgb(58,8,14),ss(1,.7,ti)*np.ones_like(A)),.9,True,lambda P:cen*(1,2.2,1)-P))
    f=np.linspace(0,2*np.pi,30);Z=np.stack([np.zeros(30),np.full(30,.72),np.zeros(30)],-1)[None]   # 안쪽을 막는 어두운 바닥
    q=np.linspace(0,1,5)[None];X=np.stack([np.sin(A)*.285*q+.03,np.full((n,5),.80),np.cos(A)*.275*q],-1);L.append(grid(X,np.ones_like(X)*rgb(66,10,16),.9,True,lambda P:np.tile((0,1,0),(len(P),1))))
    # 하얀 털 테두리
    a=np.linspace(0,2*np.pi,720);rim=lambda G:(np.hypot((G[...,0]-.03)/1.04,G[...,2]/.96),np.arctan2(G[...,0]-.03,G[...,2]))
    def fur(G):
        r,an=rim(G);y0=.872+.022*np.sin(2*an+.6);r0=.402*(1+.30*(.034*np.cos(13*an+.8*np.sin(2*an)))/.36);return np.sqrt((r-r0)**2+((G[...,1]-y0)*.92)**2)-.060-.0075*noise(G,15,5)-.0025*noise(G,27,6)
    P,N,F,ao=field(fur,(-.52,.76,-.50),(.56,1.0,.50),.0185);L.append((P,N,F,mix(rgb(206,212,226),rgb(255,253,250),ss(.15,.8,ao)),.95))
    # 금빛 끈: 두 줄을 꼬아 목에 두르고 앞에서 묶는다
    gold=rgb(226,170,58);m=420;a=np.linspace(0,2*np.pi,m,endpoint=False);from_=lambda a:np.stack([np.sin(a)*.352*1.04+.03,.705+.022*np.sin(2*a+.6)*.6,np.cos(a)*.352*.96],-1);v=np.linspace(0,2*np.pi,14)[None];c0=from_(a);T=np.roll(c0,-1,0)-np.roll(c0,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T,(0,1,0));u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(u,T)
    def rope(c0,u,w,a,r,tw):
        rr=r*(1+.16*np.abs(np.sin(tw*a[:,None]+v)));X=c0[:,None]+rr[...,None]*(np.cos(v)[...,None]*u[:,None]+np.sin(v)[...,None]*w[:,None]);C=np.ones_like(X)*gold*(.70+.30*np.abs(np.sin(tw*a[:,None]+v)))[...,None];return X,C,np.repeat(c0,14,0)
    X,C,cc=rope(c0,u,w,a,.024,34);L.append(grid(X,C,.6,True,lambda P,cc=cc:P-cc))
    knot=np.array((.03,.705,.375));sp=np.linspace(0,1,60)
    for s,dx,dy in((-1,.10,.23),(1,.12,.27)):
        c1=knot+np.stack([s*dx*np.sin(sp*1.7),.03*np.sin(sp*np.pi)-dy*sp**1.5,.085*np.sin(sp*1.9)+.02],-1);T=np.gradient(c1,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T,(0,0,1));u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(u,T);X,C,cc=rope(c1,u,w,sp*2,.019,8);L.append(grid(X,C,.6,out=lambda P,cc=cc:P-cc));L.append(ballat(c1[-1],.036,gold))
    L.append(ballat(knot,.047,gold*.95))
    # 선물
    n0=len(L)
    L+=gift((-.10,.96,-.08),(.36,.40,.34),rot(-.10,.35,.16),rgb(42,132,84),rgb(250,232,196))
    L+=gift((.22,.90,-.02),(.27,.34,.27),rot(.10,-.45,-.26),rgb(64,128,206),rgb(255,250,240))
    L+=gift((.02,.90,.21),(.24,.22,.20),rot(.34,.12,.06),rgb(246,196,72),rgb(204,44,56))
    Z=[];cane((0,0),.62,.036,0,0,150,Z);M=rot(-.12,2.75,.24)
    P,N,F,C,ro=Z[0];L.append((P@M.T+np.array((-.27,.72,.06)),N@M.T,F,C,ro))
    for i in range(n0,len(L)):   # 자루 목 밖으로 삐져나오지 않게 안쪽으로 모으고, 안 보이는 아래는 뺀다
        P,N,F,C,ro=L[i];d=P[:,[0,2]]-(.03,0);q=np.hypot(*d.T).clip(1e-6);lim=np.interp(P[:,1],[.80,.93],[.265,.36]);k=np.minimum(1,lim/q);P=P.copy();lo=P[:,1]<.93;P[lo]=np.c_[d[lo,0]*k[lo]+.03,P[lo,1],d[lo,1]*k[lo]];F=F[(P[F][:,:,1]>.79).any(1)];u,v=np.unique(F,return_inverse=True);L[i]=(P[u],N[u],v.reshape(-1,3),C[u],ro)
    glb(O+'giftsack.glb',[L],[dict(mesh=0)])
def ballat(c,r,col):
    from seaprop import ball
    P,F=ball(20,14);return P*r+c,P.copy(),F,np.ones((len(P),3))*col*(.8+.2*P[:,1:2].clip(0,1)),.6
if __name__=='__main__':igloo();candy();sack()
