# Workflow / 使用说明

## Choose a route

| Environment | Save | Resume |
|---|---|---|
| Codex with skill | `$threadcarry save` | Attach the ZIP or specify a folder and say `$threadcarry resume` |
| Another skill host | Use its local skill loader if it supports SKILL.md and scripts | Use the Markdown route if Python is unavailable |
| ChatGPT, Claude, Gemini, DeepSeek or other text chats | [Save prompt](../prompts/save.md) | Paste RESUME.md and the [resume prompt](../prompts/resume.md) |
| Local terminal | Run the commands below | Inspect only the files needed |

The text route is a fallback, not a claim of native integration. If a destination cannot accept a ZIP, provide the brief separately. For short contexts, use only START_HERE.md. Keep the originals until the receiving chat has demonstrated that it understood the correction.

## Local CLI

From the repository root, create a fresh draft folder with three UTF-8 files. [First](../examples/relay/first) and [second](../examples/relay/second) are copyable drafts. Work on copies, since save writes files. In the commands below substitute your draft folder names. On systems where Python 3 is named python3 use that executable.

```sh
python skills/threadcarry/scripts/bundle.py scan draft1
python skills/threadcarry/scripts/bundle.py save draft1
python skills/threadcarry/scripts/bundle.py check draft1.zip
python skills/threadcarry/scripts/bundle.py save draft2 --previous draft1.zip
python skills/threadcarry/scripts/bundle.py resume draft2.zip
python skills/threadcarry/scripts/bundle.py focus draft2.zip
python skills/threadcarry/scripts/bundle.py read draft2.zip HISTORY.md
```

- START_HERE.md contains the current task, original user goal, last correction, verified state, missing items and next step.
- DIALOGUE.md records the available exchange. On later saves include only new turns.
- MEMORY.md uses stable lines like `[G1 active] No network access.` Copy an unchanged active line verbatim. To replace a choice use `[D1 superseded by D2] CSV` and add `[D2 active] JSON only.` Use uppercase letters then digits for IDs. Without markers the text still travels, but the change guard has no IDs to check.
- Add selected attachments in files/. Only reviewed current attachments travel. Old working files are not automatically copied. A prior snapshot contributes historical notes only.
- The script accepts original version 1 archives. Older unmarked notes have no automatic decision protection. Generated ZIPs contain at most 2,000 files and 100 MiB uncompressed. Use a fresh draft if packaging was interrupted.

## 中文操作

自动打包使用 Python 3.10+。命令中的 draft1 和 draft2 是两个新文件夹，可复制示例目录试用。每次只写三份原始笔记，按需加入 files/。加上 --previous 指向旧 ZIP，可以核对有效编号并把之前变动过的笔记纳入历史。不会自动携带旧附件。原版存档仍可读取，未标记编号的旧文字不受自动检查保护。

保留英文状态词，例如 `[G1 active] 全程离线`。决定改变时写成 `[D1 superseded by D2] 原来使用 CSV`，再写一行 `[D2 active] 只用 JSON`。编号由大写英文字母和数字组成。有效内容不变时整行复制。

扫描提示疑似密钥时，请在副本中移除敏感值，使用 [REDACTED] 占位。请勿在原始工作文件里直接修改。打包中断时请换新目录再试。上限为 2000 个文件、解压后共 100 MiB。旧记录中若有无法安全迁移的信息，可另建脱敏存档并注明缺口。


**Small contexts / 小窗口** — `focus` copies the marked active, verified and next values from MEMORY.md, omitting old choices. RESUME.md includes that list and the longer notes. No model inference is used to extract the lines. 小模型可能误解否定词或混淆进度，请核对原文。使用 [V1 verified] 标记验证结果，[T1 next] 标记下一步。
