"""Music plus mouse and keyboard sounds for the making-of, all made in code. sound.py <edl.json> <out.wav>"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); src=open(H+'/../japan/sound.py').read().split('# ------------------------------------------------------------- music')[0].replace('DUR=20.','DUR=18.'); exec(src)
E=json.load(open(sys.argv[1])); FPS=30.; key=np.zeros_like(music); r=np.random.default_rng(7)
# ---- 120 beats a minute, one chord every 2 seconds, the finished shot lands on second 16
CH=[('D',('D2','A2','D3'),('D4','F4','A4','D5','F5')),('Bb',('Bb1','F2','Bb2'),('D4','F4','Bb4','D5','F5')),('F',('F2','C3','F3'),('C4','F4','A4','C5','F5')),('C',('C2','G2','C3'),('C4','E4','G4','C5','E5')),
    ('D',('D2','A2','D3'),('D4','F4','A4','D5','A5')),('Bb',('Bb1','F2','Bb2'),('D4','F4','Bb4','D5','F5')),('Gm',('G1','D2','G2'),('D4','G4','Bb4','D5','G5')),('A',('A1','E2','A2'),('C#4','E4','A4','E5','A5'))]
NOTE['C#']=1; PAT=[0,2,1,3,2,4,3,1]
def kick(): q=np.arange(int(.32*SR))/SR; return np.sin(2*np.pi*np.cumsum(48+110*np.exp(-q/.022))/SR)*np.exp(-q/.11)+hp(r.normal(size=len(q))*np.exp(-q/.002),1500)*.12
def rim(): q=np.arange(int(.20*SR))/SR; return bp(r.normal(size=len(q))*np.exp(-q/.045),900,5200)*1.3+np.sin(2*np.pi*410*q)*np.exp(-q/.018)*.5
def shaker(): q=np.arange(int(.08*SR))/SR; return hp(r.normal(size=len(q))*np.sin(np.pi*np.clip(q/.05,0,1))**2,6200)
def bass(f,L): q=np.arange(int(L*SR))/SR; p=2*np.pi*f*q; return np.tanh(1.5*(np.sin(p)+.35*np.sin(2*p)+.12*np.sin(3*p)))*np.clip(q/.008,0,1)*np.clip((L-q)/.06,0,1)*np.exp(-q/.9)
for b,(nm,lo,hi) in enumerate(CH):
    t0=b*2.; put(music,pad((lo[1],lo[2],hi[0],hi[2]),2.7,40+b),t0-.3,.30)
    for i in range(8):
        if b==0 and i<1: pass
        put(music,koto(hz(hi[PAT[(i+b)%8]]),1.6,.6,seed=b*10+i),t0+i*.25+r.normal()*.003,(.17 if i%2 else .23)*(1.12 if b>3 else 1),-.35 if i%2 else .30)
    put(music,koto(hz(lo[2]),2.6,.5,seed=b),t0,.24)
    for a,L_ in ((0,.45),(.75,.22),(1.,.42),(1.5,.40)): put(music,bass(hz(lo[1] if a==1.5 else lo[0])*(2 if hz(lo[0])<50 else 1),L_),t0+a,.17 if b else .10)
    if b<7:
        for a in ((0,1.) if b==0 else (0,.75,1.)): put(music,kick(),t0+a,.42)
        if b>0:
            for a in (.5,1.5): put(music,rim(),t0+a,.17,.1)
        for i in range(8): put(music,shaker(),t0+i*.25,(.05 if i%2 else .09),-.25)
    else:
        for i,a in enumerate(np.concatenate([np.arange(0,1.,.25),np.arange(1.,1.75,.125)])): put(music,taiko(70+i*1.5,.8,i,.7),t0+a,.10+.020*i)
    if b in (0,4): put(music,taiko(58,1.8,b,.6),t0,.34)
q=np.arange(int(1.9*SR))/SR; put(fx,np.stack([bp(r.normal(size=len(q)),500,7000)*(q/1.9)**2.6 for _ in (0,1)],1),14.05,.13)
sc=['D4','F4','G4','A4','C5','D5','F5','G5','A5','C6','D6']
for c0 in (11.,16.): [put(music,koto(hz(s),2.,.55,seed=90+i),c0-.50+i*.045,.05+.010*i,-.4+.08*i) for i,s in enumerate(sc)]
for i,s in enumerate(('D3','A3','D4','F4','A4','D5')): put(music,koto(hz(s),3.,.8,seed=300+i),16.+i*.02,.30)
put(music,pad(('D2','D3','A3','D4','F4','A4'),3.4,77),15.8,.60); put(music,taiko(52,1.9,5,.9),16.,.62); put(fx,bell(98,5.),16.02,.26,.1); put(music,flute([(16.1,'A4'),(16.75,'D5'),(17.9,'D5')],4),16.1,.075,.15)
for a in (8.,11.,14.): q=np.arange(int(.5*SR))/SR; put(fx,bp(r.normal(size=len(q))*np.sin(np.pi*q/.5)**2,400,3800),a-.28,.10)
# ---- keyboard and mouse
def tick(hard):
    q=np.arange(int(.075*SR))/SR; f=r.uniform(.9,1.12); d=hp(r.normal(size=len(q))*np.exp(-q/.0022),1400)+.55*np.sin(2*np.pi*1950*f*q)*np.exp(-q/.004)+.8*np.sin(2*np.pi*240*f*q)*np.exp(-q/.012); u=int(.036*SR); d[u:]+=.35*hp(r.normal(size=len(q)-u)*np.exp(-q[:len(q)-u]/.0018),2200); return d*hard
def mouse(): q=np.arange(int(.05*SR))/SR; d=bp(r.normal(size=len(q))*np.exp(-q/.0012),2200,9000)*1.6; u=int(.024*SR); d[u:]+=.6*d[:len(q)-u]; return d
last=-1.
for i in E['keys']:
    a=i/FPS
    if a-last>.05: put(key,tick(r.uniform(.8,1.1)),a,.17,r.uniform(-.25,-.05)); last=a
last=-1.
for i in E['clicks']:
    a=i/FPS
    if a-last>.09: put(key,mouse(),a,.15,.3); last=a
wet=music*.80+space(music,1.5,3)*.20*np.sqrt((music**2).mean())/max(np.sqrt((space(music,1.5,3)**2).mean()),1e-9)*1.6; mix=wet+fx+space(fx,2.2,5)*.10+key
mix=mix[:n]; mix*=np.clip((18.-t)/.45,0,1)[:,None]**1.2; mix*=np.clip(t/.01,0,1)[:,None]; mix=np.stack([hp(mix[:,k],32) for k in (0,1)],1); g=.92/np.percentile(np.abs(mix),99.93); mix=np.tanh(mix*g*1.05)*.93
wavfile.write(sys.argv[2],SR,(mix*32767).astype(np.int16)); print('rms by second',[round(float(20*np.log10(np.sqrt((mix[k*SR:(k+1)*SR]**2).mean())+1e-9)),1) for k in range(18)],'peak',round(float(np.abs(mix).max()),2)); k=key[:n]; print('keys vs music dB',round(float(20*np.log10(np.abs(k).max()/np.abs(wet).max())),1))
