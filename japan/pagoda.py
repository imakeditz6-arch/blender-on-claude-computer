"""Shot 4: pagoda over the valley after sunset."""
import jlib as J, parts as P, numpy as np, math, bpy
from jlib import N,lin,G,mesh,sm
LEN=5.
def camera(t): u=t/LEN; e=u*u*(3-2*u)*.35+u*.65; return (-7.4+2.6*e,-31.+3.2*e,3.0+4.6*e),(-2.1+.5*e,0,8.3+1.5*e),28.5
PX,PY=5.6,0.
def build():
    r=np.random.default_rng(12); J.FOG.update(start=40.,h=260.,d=3600.,col=(.21,.19,.40),glow=(.95,.42,.40),sun=tuple(J.sundir(-14,1)),p=3.6,max=.90)
    J.sky('pagoda',-14,-1,zen=('#17307A',.34),mid=('#5C74C8',.50),hor=('#FF9668',.95),glow=('#FF7A50',.55),core=('#FFB07A',.6),clit=('#FFA092',.85),cdark=('#3E4688',.36),cov=.10,seed=33,pg=5.,strength=1.25)
    M=dict(verm=P.verm(age=.35,a='#A82208',b='#DE4218'),black=P.plain('black','#141110',.45,.004),gold=P.plain('gold','#D8A248',.28,.004,1.),bronze=P.plain('bronze','#A8803C',.32,.004,1.),stone=P.stone(moss=.45),flame=P.glow('flame','#FF9A3C',22.,9.),bark=P.bark(),blossom=P.blossom(lo='#FBC2D5',hi='#FFF4F7',deep='#DC6A95'),tile=P.plain('tile','#39434E',.36,.004),edge=P.verm('edge',a='#7E1807',b='#B02E12'),white=P.plain('white','#E4DCCB',.75,.002),wood=P.plain('wood','#5A3A22',.6,.006),dark=P.plain('dark','#24140C',.5),green=P.plain('green','#2F6A54',.5),window=P.glow('window','#FFB25E',6.),town=P.glow('town','#FFC98A',26.))
    P.fuji(980,(-560,5200,-60),R=4300.); P.hills(2600,250,41,col=('#101A20','#1E2C30'),gap=(-300,900,.7)); P.hills(1500,130,43,col=('#0D151A','#1A262A'),gap=(-150,600,.75)); 
    def land(X,Y): q=np.sqrt(X*X*.8+(Y+6)**2); return -.10-np.maximum(q-13,0)**1.25*.10*np.where(Y<-6,.35,1.)+.18*J.fbmv(X*.25,Y*.25,7,5).reshape(X.shape)-60*sm(40,170,Y)
    m=N('moss'); po=m.pos(); k=m.nz(po,.9,7,.62); f=m.nz(po,14,5,.7); moss=m.done(m.bsdf(Base_Color=m.mix(m.rng(k,.36,.64),lin('#18220F'),lin('#3A4E20')),Roughness=.95,Normal=m.bump(m.add(m.mul(k,.8),m.mul(f,.5)),.12,.9)),avg='#2A3818'); P.ground('Hill',-90,90,-46,190,land,moss,420,520); LZ=lambda x,y: float(land(np.array([float(x)]),np.array([float(y)]))[0])
    v=N('valley'); pv=v.pos(); mesh('Valley',[(-6000,120,-62),(6000,120,-62),(6000,6000,-62),(-6000,6000,-62)],np.array([[0,1,2,3]]),v.done(v.bsdf(Base_Color=v.mix(v.nz(pv,.01,6),lin('#0C1216'),lin('#1C2628')),Roughness=.9)))
    # town lights
    n=1700; Y=200+r.random(n)**1.6*1700; X=r.normal(size=n)*.42*Y-.10*Y; s=.34+Y*.00085; T=np.array([(-1,0,0),(1,0,0),(1,0,1.4),(-1,0,1.4)]); V=(np.stack([X,Y,np.full(n,-61.)],1)[:,None]+s[:,None,None]*T[None]).reshape(-1,3); mesh('Town',V,np.arange(4*n).reshape(-1,4),M['town'],smooth=False)
    g=G()
    with g.push((PX,PY,-.05),-24): top=P.pagoda(g,5,.93)
    print('pagoda height',top); g.flush('Pagoda',M,smooth=30)
    for i in range(5):
        b=(2.35-.235*i)*.93+1.0; zz=(1.4+i*2.75)*.93
        for a in range(4): q=math.radians(-24+90*a); J.light('POINT',(PX+b*1.15*math.sin(q),PY-b*1.15*math.cos(q),zz+.75),(0,0,0),(150. if i==0 else 60.),(1,.58,.26),.22)
    g=G(); L=[(PX-3.9,-5.0),(PX-1.9,-6.4),(PX+.9,-7.0),(PX+3.2,-6.3),(-3.4,-9.5),(-5.6,-13.2)]
    for x,y in L: 
        with g.push((x,y,LZ(x,y)-.05),r.uniform(0,60)): P.lantern(g,.95)
        J.light('POINT',(x,y,LZ(x,y)+1.36),(0,0,0),120.,(1,.56,.24),.08)
    P.slabs(g,'stone',-1.1,1.1,-26,-4.2,lambda y:LZ(PX-1.5+.09*(y+4),y)+.06,.8,.6,seed=3,cx=lambda y:PX-1.5+.09*(y+4)); g.flush('Lant',M)
    V=[P.plant(f'T{i}',P.tree(70+i,6.8+.4*i,1.12,80000,.050,lean=(.12,.0),trunk=.26),M,link=False) for i in range(3)]
    spots=[(-9.2,-8.5,.56),(-13.6,-3.,.66),(-6.4,1.8,.62),(-10.5,6.5,.72),(-1.2,5.8,.74),(13.4,-5.0,1.0),(14.2,1.5,1.2),(10.5,7.5,1.1),(-18.,-10.5,1.2),(-20.,2.5,1.2),(18.5,-6.,1.2),(-4.,10.5,.7),(3.4,9.,.95),(16.5,-13.,1.1),(-15.6,-15.2,.80),(-24,-4,1.3),(20,6,1.2)]
    for i,(x,y,s) in enumerate(spots): [J.inst(q,(x,y,LZ(x,y)-.12),r.uniform(0,360),s) for q in V[i%3]]
    for x,y,X,Y,e in ((-5.,-20.,-11.,-4.,2300.),(13.,-20.,13.,-2.,2000.),(-6.,-6.,-8.,6.,600.)): J.light('AREA',(x,y,LZ(x,y)+2.6),(X,Y,2.6),e,(1,.78,.72),3.5)
    nP=26000; X=r.normal(size=nP)*9; Y=r.uniform(-27,6,nP); Z=land(X,Y)+.02; v,f_,rn=P.petals_ground(r,X,Y,Z,.03); mesh('Petals',v,f_,P.blossom('petal',tr=.2),smooth=False,attrs={'rnd':rn,'pt':np.full(len(v),.8)})
    J.sun(-150,30,1.5,(.62,.70,1.),.05); J.sun(-14,4,.35,(1,.45,.30),.05)
