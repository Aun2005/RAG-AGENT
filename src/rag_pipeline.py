
from src.context_builder import build_context
from src.conversation_memory import add_message, get_history
from src.pdf_search import PDFSearch
from src.document_loader import load_pdf
from src.text_splitter import split_text

from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_answer(question, context, history):

    prompt = f"""
    You are a helpful PDF question-answering assistant.

    Use only the provided PDF context to answer.
    Do not invent information.
    If the answer is missing, say you could not
    find it in the provided PDF.

    PREVIOUS CONVERSATION:
    {history}

    PDF CONTEXT:
    {context}

    CURRENT QUESTION:
    {question}

    ANSWER:
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


def rewrite_question(question, history):

    prompt = f"""
    You are a question rewriting assistant.

    Read the previous conversation and current question.

    Rewrite the current question into a complete,
    understandable question.

    If the question is already complete,
    return it unchanged.

    Return only the rewritten question.

    PREVIOUS CONVERSATION:
    {history}

    CURRENT QUESTION:
    {question}

    REWRITTEN QUESTION:
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text.strip()



def run_rag():

    print("Starting RAG Agent...")

    file_path = "documents/dbms_notes.pdf"

    text = load_pdf(file_path)

    chunks = split_text(
        text,
        chunk_size=200,
        overlap=40
    )

    search_engine = PDFSearch()
    search_engine.create_index(chunks)

    print("\nRAG Agent is ready!")

    while True:

        question = input(
            "\nAsk a question (type exit to stop): "
        )

        if question.lower() == "exit":
            break

        # Step 1: Get previous conversation
        history = get_history()

        # Step 2: Rewrite the question
        rewritten_question = rewrite_question(
            question,
            history
        )

        print("\nRewritten Question:", rewritten_question)

        # Step 3: Search PDF using rewritten question
        results = search_engine.search(
            rewritten_question,
            k=3
        )

        context = build_context(results)

        # Step 4: Generate answer
        answer = generate_answer(
            question,
            context,
            history
        )

        print("\nAI Answer:")
        print(answer)

        # Step 5: Save conversation
        add_message("user", question)
        add_message("assistant", answer)

if __name__ == "__main__":
    run_rag()