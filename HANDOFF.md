# CSAW 项目交接

更新于 2026-12-25 22:08（纽约）。19 版前握把与鼠尾开关通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 18 版原件保留。14 至 18 版的握把、沙色 PEQ、黑色机匣与护木、枪托与弹匣、瞄准镜与消音器也待外观评审。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_19.blend`，第 1 帧切到材质预览。搜索 `15_Angled foregrip` 看三角内缘、底纹和斜面短纹，`16_Remote lead` 保留十二点贝塞尔曲线。第 49 帧看 `17_Pressure switch` 压板下沉和原指示灯亮起。保留可编辑文本、底模、曲线和修改器。
- `models/CSAW_19.glb` 与 `models/CSAW_19_Lite.glb` 分别有 785,530 和 431,971 个三角面。两档和工程各内嵌二十一张 PNG。`tools/finish19.py` 生成 `models/surface/Touch*.png`。12 组表面共用 1K 底色、1K 合图和 2K 切线空间法线。合图绿、蓝通道分别表示粗糙度和金属度。
- 离线打开 `viewer/front.html`，保留与 `viewer/` 同级的 `images/`。近景、另一侧、侧光和 GLB 重导入单独展示目标部件，动画帧显示周围模块。14 至 19 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review19.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/front19.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 18 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。各次结果保存在 `renders/` 下的新目录。共用工具改动后复查 14 至 19 版。`SHA256SUMS.txt` 保持 LF 换行。

实测 284 项摘要通过。两次重建的 GLB 与新增 PNG 逐字节一致。667 个底模的顶点与拓扑、48 份文本保留。更新区域中面朝向与平均法线相反的三角面由 231、127 降至零。两档八条短纹均落在饰板内，各 984 个字样采样点均未遮挡。22 个模块的 552 帧变换和 13 个分镜不变。GLB 第 0 帧对应工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。`CTR Compact` 与 `CTR profile` 权重互补。两档通过 Three.js / WebGL 2 试载。详见 `docs/checks19.json` 与 `docs/verification.md`。

## 下一步

先看前握把斜面和底纹，再看压板侧光与第 49 帧。压痕与反光为美术推定。轻量档近看有倒角差异，未给预算前保留两档。未测旧版 Blender、14 至 19 版 Khronos 校验或目标引擎性能。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
