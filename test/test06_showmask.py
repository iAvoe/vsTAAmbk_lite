# vsTAAmbk_lite functional test 06: showmask debug output
# Coverage: showmask = 1 (mask only) / 2 (mask + clip stacked vertically) /
# 3 (mask and clip interleaved frame by frame)
# Usage: python test/test06_showmask.py
import sys
import vapoursynth as vs
from common import core, source, check, load_plugins, finish
import vsTAAmbk_lite as taa

W, H, FRAMES = 160, 120, 3
avail = load_plugins(required=("tcanny", "vszip"))
src = source(vs.YUV420P8, W, H, FRAMES)

m1 = taa.TAAmbk(src, showmask=1)
check(m1.format.color_family == vs.GRAY and m1.width == W and m1.height == H,
      "showmask=1: outputs GRAY mask")

m2 = taa.TAAmbk(src, showmask=2)
check(m2.format.id == src.format.id and m2.width == W and m2.height == 2 * H and m2.num_frames == FRAMES,
      "showmask=2: stacked vertically, height doubled, frame count unchanged")

m3 = taa.TAAmbk(src, showmask=3)
check(m3.format.id == src.format.id and m3.width == W and m3.height == H and m3.num_frames == 2 * FRAMES,
      "showmask=3: interleaved frame by frame, frame count doubled")

sys.exit(finish("test06"))