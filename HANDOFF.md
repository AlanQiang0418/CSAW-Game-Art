# CSAW 项目交接

更新于 2026-12-25 22:57（纽约）。21 版快慢机与挂机释放片通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 20 版原件保留，14 至 20 版也待外观评审。

## 当前交付

- 在 Blender 5.3.1 打开 `models/CSAW_21.blend`，第 1 帧切到材质预览。搜索 `22_Selector`，第 235 和 315 帧看两侧短线、深色圆环和竖纹。搜索 `12_Bolt catch`，第 443 和 452 帧看外沿、横纹和下方圆饰。保留底模、可编辑文本、曲线和修改器。
- `models/CSAW_21.glb` 与 `models/CSAW_21_Lite.glb` 分别有 784,574 和 431,845 个三角面，59.51 MB 和 46.30 MB。两档与工程各内嵌 27 张 PNG。九组表面共用 `tools/finish21.py` 生成的 `models/surface/Relief*.png`。底色和合图各 512 × 512，切线空间法线为 1024 × 1024。合图绿、蓝通道分别为粗糙度和金属度。
- 打开 `viewer/switches.html`，保留与 `viewer/` 同级的 `images/`。默认并排对照，手机竖屏的横幅近景上下排列，释放片竖幅左右排列。可换角度、看侧光、动画帧和双档 GLB 重导入图。14 至 21 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review21.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/switches21.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 20 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。结果写入 `renders/` 下的新目录。共用工具改动后复查 14 至 21 版。`SHA256SUMS.txt` 保持 LF 换行。

实测 388 项摘要通过。三次重建的 GLB 和新增 PNG 逐字节一致。667 个底模的顶点和拓扑、48 份文本保留。两侧短线都已与圆盘分开。更新区域中面朝向与平均法线相反的三角面由 45、47 降至零。22 个模块的 552 帧变换、13 个分镜和原枪托形态键保留。两档逐帧从饰面一侧检测，20 道凸纹和两条短线的中心未被上下机匣遮挡。GLB 第 0 帧对应工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。两档通过 Three.js / WebGL 2 试载。详见 `docs/checks21.json` 和 `docs/verification.md`。

## 下一步

先看快慢机两侧，再看横纹的「换角度」和「GLB 重导入」。漆色、磨亮和拉丝为美术推定，轻量版凸纹端部稍硬。遮挡检查限于指定方向和采样点。未测旧版 Blender、14 至 21 版 Khronos 校验或目标引擎性能。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
