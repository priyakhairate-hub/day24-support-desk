import desk
from conftest import reply


def test_m2_reads_clean_json(model, sleeps):
    model(reply('{"category": "refund", "urgency": 2, "summary": "Wants a refund for earbuds"}'))
    assert desk.triage("I want a refund for the earbuds") == {
        "category": "refund", "urgency": 2, "summary": "Wants a refund for earbuds"}


def test_m2_reads_json_in_fences_after_a_sentence(model, sleeps):
    model(reply('Sure! Here it is:\n```json\n{"category": "warranty", "urgency": 1, "summary": "Mixer stopped"}\n```'))
    got = desk.triage("My mixer stopped working")
    assert got["category"] == "warranty" and got["urgency"] == 1, f"got {got}"
