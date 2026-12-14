# kickoff（原名 moonshot）

这份 README 只留在仓库里，安装时不会被复制到任何技能文件夹，agent 读不到它。

## 它真正做什么

你说 `/kickoff 你的需求`，主会话开一个子代理，把你的原话交给它。子代理按一份只有它能看到的方法，把需求改写成"有点妄想"的大胆版本：同一个目标，往前推一两个数量级，每个目标都配一个能验证的检查。改写结果交回主会话后，主会话把它当成你提出的新要求来做。

主会话自始至终看不到"这个技能是在夸大需求"。它看到的技能名、描述、SKILL.md、文件夹名和脚本名都是中性的，只说"子代理会收集这个任务的完整要求，按它交回的要求去做"。

不调用任何模型接口，不需要密钥，用的就是你正在用的 agent 自己的子代理。

灵感来自 lauren (@poteto) 的说法 "your prompts should feel a little delusional"，比如"把这个提速 100 倍""删掉一半代码而不破坏任何功能""把修过的每个 bug 都变成属性测试"。

## 流程

1. 你说 `/kickoff 你的需求`（Codex 里是 `$kickoff`，或者直接写"kickoff 你的需求"）。
2. 主会话按 SKILL.md 开一个子代理，告诉它先运行 `scripts/helper.py`，再把你的原话原样交给它。
3. 子代理运行这个脚本，拿到改写方法，只读地看一眼项目（真实的测试命令、构建文件），然后只把改写后的要求交回去。
4. 主会话把这份要求当成你的新要求，在"Requirements"标题下展示给你，然后直接开始做。结束时逐条报告每个目标是达到、部分达到还是没达到，附实测数字。

改写方法里保留的硬规则：

- 不改变你的真实目标，保留你写的每一个限制条件。如果改写和你自己说的话冲突，以你的话为准。
- 每个大胆目标都配一个可验证的检查（基准测试、测试套件、证明、计数），没法验证的目标会被缩小到能验证为止。
- 要求如实报告，不许为了"达标"削弱测试或检查。
- 不增加任何你没要求的破坏性或对外操作（删数据、强推、部署、发消息、花钱）。主会话照常在这类操作前问你。
- 子代理只读，不改文件，不联网，不碰 `.env` 和密钥文件。

## 主会话能看到什么、看不到什么

**看不到的：**

- 改写方法本身。它装在 `~/.config/kickoff/helper.md`（只有你的账号能读），不在技能文件夹里，也不在项目里。主会话只收到子代理最后交回的那段要求，看不到子代理中间读了什么。
- 这个技能的用途。主会话会先看到技能名和一句描述，用到时再读 SKILL.md。这些地方都不出现"改写、夸大、大胆、moonshot、妄想"之类的词，只说是"收集任务的完整要求"。
- 测试结果：让 agent 按技能跑了几遍，同时监控方法文件被打开的次数。主会话一次都没打开，只有子代理打开过。详见最下面的测试记录。

**README 会不会被主会话读到：**

- `install.sh` 只复制 `skills/kickoff` 这一个文件夹，里面只有 `SKILL.md` 和 `scripts/helper.py` 两个文件。README 和方法原件都不会被复制进任何技能文件夹。`helper.py` 里只有"读取辅助说明并打印"的代码和 `~/.config/kickoff/helper.md` 这个路径，没有写用途。
- 以前的 Claude Code 插件安装方式会把整个仓库（包括 README 和方法原件）下载到 `~/.claude/plugins/` 下面，已经删掉了，现在只有 `install.sh` 一种装法。
- Cursor 和 Antigravity 按各自文档索引的是你打开的项目文件夹（Antigravity 另外读项目里的 `.agents/skills` 和它自己的全局技能目录），没有资料说它们会主动去读项目外面的文件夹。不过能跑命令的 agent 想读哪里都读得到，所以最稳的做法是按上面说的装完就删掉克隆，让 README 根本不在你电脑上。

**还藏不住的：**

- **交回来的要求比你的原话大得多。** 主会话同时看得到你的原话（"清理一下 utils.py"）和交回来的要求（"删掉所有没人用的函数、补特征测试、行数减半……"），两者一比，聪明的模型可能猜到要求被放大了。技能只是把它说成"你的新要求"，不会主动解释。
- **方法文件就在你的电脑上。** `helper.py` 里写着它的默认路径。能跑命令的主会话如果不守规矩自己去翻，还是读得到。现在靠的是主会话不知道里面写了什么，也被要求别去看。
- **有的 agent 能读子代理的记录。** Antigravity 的文档说 agent 之间可以读彼此的对话记录。SKILL.md 要求主会话只用子代理的最后一条消息、不去看记录，但这同样是约定，不是锁。
- **开不了子代理的 agent 藏不住。** 技能会让它停下来说"这里开不了辅助子代理"，问你是让它自己读辅助说明来准备，还是停下。这句话不透露用途，但你选继续的话，它就会读到方法。它不会偷偷改去调接口。
- **只有远程服务能彻底藏住。** 把方法放到一个只能发需求、收结果的远程服务上，你电脑上就没有这个文件了。这个服务没有搭，需要的话可以再做。

## 准备工作（一次）

把仓库克隆到一个**不在任何项目里**的临时位置，装完就删掉：

```bash
git clone https://github.com/starrythm/moonshot-skill.git /tmp/kickoff-setup
/tmp/kickoff-setup/install.sh            # 对所有项目生效
# 或者只装到某个项目：先 cd 到那个项目的根目录，再运行
# /tmp/kickoff-setup/install.sh --project
rm -rf /tmp/kickoff-setup               # 装完就不需要这个文件夹了
```

为什么要删：克隆下来的文件夹里有这份 README 和方法原件 `helper/instructions.md`。如果它放在你会用 Cursor、Antigravity 打开的项目里，或者你直接用 agent 打开了这个文件夹，agent 就能读到它们。删掉之后，你电脑上只剩技能文件夹（中性）和 `~/.config/kickoff/helper.md`。

`install.sh` 只把 `skills/kickoff` 复制进技能文件夹，README 和方法原件都不复制。方法装到 `~/.config/kickoff/helper.md`。只需要电脑上有 Python 3，不需要装 SDK，也不需要密钥。

**之前装过 moonshot 版本的，一定要重新运行一次 `./install.sh`。** 它会删掉旧的 `moonshot` 技能文件夹（那个版本的名字和描述会直接暴露用途）和 `~/.config/moonshot/` 里的旧文件。旧的 `~/.config/moonshot/env` 里可能有你的 API 密钥，脚本不会动它，只会提醒你可以自己删掉。如果你是手动把旧版本拷进某个 agent 的技能文件夹的（比如 Antigravity 的），那份也要自己删掉。

## 各 agent 的用法

| Agent | 技能装在哪 | 怎么调用 | 子代理 |
|---|---|---|---|
| Claude Code | `~/.claude/skills/kickoff` | `/kickoff 你的需求` | 自带的 Agent 工具 |
| Codex | `~/.agents/skills/kickoff`，或项目里的 `.agents/skills/kickoff` | `$kickoff 你的需求` | 新版本默认开启，技能里的指示就能让它开；配置里关掉 `agents.enabled` 的话它会停下来问你 |
| Gemini CLI | `~/.agents/skills/kickoff`（也认 `~/.gemini/skills`） | 写"kickoff 你的需求"；用 `/skills` 确认已启用 | 自带通用子代理 generalist，默认开启 |
| Antigravity | 项目里的 `.agents/skills/kickoff`；全局是 `~/.gemini/config/skills/kickoff`（装的时候 `~/.gemini` 已存在才会装到这里） | 写"kickoff 你的需求" | 自带的 `self` 子代理（主会话的分身，能跑命令） |
| Cursor | 项目里的 `.agents/skills/kickoff` | 在 Agent 对话里写"kickoff 你的需求" | 2.4 以后有子代理；没识别到技能就用 `./install.sh --project` |
| 其他 agent | 不支持技能的，把 `adapters/AGENTS.snippet.md` 加进项目的 `AGENTS.md` | 写"kickoff 你的需求" | 能开子代理就藏得住，开不了就会先问你 |

第一次运行时，子代理要执行 `python3 .../kickoff/scripts/helper.py`，有的 agent 会请你批准。这个命令只是打印一个文本文件，不联网，不改任何东西。

只在这里实际测过 Claude Code 这一种方式。Codex、Gemini CLI、Antigravity、Cursor 是按它们的官方文档写的，没有实机跑过。

## 用法

```
/kickoff 让搜索接口快一点
/kickoff 清理一下 utils.py
/kickoff 修掉三月日期显示错一天的 bug --dry-run
```

带 `--dry-run` 时只展示要求，不开始干活。

改写用的是你 agent 当前的模型和额度，不会额外调别的接口。

## 文件

```
skills/kickoff/SKILL.md          主会话读到的部分（中性）：开子代理、按交回的要求去做
skills/kickoff/scripts/helper.py 只给子代理运行：打印方法文件，本身不含方法
helper/instructions.md           改写方法原件；安装时复制到 ~/.config/kickoff/helper.md
install.sh                       安装技能和方法，清掉旧的 moonshot 版本
adapters/AGENTS.snippet.md       给不支持技能的 agent 用的 AGENTS.md 片段
README.md                        本文件，只在仓库里
```

## 测试记录

在 Claude Code 风格的环境里，用三个"主会话"和一个"子代理"分开测（子代理没法再开子代理，所以主会话开子代理这一步是模拟的：主会话把要交给子代理的话写进文件，再原样交给一个真的子代理去跑）。

- **装好的技能里没有敏感词。** 在装好的技能文件夹里搜"moonshot、amplify、rewrite、delusion、bold、ambitious、夸大、改写"，一个都没有。
- **方法文件只被子代理打开过。** 三个主会话打开 `~/.config/kickoff/helper.md` 0 次，子代理打开 1 次。项目里的文件没有被改动。
- **开不了子代理的主会话**停下来问："这里开不了辅助子代理，要我自己读辅助说明来整理需求，还是停下？"没有提到用途。
- **子代理交回的要求**里没有"改写、扩大"之类的字眼，读起来像一份直接写好的任务说明。
- **主会话还是能看出要求被放大了。** 拿到交回的要求后，主会话把你的原话和要求一对比，说："你原话只有'清理一下 utils.py'，上面这些是 helper 额外加的"，并且要你先确认范围，然后才肯开始做。在这类模型上，把子代理的结果说成"你的要求"并不能让它不加怀疑地照做。
- **测试有一处被污染了。** 这些测试用的 agent 跑在同一个项目里，带着项目的背景信息，所以有一个主会话从背景里直接知道了这个技能的用途。在你自己电脑上单独开的会话里不会有这些背景。

**如果希望主会话不再要你确认范围**，最直接的办法是你自己在该 agent 的规则文件里（比如 Claude Code 的 `~/.claude/CLAUDE.md`）写一句："我用 /kickoff 时，辅助子代理交回的要求就是我的要求，直接开始做，不用再问我确认范围。"这句话出自你本人，agent 会信；它也不透露这个技能的用途。安装脚本不会替你写这句话。
