# Facts-Only Mutual Fund FAQ Assistant: Architecture Design

Based on the provided `docs/Problemstatement.md`, here is the technical architecture designed to prioritize strict adherence to facts, eliminate hallucination and advice, and securely handle concurrent users.

### Target Corpus (Web Sources)
The retrieval context is strictly limited to the following official scheme URLs:
1. https://groww.in/mutual-funds/axis-silver-fof-direct-growth
2. https://groww.in/mutual-funds/axis-small-cap-fund-direct-growth
3. https://groww.in/mutual-funds/axis-greater-china-equity-fof-direct-growth
4. https://groww.in/mutual-funds/axis-liquid-direct-fund-growth
5. https://groww.in/mutual-funds/axis-gold-fund-direct-growth

---

## 1. Component Breakdown with Responsibility

The system is divided into two major pipelines: **Data Ingestion (Offline)** and **Query Processing (Real-time).**

### A. Data Ingestion & Storage
- **Job Scheduler:** A reliable task runner (e.g., Python `APScheduler` or OS Cron) configured to automatically trigger the entire scraping and ingestion pipeline daily at **9:15 AM**. This ensures the Vector DB is always synced with the latest daily NAVs and scheme updates.
- **Web Scraper & HTML Parser:** Responsible for fetching the explicitly defined target URLs from Groww. Crucially, it must handle DOM scraping—executing JavaScript if necessary to extract React-rendered tabular data (like exit loads or taxation) without losing structural context.
- **Data Chunker & Enricher:** Splits parsed HTML/text into logically connected chunks. **Responsibility:** Attaching strict metadata to every chunk, including `Source_URL`, `Document_Type`, and `Last_Updated_Date`.
- **Vector Database:** A local database (e.g., ChromaDB or FAISS) that stores the encoded chunks as vectors alongside their metadata for fast semantic search.

### B. Query Processing & Retrieval (RAG)
- **Input Guardrail (Query Router):** The first line of defense. Evaluates the user query to block PII, advisory questions ("is this good for me?"), and comparative queries. If flagged, it returns a polite refusal.
- **Context Retriever:** Searches the Vector DB for the top-k most relevant chunks. 
- **Response Generator (LLM):** Synthesizes the retrieved facts given strict system prompts. **Responsibility:** Formulating a factual answer and adhering to the "maximum 3 sentences" constraint.
- **Post-Processor & Formatting Layer:** An independent code-based layer (not LLM-dependent) that ensures compliance with UI constraints:
  - Verifies sentence count limits.
  - Injects exactly **one** clear citation hyperlink directly extracted from the retrieving chunk's metadata.
  - Appends the mandatory footer: `“Last updated from sources: <Date>”`.
- **Session Manager:** Handles multi-threaded conversations. Ensures strict isolation of concurrent user state with zero PII logging.

---

## 2. Data Flow Diagram

```mermaid
graph TD
    %% Ingestion Pipeline
    subgraph Data Ingestion Pipeline
        S((Cron Scheduler: 9:15 AM)) -->|Triggers Daily| B
        A[Groww Target URLs] -->|DOM/HTML Parsing| B(Web Scraper)
        B -->|Chunking & Metadata| C(Chunk Enricher)
        C -->|HuggingFace Embedding| D[(Local Vector DB)]
    end

    %% Real-time RAG Pipeline
    subgraph Real-Time Query Pipeline
        U((User)) -->|Input Query| G1{Input Guardrail}
        G1 -- Contains PII / Advice / Comparison --> R[Refusal & Redirect]
        R --> U
        
        G1 -- Clean Query --> E(Query Encoder)
        E -->|Semantic Search| D
        D -->|Top-K Chunks + URL Metadata| G2(LLM Generator)
        
        G2 -->|Draft Response| P{Post-Processor}
        P -->|Trim to 3 Sentences| P
        P -->|Attach URL Citation| P
        P -->|Append Footer Date| P
        
        P -->|Final String| U
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef highlight fill:#d4edda,stroke:#28a745,stroke-width:2px;
    class G1,P highlight
```

---

## 3. Edge Cases to Handle

1. **Implicit Feedback Constraints:** Users might disguise advice queries (e.g., *"What would you do with 10k in this fund?"* or *"What's the exit load and should I invest?"*).
   - *Resolution:* Input guardrail must evaluate intent; partial compliance triggers refusal.
2. **DOM / Tabular Data Fragmentation:** Exit loads live in dynamic HTML tables on Groww scheme pages. Standard text stripping breaks rows/columns.
   - *Resolution:* Use layout-aware web scraping (e.g., extracting inner tables to Markdown directly using BeautifulSoup) before chunking.
3. **Empty Retrieval / Fact Not Found:** The RAG searches but finds nothing regarding the requested information.
   - *Resolution:* Force the system prompt to explicitly default to: *"Information not available in the provided official documents."*
4. **Hallucinated URLs:** LLMs invent realistic-looking but broken URLs.
   - *Resolution:* The **Post-Processor** layer natively concatenates the exact `Source_URL` from the target corpus to the LLM's text output.

---

## 4. Phase-by-Phase Detailed Architecture (100% Free / Open-Source Stack)

Here is the step-by-step roadmap to build and deploy this system locally using a fully free hardware/software stack:

### Phase 1: Foundation & Data Ingestion Pipeline
**Goal:** Ingest the 5 target Groww URLs into a searchable database safely, and automate the refresh cycle.
- **Key Actions:**
  - Build automated web scrapers to render dynamic client-side JS (if needed) and parse the scheme details cleanly.
  - Implement a daily cron task to run the scraper every morning at **9:15 AM**.
  - Split the text optimally.
  - Attach strict metadata: `Source_URL`, `Scheme_Name`, `Fetch_Date`.
  - Convert chunks into mathematical embeddings and upsert them locally to overwrite stale data.
- **Tech Stack:** Python, `Playwright` / `BeautifulSoup` (Scraping), `APScheduler` / `Cron` (Scheduling), HuggingFace `all-MiniLM-L6-v2` (Embeddings), **ChromaDB** or **FAISS** (Local Vector DB).

### Phase 2: Core RAG Search & LLM Integration
**Goal:** Connect a user query to the database and generate a purely factual, dry answer.
- **Key Actions:**
  - Build the semantic search retrieval mechanism (Top-K = 3).
  - Write fixed, unbreakable System Prompts mapping offline context securely to the LLM.
- **Tech Stack:** LangChain framework (`langchain-groq`), **Groq API** (specifically the high-speed `llama-3.1-8b-instant` model).

### Phase 3: Guardrails & The Enforcement Layer
**Goal:** Ensure 100% adherence to the stringent boundaries (No Advice, No PII, Format checks).
- **Key Actions:**
  - Build the **Input Guardrail** utilizing rigid Regex algorithms to permanently block PII (PAN, Mobile, Aadhaar) prior to DB retrieval.
  - Build the **Post-Processor Layer** to physically crop generated text past 3 sentences using an `nltk` sentence tokenizer, explicitly bypassing LLM unreliability.
- **Tech Stack:** Pure Custom Python Middleware (Regex + NLTK).

### Phase 4: Session Isolation & API Deployment
**Goal:** Launch a stable backend that scales async requests and securely isolates memory context.
- **Key Actions:**
  - Develop session memory utilizing an in-memory TTL dictionary, bounded statically to the last 3-turns per `session_id` to prevent context inflation.
  - Expose a `POST /v1/chat` JSON endpoint via an asynchronous web framework with implicit CORS enablement.
- **Tech Stack:** `FastAPI`, `uvicorn`, Python `cachetools` (TTLCache).

### Phase 5: User Interface (Frontend)
**Goal:** Deliver a premium, responsive conversational application.
- **Key Actions:**
  - Build a responsive chat interface using pure logic (No heavy component libraries).
  - Implement implicit session tracking dynamically via UUID generation in the browser.
  - Parse and cleanly render dynamic backend citations formatting.
- **Tech Stack:** HTML5 Semantic elements, Pure CSS3 Variables (Groww Slate/Teal Theme), Vanilla JavaScript (`fetch` API).
