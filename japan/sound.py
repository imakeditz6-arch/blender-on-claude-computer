"""Music, nature sounds and the narration, all made in code.  -> build/mix.wav"""
import numpy as np, sys
from scipy import signal; from scipy.io import wavfile
SR=48000; DUR=20.; n=int(SR*DUR); t=np.arange(n)/SR; CUT=(5.5,10.5,15.); R=np.random.default_rng(1)
music=np.zeros((n+SR*6,2)); amb=np.zeros((n+SR*6,2)); fx=np.zeros((n+SR*6,2)); vo=np.zeros((n+SR*6,2))
NOTE={k:i for i,k in enumerate(('C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'))}
hz=lambda s: 440*2**((NOTE[s[:-1]]+12*(int(s[-1])+1)-69)/12)
bp=lambda x,a,b,o=2: signal.sosfilt(signal.butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,f,o=2: signal.sosfilt(signal.butter(o,f,'low',fs=SR,output='sos'),x)
hp=lambda x,f,o=2: signal.sosfilt(signal.butter(o,f,'high',fs=SR,output='sos'),x)
def put(bus,x,at,g=1.,pan=0.):
    i=int(at*SR); x=x if x.ndim==2 else np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414; i0=max(i,0); x=x[i0-i:]; m=min(len(x),len(bus)-i0); bus[i0:i0+m]+=x[:m]*g
def space(x,T,seed,pre=.02,lo=180,hi=5200):
    r=np.random.default_rng(seed); q=np.arange(int(T*1.3*SR))/SR; h=r.normal(size=(len(q),2))*np.exp(-6.9*q/T)[:,None]; h=np.stack([bp(h[:,k],lo,hi,1) for k in (0,1)],1); h/=np.sqrt((h**2).sum(0)); h=np.vstack([np.zeros((int(pre*SR),2)),h]); return np.stack([signal.fftconvolve(x[:,k],h[:,k])[:len(x)] for k in (0,1)],1)
# ------------------------------------------------------------- instruments
def koto(f,L=3.4,br=.55,bend=0.,seed=0):
    """plucked string: a burst running round a loop that slowly loses its brightness"""
    r=np.random.default_rng(seed+int(f*10)); m=int(L*SR); P=SR/f; N=int(P-.5); fr=P-.5-N; c=(1-fr)/(1+fr); ex=r.normal(size=N); ex=lp(ex,min(1400+f*5.5*br,15000),1); ex-=ex.mean(); k=int(N*.13); ex=ex-np.roll(ex,k); a=np.zeros(m); a[:N]=ex/np.abs(ex).max(); g=.9985**(f/220) if f>220 else .9989
    den=np.zeros(N+3); den[0]=1.; den[1]+=c; den[N]-=g*.5*c; den[N+1]-=g*.5*(1+c); den[N+2]-=g*.5; y=signal.lfilter([1.,c],den,a)
    if bend: q=np.arange(m)/SR; w=q+0; w=q-bend*.004*np.exp(-q/.10)*0+bend*.0009*np.sin(2*np.pi*5.2*q)*np.clip((q-.25)/.3,0,1)*np.exp(-q/1.2); y=np.interp(w,q,y)
    q=np.arange(m)/SR; y=y+.5*bp(y,280,620,1)+.25*bp(y,900,1700,1); tick=bp(r.normal(size=m)*np.exp(-q/.004),1800,7000)*.10; y=(y/np.abs(y).max()+tick)*np.minimum(1,(L-q)/.4); return y
def flute(seq,seed=0):
    """bamboo flute; seq: (time, note) with slides, last = end"""
    r=np.random.default_rng(seed); T0,T1=seq[0][0],seq[-1][0]; m=int((T1-T0+.5)*SR); q=np.arange(m)/SR; tt=[];ff=[]
    for i,(a,b) in enumerate(seq[:-1]): e=seq[i+1][0]; h=hz(b); tt+=[a-T0+(.10 if i else 0.),a-T0+.24,e-T0-.02]; ff+=[h*(.945 if i==0 else 1.),h,h]
    f=np.exp(np.interp(q,tt,np.log(ff))); vib=1+.0075*np.sin(2*np.pi*(4.7*q+.12*np.sin(q*2)))*np.clip((q-.6)/.9,0,1); ph=2*np.pi*np.cumsum(f*vib)/SR; L=T1-T0; env=np.clip(q/.16,0,1)**1.3*np.clip((L+.3-q)/.55,0,1)*(1+.14*np.sin(2*np.pi*4.7*q+1)*np.clip((q-.6)/.9,0,1)); 
    for a,_ in seq[1:-1]: env*=1-.35*np.exp(-((q-(a-T0))/.05)**2)
    y=np.sin(ph)+.32*np.sin(2*ph+.4)+.16*np.sin(3*ph+1.)+.05*np.sin(4*ph); w=r.normal(size=m); br=bp(w,900,5200,1)*.10+bp(w,350,1400,1)*.10*(1+np.sin(ph)); br*=1+3.*np.exp(-q/.07); return (y*.5+br)*env
def pad(notes,L,seed):
    r=np.random.default_rng(seed); m=int(L*SR); q=np.arange(m)/SR; y=np.zeros((m,2))
    for s in notes:
        for d in range(5):
            f=hz(s)*2**(r.normal()*.055/12); p=r.uniform(-.8,.8); ph=2*np.pi*f*q+r.uniform(0,6.28)+.5*np.sin(2*np.pi*r.uniform(.1,.3)*q); w=sum(np.sin(k*ph)/k**1.7 for k in range(1,6)); y+=np.stack([w*(1-p),w*(1+p)],1)
    env=np.sin(np.pi*np.clip(q/L,0,1))**.7; return y*env[:,None]/len(notes)/7
def taiko(f=62,L=1.8,seed=0,hard=1.):
    r=np.random.default_rng(seed); q=np.arange(int(L*SR))/SR; ph=2*np.pi*np.cumsum(f*(1+.55*np.exp(-q/.035)))/SR; y=np.sin(ph)*np.exp(-q/.42)+.45*np.sin(1.59*ph)*np.exp(-q/.18)+.25*np.sin(2.3*ph)*np.exp(-q/.10); return np.tanh((y+bp(r.normal(size=len(q))*np.exp(-q/.018),200,2600)*.9*hard)*1.3)*.8
def bell(f=98,L=8.):
    q=np.arange(int(L*SR))/SR; y=0
    for r_,a,d in ((1,.8,4.2),(1.006,.5,4.),(2.02,1.,2.6),(2.035,.5,2.4),(2.92,.55,1.5),(4.1,.40,.9),(5.4,.30,.55),(6.9,.18,.35),(8.6,.12,.2)): y=y+a*np.sin(2*np.pi*f*r_*q+r_)*np.exp(-q/d)
    return y/3*np.clip(q/.004,0,1)+bp(R.normal(size=len(q))*np.exp(-q/.03),250,1500)*.25
def warbler(L=1.7):
    """Japanese bush warbler: one long whistle, then the quick turn"""
    q=np.arange(int(L*SR))/SR; f=np.interp(q,[0,.05,.92,.98,1.02,1.10,1.13,1.22,1.27,1.42,1.5],[1720,1760,1765,1765,2500,3900,2700,4300,3100,2350,2200]); a=np.interp(q,[0,.12,.6,.93,.97,1.01,1.08,1.11,1.14,1.22,1.25,1.29,1.42,1.5,1.7],[0,.35,.8,1.,0,.9,.9,.1,1.,1.,.1,.9,.7,0,0]); return np.sin(2*np.pi*np.cumsum(f)/SR)*a
# ------------------------------------------------------------- music
K=[(.05,'D3',.75),(.10,'A3',.5),(.5,'A4',.7),(1.,'Bb4',.75),(1.5,'A4',.7),(2.,'F4',.8),(3.,'E4',.7),(3.5,'D4',.8),(4.5,'A3',.6),(4.52,'D4',.6),
   (5.5,'D3',.95),(5.52,'D4',.7),(5.54,'D5',.9),(6.,'A4',.6),(6.25,'Bb4',.6),(6.5,'D5',.75),(7.,'E5',.75),(7.5,'F5',.9),(8.,'E5',.7),(8.25,'D5',.55),(8.5,'Bb4',.7),(9.,'A4',.75),(9.25,'Bb4',.45),(9.5,'A4',.6),(10.,'F4',.7),(6.5,'A3',.5),(7.5,'D3',.6),(8.5,'Bb3',.5),(9.5,'F3',.5),
   (10.5,'Bb2',.9),(10.52,'F3',.6),(10.56,'F4',.7),(11.5,'A4',.6),(12.,'D5',.75),(12.5,'E5',.6),(13.,'F5',.75),(13.5,'E5',.6),(14.,'D5',.65),(14.5,'A4',.6),(12.5,'F3',.45),(13.5,'A3',.5),
   (15.,'D3',.95),(15.06,'A3',.7),(15.12,'D4',.7),(15.18,'F4',.7),(15.24,'A4',.75),(15.30,'D5',.8),(16.5,'E5',.5),(17.,'F5',.65),(17.5,'E5',.55),(18.,'D5',.7),(18.5,'A4',.5),(19.,'D3',.6),(19.03,'A3',.45),(19.06,'D4',.45)]
for i,(a,s,g) in enumerate(K): put(music,koto(hz(s),3.6,.4+.6*g,bend=1. if g>.72 else 0.,seed=i),a+R.normal()*.004,g*.26,np.clip((hz(s)-330)/700,-.45,.45))
sc=['D4','E4','F4','A4','Bb4','D5','E5','F5','A5','Bb5','D6']
for c0,rev in ((5.5,0),(15.,0)): [put(music,koto(hz(s),2.2,.5,seed=90+i),c0-.52+i*.047,.05+.011*i,-.4+.08*i) for i,s in enumerate(sc)]
for a,L,ch in ((-.6,6.9,('D2','D3','A3','F4')),(5.2,3.4,('Bb1','Bb2','F3','D4')),(7.9,3.3,('F2','C3','A3','F4')),(10.2,3.2,('G2','D3','Bb3','D4')),(12.7,3.,('A2','E3','A3','E4')),(14.7,6.8,('D2','D3','A3','D4','F4','A4'))): put(music,pad(ch,L,int(a*10)+99),a,.42)
put(music,flute([(1.5,'A4'),(3.,'Bb4'),(3.5,'A4'),(5.2,'A4')],1),1.5,.075,.15); put(music,flute([(7.,'D5'),(8.5,'E5'),(9.,'D5'),(10.3,'D5')],2),7.,.075,.15); put(music,flute([(11.5,'F5'),(12.5,'E5'),(13.25,'D5'),(14.7,'D5')],3),11.5,.075,.15); put(music,flute([(16.4,'A4'),(17.5,'D5'),(19.4,'D5')],4),16.4,.085,.15)
for a,g,f in ((.0,.30,56),(5.5,.62,62),(6.5,.22,70),(7.5,.34,62),(8.5,.22,70),(9.5,.34,62),(10.,.20,74),(10.5,.42,58),(15.,.70,54)): put(music,taiko(f,1.9,int(a*10),.6),a,g*.62)
put(fx,bell(98,8.),15.12,.30,.1); put(fx,bell(98,6.),.02,.05,-.3)
# ------------------------------------------------------------- places
def seg(a,b,f=.35): return np.clip((t-a)/f+.5,0,1)*np.clip((b-t)/f+.5,0,1)
def slow(rate,seed,lo,hi): k=np.random.default_rng(seed).random(int(DUR*rate)+4); return lo+(hi-lo)*np.interp(t*rate,np.arange(len(k)),k)
def st(f): return np.stack([f(1),f(2)],1)
wind=st(lambda s: bp(np.random.default_rng(s).normal(size=n),140,700,1)*slow(.7,s+5,.2,1.)); leaves=st(lambda s: bp(np.random.default_rng(s+20).normal(size=n),1800,7500,1)*slow(1.1,s+25,.1,1.)**1.6); amb[:n]+=wind*.030+leaves*(.006+.016*seg(5.5,10.5)+.014*seg(10.5,20.5))[:,None]
water=st(lambda s: bp(np.random.default_rng(s+40).normal(size=n),260,1500,1)*slow(2.2,s+45,.05,1.)**2+.35*bp(np.random.default_rng(s+60).normal(size=n),1500,5200,1)*slow(5.,s+65,0,1.)**3); amb[:n]+=water*(.10*seg(-1,5.5))[:,None]
for k in range(16): a=R.uniform(.2,5.); q=np.arange(int(.12*SR))/SR; put(amb,np.sin(2*np.pi*(R.uniform(420,900)*q+900*q*q))*np.exp(-q/.028)*np.clip(q/.004,0,1),a,R.uniform(.010,.028),R.uniform(-.8,.8))
put(amb,warbler(),3.55,.030,-.55); put(amb,warbler(),8.55,.045,.6)
for k in range(9): a=R.uniform(5.6,10.2); q=np.arange(int(.16*SR))/SR; f0=R.uniform(3300,5200); put(amb,np.sin(2*np.pi*(f0*q+R.uniform(-3000,2500)*q*q)+3*np.sin(2*np.pi*28*q))*np.sin(np.pi*np.clip(q/.16,0,1))**2,a,R.uniform(.006,.016),R.uniform(-.9,.9))
cr=np.sin(2*np.pi*4150*t+.6*np.sin(2*np.pi*33*t))*np.clip(np.sin(2*np.pi*33*t),0,1)*np.clip(np.sin(2*np.pi*1.15*t)*3,0,1); cr2=np.sin(2*np.pi*3480*t)*np.clip(np.sin(2*np.pi*27*t+1),0,1)*np.clip(np.sin(2*np.pi*.83*t+2)*3,0,1); amb[:n]+=np.stack([cr*.0055+cr2*.0022,cr*.0022+cr2*.0055],1)*seg(10.5,21,.8)[:,None]
for i,a in enumerate(np.arange(5.75,10.3,.62)): q=np.arange(int(.16*SR))/SR; w=np.random.default_rng(300+i).normal(size=len(q)); put(amb,bp(w*np.exp(-q/.020),180,1500)*.8+bp(w*np.exp(-((q-.05)/.03)**2),1500,5000)*.20,a,.085,(-1)**i*.18)
for c0 in CUT: q=np.arange(int(1.1*SR))/SR; w=R.normal(size=(len(q),2)); e=np.exp(-((q-.55)/.20)**2); put(fx,np.stack([bp(w[:,k],350,3200,1) for k in (0,1)],1)*e[:,None],c0-.55,.075)
# ------------------------------------------------------------- narration
AT=(.55,5.80,11.15,16.25); act=np.zeros(len(vo))
for i,a in enumerate(AT):
    s,x=wavfile.read(f'voice/line{i}.wav'); x=x.astype(float)/(32768. if x.dtype==np.int16 else 1.); x=signal.resample_poly(x,SR,s); x=hp(x,85); x=x+.22*bp(x,2500,5500,1)-.18*bp(x,220,420,1); q=np.sqrt(lp(x**2,14,1).clip(0)+1e-9); th=.07; x*=np.minimum(1.,(th/np.maximum(q,1e-4))**.45)**1.; m=np.abs(x)>.01; x/=np.sqrt((x[m]**2).mean()); k=int(.02*SR); x[:k]*=np.linspace(0,1,k); x[-k*3:]*=np.linspace(1,0,k*3); put(vo,x,a,.136); act[int((a-.12)*SR):int(a*SR)+len(x)]=1; print(f'line {i+1}: {a:.2f}-{a+len(x)/SR:.2f}s')
duck=1-.52*signal.sosfiltfilt(signal.butter(1,2.2,'low',fs=SR,output='sos'),act).clip(0,1)
mu=music*.78+space(music,2.6,7,.03)*.34; am=amb+space(amb,1.6,8)*.25; ef=fx*.8+space(fx,3.4,9,.03)*.45; v=vo+space(vo,1.1,10,.025,250,4200)*.075
y=(mu*duck[:,None]*.95+am*(.55+.45*duck[:,None])*1.15+ef*duck[:,None]**.6)[:n]+v[:n]; y=np.stack([hp(y[:,k],28) for k in (0,1)],1); f=np.clip(t/.35,0,1)*np.clip((DUR-t)/1.3,0,1)**1.2; y*=f[:,None]; pk=np.abs(y).max(); y*=float(sys.argv[1]) if len(sys.argv)>1 else 1.; y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.25*np.tanh((np.abs(y)-.7)/.25)),y); wavfile.write('build/mix.wav',SR,(y*32767).astype(np.int16))
db=lambda a,m=None: 20*np.log10(np.sqrt(((a if m is None else a[m])**2).mean())+1e-9); m=act[:n]>0; print('peak',round(pk,2),'voice %.1f dB, everything else under it %.1f dB, music alone %.1f dB'%(db(v[:n],m),db((mu*duck[:,None]*.95+am*1.)[:n],m),db(mu[:n],~m)))
