# vsTAAmbk_lite

A mini version of vsTAAmbk: keeps only **EEDI3 / NNEDI3** antialiasing (both via vszip), removes all script dependencies on `mvsfunc` / `havsfunc`, and replaces deprecated dependencies with current ones.

The clip is first anti-aliased (AA), then the AA result replaces the original frame only inside the region specified by an edge mask; the rest of the frame is left untouched, so jaggies are removed while original detail is preserved as much as possible.

- 中文版：[README-ZH.md](README-ZH.md)
* Upstream project: [vsTAAmbk](https://www.nmm-hd.org/newbbs/viewtopic.php?f=23&t=1666) (an antialiasing script ported from Avisynth; the original English notes are in `README_src.md`)

## Requirements

* VapourSynth R55 or newer

### Plugins

**Required**: [vszip (GitHub/dnjulek)](https://github.com/dnjulek/vapoursynth-zip)
* Can be installed via `pip install vapoursynth-vszip`, but the pip-installed dll is not autoloaded for VapourSynth R73 and earlier versions, since the plugin location differs
* `vszip.EEDI3` / `vszip.NNEDI3` AA kernels, pure CPU implementations, about 3~4 times faster than `eedi3m` at 1080p
* `vszip.NNEDI3` needs `nnedi3_weights.bin` beside the plugin (bundled in vszip archive), about 1/3 times faster than `vszip.EEDI3` at 1080p

A RuntimeError is raised when the selected vszip kernel is not loaded.

**Optional (only for the extended features)**

| Plugin                                                                                                         | Condition                                                                |
|----------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|
| [tcanny (GitHub/HomeOfVapourSynthEvolution)](https://github.com/HomeOfVapourSynthEvolution/VapourSynth-TCanny) | default mask `mtype=1` (Sobel), `mtype=5` (`Canny_Old`), `mtype='Canny'` |
| [zsmooth (GitHub/adworacz)](https://github.com/adworacz/zsmooth) | `mtype='Prewitt'/'TEdge'/'Canny_Old'`; `sharp=-1`; `aarepair≠0` (namespace `zsmooth`) |
| [mvutensils (GitHub/myrsloik)](https://github.com/myrsloik/mvutensils)                                         | `stabilize≠0` (namespace `mvu`)                                          |
| [awarp (GitHub/HolyWu)](https://github.com/HolyWu/VapourSynth-AWarp)                                           | `thin≠0` (namespace `awarp`)                                             |
| [fmtconv (GitHub/EleonoreMizo)](https://github.com/EleonoreMizo/fmtconv)                                       | fallback when built-in resize / bit-depth conversion fails               |

> Windows x64 runtime dependencies are bundled with the repository in the `dependencies_Win_x64\` for testing, (`awarp.dll`, `fmtconv.dll`, `TCanny.dll`, plus the `mvutensils\`, `vszip\` and `zsmooth\` subdirectories);
> 
> The test scripts under `test\` load plugins from that directory.
> 
> The x64 dependencies are provided (most VapourSynth filters do not support 32-bit).

### Differences between mvutensils and legacy mvtools

`stabilize` moved from legacy mvtools (`mv`) to [mvutensils](https://github.com/myrsloik/mvutensils) (`mvu`). Differences in mvutensils are:
* **Default parameters**
  * mvutensils removed the truemotion preset and uses fixed defaults `lsad=400, pnew=25, pzero=25` (legacy mvtools defaults: `lsad=1200, pnew=50, pzero=50`)
  * For identical behavior, add `lsad=1200, pnew=50, pzero=50` to the `mvu.AnalyseMany` call in `temporal_stabilize()`
* **thscd2 scale**
  * When passing `thscd2` to `Degrain` manually, it is now a 0–100 percentage float (default 51), no longer the legacy 0–256 integer (default 130)
  * vsTAAmbk itself never passes this parameter; it only affects manual adjustment

## Usage

```python
import vsTAAmbk_lite as taa

clip1 = taa.TAAmbk(clip)                       # default: EEDI3 AA + Sobel edge mask
clip2 = taa.TAAmbk(clip, aatypeu=0, aatypev=0) # AA on luma plane only
clip3 = taa.TAAmbk(clip, mtype=0)              # no mask, AA the whole frame
clip4 = taa.TAAmbk(clip, aatype=3)             # NNEDI3 AA (or aatype="Nnedi3")
```

## Parameters

```python
TAAmbk(clip, aatype=2, aatypeu=None, aatypev=None, strength=0.0, cycle=0, mtype=None, mclip=None,
       mthr=None, mlthresh=None, mpand=(0, 0), txtmask=0, txtfade=0, thin=0, sharp=0,
       aarepair=0, postaa=None, src=None, stabilize=0, down8=True, showmask=0, **kwargs)
```

| Parameter           | Default                                   | Description                                                                                                                                                                                                                                                                                                                                                           |
|---------------------|-------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `clip`              | —                                         | The “sauce”. YUV, Gray, any subsampling, 8 / 10 / 16-bit integer formats are support. Except for RGB, it is not supported.                                                                                                                                                                                                                                            |
| `aatype`            | 2                                         | AA kernel for the Y plane. Accepts `2` / `'Eedi3'` (vszip.EEDI3), `3` / `'Nnedi3'` (vszip.NNEDI3), or `0` (skip the plane); any other value raises.                                                                                                                                                                                                                   |
| `aatypeu`/`aatypev` | same as aatype                            | AA kernels for the U / V planes (YUV clips only). Set to `0` to skip a plane, e.g. process the Y plane only. Different kernels may be mixed per plane.                                                                                                                                                                                                                |
| `strength`          | 0                                         | Predown (early downscale) strength within `0–0.5`, Y plane only. Helps with severe jaggies caused by poor upsampling.                                                                                                                                                                                                                                                 |
| `cycle`             | 0                                         | # of AA kernel cycles (0 = once). For very-rough and 3D jaggies.                                                                                                                                                                                                                                                                                                      |
| `mtype`             | 0 when all AA planes are off, otherwise 1 | Edge mask type; the mask is always built at 8-bit:<br />`0`: no mask<br />`1` / `'Sobel'`: Sobel mask (TCanny-based)<br />`2` / `'Robert'`: Robert mask<br />`3` / `'Prewitt'`: Prewitt mask<br />`4` / `'TEdge'`: TEdge mask<br />`5` / `'Canny_Old'`: legacy continuous Canny mask<br />`6`: same as `5` (msmoosh removed)<br />`'Canny'`: new binarized Canny mask |
| `mclip`             | None                                      | Use a user-supplied mask clip instead of building an internal mask. Resolution, bitdepth and format must match the clip.                                                                                                                                                                                                                                              |
| `mthr`              | 24                                        | Mask threshold. Smaller values give larger masks. Accepts list / tuple to build multi-level masks together with `mlthresh`.                                                                                                                                                                                                                                           |
| `mlthresh`          | None                                      | Luma boundaries for multi-level masks, given as list / tuple.                                                                                                                                                                                                                                                                                                         |
| `mpand`             | (0, 0)                                    | List / tuple specifying how many Maximum (dilate) / Minimum (erode) passes to apply to the mask.                                                                                                                                                                                                                                                                      |
| `txtmask`           | 0                                         | Build a mask protecting white subtitles (YUV clips only). Value is a luma threshold (0–255): regions brighter than the threshold with chroma near 128±2 are treated as subtitles and keep the original frame (no AA).                                                                                                                                                 |
| `txtfade`           | 0                                         | Fade-in / fade-out frames for the subtitle mask, for subtitles that fade in and out.                                                                                                                                                                                                                                                                                  |
| `thin`              | 0                                         | Thin / warp lines with AWarp before AA (requires the awarp plugin). Implemented by `_awarp_thin()`: Sobel-composed gradient mask (with threshold normalization and range clamping), blurred, then warped; for YUV the mask is composed from the Y plane only. Threshold adjustable via `awarp_thresh` (default 128).                                                  |
| `sharp`             | 0                                         | Post-AA sharpening:<br />`0`: none<br />`0 < sharp < 1`: convolution sharpening (similar to Avisynth's sharpen)<br />`-1`: Contra-Sharpen (requires zsmooth)<br />Other values raise (LSFmod removed along with the havsfunc dependency; use the two forms above).                                                                                                       |
| `aarepair`          | 0                                         | Remove artifacts introduced by the AA kernel via Repair. Positive: `Repair(src, processed, mode=aarepair)`; negative: `Repair(processed, src, mode=-aarepair)` (requires zsmooth).                                                                                                                                                                                       |
| `postaa`            | True when 0.4 ≤ `abs(sharp)` ≤ 1          | Decide whether to engage counter sharpening-induced jaggies with soothe (temporal average of the diff).                                                                                                                                                                                                                                                               |
| `src`               | clip                                      | Reference clip used for sharpening, repair and mask merging; requires equal pixel format and resolution.                                                                                                                                                                                                                                                              |
| `stabilize`         | 0                                         | Stabilize temporal changes with mvutensils (`mvu.Super` → `mvu.AnalyseMany` → `mvu.Degrain` denoises the diff between clip and src, then adds it back); value is the temporal radius 1–3 (requires the mvutensils plugin; see above for differences from legacy mvtools).                                                                                             |
| `down8`             | True                                      | When True, reduce bitdepth to 8-bit before AA and restore afterward, using LimitFilter to reduce bit-depth conversion loss.                                                                                                                                                                                                                                           |
| `showmask`          | 0                                         | Return normal result or something else:<br />`0` normal result; `1` mask only; `2` mask stacked above the clip; `3` mask interleaved with the clip frame by frame; `-1` text mask only.                                                                                                                                                                               |
| `**kwargs`          | —                                         | Passed arguments to AA kernel and mask functions. Common: EEDI3 `alpha` (0.5) / `beta` (0.2) / `gamma` (20) / `nrad` (3) / `mdis` (30); NNEDI3 `nsize` (3) / `nns` (1) / `qual` (2) / `etype` (0) / `pscrn` (2) / `int16_predictor` (vszip default `True`; only passed when specified); TCanny mask `sigma` / `t_h` / `t_l` / `gmmax` / `scale`; thin `awarp_thresh` (default 128). |

## Differences from the full version

Relative to the full `vsTAAmbk_src.py`:

1. **Only the vszip EEDI / NNEDI AA kernels are kept**
   - Eedi2 / SangNom variants and `daa()` (preaa) removed
   - `aatype` accepts only `0` / `2` (`'Eedi3'`) / `3` (`'Nnedi3'`)
   - The original version uses `eedi3m.EEDI3CL` and `znedi3.nnedi3` / `nnedi3.nnedi3`; the lite version uses `vszip.EEDI3` and `vszip.NNEDI3`
   - Parameter compatibility: `vszip.EEDI3` accepts the same parameters/ranges as `eedi3m.EEDI3`, so the original vsTAAmbk defaults (`alpha=0.5, beta=0.2, gamma=20, nrad=3, mdis=30`) are passed through explicitly. `vszip.NNEDI3` has the same parameter names and value ranges as classic `nnedi3` (`nsize` 0–6, `nns` 0–4, `qual` 1–2, `etype` 0–1, `pscrn` 0–4), but its plugin defaults (`nsize=6, qual=1`) differ from vsTAAmbk's original `AANnedi3` defaults (`nsize=3, nns=1, qual=2`); the wrapper explicitly sets the original defaults and additionally passes `etype`, `pscrn`, `int16_predictor` when provided

2. **mvsfunc dependency removal**
   - Inline `_depth()` / `_limit_filter()` replace `mvf.Depth` / `mvf.LimitFilter`
   - Fixed the LimitFilter argument order in `AAParent.output()`

3. **havsfunc dependency removal**
   - `dark` (Toon) parameter removed
   - LSFmod branches for `sharp ≥ 1` and `-1 < sharp < 0` removed

4. **CUDA / OpenCL and preaa removal**
   - Removed `preaa`, `dark`, `cuda`, `cuda_num_streams`, `cuda_device`, `cuda_faster`
   - Removed `opencl`, `opencl_device`

5. **soothe simplifcation**
   - Calls `std.AverageFrames` directly
   - No fallback to `misc.AverageFrames` / `focus2.TemporalSoften2`

6. **stabilize switched from mvtools to mvutensils**
   - `core.mv.Super / Analyse / Degrain1~3` replaced by `core.mvu.Super / AnalyseMany / Degrain`
   - `blksize=16, overlap=8` moved to Super
   - `onelevel=True` replaces `levels=1`

7. **thin switched from AWarpSharp2 to AWarp**
   - `warp.AWarpSharp2` replaced by `_awarp_thin()`
   - `_awarp_thin()` implementation:
     - Sobel gradient composition
     - Threshold normalization and range clamping
     - Blurred mask warped by `awarp.AWarp`
   - Threshold adjustable via `awarp_thresh`

8. **msmoosh (MSharpen) mask removal**
   - `mask_msharpen()` and the `'MSharpen'` mtype removed, no libmsmoosh.dll dependency
   - The original project is abandoned: [vapoursynth-msmoosh](https://github.com/dubhatervapoursynth/vapoursynth-msmoosh)
   - `mtype=6` is kept as an alias of `5` (`Canny_Old`)

## Notes

* RGB raises an `Unsupported color family` error
* Cannot guarantee 1:1 replication to original filter's effects

### Files

| File                    | Description                                                                                                                                                                                        |
|-------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `vsTAAmbk_lite.py`      | The script itself — a single-file lite version; import `TAAmbk` from it                                                                                                                            |
| `vsTAAmbk_src.py`       | Full version of the upstream script (all AA kernels, requires mvsfunc / havsfunc), for reference only                                                                                              |
| `README_src.md`         | Original English notes of the upstream project                                                                                                                                                     |
| `test/`                 | Functional tests `test01`–`test11`: AA core, mtype, mask parameters, sharpening / repair, subtitle mask, showmask, thin, stabilize, kwargs / src, vszip EEDI3 / NNEDI3 kernels; shared helpers in `test/common.py` |
| `dependencies_Win_x64/` | Bundled Windows x64 runtime plugins (`awarp.dll`, `fmtconv.dll`, `TCanny.dll`, plus the `mvutensils\`, `vszip\` and `zsmooth\` subdirectories); loaded by the test scripts            |

## Tests

The test scripts under `test\` generate footage deterministically with BlankClip + numpy (no external video files needed) and load plugins on demand from `dependencies_Win_x64\`; run them directly with python:

```bash
python test\test01_aa_core.py
```

Each script prints ok/FAIL per check and returns a non-zero exit code on failure; shared helpers (footage generation `source()`, plugin loading `load_plugins()`, `check()` / `expect_error()`, etc.) live in `test\common.py`.

## License and Credit

1. This project references the original [vsTAAmbk](https://github.com/HomeOfVapourSynthEvolution/vsTAAmbk) project, which is licensed under GPL-3.0; therefore this project also uses the GPL-3.0 license.
2. I do not consider myself the author of this project. The code for this project was primarily written using the AI model Qwen4-35b-a3b-Ukisai-GSQ-RCQ-IQ3_s (vibe coding).
3. I was mainly responsible for planning, documentation, research, and testing; I did not write any code.