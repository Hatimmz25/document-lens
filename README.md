# Document Lens

<!-- demo -->
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://document-lens.streamlit.app/) · [**Live Demo**](https://document-lens.streamlit.app/)

Search a PDF or text file, compare ranked passages and export the wording you want to cite. Each PDF result includes a page number so you can check the source before quoting it.

[Quick start](#quick-start) · [Retrieval](#retrieval) · [Deployment](#deployment) · [Optional API](#optional-generated-answers) · [Tests](#verification)

## Try the sample

Open the app without uploading a file. The built-in library handbook includes three searches.

| Select | What to check in the top passage |
| --- | --- |
| Borrowing | Members can borrow six books for 21 days. |
| Opening hours | The library opens at 9 am on weekdays. |
| Study rooms | Students can reserve a room for two hours per day. |

Choose **Download passages** to save the source name, query, passage references, similarity scores and text in a UTF-8 file.

## Quick start

Use Python 3.12 and run these commands from the project root. Standalone search needs no API key, database or model download.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS and Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). Upload a file and enter a phrase from it to check the ranking.

## Retrieval

| Stage | Implementation |
| --- | --- |
| Extract | [pypdf and UTF-8 decoding](reader/search.py) preserve PDF page references or assign text passage numbers. |
| Split | Each paragraph becomes one or more windows of up to 140 words. Adjacent windows overlap by 20 words. |
| Rank | Scikit-learn encodes words and adjacent word pairs with TF-IDF. Cosine similarity ranks up to five positive matches. |
| Review | The [Streamlit interface](app.py) displays the extracted wording and exports the ranked results. |

Similarity reflects shared vocabulary. A paraphrase can score poorly, and a strong match can still contradict the question. Check the source page before drawing conclusions.

**Input limits** · 10 MB per file, 150 PDF pages and 3,000 passages. Scans require OCR first. Tables and multi-column layouts may lose structure. Page numbers follow file order.

**Privacy** · Standalone search processes uploads on the Streamlit host without writing them to application storage or calling an external AI provider. Use non-sensitive documents on shared deployments.

## Deployment

Connect your GitHub repository to [Streamlit Community Cloud](https://share.streamlit.io/). Choose branch `main`, entry point `app.py` and Python 3.12. Leave secrets empty for standalone search. Keep [the theme and upload settings](.streamlit/config.toml) at the repository root.

After deployment, open the app and check the handbook searches. From PowerShell, add the verified app address to this README and the GitHub website field.

```powershell
$url = Read-Host "Paste the Streamlit app home URL"
py -3.12 scripts/link_demo.py $url
if ($LASTEXITCODE -eq 0) {
    git add README.md
    git commit -m "Link the deployed Document Lens demo"
    git push
    gh repo edit --homepage $url
}
```

## Optional generated answers

The [API service](services/api/README.md) retains the original DocMind application, database models, migration, dependency files and backend tests. Run it separately in a private environment. The Streamlit deployment does not start this service.

Set the environment variable LENS_API_URL to the service origin before starting Streamlit. For example, use `$env:LENS_API_URL = "http://127.0.0.1:8000"` when both processes run on your PC. Upload a PDF and select the generated-answer option. Each submission stores a fresh document, indexes it and sends retrieved text to OpenAI. The API citation identifiers and the independent lexical passage numbers use different indexes. Check answers against the original PDF.

## Verification

Run `.venv\Scripts\python.exe -m unittest discover -s tests` from the root. Tests cover keyword ranking, no-match handling, the Streamlit sample and a mocked API exchange. A live database and provider are needed to verify generated answers.

Adapted from the supplied DocMind snapshot at commit 15423f2818dff05b6b0ecbf77df8e6b1fbcef6e6. The uploaded source contained no license file. Confirm redistribution rights before making the repository public.
