"""Test helpers: a scripted stand-in for the model, and a clock that does not really sleep."""
import pytest

import llm


class Script:
    def __init__(self, steps):
        self.steps, self.calls = list(steps), []

    def __call__(self, messages, tools=None, temperature=1.0):
        self.calls.append({"messages": [dict(m) for m in messages], "tools": tools, "temperature": temperature})
        step = self.steps.pop(0) if self.steps else {"content": "ok", "tool_call": None, "usage": {"in": 10, "out": 5}}
        if isinstance(step, BaseException) or (isinstance(step, type) and issubclass(step, BaseException)):
            raise step
        return step


def reply(content=None, tool_call=None, usage=(10, 5)):
    return {"content": content, "tool_call": tool_call, "usage": {"in": usage[0], "out": usage[1]}}


@pytest.fixture
def model(monkeypatch):
    """model(steps...) replaces llm.chat with a script; returns it so you can inspect .calls"""
    def make(*steps):
        s = Script(steps)
        monkeypatch.setattr(llm, "chat", s)
        return s
    return make


@pytest.fixture
def sleeps(monkeypatch):
    waited = []
    monkeypatch.setattr("time.sleep", lambda s: waited.append(s))
    return waited


@pytest.fixture
def steady_llm(monkeypatch):
    """the real offline model, but never timing out"""
    monkeypatch.setattr(llm, "FLAKY_EVERY", 0)
