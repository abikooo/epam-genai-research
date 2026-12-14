# Module 4 - Advanced RAG

## Overview

An enhanced Retrieval-Augmented Generation system for
industrial desalination plant documentation.

This project extends the Module 3 RAG system with automated
retrieval evaluation and six experimental improvements.

## Results

| Configuration | FER@4 | Relative improvement |
|---|---:|---:|
| Baseline | 48.44% | - |
| Chunk repair | 56.25% | +16.1% |
| Graph retrieval | 56.25% | +16.1% |
| Hybrid retrieval | 57.81% | +19.4% |
| LLM query rewriting | 54.69% | +12.9% |
| Parent-document retrieval | 60.94% | +25.8% |
| Deterministic query expansion | 78.13% | +61.3% |

Required improvement: 30%.

Achieved improvement: 61.3%.

The original benchmark passed the predefined acceptance
criteria, with a positive paired bootstrap confidence interval.

Additional validation achieved a 47.4% relative improvement,
although its confidence interval included zero.

## Architecture

- Gemini embeddings
- Qdrant vector database
- Parent-document indexing
- Deterministic query expansion
- BM25 lexical retrieval
- Reciprocal rank fusion
- Gemini answer generation
- Streamlit interface

## Setup

Install dependencies:

    python -m pip install -r requirements.txt

Copy .env.example to .env and configure GEMINI_API_KEY.

Start Qdrant:

    docker compose up -d

Set RETRIEVAL_MODE=expansion in .env.

Index the documents:

    python -m src.ingest

Launch the application:

    python -m streamlit run app.py

## Automated Evaluation

Run the baseline:

    python -m eval.run_eval --config baseline

Run the enhanced configuration:

    python -m eval.run_eval --config iter6_expansion

Other experimental configurations:

    python -m eval.run_eval --config iter1_chunking
    python -m eval.run_eval --config iter2_graph
    python -m eval.run_eval --config iter3_hybrid
    python -m eval.run_eval --config iter4_rewrite
    python -m eval.run_eval --config iter5_parent

Evaluation requires a valid Gemini API key.

## Project Structure

- data/ - Industrial plant documents
- src/ - RAG implementation and retrieval enhancements
- eval/ - Evaluation datasets, scripts and measured results
- REPORT.md - Detailed experimental report
- app.py - Application interface

## Evaluation Report

See [REPORT.md](REPORT.md) for metric justification,
experimental methodology, operational conditions, results,
statistical analysis, context cost comparison and limitations.

Raw evaluation results are available in the eval/ directory.

## Demo Video

[![Watch the demo](https://img.youtube.com/vi/073xkhkEDKQ/0.jpg)](https://youtu.be/073xkhkEDKQ)

[Watch the Module 4 Advanced RAG demo on YouTube](https://youtu.be/073xkhkEDKQ)
