# vsTAAmbk_lite functional test 03: mask-related parameters
# Coverage: mthr (low/high/multi-step) / mlthresh / mpand (dilate/erode) /
# mclip (all-white equivalence and error) / TCanny kwargs (sigma, t_h, t_l, gmmax)
# Usage: python test/test03_mask_param.py
import sys
import vapoursynth as vs
from common import core, source, check, digest, expect_error, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)

for kw in ({"mthr": 8}, {"mthr": 64}, {"mthr": [8, 64], "mlthresh": [32]},
           {"mpand": (1, 0)}, {"mpand": (0, 1)}, {"mpand": (2, 2)},
           {"mtype": 1, "sigma": 2.0, "t_h": 12.0, "t_l": 2.0, "gmmax": 128}):
    out = taa.TAAmbk(src, **kw)
    check(out.format.id == src.format.id and out.width == W and out.height == H,
          "%s: format and resolution preserved" % kw)

# All-white mclip -> every frame uses the AA result, equivalent to mtype=0
mask = core.std.BlankClip(width=W, height=H, length=FRAMES, format=src.format.id, color=[255, 128, 128])
check(digest(taa.TAAmbk(src, mclip=mask)) == digest(taa.TAAmbk(src, mtype=0)),
      "all-white mclip equivalent to mtype=0")

# mclip resolution mismatch -> RuntimeError
bad = core.std.BlankClip(width=W // 2, height=H // 2, length=FRAMES, format=src.format.id, color=[255, 128, 128])
expect_error(lambda: taa.TAAmbk(src, mclip=bad), "mclip resolution mismatch rejected", "mclip")

sys.exit(finish("test03"))