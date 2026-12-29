"""Shot 3: the lantern path at blue hour, blossoms falling."""
import jlib as J, parts as P, numpy as np, math, bpy
from jlib import N,lin,G,mesh,sm
LEN=4.5; BOUNCES=4
def camera(t): u=t/LEN; return (-.42+.30*u,-3.6+4.3*u,1.28+.22*u),(.16,14.,2.02+.10*u),31.
def zf(y): return np.clip((np.asarray(y,float)-20.)*.42,0,2.1)
def build():
    r=np.random.default_rng(8); J.FOG.update(start=4.,h=16.,d=120.,col=(.115,.150,.300),glow=(.46,.30,.36),sun=tuple(J.sundir(8,2)),p=5.,max=.95)
    J.sky('path',8,1,zen=('#1B2F6B',.24),mid=('#4A5FA8',.34),hor=('#E88A78',.55),glow=('#FF8A5C',.42),core=('#FF9A6A',.4),clit=('#E8909A',.42),cdark=('#2A3566',.20),cov=.12,seed=21,strength=3.6)
    M=dict(verm=P.verm(age=.6),black=P.plain('black','#141110',.45,.004),gold=P.plain('gold','#D09A42',.30,.004,1.),stone=P.stone(moss=.55),slab=P.stone('slab','#45433F','#7E7A72',.34,1.1,.5),flame=P.glow('flame','#FF9A3C',12.,7.),bark=P.bark(),blossom=P.blossom(lo='#FBC6D8',hi='#FFF6F9',deep='#DE6E98'),straw=P.plain('straw','#C9A35A',.8,.004),paper=P.plain('paper','#F2EEE4',.7),
        tile=P.plain('tile','#2B3138',.38,.004),edge=P.verm('edge',a='#6E1407',b='#A02A12'),white=P.plain('white','#D8D0C2',.75,.002),wood=P.plain('wood','#5A3A22',.6,.006),dark=P.plain('dark','#24140C',.5),green=P.plain('green','#2A5A48',.5),window=P.glow('window','#FFB25E',5.),kimono=None,umb=None,umbw=None,obi=P.plain('obi','#D8A83A',.4,.002,.3),skin=P.plain('skin','#E8B898',.5),hair=P.plain('hair','#0C0A0A',.35),bamboo=P.plain('bamboo','#9A7A44',.45),geta=P.plain('geta','#2A160C',.4),petal=P.blossom('petal',tr=.2))
    n=N('kimono'); v=n.voro(n.obj(),9.,'F1','Distance'); q=n.rng(v,.34,.26); M['kimono']=n.done(n.bsdf(Base_Color=n.mix(q,n.mix(n.rng(n.xyz(n.obj())[2],.1,1.0),lin('#C8D2F2'),lin('#2C3F8C')),lin('#F6D6E2')),Roughness=.6,Sheen_Weight=.3))
    for k,c in (('umb','#D8200E'),('umbw','#F6E8D8')):
        n=N(k); d=n.bsdf(Base_Color=lin(c),Roughness=.4); t=n.n('BsdfTranslucent'); t.inputs[0].default_value=lin(c); M[k]=n.done(n.mixsh(.5,d,t.outputs[0]))
    g=G(); P.slabs(g,'slab',-1.35,1.35,-6,19.6,lambda y:0.,.72,.52,seed=2); [g.box('stone',(s*1.47,y,-.03),(.18,1.16,.20),b=.02,yaw=r.normal()*.4) for s in (-1,1) for y in np.arange(-6,19.6,1.18)]
    for i in range(14): g.box('stone',(0,20.0+i*.36,.15*i-.02),(4.4,.42,.17),b=.018,yaw=r.normal()*.15); 
    [g.box('stone',(s*2.36,22.5,1.0),(.30,5.6,.30),b=.03,pitch=22.6) for s in (-1,1)]; P.slabs(g,'slab',-2.6,2.6,25.,33.,lambda y:2.1,.8,.6,seed=6); g.flush('Path',M)
    m=N('moss'); po=m.pos(); k=m.nz(po,1.9,7,.62); f=m.nz(po,34,5,.7); c=m.mix(m.rng(k,.36,.64),lin('#1E2A12'),lin('#4A6326')); moss=m.done(m.bsdf(Base_Color=m.mix(m.mul(m.rng(f,.45,.7),.6),c,lin('#7F9A44')),Roughness=.95,Normal=m.bump(m.add(m.mul(k,.8),m.mul(f,.5)),.07,.9)),avg='#3B4A22')
    def land(X,Y): d=np.abs(X); e=np.maximum(d-1.5,0); return np.where(d<1.45,-.10,-.02+sm(0,1.2,e)*.09+.05*J.fbmv(X*.9,Y*.9,5,5).reshape(X.shape)*sm(.1,1.,e)+np.maximum(d-7,0)*.16)+zf(Y-.35)*np.where(d<2.3,.9,1.)-np.where((d<2.4)&(Y>19.5),.25,0)
    P.ground('Moss',-34,34,-7,70,land,moss,520,620); LZ=lambda x,y: land(np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(y,float)))
    g=G(); lamps=[]
    for i,y in enumerate(np.arange(-1.6,19.5,2.35)):
        for s in (-1,1):
            x=s*2.12; z=float(LZ(x,y)[0])-.02
            with g.push((x,y,z),r.uniform(-6,6),r.normal()*.7,r.normal()*.7): P.lantern(g,.80*(1+.03*r.normal()))
            lamps.append((x,y,z+1.435*.80))
    for s in (-1,1):
        for y in (26.,30.): 
            with g.push((s*3.3,y,2.05)): P.lantern(g,.95)
            lamps.append((s*3.3,y,2.05+1.435*.95))
    g.flush('Lant',M); [J.light('POINT',p,(0,0,0),95.,(1,.56,.24),.07) for p in lamps]
    g=G()
    with g.push((0,16.4,-.02)): P.torii(g,4.3,5.35,.225,foot='stone'); P.rope(g,-2.02,2.02,-.27,3.42,.085,.30)
    with g.push((0,38.,2.05)): P.hall(g)
    g.flush('Shrine',M); J.text(M['gold'],'桜宮',(0,16.4-.225*.62-.035,(5.35*.70+5.35*.865)/2),.27); [J.light('POINT',(x,33.4,4.9),(0,0,0),420.,(1,.60,.26),.4) for x in (-2.4,2.4)]; J.light('POINT',(0,15.2,.5),(0,0,0),120,(1,.55,.25),.3)
    g=G()
    with g.push((.36,9.2,0),4): P.person(g)
    g.flush('Person',M,smooth=50)
    V=[P.plant(f'T{i}',P.tree(50+i,7.4+.5*i,1.0,76000,.044,lean=(-.03,.0),trunk=.23,first=2.3),M,link=False) for i in range(3)]
    def put(o,x,y,yaw,s):
        for q in o: k=J.inst(q,(x,y,float(LZ(x,y)[0])-.08),yaw,s)
    for i,y in enumerate(np.arange(-.2,35,4.4)):
        for s in (-1,1): yy=y+(2.1 if s>0 else 0)+r.normal()*.4; x=s*(5.75+r.uniform(-.25,.6)); put(V[(i*2+(s>0))%3],x,yy,(180 if s>0 else 0)+r.uniform(-35,35),r.uniform(.92,1.12))
    for i in range(20): s=r.choice((-1,1)); put(V[i%3],s*r.uniform(9.5,19),r.uniform(6,50),r.uniform(0,360),r.uniform(.9,1.35))
    nP=34000; X=r.normal(size=nP)*3.3; Y=r.uniform(-5,24,nP); a=np.abs(X); keep=(a<9)&~((a>1.36)&(a<1.6)&(r.random(nP)<.5)); X,Y=X[keep],Y[keep]; Z=np.where(np.abs(X)<1.35,.004,np.where(np.abs(X)<1.6,.075,LZ(X,Y)+.012)); q=(Y>19.6)&(np.abs(X)<2.3); Z=np.where(q,-1,Z); v,f_,rn=P.petals_ground(r,X,Y,Z,.0185); mesh('Petals',v,f_,M['petal'],smooth=False,attrs={'rnd':rn,'pt':np.full(len(v),.8)})
    G_=[mesh(f'Gr{i}',q[0],q[1],P.leaf(f'gr{i}','#2F4A18','#7C9A40',.35),attrs={'rnd':q[2]},smooth=False,link=False) for i,q in enumerate(P.grass(60+i) for i in range(3))]
    for i in range(1300): s=r.choice((-1,1)); x=s*(1.62+r.random()**1.6*4.2); y=r.uniform(-4,20); J.inst(G_[i%3],(x,y,float(LZ(x,y)[0])-.01),r.uniform(0,360),r.uniform(.6,1.35))
    P.hills(75,17,31,col=('#070B12','#0E1620'),x0=-160,x1=160,f=.02,tree=3.2,depth=60,nx=900,ny=30,base=.55)
    J.sun(-60,24,.55,(.50,.64,1.),.05); [(J.light('AREA',(s*3.5,y,.55),(s*4.3,y+.3,5),95.,(1,.80,.80),.7),J.light('POINT',(s*3.0,y+.6,.85),(0,0,0),46.,(1,.66,.40),.25),J.light('POINT',(s*1.55,y-1.2,1.15),(0,0,0),20.,(1,.62,.32),.2)) for y in np.arange(-1.,19,4.4) for s in (-1,1)]
