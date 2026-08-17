# Project report — simple student-friendly summary

## Quick results

- Pronoun follow-up accuracy: baseline 0.01 → improved 1.00
- Recall@1: baseline 0.59 → improved 1.00
- Overall accuracy: baseline 0.59 → improved 1.00

You can reproduce the run with:

```bash
python dataset.py
python eval.py
python -m pytest test_retriever.py -q
```

## What I changed (plain English)

The old retriever only looked at the last message in a conversation. So when someone asked "What was the stock level right after it?", the retriever had no idea what "it" meant and picked the wrong record.

I changed the retriever to look at the whole conversation when building the query, so it can see the earlier message that names the item and date. I also added a small tweak that gives extra weight to numeric matches (like quantities), which helps pick the right record when several look similar.

## Limitations (be honest)

- This is a simple fix and works well for the small, synthetic data used here.
- It depends on token overlap and exact numbers, so it may fail on typos, synonyms, or different date formats.
- Prepending full conversation history will grow with very long chats and could hide the main question.

If this were a real product, I'd switch to semantic embeddings (local sentence embeddings) and a compact context window to make it robust.

## Short answers to some common questions

- Why can't fine-tuning alone fix random IDs like `R89334367`?
	- Random IDs have no pattern to learn. You need a retriever to fetch the exact current value from the database.

- Why does Recall@1 limit answer accuracy?
	- If the retriever doesn't fetch the correct record, the model never sees the right fact. Improving the retriever (e.g., with embeddings) raises that upper bound; improving model formatting or instruction-following only helps after the right fact is already provided.

- Is fine-tuning ever useful if retrieval solves facts?
	- Yes — for tone, output format, and reducing hallucinations. Retrieval provides the facts, fine-tuning helps present them correctly.

- Two constraints for fully offline local systems:
	1. Memory and storage limits — big embedding models and huge vector indices are hard to run locally.
	2. Compute and latency — expensive re-ranking or large cross-encoders are slow on limited hardware.

---

If you want, I can make this even simpler (bullet-point answers for a presentation) or generate a short slide text. Tell me which style you prefer.
