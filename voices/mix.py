"""Room sound, pauses and soft music for the scene  -> build/scene.wav, build/voices.wav"""
import numpy as np,soundfile as sf,glob,parselmouth; from parselmouth.praat import call
s=open('../japan/sound.py').read(); s=s[:s.index('# ------------------------------------------------------------- music')].replace('DUR=20.','DUR=34.'); exec(s)
F=sorted(glob.glob('build/l*.wav')); GAP=[.9,.35,.25,.85,.22,.45,.18,.40,.55,.50,.65]; GAIN={'g':.125,'b':.165,'f':.125}; PAN={'g':-.16,'b':.18,'f':-.02}
at=GAP[0]; T=[]
for f,g in zip(F,GAP[1:]+[0]):
    w=f[-5]; x,sr=sf.read(f); x=x.astype(float)
    if w=='b':                                   # the shocked boy: a little higher, with bigger ups and downs
        a=parselmouth.Sound(x,sr); m=call(a,'To Manipulation',.01,75,500); p=call(m,'Extract pitch tier'); md=call(a.to_pitch(.01,75,500),'Get quantile',0,0,.5,'Hertz'); call(p,'Formula',f'{md}*(self/{md})^1.18*1.05'); call([p,m],'Replace pitch tier'); x=call(m,'Get resynthesis (overlap-add)').values[0]
    x=signal.resample_poly(x,2,1); x=hp(x,85); x=x+.22*bp(x,2500,5500,1)-.18*bp(x,220,420,1); q=np.sqrt(lp(x**2,14,1).clip(0)+1e-9); x*=np.minimum(1.,(.07/np.maximum(q,1e-4))**.45); on=np.abs(x)>.01; x/=np.sqrt((x[on]**2).mean()); k=int(.02*SR); x[:k]*=np.linspace(0,1,k); x[-k*3:]*=np.linspace(1,0,k*3)
    put(vo,x,at,GAIN[w],PAN[w]); T.append((at,at+len(x)/SR,w)); at+=len(x)/SR+g
end=T[-1][1]+1.4; N=int(end*SR); print('length %.1f'%end,' '.join(f'{a:.1f}{w}' for a,b,w in T))
stop=T[2][1]+.15; back=T[5][0]-.1                 # music stops when he finds out and returns with her calm answer
def tune(t0,t1,seq,step):
    b=np.zeros_like(music); a=t0; i=0
    while a<t1: put(b,koto(hz(seq[i%len(seq)]),3.,.45,seed=i),a+R.normal()*.004,.17,(-1)**i*.25); a+=step; i+=1
    return b
P=['F4','A4','C5','A4','D4','F4','A4','F4','Bb3','D4','F4','D4','C4','E4','G4','E4']
m1=tune(.15,stop,P,.42)+0; m1[int(stop*SR):]*=np.exp(-np.arange(len(m1)-int(stop*SR))/(.05*SR))[:,None]; m2=tune(back,end-1.2,P,.42)
for c0,c1,ch in ((-.4,stop,('F2','C3','A3')),(back,end-back,('F2','C3','A3'))): q=np.zeros_like(music); put(q,pad(ch,c1-(c0 if c0<0 else 0) if c0<0 else c1,7),c0,.22); m1+=q if c0>0 else q*np.clip((stop-np.arange(len(q))/SR)/.06,0,1)[:,None]
put(amb,warbler(),.6,.035,-.5); put(amb,warbler(),stop+.25,.03,.6)      # one bird in the silence
put(fx,bell(98,5.),T[-1][1]+.05,.16,0)
v=vo+space(vo,.7,10,.018,250,5200)*.06; mu=m1+m2; act=np.zeros(len(vo))
for a,b,w in T: act[int((a-.1)*SR):int(b*SR)]=1
duck=1-.5*signal.sosfiltfilt(signal.butter(1,2.2,'low',fs=SR,output='sos'),act).clip(0,1); bed=(mu*.8+space(mu,1.8,7,.03)*.25)*duck[:,None]+amb+fx*.6
def out(n,y): y=y[:N]*np.clip((end-np.arange(N)/SR)/.6,0,1)[:,None]; y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.22*np.tanh((np.abs(y)-.7)/.22)),y); sf.write(n,y,SR)
out('build/voices.wav',v); out('build/scene.wav',v+bed); on=act[:N]>0; db=lambda a: 20*np.log10(np.sqrt((a**2).mean())+1e-9); print('voice %.1f dB, music under it %.1f dB, silence part %.1f dB'%(db(v[:N][on]),db(bed[:N][on]),db(bed[int((stop+.1)*SR):int((stop+.24)*SR)])))
