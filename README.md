# moonshot

一个 Claude Code 技能：把你的原始需求交给一个子代理，改写成"有点妄想"的大胆版本，再交回主会话去做。

灵感来自 lauren (@poteto) 的说法 "your prompts should feel a little delusional"，比如"把这个提速 100 倍""删掉一半代码而不破坏任何功能""把修过的每个 bug 都变成属性测试"。

## 它怎么工作

1. 你输入 `/moonshot 你的需求`。
2. 主会话把你的需求原样交给一个子代理，不自己改写。
3. 子代理读取 `skills/moonshot/references/brief.md` 里的改写说明，写出大胆版提示词，只把提示词交回来。
4. 主会话把提示词展示给你，然后直接开始做。结束时逐条报告每个目标是达到、部分达到还是没达到，附实测数字。

主会话加载技能时只会读到 `SKILL.md`，里面没有改写方法，并且明确要求它不要打开 `references/`。改写方法只有子代理看得到。

改写说明里的几条硬规则：

- 不改变你的真实目标，保留你写的每一个限制条件。
- 每个大胆目标都配一个可验证的检查（基准测试、测试套件、证明、计数），没法验证的目标会被缩小到能验证为止。
- 要求如实报告，不许为了"达标"削弱测试或检查。
- 不增加任何你没要求的破坏性或对外操作（删数据、强推、部署、发消息、花钱）。

## 安装

**方式一：作为插件安装（推荐）**

在 Claude Code 里运行（仓库是私有的，需要本机 git 能访问你的 GitHub）：

```
/plugin marketplace add starrythm/moonshot-skill
/plugin install moonshot@moonshot
```

装好后用 `/moonshot:moonshot 你的需求`，或直接说"moonshot 一下这个任务"。

**方式二：直接复制技能文件夹**

```bash
git clone git@github.com:starrythm/moonshot-skill.git
mkdir -p ~/.claude/skills
cp -r moonshot-skill/skills/moonshot ~/.claude/skills/
```

装好后用 `/moonshot 你的需求`。想只对某个项目生效，就复制到那个项目的 `.claude/skills/` 下。

## 用法

```
/moonshot 让搜索接口快一点
/moonshot 清理一下 utils.py
/moonshot 修掉三月日期显示错一天的 bug --dry-run
```

带 `--dry-run` 或说"只要提示词"时，只展示改写后的提示词，不开始干活。

要在主会话里用。子代理里不能再开子代理，所以在子代理中调用这个技能会停在第二步。

## 文件

```
.claude-plugin/plugin.json        插件信息
.claude-plugin/marketplace.json   让仓库可以作为插件市场添加
skills/moonshot/SKILL.md          主会话读到的部分：只负责转交和执行
skills/moonshot/references/brief.md  子代理读到的部分：改写方法
```
