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

Codex 的三个托管角色允许在 TOML 文件开头配置 `model` 和 `model_reasoning_effort`。每项单独一行，用单引号或双引号包裹标识符。ZCode 允许自定义 YAML 头部的 `model`、`thoughtLevel` 和 `color`。更新和回滚会保留当前偏好。卸载对应客户端时，Praxis 会先将带偏好的角色文件另存到状态目录并输出路径，再恢复安装前的文件。重新安装时需自行选择是否沿用这些偏好。修改角色正文、工具权限或其他字段仍会阻止覆盖。

Windows 默认状态目录为 `%LOCALAPPDATA%\Praxis`。安装记录和备份在 `installation.json`，中断恢复记录在 `pending.json`。备份包含原始文件内容，请勿分享或在安装期间清理。发生中断后重试原命令会先尝试恢复，遇到新的本地修改时停止。隔离测试同时设置 `PRAXIS_HOME`（状态目录）和 `PRAXIS_USER_HOME`（模拟用户目录）。日常使用保持默认值。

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
