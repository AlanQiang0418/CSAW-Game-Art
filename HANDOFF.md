# CSAW 项目交接

更新于 2026-12-26 02:30（纽约）。26 版已完成全部 22 组部件的外观精修与技术复核，待美术评审。

## 分支与基准

用户指定 `art/v14-refinement` 提交，推送到个人 Fork `AlanQiang0418/CSAW-Game-Art`。用 `git status -sb` 确认跟踪 `fork/art/v14-refinement`。沿用[上游 PR #1](https://github.com/waynewhbaaa/CSAW-Game-Art/pull/1)。保留原作者的 `origin`、`main`、已通过评审的 `v13`（9ff86b8）与 12 至 25 版原件。14 至 26 版外观待评审，不自行合并或打标签。

## 当前交付

- 用 Blender 5.3.1 打开 `models/CSAW_26.blend`，选择材质预览。第 1 帧看整模，第 49 帧看指示灯，第 125 帧看折叠座，第 258 帧看弹壳道具。打开 `viewer/ensemble.html` 可看整模和各部件的 115 组对照，保留同级的 `images/`。第 08 组特写暂隐 09 组，工程和模型均保留完整装配。
- `models/CSAW_26.glb` 为 757,873 个三角面、76.67 MB，`models/CSAW_26_Lite.glb` 为 374,761 个三角面、60.53 MB。工程和两档均内嵌 42 张 PNG。`models/surface/26/` 存 13 套调色与粗糙度贴图，沿用原法线。`models/surface/Detail*.png` 用于 08、14、18、21 组。
- `tools/` 中 `palette26.py` 控制调色，`finish26.py` 生成小件贴图，`contact26.py` 处理同组接缝，`bevel26.py` 修边和握把字面，`views26.py` 设机位。保留 07 版三角挡块、13 版外盖等宽折面和 16 版底板下沿亮线。

## 验证与复现

在仓库根目录执行。PowerShell 未配置 PATH 时，用调用运算符与本机 Blender 路径替换 `blender`。

```sh
python -X utf8 tools/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/review26.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/sight26.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 -P tools/ensemble26.py
```

第二、三条可追加 `-- --render`，分别生成 231 张评审图与 8 张斜视图。第四条从 25 版重建，保留单线程以稳定切线。各自写入 `renders/` 新目录。本机评审包与视频也放在这里，不随 Git 分发。

870 项摘要通过。四次重建的两档 GLB 与 29 张新贴图逐字节一致。保留 667 份底模、48 份文字、45 条曲线、388 层原 UV、13 个分镜和 552 帧变换。枪托形态键、两档重导入、Three.js / WebGL 2、19 种视口、230 张对照图解码、12 个旧页面和 14 至 25 版报告通过。重导入第 0 帧对应工程第 1 帧。`SHA256SUMS.txt` 用 LF 换行。

## 下一步

依 `docs/modules.md` 逐组看侧光和两档边缘，重点检查握把字面、压板软边和指示灯。滑动面与壳体仍有 148 帧及 440 个帧间时刻重叠。原分镜交界样本均被遮住，第 258 帧测试的 256 个方向中有 8 个能看到局部接缝。未穷尽其他时刻与视角。未测旧版 Blender、14 至 26 版 Khronos 校验或目标引擎性能。详见 `docs/verification.md`、`docs/checks26.json` 与 `docs/sight26.json`。

本轮档位未明确，禁止委派。普通高档已用 0 次，Ultra 已用 0 次。未进行独立代理复核。
