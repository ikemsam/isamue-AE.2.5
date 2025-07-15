# Path: backend/scripts/ingest_data.py
import os
import shutil
import uuid
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.app.config import settings
from backend.app.services.vector_store_service import CHROMA_PATH

# --- Configuration ---
DATA_PATH = "backend/knowledge_base"
llm = ChatOpenAI(model="gpt-4o", temperature=0, openai_api_key=settings.OPENAI_API_KEY)

# --- Prompts ---
SUMMARY_PROMPT_TEMPLATE = """
You are an expert in summarizing technical and economic reports. Your goal is to create a concise and comprehensive summary of the provided text, which is a chunk from a larger document.

The summary should capture the key findings, data points, and conclusions of the text.

Here is the text chunk:
---
{text}
---
Your concise summary:"""
SUMMARY_PROMPT = ChatPromptTemplate.from_template(SUMMARY_PROMPT_TEMPLATE)


def create_summary(texts):
    """Generates a summary for a list of text chunks."""
    chain = SUMMARY_PROMPT | llm
    text_to_summarize = "\n---\n".join(texts)
    summary = chain.invoke({"text": text_to_summarize})
    return summary.content


def main():
    print("Starting RAPTOR-style advanced data ingestion...")
    if not os.path.exists(DATA_PATH) or not any(
        f.endswith(".pdf") for f in os.listdir(DATA_PATH)
    ):
        print(
            f"No PDF documents found in {DATA_PATH}. Please add your knowledge base PDFs there."
        )
        return

    # Clear out the existing database
    if os.path.exists(CHROMA_PATH):
        print(f"Clearing old database at {CHROMA_PATH}")
        shutil.rmtree(CHROMA_PATH)

    # 1. Load Documents
    loader = DirectoryLoader(
        DATA_PATH, glob="*.pdf", loader_cls=PyPDFLoader, show_progress=True
    )
    docs = loader.load()

    # 2. Create Initial Chunks (Layer 0)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(docs)
    print(f"Created {len(chunks)} initial chunks (Layer 0).")

    # Associate unique IDs with each chunk
    chunk_ids = [str(uuid.uuid4()) for _ in chunks]

    # 3. Create Summaries (Layer 1)
    # Group chunks for summarization
    # Here we'll create a summary for every 5 chunks
    GROUP_SIZE = 5
    num_groups = (len(chunks) + GROUP_SIZE - 1) // GROUP_SIZE
    summaries = []
    summary_to_chunk_ids = {}

    print(f"Creating {num_groups} summaries (Layer 1)...")
    for i in range(num_groups):
        start_index = i * GROUP_SIZE
        end_index = min((i + 1) * GROUP_SIZE, len(chunks))
        group_of_chunks = chunks[start_index:end_index]
        group_of_chunk_ids = chunk_ids[start_index:end_index]

        chunk_texts = [chunk.page_content for chunk in group_of_chunks]
        summary_text = create_summary(chunk_texts)

        summary_id = str(uuid.uuid4())
        summaries.append({"id": summary_id, "text": summary_text})
        summary_to_chunk_ids[summary_id] = group_of_chunk_ids
        print(f"  - Created summary for chunk group {i+1}/{num_groups}")

    # 4. Add all documents (chunks and summaries) to the vector store
    embedding_function = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
    vector_store = Chroma(
        persist_directory=CHROMA_PATH, embedding_function=embedding_function
    )

    # Add summaries with metadata pointing to their children chunks
    vector_store.add_texts(
        texts=[s["text"] for s in summaries],
        metadatas=[
            {
                "doc_id": s["id"],
                "type": "summary",
                "child_chunk_ids": ",".join(summary_to_chunk_ids[s["id"]]),
            }
            for s in summaries
        ],
        ids=[s["id"] for s in summaries],
    )

    # Add original chunks with their original metadata
    vector_store.add_texts(
        texts=[c.page_content for c in chunks],
        metadatas=[
            c.metadata | {"doc_id": chunk_ids[i], "type": "chunk"}
            for i, c in enumerate(chunks)
        ],
        ids=chunk_ids,
    )

    print(
        f"✅ Successfully ingested {len(chunks)} chunks and {len(summaries)} summaries into ChromaDB."
    )


if __name__ == "__main__":
    main()
