# CSAW · 模块化游戏美术

![13 版整模的右侧外观](images/13-overview.webp)

这是一份可在 Blender 里继续编辑的游戏模型。整模有 22 个模块和 13 个分镜，动画长 23 秒。造型参考展柜中的黑色短款，红点、前端附件和涂装组合含美术推定。

**13 版已通过外观评审。** 本轮保留了 12 版防尘盖中央宽面的比例，调整了外沿倒角、压线转角和材质反光。

可直接下载 [13 版 Blender 主工程](models/CSAW_13.blend) 或 [整模 GLB](models/CSAW_13.glb)。主工程已内嵌贴图。Git 标签 `v13` 保存本次通过的版本，`v12-baseline` 保留上一版。

[打开工程](#打开工程)　[历次评审](docs/progress.md)　[设计取舍](docs/decisions.md)　[参考图来源](docs/references.md)　[模块和分镜](docs/modules.md)　[校验记录](docs/verification.md)

## 本轮对照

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
| [CSAW_13.blend](models/CSAW_13.blend) | 可编辑主工程，保存了动画与材质。用 Blender 4.3.2 检查过 |
| [CSAW_12-13_Study.blend](models/CSAW_12-13_Study.blend) | 两版同机位，时间轴第 1、2、3 帧依次为正面、纯侧面、斜侧 |
| [CSAW_12.blend](models/CSAW_12.blend) | 12 版基准工程 |
| [CSAW_13.glb](models/CSAW_13.glb) | 整模和动画，917,692 个三角面 |
| [CSAW_13_Lite.glb](models/CSAW_13_Lite.glb) | 轻量整模，454,474 个三角面 |
| [13 版盖板](models/CSAW_13_Cover.glb) · [12 版盖板](models/CSAW_12_Cover.glb) | 两个独立的外观样件，含卷边与铰链装饰 |
| [三张贴图](models/surface/) | 颜色、粗糙度和切线空间法线，主工程与 GLB 也内嵌了同一批文件 |

在 Blender 的大纲视图搜索 `13D` 可以定位本轮修改。切换到材质预览或渲染模式检查反光。对照工程的实体视图主要用于检查轮廓，按 F12 可看渲染结果。

## 从 12 版重建外观

如果只想查看或继续建模，直接打开主工程即可。想复现这轮改动，可以在解压后的项目根目录运行下面的命令。已在 Blender 4.3.2 验证，使用 Blender 自带的 Python 和 NumPy。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/cover13.py
```

[重建脚本](tools/cover13.py) 读取 12 版工程，在 `renders` 下新建目录，生成带贴图的 13 版主工程、三张纹理和检查记录。原工程会保留。脚本中的数值基于模型的美术坐标。第 2 至 4 节控制外圈、中央折面和两边的压线，第 1 和第 5 节控制纹理和反光。

## 资料范围

- [进度记录](docs/progress.md) 同时保留了被后续版本修正的判断，便于回看造型变化。
- [来源索引](docs/references.md) 记录原发布页和图片链接。仓库只包含项目自己的渲染图。照片版权和品牌标志归各自权利人所有。
- [文件校验](docs/verification.md) 说明如何核对下载的文件和内嵌贴图。

本项目独立制作，用于游戏外观和动画研究。配置含推定和虚构标记，与品牌方无隶属关系。这里的轮廓、空腔与动作按屏幕效果设计，不提供实物规格或制造依据。当前没有为模型指定开放许可。查看器使用的 Three.js 适用[随附许可](viewer/THREE-LICENSE.txt)。
