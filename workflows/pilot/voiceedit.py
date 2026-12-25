from analyze import *
from scipy.signal import resample_poly,butter,sosfilt
import json,subprocess,math
P=Path('channel/episodes/pilot')
SR=24000
# Entries are in the individual dry narration WAVs, in seconds. Last field marks the spoken action.
def save(path,x,sr):
 with wave.open(str(path),'wb') as f:
    f.setparams((x.shape[1] if x.ndim==2 else 1,2,sr,0,'NONE','not compressed'));f.writeframes((np.clip(x,-.999,.999)*32767).round().astype('<i2').tobytes())
def faded(x,d=0.015):
    x=x.copy();f=int(SR*d);w=np.linspace(0,1,f)**1.8;x[:f]*=w;x[-f:]*=w[::-1];return x
def prepare():
 # Keep the captions in the local episode. Offsets refer to this recording only.
 offsets = json.loads(Path('offsets.json').read_text(encoding='utf-8'))
 caps = json.loads((P/'build/captions.json').read_text(encoding='utf-8'))
 remaining = {row['shot_id']:row['text'] for row in caps}
 entries = []
 for group in offsets:
    part = []
    for n, start, end, length, *cue in group:
        key = f'S{n:03d}'
        text = remaining[key][:length]
        if len(text) != length:
            raise ValueError(f'{key} 请按当前稿件重设 offsets.json')
        remaining[key] = remaining[key][length:]
        part.append((n, start, end, text, *cue))
    entries.append(part)
 if any(remaining.values()):
    raise ValueError('当前字幕与该版断句不符，请更新 offsets.json')
 if len(entries)!=7: raise ValueError('本例需七段配音的实测断句。')
 groups=[]
 for i,rows in enumerate(entries):
    arr,sr=read(Path('voice')/('%02d.wav'%(i+1)))
    assert sr==SR
    x=arr[:,0]
    # Shorten long breaths at measured near-silences; retain adjacent soft consonants.
    gl=gaps(arr,sr)
    trim=[]
    for a,z in zip(gl,gl[1:]):
        length=z[0]-a[1]
        preserve=.52 if length>.79 else (.32 if length>.5 else .245)
        if i==0 and a[1]>5 and a[1]<6:preserve=.78
        if i==4 and a[1]>=17:preserve=min(.65,length)
        if length-preserve>.05:
            trim.append([a[1]+preserve*.52,z[0]-preserve*.48])
    def shift(t):
        return t-sum(max(0,min(t,z)-a) for a,z in trim)
    start=0;parts=[]
    for a,z in trim:
        parts.append(faded(x[start:round(a*sr)]));start=round(z*sr)
    parts.append(faded(x[start:]))
    x=np.concatenate(parts)
    x=sosfilt(butter(2,62,fs=SR,btype='highpass',output='sos'),x)
    x*=.083/np.sqrt(np.mean(x*x))
    x=np.tanh(0.95*x)*.96
    groups.append((x,[(n,shift(a),shift(z),tx,shift(c[0]) if c else None) for n,a,z,tx,*c in rows]))
 pad=[1.08,.09,.38,.37,.34,.15,.41]
 target=116.55
 speed=sum(len(x)/SR for x,_ in groups)/(target-sum(pad))
 print("Tempo",speed)
 main=np.zeros((120*SR,))
 t=0; timing=[];marks={}
 for i,(x,rows) in enumerate(groups):
    t+=pad[i]
    # WSOLA time correction per passage, preserving pitch
    y=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',f'atempo={speed}','-f','f32le','-'],input=x.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True)
    y=faded(np.frombuffer(y.stdout,'<f4'),.02)
    actual=len(x)/len(y)
    off=round(t*SR)
    main[off:off+len(y)]=y
    for n,a,z,tx,m in rows:
        txt=tx
        if m is not None:marks[n]=round(t+m/actual,3)
        timing.append(dict(shot_id=f'S{n:03d}',start=round(t+max(0,a/actual-.075),3),end=round(t+z/actual+.135,3),text=txt))
    t+=len(y)/SR
 for i,row in enumerate(timing):
    if not i or row['shot_id']!=timing[i-1]['shot_id']:row['cue_at']=marks[int(row['shot_id'][1:])]
    if i+1<len(timing):row['end']=min(timing[i+1]['start'],max(row['end'],timing[i+1]['start']-.24))
    print('%02d %6.2f %6.2f'%(i,row['start'],row['end']),row['text'])
 print('duration',t,'markers',marks)
 save(P/'voice.wav',main,SR)
 rev=json.loads((P/'build/timeline.json').read_text())['revision']
 (P/'timing.json').write_text(json.dumps(dict(revision=rev,source='manual',cues=timing),ensure_ascii=False,indent=2))
if __name__=='__main__':prepare()
