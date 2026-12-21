# vsTAAmbk_lite shared test utilities:
#   - Plugins are loaded on demand from dependencies_Win_x64 (namespaces already
#     auto-loaded by the system are skipped; missing files are not an error)
#   - Test sources are generated deterministically with BlankClip + numpy,
#     no external video files needed
# Usage: run each test script directly with python, e.g. python test/test01_aa_core.py
import hashlib
import os
import sys

import numpy as np
import vapoursynth as vs

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TEST_DIR)
DEPS = os.path.join(ROOT, "dependencies_Win_x64")
for _p in (ROOT, TEST_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

core = vs.core
FAILURES = []

# (path relative to dependencies_Win_x64, namespace)
PLUGINS = [
    (r"vszip\vszip.dll", "vszip"),
    ("TCanny.dll", "tcanny"),
    (r"zsmooth\zsmooth.dll", "zsmooth"),
    ("fmtconv.dll", "fmtc"),
    (r"mvutensils\mvutensils.dll", "mvu"),
    ("awarp.dll", "awarp"),
]


def load_plugins(required=(), any_of=()):
    """Load plugins from dependencies_Win_x64 that are not auto-loaded yet;
    return {namespace: available}.
    required: namespaces that must all be available; any_of: at least one of the
    namespaces must be available. Raises RuntimeError when missing."""
    for dll, ns in PLUGINS:
        path = os.path.join(DEPS, dll)
        if not hasattr(core, ns) and os.path.isfile(path):
            core.std.LoadPlugin(path)
    avail = {ns: hasattr(core, ns) for _, ns in PLUGINS}
    missing = [ns for ns in required if not avail.get(ns)]
    if any_of and not any(avail.get(ns) for ns in any_of):
        missing.append("/".join(any_of))
    if missing:
        raise RuntimeError("missing required plugin(s) (put them in %s): %s" % (DEPS, ", ".join(missing)))
    return avail


def source(fmt=vs.YUV420P8, width=160, height=120, frames=5, seed=123, chroma_noise=True):
    """Deterministic synthetic source (BlankClip + numpy): all planes are
    full-range noise; plane 0 adds a diagonal gradient and a hard-edged bright
    box (for AA / edge-mask use).
    When chroma_noise=False the chroma planes are set to neutral values
    (needed by text-mask tests)."""
    base = core.std.BlankClip(format=fmt, width=width, height=height, length=frames)
    f0 = base.get_frame(0)
    shapes = [np.asarray(f0[p]).shape for p in range(f0.format.num_planes)]
    rng = np.random.default_rng(seed)
    peak = (1 << f0.format.bits_per_sample) - 1
    ph, pw = shapes[0]
    yy, xx = np.mgrid[0:ph, 0:pw]
    grad = ((xx + yy) * peak // max(ph + pw - 2, 1)).astype(np.uint32)
    box = (xx > pw // 4) & (xx < pw // 2) & (yy > ph // 4) & (yy < ph // 2)
    datas = []
    for _ in range(frames):
        planes = []
        for p, sh in enumerate(shapes):
            if p > 0 and not chroma_noise:
                planes.append(np.full(sh, peak // 2, dtype=np.uint32))
                continue
            noise = rng.integers(0, peak + 1, size=sh, dtype=np.uint32)
            if p == 0:
                noise = np.where(box, peak, noise // 2 + grad // 2)
            planes.append(noise)
        datas.append(planes)

    def mod(n, f):
        g = f.copy()
        for p in range(f.format.num_planes):
            arr = np.asarray(g[p])
            if arr.dtype.itemsize == 1:
                arr[:] = datas[n][p].astype(np.uint8)
            elif arr.dtype.itemsize == 2:
                arr[:] = datas[n][p].astype(np.uint16)
            else:
                arr[:] = datas[n][p]
        return g

    return core.std.ModifyFrame(base, [base], mod)


def planes(clip, n=0):
    """List of numpy arrays of each plane of frame n."""
    f = clip.get_frame(n)
    return [np.array(f[p], copy=True) for p in range(f.format.num_planes)]


def digest(clip):
    """MD5 digest of the pixel data of all frames (for determinism /
    equivalence comparison)."""
    h = hashlib.md5()
    for f in clip.frames():
        for p in range(f.format.num_planes):
            h.update(bytes(f[p]))
    return h.hexdigest()


def check(cond, msg):
    if cond:
        print("ok  ", msg)
    else:
        FAILURES.append(msg)
        print("FAIL:", msg)


def expect_error(fn, msg, contains=""):
    """Assert that fn() raises; when contains is non-empty, also assert that the
    error message contains that substring."""
    try:
        fn()
    except Exception as e:
        check(not contains or contains in str(e), "%s (%s)" % (msg, str(e).strip().splitlines()[-1]))
    else:
        check(False, "no exception raised: " + msg)


def finish(title):
    print("%s: %d failure(s)" % (title, len(FAILURES)))
    return 1 if FAILURES else 0