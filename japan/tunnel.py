"""Shot 2: walking through a thousand red gates."""
import jlib as J, parts as P, numpy as np, math, bpy
from jlib import N,lin,G,mesh,sm
LEN=5.; SUN=(72,33); SP=.80; W=2.05; H=3.05; R=.115
cx=lambda y: .018*np.maximum(np.asarray(y,float)-6,0)**2*np.exp(-np.maximum(np.asarray(y,float)-6,0)/40.)*1.25
zf=lambda y: .045*np.maximum(np.asarray(y,float)-3,0)
def camera(t):
    u=t/LEN; y=-.55+5.6*u; sw=.018*math.sin(u*9.); return (float(cx(y))-.10+sw,y,float(zf(y))+1.42+.012*math.sin(u*18)),(float(cx(y+9))*.62+.05,y+9.,float(zf(y+9))+1.36),27.
def bent(s,size,rad):
    """writing that follows the round post"""
    o=J.text(None,s,(0,0,0),size,depth=0.) if False else None; f=bpy.data.fonts.get('YujiSyuku-Regular') or bpy.data.fonts.load(J.HERE+'fonts/YujiSyuku-Regular.ttf'); c=bpy.data.curves.new('t','FONT'); c.font=f; c.body='\n'.join(s); c.size=size; c.align_x='CENTER'; c.align_y='TOP'; c.space_line=.80; c.resolution_u=3; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); import bmesh; bm=bmesh.new(); bm.from_mesh(me); [bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(x,0,0),plane_no=(1,0,0)) for x in np.arange(-size*.6,size*.6,rad*.14)]; bm.to_mesh(me); bm.free(); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); a=V[:,0]/rad; q=rad+.0025; U=np.stack([q*np.sin(a),-q*np.cos(a),V[:,1]],1); me.vertices.foreach_set('co',U.ravel()); me.update(); return me
def build():
    r=np.random.default_rng(3); sd=J.sundir(*SUN); J.FOG.update(start=2.,h=9.,d=95.,col=(.62,.66,.50),glow=(2.4,1.8,1.1),sun=tuple(sd),p=2.2,max=.92)
    J.sky('tunnel',*SUN,zen=('#5F93D8',1.),mid=('#BFD6EE',1.1),hor=('#F3EBD4',1.3),glow=('#FFE2AE',1.6),core=('#FFF2D0',5.),clit=('#FFFFFF',1.4),cdark=('#B8C4D2',.9),cov=.3,seed=9,strength=1.5)
    M=dict(verm=P.verm(a='#AE2208',b='#EA4416',age=.75),black=P.plain('black','#141110',.5,.004),gold=P.plain('gold','#C8923A',.32,.004,1.),stone=P.stone(moss=.42),slab=P.stone('slab','#4F4B45','#938C80',.30,1.2),flame=P.glow('flame','#FFB05A',6.),fern=P.leaf('fern','#2E5A1C','#7FA83C',.45),leaf=P.leaf('leaf','#24481C','#6C9A3A',.5,'#A8C850'),bark=P.bark(),ink=P.plain('ink','#0B0908',.7))
    g=G(); ys=np.arange(-3.2,62,SP); n=len(ys); T=[bent(s,.128,R) for s in ('奉納','令和七年四月吉日','山田商店','株式会社桜井組','家内安全','大願成就','鈴木一郎','京都伏見稲荷')]; [m.materials.append(M['ink']) for m in T]
    for i,y in enumerate(ys):
        x=float(cx(y)); z=float(zf(y)); yaw=-math.degrees(math.atan(float(cx(y+.5)-cx(y-.5)))); h=H*(1+.03*r.normal()); w=W*(1+.012*r.normal())
        with g.push((x,y,z),yaw+r.normal()*.5,r.normal()*.25,r.normal()*.25): rr=R*(1+.05*r.normal()); GM=np.array(g.M[-1],float).copy(); P.torii(g,w,h,rr,plaque=False,lean=.008,wedge=i<26)
        if i<34 and y>-1:
            for s in (-1,1):
                me=T[int(r.integers(1,len(T)))] if s<0 else T[0 if r.random()<.55 else int(r.integers(len(T)))]; o=bpy.data.objects.new('ink',me); zt=2.02 if len(me.vertices)>900 else 1.95; q=rr/R*1.0; a=math.radians(-s*13); L4=np.eye(4); L4[:3,:3]=np.array([[math.cos(a)*q,-math.sin(a)*q,-s*.008],[math.sin(a)*q,math.cos(a)*q,0],[0,0,1]]); L4[:3,3]=(s*(w/2+.008*h*.865*.5)-s*.008*zt,0,zt); o.matrix_world=__import__('mathutils').Matrix((GM@L4).tolist()); bpy.context.scene.collection.objects.link(o)
    g.flush('Gates',M)
    g=G(); P.slabs(g,'slab',-.80,.80,-3,44,lambda y:float(zf(y)),.50,.40,seed=4,cx=lambda y:float(cx(y))); g.flush('Path',M)
    e=N('soil'); po=e.pos(); k=e.nz(po,2.6,7,.62); f=e.nz(po,30,5,.7); c=e.mix(e.rng(k,.38,.62),lin('#2B2018'),lin('#3E4F1E')); c=e.mix(e.mul(e.rng(f,.5,.7),.6),c,lin('#6B6B36')); soil=e.done(e.bsdf(Base_Color=c,Roughness=.95,Normal=e.bump(e.add(k,e.mul(f,.4)),.09,.9)),avg='#3A3A1E')
    def land(X,Y): d=np.abs(X-cx(Y)); return zf(Y)-.045+sm(1.15,2.2,d)*.10+np.maximum(d-1.7,0)*(.30+.10*np.sin(Y*.4))*np.where(X>cx(Y),.55,1.)+.05*J.fbmv(X*1.4,Y*1.4,5,5).reshape(X.shape)*sm(.8,1.6,d)
    P.ground('Soil',-16,18,-4,64,land,soil,380,620)
    F=[mesh(f'Fern{i}',*(lambda a:(a[0],a[1]))(q),M['fern'],attrs={'rnd':q[2]},smooth=False) for i,q in enumerate(P.fern(30+i) for i in range(4))]; [setattr(o,'location',(0,-300,0)) for o in F]
    for i in range(900):
        y=-1.5+r.random()**1.4*44; s=r.choice((-1,1)); d=1.30+r.random()**1.7*4.6; x=float(cx(y))+s*d; z=float(land(np.array([[x]]),np.array([[y]]))[0,0]); J.inst(F[int(r.integers(4))],(x,y,z-.02),r.uniform(0,360),r.uniform(.55,1.25)*(1+.12*d),(r.normal()*.15,r.normal()*.15))
    L=[mesh(f'Leaf{i}',q[0],q[1],M['leaf'],attrs={'rnd':q[2]},smooth=False) for i,q in enumerate(P.leafball(40+i,3400,.075) for i in range(3))]; [setattr(o,'location',(0,-300,0)) for o in L]
    for i in range(150): y=-1+r.random()*58; s=r.choice((-1,1)); d=3.6+r.random()**1.2*8.; x=float(cx(y))+s*d; z=float(land(np.array([[x]]),np.array([[y]]))[0,0]); k=r.uniform(.6,1.5)*(1+d*.05); J.inst(L[int(r.integers(3))],(x,y,z+k*.35),r.uniform(0,360),(k,k,k*r.uniform(.7,1.1)))
    g=G()
    for i in range(74):
        y=-1+r.random()*66; s=r.choice((-1,1)); d=2.9+r.random()**1.1*12.; x=float(cx(y))+s*d; k=r.uniform(.14,.36); h=r.uniform(10,15); p=np.array([(x+r.normal()*.05*q,y+r.normal()*.05*q,-.6+zf(y)+q*h/8) for q in range(9)]); g.sweep('bark',p,J.circ(k,14),up=(0,1,.01),scale=np.linspace(1.15,.55,9))
        for q in range(5 if s<0 else 2): kk=r.uniform(1.0,2.1); J.inst(L[int(r.integers(3))],(x+r.normal()*1.6,y+r.normal()*1.6,zf(y)+h*r.uniform(.55,1.)),r.uniform(0,360),(kk,kk,kk*.6))
    g.flush('Trunks',M); g=G()
    for y,s in ((4.4,-1),(10.8,1),(17.,-1)): 
        with g.push((float(cx(y))+s*1.75,y,float(zf(y))+.06),20): P.lantern(g,.72)
    g.flush('Lant',M); J.sun(*SUN,30.,(1,.84,.62),.012)
