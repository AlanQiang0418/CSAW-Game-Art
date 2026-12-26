# CSAW 项目交接

更新于 2026-12-25 23:45（纽约）。23 版机匣铭文与销钉通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 22 版原件保留，14 至 22 版也待外观评审。

## 当前交付

- 在 Blender 5.3.1 打开 `models/CSAW_23.blend`，第 1 帧切到材质预览。展开 `03_Lower receiver`，搜索 `05L` 看圆徽和四行字，搜索 `Pin • head` 看两侧销钉。第 396、443 帧看铭文周围的轮廓，另一侧第 235、315 帧看销钉与浅色标记。
- `models/CSAW_23.glb` 与 `models/CSAW_23_Lite.glb` 分别为 781,862 和 414,575 个三角面，62.84 MB 和 48.78 MB。两档和工程各内嵌 33 张 PNG。七种材质共用 `tools/finish23.py` 生成的 `models/surface/Stamp*.png`。底色和合图各 512 × 512，切线空间法线 1024 × 1024。合图绿、蓝通道分别存粗糙度和金属度。
- 打开 `viewer/stamp.html`，保留与 `viewer/` 同级的 `images/`。可切换近景、另一角度、侧光、动画帧和两档 GLB 重导入图。14 至 23 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review23.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/stamp23.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 22 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。输出在 `renders/` 下的新目录。共用工具改动后复测 14 至 23 版，`SHA256SUMS.txt` 用 LF 换行。

实测 492 项摘要通过。四次重建的两档 GLB 和新增 PNG 逐字节一致。保留 667 个底模、48 份文本、机匣原 UV、22 个模块的 552 帧变换、13 个分镜与枪托形态键。两档均已重导入并通过 Three.js / WebGL 2 试载。GLB 第 0 帧对应工程第 1 帧，最大矩阵元素误差约 4.77 × 10⁻⁷。详见 `docs/checks23.json` 和 `docs/verification.md`。

## 下一步

先看「铭文」的侧光和「大销钉」的换角度。圆徽与字形的 15,740 个三角面保留原位置、法线和索引。两侧前端销头和座圈缩至原直径的 72% 并移回面板。尺寸、磨亮与拉丝为美术推定。两档各 512 个前端采样点均未越出面板或被斜面遮挡，12 处浅色标记已贴住面板。与快慢机、挂机释放片逐帧未检出相交。未测帧间插值、旧版 Blender、14 至 23 版 Khronos 校验或目标引擎性能。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
