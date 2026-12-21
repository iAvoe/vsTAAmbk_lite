# vsTAAmbk_lite functional test 01: AA kernels and basic parameters
# Coverage: default pipeline / aatype=0 (passthrough) / aatype="Eedi3" /
# aatypeu=aatypev=0 (Y only) / strength / cycle / down8 (incl. LimitFilter
# argument-order regression) / GRAY / error cases
# Usage: python test/test01_aa_core.py (sources are generated deterministically
# by BlankClip, no external video needed)
import sys
import numpy as np
import vapoursynth as vs
from common import core, source, check, planes, digest, expect_error, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 5
avail = load_plugins(required=("tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)

# Default pipeline: format/resolution preserved, and AA really changes the picture
out = taa.TAAmbk(src)
check(out.format.id == src.format.id and out.width == W and out.height == H, "default: format and resolution preserved")
check(digest(out) != digest(src), "default: AA changes the picture")

# aatype=0: all AA off and all other parameters off -> output identical to the source
check(digest(taa.TAAmbk(src, aatype=0)) == digest(src), "aatype=0: passthrough, output identical to source")

# String form and numeric form are equivalent
check(digest(taa.TAAmbk(src, aatype="Eedi3")) == digest(taa.TAAmbk(src, aatype=2)), 'aatype="Eedi3" equals 2')

# aatypeu=aatypev=0: only the Y plane is processed, chroma unchanged
p_src, p_out = planes(src), planes(taa.TAAmbk(src, aatypeu=0, aatypev=0))
check(not np.array_equal(p_src[0], p_out[0]), "aatypeu=v=0: Y plane processed")
check(np.array_equal(p_src[1], p_out[1]) and np.array_equal(p_src[2], p_out[2]), "aatypeu=v=0: chroma planes unchanged")

# strength (pre-downscale) / cycle (AA loop count)
for kw in ({"strength": 0.25}, {"strength": 0.5}, {"cycle": 1}, {"cycle": 2}):
    o = taa.TAAmbk(src, **kw)
    check(o.format.id == src.format.id and o.width == W and o.height == H, "%s: format and resolution preserved" % kw)

# 10-bit source: down8=True (default) keeps bit depth; down8=False processes directly
src10 = source(vs.YUV420P10, W, H, 2)
check(taa.TAAmbk(src10).format.bits_per_sample == 10, "down8=True: 10-bit output bit depth preserved")
check(taa.TAAmbk(src10, down8=False).format.bits_per_sample == 10, "down8=False processes 10-bit directly")

# down8 LimitFilter argument-order regression: small differences keep the source
# (quantization loss compensated), large differences keep the AA result.
# Clean GRAY10 source (constant background + bright box): the 8-bit round trip
# inside the box yields 1020 (quantization loss), the output should be the source
# value 1023; reversed arguments would pick the round-tripped 1020; edge AA should
# take effect
clean = core.std.BlankClip(format=vs.GRAY10, width=W, height=H, length=1, color=[512])


def _paint_box(n, f):
    g = f.copy()
    arr = np.asarray(g[0])
    arr[H // 4:H // 2, W // 4:W // 2] = 1023
    return g


clean = core.std.ModifyFrame(clean, [clean], _paint_box)
p_in, p_out = planes(clean), planes(taa.AAEedi3(clean, down8=True).out())
box = np.zeros((H, W), dtype=bool)
box[H // 4 + 6:H // 2 - 6, W // 4 + 6:W // 2 - 6] = True   # inside the box (avoiding the AA transition zone)
check(np.array_equal(p_in[0][box], p_out[0][box]), "down8 LimitFilter: quantization loss inside the box restored from source (1023)")
check(not np.array_equal(p_in[0], p_out[0]), "down8 LimitFilter: edge AA takes effect (output differs from source)")

# GRAY source
g = taa.TAAmbk(source(vs.GRAY8, W, H, 2))
check(g.format.id == vs.GRAY8 and g.width == W and g.height == H, "GRAY8: format and resolution preserved")

# Error cases
expect_error(lambda: taa.TAAmbk(src, aatype=1), "aatype=1 rejected (only EEDI3 supported)", "only Eedi3")
expect_error(lambda: taa.TAAmbk(source(vs.RGB24, W, H, 2)), "RGB source rejected", "Unsupported color family")

sys.exit(finish("test01"))