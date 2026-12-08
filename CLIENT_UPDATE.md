# Update for Brightmart · Support Desk v0

Hi Meera, the first version of the support desk is ready to try.

- **What it does:** reads each ticket, tags it as refund, return, warranty, order status or other, marks how urgent it is (1 to 3), and answers "where is my order" questions directly from the order system.
- **On the 20 sample tickets:** 6 order status, 5 refund, 4 return, 3 warranty, 2 other. 4 tickets were marked urgent (3).
- **Order questions:** all 6 were answered automatically, including one wrong order number, where it asked the customer to check the number.
- **Cost:** 30 model calls and 1 repeat question answered from the cache, ₹0.08 in total. For 10,000 tickets a month that is about ₹38.
- **When the AI is slow:** it retries 3 times; if it is still down, the ticket goes to an agent instead of failing.

**Risk:** a short order question like "where is my order bm-1042" was marked low urgency even though the customer may be waiting.
**I recommend next:** a two-week trial on live email tickets, with an agent checking every urgent tag, and urgency rules agreed with your team.
