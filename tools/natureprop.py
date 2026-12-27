# 무지개·버섯을 코드로 빚는다 (트리포 크레딧 안 듦).  python tools/natureprop.py 나올폴더/
import sys,numpy as np
from scipy.ndimage import gaussian_filter
from dinoprop import ss,nrm,smin,field
import seaprop
from seaprop import rgb,mix,glb
O=sys.argv[1] if len(sys.argv)>1 else 's/'
def grid(X,C,ro,wrap=False,out=None):
    """X[a,b,3] 격자를 면으로. wrap: 첫 축이 한 바퀴 이어진다. out: 바깥쪽을 알려 주는 함수"""
    A,B=X.shape[:2];I=np.arange(A*B).reshape(A,B);I=np.r_[I,I[:1]] if wrap else I;a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel();F=np.r_[np.c_[a,b,c],np.c_[b,d,c]];P=X.reshape(-1,3)
    P=P+0;F=F[np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)>1e-12];M=nrm(P,F)
    if (M*out(P)).sum()<0:F=F[:,::-1];M=-M
    return P,M,F,C.reshape(-1,3),ro
def puffs(S,c,h=.036,lo=None,hi=None):
    """동그란 덩어리 여러 개를 부드럽게 이은 구름"""
    S=np.array(S,float)
    def f(G):
        d=None
        for x,y,z,r in S:e=np.linalg.norm(G-(x,y,z),axis=-1)-r;d=e if d is None else smin(d,e,.05)
        return np.maximum(d,-G[...,1])
    q=S[:,3:].max()+.02;P,N,F,ao=field(f,tuple(np.r_[S[:,0].min()-q,-.05,S[:,2].min()-q]),tuple(S[:,:3].max(0)+q),h)
    C=mix(rgb(196,212,236),rgb(255,255,255),ss(.0,.42,P[:,1]))*(.88+.12*ss(.1,.8,ao))[:,None];return P,N,F,C,.9
def rainbow():
    cols=[rgb(236,92,92),rgb(246,152,84),rgb(250,212,96),rgb(126,200,116),rgb(98,178,232),rgb(104,122,214),rgb(168,118,208)];n=7;R1,w=2.0,.118;R0=R1-n*w
    a=np.linspace(0,np.pi,97)[:,None];m=11;L=[]
    for i,c in enumerate(cols):   # 색마다 도톰한 띠 하나
        t=np.linspace(0,2*np.pi,m*2+1)[None];sg=lambda v,p:np.sign(v)*np.abs(v)**p;r=R1-(i+.5)*w+sg(np.cos(t),.55)*w*.505;z=sg(np.sin(t),.62)*.115;X=np.stack([np.cos(a)*r,np.sin(a)*r,np.broadcast_to(z,(len(a),t.size))],-1)
        rc=R1-(i+.5)*w;C=np.ones_like(X)*c*(.90+.10*ss(0,1,np.abs(np.sin(t))))[...,None];P=X.reshape(-1,3)
        def out(P,rc=rc):q=np.hypot(P[:,0],P[:,1]);u=P[:,:2]/q[:,None];return np.c_[u*(q-rc)[:,None],P[:,2]]
        L.append(grid(X,C,.75,out=out))
    c=R1-n*w/2;base=[(-.46,.20,.02,.30),(-.12,.34,.05,.38),(.30,.27,.0,.35),(.62,.14,.06,.22),(-.72,.12,.0,.20),(.08,.16,.30,.27),(-.30,.13,.27,.22),(.40,.12,.24,.21),(.05,.18,-.27,.27),(-.35,.14,-.22,.23),(.42,.13,-.20,.22)]
    for s in(-1,1):L.append(puffs([(s*(c+.02)+s*x*.92,y*.95,z,r*.95) for x,y,z,r in base],None))
    glb(O+'rainbow.glb',[L],[dict(mesh=0)])
def shroom(at,H,R,lean,cap,seed,q=1.,rnd=.86):
    """버섯 하나: 기둥, 치마, 갓(흰 점은 도톰하게), 갓 밑 주름"""
    r=np.random.default_rng(seed);L=[];nA=int(112*q)//4*4;A=np.linspace(0,2*np.pi,nA,endpoint=False)[:,None];lx,lz=lean;hc=H*.62
    def place(x,y,z):   # 위로 갈수록 살짝 기운다
        k=(y/H).clip(0,1.3)**1.6;return np.stack([x+at[0]+lx*k,y,z+at[1]+lz*k],-1)
    ax=lambda P:place(np.zeros(len(P)),P[:,1],np.zeros(len(P)))
    # 기둥
    t=np.linspace(0,1,int(34*q))[None];sr=R*np.interp(t,[0,.13,.32,.6,1],[.30,.44,.36,.27,.25]);sr=gaussian_filter(sr*np.ones_like(A),(0,2.2*q),mode='nearest')*(1+.03*np.sin(3*A+seed)+.010*np.sin(11*A+t*3));sr[:,0]=0;y=t*(hc+H*.10);y[0,:2]=0;X=place(np.sin(A)*sr,y*np.ones_like(A),np.cos(A)*sr)
    C=mix(rgb(222,196,160),rgb(255,246,226),ss(0,.5,t)*np.ones_like(A));C=C*(.965+.035*np.sin(23*A+t*5))[...,None]*(1-.22*ss(.72,1,t))[...,None];L.append(grid(X,C,.85,True,lambda P:(P-ax(P))*(1,0,1)))
    # 치마
    t=np.linspace(0,1,14)[None];wv=.02*np.sin(9*A+seed)*t;sr=R*(.27+.24*t**1.3+wv);y=hc*(.80-.17*t**1.6)+R*wv*.8;X=place(np.sin(A)*sr,y,np.cos(A)*sr);C=mix(rgb(240,222,192),rgb(255,250,236),t*np.ones_like(A))
    g=grid(X,C,.85,True,lambda P:np.tile((0,1,0),(len(P),1)));L.append(g);P,M,F,cc,ro=g;L.append((P-M*R*.022,-M,F[:,::-1],cc*.88,ro))
    # 갓 위
    Hc=H-hc;top=place(np.zeros(1),np.full(1,hc),np.zeros(1))[0]
    def dome(a,th):
        e=th.clip(0,np.pi/2);k=(th-np.pi/2).clip(0);t=(th/1.9).clip(0,1);w=1+(.022*np.sin(2*a+seed)+.012*np.sin(5*a))*t;sr=R*np.sin(e)**.92*np.cos(k*1.0)**.5*w;y=hc+Hc*np.where(th<np.pi/2,np.cos(e)**rnd,-np.sin(k*1.35)*.26);return place(np.sin(a)*sr,y,np.cos(a)*sr)
    t=np.linspace(0,1,int(46*q))[None];th=t*(np.pi/2+.85);X=dome(A*np.ones_like(t),th*np.ones_like(A))
    C=mix(cap*1.0,cap*.66,ss(.45,1.0,t)*np.ones_like(A));C=mix(C,cap*.5+.5*rgb(255,170,120),(1-ss(0,.5,t))*.45*np.ones_like(A));L.append(grid(X,C,.7,True,lambda P:P-top))
    # 흰 점: 갓 겉면을 따라 휘는 도톰한 조각
    S=[((.10,1,.10),.25)]
    for ring,(ph,k,sz) in enumerate(((.70,5,.17),(1.12,8,.135),(1.45,11,.085))):
        for i in range(k):b_=2*np.pi*(i+.5*ring)/k+r.normal(0,.10);p=ph+r.normal(0,.05);S.append(((np.sin(b_)*np.sin(p),np.cos(p),np.cos(b_)*np.sin(p)),sz*r.uniform(.8,1.2)))
    nf=max(12,int(20*q));f=np.linspace(0,2*np.pi,nf,endpoint=False)[:,None];u=np.linspace(0,1,7)[None]
    for d,sz in S:
        d=np.array(d)/np.linalg.norm(d);e1=np.cross(d,(.3,.1,1));e1/=np.linalg.norm(e1);e2=np.cross(d,e1);g=r.uniform(0,6,2);al=u*sz*(1+.10*np.sin(2*f+g[0])+.06*np.sin(3*f+g[1]));V=np.cos(al)[...,None]*d+np.sin(al)[...,None]*(np.cos(f)[...,None]*e1+np.sin(f)[...,None]*e2)
        X_=dome(np.arctan2(V[...,0],V[...,2]),np.arccos(V[...,1].clip(-1,1)));m=X_[0,0]-top;m/=np.linalg.norm(m);X_=X_+m*(R*(.052*(1-u**2.6)**.7-.012)*np.ones_like(f))[...,None];C=mix(rgb(255,250,238),rgb(238,214,190),ss(.7,1,u)*np.ones_like(f));L.append(grid(X_,C,.8,True,lambda P,m=m:np.tile(m,(len(P),1))))
    # 갓 밑 주름
    e=X[:,-1];t=np.linspace(0,1,16)[None,:,None];k0=place(np.zeros(nA),np.full(nA,hc+H*.05),np.zeros(nA))+np.concatenate([np.sin(A),0*A,np.cos(A)],1)*R*.24;U=e[:,None]*(1-t)+k0[:,None]*t;t=t[...,0];U[...,1]+=Hc*.10*np.sin(np.pi*t);g=np.where(np.arange(nA)%4<2,1.,-1.)[:,None]*np.sin(np.pi*t);U[...,1]+=g*R*.016
    C=mix(rgb(250,228,196),rgb(206,166,130),ss(-.6,.6,g)*.55+.25*t);L.append(grid(U,C,.9,True,lambda P:np.tile((0,-1,0),(len(P),1))));return L
def mushroom():
    red=rgb(214,58,48);L=shroom((-.05,-.02),1.0,.46,(.05,.0),red,3)+shroom((.47,.12),.58,.27,(.07,.03),red,8,.7,.78)+shroom((-.44,.24),.38,.19,(-.05,.03),red,5,.6,.62)
    glb(O+'mushroom.glb',[L],[dict(mesh=0)])
if __name__=='__main__':rainbow();mushroom()
