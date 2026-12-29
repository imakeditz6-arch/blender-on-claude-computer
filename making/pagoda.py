import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
d=K(); d.begin(); r=d.rnd
def g():
    TS=bpy.context.scene.tool_settings; yield 0; d.look((0,0,1.6),30,14,15); d.x,d.y=1000,560; yield 1; yield from d.clear()
    red,wht,win,til,gold,st=d.mat('Red paint',(.62,.06,.015)),d.mat('White wall',(.8,.76,.68)),d.mat('Window glow',(1,.62,.20)),d.mat('Roof tiles',(.04,.05,.065)),d.mat('Gold',(.80,.50,.12)),d.mat('Stone',(.30,.29,.26),.9)
    # ---- walls of one floor, door and windows pushed in
    w=yield from d.box('Walls',(0,0,1.),(2.15,2.15,.95),n=4); w.data.materials.append(red); w.data.materials.append(win); yield from d.edit(); d.tap('A'); yield 0; d.tap('R','Ctrl R',ctrl=True); yield 0; yield from d.go(*d.scr((.2,-2.15,1.95)),4); [d.tap('WHEELUPMOUSE') for _ in range(2)]; yield 1; yield from d.click(n=0); yield 0; d.tap('ESC'); yield 0; yield 1
    b=bmesh.from_edit_mesh(w.data); n=len(b.faces); E=[e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-4 and abs(e.verts[0].co.x-e.verts[1].co.x)<1e-4 and abs(e.verts[0].co.y-e.verts[1].co.y)>4]; bmesh.ops.subdivide_edges(b,edges=E,cuts=2,use_grid_fill=True); bmesh.update_edit_mesh(w.data); print('wall faces',n,len(b.faces)); E=e=b=None; d.tap('THREE'); yield 1; b=bmesh.from_edit_mesh(w.data)
    for f in b.faces: f.select=abs(f.normal.z)<.3
    b.select_flush_mode(); bmesh.update_edit_mesh(w.data); f=b=None; yield 1; d.tap('I','I  Inset'); yield 0; d.tap('I'); yield 0; p=Vector(d.scr((0,-2.15,1))); yield from d.go(p.x+90,p.y+40,3); yield from d.num(.16); yield from d.ok(); yield 1; b=bmesh.from_edit_mesh(w.data)
    for f in b.faces:
        if f.select: f.material_index=1
    bmesh.update_edit_mesh(w.data); f=b=None; d.tap('E','E'); yield 0; d.ev('ESC'); d.ev('ESC','RELEASE'); yield 0; d.tap('S','Alt S'); yield 0; yield from d.num(.985); yield from d.ok(); yield 1; yield from d.edit()
    bl=yield from d.box('Belt',(0,0,2.05),(2.75,2.75,.14),n=3); bl.data.materials.append(red)
    # ---- the curved roof: a flat grid, the middle pulled up, then the four corners
    yield from d.orbit((0,0,2.6),34,15,17,n=6); yield from d.add('Grid',(700,680)); f=bpy.context.object; f.name='Roof'; yield from d.move(2.45,'Z',4); yield from d.scale(4.1,n=5); d.apply(); yield from d.edit(); d.show('Subdivide'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.subdivide(number_cuts=1); yield 1; yield 1; d.tap('ONE'); yield 0
    def pick(t):
        b=bmesh.from_edit_mesh(f.data)
        for v in b.verts: v.select=t(v.co)
        b.select_flush_mode(); bmesh.update_edit_mesh(f.data)
    pick(lambda c:abs(c.x)<.5 and abs(c.y)<.5); yield 1; yield from d.go(*d.scr((0,0,2.45)),3); d.tap('O','O  Soft edit'); yield 0; TS.proportional_edit_falloff='SHARP'; TS.proportional_size=4.6; yield from d.move(1.55,'Z',9)
    pick(lambda c:abs(c.x)>4 and abs(c.y)>4); yield 1; TS.proportional_edit_falloff='SMOOTH'; TS.proportional_size=2.4; yield from d.move(.62,'Z',7); d.tap('O'); yield 0; yield from d.edit(); d.smooth(f); f.data.materials.append(til); yield 1; d.props('MODIFIER'); d.show('Solidify'); m=f.modifiers.new('Solidify','SOLIDIFY'); m.offset=-1; m.thickness=.0; yield 1; yield from d.drag(558,lambda u:setattr(m,'thickness',.20*u),6)
    gd=yield from d.box('Rail',(0,-2.62,2.42),(2.7,.035,.05),n=2); gd.data.materials.append(gold); L=[('Rail',gd.data,(2.62,0,2.42),math.pi/2,1),('Rail',gd.data,(-2.62,0,2.42),math.pi/2,1),('Rail',gd.data,(0,2.62,2.42),0,1)]; yield from d.burst(L,1)
    T=yield from d.join([o for o in bpy.data.objects if o.type=='MESH'],'Floor'); bpy.context.scene.cursor.location=(0,0,0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    # ---- one floor becomes five, each one smaller
    yield from d.orbit((0,0,7.2),32,8,34,n=8); e=bpy.data.objects.new('Next floor',None); bpy.data.collections[0].objects.link(e); e.location=(0,0,3.35); e.scale=(.93,)*3; e.empty_display_size=1.5; d.show('Array'); d.one(T); m=T.modifiers.new('Array','ARRAY'); m.use_relative_offset=False; m.use_object_offset=True; m.offset_object=e; m.count=1; yield 1; yield from d.drag(558,lambda u:setattr(m,'count',1+int(round(4*u))),18)
    # ---- the spire
    bpy.context.scene.cursor.location=(0,0,15.0); yield from d.orbit((0,0,16.2),26,6,13,n=7); yield from d.add('Cylinder',(640,700)); c=bpy.context.object; c.name='Spire'; yield from d.scale(.40,n=2); yield from d.scale(.6,'Z',2); d.apply(); yield from d.edit(); d.tap('THREE'); yield 0; yield from d.face((0,0,15.24)); yield from d.profile([(.40,0.),(.12,.12),(.07,.30),(.06,4.2),(.14,4.4),(.02,4.9)]); yield from d.edit(); d.smooth(c); c.data.materials.append(gold)
    yield from d.add('Torus',(700,700)); q=bpy.context.object; q.name='Rings'; yield from d.scale(.30,n=3); d.apply(); q.data.materials.append(gold); yield from d.move(1.0,'Z',3); d.props('MODIFIER'); d.show('Array'); m=q.modifiers.new('Array','ARRAY'); m.use_relative_offset=False; m.use_constant_offset=True; m.constant_offset_displace=(0,0,.32); m.count=1; yield 1; yield from d.drag(558,lambda u:setattr(m,'count',1+int(round(8*u))),8)
    # ---- stone base and steps, then turn it and put it in place
    bpy.context.scene.cursor.location=(0,0,0); yield from d.orbit((0,0,4),32,10,30,n=6); a=yield from d.box('Base',(0,0,-.42),(3.5,3.5,.44),n=2); a.data.materials.append(st); yield from d.burst([('Step',a.data,(0,-3.6-.32*i,-.05-.17*i),0,(.27,.06,.2)) for i in range(5)],2)
    A=[o for o in bpy.data.objects if o.type in ('MESH','EMPTY')]; pr=bpy.data.objects.new('Pagoda',None); bpy.data.collections[0].objects.link(pr)
    for o in A: o.parent=pr
    d.one(pr); yield from d.go(*d.scr((3,-3,2)),3); d.tap('R','R  Z'); yield 0; d.tap('Z'); yield 0; x,y=d.x,d.y; yield from d.go(x-140,y+40,5); yield from d.num(-24); yield from d.ok(); yield 1; pr.scale=(.93,)*3; pr.location.z=.80; yield from d.move(5.6,'X',5)
    # ---- the hill, lanterns, trees, mountain and town
    yield from d.orbit((0,4,5),14,16,72,n=8); h=lambda x,y:-.10-max(math.sqrt(x*x*.8+(y+6)**2)-13,0)**1.25*.10*(.35 if y<-6 else 1)+.15*math.sin(x*.7+y*.2)*math.sin(y*.6)-60*(min(max((y-40)/130,0),1)**2*(3-2*min(max((y-40)/130,0),1))); gm=bpy.data.meshes.new('Hill'); n=81; gm.from_pydata([(-70+i*1.75,-42+j*1.9,h(-70+i*1.75,-42+j*1.9)) for j in range(n) for i in range(n)],[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]); [setattr(p,'use_smooth',True) for p in gm.polygons]; gm.materials.append(d.mat('Moss',(.05,.075,.03))); go=d.link('Hill',gm); d.one(go); d.show('Sculpt')
    for i in range(5): go.scale=(1,1,(i+1)/5); yield 1
    lp=[(.40,.0),(.40,.3),(.22,.45),(.13,.52),(.12,1.1),(.33,1.32),(.33,1.40),(.20,1.43),(.20,1.76),(.47,1.80),(.47,1.85),(.10,2.06),(.02,2.3)]; lm=bpy.data.meshes.new('Lantern'); lm.from_pydata([(R*math.cos(k*math.pi/3),R*math.sin(k*math.pi/3),z) for R,z in lp for k in range(6)],[],[(i*6+k,i*6+(k+1)%6,(i+1)*6+(k+1)%6,(i+1)*6+k) for i in range(len(lp)-1) for k in range(6)]); lm.materials.append(st); lm.materials.append(win); [setattr(p,'material_index',int(1.45<p.center.z<1.75)) for p in lm.polygons]
    yield from d.burst([('Lantern',lm,(x,y,h(x,y)-.05),r.uniform(0,1),.95) for x,y in ((1.7,-5.),(3.7,-6.4),(6.5,-7.),(8.8,-6.3),(-3.4,-9.5),(-5.6,-13.2))],1); A=d.asset('Tree')
    yield from d.burst([('Cherry tree',A,(x,y,h(x,y)-.12),r.uniform(0,6.28),s*1.05) for x,y,s in ((-9.2,-8.5,.56),(-13.6,-3.,.66),(-6.4,1.8,.62),(-10.5,6.5,.72),(-1.2,5.8,.74),(13.4,-5.0,1.0),(14.2,1.5,1.2),(10.5,7.5,1.1),(-18.,-10.5,1.2),(-20.,2.5,1.2),(18.5,-6.,1.2),(-4.,10.5,.7),(16.5,-13.,1.1),(-15.6,-15.2,.80),(-24,-4,1.3))],1)
    d.show('Append  Mount Fuji'); fu=d.link('Mount Fuji',d.asset('Fuji'),(-62,495,-8),2.2,(1.12,1.12,1.18)); va=bpy.data.meshes.new('Valley'); va.from_pydata([(-900,60,-13),(900,60,-13),(900,900,-13),(-900,900,-13)],[],[(0,1,2,3)]); va.materials.append(d.mat('Valley',(.03,.045,.06))); d.link('Valley',va); d.one(fu); yield 1; yield from d.orbit((0,30,14),10,8,120,n=7); yield 1; tm=bpy.data.meshes.new('Light'); tm.from_pydata([(-.5,0,0),(.5,0,0),(.5,0,1),(-.5,0,1)],[],[(0,1,2,3)]); tm.materials.append(win); P=[]
    for i in range(1500): y=70+260*r.random()**1.6; P.append((r.gauss(0,1)*.42*y-.10*y,y,-12.8))
    yield from d.scatter('Town lights',P,tm,.42,flat=True,n=9); [setattr(o,'hide_viewport',False) for o in ()]; yield from d.sky((.42,.20,.44))
    t=1.4; u=t/5.; e=u*u*(3-2*u)*.35+u*.65; yield from d.finish((-7.4+2.6*e,-31.+3.2*e,3.0+4.6*e),(-2.1+.5*e,0,8.3+1.5*e),28.5,os.environ['IMG'])
play(g(),d)
