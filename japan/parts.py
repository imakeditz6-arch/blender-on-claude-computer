"""Materials and models: red gates, stone lanterns, cherry trees, rocks, pagoda, mountain."""
import jlib as J, numpy as np, math, bpy
from jlib import N,lin,G,mesh,circ,sm
PI=math.pi
# ================================================================ materials
def verm(name='verm',a='#8E1C0A',b='#D23A17',wet=None,age=.5,var=True):
    n=N(name); P=n.pos(); o=n.obj(); z=n.xyz(P)[2]; k=n.nz(P,.9,6); st=n.nz(P,3.2,6,.62,stretch=(1,1,.07)); fine=n.nz(P,26,4,.6,stretch=(1,1,.10)); c=n.mix(n.rng(n.add(n.mul(k,.55),n.mul(st,.45)),.30,.68),lin(a),lin(b)); c=n.mix(n.mul(n.rng(st,.56,.74),.55*age),c,lin('#4A1208'))
    chip=n.mul(n.rng(n.nz(P,7,8,.66),.62,.68),n.rng(k,.44,.62)); c=n.mix(n.mul(chip,.8*age),c,lin('#5E4636')); r=n.fmix(chip,n.rng(st,.3,.8,.34,.58),.8)
    if var: c=n.mix(n.mul(n.attr('rnd'),.35),c,lin('#A02A10'))
    if wet: q=n.rng(n.add(z,n.mul(n.nz(P,1.7,6,.6),wet*.9)),wet*1.55,wet*.85); c=n.mix(n.mul(q,.93),c,n.mix(n.rng(n.nz(P,9,5),.4,.65),lin('#0D0D0A'),lin('#2B3320'))); r=n.fmix(q,r,.32)
    return n.done(n.bsdf(Base_Color=c,Roughness=r,Specular_IOR_Level=.42,Normal=n.bump(n.add(n.mul(fine,.5),n.add(n.mul(st,.6),n.mul(chip,-.35))),.018,.7)),avg='#B52E10')
def plain(name,col,rough=.5,bump=0.,metal=0.,sc=6.,var=.25,em=None,es=0.):
    n=N(name); P=n.pos(); k=n.nz(P,sc,6); c=n.mix(n.mul(n.rng(k,.35,.7),var),lin(col),(0,0,0,1)); kw=dict(Emission_Color=lin(em),Emission_Strength=es) if em else {}; return n.done(n.bsdf(Base_Color=c,Roughness=n.fmix(k,rough*.85,min(rough*1.2,1.)),Metallic=metal,Normal=n.bump(n.nz(P,sc*5,5,.6),bump) if bump else None,**kw),avg=None if metal else col)
def glow(name,col,e,cam=None):
    n=N(name); em=n.n('Emission'); P=n.obj(); em.inputs[0].default_value=lin(col); n.put(em.inputs[1],n.mul(n.rng(n.nz(P,3,3),.2,.8,.75,1.15),e) if cam is None else n.fmix(n.n('LightPath').outputs['Is Camera Ray'],e,cam)); return n.done(em.outputs[0])
def stone(name='stone',a='#4E4C48',b='#8C877D',moss=.6,sc=1.,wet=0.,mc=('#26331A','#5C6B2C')):
    n=N(name); P=n.pos(); g=n.n('NewGeometry'); up=n.xyz(g.outputs['Normal'])[2]; k=n.nz(P,1.3*sc,7,.6); s=n.nz(P,38*sc,3,.7); p=n.nz(P,8*sc,8,.68); c=n.mix(n.rng(k,.33,.68),lin(a),lin(b)); c=n.mix(n.mul(n.rng(s,.55,.75),.45),c,lin('#C8C2B4')); c=n.mix(n.mul(n.rng(s,.45,.28),.5),c,lin('#1D1C1A')); c=n.mix(n.mul(n.attr('rnd'),.35),c,lin(a))
    li=n.mul(n.rng(n.nz(P,4.6*sc,7,.6),.60,.67),.55); c=n.mix(li,c,lin('#A9AD93')); q=n.mul(n.rng(n.add(n.mul(up,.55),n.add(n.mul(p,.9),n.mul(k,.8))),1.30-moss*.45,1.55-moss*.45),min(1.,moss*1.6)); c=n.mix(q,c,n.mix(n.nz(P,30*sc,3),lin(mc[0]),lin(mc[1]))); h=n.add(n.add(n.mul(p,.7),n.mul(s,.15)),n.mul(q,n.mul(n.nz(P,60*sc,2),.5)))
    return n.done(n.bsdf(Base_Color=c,Roughness=n.fmix(q,.78-wet*.5,.95),Specular_IOR_Level=.4,Normal=n.bump(h,.03/sc,.8)),avg='#5E5F4E')
def bark():
    n=N('bark'); P=n.pos(); k=n.nz(P,2.2,6); s=n.nz(P,9,7,.65,stretch=(1,1,2.4)); c=n.mix(n.rng(s,.35,.68),lin('#120C0A'),lin('#4A3A33')); c=n.mix(n.mul(n.rng(k,.55,.72),.6),c,lin('#5E5F4C')); return n.done(n.bsdf(Base_Color=c,Roughness=.85,Specular_IOR_Level=.3,Normal=n.bump(s,.035,.9)),avg='#2B221E')
def blossom(name='blossom',lo='#F08FB2',hi='#FFDCE6',deep='#C93F72',tr=.45):
    n=N(name); r=n.attr('rnd'); t=n.attr('pt'); c=n.mix(r,lin(lo),lin(hi)); c=n.mix(n.rng(t,.42,.0),c,lin(deep)); d=n.n('BsdfDiffuse'); n.put(d.inputs[0],c); q=n.n('BsdfTranslucent'); n.put(q.inputs[0],n.mix(.30,c,lin('#FFC4D8'))); return n.done(n.mixsh(tr,d.outputs[0],q.outputs[0]))
def leaf(name,a,b,tr=.4,c3=None):
    n=N(name); c=n.mix(n.attr('rnd'),lin(a),lin(b)); d=n.bsdf(Base_Color=c,Roughness=.55,Specular_IOR_Level=.3); q=n.n('BsdfTranslucent'); n.put(q.inputs[0],n.mix(.4,c,lin(c3 or b))); return n.done(n.mixsh(tr,d,q.outputs[0]))
# ================================================================ red gate
def beam(g,mat,L,w,h,z,rise,top=1.,slant=.0,y=0,n=41,th=0.,p=2.6):
    """long lintel that curves up at both ends; ends cut at a slant"""
    x=np.linspace(-1,1,n); up=rise*np.abs(x)**p; sec=[(-w/2,0),(w/2,0),(w/2*top,h),(0,h+th),(-w/2*top,h)]; V=[]
    for q,u in zip(x,up):
        for a,b in sec: V.append((q*L/2+np.sign(q)*slant*(b/h)*abs(q)**8,y+a,z+u+b))
    k=len(sec); V=np.array(V); i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing='ij'); i,j=i.ravel(),j.ravel(); F=np.stack([i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k],1); c=np.array([[0,1,2],[0,2,3],[0,3,4]]); g.add(mat,V,[F,np.vstack([c,(n-1)*k+c[:,::-1]])])
def torii(g,W,H,R,ryobu=False,red='verm',black='black',base='black',top='black',plaque=True,foot=None,lean=.022,wedge=True):
    hp=H*.865
    for s in (-1,1):
        x=s*(W/2+lean*hp*.5); a=[(R*1.10,-3. if ryobu else -.3),(R*1.08,H*.04),(R*1.0,H*.30),(R*.93,hp*.75),(R*.88,hp)]; g.lathe(red,a,40,(x,0,0),lean=(-s*lean,0))
        if not ryobu: g.lathe(base,[(R*1.19,-.3),(R*1.19,H*.075),(R*1.15,H*.082),(R*1.0,H*.083)],40,(x,0,0),lean=(-s*lean,0))
        if foot: g.lathe(foot,[(R*2.0,-.4),(R*2.0,.06),(R*1.75,.16),(R*1.25,.19)],40,(x,0,0))
        g.lathe(red,[(R*.9,hp-.02*H),(R*1.22,hp-.012*H),(R*1.25,hp+.004*H),(R*.9,hp+.006*H)],40,(x-s*lean*hp,0,0))   # ring under the lintel
        if wedge:
            for q in (-1,1): g.box(red,(x-s*lean*H*.66+q*R*1.12,0,H*.672+H*.036),(R*.75,R*.62,H*.03),b=.02*R,roll=-q*6)
        if ryobu:
            for t in (-1,1):
                y=t*W*.27; r=R*.62; h2=H*.40; g.lathe(red,[(r*1.08,-3),(r,h2*.6),(r*.94,h2)],32,(x,y,0),lean=(-s*lean*.4,-t*.035)); yy=y-t*.035*h2; xx=x-s*lean*.4*h2
                g.box(red,(xx,yy,h2+.10),(r*3.0,r*3.0,.20),b=.03); 
                with g.push((xx,yy,h2+.18)): g.add(top,*_pyr(r*2.6,r*.95,.10))
                for zz in (H*.125,H*.315): g.box(red,(x-s*lean*zz,y*.55,zz),(R*.42,W*.27*1.5,H*.032),b=.03)
            for zz in (H*.125,H*.315): g.box(red,(x-s*lean*zz,0,zz),(R*.42,W*.27*2.7,H*.032),b=.03)
    L=W*1.60; g.box(red,(0,0,H*.672),(W*1.34,R*.72,H*.056),b=.04*R); beam(g,red,L*.965,R*1.55,H*.046,hp+.004*H,H*.045,1.12,.06*R); beam(g,red,L,R*2.0,H*.034,hp+.050*H,H*.052,1.18,.22*R); beam(g,top,L*1.012,R*2.55,H*.020,hp+.0845*H,H*.056,1.02,.10*R,th=H*.016)
    g.box(red,(0,0,(H*.70+hp)/2),(R*.95,R*.62,hp-H*.70+.05*H),b=.03*R)
    if plaque: w,h=H*.075,H*.125; z=(H*.70+hp)/2+.004*H; y=-R*.62; g.box('black',(0,y,z),(w,.10*R,h),b=.01*H); [g.box('gold',(q*w/2,y-.06*R,z),(w*.13,.16*R,h*1.08),b=.004*H) for q in (-1,1)]; [g.box('gold',(0,y-.06*R,z+q*h/2),(w*1.22,.16*R,w*.13),b=.004*H) for q in (-1,1)]
def _pyr(a,h,e):
    V=[(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0),(-a,-a,e),(a,-a,e),(a,a,e),(-a,a,e),(0,0,e+h)]; return V,[np.array([(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),np.array([(4,5,8),(5,6,8),(6,7,8),(7,4,8)])]
def rope(g,x0,x1,y,z,r=.07,sag=.22,mat='straw',paper='paper',n=5):
    t=np.linspace(0,1,90); P=np.stack([x0+(x1-x0)*t,np.full(90,y),z-sag*4*t*(1-t)],1); sc=.62+.38*np.sin(PI*t)**.7
    for k in range(3): a=t*(x1-x0)/r*.62+k*2*PI/3; Q=P.copy(); Q[:,1]+=np.cos(a)*r*.55*sc; Q[:,2]+=np.sin(a)*r*.55*sc; g.sweep(mat,Q,circ(r*.62,9),scale=sc)
    for i in range(n):
        u=(i+1)/(n+1); p=np.array([x0+(x1-x0)*u,y-r*.6,z-sag*4*u*(1-u)-r*.7]); w=.105
        for s,k in enumerate(range(4)): q=p+np.array([(-1)**s*w*.30+.03*s,-.012*s,-.155*s-.09]); g.box(paper,q,(w,.004,.185),b=.001,roll=(-1)**s*13,pitch=4)
        if i<n-1: u+=.5/(n+1); p=np.array([x0+(x1-x0)*u,y,z-sag*4*u*(1-u)-r]); g.lathe(mat,[(.018,0),(.030,-.03),(.024,-.06),(.060,-.24),(.070,-.36),(.0,-.36)][::-1],14,p)
# ================================================================ stone lantern
def _hex(g,mat,lv,n=6,lift=0.,m=48,rot=0.):
    """rings (radius, z) of a polygon with n sides; lift bends the corners up"""
    a=np.arange(m)*2*PI/m+rot; k=PI/n; q=(a-rot)%(2*k)-k; rr=math.cos(k)/np.cos(q); co=(np.abs(q)/k)**5; V=[]; mx=max(r for r,_ in lv)
    for r,z in lv: V+=list(np.stack([r*rr*np.cos(a),r*rr*np.sin(a),z+lift*co*(r/mx)**4],1))
    L=len(lv); i,j=np.meshgrid(np.arange(L-1),np.arange(m),indexing='ij'); i,j=i.ravel(),j.ravel(); V=np.array(V); F=np.stack([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j],1); V=np.vstack([V,V[:m].mean(0),V[-m:].mean(0)]); q=np.arange(m); g.add(mat,V,[F,np.stack([(q+1)%m,q,np.full(m,L*m)],1),np.stack([(L-1)*m+q,(L-1)*m+(q+1)%m,np.full(m,L*m+1)],1)])
def lantern(g,s=1.,lit='flame',st='stone'):
    """about 2.0 m tall at s=1"""
    with g.push(sc=s):
        _hex(g,st,[(.40,-.25),(.40,.10),(.385,.13),(.33,.16),(.30,.24),(.22,.27)]); g.lathe(st,[(.155,.24),(.165,.29),(.135,.33),(.122,.40),(.118,.62),(.150,.645),(.155,.68),(.150,.71),(.118,.735),(.120,.95),(.135,1.02),(.17,1.06)],28); _hex(g,st,[(.17,1.03),(.27,1.10),(.325,1.17),(.33,1.23),(.31,1.25),(.24,1.26)])
        _hex(g,st,[(.215,1.25),(.225,1.255),(.225,1.31),(.205,1.315)]); _hex(g,st,[(.205,1.555),(.225,1.56),(.225,1.61),(.20,1.615)]); _hex(g,lit,[(.165,1.30),(.168,1.32),(.168,1.55),(.165,1.57)])
        for i in range(6): a=i*PI/3; g.box(st,(.198*math.cos(a),.198*math.sin(a),1.435),(.050,.062,.27),b=.006,yaw=math.degrees(a)); a+=PI/6; g.box(st,(.170*math.cos(a),.170*math.sin(a),1.435),(.018,.014,.25),b=.002,yaw=math.degrees(a)); g.box(st,(.170*math.cos(a),.170*math.sin(a),1.435),(.018,.2,.014),b=.002,yaw=math.degrees(a))
        _hex(g,st,[(.20,1.60),(.40,1.625),(.445,1.645),(.45,1.69),(.36,1.735),(.24,1.80),(.14,1.865),(.095,1.885)],lift=.10); g.lathe(st,[(.09,1.87),(.115,1.90),(.10,1.93),(.055,1.945),(.085,1.985),(.092,2.03),(.070,2.085),(.03,2.125),(.004,2.16)],24)
# ================================================================ cherry tree
def tree(seed,H=6.5,spread=1.,flowers=52000,size=.040,levels=5,lean=(0,0),trunk=.26,hd=False,first=1.7,droop=.0,limbs=4,puff=.10):
    r=np.random.default_rng(seed); g=G(); tips=[]; k=H/6.5
    def grow(p,d,rad,L,lv):
        n=max(4,int(L/(.16*k if lv<3 else .09*k))); st=L/n; P=[p]; D=[d]; w=(.10,.16,.20,.22,.24,.26)[min(lv,5)]
        for i in range(n):
            t=np.array([0,0,(.05,.035,.012,-.004-droop,-.012-droop,-.02-droop*1.5)[min(lv,5)]]); d=d+r.normal(size=3)*w*.55+t; d/=np.linalg.norm(d); p=p+d*st; P.append(p); D.append(d)
        P=np.array(P); q=np.linspace(0,1,n+1); e=(.72,.60,.52,.45,.4,.35)[min(lv,5)]; sc=1-(1-e)*q
        if lv==0: sc*=1+.55*np.exp(-q*n*st/(.28*k))
        g.sweep('bark',P,circ(rad,(18,12,9,6,5,4)[min(lv,5)]),scale=sc,up=(.31,.21,.93) if abs(d[2])<.9 else (1,.1,0),cap=lv>3)
        if lv>=levels-2: tips.append((P,D,lv))
        if lv>=levels: return
        nc=(limbs,4,4,4,3)[lv]; a0=r.uniform(0,2*PI)
        for c in range(nc):
            end=c<2 if lv else True; u=1. if end else r.uniform(.30,.92); i=min(int(u*n),n); b=D[i]; x=np.cross(b,(0.3,.5,.81)); x/=np.linalg.norm(x); y=np.cross(b,x); a=a0+c*2*PI/nc+r.normal()*.35; an=math.radians((r.uniform(42,66) if lv==0 else r.uniform(20,40) if end else r.uniform(38,66))*(spread if lv<2 else 1)); nd=b*math.cos(an)+(x*math.cos(a)+y*math.sin(a))*math.sin(an)
            if lv<3 and nd[2]<.05: nd[2]=.05+r.random()*.15
            nd/=np.linalg.norm(nd); grow(P[i],nd,rad*sc[i]*(r.uniform(.62,.80) if end else r.uniform(.42,.58)),L*(r.uniform(.95,1.35) if lv==0 else r.uniform(.62,.86)),lv+1)
    d=np.array([lean[0],lean[1],1.]); grow(np.zeros(3),d/np.linalg.norm(d),trunk*k,first*k,0)
    ln=np.array([len(P) for P,_,_ in tips])*np.array([{levels:1.,levels-1:.8}.get(l,.35) for *_,l in tips]); per=5; nc=flowers//per; pick=r.choice(len(tips),nc,p=ln/ln.sum()); C=np.empty((nc,3)); 
    for m,i in enumerate(pick): P=tips[i][0]; u=r.random()*(len(P)-1); j=int(u); C[m]=P[j]+(P[min(j+1,len(P)-1)]-P[j])*(u-j)
    C+=r.normal(size=(nc,3))*puff*k*.62; dirs=r.normal(size=(nc,per,3)); dirs/=np.linalg.norm(dirs,axis=2)[...,None]; dirs[...,2]-=.15; c=(C[:,None]+dirs*size*1.35).reshape(-1,3); return g,flowerset(r,c,dirs.reshape(-1,3),size,hd,np.repeat(r.random(nc),per))
def flowerset(r,c,ax,size,hd=False,tone=None):
    """five-petal flowers: centres c, facing ax"""
    m=len(c); ax=ax/np.linalg.norm(ax,axis=1)[:,None]; h=r.normal(size=(m,3)); x=np.cross(ax,h); x/=np.linalg.norm(x,axis=1)[:,None]; y=np.cross(ax,x); s=size*r.uniform(.75,1.2,m); cup=r.uniform(.12,.55,m); T=[];tp=[]
    pr=[(0,0,0),(.55,-.40,.42),(1.,-.16,.85),(.90,0,.75),(1.,.16,.85),(.55,.40,.42)] if hd else [(0.02,0,0),(.62,-.45,.5),(1.,0,1.),(.62,.45,.5)]
    for k in range(5):
        a=k*2*PI/5; 
        for u,v,z in pr: T.append((u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a),z)); tp.append(u)
    T=np.array(T); q=len(pr); V=c[:,None]+s[:,None,None]*(T[None,:,0,None]*x[:,None]+T[None,:,1,None]*y[:,None]+(T[None,:,2,None]*cup[:,None,None])*ax[:,None]); k=len(T); f=np.array([[i*q,i*q+1,i*q+2,i*q+3] for i in range(5)]+([[i*q,i*q+3,i*q+4,i*q+5] for i in range(5)] if hd else [])); F=(np.arange(m)[:,None,None]*k+f[None]).reshape(-1,4); t=r.random(m)*.6+(.4*tone if tone is not None else .4*r.random(m)); return V.reshape(-1,3),F,np.repeat(t,k),np.tile(tp,m)
def plant(name,t,mats,link=True):
    g,(V,F,rn,pt)=t; o=g.flush(name,mats,smooth=0,link=link); return o+[mesh(name+'_fl',V,F,mats['blossom'],smooth=False,attrs={'rnd':rn,'pt':pt},link=link)]
# ================================================================ rocks
def rock(seed,flat=.7,n=64):
    r=np.random.default_rng(seed); a,b=n,int(n*1.5); u=np.linspace(.001,PI-.001,a); w=np.linspace(0,2*PI,b,endpoint=False); U,W=np.meshgrid(u,w,indexing='ij'); L=np.stack([np.sin(U)*np.cos(W),np.sin(U)*np.sin(W),np.cos(U)],-1).reshape(-1,3); R=np.full(len(L),1e9)
    for _ in range(15): d=r.normal(size=3); d/=np.linalg.norm(d); k=L@d; R=np.minimum(R,np.where(k>.05,r.uniform(.66,1.)/np.maximum(k,.05),1e9))
    V=L*np.minimum(R,1.45)[:,None]; V*=1+.16*J.fbmv(V[:,0]*2.+V[:,2]*1.7,V[:,1]*2.-V[:,2]*1.3,seed,6)[:,None]; V[:,2]*=flat; i,j=np.meshgrid(np.arange(a-1),np.arange(b),indexing='ij'); i,j=i.ravel(),j.ravel(); return V,np.stack([i*b+j,(i+1)*b+j,(i+1)*b+(j+1)%b,i*b+(j+1)%b],1)
# ================================================================ Mount Fuji
def fuji(H=850.,loc=(0,4800,0),R=4050.,nr=620,na=1500,arc=(-PI*.98,-PI*.02)):
    r=np.concatenate([np.linspace(0,60,16,endpoint=False),60*np.exp(np.linspace(0,math.log(R/60),nr-16))]); a=np.linspace(*arc,na); Rr,A=np.meshgrid(r,a,indexing='ij'); k=H/850.; q=Rr/k; h=np.exp(-q/1330.); h=np.where(q<62,np.exp(-62/1330.)-.010*(1-(q/62)**2),h); x,y=np.cos(A),np.sin(A)
    lr=np.log(q+90); g1=J.ridv(x*7+lr*.8,y*7+lr*.5,5,5).reshape(h.shape); g2=J.ridv(x*19+lr*1.6,y*19-lr*.9,15,6).reshape(h.shape); f=J.fbmv(q*x*.011,q*y*.011,25,7).reshape(h.shape); am=np.clip((q-40)/500,0,1)*np.exp(-q/2600); Z=h*850+am*(34*(g1-.45)+17*(g2-.45)+16*f)+(q<90)*7*J.fbmv(x*3,y*3,33,4).reshape(h.shape); Z=np.where(q>2500,Z*(1-sm(2500,3900,q)),Z)*k-5
    V=np.stack([Rr*x+loc[0],Rr*y+loc[1],Z+loc[2]],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(len(r)-1),np.arange(na-1),indexing='ij'); i,j=i.ravel(),j.ravel(); F=np.stack([i*na+j,(i+1)*na+j,(i+1)*na+j+1,i*na+j+1],1)
    n=N('fuji'); P=n.pos(); g=n.n('NewGeometry'); z=n.xyz(P)[2]; gu=n.attr('gully'); nn=n.nz(P,.012,8,.6); fi=n.nz(P,.05,6,.6); line=n.add(n.add(n.m_('DIVIDE',z,H),n.mul(n.sub(gu,.45),-.42)),n.mul(n.sub(nn,.5),.22)); sn=n.rng(line,.50,.60); rockc=n.mix(n.rng(fi,.3,.7),lin('#2A2A38'),lin('#574D57')); low=n.rng(n.m_('DIVIDE',z,H),.42,.20); rockc=n.mix(low,rockc,n.mix(n.rng(fi,.35,.65),lin('#16241F'),lin('#2C3D2C'))); c=n.mix(sn,rockc,lin('#EEF2FA')); m=n.done(n.bsdf(Base_Color=c,Roughness=.85,Specular_IOR_Level=.15,Normal=n.bump(fi,9.,.5)))
    return mesh('Fuji',V,F,m,attrs={'gully':(g1*.55+g2*.45).ravel()})
def hills(y,h,seed,col=('#0F1F17','#2B4028'),x0=-4200,x1=4200,f=.0011,tree=7.,base=.18,depth=420,nx=2600,ny=60,gap=None):
    """a tree covered ridge"""
    x=np.linspace(x0,x1,nx); v=np.linspace(0,1,ny); X,W=np.meshgrid(x,v,indexing='ij'); t=np.sin(W*PI*.5)**1.0; e=(base+(1-base)*np.clip(J.fbmv(X*f,np.full(X.shape,seed*1.7),seed,5).reshape(X.shape)*1.1+.45,0,1.3)); 
    if gap: e*=1-gap[2]*np.exp(-((X-gap[0])/gap[1])**2)
    Z=h*e*t; Z+=t**.3*(h*.10*(J.ridv(X*f*5,W*2.2,seed+9,5).reshape(X.shape)-.45)+tree*(J.fbmv(X*.045,W*depth*.045,seed+19,3,.7).reshape(X.shape)*1.1+.3)); Z-=3*(W==0); V=np.stack([X,y+W*depth,Z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij'); i,j=i.ravel(),j.ravel(); F=np.stack([i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1],1)
    n=N(f'hill{seed}'); P=n.pos(); c=n.mix(n.rng(n.nz(P,.05,6,.65),.35,.65),lin(col[0]),lin(col[1])); return mesh('Hill',V,F,n.done(n.bsdf(Base_Color=c,Roughness=.95,Specular_IOR_Level=.1,Normal=n.bump(n.nz(P,.16,4,.7),5.,.9))))
# ================================================================ temple roofs
def roof(g,ex,ey,tx,ty,z,H,lift,tile='tile',edge='edge',pitch=.27,rr=.045,soffit='verm',bx=None,by=None,raft=.26,a=.42,rv=16,gold='gold'):
    """tiled roof, curved up at the corners. e = eave half sizes, t = top half sizes, b = wall half sizes"""
    def at(sd,s,v):
        E,O,T,OT=(ex,ey,tx,ty) if sd%2==0 else (ey,ex,ty,tx); x=s*(E*(1-v)+T*v); o=O*(1-v)+OT*v; zz=z+H*(a*v+(1-a)*v*v)+lift*np.abs(s)**3.4*(1-v)**1.6; o=o+lift*.35*np.abs(s)**4*(1-v)**2; return x,o,zz
    def turn(sd,x,o,zz): return np.stack([(x,o,-x,-o)[sd],(-o,x,o,-x)[sd],zz],-1)
    for sd in range(4):
        E=ex if sd%2==0 else ey; n=int(2*E/pitch)*8+1; s=np.linspace(-1,1,n); v=np.linspace(0,1,rv); S,Vv=np.meshgrid(s,v,indexing='ij'); x,o,zz=at(sd,S,Vv); d=x/pitch-np.round(x/pitch); rib=rr*np.sqrt(np.maximum(0,1-(d/.27)**2)); zz=zz+rib+.03*((Vv*(rv-1)*.5)%1.<.01); V=turn(sd,x,o,zz).reshape(-1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(rv-1),indexing='ij'); i,j=i.ravel(),j.ravel(); g.add(tile,V,np.stack([i*rv+j,(i+1)*rv+j,(i+1)*rv+j+1,i*rv+j+1],1))
        m=61; s=np.linspace(-1,1,m); x,o,zz=at(sd,s,np.zeros(m)); P=turn(sd,x,o-.02,zz-.075); g.sweep(edge,P,[(-.05,-.055),(.05,-.055),(.05,.06),(-.05,.06)]); g.sweep(gold,turn(sd,x,o-.10,zz-.17),[(-.035,-.03),(.035,-.03),(.035,.03),(-.035,.03)])
        k=int(E/pitch)
        for q in range(-k,k+1): xx=q*pitch; x1,o1,z1=at(sd,np.array([xx/E]),np.zeros(1)); p=turn(sd,x1,o1,z1)[0]; g.box(tile,p+np.array([0,0,.012]),(.10,.10,.10),b=.045,yaw=90*sd)
        if bx:
            Bw,Bo=(bx,by) if sd%2==0 else (by,bx); k=int((E-.12)/raft); O=ey if sd%2==0 else ex
            for q in range(-k,k+1):
                xx=q*raft; s0=xx/E; _,o1,z1=at(sd,np.array([s0]),np.zeros(1)); o1=o1[0]-.10; z1=z1[0]-.24; o0=max(Bo-.1,abs(xx)-(E-Bw)*0+0 if abs(xx)>Bw else Bo-.1); o0=min(o0,o1-.05); z0=z1+.12*(o1-o0)*.55; c=turn(sd,np.array([xx]),np.array([(o0+o1)/2]),np.array([(z0+z1)/2]))[0]; L=math.hypot(o1-o0,z1-z0); g.box(soffit,c,(.075,L,.095),b=.008,yaw=90*sd,pitch=math.degrees(math.atan2(z0-z1,o1-o0)))
                g.box(gold,turn(sd,np.array([xx]),np.array([o1+.004]),np.array([z1]))[0],(.066,.012,.085),b=.003,yaw=90*sd)
            s=np.linspace(-1,1,25); v=np.linspace(0,1,2); S,Vv=np.meshgrid(s,v,indexing='ij'); x,o,zz=at(sd,S,np.zeros_like(S)); x=x*(1-Vv)+np.clip(x,-Bw,Bw)*Vv; o=(o-.06)*(1-Vv)+(Bo-.1)*Vv; zz=zz-.13+Vv*.28; i=np.arange(24); g.add('white',turn(sd,x,o,zz).reshape(-1,3),np.stack([i*2,i*2+1,i*2+3,i*2+2],1))
        v=np.linspace(0,1,22); x,o,zz=at(sd,np.ones(22),v); P=turn(sd,x,o,zz+.09); P[0]+=(P[0]-P[1])*.35+np.array([0,0,.05]); g.sweep(tile,P,circ(.10,10),scale=np.linspace(1.,.85,22)); g.sweep(tile,P[3:]+np.array([0,0,.12]),circ(.065,8)); g.lathe(tile,[(.0,-.13),(.12,-.10),(.14,.02),(.10,.13),(.03,.24),(0,.30)],12,P[3]+np.array([0,0,.14]))
def wallbox(g,b,z,h,cols=4,red='verm',lit='window',door=True,by=None):
    by=by or b; g.box('white',(0,0,z+h/2),(2*b-.10,2*by-.10,h),b=.01)
    for sd in range(4):
        W,O=(b,by) if sd%2==0 else (by,b); T=lambda x,o,zz: ((x,o,-x,-o)[sd],(-o,x,o,-x)[sd],zz); n=cols if sd%2==0 else max(2,int(round(cols*by/b))); xs=np.linspace(-W,W,n)
        for x in xs: g.lathe(red,[(.105,0),(.105,h)],16,T(x,O,z))
        for zz,t in ((z+.06,.12),(z+h*.26,.07),(z+h*.80,.10),(z+h-.05,.13)): g.box(red,T(0,O+.01,zz),(2*W+.16,.13,t),b=.012,yaw=90*sd)
        for q in range(n-1):
            x=(xs[q]+xs[q+1])/2; w=xs[q+1]-xs[q]-.26
            if q==(n-2)/2 and door:
                g.box('dark',T(x,O-.03,z+h*.40),(w,.06,h*.74),b=.01,yaw=90*sd); [g.box('gold',T(x+a*w*.25,O+.01,z+h*c),(w*.34,.02,.035),b=.004,yaw=90*sd) for a in (-1,1) for c in (.15,.42,.68)]; g.box(red,T(x,O+.012,z+h*.40),(.05,.03,h*.74),b=.004,yaw=90*sd)
            else:
                g.box(lit,T(x,O-.035,z+h*.53),(w*.86,.05,h*.44),b=.004,yaw=90*sd); m=max(5,int(w*.86/.10)); [g.box('green',T(x-w*.43+w*.86*(i+.5)/m,O+.0,z+h*.53),(.032,.035,h*.46),b=.006,yaw=90*sd) for i in range(m)]; [g.box(red,T(x,O+.005,z+h*c),(w*.92,.05,.045),b=.006,yaw=90*sd) for c in (.30,.76)]
def brackets(g,b,z,out,h,by=None,red='verm',n=4):
    by=by or b
    for l in range(3):
        o=out*(l+1)/3; zz=z+h*(l+.5)/3
        for sd in range(4):
            W,O=(b,by) if sd%2==0 else (by,b); T=lambda x,oo,q: ((x,oo,-x,-oo)[sd],(-oo,x,oo,-x)[sd],q); g.box(red,T(0,O+o-.05,zz+h*.09),(2*(W+o)-.1,.10,h*.13),b=.01,yaw=90*sd); m=(n-1)*2+1; xs=np.linspace(-W-o*.6,W+o*.6,m+2)
            for x in xs: g.box('gold' if l==2 else red,T(x,O+o-.02,zz-h*.05),(.15,.17,h*.15),b=.02,yaw=90*sd)
            for x in np.linspace(-W,W,n): g.box(red,T(x,O+o/2,zz-h*.02),(.11,o+.16,h*.14),b=.015,yaw=90*sd)
def rail(g,b,z,by=None,red='verm',h=.42):
    by=by or b
    for sd in range(4):
        W,O=(b,by) if sd%2==0 else (by,b); T=lambda x,o,zz: ((x,o,-x,-o)[sd],(-o,x,o,-x)[sd],zz); [g.box(red,T(0,O,z+h*c),(2*W+e,.05,.05),b=.012,yaw=90*sd) for c,e in ((.18,0),(.56,.1),(1.,.34))]; [g.box(red,T(x,O,z+h*.5),(.06,.06,h),b=.01,yaw=90*sd) for x in np.linspace(-W,W,7)]
def pagoda(g,tiers=5,s=1.):
    with g.push(sc=s):
        g.box('stone',(0,0,.25),(7.6,7.6,.9),b=.05); g.box('stone',(0,0,.78),(6.6,6.6,.22),b=.04); [g.box('stone',(0,-3.6-.32*i,.70-.17*i),(1.9,.36,.17),b=.02) for i in range(5)]; z=.89
        for i in range(tiers):
            b=2.35-.235*i; e=b+2.05-.09*i; h=(2.15 if i==0 else 1.32-.05*i); 
            if i: g.box('verm',(0,0,z+.05),(2*b+1.15,2*b+1.15,.11),b=.02); rail(g,b+.50,z+.10); z+=.10
            wallbox(g,b,z,h); z+=h; brackets(g,b,z,.80-.05*i,.62); z+=.60; H=1.05 if i<tiers-1 else 1.95; tp=2.35-.235*(i+1)+.35 if i<tiers-1 else .32; roof(g,e,e,tp,tp,z-.05,H,.46,bx=b+.7,by=b+.7); z+=H-.06
        g.box('bronze',(0,0,z+.18),(.85,.85,.42),b=.03); g.lathe('bronze',[(.42,.38),(.40,.52),(.26,.66),(.10,.72),(.30,.80),(.36,.90),(.12,.96),(.055,1.0),(.05,5.6)],24,(0,0,z)); [g.lathe('bronze',[(.10,-.02),(r,-.045),(r+.03,0),(r,.045),(.10,.02)],28,(0,0,z+1.25+k*.33)) for k,r in enumerate(np.linspace(.42,.26,9))]
        [g.sweep('bronze',[(math.cos(a)*(.05+.20*math.sin(t*PI)),math.sin(a)*(.05+.20*math.sin(t*PI)),z+4.25+t*.75) for t in np.linspace(0,1,12)],circ(.02,6)) for a in np.arange(4)*PI/2]; g.lathe('bronze',[(.0,5.0),(.12,5.08),(.13,5.18),(.05,5.30),(.11,5.42),(.12,5.5),(.05,5.65),(.0,5.85)],18,(0,0,z)); return z*s
def hall(g):
    """shrine hall, front to -Y"""
    g.box('stone',(0,0,.2),(11.,8.4,.7),b=.05); g.box('wood',(0,0,.80),(9.6,7.,.22),b=.02); [g.box('stone',(0,-4.35-.34*i,.45-.18*i),(3.4,.4,.18),b=.02) for i in range(3)]; z=.92; wallbox(g,3.9,z,2.7,cols=6,by=2.6,door=False); brackets(g,3.9,z+2.7,.7,.5,by=2.6,n=6); rail(g,4.65,z,by=3.35,h=.6)
    roof(g,6.3,5.2,3.1,1.35,z+3.15,1.75,.55,bx=4.5,by=3.2); roof(g,3.4,1.65,2.9,.16,z+4.85,1.6,.22,bx=2.9,by=1.2); g.sweep('tile',[(x,0,z+6.55+.16*abs(x/3.1)**3) for x in np.linspace(-3.15,3.15,21)],[(-.16,-.12),(.16,-.12),(.12,.30),(-.12,.30)])
    for q in (-1,1): [g.box('gold',(q*3.05,0,z+6.95+.2*k),(.10,.34-.08*k,.2),b=.02) for k in range(3)]
# ================================================================ person with an umbrella (seen from behind)
def person(g,umb=True):
    g.M.append(g.M[-1]@np.diag([1.,.74,1.,1.])); L=g.lathe
    L('kimono',[(.165,.07),(.205,.10),(.200,.35),(.185,.65),(.172,.90),(.160,1.0),(.158,1.12),(.180,1.26),(.190,1.34),(.150,1.41),(.065,1.45)],36); L('obi',[(.160,.96),(.176,.97),(.178,1.19),(.165,1.20)],36); L('skin',[(.048,1.40),(.045,1.50)],14); g.M.pop()
    g.box('obi',(0,-.150,1.10),(.24,.10,.20),b=.045); g.box('obi',(0,-.135,.93),(.15,.05,.22),b=.02); L('hair',[(0,1.47),(.06,1.485),(.088,1.54),(.094,1.60),(.082,1.665),(.045,1.705),(0,1.715)],24,(0,.01,0)); L('hair',[(0,-.05),(.045,-.03),(.052,.01),(.03,.05),(0,.06)],18,(0,-.085,1.655)); g.box('gold',(0,-.10,1.70),(.12,.008,.008),b=.002,roll=18)
    for s in (-1,1):
        up=s>0 and umb; a=np.array([s*.165,0,1.34]); b=np.array([s*.235,.02,1.12]) if up else np.array([s*.245,-.01,1.08]); c=np.array([s*.12,.14,1.22]) if up else np.array([s*.22,.10,.90]); g.sweep('kimono',[a,(a+b)/2+np.array([s*.02,0,0]),b],circ(.065,12)); g.sweep('kimono',[b,(b+c)/2,c],circ(.062,12)); g.box('kimono',(b+c)/2+np.array([0,0,-.23]),(.045,.23,.44),b=.02,yaw=s*(38 if up else 10),roll=-s*3); g.box('geta',(s*.07,.0,.045),(.085,.22,.03),b=.01); g.box('geta',(s*.07,.05,.015),(.08,.03,.04),b=.004); g.box('white',(s*.07,0,.075),(.075,.19,.05),b=.02)
    if umb:
        with g.push((.10,.09,1.18),pitch=8,roll=-7):
            g.lathe('bamboo',[(.011,-.10),(.011,.98)],10); n=36; R=.66; a=np.arange(n*2)*PI/n; rr=[.03,.12,.30,.40,.50,R]; V=[]; 
            for k,q in enumerate(rr): e=np.where(np.arange(n*2)%2,.988,1.); V+=list(np.stack([q*e*np.cos(a),q*e*np.sin(a),.95-.24*(q/R)**1.25-(np.arange(n*2)%2)*.010*(q/R)],1))
            V=np.array(V); m=n*2
            for k in range(len(rr)-1): j=np.arange(m); g.add('umbw' if k==3 else 'umb',V[k*m:(k+2)*m],np.stack([j,(j+1)%m,m+(j+1)%m,m+j],1))
            g.lathe('hair',[(.05,.925),(.045,.97),(.02,1.0),(0,1.01)],14)
            for i in range(0,n,1): q=i*2*PI/n; g.sweep('bamboo',[(u*math.cos(q),u*math.sin(q),.938-.24*(u/R)**1.25) for u in (.03,.3,R*.99)],circ(.0035,4),cap=False)
# ================================================================ small plants
def fern(seed,n=11,L=.55):
    r=np.random.default_rng(seed); V=[];F=[];R=[]
    for i in range(n):
        a=i*2*PI/n+r.normal()*.25; l=L*r.uniform(.7,1.15); up=r.uniform(.55,1.); m=17; t=np.linspace(0,1,m); P=np.stack([t*l*.9,np.zeros(m),l*(up*t-1.05*up*t**2.3)+.02],1); w=.17*l*np.sin(PI*np.clip(t*.92+.08,0,1))**.8; tone=r.random()
        for k in range(1,m):
            for s in (-1,1): p=P[k]; q=len(V); e=np.array([.045*l,s*w[k],-.10*w[k]]); d=np.array([.030*l,0,0]); V+=[p-d*.5,p+e*.5-d*.55+(0,0,.012*l),p+e,p+e*.5+d*.55+(0,0,.012*l)]; F.append((q,q+1,q+2,q+3) if s>0 else (q+3,q+2,q+1,q)); R+=[tone*.7+.3*r.random()]*4
        c,s_=math.cos(a),math.sin(a); k0=len(V)-(m-1)*8; Z=np.array(V[k0:]); Z=np.stack([Z[:,0]*c-Z[:,1]*s_,Z[:,0]*s_+Z[:,1]*c,Z[:,2]],1); V[k0:]=list(Z)
    return np.array(V),np.array(F),np.array(R)
def leafball(seed,n=2600,size=.07,flat=.75,shell=.55):
    r=np.random.default_rng(seed); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; c=d*(shell+(1-shell)*r.random(n)[:,None]**.5)*(1+.35*J.fbmv(d[:,0]*2+d[:,2],d[:,1]*2-d[:,2],seed,3)[:,None]); c[:,2]*=flat; ax=d+r.normal(size=(n,3))*.7+np.array([0,0,.5]); ax/=np.linalg.norm(ax,axis=1)[:,None]; h=r.normal(size=(n,3)); x=np.cross(ax,h); x/=np.linalg.norm(x,axis=1)[:,None]; y=np.cross(ax,x); s=size*r.uniform(.6,1.3,n)[:,None]; V=np.stack([c-x*s,c-y*s*.42+ax*s*.12,c+x*s,c+y*s*.42+ax*s*.12],1).reshape(-1,3); return V,np.arange(4*n).reshape(-1,4),np.repeat(r.random(n),4)
def grass(seed,n=70,h=.16,rad=.16):
    r=np.random.default_rng(seed); a=r.uniform(0,2*PI,n); q=rad*np.sqrt(r.random(n)); b=np.stack([q*np.cos(a),q*np.sin(a),np.zeros(n)],1); t=r.uniform(0,2*PI,n); d=np.stack([np.cos(t),np.sin(t),np.zeros(n)],1); w=np.stack([-np.sin(t),np.cos(t),np.zeros(n)],1)*.0035; H=h*r.uniform(.5,1.2,n)[:,None]; z=np.array([0,0,1.]); V=np.stack([b-w,b+w,b+w*.7+d*H*.22+z*H*.62,b-w*.7+d*H*.22+z*H*.62,b+d*H*.62+z*H*.95],1).reshape(-1,3); i=np.arange(n)*5; return V,[np.stack([i,i+1,i+2,i+3],1),np.stack([i+3,i+2,i+4],1)],np.repeat(r.random(n),5)
def slabs(g,mat,x0,x1,y0,y1,zf,sx=.62,sy=.44,gap=.018,seed=0,cx=lambda y:0.,h=.12):
    r=np.random.default_rng(seed); y=y0
    while y<y1:
        d=sy*r.uniform(.75,1.35); x=x0-r.uniform(0,.3)
        while x<x1:
            w=sx*r.uniform(.65,1.45); a,b=max(x,x0),min(x+w,x1)
            if b-a>.12: g.box(mat,((a+b)/2+cx(y+d/2),y+d/2,zf(y+d/2)-h/2+r.normal()*.004),(b-a-gap,d-gap,h),b=.014,yaw=r.normal()*.35,pitch=r.normal()*.25,roll=r.normal()*.25)
            x+=w
        y+=d
def petals_ground(r,X,Y,Z,s=.016):
    n=len(X); a=r.uniform(0,2*PI,n); c,q=np.cos(a),np.sin(a); s=s*r.uniform(.7,1.3,n); T=np.array([(-1,0,0),(0,-.62,.25),(1,0,.1),(0,.62,.25)]); V=np.stack([X[:,None]+s[:,None]*(T[:,0]*c[:,None]-T[:,1]*q[:,None]),Y[:,None]+s[:,None]*(T[:,0]*q[:,None]+T[:,1]*c[:,None]),Z[:,None]+s[:,None]*T[:,2]*r.uniform(.2,1.6,n)[:,None]+.004],-1).reshape(-1,3); return V,np.arange(4*n).reshape(-1,4),np.repeat(r.random(n),4)
def ground(name,x0,x1,y0,y1,fn,mat,nx=300,ny=400,pow=1.):
    x=np.linspace(x0,x1,nx); y=np.linspace(y0,y1,ny); X,Y=np.meshgrid(x,y,indexing='ij'); Z=fn(X,Y); V=np.stack([X,Y,Z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij'); i,j=i.ravel(),j.ravel(); return mesh(name,V,np.stack([i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1],1),mat)
