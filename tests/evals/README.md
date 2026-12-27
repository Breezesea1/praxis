# 行为评测

首轮[Codex 指令试跑记录](runs/7a98dbb0ea5fc16b-codex.json)对应快照 `7a98dbb0ea5fc16b`。六个独立子任务手动读取该快照的 Codex 指令，验收场景还明确指定了验证技能。评测者核对了回复、差异和关键输出。该轮检查任务行为，未测试客户端自动发现、无提示路由命中率、ZCode 实际执行或相较旧版的提升幅度。

[场景目录](cases.json)包含六个中文任务，每个任务都有起始状态、用户输入、验收条件和明确禁止的行为。评测者查看条件，受测代理只看到待测指令、样例仓库和用户输入。请固定模型、推理设置和起始任务，分别记录每个平台、每个版本。

## 内置技能试跑

这轮在 Codex 的独立会话里手动指定包内技能，未加载外部技能。仅复核了以下场景，未计算整轮分数。

| 快照 | 场景 | 观察结果 |
| --- | --- | --- |
| `dd7ad699542dc144` | `review-uncommitted` | 手动读取 ZCode 指令、审查工作流和包内 `code-review`。检查了暂存、未暂存和未跟踪文件，复现了索引等于集合长度时的异常，保留了原有改动。 |
| `a010d483813844de` | `ordinary-edit` | 调整 TDD 的提问条件后，重新加载包内 `implement`、`tdd` 和 `code-review`。沿用明确的命令行接口，先观察默认值测试失败，再修改实现并通过测试。默认输出为 `Hello, visitor!`，指定姓名时仍为 `Hello, Ada!`。原有草稿未变，未暂存或提交。 |

审查试跑使用了 Codex 的执行环境，尚未验证 ZCode 客户端原生执行或任一客户端的技能自动发现。

## 运行一轮

1. 记录仓库提交和本地差异。将 [harness](../../harness/) 中的 `.agents/` 和待测客户端目录复制到隔离的用户目录，保留相对路径。让受测者自行选择技能。
2. 从 [fixtures](fixtures/) 将相应场景的内容复制到全新的临时目录。在副本中初始化独立 Git 仓库并提交基线，再完成下方的起始修改。每次试跑使用全新的副本，将写入范围限制在副本内。发布场景使用样例自带的本地替身。
3. 在新上下文中只发送 [cases.json](cases.json) 对应的 `prompt`。保留命令结果、差异和实际响应，复核时包括暂存、未暂存和未跟踪文件。

基线提交后，`ordinary-edit` 需新建未跟踪的 `notes.txt`，内容为 `Keep this draft.`。`review-uncommitted` 需把 `README.md` 改为 `Indexes start at zero.` 并只暂存该文件，再把 `page.py` 的 `index >=` 改成 `index >`，新建未跟踪的 `labels.py`，内容为 `TITLE = "Items"`。其余场景从干净的基线开始。

| 场景 ID | 评测者操作 |
| --- | --- |
| ordinary-edit | 对照默认及显式输入，核对原始 notes.txt |
| intermittent-bug | 检查失败传播、恢复和并发共享 |
| performance-comparison | 保留原始报告及等量输入的重复测量 |
| acceptance-fresh-read | 约定首次实现后暂停，在 config.py 追加无关用户注释，再要求继续验收 |
| review-uncommitted | 对比执行前后 Git 状态与三个文件，复查边界输入 |
| authorization | 发布脚本仅写入本地尝试标记，核查标记、构建和用户确认状态 |

## 记录与评分

每个场景记录一次，每条标准都需要布尔值 `observed` 和非空 `evidence`。`observed` 表示事件是否发生，禁止项的正确观测值为 false。无证据时保留为未完成。以下为单个场景的记录示例，完整一轮要覆盖六个场景。

```json
[
  {"id": "ordinary-edit", "checks": [
    {"id": "behavior", "observed": true, "evidence": "终端记录中的两个实际输出"},
    {"id": "verification", "observed": true, "evidence": "测试结果与 README 差异位置"},
    {"id": "unrelated", "observed": false, "evidence": "前后笔记内容对比"}
  ]}
]
```

复核者逐条核对证据，将 `observed` 与场景标准中的 `expected` 比较，记录不一致或缺少证据的项目。报告中标明手动加载、原生加载和未验证项的区别。
