# vsTAAmbk_lite functional test 10: vszip EEDI3 kernel
# Coverage:
#   1) AAEedi3 uses vszip.EEDI3
#   2) End-to-end render (all-frame AA / kwargs passthrough)
#   3) 10-bit source processed directly with down8=False (vszip supports any bit depth)
# Usage: python test/test10_vszip.py
import sys
import vapoursynth as vs
from common import core, source, check, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("vszip",))
src = source(vs.YUV420P8, W, H, FRAMES)

# ---- Kernel selection ----
gray = core.std.ShufflePlanes(src, 0, vs.GRAY)
check(taa.AAEedi3(gray).eedi3.signature == core.vszip.EEDI3.signature,
      "kernel selection: vszip.EEDI3")

# ---- End-to-end render ----
out = taa.TAAmbk(src, mtype=0)
check(out.format.id == src.format.id and out.width == W and out.height == H and out.num_frames == FRAMES,
      "end-to-end: format/size/frame count preserved")

out_kw = taa.TAAmbk(src, mtype=0, alpha=0.6, beta=0.1, gamma=15, nrad=2, mdis=20)
check(out_kw.format.id == src.format.id, "kwargs passthrough (alpha/beta/gamma/nrad/mdis)")

# ---- 10-bit down8=False ----
src10 = source(vs.YUV420P10, W, H, 2)
out10 = taa.TAAmbk(src10, mtype=0, down8=False)
check(out10.format.bits_per_sample == 10, "10-bit processed directly (down8=False, bit depth preserved)")

sys.exit(finish("test10"))