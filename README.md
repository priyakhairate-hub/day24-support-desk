# Saturday project · Brightmart Support Desk v0

**FDE 120-Day · L1 GenAI Developer · Week 4 · Day 24 · 2 hours**
Uses this week: retries (Day 19), tokens and cost (Day 20), prompts (Day 21), JSON output and tool calling (Day 22), caching (Day 23).

## The client's request

> **From:** Meera Iyer, Head of Customer Support, Brightmart
> **To:** You, Forward Deployed Engineer
>
> We get about 1,200 support emails a day and three agents read every one by hand.
> Half of them are "where is my order?" and customers wait up to two days for that answer.
>
> For Monday I need a first version that:
> 1. tags each ticket (refund, return, warranty, order status, other) and says how urgent it is,
> 2. answers "where is my order" questions by itself from our order system,
> 3. keeps working when the AI service is slow, and does not pay twice for the same question.
>
> Please send me a short update with numbers I can show my manager.

## What you will ship

| Client need | Feature you build | Milestone |
|---|---|---|
| Keeps working when the AI is slow | `call_llm()` retries timeouts with backoff | M1 |
| Tag every ticket | `triage()` returns category, urgency and summary as clean data | M2 |
| Answer "where is my order" | `answer_order_question()` lets the model call the `get_order` tool | M3 |
| Don't pay twice | `answer()` caches repeat questions; `stats()` reports calls and cost | M4 |
| Update for the client | `CLIENT_UPDATE.md` with the numbers from `python app.py` | M5 |

You write all of `desk.py`. Each function's docstring says **what** it must do. **How** is up to you:
a `for` or a `while` loop, helper functions, any style. The tests check only the outcome.

Given and ready: `llm.py` (an offline model, so no API key: it times out sometimes and its JSON is messy, like a real one),
`orders.py` (the order system), `prompts/triage_v1.txt`, `app.py` (runs your desk on 20 tickets), and `tests/`.

## The 2 hours, step by step

| Time | Step | Check it | Commit message (example) |
|---|---|---|---|
| 0:00–0:10 | **M0 Read and run.** Read this brief and `desk.py`. Run the tests: all 8 fail. | `python -m pytest tests/` | |
| 0:10–0:30 | **M1 Reliable call.** Try the model; on `llm.LLMTimeout` wait 0.5 s, then 1 s, then give up with `ServiceBusy`. Don't retry other errors. | `python -m pytest tests/test_m1_retry.py` | Add retries with backoff to call_llm |
| 0:30–1:00 | **M2 Triage.** Send the prompt and the ticket, find the JSON in the reply, fix bad values, fall back safely. | `python -m pytest tests/test_m2_triage.py` | Triage tickets into category, urgency and summary |
| 1:00–1:25 | **M3 Order answers.** Pass the tool; when the model asks for `get_order`, run it, send back the result, ask again. | `python -m pytest tests/test_m3_tools.py` | Answer order questions with the get_order tool |
| 1:25–1:45 | **M4 Cache and cost.** Same question (ignoring case and spaces) comes from the cache; count calls and rupees. | `python -m pytest tests/test_m4_cache.py` | Cache repeat questions and track model cost |
| 1:45–2:00 | **M5 Ship.** Run `python app.py` on the 20 tickets, write `CLIENT_UPDATE.md` for Meera, push. | `python app.py` | Write the client update with numbers from the run |

Commit and push after each milestone. Every push is scored, so you see your progress all session.

## Run it

```bash
python -m pip install pytest
python -m pytest tests/          # 8 public tests, 2 per milestone
python app.py                    # your desk on 20 tickets
git add . && git commit -m "Add retries with backoff to call_llm" && git push
```

## How it is scored

| Part | Points |
|---|---|
| Public tests: the 8 tests in `tests/` | 40 |
| Hidden tests: 8 edge cases the client would hit (bad JSON, unknown orders, real errors, spacing in questions) | 40 |
| Quality: lint clean with nothing unfinished, a commit per milestone, the client update | 20 |
| **Pass mark** | **70** |

Push as many times as you like before Sunday 11:59 pm. Your best score counts.
Do not change the files in `tests/`: the evaluator uses its own copy.

## After you pass

**Resume line:** Built a support-ticket assistant that triages tickets into structured JSON, answers order-status questions through LLM tool calling, retries timeouts with exponential backoff and caches repeat questions to cut model cost.

**Be ready to explain in an interview:** why only timeouts are retried; why the model's JSON is checked before use; how the model asks for a tool and who actually runs it; how your cache key works and what it saves.
