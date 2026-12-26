"""Read the bar heights of the authors' policy_times.png (commit 8326dc3, 300 dpi, the chart printed as Fig. 14a) from its pixels.
usage: python e16_digitize_fig14a.py <policy_times.png> <out.csv>"""
import sys
import numpy as np, pandas as pd
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
dark = a.sum(2) < 150
cols = np.where(dark.mean(0) > .5)[0]; L, R = cols[0], cols[-1]                       # left and right spine
rows = np.where(dark[:, L:R].mean(1) > .9)[0]; T, B = rows[rows < len(a) / 2].mean(), rows[rows > len(a) / 2].mean()   # top and bottom spine: 1e5 and 1e-3
val = lambda y: 10 ** (5 - 8 * (y - T) / (B - T))
out = []
def bars(mask, kind):
    c = np.where(mask[int(B) - 30:int(B) - 10].any(0))[0]
    for g in np.split(c, np.where(np.diff(c) > 40)[0] + 1):
        if len(g) < 60: continue
        m = (g[0] + g[-1]) // 2; seg = dark[int(T) + 20:int(B) - 20, g[0] + 15:g[-1] - 15]; full = np.where(seg.mean(1) > .95)[0]
        y = full[full < full[0] + 12].mean() + int(T) + 20; out.append((kind, m, val(y), val(y + 1) / val(y) - 1))
bars((a[..., 0] > 230) & (abs(a[..., 1] - 165) < 25) & (a[..., 2] < 60), "planner"); bars((a[..., 0] < 40) & (abs(a[..., 1] - 128) < 25) & (a[..., 2] < 40), "executor")
t = pd.DataFrame(out, columns=["part", "x", "ms", "err_per_pixel"]).sort_values(["part", "x"]); names = ["p1v2", "p2", "p3", "p4", "p5"]
t["policy"] = t.groupby("part").cumcount().map(lambda i: names[i] if i < 5 else "?"); print(t.to_string()); t.drop(columns="x").to_csv(sys.argv[2], index=False)
