"""Run by .github/workflows/voice-model.yml: Hugging Face to this repo's release, in parts under 2 GB."""
import json,os,subprocess
from huggingface_hub import snapshot_download
M='/tmp/model';P=1_900_000_000
snapshot_download('maya-research/maya2-native',local_dir=M,allow_patterns=['*.safetensors','*.safetensors.index.json','maya3_config.json','config.json','backbone/*','voices/*','README.md','LICENSE*','NOTICE*'])
snapshot_download('kyutai/mimi',local_dir=M+'/mimi',allow_patterns=['config.json','model.safetensors','preprocessor_config.json','README.md'])
L=[]
for d,_,fs in os.walk(M):
    if '/.cache' in d:continue
    for f in fs:
        p=os.path.join(d,f);r=os.path.relpath(p,M);n=os.path.getsize(p);parts=[]
        with open(p,'rb') as s:
            for k in range(max(1,-(-n//P))):
                name=r.replace('/','--')+(f'.part{k+1}' if n>P else '');size=min(P,n-k*P);parts.append(dict(name=name,size=size))
                with open('/tmp/'+name,'wb') as o:
                    left=size
                    while left:b=s.read(min(left,1<<24));o.write(b);left-=len(b)
                subprocess.run(['gh','release','upload','maya2-native-v1','/tmp/'+name,'--clobber'],check=True);os.remove('/tmp/'+name)
        L.append(dict(path=r,size=n,parts=parts));print(r,n,flush=True)
json.dump(L,open('/tmp/files.json','w'),indent=1);subprocess.run(['gh','release','upload','maya2-native-v1','/tmp/files.json','--clobber'],check=True)
