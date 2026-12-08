
import hashlib
import os
import re
import shutil
from pathlib import Path

from dotenv import load_dotenv


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
APP_ROOT = PROJECT_ROOT / "production_app"

load_dotenv(PROJECT_ROOT / ".env")

# Firebase owner UID
OWNER_UID = os.getenv("OWNER_FIREBASE_UID")

if not OWNER_UID:
    raise RuntimeError("OWNER_FIREBASE_UID is missing from .env")

if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", OWNER_UID):
    raise RuntimeError("Invalid Firebase UID format.")

# Original data
SOURCE_VECTOR = PROJECT_ROOT / "vector_store_final"
SOURCE_UPLOADS = APP_ROOT / "uploads"

# Private destination
USER_ROOT = APP_ROOT / "user_data" / OWNER_UID
DEST_VECTOR = USER_ROOT / "vector_store"
DEST_UPLOADS = USER_ROOT / "uploads"


def file_hash(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def copy_verified(source, destination):
    if destination.exists():
        if file_hash(source) != file_hash(destination):
            raise RuntimeError(
                f"Destination already exists with different content: "
                f"{destination.name}"
            )
        print(f"Already copied and verified: {destination.name}")
        return

    shutil.copy2(source, destination)

    if file_hash(source) != file_hash(destination):
        raise RuntimeError(
            f"Verification failed: {destination.name}"
        )

    print(f"Copied and verified: {destination.name}")


def main():

    # Validate original vector store
    required_files = [
        SOURCE_VECTOR / "faiss.index",
        SOURCE_VECTOR / "documents.pkl",
    ]

    for path in required_files:
        if not path.is_file():
            raise FileNotFoundError(
                f"Required source file not found: {path}"
            )

    # Validate upload folder
    if not SOURCE_UPLOADS.is_dir():
        raise FileNotFoundError(
            "Original uploads folder was not found."
        )

    pdf_files = [
        path for path in SOURCE_UPLOADS.iterdir()
        if path.is_file() and path.suffix.lower() == ".pdf"
    ]

    if not pdf_files:
        raise RuntimeError("No original PDFs were found.")

    # Create private directories
    DEST_VECTOR.mkdir(parents=True, exist_ok=True)
    DEST_UPLOADS.mkdir(parents=True, exist_ok=True)

    # Copy FAISS index and metadata
    for filename in ["faiss.index", "documents.pkl"]:
        copy_verified(
            SOURCE_VECTOR / filename,
            DEST_VECTOR / filename
        )

    # Copy original PDFs
    for pdf in pdf_files:
        copy_verified(
            pdf,
            DEST_UPLOADS / pdf.name
        )

    print("\nMigration copy completed successfully.")
    print("Original files were not moved or deleted.")
    print("Destination: production_app/user_data/<your UID>/")
    print("Copied PDFs:", len(pdf_files))


if __name__ == "__main__":
    main()
