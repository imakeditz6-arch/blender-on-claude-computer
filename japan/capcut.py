"""capcut.py clip <n> | sound : separate clips, voice lines, music and nature sounds, to edit the film in another app  -> capcut/"""
import sys,subprocess,os; os.makedirs('capcut',exist_ok=True)
if sys.argv[1]=='clip':
    import cv2,numpy as np
    i=int(sys.argv[2]); d,n,name=[('lake',165,'1_lake_gate'),('tunnel',150,'2_gate_tunnel'),('path',135,'3_lantern_path'),('pagoda',150,'4_pagoda')][i]; r=np.random.default_rng(i)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-tune','film','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an','-movflags','+faststart',f'capcut/{name}.mp4'],stdin=subprocess.PIPE)
    for f in range(n):
        a=cv2.imread(f'build/out_{d}/{f:04d}.png').astype(np.float32)
        if a.shape[1]!=1920: a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_LANCZOS4); a=a*1.35-cv2.GaussianBlur(a,(0,0),1.1)*.35      # same sharpening as film.py
        p.stdin.write(np.clip(a+r.random((1080,1920,1),dtype=np.float32),0,255).astype(np.uint8).tobytes())
    p.stdin.close(); sys.exit(p.wait())
s=open('sound.py').read(); exec(s[:s.index('y=(mu*duck')])
def save(name,x):
    x=np.stack([hp(x[:,k],28) for k in (0,1)],1)*.76; pk=np.abs(x).max(); wavfile.write('build/stem.wav',SR,(x*32767).clip(-32767,32767).astype(np.int16)); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','build/stem.wav','-c:a','libmp3lame','-b:a','320k',f'capcut/{name}.mp3'],check=True); print(name,'%.2fs'%(len(x)/SR),'peak %.2f'%pk)
for i,a in enumerate(AT):
    b=int(a*SR); e=min([int(q*SR) for q in AT[i+1:]]+[b+int(5.2*SR)]); on=np.where(np.abs(v[b:e]).max(1)>.004)[0]; x=v[b:min(e,b+on[-1]+int(.25*SR))].copy(); k=int(.2*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; save(f'voice_{i+1}',x)
f=np.clip(t/.05,0,1)*np.clip((DUR-t)/1.3,0,1)**1.2; save('music',mu[:n]*.95*f[:,None]); save('nature_and_effects',((am*1.15+ef)[:n])*f[:,None])
