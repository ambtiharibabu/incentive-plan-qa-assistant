import json
import os
import pandas as pd
import matplotlib.pyplot as plt
from openai import OpenAI
from dotenv import load_dotenv
from query import retrieve, generate

load_dotenv()

llm = OpenAI(
    api_key  = os.getenv("OPENROUTER_API_KEY"),
    base_url = "https://openrouter.ai/api/v1",
)

# ── SCORING HELPERS ───────────────────────────────────────────────────────────
def score_faithfulness(answer, chunks):
    """Does the answer only use information from the retrieved chunks?"""
    context = "\n\n".join(chunks)
    prompt  = f"""Rate from 0.0 to 1.0: does this answer use ONLY information 
from the context below? 1.0 = fully grounded, 0.0 = contains hallucinations.
Respond with a single float number only.

CONTEXT: {context}
ANSWER: {answer}"""
    r = llm.chat.completions.create(
        model    = "deepseek/deepseek-chat",
        messages = [{"role": "user", "content": prompt}],
    )
    try:
        return float(r.choices[0].message.content.strip())
    except:
        return 0.5  # fallback if model returns non-numeric

def score_answer_relevancy(question, answer):
    """Does the answer actually address the question asked?"""
    prompt = f"""Rate from 0.0 to 1.0: how well does this answer address the question?
1.0 = directly and completely answers it, 0.0 = irrelevant or off-topic.
Respond with a single float number only.

QUESTION: {question}
ANSWER: {answer}"""
    r = llm.chat.completions.create(
        model    = "deepseek/deepseek-chat",
        messages = [{"role": "user", "content": prompt}],
    )
    try:
        return float(r.choices[0].message.content.strip())
    except:
        return 0.5

def score_context_precision(question, chunks, ground_truth):
    """Were the retrieved chunks actually useful for answering the question?"""
    context = "\n\n".join(chunks)
    prompt  = f"""Rate from 0.0 to 1.0: how relevant are these retrieved passages 
to answering the question correctly? Compare against the ground truth.
1.0 = highly relevant, 0.0 = retrieved wrong content.
Respond with a single float number only.

QUESTION: {question}
GROUND TRUTH: {ground_truth}
RETRIEVED CONTEXT: {context}"""
    r = llm.chat.completions.create(
        model    = "deepseek/deepseek-chat",
        messages = [{"role": "user", "content": prompt}],
    )
    try:
        return float(r.choices[0].message.content.strip())
    except:
        return 0.5

# ── LOAD EVAL PAIRS ───────────────────────────────────────────────────────────
with open("data/eval_pairs.json") as f:
    pairs = json.load(f)

# ── RUN EVALUATION ────────────────────────────────────────────────────────────
rows = []
print("Running evaluation on 20 questions...\n")

for i, pair in enumerate(pairs):
    q  = pair["question"]
    gt = pair["ground_truth"]

    chunks, sources = retrieve(q)
    answer          = generate(q, chunks)

    f_score  = score_faithfulness(answer, chunks)
    r_score  = score_answer_relevancy(q, answer)
    p_score  = score_context_precision(q, chunks, gt)

    rows.append({
        "question":          q,
        "answer":            answer,
        "ground_truth":      gt,
        "faithfulness":      f_score,
        "answer_relevancy":  r_score,
        "context_precision": p_score,
        "sources":           ", ".join(sources),
    })
    print(f"  [{i+1}/20] F={f_score:.2f} R={r_score:.2f} P={p_score:.2f} — {q[:55]}...")

# ── SAVE CSV ──────────────────────────────────────────────────────────────────
os.makedirs("outputs", exist_ok=True)
df = pd.DataFrame(rows)
df.to_csv("outputs/ragas_scorecard.csv", index=False)
print(f"\n✅ Scorecard saved to outputs/ragas_scorecard.csv")

# ── SUMMARY ───────────────────────────────────────────────────────────────────
summary = {
    "context_precision": df["context_precision"].mean(),
    "faithfulness":      df["faithfulness"].mean(),
    "answer_relevancy":  df["answer_relevancy"].mean(),
}
print("\nFinal Scores:")
for k, v in summary.items():
    print(f"  {k}: {v:.3f}")

# ── BAR CHART ─────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(summary.keys(), summary.values(), color=["#4C72B0", "#DD8452", "#55A868"])
ax.set_ylim(0, 1.0)
ax.set_ylabel("Score")
ax.set_title("Evaluation Scorecard — Incentive Plan Q&A Assistant")

for bar, val in zip(ax.patches, summary.values()):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
            f"{val:.3f}", ha="center", fontsize=11)

plt.tight_layout()
plt.savefig("outputs/ragas_chart.png", dpi=150)
print("✅ Chart saved to outputs/ragas_chart.png")