"""more modeling moves shared by the other three scenes"""
from drive import *; import bmesh,random
AS=os.environ.get('ASSETS',''); JF=os.path.dirname(os.path.abspath(__file__))+'/../japan/'
class K(H):
    rnd=random.Random(4)
    def begin(s,ui=1.15):
        s.setup(ui); v=s.area().spaces.active; v.shading.color_type='MATERIAL'; v.shading.show_shadows=False; H.used=False
    def clear(s): s.tap('A','A'); yield 0; yield 1; s.tap('DEL','Delete'); yield 0; yield 1
    def mat(s,n,c,r=.6):
        m=bpy.data.materials.get(n)
        if not m: m=bpy.data.materials.new(n); m.use_nodes=True; m.diffuse_color=(*c,1); m.roughness=r; m.specular_intensity=.2; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
        return m
    def one(s,o):
        for q in bpy.context.selected_objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active=o
    def apply(s): bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    def smooth(s,o): [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.use_auto_smooth=True; o.data.auto_smooth_angle=.6; s.show('Shade Smooth')
    def box(s,name,loc,sc,at=(760,650),n=4):
        """a cube, moved and scaled into a part"""
        yield from s.add('Cube',at); o=bpy.context.object; o.name=name
        for a,v in zip('XYZ',loc):
            if abs(v)>1e-6: yield from s.move(v,a,n)
        for a,v in zip('XYZ',sc):
            if abs(v-1)>1e-6: yield from s.scale(v,a,n)
        s.apply(); return o
    def profile(s,L,n=2):
        """from the selected top face: (radius, height) steps, each one extrude and one scale"""
        r,z=L[0]
        for r1,z1 in L[1:]:
            if z1-z>1e-4: yield from s.ext(z1-z,n)
            if abs(r1/r-1)>.02: yield from s.scale(r1/r,n=n)
            r,z=r1,z1
    def paint(s,L,n=1):
        s.show('Materials'); s.props('MATERIAL')
        for o,m in L: o.data.materials.clear(); o.data.materials.append(m); s.one(o); x,y=s.scr(o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8)); s.x+=(min(max(x,120),1500)-s.x)*.7; s.y+=(min(max(y,120),950)-s.y)*.7; yield from s.hold(n)
    def join(s,L,name):
        for q in bpy.context.selected_objects: q.select_set(False)
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active=L[0]; s.show('Ctrl J  Join'); bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; o.name=name; yield 1; yield 1; return o
    def drag(s,y,fn,n=14,x0=1758,x1=1850):
        """hold a slider and pull it to the right"""
        yield from s.go(x0,1080-y,4); s.btn=1
        for k in range(1,n+1): u=k/n; fn(u*u*(3-2*u)); s.x=x0+(x1-x0)*u; yield 1
        s.btn=0; yield 1; yield from s.go(1120,540,4)
    def link(s,name,me,loc=(0,0,0),rot=0,sc=1): o=bpy.data.objects.new(name,me); bpy.data.collections[0].objects.link(o); o.location=loc; o.rotation_euler=(0,0,rot); o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; return o
    def asset(s,n):
        q=bpy.data.objects.get('A_'+n)
        if not q:
            with bpy.data.libraries.load(AS) as (f,t): t.objects=['A_'+n]
            q=t.objects[0]
        return q.data
    def burst(s,L,per=1,label='Shift D'):
        """many quick copies: L = (name, mesh, place, turn, size)"""
        s.show(label)
        for i,(n,me,loc,rot,sc) in enumerate(L):
            o=s.link(n,me,loc,rot,sc)
            if i%per==per-1 or i==len(L)-1: s.one(o); x,y=s.scr(loc); s.x+=(min(max(x,120),1500)-s.x)*.6; s.y+=(min(max(y,120),950)-s.y)*.6; yield 1
    def scatter(s,name,P,me,size,ymod=558,flat=False,n=14):
        """many points, one small model, one amount slider"""
        fo=bpy.data.objects.new(name+' model',me); bpy.context.scene.collection.objects.link(fo); fo.hide_viewport=True; g=bpy.data.node_groups.new(name,'GeometryNodeTree'); I=g.interface; I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); a=I.new_socket('Amount',in_out='INPUT',socket_type='NodeSocketFloat'); z=I.new_socket('Size',in_out='INPUT',socket_type='NodeSocketFloat'); I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=g.nodes.new; i,o=N('NodeGroupInput'),N('NodeGroupOutput'); rv,c,mp,ip,ob,rr=N('FunctionNodeRandomValue'),N('FunctionNodeCompare'),N('GeometryNodeMeshToPoints'),N('GeometryNodeInstanceOnPoints'),N('GeometryNodeObjectInfo'),N('FunctionNodeRandomValue')
        c.operation='LESS_THAN'; ob.inputs['Object'].default_value=fo; rr.data_type='FLOAT_VECTOR'; t=.15 if flat else .85; rr.inputs[0].default_value=(-t,-t,0); rr.inputs[1].default_value=(t,t,6.28); L=g.links.new
        L(i.outputs[0],mp.inputs['Mesh']); L(rv.outputs[1],c.inputs[0]); L(i.outputs['Amount'],c.inputs[1]); L(c.outputs[0],mp.inputs['Selection']); L(mp.outputs[0],ip.inputs['Points']); L(ob.outputs['Geometry'],ip.inputs['Instance']); L(rr.outputs[0],ip.inputs['Rotation']); L(i.outputs['Size'],ip.inputs['Scale']); L(ip.outputs[0],o.inputs[0])
        me2=bpy.data.meshes.new(name); me2.from_pydata([tuple(p) for p in P],[],[]); bo=s.link(name,me2); md=bo.modifiers.new(name,'NODES'); md.node_group=g; md[a.identifier]=0.; md[z.identifier]=size; s.one(bo); s.props('MODIFIER'); s.show(name)
        def f(u): md[a.identifier]=u; md.show_viewport=False; md.show_viewport=True
        yield from s.drag(ymod,f,n); return bo
    def sky(s,c,n=3):
        s.show('Sky'); v=s.area().spaces.active.shading; v.background_type='VIEWPORT'
        for k in range(n): u=(k+1)/n; v.background_color=tuple(.05+(q-.05)*u for q in c); yield 1
    def finish(s,loc,tg,lens,img,zoom=27,hold=8,n=16):
        """camera view, then the finished picture of the film fills in"""
        loc,tg=Vector(loc),Vector(tg); cd=bpy.data.cameras.new('Camera'); cd.lens=lens; cd.clip_end=9000; c=s.link('Camera',cd,loc); c.rotation_euler=(tg-loc).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=c; s.one(c); s.props('DATA'); s.show('Numpad 0  Camera'); r=s.rv; q0,q1=r.view_rotation.copy(),c.rotation_euler.to_quaternion(); l0=r.view_location+r.view_rotation@Vector((0,0,r.view_distance))
        for k in range(1,9): u=k/8; u=u*u*(3-2*u); r.view_rotation=q0.slerp(q1,u); r.view_location=l0.lerp(loc,u)-r.view_rotation@Vector((0,0,2)); r.view_distance=2; r.update(); yield 1
        r.view_perspective='CAMERA'; r.view_camera_zoom=zoom; r.view_camera_offset=(0,0); cd.passepartout_alpha=.8; yield from s.hold(hold)
        s.show('F12  Render'); a=s.area(); im=bpy.data.images.load(img); W,Hh=im.size; full=np.empty(W*Hh*4,np.float32); im.pixels.foreach_get(full); full=full.reshape(Hh,W,4); cur=np.zeros_like(full); cur[...,3]=1; cur[...,:3]=.03; sh=bpy.data.images.new('Render',W,Hh); sh.pixels.foreach_set(cur.ravel()); sh.update(); a.type='IMAGE_EDITOR'; a.spaces.active.image=sh; yield -1
        R=next(q for q in a.regions if q.type=='WINDOW')
        with bpy.context.temp_override(window=s.win,screen=s.win.screen,area=a,region=R): bpy.ops.image.view_all(fit_view=True)
        yield 1; T=W//16; L=[(math.hypot((x+.5)*T-W/2,((y+.5)*T-Hh/2)*1.5)+1.2*T*((x*7+y*13)%5)/5,x,y) for x in range(16) for y in range(9)]; L.sort()
        for k in range(n):
            for _,x,y in L[len(L)*k//n:len(L)*(k+1)//n]: cur[y*T:(y+1)*T,x*T:(x+1)*T]=full[y*T:(y+1)*T,x*T:(x+1)*T]
            sh.pixels.foreach_set(cur.ravel()); sh.update(); yield 1
        yield from s.hold(4)
        yield 0; json.dump(dict(log=s.log,snd=s.snd),open(OUT+'/log.json','w')); print('saved',s.f,flush=True)      # before Blender closes
