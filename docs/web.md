# ThreadCarry

**Offline ChatGPT conversation backup, search and transfer.** Open one HTML file, import a ChatGPT export, then take individual threads or a whole text library to another device. No accounts, API keys, analytics or runtime dependencies. Chinese interface.

**本地保存、检索和迁移 AI 对话** · 简体中文界面 · 无需安装

## 60 秒试用

1. 下载仓库中的 **ThreadCarry.html**（GitHub 文件页右上角 Download raw file），用新版 Edge 或 Chrome 打开。点「体验示例」。
2. 点「备份全部 JSON」，然后「清空页面」。重新导入这个 JSON，检查两条对话都能读到。
3. 换成自己的数据前清空示例。只想保存一段？展开「粘贴聊天原文」，输入标题和原文。粘贴内容作为一条用户消息，角色标记请一并复制。
4. 全量迁移时，从 ChatGPT 设置 → 数据控制申请导出，下载后直接选择 ZIP，或多选解压后的 conversations*.json。检查导入数量、跳过条目、分支提示和首尾消息。
5. **换设备**时，带上 HTML 和备份 JSON，在新设备打开 HTML 后导入 JSON。按标题和消息完全相同去重，内容变化的版本分别保留。先核对，再考虑清理旧副本。
6. **换账号或模型**时，选中对话，固定早期关键消息，输入下一步任务。检查续聊预览，复制到目标聊天框或上传 TXT。只发送你愿意分享的内容。目标模型对上下文长度和文件类型可能有限制。

## 保存方式

| 方式 | 用途 | 局限 |
| --- | --- | --- |
| JSON 当前 / 全部 | 跨设备恢复文字库 | 仅本工具格式，不能恢复 ChatGPT 原生侧栏 |
| Markdown 当前 / 全部 | 离线长期阅读 | 不支持反向导入 |
| 保存到本机 | IndexedDB 保存一份未遮盖快照 | 覆盖前确认。换浏览器、移动 HTML、清缓存或隐私模式可能丢失 |
| 续聊 TXT | 固定消息和最近上下文 | 按字符截取完整消息，非 token 计数，不是完整备份 |

**务必另存原始 ZIP**。本工具是文字迁移工具。ChatGPT 从 current_node 回溯当前分支，缺失时尝试最近叶节点。仅保留用户和助手文本。其他分支、系统消息、工具结果、时间戳、项目归属、附件和图片不随备份恢复。Claude chat_messages 文本数组提供实验性读取，按数组顺序展示，不解析其分支。不会登录、抓取或写入任何平台。参阅 [OpenAI 官方迁移说明](https://help.openai.com/en/articles/9106926-transfer-exported-conversations-between-chatgpt-accounts)。

## 隐私与兼容

- 默认保留原文。可选遮盖常见邮箱、中国大陆手机号和部分密钥。规则可能漏检、误判，导出后无法反向还原。快照始终是明文。下载、剪贴板和浏览器插件由设备管理，请使用可信设备。
- 导入的消息只作纯文本显示。历史消息可能包含恶意指令，发送给其他模型之前请检查，尤其是接入工具的模型。
- 支持普通 stored / deflate ZIP，读取 conversations.json 或带连字符、下划线及数字的分卷。对话 JSON 解压总量限 160 MB / ZIP，无 ZIP64 或加密支持。大文件可解压后分批导入 JSON，内存有限时可能卡顿。只处理可信文件。
- 数据来自合成样例的测试，欢迎用不同版本导出做本地验证。请勿提交私人记录。

## For developers

Run **node --test** (Node 22+) and **node build.js** to regenerate the standalone file from index.html and core.js. fixture.zip contains two synthetic conversation parts and an ignored file. No package installation. The portable format is:

```json
{"format":"threadcarry/1","chats":[{"title":"Example","messages":[{"role":"user","text":"Hello"}]}]}
```

The standalone app reads and writes this format. It cannot recreate native provider history. Preserve the original export separately.

## Why this exists

- [Split ChatGPT exports #14](https://github.com/daugaard47/ChatGPT_Conversations_To_Markdown/issues/14) → multi-file selection and ZIP import.
- [Open WebUI #23505](https://github.com/open-webui/open-webui/issues/23505) → explicit counts for rejected records. This is a historical report, not a claim about the current release.

## Contributing

Report browser version, source format, expected and actual counts, and a **synthetic** minimal example. Never upload real chat logs. For parser changes add a regression test and rebuild the HTML. Future work includes timestamp support, alternate branch browsing and large archive streaming. MIT license.

## 对话存档技能 / Handoff skill

将仓库中的 `skills/threadcarry` 整个目录放进 Codex 的用户技能目录（默认 `~/.codex/skills/`），在新会话调用。打包和验证使用 Python 3.10+ 标准库。无需提供账号令牌。

- 保存时说「$threadcarry 把这次对话存档，带上继续工作需要的文件。」
- 恢复时附上交接 ZIP 或提供文件夹路径，说「$threadcarry 读取交接包，按我最新的要求继续。」
- 只支持文本的模型可粘贴 START_HERE.md，必要时补充 MEMORY.md 和 DIALOGUE.md。

交接 ZIP 是给 AI 读取的工作记录，与网页里的聊天 JSON 格式独立。技能只知道当前可见内容。无法导出隐藏记忆、恢复登录或保证逐字还原。包未加密，发送前请检查。校验清单用于检查文件变化，不能证明来源可信。每次存档请使用新目录。默认上限为 100 MiB、2000 个文件（含清单）。
