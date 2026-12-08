import pytest

import desk
import llm
from conftest import reply


def test_m1_retries_after_timeouts(model, sleeps):
    m = model(llm.LLMTimeout("slow"), llm.LLMTimeout("slow"), reply("hello"))
    got = desk.call_llm([{"role": "user", "content": "hi"}])
    assert got["content"] == "hello", "call_llm should return the reply once a try succeeds"
    assert len(m.calls) == 3, f"expected 3 tries, the model was called {len(m.calls)} times"


def test_m1_gives_up_after_3_tries(model, sleeps):
    m = model(llm.LLMTimeout(), llm.LLMTimeout(), llm.LLMTimeout(), reply("too late"))
    with pytest.raises(desk.ServiceBusy):
        desk.call_llm([{"role": "user", "content": "hi"}])
    assert len(m.calls) == 3, f"expected exactly 3 tries, got {len(m.calls)}"
