import sys; sys.path.insert(0,'/home/user/blender-on-claude-computer/making'); from drive import *
import bmesh,random
d=H(); d.setup(close=len(bpy.data.objects)<4); rnd=random.Random(3)
def silent(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def g():
    yield 0; TS=bpy.context.scene.tool_settings; v=d.area().spaces.active; v.shading.color_type='MATERIAL'; v.shading.show_shadows=False; TS.use_proportional_edit=False; bpy.ops.object.select_all(action='DESELECT')
    B=Vector((-13.9,-26.,0)); bpy.context.scene.cursor.location=B; d.look(B+Vector((.6,0,3.9)),50,8,16.5); d.x,d.y=1000,560; yield 1
    # ---- a rock, carved in sculpt mode
    yield from d.orbit(B+Vector((0,0,.5)),30,14,12,n=7); yield from d.add('Ico',(640,700)); o=bpy.context.object; o.name='Rock'
    me=bpy.data.meshes.new('Rock'); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=6,radius=1); b.to_mesh(me); b.free(); o.data=me; [setattr(p,'use_smooth',True) for p in me.polygons]; yield from d.scale(3.4,n=5); yield from d.scale(.46,'Z',4); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    d.show('Sculpt'); bpy.ops.object.mode_set(mode='SCULPT'); U=bpy.context.scene.tool_settings.unified_paint_settings; U.size=95; TS.sculpt.use_symmetry_x=False; yield 1
    cur=''
    for tool,u,w,u2,w2,sz in (('Draw',-.55,.35,-.2,.55,120),('Draw',.25,.35,.6,.15,110),('Draw',-.2,-.05,.3,-.1,90),('Scrape',-.8,.3,-.55,-.2,130),('Scrape',.75,.3,.8,-.1,130),('Scrape',-.15,.6,.35,.6,130),('Scrape',-.4,-.2,.0,-.3,130),('Scrape',.4,-.1,.6,-.35,110),('Scrape',-.6,.6,-.3,.8,100),('Scrape',.5,.6,.75,.45,100)):
        if tool!=cur:
            with bpy.context.temp_override(window=d.win,screen=d.win.screen,area=d.area(),region=d.reg()): bpy.ops.wm.tool_set_by_id(name='builtin_brush.'+tool)
            cur=tool; yield -1
        br=TS.sculpt.brush; br.strength=.42 if tool=='Draw' else 1.; br.plane_offset=.035 if tool=='Scrape' else 0; br.curve_preset='SPHERE' if tool=='Scrape' else 'SMOOTH'; br.use_pressure_strength=False; br.use_pressure_size=False
        U.size=sz; c=Vector(d.scr(B)); ex=Vector((420,0)); ey=Vector((0,215)); x,y=c+ex*u+ey*w; X,Y=c+ex*u2+ey*w2; yield from d.go(x,y,1); d.btn=1; d.ev('LEFTMOUSE','PRESS'); yield 0; yield from d.go(X,Y,2,ease=False); yield from d.go(x,y,1); d.ev('LEFTMOUSE','RELEASE'); yield 0; d.btn=0
    bpy.ops.object.mode_set(mode='OBJECT'); yield 1
    d.props('MODIFIER'); d.show('Displace'); rt=bpy.data.textures.new('Stone','CLOUDS'); rt.noise_scale=1.5; rt.noise_depth=5; rm=o.modifiers.new('Displace','DISPLACE'); rm.texture=rt; rm.texture_coords='LOCAL'; rm.strength=0; yield from d.go(1730,float(os.environ.get('RY',612)),2); d.btn=1
    for k in range(1,8): rm.strength=.42*k/7; d.x=1730+90*k/7; yield 1
    d.btn=0; bpy.ops.object.modifier_apply(modifier='Displace'); d.props('OBJECT')
    if os.environ.get('RO'): yield from d.hold(2); return
    # ---- copies around it
    d.show('Shift D'); P=[]
    for i in range(20): a=rnd.uniform(0,6.28); q=3.3*rnd.uniform(.9,1.8); k=rnd.uniform(.13,.42); P.append((B.x+math.cos(a)*q*1.2,B.y+math.sin(a)*q*.85,-.1*k,k))
    for c,s in (((11.2,-29.5),1.55),((27,-8),2.2),((-30,8),2.4)): P.append((c[0],c[1],-.15,s*.44)); P+=[(c[0]+math.cos(a)*s*1.6,c[1]+math.sin(a)*s*1.3,-.05,s*.44*rnd.uniform(.2,.5)) for a in [rnd.uniform(0,6.28) for _ in range(6)]]
    for i,(x,y,z,k) in enumerate(P):
        n=bpy.data.objects.new('Rock',o.data); bpy.data.collections[0].objects.link(n); n.location=(x,y,z); n.scale=(k,)*3; n.rotation_euler=(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.uniform(0,6.28)); silent(n)
        if i%4==3: X,Y=d.scr(n.location); d.x+=(min(max(X,120),1560)-d.x)*.6; d.y+=(min(max(Y,120),900)-d.y)*.6; d.look(B+Vector((i*.12,i*.1,.6+i*.05)),30-i*.4,14,12+i*.32); yield 1
    # ---- Mount Fuji: a flat grid, one point pulled up with soft edit, then ridges
    F=Vector((38,449,-1.5)); bpy.context.scene.cursor.location=F; yield from d.orbit(F+Vector((0,-60,30)),-6,9,430,n=7); yield from d.add('Grid',(700,680)); f=bpy.context.object; f.name='Mount Fuji'; yield from d.scale(330,n=5); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    yield from d.edit(); d.show('Subdivide')
    for _ in range(3): bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.subdivide(number_cuts=1); yield 1
    d.tap('ONE'); yield 0; b=bmesh.from_edit_mesh(f.data)
    for x in b.verts: x.select=False
    b.select_flush_mode(); c=min(b.verts,key=lambda x:x.co.length); yield from d.go(*d.scr(F+c.co),3); c.select=True; b.select_history.add(c); b.select_flush_mode(); bmesh.update_edit_mesh(f.data); yield from d.click(n=0); yield 0; b=bmesh.from_edit_mesh(f.data); c=min(b.verts,key=lambda x:x.co.length); [setattr(x,'select',False) for x in b.verts]; c.select=True; b.select_flush_mode(); bmesh.update_edit_mesh(f.data)
    d.tap('O','O  Soft edit'); yield 0; TS.proportional_edit_falloff='SHARP'; TS.proportional_size=310; yield from d.move(94,'Z',10); d.tap('O'); yield 0
    b=bmesh.from_edit_mesh(f.data)
    for x in b.verts: x.select=x.co.xy.length<17
    b.select_flush_mode(); bmesh.update_edit_mesh(f.data); yield from d.scale(.03,'Z',4); yield from d.edit()
    d.props('MODIFIER'); d.show('Subdivision'); [setattr(p,'use_smooth',True) for p in f.data.polygons]; s=f.modifiers.new('Subdivision','SUBSURF'); s.levels=2; yield 1; d.show('Displace'); t=bpy.data.textures.new('Ridges','CLOUDS'); t.noise_scale=44; t.noise_depth=5; t.noise_basis='ORIGINAL_PERLIN'; m=f.modifiers.new('Displace','DISPLACE'); m.texture=t; m.texture_coords='LOCAL'; m.mid_level=.5; m.strength=0; m.direction='NORMAL'
    X0,Y=1730,float(os.environ.get('DY',330)); yield from d.go(X0,Y,3); d.btn=1
    for k in range(1,11): u=k/10; m.strength=13*u; d.x=X0+110*u; yield 1
    d.btn=0
    # ---- lower hills from copies, then water
    for i,(x,y,sx,sz) in enumerate(((-190,250,.75,.17),(230,270,.8,.19),(60,330,1.1,.13))):
        n=bpy.data.objects.new('Hill',f.data); bpy.data.collections[0].objects.link(n)
        for q in f.modifiers: 
            w=n.modifiers.new(q.name,q.type); 
            if q.type=='SUBSURF': w.levels=2
            else: w.texture=t; w.texture_coords='LOCAL'; w.strength=30; w.mid_level=.5
        n.location=(x,y,-2.); n.scale=(sx,.35,sz); n.rotation_euler=(0,0,i*3.14); silent(n); d.show('Shift D'); X,Y=d.scr(n.location); d.x,d.y=min(max(X,200),1500),Y; yield 1; yield 1
    bpy.context.scene.cursor.location=(0,150,0); yield from d.orbit(Vector((0,-6,7)),-6,7,64,n=8); yield from d.add('Plane',(700,680)); w=bpy.context.object; w.name='Water'; yield from d.scale(420,n=5); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    wm=bpy.data.meshes.new('Water'); n=260; xs=[math.copysign(abs(u)**2.2,u)*420 for u in [i/n*2-1 for i in range(n+1)]]; wm.from_pydata([(x,(j/n)**2.4*560-200,0) for j in range(n+1) for x in xs],[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]); wm.shade_smooth() if hasattr(wm,'shade_smooth') else [setattr(p,'use_smooth',True) for p in wm.polygons]; w.data=wm
    d.show('Displace'); q=w.modifiers.new('Waves','DISPLACE'); wt=bpy.data.textures.new('Waves','CLOUDS'); wt.noise_scale=2.6; wt.noise_depth=3; q.texture=wt; q.texture_coords='LOCAL'; q.strength=0; yield from d.go(X0,330,3); d.btn=1
    for k in range(1,7): q.strength=.34*k/6; d.x=X0+90*k/6; yield 1
    d.btn=0; bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT']+'/land.blend'); yield from d.hold(2)
play(g(),d)
