import json, subprocess, os, sys, yaml
HERE=os.path.expanduser('~/qwen-edit-lab/cup/es'); os.chdir(HERE)
tag=sys.argv[1]
T=json.load(open('vo_tl.json')); D=3.5; X=0.5; OUTRO=5.0
audio_end=T[-1]['endSeconds']; total=D+audio_end+OUTRO
col={'learner':'{\\c&HFFB85B&}','narrator':'{\\c&H32C8FF&}','native':'{\\c&HFFFFFF&}','tag':'{\\c&HFFFFFF&}'}
srcs=[f'final/S{i}.png' for i in range(1,7)]
n=len(srcs)
first={};last={}
for k,t in enumerate(T): first.setdefault(t['shot'],k); last[t['shot']]=k
b=[0]+[D+(T[last[s-1]]['endSeconds']+T[first[s]]['startSeconds'])/2 for s in range(1,n)]+[total+0.3]
import cv2, numpy as np
W,H=704,1280
ZP={0:(1.2,1.5,.56,.74),1:(1.9,2.0,.44,.76),2:(1.9,2.0,.66,.76),3:(1.0,1.15,.5,.5),4:(1.9,2.0,.64,.76),5:(1.6,1.0,.5,.7)}
def kb(src,out,d,zin,i=0):
    """Smooth Ken Burns with sub-pixel affine warp (ffmpeg zoompan rounds to whole pixels and jitters)."""
    img=cv2.imread(src); img=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA) if img.shape[:2]!=(H,W) else img
    n=int(round(d*25)); z0,z1,cx,cy=ZP[i]; cx*=W; cy*=H
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for k in range(n):
        u=k/max(n-1,1); e=u*u*(3-2*u)  # smoothstep: no start/stop jerk
        z=z0+(z1-z0)*e
        px=min(max(cx,W/(2*z)),W-W/(2*z)); py=min(max(cy,H/(2*z)),H-H/(2*z)); M=np.array([[z,0,W/2-z*px],[0,z,H/2-z*py]],dtype=np.float64)
        p.stdin.write(cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
    p.stdin.close(); p.wait()
for i,src in enumerate(srcs):
    d=b[i+1]-b[i]+(X if i<n-1 else 0); out=f'seg_{i}.mp4'
    kb(src,out,d,i%2==0,i)
    print(i,src,round(b[i],2),round(d,2))
ins=[];f='';prev='0:v'
for i in range(n): ins+=['-i',f'seg_{i}.mp4']
for i in range(1,n):
    f+=f'[{prev}][{i}:v]xfade=transition=fade:duration={X}:offset={b[i]-X/2:.3f}[x{i}];'; prev=f'x{i}'
subprocess.run(['ffmpeg','-y','-loglevel','error']+ins+['-filter_complex',f.rstrip(';'),'-map',f'[{prev}]','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',f'bg_{tag}.mp4'],check=True)
OD=f'/Users/panda/Development/private/wooden-roll/output/audio/cupit_{tag}'; os.makedirs(OD,exist_ok=True)
subprocess.run(['cp','vo_full.wav',OD+'/full_audio.wav'],check=True)
TR={'Perdón, ¿dónde está el éxito?':'Excuse me, where is the success?','¿El éxito? Eso nadie lo sabe.':'Success? Nobody knows that.','Querías decir: la salida. Está ahí.':"You meant: the exit. It's right there.",'La salida. Gracias.':'The exit. Thanks.'}
def ph(t):
    p=col[t['speaker']]+t['phrase'].replace('\n','\\N')
    return p+('\\N{\\fs72\\i1\\c&HE6E6E6&}'+TR[t['phrase']] if t['phrase'] in TR else '')
tl=[{'index':i,'phrase':ph(t),'startSeconds':t['startSeconds'],'endSeconds':t['endSeconds']} for i,t in enumerate(T)]
json.dump(tl,open(OD+'/timeline.json','w'),indent=1,ensure_ascii=False)
y=yaml.safe_load(open(os.path.expanduser('~/qwen-edit-lab/ep2/ep2_v5.yaml')))
a=y['steps'][0]; v=y['steps'][1]
a.update({'outDir':OD,'skipIfExists':True,'text':'x'})
v['backgroundVideo']=f'{HERE}/bg_{tag}.mp4'; v['output']=f'{HERE}/cup_{tag}.mp4'; v['audioDir']=OD
v['hookText']="Éxito does NOT mean exit"
v['outroText']="{\\an5\\pos(540,1450)}The Cup Hears\nA new overheard mistake\nevery episode\n\nSubscribe to follow\n@StudyGoTogether"
yaml.safe_dump({'steps':[a,v],'youtube':{}},open(f'cup_{tag}.yaml','w'),allow_unicode=True,sort_keys=False)
print("BUILD_DONE")
