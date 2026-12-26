# 多角色编排试验记录：Orca、ZCode 与模型选择

2026-12-15 · Windows x64 · Orca 1.4.310 · Praxis v1.0.2（`e72e44d`）

**下次先在现有 ZCode 桌面版里验证原生多角色委派。** 如果同一协调者能让不同角色各用指定模型、并行工作并独立复核，就可以沿用现有工作流。遇到必须混用不同 Harness、隔离工作树或统一管理外部进程的需求时，再评估 Orca 带来的收益。今天没有确定长期选型，也没有采用新的项目规则。

已验证的关键区别是 **Orca 能调起 ZCode 并收到结果，但这个版本不能在派发 ZCode 时直接指定模型**。这次靠试验前准备好的独立配置选中了 MiniMax。ZCode 自己能否按角色动态选择模型，仍待实测。

## 要保留的使用方式

只保留两个入口，简单任务可直接完成。两者都不要求安装 Praxis CLI。

1. 沿用 `$grill-me` → `$to-spec` → `$to-tickets` → `/implement` 或 `/implement-spec`。实施时由协调者根据依赖选择角色、实例数和并发度，并负责集成验收。
2. 直接说“用 worker 和 ui-worker 完成这个需求”或“让两个 reviewer 独立审查”。无需先写规格，也无需在提示中指定工具或模型。

试验中的 `worker` 交付可独立验收的改动，`ui-worker` 负责界面，`explorer` 只读调查，`reviewer` 独立只读审查。写入者各有明确范围，子代理不再委派。角色与 Harness、模型的绑定留在个人配置中。原型用候选数组表示一个角色的多种绑定，空数组表示禁用。按数组顺序分配实例只是一次试验策略，不能据此在失败时静默换模型。

## 哪些流程跑通了

| 场景 | 观察到的结果 | 还不能据此判断 |
|---|---|---|
| Codex 协调者直接点名 | 两个独立 Astra 会话分别写数据和界面模块，3 项测试及额外边界断言通过。两名执行者均回报并退出。 | 两个不同模型并行写入的质量 |
| Codex 自动选角 | 只放 Skill 和角色表时，协调者受原有原生委派规则影响，自己写完了两个文件。临时项目补充委派说明后，协调者自动选出 worker 和 ui-worker 并成功派发。空绑定的 explorer 未被替换。 | 测试提示含 `/implement` 文本，未从界面走完访谈至实施，也未验证用户级部署 |
| OpenCode 2.5.1 | 独立进程分别显示 DeepSeek 和 MiMo，算术回报验算通过。另一次由协调者按角色启动 OpenCode，再交给 Codex 复核。 | 模型名核实到客户端界面，未追踪到服务端推理。外部终端可能被保留 |
| Pi 1.10.0 与 OMP 19.6.1 | 同一角色的两个实例在真实 Harness 中并行运行，本机模拟接口收到不同型号和任务标记。两者回报、释放并退出，OMP 回报时需要人工点一次 Allow once。 | 免费接口当时返回 429。模拟接口预设了工具调用，未测真实编程能力或长期授权 |
| ZCode 桌面版内置 CLI | 无界面模式用 MiniMax M3.1 Flash 修复闭区间合并函数，4 次模型请求均记录为该型号。原测试先失败后通过，独立枚举 54,241 组输入也通过。 | 只测了一个函数。桌面附带的 CLI 缺少 `@zcode/tui`，无法直接作为 Orca 终端 Worker 启动 |
| 源码构建的 ZCode Windows 兼容副本 | Orca 以终端模式派发只读任务。提示中没写随机值，Worker 从文件读出并通过 `worker_done` 准确返回。模型事件均为指定的 MiniMax，任务成功、释放且进程退出，试验目录活动终端为 0。 | 这次没有经 Orca 写代码。未验证两个 ZCode 实例同时使用不同模型，也未验证 ZCode 原生编排 |

区间测试的规则是相交或共端点时合并，相差 1 时保持分离。输入端点从 −2 到 2，共 15 种合法闭区间，枚举长度 0 到 4 的全部有序组合。独立检查还冻结输入，并确认结果没有复用输入数组。这 54,241 组都是同一道题的测试用例。

## 公开评测怎么读

下表摘录当天查到的 [FrontierHarness Arena 同模型榜单](https://arena.frontierharness.org/deepseek-v4.1-flash-1017/) 和 [FrontierHarness Eval 完整结果](https://github.com/frontier-harness-eval/eval#full-results)。DSH 指 DeepSeek Harness，OMP 指 Oh My Pi。OpenCode 运行 DeepSeek 模型与使用 DSH 是两种不同组合。

| Harness | 榜单版本 | DeepSeek 同模型通过率 | 同模型每次成功成本（美元） | 五模型综合通过率 |
|---|---|---:|---:|---:|
| OpenCode v2 | 2.2.7 | 89% | 0.056 | 57.3% |
| ZCode | 0.17.0 | 88% | 0.047 | 61.9% |
| DSH Code | 0.2.1-rc.3 | 85% | 0.079 | 55.2% |
| DSH Creator | 0.2.1-rc.3 | 83% | 0.085 | 56.1% |
| DSH Standard | 0.2.1-rc.3 | 81% | 0.077 | 55.0% |
| DSH Minimal | 0.2.1-rc.3 | 80% | 0.073 | 57.4% |
| Codex CLI | 0.164.0 | 80% | 0.057 | 61.1% |
| Pi | 1.4.0 | 78% | 0.058 | 57.7% |
| OMP | 18.12.6 | 77% | 0.068 | 57.3% |

- 同模型列使用 DeepSeek-V4.1-Flash-1017，推理强度 max。按 [Lite 原始数据](https://arena.frontierharness.org/data/lite.json) 和 [计分规则](https://arena.frontierharness.org/src/lite.js) 复算，表中每项都是 25 题 × 4 次，共 100 次有效尝试。通过率按尝试计，单次成功成本为全部计分尝试的总费用除以成功次数。
- 综合列覆盖 5 个模型、62 题，每个配置 1,240 次计分尝试。两列题集不同，只在同一列横向比较。DSH 在同模型列以 Code 最高，综合列以 Minimal 最高。88% 和 85% 只差 3 次成功，无法据此推断本地项目或 MiniMax 的排名。

## 重做试验时最容易踩的坑

**先核实模型选择能力。** 在本机用 `orca agent installed --environment local --json` 查看可用入口，用 `orca orchestration worker-start --help` 核实当前版本。当天的 Pi、OMP 支持传模型，DSH 的模型参数限 Chat 模式，DSH 本机派发尚未验证。OpenCode 2 当时拒绝直接传参，试验用进程级 `OPENCODE_CONFIG_CONTENT`、`--standalone` 和独立终端。共享服务曾让第二个终端显示错误模型。

**ZCode 要区分桌面配置、CLI 配置和实际请求。** 试验为单个进程准备独立用户目录，通过 `ZCODE_BUILTIN_PROVIDER_CONFIG_FILE` 和 `ZCODE_PERSONAL_PROVIDER_CONFIG_FILE` 指向内置、个人供应商配置。在后者的 `config.defaultModelSelection` 中设置 `providerId` 和 `modelId`，仅保留获准候选，再用 `model.network.completed` 核对请求。Orca 回执中的模型字段为空。不能只删掉角色表里的 `model`，旧原型还要求匹配模型目录并传参。不要让并发实例轮流改同一份全局配置。

**把功能验收和委派验收分开。** 有过协调者自己完成任务、测试全绿但实际派发数为零的情况。也遇到过账户路由发现超时、终端退回 Shell。建议保留以下证据。

1. 在全新虚构样例中记录输入摘要、任务 ID、派发 ID 和允许写入的文件。让执行者读取提示之外的随机值，或完成可独立核验的改动。
2. 分别确认模型、收件和回报。`ready` 或 `input_accepted` 只表示启动或输入阶段有进展。超时先查原任务，确认写入者停止后再接手。
3. 匹配 `worker_done` 的任务和派发 ID，独立运行集成检查，复核未授权文件没有变化。记录是否有人工授权。
4. 将任务成功、资源释放、进程退出分别记录。检查 `succeeded`、`released`、`exited` 和试验目录的剩余终端。接管的外部终端可能返回 `retained`，需核实归属、实例和空闲状态，避免批量关闭。

## 只有需要 Orca 调起 ZCode TUI 时才重建

当时使用 [ZCode 官方源码 4.2.0](https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b)，Agent CLI 0.18.4，Node 24.14.0，pnpm 10.33.2。先检查新版是否已有可用的完整命令行包。桌面端内置入口能显示版本和帮助，不能据此判断终端界面可用。

以下为旧版 Windows 构建记录，适用于独立、干净的源码目录。打包脚本直接调用 `pnpm` 在本机报 `ENOENT`，因此用 `pnpm.cmd` 逐步构建，再复用产物。类型检查会向服务端输出目录写文件，最终打包使用干净的服务端构建目录。下载地址只用作本地打包占位。

```powershell
$env:ZCODE_ENV = 'production'
pnpm.cmd install --frozen-lockfile --ignore-scripts
pnpm.cmd build:cua
pnpm.cmd --filter @zcode/cli... build
pnpm.cmd --filter @zcode/server build
pnpm.cmd --filter @zcode/web build
pnpm.cmd build:zcode --skip-build --out-dir ../package --base-url https://localhost.invalid/zcode/
```

原始包在当时的 Windows x64 环境仍有两处问题。以下修正仅用于单独的便携副本，未改上游源码。

- **终端输入崩溃。** OpenTUI 0.2.15 在 `EditBuffer.setText('')` 处可复现 `0xC0000005`。只在 `agent/node_modules/@mbears/opentui-core/node_modules/` 下放置 Koffi 3.5.0 及其 `@koromix/koffi-win32-x64` 依赖，覆盖该模块解析到的 2.15.6。验证空文本、普通文本、插入、内容变更事件，再做真实派发。换 Node 26 时另遇到 FFI 不支持 `usize`。
- **Web 找不到凭据模块。** 在发行包根部的 `node_modules/@napi-rs/` 补入锁文件已有的 `keyring` 和 `keyring-win32-x64-msvc` 2.1.2。全新解压后确认模块可加载。Web 测试使用隔离目录和临时随机密钥，回环地址首页与脚本均为 HTTP 200，退出后端口关闭。没有验证长期凭据存储。

## 当天收尾与下次验证

Praxis 已恢复到 `v1.0.2`。与 `v1.0.1` 相比，`harness/` 完全相同，保留了 Codex 角色偏好修复。恢复后 `check`、`build`、`check --built` 通过。委派试验规则及个人角色表均未部署。Pi、OMP 已卸载，自构建 ZCode TUI、源码、压缩包、临时入口和模型配置均已删除。原有 ZCode 桌面版和个人设置保留。卸载后命令行核验通过，Orca 当时未运行，未复核它的最终列表。

下次从一个有两个独立模块和一项联动测试的小项目开始。先在 ZCode 内点名两个不同角色，核对每个角色实际使用的模型和写入范围，再让独立只读 reviewer 找出预埋错误。换全新样例测试自动选角、禁用角色和失败时拒绝换模型。最后再跑一次完整工作流。比较时记录成功率、人工干预次数、耗时、费用和残留进程。只有原生方案出现明确缺口，才值得复测 Orca 对该缺口的改善。
