"""Finishing: smooth in-between frames from the key pictures, then mist, sunbeams, lantern glow, petals, birds, colour.
comp.py <shot> <step> <first> <last> [stride]"""
import sys,os,math,importlib,time,numpy as np,cv2
import jlib as J, grade; from numba import njit,prange; from jlib import h2,gn,fbm,ss
FAR=2e4
@njit(parallel=True)
def splat(D,Zk,R,t,Rk,tk,f):
    """where every point of a key picture lands in the new view (nearest wins)"""
    H,W=Zk.shape
    for j in prange(H):
        for i in range(W):
            z=min(Zk[j,i],FAR); x=(i+.5-W/2)/f*z; y=-(j+.5-H/2)/f*z
            wx=Rk[0,0]*x+Rk[0,1]*y-Rk[0,2]*z+tk[0]-t[0]; wy=Rk[1,0]*x+Rk[1,1]*y-Rk[1,2]*z+tk[1]-t[1]; wz=Rk[2,0]*x+Rk[2,1]*y-Rk[2,2]*z+tk[2]-t[2]
            cx=R[0,0]*wx+R[1,0]*wy+R[2,0]*wz; cy=R[0,1]*wx+R[1,1]*wy+R[2,1]*wz; cz=-(R[0,2]*wx+R[1,2]*wy+R[2,2]*wz)
            if cz<.03: continue
            u=cx/cz*f+W/2-.5; v=-cy/cz*f+H/2-.5; a=int(math.floor(u)); b=int(math.floor(v))
            for q in range(2):
                for p in range(2):
                    m=a+p; n=b+q
                    if 0<=m<W and 0<=n<H and cz<D[n,m]: D[n,m]=cz
@njit(parallel=True)
def fill(D):
    H,W=D.shape; O=D.copy()
    for j in prange(H):
        for i in range(W):
            if D[j,i]>1e8:
                m=0.
                for r in range(1,25):
                    for a,b in ((r,0),(-r,0),(0,r),(0,-r),(r,r),(-r,-r),(r,-r),(-r,r)):
                        y=j+a; x=i+b
                        if 0<=y<H and 0<=x<W and D[y,x]<1e8: m=max(m,D[y,x])
                    if m>0: break
                O[j,i]=m if m>0 else FAR
    return O
@njit(parallel=True)
def edges(Z):
    H,W=Z.shape; C=np.ones((H,W),np.float32)
    for j in prange(H):
        for i in range(W):
            z=Z[j,i]*.94
            for b in range(max(0,j-3),min(H,j+4)):
                for a in range(max(0,i-3),min(W,i+4)):
                    if Z[b,a]<z: q=max(abs(b-j),abs(a-i)); C[j,i]=min(C[j,i],.0005 if q<2 else (.004 if q<3 else .05))
    return C
@njit(parallel=True)
def heal(O,D,ok):
    """spots that no key picture ever saw: grow them from the surroundings at the same depth"""
    H,W=D.shape; Q=O.copy()
    for j in prange(H):
        for i in range(W):
            if ok[j,i]==2: continue
            if ok[j,i]==1:
                e=False
                for b in range(max(0,j-1),min(H,j+2)):
                    for a in range(max(0,i-1),min(W,i+2)): e=e or D[b,a]<D[j,i]*.94
                if e: continue
            s0=0.;s1=0.;s2=0.;w=0.
            for k in range(20):
                an=k*.314159; ca=math.cos(an); sa=math.sin(an)
                for q in range(1,70):
                    x=int(i+ca*q+.5); y=int(j+sa*q+.5)
                    if not(0<=x<W and 0<=y<H): break
                    if ok[y,x]==2 and D[y,x]>D[j,i]*.85: g=1./(q*q); s0+=O[y,x,0]*g; s1+=O[y,x,1]*g; s2+=O[y,x,2]*g; w+=g; break
            if w>0: Q[j,i,0]=s0/w; Q[j,i,1]=s1/w; Q[j,i,2]=s2/w
    return Q
@njit(parallel=True)
def soft(O,D,am):
    """gentle smoothing right on the outlines"""
    H,W=D.shape; Q=O.copy()
    for j in prange(1,H-1):
        for i in range(1,W-1):
            z=D[j,i]; e=0.
            for b,a in ((0,1),(0,-1),(1,0),(-1,0)): e=max(e,abs(D[j+b,i+a]-z)/min(D[j+b,i+a],z))
            if e>.05:
                for n in range(3): m=.25*(O[j,i-1,n]+O[j,i+1,n]+O[j-1,i,n]+O[j+1,i,n]); Q[j,i,n]=O[j,i,n]*(1-am)+m*am
    return Q
@njit(parallel=True)
def lay(O,D,L,Dh):
    """smooth and enlarge a half-size air layer without crossing outlines"""
    H,W=D.shape; h,w=Dh.shape
    for j in prange(H):
        for i in range(W):
            u=(i+.5)/2-.5; v=(j+.5)/2-.5; a=int(round(u)); b=int(round(v)); z=D[j,i]; s=np.zeros(4); t=1e-9
            for y in range(max(0,b-3),min(h,b+4)):
                for x in range(max(0,a-3),min(w,a+4)):
                    e=abs(Dh[y,x]-z)/min(Dh[y,x],z); g=math.exp(-((x-u)**2+(y-v)**2)/5.)*(1e-4+math.exp(-(e/.08)**2)); t+=g
                    for n in range(4): s[n]+=L[y,x,n]*g
            for n in range(3): O[j,i,n]=O[j,i,n]*(1-s[3]/t)+s[n]/t
@njit(inline='always')
def cr(t): return (-.5*t+t*t-.5*t*t*t,1-2.5*t*t+1.5*t*t*t,.5*t+2*t*t-1.5*t*t*t,-.5*t*t+.5*t*t*t)
@njit(parallel=True)
def gather(acc,wt,ok,D,C,Zk,E,R,t,Rk,tk,f,w0,tol):
    """fetch the colour of every pixel from one key picture, if that point is visible there"""
    H,W=Zk.shape
    for j in prange(H):
        for i in range(W):
            z=D[j,i]; x=(i+.5-W/2)/f*z; y=-(j+.5-H/2)/f*z
            wx=R[0,0]*x+R[0,1]*y-R[0,2]*z+t[0]-tk[0]; wy=R[1,0]*x+R[1,1]*y-R[1,2]*z+t[1]-tk[1]; wz=R[2,0]*x+R[2,1]*y-R[2,2]*z+t[2]-tk[2]
            cx=Rk[0,0]*wx+Rk[1,0]*wy+Rk[2,0]*wz; cy=Rk[0,1]*wx+Rk[1,1]*wy+Rk[2,1]*wz; cz=-(Rk[0,2]*wx+Rk[1,2]*wy+Rk[2,2]*wz)
            if cz<.02: continue
            u=cx/cz*f+W/2-.5; v=-cy/cz*f+H/2-.5; a=int(math.floor(u)); b=int(math.floor(v))
            if a<-1 or b<-1 or a>W-1 or b>H-1: continue
            m=1e9
            for q in range(0,2):
                for p in range(0,2):
                    zz=min(Zk[min(max(b+q,0),H-1),min(max(a+p,0),W-1)],FAR); m=min(m,abs(zz-cz)/cz)
            y1=min(max(int(v+.5),0),H-1); x1=min(max(int(u+.5),0),W-1); ec=E[y1,x1] if abs(min(Zk[y1,x1],FAR)-cz)/cz<tol*3 else .0005; k=w0*ec*(1. if m<tol else (.002 if m<tol*3 else .00002)); X=cr(u-a); Y=cr(v-b); r0=0.;r1=0.;r2=0.
            for q in range(4):
                yy=min(max(b-1+q,0),H-1)
                for p in range(4): xx=min(max(a-1+p,0),W-1); g=X[p]*Y[q]; r0+=g*C[yy,xx,0]; r1+=g*C[yy,xx,1]; r2+=g*C[yy,xx,2]
            y0=min(max(b,0),H-1); y2=min(max(b+1,0),H-1); x0=min(max(a,0),W-1); x2=min(max(a+1,0),W-1)        # never brighter or darker than the pixels around it
            for n in range(3):
                p0=C[y0,x0,n]; p1=C[y0,x2,n]; p2=C[y2,x0,n]; p3=C[y2,x2,n]; lo=min(p0,p1,p2,p3); hi=max(p0,p1,p2,p3); e=.12*(hi-lo); v0=r0 if n==0 else (r1 if n==1 else r2); acc[j,i,n]+=min(max(v0,max(lo-e,0.)),hi+e)*k
            wt[j,i]+=k
            if m<tol*3: ok[j,i]=max(ok[j,i],2 if ec>.5 else 1)
@njit(parallel=True)
def halo(O,D,R,t,f,P,I,sig,maxd):
    """glow in the damp air around every lamp, solved exactly along each line of sight"""
    H,W=D.shape
    for j in prange(H):
        for i in range(W):
            x=(i+.5-W/2)/f; y=-(j+.5-H/2)/f; l=math.sqrt(x*x+y*y+1); T=min(D[j,i]*l,maxd); dx=(R[0,0]*x+R[0,1]*y-R[0,2])/l; dy=(R[1,0]*x+R[1,1]*y-R[1,2])/l; dz=(R[2,0]*x+R[2,1]*y-R[2,2])/l
            for k in range(len(P)):
                a=P[k,0]-t[0]; b=P[k,1]-t[1]; c=P[k,2]-t[2]; q=a*dx+b*dy+c*dz; h=math.sqrt(max(a*a+b*b+c*c-q*q,0.)+.012); s=sig*(math.atan((T-q)/h)+math.atan(q/h))/h*math.exp(-math.sqrt(a*a+b*b+c*c)*.03)
                if s>0: O[j,i,0]+=I[k,0]*s; O[j,i,1]+=I[k,1]*s; O[j,i,2]+=I[k,2]*s
@njit(parallel=True)
def mist(L,D,R,t,f,time,z0,h,dens,far,sc,wind,col,glow,sun,pw,n,seed,cut):
    """low drifting mist, marched through"""
    H,W=D.shape
    for j in prange(H):
        for i in range(W):
            x=(i+.5-W/2)/f; y=-(j+.5-H/2)/f; l=math.sqrt(x*x+y*y+1); T=min(D[j,i]*l,far); dx=(R[0,0]*x+R[0,1]*y-R[0,2])/l; dy=(R[1,0]*x+R[1,1]*y-R[1,2])/l; dz=(R[2,0]*x+R[2,1]*y-R[2,2])/l
            a=0.; b=T; top=z0+h*3.2
            if t[2]>top:
                if dz>-1e-5: continue
                a=(top-t[2])/dz
            elif dz>1e-5: b=min(b,(top-t[2])/dz)
            if b<=a: continue
            j0=((i*.754877666+j*.569840296)%1.); tau=0.; g0=a+.5; g1=b+.5; rt=(g1/g0)**(1./n); s=g0
            for k in range(n):
                e=s*rt; u=s+(e-s)*j0-.5; d=e-s; s=e; px=t[0]+dx*u; py=t[1]+dy*u; pz=t[2]+dz*u-z0
                if pz<-.3: break
                v=fbm(px*sc+time*wind,py*sc*1.5+3.*pz*sc,seed,4,.55); v=ss(-.10,.55,v+cut); tau+=dens*v*math.exp(-max(pz,0.)/h)*d
            al=1-math.exp(-tau); c=math.exp((dx*sun[0]+dy*sun[1]+dz*sun[2]-1)*pw)
            L[j,i,3]=al
            for k in range(3): L[j,i,k]=al*(col[k]+glow[k]*c)
@njit(parallel=True)
def shafts(L,D,R,t,f,time,sun,amp,far,n,SP,W2,HH,RR,col):
    """sunbeams through the row of gates: every air sample looks at the sun past the posts and beams"""
    H,W=D.shape
    for j in prange(H):
        for i in range(W):
            x=(i+.5-W/2)/f; y=-(j+.5-H/2)/f; l=math.sqrt(x*x+y*y+1); T=min(D[j,i]*l,far); dx=(R[0,0]*x+R[0,1]*y-R[0,2])/l; dy=(R[1,0]*x+R[1,1]*y-R[1,2])/l; dz=(R[2,0]*x+R[2,1]*y-R[2,2])/l; j0=((i*.754877666+j*.569840296)%1.); s=0.; d=T/n
            for k in range(n):
                u=(k+j0)*d; px=t[0]+dx*u; py=t[1]+dy*u; pz=t[2]+dz*u; q=max(py-6,0.); c=.018*q*q*math.exp(-q/40.)*1.25; zg=.045*max(py-3,0.); a=(c+W2-px)/sun[0]
                lit=1.
                if a>0:
                    yy=py+a*sun[1]; zz=pz+a*sun[2]-zg; m=(yy+3.2)%SP; m=min(m,SP-m)
                    if zz<HH*.87: lit=ss(RR*.7,RR*1.25,m)
                    if .64*HH<zz<.735*HH: lit*=ss(.05,.09,m)
                    if HH*.86<zz<HH*1.08: lit*=ss(.13,.20,m)
                    if zz<.45: lit*=.2
                yy=py-px*.33; zz=pz-px*.7; lit*=ss(-.22,.20,gn(yy*.42+.05*math.sin(time*.7),zz*.42,77)+.35*gn(yy*1.7+.10*math.sin(time*1.3),zz*1.7,78)); s+=lit*math.exp(-u*.035)*d
            for k in range(3): L[j,i,k]=s*amp*col[k]
@njit(inline='always')
def rnd(i,s): return h2(i,s*7+3,11)
@njit(parallel=True)
def petals(n,time,box,vel,seed,size,R,t,f,W,H,P,I,amb,sunl,sund,nsub,shut):
    """screen ellipses of the falling petals: x,y,z, two axes, colour"""
    o=np.zeros((n,nsub,12),np.float32)
    for i in prange(n):
        a=rnd(i,seed); b=rnd(i,seed+1); c=rnd(i,seed+2); d=rnd(i,seed+3); e=rnd(i,seed+4); g=rnd(i,seed+5); sz=size*(.7+.6*g)
        for k in range(nsub):
            T=time+shut*((k+.5)/nsub-.5); sp=.75+.5*e; ph=d*6.283; w=1.4+1.6*e
            x=a*box[1]+vel[0]*T*sp+.22*math.sin(T*w+ph); y=b*box[3]+vel[1]*T*sp+.22*math.cos(T*w*.8+ph*1.7); z=c*box[5]+vel[2]*T*sp+.06*math.sin(T*w*2+ph)
            x=x%box[1]+box[0]; y=y%box[3]+box[2]; z=z%box[5]+box[4]
            p1=T*(1.6+2.4*g)+ph; p2=T*(1.1+2.2*a)+ph*2.3; ax=np.array([math.cos(p1),math.sin(p1)*math.cos(p2),math.sin(p1)*math.sin(p2)]); bx=np.array([-math.sin(p1),math.cos(p1)*math.cos(p2),math.cos(p1)*math.sin(p2)]); nx=np.array([ax[1]*bx[2]-ax[2]*bx[1],ax[2]*bx[0]-ax[0]*bx[2],ax[0]*bx[1]-ax[1]*bx[0]])
            wx=x-t[0]; wy=y-t[1]; wz=z-t[2]; cx=R[0,0]*wx+R[1,0]*wy+R[2,0]*wz; cy=R[0,1]*wx+R[1,1]*wy+R[2,1]*wz; cz=-(R[0,2]*wx+R[1,2]*wy+R[2,2]*wz)
            if cz<1.1: o[i,k,2]=-1; continue
            s=f/cz; o[i,k,0]=cx*s+W/2; o[i,k,1]=-cy*s+H/2; o[i,k,2]=cz
            for q in range(2):
                v=ax if q==0 else bx; L=sz*(1. if q==0 else .68); o[i,k,3+2*q]=(R[0,0]*v[0]+R[1,0]*v[1]+R[2,0]*v[2])*L*s; o[i,k,4+2*q]=-(R[0,1]*v[0]+R[1,1]*v[1]+R[2,1]*v[2])*L*s
            nd=abs(nx[0]*sund[0]+nx[1]*sund[1]+nx[2]*sund[2]); l0=amb[0]+sunl[0]*(.35+.65*nd); l1=amb[1]+sunl[1]*(.35+.65*nd); l2=amb[2]+sunl[2]*(.35+.65*nd)
            for q in range(len(P)): ux=P[q,0]-x; uy=P[q,1]-y; uz=P[q,2]-z; dd=ux*ux+uy*uy+uz*uz+.05; m=(.4+.6*abs(nx[0]*ux+nx[1]*uy+nx[2]*uz)/math.sqrt(dd))/dd; l0+=I[q,0]*m; l1+=I[q,1]*m; l2+=I[q,2]*m
            tn=.5+.5*g; o[i,k,7]=l0*(.92+.06*tn); o[i,k,8]=l1*(.50+.26*tn); o[i,k,9]=l2*(.60+.22*tn)
    return o
@njit
def draw(O,D,E,order,foc,ap,f,yo):
    H,W=D.shape; ns=E.shape[1]
    for i in order:
        for k in range(ns):
            e=E[i,k]; z=e[2]
            if z<=0: continue
            bl=min(ap*f*abs(1/z-1/foc),60.); a,b,c,d=e[3],e[5],e[4],e[6]; A=a*a+b*b+(bl*.5+.35)**2; B=a*c+b*d; Cc=c*c+d*d+(bl*.5+.35)**2; det=A*Cc-B*B; rx=math.sqrt(A)*1.35+1; ry=math.sqrt(Cc)*1.35+1
            if rx>220 or ry>220: continue
            ar=math.sqrt(max((a*d-b*c)**2,1e-6)); cov=min(1.,(ar+.35*(abs(a)+abs(b)+abs(c)+abs(d))*.35)/math.sqrt(det)+.02)/ns*.95; soft=.25+.6*min(bl/(math.sqrt(math.sqrt(det))+1e-3),1.)
            for y in range(max(0,int(e[1]-ry)),min(H,int(e[1]+ry)+2)):
                for x in range(max(0,int(e[0]-rx)),min(W,int(e[0]+rx)+2)):
                    if D[y,x]<z: continue
                    u=x+.5-e[0]; v=y+.5-e[1]; q=math.sqrt((Cc*u*u-2*B*u*v+A*v*v)/det); m=1-ss(1-soft,1+soft*.6,q)
                    if m>0:
                        m*=cov
                        for n in range(3): O[y,x,n]+=m*(e[7+n]-O[y,x,n])
def birds(O,time,M,f,D,col):
    """a small flock of cranes far over the lake"""
    H,W=O.shape[:2]; S=4; x0,y0,x1,y1=W,H,0,0; polys=[]; R,t=M[:3,:3],M[:3,3]
    for i,(ox,oy,oz) in enumerate(((0,0,0),(-4.4,3,-.9),(-4.8,-4,.7),(-9.2,6,-1.5),(-9.8,-7,.2),(-14.2,9,-.8))):
        c=np.array([39.+5.2*time+ox*.8,90.+oy,37.+oz*1.6+.5*math.sin(time*1.1+i)]); ph=time*5.4+i*1.9; fl=math.sin(ph)*.62+.12; fl2=math.sin(ph-.9)*.75; d=np.array([1.,0,0]); s=np.array([0,1.,0]); up=np.array([0,0,1.])
        body=[c+d*a+up*b for a,b in ((1.55,.10),(.75,.13),(.35,.16),(-.45,.10),(-1.25,.03),(-1.3,-.03),(-.45,-.10),(.35,-.10),(.75,.05))]; polys.append(body)
        for q in (-1,1): r1=c+d*.30+up*.1; m1=c+s*q*.95*math.cos(fl)+up*(.1+.95*math.sin(fl))+d*.38; tip=m1+s*q*1.15*math.cos(fl2)+up*1.15*math.sin(fl2)-d*.35; r2=c-d*.30+up*.08; m2=m1-d*.62; polys.append([r1,m1,tip,m2,r2])
    mk=np.zeros((H*1,W*1),np.float32); big=np.zeros((H*S//2,W*S),np.uint8)
    for p in polys: q=(np.array(p)-t)@R; z=-q[:,2]; u=np.stack([(q[:,0]/z*f+W/2)*S,(-q[:,1]/z*f+H/2)*S],1); cv2.fillPoly(big,[np.round(u*16).astype(np.int32)],255,lineType=cv2.LINE_AA,shift=4)
    a=cv2.resize(big,(W,H//2),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*.86; a*=(D[:H//2]>140)[...,None]; O[:H//2]+=a*(np.array(col,np.float32)-O[:H//2])
class Shot:
    def __init__(s,name,step):
        s.name,s.step,s.one=name,step,None; s.m=importlib.import_module(name); s.n=int(round(s.m.LEN*30)); s.c={}; s.lamps=np.zeros((0,3)); s.li=np.zeros((0,3))
        if name=='path': L=[(q*2.12,y,1.10) for y in np.arange(-1.6,19.5,2.35) for q in (-1,1)]+[(q*3.3,y,3.41) for y in (26.,30.) for q in (-1,1)]; s.lamps=np.array(L); s.li=np.tile([1.,.50,.19],(len(L),1))
        if name=='pagoda': X,Y=5.6,0.; L=[(X-3.9,-5.0,1.3),(X-1.9,-6.4,1.3),(X+.9,-7.0,1.3),(X+3.2,-6.3,1.3),(-3.4,-9.5,1.3),(-5.6,-13.2,1.3)]; s.lamps=np.array(L); s.li=np.tile([1.,.50,.19],(len(L),1))
    def key(s,f):
        if s.one is not None and f!=s.one: return None
        if f not in s.c:
            p=J.B+(f'{s.name}/{f:04d}.exr' if s.one is None else f'st_{s.name}.exr')
            if f<0 or not os.path.exists(p): return None
            c,z=J.load(p); k=np.load(p.replace('.exr','_cam.npz')); s.c[f]=(np.log1p(4*np.maximum(np.nan_to_num(np.ascontiguousarray(c)),0)).astype(np.float32),np.where(np.isfinite(z)&(z<FAR),z,FAR).astype(np.float32),k['M'].astype(np.float64),float(k['lens'])); s.c[f]+=(edges(s.c[f][1]),); [s.c.pop(q) for q in list(s.c) if abs(q-f)>8*s.step]
        return s.c[f]
    def frame(s,fr,win=2):
        st=s.step; b=fr//st; K=[]; wide=win+2 if win>1 else win
        for q in range(b-wide+1,b+wide+1):
            k=s.key(q*st) if q>=0 else None; u=abs(fr/st-q)
            if k is not None: K.append((k,math.cos(u/win*math.pi/2)**2 if u<win else 0.,u))
        near=sorted(K,key=lambda x:x[2])[:4]; H,W=K[0][0][1].shape
        import bpy; J.cam(*s.m.camera(fr/30)); bpy.context.view_layer.update(); M=np.array(bpy.context.scene.camera.matrix_world,float); R,t=M[:3,:3].copy(),M[:3,3].copy(); f=K[0][0][3]/36*W; D=np.full((H,W),1e9,np.float32)
        for (c,z,Mk,_,E),w,_ in near: splat(D,z,R,t,Mk[:3,:3].copy(),Mk[:3,3].copy(),f)
        D=fill(D); acc=np.zeros((H,W,3),np.float32); wt=np.full((H,W),1e-12,np.float32); ok=np.zeros((H,W),np.uint8)
        for (c,z,Mk,_,E),w,_ in K: gather(acc,wt,ok,D,c,z,E,R,t,Mk[:3,:3].copy(),Mk[:3,3].copy(),f,w+1e-2,.02)
        O=soft(heal(acc/wt[...,None],D,ok),D,.35)
        if s.name=='lake': O=s.water(O,D,R,t,f,fr)
        return np.expm1(O)/4,D,M,R,t,f
    def water(s,O,D,R,t,f,fr):
        """moving water: follow the ripples from one real picture to the next"""
        st=s.step; a=fr//st*st; H,W=D.shape; y,x=np.mgrid[0:H,0:W].astype(np.float32); z=R[2,0]*((x+.5-W/2)/f*D)+R[2,1]*(-(y+.5-H/2)/f*D)-R[2,2]*D+t[2]; m=(np.abs(z)<.05+.0004*D).astype(np.uint8); m=cv2.erode(m,np.ones((3,3),np.uint8)); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.)[...,None]
        def one(q):
            c,z,Mk,_,E=s.key(q); A=np.zeros((H,W,3),np.float32); w=np.full((H,W),1e-12,np.float32); ok=np.zeros((H,W),np.uint8); gather(A,w,ok,D,c,z,E,R,t,Mk[:3,:3].copy(),Mk[:3,3].copy(),f,1.,.02); v=(cv2.erode((w>.01).astype(np.uint8),np.ones((3,3),np.uint8),borderValue=1)>0)[...,None]; return np.where(v,A/w[...,None],O)
        A=one(a)
        if fr>a and s.key(a+st) is not None:
            B=one(a+st); u=(fr-a)/st; g=lambda I: ((I.max(2)*.55+I[...,2]*.45)*125).clip(0,255).astype(np.uint8); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0); d.setPatchStride(3); G,Q=g(A),g(B); F=d.calc(G,Q,None); V=d.calc(Q,G,None); F,V=[cv2.GaussianBlur(k,(0,0),1.5) for k in (F,V)]
            wa=cv2.remap(A,x+V[...,0]*u,y+V[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)+0; wb=cv2.remap(B,x+F[...,0]*(1-u),y+F[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); A=wa*(1-u)+wb*u; e=A-cv2.GaussianBlur(A,(0,0),.8); A=np.maximum(A+.45*e*(np.abs(e)<.25),0)
        elif fr==a: A=cv2.GaussianBlur(A,(0,0),.42)                     # same softness as the tracked frames
        return O*(1-m)+A*m
    def finish(s,fr,win=2):
        O,D,M,R,t,f=s.frame(fr,win); O=np.ascontiguousarray(O).astype(np.float32); T=fr/30; H,W=D.shape; n=s.name; F=np.float64
        def pet(num,box,vel,size,amb,sunl,sd,foc,ap,seed=1,li=0.):
            E=petals(num,T+20,np.array(box,F),np.array(vel,F),seed,size,R,t,f,W,H,s.lamps,s.li*li,np.array(amb,F),np.array(sunl,F),np.array(sd,F),6,1/60); draw(O,D,E,np.argsort(-E[:,0,2]),foc,ap,f,0)
        if n=='lake':
            birds(O,T,M,f,D,(.17,.12,.18)); air(mist,O,D,R,t,f,T,0.,.85,.020,900.,.035,.018,np.array([.62,.46,.56]),np.array([1.3,.72,.46]),J.sundir(34,7),3.5,20,51,.02)
            pet(230,(-13,18,-43,24,0,9),(1.0,-.35,-.42),.030,(.55,.42,.52),(.75,.50,.40),J.sundir(118,13),18.,.010)
        if n=='tunnel':
            air(shafts,O,D,R,t,f,T,J.sundir(72,33),.030,34.,40,.80,2.05/2,3.05,.115,np.array([1.,.80,.52])); pet(70,(-1.6,3.4,-.5,20,0,3.2),(-.25,-.12,-.40),.021,(.45,.40,.42),(1.3,1.0,.75),J.sundir(72,33),6.,.012,3)
        if n=='path':
            halo(O,D,R,t,f,s.lamps,s.li,.0032,60.); air(mist,O,D,R,t,f,T,0.,.28,.022,60.,.16,.05,np.array([.17,.17,.28]),np.array([.10,.06,.05]),J.sundir(8,2),4.,18,61,.05)
            pet(1500,(-6.5,13,-4.5,30,0,6.5),(.34,-.22,-.62),.021,(.26,.26,.40),(.10,.10,.16),J.sundir(-60,24),7.,.014,5,1.5)
        if n=='pagoda':
            halo(O,D,R,t,f,s.lamps,s.li,.006,120.); air(mist,O,D,R,t,f,T,-58.,16.,.00055,2600.,.0032,.006,np.array([.40,.30,.46]),np.array([.55,.26,.18]),J.sundir(-14,1),3.,18,71,.10)
            pet(900,(-16,30,-31,34,0,15),(.75,-.30,-.50),.030,(.40,.34,.48),(.16,.12,.14),J.sundir(-150,30),16.,.012,7,1.)
        return O
def air(fn,O,D,R,t,f,*a):
    Dh=np.ascontiguousarray(D[::2,::2]); L=np.zeros(Dh.shape+(4,),np.float32); fn(L,Dh,R,t,f/2,*a); lay(O,D,L,Dh)
def grain(y,fr,k=.010): r=np.random.default_rng(fr); H,W=y.shape[:2]; g=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),.7)*1.8; return y+g[...,None]*k*(.35+y*(1-y)*2.6)
def vig(y): H,W=y.shape[:2]; a,b=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); return y*(1-.20*np.clip((a*a*.75+b*b*.55),0,1.4)**1.5)[...,None].astype(np.float32)
if __name__=='__main__':
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); s,step,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); k=int(sys.argv[5]) if len(sys.argv)>5 else 1; S=Shot(s,step); win=2; os.makedirs(J.B+'out_'+s,exist_ok=True)
    for fr in range(a,min(b,S.n),k):
        p=J.B+f'out_{s}/{fr:04d}.png'
        if os.path.exists(p): continue
        t0=time.time(); y=grade.tone(S.finish(fr,win),s); y=grain(vig(y),fr+hash(s)%1000*0); cv2.imwrite(p+'.tmp.png',(np.clip(y,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2]); os.replace(p+'.tmp.png',p); print(s,fr,f'{time.time()-t0:.1f}s',flush=True)
