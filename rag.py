from sentence_transformers import SentenceTransformer
import chromadb
import google.generativeai as genai
from dotenv import load_dotenv
import os

# ==========================
# Load Environment Variables
# ==========================

load_dotenv()

# ==========================
# Gemini Setup
# ==========================

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

gemini_model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# ==========================
# Embedding Model
# ==========================

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# ==========================
# ChromaDB Setup
# ==========================

client = chromadb.Client()

try:
    collection = client.get_collection(
        name="resume_collection"
    )

except:
    collection = client.create_collection(
        name="resume_collection"
    )

# ==========================
# Chunking Function
# ==========================

def chunk_text(text):

    chunks = []

    chunk_size = 1000

    for i in range(
        0,
        len(text),
        chunk_size
    ):
        chunks.append(
            text[i:i + chunk_size]
        )

    return chunks

# ==========================
# Load Resume Into ChromaDB
# ==========================

def load_resume(resume_text):

    global collection

    chunks = chunk_text(resume_text)

    try:
        client.delete_collection(
            name="resume_collection"
        )
    except:
        pass

    collection = client.create_collection(
        name="resume_collection"
    )

    for i, chunk in enumerate(chunks):

        collection.add(
            documents=[chunk],
            ids=[str(i)]
        )

    print("Resume Loaded Successfully")

# ==========================
# Ask Questions
# ==========================

def ask_resume(question):

    results = collection.query(
        query_texts=[question],
        n_results=8
    )

    retrieved_docs = results["documents"][0]

    context = "\n".join(retrieved_docs)

    prompt = f"""
You are an AI Resume Analyst.

Answer ONLY using the provided context.

Context:
{context}

Question:
{question}

Provide:

1. Answer
2. Evidence
3. Confidence Level

If information is not available in the context,
state that clearly.
"""

    response = gemini_model.generate_content(
        prompt
    )

    return response.text

# ==========================
# Local Testing
# ==========================

def analyze_job_fit(job_description):

    results = collection.query(
        query_texts=[job_description],
        n_results=5
    )

    retrieved_docs = results["documents"][0]

    context = "\n".join(retrieved_docs)

    prompt = f"""
You are an expert AI recruiter.

Candidate Resume:
{context}

Job Description:
{job_description}

Provide:

1. Match Score (0-100)
2. Strengths
3. Missing Skills
4. Hiring Recommendation

Respond professionally.
"""

    response = gemini_model.generate_content(
        prompt
    )

    return response.text

if __name__ == "__main__":

    sample_resume = """
    Python FastAPI LangChain Docker
    Machine Learning Deep Learning
    Built Resume Screening Agent
    Built AI PDF Chatbot using RAG
    """

    load_resume(sample_resume)

    print(
        ask_resume(
            "Does this candidate have LangChain experience?"
        )
    )

    print("-" * 50)

    print(
        ask_resume(
            "What AI projects has this candidate built?"
        )
    )