import streamlit as st
from src.config import settings
from src.rag_pipeline import RAGPipeline

# simple streamlit ui to inspect retrieval results and answers side by side
st.set_page_config(page_title="BRINEWATCH - Pelagic-4 RAG Copilot", page_icon="🌊", layout="wide")

st.title("BRINEWATCH - Pelagic-4 Incident & Compliance Copilot")
st.caption("grounded lookup across sops, brine permits, incident logs, membrane recalls, waivers, and escalation rules.")

with st.sidebar:
    st.header("Retrieval Controls")
    top_k = st.slider("Top-K Chunks", min_value=1, max_value=10, value=settings.top_k)
    score_threshold = st.slider(
        "Similarity Threshold",
        min_value=0.0,
        max_value=0.95,
        value=settings.default_score_threshold,
        step=0.05,
    )
    temperature = st.slider("LLM Temperature", min_value=0.0, max_value=1.0, value=0.1, step=0.05)

    st.divider()
    st.subheader("Metadata Filters")
    doc_type = st.selectbox("Document Type", ["all", "architecture", "sop", "regulatory", "incident", "bulletin", "maintenance", "waiver", "policy", "glossary"])
    department = st.selectbox("Department", ["all", "engineering", "operations", "compliance", "maintenance"])
    status = st.selectbox("Status", ["all", "active", "superseded"])

    st.divider()
    st.subheader("Test Scenarios")
    sample_queries = [
        "Train B tripped at 69 bar on Oct 14. What SOP applies, is Train B under a membrane recall or waiver, and what is the escalation SLA?",
        "What is the brine salinity limit at Outfall OUT-02 during the kelp bloom window in October?",
        "Does Train C have an active waiver for its membrane lot, and until when?",
        "What is the emergency evacuation protocol for a hydrogen sulfide leak on Subsea Intake Header IN-01?",
    ]
    selected_sample = st.selectbox("Load Sample Query", [""] + sample_queries)

query = st.text_area(
    "ask a question about pelagic-4 operations or compliance:",
    value=selected_sample if selected_sample else "",
    height=90,
    placeholder="e.g., what is the automatic ro trip pressure under active sop v4.0?",
)

if st.button("Run Retrieval & Answer", type="primary"):
    if not query.strip():
        st.warning("type a question first before running.")
    else:
        with st.spinner("checking qdrant and generating grounded answer..."):
            pipeline = RAGPipeline()
            result = pipeline.ask(
                query=query.strip(),
                top_k=top_k,
                score_threshold=score_threshold,
                doc_type=doc_type,
                department=department,
                status=status,
                temperature=temperature,
            )

        if result.refused:
            st.warning(result.answer)
        else:
            st.markdown("### Grounded Answer")
            st.write(result.answer)

        st.markdown(f"### Retrieved Sources ({len(result.chunks)})")
        if not result.chunks:
            st.info("nothing passed the similarity threshold.")
        for idx, ch in enumerate(result.chunks, start=1):
            fname = ch.payload.get("file_name", "unknown")
            doc_status = ch.payload.get("status", "")
            with st.expander(f"#{idx} — {fname} | status={doc_status} | score={ch.score:.4f}"):
                st.text(ch.text)
                st.json(ch.payload)
