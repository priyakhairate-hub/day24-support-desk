"""Given. Runs your desk on 20 real-looking tickets:  python app.py
Prints the triage table, answers to order questions and the cost report you need for CLIENT_UPDATE.md."""
import json
from collections import Counter

import desk

tickets = [json.loads(line) for line in open("data/tickets.jsonl", encoding="utf-8")]
counts = Counter()
print(f"{'id':4} {'category':13} {'urg':3}  summary")
for t in tickets:
    try:
        tri = desk.triage(t["text"])
    except desk.ServiceBusy:
        print(f"{t['id']:4} model busy, ticket left for a human")
        continue
    counts[tri["category"]] += 1
    print(f"{t['id']:4} {tri['category']:13} {tri['urgency']:<3}  {tri['summary'][:70]}")
    if tri["category"] == "order_status":
        print(f"     -> {desk.answer(t['text'])}")
s = desk.stats()
print("\nTickets by category:", dict(counts))
print(f"Model calls: {s['model_calls']}   answered from cache: {s['cache_hits']}   cost: ₹{s['cost']:.4f}")
print(f"Estimated cost for 10,000 tickets a month: ₹{s['cost'] / len(tickets) * 10_000:,.2f}")
