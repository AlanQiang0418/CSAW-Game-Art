# CSAW 项目交接

更新于 2026-12-25 21:03（纽约）。17 版枪托与弹匣完成技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 确认跟踪 `fork/art/v14-refinement`。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8）。不自行合并或打标签。12 至 16 版原件保留。14 版握把、15 版沙色 PEQ、16 版黑色机匣和护木也待外观评审。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_17.blend`，第 1 帧搜索 `07_Stock` 或 `04_Magazine`。32 个对象换用新材质，667 个底模不变。贴腮面顶弧用连续 UV，三角框略粗，橡胶尾垫的凹面更哑。弹匣纵槽收窄高光，底板浅压线和擦痕为美术推定。保留清理重合顶点和共面边的修改器。
- `models/CSAW_17.glb`、`models/CSAW_17_Lite.glb` 分别有 874,670 和 435,767 个三角面。两档和工程各内嵌十五张 PNG。`tools/finish17.py` 生成 `models/surface/Patina*.png`，底色和通道合图各 1K，切线空间法线 2K。合图绿、蓝通道分别控制粗糙度和金属度。
- 离线打开 `viewer/stock.html`，保留同级 `images/`。近景、侧光和 GLB 重导入只显示对应模块。另一侧和动画帧保留周围部件。枪托、尾垫、弹匣分别选用第 122、109、396 帧。14 至 17 版对照页共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在项目根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review17.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/stock17.py
```

第二条检查交付件，追加 `-- --render` 重出 31 张图。第三条从 16 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。均输出到 `renders/` 下的新目录。改动共用的 `tools/artwork.py` 后复查 14 至 17 版。更新 `SHA256SUMS.txt` 时保持文本 LF 换行。

实测 180 项摘要通过。两次重建的 GLB 和三张新 PNG 逐字节相同。八组目标表面的零面积三角面从 831、828 降至零，另 20 个模块的数据不变。轻量版保留完整版枪托铭文。GLB 的 `CTR Compact` 权重与工程 `CTR profile` 互补。13 个分镜、22 个模块的 552 帧变换不变。GLB 第 0 帧对应工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。两档已用 Three.js 在 WebGL 2 下试载。见 `docs/checks17.json`、`docs/verification.md`。

## 下一步

先看斜光下的贴腮面、尾垫凹区，再看弹匣纵槽。强光正对弹匣会显银灰。未测旧版 Blender、14 至 17 版 Khronos 校验或目标引擎性能。未指定预算前保留两档。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
