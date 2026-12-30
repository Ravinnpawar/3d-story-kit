"""python3 tools/speak.py [script.txt]
Speaks the script with free offline voices (Kokoro). Writes voice.wav, voice.json (moves mouths) and
lines.json (who speaks when), and prints the times. First run downloads about 120 MB. No account or key.

script.txt:
    narrator = bm_george          a voice for each speaker (add a speed if you like: pebble = am_puck 1.1)
    narrator: Once upon a time.   a line; the next one follows after a short gap
    pebble @4.2: Hello!           a line that starts at 4.2 seconds
    pause 1.5                     silence
List all voices: python3 tools/speak.py --voices"""
import json,os,re,subprocess,sys,urllib.request
def need(pkgs):
    subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages',*pkgs],check=True)
try:from kokoro_onnx import Kokoro
except ImportError:need(['kokoro-onnx']);from kokoro_onnx import Kokoro
import numpy as np
from scipy.io import wavfile
BASE='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
DIR=os.path.expanduser('~/.cache/3d-story-kit');os.makedirs(DIR,exist_ok=True)
def model(n):
    p=os.path.join(DIR,n)
    if not os.path.exists(p):
        print('downloading',n);urllib.request.urlretrieve(BASE+n,p+'.part');os.replace(p+'.part',p)
    return p
K=Kokoro(model('kokoro-v1.0.int8.onnx'),model('voices-v1.0.bin'))
LANG=dict(a='en-us',b='en-gb',h='hi',e='es',f='fr-fr',i='it',p='pt-br')
arg=sys.argv[1] if len(sys.argv)>1 else 'script.txt'
if arg=='--voices':
    for c,l in LANG.items():print(f"{l:6}",' '.join(v for v in K.get_voices() if v[0]==c))
    sys.exit()
who={'narrator':('bm_george',1.0)};lines=[];parts=[];t=.15;sr=24000;GAP=.35
for n,raw in enumerate(open(arg,encoding='utf-8'),1):
    s=raw.strip()
    if not s or s.startswith('#'):continue
    if m:=re.fullmatch(r'(\w+)\s*=\s*(\w+)(?:\s+([\d.]+))?',s):
        if m[2] not in K.get_voices() or m[2][0] not in LANG:sys.exit(f'line {n}: unknown voice {m[2]}. Try --voices')
        who[m[1].lower()]=(m[2],float(m[3] or 1));continue
    if m:=re.fullmatch(r'pause\s+([\d.]+)',s):t+=float(m[1]);continue
    m=re.fullmatch(r'(\w+)(?:\s*@\s*([\d.]+))?\s*:\s*(.+)',s)
    if not m:sys.exit(f'line {n}: write it as "name: words"')
    name=m[1].lower()
    if name not in who:sys.exit(f'line {n}: give {name} a voice first, for example "{name} = am_puck"')
    v,sp=who[name];a,sr=K.create(m[3],voice=v,speed=sp,lang=LANG[v[0]])
    loud=np.flatnonzero(np.abs(a)>.01);a=a[max(0,loud[0]-600):loud[-1]+1800] if len(loud) else a
    if m[2]:
        if float(m[2])<t-GAP:print(f'  note: line {n} starts before the one above has ended')
        t=float(m[2])
    a=a*(.12/max(1e-6,np.sqrt(np.mean(a[np.abs(a)>.01]**2))));e=t+len(a)/sr
    lines.append(dict(who=name,start=round(t,2),end=round(e,2),text=m[3]));parts.append((t,a));t=e+GAP
if not lines:sys.exit('no lines to speak')
N=int((max(l['end'] for l in lines)+.3)*sr);y=np.zeros(N)
for s,a in parts:i=int(s*sr);y[i:i+len(a)]+=a[:N-i]
y=np.clip(y,-1,1);wavfile.write('voice.24k.wav',sr,(y*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-v','error','-i','voice.24k.wav','-ar','44100','voice.wav'],check=True);os.remove('voice.24k.wav')
n=int(N/sr*30);env=np.array([np.sqrt(np.mean(y[int(i*sr/30):int((i+1)*sr/30)+160]**2)) for i in range(n)]);p=np.percentile(env[env>.005],92)
json.dump([round(float(min(1,x/p)),3) for x in env],open('voice.json','w'));json.dump(lines,open('lines.json','w'),ensure_ascii=False,indent=1)
for i,l in enumerate(lines):print(f"{i:3} {l['start']:7.2f} -{l['end']:7.2f}  {l['who']}: {l['text']}")
