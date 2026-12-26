# CSAW 项目交接

更新于 2026-12-26 00:21（纽约）。24 版抛壳口与防尘盖已通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 的同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 23 版原件保留，14 至 23 版也待外观评审。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_24.blend`，切到材质预览。第 1 帧看外盖，第 176、185 帧看打开过程，第 200 帧看内板与窗内暗字，第 500、504 帧看合盖。02 组的 `06D`、`08H` 是窗框与卷边，13 组是防尘盖，20 组是窗内滑动面。
- `models/CSAW_24.glb` 与 `models/CSAW_24_Lite.glb` 分别为 778,430 和 387,577 个三角面，66.24 MB 和 51.24 MB。工程和两档各内嵌 36 张 PNG。`tools/finish24.py` 生成 `models/surface/Window*.png`，23 种材质共用。底色和合图各 1024 × 512，法线 2048 × 1024。合图绿、蓝通道分别存粗糙度和金属度。
- 打开 `viewer/window.html`，保留与 `viewer/` 同级的 `images/`。可看近景、另一角度、侧光、动画帧和两档 GLB 重导入图。14 至 24 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review24.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/window24.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 23 版重建，保留 `-t 1` 避免并行计算切线产生浮点差异。各自输出到 `renders/` 下的新目录。共用工具改动后复测 14 至 24 版，`SHA256SUMS.txt` 用 LF 换行。

544 项摘要通过。四次重建的两档 GLB 和新增 PNG 逐字节一致。保留 667 个底模顶点与拓扑、48 份文字、外盖原 UV、22 个模块的 552 帧变换、13 个分镜与枪托形态键。已通过两档重导入和 Three.js / WebGL 2 试载。重导入第 0 帧对应工程第 1 帧，最大矩阵元素误差约 4.77 × 10⁻⁷。详见 `docs/checks24.json` 和 `docs/verification.md`。

## 下一步

先看「抛壳口」的换角度和「内板」的侧光，再复核外盖等宽折面与卷边。保留 13 版外盖轮廓，拉丝、磨亮和内板起伏为美术推定。收薄窗框背面、压低内板凸起后，两档在 552 帧和各 1,653 个帧间采样中，盖与窗内、盖与上机匣（不计铰接处）、滑动面与四件窗框饰面均未检出相交。滑动面仍有 148 帧进入机匣壳体，交界采样点从 11 个方向均被遮住。未测其他时刻与角度、旧版 Blender、14 至 24 版 Khronos 校验或目标引擎性能。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
