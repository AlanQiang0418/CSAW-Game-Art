# CSAW · 模块化游戏美术

![16 版整模的右侧外观](images/16-overview.webp)

这是一份可在 Blender 里继续编辑的游戏模型。整模有 22 个模块和 13 个分镜，动画长 23 秒。造型参考展柜中的黑色短款，红点、前端附件和涂装组合含美术推定。

**16 版黑色机匣与护木待外观评审。** 机匣大面保留细哑光，护木的斜面和孔沿随光向显出窄亮边。两档 GLB 都带有这套表面细节。沿用 14 版握把、15 版沙色 PEQ 和原有分镜。已通过评审的版本保存在 Git 标签 `v13`，更早的基准保存在 `v12-baseline`。

[16 版 Blender 主工程](models/CSAW_16.blend)　·　[整模 GLB](models/CSAW_16.glb)　·　[轻量 GLB](models/CSAW_16_Lite.glb)　·　[13 版基准工程](models/CSAW_13.blend)

[打开工程](#打开工程)　[历次评审](docs/progress.md)　[设计取舍](docs/decisions.md)　[参考图来源](docs/references.md)　[模块和分镜](docs/modules.md)　[校验记录](docs/verification.md)

## 15 与 16 版黑色机匣和护木对照

先看机匣下半部的压边，再看护木长孔的上下沿。在[离线对照页](viewer/metal.html)切换到「交界处」，可以直接比较同一束光扫过两块黑色表面时的明暗。

| 15 版 | 16 版评审稿 |
| --- | --- |
| ![旧机匣](images/15-receiver.webp) | ![细哑光与压边](images/16-receiver.webp) |
| ![旧护木](images/15-guard.webp) | ![斜面与孔沿](images/16-guard.webp) |

下载完整仓库后，用浏览器直接打开 `viewer/metal.html`。近景、另一侧、侧光三组画面对照两版主工程。「GLB 重导入」比较 16 版完整版与轻量版。拖动分隔线或切换到并排查看，手机竖屏默认上下排列。

[侧光与参考图](docs/decisions.md#16-版黑色机匣与护木)　·　[重导入和网格检查](docs/verification.md#16-版黑色机匣与护木)

## 14 与 15 版沙色外壳对照

看侧面黑色标签上方的亮边。14 版的顶面和侧面在这里突然交界，15 版的亮带顺着圆角转过去。俯视时可以对照副标签的白字、按键边缘和金属圈。

| 14 版 | 15 版评审稿 |
| --- | --- |
| ![原外壳斜视](images/14-shell.webp) | ![圆角和细砂纹](images/15-shell.webp) |
| ![原顶面](images/14-top.webp) | ![深灰副标签与金属圈](images/15-top.webp) |

下载后用浏览器打开 [PEQ 对照页](viewer/peq.html)。可以拖动分隔线、并排查看，也可以切换到两档 GLB 重导入后的近景。手机竖屏默认上下排列。请保留完整的 `viewer/` 和 `images/` 文件夹。

[侧面细节和参考照片](docs/decisions.md#15-版沙色外壳)　·　[导出效果和网格检查](docs/verification.md#15-版沙色外壳)

## 13 与 14 版握把对照

下载完整仓库后，用浏览器打开 [握把材质对照页](viewer/grip.html)。左右拖动画面或切换到并排查看。前三组是两版主工程的同机位渲染，最后一组是 14 版两份 GLB 重新导入 Blender 的结果。页面离线读取 `images/` 中的图片。

| 13 版基准 | 14 版评审稿 |
| --- | --- |
| ![原握把右侧](images/13-grip.webp) | ![新握把右侧](images/14-grip.webp) |
| ![原表面近景](images/13-grain.webp) | ![新颗粒与压边近景](images/14-grain.webp) |

可以先看纹理区上沿的窄边，再看斜光下的颗粒。两侧横纹和底部包边之间都留有一段光滑表面。[左侧对照与设计依据](docs/decisions.md#14-版握把)　·　[导出效果与检查范围](docs/verification.md#14-版握把)

## 12 与 13 版防尘盖对照

两版模型使用相同机位、灯光和曝光。点击图片可查看原尺寸。

| 12 版 | 13 版 |
| --- | --- |
| ![12 版合盖](images/12-cover.webp) | ![13 版合盖](images/13-cover.webp) |
| ![12 版右上角](images/12-rim.webp) | ![13 版右上角](images/13-rim.webp) |
| ![12 版斜面](images/12-match.webp) | ![13 版斜面](images/13-match.webp) |

对照 [SIG SAUER 同系列照片](https://www.sigsauer.com/media/sigsauer/gallery/MCX-SPEAR-LT-FEATURES-CONTROLS.jpg) 时，先沿最上方的亮边看到右上角，再看内侧压线和中央折线。原照片与模型的视角、材质和照明条件不同，绝对亮度仍有差距。

下载仓库后，用现代浏览器直接打开 [双版扫光](viewer/compare.html)。拖动滑块或画面，切换三组近景。页面内置两版盖板和 WebGL 渲染器，可断网使用。GitHub 的源码页只显示文件信息。

[7 秒扫光短片](video/Focus.mp4)　·　[7 秒同步转动](video/Turn.mp4)　·　[低角度照片来源](https://www.gunmade.com/sig-sauer-mcx-spear-lt-review/)

## 打开工程

| 文件 | 用途 |
| --- | --- |
| [CSAW_16.blend](models/CSAW_16.blend) | 当前评审稿。用 Blender 5.3.1 保存、重开并渲染，内嵌十二张贴图 |
| [CSAW_16.glb](models/CSAW_16.glb) | 16 版整模及动画，894,239 个三角面，37.91 MB |
| [CSAW_16_Lite.glb](models/CSAW_16_Lite.glb) | 16 版轻量整模及动画，435,985 个三角面，26.75 MB |
| [CSAW_15.blend](models/CSAW_15.blend) | 沙色 PEQ 评审稿，内嵌九张贴图 |
| [CSAW_15.glb](models/CSAW_15.glb) | 15 版整模及动画，917,444 个三角面 |
| [CSAW_15_Lite.glb](models/CSAW_15_Lite.glb) | 15 版轻量整模及动画，454,542 个三角面 |
| [CSAW_14.blend](models/CSAW_14.blend) | 握把评审稿，内嵌六张贴图 |
| [CSAW_14.glb](models/CSAW_14.glb) | 14 版整模及动画，917,692 个三角面 |
| [CSAW_14_Lite.glb](models/CSAW_14_Lite.glb) | 14 版轻量整模及动画，454,474 个三角面 |
| [CSAW_13.blend](models/CSAW_13.blend) | 已通过外观评审的基准工程。用 Blender 4.3.2 检查过 |
| [CSAW_12-13_Study.blend](models/CSAW_12-13_Study.blend) | 两版同机位，时间轴第 1、2、3 帧依次为正面、纯侧面、斜侧 |
| [CSAW_12.blend](models/CSAW_12.blend) | 12 版基准工程 |
| [CSAW_13.glb](models/CSAW_13.glb) | 整模和动画，917,692 个三角面 |
| [CSAW_13_Lite.glb](models/CSAW_13_Lite.glb) | 轻量整模，454,474 个三角面 |
| [13 版盖板](models/CSAW_13_Cover.glb) · [12 版盖板](models/CSAW_12_Cover.glb) | 两个独立的外观样件，含卷边与铰链装饰 |
| [独立贴图](models/surface/) | 防尘盖、握把、沙色外壳和黑色金属共四套，均含颜色、粗糙度和切线空间法线 |

在 Blender 第 1 帧切换到材质预览或渲染模式。在大纲视图搜索 `receiver` 或 `06_Handguard` 可定位 16 版机匣和护木，搜索 `10_PEQ box` 可定位沙色附件，搜索 `wraparound stipple` 可定位握把两侧，搜索 `13D` 可定位防尘盖。实体视图主要用于检查轮廓，按 F12 可看渲染结果。

## 从 15 版重建黑色金属

在根目录执行。第一条核对仓库文件。第二条读取 15 版主工程和两份 GLB，将新工程、两档 GLB 和三张 PNG 写入 `renders/metal16-*/`。第三条检查 `models/` 中的交付稿，在 `renders/review16-*/` 中写出检查记录和 25 张评审图。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/metal16.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review16.py -- --render
```

已用 Blender 5.3.1 验证。重建时保留 `-t 1`，避免并行计算切线产生末位差异。只需核对数据时，去掉第三条的 `-- --render`。支持 OptiX 的设备可在渲染命令末尾加 `--optix`。两条 Blender 命令均保留现有文件。

## 从 14 版重建沙色外壳

在项目根目录运行。第一条检查当前交付文件。第二条用 14 版主工程和两份 GLB 重建 15 版，结果保存在新的 `renders/peq15-*/` 目录。第三条检查 `models/` 中的交付稿，在 `renders/review15-*/` 中生成报告和九张对照图。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/peq15.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review15.py -- --render
```

已用 Blender 5.3.1 验证。只检查数据时去掉 `-- --render`，使用 OptiX 渲染时在末尾加 `--optix`。重建和复核均保留现有模型文件。

## 从 13 版重建握把

在项目根目录运行下面两条命令。第一条读取 13 版主工程和两份整模 GLB，在 `renders/grip14-*/` 中生成新的主工程、完整版与轻量版 GLB 和三张握把贴图。第二条复核仓库 `models/` 下的文件，将报告和对照图写入 `renders/review14-*/`。两条命令都保留原文件，使用 Blender 自带的 Python 和 NumPy。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/grip14.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review14.py -- --render
```

只做数据检查可去掉 `-- --render`。支持 OptiX 的设备可以在 `--render` 后加 `--optix`。本轮用 Blender 5.3.1 验证，旧版 Blender 打开 14 版主工程的兼容性尚未验证。

## 从 12 版重建外观

如果只想查看或继续建模，直接打开主工程即可。想复现 13 版防尘盖的改动，可以在解压后的项目根目录运行下面的命令。已在 Blender 4.3.2 验证，使用 Blender 自带的 Python 和 NumPy。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/cover13.py
```

[重建脚本](tools/cover13.py) 读取 12 版工程，在 `renders` 下新建目录，生成带贴图的 13 版主工程、三张纹理和检查记录。原工程会保留。脚本中的数值基于模型的美术坐标。第 2 至 4 节控制外圈、中央折面和两边的压线，第 1 和第 5 节控制纹理和反光。

## 资料范围

- [进度记录](docs/progress.md) 同时保留了被后续版本修正的判断，便于回看造型变化。
- [来源索引](docs/references.md) 记录原发布页和图片链接。仓库只包含项目自己的渲染图。照片版权和品牌标志归各自权利人所有。
- [文件校验](docs/verification.md) 说明如何核对下载的文件和内嵌贴图。

本项目独立制作，用于游戏外观和动画研究。配置含推定和虚构标记，与品牌方无隶属关系。这里的轮廓、空腔与动作按屏幕效果设计，不提供实物规格或制造依据。当前没有为模型指定开放许可。查看器使用的 Three.js 适用[随附许可](viewer/THREE-LICENSE.txt)。
