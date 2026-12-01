exec(open('/Users/panda/qwen-edit-lab/cup/frames_c1.py').read().split("P=\"Replace")[0])
from concurrent.futures import ThreadPoolExecutor
P=("Keep the two paper cups exactly as in the reference image: the left cup white with a brown cardboard sleeve and white lid, the right cup white with a red lid, same small round black eyes and tiny smile, same size, same camera framing. "
"Replace the Spanish bar with a plain public hallway of a shopping mall: a clean beige wall, a framed evacuation plan poster on the wall showing a simple floor map with red arrows and a red dot, no readable text on it, and next to it a glass door with a bright green rectangular EXIT sign above it. "
"The two cups stand side by side on the flat closed lid of a grey metal public trash bin, the bin fills the bottom of the frame and the cups are in the middle of the frame. Soft fluorescent light. No people, no hands. Vertical 9:16.")
with ThreadPoolExecutor(4) as ex:
    for sd in (101,102,103,104): ex.submit(go,f"es/TB_s{sd}",P,[O+"/es/ES_s94.png"],sd)
print("BASE_DONE",flush=True)
