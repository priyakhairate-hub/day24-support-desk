"""Given. Offline stand-in for an LLM API, so the project runs with no key and no cost.

It behaves like a real chat API in the ways that matter today:
  * chat(messages, tools=None, temperature=1.0) returns a dict:
        {"content": str | None, "tool_call": {"name": ..., "arguments": {...}} | None,
         "usage": {"in": prompt_tokens, "out": answer_tokens}}
  * it sometimes times out (raises LLMTimeout), like a busy API
  * its JSON is not always clean: sometimes wrapped in ```json fences or with a sentence before it
  * when you pass tools and the question needs order data, it asks for the get_order tool
Always call it as llm.chat(...) so the tests can replace it.
"""
import json
import math
import os
import re

CATEGORIES = ["refund", "return", "warranty", "order_status", "other"]


class LLMTimeout(TimeoutError):
    """The model did not answer in time. Retrying usually works."""


_calls = 0
FLAKY_EVERY = int(os.environ.get("NXT_FLAKY_EVERY", "4"))   # every 4th call times out; 0 = never


def _tokens(text):
    return math.ceil(len(text or "") / 4)


def _classify(ticket):
    t = ticket.lower()
    if re.search(r"\bbm-\d+|where is my|not delivered|delivery|tracking", t):
        cat = "order_status"
    elif "refund" in t or "money back" in t:
        cat = "refund"
    elif "warranty" in t or "stopped working" in t or "broken" in t:
        cat = "warranty"
    elif "return" in t or "exchange" in t:
        cat = "return"
    else:
        cat = "other"
    urgency = 3 if re.search(r"urgent|asap|third time|angry|worst|immediately", t) else 2 if "?" in t else 1
    summary = re.sub(r"\s+", " ", ticket).strip()[:100]
    return {"category": cat, "urgency": urgency, "summary": summary}


def _wrap(obj, ticket):
    text = json.dumps(obj)
    style = sum(map(ord, ticket)) % 3
    if style == 1:
        return "```json\n" + json.dumps(obj, indent=2) + "\n```"
    if style == 2:
        return "Sure! Here is the triage:\n" + text
    return text


def chat(messages, tools=None, temperature=1.0):
    global _calls
    _calls += 1
    if FLAKY_EVERY and _calls % FLAKY_EVERY == 0:
        raise LLMTimeout("model did not answer within 10 s")
    prompt = " ".join(str(m.get("content", "")) for m in messages)
    user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    tool_msgs = [m for m in messages if m["role"] == "tool"]
    system = next((m["content"] for m in messages if m["role"] == "system"), "")

    if tool_msgs:                                   # second turn: write the answer from the tool result
        data = json.loads(tool_msgs[-1]["content"])
        if data.get("error"):
            content = f"Sorry, I couldn't find order {data.get('order_id', '')}. Please check the order number."
        else:
            content = (f"Your order {data['order_id']} ({data['item']}) is {data['status']}"
                       + (f", expected by {data['eta']}." if data.get("eta") else "."))
        return {"content": content, "tool_call": None, "usage": {"in": _tokens(prompt), "out": _tokens(content)}}

    m = re.search(r"\bBM-\d+\b", user, re.I)
    if tools and m and any(t.get("name") == "get_order" for t in tools):
        call = {"name": "get_order", "arguments": {"order_id": m.group(0).upper()}}
        return {"content": None, "tool_call": call, "usage": {"in": _tokens(prompt), "out": 12}}

    if "json" in system.lower():                    # triage prompt
        content = _wrap(_classify(user), user)
    else:
        content = "I can help with returns, refunds, warranty and order status. Could you share your order number?"
    return {"content": content, "tool_call": None, "usage": {"in": _tokens(prompt), "out": _tokens(content)}}
