from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


load_dotenv()

api_key = os.environ.get("GROQ_API_KEY")

app = FastAPI()
chat_history = []

# --- Config ---
DOCS_PATH = "../docs"
DB_PATH = "vector_db"

class Question(BaseModel):
    query: str

# --- Load documents ---
def load_documents():
    documents = []

    for file in os.listdir(DOCS_PATH):

        path = os.path.join(DOCS_PATH, file)

        if file.endswith(".txt"):
            loader = TextLoader(path)
            documents.extend(loader.load())

        elif file.endswith(".pdf"):
            loader = PyPDFLoader(path)
            documents.extend(loader.load())

    return documents

# --- Split documents ---
def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    return splitter.split_documents(documents)

# --- Embeddings ---
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# --- Vector DB ---
def create_vector_db():
    documents = load_documents()
    chunks = split_documents(documents)
    vectordb = Chroma.from_documents(
        chunks,
        embedding=embeddings,
        persist_directory=DB_PATH
    )
    vectordb.persist()
    return vectordb

if os.path.exists(DB_PATH):
    vectordb = Chroma(
        persist_directory=DB_PATH,
        embedding_function=embeddings
    )
else:
    vectordb = create_vector_db()

retriever = vectordb.as_retriever(
    search_type="mmr", # Maximal Marginal Relevance: ensures diverse results
    search_kwargs={"k":8, "fetch_k":20}
)

# --- LLM ---
llm = ChatGroq(
    model_name="llama-3.1-8b-instant",
    temperature=0,
    api_key=api_key
)

# Takes the user question → uses AI to create 3 search-friendly queries.
# Helps retrieve more accurate chunks from the database.
def expand_query(query):
    prompt = f"""
    You are helping retrieve information from Addis Ababa University documents.

    Rewrite the user's question into 3 short search queries that could help find relevant information.

    User Question:
    {query}

    Return only the queries, each on a new line.
    """

    response = llm.invoke(prompt).content
    queries = response.split("\n")

    return [q.strip("- ").strip() for q in queries if q.strip()]

# --- Simple retrieval + generation function ---
def ask_rag(query: str):
    aau_keywords = [
    "aau",
    "addis ababa university",
    "student",
    "library",
    "policy",
    "privacy",
    "terms",
    "campus",
    "faculty",
    "research",
    "handbook"
]

    if not any(word in query.lower() for word in aau_keywords):
        return "I can only answer questions related to Addis Ababa University.", []

    try:
        # Get relevant documents from Chroma
        expanded_queries = expand_query(query)

        docs = []

        for q in expanded_queries:
            results = vectordb.max_marginal_relevance_search(q, k=8, fetch_k=20)
            docs.extend(results)

        # Remove duplicate chunks
        unique_docs = []
        seen = set()

        for doc in docs:
            key = (doc.metadata.get("source"), doc.metadata.get("page"))

            if key not in seen:
                seen.add(key)
                unique_docs.append(doc)

        docs = unique_docs
        if not docs:
            return "No relevant documents found.", []

        # Build summaries
        summaries = []

        for doc in docs:
            summary_prompt = f"""
        Summarize the following AAU document excerpt in 2 sentences.

        Text:
        {doc.page_content}
        """

            summary = llm.invoke(summary_prompt).content
            summaries.append(summary)

        # Combine summaries into context
        context = "\n".join(summaries)

        # Combine chat history into history
        history = "\n".join(chat_history)

        # Prepare the prompt
        prompt = f"""
        Chat History:
        {history}

        You are the official AI assistant for Addis Ababa University (AAU).

        Rules:
        - Answer ONLY using the information provided in the context.
        - If the question is not related to Addis Ababa University policies, services, or documents, say:
        "I can only answer questions related to Addis Ababa University."
        - If the context does not contain the answer, say:
        "The provided AAU documents do not contain this information."
        - Do NOT make up information.
        - If the user asks a follow-up question, use the chat history to answer it.

        Context:
        {context}

        Question:
        {query}

        Answer:
        """
        # Call ChatGroq safely
        response = llm.invoke(prompt).content
        # Extract the answer
        answer = response

        # Save conversation memory
        chat_history.append(f"User: {query}")
        chat_history.append(f"Assistant: {answer}")

        # Prevent memory from growing forever
        if len(chat_history) > 10:
            chat_history.pop(0)

        # Collect better sources with page numbers
        sources = []

        for doc in docs:
            source_file = os.path.basename(doc.metadata.get("source", "unknown"))
            page = doc.metadata.get("page", None)

            # Cleaning step: remove all \n and tabs
            clean_snippet = " ".join(doc.page_content.split())

            sources.append({
                "file": source_file,
                "page": page + 1 if page is not None else "Unknown",
                "text": clean_snippet # The frontend gets the same key, just cleaner text
            })

        return answer, sources

    except Exception as e:
        return f"Error in backend: {str(e)}", []

# --- API endpoint ---
@app.post("/ask")
def ask_question(question: Question):
    answer, sources = ask_rag(question.query)
    return {"answer": answer, "sources": sources}