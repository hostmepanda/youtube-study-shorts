exec(open('/Users/panda/qwen-edit-lab/cup/frames_c1.py').read().split("P=\"Replace")[0])
from concurrent.futures import ThreadPoolExecutor
BASE=("Keep this image exactly as it is: the same hallway, the same wall, the same trash bin, the same two paper cups with identical size, position, colors, lids, sleeve and body shape, the same camera framing. "
"Change only the facial expressions of the cups, nothing else. Both cups stay perfectly upright. No people, no hands. Vertical 9:16. ")
V={
 "A":"The right cup with the red lid has a hopeful polite smile with a small open mouth as if asking a question; the left cup with the brown sleeve looks at it calmly.",
 "B":"The left cup with the brown sleeve has raised eyebrows and a puzzled small round open mouth; the right cup with the red lid keeps a proud hopeful smile.",
 "C":"The right cup with the red lid looks confused with a small sweat drop on its side; the left cup with the brown sleeve looks puzzled with a tilted friendly smile.",
 "D":"The left cup with the brown sleeve is explaining with a friendly open mouth; the right cup with the red lid listens with raised eyebrows.",
 "E":"The right cup with the red lid has a relieved happy smile with closed eyes; the left cup with the brown sleeve smiles warmly.",
}
with ThreadPoolExecutor(5) as ex:
    for k,v in V.items():
        for sd in (81,82):
            ex.submit(go,f"es/TM{k}_s{sd}",BASE+v,[O+"/es/TB_s101.png"],sd)
print("M_DONE",flush=True)
