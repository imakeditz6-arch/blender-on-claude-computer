"""film.py [out.mp4]: joins the four scenes (short soft dissolves), adds the sound"""
import cv2,numpy as np,subprocess,sys,os
O=[('lake',165),('tunnel',150),('path',135),('pagoda',150)]; X=4; out=sys.argv[1] if len(sys.argv)>1 else 'japan_film.mp4'; C={}
def im(s,f):
    k=(s,f)
    if k not in C:
        if len(C)>12: C.pop(next(iter(C)))
        a=cv2.imread(f'build/out_{s}/{f:04d}.png'); assert a is not None,k
        if a.shape[1]!=1920: a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a.astype(np.float32)*1.35-cv2.GaussianBlur(a,(0,0),1.1).astype(np.float32)*.35,0,255)
        C[k]=a.astype(np.float32)
    return C[k]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-i','build/mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-tune','film','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t','20','-movflags','+faststart',out],stdin=subprocess.PIPE)
st=np.cumsum([0]+[n for _,n in O]); r=np.random.default_rng(3)
for f in range(600):
    i=int(np.searchsorted(st,f,'right')-1); s,n=O[i]; a=im(s,f-st[i])
    for j in (i-1,i):                                                   # the two joins next to this frame
        if 0<=j<3:
            d=f-st[j+1]+.5
            if abs(d)<X: w=.5+.5*np.sin(d/X*np.pi/2); A=im(O[j][0],min(f-st[j],O[j][1]-1)); B=im(O[j+1][0],max(f-st[j+1],0)); a=(((A/255)**2.2*(1-w)+(B/255)**2.2*w)**(1/2.2))*255
    g=min(1.,(f+1)/18)*min(1.,(600-f)/26); a=a*(g*g*(3-2*g)); p.stdin.write(np.clip(a+r.random((1080,1920,1),dtype=np.float32),0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('wrote',out,os.path.getsize(out)//1024,'KB')
