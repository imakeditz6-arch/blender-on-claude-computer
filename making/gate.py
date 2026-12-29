import sys; sys.path.insert(0,'/home/user/blender-on-claude-computer/making'); from drive import *
d=H(); d.setup(close=len(bpy.data.objects)<4); H_,W,R=15.8,10.2,.62; hp=H_*.865
def name(n,c=None): o=bpy.context.object; o.name=n; return o
def smooth(o): [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.use_auto_smooth=True; o.data.auto_smooth_angle=.6
def g1():
    TS=bpy.context.scene.tool_settings; yield 0; d.look((0,0,.6),28,16,9.5); d.x,d.y=1010,600; d.ev('MOUSEMOVE','NOTHING'); yield 1; yield from d.hold(3)
    yield from d.go(860,520,4); d.tap('A','A'); yield 0; yield 1; d.tap('DEL','Delete'); yield 0; yield from d.hold(2)
    # ---- one post, pulled up from a cylinder
    yield from d.add('Cylinder',(640,700)); yield from d.scale(R,n=5); name('Post'); d.props('OBJECT')
    yield from d.edit(); d.tap('THREE'); yield 0; yield from d.face((0,0,1)); 
    yield from d.orbit((0,0,6.6),24,9,23,n=8); 
    yield from d.ext(4.0/1,6); yield from d.scale(.93,n=3); yield from d.ext(5.6,6); yield from d.scale(.95,n=3); yield from d.ext(hp-R-9.6-.2,5); yield from d.scale(1.24,n=4); yield from d.ext(.22,2); yield from d.scale(.76,n=3)
    yield from d.edit(); d.show('Shade Smooth'); smooth(bpy.context.object); yield 1; yield 1
    yield from d.move(-W/2,'X',6); yield from d.dup(W,'X',8); name('Post right')
    # ---- the beam between them
    yield from d.add('Cube',(700,640)); name('Beam'); yield from d.move(H_*.672,'Z',6); yield from d.scale(W*.67,'X',6); yield from d.scale(R*.36,'Y',4); yield from d.scale(H_*.028,'Z',4); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    yield from d.edit(); d.tap('A'); yield 0; p=Vector(d.scr(d.pivot())); yield from d.go(p.x+60,p.y+40,2); d.tap('B','Ctrl B  Bevel',ctrl=True); yield 0; yield from d.go(p.x+95,p.y+62,5); yield from d.num(.07); yield from d.ok(); yield 1; yield from d.edit()
    # ---- the curved top beam: loop cuts, then one soft pull down in the middle
    yield from d.add('Cube',(860,660)); name('Top beam'); yield from d.move(hp+1.0,'Z',7); yield from d.scale(W*.80*.965,'X',6); yield from d.scale(R*.78,'Y',4); yield from d.scale(.40,'Z',4)
    yield from d.orbit((0,0,12.),20,7,16,n=7); yield from d.edit()
    yield from d.go(*d.scr((1.5,-R*.78,hp+1.0-.4)),4); d.tap('R','Ctrl R',ctrl=True); yield 0; yield 1
    for i in range(16): d.tap('WHEELUPMOUSE'); yield i%2
    yield from d.click(n=0); yield 0; d.tap('ESC'); yield 0; yield 1
    d.tap('TWO'); yield 0; print('verts',len(bpy.context.object.data.vertices),[tuple(v.co) for v in bpy.context.object.data.vertices][:2])
    import bmesh; b=bmesh.from_edit_mesh(bpy.context.object.data); print('edit verts',len(b.verts),sorted({round(v.co.x*W*.772,2) for v in b.verts}))
    for q in b.verts: q.select=False
    for q in b.edges: q.select=False
    b.select_flush(False); m=min(b.edges,key=lambda e:abs((e.verts[0].co.x+e.verts[1].co.x)/2)*9+abs(e.verts[0].co.y+1)+abs(e.verts[1].co.y+1)); M4=bpy.context.object.matrix_world
    yield from d.go(*d.scr(M4@((m.verts[0].co+m.verts[1].co)/2)),4); yield from d.click(n=0,alt=True); yield 1
    d.tap('O','O  Soft edit'); yield 0; TS.proportional_edit_falloff='SPHERE'; TS.proportional_size=W*.80*1.0; yield 1
    yield from d.move(-1.0,'Z',9); d.tap('O'); yield 0; yield from d.edit()
    # ---- two more layers on top
    yield from d.dup(.62,'Z',6); name('Top beam 2'); yield from d.scale(1.04,'X',3); yield from d.scale(1.35,'Y',4)
    yield from d.dup(.50,'Z',6); name('Roof'); yield from d.scale(1.012,'X',2); yield from d.scale(1.25,'Y',4); yield from d.scale(.40,'Z',4)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT']+'/mid.blend')
def g2():
    TS=bpy.context.scene.tool_settings; yield 0; d.look((0,0,12.),20,7,16); d.x,d.y=1005,540; H.used=False; [setattr(bpy.data.objects[n],'name',n) for n in ()]
    yield from d.orbit((0,0,7.2),30,12,25,n=8)
    # ---- the four small side posts
    TS.transform_pivot_point='INDIVIDUAL_ORIGINS'; yield from d.sel((-W/2,-R,4)); yield from d.sel((W/2,-R,4),shift=True); yield from d.dup(-W*.27,'Y',7); yield from d.scale(.62,'Shift Z',5); yield from d.scale(.45,'Z',5); yield from d.dup(W*.54,'Y',8)
    # ---- a small roof on each side post
    yield from d.add('Cone',(700,680)); o=name('Cap'); mm=bpy.data.meshes.new('Cap'); mm.from_pydata([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,-.6),(1,-1,-.6),(1,1,-.6),(-1,1,-.6),(0,0,1)],[],[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)]); o.data=mm; yield from d.move(6.75,'Z',5); yield from d.scale(.98,n=2); yield from d.scale(.32,'Z',3); yield from d.move(-W/2,'X',4); yield from d.move(-W*.27,'Y',4); yield from d.dup(W*.54,'Y',5); yield from d.sel((-W/2-.3,-W*.27-.9,6.5),shift=True); yield from d.dup(W,'X',6)
    # ---- ties
    TS.transform_pivot_point='MEDIAN_POINT'; yield from d.add('Cube',(620,680)); name('Tie'); yield from d.move(H_*.315,'Z',4); yield from d.scale(R*.21,'X',4); yield from d.scale(W*.365,'Y',5); yield from d.scale(H_*.016,'Z',3); yield from d.move(-W/2,'X',6); yield from d.dup(-H_*.19,'Z',5); yield from d.sel((-W/2,-W*.27-R*.62-.3,H_*.315),shift=True); yield from d.dup(W,'X',7)
    # ---- the sign in the middle
    yield from d.orbit((0,0,12.2),8,4,9.5,n=8); yield from d.add('Cube',(760,660)); name('Sign'); yield from d.move((H_*.70+hp)/2-.1,'Z',5); yield from d.scale(H_*.045,'X',4); yield from d.scale(.12,'Y',3); yield from d.scale(H_*.066,'Z',4); yield from d.move(-R*.62,'Y',4)
    yield from d.edit(); d.tap('THREE'); yield 0; yield from d.face((0,-3,12.4)); p=Vector(d.scr(d.pivot())); yield from d.go(p.x+170,p.y+90,2); d.tap('I','I  Inset'); yield 0; yield from d.go(p.x+135,p.y+72,4); yield from d.num(.16); yield from d.ok(); yield 1; yield from d.move(.09,'Y',4,'E','E'); yield from d.edit()
    yield from d.orbit((0,0,7.4),-16,8,26,n=12); yield from d.hold(3)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT']+'/gate.blend'); print([(o.name,tuple(round(x,2) for x in o.dimensions),tuple(round(x,2) for x in o.location)) for o in bpy.data.objects if o.type=='MESH'])
play(g2() if len(bpy.data.objects)>3 else g1(),d)
