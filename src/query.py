import os
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # reads OPENROUTER_API_KEY from .env

# ── CLIENTS ───────────────────────────────────────────────────────────────────
embed_fn   = DefaultEmbeddingFunction()
client     = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection(name="incentive_plans", embedding_function=embed_fn)

llm = OpenAI(
    api_key  = os.getenv("OPENROUTER_API_KEY"),
    base_url = "https://openrouter.ai/api/v1",  # OpenRouter drop-in for OpenAI
)

# ── RETRIEVE ──────────────────────────────────────────────────────────────────
def retrieve(question, n_results=3):
    results = collection.query(
        query_texts = [question],
        n_results   = n_results,
    )
    chunks  = results["documents"][0]    # list of top-3 chunk texts
    sources = [m["source"] for m in results["metadatas"][0]]  # source filenames
    return chunks, sources

# ── GENERATE ──────────────────────────────────────────────────────────────────
def generate(question, chunks):
    context = "\n\n---\n\n".join(chunks)  # join chunks with separator for clarity
    prompt  = f"""You are a Sales Compensation Admin assistant. Answer the question 
using ONLY the context below. If the answer is not in the context, say 
"Not found in plan documents."

CONTEXT:
{context}

QUESTION: {question}
ANSWER:"""

    response = llm.chat.completions.create(
        model = "deepseek/deepseek-chat",   # free tier on OpenRouter
        messages = [{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()

# ── MAIN QUERY FUNCTION ───────────────────────────────────────────────────────
def ask(question):
    chunks, sources = retrieve(question)
    answer          = generate(question, chunks)
    return answer, sources

# ── QUICK TEST (runs only when script is called directly) ─────────────────────
if __name__ == "__main__":
    print("Key loaded:", os.getenv("OPENROUTER_API_KEY")[:4] + '...' if os.getenv("OPENROUTER_API_KEY") else 'None' )
    test_q = "What is the minimum attainment threshold to qualify for a payout?"
    answer, sources = ask(test_q)
    print(f"\nQ: {test_q}")
    print(f"\nA: {answer}")
    print(f"\nSources: {sources}")