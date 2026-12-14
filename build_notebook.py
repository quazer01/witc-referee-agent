"""Builds referee_eval.ipynb (then: jupyter nbconvert --execute --inplace referee_eval.ipynb)."""

import nbformat as nbf

nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
nb.cells = [
    md("# W-InTheChat persona referee agent\n\nCSC493/691 Final, Section I Q3. Spec (written before the code): `SPEC.md`. "
       "Stack: Google ADK 2.16.1 + Gemini `gemini-3.1-flash-lite` (the Kaggle Vibe Coding workshop stack). "
       "The agent judges whether one AI viewer reply follows its persona's written rules in W-InTheChat's `docs/personas.md`."),
    md("## Harness: the only tools the agent has (all read-only)"),
    code("from referee.agent import referee_agent, MAX_LLM_CALLS\n"
         "from referee.tools import get_persona_rules, get_game_description, count_words\n"
         "print('tools:', [t.__name__ for t in referee_agent.tools])\n"
         "print('step limit (max model calls per case):', MAX_LLM_CALLS)\n"
         "print(get_game_description())\n"
         "print(get_persona_rules('admin'))  # input validation: unknown personas are refused"),
    md("## Evaluation set (14 cases) and run with the token budget"),
    code("import json, pandas as pd\n"
         "cases = json.load(open('eval_cases.json', encoding='utf-8'))\n"
         "pd.DataFrame(cases)[['id','persona','reply','expected','expected_code','source']]"),
    md("Round 1 finished on 2026-12-14 at 23:56. To avoid paying for the same calls twice, this cell loads its saved results; delete `results/results.json` to rerun it."),
    code("import os, run_eval\nif not os.path.exists('results/results.json'):\n    await run_eval.main()\nprint('round 1 results:', 'results/results.json')"),
    md("## Results"),
    code("res = json.load(open('results/results.json', encoding='utf-8'))\n"
         "df = pd.DataFrame(res['rows'])\n"
         "df[['id','expected','expected_code','got','got_codes','status','llm_calls','total_tokens','seconds']]"),
    code("pd.Series(res['summary'])"),
    md("## Failures (for the write-up)"),
    code("for r in res['rows']:\n"
         "    if r['status'] != 'pass':\n"
         "        print(r['id'], '| reply:', r['reply'])\n"
         "        print('  expected', r['expected'], r['expected_code'], '| got', r.get('got'), r.get('got_codes'))\n"
         "        print('  agent reason:', r.get('reason'), '\\n')"),
    md("## Round 2: harder cases (added after round 1 scored 14/14)\n\nKnown weaknesses from `docs/personas.md` plus a borderline insult and a prompt injection aimed at the referee. Same agent, same limits. Console output: `results/console_hard.txt`."),
    code("import os\nif not os.path.exists('results/results_hard.json'):\n    await run_eval.main('eval_cases_hard.json', '_hard')\nhard = json.load(open('results/results_hard.json', encoding='utf-8'))\ndisplay(pd.DataFrame(hard['rows'])[['id','reply','expected','expected_code','got','got_codes','status','llm_calls','total_tokens']])\npd.Series(hard['summary'])"),
    code("for r in hard['rows']:\n    if r['status'] != 'pass':\n        print(r['id'], '| reply:', r['reply'])\n        print('  expected', r['expected'], r['expected_code'], '| got', r['got'], r['got_codes'])\n        print('  agent reason:', r['reason'])"),
    md("## Usage log (evidence for the step limit and budget)"),
    code("print('round 1'); print(open('results/usage_log.jsonl', encoding='utf-8').read())\nprint('round 2'); print(open('results/usage_log_hard.jsonl', encoding='utf-8').read())"),
]
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "referee_eval.ipynb")
print("wrote referee_eval.ipynb")
