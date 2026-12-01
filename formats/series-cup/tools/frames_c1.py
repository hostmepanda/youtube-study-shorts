import os,json,requests,time,sys
from dotenv import load_dotenv
load_dotenv("/Users/panda/Development/private/youtube-study-shorts/.env")
B="https://core.premiss.ru/api/v2"; H={"Authorization":"Bearer "+os.environ["PREMISS_API_KEY"]}
O=os.path.dirname(os.path.abspath(__file__))
def run(t,files):
    r=requests.post(B+"/tasks",headers=H,data={"task":json.dumps(t)},files=[("file",(os.path.basename(f),open(f,"rb"),"image/png")) for f in files],timeout=120)
    if r.status_code>=300: print("POST fail",r.status_code,r.text[:300],flush=True); return None,0
    i=r.json()["data"]["id"]; t0=time.time()
    while time.time()-t0<1800:
        try: d=requests.get(f"{B}/tasks/{i}",headers=H,timeout=30).json()["data"]
        except Exception: time.sleep(10); continue
        if d["status"] in("completed","failed"): return d,round(time.time()-t0)
        time.sleep(8)
def go(name,p,files,seed):
    d,s=run({"steps":[{"name":"image-edit","options":{"prompt":p,"resolution":"704x1280","seed":seed}}]},files)
    if not d: return
    u=(d.get("output") or {}).get("image_edit_url"); print(name,d["status"],s,d.get("error"),flush=True)
    if u: open(f"{O}/{name}.png","wb").write(requests.get(u,timeout=60).content)
P="Replace the plain beige background with a cozy cafe scene: a wooden cafe table in the foreground by a window, soft warm morning light, blurred cafe interior behind. On the table stand two cute paper coffee cups side by side, each cup with a pair of small round black eyes and a tiny smile drawn on its front, the left cup white with a brown cardboard sleeve, the right cup white with a red lid. No humans, no hands, no people anywhere. Vertical 9:16."
for sd in (11,12,13,14): go(f"T_s{sd}",P,[O+"/blank.png"],sd)
print("DONE",flush=True)
