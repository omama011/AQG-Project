from config import Config
from pinecone import Pinecone

class ChunkRetriever:
    def __init__(self, index=None):
        self.index = index
        self.namespace = "AQG-Documents"
        if self.index is None:
            self.pinecone_api_key = Config.PINECONE_API_KEY
            self.index_name = Config.PINECONE_DOCUMENT_INDEX
            self.pc = Pinecone(api_key=self.pinecone_api_key)
            self.index = self.pc.Index(self.index_name)

    def retrieve_chunks(
        self,
        chunk_ids: list[str],
    ) -> list[dict]:
        if not chunk_ids:
            return []

        chunks = []
        batch_size = 500

        # Fetch vectors in batches
        for start in range(0, len(chunk_ids), batch_size):
            batch_ids = chunk_ids[start:start + batch_size]

            response = self.index.fetch(
                ids=batch_ids,
                namespace=self.namespace,
            )

            for vector_id, vector in response.vectors.items():
                metadata = vector.metadata or {}

                chunks.append({
                    "chunk_id": vector_id,
                    "file_id": metadata.get("file_id"),
                    "topic_id": metadata.get("topic_id"),
                    "chunk_index": metadata.get("chunk_index"),
                    "text": metadata.get("text", ""),
                })

        # Preserve the original chunk order
        chunk_order = {
            chunk_id: position
            for position, chunk_id in enumerate(chunk_ids)
        }

        chunks.sort(
            key=lambda chunk: chunk_order[chunk["chunk_id"]]
        )

        return chunks
