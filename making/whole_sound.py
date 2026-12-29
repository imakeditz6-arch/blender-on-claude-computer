"""whole_sound.py <whole.json> <film mix.wav> <out.wav>: music, clicks, then the film's own sound"""
import sys,json; H=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); E=json.load(open(sys.argv[1])); END=E['end']/30.; TOT=END+20.-16/30.
s=open(H+'/sound.py').read(); s=s[s.index("import sys"):s.index("for b,(nm,lo,hi)")].replace("'DUR=18.'","'DUR=%f'"%TOT); exec(s)
E=json.load(open(sys.argv[1])); REV=[b/30. for _,b in E['cuts']][:4]; bar=0; nb=int(END//2)
for b in range(nb):
    t0=b*2.; nm,lo,hi=CH[(b+(b//8)*0)%8]; rev=any(abs(t0-v)<.02 for v in REV); rise=any(abs(t0+2-v)<.02 for v in REV); lvl=1.
    if rev: nm,lo,hi=CH[0]
    put(music,pad((lo[1],lo[2],hi[0],hi[2]),2.7,40+b),t0-.3,.42 if rev else .30)
    for i in range(8): put(music,koto(hz(hi[PAT[(i+b)%8]]),1.6,.6,seed=b*10+i),t0+i*.25+r.normal()*.003,(.17 if i%2 else .23)*(.55 if rev else 1),-.35 if i%2 else .30)
    put(music,koto(hz(lo[2]),2.6,.5,seed=b),t0,.24)
    for a,L_ in ((0,.45),(.75,.22),(1.,.42),(1.5,.40)): put(music,bass(hz(lo[1] if a==1.5 else lo[0])*(2 if hz(lo[0])<50 else 1),L_),t0+a,.17 if b else .10)
    if rev:
        put(music,taiko(52,1.9,b,.9),t0,.55); put(fx,bell(98,5.),t0+.02,.20,.1); put(music,flute([(t0+.1,'A4'),(t0+.75,'D5'),(t0+1.9,'D5')],b),t0+.1,.070,.15); [put(music,koto(hz(q),3.,.8,seed=300+i),t0+i*.02,.26) for i,q in enumerate(('D3','A3','D4','F4','A4','D5'))]; [put(music,koto(hz(q),2.,.55,seed=90+i),t0-.50+i*.045,.05+.010*i,-.4+.08*i) for i,q in enumerate(('D4','F4','G4','A4','C5','D5','F5','G5','A5','C6','D6'))]
    elif rise:
        for i,a in enumerate(np.concatenate([np.arange(0,1.,.25),np.arange(1.,1.75,.125)])): put(music,taiko(70+i*1.5,.8,i,.7),t0+a,.09+.018*i)
        q=np.arange(int(1.9*SR))/SR; put(fx,np.stack([bp(r.normal(size=len(q)),500,7000)*(q/1.9)**2.6 for _ in (0,1)],1),t0+.05,.12)
    else:
        for a in ((0,1.) if b==0 else (0,.75,1.)): put(music,kick(),t0+a,.42)
        if b:
            for a in (.5,1.5): put(music,rim(),t0+a,.17,.1)
        for i in range(8): put(music,shaker(),t0+i*.25,(.05 if i%2 else .09),-.25)
for a,_ in E['cuts'][1:]: q=np.arange(int(.5*SR))/SR; put(fx,bp(r.normal(size=len(q))*np.sin(np.pi*q/.5)**2,400,3800),a/30.-.28,.13)
tk=open(H+'/sound.py').read(); tk=tk[tk.index("def tick(hard)"):tk.index("wet=music")]; exec(tk)
S_=space(music,1.5,3); wet=music*.80+S_*.32*np.sqrt((music**2).mean())/max(np.sqrt((S_**2).mean()),1e-9); mix=(wet+fx+space(fx,2.2,5)*.10+key)[:n]; c=END-16/30.; mix*=np.clip((c+.35-t)/.8,0,1)[:,None]**1.2; mix*=np.clip(t/.01,0,1)[:,None]; mix=np.stack([hp(mix[:,k],32) for k in (0,1)],1); g=.92/np.percentile(np.abs(mix),99.93); mix=np.tanh(mix*g*1.05)*.70
sr,f=wavfile.read(sys.argv[2]); f=f.astype(np.float64)/32768. if f.dtype==np.int16 else f.astype(np.float64); assert sr==SR; i=int(c*SR); m=min(len(f),n-i); mix[i:i+m]+=f[:m]; print('making loudness',round(float(20*np.log10(np.sqrt((mix[:i]**2).mean()))),1),'film',round(float(20*np.log10(np.sqrt((mix[i:]**2).mean()))),1),'peak',np.abs(mix).max(),'length',n/SR); mix/=max(1.,np.abs(mix).max()/.95); wavfile.write(sys.argv[3],SR,(mix*32767).astype(np.int16))
