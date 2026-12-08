import desk
import orders


def test_m3_answers_with_the_order_status(steady_llm, sleeps):
    got = desk.answer_order_question("Where is my order BM-1042?")
    assert "out for delivery" in got, f"the answer should use the order data, got: {got!r}"


def test_m3_looks_up_the_order_the_model_asked_for(steady_llm, sleeps, monkeypatch):
    seen = []
    real = orders.get_order
    monkeypatch.setattr(orders, "get_order", lambda oid: seen.append(oid) or real(oid))
    desk.answer_order_question("Has BM-1077 been delivered?")
    assert seen == ["BM-1077"], f"get_order should be called once with BM-1077, calls: {seen}"
