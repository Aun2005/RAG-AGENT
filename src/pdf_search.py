
from sentence_transformers import SentenceTransformer
import faiss


class PDFSearch:

    def __init__(self):

        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        self.index = None
        self.chunks = []

    def create_index(self, chunks):

        self.chunks = chunks

        embeddings = self.model.encode(
            chunks,
            normalize_embeddings=True
        )

        embeddings = embeddings.astype("float32")

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        print("FAISS index created!")
        print("Total vectors:", self.index.ntotal)



    def save_index(self, file_path):

        if self.index is None:
            raise ValueError("No FAISS index available!")

        faiss.write_index(self.index, file_path)

        print("FAISS index saved successfully!")


    def load_index(self, file_path):

        self.index = faiss.read_index(file_path)

        print("FAISS index loaded successfully!")
        print("Total vectors:", self.index.ntotal)


    def add_chunks(self, new_chunks):

        if self.index is None:
            raise ValueError("FAISS index has not been created!")

        if not new_chunks:
            print("No new chunks to add.")
            return

        # Generate embeddings only for new chunks
        embeddings = self.model.encode(
            new_chunks,
            normalize_embeddings=True
        )

        embeddings = embeddings.astype("float32")

        # Add new vectors to existing FAISS index
        self.index.add(embeddings)

        # Update stored chunks
        self.chunks.extend(new_chunks)

        print("New chunks added successfully!")
        print("Total vectors:", self.index.ntotal)



    def search(self, question, k=3, threshold=0.35):

        if self.index is None:
            raise ValueError("FAISS index has not been created!")

        question_embedding = self.model.encode(
            [question],
            normalize_embeddings=True
        )

        question_embedding = question_embedding.astype("float32")

        scores, indices = self.index.search(
            question_embedding,
            k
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
