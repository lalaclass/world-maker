# 동화 속 성 둘(큰 성 fort, 뾰족 성 castle)을 코드로 빚는다 (트리포 크레딧 안 듦).  python tools/castleprop.py 나올폴더/
import sys,numpy as np
from dinoprop import ss
from seaprop import rgb,mix,glb
from natureprop import grid
O=sys.argv[1] if len(sys.argv)>1 else 's/'
R=np.random.default_rng(11);L=[];SOL=[];pi=np.pi
WALL,WALL2,STONE,BASE=rgb(250,234,206),rgb(240,216,182),rgb(226,198,160),rgb(196,172,146)
BLUE,BLUE2=rgb(58,116,206),rgb(38,82,166);GOLD=rgb(246,190,64);WOOD=rgb(150,92,52);IRON=rgb(86,78,84);RED=rgb(222,64,84);GLOW=rgb(255,206,104)
ROOF=[BLUE,BLUE2];CORAL,CORAL2=rgb(238,104,92),rgb(188,62,70);LEAF,LEAF2=rgb(118,182,84),rgb(62,128,62);PINK=rgb(250,150,176)
def put(P,N,F,C,ro):L.append((P,N,F,np.broadcast_to(C,P.shape)*1.,ro))
yaw=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])   # a 만큼 +z 를 +x 쪽으로
def rbox(c,b,r,col,M=None,ro=.85,cell=9):
    """모서리가 둥근 상자. c 가운데, b 반쪽 크기, cell 큰 면을 나누는 간격(그늘이 번지지 않게)"""
    b=np.array(b,float);r=min(r,b.min()*.98);V=[];F=[];k=0
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        for s in(-1,1):
            g=lambda q:np.r_[-b[q],np.linspace(-(b[q]-r),b[q]-r,max(2,int(np.ceil(2*b[q]/cell))+1)),b[q]];A,B=np.meshgrid(g(u),g(v),indexing='ij');n,m=A.shape;p=np.zeros((n*m,3));p[:,ax]=s*b[ax];p[:,u]=A.ravel();p[:,v]=B.ravel();V.append(p)
            for i in range(n-1):
                for j in range(m-1):
                    a=k+i*m+j;q=[a,a+m,a+1,a+1,a+m,a+m+1];q=q if s>0 else q[::-1];F+=[q[:3],q[3:]]
            k+=n*m
    V=np.concatenate(V);q=V.clip(-(b-r),b-r);N=V-q;N/=np.linalg.norm(N,axis=1,keepdims=True);P=q+N*r
    if M is not None:P=P@M.T;N=N@M.T
    put(P+np.array(c),N,np.array(F),col,ro)
def tone(c,k=.05):return c*(1+R.uniform(-k,k))
def lathe(cx,cz,prof,col,n=40,ro=.85,sx=1,sz=1,p=2,m=1):
    """돌려 만든 몸통. prof [(반지름,높이)], p 가 크면 네모에 가깝다"""
    a=np.linspace(0,2*pi,n,endpoint=False)[:,None];pr=np.array(prof,float);t=np.arange(len(pr));u=np.linspace(0,len(pr)-1,(len(pr)-1)*m+1);r=np.interp(u,t,pr[:,0])[None];y=np.interp(u,t,pr[:,1])[None]
    k=(np.abs(np.sin(a))**p+np.abs(np.cos(a))**p)**(-1/p);X=np.stack([cx+np.sin(a)*k*r*sx,y*np.ones_like(a),cz+np.cos(a)*k*r*sz],-1);C=col(X) if callable(col) else np.ones_like(X)*col
    e=np.gradient(np.array([r[0],y[0]]),axis=1)
    L.append(grid(X,C,ro,True,lambda P,s=np.sign((e[1]*r[0].clip(.01)).sum()) or 1:np.c_[P[:,0]-cx,0*P[:,0],P[:,2]-cz] if abs(np.ptp(y))>1e-6 else np.tile((0,1,0),(len(P),1))))
def ball(c,r,col=GOLD,ro=.4):
    from seaprop import ball as B
    P,F=B(14,10);put(P*r+np.array(c),P.copy(),F,col,ro)
def roof(cx,cz,r,y,h,rows,n,sx=1,sz=1,p=2,tiles=None):
    """기와를 한 줄씩 겹쳐 얹은 고깔 지붕. 끝이 살짝 들린다"""
    c1,c2=ROOF;tiles=tiles or max(10,int(r*22));a=np.linspace(0,2*pi,n,endpoint=False)[:,None];k=(np.abs(np.sin(a))**p+np.abs(np.cos(a))**p)**(-1/p)
    prof=lambda t:r*((1-t)**1.12*.93+.07*(1-t)**7)
    for i in range(rows):
        t0,t1=i/rows,min(1,(i+1.12)/rows);nt=max(6,round(tiles*(1-.62*i/rows)));w=a/(2*pi)*nt+.5*(i%2);sc=np.abs(np.sin(pi*w))**.6   # 기와 하나하나의 둥근 끝
        q=np.array([0,.0,.45,1.])[None];t=t0+(t1-t0)*q;out=np.array([-.05,.030,.024,-.004])[None]*(r/.8)**.4;R0=prof(t)+out*(1-.35*i/rows);Y=y+h*t;Y=Y+np.array([.02,0,0,0])[None]
        Y=Y+(1-sc)*h/rows*.30*np.array([1,1,.25,0])[None];R0=R0-(1-sc)*.018*np.array([0,1,1,0])[None]
        X=np.stack([cx+np.sin(a)*k*R0.clip(0)*sx,Y,cz+np.cos(a)*k*R0.clip(0)*sz],-1);tn=np.random.default_rng(i+int(cx*10)+50).uniform(-.10,.10,nt+1)[np.floor(w).astype(int)%nt]
        C=mix(c2,c1,(.35+.65*sc)*np.array([.0,.75,1,1])[None])*(1+tn)[...,None]*(1+.16*i/rows);L.append(grid(X,C,.6,True,lambda P:np.c_[P[:,0]-cx,np.full(len(P),.2),P[:,2]-cz]))
    lathe(cx,cz,[(prof(q)*.90,y+h*q) for q in np.linspace(0,.97,7)],c2*.8,n,.9,sx,sz,p)   # 기와 틈으로 하늘이 비치지 않게
    lathe(cx,cz,[(0,y+.03),(r*.97,y+.03)],c2*.55,n,.9,sx,sz,p);SOL.append(('cone',cx,cz,r*max(sx,sz),y,h))
def flag(cx,cz,y,s=1,col=RED,ph=0):
    lathe(cx,cz,[(.030*s,y-.15),(.024*s,y+.62*s)],GOLD*.92,8,.5);ball((cx,y,cz),.075*s);ball((cx,y+.64*s,cz),.048*s)
    u=np.linspace(0,1,14)[:,None];v=np.linspace(-1,1,5)[None];X=np.stack([cx+.02+u*.62*s*np.ones_like(v),y+.42*s+v*.17*s*(1-u)+.03*s*np.sin(u*5+ph),cz+.07*s*np.sin(u*6.5+ph)*u**.5*np.ones_like(v)],-1);C=mix(col*.86,col,.5+.5*np.sin(u*6.5+ph+1)*np.ones_like(v))
    for d in(1,-1):L.append(grid(X+np.array((0,0,.006*d)),C,.8,out=lambda P,d=d:np.tile((0,0,d),(len(P),1))))
def onwall(cx,cz,r,a):
    """둥근 벽 위의 자리와 방향"""
    return np.array((cx+np.sin(a)*r,0,cz+np.cos(a)*r)),yaw(a)
def arch(o,M,y,w,h,pane,frame=STONE,fr=.035,sill=True):
    """둥근 머리 창문. o 벽 위 자리, w 반너비, h 네모 부분 높이"""
    t=np.linspace(0,pi,13);path=np.r_[[(w,0)],np.c_[np.cos(t)*w,h+np.sin(t)*w],[(-w,0)]]
    c=np.array((0,(h+w)/2));q=np.linspace(0,1,4)[None,:,None];X=c+(np.r_[path,path[:1]][:,None]-c)*q;X=np.concatenate([X,np.full(X.shape[:2]+(1,),.012)],-1);yy=X[...,1]/(h+w);C=pane(yy) if callable(pane) else np.ones_like(X)*pane
    P,N,F,C,ro=grid(X,C,.45,out=lambda P:np.tile((0,0,1),(len(P),1)));P=P+(0,y,0);L.append((P@M.T+o,N@M.T,F,C,ro))
    T=np.gradient(path,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);nn=np.c_[T[:,1],-T[:,0]];v=np.linspace(0,2*pi,8,endpoint=False);rr=fr
    X=np.stack([np.c_[path+nn*np.cos(b)*rr,np.full(len(path),.015)+np.sin(b)*rr*1.1] for b in v],0);cc=np.repeat(np.c_[path,np.full(len(path),.015)][None],8,0).reshape(-1,3);P,N,F,C,ro=grid(X,np.ones_like(X)*frame,.8,True,lambda P:P-cc);P=P+(0,y,0);L.append((P@M.T+o,N@M.T,F,C,ro))
    if sill:rbox(M@np.array((0,y-.03,.045))+o,(w+.06,.04,.065),.02,frame*.96,M)
    # 창살
    if sill:rbox(M@np.array((0,y+(h+w)*.48,.018))+o,(.014,(h+w)*.47,.014),.006,frame*.9,M);rbox(M@np.array((0,y+h*.72,.018))+o,(w*.95,.014,.014),.006,frame*.9,M)
glow=lambda yy:mix(rgb(255,176,78),rgb(255,226,142),yy.clip(0,1))
def stones(o,M,w,y0,y1,n,flat=True,seed=0,cyl=None):
    """벽에 드문드문 드러난 벽돌. cyl=(cx,cz,r,각도 범위) 면 둥근 벽"""
    g=np.random.default_rng(seed);done=[]
    for _ in range(n*14):
        if len(done)>=n:break
        row=g.integers(0,max(1,int((y1-y0)/.17)));y=y0+.085+row*.17;x=g.uniform(-w,w)
        if any(abs(y-b)<.05 and abs(x-a)<.42 for a,b in done):continue
        done.append((x,y));k=g.uniform(.10,.155)
        if cyl:cx,cz,r=cyl;a=x/r;oo,MM=onwall(cx,cz,r-.012,a)
        else:oo,MM=M@np.array((x,0,0))+o,M
        rbox(oo+(0,y,0),(k,.068,.034),.026,mix(STONE,WALL2,g.uniform(0,.9))*g.uniform(.95,1.03),MM)
def crenels(pts,sz,col=WALL):
    for o,M in pts:rbox(o,sz,.045,tone(col,.03),M)
def tower(cx,cz,r,H,rh,rows=8,n=44,win=(),fl=1,flcol=RED,seed=0,base=True,top=1.0,st=16):
    lathe(cx,cz,[(r*1.03,0),(r,.5),(r*.965,H*.6),(r*.965,H)],lambda X:mix(WALL2*.96,WALL,ss(0,H*.55,X[...,1])),n,m=2);SOL.append(('cyl',cx,cz,r*.98,0,H))
    if base:
        for j,(rr,y,hh) in enumerate(((r*1.10,.13,.13),(r*1.06,.37,.11))):
            m=max(8,int(2*pi*rr/.42))
            for i in range(m):o,M=onwall(cx,cz,rr-.09,(i+.5*j)/m*2*pi);rbox(o+(0,y,0),(pi*rr/m*.97,hh*.97,.12),.045,tone(mix(BASE,STONE,.25+.4*j),.06),M)
    # 처마 밑: 받침돌과 테
    yt=H-.30;m=max(8,int(2*pi*r/.27))
    for i in range(m):o,M=onwall(cx,cz,r+.035,i/m*2*pi);rbox(o+(0,yt,0),(.058,.095,.085),.03,STONE,M)
    k=r+.13;lathe(cx,cz,[(r*.95,yt+.07),(k-.02,yt+.07),(k,yt+.10),(k,yt+.27),(k-.02,yt+.30),(r*.5,yt+.30)],WALL,n);SOL.append(('cyl',cx,cz,k,yt+.07,yt+.30))
    roof(cx,cz,(k+.10)*top,H,rh,rows,n)
    if fl:flag(cx,cz,H+rh-.02,fl,flcol,seed)
    stones(None,None,pi*r*.98,.55,H-.45,st,seed=seed,cyl=(cx,cz,r*.985))
    for a,y,w,h in win:o,M=onwall(cx,cz,r*.985,a);arch(o,M,y,w,h,glow)
def wall(x0,z0,x1,z1,H,th=.26,seed=0,st=10):
    a=np.array((x0,0,z0.real if 0 else z0));b=np.array((x1,0,z1));d=b-a;l=np.linalg.norm(d);u=d/l;an=np.arctan2(-u[2],u[0]);M=yaw(an);c=(a+b)/2
    rbox(c+(0,H/2,0),(l/2,H/2,th),.03,WALL,M,cell=.24);SOL.append(('box',c+np.array((0,H/2,0)),(l/2,H/2,th),M))
    rbox(c+(0,.14,0),(l/2,.14,th+.09),.05,mix(BASE,STONE,.3),M);rbox(c+(0,H-.03,0),(l/2,.07,th+.07),.035,STONE,M,cell=.3);m=max(2,round(l/.46))
    for s in(-1,1):
        for i in range(m):rbox(M@np.array(((i+.5)/m*l-l/2,H+.17,s*(th-.03)))+c,(l/m*.30,.16,.085),.04,tone(WALL,.02),M)
    for s in(-1,1):stones(c+M@np.array((0,0,s*(th-.012))),M,l/2-.2,.34,H-.12,st,seed=seed+s)
def banner(o,M,y,w,h,col):
    u=np.linspace(-1,1,9)[:,None];v=np.linspace(0,1,8)[None];cut=.16*h*(1-np.abs(u));X=np.stack([u*w*np.ones_like(v),y-v*(h-cut),.05+.018*np.cos(u*7)*v],-1);e=np.maximum(np.abs(u)*np.ones_like(v),0);C=np.where((e>.8)[...,None],GOLD,col);P,N,F,C,ro=grid(X,C,.85,out=lambda P:np.tile((0,0,1),(len(P),1)));L.append((P@M.T+o,N@M.T,F,C,ro))
    rbox(M@np.array((0,y+.01,.06))+o,(w+.07,.026,.026),.02,GOLD,M,.45)
    a=np.linspace(0,2*pi,11)[:-1];q=np.where(np.arange(10)%2,.42,1.)*w*.52;S=np.r_[[(0,0,.09)],np.c_[np.sin(a)*q,np.cos(a)*q,np.full(10,.088)]];F=np.array([(0,(i+1)%10+1,i+1) for i in range(10)]);put((S+(0,y-h*.42,0))@M.T+o,np.tile((0,0,1.),(11,1))@M.T,F,GOLD,.5)
def door(o,w=.46,h=.86):
    npl=7   # 나무 문
    for i in range(npl):
        x=(-1+(2*i+1)/npl)*w;H=h+np.sqrt(max(0,w*w-(abs(x)-.0)**2))-.015;rbox(o+(x,H/2+.08,-.01),(w/npl*.95,H/2,.045),.016,tone(WOOD,.10))
    for y in(.36,.86):rbox(o+(0,y,.035),(w*.97,.045,.022),.014,IRON,ro=.5);[ball(o+(x,y,.06),.024,rgb(196,190,196),.4) for x in np.linspace(-.38,.38,5)]
    for s in(-1,1):ball(o+(s*.075,.62,.055),.042,GOLD)
    m=11
    for i in range(m):
        t=pi*i/(m-1);M=np.array([[np.cos(t-pi/2),-np.sin(t-pi/2),0],[np.sin(t-pi/2),np.cos(t-pi/2),0],[0,0,1]]);rbox(o+(np.cos(t)*(w+.075),h+.08+np.sin(t)*(w+.075),.01),(.085,.085,.085 if i!=m//2 else .11),.026,tone(STONE,.05) if i!=m//2 else GOLD,M)
    for s in(-1,1):
        for i in range(4):rbox(o+(s*(w+.075),.17+i*.215,.01),(.085,.102,.085),.026,tone(STONE,.05))
def castle():
    # 바닥 돌판
    rbox((0,.05,-.1),(4.0,.07,2.95),.05,mix(BASE,STONE,.1),cell=.4);I=np.eye(3)
    # 바깥 성벽
    zf,zb,xs=2.15,-2.35,3.25
    wall(-xs,zf,-1.2,zf,1.75,seed=3,st=7);wall(1.2,zf,xs,zf,1.75,seed=5,st=7);wall(-xs,zb,xs,zb,1.9,seed=7,st=14);wall(-xs,zb,-xs,zf,1.75,seed=9,st=11);wall(xs,zf,xs,zb,1.75,seed=12,st=11)
    # 모퉁이 탑
    for s in(-1,1):
        tower(s*xs,zf,.68,2.75,1.75,8,44,[(s*.25,1.45,.115,.24)],1,seed=20+s);tower(s*xs,zb,.68,3.35,1.85,8,44,[(s*.35,2.0,.115,.24),(pi,2.0,.115,.24)],1,seed=30+s)
    # 문루: 작은 탑 둘과 큰 문
    for s in(-1,1):
        tower(s*1.13,zf+.12,.47,2.65,1.3,7,36,[(0,1.78,.09,.2)],.8,rgb(255,206,84),seed=40+s,st=7);o,M=onwall(s*1.13,zf+.12,.47,0);banner(o,M,1.60,.17,.72,RED)
    rbox((0,1.2,zf),(.80,1.2,.36),.03,WALL,cell=.2);SOL.append(('box',np.array((0,1.2,zf)),(.80,1.2,.36),I));rbox((0,2.38,zf),(.84,.07,.44),.035,STONE,cell=.3)
    for z in(zf+.36,zf-.36):
        for i in range(4):rbox((-.54+i*.36,2.57,z),(.115,.15,.075),.04,WALL)
    door(np.array((0,0,zf+.365)))
    for i in range(3):rbox((0,.045+.0*i,zf+.62+.24*i),(.74+.07*i,.09-.027*i,.16),.03,tone(STONE,.03))
    # 가운데 큰 집
    cz=-.55;W,D,HH=1.62,1.18,3.35
    lathe(0,cz,[(1.03,0),(1.0,.4),(1,HH)],lambda X:mix(WALL2,WALL,ss(.8,2.6,X[...,1])),72,sx=W,sz=D,p=9,m=3);SOL.append(('box',np.array((0,HH/2,cz)),(W*.97,HH/2,D*.97),I))
    lathe(0,cz,[(.95,HH-.18),(1.05,HH-.18),(1.075,HH-.14),(1.075,HH-.02),(1.05,HH+.02),(.8,HH+.02)],STONE,72,sx=W,sz=D,p=9)
    for s in(-1,1):stones(np.array((0,0,cz+s*(D-.012))),yaw(0 if s>0 else pi),W-.35,1.9,HH-.25,12,seed=60+s);stones(np.array((s*(W-.012),0,cz)),yaw(s*pi/2),D-.3,1.9,HH-.25,8,seed=64+s)
    roof(0,cz,1.12,HH,2.0,9,96,sx=W,sz=D,p=7,tiles=44)
    for x in(-.78,0,.78):
        arch(np.array((x,0,cz+D+.0)),I,2.33,.15 if x else .19,.36 if x else .42,glow)
        arch(np.array((x,0,cz-D)),yaw(pi),2.3,.14,.34,glow)
    for s in(-1,1):arch(np.array((s*W,0,cz)),yaw(s*pi/2),2.3,.15,.36,glow)
    # 양옆 날씬한 탑과 가운데 높은 탑
    for s in(-1,1):tower(s*1.62,cz+.55,.40,4.15,1.45,8,34,[(s*.12,3.15,.085,.2)],.8,rgb(255,206,84),seed=70+s,base=False,st=6)
    tower(0,cz-.35,.60,5.35,1.75,9,44,[(0,4.45,.13,.26),(pi,4.4,.12,.24),(pi/2,4.4,.12,.24),(-pi/2,4.4,.12,.24)],1.1,RED,seed=80,base=False,st=0)
def bush(x,z,s,g,rose=True):
    """둥근 덤불과 작은 장미"""
    for _ in range(6):
        a=g.uniform(0,2*pi);q=s*g.uniform(.25,.75);c=np.array((x+np.sin(a)*q,.2+s*g.uniform(.35,.75),z+np.cos(a)*q*.8));k=s*g.uniform(.42,.6);ball(c,k,mix(LEAF2,LEAF,g.uniform(.2,1)),.9)
        if rose:
            d=np.array((np.sin(a)*.6,.55,abs(np.cos(a))+.3));d/=np.linalg.norm(d);ball(c+d*k*.97,s*.17,PINK*g.uniform(.94,1.0),.7)
def spire():
    """뾰족 성: 가운데 높은 탑에 날씬한 탑들이 기대어 선다"""
    ROOF[:]=[CORAL,CORAL2];g=np.random.default_rng(5)
    for i,(rr,y) in enumerate(((2.02,.09),(1.88,.22))):
        lathe(0,0,[(rr-.05,0),(rr,.03),(rr,y-.03),(rr-.04,y),(0.05,y)],mix(BASE,STONE,.1+.4*i),64);SOL.append(('cyl',0,0,rr,0,y))
    tower(0,-.15,.90,4.35,2.65,12,60,[(0,3.12,.18,.42),(1.25,3.3,.13,.32),(-1.25,3.3,.13,.32),(pi,3.1,.15,.34)],1.15,RED,seed=101,st=26)
    G=rgb(255,206,84)
    for x,z,q,H,h,s in((-1.18,.55,.40,2.45,1.55,111),(1.20,.50,.42,3.0,1.65,112),(-1.0,-1.12,.42,3.45,1.7,113),(1.02,-1.10,.38,2.6,1.45,114)):
        a=np.arctan2(x,z);tower(x,z,q,H,h,8,36,[(a*.45,H-1.02,.09,.22)],.8,G,seed=s,st=7)
    # 앞으로 나온 문간채와 뾰족지붕
    cz,w,H=.98,.62,1.72;I=np.eye(3)
    lathe(0,cz,[(1.03,0),(1,.35),(1,H)],lambda X:mix(WALL2,WALL,ss(.2,1.4,X[...,1])),64,sx=w,sz=.42,p=9,m=3);SOL.append(('box',np.array((0,H/2,cz)),(w*.97,H/2,.41),I))
    lathe(0,cz,[(.9,H-.12),(1.06,H-.12),(1.09,H-.07),(1.09,H),(.8,H+.01)],STONE,64,sx=w,sz=.42,p=9);roof(0,cz,1.2,H,1.0,6,72,sx=w,sz=.44,p=7,tiles=20);ball((0,H+1.0,cz),.07)
    door(np.array((0,.17,cz+.42)),.36,.66)
    for i in range(3):rbox((0,.17-.055*i,cz+.60+.17*i),(.56+.07*i,.05,.13),.03,tone(STONE,.03))
    for s in(-1,1):o,M=onwall(s*1.19,.52,.40,s*.25);banner(o,M,1.28,.13,.55,RED)
    # 큰 탑 어깨에 매달린 꼬마 탑 둘
    for s,y in((1,3.62),(-1,3.88)):
        a=s*.86;x,z=np.sin(a)*.95,np.cos(a)*.95-.15;q=.25;lathe(x,z,[(.02,y-.52),(.10,y-.40),(q*.9,y-.10),(q+.04,y),(q+.04,y+.07),(q,y+.09),(q,y+.80)],lambda X:mix(STONE,WALL,ss(y-.1,y+.15,X[...,1])),28,m=2);SOL.append(('cyl',x,z,q,y-.2,y+.8))
        ball((x,y-.54,z),.06);lathe(x,z,[(q*.9,y+.72),(q+.07,y+.72),(q+.08,y+.76),(q+.07,y+.86),(q*.5,y+.86)],STONE,28);roof(x,z,q+.14,y+.84,1.0,6,28);ball((x,y+1.85,z),.05);o,M=onwall(x,z,q-.005,a*.6);arch(o,M,y+.26,.065,.17,glow,fr=.024)
    for x,z,s in((-.80,1.50,.19),(-1.10,1.25,.24),(.82,1.50,.19),(1.13,1.23,.25),(-1.68,.35,.20),(1.70,.25,.20),(1.62,-.55,.22),(-1.62,-.45,.22),(0,-1.62,.24),(.45,-1.6,.18)):bush(x,z,s,g)
def sdf(P):
    d=np.full(len(P),9.)
    for s in SOL:
        if s[0]=='cyl':_,cx,cz,r,a,b=s;q=np.hypot(P[:,0]-cx,P[:,2]-cz)-r;v=np.abs(P[:,1]-(a+b)/2)-(b-a)/2;e=np.minimum(np.maximum(q,v),0)+np.hypot(q.clip(0),v.clip(0))
        elif s[0]=='box':_,c,b,M=s;q=np.abs((P-c)@M)-np.array(b);e=np.linalg.norm(q.clip(0),axis=1)+np.minimum(q.max(1),0)
        else:_,cx,cz,r,y,h=s;q=np.hypot(P[:,0]-cx,P[:,2]-cz);e=np.maximum((q-r*(1-(P[:,1]-y)/h))*h/np.hypot(r,h),y-P[:,1])
        d=np.minimum(d,e)
    return np.minimum(d,P[:,1]+.02)
def shade(P,N):
    """가까이 막힌 구석을 은은하게 어둡게"""
    a=np.zeros(len(P))
    for h,w in((.10,.30),(.24,.38),(.5,.32)):a+=w*(1-(sdf(P+N*h)/h).clip(0,1))
    return 1-a
def save(name):
    G={}
    for P,N,F,C,ro in L:
        k=.6+.4*ss(.05,.95,shade(P,N));C=C*np.c_[k**.85,k,k**.93];G.setdefault(round(ro,2),[]).append((P,N,F,C))
    out=[]
    for ro,Q in G.items():
        o=np.cumsum([0]+[len(q[0]) for q in Q]);out.append((np.concatenate([q[0] for q in Q]),np.concatenate([q[1] for q in Q]),np.concatenate([q[2]+o[i] for i,q in enumerate(Q)]),np.concatenate([q[3] for q in Q]).clip(0,1),ro))
    P=np.concatenate([q[0] for q in out]);print('크기',P.min(0).round(2),P.max(0).round(2));glb(O+name+'.glb',[out],[dict(mesh=0)]);L.clear();SOL.clear()
if __name__=='__main__':castle();save('fort');spire();save('castle')
