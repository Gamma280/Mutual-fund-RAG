import sys
sys.stdout.reconfigure(encoding='utf-8')
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

DB_DIR = "./chroma_db"

def test_query(query):
    print(f"\n--- Testing Retrieval Offline ---")
    print(f"Query: '{query}'")
    
    # Needs to match the embedding dimension and model of the ingestion pipeline!
    print("\nLoading local embeddings...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print("Connecting to local ChromaDB...")
    try:
        vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    except Exception as e:
        print(f"\nError: Could not load DB. Make sure data_ingestion.py has finished running! ({e})")
        return

    print("Searching the database...")
    results = vectorstore.similarity_search_with_score(query, k=3)
    
    if not results:
        print("\nNo matching facts found in the DB.")
        return
        
    print("\n--- Top 3 Retrieved Facts ---")
    for i, (doc, score) in enumerate(results):
        print(f"\n[Result {i+1}] (Relevance Score: {score:.2f})")
        print(f"Source URL: {doc.metadata.get('source_url', 'Unknown')}")
        print(f"Fact Text:\n{doc.page_content}")
        print("-" * 60)

if __name__ == "__main__":
    # Default query if none provided
    test_q = "What is the exact exit load for Axis Liquid Fund?"
    
    # Allow overriding query from terminal
    if len(sys.argv) > 1:
        test_q = " ".join(sys.argv[1:])
        
    test_query(test_q)
