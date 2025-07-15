# Path: backend/app/services/vector_store_service.py
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from backend.app.config import settings  # <-- CORRECTED IMPORT

CHROMA_PATH = "chroma"


def get_vector_store():
    """Initializes and returns the Chroma vector store."""
    embedding_function = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
    vector_store = Chroma(
        persist_directory=CHROMA_PATH, embedding_function=embedding_function
    )
    return vector_store
