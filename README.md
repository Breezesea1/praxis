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

Codex 的三个角色默认都不锁定模型和推理强度。用户明确指定的选项和角色锁定优先。自动选择时，主代理优先从所有允许的渠道中选择 OpenAI 模型，按[任务难度和风险](harness/coordination.md)匹配型号和推理强度。没有合适的 OpenAI 组合时，再考虑其他模型家族。

主代理合并 `list_agent_models` 的结果和宿主为当前 `spawn_agent` 版本声明的扩展选项。任一目录列出的候选都可参与筛选。仅在主会话选择器中可见的模型需要另行确认子代理支持。主代理按完整模型 ID 去重，保留同一型号的不同渠道，分别检查每条渠道的权限和推理档位。明确限制始终有效。

自动分配分两步进行。用户指定或角色锁定了完整模型 ID 时，渠道也随之固定。

1. **选型号和推理强度**。主代理根据客户端元数据归并同型号、同版本的渠道，参考描述和去掉渠道前缀的模型名。无法识别的别名按未知处理。按任务需要选择至少有一个可用渠道的型号和档位。
2. **选渠道**。只比较支持该组合的渠道。先看已知的限流、近期失败和剩余额度，再看可比的延迟和成本。缺少数据时跳过该项。目录顺序和有无前缀都不影响优先级。条件相同时，优先选择本会话中派单次数较少的完整模型 ID。并行派单时，每选定一个渠道就计入本批用量，启动失败则撤销该次计数。

派单时保留完整模型 ID。计数只用于当前会话内的同型号选择，不强制轮换渠道，也不跨会话共享。

主代理按 [Codex 委派规则](harness/platforms/codex.md)传递参数。若客户端要求用户明确请求才能换模型，未收到请求时主代理只在允许的范围内选择推理强度。其余设置由 Codex 解析。

需要固定某个角色时，在 `~/.codex/agents/<角色名>.toml` 开头添加以下任意一行或两行。模型标识替换为客户端提供的值，推理强度须与模型兼容。

```toml
model = "<模型标识>"
model_reasoning_effort = "high"
```

每项单独一行，用单引号或双引号包裹标识符。删除对应行即可恢复该项的动态选择。

- 只锁模型时，Codex 可能先用默认子代理模型（未设置时用主模型）校验推理强度，再应用角色配置。主代理会选两者都支持的档位。
- 只锁推理强度时，主代理只从支持该档位的模型中选择。两项都锁定时，直接使用角色配置。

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
