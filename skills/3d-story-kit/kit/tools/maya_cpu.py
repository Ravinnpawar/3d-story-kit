"""Runs Maya 2 Native (Maya Research, Apache 2.0) without a graphics card, one voice line at a time.
Same weights, prompts, sampling rules and stop rules as its CUDA engine; only the parts written for CUDA are replaced."""
import collections,itertools,math,os,random,sys,threading,types
import numpy as np,torch
torch.set_num_threads(os.cpu_count() or 2)
def setup(src):
    sys.path.insert(0,src)
    k=types.ModuleType('serve.fast_depth_kernels') # the original needs Triton and CUDA
    def row_exponential(B,V,seeds,ctrs,level=0):
        out=torch.empty(B,V)
        for i in range(B):out[i].exponential_(1,generator=torch.Generator().manual_seed(int(seeds[i])*100003+int(ctrs[i])))
        return out
    k.row_exponential=row_exponential;sys.modules['serve.fast_depth_kernels']=k
class Evt:
    def record(s):pass
    def synchronize(s):pass
class Back:
    """One seat, with the plain Transformers cache in place of the CUDA graphs."""
    def __init__(s,bb,n):s.bb=bb;s.c={};s.lengths=[0]*(n+1);s.lengths_cpu=[0]*(n+1)
    def free(s,slot):s.c.pop(slot,None)
    def load_prefix(s,slot,kv,length):
        from serve.cache import cache_from_owned_tensors
        s.c[slot]=cache_from_owned_tensors([(k.clone(),v.clone()) for k,v in kv]);s.lengths_cpu[slot]=length
    def load_slot(s,slot,cache,n):s.c[slot]=cache;s.lengths_cpu[slot]=n
    def _run(s,slot,x):
        h,s.c[slot]=s.bb(x[None],past_key_values=s.c.get(slot),use_cache=True);s.lengths_cpu[slot]+=x.shape[0];return h[0,-1]
    def step(s,slots,x):return torch.stack([s._run(k,x[i:i+1]) for i,k in enumerate(slots)])
    def step_mixed(s,slots,x,prefills):
        out=s.step(slots,x) if slots else None;last=[]
        for slot,t in prefills:
            if not s.lengths_cpu[slot]:s.c.pop(slot,None)
            last.append(s._run(slot,t))
        return out,last
class Codec:
    """Keeps the codes; the sound is decoded once, when the line is complete."""
    def __init__(s):s.pieces=[]
    def reset(s,slot):s.pieces.append([])
    def decode(s,slots,codes):s.pieces[-1].append(codes[0].clone());return torch.zeros(len(slots),1920)
class Voice:
    def __init__(s,release,mimi,src):
        setup(src)
        from maya3 import engine as E,hub
        from maya3.engine import Engine,EngineConfig,VoiceRegistry,DEFAULT_BUILDER,G,ROOT
        from maya3.prompt import load_named_voices
        from tts.model import backbone as B,load_s3 as L
        from tts.data.packing_v2 import PackerV2
        from serve.fast_depth import FastDepth,LAYERS,D,N_LEVELS
        from scripts import s2_serve_controls as S
        from transformers import MimiModel
        bf=torch.bfloat16;e=s.e=Engine.__new__(Engine);e.S=S;cfg=e.cfg=EngineConfig(max_seats=1,depth_dtype='bf16',use_graphs=False);e.device='cpu';e.log=print
        # build in bf16, then point the tensors at the memory-mapped file: about 5 GB, not 10
        init=B.Backbone.__init__;B.Backbone.__init__=lambda m,name='qwen',dtype=None,attn='sdpa':init(m,name,bf,'sdpa')
        ls=torch.nn.Module.load_state_dict;torch.nn.Module.load_state_dict=lambda m,sd,strict=True,assign=False:ls(m,sd,strict=strict,assign=True)
        torch.set_default_dtype(bf)
        try:
            e.model,_=L.load_model_for_eval(release,device='cpu',cfg={'model':{'backbone':os.path.join(release,'backbone'),'attn':'sdpa'},'data':{'max_tokens':8192}},config=str(ROOT/'configs/s3_fresh_v1.yaml'),amortize_frac=1.,require_anchor=True,verbose=False)
        finally:torch.set_default_dtype(torch.float32);torch.nn.Module.load_state_dict=ls;B.Backbone.__init__=init
        m=e.model.requires_grad_(False)
        for n,c in m.depth.named_children():
            if 'spk' in n:c.float() # the original keeps this small part in fp32
        m.depth.null_mem.data=m.depth.null_mem.data.float()
        e.packer=PackerV2(m.backbone.tokenizer,m.backbone.token_ids,max_tokens=8192);e.prior=S.load_prior(str(ROOT/'configs/text_frames_prior.json'));e.dur=G.DurationPrior()
        s.mimi=MimiModel.from_pretrained(mimi).eval();e.mimi=s.mimi
        e.registry=VoiceRegistry();e.builder=DEFAULT_BUILDER
        e.backbone=Back(m.backbone,1);e.codec=s.codec=Codec();e.max_rows=10**6
        f=FastDepth.__new__(FastDepth);d=m.depth;f.max_slots=1;f.dtype=bf;f.temp=cfg.temp;f.top_k=cfg.top_k;f.greedy=False;f.depth=d;f.device=torch.device('cpu');f.n_codes=d.n_codes
        with torch.inference_mode():
            f.embed=(d.code_up(d.code_lo.weight).view(N_LEVELS-1,d.n_codes,D)+d.level_emb.weight[1:N_LEVELS,None]).contiguous();f.level0=d.level_emb.weight[0].clone()
        f.audio_in=m.audio_in;f.feedback_offsets=torch.arange(N_LEVELS)*m.audio_in.n_codes;f.feedback_scale=math.sqrt(N_LEVELS);f.cross_const=torch.zeros(2,LAYERS,D,dtype=bf)
        f.generator=torch.Generator();f.row_seed=torch.zeros(2,dtype=torch.int32);f.row_ctr=torch.zeros(2,dtype=torch.int32)
        def depth(slots,h,cb0):
            if int(f.row_ctr[slots[0]])==0:f.generator.manual_seed(int(f.row_seed[slots[0]]))
            f.row_ctr[slots[0]]+=1;return f._compute(torch.tensor(slots),h.to(bf),cb0)
        class DP:__call__=staticmethod(lambda *a:depth(*a));set_speaker=f.set_speaker;row_seed=f.row_seed;row_ctr=f.row_ctr
        e.depth=DP();n=2;F=torch.float32;z=torch.zeros
        e.h=z(n,m.backbone.d_model,dtype=bf);e.feedback=z(n,m.backbone.d_model,dtype=bf);e.frames_t=z(n,dtype=torch.long);e.min_t=z(n,dtype=torch.long);e.hazard_t=z(n);e.aeos_bias=z(n)
        e.temp_t=torch.full((n,),cfg.cb0_temp);e.topk_t=torch.full((n,),cfg.cb0_top_k);e.topp_t=torch.full((n,),cfg.cb0_top_p);e.rep_t=torch.full((n,),cfg.cb0_rep);e.seed_t=z(n,dtype=torch.int32);e.ctr_t=z(n,dtype=torch.int32);e.hist_t=torch.full((n,max(1,cfg.cb0_rep_win)),-1)
        e._seed_rng=random.Random(cfg.seed);e.free=[0];e.active=[];e._any_rep=False;e._any_top_p=cfg.cb0_top_p<1;e._host=torch.empty(1,2+480,dtype=torch.int64);e._evt=Evt()
        e._pending=collections.deque();e._cv=threading.Condition();e.failed=None;e.stats=collections.Counter();e.tick_ms=collections.deque(maxlen=9);e.phase_ms={}
        v=os.path.join(release,'voices/voices.json')
        s.voices=load_named_voices(e.registry,v) if os.path.exists(v) else []
    @torch.inference_mode()
    def generate(s,text,lang='hi',voice='plain',normalize=True,seed=None,max_frames=None,**k):
        if normalize:
            from maya3.text import normalise_text;text=normalise_text(text,lang)
        box={};s.codec.pieces=[]
        s.e.submit(text,lang,voice,lambda kind,p:box.__setitem__(kind,p) if kind!='audio' else None,max_frames=max_frames,sampling={'seed':seed})
        while 'end' not in box and 'error' not in box:s.e._tick()
        if 'error' in box:raise RuntimeError(box['error'])
        s.info=box['end'];out=[]
        for c,st in zip(s.codec.pieces,s.info['stops']):
            c=c[:st['frames']]
            if c:out+=[np.zeros(3600,np.float32)]*bool(out)+[s.mimi.decode(torch.stack(c,-1)[None]).audio_values[0,0].float().numpy()]
        return np.concatenate(out) if out else np.zeros(0,np.float32)
if __name__=='__main__': # model folder, engine source, list of lines; called by act.py
    import json,time
    from scipy.io import wavfile
    model,src,todo=sys.argv[1:4];jobs=json.load(open(todo,encoding='utf-8'));V=Voice(model,model+'/mimi',src);n=os.environ.get('MAYA_MAX_FRAMES')
    bad=sorted({j['voice'] for j in jobs if j['voice'].lower() not in [x.lower() for x in V.voices]})
    if bad:sys.exit(f"No voice called {', '.join(bad)}. The voices are: {', '.join(V.voices)}")
    for i,j in enumerate(jobs,1):
        t=time.time();a=V.generate(j['text'],j['lang'],j['voice'],seed=j['seed'],max_frames=int(n) if n else None)
        wavfile.write(j['file']+'.part',24000,(np.clip(a,-1,1)*32767).astype(np.int16));os.replace(j['file']+'.part',j['file'])
        print(f"line {i} of {len(jobs)}: {len(a)/24000:.1f} s of speech in {time.time()-t:.0f} s",flush=True)
