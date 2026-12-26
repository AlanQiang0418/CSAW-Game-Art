# CSAW 项目交接

更新于 2026-12-25 19:47（纽约）。15 版沙色 PEQ 已完成技术复核，外观待评审。

## 分支与基准

用户指定后续改动在 `art/v14-refinement` 提交，远程使用个人 Fork `AlanQiang0418/CSAW-Game-Art` 的同名分支。开始前用 `git status -sb` 确认跟踪 `fork/art/v14-refinement`。保留原作者的 `origin`、`main` 和已通过评审的标签 `v13`（9ff86b8）。不自行合并或打标签。保留 12 至 14 版原件，14 版握把的外观也待评审。

## 当前交付

- `models/CSAW_15.blend` 用 Blender 5.3.1 保存。第 1 帧搜索 `10_PEQ box`，用材质预览看外沿高光、细砂纹、金属圈与深灰标签。原倒角受短边限制，现从原轮廓分别生成外沿和圆形凹面的过渡。场景中仅 `PEQ • housing` 改变几何。镜片与其他模块分开配色。
- `models/CSAW_15.glb` 和 `models/CSAW_15_Lite.glb` 分别有 917,444 和 454,542 个三角面。主工程和两档 GLB 各内嵌九张 PNG。`tools/sand15.py` 生成 `models/surface/Sand*.png`，其中 SandFinish 的绿、蓝通道分别存粗糙度和金属度。
- 离线打开 `viewer/peq.html` 对照外壳、俯视、另一侧和两档 GLB。与 `viewer/grip.html` 共用 `viewer/review.css` 和 `viewer/review.js`，保留同级 `images/`。原 `viewer/compare.html` 对照 12、13 版防尘盖。

## 验证与复现

在项目根目录执行。若 Blender 未加入 PATH，在 PowerShell 中用调用运算符和本机 Blender 可执行文件路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review15.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/peq15.py
```

第二条检查 `models/`，追加 `-- --render` 可重出对照图。第三条从 14 版重建。两者分别写入 `renders/` 下的新目录。14、15 版共用 `tools/artwork.py`，改后须复查两版。更新交付文件后同步 `SHA256SUMS.txt`，保持文本 LF 换行。

实测 102 项摘要通过。外壳未检出自交或非流形边。两档 GLB 中其余 21 个模块网格数据不变。13 个分镜及 22 个模块的 552 帧变换一致。GLB 第 0 帧对应主工程第 1 帧，重导入最大矩阵误差约 4.77 × 10⁻⁷。14、15 版各自重复生成的 GLB 与新增 PNG 逐字节一致。详见 `docs/checks15.json` 和 `docs/verification.md`。

## 下一步

先评审圆角亮带和沙色在整模里的明暗。轻量版前端竖缝较细，圆形小件有折边，握把上方小字仍有简化痕迹。未测旧版 Blender 兼容性、14 和 15 版 Khronos 校验及目标引擎性能。未指定引擎与预算前保留两档网格。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
