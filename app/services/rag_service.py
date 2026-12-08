
import os
import sys
import hashlib
import re
from pathlib import Path

import faiss
from dotenv import load_dotenv


# =====================================
# PROJECT CONFIGURATION
# =====================================

APP_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(APP_ROOT.parent / ".env")

USER_DATA_ROOT = Path(
    os.getenv("USER_DATA_ROOT", str(APP_ROOT / "user_data"))
)

if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

USER_DATA_ROOT.mkdir(parents=True, exist_ok=True)


# =====================================
# IMPORTS
# =====================================

from src.vector_store import VectorStore
from src.pdf_search import PDFSearch, EMBEDDING_DIMENSION
from src.document_loader import load_pdf
from src.text_splitter import split_text


# =====================================
# USER-SPECIFIC RAG SERVICE
# =====================================

class RAGService:

    def __init__(self, user_id):

        if not isinstance(user_id, str) or not re.fullmatch(
            r"[A-Za-z0-9_-]{1,128}", user_id
        ):
            raise ValueError("Invalid user ID.")

        self.user_id = user_id

        self.storage_backend = os.getenv(
            "STORAGE_BACKEND", "local"
        ).strip().lower()

        if self.storage_backend not in ("local", "supabase"):
            raise ValueError("Invalid STORAGE_BACKEND setting.")

        self.cloud_storage = None

        if self.storage_backend == "supabase":

            from app.services.cloud_storage import SupabaseStorage

            self.cloud_storage = SupabaseStorage()

            # Separate cache: never overwrite existing local user_data.
            self.user_folder = (
                USER_DATA_ROOT / "_supabase_cache" / user_id
            )

            self.remote_user_folder = user_id

        else:

            self.user_folder = USER_DATA_ROOT / user_id
            self.remote_user_folder = None

        self.vector_folder = self.user_folder / "vector_store"
        self.upload_folder = self.user_folder / "uploads"

        self.vector_folder.mkdir(parents=True, exist_ok=True)
        self.upload_folder.mkdir(parents=True, exist_ok=True)

        self.store = VectorStore(folder=str(self.vector_folder))
        self.search_engine = PDFSearch()

        index_path = self.vector_folder / "faiss.index"
        data_path = self.vector_folder / "documents.pkl"

        if self.storage_backend == "supabase":
            self._restore_cloud_vector_store(
                index_path, data_path
            )

        if index_path.exists() != data_path.exists():
            raise RuntimeError("Incomplete vector store.")

        if index_path.exists():

            index, chunks, metadata = self.store.load()

            self.search_engine.index = index
            self.search_engine.chunks = chunks
            self.metadata = metadata

        else:

            self.search_engine.index = faiss.IndexFlatIP(
                EMBEDDING_DIMENSION
            )

            self.search_engine.chunks = []
            self.metadata = []

            self.store.save(
                self.search_engine.index,
                self.search_engine.chunks,
                self.metadata
            )

            self._upload_cloud_vector_store()

        print(
            f"RAG service initialized for user: {user_id} "
            f"using {self.storage_backend} storage."
        )

    # =====================================
    # CLOUD PATHS
    # =====================================

    def _remote_vector_path(self, filename):

        return (
            f"{self.remote_user_folder}/vector_store/{filename}"
        )

    def _remote_pdf_path(self, file_hash, filename):

        return (
            f"{self.remote_user_folder}/uploads/"
            f"{file_hash[:12]}_{filename}"
        )

    # =====================================
    # RESTORE CLOUD VECTOR STORE
    # =====================================

    def _restore_cloud_vector_store(self, index_path, data_path):

        folder = f"{self.remote_user_folder}/vector_store"

        remote_files = self.cloud_storage.list_files(folder)

        names = {
            item.get("name")
            for item in remote_files
            if isinstance(item, dict)
        }

        has_index = "faiss.index" in names
        has_metadata = "documents.pkl" in names

        if has_index != has_metadata:
            raise RuntimeError(
                "Cloud vector store is incomplete. "
                "Both index and metadata must exist."
            )

        if has_index:

            self.cloud_storage.download_file(
                self._remote_vector_path("faiss.index"),
                index_path
            )

            self.cloud_storage.download_file(
                self._remote_vector_path("documents.pkl"),
                data_path
            )

        else:

            # Start a fresh cloud account.
            # Existing local user_data is kept separate.
            index_path.unlink(missing_ok=True)
            data_path.unlink(missing_ok=True)

    # =====================================
    # SAVE CLOUD VECTOR STORE
    # =====================================

    def _upload_cloud_vector_store(self):

        if self.storage_backend != "supabase":
            return

        index_path = self.vector_folder / "faiss.index"
        data_path = self.vector_folder / "documents.pkl"

        self.cloud_storage.upload_file(
            index_path,
            self._remote_vector_path("faiss.index"),
            "application/octet-stream"
        )

        self.cloud_storage.upload_file(
            data_path,
            self._remote_vector_path("documents.pkl"),
            "application/octet-stream"
        )

    def _save_vector_store(self):

        self.store.save(
            self.search_engine.index,
            self.search_engine.chunks,
            self.metadata
        )

        self._upload_cloud_vector_store()

    # =====================================
    # UPLOAD PDF
    # =====================================

    def upload_pdf(self, filename, file_content):

        file_hash = hashlib.sha256(file_content).hexdigest()

        for item in self.metadata:

            if item.get("file_hash") == file_hash:

                return {
                    "message": "This PDF has already been uploaded.",
                    "filename": item["filename"],
                    "already_exists": True
                }

        safe_filename = Path(
            filename.replace("\\", "/")
        ).name

        safe_filename = re.sub(
            r"[^A-Za-z0-9._ -]",
            "_",
            safe_filename
        )

        if not safe_filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF files are allowed.")

        file_path = self.upload_folder / (
            f"{file_hash[:12]}_{safe_filename}"
        )

        file_path.write_bytes(file_content)

        remote_pdf_uploaded = False

        old_index = faiss.clone_index(
            self.search_engine.index
        )

        old_chunks = list(self.search_engine.chunks)
        old_metadata = list(self.metadata)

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

            if self.storage_backend == "supabase":

                self.cloud_storage.upload_file(
                    file_path,
                    self._remote_pdf_path(
                        file_hash, safe_filename
                    ),
                    "application/pdf"
                )

                remote_pdf_uploaded = True

            self.search_engine.add_chunks(new_chunks)

            for number, chunk in enumerate(new_chunks):

                self.metadata.append({
                    "filename": safe_filename,
                    "chunk_number": number,
                    "file_hash": file_hash
                })

            self._save_vector_store()

            return {
                "message": "PDF uploaded and indexed successfully!",
                "filename": safe_filename,
                "chunks_created": len(new_chunks),
                "already_exists": False
            }

        except Exception:

            # Restore the previous in-memory state.
            self.search_engine.index = old_index
            self.search_engine.chunks = old_chunks
            self.metadata = old_metadata

            try:
                self._save_vector_store()
            except Exception as recovery_error:
                print(
                    "WARNING: Could not restore cloud vector store:",
                    recovery_error
                )

            if remote_pdf_uploaded:

                try:
                    self.cloud_storage.delete_file(
                        self._remote_pdf_path(
                            file_hash, safe_filename
                        )
                    )
                except Exception as cleanup_error:
                    print(
                        "WARNING: Could not remove uploaded PDF:",
                        cleanup_error
                    )

            if file_path.exists():
                file_path.unlink()

            raise

    # =====================================
    # DELETE PDF
    # =====================================

    def delete_document(self, file_hash):

        remaining_chunks = []
        remaining_metadata = []

        matching_document = None

        for chunk, item in zip(
            self.search_engine.chunks,
            self.metadata
        ):

            if item.get("file_hash") != file_hash:

                remaining_chunks.append(chunk)
                remaining_metadata.append(item)

            else:
                matching_document = item

        if matching_document is None:
            raise ValueError("Document not found.")

        old_index = faiss.clone_index(
            self.search_engine.index
        )

        old_chunks = list(self.search_engine.chunks)
        old_metadata = list(self.metadata)

        try:

            if remaining_chunks:

                self.search_engine.create_index(
                    remaining_chunks
                )

            else:

                self.search_engine.index = faiss.IndexFlatIP(
                    EMBEDDING_DIMENSION
                )

                self.search_engine.chunks = []

            self.metadata = remaining_metadata

            self._save_vector_store()

            if self.storage_backend == "supabase":

                self.cloud_storage.delete_file(
                    self._remote_pdf_path(
                        file_hash,
                        matching_document["filename"]
                    )
                )

            for file_path in self.upload_folder.glob(
                f"{file_hash[:12]}_*"
            ):

                if file_path.is_file():
                    file_path.unlink()

            return {
                "message": "Document deleted successfully!"
            }

        except Exception:

            self.search_engine.index = old_index
            self.search_engine.chunks = old_chunks
            self.metadata = old_metadata

            try:
                self._save_vector_store()
            except Exception as recovery_error:
                print(
                    "WARNING: Could not restore cloud vector store:",
                    recovery_error
                )

            raise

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
