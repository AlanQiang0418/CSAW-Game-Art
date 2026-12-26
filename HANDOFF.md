# CSAW 项目交接

更新于 2026-12-25 23:24（纽约）。22 版弹匣释放钮与扳机护圈通过技术复核，外观待评审。

## 分支与基准

用户指定在 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art` 同名分支。先用 `git status -sb` 核对跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8），不自行合并或打标签。12 至 21 版原件保留，14 至 21 版也待外观评审。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_22.blend`，第 1 帧切到材质预览。展开 `03_Lower receiver`，搜索 `Release • pad` 或 `Guard • lower arc`。第 389 帧看按钮的八道横纹，第 450 帧转到背面看横片与上方释放片的间隔，第 254 和 337 帧看护圈内弧和外沿。
- `models/CSAW_22.glb` 与 `models/CSAW_22_Lite.glb` 分别有 784,454 和 430,103 个三角面，60.91 MB 和 47.60 MB。两档与工程各内嵌 30 张 PNG。七个对象共用一套 `models/surface/Contour*.png`，由 `tools/finish22.py` 生成。底色和合图各 512 × 512，切线空间法线为 1024 × 1024。合图绿、蓝通道分别为粗糙度和金属度。
- 打开 `viewer/contour.html`，保留与 `viewer/` 同级的 `images/`。桌面默认并排，手机竖屏上下排列。可换角度、看侧光、动画帧和两档 GLB 重导入图。14 至 22 版共用 `viewer/review.css` 和 `viewer/review.js`。

## 验证与复现

在仓库根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机程序路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review22.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/contour22.py
```

第二条检查交付件，追加 `-- --render` 重出 41 张图。第三条从 21 版重建，保留 `-t 1` 避免并行计算切线的浮点差异。结果写入 `renders/` 下的新目录。共用工具改动后复查 14 至 22 版。`SHA256SUMS.txt` 保持 LF 换行。

实测 440 项摘要通过。三次重建的两档 GLB 和新增 PNG 逐字节一致。保留 667 个底模、48 份文本、机匣已有 UV、22 个模块的 552 帧变换、13 个分镜和枪托形态键。两档均通过 Three.js / WebGL 2 试载。GLB 第 0 帧对应工程第 1 帧，重导入最大矩阵元素误差约 4.77 × 10⁻⁷。详见 `docs/checks22.json` 和 `docs/verification.md`。

## 下一步

先看「背面横片」的动画帧和「内弧」的侧光。两档逐帧检查，横片、圆饰和背板与挂机释放片相交的帧数均从 552 降至 0。扳机与护圈无相交。护圈藏在弹匣井内的一端保留原有 516 帧重叠，缩短会露出背景。磨亮与拉丝为美术推定，轻量版横纹端部稍硬。未测帧间插值、旧版 Blender、14 至 22 版 Khronos 校验或目标引擎性能。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
