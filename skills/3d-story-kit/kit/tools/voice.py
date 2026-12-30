"""python3 tools/voice.py narration.mp3
Turns a recording into voice.wav (heard) and voice.json (moves mouths), and prints where each phrase starts and ends."""
import json,os,subprocess,sys
import numpy as np
from scipy.io import wavfile
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-ac','1','-ar','44100','voice.wav'],check=True)
if os.path.exists('lines.json'):os.remove('lines.json') # those times belong to another voice
sr,v=wavfile.read('voice.wav');v=v/32768;n=int(len(v)/sr*30)
e=np.array([np.sqrt(np.mean(v[int(i*sr/30):int((i+1)*sr/30)+300]**2)) for i in range(n)]);loud=np.percentile(e[e>.005],92)
json.dump([round(float(min(1,x/loud)),3) for x in e],open('voice.json','w'))
on=e>loud*.06;start=None;quiet=0
print(f'length {len(v)/sr:.2f}s. Phrases:')
for i,x in enumerate(list(on)+[False]*9):
    if x:
        if start is None:start=i
        quiet=0
    elif start is not None:
        quiet+=1
        if quiet>8:print(f'  {start/30:6.2f} - {(i-quiet+1)/30:6.2f}');start=None;quiet=0
