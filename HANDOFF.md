# CSAW 项目交接

更新于 2026-12-25 22:32（纽约）。20 版扳机与拉机柄通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 19 版原件保留，14 至 19 版也待外观评审。

## 当前交付

- 在 Blender 5.3.1 打开 `models/CSAW_20.blend`，第 1 帧切到材质预览。搜索 `19_Trigger` 看扳机内弧、末端和侧面亮边，第 254 和 337 帧看护圈内的姿态。搜索 `11_Charging handle`，第 178 和 185 帧从斜上方看两翼的凹区、圆饰和中央字样。保留可编辑文本、底模、曲线和修改器。
- `models/CSAW_20.glb` 与 `models/CSAW_20_Lite.glb` 分别有 785,038 和 431,957 个三角面。两档与工程各内嵌 24 张 PNG。六组表面共用 `tools/finish20.py` 生成的 `models/surface/Slate*.png`。底色和合图各 512 × 512，切线空间法线为 1024 × 1024。合图绿、蓝通道分别表示粗糙度和金属度。
- 打开 `viewer/controls.html`，保留与 `viewer/` 同级的 `images/`。默认并排展示两版弧面，手机竖屏上下排列。可切换侧光、动画帧和双档 GLB 重导入画面。14 至 20 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review20.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/controls20.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 19 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。扳机长条区 UV 对齐到法线贴图一个像素的 1/256。结果写入 `renders/` 下的新目录。共用工具改动后复查 14 至 20 版。`SHA256SUMS.txt` 保持 LF 换行。

实测 336 项摘要通过。三次重建的 GLB 和新增 PNG 逐字节一致。667 个底模的顶点和拓扑、48 份文本保留。内弧 189 个采样点间最大法线夹角由 10.26° 降至 0.42°（完整版）。更新区域中面朝向与平均法线相反的三角面由 50、32 降至零。两档均未发现扳机与护圈下弧逐帧穿插，中央字样各 309 个采样点无遮挡。22 个模块的 552 帧变换、13 个分镜和原枪托形态键保留。GLB 第 0 帧对应工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。两档通过 Three.js / WebGL 2 试载。详见 `docs/checks20.json` 和 `docs/verification.md`。

## 下一步

先看扳机侧光，再看拉机柄第 185 帧和两档侧翼。磨亮、拉丝和字样明度为美术推定。轻量版凹区近看棱角较明显，未给预算前保留两档。未测旧版 Blender、14 至 20 版 Khronos 校验或目标引擎性能。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
