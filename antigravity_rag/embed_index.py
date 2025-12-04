import uuid
from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models
from openai import OpenAI
from .utils import get_env_var, logger, network_retry

class VectorStore:
    def __init__(self):
        self.qdrant_url = get_env_var("QDRANT_URL")
        self.qdrant_api_key = get_env_var("QDRANT_API_KEY")
        self.client = QdrantClient(url=self.qdrant_url, api_key=self.qdrant_api_key)
        self.collection_name = "crm_docs"
        self.openai_client = OpenAI(api_key=get_env_var("OPENAI_API_KEY"))
        self.embedding_model = get_env_var("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        self.vector_size = 1536 # Default for text-embedding-3-small

    def ensure_collection(self):
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        if not exists:
            logger.info(f"Creating collection {self.collection_name}")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=self.vector_size,
                    distance=models.Distance.COSINE
                )
            )

    @network_retry()
    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        response = self.openai_client.embeddings.create(
            input=texts,
            model=self.embedding_model
        )
        return [data.embedding for data in response.data]

    def index_documents(self, docs: List[Dict[str, Any]]):
        self.ensure_collection()
        
        batch_size = 100
        for i in range(0, len(docs), batch_size):
            batch = docs[i:i+batch_size]
            texts = [d["content"] for d in batch]
            embeddings = self.get_embeddings(texts)
            
            points = []
            for j, doc in enumerate(batch):
                points.append(models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embeddings[j],
                    payload={
                        "content": doc["content"],
                        **doc["metadata"]
                    }
                ))
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            logger.info(f"Indexed batch {i} to {i+len(batch)}")

vector_store = VectorStore()
