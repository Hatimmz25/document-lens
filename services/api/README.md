# Document Lens API

This optional DocMind service uses PostgreSQL with the vector extension, sentence-transformers for embeddings and OpenAI for answers. Keep the service private. Its original routes do not enforce user authentication.

Use a separate Python 3.11 environment in services/api. Install the service dependencies with `python -m pip install -r requirements.txt`. Create a PostgreSQL database named docmind and run `CREATE EXTENSION IF NOT EXISTS vector;` in it. Configure a local .env file with your own connection details and key.

```dotenv
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@localhost:5432/docmind
OPENAI_API_KEY=REPLACE_LOCALLY
EMBEDDING_PROVIDER=sbert
EMBEDDING_DIM=384
AUTO_CREATE_TABLES=true
```

Start with `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. Check /docs on that server. The first model download requires internet access. Keep keys out of Git and set LENS_API_URL in the Streamlit process separately.

The client posts to /api/documents/upload, /api/documents/{id}/ingest and /api/documents/answer. The inherited dependency pins and live service require independent integration testing. Review stored uploads and database records after testing.
