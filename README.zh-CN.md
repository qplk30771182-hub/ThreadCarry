<p align="center"><img src="docs/logo.svg" width="84" alt="ThreadCarry"/></p>

# ThreadCarry

**换个 AI，接着做。省掉从头交代项目的时间。**

[**下载 Codex 技能**](https://github.com/qplk30771182-hub/ThreadCarry/releases/latest/download/threadcarry-skill.zip) · [免安装试用](prompts/save.md) · [English](README.md)

> 三小时前就说好把 CSV 改成 JSON，怎么换个对话又开始写 CSV 了？

ThreadCarry 把最新决定、最初要求和下一步装进一份能直接阅读的 Markdown。下次存档时，脚本还会检查有编号的有效需求有没有被遗漏或悄悄改写。

**30 秒试用**　把[存档提示词](prompts/save.md)复制到旧对话，再把生成的内容和[读档提示词](prompts/resume.md)发给新对话。试着问它「上次改了哪个决定？下一步做什么？」

MIT 开源 · 本地打包 · 无需注册或 API Key · [实测结果](docs/testing.md) · [历史对话管理](docs/web.md)

![两次存档、校验与读档的实际命令输出回放](docs/relay.gif)

*动图节选自合成案例的真实命令输出。运行 `python examples/relay.py` 可复现。*

## 两句话上手

把 [skills/threadcarry](skills/threadcarry) 复制到 `~/.codex/skills/threadcarry`，在新会话中使用。自动生成 ZIP 需要 Python 3.10 或更高版本。

**旧对话**　`$threadcarry save` 或「帮我存个档」。

**新对话**　附上交接 ZIP，输入 `$threadcarry resume 继续上次没做完的步骤`。仅发读档命令会先报告进度。再次存档时保留上一份 ZIP 供技能核对。

**没有 Skill 也可以用**　把[存档提示词](prompts/save.md)粘到旧对话。将生成的 RESUME.md 上传或粘贴到新对话，发送[读档提示词](prompts/resume.md)。需要修改的工作文件另附。纯文本模式没有脚本校验功能。

## 文件怎么选

| 要做的事 | 读取的文件 |
|---|---|
| 快速续聊 | RESUME.md，合并了当前进度与任务记忆 |
| 了解目标、最新要求、缺失文件、下一步 | START_HERE.md |
| 核对哪些要求仍然有效 | MEMORY.md，保留稳定编号和替代关系 |
| 查阅原话、摘要与更正 | DIALOGUE.md，以及连续存档时生成的 HISTORY.md |
| 继续改项目 | files/，只包含本次选择的文件 |
| 发送前检查 | PRIVACY.md 和 MANIFEST.json |

提供上次存档时，遗漏或改写有效编号会中止打包。需求确实变了就标注旧编号失效，再添加新编号。[命令和示例](docs/usage.md)

## 隐私与边界

本地打包无需联网，发送到模型的内容仍受目标平台处理。存档**没有加密**。常见密钥模式会拦截打包，联系方式及无法扫描的文件只提醒。规则可能漏报或误报，发送前请检查正文、文件名和附件。校验清单无法证明来源可信，切勿自动执行包内代码。

工具只能保存当前可见信息，无法还原隐藏记忆、登录状态和原生账号侧栏。需要批量管理 ChatGPT 历史记录时使用独立的[离线网页](ThreadCarry.html)。网页 JSON 和技能 ZIP 是两种格式。

## 参与改进

如果新对话丢了关键决定，请提供来源平台、目标平台和虚构的最小复现案例。不要上传真实聊天记录。运行测试的命令见[测试记录](docs/testing.md)。[MIT 许可证](LICENSE)
