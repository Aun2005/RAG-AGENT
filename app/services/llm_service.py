
from google import genai
from app.core.config import settings


client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


# =====================================
# CONVERSATION HISTORY FORMATTER
# =====================================

def format_history(history):
    if not history:
        return "No previous conversation."

    formatted = []

    for message in history[-10:]:
        role = message.get("role", "user")
        content = message.get("content", "")

        if role not in ("user", "assistant"):
            continue

        if not content:
            continue

        formatted.append(
            f"{role.upper()}: {content[:2000]}"
        )

    return "\n".join(formatted)


# =====================================
# REWRITE FOLLOW-UP QUESTION
# =====================================

def rewrite_question(question, history=None):

    if not history:
        return question

    conversation = format_history(history)

    prompt = f"""
You are a query rewriting assistant for a PDF-based
Retrieval Augmented Generation system.

Your task is to understand the user's latest question
using the previous conversation.

Rewrite the latest question as a standalone search query
that can be used to find relevant information in PDF documents.

Rules:
- Resolve references such as "it", "they", "that",
  "the second one", and "the previous topic".
- Preserve the user's actual intent.
- Do not answer the question.
- Do not add facts that were not discussed.
- Return only the rewritten search query.
- If the latest question is already clear, keep its meaning.

PREVIOUS CONVERSATION:
{conversation}

LATEST QUESTION:
{question}

STANDALONE SEARCH QUERY:
"""

    response = client.models.generate_content(
        model=settings.MODEL_NAME,
        contents=prompt
    )

    rewritten = (response.text or "").strip()

    return rewritten if rewritten else question


# =====================================
# GENERATE FINAL ANSWER
# =====================================

def generate_answer(question, context, history=None):

    conversation = format_history(history)

    prompt = f"""
You are Nexus AI, a helpful PDF-based knowledge assistant.

Answer the user's latest question using the provided
PDF context and previous conversation.

IMPORTANT RULES:

1. Understand the latest question in the context
   of the previous conversation.
2. Resolve references such as "it", "that", and
   "the third type" using conversation history.
3. Use the PDF context as the source of factual answers.
4. Do not invent information that is not supported
   by the provided PDF context.
5. If the PDF context does not contain the answer,
   clearly explain that the information could not
   be found in the uploaded documents.
6. If the user asks for more detail, explain the
   relevant topic in more detail using available
   PDF information.
7. If the user asks for examples, provide examples
   only when supported by the PDF context.
8. Keep the answer clear, structured, and easy to understand.

PREVIOUS CONVERSATION:
{conversation}

PDF CONTEXT:
{context}

LATEST USER QUESTION:
{question}

ANSWER:
"""

    response = client.models.generate_content(
        model=settings.MODEL_NAME,
        contents=prompt
    )

    return response.text or (
        "I could not generate an answer. Please try again."
    )
