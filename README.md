# Praxis

一套供 Codex 直接使用的工程工作流。日常任务直接描述目标，需要特定流程时点名技能。规则、技能和角色都在 [harness/](harness/) 中，复制后即可使用。

## 使用

按下表把两个目录的**内容**合并到用户目录。Windows 的 `~` 指 `%USERPROFILE%`。已有同名文件时先比较内容，保留个人规则、角色偏好和其他技能。

| 内容 | 仓库文件 | 目标位置 |
| --- | --- | --- |
| 通用 | [技能与协作规则](harness/.agents/) | `~/.agents/` |
| Codex | [指令和角色](harness/.codex/) | `~/.codex/` |

保留隐藏目录和文件的相对位置，例如 `~/.agents/skills/verify/SKILL.md` 和 `~/.codex/agents/reviewer.toml`。打开新会话加载规则。

升级时一起合并[技能目录](harness/.agents/CATALOG.md)、[Codex 指令](harness/.codex/AGENTS.md)和[按需选模规则](harness/.codex/model-selection.md)。本版直接使用新名称。用新旧目录清单核对安装目录和项目中的引用，只清理已确认属于旧版 Praxis 的入口，保留个人修改和其他来源的技能。旧版用户可在合并新版指令后移除已停用的 `~/.codex/praxis/magpie_v2.py`。

## 常用工作流

| 目标 | 示例 |
| --- | --- |
| 修复故障 | 偶尔加载失败后，这个键一直恢复不了。修好并证明后续请求能恢复。 |
| 了解系统 | 用 `how` 跟踪一次写入，用 `why` 从决策记录追溯当初选择异步写入的原因。 |
| 定义任务 | 用 `reframe` 找准问题和术语，或用 `sharpen` 把要求改写成可验收的任务。 |
| 架构取舍 | 用 `architect` 判断状态归属。用 `arena` 对照两种方案在超时重试时的表现。 |
| 独立审查 | 用 `review` 检查当前未提交的改动，只报告能复现的问题。 |
| 项目验收 | 用 `setup-verification` 建立或更新项目验收指南并实跑。日常用 `verify` 按指南检查真实行为，缺少指南时直接验证。 |
| 持续改进 | `reflect` 复盘本次工作，`correct` 处理反复发生的错误，`no-prose` 用对照实验判断指令能否删减。 |
| 明确需求 | 用 `grill-me` 梳理需求，确认后用 `to-spec` 写成规格。 |
| 实施规格 | 用 `implement-spec` 按依赖顺序实现这份规格，并验证最终行为。 |

[技能目录](harness/.agents/CATALOG.md)列出需要点名的技能和可按任务选用的技能。[协作规则](harness/.agents/coordination.md)说明如何分工，`explorer` 负责调查，`worker` 负责实现或验证，`reviewer` 负责只读审查。

简单修改、单项基准和有先后依赖的步骤由主代理直接完成。多项交付能分别验收且写入范围独立时，主代理承担其中一项，其余各交给一位 `worker` 并行处理。用户指定的角色和人数优先，实际委派受客户端能力约束。

涉及权限、数据完整性或复杂并发的改动需要独立复核。主代理把原有约定、基线、差异和新增内容交给 `reviewer`，同时运行实际验证。多位审查者分别判断同一份快照，遇到证据缺口再查文件或调用方。主代理等结果到齐后核对最终改动。

Codex 给子代理新上下文，通过原生通知或 `wait_agent` 等待。

角色默认继承客户端设置。个人偏好写在自己的角色文件中。Codex 分别遵守 `model` 和 `model_reasoning_effort`。需要强制只读时，核对运行时权限。部分 Codex 会话会把父会话的沙箱权限传给只读角色。

## Codex 子代理自动选模（可选）

希望主代理按任务难度选模型和思考档位时，按上文合并 Codex 目录，再把下面这段放在个人 `~/.codex/AGENTS.md` 的 `### Codex` 标题下，打开新会话。已有相同授权时保留一份即可。

```text
I explicitly request that the main agent automatically select and, when appropriate, override the model, route and reasoning effort for each authorized subagent task without asking me each time. This standing request is subject to my task-specific instructions, role bindings and host restrictions.
```

授权仅适用于已允许委派的任务。指定完整模型 ID 会固定路由。多个 ID 对应同一模型和版本、且没有其他证据能区分优劣时，主代理优先选择本会话派单较少的 ID。同一批次里，已经计划的派单也计入次数。

在 Praxis 新会话中试一句「请派一名 explorer 只读统计 CONTEXT.md 中的术语，等它返回后复核，并附派单参数」。打开子线程，核对模型和思考档位。要恢复默认继承，删除个人授权段并新开会话，角色绑定仍优先。详见[选模与并行派单实测](tests/evals/runs/2026-12-28-codex-routing.md)。

## 维护

直接编辑 [Codex 指令](harness/.codex/AGENTS.md)、[角色](harness/.codex/agents/)或[通用技能](harness/.agents/skills/)。更新时按文件比较并合并到正在使用的目录。

[多代理用量、等待与交付质量对照](tests/evals/runs/2026-12-27-efficiency.md) · [行为评测](tests/evals/README.md) · [技能来源与许可](harness/.agents/NOTICE.md)
