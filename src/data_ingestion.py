import os
import time
import tempfile
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Target Corpus: Phase 1 Mapping over Axis MF and External Validation Layers
URLS = [
    # General Axis Factsheet (Applies to all vertically)
    "https://www.axismf.com/docs/default-source/downloads/factsheet.pdf",
    
    # 1. Axis Gold Fund
    "https://www.axismf.com/docs/default-source/downloads/sid-axis-gold-fund.pdf",
    "https://www.axismf.com/docs/default-source/downloads/kim-axis-gold-fund.pdf",
    "https://www.axismf.com/mutual-funds/fof-domestic/axis-gold-fund",
    "https://www.morningstar.in/mutualfunds/f00000t0r9/axis-gold-fund-direct-growth/fund-factsheet.aspx",
    "https://economictimes.indiatimes.com/axis-gold-fund-direct-plan/fund-factsheet",
    
    # 2. Axis Liquid Fund
    "https://www.axismf.com/docs/default-source/downloads/sid-axis-liquid-fund.pdf",
    "https://www.axismf.com/docs/default-source/downloads/kim-axis-liquid-fund.pdf",
    "https://www.axismf.com/mutual-funds/debt-funds/axis-liquid-fund",
    "https://www.morningstar.in/mutualfunds/f00000t0ra/axis-liquid-fund-direct-growth/fund-factsheet.aspx",
    "https://economictimes.indiatimes.com/axis-liquid-fund-direct-plan/fund-factsheet",
    
    # 3. Axis Greater China Equity FoF
    "https://www.axismf.com/docs/default-source/downloads/sid-axis-greater-china-equity-fof.pdf",
    "https://www.axismf.com/docs/default-source/downloads/kim-axis-greater-china-equity-fof.pdf",
    "https://www.axismf.com/mutual-funds/fof-overseas/axis-greater-china-equity-fund-of-fund/gc-dg/direct",
    "https://economictimes.indiatimes.com/axis-greater-china-equity-fof-regular-plan/fund-factsheet",
    "https://www.personalfn.com/mutual-funds/best-funds/factsheet/axis-greater-china-equity-fof-g-direct-plan",
    
    # 4. Axis Small Cap Fund
    "https://www.axismf.com/docs/default-source/downloads/sid-axis-small-cap-fund.pdf",
    "https://www.axismf.com/docs/default-source/downloads/kim-axis-small-cap-fund.pdf",
    "https://www.axismf.com/mutual-funds/equity-funds/axis-small-cap-fund",
    "https://www.morningstar.in/mutualfunds/f00000t0rb/axis-small-cap-fund-direct-growth/fund-factsheet.aspx",
    "https://economictimes.indiatimes.com/axis-small-cap-fund-direct-plan/fund-factsheet",
    
    # 5. Axis Silver FoF
    "https://www.axismf.com/docs/default-source/downloads/sid-axis-silver-fund-of-fund.pdf",
    "https://www.axismf.com/docs/default-source/downloads/kim-axis-silver-fund-of-fund.pdf",
    "https://www.axismf.com/mutual-funds/fof-domestic/axis-silver-fund-of-fund/sv-dg/direct",
    "https://www.morningstar.in/mutualfunds/f00001t6pl/axis-silver-fof-direct-growth/fund-factsheet.aspx",
]

DB_DIR = "./chroma_db"

def scrape_html(url, page):
    print(f"[HTML BOT] Spawning Headless Browser mapping over: {url}")
    page.goto(url, wait_until="networkidle", timeout=60000)
    time.sleep(3) 
    html = page.content()
    
    soup = BeautifulSoup(html, "html.parser")
    for element in soup(["script", "style", "nav", "footer", "header", "noscript", "svg"]):
        element.extract()
        
    return soup.get_text(separator="\n", strip=True)

def scrape_pdf(url):
    print(f"[PDF BOT] Triggering direct binary download engine for: {url}")
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/119.0.0.0 Safari/537.36'}
    response = requests.get(url, headers=headers, stream=True, verify=False, timeout=30)
    
    fd, path = tempfile.mkstemp(suffix=".pdf")
    try:
        with os.fdopen(fd, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        loader = PyPDFLoader(file_path=path)
        pages = loader.load()
        text = "\n".join([p.page_content for p in pages])
        return text
    finally:
        if os.path.exists(path):
            os.remove(path)

def run_ingestion_pipeline():
    print("\n==============================================")
    print("--- STARTING PHASE 1 INGESTION PIPELINE ---")
    print("==============================================\n")
    documents = []
    metadata = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        for index, url in enumerate(URLS):
            print(f"[{index+1}/{len(URLS)}] Initializing Layer ->")
            try:
                # Execution conditional mapping
                if url.lower().endswith(".pdf"):
                    text = scrape_pdf(url)
                else:
                    text = scrape_html(url, page)
                    
                if text and len(text.strip()) > 100:
                    documents.append(text)
                    metadata.append({
                        "source_url": url, 
                        "scheme_name": url.split("/")[-1]
                    })
                    print(f"Success: Indexed ~{len(text)} raw characters.\n")
                else:
                    print(f"Warning: Rejected {url} due to insufficient content payload.\n")
                    
            except Exception as e:
                print(f"Critical Failure parsing {url}: {str(e)[:150]}\n")
                
        browser.close()

    if not documents:
        print("CRASH LOG: No documents were correctly digested! Exiting matrix.")
        return

    print("----------------------------------------------")
    print("Chunking Raw Strings directly into Database Array...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=250, 
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunked_docs = []
    chunked_metadatas = []
    for doc, meta in zip(documents, metadata):
        chunks = text_splitter.split_text(doc)
        chunked_docs.extend(chunks)
        chunked_metadatas.extend([meta] * len(chunks))
    
    print(f"Engine derived {len(chunked_docs)} independent contextual matrix chunks!")
    
    print("\nBooting Local HuggingFace Embedding Nodes (`all-MiniLM-L6-v2`)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print("\nInjecting vectors mathematically into ChromaDB structure...")
    vectorstore = Chroma.from_texts(
        texts=chunked_docs,
        metadatas=chunked_metadatas,
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    
    print("\n----------------------------------------------")
    print("PHASE 1 COMPLETE - Target Corpus Loaded successfully into DB.")
    print("----------------------------------------------\n")

if __name__ == "__main__":
    run_ingestion_pipeline()
