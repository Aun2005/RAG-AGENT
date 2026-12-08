
import os
import pickle
import faiss


class VectorStore:

    def __init__(self, folder="vector_store"):

        self.folder = folder

        os.makedirs(self.folder, exist_ok=True)

    def save(self, index, chunks, metadata):

        index_path = os.path.join(
            self.folder, "faiss.index"
        )

        data_path = os.path.join(
            self.folder, "documents.pkl"
        )

        # Save FAISS index
        faiss.write_index(index, index_path)

        # Save chunks and metadata
        data = {
            "chunks": chunks,
            "metadata": metadata
        }

        with open(data_path, "wb") as file:
            pickle.dump(data, file)

        print("Vector store saved successfully!")

    def load(self):

        index_path = os.path.join(
            self.folder, "faiss.index"
        )

        data_path = os.path.join(
            self.folder, "documents.pkl"
        )

        if not os.path.exists(index_path):
            raise FileNotFoundError("FAISS index not found!")

        if not os.path.exists(data_path):
            raise FileNotFoundError("Document data not found!")

        # Load FAISS index
        index = faiss.read_index(index_path)

        # Load chunks and metadata
        with open(data_path, "rb") as file:
            data = pickle.load(file)

        chunks = data["chunks"]
        metadata = data["metadata"]

        # Verify alignment
        if not (
            index.ntotal == len(chunks) == len(metadata)
        ):
            raise ValueError("Data alignment error!")

        print("Vector store loaded successfully!")

        return index, chunks, metadata
