# vsTAAmbk_lite functional test 02: all mtype values
# Coverage: mtype = None(default) / 0 / 1/'Sobel' / 2/'Robert' / 3/'Prewitt' /
# 4/'TEdge' / 5/'Canny_Old' / 'Canny' / 'Unknown'(error)
# Note: mtype=6/'MSharpen' requires the msmoosh plugin; the dependency was
# removed, so it is out of scope for this test
# Usage: python test/test02_mtype.py
import sys
import vapoursynth as vs
from common import core, source, check, digest, expect_error, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("tcanny", "zsmooth", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)
base = digest(src)

for mtype in (None, 0, 1, "Sobel", 2, "Robert", 3, "Prewitt", 4, "TEdge", 5, "Canny_Old", "Canny"):
    out = taa.TAAmbk(src, mtype=mtype)
    check(out.format.id == src.format.id and out.width == W and out.height == H,
          "mtype=%r: format and resolution preserved" % (mtype,))
    check(digest(out) != base, "mtype=%r: output differs from source" % (mtype,))

# Numeric values and string aliases are equivalent
for num, name in ((1, "Sobel"), (2, "Robert"), (3, "Prewitt"), (4, "TEdge"), (5, "Canny_Old")):
    check(digest(taa.TAAmbk(src, mtype=num)) == digest(taa.TAAmbk(src, mtype=name)),
          "mtype=%d equals %r" % (num, name))

expect_error(lambda: taa.TAAmbk(src, mtype="Unknown"), "mtype='Unknown' rejected", "unknown mtype")

sys.exit(finish("test02"))