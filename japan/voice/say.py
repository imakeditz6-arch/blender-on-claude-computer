import numpy as np,soundfile as sf; from kokoro_onnx import Kokoro
k=Kokoro('/home/user/voice/kokoro.onnx','/home/user/voice/voices.bin')
L=["In Japan, this gate marks the line... between our world, and the world of the spirits.","Walk beneath a thousand red gates. Every single one, was somebody's wish.","And when the sun goes down... follow the lanterns.","Then just stop... and breathe."]
for v,sp in (('af_heart',.93),('am_michael',.96)):
    for i,t in enumerate(L):
        a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); m=np.where(np.abs(a)>.012)[0]; a=a[max(m[0]-700,0):m[-1]+2600]; sf.write(f'/home/user/voice/n_{v}_{i}.wav',a,sr); e=np.abs(a); q=int(.05*sr); r=np.array([e[j:j+q].mean() for j in range(0,len(e)-q,q)]); print(v,i,'%.2fs'%(len(a)/sr),'pauses',''.join('_' if x<.008 else '#' for x in r))
