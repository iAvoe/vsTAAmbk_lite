# vsTAAmbk_lite functional test 04: sharpen / soothe / repair
# Coverage: sharp (0<sharp<1 convolution sharpening, -1 Contra-Sharpen) /
# postaa toggle / aarepair +/- / invalid sharp errors
# Usage: python test/test04_sharp_repair.py
import sys
import vapoursynth as vs
from common import core, source, check, digest, expect_error, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("tcanny", "zsmooth", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)
base = digest(src)

for kw in ({"sharp": 0.5}, {"sharp": 0.9}, {"sharp": -1},
           {"sharp": 0.5, "postaa": False}, {"aarepair": 2}, {"aarepair": -2}):
    out = taa.TAAmbk(src, **kw)
    check(out.format.id == src.format.id and out.width == W and out.height == H,
          "%s: format and resolution preserved" % kw)
    check(digest(out) != base, "%s: output differs from source" % kw)

expect_error(lambda: taa.TAAmbk(src, sharp=1), "sharp=1 rejected (LSFmod removed)", "LSFmod")
expect_error(lambda: taa.TAAmbk(src, sharp=1.5), "sharp=1.5 rejected", "LSFmod")

sys.exit(finish("test04"))