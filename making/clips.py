import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
d=K(); d.setup(close=False); JB=JF+'build/'
def g():
    yield 0; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc=bpy.context.scene; sc.render.fps=30; sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.frame_start,sc.frame_end=0,599; sc.view_settings.view_transform='Standard'; sc.frame_current=0; d.x,d.y=1000,560; yield 1
    v=d.area(); v.type='SEQUENCE_EDITOR'; v.spaces.active.view_type='PREVIEW'; yield -1
    R=next(q for q in v.regions if q.type=='WINDOW')
    with bpy.context.temp_override(window=d.win,screen=d.win.screen,area=v,region=R): bpy.ops.screen.area_split(direction='HORIZONTAL',factor=.40)
    yield -1; A=sorted([a for a in d.win.screen.areas if a.type=='SEQUENCE_EDITOR'],key=lambda a:a.y); lo,hi=A[0],A[1]; lo.spaces.active.view_type='SEQUENCER'; hi.spaces.active.view_type='PREVIEW'; lo.spaces.active.timeline_overlay.show_strip_source=False; d.area=lambda t='VIEW_3D',_a=d.area: (lo if t=='VIEW_3D' else _a(t)); yield -1
    se=sc.sequence_editor_create(); d.show('Video Editing'); LR=lambda: next(q for q in lo.regions if q.type=='WINDOW'); vw=LR().view2d
    def fit():
        with bpy.context.temp_override(window=d.win,screen=d.win.screen,area=lo,region=LR()): bpy.ops.sequencer.view_all()
        with bpy.context.temp_override(window=d.win,screen=d.win.screen,area=hi,region=next(q for q in hi.regions if q.type=='WINDOW')): bpy.ops.sequencer.view_all_preview()
    hold=se.sequences.new_effect('len','COLOR',8,0,frame_end=600); hold2=se.sequences.new_effect('len2','COLOR',1,0,frame_end=600); hold.mute=hold2.mute=True; yield -1; fit(); yield -1; fit(); yield -1; se.sequences.remove(hold); se.sequences.remove(hold2); yield 1; yield 1
    def drop(s,at,ch,n=7):
        """drag a new strip in from the right"""
        for q in se.sequences: q.select=(q==s)
        se.active_strip=s; x0=at+260; r=LR(); d.btn=1
        for k in range(1,n+1):
            u=k/n; u=1-(1-u)**3; s.frame_start=round(x0+(at-x0)*u)-s.frame_offset_start; X,Y=LR().view2d.view_to_region(s.frame_final_start+min(s.frame_final_duration,150)*.5,ch+.5,clip=False); d.x+=(min(max(X+r.x,60),1560)-d.x)*.8; d.y+=(min(max(Y+r.y,40),440)-d.y)*.8; yield 1
        d.btn=0; yield 1
    at=0; Q=[]
    for nm,ln in (('lake',165),('tunnel',150),('path',135),('pagoda',150)):
        d.show('Shift A'); s=se.sequences.new_image({'lake':'Lake gate','tunnel':'Gate tunnel','path':'Lantern path','pagoda':'Pagoda'}[nm],JB+f'out_{nm}/0000.png',1+len(Q)%2,at+260,fit_method='FIT'); [s.elements.append(f'{i:04d}.png') for i in range(1,ln)]; s.frame_final_duration=ln; s.color_tag='COLOR_0%d'%(1+['lake','tunnel','path','pagoda'].index(nm)*2); sc.frame_current=at+ln//3; yield from drop(s,at,1+len(Q)%2); Q.append((s,at,ln)); at+=ln
    for i,t in enumerate((.55,5.80,11.15,16.25)):
        d.show('Shift A'); s=se.sequences.new_sound(f'Voice {i+1}',JF+f'voice/line{i}.wav',5,int(t*30)+200); s.show_waveform=True; yield from drop(s,int(t*30),5,4)
    d.show('Shift A'); s=se.sequences.new_sound('Music and nature',os.environ['MUS'],6,300); s.show_waveform=True; yield from drop(s,0,6,7); yield 1; yield 1
    # ---- soft joins, then play it through
    for (a,p,n),(b,q,_) in zip(Q,Q[1:]):
        d.show('Cross'); X,Y=LR().view2d.view_to_region(q,3.5,clip=False); yield from d.go(X+lo.x,Y+lo.y,3); a.frame_final_duration=n+8; e=se.sequences.new_effect('Cross','GAMMA_CROSS',3,q,frame_end=q+8,seq1=a,seq2=b); d.btn=1; sc.frame_current=q+4; yield 1; yield 1; d.btn=0; yield 1
    d.show('Space  Play'); r=LR(); X,Y=r.view2d.view_to_region(0,7.6,clip=False); yield from d.go(X+r.x,min(Y+r.y,430),4)
    for i in range(0,600,9): sc.frame_current=i; yield 1
    yield from d.hold(3)
play(g(),d)
