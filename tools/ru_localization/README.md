# 俄语本地化工作区

本目录存放下一步俄语翻译的术语、人物名、提示词和提示词实验结果，不包含已接入游戏的俄语文件。

- `glossary.md`：术语表与来源/置信度
- `characters.md`：主要人物、头衔与专名对照
- `prompts.md` / `prompts.json`：按任务类型划分的最终提示词
- `test_cases.jsonl`：15 条代表性样本
- `run_prompt_experiment.py`：调用本地 Ollama 跑提示词对比
- `experiment_report.md`：测试评估与推荐
- `experiments/results*.jsonl`：原始输出，`metrics.json`：自动统计

模型设置：`qwen3:14b`、`think=false`、`num_ctx=8192`、`temperature=0.2`。
