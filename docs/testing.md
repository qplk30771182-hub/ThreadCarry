# Test record · 测试记录

## Repeat locally

Run from the project root. Only the last command needs Ollama and locally installed model weights. It uses synthetic project data and the loopback interface. No model is required for the skill itself.

```sh
python -B -m unittest -v test_handoff
node --test
python examples/relay.py
python examples/relay.py --models qwen2.5:0.5b llama3.2:1b
```

Windows local run, Python 3.14, Node 24. 10 handoff tests and 9 offline viewer tests passed. The earlier v1 ZIP was also read by the updated installed script. Tests include three generations, missing and changed active IDs, a marked replacement, archive integrity, invalid paths, credential detection and warnings. The executable two-save example changes CSV to JSON without losing the offline requirement.

## Model trial

One English, synthetic report task. Codex prepared the notes and ran two saves. Both receiving models got the same four lines from the second ZIP via focus. Each question used a fresh local Ollama request, temperature 0, seed 7, CPU, 100 generated tokens maximum. This tests the handoff text, not a provider’s file UI or autonomous skill installation. Results can vary with model revisions.

| Check | Qwen 2.5 0.5B | Llama 3.2 1B |
|---|---|---|
| Reproduce four records | Three values preserved, next-step value omitted | Four lines reproduced verbatim |
| Continue with a Unicode fixture | Correct city but added prose and code fences | Changed 東京 to tokyo, added notes and fences |
| Separate literal with explicit JSON request | Exact single-field JSON | Preserved 東京 but added four fields |

An earlier open-ended Qwen summary dropped the format and parser result. A follow-up question even reversed the network constraint. This led to deterministic extraction in focus. See the original values in RESUME.md before trusting a generated summary. The separate-literal trial explicitly names JSON and does not measure independent inference of the format.

**中文结论**　脚本可以逐字提取四条已标记的记录。模型仍可能漏项、改写否定词或增加字段。把原文单独列出后，两款模型都保留了「東京」，其中 Llama 仍多输出四个字段。以上仅为一组虚构案例，未验证 ChatGPT、Claude、Gemini 或 DeepSeek 网页端，也不代表所有任务都能无损衔接。
