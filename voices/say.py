"""The three voices of the short scene, one file per line (Kokoro voices)  -> build/"""
import numpy as np,soundfile as sf; from kokoro_onnx import Kokoro
k=Kokoro('/home/user/voice/kokoro.onnx','/home/user/voice/voices.bin')
L=[('g',.90,"It was a quiet morning at school... until his best friend, found out about me."),('b',.98,"Wait... wait, wait, wait! Who, is, that?!"),('f',.92,"Oh. Um... she's my girlfriend."),('b',.92,"Your... what?!"),('b',1.0,"Since when?!"),('g',.90,"Since Tuesday."),('b',1.0,"Tuesday?! Bro, you told me you were sick on Tuesday!"),('f',.92,"Yeah... I was lovesick."),('b',.98,"Bro! I made you soup!"),('g',.90,"It was really good soup."),('b',.95,"You ate my soup?!")]
for i,(w,s,t) in enumerate(L):
    a,sr=k.create(t,voice={'g':'af_heart','b':'am_fenrir','f':'am_michael'}[w],speed=s,lang='en-us'); m=np.where(np.abs(a)>.012)[0]; sf.write(f'build/l{i:02d}_{w}.wav',a[max(m[0]-600,0):m[-1]+2400],sr)
