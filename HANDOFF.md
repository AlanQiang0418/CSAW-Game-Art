# CSAW 项目交接

更新于 2026-12-26 01:11（纽约）。25 版复进助推器与抛壳挡块已通过技术复核，外观待评审。下一阶段按用户要求继续精修全部部件。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 的同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 24 版原件保留，14 至 24 版也待外观评审。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_25.blend`，切到材质预览。第 1 帧看端面与套筒圆标，第 200 帧看挡块和窗框，第 500 帧看接合处。展开 02 组，`06A` 为助推器，`07F` 为挡块。20 件改用 12 种贴图材质。保留 07 版三角轮廓、13 版外盖等宽折面和 16 版底板下沿亮线。
- `models/CSAW_25.glb` 与 `models/CSAW_25_Lite.glb` 分别为 779,418 和 376,669 个三角面，69.26 MB 和 53.81 MB。工程及两档各内嵌 39 张 PNG。`tools/finish25.py` 生成 `models/surface/Assist*.png`，底色与合图各 1024 × 512，法线 2048 × 1024。合图绿、蓝通道分别存粗糙度与金属度。
- 打开 `viewer/assist.html`，保留与 `viewer/` 同级的 `images/`。14 至 25 版对照页共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review25.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/assist25.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 24 版重建，保留 `-t 1` 避免并行计算切线产生浮点差异。各自输出到 `renders/` 下的新目录。共用工具改动后复测 14 至 25 版，`SHA256SUMS.txt` 用 LF 换行。

596 项摘要通过。四次重建的两档 GLB 和新增贴图逐字节一致。保留 667 份底模、48 份文字、上机匣原 UV、22 个模块的 552 帧变换、13 个分镜与枪托形态键。通过两档重导入和 Three.js / WebGL 2 试载。重导入第 0 帧对应工程第 1 帧。详见 `docs/checks25.json`、`docs/verification.md`。

## 下一步

先在「套筒」换角度看圆标，再看挡块凹口和侧光。圆标各层检查 2,200 个位置，背衬检查 3,131 处。两档各检查 552 帧和 1,653 个帧间样本，20 件与拉机柄、防尘盖、滑动面、弹壳道具未检出相交。前版的滑动面仍有 148 帧进入机匣壳体，既有 11 个方向的交界采样点均被遮住。未测其他时刻与角度、旧版 Blender、14 至 25 版 Khronos 校验或目标引擎性能。下一轮按 `docs/modules.md` 覆盖全部 22 组，复核两档、左右侧光和原分镜。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
