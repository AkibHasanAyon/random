from typing import List, Dict, Any, Union
from .chat_agent import chat_agent, session_manager
from .ingest import load_file, process_documents
from .embed_index import vector_store
from .backend_adapter import backend_adapter

async def get_response(session_id: str, message: str, company_id: int = 1) -> Dict[str, Any]:
    """
    Get a response from the chatbot.
    """
    return await chat_agent.handle_message(session_id, message, company_id)

def ingest_and_index(paths: List[str]) -> Dict[str, Any]:
    """
    Ingest and index documents from the given paths.
    """
    total_docs = 0
    for path in paths:
        docs = load_file(path)
        chunked_docs = process_documents(docs)
        vector_store.index_documents(chunked_docs)
        total_docs += len(chunked_docs)
    
    return {"status": "success", "chunks_indexed": total_docs}

async def check_slot_and_prepare_booking(session_id: str, slot: str, company_id: int = 1):
    """
    Helper to check slots.
    """
    # This logic is currently embedded in chat_agent, but exposed here as requested.
    # In a real scenario, we might extract the logic from chat_agent to here.
    return await backend_adapter.check_slots(company_id, 1, slot)

__all__ = ["get_response", "ingest_and_index", "check_slot_and_prepare_booking"]
