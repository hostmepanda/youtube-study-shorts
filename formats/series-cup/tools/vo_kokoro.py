import numpy as np
import mlx.core as mx
from mlx_audio.tts.models.kokoro.pipeline import KokoroPipeline
from mlx_audio.tts.utils import load_model
from mlx_audio.audio_io import write
from lines import LINES
M="mlx-community/Kokoro-82M-bf16"; SR=24000
SEG={"l1":[("e","Perdón, ¿dónde está el éxito?","am_michael",0.9)],
"n2":[("e","¿El éxito? Eso nadie lo sabe.","em_alex",0.95)],
"n4":[("e","Querías decir: la salida. Está ahí.","em_alex",0.95)],
"l5":[("e","La salida. Gracias.","am_michael",0.9)],
"n7":[("e","La salida.","em_alex",1.0),("a","The exit.","af_heart",1.0),("e","El éxito.","em_alex",1.0),("a","Success.","af_heart",1.0)]}
model=load_model(model_path=M); pipes={}
def P(l):
    if l not in pipes: pipes[l]=KokoroPipeline(lang_code=l,model=model,repo_id=M)
    return pipes[l]
for sh,i,sp,v,l,s,txt,_ in LINES:
    if not l: continue
    out=[]
    for lg,t,vv,ss in SEG[i]:
        res=[r for r in P(lg)(t,voice=vv,speed=ss,split_pattern=r'\n') if r.audio is not None]
        out+=[np.concatenate([np.array(mx.flatten(r.audio)) for r in res]),np.zeros(int(0.15*SR),dtype=np.float32)]
    a=np.concatenate(out[:-1]); write(f"vo/{i}.wav",a,SR,format="wav"); print(i,len(a)/SR,flush=True)
print("K_DONE")
