from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from cachetools import TTLCache
from src.rag_generator import get_rag_chain
from src.guardrails import InputGuardrail, OutputFormatter
from typing import List

# 1. Initialize API App
app = FastAPI(title="Groww Facts-Only RAG API")

# Setup CORS for Frontend calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_cache = TTLCache(maxsize=1000, ttl=1800)

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]

# 3. Load RAG Pipeline globally on boot for speed
try:
    print("Booting Pipeline & Connecting to offline vector database...")
    rag_chain, retriever = get_rag_chain()
    print("System active and models loaded!")
except Exception as e:
    print(f"CRITICAL: Failed to load RAG Pipeline. {e}")
    rag_chain, retriever = None, None

@app.post("/v1/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    if not rag_chain:
        raise HTTPException(status_code=500, detail="Backend RAG system is offline due to a model loading error.")
        
    user_message = request.message.strip()
    session_id = request.session_id
    
    if InputGuardrail.contains_pii(user_message):
        return ChatResponse(
            answer="Request Rejected: PII (Personal Identifiable Information) detected. For your security, this query will not be processed.",
            sources=[]
        )
        
    history = session_cache.get(session_id, [])
    history_str = ""
    if history:
        history_str = "\n".join([f"User: {h['u']}\nBot: {h['b']}" for h in history])
    
    # NEW MULTI-URL LOGIC
    docs = retriever.invoke(user_message)
    # Deduplicate URLs securely
    unique_urls = list(dict.fromkeys([d.metadata.get("source_url") for d in docs if d.metadata.get("source_url")]))
    
    try:
        raw_answer = rag_chain.invoke({
            "question": user_message,
            "chat_history": history_str
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM Generation failure: {str(e)}")
        
    # Intelligent Citation Filtering (Semantic URL mapping)
    filtered_sources = []
    text_corpus = (user_message + " " + raw_answer).lower()
    for url in unique_urls:
        if "factsheet.pdf" in url:
            filtered_sources.append(url)
        elif "silver" in url and "silver" in text_corpus: filtered_sources.append(url)
        elif "gold" in url and "gold" in text_corpus: filtered_sources.append(url)
        elif "small" in url and ("small" in text_corpus or "cap" in text_corpus): filtered_sources.append(url)
        elif "liquid" in url and "liquid" in text_corpus: filtered_sources.append(url)
        elif ("china" in url or "personalfn" in url) and "china" in text_corpus: filtered_sources.append(url)

    # Guardrail Refusal Override (Expansive catch-all for when AI has no answer)
    refusal_keywords = [
        "cannot provide financial advice", 
        "information not available",
        "do not have information",
        "no information",
        "not explicitly mentioned",
        "no relevant context"
    ]
    
    if any(k in raw_answer.lower() for k in refusal_keywords):
        filtered_sources = []
    elif not filtered_sources and unique_urls:
        # Fallback to prevent missing citations globally only if it's a valid answer
        filtered_sources = [unique_urls[0]]
        
        
    # Formatting (now only trims sentences)
    final_response = OutputFormatter.format_output(raw_answer, "")
    
    history.append({"u": user_message, "b": raw_answer}) 
    session_cache[session_id] = history[-3:] 
    
    return ChatResponse(answer=final_response, sources=filtered_sources)

if __name__ == "__main__":
    import uvicorn
    print("To test the API, run: uvicorn src.api:app --reload")
    uvicorn.run(app, host="127.0.0.1", port=8000)
