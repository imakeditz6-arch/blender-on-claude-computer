"""Film look: glow, tone curve, colour."""
import numpy as np
from scipy.ndimage import gaussian_filter
LOOK=dict(lake=dict(ev=0.,sat=1.18,bloom=.10,tint=(1.02,1.,1.)),path=dict(ev=.12,sat=1.14,bloom=.13,tint=(.95,1.,1.11)),tunnel=dict(ev=0.,sat=1.12,bloom=.12,tint=(1.,1.,1.)),pagoda=dict(ev=0.,sat=1.15,bloom=.16,tint=(1.,1.,1.)))
def glare(c,k):
    h,w=c.shape[:2]; s=w/1920; d=c[::4,::4] if w>=1200 else c[::2,::2]; f=w/d.shape[1]; hot=np.minimum(d,14.); b=sum(g*gaussian_filter(hot,(q*s/f,q*s/f,0)) for q,g in ((9,.45),(34,.30),(120,.25))); import cv2; return c*(1-k)+cv2.resize(b.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR)*k
def tone(c,look,raw=False):
    L=LOOK[look]; c=np.nan_to_num(np.maximum(c,0)).astype(np.float32); c=glare(c,L['bloom'])*2**L['ev']*np.array(L['tint'],np.float32); m=c.max(-1,keepdims=True)
    f=lambda x:(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); a=f(c*.62); n=f(m*.62)*c/np.maximum(m,1e-6); y=a*.55+n*.45; l=(y*np.array([.2126,.7152,.0722],np.float32)).sum(-1,keepdims=True); y=np.clip(l+(y-l)*L['sat'],0,1); return np.where(y<=.0031308,y*12.92,1.055*y**(1/2.4)-.055)
