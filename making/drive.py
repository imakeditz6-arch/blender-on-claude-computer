"""Runs inside the desktop Blender: plays real mouse and keyboard events and records the screen, one picture per video frame."""
import sys; sys.path.insert(0,'/home/user/bl40py')
import bpy,time,json,os,math,numpy as np,traceback
from mathutils import Vector,Quaternion,Matrix
from bpy_extras.view3d_utils import location_3d_to_region_2d as l2r
FB=os.environ['FB']; OUT=os.environ['OUT']; STEP=int(os.environ.get('STEP',1)); FR,TO=int(os.environ.get('FR',0)),int(os.environ.get('TO',10**6)); os.makedirs(OUT,exist_ok=True)
class D:
    def __init__(s): s.x,s.y=900.,500.; s.f=0; s.log=[]; s.key=''; s.keyt=0; s.btn=0; s.snd=[]
    # ------------------------------------------------ screen and events
    @property
    def win(s): return bpy.context.window_manager.windows[0]
    def area(s,t='VIEW_3D'): return next(a for a in s.win.screen.areas if a.type==t)
    def reg(s,t='VIEW_3D',r='WINDOW'): return next(q for q in s.area(t).regions if q.type==r)
    @property
    def rv(s): return s.area().spaces.active.region_3d
    def ev(s,t,v='PRESS',u='',**k): s.win.event_simulate(type=t,value=v,x=int(s.x),y=int(s.y),**({'unicode':u} if u else {}),**k)
    def tap(s,t,label=None,u='',**k):
        s.ev(t,'PRESS',u,**k); s.ev(t,'RELEASE',**k)
        if label: s.show(label)
    def show(s,label): s.key=label; s.keyt=16; s.snd.append((s.f,'key'))
    def need(s): return s.f%STEP==0 and FR<=s.f<TO
    def shot(s):
        if not s.need(): s.log.append((s.x,1080-s.y,s.btn,s.key if s.keyt>0 else '')); s.keyt-=1; s.f+=1; return
        a=np.memmap(s.fbf,np.uint8,'r'); h=np.frombuffer(bytes(a[:100]),'>u4'); hs,w,hh,bpl,nc=int(h[0]),int(h[4]),int(h[5]),int(h[12]),int(h[19]); p=np.array(a[hs+nc*12:hs+nc*12+bpl*hh]).reshape(hh,bpl//4,4)[:,:w,:3]; np.save(f'{OUT}/{s.f:04d}.npy',p); s.log.append((s.x,1080-s.y,s.btn,s.key if s.keyt>0 else '')); s.keyt-=1; s.f+=1
    fbf=FB+'/Xvfb_screen0'
    # ------------------------------------------------ helpers (generators; every yield 1 is one video frame, yield 0 only lets Blender work)
    def scr(s,p): r=s.reg(); q=l2r(r,s.rv,Vector(p)); return q.x+r.x,q.y+r.y
    def go(s,x,y,n=6,ease=True,wob=0.):
        x0,y0=s.x,s.y; d=math.hypot(x-x0,y-y0); nx,ny=(-(y-y0)/max(d,1),(x-x0)/max(d,1))
        for i in range(1,n+1): u=i/n; e=u*u*(3-2*u) if ease else u; b=math.sin(u*math.pi)*min(d*.06,24)+wob*math.sin(u*9)*math.sin(u*math.pi); s.x,s.y=x0+(x-x0)*e+nx*b,y0+(y-y0)*e+ny*b; s.ev('MOUSEMOVE','NOTHING'); yield 1
    def click(s,b='LEFTMOUSE',n=1,**k):
        s.btn=1; s.snd.append((s.f,'click')); s.ev(b,'PRESS',**k); yield 0
        s.ev(b,'RELEASE',**k); yield 0
        for _ in range(n): yield 1
        s.btn=0
    def hold(s,n):
        for _ in range(n): yield 1
def play(gen,d,done=lambda:None):
    st={'w':0,'cap':0}
    def tick():
        try:
            if st['w']>0: st['w']-=1; return 0.0
            if st['cap']: d.shot(); st['cap']=0
            r=next(gen); r2=r<0 or (r and d.need()); st['cap']=r>0; st['w']=1 if r2 else 0; r<0 and time.sleep(.04); r2 and [a.tag_redraw() for a in d.win.screen.areas]; return 0.0
        except StopIteration: pass
        except Exception: traceback.print_exc()
        json.dump(dict(log=d.log,snd=d.snd),open(OUT+'/log.json','w')); done(); print('frames',d.f,flush=True); os._exit(0)
    bpy.app.timers.register(tick,first_interval=1.5)
KEYS={'0':'ZERO','1':'ONE','2':'TWO','3':'THREE','4':'FOUR','5':'FIVE','6':'SIX','7':'SEVEN','8':'EIGHT','9':'NINE','.':'PERIOD','-':'MINUS'}
def q_view(az,el): return (Matrix.Rotation(math.radians(az),3,'Z')@Matrix.Rotation(math.radians(90-el),3,'X')).to_quaternion()
class H(D):
    """one more layer: what a modeler does with those events"""
    def setup(s,ui=1.15,close=True):
        P=bpy.context.preferences; P.view.show_splash=False; P.view.smooth_view=0; P.view.ui_scale=ui; P.system.viewport_aa='FXAA'; P.edit.undo_steps=4
        if close:
            a=s.area('DOPESHEET_EDITOR')
            with bpy.context.temp_override(window=s.win,screen=s.win.screen,area=a,region=a.regions[-1]): bpy.ops.screen.area_close()
        v=s.area().spaces.active; v.overlay.show_stats=True; v.shading.show_cavity=True; v.shading.cavity_type='SCREEN'; v.shading.curvature_valley_factor=.6; v.clip_end=20000; v.lens=42; v.shading.show_shadows=True; v.shading.shadow_intensity=.45; bpy.context.scene.display.light_direction=(-.45,.35,.82)
    def props(s,ctx): s.area('PROPERTIES').spaces.active.context=ctx
    def look(s,loc,az,el,dist): r=s.rv; r.view_location=loc; r.view_rotation=q_view(az,el); r.view_distance=dist; r.view_perspective='PERSP'; r.update(); s.vw=[Vector(loc),az,el,dist]
    def orbit(s,loc=None,az=None,el=None,dist=None,n=8,drag=True):
        a=s.vw; b=[Vector(loc) if loc is not None else a[0],az if az is not None else a[1],el if el is not None else a[2],dist or a[3]]; x0,y0=s.x,s.y; s.btn=2 if drag else 0
        for i in range(1,n+1): u=i/n; e=u*u*(3-2*u); s.look(a[0].lerp(b[0],e),a[1]+(b[1]-a[1])*e,a[2]+(b[2]-a[2])*e,math.exp(math.log(a[3])*(1-e)+math.log(b[3])*e)); s.x,s.y=x0-(b[1]-a[1])*3.*e,y0-(b[2]-a[2])*3.*e; yield 1
        s.btn=0; s.look(*b)
    def num(s,v):
        for c in ('%.4f'%v).rstrip('0').rstrip('.'): s.ev(KEYS[c],'PRESS',c); s.ev(KEYS[c],'RELEASE'); yield 0
    def ok(s): s.snd.append((s.f,'click')); s.ev('RET','PRESS'); s.ev('RET','RELEASE'); yield 0; yield 0
    def pivot(s):
        o=bpy.context.object
        if o and o.mode=='EDIT':
            import bmesh; b=bmesh.from_edit_mesh(o.data); V=[v.co for v in b.verts if v.select]; c=sum(V,Vector())/max(len(V),1); return o.matrix_world@c
        L=bpy.context.selected_objects; return sum((q.matrix_world.translation for q in L),Vector())/max(len(L),1)
    def scale(s,k,ax='',n=5,label=None,at=None,r=None):
        """S, optional axis, drag, exact number, enter"""
        p=Vector(s.scr(s.pivot())); r=r or (170/k if k>1.6 else 150); r=max(26,min(r,240)); m=Vector((s.x,s.y))-p; m=(m.normalized() if m.length>5 else Vector((.8,.6)))*r
        if (Vector((s.x,s.y))-(p+m)).length>12: yield from s.go(p.x+m.x,p.y+m.y,max(2,n//2))
        s.tap('S',label or ('S  '+ax if ax else 'S')); yield 0
        for a in ax.replace('Shift ','').split(): s.tap(a,shift='Shift' in ax); yield 0
        yield from s.go(min(max(p.x+m.x*k,60),1540),min(max(p.y+m.y*k,60),980),n); yield from s.num(k); yield from s.ok(); yield 1
    def move(s,d,ax='Z',n=6,key='G',label=None,kw={}):
        """G / Shift D / E along an axis"""
        p=s.pivot(); D3=Vector([d if c==ax else 0 for c in 'XYZ']); a,b=Vector(s.scr(p)),Vector(s.scr(p+D3)); s.tap(key,label or f'{key}  {ax}',**kw); yield 0; yield 0
        if key!='E': s.tap(ax); yield 0
        yield from s.go(s.x+(b-a).x,s.y+(b-a).y,n); yield from s.num(d); yield from s.ok(); yield 1
    def dup(s,d,ax='X',n=7): yield from s.move(d,ax,n,'D',f'Shift D  {ax}',dict(shift=True))
    def ext(s,d,n=5): yield from s.move(d,'Z',n,'E','E')
    ROW=dict(Plane=0,Cube=1,Circle=2,Sphere=3,Ico=4,Cylinder=5,Cone=6,Torus=7,Grid=8.35); used=False
    def add(s,name,at=None,n=4):
        """Shift A, Mesh, item: picked with the mouse"""
        if at: yield from s.go(at[0],at[1],4)
        k=len(bpy.data.objects); s.tap('A','Shift A',shift=True); yield -1; yield -1; yield 1
        y=s.y-(0 if H.used else 32); yield from s.go(s.x+14,y,2 if not H.used else 1); yield -1; yield -1; yield -1; yield 1; yield from s.go(s.x+128,y,2); yield -1; yield -1; yield from s.go(s.x+4,y-24*s.ROW[name],n); yield -1; yield -1; yield 1; yield from s.click(n=0); yield -1; yield -1; H.used=True; assert len(bpy.data.objects)==k+1 and bpy.context.object.type=='MESH',name; yield 1
    def edit(s,n=1): s.tap('TAB','Tab'); yield 0; yield from s.hold(n)
    def face(s,pred,shift=False,n=3):
        """click the face whose centre is nearest to pred"""
        import bmesh; o=bpy.context.object; b=bmesh.from_edit_mesh(o.data); f=min(b.faces,key=lambda q:(o.matrix_world@q.calc_center_median()-Vector(pred)).length); yield from s.go(*s.scr(o.matrix_world@f.calc_center_median()),n); yield from s.click(n=0,**({'shift':True} if shift else {})); yield 1
    def sel(s,p,shift=False,n=3): yield from s.go(*s.scr(p),n); yield from s.click(n=0,**({'shift':True} if shift else {})); yield 1
