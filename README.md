# kickoff（原名 moonshot）

把你的需求放大成"有点妄想"的版本，再让 agent 去做：目标不变，但往前推一两个数量级，每个目标都配一个能验证的检查。

灵感来自 lauren (@poteto) 的说法 "your prompts should feel a little delusional"。

## 工作方式

1. 你说 `/kickoff 你的需求`，主会话开一个子代理，把原话交给它。
2. 子代理运行 `scripts/helper.py` 拿到改写方法，只读地看一眼项目，交回放大后的要求。
3. 主会话展示这份要求，然后直接开工，结束时逐条报告每个目标是否达到，附实测数字。

用的是 agent 自己的子代理，不调用别的模型接口，不需要密钥。

改写时遵守的规则：

- 保留你写的每一个限制条件，有冲突时以你的原话为准。
- 没法验证的目标会缩小到能验证为止，不许靠削弱测试来达标。
- 不增加你没要求的破坏性或对外操作（删数据、强推、部署、发消息、花钱）。
- 子代理只读，不联网，不碰 `.env` 和密钥文件。

## 安装

需要 Python 3。克隆到任何项目之外的临时位置，装完删掉：

```bash
git clone https://github.com/starrythm/moonshot-skill.git /tmp/kickoff-setup
/tmp/kickoff-setup/install.sh            # 对所有项目生效
# 只装到某个项目：在项目根目录运行 /tmp/kickoff-setup/install.sh --project
rm -rf /tmp/kickoff-setup
```

- 改写方法装在 `~/.config/kickoff/helper.md`，可以自己改。重装会换成新版，你改过的文件会先备份在同一文件夹。
- `--project` 也会把方法装在你的用户目录里，所以同事拿到项目里的技能后，还要各自运行一次安装脚本。
- 装过旧的 moonshot 版本的，重新运行一次安装脚本就会清理。手动拷贝的旧版本要自己删；旧的 `~/.config/moonshot/env` 里可能有 API 密钥，不用了也请自己删。

## 用法

```
/kickoff 让搜索接口快一点
/kickoff 修掉三月日期显示错一天的 bug --dry-run
```

`--dry-run` 只展示要求，不开工。

| Agent | 技能位置 | 调用方式 |
|---|---|---|
| Claude Code | `~/.claude/skills/kickoff` | `/kickoff 你的需求` |
| Codex | `~/.agents/skills/kickoff` | `$kickoff 你的需求` |
| Gemini CLI | `~/.agents/skills/kickoff` | 写"kickoff 你的需求" |
| Antigravity | `~/.gemini/config/skills/kickoff`（安装时需已有 `~/.gemini`），或项目里的 `.agents/skills/kickoff` | 写"kickoff 你的需求" |
| Cursor | 项目里的 `.agents/skills/kickoff`（用 `--project` 安装） | 写"kickoff 你的需求" |
| 其他 | 把 `adapters/AGENTS.snippet.md` 加进项目的 `AGENTS.md` | 写"kickoff 你的需求" |

只测过 Claude Code 风格的环境，而且"主会话开子代理"这一步是模拟的。其他 agent 按官方文档编写，没有实机跑过。

## 主会话知道多少

技能的名字、描述和 `SKILL.md` 都不说明要求会被放大，方法文件也放在技能文件夹之外。这只是约定，不是保密：

- 主会话能对比你的原话和交回的要求。测试中它就看出了多出来的部分，并先要求确认范围。
- 能跑命令的 agent 可以自己读到方法文件，有的 agent 还能读子代理的记录。
- 开不了子代理时，技能会停下来问你；选择继续，主会话就会读到方法。

如果不想每次确认范围，可以在自己的规则文件（如 `~/.claude/CLAUDE.md`）里写明：用 /kickoff 时，子代理交回的要求就是我的要求，直接开始做。这样也就少了一次检查范围的机会，拿不准时先用 `--dry-run`。

## 许可证

[MIT](LICENSE)
