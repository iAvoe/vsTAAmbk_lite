# vsTAAmbk_lite functional test 09: EEDI3 kwargs and the src parameter
# Coverage: kwargs alpha / beta / gamma / nrad / mdis; src (explicit reference
# clip) and format/resolution mismatch errors
# Usage: python test/test09_kwargs_misc.py
import sys
import vapoursynth as vs
from common import core, source, check, digest, expect_error, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)

for kw in ({"alpha": 0.8}, {"beta": 0.1, "gamma": 10}, {"nrad": 2, "mdis": 40},
           {"alpha": 0.2, "beta": 0.4, "gamma": 30, "nrad": 3, "mdis": 15}):
    out = taa.TAAmbk(src, **kw)
    check(out.format.id == src.format.id and out.width == W and out.height == H,
          "%s: format and resolution preserved" % kw)

# src=: a second source instance with identical content (same seed) used as the
# explicit reference clip; output should match the default pipeline
ref = source(vs.YUV420P8, W, H, FRAMES)
check(digest(ref) == digest(src), "src=: reference clip with identical content generated consistently")
check(digest(taa.TAAmbk(src, src=ref)) == digest(taa.TAAmbk(src)), "src=: output matches the default pipeline")

# src= format / resolution mismatch -> error
expect_error(lambda: taa.TAAmbk(src, src=source(vs.YUV420P10, W, H, FRAMES)),
             "src= format mismatch rejected", "format mismatch")
expect_error(lambda: taa.TAAmbk(src, src=source(vs.YUV420P8, W // 2, H // 2, FRAMES)),
             "src= resolution mismatch rejected", "resolution mismatch")

sys.exit(finish("test09"))