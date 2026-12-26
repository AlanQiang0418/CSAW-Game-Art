# CSAW 项目交接

更新于 2026-12-25 21:37（纽约）。18 版瞄准镜与消音器通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 确认跟踪 `fork/art/v14-refinement`。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8）。不自行合并或打标签。12 至 17 版原件保留。14 版握把、15 版沙色 PEQ、16 版黑色机匣与护木、17 版枪托与弹匣也待外观评审。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_18.blend`，第 1 帧切换到材质预览，搜索 `01_Red dot` 和 `09_SureFire RC2`。前镜铜红、后镜偏冷，保留原红点。侧盖白色标记缩小。消音器筒身连续展开，原双侧横排字样用细分和缩裹贴合弧面。保留可编辑文本和清理网格的修改器。
- `models/CSAW_18.glb`、`models/CSAW_18_Lite.glb` 分别有 791,856 和 431,973 个三角面。两档和工程各内嵌十八张 PNG。`tools/finish18.py` 生成 `models/surface/Coat*.png`。14 组表面共用 1K 底色、1K 合图与 2K 切线空间法线。合图绿、蓝通道分别表示粗糙度和金属度。
- 离线打开 `viewer/optic.html`，保留同级 `images/`。近景、另一侧、侧光和 GLB 重导入单独展示目标模块。动画帧保留周围部件，瞄准镜和消音器用第 260 帧，镜片和端部用第 525 帧。14 至 18 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在项目根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review18.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/optics18.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 17 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。输出到 `renders/` 下的新目录。共用 `tools/artwork.py` 改动后复查 14 至 18 版。`SHA256SUMS.txt` 保持 LF 换行。

实测 232 项摘要通过。两次重建的 GLB 和新增 PNG 逐字节相同。667 个底模的顶点与拓扑、48 个文本内容保留。23 组更新表面中零面积三角面从 94、84 降至零。每档 21,060 个字样采样点均在筒身表面外。22 个模块的 552 帧变换和 13 个分镜不变。GLB 第 0 帧对应工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。`CTR Compact` 权重与 `CTR profile` 互补。两档已用 Three.js 在 WebGL 2 下试载。见 `docs/checks18.json` 和 `docs/verification.md`。

## 下一步

先看「镜片」正反两侧，再看侧光下筒身字样和端部。镀膜是美术近似，镜片表现受环境光和透明排序影响。未测旧版 Blender、14 至 18 版 Khronos 校验或目标引擎性能。未指定预算前保留两档。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
