
import time
import numpy as np
import faiss
from app.services.llm_service import client


# =====================================
# GEMINI EMBEDDING CONFIGURATION
# =====================================

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768


# =====================================
# PDF SEARCH ENGINE
# =====================================

class PDFSearch:

    def __init__(self):

        self.index = None
        self.chunks = []

    # =====================================
    # GENERATE EMBEDDINGS
    # =====================================

    def generate_embeddings(self, texts, task_type):

        if not texts:
            return np.empty(
                (0, EMBEDDING_DIMENSION),
                dtype="float32"
        )

        batch_size = 10
        all_embeddings = []

        for start in range(0, len(texts), batch_size):

            batch = texts[start:start + batch_size]

            print(
            f"Generating embeddings: "
            f"{start + 1}-{start + len(batch)} "
            f"of {len(texts)}"
        )

            response = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=batch,
                config={
                    "task_type": task_type,
                    "output_dimensionality": EMBEDDING_DIMENSION
            }
        )

            if (
                response.embeddings is None
                or len(response.embeddings) != len(batch)
        ):
                raise RuntimeError(
                "Gemini returned an unexpected number of embeddings."
            )
            if start + batch_size < len(texts):
                print("Waiting 40 seconds before next batch...")
                time.sleep(40)
            all_embeddings.extend(
                [item.values for item in response.embeddings]
        )

        embeddings = np.array(
            all_embeddings,
            dtype="float32"
    )

    # Normalize vectors for cosine similarity
        norms = np.linalg.norm(
            embeddings,
            axis=1,
            keepdims=True
    )

        embeddings = embeddings / np.maximum(norms, 1e-12)

        return embeddings.astype("float32")

    # =====================================
    # CREATE INDEX
    # =====================================

    def create_index(self, chunks):

        embeddings = self.generate_embeddings(
            chunks,
            "RETRIEVAL_DOCUMENT"
        )

        self.chunks = list(chunks)

        self.index = faiss.IndexFlatIP(
            EMBEDDING_DIMENSION
        )

        if len(embeddings):
            self.index.add(embeddings)

        print("FAISS index created!")
        print("Total vectors:", self.index.ntotal)

    # =====================================
    # ADD NEW CHUNKS
    # =====================================

    def add_chunks(self, new_chunks):

        if self.index is None:
            raise ValueError(
                "FAISS index has not been created!"
            )

        if not new_chunks:
            return

        embeddings = self.generate_embeddings(
            new_chunks,
            "RETRIEVAL_DOCUMENT"
        )

        self.index.add(embeddings)
        self.chunks.extend(new_chunks)

        print("New chunks added successfully!")
        print("Total vectors:", self.index.ntotal)

    # =====================================
    # SEARCH
    # =====================================

    def search(self, question, k=3, threshold=0.35):

        if self.index is None:
            raise ValueError(
                "FAISS index has not been created!"
            )

        if not self.chunks:
            return []

        question_embedding = self.generate_embeddings(
            [question],
            "RETRIEVAL_QUERY"
        )

        search_k = min(k, self.index.ntotal)

        scores, indices = self.index.search(
            question_embedding,
            search_k
        )

        results = []

        for score, i in zip(scores[0], indices[0]):

            if i == -1:
                continue

            print("Similarity score:", float(score))

            if score >= threshold:

                results.append({
                    "chunk_index": int(i),
                    "text": self.chunks[i],
                    "score": float(score)
                })

            else:
                print("Chunk rejected")

        return results
