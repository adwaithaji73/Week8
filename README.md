# Smart Document Router

A production-style Week 8 capstone project using:
- FastAPI
- LangChain
- Ollama
- Pydantic
- Docker
- Streamlit
- Two-turn document pipeline

## Pipeline
1. Classify document type: `INVOICE`, `RECEIPT`, `CONTRACT`, `REPORT`, `OTHER`
2. Extract structured JSON based on the document type
3. Track input tokens, output tokens, and inference time
4. Retry gracefully if classification fails

## Local setup

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env