# vsTAAmbk_lite functional test 11: vszip NNEDI3 kernel
# Coverage:
#   1) AANnedi3 uses vszip.NNEDI3 with original vsTAAmbk defaults (nsize=3, nns=1, qual=2)
#   2) aatype=3 / "Nnedi3" selection and end-to-end render
#   3) vszip extra kwargs passthrough (etype / pscrn / int16_predictor / nsize / nns / qual)
#   4) mixed kernels per plane and 10-bit down8=False
# Usage: python test/test11_nnedi3.py
import sys
import numpy as np
import vapoursynth as vs
from common import core, source, check, planes, digest, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)

# ---- Kernel selection & parameter mapping/defaults ----
gray = core.std.ShufflePlanes(src, 0, vs.GRAY)
aa = taa.AANnedi3(gray)
check(aa.nnedi3.signature == core.vszip.NNEDI3.signature,
      "kernel selection: vszip.NNEDI3")
check(aa.nnedi3_args == {'nsize': 3, 'nns': 1, 'qual': 2},
      "defaults match original AANnedi3 (nsize=3, nns=1, qual=2)")

# ---- End-to-end render ----
out = taa.TAAmbk(src, aatype=3, mtype=0)
check(out.format.id == src.format.id and out.width == W and out.height == H and out.num_frames == FRAMES,
      "end-to-end: format/size/frame count preserved")
check(digest(out) != digest(src), "end-to-end: NNEDI3 AA changes the picture")
check(digest(taa.TAAmbk(src, aatype="Nnedi3")) == digest(taa.TAAmbk(src, aatype=3)),
      'aatype="Nnedi3" equals 3')

# ---- vszip-specific kwargs ----
aa_kw = taa.AANnedi3(gray, nsize=1, nns=3, qual=1, etype=1, pscrn=4, int16_predictor=False)
check(aa_kw.nnedi3_args == {
    'nsize': 1, 'nns': 3, 'qual': 1, 'etype': 1, 'pscrn': 4, 'int16_predictor': False
}, "nnEDI3 kwargs passthrough (nsize/nns/qual/etype/pscrn/int16_predictor)")
out_kw = taa.TAAmbk(src, aatype=3, mtype=0, nsize=1, nns=3, qual=1, etype=1, pscrn=4, int16_predictor=False)
check(out_kw.format.id == src.format.id and out_kw.width == W and out_kw.height == H,
      "nnEDI3 kwargs end-to-end render")

# ---- Per-plane mixed kernels ----
p_src, p_out = planes(src), planes(taa.TAAmbk(src, aatype=2, aatypeu=3, aatypev=0, mtype=0))
check(not np.array_equal(p_src[0], p_out[0]), "mixed kernels: Y processed by EEDI3")
check(not np.array_equal(p_src[1], p_out[1]), "mixed kernels: U processed by NNEDI3")
check(np.array_equal(p_src[2], p_out[2]), "mixed kernels: V skipped (aatypev=0)")

# ---- 10-bit down8=False ----
src10 = source(vs.YUV420P10, W, H, 2)
out10 = taa.TAAmbk(src10, aatype=3, mtype=0, down8=False)
check(out10.format.bits_per_sample == 10, "10-bit processed directly (down8=False, bit depth preserved)")

sys.exit(finish("test11"))
