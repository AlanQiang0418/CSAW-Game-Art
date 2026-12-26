# CSAW 项目交接

更新于 2026-12-25 19:29（纽约）。14 版握把已完成技术复核，待外观评审。

## 分支与基准

用户指定后续改动都在 `art/v14-refinement` 本地提交。开始前用 `git status -sb` 确认分支。不自行推送、合并或打发布标签。`main` 和标签 `v13` 保留已通过评审的 13 版（9ff86b8）。不要覆盖 12、13 版原件或把 14 版标为已通过。

## 当前交付

- `models/CSAW_14.blend` 是 Blender 5.3.1 保存的评审稿。搜索 `wraparound stipple`，在材质预览中看 05 号握把两侧。原材质还用于 15、17 号模块，务必保留。14 版只为两块侧面新增 UV 和独立材质。
- `models/CSAW_14.glb` 和 `models/CSAW_14_Lite.glb` 分别保留 917,692 和 454,474 个三角面。三份文件均内嵌六张贴图。新增的三张 `models/surface/Grip*.png` 共用一份程序生成的起伏数据。
- 用浏览器打开 `viewer/grip.html`，拖动或并排看两侧、颗粒近景和 GLB 重导入结果。保留同级的 `images/` 目录。原 `viewer/compare.html` 仅对照 12、13 版防尘盖。

## 验证与复现

在项目根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机 Blender 可执行文件路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review14.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/grip14.py
```

第二条检查 `models/`，追加 `-- --render` 可重出对照图。第三条从 13 版重建。两者分别写入 `renders/` 下的新目录。更新交付文件后同步 `SHA256SUMS.txt`，保持文本 LF 换行。

实测 667 个主工程网格、13 个分镜及 22 个模块的 552 帧变换一致。GLB 第 0 帧对应主工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。重复重建的 GLB 与新增 PNG 逐字节一致。详情见 `docs/checks14.json` 和 `docs/verification.md`。

## 下一步

先评审压边留白、颗粒在整模中的明暗。轻量版握把上方小字有原有简化痕迹。未测旧版 Blender 兼容性、14 版 Khronos 校验和目标引擎性能。未指定引擎与预算前保留两档网格。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
