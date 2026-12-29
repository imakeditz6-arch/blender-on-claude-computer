import sys; sys.path.insert(0,'/home/user/blender-on-claude-computer/making'); from drive import *
import bmesh,random
d=H(); d.setup(close=len(bpy.data.objects)<4); B=Vector((-13.9,-26,.6)); rnd=random.Random(5)
def skel():
    """points of the tree: (parent, position, thickness)"""
    N=[(-1,Vector((0,0,0)),.46)]
    def go(p,dr,L,r,n,lv):
        for i in range(n):
            q=N[p][1]; dr=(dr+Vector([rnd.gauss(0,1) for _ in range(3)])*(.10+.05*lv)+Vector((0,0,(.06,.02,-.02,-.05)[lv]))).normalized(); r*=(.86,.84,.8,.74)[lv]; N.append((p,q+dr*L/n,r)); p=len(N)-1
            if lv and lv<3 and i>=0:
                for s in (1,-1) if i==n-1 or lv==1 else (rnd.choice((1,-1)),):
                    a=dr.cross(Vector((0,0,1))).normalized()*s+Vector((0,0,rnd.uniform(-.1,.6))); go(p,(dr*.75+a*rnd.uniform(.5,.9)).normalized(),L*rnd.uniform(.5,.68),r*.66,3 if lv<2 else 2,lv+1)
        return p
    t=go(0,Vector((.30,-.08,1)),2.1,.46,3,0); r=N[t][2]; K=[]
    for a,e,L in ((-20,.42,3.9),(150,.62,3.0),(70,.80,3.1),(-110,.55,3.2),(20,1.5,2.8)): a=math.radians(a); K.append((t,Vector((math.cos(a),math.sin(a),e)).normalized(),L,r*.72))
    for q in K: go(q[0],q[1],q[2],q[3],4,1)
    return N
N=skel(); print('points',len(N))
def flowers():
    P=[]; ch={p for p,_,_ in N}
    for i,(p,q,r) in enumerate(N):
        if p<0 or r>.115: continue
        a=N[p][1]; k=36 if i in ch else 64
        for _ in range(k): P.append(a.lerp(q,rnd.random())+Vector([rnd.gauss(0,1) for _ in range(3)])*.27)
    return P
def blossom_nodes(fl):
    g=bpy.data.node_groups.new('Blossoms','GeometryNodeTree'); I=g.interface; I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); s=I.new_socket('Amount',in_out='INPUT',socket_type='NodeSocketFloat'); s.min_value=0; s.max_value=1; s.subtype='FACTOR'; z=I.new_socket('Size',in_out='INPUT',socket_type='NodeSocketFloat'); z.min_value=0; z.max_value=.3; I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    n=lambda t: g.nodes.new(t); i,o=n('NodeGroupInput'),n('NodeGroupOutput'); rv=n('FunctionNodeRandomValue'); rv.data_type='FLOAT'; c=n('FunctionNodeCompare'); c.operation='LESS_THAN'; mp=n('GeometryNodeMeshToPoints'); ip=n('GeometryNodeInstanceOnPoints'); ob=n('GeometryNodeObjectInfo'); ob.inputs['Object'].default_value=fl; ob.inputs['As Instance'].default_value=False; rr=n('FunctionNodeRandomValue'); rr.data_type='FLOAT_VECTOR'; rr.inputs[0].default_value=(-.85,-.85,0); rr.inputs[1].default_value=(.85,.85,6.28); L=g.links.new
    L(i.outputs[0],mp.inputs['Mesh']); L(rv.outputs[1],c.inputs[0]); L(i.outputs['Amount'],c.inputs[1]); L(c.outputs[0],mp.inputs['Selection']); L(mp.outputs[0],ip.inputs['Points']); L(ob.outputs['Geometry'],ip.inputs['Instance']); L(rr.outputs[0],ip.inputs['Rotation']); L(i.outputs['Size'],ip.inputs['Scale']); L(ip.outputs[0],o.inputs[0]); return g,s.identifier,z.identifier
def g():
    yield 0; v=d.area().spaces.active; v.shading.color_type='MATERIAL'; v.shading.show_shadows=False; [o.select_set(False) for o in bpy.data.objects]; bpy.context.scene.cursor.location=B; bpy.context.scene.tool_settings.use_proportional_edit=False
    d.look((-6,-10,6),-16,8,34); d.x,d.y=1000,620; yield 1; C=B+Vector((.6,0,3.2)); yield from d.orbit(C-Vector((0,0,1.5)),12,9,11,n=7)
    yield from d.add('Plane',(700,660)); o=bpy.context.object; o.name='Cherry tree'; yield from d.edit(); d.show('M  Merge'); bpy.ops.mesh.merge(type='CENTER'); yield 1
    d.props('MODIFIER'); m=o.modifiers.new('Skin','SKIN'); m.use_smooth_shade=True; m.branch_smoothing=.6; s2=o.modifiers.new('Subdivision','SUBSURF'); s2.levels=1; yield 1
    def radii(k):
        b=bmesh.from_edit_mesh(o.data); L=b.verts.layers.skin.verify(); b.verts.ensure_lookup_table()
        for i in range(min(k,len(b.verts))): b.verts[i][L].radius=(N[i][2],)*2
        b.verts[0][L].use_root=True; bmesh.update_edit_mesh(o.data)
    b=bmesh.from_edit_mesh(o.data); print('verts after merge',len(b.verts)); radii(1); b.verts.ensure_lookup_table(); b.verts[0].select=True; b.select_flush_mode(); d.tap('ONE'); yield 0
    # ---- first points pulled out one by one with E
    for i in range(1,8):
        p,q,r=N[i]; b=bmesh.from_edit_mesh(o.data); b.verts.ensure_lookup_table()
        if not b.verts[p].select or i==1: 
            for x in b.verts: x.select=x.index==p
            b.select_history.clear(); b.select_flush_mode()
            if i==1: yield from d.go(*d.scr(B+N[p][1]),3)
        a=Vector(d.scr(B+b.verts[p].co)); c=Vector(d.scr(B+q)); d.tap('E','E'); yield 0; yield from d.go(d.x+(c-a).x,d.y+(c-a).y,4); yield from d.click(n=0); yield 0
        b=bmesh.from_edit_mesh(o.data); b.verts.ensure_lookup_table(); b.verts[-1].co=q; radii(i+1); yield 1
    # ---- the rest at time-lapse speed
    i=8; fr=0
    while i<len(N):
        k=min(1+fr//3,14); b=bmesh.from_edit_mesh(o.data); L=b.verts.layers.skin.verify(); b.verts.ensure_lookup_table()
        for x in b.verts: x.select=False
        for j in range(i,min(i+k,len(N))): w=b.verts.new(N[j][1]); w[L].radius=(max(N[j][2],.012),)*2; b.verts.ensure_lookup_table(); b.edges.new((b.verts[N[j][0]],w)); w.select=True
        b.select_flush_mode(); bmesh.update_edit_mesh(o.data); i+=k; fr+=1; x,y=d.scr(B+N[min(i,len(N))-1][1]); d.x+=(x-d.x)*.5; d.y+=(y-d.y)*.5
        if fr%4==0: d.show('E')
        d.look(B+Vector((.6,0,1.7+min(fr,30)*.075)),12+fr*.9,9,11+min(fr,36)*.12); yield 1
    yield from d.edit(1)
    # ---- blossoms, with the amount slider
    fl=bpy.data.meshes.new('Blossom'); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=.62); [setattr(x,'co',Vector((x.co.x*1.25,x.co.y*1.25,x.co.z*.8))*(1.18 if i%2 else .86)) for i,x in enumerate(b.verts)]; b.to_mesh(fl); b.free()
    mt=bpy.data.materials.new('Blossom'); mt.diffuse_color=(1,.40,.62,1); mt.roughness=1; mt.specular_intensity=0; fl.materials.append(mt); fo=bpy.data.objects.new('Flower',fl); bpy.context.scene.collection.objects.link(fo); fo.hide_viewport=True
    P=flowers(); me=bpy.data.meshes.new('Blossoms'); me.from_pydata([tuple(p) for p in P],[],[]); bo=bpy.data.objects.new('Blossoms',me); bpy.data.collections[0].objects.link(bo); bo.location=B; G_,a,z=blossom_nodes(fo); md=bo.modifiers.new('Blossoms','NODES'); md.node_group=G_; md[a]=0.; md[z]=.105; bpy.context.view_layer.objects.active=bo; o.select_set(False); print('flowers',len(P)); d.show('Blossoms')
    yield 1; X0,X1,Y=float(os.environ.get('SX0',1770)),float(os.environ.get('SX1',1865)),float(os.environ.get('SY',560)); yield from d.go(X0,Y,5); d.btn=1; vw=d.vw
    for k in range(1,17): u=k/16; e=u*u*(3-2*u); md[a]=e; md.show_viewport=False; md.show_viewport=True; d.x=X0+(X1-X0)*e; yield 1
    d.btn=0; bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT']+'/tree.blend'); yield from d.orbit(None,d.vw[1]+16,8,d.vw[3]*1.02,n=8)
play(g(),d)
