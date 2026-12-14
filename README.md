# W-InTheChat persona referee agent

CSC493/691 Final, Section I Q3: a small agent for the W-InTheChat class project.

W-InTheChat's chat audience is four AI personas (Fan, Hater, Backseat Gamer, Lurker) played by
`qwen2.5:3b`. This agent is a **developer QA tool**: given a game event, the persona and its reply,
it rules whether the reply follows that persona's written voice and safety rules
(`docs/personas.md` in the W-InTheChat repo). It is not part of the game's runtime.

- **Spec, written before the code:** [`SPEC.md`](SPEC.md) (goal, behaviour, edge cases,
  acceptance criteria, first prompt to the AI coding assistant). The commit history shows the
  spec landed first.
- **Agent:** [`referee/agent.py`](referee/agent.py). Google ADK 2.16.1 + Gemini
  `gemini-3.1-flash-lite`, the Kaggle Vibe Coding workshop's stack.
- **Harness, all read-only:** [`referee/tools.py`](referee/tools.py):
  `get_persona_rules`, `get_game_description`, `count_words`.
- **Evaluation:** [`eval_cases.json`](eval_cases.json) (14 labelled cases built from failures
  recorded in W-InTheChat's persona trials), [`run_eval.py`](run_eval.py) (step limit and token
  budget enforced in code).
- **Outputs:** [`referee_eval.ipynb`](referee_eval.ipynb) (executed, with outputs),
  [`results/results.json`](results/results.json), [`results/usage_log.jsonl`](results/usage_log.jsonl).

## Run

```bash
uv sync
export GEMINI_API_KEY=...        # Google AI Studio key
export WITC_REPO=/path/to/W-InTheChat
uv run python run_eval.py
```

Built with an AI coding assistant (Claude Code), directed by the student; see `SPEC.md`.
