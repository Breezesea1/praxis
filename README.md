# Praxis

为 Codex 和 ZCode 提供共享工程规则、31 个技能和 3 个子代理。Praxis 是 .NET 11 Native AOT 命令行程序。日常使用只需对应平台的可执行文件和一份配置，无需克隆项目、安装 SDK、Python 或 Git。

## 使用

从 [GitHub Releases](https://github.com/Breezesea1/praxis/releases) 下载 Windows x64 的 `praxis.exe` 或 Linux x64 的 `praxis-linux-x64`。在 Linux 上先执行 `chmod +x praxis-linux-x64`。默认公开源可匿名下载，直接运行以下命令。

```powershell
.\praxis.exe install zcode
.\praxis.exe install codex
.\praxis.exe status
```

默认来源为 `Breezesea1/praxis` 的最新 GitHub Release。首次安装没有缓存时自动下载。也可先用 `pull owner/repo v1.0.0` 指定可信仓库与标签。匿名访问需要公开发行包。若返回 404，请核对仓库、标签和访问权限，或使用离线导入。

拿到配置包和可信渠道提供的 SHA-256 后，也可完全离线运行。

```powershell
.\praxis.exe import .\praxis-config.zip "替换成可信的 SHA-256"
.\praxis.exe list
.\praxis.exe install both --dry-run
.\praxis.exe install both
```

摘要为 64 位十六进制。下载和导入均先校验再切换缓存。`list` 查看缓存，`use <SHA256>` 选择版本，已安装的文件保持原样，直到执行更新。

## 安装与维护

| 命令 | 行为 |
| --- | --- |
| `install codex`、`install zcode`、`install both` | 安装到用户目录。两端共享 `~/.agents/`，第二端沿用第一端的版本。 |
| `status` | 显示用户目录、选中包、已安装版本、上一个版本和本地文件差异。 |
| `update` | 对来自 GitHub 的安装检查原仓库最新发行包。离线导入的安装使用选中缓存。同步更新所有已安装端。 |
| `update --offline` | 仅应用选中缓存。适合指定标签、切换来源或离线升级。 |
| `rollback` | 从本地缓存恢复上一次更新前的版本。首次安装想恢复原状时使用卸载。 |
| `uninstall zcode`、`uninstall codex` | 只移除指定端的托管文件，恢复该端备份。最后一端卸载时一并清理共享文件。 |
| `uninstall` | 卸载全部已安装端，保留下载缓存。 |

安装、更新、回滚和卸载均可加 `--dry-run` 预览。预览不会联网，预览线上更新前先运行 `pull`，确认后用 `update --offline` 应用。

若已有同名指令或角色文件，默认停止。确认需要替换时使用 `install zcode --replace` 等命令，原文件将备份至本机。共享目录中已有的同名文件、同名第三方技能和安装后自行修改的文件会阻止覆盖。可先用 `status` 定位，再自行保留改动并恢复对应版本。冲突检查覆盖共享目录与所选客户端个人技能目录，项目和插件需单独核对。

Windows 默认状态目录为 `%LOCALAPPDATA%\Praxis`。安装记录和备份在 `installation.json`，中断恢复记录在 `pending.json`。备份包含原始文件内容，请勿分享或在安装期间清理。发生中断后重试原命令会先尝试恢复，遇到新的本地修改时停止。隔离测试同时设置 `PRAXIS_HOME`（状态目录）和 `PRAXIS_USER_HOME`（模拟用户目录）。日常使用保持默认值。

## 子代理模型与推理强度

Praxis 要求 Codex 子代理只使用 OpenAI 模型。主代理根据客户端元数据确认模型家族，排除身份不明的别名和可能切换到其他家族的渠道。

使用 V2 时，主代理在首批读取任务和角色配置时，一次汇总所有候选渠道的兼容性。每次派单都要有宿主确认，或有当前主代理后端向该完整路由和型号成功交付密封任务的记录。实际渠道和型号必须与请求一致。相同组合的证据可供同批不同角色和已支持的推理档位共用。更新的兼容性拒绝立即生效，证据不足的渠道暂不参与分配。渠道失败时继续使用 V2。

Codex 安装会附带 [Magpie 派单脚本](harness/platforms/magpie_v2.py)，使用 Python 3.11 及以上版本的标准库。首次使用含脚本的配置包前，请先升级 Praxis 可执行文件。在 Magpie 的 Codex 会话中，主代理判断难度后一次传入整批任务。无参数运行仍可查看 V2 核验摘要。Linux 使用 `python3`。

```powershell
python -ISB "$HOME/.codex/praxis/magpie_v2.py" reviewer:moderate worker:moderate --fast
```

`--fast` 每批重读角色 TOML、`model_catalog_json` 指定的目录和 V2 证据。对于参与本批分配的每条候选路由，当前主代理后端都须在 `config.toml` 和目录文件最近一次修改之后，用对应型号和推理强度成功交付过密封任务。兼容性拒绝会清除该路由此前所有档位的证据。满足条件时，主代理可在首次读取任务时一起运行脚本，下一次请求直接派单。

脚本按输入顺序返回每项任务的 `spawn` 参数。主代理核对宿主实时权限后补上任务名和内容即可派单。角色已锁定或继承的字段只显示在 `effective` 中。确认新会话尚未派单时，可追加空的 `--used` 跳过历史查询。按需用 `--exclude` 排除不可用路由，用 `--inherit` 使用默认子模型。

脚本只读 `~/.config/magpie/routing/` 的 JSONL 和 gzip 轮转日志，按请求时间在各会话内关联主请求和子请求。若首个主请求尚未写入或日志暂时不可读，脚本会在本地最多重试三次，累计等待一秒。仍无法核验时停止派单。脚本用路由首段核对实际渠道、末段核对实际型号，按完整路由保留最近一次明确的密封交付成功或兼容性拒绝。它按 `CODEX_THREAD_ID` 从 Codex 本地状态库只读查询当前会话直接子代理的型号，每个子代理计一次。缺少状态库时可用 `--used` 传入已启动的完整模型 ID，每次成功启动传一项。

Reviewer 和 Worker 先按任务特征定档，再使用对应的模型和推理强度。同一任务符合多档特征时取最高档。改动很小也可能涉及高风险行为。

| 难度 | 任务特征 | Reviewer | Worker |
| --- | --- | --- | --- |
| 简单 | 单点规则、机械修改、单一边界检查 | GPT-6.3 Astra · `medium` | GPT-6.2 Sol · `medium` |
| 中等 | 多条件交互、算法实现或审查、多步骤状态变化、跨函数行为 | GPT-6.3 Astra · `high` | GPT-6.2 Sol · `high` |
| 复杂 | 并发一致性、架构决策、事务恢复、高风险跨模块变更 | GPT-6.3 Astra · `xhigh` | GPT-6.3 Astra · `medium` |

每个角色只允许使用本列的组合。档位按表格从上到下递增。Worker 从中等升到复杂时，型号从 Sol 升为 Astra，推理强度从 `high` 调为 `medium`。继承模型时，主代理会在权限和角色锁定允许的范围内显式指定符合要求的推理强度。

每次派单前都要检查这些条件，包括用户指定、角色锁定、继承、默认值和重试。遇到指定项或锁定项冲突，或找不到合适组合时，主代理会说明原因，在权限范围内直接处理，并披露未完成的独立检查。

若脚本返回 `needs_live`，或宿主另有选项、限制或实时查询要求，主代理须先合并 `list_agent_models` 的结果和宿主为当前 `spawn_agent` 版本声明的扩展选项。将 `--fast` 换成 `--live ID[=effort,...] ...` 重新规划，档位与本地一致时只传完整 ID。任一目录列出的候选都可参与筛选。仅在主会话选择器中可见的模型需要另行确认子代理支持。明确限制始终有效。重新规划后仍无法满足限制的任务返回 `blocked`。

三个角色默认都不锁定模型和推理强度。通过筛选后，用户指定和角色锁定的选项优先，完整模型 ID 同时固定渠道。自动分配分两步进行。

1. **选型号和推理强度**。Reviewer 和 Worker 使用任务难度对应的组合。该组合不可用时，按表格顺序升到下一可用档。Explorer 按[任务难度和风险](harness/coordination.md)选择能胜任任务的最轻量组合。
2. **选渠道**。只在支持该组合的合格渠道间分配，排除仍受限流、额度耗尽或故障未恢复的渠道。优先采用网关的实际渠道标识，缺失时用完整模型 ID 的首段前缀，无前缀的归入 `native`。同一渠道的多个别名合并计数。共用 `openai` 接口的不同渠道分别计数。

主代理先安排渠道已固定或选择较少的任务。其余任务先选同型号、同版本派单最少的渠道，再选所有型号合计派单最少的渠道。每安排一个任务就立即计入本批用量，启动失败撤销计数。每个子代理只计一次，完成后保留本次会话内的计数。

例如两个渠道都可用且计数相同，先给 Reviewer 选定 Astra 的渠道，再给 Worker 选择 Sol 时，后者会优先使用另一个渠道。多次模型请求仍计为一次派单。

会话内两项计数都相同时，Magpie 脚本从同一主后端的其他会话中，优先选择该型号和版本最久未使用的渠道。按会话首个成功主请求的完成时间排序，每个会话只记录各型号在各渠道的首次密封交付。若前面还有 30 秒内启动且尚无交付或拒绝记录的会话，每个会话将轮换起点顺延一位。这些临时位置只参与并列选择，实际任务和启动次序有差异时仍可能偏斜。

脚本在原有核验过程中读取轮换依据。缺少相应历史时，按渠道标识排序，用 `CODEX_THREAD_ID` 的最后一个十六进制字节对并列数取余。选定渠道后，再按可用额度、可比的延迟和成本、完整 ID 的使用次数选择具体路由，派单时保留完整 ID。

主代理按 [Codex 委派规则](harness/platforms/codex.md)传递参数。首次批量读取使用宿主提供的技能绝对路径，默认从 `$HOME/.agents/skills/<name>/SKILL.md` 读取，适用于项目根目录及子目录。若客户端要求用户明确请求才能换模型，未收到请求时主代理只在允许的范围内选择推理强度。若 Codex 在启动前拒绝自动选择的组合，主代理排除该选项，按相同规则最多重试一次。

需要固定某个角色时，在 `~/.codex/agents/<角色名>.toml` 开头添加以下任意一行或两行。模型标识替换为客户端提供的值，推理强度须与模型兼容。

```toml
model = "<模型标识>"
model_reasoning_effort = "high"
```

每项单独一行，用单引号或双引号包裹标识符。删除对应行即可恢复该项的动态选择。

- 只锁模型时，Codex 可能先用默认子代理模型（未设置时用主模型）校验推理强度，再应用角色配置。主代理会选两者都支持的档位。
- 只锁推理强度时，主代理只从支持该档位的模型中选择。两项都锁定时，通过筛选后使用角色配置。

锁定的是 Codex 配置中的档位。客户端可能按模型将档位转换为请求参数，例如把 `ultra` 映射为 `xhigh`。核查时请分别查看角色配置和实际请求。

ZCode 允许自定义 YAML 头部的 `model`、`thoughtLevel` 和 `color`。

更新和回滚会保留当前偏好。卸载对应客户端时，Praxis 会先将带偏好的角色文件另存到状态目录并输出路径，再恢复安装前的文件。重新安装时需自行选择是否沿用这些偏好。修改角色正文、工具权限或其他字段仍会阻止覆盖。

## 只读检查与导出

- `export` 可选 `codex`、`zcode` 或 `both`。目标目录必须尚不存在。保留平台目录和共享 `.agents/` 的相对位置。导出不会修改已安装的客户端。
- `conflicts "$HOME/.agents/skills"` 只读检查指定目录，退出码 0 表示无冲突，1 表示重名，2 表示检查不完整。
- `build` 在当前目录生成 `dist/<摘要>/` 快照。`check --built` 检查快照是否一致。

## 维护和分发

编辑 [harness/](harness/) 下的指令、角色和技能。公开技能名在 [praxis.json](harness/praxis.json) 中登记。配置包会公开其中的内容，禁止放入令牌、密钥或个人配置。第三方来源和许可见 [NOTICE](harness/NOTICE.md)。

维护者需要 .NET 11 SDK 与目标平台的 Native AOT 编译工具链。以下命令在 Windows 仓库根目录执行。

```powershell
dotnet publish praxis -c Release -r win-x64 -o dist/cli/win-x64
$p = ".\dist\cli\win-x64\praxis.exe"
& $p --root . check
& $p --root . build
& $p --root . check --built
& $p pack dist/praxis-config.zip
```

`--root .` 使用当前仓库源码。`pack` 只创建新文件，并输出摘要。发布时将配置包作为独立附件放进 GitHub Release，保持文件名 `praxis-config.zip`。仅更新规则时可复用兼容的 CLI。分支推送和 PR 运行双平台检查。推送版本标签（如 `v1.0.0`）后，两端全部通过才会创建对应 Release，并从 GitHub 下载配置包做验证。Release 继承仓库可见性。

维护测试需要 Git 和 Python。运行 `dotnet run --project tests/RegistryChecks.csproj` 测试模拟下载，再运行 `uv run --locked python -m pytest -q` 测试原生程序。其他平台先用 `PRAXIS_EXE` 指向相应二进制文件。开发命令 `prepare` 和 `eval` 使用仓库内的[评测场景](tests/evals/README.md)。详见[分发设计](docs/adr/0014-native-distribution.md)。
