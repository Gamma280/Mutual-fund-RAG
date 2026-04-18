import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from operator import itemgetter

# Load API keys from the .env file securely
load_dotenv()

DB_DIR = "./chroma_db"

def get_rag_chain():
    """Builds and returns the full RAG pipeline enforcing strict Groww facts with memory."""
    
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key or groq_api_key == "gsk_replace_this_with_your_actual_key":
        raise ValueError("GROQ_API_KEY is missing or invalid. Please update your .env file!")

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    retriever = vectorstore.as_retriever(
        search_type="similarity", 
        search_kwargs={"k": 10}
    )

    template = """
    You are a strictly factual, dry assistant for Groww Mutual Funds. 
    You must obey the following strict rules:
    - Rule 1: Use ONLY the provided Context to answer the Question.
    - Rule 2: Your response MUST NOT exceed 3 sentences. Do not use conversational filler.
    - Rule 3: Do NOT provide financial advice. If asked for advice, explicitly state: "I cannot provide financial advice."
    - Rule 4: If the user asks about a specific statistic (like expense ratio or risk) without specifying the fund name, you MUST explicitly name the fund your context is drawn from (e.g., "For Axis Gold Fund, the risk level is..."). If answering a generic definition (e.g., "What is exit load?"), no fund name is required.

    Recent Conversation History:
    {chat_history}

    Context:
    {context}


    Question:
    {question}

    Factual Answer:
    """
    prompt = PromptTemplate.from_template(template)

    llm = ChatGroq(
        temperature=0, 
        model_name="llama-3.1-8b-instant", 
        groq_api_key=groq_api_key,
        max_tokens=150
    )

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # 5. Build the LangChain Expression Language (LCEL) Pipeline expecting dict inputs
    rag_chain = (
        {
            "context": itemgetter("question") | retriever | format_docs, 
            "question": itemgetter("question"),
            "chat_history": itemgetter("chat_history")
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain, retriever
