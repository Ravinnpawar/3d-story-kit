"""python3 tools/voice.py narration.mp3        a recording
python3 tools/voice.py voice.zip 2           take 2 from the Colab notebook
python3 tools/voice.py voice.zip 2,1,1,3     the best take for each line
Writes voice.wav (heard) and voice.json (moves mouths), and prints the times. A Colab ZIP also gives
lines.json (who speaks when), so voice(t,'name') works for each character."""
import json,os,subprocess,sys,tempfile,zipfile
import numpy as np
from scipy.io import wavfile
SR=44100
def read(src):
    f=tempfile.mktemp('.wav');subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-ac','1','-ar',str(SR),f],check=True);y=wavfile.read(f)[1]/32768;os.remove(f);return y
src=sys.argv[1];lines=None
if src.lower().endswith('.zip'):
    d=tempfile.mkdtemp()
    with zipfile.ZipFile(src) as z:
        for n in z.namelist():
            b=os.path.basename(n)
            if b.startswith('take-'):open(os.path.join(d,b),'wb').write(z.read(n))
    T={k:(read(f'{d}/take-{k}.mp3'),json.load(open(f'{d}/take-{k}.json',encoding='utf-8'))) for k in range(1,10) if os.path.exists(f'{d}/take-{k}.json')}
    if not T:sys.exit('There are no takes in this ZIP')
    pick=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '1').split(',')];first=T[min(T)][1];n=len(first)
    if len(pick)==1:pick*=n
    if len(pick)!=n or any(p not in T for p in pick):sys.exit(f'Give one take ({min(T)} to {max(T)}) for the whole script, or {n} takes, one for each line')
    lines=[];parts=[];t=first[0]['start']
    for i,p in enumerate(pick):
        y,L=T[p];l=L[i]
        if i:t+=max(0,l['start']-L[i-1]['end']) # the pauses written in the script
        a=y[int(l['start']*SR):int(l['end']*SR)].copy();f=min(len(a)//2,200);a[:f]*=np.linspace(0,1,f);a[-f:]*=np.linspace(1,0,f)
        parts.append((t,a));lines.append(dict(who=l['who'].lower(),start=round(t,2),end=round(t+len(a)/SR,2),text=l['text']));t+=len(a)/SR
    v=np.zeros(int((t+.3)*SR))
    for s,a in parts:j=int(s*SR);v[j:j+len(a)]+=a[:len(v)-j]
    v=np.clip(v,-1,1)
else:v=read(src)
wavfile.write('voice.wav',SR,(v*32767).astype(np.int16));n=int(len(v)/SR*30)
e=np.array([np.sqrt(np.mean(v[int(i*SR/30):int((i+1)*SR/30)+300]**2)) for i in range(n)]);loud=np.percentile(e[e>.005],92)
json.dump([round(float(min(1,x/loud)),3) for x in e],open('voice.json','w'))
if lines:
    json.dump(lines,open('lines.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    for i,l in enumerate(lines):print(f"{i:3} {l['start']:7.2f} -{l['end']:7.2f}  {l['who']}: {l['text']}")
    sys.exit()
if os.path.exists('lines.json'):os.remove('lines.json') # those times belong to another voice
on=e>loud*.06;start=None;quiet=0
print(f'length {len(v)/SR:.2f}s. Phrases:')
for i,x in enumerate(list(on)+[False]*9):
    if x:
        if start is None:start=i
        quiet=0
    elif start is not None:
        quiet+=1
        if quiet>8:print(f'  {start/30:6.2f} - {(i-quiet+1)/30:6.2f}');start=None;quiet=0
