"""still.py <shot> <t> <w> <spp> [out]   one quick picture"""
import sys,time; import jlib as J, importlib, bpy, numpy as np
s,t,w,spp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); m=importlib.import_module(s); m.build(); getattr(m,'tick',lambda t:0)(t); a=m.camera(t); J.cam(*a); J.setup(w,int(round(w*9/16)),spp,getattr(m,'BOUNCES',4)); t1=time.time(); p=J.B+f'st_{s}.exr'; J.shoot(p); t2=time.time(); print(f'{s} build {t1-t0:.0f}s render {t2-t1:.0f}s')
c,z=J.load(p); import grade; from PIL import Image; Image.fromarray((grade.tone(c,s)*255+.5).clip(0,255).astype(np.uint8)).save(sys.argv[5] if len(sys.argv)>5 else J.B+f'st_{s}.png')
