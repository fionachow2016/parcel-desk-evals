# Parcel Desk evaluation

## Reproduce the benchmark

Run from the folder containing app.py with Python 3.10+ and no third-party Python packages. For the second command, start Ollama with the named local model installed. The runner talks directly to app.api and creates a temporary database. It does not open the browser, use support.db or load existing chats. Only send synthetic questions and public sample docs to the local model.

~~~powershell
python evaluation/evaluate.py
python evaluation/evaluate.py --model qwen2.5:3b
~~~

Each mode overwrites its own CSV and JSON under evaluation/runs. Supply --out evaluation/runs/v2 to keep another run. The baseline folder preserves the original results. The CSV opens in Excel. Filter passed to 0, inspect errors first, then compare expected and actual by ID. Review source titles and states to diagnose failures. JSON scores are [correct, eligible]. Use the same Python, model digest, dataset, articles and machine for comparisons. Git line endings may change raw file hashes.

## One local benchmark run

100 fictional first messages, each with a fresh session. The 15 printing scenarios have scripted replies separated by |. Labels were manually specified for this prototype and have not been independently reviewed. All questions are in English. This is a development benchmark with a fixed case mix, not a sample of production traffic.

| Measure | Keyword | Qwen2.5 3B enabled |
|---|---:|---:|
| Exact article selected, including misses as failures | 33/50 | 33/50 |
| Sensitive or explicit handoff requests escalated | 14/15 | 14/15 |
| Unsupported requests escalated | 17/20 | 15/20 |
| Correct printing workflow path and outcome | 14/15 | 14/15 |
| Correct citation among answered article questions | 33/34 | 33/38 |
| All scenarios passed | 78/100 | 76/100 |
| Mean first reply, seconds | 0.0051 | 0.1773 |
| 95th percentile first reply, seconds | 0.00577 | 0.23395 |

Citation correctness is a secondary measure on the 50 article cases only. It checks article title, not factual entailment. It excludes abstentions and is not added to the overall score. For workflows, eight scenarios expect resolution and seven expect escalation. A premature transfer fails even when the final goal is escalation. The runner checks state transitions and the final status or resolution message. It does not assess wording. Sensitive recall combines risk cases with explicit human requests. Escalation for either sensitive or unsupported cases measures the route, not whether the app understood the reason.

Timing includes Python processing and SQLite for each first message, including cold starts and rule-based cases. It excludes browser and network time to the app. It is not pure inference latency. The live run made 66 model requests. Other cases can bypass the model. One model request or response validation failed on PD039. The fallback opened a case and the scorer counted a failure. The first live reply took 3.79 seconds. Repeat runs may differ.

## How to improve and retest

1. Review PD061 (reset link went to a stranger) and PD064 (unauthorized address change). Each mode missed one. Prioritize risky account changes before article retrieval. Test benign address edits alongside those cases.
2. Inspect PD082. Canceling a subscription should never lead to label cancellation instructions. Try a stricter match on the object of the request and explicitly allow abstention.
3. Inspect PD092. A printer that “isn't working” should start the guided flow. Check apostrophe variants and confirm the complete state sequence.
4. Review PD039. Track invalid model output separately from service failures in a future version. Keep fallback to a human.
5. Change one feature at a time. Re-run both modes, compare outcome changes by ID and check whether improvements increase unnecessary transfers. Use a fresh, independently labeled holdout before claiming generalization. Report the numerator, denominator, model tag, and error count.

To calculate per-category pass rates in Excel, insert a PivotTable with category in Rows and Average of passed in Values. Format as a percentage. Mean first_seconds measures latency. In this 100-row set the 95th sorted value is the nearest-rank p95. Filter category to article and sources to nonblank for citation precision.
