import desk
import llm


def test_m4_repeat_question_is_answered_from_cache(steady_llm, sleeps, monkeypatch):
    calls = []
    real = llm.chat
    monkeypatch.setattr(llm, "chat", lambda *a, **k: calls.append(1) or real(*a, **k))
    first = desk.answer("Is BM-1101 shipped yet?")
    n = len(calls)
    second = desk.answer("Is BM-1101 shipped yet?")
    assert second == first, "a cached answer must be the same answer"
    assert len(calls) == n, "the second, identical question should not call the model"


def test_m4_stats_count_calls_and_cache_hits(steady_llm, sleeps):
    before = desk.stats()
    desk.answer("Do you have a store in Kochi?")
    desk.answer("Do you have a store in Kochi?")
    after = desk.stats()
    assert after["model_calls"] - before["model_calls"] == 1, "one model call for a question with no order number"
    assert after["cache_hits"] - before["cache_hits"] == 1, "the repeat should count as one cache hit"
    assert after["cost"] > before["cost"], "the model call should add to the cost"
