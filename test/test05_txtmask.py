# vsTAAmbk_lite functional test 05: subtitle-protection mask
# Coverage: txtmask / txtfade / showmask=-1 (output mask only)
# Usage: python test/test05_txtmask.py
import sys
import numpy as np
import vapoursynth as vs
from common import core, source, check, planes, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 12   # txtfade needs enough frames
avail = load_plugins(required=("tcanny", "vszip"))
# The subtitle mask condition is "bright + neutral chroma" -> set chroma planes to neutral
src = source(vs.YUV420P8, W, H, FRAMES, chroma_noise=False)

out = taa.TAAmbk(src, txtmask=200, txtfade=10)
check(out.format.id == src.format.id and out.width == W and out.height == H,
      "txtmask=200 txtfade=10: format and resolution preserved")

out_nf = taa.TAAmbk(src, txtmask=220, txtfade=0)
check(out_nf.format.id == src.format.id and out_nf.width == W, "txtmask=220 txtfade=0: format preserved")

# showmask=-1 outputs the mask only; the bright box (peak 255 > lthr=200) should
# be fully protected
mask = taa.TAAmbk(src, txtmask=200, showmask=-1)
check(mask.format.color_family == vs.GRAY and mask.width == W and mask.height == H,
      "showmask=-1: outputs GRAY mask, resolution preserved")
m = planes(mask, 0)[0] == 255
by, bx = slice(H // 4, H // 2), slice(W // 4, W // 2)
check(bool(m[by, bx].all()), "txtmask: entire bright-box area protected (mask=255)")
p_src, p_out = planes(src), planes(out)
check(np.array_equal(p_src[0][m], p_out[0][m]), "txtmask: protected area output identical to source")
check(bool((~m).any()) and not np.array_equal(p_src[0][~m], p_out[0][~m]),
      "txtmask: unprotected area processed")

sys.exit(finish("test05"))