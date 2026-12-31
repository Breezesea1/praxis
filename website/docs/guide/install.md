# 安装与升级

Codex 可以直接读取 Praxis 的指令和技能。安装时，把仓库里两个目录的内容复制到你的用户目录即可。

## 下载 Praxis

```bash
git clone https://github.com/Breezesea1/praxis.git
cd praxis
```

本地已经有仓库的话，检查一下当前分支和本地改动，选好要安装的版本。

## 复制文件

打开 [harness 目录](https://github.com/Breezesea1/praxis/tree/main/harness)。如果看不到下面两个目录，在文件管理器里打开“显示隐藏文件”。

| 源目录 | 复制到 | 内容 |
| --- | --- | --- |
| `harness/.agents/` | `~/.agents/` | 技能及索引、参考资料、协作规则和许可 |
| `harness/.codex/` | `~/.codex/` | 主指令、角色和模型选择规则 |

`~` 代表用户主目录，在 Windows 上是 `%USERPROFILE%`。如果设置了 `CODEX_HOME`，把第二行的文件放到那里，并确认主指令里的 `../.agents/` 能找到技能目录。

遇到同名文件，先比较内容再合并。尤其要保留个人设置、各角色指定的模型和推理强度，以及已经装好的插件和其他技能。

Codex 用的是 `harness/.codex/AGENTS.md`。仓库根目录也有一份 `AGENTS.md`，那份写给维护 Praxis 的人。

## 检查安装结果

按默认路径安装后，应该能直接找到这两个文件。

- `~/.agents/skills/review/SKILL.md`
- `~/.codex/agents/reviewer.toml`

在你平时开发的项目里新开一个 Codex 会话，试试这句话。

```text
用 praxis-help 看看这个项目适合从哪儿入手，给我一句可以直接用的提问。你读的是哪份 CATALOG.md？
```

看一下回复里的路径是否指向刚装好的那份文件。如果 Codex 找不到技能，检查复制时有没有多套一层目录、有没有同名技能，以及技能是否已启用。

## 升级已有安装

把上次安装的版本和新版做个比较，就能看出 Praxis 改了哪些文件。再对照你电脑上的副本，逐个合并自己的修改。

技能有配套的参考文件和脚本，升级时一起复制。也记得更新技能目录、主指令、协作规则、角色和选模文件。项目文档里如果还用着旧技能名，一并替换。最后新开会话，按上面的方法再试一次。
