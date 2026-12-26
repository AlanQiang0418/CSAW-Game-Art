# CSAW 项目交接

更新于 2026-12-25 20:24（纽约）。16 版黑色机匣与护木已完成技术复核，外观待评审。

## 分支与基准

用户指定后续改动在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 的同名分支。先用 `git status -sb` 确认跟踪 `fork/art/v14-refinement`。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8）。不自行合并或打标签。保留 12 至 15 版原件，14 版握把和 15 版沙色 PEQ 外观也待评审。

## 当前交付

- `models/CSAW_16.blend` 用 Blender 5.3.1 保存。第 1 帧搜索 `receiver` 或 `06_Handguard`，以材质预览检查 02、03、06 组。48 个对象换用两种黑色材质，667 个底模不变。宽边用可编辑倒角。护木原倒角会产生零面积三角面，现保留原开孔轮廓并用法线表现孔沿。不要全局改动其他附件共用的旧铝材。
- `models/CSAW_16.glb`、`models/CSAW_16_Lite.glb` 分别有 894,239 和 435,985 个三角面。主工程和两档 GLB 各内嵌十二张 PNG。`tools/finish16.py` 生成 `models/surface/Carbon*.png`。底色与粗糙度、金属度合图各 1K，法线 2K。合图绿、蓝通道分别为粗糙度和金属度。
- 离线打开 `viewer/metal.html`，检查机匣、护木和交界处的近景、另一侧、侧光及 GLB 重导入图。保留同级 `images/`。与 `viewer/peq.html`、`viewer/grip.html` 共用 `viewer/review.css` 和 `viewer/review.js`。原 `viewer/compare.html` 对照 12、13 版防尘盖。

## 验证与复现

在项目根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review16.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/metal16.py
```

第二条检查 `models/`，追加 `-- --render` 可重出 25 张图。第三条从 15 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。分别输出到 `renders/` 下的新目录。14 至 16 版共用 `tools/artwork.py`，改后复查三版。交付文件更新后同步 `SHA256SUMS.txt`，保持文本 LF 换行。

实测 138 项摘要通过。两档 GLB 均保留其余 194 组网格数据。六组目标表面未发现零面积三角面，48 个对象单件检查未发现非流形边或无公共顶点的三角面自交。正侧投影 917,504 个采样点中，护木覆盖结果改变 9 个。13 个分镜及 22 个模块的 552 帧变换一致。GLB 第 0 帧对应主工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。两次重建的 GLB 与新增 PNG 逐字节一致。两档已用 Three.js 在 WebGL 2 下试载。详见 `docs/checks16.json` 和 `docs/verification.md`。

## 下一步

先评审斜光下机匣的哑光程度与护木窄亮边。轻量版细压边分段更少。强侧光下浏览器里机匣会显亮。未测旧版 Blender 兼容性、14 至 16 版 Khronos 校验及目标引擎性能。未指定引擎与预算前保留两档网格。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
