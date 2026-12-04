"""
Tiny retrieval check: does the right handbook page land in the top-k?
No LLM call and no dependencies.  Usage:  uv run eval_retrieval.py
"""

from api.ask import retrieve

CASES = [
    ("What time do you open on Saturday?", 2),
    ("Can I book a video appointment?", 3),
    ("What should I bring to my first visit?", 4),
    ("How much is the fee if I miss an appointment?", 5),
    ("Do you take Coastal Mutual insurance?", 6),
    ("How long does a repeat prescription take?", 7),
    ("When will my blood test results be ready?", 8),
    ("Can I get a flu shot without booking?", 9),
    ("How do I make a complaint?", 10),
    # paraphrases with little word overlap -- the hard case for keyword search
    ("Is there somewhere to leave my car?", 1),
    ("I can't afford my bill, what are my options?", 6),
    ("Can someone else be in the room during my exam?", 10),
]

top1 = top4 = 0
for question, page in CASES:
    pages = [h["page"] for h in retrieve(question)]
    top1 += pages[0] == page
    top4 += page in pages
    print(f"{'OK ' if pages[0] == page else 'MISS'} p{page:<2} -> {pages}  {question}")
print(f"\nhit@1 {top1}/{len(CASES)}   hit@4 {top4}/{len(CASES)}")
