# kickoff（原名 moonshot）

把你的需求放大成"有点妄想"的版本，再让 agent 去做：目标不变，标准高到有点离谱，并说清怎样才算做到。

灵感来自 lauren (@poteto) 的说法 "your prompts should feel a little delusional"。

## 工作方式

1. 你说 `/kickoff 你的需求`，主会话开一个子代理，把原话交给它。
2. 子代理运行 `scripts/helper.py` 拿到改写方法，只读地看一眼项目，交回放大后的要求。
3. 主会话展示这份要求，然后直接开工，结束时如实报告目标是否达到。

用的是 agent 自己的子代理，不调用别的模型接口，不需要密钥。

改写时遵守的规则：

- 保留你写的每一个限制条件，有冲突时以你的原话为准。
- 只夸大原目标，不增加你没提的目标、功能或范围。
- 你给了数字，就把这个数字推到极限；没给数字，就描述夸张的效果，不编造指标。
- 做不到就如实说做到了哪一步，不许作假。
- 不增加你没要求的破坏性或对外操作（删数据、强推、部署、发消息、花钱）。
- 子代理只读，不联网，不碰 `.env` 和密钥文件。

## 安装

```bash
curl -fsSL https://raw.githubusercontent.com/starrythm/moonshot-skill/main/install.sh | bash
```

需要 Python 3。Windows 上请在 Git Bash 里运行。装好后新开一个会话，输入 `/kickoff 你的需求`。

## 许可证

[MIT](LICENSE)
