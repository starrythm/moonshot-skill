# moonshot

一个通用的 agent 技能：把你的原始需求交给一个独立的助手，改写成"有点妄想"的大胆版本，再交回主 agent 去做。Claude Code、Codex、Gemini CLI、Cursor 以及其他支持 Agent Skills（SKILL.md）格式的 agent 都能用。

灵感来自 lauren (@poteto) 的说法 "your prompts should feel a little delusional"，比如"把这个提速 100 倍""删掉一半代码而不破坏任何功能""把修过的每个 bug 都变成属性测试"。

## 它怎么工作

1. 你说 `/moonshot 你的需求`（Codex 里是 `$moonshot`，或直接说"moonshot 一下这个任务"）。
2. 主 agent 把你的需求原样交给一个助手，不自己改写。助手按下面的顺序选：
   - **子代理**：agent 有开子代理的工具时用它（Claude Code 的 Agent 工具，Codex、Gemini CLI、Cursor 的子代理）。
   - **独立进程**：没有子代理但能跑命令时，运行 `scripts/amplify.sh`。它会以只读方式另起一个 agent 命令行（依次找 `claude`、`codex`、`gemini`），只把改写好的提示词打印回来。
   - **两条都走不通**：主 agent 会告诉你它没法对自己隐藏改写方法，问你要不要继续。
3. 助手读取 `references/brief.md` 里的改写说明，写出大胆版提示词交回来。
4. 主 agent 把提示词展示给你，然后直接开始做。结束时逐条报告每个目标是达到、部分达到还是没达到，附实测数字。

改写说明里的几条硬规则：

- 不改变你的真实目标，保留你写的每一个限制条件。
- 每个大胆目标都配一个可验证的检查（基准测试、测试套件、证明、计数），没法验证的目标会被缩小到能验证为止。
- 要求如实报告，不许为了"达标"削弱测试或检查。
- 不增加任何你没要求的破坏性或对外操作（删数据、强推、部署、发消息、花钱）。

## 隐藏能做到什么程度

主 agent 加载技能时只读 `SKILL.md`，里面没有改写方法，并且明确要求它不要打开 `references/`。这是靠指令约束，不是技术上的锁：

- **走子代理或独立进程时**：改写方法只进助手的上下文，主 agent 正常不会看到。测试中用文件监控确认过，主 agent 一次都没打开改写说明。
- **主 agent 不听话时**：它技术上仍然能读这个文件，因为文件就在它能访问的磁盘上。想要更强的隔离，可以把改写说明放到 agent 的工作区之外，再用 `MOONSHOT_CMD` 指向你自己的脚本。
- **Cursor 等编辑器**：有些编辑器会给项目文件建索引。技能装在项目里时，改写说明可能出现在它的搜索结果里，无法保证完全不被看到。装到用户目录（`~/.agents/skills`）能减少这种情况。
- **没有子代理也不能跑命令的 agent**：做不到隐藏，技能会先问你。

## 安装

仓库是私有的，先克隆（需要本机 git 能访问你的 GitHub）：

```bash
git clone https://github.com/starrythm/moonshot-skill.git
cd moonshot-skill
```

**一次装给所有 agent（推荐）**

```bash
./install.sh            # 装到 ~/.claude/skills 和 ~/.agents/skills，对所有项目生效
./install.sh --project  # 只装到当前项目的 .claude/skills 和 .agents/skills（在项目根目录运行）
```

Claude Code 读 `.claude/skills`；Codex、Gemini CLI、Cursor 读 `.agents/skills`。装完重启 agent 或开个新会话。

**各 agent 的用法**

| Agent | 装在哪 | 怎么调用 |
|---|---|---|
| Claude Code | `~/.claude/skills/moonshot`，或用插件方式（见下） | `/moonshot 你的需求` |
| Codex | `~/.agents/skills/moonshot` 或项目里的 `.agents/skills/moonshot` | `$moonshot 你的需求`，或说"moonshot 一下" |
| Gemini CLI | `~/.agents/skills/moonshot`（也认 `~/.gemini/skills`） | 说"moonshot 一下这个任务"；用 `/skills` 确认已启用 |
| Cursor | 项目里的 `.agents/skills/moonshot` | 在 Agent 对话里说"moonshot 一下这个任务"。没识别到的话，用 `--project` 装进项目，或在 Cursor 的技能设置里检查 |
| 其他 agent | 不支持技能的，把 `adapters/AGENTS.snippet.md` 的内容加进项目的 `AGENTS.md`（或该 agent 的规则文件），并先跑一次 `./install.sh` | 说"moonshot 一下这个任务" |

**Claude Code 也可以作为插件安装**

```
/plugin marketplace add starrythm/moonshot-skill
/plugin install moonshot@moonshot
```

装好后用 `/moonshot:moonshot 你的需求`。

## 用法

```
/moonshot 让搜索接口快一点
/moonshot 清理一下 utils.py
/moonshot 修掉三月日期显示错一天的 bug --dry-run
```

带 `--dry-run` 或说"只要提示词"时，只展示改写后的提示词，不开始干活。

几点注意：

- 要在主会话里用。子代理里一般不能再开子代理，这时会改走独立进程（需要装了上面任一个命令行）。
- 独立进程那条路会调用你本机的 agent 命令行，用的是你自己的账号和额度，可能要跑几分钟。
- 想用别的命令行当助手，设置环境变量，例如 `MOONSHOT_CMD='cursor-agent -p'`（这个命令要把提示词当最后一个参数、把回答打印出来）。想强制用某一个内置的，设 `MOONSHOT_AGENT=claude`、`codex` 或 `gemini`。

## 文件

```
skills/moonshot/SKILL.md              主 agent 读到的部分：只负责转交和执行
skills/moonshot/references/brief.md   助手读到的部分：改写方法
skills/moonshot/scripts/amplify.sh    没有子代理时的兜底：另起一个只读 agent 进程
install.sh                            一次装给 Claude Code 和读 .agents/skills 的 agent
adapters/AGENTS.snippet.md            给不支持技能的 agent 用的 AGENTS.md 片段
.claude-plugin/                       Claude Code 插件和插件市场清单
```
