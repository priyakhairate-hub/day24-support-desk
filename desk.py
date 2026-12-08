"""Brightmart Support Desk v0. YOU build this file, one milestone at a time.

Each function says WHAT it must do. HOW you write it is up to you: for or while,
helper functions, any style. The tests check only the outcome.
Always call the model as llm.chat(...) (not "from llm import chat"), so the tests can stand in for it.
"""
import json
import time

import llm
import orders

PRICES = {"in": 15, "out": 60}          # rupees per 1 million tokens (small-model)
ORDER_TOOL = {
    "name": "get_order",
    "description": "Look up a Brightmart order by its id, for example BM-1042",
    "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
}
TRIAGE_PROMPT = open("prompts/triage_v1.txt", encoding="utf-8").read()


class ServiceBusy(Exception):
    """Raised when the model is still timing out after 3 tries."""


# ---------------------------------------------------------------- Milestone 1 · reliable model call
def call_llm(messages, tools=None):
    """Call llm.chat(messages, tools=tools, temperature=0) and return its reply.

    - If it raises llm.LLMTimeout, wait and try again: 3 tries in total.
      Wait 0.5 s before the 2nd try and 1 s before the 3rd (double each time). Use time.sleep.
    - After 3 timeouts, raise ServiceBusy.
    - Any other error is a real bug: let it go up straight away, do not retry it.
    """
    delay = 0.5
    for attempt in range(3):
        try:
            reply = llm.chat(messages, tools=tools, temperature=0)
        except llm.LLMTimeout:
            if attempt == 2:
                raise ServiceBusy("model still timing out after 3 tries")
            time.sleep(delay)
            delay *= 2
            continue
        STATS["model_calls"] += 1
        u = reply.get("usage") or {}
        STATS["cost"] += (u.get("in", 0) * PRICES["in"] + u.get("out", 0) * PRICES["out"]) / 1_000_000
        return reply


# ---------------------------------------------------------------- Milestone 2 · triage a ticket
def triage(ticket):
    """Return {"category": ..., "urgency": ..., "summary": ...} for one ticket.

    - Ask the model with call_llm: system message = TRIAGE_PROMPT, user message = the ticket.
    - The reply's "content" holds JSON, but it may be wrapped in ```json fences or have a sentence before it.
    - category must be one of llm.CATEGORIES; anything else becomes "other".
    - urgency must be 1, 2 or 3; a bigger number becomes 3, a smaller one 1, a missing or bad value 2.
    - summary is at most 120 characters.
    - If there is no JSON you can read, return {"category": "other", "urgency": 2, "summary": first 120 characters of the ticket}.
    """
    reply = call_llm([{"role": "system", "content": TRIAGE_PROMPT}, {"role": "user", "content": ticket}])
    text = reply.get("content") or ""
    start, end = text.find("{"), text.rfind("}")
    try:
        data = json.loads(text[start:end + 1]) if start != -1 and end > start else None
    except json.JSONDecodeError:
        data = None
    if not isinstance(data, dict):
        return {"category": "other", "urgency": 2, "summary": ticket[:120]}
    category = data.get("category") if data.get("category") in llm.CATEGORIES else "other"
    try:
        urgency = min(3, max(1, int(data.get("urgency"))))
    except (TypeError, ValueError):
        urgency = 2
    return {"category": category, "urgency": urgency, "summary": str(data.get("summary", ""))[:120]}


# ---------------------------------------------------------------- Milestone 3 · answer order questions with a tool
def answer_order_question(question):
    """Answer a customer's question, looking up their order when the model asks for it.

    - Call call_llm with the user's question and tools=[ORDER_TOOL].
    - If the reply has a "tool_call" for get_order, run orders.get_order(order_id).
      Send the result back to the model as a message {"role": "tool", "name": "get_order", "content": <JSON text>}
      (for an unknown order send {"error": "not found", "order_id": ...}), call the model again, return its content.
    - If there is no tool call, return the reply's content.
    """
    messages = [{"role": "user", "content": question}]
    reply = call_llm(messages, tools=[ORDER_TOOL])
    call = reply.get("tool_call")
    if not call or call.get("name") != "get_order":
        return reply.get("content")
    order_id = call["arguments"]["order_id"]
    order = orders.get_order(order_id)
    result = order if order else {"error": "not found", "order_id": order_id}
    messages.append({"role": "assistant", "content": None, "tool_call": call})
    messages.append({"role": "tool", "name": "get_order", "content": json.dumps(result)})
    return call_llm(messages).get("content")


# ---------------------------------------------------------------- Milestone 4 · cache and cost
STATS = {"model_calls": 0, "cache_hits": 0, "cost": 0.0}
CACHE = {}


def answer(question):
    """Like answer_order_question, but the same question is answered from a cache.

    - Two questions are the same if they match after lower-casing and collapsing spaces.
    - A cache hit makes no model call and adds 1 to STATS["cache_hits"].
    - Every successful model reply adds 1 to STATS["model_calls"] and its cost to STATS["cost"]:
      (usage["in"] * PRICES["in"] + usage["out"] * PRICES["out"]) / 1_000_000 rupees.
      (Hint: the best place to count this is inside call_llm.)
    """
    key = " ".join(question.lower().split())
    if key in CACHE:
        STATS["cache_hits"] += 1
        return CACHE[key]
    CACHE[key] = answer_order_question(question)
    return CACHE[key]


def stats():
    """Return a copy of STATS."""
    return dict(STATS)
