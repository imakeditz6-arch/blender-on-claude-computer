"""render.py <shot> <step> <w> <spp> [k n]   key pictures of a shot (every <step>th frame), resumes where it stopped"""
import sys,time,os; import jlib as J, importlib, bpy
s,step,w,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); lim=int(sys.argv[5]) if len(sys.argv)>5 else 999; t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); m=importlib.import_module(s); m.build(); J.setup(w,int(round(w*9/16)),spp,getattr(m,'BOUNCES',4)); n=int(round(m.LEN*30)); os.makedirs(J.B+s,exist_ok=True); print(f'built {time.time()-t0:.0f}s',flush=True)
for f in range(0,n+step,step):
    p=J.B+f'{s}/{f:04d}.exr'
    if os.path.exists(p): continue
    t1=time.time(); getattr(m,'tick',lambda t:0)(f/30); J.cam(*m.camera(f/30)); J.shoot(p); print(f'{s} {f}/{n} {time.time()-t1:.0f}s',flush=True); lim-=1
    if lim<=0: break
