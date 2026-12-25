from pathlib import Path
import numpy as np, wave,sys
from scipy.ndimage import maximum_filter1d,uniform_filter1d
def read(p):
 with wave.open(str(p)) as w:
    r=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())/32768.
    return x,r
def gaps(x,sr,th=-39):
 a=x.mean(axis=1)
 n=sr//100
 rms=np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(axis=1))
 mask=maximum_filter1d(rms,size=5)>10**(th/20)
 d=np.diff(np.r_[0,mask,0].astype(int))
 pairs=[]
 for st,en in zip(np.where(d>0)[0],np.where(d<0)[0]):
    if pairs and st-pairs[-1][1] < 10:pairs[-1][1]=en
    else:pairs.append([st,en])
 return [[round(a/100,3),round(b/100,3)] for a,b in pairs]
if __name__=='__main__':
 for p in sorted(Path('voice').glob('*.wav'))+[Path('foley.wav')]:
    x,r=read(p);print(p.stem,len(x)/r,round(20*np.log10(np.max(np.abs(x))),1),round(20*np.log10(np.mean(x*x)**.5),1),gaps(x,r))
