# Praxis

一套供 Codex 和 ZCode 直接使用的工程工作流。日常任务直接描述目标，需要特定流程时点名技能。规则、技能和角色都在 [harness/](harness/) 中，复制后即可使用。

## 使用

按下表把所需目录的**内容**合并到用户目录。Windows 的 `~` 指 `%USERPROFILE%`。已有同名文件时先比较内容，保留个人规则、角色偏好和其他技能。

| 使用范围 | 仓库文件 | 目标位置 |
| --- | --- | --- |
| 两端共享 | [技能与协作规则](harness/.agents/) | `~/.agents/` |
| Codex | [指令和角色](harness/.codex/) | `~/.codex/` |
| ZCode | [指令和角色](harness/.zcode/) | `~/.zcode/` |

只用 Codex 时复制共享目录和 Codex 目录。两端都用时共享目录只需复制一次。保留隐藏目录和文件的相对位置，例如 `~/.agents/skills/verification/SKILL.md` 和 `~/.codex/agents/reviewer.toml`。打开新会话加载规则。

以前安装过 Praxis 的用户可以直接沿用已有的工作流文件。若旧版 Codex 指令仍调用 `magpie_v2.py`，先合并新版 [AGENTS.md](harness/.codex/AGENTS.md)，再移除旧的 `~/.codex/praxis/magpie_v2.py`。保留已有的个人备份。

## 常用工作流

| 目标 | 示例 |
| --- | --- |
| 修复故障 | 偶尔加载失败后，这个键一直恢复不了。修好并证明后续请求能恢复。 |
| 独立审查 | 用 `code-review` 检查当前未提交的改动，只报告能复现的问题。 |
| 明确需求 | 用 `grill-me` 梳理需求，确认后用 `to-spec` 写成规格。 |
| 实施规格 | 用 `implement-spec` 按依赖顺序实现这份规格，并验证最终行为。 |

[技能目录](harness/.agents/CATALOG.md)列出需要点名的技能和可按任务选用的技能。[协作规则](harness/.agents/coordination.md)说明如何分工，`explorer` 负责调查，`worker` 负责实现或验证，`reviewer` 负责只读审查。

简单修改、单项基准和有先后依赖的步骤由主代理直接完成。多项交付能分别验收且写入范围独立时，主代理承担其中一项，其余各交给一位 `worker` 并行处理。用户指定的角色和人数优先，实际委派受客户端能力约束。

涉及权限、数据完整性或复杂并发的改动需要独立复核。主代理把原有约定、基线、差异和新增内容交给 `reviewer`，同时运行实际验证。多位审查者分别判断同一份快照，遇到证据缺口再查文件或调用方。主代理等结果到齐后核对最终改动。

Codex 给子代理新上下文，通过原生通知或 `wait_agent` 等待。ZCode 在后台运行子任务时，主代理做完手头的工作就发送简短进度并结束当前回合。收到最后一份结果后，主代理在恢复的回合中给出完整答复。并发更新或清理共享状态时，ZCode 还会要求复核操作本身与调用者分别看到的结果，例如等待者取消时，已经完成的工作能否保留。

有交付时限时，可在 ZCode 客户端为主会话选择 `high`，让未绑定的角色继承该档位。先确认当前模型提供这个选项。需要保留 `max` 时，长时间生成和复核仍可能耗尽时限。

角色默认继承客户端设置。个人偏好写在自己的角色文件中。Codex 分别遵守 `model` 和 `model_reasoning_effort`，ZCode 的 `thoughtLevel` 与具体 `model` 一起设置。需要强制只读时，核对运行时权限。部分 Codex 会话会把父会话的沙箱权限传给只读角色。

## Codex 子代理自动选模（可选）

希望主代理按任务难度选模型和思考档位时，先把[新版 Codex 指令](harness/.codex/AGENTS.md)的 `### Codex` 一节合并到个人 `~/.codex/AGENTS.md`，再把下面这段放在该标题下，打开新会话。已有相同授权时保留一份即可。

```text
I explicitly request that the main agent automatically select and, when appropriate, override the model, route and reasoning effort for each authorized subagent task without asking me each time. This standing request is subject to my task-specific instructions, role bindings and host restrictions.
```

授权仅适用于已允许委派的任务。指定完整模型 ID 会固定路由。多个 ID 对应同一模型和版本、且没有其他证据能区分优劣时，主代理优先选择本会话派单较少的 ID。同一批次里，已经计划的派单也计入次数。

在 Praxis 新会话中试一句「请派一名 explorer 只读统计 CONTEXT.md 中的术语，等它返回后复核，并附派单参数」。打开子线程，核对模型和思考档位。要恢复默认继承，删除个人授权段并新开会话，角色绑定仍优先。详见[选模与并行派单实测](tests/evals/runs/2026-12-28-codex-routing.md)。

## 维护

直接编辑 [Codex 指令](harness/.codex/AGENTS.md)、[ZCode 指令](harness/.zcode/AGENTS.md) 或[共享技能](harness/.agents/skills/)。共用规则和角色职责在两端同步修改。更新时按文件比较并合并到正在使用的目录。

[多代理用量、等待与交付质量对照](tests/evals/runs/2026-12-27-efficiency.md) · [行为评测](tests/evals/README.md) · [技能来源与许可](harness/.agents/NOTICE.md)
