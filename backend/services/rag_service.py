import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import logging
import hashlib
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from models.schemas import FaultIncident

logger = logging.getLogger("rag_service")

class FastIndustrialEmbeddingFunction(EmbeddingFunction[Documents]):
    def __init__(self):
        super().__init__()

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = []
        for doc in input:
            vec = [0.0] * 64
            for word in doc.lower().split():
                h = int(hashlib.md5(word.encode()).hexdigest(), 16)
                idx = h % 64
                vec[idx] += 1.0
            norm = sum(x * x for x in vec) ** 0.5 or 1.0
            embeddings.append([x / norm for x in vec])
        return embeddings

class RAGService:
    def __init__(self):
        self.fallback_incidents: List[FaultIncident] = []
        try:
            self.embedding_fn = FastIndustrialEmbeddingFunction()
            self.client = chromadb.EphemeralClient()
            self.collection = self.client.get_or_create_collection(
                name="historical_fault_incidents",
                embedding_function=self.embedding_fn
            )
            self.initialized = True
        except Exception as e:
            logger.warning(f"ChromaDB initialization notice: {e}. Running in memory fallback.")
            self.initialized = False

    def index_incidents(self, incidents: List[FaultIncident]):
        if not incidents:
            return
        
        self.fallback_incidents = incidents
        if not self.initialized:
            return

        try:
            existing = self.collection.get()
            if existing and existing.get("ids"):
                self.collection.delete(ids=existing["ids"])

            ids = []
            documents = []
            metadatas = []

            for inc in incidents:
                doc_text = (
                    f"Device: {inc.device_id}. Fault Code: {inc.fault_code}. "
                    f"Symptoms: {inc.symptoms} "
                    f"Root Cause: {inc.root_cause}. "
                    f"Resolution: {inc.resolution}. "
                    f"Downtime: {inc.downtime_minutes} mins."
                )
                ids.append(inc.incident_id)
                documents.append(doc_text)
                metadatas.append({
                    "device_id": inc.device_id,
                    "fault_code": inc.fault_code,
                    "downtime_minutes": inc.downtime_minutes
                })

            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            logger.info(f"Successfully indexed {len(ids)} fault incidents into ChromaDB vector store.")
        except Exception as e:
            logger.warning(f"Failed to index into ChromaDB: {e}. Fallback keyword search available.")

    def retrieve_similar_incidents(self, query: str, device_id: Optional[str] = None, top_k: int = 3) -> List[Dict[str, Any]]:
        results = []
        if self.initialized and self.collection.count() > 0:
            try:
                where_filter = {"device_id": device_id} if device_id else None
                chroma_res = self.collection.query(
                    query_texts=[query],
                    n_results=min(top_k, self.collection.count()),
                    where=where_filter
                )
                if chroma_res and chroma_res.get("documents") and chroma_res["documents"][0]:
                    for idx, doc in enumerate(chroma_res["documents"][0]):
                        inc_id = chroma_res["ids"][0][idx]
                        metadata = chroma_res["metadatas"][0][idx] if chroma_res.get("metadatas") else {}
                        results.append({
                            "incident_id": inc_id,
                            "summary": doc,
                            "metadata": metadata
                        })
                    return results
            except Exception as e:
                logger.warning(f"Chroma query failed: {e}. Using deterministic fallback matcher.")

        keywords = set(query.lower().split())
        scored = []
        for inc in self.fallback_incidents:
            if device_id and inc.device_id != device_id:
                continue
            text = f"{inc.fault_code} {inc.symptoms} {inc.root_cause}".lower()
            score = sum(1 for kw in keywords if kw in text)
            scored.append((score, inc))

        scored.sort(key=lambda x: x[0], reverse=True)
        for _, inc in scored[:top_k]:
            results.append({
                "incident_id": inc.incident_id,
                "summary": f"Device: {inc.device_id}. Fault: {inc.fault_code}. Symptoms: {inc.symptoms} Root Cause: {inc.root_cause}. Resolution: {inc.resolution}",
                "metadata": {
                    "device_id": inc.device_id,
                    "fault_code": inc.fault_code,
                    "downtime_minutes": inc.downtime_minutes
                }
            })
        return results

rag_service = RAGService()
