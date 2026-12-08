
from fastapi import (
    APIRouter,
    HTTPException,
    UploadFile,
    File,
    Depends
)
from pydantic import BaseModel, Field

from app.services.rag_service import get_user_rag_service
from app.core.firebase_auth import get_current_user
from app.logger import logger

router = APIRouter()


# =====================================
# REQUEST MODELS
# =====================================

class ChatMessage(BaseModel):
    role: str
    content: str


class QuestionRequest(BaseModel):
    question: str
    history: list[ChatMessage] = Field(default_factory=list)


# =====================================
# HOME
# =====================================

@router.get("/")
def home():
    return {
        "message": "Advanced RAG Agent API is running!"
    }


# =====================================
# HEALTH CHECK
# =====================================

@router.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# =====================================
# GET DOCUMENTS
# =====================================

@router.get("/documents")
def get_documents(
    current_user: dict = Depends(get_current_user)
):
    try:
        rag_service = get_user_rag_service(
            current_user["uid"]
        )

        documents = {}

        for item in rag_service.metadata:

            filename = item["filename"]
            file_hash = item["file_hash"]

            if file_hash not in documents:

                documents[file_hash] = {
                    "filename": filename,
                    "chunks": 0,
                    "file_hash": file_hash
                }

            documents[file_hash]["chunks"] += 1

        return {
            "documents": list(documents.values()),
            "total_documents": len(documents)
        }

    except Exception:
        logger.exception("Error retrieving documents")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve documents."
        )


# =====================================
# UPLOAD PDF
# =====================================

@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    try:

        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="No filename provided."
            )

        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        if len(file_content) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="PDF size cannot exceed 20 MB."
            )

        rag_service = get_user_rag_service(
            current_user["uid"]
        )

        result = rag_service.upload_pdf(
            file.filename,
            file_content
        )

        logger.info(
            "PDF uploaded by user %s",
            current_user["uid"]
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Error uploading PDF")

        raise HTTPException(
            status_code=500,
            detail="Could not upload and process PDF."
        )

    finally:
        await file.close()


# =====================================
# ASK QUESTION
# =====================================

@router.post("/ask")
def ask_question(
    request: QuestionRequest,
    current_user: dict = Depends(get_current_user)
):
    try:

        rag_service = get_user_rag_service(
            current_user["uid"]
        )

        history = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in request.history[-10:]
        ]

        result = rag_service.ask_question(
            request.question,
            history
        )

        return result

    except Exception:
        logger.exception(
            "Error processing question for user %s",
            current_user["uid"]
        )

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your question."
        )


# =====================================
# DELETE PDF
# =====================================

@router.delete("/documents/{file_hash}")
def delete_document(
    file_hash: str,
    current_user: dict = Depends(get_current_user)
):
    try:

        rag_service = get_user_rag_service(
            current_user["uid"]
        )

        result = rag_service.delete_document(
            file_hash
        )

        logger.info(
            "Document deleted by user %s",
            current_user["uid"]
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:
        logger.exception("Error deleting document")

        raise HTTPException(
            status_code=500,
            detail="Could not delete document."
        )
