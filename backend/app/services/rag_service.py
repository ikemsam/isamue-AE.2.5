# Path: backend/app/services/rag_service.py

import logging
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain import hub
from langchain_community.callbacks import get_openai_callback
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.documents import Document
import re

from backend.app.tools.career_tools import get_salary_data, get_current_job_trends, find_relevant_training_courses
from backend.app.services.vector_store_service import get_vector_store
from backend.app.config import settings

logger = logging.getLogger(__name__)

def robust_retrieval(user_query: str):
    """
    Performs a robust, multi-strategy retrieval and combines the results.
    """
    vector_store = get_vector_store()
    all_retrieved_docs = []

    logger.info(f"Executing direct search for chunks...")
    direct_chunk_docs = vector_store.similarity_search(query=user_query, k=3, filter={"type": "chunk"})
    all_retrieved_docs.extend(direct_chunk_docs)
    logger.info(f"Found {len(direct_chunk_docs)} documents via direct chunk search.")

    logger.info(f"Executing search for summaries...")
    summary_docs = vector_store.similarity_search(query=user_query, k=2, filter={"type": "summary"})
    if summary_docs:
        logger.info(f"Found {len(summary_docs)} relevant summaries.")
        child_chunk_ids = set()
        for summary in summary_docs:
            ids = summary.metadata.get("child_chunk_ids", "").split(",")
            child_chunk_ids.update(ids)

        valid_ids = [id for id in child_chunk_ids if id]
        if valid_ids:
            logger.info(f"Retrieving {len(valid_ids)} child chunks by ID.")
            retrieved_chunks_data = vector_store.get(ids=valid_ids)
            if retrieved_chunks_data and retrieved_chunks_data['documents']:
                for i, text in enumerate(retrieved_chunks_data['documents']):
                    metadata = retrieved_chunks_data['metadatas'][i] if retrieved_chunks_data['metadatas'] else {}
                    all_retrieved_docs.append(Document(page_content=text, metadata=metadata))

    unique_docs = {doc.page_content: doc for doc in all_retrieved_docs}.values()
    return list(unique_docs)

def extract_sources_from_response(response_text: str, context_docs: list) -> list:
    """
    Extract source references from the LLM response and match them to actual documents.
    """
    sources = []
    
    # Look for source citations in the response (e.g., [Source 1], [Doc 1], etc.)
    source_pattern = r'\[(?:Source|Doc|Document)\s*(\d+)\]'
    cited_sources = re.findall(source_pattern, response_text, re.IGNORECASE)
    
    # Convert to unique integers
    cited_indices = list(set(int(idx) - 1 for idx in cited_sources))  # Convert to 0-based indexing
    
    # Get the actual source info for cited documents
    for idx in cited_indices:
        if 0 <= idx < len(context_docs):
            doc = context_docs[idx]
            if hasattr(doc, 'metadata') and doc.metadata:
                source_info = {
                    "document": doc.metadata.get('source', 'unknown'),
                    "page": doc.metadata.get('page', 0),
                    "referenced_in_answer": True
                }
                sources.append(source_info)
    
    # If no explicit citations found, include all sources as potentially used
    if not sources and context_docs:
        sources = [
            {
                "document": doc.metadata.get('source', 'unknown'),
                "page": doc.metadata.get('page', 0),
                "referenced_in_answer": False
            }
            for doc in context_docs
            if hasattr(doc, 'metadata') and doc.metadata
        ]
    
    return sources

def process_query(user_query: str, chat_history_models: list = None):
    llm = ChatOpenAI(model="gpt-4o", temperature=0, openai_api_key=settings.OPENAI_API_KEY)
    tools = [get_salary_data, get_current_job_trends, find_relevant_training_courses]
    
    chat_history = []
    if chat_history_models:
        for message in chat_history_models:
            if message.role == 'user': 
                chat_history.append(HumanMessage(content=message.content))
            elif message.role == 'bot': 
                chat_history.append(AIMessage(content=message.content))

    context_docs = robust_retrieval(user_query)
    
    # Create numbered context with source references
    numbered_context = ""
    for i, doc in enumerate(context_docs, 1):
        source_info = f"Source {i}"
        if hasattr(doc, 'metadata') and doc.metadata:
            source_name = doc.metadata.get('source', 'unknown')
            page_num = doc.metadata.get('page', 0)
            source_info = f"Source {i} ({source_name}, page {page_num})"
        
        numbered_context += f"\n--- {source_info} ---\n{doc.page_content}\n"

    logger.info(f"Final context has {len(context_docs)} documents for query: '{user_query}'")

    prompt_template = hub.pull("hwchase17/openai-functions-agent")
    
    # Enhanced prompt with source citation instructions
    prompt_template.messages[0].prompt.template = (
        "You are a helpful Career Consultant. Your instructions are to answer the user's question based ONLY on the provided context.\n"
        "Follow these rules:\n"
        "1. If the context contains the direct answer, provide it and ALWAYS cite your sources using [Source X] notation.\n"
        "2. If the context is relevant but doesn't contain a specific answer, say 'Based on the provided documents, I found related information but not the specific detail you asked for. The documents discuss...' and cite the relevant sources.\n"
        "3. If the context is not relevant at all, you MUST respond with 'The information to answer that question is not in the provided documents.' Do not use your general knowledge.\n"
        "4. When citing sources, use the format [Source X] where X is the source number from the context.\n"
        "5. Always include source citations for any factual claims or specific information you provide.\n\n"
        "Context:\n{context}"
    )

    agent = create_tool_calling_agent(llm, tools, prompt_template)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    with get_openai_callback() as cb:
        response = agent_executor.invoke({
            "input": user_query, 
            "context": numbered_context, 
            "chat_history": chat_history
        })
        cost = cb.total_cost
        logger.info(f"Total tokens: {cb.total_tokens}, Total cost (USD): ${cost:.6f}")

    # Extract sources that were actually cited in the response
    answer_text = response.get('output', 'Sorry, I had trouble processing your request.')
    sources = extract_sources_from_response(answer_text, context_docs)

    return {
        "answer": answer_text,
        "sources": sources,
        "cost": cost
    }