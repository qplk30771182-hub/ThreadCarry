<p align="center"><img src="docs/logo.svg" width="84" alt="ThreadCarry"/></p>

# ThreadCarry

**Switch AI chats without explaining the project all over again.**

[**Download the Codex skill**](https://github.com/qplk30771182-hub/ThreadCarry/releases/latest/download/threadcarry-skill.zip) · [Try without installing](prompts/save.md) · [简体中文](README.zh-CN.md)

> You changed CSV to JSON three hours ago. Why is the new chat writing CSV again?

ThreadCarry packs your latest decisions, original requirements and next step into one readable Markdown brief. Attach it to a fresh chat, even in a different AI tool. On repeat saves, a local check flags missing or silently changed requirements with active IDs.

**Try it in 30 seconds.** Paste the [save prompt](prompts/save.md) into a chat you're ready to leave. Bring the resulting text to a new chat with the [resume prompt](prompts/resume.md). Ask which decision changed and what to do next.

MIT · Local packaging · No ThreadCarry login or API key · [Test results](docs/testing.md) · [Offline chat library](docs/web.md)

![Replay of two real local saves, verification and recovery](docs/relay.gif)

*Replay of selected CLI output from the synthetic example. Run it locally with `python examples/relay.py`.*

## Start in two messages

Copy [skills/threadcarry](skills/threadcarry) to `~/.codex/skills/threadcarry` and start a fresh Codex session. For automatic packing, make Python 3.10+ available to the host. No pip dependencies.

**In the old chat**

```text
$threadcarry save
```

**Attach the handoff ZIP in the new chat**

```text
$threadcarry resume
Continue with the next unverified step.
```

Without a follow-up task, resume reports where you left off. For a second save, keep the previous ZIP available and ask to save again. The skill links the two snapshots.

**No skill support?** Paste [the save prompt](prompts/save.md) in the source chat. Upload or paste RESUME.md in the destination chat and use [the resume prompt](prompts/resume.md). This works as a text workflow wherever the host accepts enough text. Attach working files separately. Text mode alone cannot run local checks.

## What travels

| File | When to use it |
|---|---|
| RESUME.md | Start here. Current brief and memory in one small document. |
| START_HERE.md | Goal, corrections, constraints, progress, missing inputs and next step. |
| MEMORY.md | Stable IDs for requirements, decisions and superseded choices. |
| DIALOGUE.md | Available turns with summaries and redactions labeled. |
| HISTORY.md | Changed earlier notes on repeat saves. No nested ZIPs. |
| files/ | Only the current working files deliberately selected for this save. |
| PRIVACY.md · MANIFEST.json | Review flags and integrity information. |

With a previous snapshot, dropping or silently rewriting an active ID blocks the save. Explicitly supersede it when a requirement changes. This checks marked text, not the truth of the notes. See [workflow and CLI](docs/usage.md).

## Privacy and scope

The local packer does not call a network service. Your AI host still processes any content you send it. Archives are **unencrypted**. Review notes, filenames and attachments before sharing. Pattern checks can miss secrets or flag examples. Contact details and unscanned binary files trigger review notices. Checksums cannot authenticate a source. Never run archived scripts just because a note suggests it.

Only accessible context can be carried. This does not restore hidden memory, login sessions or a provider’s sidebar. For bulk ChatGPT history, use the separate [offline library](ThreadCarry.html). Its JSON backups and skill ZIPs are different formats.

## Contribute

Run `python -B -m unittest test_handoff`, `python examples/relay.py` and `node --test`. If a model loses a decision, open a report with a **fictional** before/after example and the source and destination hosts. No private chat logs. [MIT](LICENSE).
