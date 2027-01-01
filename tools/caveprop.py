# 바위 동굴을 코드로 빚는다 (트리포 크레딧 안 듦).  python tools/caveprop.py 나올폴더/
import sys,numpy as np
from dinoprop import ss,smin,field,nrm
from seaprop import rgb,mix,glb
from winterprop import noise,smax
O=sys.argv[1] if len(sys.argv)>1 else 's/'
W,H,BACK=.54,.84,-.55   # 입구 반 너비, 입구 높이, 막힌 안쪽
def hole(G,g=1.):
    """앞이 뚫리고 뒤가 막힌 굴. 안쪽으로 갈수록 조금 좁아진다"""
    x,y,z=G[...,0],G[...,1],G[...,2];k=1-.20*ss(.5,BACK,z);q=np.sqrt((x/(W*k*g))**2+(np.maximum(y,0)/(H*k*g))**2+1e-9);return smax((q-1)*W*.85,BACK-z,.18)
def cave():
    r=np.random.default_rng(12);B=[]
    for a in np.linspace(0,np.pi,7):   # 입구를 두른 바위
        s=r.uniform(.27,.33);B.append(((W+.20)*np.cos(a)*1.02,max(.15,(H+.17)*np.sin(a)),.62+r.uniform(-.05,.07),s*r.uniform(1,1.15),s*r.uniform(.9,1.05),s*r.uniform(.95,1.2)))
    for i in range(26):   # 언덕을 덮은 바위
        a=r.uniform(-np.pi,np.pi);e=np.arcsin(r.uniform(.05,.98));d=np.array((np.cos(e)*np.sin(a),np.sin(e),np.cos(e)*np.cos(a)))
        if d[2]>.55:continue
        s=r.uniform(.32,.48);p=d*(.86,.94,.84)+(0,0,-.12);B.append((*p,s*r.uniform(1,1.25),s*r.uniform(.75,.95),s*r.uniform(.95,1.2)))
    for x,z,s in((-1.08,.74,.19),(1.10,.66,.22),(-.92,1.0,.11),(1.24,.20,.16)):B.append((x,s*.55,z,s*1.15,s*.85,s))
    def f(G):
        n=noise(G,2.2,3)*.014;d=(np.linalg.norm((G-(0,0,-.12))/(.94,1.04,.90),axis=-1)-1)*.95
        for x,y,z,a,b,c in B:d=smin(d,(np.linalg.norm((G-(x,y,z))/(a,b,c),axis=-1)-1)*min(a,b,c),.045)
        d=smax(d+n,-(hole(G)+n*.8),.05);return np.maximum(d,-G[...,1])
    P,N,F,ao=field(f,(-1.6,-.05,-1.5),(1.6,1.6,1.35),.046)
    inn=ss(.10,-.10,hole(P))*ss(.72,.30,P[:,2]);g=noise(P,2.2,7)
    C=mix(rgb(140,137,131),rgb(190,186,176),ss(-.5,1.0,N[:,1]+g*.25));C=C*(.50+.50*ss(.15,.95,ao))[:,None]*(.84+.16*ss(0,.5,P[:,1]))[:,None]
    m=ss(.50,.74,N[:,1]+.09*noise(P,3.0,9))*ss(-.35,.25,g+.15)*ss(.25,.5,P[:,1])*(1-inn);C=mix(C,rgb(128,160,62)*(.82+.18*ss(.2,.9,ao))[:,None],m)
    dk=ss(.70,BACK+.10,P[:,2])*inn;C=mix(C,rgb(44,38,50),dk*.93)
    L=[(P,N,F,C,.9)]
    # 굴 바닥: 안으로 갈수록 어두운 흙
    u=np.linspace(0,1,26);z=.98+(BACK-.02-.98)*u;v=np.linspace(-1,1,17);X=np.stack([v[None]*(W*1.06*(1-.20*ss(.5,BACK,z)))[:,None]*(.55+.45*ss(0,.16,u))[:,None],np.full((26,17),.012),np.repeat(z[:,None],17,1)],-1).reshape(-1,3)
    I=np.arange(26*17).reshape(26,17);a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel();Q=np.r_[np.c_[a,b,c],np.c_[b,d,c]];M=nrm(X,Q)
    if M[:,1].mean()<0:Q=Q[:,::-1];M=-M
    L.append((X,M,Q,mix(rgb(150,120,88),rgb(46,38,46),ss(.75,BACK+.15,X[:,2]))*(.94+.06*noise(X,9,2).clip(-1,1))[:,None],.95))
    glb(O+'cave.glb',[L],[dict(mesh=0)]);print(len(F))
if __name__=='__main__':cave()
