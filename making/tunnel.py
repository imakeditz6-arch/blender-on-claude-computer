import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
d=K(); d.begin(); W2,H2,R2=1.02,3.05,.115
cx=lambda y:.0225*max(y-6,0)**2*math.exp(-max(y-6,0)/40.); zf=lambda y:.045*max(y-3,0)
def g():
    TS=bpy.context.scene.tool_settings; yield 0; d.look((0,0,1.4),26,12,6.6); d.x,d.y=1000,560; yield 1; yield from d.clear()
    red,blk,ink=d.mat('Red paint',(.62,.06,.015)),d.mat('Black',(.02,.018,.016)),d.mat('Ink',(.01,.01,.01))
    # ---- one small gate
    yield from d.add('Cylinder',(640,700)); p=bpy.context.object; p.name='Post'; yield from d.scale(R2,n=4); d.apply(); yield from d.edit(); d.tap('THREE'); yield 0; yield from d.face((0,0,R2)); yield from d.ext(H2*.86,7); yield from d.scale(.88,n=2); yield from d.edit(); d.smooth(p); yield 1
    yield from d.add('Cylinder',(700,700)); f=bpy.context.object; f.name='Foot'; yield from d.scale(.145,n=3); yield from d.scale(1.7,'Z',3); d.apply(); d.smooth(f); p.data.materials.append(red); f.data.materials.append(blk); yield 1
    yield from d.sel((0,-.1,1.6),shift=True); yield from d.move(-W2,'X',5); yield from d.dup(2*W2,'X',7); P2=list(bpy.context.selected_objects)
    a=yield from d.box('Beam',(0,0,2.06),(1.37,.045,.085),n=3); a.data.materials.append(red)
    b=yield from d.box('Top beam',(0,0,2.70),(1.55,.10,.075),n=3); b.data.materials.append(red)
    yield from d.edit(); d.tap('A'); yield 0; q=Vector(d.scr(d.pivot())); yield from d.go(q.x+60,q.y+40,2); d.tap('B','Ctrl B  Bevel',ctrl=True); yield 0; yield from d.go(q.x+95,q.y+62,3); yield from d.num(.018); yield from d.ok(); yield 1; yield from d.edit()
    yield from d.dup(.115,'Z',4); c=bpy.context.object; c.name='Roof'; c.data.materials.clear(); c.data.materials.append(blk); yield from d.scale(1.04,'X',2); yield from d.scale(1.4,'Y',3); yield from d.scale(.5,'Z',3)
    e=yield from d.box('Middle',(0,0,2.38),(.06,.05,.25),n=2); e.data.materials.append(red)
    # ---- the writing on the posts
    fn=bpy.data.fonts.load(JF+'fonts/YujiSyuku-Regular.ttf'); yield from d.orbit((0,-.1,1.7),10,6,4.4,n=6); d.show('Text'); T=[]
    for sx,w in ((-1,'家内安全'),(1,'奉納')):
        k=bpy.data.curves.new('Text','FONT'); k.font=fn; k.size=.15; k.align_x='CENTER'; k.space_line=.82; k.resolution_u=1; t=d.link('Text',k,(sx*W2,-R2-.004,1.93)); t.rotation_euler=(math.pi/2,0,0); k.materials.append(ink); d.one(t); x,y=d.scr(t.location); d.x,d.y=x+50,y-30; T.append(t)
        for i in range(len(w)): k.body='\n'.join(w[:i+1]); yield 1; yield 1
    G=yield from d.join([o for o in bpy.data.objects if o.type in ('MESH','FONT')],'Gate'); bpy.context.scene.cursor.location=(0,0,0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); yield from d.orbit((0,5,1.6),34,16,15,n=8)
    # ---- one gate becomes a tunnel
    d.props('MODIFIER'); d.show('Array'); m=G.modifiers.new('Array','ARRAY'); m.use_relative_offset=False; m.use_constant_offset=True; m.constant_offset_displace=(0,.8,0); m.count=1; yield 1
    yield from d.drag(558,lambda u:setattr(m,'count',1+int(round(64*u))),18); yield from d.orbit((0,17,3),62,24,48,n=8)
    cu=bpy.data.curves.new('Path','CURVE'); cu.dimensions='3D'; s=cu.splines.new('POLY'); Y=[-3.2+i*1.5 for i in range(38)]; s.points.add(len(Y)-1); po=d.link('Path',cu); G.location=(0,-3.2,0)
    def bend(u): [setattr(s.points[i],'co',(cx(y)*u,y+3.2,zf(y)*u,1)) for i,y in enumerate(Y)]
    bend(0); cu.twist_mode='Z_UP'; [setattr(p,'tilt',math.pi/2) for p in s.points]; po.location=(0,-3.2,0); d.show('Curve'); m2=G.modifiers.new('Curve','CURVE'); m2.object=po; m2.deform_axis='POS_Y'; yield 1; x,y=d.scr((0,30,1)); yield from d.go(x,y,4); d.btn=1
    for i in range(1,13): u=i/12; u=u*u*(3-2*u); bend(u); d.x,d.y=d.scr((cx(30)*u,30,zf(30)*u+1)); yield 1
    d.btn=0
    # ---- stone path, ground, trees, bushes
    yield from d.orbit((.3,6,1),40,26,17,n=7); sl=yield from d.box('Slab',(0,-3,0),(.30,.22,.05),n=2); sl.data.materials.append(d.mat('Stone',(.33,.31,.28))); L=[]; r=d.rnd; y=-2.9
    while y<34:
        x=-.8
        while x<.72: w=min(r.uniform(.34,.62),.82-x); L.append(('Slab',sl.data,(cx(y)+x+w/2,y,zf(y)-.04),r.gauss(0,.02),(w/.62,.92,1))); x+=w
        y+=.44
    yield from d.burst(L,14); yield from d.orbit((0,16,2),52,30,40,n=6)
    gm=bpy.data.meshes.new('Ground'); xs=[-16+i*.6 for i in range(56)]; ys=[-5+j*.8 for j in range(86)]; h=lambda x,y:zf(y)-.10+max(abs(x-cx(y))-1.7,0)*.28+.10*math.sin(x*1.7+y)*math.sin(y*1.3); gm.from_pydata([(x,y,h(x,y)) for y in ys for x in xs],[],[(j*56+i,j*56+i+1,(j+1)*56+i+1,(j+1)*56+i) for j in range(85) for i in range(55)]); [setattr(p,'use_smooth',True) for p in gm.polygons]; gm.materials.append(d.mat('Moss',(.10,.13,.04))); d.show('Sculpt'); go=d.link('Ground',gm); d.one(go)
    for i in range(6): go.scale=(1,1,(i+1)/6); yield 1
    tr=bpy.data.meshes.new('Trunk'); b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=12,radius1=.30,radius2=.15,depth=14); b.to_mesh(tr); b.free(); tr.materials.append(d.mat('Bark',(.09,.06,.04))); L=[]
    for i in range(46): y=r.uniform(0,58); s_=r.choice((-1,1)); q=r.uniform(3.2,12); x=cx(y)+s_*q; L.append(('Tree',tr,(x,y,h(x,y)+6.5),r.uniform(0,6),r.uniform(.7,1.2)))
    yield from d.burst(L,6); lf=bpy.data.meshes.new('Leaf'); V=[];F=[]
    for i in range(26): a=r.uniform(0,6.28); e_=r.uniform(.1,1.2); c_,s_=math.cos(a),math.sin(a); l=r.uniform(.7,1.); q=len(V); u=Vector((c_*math.cos(e_),s_*math.cos(e_),math.sin(e_))); w=Vector((-s_,c_,0))*.17; V+=[tuple(u*.1),tuple(u*l*.6+w+Vector((0,0,.05))),tuple(u*l),tuple(u*l*.6-w+Vector((0,0,.05)))]; F.append((q,q+1,q+2,q+3))
    lf.from_pydata(V,[],F); lf.materials.append(d.mat('Leaves',(.16,.42,.06))); P=[]
    for i in range(3600): y=-1+60*r.random()**1.3; s_=r.choice((-1,1)); q=1.45+7*r.random()**1.4; x=cx(y)+s_*q; P.append((x,y,h(x,y)+(q-1.4)*.30*r.random()))
    yield from d.scatter('Plants',P,lf,.55,flat=True,n=12); yield from d.sky((.62,.72,.78))
    t=1.2; u=t/5.; y=-.55+5.6*u; yield from d.finish((cx(y)-.10,y,zf(y)+1.42),(cx(y+9)*.62+.05,y+9,zf(y+9)+1.36),27.,os.environ['IMG'])
play(g(),d)
