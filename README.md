# ch_blender_3727 · 新能源汽车充电站：真人专家指导 AI 建模的完整过程数据

这个仓库记录的是一个写实室外场景「新能源汽车充电站」从零搭建到定稿的完整过程：**真人建模师看图后逐轮写指导，AI（GPT-6.3-Astra，通过 Codex）按指导用 Blender Python 从空场景搭建并修改**。场景本身和「专家指导 AI」的过程数据一起提交。

- Blender 版本：5.0.0（hash a37564c4df7a，built 2025-11-18），Cycles 渲染。
- 模型：openai / gpt-6.3-astra，Agent 框架 codex。
- 专家指导：5 轮，每轮指导原文都由专家本人看图后亲手写在对话里，未改写。

## 最值得看的部分：逐轮指导与前后对比

打开 `comparison/report.md`。每一轮都包括：

- 专家写的指导原文和时间（与 `user_prompt_rounds.jsonl` 一致）；
- 指导之前的快照（当时的代码、工程文件和渲染图，保存时间早于该轮指导）；
- 修改后的结果和前后对比图。

完整的专家与 AI 对话见 `conversation/transcript.md`。

## 目录

| 路径 | 内容 |
|---|---|
| `prompt.md` | 最初的任务说明 |
| `rubric.json` | 评分标准，由单独的会话编写，做场景的会话没有看过 |
| `baseline/` | 首版（AI 只凭任务说明和参考图做出，原样冻结） |
| `user_prompt_rounds.jsonl` | 每一轮指导的原文、时间、对应快照和文件哈希 |
| `code_snapshots/before_user_prompt_00N/` | 每一轮指导之前的状态快照 |
| `comparison/round_00N_after/` | 每一轮修改后的代码、日志和渲染图 |
| `comparison/report.md`、`comparison/scores.json` | 逐轮对比说明；按评分标准做的自评 |
| `solution.py`、`result.blend`、`execution.log` | 最终版代码、工程文件和运行日志 |
| `renders/` | 最终版三张 3840×2160 原图：main、structure、detail |
| `references/` | 参考图及其来源和授权 |

## 复现

```bash
blender -b --factory-startup --python-exit-code 1 --python solution.py
```

在空目录中运行后会生成 `result.blend` 和 `renders/` 下的渲染图。脚本不依赖本机绝对路径，不联网，不导入任何成品模型或 .blend 文件。整场 4K 渲染在一台带 RTX 3060 的笔记本上约需 8 分钟。

## 如实说明

- `comparison/scores.json` 里的评分是模型自评，不是真人评分。按这份自评，当前最终版还没有达到任务规定的达标线（总分不低于 85、三个维度各不低于 80%、比首版至少高 15 分）。
- 做场景的会话没有读过评分标准；专家在写指导期间也没有看到过评分结果。
