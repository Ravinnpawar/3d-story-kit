"""python3 tools/speak.py [script.txt]
Speaks the script with free offline voices. Writes voice.wav, voice.json (moves mouths) and lines.json
(who speaks when), and prints the times. The first run downloads the voices. No account or key.

script.txt:
    narrator = bm_george              a voice for each speaker
    pebble = am_puck 1.1 pitch=3      then, if you like: speed, and pitch in semitones (3 to 5 sounds like a small
                                      cartoon character, -3 like a big one)
    narrator: Once upon a time.       a line; the next one follows after a short gap
    pebble @4.2: Hello!               a line that starts at 4.2 seconds
    pause 1.5                         silence
List all voices: python3 tools/speak.py --voices
These voices are calm. For Marathi and for real acting in Indian languages, use tools/act.py."""
import json,os,re,subprocess,sys,time,urllib.request
def need(*pkgs):
    subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages',*pkgs],check=True)
    import importlib,site;site.addsitedir(site.getusersitepackages());importlib.invalidate_caches() # so that this run finds them too
try:import numpy as np;from scipy.io import wavfile
except ImportError:need('numpy','scipy');import numpy as np;from scipy.io import wavfile
KOKORO='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
DIR=os.path.expanduser('~/.cache/3d-story-kit');os.makedirs(DIR,exist_ok=True)
def model(base,n):
    p=os.path.join(DIR,n)
    for k in range(4):
        if os.path.exists(p):return p
        try:
            print('downloading',n,flush=True)
            with urllib.request.urlopen(base+n,timeout=60) as r,open(p+'.part','wb') as f:
                size=int(r.headers.get('Content-Length') or 0)
                while b:=r.read(1<<20):f.write(b)
            if size and os.path.getsize(p+'.part')!=size:raise OSError('the download was cut off')
            os.replace(p+'.part',p)
        except OSError as e:
            if k==3:sys.exit(f'Could not download {base+n}: {e}. In Claude, network access must allow github.com.')
            time.sleep(2*(k+1))
LANG=dict(a='en-us',b='en-gb',h='hi',e='es',f='fr-fr',i='it',p='pt-br')
_k=None
def kokoro():
    global _k
    if _k is None:
        try:from kokoro_onnx import Kokoro
        except ImportError:need('kokoro-onnx');from kokoro_onnx import Kokoro
        _k=Kokoro(model(KOKORO,'kokoro-v1.0.int8.onnx'),model(KOKORO,'voices-v1.0.bin'))
    return _k
def say_kokoro(text,v,speed):
    K=kokoro();ph=K.tokenizer.phonemize(text,LANG[v[0]])
    ph=re.sub(r'\([a-z][a-z-]*\)','',ph) # espeak marks a change of language with (en) and (hi); the voice would read them aloud
    return K.create(ph,voice=v,speed=speed,is_phonemes=True)
def trim(a,sr):
    on=np.flatnonzero(np.abs(a)>.01);return a[max(0,on[0]-int(.025*sr)):on[-1]+int(.075*sr)] if len(on) else a
def check(n,text,v):
    """Things the voice would skip or misread without telling anyone."""
    if v[0]=='h':
        if 'ळ' in text:sys.exit(f'line {n}: this Hindi voice cannot say ळ. For Marathi use tools/act.py.')
        if re.search('[A-Za-z]',text):print(f'  note: line {n} has English words. They sound better in Hindi letters (Claude = क्लॉड).')
    elif re.search('[\u0900-\u0d7f]',text):sys.exit(f'line {n}: {v} cannot read this script. Use a Hindi voice, or tools/act.py.')
    return text
if __name__=='__main__':
    arg=sys.argv[1] if len(sys.argv)>1 else 'script.txt'
    if arg=='--voices':
        for c,l in LANG.items():print(f"{l:10}",' '.join(v for v in kokoro().get_voices() if v[0]==c))
        sys.exit()
    who={'narrator':('bm_george',1.0,0.)};lines=[];parts=[];t=.15;SR=24000;GAP=.35
    for n,raw in enumerate(open(arg,encoding='utf-8'),1):
        s=raw.strip()
        if not s or s.startswith('#'):continue
        if m:=re.fullmatch(r'([^\s:@=]+)\s*=\s*(\w+)((?:\s+(?:(?:speed|pitch)=)?[+-]?[\d.]+)*)',s):
            v=m[2];o=dict(speed=1.,pitch=0.)
            for x in m[3].split():k,_,z=x.rpartition('=');o[k or 'speed']=float(z)
            if v[0] not in LANG or v not in kokoro().get_voices():sys.exit(f'line {n}: unknown voice {v}. Try --voices')
            who[m[1].lower()]=(v,o['speed'],o['pitch']);continue
        if m:=re.fullmatch(r'pause\s+([\d.]+)',s):t+=float(m[1]);continue
        m=re.fullmatch(r'([^\s:@=]+)(?:\s*@\s*([\d.]+))?\s*:\s*(.+)',s)
        if not m:sys.exit(f'line {n}: write it as "name: words"')
        name=m[1].lower()
        if name not in who:sys.exit(f'line {n}: give {name} a voice first, for example "{name} = am_puck"')
        v,speed,pitch=who[name];text=check(n,m[3],v);q=2**(pitch/12)
        a,sr=say_kokoro(text,v,speed/q)
        a=trim(np.asarray(a,float),sr);step=q*sr/SR # play faster for a higher voice; speed/q above keeps the pace
        a=np.interp(np.arange(0,len(a)-1,step),np.arange(len(a)),a)
        if len(a)/SR<.04*len(text.replace(' ','')):print(f'  note: line {n} came out very short. Check that every word is in the voice\'s own letters.')
        if m[2]:
            if float(m[2])<t-GAP:print(f'  note: line {n} starts before the one above has ended')
            t=float(m[2])
        a=a*(.12/max(1e-6,np.sqrt(np.mean(a[np.abs(a)>.01]**2))));e=t+len(a)/SR
        lines.append(dict(who=name,start=round(t,2),end=round(e,2),text=m[3]));parts.append((t,a));t=e+GAP
    if not lines:sys.exit('no lines to speak')
    N=int((max(l['end'] for l in lines)+.3)*SR);y=np.zeros(N)
    for s,a in parts:i=int(s*SR);y[i:i+len(a)]+=a[:N-i]
    y=np.clip(y,-1,1);wavfile.write('voice.24k.wav',SR,(y*32767).astype(np.int16))
    subprocess.run(['ffmpeg','-y','-v','error','-i','voice.24k.wav','-ar','44100','voice.wav'],check=True);os.remove('voice.24k.wav')
    n=int(N/SR*30);env=np.array([np.sqrt(np.mean(y[int(i*SR/30):int((i+1)*SR/30)+160]**2)) for i in range(n)]);p=np.percentile(env[env>.005],92)
    json.dump([round(float(min(1,x/p)),3) for x in env],open('voice.json','w'));json.dump(lines,open('lines.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    for i,l in enumerate(lines):print(f"{i:3} {l['start']:7.2f} -{l['end']:7.2f}  {l['who']}: {l['text']}")
