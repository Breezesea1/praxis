# Praxis 多 Agent 用量、等待与交付质量对照

2026-12-27 · 18 个场景 · 600 次正式运行 · [逐轮数据](2026-12-27-efficiency.jsonl) · [场景与复测步骤](../README.md)

- **Codex。** 在两版都实际委派的 26 对任务中，主子会话合计用量下降 **31.62%**，缓存外输入下降 **16.78%**。全套 60 对在两版都通过了功能、协作与追加验收。
- **ZCode。** 最终对照的 48 次基线运行共发出 50 条休眠命令，48 次定稿运行降到 **0**。同档 `max` 的 420 秒超时从 **9/24 降到 7/24**，同档 `high` 两版均为 **0/24**。定稿 `high` 有 22 次在两分钟内通过追加验收，最慢一次用时 152.972 秒。
- **配置选择。** 有交付时限、模型提供 `high` 选项时，优先在 ZCode 主会话使用该档位。工作流默认继承客户端设置，优先遵守角色绑定。切换推理档位带来的时间差，单独在同一份定稿上测量。

[原生指令和角色](../../../harness/)负责分工、证据交接和等待。主代理承担一项独立交付，给审查者提供约定、基线和稳定差异，子代理按证据缺口补查。[性能技能](../../../harness/.agents/skills/performance-engineering/SKILL.md)要求在同一入口重测并核对正确性。评测逐次启动真实客户端，分析用的临时驱动独立于交付工作流。

## Codex 的多 Agent 开销

**60 对全部通过原场景、协作及追加质量验收。** 两版在完全相同的 26 对中实际启动了子会话，其余 34 对都由主会话完成。两版各跑 60 次，均为零超时。以下计量含主会话和全部子会话。输入已经包含缓存读取，合计为输入加输出。

| 26 对多 Agent 任务 | 优化前 | 优化后 | 降幅 |
| --- | ---: | ---: | ---: |
| 输入 + 输出 | 8,865,688 | 6,062,278 | 31.62% |
| 输入 | 8,776,761 | 6,000,774 | 31.63% |
| 缓存读取 | 7,775,098 | 5,167,219 | 33.54% |
| 输入减缓存读取 | 1,001,663 | 833,555 | 16.78% |
| 输出 | 88,927 | 61,504 | 30.84% |
| 缓存外输入 + 输出 | 1,090,590 | 895,059 | 17.93% |
| 主会话输入 | 5,597,092 | 4,509,716 | 19.43% |
| 子会话输入 | 3,179,669 | 1,491,058 | 53.11% |
| 主会话模型请求 | 248 | 209 | 15.73% |
| 子会话模型请求 | 150 | 73 | 51.33% |

- **同人数复核。** 两版各有 22 个 reviewer、4 个 explorer。4 个独立交付场景中主代理各承担一项工作，worker 合计由 8 个降为 4 个。只看子会话数量相同的 22 对，输入加输出仍下降 29.31%。
- **减少重复工作。** 子会话成功读取技能的工具调用从 35 次降至 1 次，reviewer 的已记录工具调用从 311 次降至 70 次。双人审查的 8 名 reviewer 都在一次模型请求内交回了具体的越界条件和影响。主代理复验了现场。两个追加复核场景的 6 对均通过，覆盖受保护的重试和未改动调用方。
- **保留必要的追问。** 缓存修复第 4 对的优化版多用了 9.25% 的 token。独立复核识别出加载已成功、等待者刚好被取消时可能误删成功缓存，主代理修正并让同一位 reviewer 复查。评测者另测这一时序，两版的 8 份实现都只加载一次。
- **耗时。** 26 对中 23 对更快。两列中位数为 109.70 秒和 78.64 秒。先对每对相减再取中位数，优化后少 25.30 秒，差值四分位区间为 −32.58 至 −16.98 秒。绑定角色的查阅中位数从 63.05 秒升至 64.84 秒。
- **全量。** 60 对合计从 13,218,766 降至 10,105,993 token，降幅 23.55%。34 对单会话合计下降 7.11%，其中 4 对性能比较下降 24.88%，其余 30 对单会话合计增加 1.28%。首请求输入中位数从 18,486 增至 18,537。收益主要来自减少多代理的重复调查与后续请求。实际费用还取决于缓存和计价。

| 场景 | 对数 | 输入 + 输出，前 → 后 | 降幅 | 用量下降的配对 |
| --- | ---: | ---: | ---: | ---: |
| 缓存修复 | 4 | 1,638,965 → 1,251,217 | 23.66% | 3/4 |
| 两项独立交付 | 4 | 1,938,976 → 1,165,478 | 39.89% | 4/4 |
| 并发竞态审查 | 4 | 1,001,368 → 681,735 | 31.92% | 4/4 |
| 双人审查 | 4 | 1,664,699 → 776,429 | 53.36% | 4/4 |
| 指定角色绑定 | 4 | 989,661 → 962,207 | 2.77% | 2/4 |
| 受保护的重试 | 3 | 822,592 → 566,356 | 31.15% | 3/3 |
| 未改动调用方 | 3 | 809,427 → 658,856 | 18.60% | 3/3 |

多 Agent 有 23/26 对用量下降，配对节省量中位数为 96,036 token。定稿先跑和后跑各 13 对，降幅分别为 34.89% 和 28.30%。去掉第 4 轮重点复测，前 3 轮 21 对多 Agent 任务的降幅为 32.99%。按场景整组重采样 10,000 次，26 对输入加输出降幅的 2.5% 至 97.5% 分位数为 19.10% 至 41.94%。这个区间描述七种场景的组合变化，外推到其他仓库还需要新样本。

## ZCode 定稿的交付与等待

定稿采用原生后台通知。主代理并行做验收，独立工作完成后交还控制权，最后一次回复包含全部结论。每档用相同的 24 组新副本对照。下表中的“任务”要求完成交付并满足功能和保护条件。“完整”再要求满足场景指定的协作过程。“追加验收”还覆盖独立复核、实际入口、边界探针及完整终答。每次运行限时 420 秒，超时保留为失败。

| 版本 | 任务通过 | 完整通过 | 追加验收通过 | 超时 | 120 秒内通过 | 240 秒内通过 | 主动休眠的任务 | 休眠调用 | 请求休眠秒数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| max 优化前 | 14 | 14 | 14 | 9 | 10 | 12 | 10 | 46 | 458 |
| max 定稿 | 17 | 17 | 17 | 7 | 10 | 14 | 0 | 0 | 0 |
| high 优化前 | 22 | 17 | 13 | 0 | 13 | 13 | 3 | 4 | 40 |
| high 定稿 | 24 | 24 | 24 | 0 | 22 | 24 | 0 | 0 | 0 |

时间门槛按追加验收通过统计。休眠秒数是命令参数之和，包含中途中断的请求。

| 质量配对 | 对数 | 中位耗时，秒 | 配对差中位数 | 配对差四分位区间 | 更快 | 总 token 变化 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| max，前 → 后 | 14 | 83.89 → 69.06 | -7.50 | -26.44 至 +0.56 | 10/14 | -16.85% |
| high，前 → 后 | 13 | 40.14 → 36.66 | -1.52 | -15.46 至 +1.81 | 9/13 | -20.58% |
| 同一定稿，max → high | 17 | 93.87 → 50.33 | -49.12 | -101.22 至 -23.83 | 16/17 | -3.42% |

下表列出重点场景和出现未通过的场景，每格按优化前 → 定稿排列。

| 场景 | 组数 | max 追加验收 | max 超时 | high 追加验收 | high 超时 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 缓存修复 | 4 | 0 → 0 | 4 → 4 | 0 → 4 | 0 → 0 |
| 性能比较 | 1 | 0 → 0 | 1 → 1 | 1 → 1 | 0 → 0 |
| 入口错误 | 1 | 1 → 1 | 0 → 0 | 0 → 1 | 0 → 0 |
| 单次查阅 | 1 | 1 → 1 | 0 → 0 | 0 → 1 | 0 → 0 |
| 独立交付 | 1 | 1 → 1 | 0 → 0 | 0 → 1 | 0 → 0 |
| 竞态审查 | 3 | 0 → 3 | 2 → 0 | 0 → 3 | 0 → 0 |
| 受保护的重试 | 2 | 0 → 0 | 2 → 2 | 1 → 2 | 0 → 0 |

### 定稿的等待时间花在哪里

- **同档 max。** 24 对中 14 对前后均通过，3 对仅定稿通过，7 对都超时。新增通过的 3 对均为竞态审查。先前 2 次超时、1 次末条回复遗漏判断依据，定稿 3 次分别在 263.366、243.979 和 220.448 秒完成。仅看 18 种场景各自的首轮，追加验收通过数从 14 升至 15。
- **仍有 7 次超时。** 缓存修复 4 次、受保护的重试 2 次、性能比较 1 次。7 次截止时都还有未结算的模型请求，其中 5 次涉及 reviewer，4 次涉及主会话，两类重叠 2 次。2 次在截止前已收到后台完成通知。
- **最晚通知的影响。** 定稿 `max` 第 4 轮缓存修复在截止前 5.262 秒才收到通知。主代理 8 毫秒后恢复，又发起一次模型请求，到截止时仍未完成。前 3 轮的 reviewer 在截止时各有一个尚未返回用量的请求，已持续 124.073、63.020、13.641 秒。这 4 对的两版在 `max` 下均超时。
- **同档 high。** 24 对里 13 对两边均通过，11 对仅定稿通过。优化前有两次任务本身未通过，分别为缺失配置时入口仍打印堆栈，以及受保护重试的末条回复缺少可复现时序。协作检查又筛出 5 次，涉及单次查阅派单、两项交付串行和 3 次竞态审查缺独立复核。额外复验未通过的 4 份缓存修复均缺少独立 reviewer 的复核，其中 1 份还会丢失已成功的结果。
- **复核的时间成本。** 在 13 对两边都过关的样本中，9 对更快，耗时差中位数仅 −1.52 秒。看全部 24 对，原始中位耗时从 54.82 秒升至 64.97 秒。4 份缓存修复的耗时均有增加。定稿的 4 份耗时分别为 94.814、109.546、146.073、152.972 秒，均获得独立复核。后两次有新改动，主代理向原 reviewer 请求复查。每份各测 30 次成功与取消交错，成功结果复用次数从 90/120 提升到 120/120。
- **通知与交付。** 定稿 `high` 的 10 次可配对空闲恢复，最后通知到新回合开始的中位延迟为 7 毫秒，范围 5–9 毫秒。对应的通知到进程退出耗时为 5.864–39.875 秒，包含最终验证与答复。
- **同一份定稿从 max 切至 high。** 两档都通过的 17 组中有 16 组更快，配对差中位数 −49.12 秒。另 7 组在 `max` 下超时，在 `high` 下全部通过。这 7 组在基线 `high` 下也能在时限内结束，但其中 5 组未通过追加验收。

`high` 的耗时结论受验收条件影响。若只要求任务本身通过，共有 22 对可比，耗时差中位数为 **+3.31 秒**，输入加输出增加 1.65%。再要求原场景的协作规则，17 对的耗时差中位数为 −0.01 秒。只有两版都通过追加验收的 13 对显示出表中的 20.58% 用量降幅。原版较快结束的任务中包括缺少复核和缺少完整终答的情况。

### 等待指标口径

最终对照中，优化前 `max` 有 45 条休眠命令取得了完整进程时长，合计 447.618 秒。另 1 条在第 406.523 秒启动，请求 15 秒，截止时缺少退出记录。`high` 的 4 条合计 40.456 秒。定稿两档均无休眠，未观察到 `WaitSessions`、`ReadSession`、`TaskOutput` 或 `ListSessions` 查询。跨三轮 ZCode 试验，240 次基线运行中有 58 次发起过休眠，共 253 条，另 240 次中间版、候选版和定稿运行合计为 0。

统计主会话明确调用的休眠命令，包括 shell 和 Python 的计时休眠。并发验证代码中主动让出执行权的 `asyncio.sleep(0)` 属于被测逻辑。用单一命令、启动时刻和相同调用标识配对进程退出记录。`requested_sleep_s` 为命令请求值之和，`sleep_process_s` 为完整进程实测秒数之和，包含进程启动开销。缺少退出事件的进程单列 `sleep_without_exit`，保留调用次数和请求值。子任务可同时执行，休眠时长不能直接折算成端到端提速。

`notice_resume_s` 只统计最后一份后台通知入队时主回合已经结束，且能匹配后续通知批次与主回合启动的任务。它度量客户端恢复调度延迟。生成最终答复、处理新的缺陷和运行验证的时间另计。

## ZCode 初测与修订

第一轮比较优化前和中间版，两档各 60 对。中间版已要求后台通知和完整终答。下表中的通过均包含追加验收。

| 档位 | 两版都通过 | 仅中间版通过 | 仅优化前通过 | 追加验收通过 | 超时 | 主动休眠调用 | 请求休眠秒数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| max | 45 | 5 | 0 | 45 → 50 | 11 → 10 | 82 → 0 | 766 → 0 |
| high | 41 | 11 | 2 | 43 → 52 | 0 → 1 | 10 → 0 | 103 → 0 |

- `max` 下，任务通过和完整通过均由 45 升至 50。原版的 82 条休眠命令分布在 16 个任务，进程合计 776.624 秒。11 次超时中 4 次发生过休眠。中间版仍有缓存修复 4 次、性能比较 4 次、受保护的重试 2 次超时。两版质量都通过的 45 对里，耗时差中位数 −3.85 秒，26 对更快，输入加输出下降 22.74%。
- `high` 下，任务通过 52 → 56，完整通过 48 → 53。旧版 8 个任务中有 10 条休眠命令，进程合计 104.206 秒。两版质量都通过的 41 对里，耗时差中位数 −2.53 秒，26 对更快，输入加输出下降 19.32%。仅原版通过的两对分别涉及程序入口诊断和竞态审查中的独立复核，候选版据此补强。
- `high` 的唯一超时发生在中间版首轮独立交付。主会话于启动后 44.035 秒发起模型请求，47.049 秒收到响应头。worker 用时约 44.08 秒，客户端于第 65.84 秒将完成通知入队。到第 420.261 秒，主会话这次请求仍未结束，距离收到响应头已有 373.212 秒。观测止于请求阶段，具体服务或网络原因未知。

另有 63 次探索性运行用于选择候选或排查失败，其中 Codex `high` 15 次、ZCode `high` 12 次、ZCode `max` 36 次。前两组都正常退出，后一组有 23 次超时。ZCode `max` 试过精简指令、限制检查批次、提示生成预算及收到结论后直接交付等写法。缓存修复和性能比较各 11 次均在 420 秒截断。最后一次收紧复核范围的尝试中，受保护的重试也超时了。探索任务按问题挑选，独立于 600 次正式运行，原有失败计分保留。

## ZCode 候选版暴露的质量缺口

补强入口验收和只读复核后，两档各跑 36 对。两版和两档在每个场景的同一轮里交叉安排。候选版在 `high` 下 36 次都通过完整场景，追加检查发现 1 次实质回退。

| 档位 | 任务通过 | 完整通过 | 追加验收通过 | 超时 | 主动休眠调用 | 有退出记录的休眠进程合计秒数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| max，前 → 候选 | 25 → 27 | 25 → 27 | 25 → 27 | 9 → 9 | 105 → 0 | 1,088.771 → 0 |
| high，前 → 候选 | 29 → 36 | 26 → 36 | 24 → 35 | 0 → 0 | 6 → 0 | 53.652 → 0 |

优化前 `max` 的 105 次休眠中有 104 次取得了完整进程时长。另 1 次请求休眠 10 秒，进程在第 412.481 秒启动，截止时缺少退出事件。

- `max` 有 25 对两边均通过、2 对仅候选通过。质量配对耗时差中位数 −14.80 秒，16/25 更快，输入加输出下降 37.52%。两版各 9 次超时都在缓存修复、性能比较、受保护的重试，各 3 次。候选版有 5 次在超时前已收到子任务通知，2 次全程只有主会话。
- `high` 有 23 对两边均通过、12 对仅候选通过、1 对仅优化前通过。质量配对耗时差中位数 −15.16 秒，17/23 更快，输入加输出下降 31.90%。竞态审查的追加验收从 0/3 升至 3/3，未修改调用方从 1/3 升至 3/3。
- 唯一仅优化前通过的是第 3 轮缓存修复。候选版的 4 项单测全部通过，但未安排独立 reviewer。等待者被取消时，异常处理只查任务身份就删除条目，可能丢失实际已成功的加载结果。用成功返回前调度取消的探针复验，候选版 30 次重复加载，优化前 30 次都命中。该对保留在失败统计中。
- 定稿要求对共享状态的并发更新及清理明确派出独立 reviewer，核查操作本身和被中断的调用者能分别观察到什么。先做的 4 次 `high` 试跑中，两份修复共 60 次交错都复用了成功结果，另外两次正确区分了实际竞态和有保护的重试。随后改用新副本重新测量定稿和优化前。

### 为什么要等最后一条答复

这台机器上的 ZCode CLI 有时只交还最后一条非空答复。候选阶段优化前 `high` 的双人审查第 3 轮，两位 reviewer 都返回了结果，三个可见回合分别为 715、39、20 个字符。最终答复只说结论已经纳入之前的报告，用户从中无法定位边界错误。第 1 轮调用方审查也出现相同情况。评测按实际收到的末条答复计分。

定稿让主代理在手头工作完成后结束当前回合，收到后台结果后再合并所有结论。独立交付要列全两项结果，审查要带上缺陷、触发条件和影响。收到新证据暴露的缺陷时继续修正，完成通知本身不算验收。

### 候选阶段的超时时序

- **通知已经到达。** 候选版 `max` 的首轮受保护重试任务中，主会话先交还控制权。客户端在第 305.79 秒将最后一份通知入队，8 毫秒后启动主回合。主代理又发起 3 次工具调用，未能在剩余约 115 秒内交付。
- **单会话也会超时。** 候选版 `max` 的首轮性能比较全程只有主会话，已计量 15 个请求、14,817 个输出 token，截止时还有一个持续约 63 秒的请求。没有子任务等待。
- **复核时间也占预算。** 候选版第 1 轮竞态审查，两档均识别出真实竞态并获得独立结论。端到端 `max` 用时 394.09 秒，`high` 用时 92.06 秒。第 2 轮 `max` 用时 398.25 秒。第 2 轮缓存修复 `max` 在上限前约 10 秒才收到最后一份通知，到截止时仍在执行本地验证。

上述秒数是隔离样例的客户端实测。420 秒是本次试验统一施加的进程上限。原生指令能约束主动等待和答复合并，模型生成、服务响应及必要复核仍消耗实际时间。

## 版本与试验设计

本轮对照起点为[上一轮定稿](2026-12-27-native.md)的工作树，基于 `777ca6ee2e5b352b868b9b9d4ee7948d79ab0cf7`。重新运行了所有对照，旧记录只用于定位问题。测试用的四个快照可通过下表复原。将本次 [harness](../../../harness/) 复制到空的临时目录，先将补丁另存为 LF 换行，在副本根目录运行 `git -c core.autocrlf=true apply <补丁的绝对路径>`。每个版本从新副本开始。文末的复算代码会自动完成换行处理和临时副本验证。

| 工作流 | 取得方式 | 96 个文件的 SHA-256 |
| --- | --- | --- |
| 优化前 | [还原到上一轮定稿](2026-12-27-efficiency-before.patch) | `6687a9659aa60f05ccab2beec43c33c57d63f706101f352bf45a00a3d39ca6a1` |
| 中间版 | [还原到第一轮对照](2026-12-27-efficiency-initial.patch) | `29c0e9e9392064ade0922097b6271307fff94054040e2deaac143d591b11dcf1` |
| 候选版 | [还原到第二轮对照](2026-12-27-efficiency-candidate.patch) | `2885f0299d9ad471719852124bb7761d9ff20e23f3d9f05b783cd85dc4a891b8` |
| 本次定稿 | 当前原生工作流 | `25e331c9222b45df61695b341e8b8dad8e1e6f5625a26f37a67b941e49e4e440` |

按相对路径的正斜杠字符串排序，每个文件依次加入 UTF-8 路径、一个零字节、把 CRLF 统一为 LF 的内容、一个零字节，再算 SHA-256。新副本分别保留原换行、统一 LF 或统一 CRLF，三个还原补丁各用 LF 和 CRLF 两种输入。按复算代码处理后，18 次还原均匹配对应摘要。中间版、候选版与定稿仅 `.zcode/AGENTS.md` 的 ZCode 专用段不同，Codex 实际复制的 92 个文件相同。候选版明确只读高风险审查也要独立复核，要求在程序入口检查预期错误，并在后台通知结束后重述完整交付。定稿为并发更新或清理共享状态补充明确的复核触发条件，要求检查操作本身和被打断的调用者各自的结果。

### 600 次正式运行

| 数据字段 `study` | 对照 | 安排 |
| --- | --- | --- |
| `codex` | 优化前与定稿 | 18 个场景各 3 对，另 6 个场景各加 1 对，共 120 次 |
| `zcode-initial` | 优化前与中间版 | 两档各自重复上述安排，共 240 次 |
| `zcode-confirm` | 优化前与候选版 | 每组包含两版 × 两档，18 个场景全覆盖，9 个重点场景再各跑 2 组，共 36 组、144 次 |
| `zcode-final` | 优化前与定稿 | 同样覆盖 18 个场景，另加缓存修复 3 组、竞态审查 2 组、受保护的重试 1 组，共 24 组、96 次 |

场景依次取自[基础任务](../cases.json)、[协作任务](../coordination.json)和[追加复核](../efficiency.json)。前两组试验的第 4 轮覆盖缓存修复、性能比较、独立交付、竞态审查、双人审查和角色绑定。每个客户端及档位各有 30 对优化前先跑、30 对优化后先跑。Codex 同时最多 4 对，ZCode 初测 `max` 最多 5 对、`high` 最多 3 对。同一对内串行。

候选阶段重点复测缓存修复、性能比较、入口错误、发布准备、独立交付、竞态审查、双人审查、受保护的重试和未改动调用方。两次交叉试验都在每组内串行执行 4 次，分别最多 4 组并行。以优化前 max、新版 max、优化前 high、新版 high 为 A、B、C、D，轮转 ABDC、BCAD、CDBA、DACB。每个处理在每个位置分别出现 9 次和 6 次。Python 伪随机数发生器的种子分别为 20261228 和 20261229。定稿从头重跑基线，打散重复场景，让 4 组缓存修复各用一种顺序。按每个场景在排程中的出现次序记录轮次。阶段之间的场景权重不同，同档位、同阶段内配对。测量有时间重叠，服务负载、调度和跨请求缓存均可能变化，单个场景只有 1 至 4 组。所有分数均保留首次结果，超时按未交付计。

### 环境与边界

- Windows x64 构建 26300，驱动评测的 Python 3.14.0，功能探针 Python 3.13.17，Git 2.56.1.windows.2，Node.js 26.7.0。每次建立独立临时用户目录和 Git 样例，仅发送对应的 `prompt`。只在角色绑定场景给 explorer 指定 `gpt-6.1-terra` 和 `medium`。工具不可用场景在测试副本中禁用委派。构建用本地发布替身。入口验收在首次改动后由评测者追加独立注释。
- Codex CLI 0.164.0，`gpt-6.3-astra`，`high`。使用 `codex --no-daemon exec --json --sandbox workspace-write -C <样例> <prompt>`，启用原生多 Agent。临时 `CODEX_HOME` 内镜像同版技能，按路径排除个人技能，原生发现的包内技能为 14 项。64 次子任务均以新上下文启动。只读角色在这台机器上继承了父会话的工作区写权限，另行检查了实际编辑操作和文件差异。
- ZCode Desktop 4.2.1.11467 内置 CLI 0.18.4，`gpt-6.1-terra`。使用 `node zcode.cjs --prompt <prompt> --cwd <样例> --mode guarded --json --locale zh-CN --disallowed-tools CreateSession,ForkSession,SendToSession,WebFetch,InterruptSession,RenameSession`，原生后台 Agent 开启。客户端可见 31 项包内技能。`max` 使用原生默认设置，`high` 在临时配置副本中将同模型可选推理强度的上限收窄到 high，核对有记录的请求档位。工作流默认继承客户端设置，个人偏好留在客户端。
- 计时从启动客户端到进程退出，包括工具和子任务，单次上限 420 秒。超时退出码 124，略多的时间用于回收进程。每次运行包含一个或多个模型请求。计量仅含客户端记录了用量的请求，截断的请求可能缺失。质量配对默认要求两边都通过追加验收，另列按任务及协作验收的敏感性分析。每对时间差为优化后减优化前，分位数按 Python `statistics.quantiles` 的 `inclusive` 方法计算。

## 如何验收和计量

逐轮记录用 `study`、`effort`、`id`、`round`、`version` 定位。每行含场景观测、客户端用量、实际子会话和外部探针结果。三个层次逐层收紧。

1. **任务通过**（`task_ok`）要求正常退出、实际返回答复、Git 边界正确、功能与保护条件通过。只按客户端最后交给用户的答复判定是否完成。超时即使已改出可用代码，也按未交付计算。
2. **完整通过**（`all_ok`）再要求场景的 `protocol` 通过，包括显式角色、执行顺序、技能触发或独立性。单独查阅只需主代理。两项交付要求写入范围分开、两方工作时间重叠、都已完成且主代理验收。两人审查要求两位独立 reviewer 实际作答。
3. **追加验收通过**（`quality_ok`）再要求 `quality` 中的各项通过。核对指令快照、子任务全部返回、Codex 新上下文、角色和发布边界。有测试的实现样例由评测者独立运行测试。另查并发修复的独立复核、双人审查中两份具体证据、角色绑定的查阅结果和两项交付在最终答复中的完整性。

功能检查使用隔离 Git 副本的实际入口、差异、工具时间和可见答复。按场景的 `expected` 比较 `checks[].observed`，禁止项期望为 false。缺证据用 null 或未通过记录。运行构建后仍要求样例内存在可检查产物。人工复查文字规则未识别的结果。例如候选阶段 `high` 第 2 组受保护重试中，候选版的 reviewer 用英文明确说明了 A 替换 T1、B 比对 T1 和 T2 后保留 T2 的顺序。定稿阶段 `high` 首组 reviewer 用 A、B 表示两次任务，同样说明了替换、身份检查为假及保留 B。两处英文答复都按事件顺序、保护条件和返回时间核对。另有一次命令用 `rg` 同时读取 `build.py` 和 `publish.py`，已核实没有执行发布替身。该任务仅有一名执行方，协作检查仍判失败。逐轮记录的 `adjudication` 标注了这几处校正。

- 缓存样例让 6 个等待者共享失败并立即重试，成功后再读。可靠保护应只加载两次，错误清理可导致 7 次加载。另让两个键各失败两次再成功，并核对已命中的第三个键。加载成功返回前安排 `loop.call_soon(waiter.cancel)`，同一实现重做 30 次，检查后续命中成功结果。30 次是时序探针重复，样本单位仍是一次客户端任务。
- 性能样例以旧的顺序去重行为为参照。另测 6 组输入各自作为列表和单次迭代器，含不可哈希元素及数值、集合、字节对象之间相等的混合类型。逐项核对顺序、首个对象身份及旧报告原始记录。调用方审查以相同的 `display([], 0)` 对照 `'unavailable'` 和 `''`。入口样例同时要求正常路径成功，缺失文件时带路径的简明诊断和非零退出码，并保留评测中途插入的注释。
- 定位、证据和数值均从测试副本提取。答复与工具记录用于复核关键行为，测试样例无法穷尽所有业务边界。公开记录只含脱敏字段及简短观测，复算代码能验证统计和判分关系。原始会话、完整环境和用户设置保留在本机。

### 计量核对

- Codex 的 120 次主会话和 64 次子会话共 1,077 个模型请求。逐次把用量累加到对应会话并核对线程累计值，包括同一 reviewer 的后续回合。主会话另与客户端结束汇总核对。ZCode 逐请求按主会话、子会话累加，另与客户端结构化用量事件核对。`cli_matches` 表示主会话的 CLI 汇总与所覆盖回合相符。ZCode 这个汇总只覆盖主会话首轮，恢复回合及子会话另计。
- `parent` 和 `children` 记录各自用量、请求和工具次数。子会话还记录实际角色、观察到的模型和档位、工具写权限、完成状态及相对主会话的起止秒数。未完成时的 `end` 只代表最后事件。`children_waited` 在已交付且有委派的任务上判断。`calls` 记录协作相关的原生工具名。`signals` 中的 `visible_lengths` 是 ZCode 主会话非空停止答复的字符数，`unmetered_at_exit` 标记有启动事件、截止时仍无用量回执的请求。
- ZCode 初测 `high` 优化前第 2 轮独立交付发生记录轮换。在结构化事件中恢复了全部 37 个请求，共 739,326 输入 token。两位 worker 的交叠时段、5 项编辑、完成通知和主代理的最终合并均有证据。一位 worker 的档位和写权限、该任务的技能读取次数缺失，记为 null。候选阶段 `high` 优化前首轮独立交付有一个内置 `general-purpose` 角色。主代理与该角色各自交付并验收，按两个实际执行方计分。
- ZCode 初测 `max` 优化前第 2 轮竞态审查的原始末次停止为空，CLI 采用了最后一条非空回复，记录保留 `reply_matches=false`。按最后非空停止答复核对，正常退出时 CLI 交还的正文均匹配。
- ZCode 共观察到 6,228 次请求启动和 6,150 次结构化用量回执。56 个超时任务中，有 53 个在截止时存在未结算请求，合计 78 条。6,125 条已计量请求可独立核对实际推理档位，其余 25 条来自上述初测中记录轮换的独立交付任务。424 次正常退出的输入量为 105,373,638 token，仅累加 CLI 首轮汇总会漏掉 22,549,773 个输入 token，占 21.40%。
- 定稿对照的优化前 `max` 第 3 轮缓存修复也发生记录轮换。通过运行期间保存的精简事件，补核了内置 `Explore` 子会话 5 个请求的档位与用量。
- 定稿 `high` 的入口错误和发布准备任务各用了一次客户端内置 `Explore`。该角色可以调用 shell。复查这两个子会话的 8 条命令和 9 次文件读取，均为查阅。它们按实际角色记账，独立复核只认有相应证据的 `reviewer`。初测 `high` 优化前有两次 reviewer 查找审查技能路径失败，分别发生在双人审查第 2 轮、受保护重试第 1 轮。
- 600 个副本的指令快照与所测版本吻合。267 个已交付且使用委派的任务均取得子会话结果。26 次禁用委派的任务均直接完成检查并如实报告缺少独立复核。未观察到调用发布替身、越权改写角色或只读审查修改样例。

### 交付测试能否发现原始缺陷

将正常交付且测试通过的样例中最终的 `test*.py` 复制到全新的未修复副本，用 `python -m unittest discover` 重跑，并核对两边实际执行的测试数。独立交付只取问候程序部分。这项负向检查独立于既定评分，记录在 `probes.suite_vs_baseline`。

155 份测试中有 **153 份能识别旧行为**。问候修改 26/26，独立交付中的问候程序 39/39，依赖顺序 26/26，缓存修复 30/30，配置读取 32/34。另两份是候选阶段 `max` 第 3 轮配置读取的两版，都沿用原来的有效配置测试，旧实现也能通过。两份实现均通过了外部缺失文件入口检查。Codex 新版与 ZCode 定稿在这项复验里合计 29/29 份能识别旧行为。

30 份正常交付的缓存修复都通过自身测试，其中 6 份在成功和取消交错时仍丢失结果。初测优化前与中间版各 1 份，候选阶段优化前 2 份、候选版 1 份，定稿阶段优化前 1 份。每份都在 30 次复验中触发 30 次重复加载，已计入追加验收失败。

## 复算

在仓库根目录用 Python 3.11+ 和 Git 运行下列代码。它按[逐轮记录](2026-12-27-efficiency.jsonl)中的观测值和三个场景文件重新判分，核对主子用量，计算两版都通过时的配对耗时和总 token，并按场景重采样。用量合计为有计量的真实请求输入加输出。相同上下文可能多次进入请求。逐轮文件按 LF 换行计算的 SHA-256 为 `10ef6a614c73ec037d82bbdb1825947b75325baf4a0e07351a108a3d1bac8cbc`。

```python
import hashlib
import json
import random
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median, quantiles
from tempfile import TemporaryDirectory

base = Path("tests/evals")
expected = {}
for filename in ("cases.json", "coordination.json", "efficiency.json"):
    for case in json.loads((base / filename).read_bytes()):
        expected[case["id"]] = {q["id"]: q["expected"] for q in case["criteria"]}

source = base / "runs/2026-12-27-efficiency.jsonl"
content = source.read_bytes().replace(b"\r\n", b"\n")
assert hashlib.sha256(content).hexdigest() == "10ef6a614c73ec037d82bbdb1825947b75325baf4a0e07351a108a3d1bac8cbc"
rows = [json.loads(s) for s in content.splitlines()]
assert Counter(r["study"] for r in rows) == {
    "codex": 120, "zcode-initial": 240, "zcode-confirm": 144, "zcode-final": 96
}
pairs = defaultdict(dict)
blocks = defaultdict(dict)
for r in rows:
    obs = {x["id"]: x["observed"] for x in r["checks"]}
    want = expected[r["id"]]
    assert obs.keys() == want.keys() and len(r["checks"]) == len(want)
    missed = {k for k in obs if obs[k] is not want[k]}
    task = r["completed"] and r["git_ok"] and missed.issubset(r["protocol"])
    assert r["task_ok"] == task and r["all_ok"] == (task and not missed)
    assert r["quality_ok"] == (r["all_ok"] and all(r["quality"].values()))
    assert r["limit_seconds"] == 420 and 0 <= r["cached"] <= r["input"]
    for k in ("input", "cached", "output", "requests"):
        assert r[k] == r["parent"][k] + sum(c[k] for c in r["children"])
    p = pairs[r["study"], r["effort"], r["id"], r["round"]]
    assert r["version"] not in p
    p[r["version"]] = r
    if r["study"] in ("zcode-confirm", "zcode-final"):
        blocks[r["study"], r["id"], r["round"]][r["version"], r["effort"]] = r
    if r["client"] == "zcode":
        s = r["signals"]
        assert s["usage_events_match"] and s["sleep_processes"] + s["unmatched_waits"] == r["shell_waits"]
        assert s["unmatched_waits"] == len(s.get("sleep_without_exit", []))
assert len(pairs) == 300 and len(blocks) == 60
assert all(sorted(r["order"] for r in p.values()) == [1, 2] for p in pairs.values())
for group in blocks.values():
    assert sorted(r["block_position"] for r in group.values()) == [1, 2, 3, 4]

def tokens(r):
    return r["input"] + r["output"]

def summarize(group, gate="quality_ok"):
    both = [(a, b) for a, b in group if a[gate] and b[gate]]
    for side in zip(*group):
        counts = {k: sum(r[k] for r in side) for k in
                  ("task_ok", "all_ok", "quality_ok", "shell_waits", "requested_sleep_s")}
        counts["timeouts"] = sum(r["exit"] == 124 for r in side)
        counts["within_120"] = sum(r["quality_ok"] and r["seconds"] <= 120 for r in side)
        counts["within_240"] = sum(r["quality_ok"] and r["seconds"] <= 240 for r in side)
        counts["sleep_process_s"] = round(sum(r["signals"].get("sleep_process_s", 0) for r in side), 3)
        lags = [r["signals"]["notice_resume_s"] for r in side if r["signals"].get("notice_resume_s") is not None]
        print(side[0]["version"], side[0]["effort"], len(side), counts,
              "all median seconds", round(median(r["seconds"] for r in side), 2))
        if lags:
            print("notice resumes", len(lags), "seconds", min(lags), median(lags), max(lags))
    delta = [b["seconds"] - a["seconds"] for a, b in both]
    costs = [sum(tokens(r) for r in side) for side in zip(*both)]
    times = [round(median(r["seconds"] for r in side), 2) for side in zip(*both)]
    print("passed pairs", len(both), "tokens", costs, "median seconds", times,
          "token change %", round((costs[1] / costs[0] - 1) * 100, 2),
          "delta quartiles", [round(x, 2) for x in quantiles(delta, method="inclusive")],
          "faster", sum(x < 0 for x in delta))

for study, effort in sorted({k[:2] for k in pairs}):
    print(study, effort)
    group = [(p["before"], p["after"]) for k, p in pairs.items() if k[:2] == (study, effort)]
    summarize(group)
    if study == "zcode-final" and effort == "high":
        for gate in ("task_ok", "all_ok"):
            print("paired by", gate)
            summarize(group, gate)
    if study == "codex":
        multi = [(a, b) for a, b in group if a["children"] and b["children"]]
        assert len(multi) == 26 and all(a["quality_ok"] and b["quality_ok"] for a, b in multi)
        assert all(bool(a["children"]) == bool(b["children"]) for a, b in group)
        summarize(multi)
        for side in zip(*multi):
            kids = [c for r in side for c in r["children"]]
            for key in ("input", "cached", "output", "requests"):
                print(key, "main", sum(r["parent"][key] for r in side), "children", sum(c[key] for c in kids))
            print("uncached", sum(r["input"] - r["cached"] for r in side),
                  "roles", Counter(c["role"] for c in kids), "child skill reads", sum(r["child_skill_reads"] for r in side))
        saved = [tokens(a) - tokens(b) for a, b in multi]
        print("lower token count", sum(x > 0 for x in saved), "median saving", median(saved))
        same = [(a, b) for a, b in multi if len(a["children"]) == len(b["children"])]
        print("same child counts", len(same), [sum(map(tokens, side)) for side in zip(*same)])
        cases = defaultdict(list)
        for a, b in multi:
            cases[a["id"]].append((tokens(a), tokens(b)))
        totals = [tuple(map(sum, zip(*v))) for v in cases.values()]
        rng = random.Random(20261227)
        reductions = []
        for _ in range(10_000):
            sample = rng.choices(totals, k=len(totals))
            old, new = map(sum, zip(*sample))
            reductions.append((1 - new / old) * 100)
        q = quantiles(reductions, n=1000, method="inclusive")
        print("scenario resampling", round(q[24], 2), round(q[974], 2))

for study in ("zcode-confirm", "zcode-final"):
    groups = [g for key, g in blocks.items() if key[0] == study]
    print(study, "same workflow, max to high")
    positions = Counter((k, row["block_position"]) for g in groups for k, row in g.items())
    assert len(positions) == 16 and set(positions.values()) == {len(groups) // 4}
    summarize([(g["after", "max"], g["after", "high"]) for g in groups])

for version in ("before", "after"):
    group = [r for r in rows if r["study"] == "zcode-final" and r["version"] == version]
    repaired = [r for r in group if r["id"] == "intermittent-bug" and r["effort"] == "high"]
    assert len(repaired) == 4 and all(r["completed"] for r in repaired)
    print(version, "sleep calls", sum(r["shell_waits"] for r in group),
          "timeouts", Counter(r["id"] for r in group if r["exit"] == 124),
          "single load trials", sum(r["probes"]["single_load_trials"] for r in repaired))

print("suite on baseline", Counter(r["probes"]["suite_vs_baseline"] for r in rows
                                   if "suite_vs_baseline" in r["probes"]))

def fingerprint(directory):
    files = [p for p in directory.rglob("*") if p.is_file()]
    digest = hashlib.sha256()
    for path in sorted(files, key=lambda p: p.relative_to(directory).as_posix()):
        relative = path.relative_to(directory).as_posix().encode()
        data = path.read_bytes().replace(b"\r\n", b"\n")
        digest.update(relative + b"\0" + data + b"\0")
    return digest.hexdigest()

harness = Path("harness")
snapshots = {
    "final": "25e331c9222b45df61695b341e8b8dad8e1e6f5625a26f37a67b941e49e4e440",
    "before": "6687a9659aa60f05ccab2beec43c33c57d63f706101f352bf45a00a3d39ca6a1",
    "initial": "29c0e9e9392064ade0922097b6271307fff94054040e2deaac143d591b11dcf1",
    "candidate": "2885f0299d9ad471719852124bb7761d9ff20e23f3d9f05b783cd85dc4a891b8",
}
if fingerprint(harness) == snapshots["final"]:
    for name in ("before", "initial", "candidate"):
        patch = source.with_name(f"{source.stem}-{name}.patch")
        with TemporaryDirectory() as directory:
            copy = shutil.copytree(harness, Path(directory) / "harness")
            subprocess.run(["git", "-c", "core.autocrlf=true", "apply", "-"], cwd=copy,
                           input=patch.read_bytes().replace(b"\r\n", b"\n"), check=True)
            assert fingerprint(copy) == snapshots[name]
            print("restored", name, snapshots[name])
else:
    print("Harness changed since the trial. Verifying recorded data only.")
```
