# BRINEWATCH - Desalination Incident & Compliance RAG Copilot

**Demo Video:** [Add public YouTube / Loom / Google Drive link here]

## Overview
BRINEWATCH assists operators at the fictional Pelagic-4 Desalination Plant by retrieving operating limits, seasonal brine discharge permits, membrane lot recalls, active waivers, and escalation rules across 10 cross-referenced Markdown and JSON files.

## Quickstart
1. docker compose up -d
2. pip install -r requirements.txt
3. Edit .env with your DIAL_API_KEY
4. python -m src.ingest
5. streamlit run app.py
