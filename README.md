# 💼 Incentive Plan Q&A Assistant

A RAG-powered assistant that answers natural language questions over simulated sales incentive plan documents — the kind a Sales Comp Admin maintains in an SPM system.

Built to demonstrate: SPM documentation support, requirements gathering, and compliance-aware system design for a **Sales Comp Admin Analyst** role.

---

## Architecture
User Question
│
▼
[Local ONNX Embeddings]        ← no PII leaves machine
│
▼
[ChromaDB Vector Store]        ← retrieves top-3 matching chunks
│
▼
[DeepSeek LLM via OpenRouter]  ← answer generation only
│
▼
Answer + Source Citations

**Compliance design:** Embeddings run 100% locally via `all-MiniLM-L6-v2` (ONNX).
Only retrieved text chunks — never raw documents — are sent to the LLM.

---

## Document Corpus

| Type | Count | Contents |
|---|---|---|
| Plan Design Docs | 15 | Eligibility rules, payout tiers, LOB configs |
| Participant Eligibility Memos | 10 | Simulated HR/legal enrollment confirmations |
| Quarterly Payout Summaries | 10 | Cycle stats, attainment distribution, adjustments |
| SPM Configuration Guides | 10 | Field definitions, workflow rules, integrations |
| Compliance & Audit Policies | 5 | Controls, retention policy, prohibited actions |
| **Total** | **50** | Synthetic documents generated via Python + Faker |

---

## Evaluation Scorecard (20 eval queries)

| Metric | Score | What it measures |
|---|---|---|
| Faithfulness | 0.745 | Answer uses only retrieved context — no hallucination |
| Answer Relevancy | 0.730 | Answer directly addresses the question asked |
| Context Precision | 0.460 | Retrieved chunks matched the question's intent |

![Evaluation Chart](outputs/ragas_chart.png)

> Context Precision reflects the small corpus size (50 short docs). The system correctly
> returns "Not found" rather than hallucinating when context is imprecise — the intended
> behavior for a compliance-sensitive use case.

---

## Sample Q&A

**Q: What is the minimum attainment threshold to qualify for a payout?**
> The minimum attainment threshold to qualify for a payout is 80%.
> *Sources: payout_summary_08.txt, payout_summary_02.txt, payout_summary_07.txt*

**Q: What does the eligibility_flag field mean?**
> The eligibility_flag field indicates whether a participant meets the criteria for
> enrollment. It is marked ELIGIBLE when the participant meets the 90-day tenure
> requirement and has no PIPs on record.
> *Sources: eligibility_01.txt, spm_config_03.txt*

**Q: What approval is required before enrolling a participant?**
> VP-level sign-off is required before participant enrollment, along with HR
> Compensation team approval.

---

## App Screenshot

![App Screenshot](outputs/app_screenshot.png)

---

## Tech Stack

| Tool | Role |
|---|---|
| Python | Orchestration, doc generation, pipeline logic |
| Faker | Generates 50 realistic synthetic plan documents |
| ChromaDB | Local vector store — chunk storage and retrieval |
| all-MiniLM-L6-v2 (ONNX) | Local embeddings — no data leaves machine |
| DeepSeek via OpenRouter | LLM answer generation |
| Streamlit | Chat UI with evaluation scorecard sidebar |
| Matplotlib | RAGAS bar chart visualization |

---

## Folder Structure
incentive-plan-qa-assistant/
├── data/
│   ├── raw_docs/          # 50 synthetic .txt plan documents
│   └── eval_pairs.json    # 20 QA evaluation pairs
├── src/
│   ├── generate_docs.py   # generates synthetic plan docs
│   ├── ingest.py          # chunk + embed + store in ChromaDB
│   ├── query.py           # retrieve + generate answer
│   └── evaluate.py        # evaluation loop + scoring
├── outputs/
│   ├── ragas_scorecard.csv
│   ├── ragas_chart.png
│   └── app_screenshot.png
├── app.py                 # Streamlit Q&A interface
├── requirements.txt
└── README.md

---

## Run Locally

```bash
git clone https://github.com/ambtiharibabu/incentive-plan-qa-assistant.git
cd incentive-plan-qa-assistant
pip install -r requirements.txt

# Generate docs and ingest
python src/generate_docs.py
python src/ingest.py

# Run the app
streamlit run app.py
```

Add a `.env` file with:
OPENROUTER_API_KEY=your_key_here