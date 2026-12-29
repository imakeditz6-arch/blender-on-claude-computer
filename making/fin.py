import sys; sys.path.insert(0,'/home/user/blender-on-claude-computer/making'); from drive import *
d=H(); d.setup(close=False); IMG=os.environ['IMG']
def mat(n,c,r=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; m.diffuse_color=(*c,1); m.roughness=r; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
def g():
    yield 0; O=bpy.data.objects; v=d.area().spaces.active; v.shading.color_type='MATERIAL'; v.shading.show_shadows=False; d.look(Vector((0,-6,7)),-6,7,64); d.x,d.y=1000,560; yield 1
    d.props('MATERIAL'); red,blk=mat('Red paint',(.62,.05,.015)),mat('Black',(.02,.018,.016)); G=[o for o in O if o.type=='MESH']
    def put(names,m,n=1):
        for nm in names:
            L=[o for o in G if o.name==nm or (nm.endswith('*') and o.name.startswith(nm[:-1]))]
            for o in L: o.data.materials.clear(); o.data.materials.append(m)
            if L:
                for q in bpy.context.selected_objects: q.select_set(False)
                L[0].select_set(True); bpy.context.view_layer.objects.active=L[0]; X,Y=d.scr(L[0].matrix_world@(sum((Vector(c) for c in L[0].bound_box),Vector())/8)); d.x+=(min(max(X,120),1500)-d.x)*.75; d.y+=(min(max(Y,120),950)-d.y)*.75
            for _ in range(n): yield 1
    d.show('Materials'); d.orbit; yield from put(['Post','Post right','Beam','Top beam','Top beam 2','Post.0*','Post right.0*','Tie*'],red); yield from put(['Roof','Cap*','Sign'],blk)
    yield from put(['Rock*'],mat('Mossy stone',(.10,.115,.045),.9)); yield from put(['Cherry tree'],mat('Bark',(.07,.04,.03),.9)); yield from put(['Hill*'],mat('Forest',(.10,.12,.10),.9))
    f=O['Mount Fuji']; rock,snow=mat('Mountain',(.20,.18,.26),.9),mat('Snow',(.93,.93,.97),.7); f.data=f.data.copy() if f.data.users>1 else f.data; bpy.context.view_layer.objects.active=f; bpy.ops.object.modifier_apply(modifier='Subdivision'); f.data.materials.clear(); f.data.materials.append(rock); f.data.materials.append(snow)
    for p in f.data.polygons: a=math.atan2(p.center.y,p.center.x); p.material_index=int(p.center.z>40+9*math.sin(a*17+math.sin(a*5)*2)+7*math.sin(a*41+1)+4*math.sin(a*83)); 
    [q.select_set(False) for q in bpy.context.selected_objects]; f.select_set(True); bpy.context.view_layer.objects.active=f; yield 1; yield 1
    yield from put(['Water'],mat('Water',(.16,.11,.20),.05),2)
    d.show('Sky'); v.shading.background_type='VIEWPORT'
    for k in range(4): u=(k+1)/4; v.shading.background_color=tuple(.05+(c-.05)*u for c in (.62,.33,.40)); yield 1
    # ---- the camera of the film
    u=2.0/5.5; loc=Vector((-5.6+2.9*u,-46.+6.5*u,1.9+.8*u)); tg=Vector((-.6+.7*u,0,6.15+.4*u)); cd=bpy.data.cameras.new('Camera'); cd.lens=29; cd.clip_end=9000; c=O.new('Camera',cd); bpy.data.collections[0].objects.link(c); c.location=loc; c.rotation_euler=(tg-loc).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=c; [q.select_set(False) for q in bpy.context.selected_objects]; c.select_set(True); bpy.context.view_layer.objects.active=c; d.props('DATA')
    d.show('Numpad 0  Camera'); e=c.rotation_euler; q0,q1=d.rv.view_rotation.copy(),e.to_quaternion(); l0=d.rv.view_location+d.rv.view_rotation@Vector((0,0,d.rv.view_distance)); r=d.rv
    for k in range(1,9): u=k/8; u=u*u*(3-2*u); r.view_rotation=q0.slerp(q1,u); r.view_location=l0.lerp(loc,u)-r.view_rotation@Vector((0,0,20)); r.view_distance=20; r.update(); yield 1
    r.view_perspective='CAMERA'; r.view_camera_zoom=float(os.environ.get('CZ',27)); r.view_camera_offset=(0,0); cd.passepartout_alpha=.8; bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT']+'/all.blend'); yield from d.hold(9)
    # ---- F12: the finished picture of the film fills in
    d.show('F12  Render'); a=d.area(); im=bpy.data.images.load(IMG); W,Hh=im.size; full=np.empty(W*Hh*4,np.float32); im.pixels.foreach_get(full); full=full.reshape(Hh,W,4); cur=np.zeros_like(full); cur[...,3]=1; cur[...,:3]=.03; sh=bpy.data.images.new('Render',W,Hh); sh.pixels.foreach_set(cur.ravel()); sh.update(); a.type='IMAGE_EDITOR'; s=a.spaces.active; s.image=sh; yield -1
    R=next(q for q in a.regions if q.type=='WINDOW')
    with bpy.context.temp_override(window=d.win,screen=d.win.screen,area=a,region=R): bpy.ops.image.view_all(fit_view=True)
    yield 1; T=120; L=[(math.hypot((x+.5)*T-W/2,((y+.5)*T-Hh/2)*1.5)+1.2*T*((x*7+y*13)%5)/5,x,y) for x in range(W//T) for y in range(Hh//T)]; L.sort(); n=20
    for k in range(n):
        for _,x,y in L[len(L)*k//n:len(L)*(k+1)//n]: cur[y*T:(y+1)*T,x*T:(x+1)*T]=full[y*T:(y+1)*T,x*T:(x+1)*T]
        sh.pixels.foreach_set(cur.ravel()); sh.update(); yield 1
    yield from d.hold(6)
play(g(),d)
