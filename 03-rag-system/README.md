# BRINEWATCH — Pelagic-4 Desalination Incident & Compliance Copilot

Yes, an actual desalination plant. Pelagic-4 takes ocean water, makes fresh water, and shoves salty brine back into the sea—and when alarms, permits, waivers, and suspicious membrane batches start stacking up, nobody wants to speed-read ten files mid-shift.

## How the RAG System Works (Zero PhD Required)

1. **Read the plant rulebook:** Loads 10 cross-referenced Markdown and JSON files covering plant architecture, RO shutdown SOPs, brine discharge permits, incident logs, vendor bulletins, membrane installs, waivers, and escalation rules.
2. **Chop and embed:** Splits those docs into 22 chunks and turns each chunk into a 3072-dim vector using gemini-embedding-001.
3. **Store in Qdrant:** Saves the vectors locally in Qdrant (brinewatch_docs) so we search by meaning instead of praying Ctrl+F guesses the right word.
4. **Answer with receipts:** Pulls the relevant chunks for your question and asks gemini-2.5-flash to answer from the plant docs instead of making up fake compliance rules.

## Quickstart

1. Start Qdrant: docker compose up -d
2. Install dependencies: pip install -r requirements.txt
3. Add your GEMINI_API_KEY to .env (see .env.example).
4. Ingest the Pelagic-4 dataset: python -m src.ingest
5. Launch the Streamlit app: streamlit run app.py
