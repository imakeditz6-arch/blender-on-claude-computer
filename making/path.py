import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
d=K(); d.begin(); r=d.rnd; zf=lambda y:min(max((y-20.)*.42,0),2.1)
def prim(n,k):
    """a cylinder with k sides, as the options panel would give"""
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=k,radius1=1,radius2=1,depth=2); b.to_mesh(n); b.free()
def faces(o,fn):
    b=bmesh.from_edit_mesh(o.data)
    for f in b.faces: fn(f)
    bmesh.update_edit_mesh(o.data)
PART=os.environ.get('PART','')
PROF=[(.40,.12),(.33,.17),(.22,.28),(.13,.34),(.12,.95),(.17,1.06),(.33,1.17),(.33,1.24),(.20,1.27),(.20,1.60),(.47,1.64),(.47,1.69),(.30,1.77),(.10,1.90),(.12,1.94),(.05,2.02),(.02,2.14)]
def g():
    if PART!='2': yield from first()
    else: ready(); yield 0
    if PART=='1': yield 0; json.dump(dict(log=d.log,snd=d.snd),open(OUT+'/log.json','w')); return
    yield from second()
def slabs():
    L=[]; y=-5.6
    while y<19.4:
        x=-1.35
        while x<1.25: w=min(r.uniform(.5,.85),1.37-x); L.append(((x+w/2,y,-.04),r.gauss(0,.01),(w/.70,.98,1))); x+=w
        y+=.52
    return L
def ready():
    """the state after the first half, to record only the second"""
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; st,gl=d.mat('Stone',(.30,.29,.26),.9),d.mat('Lamp glow',(1,.62,.18)); me=bpy.data.meshes.new('Lantern'); prim(me,6); b=bmesh.new(); R_=[[b.verts.new((-q*math.sin(k*math.pi/3),q*math.cos(k*math.pi/3),z)) for k in range(6)] for q,z in [(.40,-.12)]+PROF]; [b.faces.new((R_[i][k],R_[i][(k+1)%6],R_[i+1][(k+1)%6],R_[i+1][k])) for i in range(len(R_)-1) for k in range(6)]; b.faces.new(R_[0][::-1]); b.faces.new(R_[-1]); b.normal_update(); W_=[f for f in b.faces if 1.28<f.calc_center_median().z<1.59 and abs(f.normal.z)<.3]; bmesh.ops.inset_region(b,faces=W_,thickness=.035,use_boundary=True)
    for f in W_: f.material_index=1
    bmesh.ops.scale(b,vec=(.8,)*3,verts=b.verts); lm=bpy.data.meshes.new('Lantern'); b.to_mesh(lm); b.free(); lm.materials.append(st); lm.materials.append(gl)
    for x in (-2.12,2.12): o=d.link('Lantern',lm,(x,-1.6,0)); m=o.modifiers.new('Array','ARRAY'); m.use_relative_offset=False; m.use_constant_offset=True; m.constant_offset_displace=(0,2.35,0); m.count=9
    sm=bpy.data.meshes.new('Slab'); b=bmesh.new(); bmesh.ops.create_cube(b,size=2); bmesh.ops.scale(b,vec=(.34,.25,.05),verts=b.verts); b.to_mesh(sm); b.free(); sm.materials.append(d.mat('Slab',(.22,.21,.20),.9)); d.link('Slab',sm,(0,-3,0)); [d.link('Slab',sm,*q) for q in slabs()]; [d.link('Step',sm,(0,20+i*.36,.15*i-.02),0,(6.4,.85,1.8)) for i in range(14)]
    t=d.link('Gate',d.asset('Torii'),(0,16.4,0),0,.34*.98); d.one(t); d.props('MODIFIER'); d.look((0,12,2.2),24,12,19); d.x,d.y=1210,380
def first():
    yield 0; d.look((0,0,.7),26,12,4.6); d.x,d.y=1000,560; yield 1; yield from d.clear()
    st,gl=d.mat('Stone',(.30,.29,.26),.9),d.mat('Lamp glow',(1,.62,.18))
    # ---- the stone lantern, all from one six sided cylinder
    yield from d.add('Cylinder',(640,700)); o=bpy.context.object; o.name='Lantern'; me=bpy.data.meshes.new('Lantern'); prim(me,6); o.data=me; yield 1; yield from d.scale(.40,n=3); yield from d.scale(.30,'Z',3); d.apply(); o.data.materials.append(st); o.data.materials.append(gl); yield from d.edit(); d.tap('THREE'); yield 0; yield from d.face((0,0,.12)); yield from d.orbit((0,0,1.15),22,9,4.9,n=6)
    yield from d.profile(PROF)
    # ---- windows: the six light faces pushed in
    faces(o,lambda f:setattr(f,'select',1.28<f.calc_center_median().z<1.59 and abs(f.normal.z)<.3)); d.tap('I','I  Inset'); yield 0; p=Vector(d.scr((0,0,1.4))); yield from d.go(p.x+60,p.y+20,3); yield from d.num(.035); yield from d.ok(); yield 1
    faces(o,lambda f:setattr(f,'material_index',int(f.select))); d.show('Materials'); yield 1; yield 1; yield from d.edit(); yield 1
    # ---- two long rows
    yield from d.orbit((0,5,1),30,15,15,n=7); yield from d.scale(.80,n=2); d.apply(); yield from d.move(-2.12,'X',4); yield from d.move(-1.6,'Y',4); d.props('MODIFIER'); d.show('Array'); m=o.modifiers.new('Array','ARRAY'); m.use_relative_offset=False; m.use_constant_offset=True; m.constant_offset_displace=(0,2.35,0); m.count=1; yield 1; yield from d.drag(558,lambda u:setattr(m,'count',1+int(round(8*u))),10); yield from d.dup(4.24,'X',6)
    # ---- stone path and steps
    q=yield from d.box('Slab',(0,-3,0),(.34,.25,.05),n=2); q.data.materials.append(d.mat('Slab',(.22,.21,.20),.9)); L=[('Slab',q.data,*k) for k in slabs()]
    yield from d.burst(L,16); L=[('Step',q.data,(0,20+i*.36,.15*i-.02),0,(6.4,.85,1.8)) for i in range(14)]; yield from d.burst(L,3)
    # ---- the gate from the lake, smaller
    yield from d.orbit((0,12,2.2),24,12,19,n=6); d.show('Append  Gate'); t=d.link('Gate',d.asset('Torii'),(0,16.4,0),0,.34); d.one(t); yield 1; yield 1; yield from d.scale(.98,n=3)
def second():
    me=bpy.data.meshes.new('Stick'); prim(me,6); bpy.context.scene.cursor.location=(0,0,0)
    # ---- the shrine hall
    red,wht,win,til=d.mat('Red paint',(.62,.05,.015)),d.mat('White wall',(.8,.76,.68)),d.mat('Window glow',(1,.62,.22)),d.mat('Roof tiles',(.045,.055,.07))
    bpy.context.scene.cursor.location=(0,38,0); h=yield from d.box('Hall',(0,0,4.6),(3.9,2.6,1.6),n=3); h.location=(0,38,4.6); bpy.context.scene.cursor.location=(0,0,0); h.data.materials.append(red); L=[]
    w=bpy.data.meshes.new('Window'); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); b.to_mesh(w); b.free(); w.materials.append(win); L=[('Window',w,(-3+i*1.2,35.36,4.7),0,(1.02,.1,1.7)) for i in range(6)]; yield from d.burst(L,2); rf=bpy.data.meshes.new('Hall roof'); n=20; rf.from_pydata([((i/n*2-1)*6.3,(j/n*2-1)*5.2,3.3*(1-max(abs(i/n*2-1)*.72,abs(j/n*2-1)))**1.35+.55*(abs(i/n*2-1)*abs(j/n*2-1))**3) for j in range(n+1) for i in range(n+1)],[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]); rf.materials.append(til); ro=d.link('Hall roof',rf,(0,38,6.1)); ro.modifiers.new('Solidify','SOLIDIFY').thickness=.25; d.one(ro); d.show('Soft edit')
    for i in range(6): ro.scale=(1,1,(i+1)/6); yield 1
    # ---- the person with the umbrella
    PX,PY=.36,9.2; bpy.context.scene.cursor.location=(PX,PY,0); yield from d.orbit((PX,PY,1.0),14,7,4.4,n=8); yield from d.add('Cylinder',(640,700)); k=bpy.context.object; k.name='Kimono'; yield from d.scale(.205,n=3); yield from d.scale(.25,'Z',2); d.apply(); yield from d.move(.09,'Z',2); yield from d.edit(); d.tap('THREE'); yield 0; yield from d.face((PX,PY,.14)); yield from d.profile([(.205,.14),(.20,.35),(.172,.90),(.158,1.12),(.185,1.30),(.15,1.41),(.06,1.45)]); yield from d.edit(); d.smooth(k); k.data.materials.append(d.mat('Kimono',(.10,.14,.45))); yield 1
    yield from d.add('Sphere',(700,700)); e=bpy.context.object; e.name='Head'; yield from d.scale(.105,n=2); d.apply(); d.smooth(e); yield from d.move(1.58,'Z',3); e.data.materials.append(d.mat('Hair',(.012,.01,.01))); yield from d.dup(.13,'Z',2); yield from d.scale(.5,n=2)
    ob=yield from d.box('Sash',(0,-.15,1.08),(.15,.06,.12),n=2); ob.data.materials.append(d.mat('Sash',(.85,.50,.08)))
    yield from d.add('Cone',(700,700)); u=bpy.context.object; u.name='Umbrella'; yield from d.scale(.68,n=2); yield from d.scale(.20,'Z',2); d.apply(); yield from d.move(2.04,'Z',3); yield from d.move(.14,'X',2); u.data.materials.append(d.mat('Umbrella',(.75,.04,.02))); po=d.link('Stick',me,(PX+.13,PY+.05,1.45),0,(.03,.03,.45)); yield 1
    # ---- ground, trees, lights
    bpy.context.scene.cursor.location=(0,0,0); yield from d.orbit((0,10,2.5),32,17,36,n=8); gm=bpy.data.meshes.new('Ground'); hh=lambda x,y:-.05+max(abs(x)-1.5,0)*.03+max(abs(x)-7,0)*.15+(zf(y) if abs(x)>2.6 else 0)+.06*math.sin(x*1.9+y)*math.sin(y*1.4); gm.from_pydata([(-30+i*1.0,-7+j*.9,hh(-30+i,-7+j*.9)-(.12 if abs(i-30)<2 else 0)) for j in range(70) for i in range(61)],[],[(j*61+i,j*61+i+1,(j+1)*61+i+1,(j+1)*61+i) for j in range(69) for i in range(60)]); [setattr(p,'use_smooth',True) for p in gm.polygons]; gm.materials.append(d.mat('Moss',(.06,.09,.03))); go=d.link('Ground',gm); d.one(go); d.show('Sculpt')
    for i in range(4): go.scale=(1,1,(i+1)/4); yield 1
    A=d.asset('Tree'); L=[]
    for i in range(7):
        for s in (-1,1): y=.4+i*4.4+(2.1 if s>0 else 0); L.append(('Cherry tree',A,(s*5.9,y,hh(s*5.9,y)-.1),r.uniform(0,6.28),r.uniform(1.0,1.15)))
    for i in range(6): s=(-1,1)[i%2]; y=6+i*6; L.append(('Cherry tree',A,(s*12.5,y,hh(s*12.5,y)-.2),r.uniform(0,6.28),1.25))
    yield from d.burst(L,1); pm=bpy.data.meshes.new('Petal'); pm.from_pydata([(-.5,0,0),(0,-.35,.1),(.5,0,0),(0,.35,.1)],[],[(0,1,2,3)]); pm.materials.append(d.mat('Petal',(1,.55,.72))); P=[]
    for i in range(5200): x=r.gauss(0,2.6); y=r.uniform(-4,22); P.append((x,y,(.03 if abs(x)<1.4 else hh(x,y)+.05) if i%4 else r.uniform(.2,5)))
    yield from d.scatter('Petals',P,pm,.075,n=10); yield from d.sky((.16,.13,.34))
    t=1.5; u=t/4.5; yield from d.finish((-.42+.30*u,-3.6+4.3*u,1.28+.22*u),(.16,14.,2.02+.10*u),31.,os.environ['IMG'])
play(g(),d)
