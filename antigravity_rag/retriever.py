from typing import List, Dict, Any
from .embed_index import vector_store
from .utils import logger

class Retriever:
    def __init__(self):
        self.store = vector_store

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for relevant documents in Qdrant.
        """
        try:
            query_vector = self.store.get_embeddings([query])[0]
            results = self.store.client.search(
                collection_name=self.store.collection_name,
                query_vector=query_vector,
                limit=top_k
            )
            
            docs = []
            for hit in results:
                docs.append({
                    "content": hit.payload.get("content", ""),
                    "metadata": {k: v for k, v in hit.payload.items() if k != "content"},
                    "score": hit.score
                })
            return docs
        except Exception as e:
            logger.error(f"Error searching Qdrant: {e}")
            return []

retriever = Retriever()
