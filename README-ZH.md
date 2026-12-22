# vsTAAmbk_lite

vsTAAmbk 的精简版本：仅保留 **EEDI3 / NNEDI3** 抗锯齿（均使用 vszip 实现），解除对 `mvsfunc` / `havsfunc` 的全部脚本依赖，并将已弃用的依赖替换为当前版本。

先对 clip 做抗锯齿（AA），再在边缘 mask 指定的区域内用 AA 结果替换原帧，其余区域保持原样，从而在消除锯齿的同时尽量保留原有细节。

- English: [README.md](README.md)
* 上游项目：[vsTAAmbk](https://www.nmm-hd.org/newbbs/viewtopic.php?f=23&t=1666)（从 Avisynth 移植的抗锯齿脚本，原始英文说明见 `README_src.md`）

## 要求

* VapourSynth R55 或更新

### 插件

**必装**：[vszip](https://github.com/dnjulek/vapoursynth-zip)
* 可通过 `pip install vapoursynth-vszip` 安装，但 pip 安装的 dll 不会被自动加载在 VapourSynth R73 或更早的版本中，因为插件路径有变
* `vszip.EEDI3` / `vszip.NNEDI3` AA 内核，纯 CPU 实现，1080p 下大约比 `eedi3m` 快约 3~4 倍
* `vszip.NNEDI3` 需要插件同目录下的 `nnedi3_weights.bin`（vszip 已打包），1080p 下大约比 `eedi3m` 快约 1/3

未加载所选 vszip 内核时抛出 RuntimeError。

**选装（仅扩展功能需要）**

| 插件                                                                                                            | 条件                                                              |
|---------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| [tcanny（GitHub/HomeOfVapourSynthEvolution）](https://github.com/HomeOfVapourSynthEvolution/VapourSynth-TCanny) | 默认 mask `mtype=1`（Sobel）、`mtype=5`（`Canny_Old`）、`mtype='Canny'` |
| [zsmooth（GitHub/adworacz）](https://github.com/adworacz/zsmooth) | `mtype='Prewitt'/'TEdge'/'Canny_Old'`；`sharp=-1`；`aarepair≠0`（命名空间 `zsmooth`） |
| [mvutensils（GitHub/myrsloik）](https://github.com/myrsloik/mvutensils)                                         | `stabilize≠0`（命名空间 `mvu`）                                       |
| [awarp（GitHub/HolyWu）](https://github.com/HolyWu/VapourSynth-AWarp)                                           | `thin≠0`（命名空间 `awarp`）                                          |
| [fmtconv（GitHub/EleonoreMizo）](https://github.com/EleonoreMizo/fmtconv)                                       | 内置 resize / 位深转换失败时的回退                                          |

> Windows x64 运行时依赖已随仓库打包在 `dependencies_Win_x64\` 目录供测试使用（`awarp.dll`、`fmtconv.dll`、`TCanny.dll` 及 `mvutensils\`、`vszip\`、`zsmooth\` 子目录）
>
> `test\` 下的测试脚本即从该目录加载插件。
>
> 仅提供 x64 依赖（绝大多数 VapourSynth 滤镜不支持 32 位）。

### mvutensils 与旧版 mvtools 的差异

`stabilize` 从旧版 mvtools（`mv`）实现换新到 [mvutensils](https://github.com/myrsloik/mvutensils)，其本身存在差异：
* **默认参数**
  * mvutensils 移除了 truemotion 预设，改用固定默认值 `lsad=400, pnew=25, pzero=25`（旧版 mvtools 默认为 `lsad=1200, pnew=50, pzero=50`）
  * 如需效果一致，可在 `temporal_stabilize()` 的 `mvu.AnalyseMany` 调用中加上 `lsad=1200, pnew=50, pzero=50`
* **thscd2 刻度**
  * 手动给 `Degrain` 传 `thscd2` 时，现在是 0–100 的百分比浮点数（默认 51），不再是旧版的 0–256 整数（默认 130）
  * vsTAAmbk 本身不传该参数，仅影响手动调整

## 用法

```python
import vsTAAmbk_lite as taa

clip1 = taa.TAAmbk(clip)                       # 默认：EEDI3 AA + Sobel 边缘 mask
clip2 = taa.TAAmbk(clip, aatypeu=0, aatypev=0) # 仅对 Y 平面 AA，色度不动
clip3 = taa.TAAmbk(clip, mtype=0)              # 不使用 mask，全帧直接 AA
clip4 = taa.TAAmbk(clip, aatype=3)             # NNEDI3 AA（或 aatype="Nnedi3"）
```

## 参数

```python
TAAmbk(clip, aatype=2, aatypeu=None, aatypev=None, strength=0.0, cycle=0, mtype=None, mclip=None,
       mthr=None, mlthresh=None, mpand=(0, 0), txtmask=0, txtfade=0, thin=0, sharp=0,
       aarepair=0, postaa=None, src=None, stabilize=0, down8=True, showmask=0, **kwargs)
```

| 参数                  | 默认值                               | 说明                                                                                                                                                                                                                                                                                                 |
|---------------------|-----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `clip`              | —                                 | 待处理的 clip。支持 YUV 与 Gray、任意抽样格式，位深 8 / 10 / 16bit 整数格式。不支持 RGB。                                                                                                                                                                                                                                     |
| `aatype`            | 2                                 | Y 平面的 AA 内核。接受 `2` / `'Eedi3'`（vszip.EEDI3）、`3` / `'Nnedi3'`（vszip.NNEDI3）或 `0`（跳过该平面），其余值报错。                                                                                                                                                                                                     |
| `aatypeu`/`aatypev` | 同 aatype                          | U / V 平面的 AA 内核（仅 YUV clip）。设为 `0` 可跳过平面，例如只处理 Y 平面；各平面可混用不同内核。                                                                                                                                                                                                                       |
| `strength`          | 0                                 | 预缩小（predown）强度，范围 0~0.5，仅作用于 Y 平面。对劣质放大造成的严重锯齿有帮助。                                                                                                                                                                                                                                                 |
| `cycle`             | 0                                 | AA 内核的循环次数（0 = 只应用一次）。用于极其严重的锯齿与 3D 锯齿。                                                                                                                                                                                                                                                            |
| `mtype`             | 所有平面 AA 均关闭时为 0，否则为 1             | 边缘 mask 类型，mask 始终在 8bit 下构建：<br />`0`：无 mask<br />`1` / `'Sobel'`：Sobel mask（基于 TCanny）<br />`2` / `'Robert'`：Robert mask<br />`3` / `'Prewitt'`：Prewitt mask<br />`4` / `'TEdge'`：TEdge mask<br />`5` / `'Canny_Old'`：旧版连续 Canny mask<br />`6`：同 `5`（msmoosh 已移除）<br />`'Canny'`：新版二值 Canny mask |
| `mclip`             | None                              | 使用自备的 mask clip，不再构建内置 mask。需自行保证 mask 的分辨率、位深、格式与 clip 匹配。                                                                                                                                                                                                                                        |
| `mthr`              | 24                                | mask 阈值。值越小，得到的 mask 越大。可传列表 / 元组，与 `mlthresh` 配合构建多段 mask。                                                                                                                                                                                                                                        |
| `mlthresh`          | None                              | 多段 mask 的亮度分界值，用列表 / 元组指定亮度区间。                                                                                                                                                                                                                                                                     |
| `mpand`             | (0, 0)                            | 用列表 / 元组指定 mask 的膨胀（Maximum）与收缩（Minimum）循环次数。                                                                                                                                                                                                                                                      |
| `txtmask`           | 0                                 | 创建保护白色字幕的 mask（仅 YUV clip）。值为亮度阈值（0~255）：亮度大于阈值且色度处于 128±2 附近的区域视为字幕，保留原帧不做 AA。                                                                                                                                                                                                                    |
| `txtfade`           | 0                                 | 字幕 mask 淡入淡出的帧数，适用于渐显渐隐的字幕。                                                                                                                                                                                                                                                                        |
| `thin`              | 0                                 | 应用 AA 前用 AWarp 细化 / 扭曲线条（需要 awarp 插件）。由 `_awarp_thin()` 实现：Sobel 合成梯度 mask（含阈值归一化与范围钳制）并模糊后执行 warp；YUV 时 mask 仅由 Y 平面合成。阈值可用 `awarp_thresh` 调整（默认 128）。                                                                                                                                            |
| `sharp`             | 0                                 | AA 后的锐化：<br />`0`：不锐化<br />`0 < sharp < 1`：卷积锐化（类似 Avisynth 的 sharpen）<br />`-1`：Contra-Sharpen（需要 zsmooth）<br />其余值报错（LSFmod 已随 havsfunc 依赖移除，请使用上述两种取值）。                                                                                                                                            |
| `aarepair`          | 0                                 | 用 Repair 去除 AA 内核引入的伪影。正值为 `Repair(src, 处理后, mode=aarepair)`，负值为 `Repair(处理后, src, mode=-aarepair)`（需要 zsmooth）。                                                                                                                                                                                      |
| `postaa`            | 仅当 `0.4 ≤ abs(sharp) ≤ 1` 时为 True | 是否用 soothe（时域平均差分）抵消锐化引入的锯齿。                                                                                                                                                                                                                                                                       |
| `src`               | clip                              | 用于锐化、repair、mask 合并等的参考 clip，格式与分辨率必须与 clip 一致。                                                                                                                                                                                                                                                    |
| `stabilize`         | 0                                 | 用 mvutensils 稳定时域变化（`mvu.Super` → `mvu.AnalyseMany` → `mvu.Degrain` 对 clip 与 src 的差分去噪后回加），值为时域半径 1~3（需要 mvutensils 插件，与旧版 mvtools 的差异见上文）。                                                                                                                                                        |
| `down8`             | True                              | 为 True 时先降到 8bit 再做 AA，完成后升回原位深，并用 LimitFilter 减少位深转换损失。                                                                                                                                                                                                                                           |
| `showmask`          | 0                                 | 返回正常结果或其他内容：<br />`0` 正常输出；`1` 仅 mask；`2` mask 与 clip 上下堆叠；`3` mask 与 clip 逐帧交错；`-1` 仅文字 mask。                                                                                                                                                                                                     |
| `**kwargs`          | —                                 | 透传给 AA 内核与 mask 函数。常用：EEDI3 的 `alpha`（0.5）/ `beta`（0.2）/ `gamma`（20）/ `nrad`（3）/ `mdis`（30）；NNEDI3 的 `nsize`（3）/ `nns`（1）/ `qual`（2）/ `etype`（0）/ `pscrn`（2）/ `int16_predictor`（vszip 默认 `True`，仅在显式指定时传入）；TCanny mask 的 `sigma` / `t_h` / `t_l` / `gmmax` / `scale`；thin 的 `awarp_thresh`（默认 128）。                                                                                                               |

## 与完整版的差异

相对 `vsTAAmbk_src.py` 完整版：

1. **仅保留 vszip 的 EEDI / NNEDI AA 内核**
   - 移除 Eedi2 / SangNom 系列与 `daa()`（preaa）
   - `aatype` 仅接受 `0` / `2`（`'Eedi3'`）/ `3`（`'Nnedi3'`）
   - 原版使用 `eedi3m.EEDI3CL` 与 `znedi3.nnedi3` / `nnedi3.nnedi3`，精简版统一改用 `vszip.EEDI3` 与 `vszip.NNEDI3`
   - 参数对应：`vszip.EEDI3` 与 `eedi3m.EEDI3` 的参数名、取值范围一致，因此显式传入原版 vsTAAmbk 的默认值（`alpha=0.5, beta=0.2, gamma=20, nrad=3, mdis=30`）。`vszip.NNEDI3` 与经典 `nnedi3` 的参数名、取值范围一致（`nsize` 0–6、`nns` 0–4、`qual` 1–2、`etype` 0–1、`pscrn` 0–4），但插件自身默认值（`nsize=6, qual=1`）与原版 `AANnedi3` 的默认值（`nsize=3, nns=1, qual=2`）不同；封装中显式设置原版默认值，并在用户传入时额外透传 `etype`、`pscrn`、`int16_predictor`

2. **移除 mvsfunc 依赖**
   - 内联 `_depth()`、`_limit_filter()` 替代 `mvf.Depth` / `mvf.LimitFilter`
   - 修正 `AAParent.output()` 中 LimitFilter 的参数顺序

3. **移除 havsfunc 依赖**
   - 移除 `dark`（Toon）参数
   - 移除 `sharp ≥ 1` 与 `-1 < sharp < 0` 的 LSFmod 分支

4. **移除 CUDA / OpenCL 与 preaa 参数**
   - 移除 `preaa`、`dark`、`cuda`、`cuda_num_streams`、`cuda_device`、`cuda_faster`
   - 移除 `opencl`、`opencl_device`

5. **soothe 简化**
   - 直接调用 `std.AverageFrames`
   - 不再回退 `misc.AverageFrames` / `focus2.TemporalSoften2`

6. **stabilize 的 mvtools 改 mvutensils**
   - `core.mv.Super / Analyse / Degrain1~3` 换为 `core.mvu.Super / AnalyseMany / Degrain`
   - `blksize=16, overlap=8` 移至 Super
   - `onelevel=True` 替代 `levels=1`

7. **thin 的 AWarpSharp2 改 AWarp**
   - `warp.AWarpSharp2` 换为 `_awarp_thin()`
   - `_awarp_thin()` 实现：
     - Sobel 梯度合成
     - 阈值归一化与范围钳制
     - 模糊 mask 后由 `awarp.AWarp` 执行 warp
   - 阈值经 `awarp_thresh` 调整

8. **移除 msmoosh（MSharpen）mask**
   - 移除 `mask_msharpen()` 与 `'MSharpen'` mtype，不再依赖 libmsmoosh.dll
   - 原项目已被放弃：[vapoursynth-msmoosh](https://github.com/dubhatervapoursynth/vapoursynth-msmoosh)
   - `mtype=6` 保留为 `5`（`Canny_Old`）的别名

## 注意

* RGB 会报 `Unsupported color family` 错误
* 无法保证 1:1 还原原版滤镜效果

### 文件

| 文件                      | 说明                                                                                                                                  |
|-------------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| `vsTAAmbk_lite.py`      | 脚本本体——单文件精简版，从中导入 `TAAmbk` 使用                                                                                                       |
| `vsTAAmbk_src.py`       | 上游完整版脚本（含全部 AA 内核，需 mvsfunc / havsfunc），仅供参考                                                                                        |
| `README_src.md`         | 上游项目的原始英文说明                                                                                                                         |
| `test/`                 | 功能测试 `test01`–`test11`：AA 内核、mtype、mask 参数、锐化 / repair、字幕 mask、showmask、thin、stabilize、kwargs / src、vszip EEDI3 / NNEDI3 内核；共用工具见 `test/common.py` |
| `dependencies_Win_x64/` | 随仓库打包的 Windows x64 运行时插件（`awarp.dll`、`fmtconv.dll`、`TCanny.dll` 及 `mvutensils\`、`vszip\`、`zsmooth\` 子目录），由测试脚本加载       |

## 测试

`test\` 下的测试脚本用 BlankClip + numpy 确定性生成素材（无需外部视频文件），插件按需从 `dependencies_Win_x64\` 加载，直接用 python 运行：

```bash
python test\test01_aa_core.py
```

每个脚本逐条打印 ok/FAIL，有失败时返回非零退出码；共用工具（素材生成 `source()`、插件加载 `load_plugins()`、`check()` / `expect_error()` 等）见 `test\common.py`。

## 许可和署名

1. 本项目引用的原版 [vsTAAmbk](https://github.com/HomeOfVapourSynthEvolution/vsTAAmbk) 项目使用了 GPL-3.0 许可，因此本项目同样使用 GPL-3.0 许可
2. 本人并不自认为本项目的作者，本项目的代码主要由人工智能模型 Qwen4-35b-a3b-Ukisai-GSQ-RCQ-IQ3_s 进行编写（vibe coding）
3. 本人主要负责规划、文档编写、研究和测试，没有编写代码
