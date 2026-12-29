"""Toolkit for the Japan film: noise, meshes, materials with haze, sky, camera."""
import bpy, math, os, sys, numpy as np, OpenEXR
from mathutils import Vector, Matrix, Quaternion
from numba import njit, prange
HERE='/home/user/blender-on-claude-computer/japan/'; B=HERE+'build/'
def lin(h): h=h.lstrip('#'); return tuple((lambda x: x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
# ---------------------------------------------------------------- noise
@njit(inline='always')
def h2(i,j,s): n=(i*374761393+j*668265263+s*974634777)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@njit
def gn(x,y,s):
    i=math.floor(x); j=math.floor(y); u=x-i; v=y-j; i=int(i); j=int(j); r=0.; a=u*u*u*(u*(u*6-15)+10); b=v*v*v*(v*(v*6-15)+10)
    for p in (0,1):
        for q in (0,1): t=h2(i+p,j+q,s)*6.2831853; r+=(a if p else 1-a)*(b if q else 1-b)*(math.cos(t)*(u-p)+math.sin(t)*(v-q))
    return r*1.5
@njit
def fbm(x,y,s,o,g=.5):
    r=0.; a=1.; t=0.
    for k in range(o): r+=a*gn(x,y,s+k); t+=a; a*=g; x,y=1.62*x+1.18*y+3.1,-1.18*x+1.62*y+7.7
    return r/t
@njit
def rid(x,y,s,o,g=.52):
    r=0.; a=1.; t=0.; w=1.
    for k in range(o): n=1-abs(gn(x,y,s+k))*1.9; n=max(n,0.); n*=n; r+=a*n*w; t+=a; w=min(max(n*1.6,0.),1.); a*=g; x,y=1.62*x+1.18*y+3.1,-1.18*x+1.62*y+7.7
    return r/t
@njit(inline='always')
def ss(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
@njit(parallel=True)
def fbmv(X,Y,s,o,g=.5):
    r=np.empty(X.size); x=X.ravel(); y=Y.ravel()
    for i in prange(x.size): r[i]=fbm(x[i],y[i],s,o,g)
    return r
@njit(parallel=True)
def ridv(X,Y,s,o,g=.52):
    r=np.empty(X.size); x=X.ravel(); y=Y.ravel()
    for i in prange(x.size): r[i]=rid(x[i],y[i],s,o,g)
    return r
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------------------------------------------------------------- sky
@njit(parallel=True)
def _sky(W,H,sun,zen,mid,hor,glow,core,clit,cdark,cov,seed,pg,pc):
    o=np.zeros((H,W,3),np.float32)
    for j in prange(H):
        el=(.5-(j+.5)/H)*math.pi; dz=math.sin(el); ce=math.cos(el)
        for i in range(W):
            az=(.5-(i+.5)/W)*2*math.pi; dx=math.cos(az)*ce; dy=math.sin(az)*ce; c=dx*sun[0]+dy*sun[1]+dz*sun[2]; z=max(dz,0.)
            a=math.exp(-z*7.5); b=math.exp(-z*2.4); g1=math.exp((c-1)*pg); g2=math.exp((c-1)*pc); lowg=math.exp((c-1)*1.3)
            for k in range(3): o[j,i,k]=(zen[k]*(1-b)+mid[k]*b)*(1-a)+hor[k]*a*(.35+.65*lowg)+glow[k]*g1*(.35+.65*b)+core[k]*g2
            if dz>-.01:
                q=z+.085; x=dx/q; y=dy/q
                # high streaky cirrus
                wx=fbm(x*.35+3,y*.35,seed+71,3); f=fbm(x*.30+1.1*wx,y*1.25+.7*wx,seed+81,8,.58); d1=ss(.02-cov*.12,.42,f)*ss(.0,.06,dz)*.75
                # banks of soft cloud
                wy=fbm(x*.5-7,y*.5+2,seed+77,4); f2=fbm(x*.62+.8*wy,y*.95+.8*wx,seed+91,9,.55); l2=fbm((x+.22*sun[0])*.62+.8*wy,(y+.22*sun[1])*.95+.8*wx,seed+91,6,.55); d2=ss(.10-cov*.30,.34-cov*.1,f2)*ss(-.005,.05,dz); e=min(max(.5+(f2-l2)*2.3,0.),1.)
                nr=.30+.70*math.exp((c-1)*1.6); edge=1-d2
                for k in range(3):
                    v=o[j,i,k]; v+=(clit[k]*nr*1.05-v)*d1*.62; cl=(cdark[k]+(clit[k]-cdark[k])*(.25+.75*e)*(.40+.60*edge*edge+.3*nr))*(.45+.55*nr)+glow[k]*g1*edge*.8; v+=(cl-v)*d2*.88; o[j,i,k]=v
    return o
def sundir(az,el): a,e=math.radians(az),math.radians(el); return np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)])   # az 0 = +Y (into the picture), + = right
def exr(p,a): OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(a).astype(np.float16)}).write(p)
def sky(name,az,el,zen,mid,hor,glow,core,clit,cdark,cov=0.,seed=0,pg=9.,pc=420.,strength=1.,W=4096):
    c=lambda h,m=1.: np.array(lin(h)[:3])*m; f=lambda q: c(*q) if isinstance(q,tuple) else c(q); a=_sky(W,W//2,sundir(az,el),f(zen),f(mid),f(hor),f(glow),f(core),f(clit),f(cdark),cov,seed,pg,pc); p=B+f'sky_{name}.exr'; exr(p,a)
    w=bpy.data.worlds.new('Sky'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(p); t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=strength; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512; return a
# ---------------------------------------------------------------- materials
FOG={}
class N:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('OutputMaterial')
    def n(s,k,**kw):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,b in kw.items(): setattr(x,a,b)
        return x
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif v is not None: sock.default_value=v
    def attr(s,name,out='Fac'): return s.n('Attribute',attribute_name=name).outputs[out]
    def m_(s,op,a,b=0.,c=0.,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp); s.put(x.inputs[0],a); s.put(x.inputs[1],b); s.put(x.inputs[2],c); return x.outputs[0]
    def mul(s,a,b): return s.m_('MULTIPLY',a,b)
    def add(s,a,b): return s.m_('ADD',a,b)
    def sub(s,a,b): return s.m_('SUBTRACT',a,b)
    def rng(s,v,a,b,lo=0.,hi=1.):
        x=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.put(x.inputs[0],v)
        for i,q in zip((1,2,3,4),(a,b,lo,hi)): s.put(x.inputs[i],q)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def fmix(s,f,a,b): x=s.n('Mix',data_type='FLOAT'); s.put(x.inputs[0],f); s.put(x.inputs[2],a); s.put(x.inputs[3],b); return x.outputs[0]
    def pos(s): return s.n('NewGeometry').outputs['Position']
    def obj(s): return s.n('TexCoord').outputs['Object']
    def xyz(s,v): q=s.n('SeparateXYZ'); s.put(q.inputs[0],v); return q.outputs
    def nz(s,v,sc=1.,det=5.,ro=.55,dist=0.,stretch=None):
        if stretch: v=s.vmul(v,stretch)
        x=s.n('TexNoise'); s.put(x.inputs['Vector'],v); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=ro; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
    def vmul(s,v,k): q=s.n('VectorMath',operation='MULTIPLY'); s.put(q.inputs[0],v); q.inputs[1].default_value=k; return q.outputs[0]
    def voro(s,v,sc,feature='F1',out='Distance',rand=1.): x=s.n('TexVoronoi',feature=feature); s.put(x.inputs['Vector'],v); x.inputs['Scale'].default_value=sc; x.inputs['Randomness'].default_value=rand; return x.outputs[out]
    def bump(s,h,dist,strength=1.,normal=None): x=s.n('Bump'); s.put(x.inputs['Height'],h); s.put(x.inputs['Distance'],dist); s.put(x.inputs['Strength'],strength); s.put(x.inputs['Normal'],normal) if normal else None; return x.outputs[0]
    def bsdf(s,**kw):
        b=s.n('BsdfPrincipled')
        for k,v in kw.items(): s.put(b.inputs[k.replace('_',' ')],v)
        return b.outputs[0]
    def addsh(s,a,b): x=s.n('AddShader'); s.put(x.inputs[0],a); s.put(x.inputs[1],b); return x.outputs[0]
    def mixsh(s,f,a,b): x=s.n('MixShader'); s.put(x.inputs[0],f); s.put(x.inputs[1],a); s.put(x.inputs[2],b); return x.outputs[0]
    def done(s,sh,fog=True,avg=None):
        if avg:                                                        # bounced light only needs the plain colour: much faster
            lp=s.n('LightPath'); d=s.n('BsdfDiffuse'); d.inputs[0].default_value=lin(avg); sh=s.mixsh(s.m_('MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray']),d.outputs[0],sh)
        if FOG and fog: sh=s.fog(sh)
        s.t.links.new(sh,s.out.inputs[0]); return s.m
    def fog(s,sh):
        """height haze, right for camera rays and for mirror rays from the water"""
        F=FOG; m=s.m_; ge=s.n('NewGeometry'); lp=s.n('LightPath'); T=lp.outputs['Ray Length']; up=m('MULTIPLY',s.xyz(ge.outputs['Incoming'])[2],-1.); t=m('MAXIMUM',s.add(T,-F['start']),0.); pz=s.xyz(ge.outputs['Position'])[2]
        o=s.sub(pz,s.mul(up,T)); k=m('DIVIDE',up,F['h']); k=m('MULTIPLY',m('SIGN',s.add(k,1e-7)),m('MAXIMUM',m('ABSOLUTE',k),1e-5)); q=m('DIVIDE',s.sub(1.,m('EXPONENT',m('MAXIMUM',m('MULTIPLY',s.mul(k,t),-1.),-40.))),k); q=s.mul(q,m('EXPONENT',m('DIVIDE',m('MAXIMUM',o,0.),-F['h']))); a=s.sub(1.,m('EXPONENT',m('DIVIDE',m('MAXIMUM',q,0.),-F['d']))); a=s.mul(a,F.get('max',1.))
        dt=s.n('VectorMath',operation='DOT_PRODUCT'); s.put(dt.inputs[0],ge.outputs['Incoming']); dt.inputs[1].default_value=tuple(-x for x in F['sun']); gl=m('EXPONENT',s.mul(s.sub(dt.outputs['Value'],1.),F.get('p',4.))); c=s.mix(gl,(*F['col'],1),(*F['glow'],1)); e=s.n('Emission'); s.put(e.inputs[0],c); vis=m('MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray'])
        return s.mixsh(s.mul(a,vis),sh,e.outputs[0])
# ---------------------------------------------------------------- meshes
def mesh(name,V,F,mats,mi=None,smooth=True,attrs={},link=True,coll=None):
    F=[np.asarray(f,np.int32) for f in (F if isinstance(F,list) else [F]) if len(f)]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); L=np.concatenate([f.ravel() for f in F]); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L)
    n=sum(len(f) for f in F); st=np.concatenate([[0],np.cumsum(np.concatenate([np.full(len(f),f.shape[1]) for f in F]))])[:-1].astype(np.int32); me.polygons.add(n); me.polygons.foreach_set('loop_start',st)
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True); me.shade_smooth() if smooth else me.shade_flat()
    for k,a in attrs.items(): a=np.asarray(a,np.float32); at=me.attributes.new(k,'FLOAT_VECTOR' if a.ndim==2 else 'FLOAT','POINT'); at.data.foreach_set('vector' if a.ndim==2 else 'value',a.ravel())
    o=bpy.data.objects.new(name,me)
    if link: (coll or bpy.context.scene.collection).objects.link(o)
    return o
def inst(o,loc,yaw=0.,s=1.,tilt=(0,0)):
    q=bpy.data.objects.new(o.name,o.data); q.location=loc; q.rotation_euler=(tilt[0],tilt[1],math.radians(yaw)); q.scale=(s,)*3 if np.isscalar(s) else s; bpy.context.scene.collection.objects.link(q); return q
_S=np.array([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)],float)
def _tmpl():
    sg=np.repeat(_S,3,0); ax=np.tile(np.arange(3),8); idx=lambda s,k: int(((s[0]+1)//2*4+(s[1]+1)//2*2+(s[2]+1)//2)*3+k); P=sg*1.; P=P*(1-.2*(1-np.eye(3)[ax])); Q=[];T=[]
    def add(f,L): p=P[f]; n=np.cross(p[1]-p[0],p[2]-p[0]); L.append(f if n@p.mean(0)>0 else f[::-1])
    for k in range(3):
        a,b=[i for i in range(3) if i!=k]
        for s in (-1,1): c=[];[c.append((u,v)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]; f=[];[f.append(idx([s if i==k else (u if i==a else v) for i in range(3)],k)) for u,v in c]; add(f,Q)
        for u in (-1,1):
            for v in (-1,1): g=lambda w,kk: idx([w if i==k else (u if i==a else v) for i in range(3)],kk); add([g(-1,a),g(1,a),g(1,b),g(-1,b)],Q)
    for s in _S: add([idx(s,0),idx(s,1),idx(s,2)],T)
    return sg,1-np.eye(3)[ax],np.array(Q),np.array(T)
_sg,_mk,_Q,_T=_tmpl()
class G:
    """collects geometry by material; everything goes through a stack of transforms"""
    def __init__(s): s.d={}; s.M=[np.eye(4)]
    def push(s,loc=(0,0,0),yaw=0.,pitch=0.,roll=0.,sc=1.):
        m=np.array(Matrix.Translation(loc)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(roll),4,'Y')@Matrix.Scale(sc,4)); s.M.append(s.M[-1]@m); return s
    def __enter__(s): return s
    def __exit__(s,*a): s.M.pop()
    def add(s,mat,V,F):
        m=s.M[-1]; V=np.asarray(V,float)@m[:3,:3].T+m[:3,3]; d=s.d.setdefault(mat,[[],[],0,[]]); d[0].append(V); d[3].append(np.full(len(V),(hash((len(d[0]),mat))%9973)/9973.))
        for f in (F if isinstance(F,list) else [F]): f=np.asarray(f); len(f) and d[1].append(f+d[2])
        d[2]+=len(V)
    def box(s,mat,c,sz,b=.01,yaw=0.,pitch=0.,roll=0.):
        h=np.array(sz,float)/2; b=min(b,h.min()*.9); V=_sg*h-_sg*_mk*b
        if yaw or pitch or roll: R=np.array((Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(pitch),3,'X')@Matrix.Rotation(math.radians(roll),3,'Y'))); V=V@R.T
        s.add(mat,V+np.array(c,float),[_Q,_T])
    def lathe(s,mat,prof,n=32,c=(0,0,0),lean=(0,0),rot=0.,cap=True):
        P=np.array(prof,float); a=np.arange(n)*2*np.pi/n+rot; V=np.stack([np.outer(P[:,0],np.cos(a)),np.outer(P[:,0],np.sin(a)),np.repeat(P[:,1:2],n,1)],-1); V[...,0]+=P[:,1:2]*lean[0]; V[...,1]+=P[:,1:2]*lean[1]; k=len(P); i,j=np.meshgrid(np.arange(k-1),np.arange(n),indexing='ij'); i,j=i.ravel(),j.ravel(); F=np.stack([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j],1); V=V.reshape(-1,3); X=[F]
        if cap: V=np.vstack([V,V[:n].mean(0),V[-n:].mean(0)]); q=np.arange(n); X.append(np.stack([(q+1)%n,q,np.full(n,k*n)],1)); X.append(np.stack([(k-1)*n+q,(k-1)*n+(q+1)%n,np.full(n,k*n+1)],1))
        s.add(mat,V+np.array(c,float),X)
    def sweep(s,mat,P,sec,up=(0,0,1),scale=None,cap=True,twist=None,closed=True):
        """sec (k,2): x across, y up; P the centre line"""
        P=np.array(P,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array(up,float); X=np.cross(T,U); X/=np.maximum(np.linalg.norm(X,axis=1),1e-9)[:,None]; Y=np.cross(X,T); S=np.array(sec,float); k=len(S); sc=np.ones(n) if scale is None else np.asarray(scale); S=S[None]*sc[:,None,None]
        if twist is not None: c,q=np.cos(twist)[:,None],np.sin(twist)[:,None]; S=np.stack([S[...,0]*c-S[...,1]*q,S[...,0]*q+S[...,1]*c],-1)
        V=(P[:,None]+S[...,:1]*X[:,None]+S[...,1:]*Y[:,None]).reshape(-1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(k if closed else k-1),indexing='ij'); i,j=i.ravel(),j.ravel(); F=[np.stack([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j],1)]
        if cap and closed: V=np.vstack([V,V[:k].mean(0),V[-k:].mean(0)]); q=np.arange(k); F.append(np.stack([(q+1)%k,q,np.full(k,n*k)],1)); F.append(np.stack([(n-1)*k+q,(n-1)*k+(q+1)%k,np.full(k,n*k+1)],1))
        s.add(mat,V,F)
    def flush(s,name,mats,smooth=35.,link=True):
        O=[]
        for m,(V,F,_,r) in s.d.items():
            byn={}
            for f in F: byn.setdefault(f.shape[1],[]).append(f)
            o=mesh(f'{name}_{m}',np.concatenate(V),[np.concatenate(q) for q in byn.values()],mats[m],attrs={'rnd':np.concatenate(r)},link=link)
            if m in('flame','window'): o.visible_shadow=False; o.visible_diffuse=False
            if smooth: o.data.set_sharp_from_angle(angle=math.radians(smooth))
            O.append(o)
        s.d={}; return O
def circ(r,n=12): a=np.arange(n)*2*np.pi/n; return np.stack([r*np.cos(a),r*np.sin(a)],1)
def text(mat,s,loc,size,yaw=0.,vertical=True,depth=.004,pitch=90.):
    f=bpy.data.fonts.get('YujiSyuku-Regular') or bpy.data.fonts.load(HERE+'fonts/YujiSyuku-Regular.ttf'); c=bpy.data.curves.new('t','FONT'); c.font=f; c.body='\n'.join(s) if vertical else s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.82; c.extrude=depth; c.resolution_u=3; o=bpy.data.objects.new('txt',c); c.materials.append(mat); o.location=loc; o.rotation_euler=(math.radians(pitch),0,math.radians(yaw)); bpy.context.scene.collection.objects.link(o); return o
# ---------------------------------------------------------------- light, camera, render
def light(kind,loc,target,energy,color,size=1.):
    l=bpy.data.lights.new('L',kind); l.energy=energy; l.color=color
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('L',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sun(az,el,energy,color,size=.01): d=sundir(az,el); return light('SUN',tuple(d*50),(0,0,0),energy,color,size)
def cam(loc,target,lens,roll=0.):
    sc=bpy.context.scene; o=sc.camera
    if o is None: o=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(o); sc.camera=o
    o.location=loc; o.rotation_euler=((Vector(target)-Vector(loc)).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll))).to_euler(); o.data.lens=lens; o.data.sensor_width=36; o.data.clip_start=.03; o.data.clip_end=20000; return o
def setup(w,h,spp,bounces=4,threads=0,trans=6):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.035; c.adaptive_min_samples=max(6,spp//4); c.use_denoising=True; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.max_bounces=bounces; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.use_fast_gi=True; c.ao_bounces_render=1; bpy.context.scene.world.light_settings.distance=4.; c.transparent_max_bounces=trans; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3.; c.use_light_tree=True
    r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.use_persistent_data=True; s.view_layers[0].use_pass_z=True
    if threads: r.threads_mode='FIXED'; r.threads=threads
    i=r.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32' if False else '16'; i.exr_codec='ZIP'
def shoot(path):
    s=bpy.context.scene; bpy.context.view_layer.update(); t=path+'.part.exr'; s.render.filepath=t; bpy.ops.render.render(write_still=True); c=s.camera; np.savez(path.replace('.exr','_cam.npz'),M=np.array(c.matrix_world),lens=c.data.lens); os.replace(t,path)
def load(path):
    c=None; z=None
    for k,v in [(k,v) for q in OpenEXR.File(path).parts for k,v in q.channels.items()]:
        a=np.asarray(v.pixels,np.float32)
        if 'Combined' in k and c is None: c=a[...,:3] if a.ndim==3 else a
        if ('Depth' in k or k.endswith('.Z') or k.endswith('.V')) and z is None: z=a if a.ndim==2 else a[...,0]
    return c,z
