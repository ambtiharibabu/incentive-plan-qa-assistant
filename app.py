import streamlit as st
import pandas as pd
import os
from src.query import ask

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title = "Incentive Plan Q&A",
    page_icon  = "💼",
    layout     = "wide"
)

# ── SIDEBAR — RAGAS SCORES ────────────────────────────────────────────────────
with st.sidebar:
    st.header("📊 Evaluation Scorecard")
    scorecard_path = "outputs/ragas_scorecard.csv"

    if os.path.exists(scorecard_path):
        df = pd.read_csv(scorecard_path)
        st.metric("Faithfulness",      f"{df['faithfulness'].mean():.3f}")
        st.metric("Answer Relevancy",  f"{df['answer_relevancy'].mean():.3f}")
        st.metric("Context Precision", f"{df['context_precision'].mean():.3f}")
        st.caption("Scores based on 20 eval queries")

        if os.path.exists("outputs/ragas_chart.png"):
            st.image("outputs/ragas_chart.png", use_container_width=True)
    else:
        st.info("Run evaluate.py to generate scores.")

    st.divider()
    st.caption("🔒 Compliance note: embeddings run locally via ONNX. No plan data sent to cloud.")

# ── MAIN CHAT UI ──────────────────────────────────────────────────────────────
st.title("💼 Incentive Plan Q&A Assistant")
st.caption("Ask questions about sales compensation plans, eligibility rules, payout tiers, and SPM configuration.")

# initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# render existing chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "sources" in msg:
            st.caption("📄 Sources: " + ", ".join(msg["sources"]))

# chat input
if prompt := st.chat_input("e.g. What is the payout cap for Plan A?"):

    # show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # run pipeline and show answer
    with st.chat_message("assistant"):
        with st.spinner("Searching plan documents..."):
            answer, sources = ask(prompt)
        st.markdown(answer)
        st.caption("📄 Sources: " + ", ".join(sources))

    st.session_state.messages.append({
        "role":    "assistant",
        "content": answer,
        "sources": sources,
    })