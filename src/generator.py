import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)


def generate_answer(question, context):

    prompt = f"""
    You are a helpful document assistant.

    Answer the question using only the
    provided document context.

    If the answer is not available in the
    document, say that you cannot find it.

    Document Context:
    {context}

    User Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text