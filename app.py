import os
import streamlit as st
from reader.search import SAMPLE, extract, rank
from reader.client import ask

st.set_page_config(page_title="Document Lens", page_icon="📖", layout="wide")
url = os.getenv("LENS_API_URL")
st.html("""
<style>
.block-container{max-width:1190px;padding:4rem 4% 2rem}
.lens{padding:28px 32px;border-radius:18px;background:radial-gradient(circle at 95% 110%,transparent 0 35px,#68cfb633 36px 37px,transparent 38px 70px,#68cfb633 71px 72px,transparent 73px 105px,#68cfb633 106px 107px,transparent 108px 140px,#68cfb633 141px 142px,transparent 143px),linear-gradient(105deg,#102934,#12554e);color:#edf9f7}
.lens h1{font:500 clamp(32px,5vw,46px) Georgia,serif;color:white;letter-spacing:-1px;padding:8px 0}
.lens small,.rank{font-size:11px;letter-spacing:2px;font-weight:700;color:#9be3cb}
.rank{color:#10685d;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
[data-testid="stText"] pre{font:18px/1.6 Georgia,serif;white-space:pre-wrap;overflow-wrap:anywhere}
[data-testid="stForm"]{background:white}
</style>
<header class="lens"><small>RESEARCH WORKSPACE</small><h1>Document Lens</h1>
Search a document and read the original passages behind each match.</header>
""")
left, right = st.columns([1, 2], gap="large")
with left:
    with st.container(border=True):
        st.subheader("Document")
        upload = st.file_uploader("PDF or UTF-8 text", type=["pdf", "txt"])
        pdf = bool(upload and upload.name.lower().endswith(".pdf"))
        data = upload.getvalue() if upload else SAMPLE.encode()
        if not upload:
            st.caption("Sample document  ·  Library handbook")
        st.caption("10 MB maximum · 150 PDF pages · Selectable text only")
        remote = bool(url and pdf and st.checkbox("Generate an answer via the configured API"))
        if remote:
            st.warning("Each search uploads a copy to the backend for storage and sends passages to OpenAI.")
        else:
            st.caption("Processed on the Streamlit server without an external AI call. Use non-sensitive documents.")
        try:
            chunks = extract(data, pdf)
        except Exception:
            st.error("Could not read this file. Check the format, size and password protection.")
            st.stop()
        if not chunks:
            st.warning("No readable text found. Try a searchable PDF or a text file.")
            st.stop()
        st.metric("Searchable passages", len(chunks))
with right:
    st.subheader("Search passages")
    if not upload:
        topic = st.segmented_control("Explore the handbook", ["Borrowing", "Opening hours", "Study rooms"], default="Borrowing")
        prompts = {"Borrowing": "How many books can members borrow?",
                   "Opening hours": "opens weekdays", "Study rooms": "study room"}
    with st.form("search"):
        query = st.text_input("Question or keywords", value="" if upload else prompts.get(topic, ""),
                              max_chars=500, key=upload.file_id if upload else str(topic))
        run = st.form_submit_button("Find evidence", type="primary", icon=":material/search:", width="stretch")
    if run and not query.strip():
        st.warning("Enter a question or keywords.")
    elif (run or not upload) and query.strip():
        if remote and run:
            try:
                with st.spinner("Processing the PDF and generating an answer…"):
                    result = ask(url, data, query)
                st.subheader("Generated answer")
                st.text(result["answer"]["summary"])
                for point in result["answer"]["key_points"]:
                    st.text("• " + point)
                for ref in result["citations"]:
                    st.caption(f"API chunk {ref['chunk_id']} · Page {ref['page_number'] or 'unknown'}")
            except Exception:
                st.warning("The API could not return an answer. Local search is still available.")
        hits = rank(chunks, query)
        st.subheader("Matching passages")
        st.caption("Ranked by TF-IDF cosine similarity. Scores measure word overlap, not factual confidence.")
        if not hits:
            st.info("No matching terms. Try words from the document.")
        notes = []
        for position, (number, page, passage, score) in enumerate(hits, 1):
            with st.container(border=True):
                source = f"Page {page}  ·  " if pdf else ""
                st.html(f'<div class="rank"><span>{position:02}　 {source}Passage {number}</span>'
                        f'<span>Similarity {score:.3f}</span></div>')
                st.text(passage)
                notes.append(f"{source}Passage {number} | Similarity {score:.3f}\n{passage}")
        if notes:
            name = upload.name if upload else "Library handbook"
            st.download_button("Download passages", f"{name}\n{query}\n\n" + "\n\n".join(notes),
                               "document-lens.txt", "text/plain", on_click="ignore")
    else:
        st.info("Enter a question to search your document.")
