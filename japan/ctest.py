"""ctest.py <shot> <frame>: the finishing layer on one test still"""
import sys,time; import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); import comp,grade,numpy as np; from PIL import Image
n,fr=sys.argv[1],int(sys.argv[2]); S=comp.Shot(n,1); S.one=fr; t=time.time(); y=comp.grain(comp.vig(grade.tone(S.finish(fr,1),n)),fr); Image.fromarray((np.clip(y,0,1)*255).astype(np.uint8)).save(f'build/ct_{n}.png'); print(n,f'{time.time()-t:.0f}s')
