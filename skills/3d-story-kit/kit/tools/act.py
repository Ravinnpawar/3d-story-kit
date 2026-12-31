"""python3 tools/act.py [script.txt] [take]
Expressive voices in Hindi, Marathi, English and 9 more Indian languages, made on this machine: no graphics card,
account or key. Writes voice.wav, voice.json and lines.json, like speak.py, and prints the times. How to write the
script and which voices to use: colab/README.md.

The first run downloads about 5.5 GB. After that, one second of speech takes about 12 seconds on 2 cores.
Needs 7 GB of memory. Every finished line is kept, so if it is stopped, run it again and it carries on.
Do not like a line? Change it, or run again with take 2, 3... Only new lines are made."""
import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__));DIR=os.path.expanduser('~/.cache/3d-story-kit/maya')
REL='https://github.com/Ravinnpawar/3d-story-kit/releases/download/maya2-native-v1/'
SRC='https://github.com/MayaResearch/maya2-native';COMMIT='c6b3768'
MODEL=os.environ.get('MAYA_DIR',DIR+'/model');PY=DIR+'/venv/bin/python'
def sh(*a,**k):
    r=subprocess.run(a,**k).returncode
    if r:sys.exit(r if r>0 else f'{a[0]} was stopped, perhaps because the memory ran out. It needs 7 GB.')
def get(name,to,size):
    for k in range(5):
        have=os.path.getsize(to) if os.path.exists(to) else 0
        if have==size:return
        try:
            r=urllib.request.Request(REL+name,headers={'Range':f'bytes={have}-'} if have else {})
            with urllib.request.urlopen(r,timeout=60) as s,open(to,'ab' if have and s.status==206 else 'wb') as f:shutil.copyfileobj(s,f,1<<20)
        except OSError as e:
            if k==4:sys.exit(f'Could not download {name}: {e}. In Claude, network access must allow github.com.')
            time.sleep(3)
    if os.path.getsize(to)!=size:sys.exit(f'{name} did not download completely. Run this again.')
def setup():
    os.makedirs(DIR,exist_ok=True)
    if not os.path.exists(DIR+'/ready'):
        print('setting up the voice engine',flush=True)
        if not shutil.which('uv'):sh(sys.executable,'-m','pip','install','-q','--break-system-packages','uv')
        if not os.path.exists(DIR+'/src/maya3'):
            shutil.rmtree(DIR+'/src',ignore_errors=True);sh('git','clone','-q',SRC,DIR+'/src');sh('git','-C',DIR+'/src','checkout','-q',COMMIT)
        sh('uv','venv','-q','--clear','--python','3.11',DIR+'/venv')
        sh('uv','pip','install','-q','--python',PY,'torch==2.8.0','transformers==5.6.2','tokenizers>=0.22,<0.23','numpy>=2','scipy','safetensors','pyyaml')
        open(DIR+'/ready','w').close()
    if 'MAYA_DIR' in os.environ or os.path.exists(MODEL+'/complete'):return
    os.makedirs(MODEL,exist_ok=True);L=json.loads(urllib.request.urlopen(REL+'files.json',timeout=60).read())
    for f in L:
        to=os.path.join(MODEL,f['path']);os.makedirs(os.path.dirname(to),exist_ok=True)
        if os.path.exists(to) and os.path.getsize(to)==f['size']:continue
        print(f"downloading {f['path']} ({f['size']/1e9:.1f} GB)",flush=True)
        with open(to+'.join','wb') as out:
            for p in f['parts']:
                t=to+'.'+p['name'];get(p['name'],t,p['size'])
                with open(t,'rb') as s:shutil.copyfileobj(s,out,1<<20)
        os.replace(to+'.join',to)
        for p in f['parts']:os.remove(to+'.'+p['name'])
    open(MODEL+'/complete','w').close()
def read(path):
    who={};rows=[]
    for n,raw in enumerate(open(path,encoding='utf-8'),1):
        s=raw.strip()
        if not s or s.startswith('#'):continue
        if m:=re.fullmatch(r'([^\s:=@]+)\s*=\s*([A-Za-z]+)\s+([a-z]{2})(?:\s+pitch=([+-]?[\d.]+))?',s):who[m[1].lower()]=(m[2],m[3],float(m[4] or 0));continue
        if m:=re.fullmatch(r'pause\s+([\d.]+)',s):rows.append(('pause',float(m[1]),None));continue
        m=re.fullmatch(r'([^\s:=@]+)(?:\s*@\s*([\d.]+))?\s*:\s*(.+)',s)
        if not m or m[1].lower() not in who:sys.exit(f'line {n}: write "name = Voice language" first, then "name: words"')
        if len(re.sub(r'\[.*?\]','',m[3]).split())<4:print(f'  note: line {n} is very short. Four words or more sound better.')
        rows.append((m[1].lower(),re.sub(r'\s*(\.{2,}|…)',',',m[3]),float(m[2]) if m[2] else None))
    if not any(r[0]!='pause' for r in rows):sys.exit('no lines to speak')
    return who,rows
def main():
    a=sys.argv[1:];path=next((x for x in a if not x.isdigit()),'script.txt');take=int(next((x for x in a if x.isdigit()),1))
    who,rows=read(path);setup();os.makedirs('acted',exist_ok=True);todo=[];jobs=[]
    for w,x,at in rows:
        if w=='pause':jobs.append(None);continue
        v,l,p=who[w];f='acted/'+hashlib.sha1(f'{v}|{l}|{x}|{take}'.encode()).hexdigest()[:12]+'.wav';jobs.append(f)
        if not os.path.exists(f):todo.append(dict(file=f,voice=v,lang=l,text=x,seed=1000*take+7))
    if todo:
        json.dump(todo,open('acted/todo.json','w'),ensure_ascii=False)
        sh(PY,os.path.join(HERE,'maya_cpu.py'),MODEL,DIR+'/src','acted/todo.json',env={**os.environ,'HF_HUB_OFFLINE':'1','TOKENIZERS_PARALLELISM':'false'})
    try:import numpy as np;from scipy.io import wavfile
    except ImportError:
        sh(sys.executable,'-m','pip','install','-q','--break-system-packages','numpy','scipy')
        import importlib,site;site.addsitedir(site.getusersitepackages());importlib.invalidate_caches() # so that this run finds them too
        import numpy as np;from scipy.io import wavfile
    SR=24000;t=.15;parts=[];lines=[]
    for (w,x,at),f in zip(rows,jobs):
        if w=='pause':t+=x;continue
        y=wavfile.read(f)[1]/32768;on=np.flatnonzero(np.abs(y)>.01);q=2**(who[w][2]/12)
        if len(on):y=y[max(0,on[0]-600):on[-1]+2400]
        if q!=1:y=np.interp(np.arange(0,len(y)-1,q),np.arange(len(y)),y)
        y=y*(.12/max(1e-6,np.sqrt(np.mean(y[np.abs(y)>.01]**2)))) if len(on) else y
        if at:t=at
        e=t+len(y)/SR;parts.append((t,y));lines.append(dict(who=w,start=round(t,2),end=round(e,2),text=re.sub(r'\[.*?\]\s*','',x)));t=e+.25
    v=np.zeros(int((max(l['end'] for l in lines)+.3)*SR))
    for s,y in parts:i=int(s*SR);v[i:i+len(y)]+=y[:len(v)-i]
    wavfile.write('acted/all.wav',SR,(np.clip(v,-1,1)*32767).astype(np.int16));sh(sys.executable,os.path.join(HERE,'voice.py'),'acted/all.wav',stdout=subprocess.DEVNULL)
    json.dump(lines,open('lines.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);sh('ffmpeg','-y','-v','error','-i','voice.wav','-b:a','192k','voice.mp3')
    for i,l in enumerate(lines):print(f"{i:3} {l['start']:7.2f} -{l['end']:7.2f}  {l['who']}: {l['text']}")
if __name__=='__main__':main()
