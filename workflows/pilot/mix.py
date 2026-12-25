from voiceedit import *
from scipy.ndimage import uniform_filter1d
import numpy as np
s=48000
v,r=read(P/'voice.wav')
v=resample_poly(v,2,1,axis=0).astype('f').ravel()
m,r=read(Path('score.wav'));m=m.astype('f')
assert r==s and len(m)==len(v)
fx,r=read(Path('foley.wav'));assert r==s
track=np.zeros_like(m)
def add(src,start,stop,dest,amp,fade=.08,speed=1,pan=0):
    a=src[int(start*s):int(stop*s)].copy()
    if speed!=1:a=resample_poly(a,100,int(speed*100),axis=0)
    f=min(round(s*fade),len(a)//3)
    a[:f]*=np.linspace(0,1,f)[:,None];a[-f:]*=np.linspace(1,0,f)[:,None]
    n=round(s*dest);a=a[:len(track)-n];track[n:n+len(a)]+=a*np.array([1-pan,1+pan])[None,:]*amp
add(fx,0,4,0,.72,.03,.90)
add(fx,5.0,8.33,8.78,.51,.08)
add(fx,9,15.55,10.06,.65,.4,1.15,-.12)
add(fx,9.2,13.3,21.4,.48,.4,.85,.16)
add(fx,10.3,14,24.4,.57,.30,1.21,.18)
add(fx,16.1,19.7,39.62,1.1,.32)
add(fx,5.45,8.7,45.96,.51,.1,.81)
add(fx,16.08,18.72,56.2,.77,.32)
add(fx,20,25.95,69.5,.46,.78,.78)
add(fx,20.24,25.72,85.85,.88,1.12)
add(fx,20,25.9,95.1,.95,1.02,.75)
add(fx,5.49,8.55,107.72,.48,.15,.92)
add(m,15.35,18.46,111.2,.46,.32,.94)
add(m,105.12,112.76,112.12,.87,.6,1)
# The instrumental leaves a quiet rest under the last sentence, ending on its own cadence.
env=np.sqrt(np.maximum(uniform_filter1d(v[::240]**2,size=55),0))
duck=np.interp(np.arange(len(v),dtype='f'),np.arange(len(env))*240,np.interp(env,[.006,.035,.1],[1.07,.8,.68])).astype('f')
g=np.interp(np.arange(len(v),dtype='f')/s,[0,12,23,26,40,45,60,65,71,78,84,89,94,100,112,118,120],[1.14,1.0,.93,1.2,1.1,1,1.18,1.12,.95,.92,1.04,.92,.89,1,1.1,1,0])
track+=m*(g*duck)[:,None]
track+=v[:,None]*1.11
save('mix.wav',.976*np.tanh(track*1.38),s)
