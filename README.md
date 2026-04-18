# Groww Mutual Fund Support Dashboard - Facts-Only RAG System

A full-stack Retrieval-Augmented Generation (RAG) web application built for answering queries related to Mutual Funds securely and factually, strictly backed by official documents and fact sheets.

## Features
- **Facts-Only Generation**: Strict adherence to retrieved knowledge; refuses to answer out-of-context queries.
- **PII Guardrails**: Automatically detects and strips Personal Identifiable Information (like 10-digit phone numbers, Aadhar, and PAN cards) from inputs.
- **Intelligent Citations**: Displays the actual document sources directly within the user interface interface for transparency and compliance.
- **Financial Advice Guardrails**: Refuses to provide any forward-looking financial advice.
- **Responsive UI**: A modern, full-screen conversational interface inspired by high-end financial platforms.

## Tech Stack
- **Backend Framework**: FastAPI (Python)
- **RAG Orchestration**: LangChain
- **LLM Engine**: Llama-3.1-8b-instant (via Groq API)
- **Vector Database**: Chroma DB (Local Offline)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2 (HuggingFace)
- **Frontend**: Vanilla HTML / CSS / JS

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Gamma280/Mutual-fund-RAG.git
   cd Mutual-fund-RAG
   ```

2. **Create a virtual environment (optional but recommended)**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**:
   Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

5. **Run the Backend API**:
   ```bash
   uvicorn src.api:app --reload --host 127.0.0.1 --port 8000
   ```
   The backend API will run at `http://127.0.0.1:8000`.

6. **Run the Frontend**:
   Navigate into the `frontend/` directory and spin up a lightweight HTTP server:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Open your browser and navigate to `http://localhost:8080/`.

## Architecture Details
- **Input Guardrails**: Uses regex mapping and deterministic pattern locking to drop PII immediately.
- **Embeddings & Search**: Utilizes HuggingFace `all-MiniLM-L6-v2` for dense embeddings and a similarity semantic search strategy over offline Chroma DB to balance multi-document (Gold/Silver) context retention.
- **Formatting**: Output is aggressively truncated using NLTK syntax boundaries to ensure the AI doesn't waffle, delivering crisp <= 3 sentence insights.
