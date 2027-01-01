import requests


def ask(url, data, question):
    base = url.rstrip("/") + "/api/documents"

    def post(path, **kwargs):
        response = requests.post(base + path, timeout=(8, 180), **kwargs)
        response.raise_for_status()
        return response.json()

    doc = post("/upload", files={"file": ("source.pdf", data, "application/pdf")})
    key = int(doc["id"])
    if post(f"/{key}/ingest")["processing_status"] != "completed":
        raise ValueError("Ingestion failed")
    return post("/answer", json={"document_id": key, "question": question, "top_k": 5})
