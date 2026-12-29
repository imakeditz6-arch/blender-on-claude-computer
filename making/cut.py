"""cut.py <recordings> <out folder> <first> <last>: puts the recorded screens on the 18 second timeline, adds the mouse arrow and the key list, and zooms into the finished shot"""
import sys,json,os,glob,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
S,OUT=sys.argv[1],sys.argv[2]; FILM=os.path.dirname(os.path.abspath(__file__))+'/../japan/build/out_lake/%04d.png'; N=540
def load(k): j=json.load(open(f'{S}/{k}/log.json')); return j
L={k:load(k) for k in ('gA','gB','tr','la','fi')}; n={k:len(v['log']) for k,v in L.items()}
SLIDER=dict(tr=[(558,1840)],la=[(639,1855),(826,1855),(639,1855)])   # where the dragged sliders sit on screen
for k,ys in SLIDER.items():
    q=L[k]['log']; D=[i for i,p in enumerate(q) if p[2]==1 and p[0]>1650]; runs=[]
    for i in D:
        if runs and i==runs[-1][1]+1: runs[-1][1]=i
        else: runs.append([i,i])
    for (a,b),(y,x1) in zip([z for z in runs if z[1]-z[0]>3],ys):
        for i in range(a,b+1): q[i][0]=1758+(x1-1758)*(i-a)/(b-a)
        dx,dy=1758-q[a-1][0],y-q[a][1]
        for j in range(5):
            if q[a-1-j][0]>300: w=1-j/5; q[a-1-j][0]+=dx*w; q[a-1-j][1]+=dy*w
        for i in range(a,b+1): q[i][1]=y
        for j in range(5):
            if b+1+j<len(q) and q[b+1+j][0]>1600: q[b+1+j][1]+=dy*(1-j/5)
RAW=[(k,i) for k in ('gA','gB') for i in range(n[k])]; G=len(RAW)
def span(lst,a,b,m,e=1.): """m pictures out of lst[a:b]; e>1 starts slower"""; return [lst[min(b-1,int(a+(b-a)*(i/m)**e))] for i in range(m)]
seq=lambda k:[(k,i) for i in range(n[k])]
ZOOM=480; f12=next(i for i,q in enumerate(L['fi']['log']) if q[3].startswith('F12'))
T=span(RAW,0,20,17)+span(RAW,20,G,223,1.08)+span(seq('tr'),0,n['tr'],90,.90)+span(seq('la'),0,n['la'],90,.97)+span(seq('fi'),0,f12,33)+span(seq('fi'),f12,n['fi'],27)
assert len(T)==ZOOM
# ------------------------------------------------ keys
NAME={'A':'Select all','Delete':'Delete','Shift A':'Add','S':'Scale','G':'Move','E':'Extrude','Shift D':'Duplicate','Tab':'Edit mode','Ctrl R':'Loop cut'}
WORDS=('Shade Smooth','Subdivide','Subdivision','Displace','Sculpt','Blossoms','Materials','Sky')
def parse(s):
    if s in WORDS: return [],s
    a,_,b=s.partition('  '); K=['Numpad 0'] if a.startswith('Numpad') else ['Del'] if a=='Delete' else a.split()
    if b in ('X','Y','Z'): K.append(b); b=''
    elif b=='Shift Z': K+=['Shift','Z']; b=''
    return K,b or NAME.get(a,a)
E=[]; last=None
for i,(k,r) in enumerate(T):
    a=0 if i==0 or T[i-1][0]!=k else T[i-1][1]+1
    for q in range(a,r+1):
        s=L[k]['log'][q][3]; p=L[k]['log'][q-1][3] if q else ''; hit=any(f==q and t=='key' for f,t in L[k]['snd'])
        if hit and s:
            if E and E[-1][1]==s and i-E[-1][2]<20: E[-1][2]=i; E[-1][3]+=1
            else: E.append([i,s,i,1])
json.dump(dict(keys=[e[0] for e in E],T=T,clicks=[i for i,(k,r) in enumerate(T) if any(f==q and t=='click' for q in range((T[i-1][1]+1 if i and T[i-1][0]==k else 0),r+1) for f,t in L[k]['snd'])]),open(S+'/edl.json','w'))
FB=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',30); FC=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',25)
def row(s,c):
    K,t=parse(s); t=t+(f'  x{c}' if c>1 else ''); W=int(FB.getlength(t)); cw=[max(46,int(FC.getlength(k))+26) for k in K]; w=sum(cw)+8*len(cw)+W+44; im=Image.new('RGBA',(w,60),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,2,w-1,57),14,fill=(14,14,16,205)); x=14
    for k,q in zip(K,cw): d.rounded_rectangle((x,11,x+q,49),8,fill=(236,236,238,255)); d.rounded_rectangle((x,44,x+q,49),4,fill=(176,176,182,255)); d.text((x+q/2,29),k,font=FC,fill=(24,24,28,255),anchor='mm'); x+=q+8
    d.text((x+8,30),t,font=FB,fill=(255,255,255,255),anchor='lm'); return np.asarray(im).astype(np.float32)
C={}
def arrow():
    q=8; P=[(0,0),(0,17.2),(4.0,13.6),(6.6,19.4),(9.3,18.2),(6.8,12.6),(12.2,12.2)]; im=Image.new('RGBA',(22*q*2,26*q*2),(0,0,0,0)); d=ImageDraw.Draw(im); s=1.55*q; o=2*q; p=[(o+a*s,o+b*s) for a,b in P]; d.polygon(p,fill=(20,20,20,255)); d.line(p+[p[0],p[1]],fill=(255,255,255,255),width=int(1.7*q),joint='curve'); d.polygon([(o+a*s*1.,o+b*s) for a,b in P],fill=(18,18,20,255)); return np.asarray(im.resize((44,52),Image.LANCZOS)).astype(np.float32)
AR=arrow()
def over(I,s,x,y,a=1.):
    x,y=int(round(x)),int(round(y)); x0,y0=max(x,0),max(y,0); x1,y1=min(x+s.shape[1],1920),min(y+s.shape[0],1080)
    if x1<=x0 or y1<=y0: return
    q=s[y0-y:y1-y,x0-x:x1-x]; k=q[...,3:]/255*a; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-k)+q[...,:3]*k
def screen(i,keys=True):
    k,r=T[i]; I=np.load(f'{S}/{k}/{r:04d}.npy')[...,::-1].astype(np.float32); x,y,b,_=L[k]['log'][r]
    if b:
        rr=np.zeros((80,80,4),np.float32); yy,xx=np.mgrid[:80,:80]-39.5; e=np.hypot(xx,yy); rr[...,:3]=(255,190,90); rr[...,3]=255*np.clip(2.2-np.abs(e-25),0,1)*.9; over(I,rr,x-40,y-40)
    over(I,AR,x-2,y-2)
    if keys:
        V=[e for e in E if e[0]<=i and i-e[2]<34][-4:]
        for j,e in enumerate(reversed(V)):
            c=e[3] if i>=e[2] else 1; q=C.setdefault((e[1],c),row(e[1],c)); over(I,q,1562-q.shape[1],968-64*j,(1,.70,.42,.20)[j]*min(1,(34-(i-e[2]))/8))
    return I
def rect():
    """where the finished picture sits in the Blender window"""
    A=np.load(f"{S}/fi/{n['fi']-1:04d}.npy")[...,::-1].astype(np.uint8); B=cv2.imread(FILM%60)[...,::-1]; best=None; g=cv2.cvtColor(A,cv2.COLOR_RGB2GRAY); gb=cv2.cvtColor(np.ascontiguousarray(B),cv2.COLOR_RGB2GRAY); 
    for w in range(1400,1584,2):
        h=round(w*9/16); m=cv2.resize(gb,(w,h),interpolation=cv2.INTER_AREA)[150:-60,60:-60]; q=cv2.matchTemplate(g[60:1050,:1586],m,cv2.TM_SQDIFF_NORMED); v,_,p,_=cv2.minMaxLoc(q)
        if best is None or v<best[0]: best=(v,p[0]-60,p[1]+60-150,w,h)
    return best
if __name__=='__main__':
    a,b=int(sys.argv[3]),int(sys.argv[4]); os.makedirs(OUT,exist_ok=True); R=rect(); print('rect',R) if a==0 else None
    for i in range(a,b):
        if i<ZOOM: I=screen(i)
        else:
            j=i-ZOOM; f=cv2.imread(FILM%(60+j))[...,::-1].astype(np.float32); Z=16
            if j>=Z: I=f
            else:
                u=(j+1)/Z; u=u*u*u*(u*(6*u-15)+10); _,x,y,w,h=R; k=(1920/w)**u; cx0,cy0=x/(1-w/1920),y/(1-h/1080); U=screen(ZOOM-1,False) if j<Z else None
                M=np.float32([[k,0,cx0*(1-k)],[0,k,cy0*(1-k)]]); I=cv2.warpAffine(U,M,(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); X,Y=k*x+cx0*(1-k),k*y+cy0*(1-k); s=k*w/1920; m=np.float32([[s,0,X],[0,s,Y]]); g=cv2.warpAffine(cv2.GaussianBlur(f,(0,0),max(.01,.45*(1/s-1)+.01)),m,(1920,1080),flags=cv2.INTER_LINEAR); al=cv2.warpAffine(np.ones((1080,1920),np.float32),m,(1920,1080))[...,None]; I=I*(1-al)+g*al
        Image.fromarray(np.clip(I+.5,0,255).astype(np.uint8)).save(f'{OUT}/{i:04d}.png',compress_level=1)
