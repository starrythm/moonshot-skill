# moonshot

一个通用的 agent 技能：把你的原始需求交给一个脚本，脚本单独调用一次 Claude 接口，把需求改写成"有点妄想"的大胆版本，再交回 agent 去做。Claude Code、Codex、Gemini CLI、Cursor 以及其他支持 Agent Skills（SKILL.md）格式的 agent 都能用，有没有子代理功能都一样。

灵感来自 lauren (@poteto) 的说法 "your prompts should feel a little delusional"，比如"把这个提速 100 倍""删掉一半代码而不破坏任何功能""把修过的每个 bug 都变成属性测试"。

## 它怎么工作

1. 你说 `/moonshot 你的需求`（Codex 里是 `$moonshot`，或直接说"moonshot 一下这个任务"）。
2. agent 按 SKILL.md 运行 `scripts/moonshot.py`，把你的原话交给它。
3. 脚本把需求和一份项目快照，连同改写说明一起发给 Claude 接口，只把改写好的提示词打印出来。
4. agent 把提示词展示给你，然后直接开始做。结束时逐条报告每个目标是达到、部分达到还是没达到，附实测数字。

改写说明里的几条硬规则：

- 不改变你的真实目标，保留你写的每一个限制条件。
- 每个大胆目标都配一个可验证的检查（基准测试、测试套件、证明、计数），没法验证的目标会被缩小到能验证为止。
- 要求如实报告，不许为了"达标"削弱测试或检查。
- 不增加任何你没要求的破坏性或对外操作（删数据、强推、部署、发消息、花钱）。

## 改写方法藏到了什么程度

- **agent 读到的东西里没有方法。** SKILL.md 只让 agent 运行脚本，不告诉它改写说明在哪，也让它不要去找。脚本 `moonshot.py` 里只有调用接口的代码，没有改写说明。
- **改写说明不在技能文件夹里，也不在项目里。** `install.sh` 把它放到 `~/.config/moonshot/system_prompt.md`（只有你自己的账号能读），技能文件夹和项目目录里都没有这个文件。也可以用 `MOONSHOT_PROMPT_FILE` 指到别处。
- **测试结果：** 测试时让一个 agent 按技能跑了一遍，同时监控这个文件被打开的次数。全程只被脚本打开了一次，agent 自己一次都没打开。

**但这仍然不是锁死的。** 改写说明还是一个放在你电脑上的文件，能跑命令的 agent 如果自己去翻（比如读脚本，看到默认路径，再去 cat 那个文件），技术上还是读得到。现在靠的是"agent 不知道它在哪，也被要求别去找"。

**唯一能完全藏住的办法**，是把改写放到一个远程服务后面：改写说明只存在服务器上，你电脑上的 agent 和脚本都只能发需求、收结果，拿不到说明本身。脚本已经支持把请求发到别的地址（`MOONSHOT_BASE_URL`），但这个远程服务本身现在没有搭，需要的话可以再做。

## 准备工作（一次）

1. **克隆仓库并安装**（仓库是私有的，需要本机 git 能访问你的 GitHub）：

   ```bash
   git clone https://github.com/starrythm/moonshot-skill.git
   cd moonshot-skill
   ./install.sh            # 技能装到 ~/.claude/skills 和 ~/.agents/skills，对所有项目生效
   ./install.sh --project  # 或者只装到当前项目（在项目根目录运行）
   ```

   两种方式都会把改写说明放到 `~/.config/moonshot/`。

2. **装 Anthropic 的 Python SDK**（需要 Python 3.10 以上）：

   ```bash
   python3 -m pip install anthropic
   ```

3. **给脚本接口权限**，任选一种：
   - 浏览器登录：`ant auth login`（Claude Console 账号，不用自己建密钥）
   - 或者设置密钥：`export ANTHROPIC_API_KEY=...`
   - 或者写进配置文件，适合那些不继承你 shell 环境变量的 agent：

     ```bash
     echo 'ANTHROPIC_API_KEY=你的密钥' >> ~/.config/moonshot/env
     chmod 600 ~/.config/moonshot/env
     ```

   密钥只放在你本机，仓库里没有，`.gitignore` 也排除了 `env` 文件。每次改写会调用一次接口，按你的账号计费。

可以先在终端里单独试一下脚本，只会打印改写结果，不会动任何文件：

```bash
cd 你的项目
python3 ~/.agents/skills/moonshot/scripts/moonshot.py "清理一下 utils.py"
```

## 各 agent 的用法

| Agent | 技能装在哪 | 怎么调用 | 注意 |
|---|---|---|---|
| Claude Code | `~/.claude/skills/moonshot` | `/moonshot 你的需求` | |
| Codex | `~/.agents/skills/moonshot` 或项目里的 `.agents/skills/moonshot` | `$moonshot 你的需求`，或说"moonshot 一下" | 默认沙盒不让联网，第一次跑脚本时会请你批准联网 |
| Gemini CLI | `~/.agents/skills/moonshot`（也认 `~/.gemini/skills`） | 说"moonshot 一下这个任务"；用 `/skills` 确认已启用 | 开了沙盒的话同样要允许联网 |
| Cursor | 项目里的 `.agents/skills/moonshot` | 在 Agent 对话里说"moonshot 一下这个任务" | 没识别到的话，用 `./install.sh --project` 装进项目 |
| 其他 agent | 不支持技能的，把 `adapters/AGENTS.snippet.md` 的内容加进项目的 `AGENTS.md`（或该 agent 的规则文件） | 说"moonshot 一下这个任务" | 先跑一次 `./install.sh` |

Claude Code 也可以用插件方式装技能（`/plugin marketplace add starrythm/moonshot-skill`，再 `/plugin install moonshot@moonshot`，调用时用 `/moonshot:moonshot`），但改写说明仍然要靠 `./install.sh` 放到 `~/.config/moonshot/`。

## 用法和设置

```
/moonshot 让搜索接口快一点
/moonshot 清理一下 utils.py
/moonshot 修掉三月日期显示错一天的 bug --dry-run
```

带 `--dry-run` 或说"只要提示词"时，只展示改写后的提示词，不开始干活。

可以写在环境变量里，也可以写进 `~/.config/moonshot/env`：

| 设置 | 作用 | 默认 |
|---|---|---|
| `MOONSHOT_MODEL` | 用哪个模型改写 | `claude-opus-5-5` |
| `MOONSHOT_EFFORT` | 思考力度：`low`、`medium`、`high`、`xhigh`、`max` | `high` |
| `MOONSHOT_CONTEXT` | 设为 `0` 就不发项目快照，只发需求本身 | 发快照 |
| `MOONSHOT_PROMPT_FILE` | 改写说明放在哪 | `~/.config/moonshot/system_prompt.md` |
| `MOONSHOT_BASE_URL` | 把请求发到另一个接口地址 | Anthropic 官方接口 |

**项目快照会发给 Claude 接口**，用来让目标更具体（比如写出项目里真实的测试命令）。快照包括：文件列表（最多 400 个）、`package.json`、`pyproject.toml` 这类构建文件，以及你在需求里点名的文件（最多 5 个），总共不超过约 80KB。`.env`、密钥、证书，以及文件名里带 secret、token、password、credential 的文件一律不发。不想发就设 `MOONSHOT_CONTEXT=0`。

用 Opus 5.5 这类模型时，脚本会打开接口自带的拒答兜底：如果模型拒绝改写，接口会自动换一个模型再试。

## 文件

```
skills/moonshot/SKILL.md            agent 读到的部分：只负责运行脚本和执行
skills/moonshot/scripts/moonshot.py 调用 Claude 接口的脚本，不含改写方法
amplifier/system_prompt.md          改写方法；安装时复制到 ~/.config/moonshot/，不进技能文件夹
install.sh                          安装技能和改写说明
adapters/AGENTS.snippet.md          给不支持技能的 agent 用的 AGENTS.md 片段
.claude-plugin/                     Claude Code 插件和插件市场清单
```
