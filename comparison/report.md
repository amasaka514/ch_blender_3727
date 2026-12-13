# 充电站场景：专家指导改进记录

本包记录的是「真人专家看图指导、AI 用 Blender Python 修改」的完整过程。场景由 GPT-6.3-Astra（通过 Codex）用 bpy 代码从零搭建；每一轮指导由专家本人看图后亲手写在该会话里，原文和时间见 user_prompt_rounds.jsonl，完整对话见 conversation/。

- 基线（首版）保存时间：2026-12-13T10:12:15+08:00
- 指导轮数：5；每轮指导之前的快照在 code_snapshots/，修改后的结果在 comparison/round_NNN_after/
- 评分者是模型（见 comparison/scores.json），不是真人。

## 逐轮对比

### 第 1 轮：车身与说明牌
- 指导时间：2026-12-13T10:19:40+08:00
- 指导原文（未改写）：

> 1，车身建模需优化，车尾过窄，车头不够平滑。2，我认为操作说明牌需要设置得更明显些，至少让每个位置充电的人都能够看到该如何操作。修改后发给我第2版。

- 指导前快照：`code_snapshots/before_user_prompt_001/`（2026-12-13T10:12:15+08:00）
- 修改后结果：`comparison/round_001_after/`

| 指导前 | 修改后 |
|---|---|
| ![](../code_snapshots/before_user_prompt_001/renders/main.png) | ![](round_001_after/renders/main.png) | 细节：![](round_001_after/renders/detail.png)

### 第 2 轮：充电桩、充电枪与汽车的连接细节
- 指导时间：2026-12-13T10:29:32+08:00
- 指导原文（未改写）：

> 我觉得大场景的效果没有问题，但细节方面，由于我们的任务为充电站，所以充电桩和汽车连接的细节（如图5，后拍充电桩、充电枪与车尾）要做好，参考真实的充电枪、充电桩、汽车模型/图片（要允许商用的，因为参考资料需要随包上传），优化充电桩、枪与汽车模型。改好后作为第3版给我，本次只需要整体和细节两张预览图给我看

- 指导前快照：`code_snapshots/before_user_prompt_002/`（2026-12-13 10:23:47+08:00）
- 修改后结果：`comparison/round_002_after/`

| 指导前 | 修改后 |
|---|---|
| ![](../code_snapshots/before_user_prompt_002/renders/main.png) | ![](round_002_after/renders/main.png) | 细节：![](round_002_after/renders/detail.png)

### 第 3 轮：车身尾部曲面与充电接口
- 指导时间：2026-12-13T10:38:32+08:00
- 指导原文（未改写）：

> 第4轮修改说明：参考真实的汽车尾部【整体照片】，现在充电接口没有问题，但真实的汽车尾部是圆滑的曲线（车身呈流线型），有后备箱、车灯、充电接口外盖盖上后，外侧面能贴合车身曲面。1、本轮重点修改【车身/车身尾部】。2、充电接口内嵌在改好的车身/车尾侧面。

- 指导前快照：`code_snapshots/before_user_prompt_003/`（2026-12-13 10:34:18+08:00）
- 修改后结果：`comparison/round_003_after/`

| 指导前 | 修改后 |
|---|---|
| ![](../code_snapshots/before_user_prompt_003/renders/main.png) | ![](round_003_after/renders/main.png) | 细节：![](round_003_after/renders/detail.png)

### 第 4 轮：穿模检查与成品预览
- 指导时间：2026-12-13T10:47:44+08:00
- 指导原文（未改写）：

> 第5轮修改说明：本次为最终版前的细节完成与检查。1、全面检查可能的穿模与显示bug，修复到合理自然。2，最终成品预览图，要有一张我们重点修改过的充电位置特写。3，最后打包前按任务需求仔细核对，列出检查依据与通过凭证。开始修改

- 指导前快照：`code_snapshots/before_user_prompt_004/`（2026-12-13 10:44:20+08:00）
- 修改后结果：`comparison/round_004_after/`

| 指导前 | 修改后 |
|---|---|
| ![](../code_snapshots/before_user_prompt_004/renders/main.png) | ![](round_004_after/renders/main.png) | 细节：![](round_004_after/renders/detail.png)

### 第 5 轮：车尾导流翼
- 指导时间：2026-12-13T10:56:11+08:00
- 指导原文（未改写）：

> 发现一个小问题，额外修改第6轮：车尾导流翼的结构不对，参考可商用参考图，重新修改。

- 指导前快照：`code_snapshots/before_user_prompt_005/`（2026-12-13 10:55:46+08:00）
- 修改后结果：`comparison/round_005_after/`

| 指导前 | 修改后 |
|---|---|
| ![](../code_snapshots/before_user_prompt_005/renders/main.png) | ![](round_005_after/renders/main.png) | 细节：![](round_005_after/renders/detail.png)

## 最终版

- 代码：solution.py（与第 5 轮结果相比只把渲染分辨率改为 3840×2160）
- 渲染：renders/main.png、structure.png、detail.png，均为 3840x2160、3840x2160、3840x2160

## 自评结论

按 rubric.json 逐项自评（评分者为模型）：基线 69.0 分，最终版 78.25 分，净分差 9.25 分。任务的达标线是最终版不低于 85 分、需求符合度/材质/灯光三个维度各不低于 80%、净分差不低于 15。自评未达到这一达标线，所以本包目前不作为最终交付，需要继续改进。

各维度最终版得分（得分/权重）：requirement_fit 20.5/22；geometry_modeling 11.75/18；material_realism 13.25/18；lighting_composition 15.25/22；engineering_editability 7.5/10；code_reproducibility 10.0/10
