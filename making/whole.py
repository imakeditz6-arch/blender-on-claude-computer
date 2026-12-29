"""whole.py <recordings> <out folder> <job> <jobs>: pictures of the tunnel, path, pagoda and editing parts for the full making-of (the lake part is reused from cut.py)"""
import sys,json,os,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
S,OUT,JOB,JOBS=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); HERE=os.path.dirname(os.path.abspath(__file__)); JB=HERE+'/../japan/build/'
src=open(HERE+'/cut.py').read(); a=src.index("NAME={"); b=src.index("E=[]; last=None"); exec(src[a:b].replace("'Sky')","'Sky','Text','Plants','Petals','Town lights','Array','Curve','Solidify','Video Editing','Cross','Soft edit')")); a=src.index("FB=ImageFont"); b=src.index("def screen("); exec(src[a:b])
NAME.update({'R':'Rotate','Alt S':'Shrink','Shift D':'Duplicate'}); SL=json.load(open(HERE+'/sliders.json')); FIRST=540
#        recording, pictures for the work, finished shot, first frame, pictures for the shot, slower start
PARTS=[('tun',240,'out_tunnel/%04d.png',36,60,1.08),('pth',240,'out_path/%04d.png',45,60,1.05),('pag',300,'out_pagoda/%04d.png',42,60,1.05),('vse',164,None,0,16,1.0)]
def load(k):
    L=json.load(open(f'{S}/{k}/log.json')); q=L['log']; runs=[]
    for i,p in enumerate(q):
        if p[2]==1 and p[0]>1650 and k!='vse':
            if runs and i==runs[-1][1]+1: runs[-1][1]=i
            else: runs.append([i,i])
    for (a,b),y in zip([z for z in runs if z[1]-z[0]>3],SL.get(k,[])):
        dy=y-q[a][1]
        for i in range(max(a-4,0),min(b+5,len(q))): w=1 if a<=i<=b else 1-((a-i) if i<a else (i-b))/5; q[i][1]+=dy*w if q[i][0]>1500 or a<=i<=b else 0
    return L
def plan(k,m,e):
    L=load(k); n=len(L['log']); f12=next((i for i,q in enumerate(L['log']) if q[3].startswith('F12')),None); step=1 if os.path.exists(f'{S}/{k}/0001.npy') else 2
    sp=lambda a,b,m,e=1.:[min(b-1,int(a+(b-a)*(i/m)**e)) for i in range(m)]
    T=sp(0,n,m,e) if f12 is None else sp(0,f12,m-24,e)+sp(f12,n,24); T=[t-t%step for t in T]; E=[]; C_=[]
    for i,r in enumerate(T):
        a=T[i-1]+1 if i else 0
        for f,t in L['snd']:
            if a<=f<=r:
                if t=='click': C_.append(i)
                elif L['log'][f][3]:
                    s=L['log'][f][3]
                    if E and E[-1][1]==s and i-E[-1][2]<20: E[-1][2]=i; E[-1][3]+=1
                    else: E.append([i,s,i,1])
    return L,T,E,sorted(set(C_))
def screen(k,L,T,E,i,keys=True):
    r=T[i]; I=np.load(f'{S}/{k}/{r:04d}.npy')[...,::-1].astype(np.float32); x,y,b,_=L['log'][r]
    if b: rr=np.zeros((80,80,4),np.float32); yy,xx=np.mgrid[:80,:80]-39.5; e=np.hypot(xx,yy); rr[...,:3]=(255,190,90); rr[...,3]=255*np.clip(2.2-np.abs(e-25),0,1)*.9; over(I,rr,x-40,y-40)
    over(I,AR,x-2,y-2); base=968 if k!='vse' else 560
    if keys:
        for j,e in enumerate(reversed([e for e in E if e[0]<=i and i-e[2]<34][-4:])): c=e[3] if i>=e[2] else 1; q=C.setdefault((e[1],c),row(e[1],c)); over(I,q,1562-q.shape[1],base-64*j,(1,.70,.42,.20)[j]*min(1,(34-(i-e[2]))/8))
    return I
def rect(A,B,lo,hi):
    g=cv2.cvtColor(A.astype(np.uint8),cv2.COLOR_RGB2GRAY); gb=cv2.cvtColor(np.ascontiguousarray(B),cv2.COLOR_RGB2GRAY); best=None
    for w in range(lo,hi,2):
        h=round(w*9/16); m=cv2.resize(gb,(w,h),interpolation=cv2.INTER_AREA); y0,y1,x0,x1=int(h*.17),int(h*.93),int(w*.04),int(w*.96); q=cv2.matchTemplate(g[40:1050,:1586],m[y0:y1,x0:x1],cv2.TM_SQDIFF_NORMED); v,_,p,_=cv2.minMaxLoc(q)
        if best is None or v<best[0]: best=(v,p[0]-x0,p[1]+40-y0,w,h)
    return best
def full(p,i):
    a=cv2.imread(JB+p%i)
    if a.shape[1]!=1920: a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a.astype(np.float32)*1.35-cv2.GaussianBlur(a,(0,0),1.1).astype(np.float32)*.35,0,255)
    return a[...,::-1].astype(np.float32)
def zoom(U,f,R,u):
    _,x,y,w,h=R; k=(1920/w)**u; cx0,cy0=x/(1-w/1920),y/(1-h/1080); I=cv2.warpAffine(U,np.float32([[k,0,cx0*(1-k)],[0,k,cy0*(1-k)]]),(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); s=k*w/1920; m=np.float32([[s,0,k*x+cx0*(1-k)],[0,s,k*y+cy0*(1-k)]])
    g=cv2.warpAffine(cv2.GaussianBlur(f,(0,0),max(.01,.45*(1/s-1)+.01)),m,(1920,1080)); al=cv2.warpAffine(np.ones((1080,1920),np.float32),m,(1920,1080))[...,None]; return I*(1-al)+g*al
if __name__=='__main__':
    ONLY=os.environ.get('ONLY','tun,pth,pag,vse').split(','); os.makedirs(OUT,exist_ok=True); at=FIRST; keys=[];clicks=[];cuts=[]
    for k,m,shot,f0,nz,e in PARTS:
        if k not in ONLY and 'list' not in ONLY: at+=m+nz; continue
        L,T,E,Cl=plan(k,m,e); keys+=[at+q[0] for q in E]; clicks+=[at+i for i in Cl]; cuts.append((at,at+m)); Z=14; R=None
        film=lambda j: full(shot or 'out_lake/%04d.png',f0+j)
        for i in range(m+nz):
            if (at+i)//8%JOBS!=JOB or 'list' in ONLY: continue
            if i<m: I=screen(k,L,T,E,i)
            else:
                j=i-m; f=film(j)
                if j>=Z: I=f
                else:
                    if R is None:
                        A=np.load(f'{S}/{k}/{T[-1]:04d}.npy')[...,::-1]
                        R=rect(A,film(0).astype(np.uint8),1540,1586) if shot else (0,)+tuple(SL['preview'])
                        if j==0: print(k,'rect',R,flush=True)
                    u=(j+1)/Z; I=zoom(screen(k,L,T,E,m-1,False),f,R,u*u*u*(u*(6*u-15)+10))
            Image.fromarray(np.clip(I+.5,0,255).astype(np.uint8)).save(f'{OUT}/{at+i:04d}.png',compress_level=1)
        at+=m+nz
    if 'list' in ONLY: q=json.load(open(sys.argv[5])); json.dump(dict(keys=q['keys']+keys,clicks=q['clicks']+clicks,cuts=[(0,480)]+cuts,end=at),open(S+'/whole.json','w')); print('making-of pictures',at)
