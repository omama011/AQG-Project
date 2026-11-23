# AQG Streamlit frontend

The frontend calls the FastAPI backend over HTTP. It does not connect directly to MySQL, Pinecone, or R2.

## Run locally

From this `frontend` directory, create a separate virtual environment, install the frontend dependencies, copy `.env.example` to `.env`, then start the app:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run streamlit_app.py
```

Set `BACKEND_API_URL` in `.env` if the API is not at `http://127.0.0.1:8000`.
