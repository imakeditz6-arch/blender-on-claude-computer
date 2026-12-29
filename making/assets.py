"""assets.py <gate.blend> <tree.blend> <land.blend> <out.blend>: light copies of the tree, gate and mountain, to reuse in the other scenes"""
import bpy,sys,math; A=sys.argv[sys.argv.index('--')+1:]
def mat(n,c): m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.roughness=.8; m.specular_intensity=.1; return m
bpy.ops.wm.open_mainfile(filepath=A[1]); D=bpy.data
g=D.objects['Blossoms']; m=g.modifiers[0]; ids=[i.identifier for i in m.node_group.interface.items_tree if i.in_out=='INPUT' and i.socket_type=='NodeSocketFloat']; m[ids[0]]=.30; m[ids[1]]=.185; t=D.objects['Cherry tree']; t.modifiers['Subdivision'].show_viewport=False; D.objects['Flower'].hide_viewport=False
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); a=D.meshes.new_from_object(t.evaluated_get(dg)); g.data.update(); m.show_viewport=False; m.show_viewport=True; dg=bpy.context.evaluated_depsgraph_get()
import bmesh; b=bmesh.new(); fl=D.objects['Flower'].data; import random; r=random.Random(2); from mathutils import Matrix,Euler
P=[v.co.copy() for v in g.data.vertices]; r.shuffle(P); V=[];F=[]
fv=[v.co.copy() for v in fl.vertices]; ff=[tuple(p.vertices) for p in fl.polygons]
for p in P[:5200]:
    q=Euler([r.uniform(0,6.28) for _ in range(3)]).to_matrix()*.19; k=len(V); V+=[p+q@v for v in fv]; F+=[tuple(k+i for i in f) for f in ff]
fm=D.meshes.new('Bl'); fm.from_pydata(V,[],F); b.from_mesh(a); [setattr(f,'material_index',0) for f in b.faces]; n0=len(b.faces); b.from_mesh(fm); b.faces.ensure_lookup_table(); [setattr(b.faces[i],'material_index',1) for i in range(n0,len(b.faces))]; tm=D.meshes.new('Tree'); b.to_mesh(tm); b.free(); tm.materials.append(mat('Bark',(.07,.04,.03))); tm.materials.append(mat('Blossom',(1,.40,.62)))
G=[o for o in D.objects if o.type=='MESH' and o.name.split('.')[0] in ('Beam','Post','Post right','Roof','Sign','Top beam','Top beam 2')and not (o.name.startswith('Post') and '.' in o.name)]; b=bmesh.new()
for o in G: x=o.data.copy(); x.transform(o.matrix_world); n0=len(b.faces); b.from_mesh(x); b.faces.ensure_lookup_table(); [setattr(b.faces[i],'material_index',int(o.name in ('Roof','Sign'))) for i in range(n0,len(b.faces))]
gm=D.meshes.new('Torii'); b.to_mesh(gm); b.free(); gm.materials.append(mat('Red paint',(.62,.05,.015))); gm.materials.append(mat('Black',(.02,.018,.016)))
with D.libraries.load(A[2]) as (f,to): to.objects=['Mount Fuji']
f=to.objects[0]; f.modifiers['Subdivision'].levels=1; bpy.context.scene.collection.objects.link(f); f.matrix_world.identity(); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); mm=D.meshes.new_from_object(f.evaluated_get(dg)); mm.materials.clear(); mm.materials.append(mat('Mountain',(.20,.18,.26))); mm.materials.append(mat('Snow',(.93,.93,.97)))
for p in mm.polygons: c=math.atan2(p.center.y,p.center.x); p.material_index=int(p.center.z>40+9*math.sin(c*17+math.sin(c*5)*2)+7*math.sin(c*41+1)+4*math.sin(c*83))
O=[]
for n,x in (('Tree',tm),('Torii',gm),('Fuji',mm)): o=D.objects.new('A_'+n,x); O.append(o)
D.libraries.write(A[3],set(O),fake_user=True); print('ASSETS',[(o.name,len(o.data.polygons)) for o in O])
