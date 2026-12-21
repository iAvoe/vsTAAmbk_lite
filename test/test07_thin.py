# vsTAAmbk_lite functional test 07: AWarp line thinning
# Coverage: thin / kwargs awarp_thresh
# Usage: python test/test07_thin.py
import sys
import vapoursynth as vs
from common import core, source, check, digest, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("awarp", "tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)
base = digest(src)

for kw in ({"thin": 1}, {"thin": 2}, {"thin": 2, "awarp_thresh": 64}, {"thin": 3, "awarp_thresh": 192}):
    out = taa.TAAmbk(src, **kw)
    check(out.format.id == src.format.id and out.width == W and out.height == H,
          "%s: format and resolution preserved" % kw)
    check(digest(out) != base, "%s: output differs from source" % kw)

sys.exit(finish("test07"))