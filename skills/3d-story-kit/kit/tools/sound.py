"""Builds out/sound.wav: original music, the effects listed in project.json, and voice.wav if there is one.
Everything is synthesised here, so no music library is needed."""
import json,os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
P=json.load(open('project.json'));SR=44100;END=P['seconds'];N=int(END*SR);rng=np.random.default_rng(3)
mus=np.zeros(N);fx=np.zeros(N);tt=lambda d:np.arange(int(d*SR))/SR
def add(b,t,x,g=1):
    i=int(t*SR)
    if 0<=i<N:x=x[:N-i];b[i:i+len(x)]+=x*g
note=lambda n:440*2**((n-69)/12)
def pluck(f,d=.5):t=tt(d);return(np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*12)+.18*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*30))*np.exp(-t*8)*np.minimum(1,t*400)
def bass(f,d=.45):t=tt(d);return(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t*200)
def boing(d=.34,a=420,b=760,w=18):t=tt(d);f=a+(b-a)*t/d+40*np.sin(2*np.pi*w*t);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)*np.minimum(1,t*200)
def ding(f=1320):t=tt(1.2);return(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*4.5)
def bonk():t=tt(.25);return np.sin(2*np.pi*(190*t-180*t*t))*np.exp(-t*16)+.4*np.sin(2*np.pi*520*t)*np.exp(-t*30)
def pop():t=tt(.12);return rng.normal(0,1,len(t))*np.exp(-t*60)+np.sin(2*np.pi*260*t)*np.exp(-t*35)
def whoosh(d=.7):x=rng.normal(0,1,int(d*SR));t=tt(d);return sosfilt(butter(2,[500,2600],'band',fs=SR,output='sos'),x)*np.sin(np.pi*t/d)**2
KIT=dict(boing=(boing,.4),ding=(ding,.25),bonk=(bonk,.7),pop=(pop,.6),whoosh=(whoosh,.7))
for s in P.get('sounds',[]):f,g=KIT[s['type']];add(fx,s['t'],f(),g*s.get('gain',1))
if P.get('music'):
    ch=[(48,[60,64,67,72]),(45,[57,60,64,69]),(41,[57,60,65,69]),(43,[59,62,67,71])];pats=[[0,2,None,3,1,None,2,None],[0,None,2,1,None,3,2,None]];beat=60/104;t=0;k=0
    while t<END-.6:
        c=ch[(k//8)%4];p=pats[(k//8)%2][k%8]
        if p is not None:add(mus,t,pluck(note(c[1][p]+12)),.16)
        if k%4==0:add(mus,t,bass(note(c[0]-(0 if k%8==0 else 5))),.2)
        t+=beat/2;k+=1
    mus/=np.max(np.abs(mus))
voice=np.zeros(N);duck=1
if os.path.exists('voice.wav'):
    sr,v=wavfile.read('voice.wav');v=v[:N]/32768;voice[:len(v)]=v;voice*=.15/np.sqrt(np.mean(v[np.abs(v)>.01]**2))
    en=np.convolve(np.abs(voice)[::441],np.ones(35)/35,'same');duck=1-.5*np.clip(np.interp(np.arange(N),np.arange(len(en))*441,en)/.05,0,1)
y=voice+mus*.18*duck+fx*.42;f=int(.5*SR);y[-f:]*=np.linspace(1,0,f);y=np.tanh(y*1.15);y=y/max(1e-6,np.max(np.abs(y)))*.89
os.makedirs('out',exist_ok=True);wavfile.write('out/sound.wav',SR,(y*32767).astype(np.int16))
