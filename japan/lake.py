"""Shot 1: the great gate in the lake at sunrise."""
import jlib as J, parts as P, numpy as np, math, bpy, sys
from jlib import N,lin,G,mesh
LEN=5.5
def camera(t):
    u=t/LEN; e=u+.10*math.sin(2*math.pi*u)/(2*math.pi)*0; return (-5.6+2.9*e,-46.+6.5*e,1.9+.8*e),(-.6+.7*e,0,6.15+.4*e),29.
def build():
    J.FOG.update(start=30.,h=230.,d=3300.,col=(.56,.42,.52),glow=(1.55,.86,.56),sun=tuple(J.sundir(34,7)),p=3.2,max=.88)
    J.sky('lake',34,7,zen=('#2F5FA8',.62),mid=('#8FA6D6',.80),hor=('#FFB08E',1.05),glow=('#FF9A5E',.85),core=('#FFE2B0',40.),clit=('#FFC4B0',1.25),cdark=('#8B7FA8',.62),cov=.18,seed=4,pg=7.,pc=9000.)
    M=dict(verm=P.verm(a='#A01E08',b='#E03C14',wet=1.0,age=.55),black=P.plain('black','#15120F',.45,.01),gold=P.plain('gold','#C8923A',.32,.004,1.),stone=P.stone(moss=.55),flame=P.glow('flame','#FFB05A',14.),bark=P.bark(),blossom=P.blossom(lo='#F59DBB',hi='#FFE6ED',deep='#CF4A7B'),rock=P.stone('rock','#2A2826','#605A52',.75,.55,.3),roofb=P.plain('roofb','#3A2A20',.8,.02))
    g=G(); P.torii(g,10.2,15.8,.62,ryobu=True,top='roofb'); g.flush('Gate',M); 
    J.text(M['gold'],'水神宮',(0,-.62*.62-.07,(15.8*.70+15.8*.865)/2+.05),.46)
    P.fuji(860,(415,4900,0)); P.hills(1500,120,3,gap=(120,700,.75)); P.hills(2300,230,8,gap=(200,900,.72)); P.hills(820,46,14,gap=(60,520,.9),depth=200,tree=6)
    # water
    n=N('water'); po=n.pos(); T=n.n('Value'); T.name=T.label='TIME'; T=T.outputs[0]; d=n.n('CameraData').outputs['View Distance']
    def wv(sc,st,sp,det): x=n.n('TexNoise',noise_dimensions='4D'); n.put(x.inputs['Vector'],n.vmul(po,st)); n.put(x.inputs['W'],n.mul(T,sp)); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=.5; return x.outputs[0]
    calm=n.rng(n.nz(po,.028,3,.5,stretch=(.45,1.,1.)),.40,.66,.22,1.); h=n.add(n.mul(wv(.22,(.55,1,1),.16,2),.115),n.add(n.mul(wv(.9,(.6,1,1),.34,2),.026),n.mul(wv(3.4,(.7,1,1),.7,2),n.mul(calm,.0052)))); fade=n.m_('DIVIDE',1.,n.add(1.,n.m_('POWER',n.m_('DIVIDE',d,95.),1.6)))
    w=n.done(n.bsdf(Base_Color=lin('#0A2A30'),Roughness=n.rng(d,40,1200,.025,.16),IOR=1.333,Specular_IOR_Level=.5,Normal=n.bump(n.mul(h,calm),1.,fade))); mesh('Water',[(-9000,-90,0),(9000,-90,0),(9000,9500,0),(-9000,9500,0)],np.array([[0,1,2,3]]),w)
    bpy.data.objects['Water'].data.materials[0].use_nodes=True
    # islets with a cherry tree and a lantern
    rs=[mesh(f'Rock{i}',*P.rock(20+i,.62),M['rock']) for i in range(4)]; [setattr(o,'location',(0,-500,-50)) for o in rs]; r=np.random.default_rng(5)
    def pile(x,y,s,n):
        J.inst(rs[0],(x,y,-.25*s),r.uniform(0,360),(s*1.5,s*1.1,s*.62))
        for i in range(n): a=r.uniform(0,2*np.pi); q=s*r.uniform(.9,2.1); k=s*r.uniform(.16,.55); J.inst(rs[int(r.integers(4))],(x+math.cos(a)*q*1.2,y+math.sin(a)*q*.8,-.12*k),r.uniform(0,360),k)
    pile(-14.2,-26.,3.3,18); pile(11.2,-29.5,1.55,12); pile(27,-8,2.2,9); pile(-30,8,2.4,8)
    o=P.plant('Tree',P.tree(11,8.4,1.12,120000,.050,lean=(.42,-.12),trunk=.27),M); [setattr(q,'location',(-13.9,-26.,1.35)) for q in o]
    g=G(); P.lantern(g.push((11.0,-29.6,.62),20),1.25); g.M.pop(); g.flush('Lantern',M); J.light('POINT',(11.0,-29.6,.62+1.43*1.25),(0,0,0),160,(1,.62,.28),.1)
    J.sun(118,13,5.0,(1,.70,.48),.02); J.sun(34,7,1.6,(1,.62,.40),.03)
def tick(t): bpy.data.materials['water'].node_tree.nodes['TIME'].outputs[0].default_value=t
