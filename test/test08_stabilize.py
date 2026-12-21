# vsTAAmbk_lite functional test 08: temporal stabilization (mvutensils)
# Coverage: stabilize = 1 / 2 / 3 (temporal radius)
# Usage: python test/test08_stabilize.py
import sys
import vapoursynth as vs
from common import core, source, check, digest, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 8
avail = load_plugins(required=("mvu", "tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)
base = digest(src)

for stabilize in (1, 2, 3):
    out = taa.TAAmbk(src, stabilize=stabilize)
    check(out.format.id == src.format.id and out.width == W and out.height == H and out.num_frames == FRAMES,
          "stabilize=%d: format, resolution and frame count preserved" % stabilize)
    check(digest(out) != base, "stabilize=%d: output differs from source" % stabilize)

sys.exit(finish("test08"))