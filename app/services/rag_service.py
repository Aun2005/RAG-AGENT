
import sys
import hashlib
import re
from pathlib import Path

import faiss

# =====================================
# PROJECT PATH
# =====================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]
APP_ROOT = PROJECT_ROOT / "production_app"
USER_DATA_ROOT = APP_ROOT / "user_data"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =====================================
# IMPORTS
# =====================================

from src.vector_store import VectorStore
from src.pdf_search import PDFSearch
from src.document_loader import load_pdf
from src.text_splitter import split_text


# =====================================
# USER-SPECIFIC RAG SERVICE
# =====================================

class RAGService:

    def __init__(self, user_id):

        if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", user_id):
            raise ValueError("Invalid user ID.")

        self.user_id = user_id

        # Each Firebase user gets separate storage
        self.user_folder = USER_DATA_ROOT / user_id

        self.vector_folder = self.user_folder / "vector_store"
        self.upload_folder = self.user_folder / "uploads"

        self.vector_folder.mkdir(parents=True, exist_ok=True)
        self.upload_folder.mkdir(parents=True, exist_ok=True)

        # Initialize vector store
        self.store = VectorStore(
            folder=str(self.vector_folder)
        )

        self.search_engine = PDFSearch()

        index_path = self.vector_folder / "faiss.index"
        data_path = self.vector_folder / "documents.pkl"

        # Both files must exist together
        if index_path.exists() != data_path.exists():
            raise RuntimeError(
                f"Incomplete vector store for user {user_id}."
            )

        if index_path.exists():

            # Load existing user database
            index, chunks, metadata = self.store.load()

            self.search_engine.index = index
            self.search_engine.chunks = chunks

            self.metadata = metadata

        else:

            # Create a new empty database for this user
            dimension = (
                self.search_engine.model
                .get_sentence_embedding_dimension()
            )

            self.search_engine.index = faiss.IndexFlatIP(
                dimension
            )

            self.search_engine.chunks = []
            self.metadata = []

            self.store.save(
                self.search_engine.index,
                self.search_engine.chunks,
                self.metadata
            )

        print(
            f"RAG service initialized for user: {user_id}"
        )

    # =====================================
    # UPLOAD PDF
    # =====================================

    def upload_pdf(self, filename, file_content):

        file_hash = hashlib.sha256(
            file_content
        ).hexdigest()

        # Check duplicates within this user's documents
        for item in self.metadata:

            if item.get("file_hash") == file_hash:

                return {
                    "message": "This PDF has already been uploaded.",
                    "filename": item["filename"],
                    "already_exists": True
                }

        safe_filename = Path(filename).name

        if not safe_filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF files are allowed.")

        file_path = self.upload_folder / (
            f"{file_hash[:12]}_{safe_filename}"
        )

        file_path.write_bytes(file_content)

        try:

            text = load_pdf(str(file_path))

            if not text.strip():
                raise ValueError(
                    "This PDF does not contain readable text."
                )

            new_chunks = split_text(
                text,
                chunk_size=200,
                overlap=40
            )

            if not new_chunks:
                raise ValueError(
                    "No text chunks could be created."
                )

            self.search_engine.add_chunks(new_chunks)

            for number, chunk in enumerate(new_chunks):

                self.metadata.append({
                    "filename": safe_filename,
                    "chunk_number": number,
                    "file_hash": file_hash
                })

            self.store.save(
                self.search_engine.index,
                self.search_engine.chunks,
                self.metadata
            )

            return {
                "message": "PDF uploaded and indexed successfully!",
                "filename": safe_filename,
                "chunks_created": len(new_chunks),
                "already_exists": False
            }

        except Exception:

            if file_path.exists():
                file_path.unlink()

            raise

    # =====================================
    # DELETE PDF
    # =====================================

    def delete_document(self, file_hash):

        remaining_chunks = []
        remaining_metadata = []

        for chunk, item in zip(
            self.search_engine.chunks,
            self.metadata
        ):

            if item.get("file_hash") != file_hash:

                remaining_chunks.append(chunk)
                remaining_metadata.append(item)

        if len(remaining_metadata) == len(self.metadata):
            raise ValueError("Document not found.")

        if remaining_chunks:

            self.search_engine.create_index(
                remaining_chunks
            )

        else:

            dimension = (
                self.search_engine.model
                .get_sentence_embedding_dimension()
            )

            self.search_engine.index = faiss.IndexFlatIP(
                dimension
            )

            self.search_engine.chunks = []

        self.metadata = remaining_metadata

        self.store.save(
            self.search_engine.index,
            self.search_engine.chunks,
            self.metadata
        )

        for file_path in self.upload_folder.glob(
            f"{file_hash[:12]}_*"
        ):

            if file_path.is_file():
                file_path.unlink()

        return {
            "message": "Document deleted successfully!"
        }

    # =====================================
    # ASK QUESTION
    # =====================================

    def ask_question(self, question, history=None):

        from app.services.llm_service import (
            generate_answer,
            rewrite_question
        )

        history = history or []

        search_query = rewrite_question(
            question,
            history
        )

        results = self.search_documents(search_query)

        if not results:

            return {
                "answer": (
                    "I could not find relevant information "
                    "in your uploaded PDFs to answer this question."
                ),
                "sources": []
            }

        context = ""

        for result in results:

            context += f"""
Source: {result['filename']}
Chunk: {result['chunk_number']}

{result['text']}

--------------------
"""

        answer = generate_answer(
            question,
            context,
            history
        )

        return {
            "answer": answer,
            "sources": [
                {
                    "filename": result["filename"],
                    "chunk_number": result["chunk_number"],
                    "similarity": result["similarity"]
                }
                for result in results
            ]
        }

    # =====================================
    # SEARCH DOCUMENTS
    # =====================================

    def search_documents(self, question):

        if not self.search_engine.chunks:
            return []

        results = self.search_engine.search(
            question,
            k=3
        )

        formatted_results = []

        for result in results:

            chunk_index = result["chunk_index"]
            source = self.metadata[chunk_index]

            formatted_results.append({

                "filename": source["filename"],

                "chunk_number": source["chunk_number"],

                "similarity": result["score"],

                "text": result["text"]

            })

        return formatted_results


# =====================================
# USER SERVICE MANAGER
# =====================================

_user_services = {}


def get_user_rag_service(user_id):

    if user_id not in _user_services:

        _user_services[user_id] = RAGService(user_id)

    return _user_services[user_id]
